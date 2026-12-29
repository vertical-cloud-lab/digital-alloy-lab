"""The lid cases of lid_lobe.py again, with the lid at the CAD's height.

lid_lobe.py and burnthrough_lid_long.py took the lid's underside at z 148.12 (the optics study's stale list), which
makes the reflected spot Ø4.96 mm (1/e2 radius 2.48 mm) after 200.8 mm. The CAD has the lid at z 163.82: Ø5.29 mm
(radius 2.645 mm) after 216.5 mm, so the same power is about 12 % less intense. This script reruns the mirror cases
and three streaks with that spot, with lid_lobe.py's own model (thin plate in x and y), to show what the stale
height did to the lid tables. Nothing else is changed.
"""
import json
import math
import os
from multiprocessing import Pool

import lid_lobe as LL

W_CAD, L_CAD = 2.645e-3, 0.2165
SHEETS = {"14 ga": 1.90e-3, "16 ga": 1.52e-3}
CASES = []
for sheet, th in SHEETS.items():
    for p, a in ((360, 0.45), (360, 0.60), (360, 0.80), (225, 0.60), (225, 0.80)):
        CASES.append((f"mirror|{sheet}|{p}|{a}", p, a, th, W_CAD, W_CAD))
for deg in (1.0, 2.0, 4.0):
    ax = math.sqrt(W_CAD ** 2 + (L_CAD * math.tan(math.radians(deg))) ** 2)
    for a in (0.60, 0.80):
        CASES.append((f"streak ±{deg:g}°|14 ga|360|{a}", 360, a, SHEETS["14 ga"], ax, W_CAD))


def job(c):
    key, p, a, th, ax, ay = c
    return key, LL.run(p, a, th, ax, ay)


def main():
    with Pool(4) as pool:
        res = dict(pool.map(job, CASES))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    json.dump(res, open(os.path.join(out, "lid_cad_height.json"), "w"), indent=1)
    lines = ["| Deck's reflection | Sheet | Power on the lid, W | Absorptance | Lid at the CAD's height (spot Ø5.29 mm) |",
             "|---|---|---:|---:|---|"]
    for key, r in res.items():
        kind, sheet, p, a = key.split("|")
        lines.append(f"| {kind} | {sheet} | {p} | {a} | {LL._cell(r)} |")
    lines += ["", "Compare with out/lid_lobe.md (the same model, spot Ø4.96 mm at the stale height)."]
    open(os.path.join(out, "lid_cad_height.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
