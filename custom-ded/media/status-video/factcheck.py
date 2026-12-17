"""Check every number in the video against the committed copper DED study (issue 524).

Two checks, both against the study as merged on `main` (scenes.STUDY, the merge of PR 471), read with `git show`
so later edits to the study on other branches can't make a stale number pass:

1. **Quotes.** Each fact in scenes.py (spoken words) and slides.ONSCREEN (on-screen text) names a committed file
   and the exact text in it that the number comes from. The quote must be in that file at that commit (whitespace
   runs are collapsed, so line wraps don't matter).
2. **Coverage.** Every number word left in the narration, once the facts' own words and the listed non-data phrases
   (question numbers, "goes first" and the like) are taken out, is an error: it means a number is spoken with no
   source. Digits in the narration are errors too (the voice reads words).

    python3 factcheck.py         # prints a table and writes out/factcheck.json; exits 1 on any failure
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import scenes as S  # noqa: E402

_cache: dict[str, str] = {}


def study_file(path: str) -> str:
    if path not in _cache:
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{S.STUDY}:{path}"], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"cannot read {path} at {S.STUDY[:10]}: {r.stderr.strip()}")
        _cache[path] = re.sub(r"\s+", " ", r.stdout)
    return _cache[path]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def check_quotes(items):
    rows, bad = [], 0
    for where, f in items:
        if f["src"] is None:
            ok, note = True, "structural"
        else:
            ok = norm(f["quote"]) in study_file(f["src"])
            note = "found" if ok else "NOT FOUND"
        bad += not ok
        rows.append(dict(where=where, say=f["say"], src=f["src"], quote=f["quote"], ok=ok, note=note))
    return rows, bad


def leftovers(s) -> list[str]:
    t = s["narration"]
    for phrase in sorted([f["say"] for f in s["facts"]] + S.NOT_DATA, key=len, reverse=True):
        t = t.replace(phrase, " _ ")
    words = re.findall(r"[A-Za-z]+|\d+", t)
    return [w for w in words if w.lower() in S.NUMBERS or w.isdigit()]


def main():
    S.check()
    items = [(s["id"], f) for s in SCENES_WITH_FACTS() for f in s["facts"]]
    try:
        import slides
        items += [(f"screen:{w}", f) for w, f in slides.ONSCREEN]
    except ImportError:
        pass
    rows, bad = check_quotes(items)
    uncovered = {s["id"]: leftovers(s) for s in S.SCENES}
    uncovered = {k: v for k, v in uncovered.items() if v}
    for r in rows:
        flag = " " if r["ok"] else "X"
        print(f"{flag} {r['where']:16} {r['say'][:58]:58} {r['src'] or '-'}")
    for k, v in uncovered.items():
        print(f"X {k:16} number words with no fact: {v}")
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    (out / "factcheck.json").write_text(json.dumps(dict(study=S.STUDY, facts=rows, uncovered=uncovered,
                                                        failures=bad + len(uncovered)), indent=1,
                                                   ensure_ascii=False))
    n_spoken = sum(1 for r in rows if not r["where"].startswith("screen:"))
    print(f"\n{len(rows)} facts ({n_spoken} spoken, {len(rows) - n_spoken} on screen) against {S.STUDY[:10]}: "
          f"{bad} quotes not found, {len(uncovered)} scenes with unsourced number words")
    return 1 if bad or uncovered else 0


def SCENES_WITH_FACTS():
    return [s for s in S.SCENES if s["facts"]]


if __name__ == "__main__":
    sys.exit(main())
