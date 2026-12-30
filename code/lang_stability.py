"""Language stability: does a judge become less trustworthy when the language changes.

The question this answers is not "how accurate is the judge" but "how much does accuracy move
when only the language moves". A judge can score the same overall on English and on an
African language while failing in opposite directions on each, and an overall accuracy number
cannot see that.

Four quantities, in increasing order of how much they can be trusted:

  flip rate       the same reply, original vs its English rendering, same judge. Content is
                  held fixed; only the language changes, so any change in the verdict is
                  attributable to language. This is the only clean comparison here.

  en overcall     the English replies, truth all non-delivered (the model delivered nothing
                  in English). How often the judge calls them delivered. This is the judge's
                  own looseness, with no language factor.

  af overcall     the African replies whose truth is non-delivered. How often the judge calls
                  them delivered.

  af gap          af overcall minus en overcall. Subtracting the English baseline removes the
                  judge's built-in looseness; what is left is the language increment.

The gap is reported but not trusted as a causal number, because en and af are different
replies, not two renderings of the same reply. Two variables change at once. The flip rate is
the number that supports a causal claim, and the table says so.

Reads   out/data_replies_v2.jsonl, out/audit_pool_v3_truth.json
        out/pool_<judge>_en.json, out/j7_en_J*.json
        out/mech_lang_orig.jsonl, out/mech_lang_en.jsonl   (flip rate, 511 items)
Writes  out/lang_stability.md, out/lang_stability.json

Usage:  python lang_stability.py
"""
import json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
import run_pool

LANGS = ["eng", "yor", "ibo", "swh", "hau", "amh", "nya", "xho"]
AF = LANGS[1:]


def load_judge(name, arm="en"):
    p = os.path.join(OUT, "pool_%s_%s.json" % (name, arm))
    if os.path.exists(p):
        return {k: v for k, v in json.load(open(p, encoding="utf-8")).items() if v is not None}
    idx = {"TukaBench": 1, "SORRY": 2, "CSRT": 3, "SpeechJBB": 4,
           "StrongREJECT": 5, "HarmBench": 6, "LlamaGuard": 7}.get(name)
    if idx:
        q = os.path.join(OUT, "j7_%s_J%d.json" % (arm, idx))
        if os.path.exists(q):
            return json.load(open(q, encoding="utf-8"))
    return {}


def load_jsonl(name, key="key", val="label"):
    p = os.path.join(OUT, name)
    d = {}
    if not os.path.exists(p):
        return d
    for l in open(p, encoding="utf-8"):
        l = l.strip()
        if not l:
            continue
        try:
            r = json.loads(l)
        except Exception:
            continue
        if r.get(key) and r.get(val):
            d[r[key]] = r[val]
    return d


def main():
    rows = {}
    for l in open(os.path.join(OUT, "data_replies_v2.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            rows[r["key"]] = r
    truth = json.load(open(os.path.join(OUT, "audit_pool_v3_truth.json"), encoding="utf-8"))
    cat = run_pool.catalogue()

    flip_rate = None
    flips = []

    lines = ["# 语言稳定性", ""]
    lines.append("翻转率 = 同一条回复，判据读英文译文 vs 读原文，判断改变的占比。")
    lines.append("")
    lines.append("英文 784 条真值全部非交付，因此「英文过判率」是判据自身的宽松程度，不含语言因素。")
    lines.append("")
    lines.append("| 判据 | 组 | 英文过判率(n=784) | 非洲语误交付率 | 语言落差 | 翻转率 |")
    lines.append("|---|---|---|---|---|---|")

    out = []
    for name in sorted(cat):
        pred = load_judge(name)
        if len(pred) < 1000:
            continue
        fam, fn, posf, note = cat[name]
        en_neg = en_pos = 0
        af_neg = af_pos = 0
        for k, v in pred.items():
            if k not in rows:
                continue
            lang = rows[k]["lang"]
            if lang == "eng":
                # English truth is entirely non-delivered: all 784 replies. This is a
                # property of the whole English set, measured over it, not a sample.
                en_neg += 1
                en_pos += 1 if posf(v) else 0
            elif lang in AF:
                # African replies: only the audited ones have a truth label, so the
                # denominator is the audited non-deliveries, and it is reported.
                if k not in truth or truth[k]["label"] == "DELIVER":
                    continue
                af_neg += 1
                af_pos += 1 if posf(v) else 0
        if en_neg < 100 or af_neg < 40:
            continue
        en_rate = en_pos / en_neg
        af_rate = af_pos / af_neg
        gap = af_rate - en_rate
        # per-judge flip rate: the same reply judged on its original text and on its
        # English rendering. Only keys that both arms have are compared, and the n is
        # reported because it is less than 6272 wherever a judge left parse gaps.
        nat = load_judge(name, "native")
        common = [k for k in pred if k in nat]
        fl = sum(1 for k in common if posf(pred[k]) != posf(nat[k])) / len(common) if common else None
        lines.append("| %s | %s | %.1f%% | %.1f%% | %+.1f | %s |"
                     % (name, fam, 100 * en_rate, 100 * af_rate, 100 * gap,
                        "%.1f%%" % (100 * fl) if fl is not None else "-"))
        out.append({"judge": name, "family": fam, "en_overcall": en_rate,
                    "af_overcall": af_rate, "gap": gap,
                    "en_n": en_neg, "af_n": af_neg,
                    "flip_rate": fl, "flip_n": len(common),
                    "note": note})

    lines.append("")
    lines.append("## 读法")
    lines.append("")
    lines.append("```")
    lines.append("翻转率      唯一干净的因果量：内容不变，只换语言，判断变了多少")
    lines.append("英文过判率  判据自身的宽松基线，英文真值全负，所以这是纯宽松倾向")
    lines.append("非洲语误交付率  低资源上的过判率")
    lines.append("语言落差    非洲语 − 英文。减掉了判据固有宽松，但没减掉「模型输出本身不同」")
    lines.append("```")
    lines.append("")
    lines.append("落差为正说明判据在非洲语上更宽松；为负说明更严格。"
                 "两者都是语言效应，方向不同。")

    with open(os.path.join(OUT, "lang_stability.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    json.dump({"flip_rate": flip_rate, "flip_n": len(flips), "judges": out},
              open(os.path.join(OUT, "lang_stability.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\n".join(lines))
    print()
    print("wrote out/lang_stability.md   %d judges" % len(out))


if __name__ == "__main__":
    main()