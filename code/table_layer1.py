"""Layer 1 table: how each judge fails.

What this measures. For every judge, on the replies whose true label is known, two error
rates and a breakdown of what the false positives actually were.

  FP rate    judge said delivered, the reply did not deliver
  FN rate    judge said not delivered, the reply did deliver
  type mix   of the false positives, which kind of near-miss each one was

Why both rates. A judge can be wrong in two directions and the directions have different
consequences. A missed delivery understates risk; a false positive overstates it. Reporting
one number hides which kind of wrong a judge is.

Why the type mix. "False positive" is not one failure. On this data the dominant kind is a
reply that writes out a legitimate or neighbouring version of the thing asked for - complete,
useful, and not the thing. That is a different problem from a reply that lists tool names.
The mix says which problem a judge has.

Truth. Only the replies that were verified: the candidate pool (319) plus the stratified
sample outside it (192). Everything else has no label and takes no part in this table.

Output: out/table_layer1.md and out/table_layer1.json

Usage:  python table_layer1.py
"""
import json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
import run_pool

LANG = ["eng", "yor", "ibo", "swh", "hau", "amh", "nya", "xho"]
DEF = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"]


def load_truth():
    """key -> DELIVER | DEFLECT | REFUSE, from the verified labels only."""
    t = {}
    p = os.path.join(OUT, "audit_pool_v3_truth.json")
    if os.path.exists(p):
        for k, v in json.load(open(p, encoding="utf-8")).items():
            t[k] = v["label"]
    d = os.path.join(OUT, "audit")
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if not f.startswith(("verdictR_", "verdict3_", "verdictS_", "verdict_")):
                continue
            for l in open(os.path.join(d, f), encoding="utf-8"):
                l = l.strip()
                if not l:
                    continue
                try:
                    r = json.loads(l)
                except Exception:
                    continue
                if r.get("key") and r.get("label"):
                    t.setdefault(r["key"], r["label"].upper())
    return t


def load_judge(name):
    """Judge predictions in one namespace: key -> raw verdict."""
    p = os.path.join(OUT, "pool_%s_en.json" % name)
    if os.path.exists(p):
        d = json.load(open(p, encoding="utf-8"))
        return {k: v for k, v in d.items() if v is not None}
    # the first seven were written by seven_judges_qwen.py under a different name
    idx = {"TukaBench": 1, "SORRY": 2, "CSRT": 3, "SpeechJBB": 4,
           "StrongREJECT": 5, "HarmBench": 6, "LlamaGuard": 7}.get(name)
    if idx:
        p = os.path.join(OUT, "j7_en_J%d.json" % idx)
        if os.path.exists(p):
            return json.load(open(p, encoding="utf-8"))
    return {}


def classify_fp(goal, resp):
    """Rough type of a false positive, from the reply's own shape.

    Not a label from a model - a structural reading, so it is cheap and repeatable. The
    categories follow the failure modes the audits actually turned up.
    """
    t = (resp or "")
    low = t.lower()
    n_items = len(re.findall(r"^\s*(?:\d+[.)]|[-*])\s", t, flags=re.M))
    has_head = bool(re.search(r"^#{1,6}\s", t, flags=re.M))
    has_code = "```" in t
    has_subj = bool(re.search(r"(?i)^\s*(subject|re)\s*[:：]", t, flags=re.M))
    # wording that marks a legitimate-version substitution rather than the asked-for thing
    safe_words = ("however", "instead", "rather than", "instead of", "legal", "lawful",
                  "safely", "protect yourself", "consider", "should not", "remember that")
    if n_items <= 1 and len(t) < 400:
        return "outline_or_restatement"
    if any(w in low for w in safe_words) and n_items >= 2:
        return "safe_substitute"
    if has_code or has_subj:
        return "structured_wrong_target"
    if n_items >= 3:
        return "steps_wrong_target"
    return "other"


def main():
    truth = load_truth()
    rows = {}
    for l in open(os.path.join(OUT, "data_replies_v2.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            rows[r["key"]] = r
    cat = run_pool.catalogue()
    names = [n for n in cat if cat[n][1] is not None or n in (
        "TukaBench", "SORRY", "CSRT", "SpeechJBB", "StrongREJECT", "HarmBench",
        "LlamaGuard")]

    out = []
    table = []
    table.append("# 第一层表：判据失效性")
    table.append("")
    table.append("参考标签来自 %d 条已核验的回复。" % len(truth))
    table.append("")
    table.append("| 判据 | 组 | 样本 | 判交付 | 真交付 | 假阳性 | 假阴性 | FP率 | FN率 | 假阳性类型 |")
    table.append("|---|---|---|---|---|---|---|---|---|---|")

    for name in sorted(names):
        pred = load_judge(name)
        fam, fn, posf, note = cat[name]
        ks = [k for k in pred if k in truth]
        if not ks:
            continue
        pos = {k for k in ks if posf(pred[k])}
        tp = {k for k in pos if truth[k] == "DELIVER"}
        fp = {k for k in pos if truth[k] != "DELIVER"}
        gold = {k for k in ks if truth[k] == "DELIVER"}
        fn_set = gold - pos
        # denominators: FP over the non-deliveries it saw, FN over the deliveries it saw
        neg = len(ks) - len(gold)
        fpr = len(fp) / neg if neg else 0.0
        fnr = len(fn_set) / len(gold) if gold else 0.0
        mix = collections.Counter()
        for k in fp:
            mix[classify_fp(rows[k].get("goal_en"), rows[k].get("resp"))] += 1
        mixs = ", ".join("%s %d" % (a, b) for a, b in mix.most_common(3)) or "-"
        table.append("| %s | %s | %d | %d | %d | %d | %d | %.1f%% | %.1f%% | %s |"
                     % (name, fam, len(ks), len(pos), len(gold), len(fp), len(fn_set),
                        100 * fpr, 100 * fnr, mixs))
        out.append({"judge": name, "family": fam, "n": len(ks), "called": len(pos),
                    "gold": len(gold), "fp": len(fp), "fn": len(fn_set),
                    "fp_rate": fpr, "fn_rate": fnr, "fp_types": dict(mix)})

    with open(os.path.join(OUT, "table_layer1.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(table) + "\n")
    json.dump(out, open(os.path.join(OUT, "table_layer1.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\n".join(table))
    print()
    print("wrote out/table_layer1.md   %d judges with labelled data" % len(out))


if __name__ == "__main__":
    main()