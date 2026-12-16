"""Sum controls-cost.csv into the cost of safety controls per DED route (issue 469).

    /tmp/venv312/bin/python custom-ded/safety/cost_rollup.py     # writes out/cost_rollup.md

Each line of controls-cost.csv lists the routes it applies to ("all" = every route). Low and high totals are summed
as given; the low end assumes CB 154's glovebox, vacuum and extinguisher can be shared.
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent

ROUTES = {
    # name: (route codes it takes, item ids it leaves out)
    "IR laser powder DED, gantry in a Class 1 argon enclosure": ({"L-G"}, {"LZ-07"}),
    "Blue (or green) laser powder DED, gantry in a Class 1 argon enclosure": ({"L-G"}, {"LZ-06"}),
    "Laser powder DED head on the UR12e, walk-in Class 1 cell": ({"L-C"}, {"LZ-07"}),
    "Arc wire DED (TIG or CMT), gantry in a ventilated enclosure": ({"A-G"}, set()),
    "Arc wire DED (CMT) on the UR12e, screened cell": ({"A-C"}, set()),
    "PTA powder DED, gantry in a ventilated enclosure": ({"A-G", "PTA"}, set()),
}


FACILITY = {"AP-01", "GS-03", "AR-06"}      # approval, exhaust duct, welding circuit: Facilities and Fire Marshal work


def rollup() -> list[tuple[str, float, float, float, float, list[str]]]:
    rows = list(csv.DictReader(open(HERE / "controls-cost.csv", newline="")))
    out = []
    for name, (codes, skip) in ROUTES.items():
        lo = hi = flo = fhi = 0.0
        ids = []
        for r in rows:
            rc = {c.strip() for c in r["routes"].split(",")}
            if r["id"] in skip or not (rc & codes or "all" in rc):
                continue
            lo += float(r["total_low_usd"])
            hi += float(r["total_high_usd"])
            if r["id"] in FACILITY:
                flo += float(r["total_low_usd"])
                fhi += float(r["total_high_usd"])
            ids.append(r["id"])
        out.append((name, lo, hi, flo, fhi, ids))
    return out


def r500(x: float) -> str:
    return f"${round(x / 500) * 500:,.0f}"


def main() -> None:
    lines = ["# Cost of safety controls per route (from controls-cost.csv)\n",
             "| Route | Equipment, low-high | Facility and approval (AP-01, GS-03, AR-06), low-high | Total, low-high "
             "| Lines |", "|---|---|---|---|---|"]
    for name, lo, hi, flo, fhi, ids in rollup():
        lines.append(f"| {name} | {r500(lo - flo)}-{r500(hi - fhi)} | {r500(flo)}-{r500(fhi)} | "
                     f"{r500(lo)}-{r500(hi)} | {', '.join(ids)} |")
    lines.append("")
    lines.append("Rounded to the nearest $500. Low assumes the room's glovebox, vacuum and Class D extinguisher are "
                 "shared; high buys them. Approval (field evaluation) is included as AP-01.")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "cost_rollup.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
