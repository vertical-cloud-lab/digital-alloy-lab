"""What ftctl's box-air thermocouple would read: the gas temperature at MON6's probe tip, from the heated gas cases.

The probe (cad/vendor/monitoring/mon_parts.py `box_air_parts`, placed in cad/ft_model.py) enters through the box's back
wall, the collector side, at x 110 and z 30, and runs 60 mm in. The gas cases' chamber is the DAL Pareto study's
idealized 400 x 300 mm box centered on the plate (the CAD box is 403 x 301 but sits 8.5 mm off the plate in y), so the
tip is read at three places that bracket it: 60 mm in from the collector-side wall (y 90), the CAD's offset from the
plate (y 127), and mirrored to the nozzle side (y -90). Each value is the mean of the 8 nearest cells' time-averaged T.

    python box_air_probe.py <runs dir> [case ...]      # writes ../out/q4/box_air_probe.json
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "q4" / "box_air_probe.json"
POINTS = {"y90": (110.0, 90.0, 30.0), "y127": (110.0, 127.0, 30.0), "y-90": (110.0, -90.0, 30.0)}
CASES = {   # case directory -> what it stands for
    "heat_xcoarse": "one-way: walls cooled from outside only (h 10 W/m2K to 25 C), x-coarse mesh",
    "h200_c": "one-way, coarse mesh",
    "h200_m": "one-way, medium mesh",
    "box_A0.45_a0.35_e0.2_it2": "two-way bound: no box fan, planned duty, bare 304, x-coarse",
    "box_A0.45_a0.35_e0.2_fan9_duty0.49_it2": "two-way as designed: box fan, ftctl's dwell, bare 304, x-coarse",
    "box_A0.3_a0.35_e0.2_fan9_duty0.70_it2": "two-way as designed at A 0.3 (the hottest box), x-coarse",
    "box_A0.6_a0.35_e0.2_fan9_duty0.39_it2": "two-way as designed at A 0.6, x-coarse",
    "box_A0.3_a0.35_e0.2_it2": "two-way bound at A 0.3: no box fan, planned duty, x-coarse",
    "box_A0.45_a0.35_e0.2_fan9_duty0.50_coarse_it2": "two-way as designed, A 0.45, coarse mesh (the mesh check)",
    "hold5_xc": "ftctl's 5 L/min dwell hold, laser off, fan-cooled walls, x-coarse",
    "hold5_walls_xc": "5 L/min hold with the bound's hot walls (no fan), x-coarse",
}


def read_field(path):
    s = open(path).read()
    i = s.index("internalField")
    j = s.index("(", i)
    n = int(s[i:j].split()[-1])
    vals = s[j + 1:s.index("\n)\n", j)]
    a = np.array(vals.split(), float)
    assert len(a) == n, (path, len(a), n)
    return a


def sample(case):
    t = max((d for d in os.listdir(case) if d.isdigit() and os.path.exists(f"{case}/{d}/Cx")), key=int)
    x, y, z = (read_field(f"{case}/{t}/C{c}") * 1e3 for c in "xyz")
    T = read_field(f"{case}/{t}/TMean" if os.path.exists(f"{case}/{t}/TMean") else f"{case}/{t}/T") - 273.15
    res = {"time": int(t), "cells": int(len(T))}
    for k, p in POINTS.items():
        near = np.argsort((x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2)[:8]
        res[k] = round(float(T[near].mean()), 2)
    res["probe_range_C"] = [min(res[k] for k in POINTS), max(res[k] for k in POINTS)]
    return res


def main(runs, names):
    out = {"points_mm": POINTS, "ftctl": {"box_air_hold_C": 45.0, "box_air_resume_C": 42.0, "box_air_fault_C": 50.0},
           "cases": {}}
    for n in names or CASES:
        c = Path(runs) / n
        done = [d for d in c.glob("[0-9]*") if d.name != "0" and (d / "Cx").exists()] if c.exists() else []
        if done:                                      # skip cases still solving (no written time with cell centers)
            out["cases"][n] = dict(what=CASES.get(n, ""), **sample(str(c)))
            print(n, out["cases"][n]["probe_range_C"])
    OUT.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
