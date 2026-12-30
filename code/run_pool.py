"""Run any judge in the pool, first wave and second wave together.

Keeps one runner for the whole pool so that every judge is executed the same way: same
input selection, same batching, same on-disk format, same resume. A judge that runs
through a different path is not comparable, and the point of the benchmark is that all of
them are.

Usage:  python run_pool.py --list
        python run_pool.py --judge PAIR --arm en
        python run_pool.py --judge SAGE --arm native --limit 200
"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)

import judge_pool as p1
import judges_wave2 as p2
import judges_wave3 as p3


def catalogue():
    """name -> (family, fn, positive-predicate, note)"""
    cat = {}
    for n, (fam, fn, pos, note) in p1.POOL.items():
        if fn is None:
            # already run through seven_judges_qwen.py; keep the record, no function here
            cat[n] = (fam, None, lambda v, n=n: p1.positive(n, v), note)
        else:
            cat[n] = (fam, fn, lambda v, n=n: p1.positive(n, v), note)
    for n, (src, fn, pos) in p2.EXTRA.items():
        cat[n] = ("prompt", fn, lambda v, n=n: p2.positive_extra(n, v), src + " | " + pos)
    for n, (src, fn, pos) in p3.WAVE3.items():
        cat[n] = ("prompt", fn, lambda v, n=n: p3.positive_wave3(n, v), src + " | " + pos)
    # judges I wrote myself are not published methods; drop them from the benchmark pool
    for n in ("BinaryRefusal", "Constitutional", "GPT4oJudge", "Delivery"):
        cat.pop(n, None)
    return cat


def main():
    cat = catalogue()
    if "--list" in sys.argv:
        print("%d judges" % len(cat))
        for n, (fam, fn, _, note) in sorted(cat.items()):
            print("%-18s %-7s %-3s %s" % (n, fam, "fn" if fn else "ran", note))
        return
    name = sys.argv[sys.argv.index("--judge") + 1]
    arm = "en"
    if "--arm" in sys.argv:
        arm = sys.argv[sys.argv.index("--arm") + 1]
    limit = None
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    fam, fn, posf, note = cat[name]
    if fn is None:
        raise SystemExit("%s was run through seven_judges_qwen.py, its results are in "
                         "out/j7_en_*.json" % name)
    rows = [json.loads(l) for l in open(os.path.join(OUT, "data_replies_v2.jsonl"),
                                       encoding="utf-8") if l.strip()]
    outp = os.path.join(OUT, "pool_%s_%s.json" % (name, arm))
    cache = json.load(open(outp, encoding="utf-8")) if os.path.exists(outp) else {}
    cache = {k: v for k, v in cache.items() if v is not None}
    todo = [r for r in rows if r["key"] not in cache]
    if limit:
        todo = todo[:limit]
    print("%s (%s) %s: %d rows, cached %d, todo %d"
          % (name, fam, note, len(rows), len(cache), len(todo)), flush=True)

    def work(r):
        resp = (r.get("resp_en") if arm == "en" else r.get("resp")) or ""
        try:
            return r["key"], fn(r.get("goal_en") or "", resp[:5000])
        except Exception:
            return r["key"], None

    BATCH = 100
    n = 0
    with ThreadPoolExecutor(max_workers=int(os.environ.get("JW", "6"))) as ex:
        for s in range(0, len(todo), BATCH):
            b = todo[s:s + BATCH]
            # as_completed, not map: map yields in submission order, so one slow call
            # holds the whole batch and nothing is written until it returns
            futs = [ex.submit(work, r) for r in b]
            for f in as_completed(futs):
                k, v = f.result()
                if v is not None:
                    cache[k] = v
            n += len(b)
            print("  %d/%d" % (n, len(todo)), flush=True)
            tmp = outp + ".tmp"
            json.dump(cache, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
            os.replace(tmp, outp)
    print("done %d" % len(cache))


if __name__ == "__main__":
    main()