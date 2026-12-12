#!/usr/bin/env python
"""The silicone-cord blade's own give (issue 388): CalculiX, plane strain, the Ø3 cord pressed between the clamp's
flat face (above) and a flat rising from below (the powder or a part's edge), as oring_fe.py's contact model.

Silicone 60A (the cord's hardness is not on parts.csv M3; 60A is the common high-temperature cord): Gent's relation
gives E = 3.6 MPa; Mooney-Rivlin C10 0.48, C01 0.12 MPa, D1 0.02 /MPa. Output: force per mm of cord against the
flat's rise, and the give per newton for a force spread along the 46 mm (Ø40) and 57 mm (T3) blades, and over a 13 mm
E8 bar crossing the blade.

Run:  python cord_fe.py
"""
import json
import pathlib
import subprocess

import numpy as np

import oring_fe as of

of.D_CS, of.A = 3.0, 1.5
of.R_ROD = 50.0                    # far from the axis: the plane-strain section is built as a large-radius ring and
of.C10, of.C01, of.D1 = 0.48, 0.12, 0.02     # read per mm of circumference (2 pi R), which is plane strain to 0.1 %
of.SQ_MAX = 0.06
of.E0 = 6 * (of.C10 + of.C01)


def main():
    of.WORK.mkdir(parents=True, exist_ok=True)
    tags, xyz, E, g0 = of.mesh(h=0.06)
    job = of.WORK / "cord"
    of.write(job.with_suffix(".inp"), tags, xyz, E, g0)
    r = subprocess.run(["ccx", "-i", str(job)], cwd=of.WORK, capture_output=True, text=True, timeout=3000)
    rows = of.parse(job.with_suffix(".dat"))
    circ = 2 * np.pi * (of.R_ROD + of.A)
    curve = []
    for t, f in rows:
        d = 2 * of.OVER + t * (of.SQ_MAX * of.D_CS - 2 * of.OVER)        # total approach of the two flats (mm)
        curve.append(dict(approach_um=round(1000 * d, 1), N_per_mm=round(abs(f) * 180 / circ, 5)))
    res = dict(E_MPa=of.E0, ccx_ok="Job finished" in r.stdout, curve=curve)
    a = np.array([c["approach_um"] for c in curve])
    f = np.array([c["N_per_mm"] for c in curve])
    for um in (30.0, 60.0, 100.0):
        if len(a) and a[-1] >= um:
            fm = float(np.interp(um, a, f))
            res[f"at_{int(um)}um"] = dict(N_per_mm=round(fm, 4), um_per_N_46mm=round(um / (fm * 46), 2),
                                          um_per_N_57mm=round(um / (fm * 57), 2), um_per_N_13mm=round(um / (fm * 13), 2))
    (of.OUT / "cord.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "curve"}, indent=1), len(curve), "increments")


if __name__ == "__main__":
    main()
