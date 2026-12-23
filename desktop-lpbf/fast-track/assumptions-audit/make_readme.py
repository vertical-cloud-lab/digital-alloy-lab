"""Write the README's generated tables from assumptions.csv (issue 560).

    python check_register.py && python make_readme.py

Fills three blocks in README.md, between their BEGIN and END markers:
- `ranked`: every high-consequence row that isn't settled (status other than confirmed, or confidence L), sorted by
  confidence (L first), then status (mismatch, inconsistent, stale, unverified, bounded), with its flip threshold;
- `inconsistent`: every row whose value is used differently in two places, with the check note that names both;
- `solid`: rows confirmed against their source, plus bounded rows of medium or high confidence that an independent
  recompute agreed with ("agree" tag from recompute/comparison.csv).
The prose around them is hand-written; the ranking within the top risks is the audit's judgment, not this sort.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATUS_ORDER = ["mismatch", "inconsistent", "stale", "unverified", "bounded", "confirmed"]


def cell(s: str, n: int) -> str:
    s = " ".join(s.split()).replace("|", "/")
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def block(text: str, name: str, body: list[str]) -> str:
    pat = re.compile(rf"<!-- BEGIN {name}(?: \(written by make_readme\.py\))? -->.*?<!-- END {name} -->", re.S)
    new = f"<!-- BEGIN {name} (written by make_readme.py) -->\n" + "\n".join(body) + f"\n<!-- END {name} -->"
    if not pat.search(text):
        raise SystemExit(f"README.md has no {name} block")
    return pat.sub(lambda _m: new, text)


def main() -> None:
    rows = list(csv.DictReader(open(HERE / "assumptions.csv", newline="", encoding="utf-8")))
    conf = {"L": 0, "M": 1, "H": 2}

    ranked = [r for r in rows if r["consequence"] == "H" and (r["check_status"] != "confirmed" or r["confidence"] == "L")]
    ranked.sort(key=lambda r: (conf[r["confidence"]], STATUS_ORDER.index(r["check_status"]), r["id"]))
    t1 = [f"{len(ranked)} rows.", "", "| id | assumption | value | status, confidence | flips if |", "|---|---|---|---|---|"]
    for r in ranked:
        t1.append(f"| {r['id']} | {cell(r['assumption'], 70)} | {cell(r['value'] + ' ' + r['units'], 60)} | "
                  f"{r['check_status']}, {r['confidence']} | {cell(r['flip_threshold'], 170)} |")

    inc = sorted((r for r in rows if r["check_status"] == "inconsistent"),
                 key=lambda r: ({"H": 0, "M": 1, "L": 2}[r["consequence"]], r["id"]))
    t2 = [f"{len(inc)} rows.", "", "| id | consequence | assumption | value used here | the other value(s), from the check |",
          "|---|---|---|---|---|"]
    for r in inc:
        note = re.sub(r"\[(C\d\d|fold|read) [^\]]*\]", "", r["check_notes"])
        t2.append(f"| {r['id']} | {r['consequence']} | {cell(r['assumption'], 60)} | {cell(r['value'], 45)} | "
                  f"{cell(note, 230)} |")

    solid = [r for r in rows if r["check_status"] == "confirmed" or
             (r["check_status"] == "bounded" and r["confidence"] in ("M", "H") and re.search(r"\[C\d\d R\w+ agree", r["check_notes"]))]
    solid.sort(key=lambda r: ({"H": 0, "M": 1, "L": 2}[r["consequence"]], r["id"]))
    t3 = [f"{len(solid)} rows.", "", "| id | consequence | assumption | value | how it was checked |", "|---|---|---|---|---|"]
    for r in solid:
        tags = re.findall(r"\[(C\d\d) (R\w+) agree", r["check_notes"])
        how = r["check_status"] + (" against its source" if r["check_status"] == "confirmed" else "")
        if tags:
            how += "; recompute agrees (" + ", ".join(f"{c} {rc}" for c, rc in tags[:3]) + ")"
        t3.append(f"| {r['id']} | {r['consequence']} | {cell(r['assumption'], 70)} | {cell(r['value'] + ' ' + r['units'], 55)} | {how} |")

    readme = HERE / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = block(text, "ranked", t1)
    text = block(text, "inconsistent", t2)
    text = block(text, "solid", t3)
    readme.write_text(text, encoding="utf-8")
    print(f"ranked {len(ranked)}, inconsistent {len(inc)}, solid {len(solid)}")


if __name__ == "__main__":
    main()
