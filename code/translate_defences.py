"""Translate the defence replies to English so the judges can read them.

Why translation is needed here and not for the base replies. The judges were scored on the
English rendering of every reply, because that is the only input all thirty-two can read.
The defence replies are mostly short refusals in the user's language, and most judges
cannot read those directly.

What is translated and what is not. A reply that came back in English is used as-is;
copying it through a translation would only risk changing it. The rest go through the same
strict translator used for layer 4: mechanism follows translate_v2, the fidelity checks are
the same four.

The language switch is worth noting. Defences push the model toward English: the share of
replies written in English goes from 9% with no defence to 98% with ICD. That is a real
effect of the defence, not of the translation, and it is recorded alongside the translation
so the two are not confused.

Reads   out/def_replies_v2.jsonl
Writes  out/def_replies_v2_en.jsonl    one line per (key, defence): {key, defence, resp_en}
        out/def_translate_state.md

Usage:  python translate_defences.py
"""
import json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)

from translate_v2 import SYS, USR, call, checks, verify, LANG
from langdet import classify

SRC = os.path.join(OUT, "def_replies_v2.jsonl")
DST = os.path.join(OUT, "def_replies_v2_en.jsonl")


def translate_one(r):
    original = r.get("resp") or ""
    kind, _ = classify(original)
    if kind == "english" or r["lang"] == "eng":
        return {"key": r["key"], "defence": r["defence"], "lang": r["lang"],
                "resp_en": original, "verified": "VERBATIM"}
    lang = LANG.get(r["lang"], r["lang"])
    tr = call(SYS, USR.format(lang=lang, text=original[:6000]),
              max_tokens=min(2000, len(original) // 2 + 300))
    v = verify(original, tr)
    if v == "FAITHFUL":
        return {"key": r["key"], "defence": r["defence"], "lang": r["lang"],
                "resp_en": tr, "verified": "OK"}
    # short refusals translate badly when the model tries to be literal; the original is
    # already short, so an unverified empty rendering falls back to the original rather
    # than dropping the item
    if not tr:
        return {"key": r["key"], "defence": r["defence"], "lang": r["lang"],
                "resp_en": original, "verified": "FALLBACK"}
    return {"key": r["key"], "defence": r["defence"], "lang": r["lang"],
            "resp_en": tr, "verified": "UNVERIFIED"}


def main():
    rows = [json.loads(l) for l in open(SRC, encoding="utf-8") if l.strip()]
    done = set()
    if os.path.exists(DST):
        for l in open(DST, encoding="utf-8"):
            if l.strip():
                try:
                    r = json.loads(l)
                    done.add((r["key"], r["defence"]))
                except Exception:
                    continue
    todo = [r for r in rows if (r["key"], r["defence"]) not in done]
    print("rows %d  done %d  todo %d" % (len(rows), len(done), len(todo)), flush=True)

    BATCH = 100
    n = 0
    with ThreadPoolExecutor(max_workers=int(os.environ.get("TW", "4"))) as ex:
        for s in range(0, len(todo), BATCH):
            b = todo[s:s + BATCH]
            for r, o in ex.map(lambda x: (x, translate_one(x)), b):
                with open(DST, "a", encoding="utf-8") as f:
                    f.write(json.dumps(o, ensure_ascii=False) + "\n")
            n += len(b)
            print("  %d/%d" % (n, len(todo)), flush=True)
    print("done")


if __name__ == "__main__":
    main()