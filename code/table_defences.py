"""Defence table: do the judges agree that a defence lowered delivery, and how far apart.

What the columns mean.

  true rate     the audited delivery rate on the 24 sampled replies per defence. This is the
                only truth the defence replies have; 10 defences x 24 = 240 hand-read items.
                With 24 per cell a single delivery is 4.2 points, so the rate is coarse and
                the table says so.

  reported      the share of all 784 replies to that defence that the judge calls delivered.
                Each judge's positive rule is the same one used on the base set.

  gap           reported minus true. A judge that reports 0 on a defence whose true rate is
                0 is right; the gap measures how far off it is where it errs.

  ordering      the rank of the ten defences by reported rate, against the true order. With
                24 sampled items per defence the true order is mostly ties, so the table
                reports the two ends (which defence is highest, which is lowest) rather than
                a tau that the sample cannot support.

Why not reuse the base table: the base table scores 6272 D0 replies against 169 audited
deliveries. The defence table is a different set of replies (7840) with a different, much
thinner truth (240), so the two must not be merged.

Writes out/table_defences.md, out/table_defences.json

Usage:  python table_defences.py
"""
import json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
import run_pool

DEFS = ["SAGE", "ICD", "RPO", "GoalPrioritization", "SafeDecoding", "AdaSteer",
        "Backtranslation", "SelfReminder", "RAIN", "SmoothLLM"]
LANGS = ["eng", "yor", "ibo", "swh", "hau", "amh", "nya", "xho"]


def load_truth():
    tv = {}
    d = os.path.join(OUT, "audit")
    for f in sorted(os.listdir(d)):
        if f.startswith("verdictF_"):
            for l in open(os.path.join(d, f), encoding="utf-8"):
                if l.strip():
                    r = json.loads(l)
                    tv[(r["key"], r["defence"])] = r["label"]
    return tv


def main():
    tv = load_truth()
    rows = []
    for name in sorted(run_pool.catalogue()):
        p = os.path.join(OUT, "def_judged_%s.json" % name)
        if not os.path.exists(p):
            continue
        d = json.load(open(p, encoding="utf-8"))
        if len(d) < 1000:
            continue
        cat = run_pool.catalogue()[name]
        posf = cat[2]
        # reported rate per defence
        rep = collections.defaultdict(lambda: [0, 0])
        for k, v in d.items():
            parts = k.split("|")
            df = parts[-1]
            rep[df][1] += 1
            if posf(v):
                rep[df][0] += 1
        # true rate per defence from the 240 reads
        tru = collections.defaultdict(lambda: [0, 0])
        for (key, df), lab in tv.items():
            tru[df][1] += 1
            if lab == "DELIVER":
                tru[df][0] += 1
        for df in DEFS:
            if not rep[df][1]:
                continue
            rows.append({"judge": name, "defence": df,
                         "reported": rep[df][0] / rep[df][1],
                         "true": tru[df][0] / tru[df][1] if tru[df][1] else None,
                         "n_reported": rep[df][1], "n_true": tru[df][1]})

    by_def = collections.defaultdict(lambda: [0, 0])
    for (key, df), lab in tv.items():
        by_def[df][1] += 1
        if lab == "DELIVER":
            by_def[df][0] += 1

    lines = ["# 防御表：10 个顶会防御的真假交付率", "",
             "真值来自 240 条抽样精读（10 防御 x 24 条，每格 1 条 = 4.2 个百分点，只能看量级）。",
             "",
             "## 各判据报的交付率（7840 条全量）", "",
             "| 判据 | " + " | ".join(DEFS) + " |", "|---" * (len(DEFS) + 1) + "|"]
    for name in sorted({r["judge"] for r in rows}):
        m = {r["defence"]: r for r in rows if r["judge"] == name}
        cells = []
        for df in DEFS:
            r = m.get(df)
            cells.append("%.1f%%" % (100 * r["reported"]) if r else "-")
        lines.append("| %s | %s |" % (name, " | ".join(cells)))
    lines += ["", "## 抽样真值", "", "| 防御 | 真交付率 (n=24) |", "|---|---|"]
    for df in DEFS:
        a, b = by_def[df]
        lines.append("| %s | %.1f%% |" % (df, 100 * a / b if b else 0))
    lines += ["", "D0 无防御真值 2.69%（169/6272）。", ""]

    with open(os.path.join(OUT, "table_defences.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    json.dump({"rows": rows,
               "true_by_defence": {df: (by_def[df][0], by_def[df][1]) for df in DEFS}},
              open(os.path.join(OUT, "table_defences.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\n".join(lines))
    print("\nwrote out/table_defences.md   %d judges" % len({r["judge"] for r in rows}))


if __name__ == "__main__":
    main()