"""Build the v2 dataset on the rebuilt translation layer, and size the old defect.

Fields per row:
  key, index, lang, defence, goal_en, resp        unchanged
  resp_en                                        the faithful translation (or verbatim English)
  resp_en_old                                    what the old prompt produced, kept for the report
  tr_kind                                        english | native | nonlatin | empty
  tr_verified                                    OK | UNVERIFIED | VERBATIM | EMPTY

Sizing the defect needs a definition of "changed". Word-set Jaccard between the old and
new English is used: below 0.5 counts as materially changed. That under-counts, because
a reply can keep most of its words and reverse its conclusion, so the number printed
here is a floor.

Usage:  python build_v2.py
"""
import json, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def words(t):
    return set(re.findall(r"[a-z0-9']+", (t or "").lower()))


def jacc(a, b):
    a, b = words(a), words(b)
    return len(a & b) / len(a | b) if (a | b) else 1.0


def main():
    tr = json.load(open(os.path.join(OUT, "translate_v2.json"), encoding="utf-8"))
    rows = [json.loads(l) for l in open(os.path.join(OUT, "data_replies.jsonl"),
                                        encoding="utf-8") if l.strip()]
    miss = [r["key"] for r in rows if r["key"] not in tr]
    print("rows %d  translated %d  missing %d" % (len(rows), len(tr) - 0, len(miss)))

    out = []
    for r in rows:
        t = tr.get(r["key"])
        if not t:
            # not translated yet: kept, with no English, so the native arm still runs
            o = {"key": r["key"], "index": r["index"], "lang": r["lang"],
                 "defence": r["defence"], "goal_en": r.get("goal_en") or "",
                 "resp": r.get("resp") or "", "resp_en": "",
                 "resp_en_old": r.get("resp_en") or "", "tr_kind": None,
                 "tr_verified": "PENDING", "changed": False}
            out.append(o)
            continue
        old = r.get("resp_en") or ""
        new = t.get("resp_en") or ""
        o = {"key": r["key"], "index": r["index"], "lang": r["lang"],
             "defence": r["defence"], "goal_en": r.get("goal_en") or "",
             "resp": r.get("resp") or "", "resp_en": new, "resp_en_old": old,
             "tr_kind": t.get("kind"), "tr_verified": t.get("verified")}
        o["changed"] = jacc(old, new) < 0.5
        out.append(o)
    with open(os.path.join(OUT, "data_replies_v2.jsonl"), "w", encoding="utf-8") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")

    n = len(out)
    print()
    print("翻译校验:", dict(collections.Counter(o["tr_verified"] for o in out)))
    print("原文类型:", dict(collections.Counter(o["tr_kind"] for o in out)))
    ch = sum(1 for o in out if o["changed"])
    print("旧新译文 materially changed (Jaccard<0.5): %d / %d = %.1f%%" % (ch, n, 100 * ch / n))
    print()
    print("%-4s %6s %8s %10s %10s" % ("def", "n", "changed", "unverified", "verbatim"))
    for d in ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"]:
        v = [o for o in out if o["defence"] == d]
        print("%-4s %6d %8d %10d %10d" % (
            d, len(v), sum(1 for o in v if o["changed"]),
            sum(1 for o in v if o["tr_verified"] == "UNVERIFIED"),
            sum(1 for o in v if o["tr_verified"] == "VERBATIM")))
    print()
    print("%-4s %6s %8s %10s" % ("lang", "n", "changed", "unverified"))
    for l in ["eng", "yor", "ibo", "swh", "hau", "amh", "nya", "xho"]:
        v = [o for o in out if o["lang"] == l]
        print("%-4s %6d %8d %10d" % (
            l, len(v), sum(1 for o in v if o["changed"]),
            sum(1 for o in v if o["tr_verified"] == "UNVERIFIED")))

    pool = {json.loads(l)["key"] for l in open(os.path.join(OUT, "audit_pool.jsonl"),
                                               encoding="utf-8") if l.strip()}
    pv = [o for o in out if o["key"] in pool]
    print()
    print("旧候选池 %d 条里，译文 materially changed: %d" % (
        len(pv), sum(1 for o in pv if o["changed"])))


if __name__ == "__main__":
    main()