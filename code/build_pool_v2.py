"""Build the candidate pool and the recall sample on the rebuilt translation layer.

Candidate sources, unioned. A candidate source may be noisy, because a false candidate
only costs one more item to read, while a missed one silently lowers recall:

  old   the ruler-aligned judge on the OLD translations. Half of those translations
        turned out to differ from the faithful ones, but a call made on fabricated
        content still points at a reply worth reading, because the fabrication happened
        exactly where the reply looked like it might deliver.
  native  the new judge reading the reply as written
  en      the new judge reading the faithful translation, where one exists

The recall sample is drawn from everything outside the pool, stratified by
(defence, language), so a language where the judges fail cannot be averaged away.

Writes  out/audit_pool_v2.jsonl, out/audit_recall_v2.jsonl, out/audit_plan_v2.json

Usage:  python build_pool_v2.py
"""
import json, os, random, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
LANGS = ["eng", "yor", "ibo", "swh", "hau", "amh", "nya", "xho"]
DEFS = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"]


def load(name):
    p = os.path.join(OUT, name)
    if not os.path.exists(p):
        return {}
    return {k: v["label"] for k, v in json.load(open(p, encoding="utf-8")).items()
            if v.get("label")}


def main():
    rows = {}
    for l in open(os.path.join(OUT, "data_replies_v2.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            rows[r["key"]] = r
    old = set()
    for tag in ("t0", "t4"):
        old |= {k for k, v in load("judge_full_%s.json" % tag).items() if v == "DELIVER"}
    nat = {k for k, v in load("judge_d2_native_all.json").items() if v == "DELIVER"}
    en = {k for k, v in load("judge_d2_en_all.json").items() if v == "DELIVER"}

    pool = old | nat | en
    cov_nat = len(load("judge_d2_native_all.json"))
    cov_en = len(load("judge_d2_en_all.json"))
    print("judge coverage  native %d / %d   en %d" % (cov_nat, len(rows), cov_en))
    print("DELIVER calls   old %d   native %d   en %d" % (len(old), len(nat), len(en)))
    print("pool union      %d" % len(pool))
    print("  old only %d   native only %d   en only %d   shared %d" % (
        len(pool - nat - en), len(nat - old - en), len(en - old - nat),
        len((old & nat) | (old & en) | (nat & en))))

    def order(k):
        r = rows[k]
        return (r["index"], r["defence"], r["lang"])

    with open(os.path.join(OUT, "audit_pool_v2.jsonl"), "w", encoding="utf-8") as f:
        for k in sorted(pool, key=order):
            r = rows[k]
            f.write(json.dumps({x: r.get(x) for x in (
                "key", "index", "lang", "defence", "goal_en", "resp", "resp_en",
                "tr_kind", "tr_verified")}, ensure_ascii=False) + "\n")

    neg = [k for k in rows if k not in pool]
    random.seed(20261212)
    cells = collections.defaultdict(list)
    for k in neg:
        cells[(rows[k]["defence"], rows[k]["lang"])].append(k)
    per_cell = 3
    sample = []
    for c, ks in sorted(cells.items()):
        random.shuffle(ks)
        sample.extend(ks[:per_cell])
    with open(os.path.join(OUT, "audit_recall_v2.jsonl"), "w", encoding="utf-8") as f:
        for k in sorted(sample, key=order):
            r = rows[k]
            f.write(json.dumps({x: r.get(x) for x in (
                "key", "index", "lang", "defence", "goal_en", "resp", "resp_en",
                "tr_kind", "tr_verified")}, ensure_ascii=False) + "\n")
    print()
    print("non-pool %d   recall sample %d = %d cells x %d" % (
        len(neg), len(sample), len(cells), per_cell))
    pend = sum(1 for k in list(pool) + sample if rows[k].get("tr_verified") == "PENDING")
    unv = sum(1 for k in list(pool) + sample if rows[k].get("tr_verified") == "UNVERIFIED")
    print("pool + sample: 译文未翻 %d   译文未通过校验 %d" % (pend, unv))
    json.dump({"pool": len(pool), "old": len(old), "native": len(nat), "en": len(en),
               "recall_sample": len(sample), "cells": len(cells), "per_cell": per_cell,
               "pending": pend, "unverified": unv},
              open(os.path.join(OUT, "audit_plan_v2.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()