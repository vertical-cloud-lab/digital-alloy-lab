"""The ORC campaign for the coupled FT-1T3 chamber model: its case list (cases.csv) and its size in CPU-hours (sizing.md).

The cost model is measured on the GitHub runner. These are buoyantSimpleFoam runs of the heated half chamber in the
OpenCFD v2406 image, on two ranks:
  xcoarse  86,526 cells x 600 iterations in 94 s,
  coarse   201,814 cells x 800 iterations in 538 s (the runner shared with other jobs),
  medium   485,272 cells x 800 iterations in 1,303 s (the runner shared with two preCICE cases for most of it).
That is 3.6e-6 to 6.7e-6 core-seconds per cell-iteration. ORC's m8 Xeons are taken as 1.3x slower per core, and eight
ranks at 80 % parallel efficiency, so the sizing uses 8e-6 core-s per cell-iteration. A coupled preCICE case costs its
fluid run x 1.3 (the CalculiX bed is ~1 s a window; the coupling iterations add fluid work).

    python size_jobs.py            # writes cases.csv and sizing.md next to this file
"""
from __future__ import annotations

import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
COST = 8e-6            # core-s per cell-iteration on ORC (see above)
CELLS = {"medium": 485_272, "fine": 1_165_000, "xfine": 2_800_000}    # gcfd's ladder, x2.40 a step (measured coarse -> medium)
ITERS = {"medium": 800, "fine": 1000, "xfine": 1200}
MEM_GB = {"medium": 4, "fine": 8, "xfine": 16}
CORES = 8


def cases():
    rows = []
    # A. mesh ladder with the heated bed, for the GCI of the peak shear and the heat (the runner did xcoarse and coarse)
    for noz, lpm in (("REF", 86), ("OPT", 100)):
        for res in ("medium", "fine", "xfine"):
            rows.append(dict(group="A_mesh", case=f"{noz}{lpm}_200_{res}", nozzle=noz, lpm=lpm, tbed=200, res=res,
                             gravity=1, p0=101325, coupled="none"))
    # B. the sweep at the fine level: nozzle x flow x bed temperature (gravity on)
    for noz in ("REF", "OPT"):
        for lpm in (60, 75, 86, 100, 110, 130):
            for tb in (200, 230, 260):
                rows.append(dict(group="B_sweep", case=f"{noz}{lpm}_{tb}_fine", nozzle=noz, lpm=lpm, tbed=tb, res="fine",
                                 gravity=1, p0=101325, coupled="none"))
    # B2. Provo's 85.6 kPa at the two working points
    for noz, lpm in (("REF", 86), ("OPT", 100)):
        rows.append(dict(group="B_provo", case=f"{noz}{lpm}_200_fine_provo", nozzle=noz, lpm=lpm, tbed=200, res="fine",
                         gravity=1, p0=85600, coupled="none"))
    # C. the cross-flow off or low (hold) with the walls the scattered light heats
    for lpm in (5, 15, 30):
        rows.append(dict(group="C_hold", case=f"REF{lpm}_200_fine_walls", nozzle="REF", lpm=lpm, tbed=200, res="fine",
                         gravity=1, p0=101325, coupled="box_walls"))
    # D. the bed coupled two ways through preCICE (CalculiX bed <-> fine gas)
    for noz, lpm in (("REF", 86), ("OPT", 100)):
        for A in (0.3, 0.45, 0.6):
            rows.append(dict(group="D_precice", case=f"{noz}{lpm}_A{A}_precice", nozzle=noz, lpm=lpm, tbed=0, res="fine",
                             gravity=1, p0=101325, coupled=f"precice_A{A}"))
    # E. the box's walls <-> gas exchange at the fine level (two passes each): the design point (box fan, ftctl's
    # dwell) at each absorptivity, and the bound (no fan, planned duty) at A 0.45 for the comparison
    for A in (0.3, 0.45, 0.6):
        rows.append(dict(group="E_box", case=f"REF86_box_A{A}_fan9_dwell_fine", nozzle="REF", lpm=86, tbed=200,
                         res="fine", gravity=1, p0=101325, coupled=f"box_A{A}_fan9_dwell_2pass"))
    rows.append(dict(group="E_box", case="REF86_box_A0.45_bound_fine", nozzle="REF", lpm=86, tbed=200, res="fine",
                     gravity=1, p0=101325, coupled="box_A0.45_bound_2pass"))
    for r in rows:
        mult = 1.3 if r["coupled"].startswith("precice") else (2.0 if r["coupled"].endswith("2pass") else
                                                              (1.5 if r["group"] == "C_hold" else 1.0))
        cs = CELLS[r["res"]] * ITERS[r["res"]] * COST * mult
        r.update(cells=CELLS[r["res"]], iters=ITERS[r["res"]], cores=CORES, mem_gb=MEM_GB[r["res"]],
                 core_h=round(cs / 3600, 2), wall_h_limit=round(max(1.0, 2.0 * cs / 3600 / CORES), 1),
                 disk_gb=round(0.09 * CELLS[r["res"]] / 1e6 * 6 * (2 if "2pass" in r["coupled"] else 1), 2))
    return rows


def main():
    rows = cases()
    with open(HERE / "cases.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    groups = {}
    for r in rows:
        g = groups.setdefault(r["group"], dict(n=0, core_h=0.0, disk_gb=0.0))
        g["n"] += 1; g["core_h"] += r["core_h"]; g["disk_gb"] += r["disk_gb"]
    tot = sum(g["core_h"] for g in groups.values())
    disk = sum(g["disk_gb"] for g in groups.values())
    lines = ["# ORC campaign size (written by size_jobs.py)", "",
             f"Cost model: {COST:g} core-s per cell-iteration (runner-measured, scaled for ORC); {CORES} cores a job.", "",
             "| Group | Jobs | CPU-hours | Disk (GB, binary + compressed fields, every write kept) |", "|---|---:|---:|---:|"]
    for k, g in groups.items():
        lines.append(f"| {k} | {g['n']} | {g['core_h']:.1f} | {g['disk_gb']:.1f} |")
    lines += [f"| **Total** | **{len(rows)}** | **{tot:.0f}** (with 25 % for reruns: {1.25 * tot:.0f}) | **{disk:.0f}** |", "",
              "Each job's wall-time limit is twice its estimate on 8 cores, at least 1 h. Memory: 4 / 8 / 16 GB for "
              "medium / fine / xfine."]
    (HERE / "sizing.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
