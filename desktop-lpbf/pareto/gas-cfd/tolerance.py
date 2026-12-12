"""Tolerances of the two recommended slots (issue 389): the sweep's best on the T3 (OPT_T3) and its recipe on the
Ø40 (OPT_D40), each moved one factor at a time by what a bought or outsourced part, or its set-up, might be off by.

  python tolerance.py            # 2D center-plane cases on the medium mesh (as the sweep's), 4 at a time
                                 # -> out/cases/tol_*.json and out/tolerance.csv

2D, like the sweep: read the changes against each plate's own 2D base case, not as absolute numbers (the 3D studies
give those).
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batch  # noqa: E402
import families as F  # noqa: E402

BASE = {
    "T3": dict(w=128.0, h=5.0, z0=0.0, theta=0.0, gap=15.0, lpm=100.0, tu=0.05, col_z1=10.6, col_gap=11.0, col_z0=0.6),
    "D40": dict(w=55.0, h=5.0, z0=0.0, theta=0.0, gap=15.0, lpm=43.0, tu=0.05, col_z1=10.6, col_gap=11.0, col_z0=0.6),
}
# (tag, what changes, the change): one factor at a time
VARIANTS = [
    ("base", "as drawn", {}),
    ("lpm-10", "argon flow 10 % low (regulator or flowmeter)", {"lpm": 0.9}),
    ("lpm+10", "argon flow 10 % high", {"lpm": 1.1}),
    ("z0+0.5", "the slot's floor 0.5 mm above the deck", {"z0": 0.5}),
    ("z0+1.0", "the slot's floor 1.0 mm above the deck", {"z0": 1.0}),
    ("gap-3", "the exit 3 mm nearer the plate (12 mm)", {"gap": -3.0}),
    ("gap+3", "the exit 3 mm further from the plate (18 mm)", {"gap": 3.0}),
    ("h-0.5", "the slot 0.5 mm shorter (4.5 mm), the same flow", {"h": -0.5}),
    ("h+0.5", "the slot 0.5 mm taller (5.5 mm), the same flow", {"h": 0.5}),
    ("theta3", "the nozzle tilted 3 degrees down", {"theta": 3.0}),
]


def variant_spec(plate: str, change: dict) -> dict:
    a = dict(BASE[plate])
    for k, v in change.items():
        a[k] = a[k] * v if k == "lpm" else a[k] + v
    return F.spec("SLOT", plate, mode="2d", iters=1500, avg=500, **a)


def repost(name: str):
    """Re-read a solved case whose post-processing failed (the case directory is kept under batch.SCR)."""
    import gpost
    js = batch.OUT / f"{name}.json"
    m0 = json.loads(js.read_text())
    if "error" not in m0 or not (batch.SCR / name).exists():
        return
    m = gpost.metrics(batch.SCR / name, spatter=False)
    m.update(name=name, clock_solve_s=m0.get("clock_solve_s"), clock_post_s=m0.get("clock_post_s"), cells=m0.get("cells"))
    js.write_text(json.dumps(m, indent=1))


def main(workers=4):
    items = [(f"tol_{plate}_{tag}", variant_spec(plate, ch), "medium") for plate in BASE for tag, _, ch in VARIANTS]
    batch.run_cases(items, workers=workers)
    for name, _, _ in items:
        repost(name)
    rows = []
    for plate in BASE:
        base = json.loads((batch.OUT / f"tol_{plate}_base.json").read_text())
        for tag, what, _ in VARIANTS:
            m = json.loads((batch.OUT / f"tol_{plate}_{tag}.json").read_text())
            if "error" in m:
                rows.append(dict(plate=plate, variant=tag, change=what, error=m["error"][:200]))
                continue
            sh, sp = m["sheet"]["z3"], m["shear"]["plate"]
            rows.append(dict(
                plate=plate, variant=tag, change=what,
                sheet_mean_3mm_m_s=round(sh["mean"], 3), sheet_min_3mm_m_s=round(sh["min"], 3),
                share_plate_ge_2p5_pct=round(100 * sh["share_ge_2p5"], 1),
                tau_max_plate_Pa=round(sp["max"], 4),
                tau_max_change_pct=round(100 * (sp["max"] / base["shear"]["plate"]["max"] - 1), 1),
                tau_max_deck_from_2mm_Pa=round(m["shear"].get("gap_upstream_2mm", {}).get("max", float("nan")), 4),
                fume_caught_pct=round(100 * m["fume"]["caught"], 1),
                case=f"out/cases/tol_{plate}_{tag}.json"))
    out = HERE / "out" / "tolerance.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) + ["error"], extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(out)


if __name__ == "__main__":
    main()
