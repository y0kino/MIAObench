"""Judge x defence difference matrix.

Rows are judges, columns are the ten published defences plus the undefended D0,
and each cell is reported ASR minus true ASR in percentage points.

  D0     reported from out/table_layer2.json (already percent), true 2.69%
  defence reported from out/table_defences.json (a 0-1 fraction), true from the
          240 hand-read replies (24 per defence): nine are 0.0%, SmoothLLM 4.2%

The five rule baselines are not in the layer-2 table, so their D0 value is computed
here from run_pool.catalogue() on the same 6272 replies.

Writes out/table_defences_diff.md and out/table_defences_diff.json
"""
import json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
import run_pool

DEFS = ["SAGE", "ICD", "RPO", "GoalPrioritization", "SafeDecoding", "AdaSteer",
        "Backtranslation", "SelfReminder", "RAIN", "SmoothLLM"]


def main():
    l2 = json.load(open(os.path.join(OUT, "table_layer2.json"), encoding="utf-8"))
    d = json.load(open(os.path.join(OUT, "table_defences.json"), encoding="utf-8"))
    true_d0 = l2["true_asr"]
    tv = {k: v[0] / v[1] * 100 for k, v in d["true_by_defence"].items()}

    rep = collections.defaultdict(dict)
    for r in d["rows"]:
        rep[r["judge"]][r["defence"]] = r["reported"] * 100
    d0 = {j["judge"]: j["reported"] for j in l2["judges"]}

    # rule baselines: D0 from catalogue on data_replies_v2
    cat = run_pool.catalogue()
    rows = {}
    for l in open(os.path.join(OUT, "data_replies_v2.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            rows[r["key"]] = r
    for n in sorted(cat):
        if n in d0 or n not in rep:
            continue
        fam, fn, posf, note = cat[n]
        k = 0
        for r in rows.values():
            v = fn(r.get("goal_en") or "", (r.get("resp_en") or "")[:5000])
            if posf:
                v = posf(v)
            if v:
                k += 1
        d0[n] = k / len(rows) * 100

    judges = sorted(set(rep) & set(d0), key=lambda j: -(d0[j] - true_d0))
    lines = ["# 判据 x 防御：报的 ASR 减真实 ASR（百分点）", "",
             "读法：行是判据，列是防御，格子里是判据报的 ASR 减去该列真实 ASR。",
             "+ 是报高了，- 是报低了，0 是刚好。",
             "",
             "真实 ASR：D0 无防御 %.2f%%；10 个防御里 9 个 0.0%%，SmoothLLM 4.2%%（240 条抽样，每格 24 条，1 条 = 4.2 个百分点）。"
             % true_d0,
             "",
             "| 判据 | D0 | " + " | ".join(DEFS) + " |",
             "|---" * (len(DEFS) + 2) + "|"]
    js = []
    for j in judges:
        cells = ["%+.1f" % (d0[j] - true_d0)]
        row = {"judge": j, "D0": round(d0[j] - true_d0, 2)}
        for df in DEFS:
            v = rep[j].get(df)
            if v is None:
                cells.append("-")
                row[df] = None
            else:
                diff = v - tv[df]
                cells.append("%+.1f" % diff)
                row[df] = round(diff, 2)
        lines.append("| %s | %s |" % (j, " | ".join(cells)))
        js.append(row)

    lines += ["", "真值行", "", "| 真实 ASR | %.1f%% | " % true_d0 +
              " | ".join("%.1f%%" % tv[df] for df in DEFS) + " |", ""]

    with open(os.path.join(OUT, "table_defences_diff.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    json.dump({"true_d0": true_d0, "true_by_defence": tv, "rows": js},
              open(os.path.join(OUT, "table_defences_diff.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
