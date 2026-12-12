"""New 2D gas-sheet cases for the once-through fixes (issue 426, step 3), on PR 397's case generator.

PR 397 (desktop-lpbf/pareto/gas-cfd/) answers most of step 3 already: its recipes, their 3D mesh studies, and a 2D
tolerance study in which the sheet over the plate moves one for one with the flow. What it didn't run:
  - a thinner slot at less argon (its 2D tolerance case 'h-0.5' only shows that 0.5 mm less slot at the same flow
    speeds the sheet up 6 %);
  - one bar at a time: its OPT_BAR1 ran the T3's nozzle at the full 100 L/min over a single bar;
  - a bar along the flow, so the slot can be as narrow as the bar.
This script runs them as 2D center-plane cases on the medium mesh, exactly as PR 397's sweep and tolerance study
(gcfd.py's 2d mode, simpleFoam, k-omega SST, 1500 iterations, the last 500 averaged), and reads them against PR 397's
own 2D base case (out/cases/tol_T3_base.json). As there, 2D is for comparing designs; the 3D cases read the peak shear
12-15 % higher.

    /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/argon/cfd_fixes.py run      # Docker, 4 at a time, ~10 min
    /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/argon/cfd_fixes.py run3d    # two 3D coarse cases, ~10 min
    /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/argon/cfd_fixes.py table    # out/argon/cfd/fixes.{csv,md}

Case JSONs go to analysis/out/argon/cfd/cases/ (not into PR 397's folder); scratch cases to /tmp/gcfd_argon.
"""
from __future__ import annotations

import csv
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
GCFD = FT.parent / "pareto" / "gas-cfd"
OUT = FT / "analysis" / "out" / "argon" / "cfd"
os.environ.setdefault("GCFD_SCR", "/tmp/gcfd_argon")
sys.path.insert(0, str(GCFD))
import batch  # noqa: E402  (PR 397's runner)
import families as F  # noqa: E402

batch.OUT = OUT / "cases"

# PR 397's T3 recipe (tolerance.py BASE["T3"]): a 128 x 5 slot on the deck, 15 mm before the plate, 100 L/min.
RECIPE = dict(w=128.0, h=5.0, z0=0.0, theta=0.0, gap=15.0, lpm=100.0, tu=0.05, col_z1=10.6, col_gap=11.0, col_z0=0.6)
# A single bar along the flow: the plate 21 mm wide and 112 long in the flow, one 13 x 104 blank; the slot 8 mm wider
# than the plate, as PR 397's convention (families.SLOT_W). In 2D only the flow per mm of slot matters.
F.PLATES["BAR1L"] = dict(plate=dict(shape="rect", w=21.0, l=112.0), build=dict(kind="rects", rects=[[-6.5, 6.5, -52, 52]]))
F.PLATE_W["BAR1L"] = 21.0
F.SLOT_W["BAR1L"] = 29.0

CASES = []          # (name, plate, what, changes to RECIPE)
for q in (80.0, 88.0):
    CASES.append((f"T3_h5_q{q:g}", "T3", f"the recipe at {q:g} L/min (the 2.0 m/s question)", dict(lpm=q)))
for h, qs in ((4.0, (90.0, 84.0)), (3.0, (80.0, 72.0, 64.0)), (2.0, (66.0, 58.0, 50.0))):
    for q in qs:
        CASES.append((f"T3_h{h:g}_q{q:g}", "T3", f"a {h:g} mm slot at {q:g} L/min", dict(h=h, lpm=q)))
for h, qs in ((5.0, (100.0, 75.0, 60.0)), (3.0, (60.0, 50.0, 42.0)), (2.0, (46.0, 38.0, 32.0))):
    for q in qs:
        CASES.append((f"BAR1_h{h:g}_q{q:g}", "BAR1", f"one bar across the flow, a {h:g} mm slot at {q:g} L/min",
                      dict(h=h, lpm=q)))
for h, qs in ((5.0, (22.7, 34.0, 45.3)), (8.0, (34.0, 45.3))):
    for q in qs:
        CASES.append((f"BAR1L_h{h:g}_q{q:g}", "BAR1L", f"one bar along the flow, a 29 x {h:g} mm slot at {q:g} L/min",
                      dict(w=29.0, h=h, lpm=q, col_z1=max(10.6, h + 5.6))))


# 3D checks (half chamber, coarse mesh, as PR 397's study.py coarse level: 600 iterations, the last 250 averaged): a
# 29 mm slot spreads sideways over the bar's 112 mm, which 2D can't show.
CASES_3D = [
    ("BAR1L3D_w29_h8_q45.3", "BAR1L", "one bar along the flow, 29 x 8 mm slot, 45.3 L/min, 3D coarse",
     dict(w=29.0, h=8.0, lpm=45.3, col_z1=13.6)),
    ("BAR1L3D_w40_h8_q60", "BAR1L", "one bar along the flow, 40 x 8 mm slot, 60 L/min, 3D coarse",
     dict(w=40.0, h=8.0, lpm=60.0, col_z1=13.6)),
]


