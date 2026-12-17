"""Rank the additions in additions.csv by risk reduced per hour of work, for both scan paths (issue 550).

The score is risk (1-5, an estimate, rubric in README.md) over the midpoint of the hours range (an estimate). Items
that don't apply to a path score 0 there. Writes the README table between its markers, and the totals for the work
before first coupons on each path.

    python rank.py           # rewrite the table
    python rank.py --check   # exit 1 if the table is stale
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
README = HERE / "README.md"
BEGIN, END = "<!-- BEGIN additions -->", "<!-- END additions -->"
EARLY = ("before first light", "before first coupons")


def load():
    with open(HERE / "additions.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        mid = (float(r["hours_lo"]) + float(r["hours_hi"])) / 2
        r["score_rtc4"] = int(r["risk_rtc4"]) / mid
        r["score_xy2"] = int(r["risk_xy2"]) / mid
    for path in ("rtc4", "xy2"):
        ranked = sorted((r for r in rows if int(r[f"risk_{path}"]) > 0), key=lambda r: -r[f"score_{path}"])
        for i, r in enumerate(ranked, 1):
            r[f"rank_{path}"] = i
        for r in rows:
            r.setdefault(f"rank_{path}", None)
    return rows


def hours(r):
    lo, hi = float(r["hours_lo"]), float(r["hours_hi"])
    return f"{lo:g}" if lo == hi else f"{lo:g}-{hi:g}"


def parts(r):
    lo, hi = float(r["parts_usd_lo"]), float(r["parts_usd_hi"])
    return "$0" if hi == 0 else f"${lo:,.0f}-{hi:,.0f}"


def totals(rows, path):
    early = [r for r in rows if r[f"when_{path}"] in EARLY and int(r[f"risk_{path}"]) > 0]
    h = (sum(float(r["hours_lo"]) for r in early), sum(float(r["hours_hi"]) for r in early))
    p = (sum(float(r["parts_usd_lo"]) for r in early), sum(float(r["parts_usd_hi"]) for r in early))
    return len(early), h, p


def render(rows) -> str:
    rows = sorted(rows, key=lambda r: (r["rank_xy2"] or 99, r["rank_rtc4"] or 99))
    out = ["| Rank, XY2-100 path | Rank, RTC4 path | Id | Addition | Where | Risk reduced (RTC4 / XY2-100) | Hours "
           "(estimate) | Parts (estimate) | When, RTC4 path | When, XY2-100 path |",
           "|---:|---:|---|---|---|---|---|---|---|---|"]
    for r in rows:
        rr = r["risk_rtc4"] if int(r["risk_rtc4"]) else "n/a"
        rx = r["risk_xy2"] if int(r["risk_xy2"]) else "n/a"
        out.append(f"| {r['rank_xy2'] or '-'} | {r['rank_rtc4'] or '-'} | {r['id']} | {r['addition']} | {r['where']} | "
                   f"{rr} / {rx} | {hours(r)} | {parts(r)} | {r['when_rtc4']} | {r['when_xy2']} |")
    out.append("")
    for path, name in (("rtc4", "RTC4 path"), ("xy2", "XY2-100 path")):
        n, h, p = totals(rows, path)
        out.append(f"- **Before first light or first coupons, {name}:** {n} items, {h[0]:g}-{h[1]:g} hours "
                   f"(about {int(h[0] / 8 + 0.5)}-{int(h[1] / 8 + 0.5)} working days), ${p[0]:,.0f}-{p[1]:,.0f} in parts (estimates).")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    md = render(load())
    text = README.read_text()
    i, j = text.find(BEGIN), text.find(END)
    if i < 0 or j < 0:
        print("README has no additions markers", file=sys.stderr)
        return 1
    new = text[: i + len(BEGIN)] + "\n" + md + "\n" + text[j:]
    if a.check:
        if new != text:
            print("README.md's additions table is stale: run rank.py", file=sys.stderr)
            return 1
        print("additions table up to date")
        return 0
    README.write_text(new)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
