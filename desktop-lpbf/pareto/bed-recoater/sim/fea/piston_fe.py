#!/usr/bin/env python
"""The piston column under a side push at the plate (issue 388): CalculiX beam model.

The column as drawn in FT-1 (fast-track/cad/ft_model.py: levels() and the piston block), at the top of the stroke:
the rod-end block (40 tall, the rod clamped over its top 22 mm) on the stage carriage, the rod (1/2 in. thin-wall 304
tube, 12.7 x 0.89, 76.6 mm visible under the heater plate), the gland O-ring as a lateral spring at mid-gland, and the
plate stack (24 mm heater plate + 6 mm substrate) on top. The lateral spring is the O-ring FE's: the slope of
contact force against squeeze at 10 % (sim/fea/out/oring.json), times pi R / (2 pi R) for a sideways offset.
A 1 N side push at the plate top (the blade meeting a part's edge, or a recoater crash at the X-LSM's 25 N thrust)
gives: the moment and force at the carriage, the plate's sideways move and tilt. The well's 0.1 mm a side clearance
takes over once the plate moves that far (not modelled).

Run:  python piston_fe.py
"""
import json
import math
import pathlib
import re
import subprocess

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
WORK = pathlib.Path("/tmp/pareto-fea")
Z_CAR, Z_CLAMP0, Z_ROD_TOP, Z_GLAND, Z_TOP = -119.61, -101.61, -25.0, -70.61, 5.0   # mm, at the top of the stroke


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    o = json.loads((OUT / "oring.json").read_text())
    cur = [(c["squeeze"], c["F_ring_N"]) for c in o["curve"]]
    s = np.array([c[0] for c in cur])
    F = np.array([c[1] for c in cur])
    i = int(np.argmin(abs(s - 0.10)))
    dFds = (F[min(i + 2, len(F) - 1)] - F[max(i - 2, 0)]) / ((s[min(i + 2, len(s) - 1)] - s[max(i - 2, 0)]) * 2.62)
    k_lat = dFds / 2.0                               # N/mm: a sideways offset u squeezes one side, relieves the other
    zs = np.round(np.concatenate([np.linspace(Z_CAR, Z_CLAMP0, 7), np.linspace(Z_CLAMP0, Z_ROD_TOP, 41)[1:],
                                  np.linspace(Z_ROD_TOP, Z_TOP, 11)[1:]]), 4)
    zs = np.unique(np.concatenate([zs, [Z_GLAND]]))
    mids = (zs[:-1] + zs[1:]) / 2
    allz = np.concatenate([zs, mids])
    nid = {round(float(z), 5): k + 1 for k, z in enumerate(allz)}
    key = lambda z: round(float(z), 5)
    n_ground = len(allz) + 1
    L = ["*HEADING", "piston column", "*NODE"] + [f"{nid[key(z)]}, 0.0, 0.0, {z:.5f}" for z in allz]
    L.append(f"{n_ground}, -1.0, 0.0, {Z_GLAND:.4f}")               # spring ground
    sets = {"EBLK": [], "EROD": [], "ESTK": []}
    eid = 1
    elem = []
    for a, m, b in zip(zs[:-1], mids, zs[1:]):
        name = "EBLK" if b <= Z_CLAMP0 + 1e-9 else ("EROD" if b <= Z_ROD_TOP + 1e-9 else "ESTK")
        elem.append((eid, nid[key(a)], nid[key(m)], nid[key(b)], name))
        sets[name].append(eid)
        eid += 1
    for name in sets:
        L.append(f"*ELEMENT, TYPE=B32R, ELSET={name}")
        L += [f"{e}, {a}, {m}, {b}" for e, a, m, b, nm in elem if nm == name]
    L += [f"*ELEMENT, TYPE=SPRINGA, ELSET=EGL", f"{eid}, {nid[key(Z_GLAND)]}, {n_ground}",
          "*SPRING, ELSET=EGL", "", f"{k_lat:.4f}"]
    L += ["*MATERIAL, NAME=AL", "*ELASTIC", "68900., 0.33", "*MATERIAL, NAME=SS", "*ELASTIC", "193000., 0.29",
          "*BEAM SECTION, ELSET=EBLK, MATERIAL=AL, SECTION=RECT", "64., 40.", "1., 0., 0.",
          "*BEAM SECTION, ELSET=EROD, MATERIAL=SS, SECTION=PIPE", f"{12.7 / 2:.4f}, 0.89", "1., 0., 0.",
          "*BEAM SECTION, ELSET=ESTK, MATERIAL=AL, SECTION=RECT", "39.8, 39.8", "1., 0., 0.",
          "*BOUNDARY", f"{nid[key(zs[0])]}, 1, 6", f"{n_ground}, 1, 3",
          "*STEP", "*STATIC", "*CLOAD", f"{nid[key(Z_TOP)]}, 1, 1.0",
          f"*NODE PRINT, NSET=NTOP", "U", "*NODE PRINT, NSET=NCAR", "RF", "*END STEP"]
    L.insert(L.index("*MATERIAL, NAME=AL"), f"*NSET, NSET=NTOP\n{nid[key(Z_TOP)]}\n*NSET, NSET=NCAR\n{nid[key(zs[0])]}")
    job = WORK / "piston"
    job.with_suffix(".inp").write_text("\n".join(L) + "\n")
    r = subprocess.run(["ccx", "-i", str(job)], cwd=WORK, capture_output=True, text=True, timeout=600)
    txt = job.with_suffix(".dat").read_text()
    u = re.search(r"displacements.*?\n\s*\n\s*(\d+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)", txt, re.S)
    rf = re.search(r"forces.*?\n\s*\n\s*(\d+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)", txt, re.S)
    ux = float(u.group(2))
    fx = float(rf.group(2))
    # carriage moment: the push's moment about the carriage less the gland spring's share
    gland_force = 1.0 + fx                               # what the carriage does not take, the spring does
    M = 1.0 * (Z_TOP - Z_CAR) - gland_force * (Z_GLAND - Z_CAR)
    res = dict(ccx_ok="Job finished" in r.stdout, gland_k_lat_N_per_mm=round(k_lat, 2),
               plate_top_um_per_N=round(1000 * ux, 2), carriage_force_N_per_N=round(-fx, 3),
               gland_force_N_per_N=round(gland_force, 3), carriage_moment_Nmm_per_N=round(M, 1),
               lever_mm=round(Z_TOP - Z_CAR, 1),
               push_for_well_contact_N=round(100.0 / (1000 * ux), 1) if ux > 0 else None,
               moment_at_25N_Nm=round(25 * M / 1000, 2), xvsr_moment_limit_Nm=3.0,
               note="the well (0.1 mm a side) takes over beyond push_for_well_contact_N")
    (OUT / "piston.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