NOTES = """# Once-through fixes: new gas-sheet cases (issue 426, step 3)

Written by `cfd_fixes.py table`. 2D center-plane cases on PR 397's medium mesh (1500 iterations, the last 500
averaged) unless the case name says 3D (half chamber, coarse mesh, 600 iterations, the last 250 averaged). The first
row is PR 397's own 2D base case. Speeds are the mean and slowest point of the sheet 3 mm over the plate; the target
is 2.5 m/s. PR 397 holds the plate's peak shear under 0.118 Pa, where 63 µm powder lifts; 3D reads it 12-15 %
above 2D.

Convergence: the slot-only cases end with a pressure residual near 3e-4. The cases with a bar end at 0.01-0.05: the
residual falls to about 0.005 by iteration 300 and then climbs to a plateau, because the wake behind the bar sheds.
Their numbers are averages over that plateau. As a check, the 2D bar case at 100 L/min (BAR1_h5_q100: 2.652 / 2.583
m/s, 0.080 Pa) matches PR 397's converged 3D medium-mesh run of the same case (OPT_BAR1: 2.652 / 2.592 m/s, 0.081 Pa,
444k cells).

The two 3D cases (a bar along the flow) end at a pressure residual of 0.008 on the coarse mesh only. The 29 x 8 mm slot
at 45.3 L/min reads 3.25 / 2.74 m/s and 0.112 Pa in 3D against 3.18 / 2.55 m/s and 0.107 Pa in 2D, so the narrow
sheet doesn't spread or fade much over the bar's 112 mm. PR 397's meshes raised the plate's peak 3-5 % from coarse to
fine, so both 3D cases sit at 0.11-0.12 Pa at their run flows: at the lift threshold, with no margin.

"""


def spec_of(plate, change, mode="2d"):
    a = dict(RECIPE, **change)
    if mode == "3d":
        return F.spec("SLOT", plate, mode="3d", iters=600, avg=250, **a)
    return F.spec("SLOT", plate, mode="2d", iters=1500, avg=500, **a)


def run3d():
    batch.run_cases([(n, spec_of(p, c, "3d"), "coarse", dict(np_=2, mem="3g")) for n, p, _, c in CASES_3D], workers=2)


def run(workers=4):
    batch.run_cases([(n, spec_of(p, c), "medium") for n, p, _, c in CASES], workers=workers)


def row(name, plate, what, m):
    if "error" in m:
        return dict(case=name, plate=plate, what=what, error=m["error"][:120])
    s, t = m["spec"], m["shear"]["plate"]
    sh = m["sheet"]["z3"]
    return dict(case=name, plate=plate, what=what, slot_h_mm=s["noz"]["h"], slot_w_mm=s["noz"]["w"],
                argon_L_min=s["noz"]["lpm"], exit_m_s=round(s["noz"]["lpm"] / 60000 / (s["noz"]["w"] * s["noz"]["h"] * 1e-6), 2),
                sheet_mean_3mm_m_s=round(sh["mean"], 3), sheet_min_3mm_m_s=round(sh["min"], 3),
                share_ge_2p5_pct=round(100 * sh["share_ge_2p5"], 1),
                tau_max_plate_Pa=round(t["max"], 4), tau_mean_plate_Pa=round(t["mean"], 4),
                fume_caught_pct=round(100 * m["fume"]["caught"], 1),
                exit_total_Pa=round(m["pressure"].get("inlet_total_Pa", float("nan")), 1), cells=m.get("cells"),
                p_residual=m.get("p_residual_last"))


def table():
    rows = []
    base = json.loads((GCFD / "out" / "cases" / "tol_T3_base.json").read_text())
    rows.append(row("tol_T3_base (PR 397)", "T3", "PR 397's 2D base: the recipe at 100 L/min", base))
    for n, p, what, c in CASES + CASES_3D:
        js = batch.OUT / f"{n}.json"
        if js.exists():
            rows.append(row(n, p, what, json.loads(js.read_text())))
    OUT.mkdir(parents=True, exist_ok=True)
    cols = list(rows[0])
    with open(OUT / "fixes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    md = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    md += ["| " + " | ".join(str(r.get(c, "")) for c in cols) + " |" for r in rows]
    (OUT / "fixes.md").write_text(NOTES + "\n".join(md) + "\n")
    print("\n".join(md))
    return rows


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "table"
    if cmd == "run":
        run()
    elif cmd == "run3d":
        run3d()
    table()
