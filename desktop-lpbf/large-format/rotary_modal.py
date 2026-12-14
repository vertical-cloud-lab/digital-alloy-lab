"""Frame FEA of the rotary bed's head arms (issue 441, alternative C), with gantry_modal.py's beam model.

The rotary bed turns under four fixed arms, each with two galvo heads (at r = 0.7 and 1.0 m, as in
concept_cad.py). Two ways to hold the arms are compared:
  - cantilever : the arms reach out from one central post;
  - supported  : the same arms also rest on a column outside the annulus (r = 1.4 m), so each arm is a beam
                 on two supports.
For each, the script reports the first modes and the spot's rms motion relative to the floor (the table
is taken as rigid with the floor) for the same broadband floor input as gantry_modal.py: 100 um/s rms in
every 1/3-octave band from 4 to 100 Hz. Sections and masses are concept estimates (CASES below).

    python desktop-lpbf/large-format/rotary_modal.py
Writes out/motion/rotary_modal.json and rotary_modal.md.
"""
import json
import math
from pathlib import Path

import numpy as np

import gantry_modal as gm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "motion"

ARM_Z = 0.95          # m above the table: heads hang 0.35 m below, then 0.5 m of throw (estimate)
HEAD_R = (0.7, 1.0)   # m, concept_cad.py
OUTER_R = 1.4         # m, outer column just outside the 1.2 m annulus (estimate)
HEAD_MASS, HEAD_I, HEAD_DROP, FOCAL = 30.0, (0.6, 0.6, 0.3), 0.35, 0.50   # as gantry_modal.build_portal
CASES = [
    dict(id="cantilever", support="post", arm=(0.25, 0.35, 0.010), post=(0.40, 0.40, 0.015)),
    dict(id="cantilever, stiffer post and arms", support="post", arm=(0.30, 0.45, 0.012), post=(0.60, 0.60, 0.020)),
    dict(id="supported", support="post+outer", arm=(0.25, 0.35, 0.010), post=(0.40, 0.40, 0.015),
         outer=(0.25, 0.25, 0.012)),
]


def build(case):
    f = gm.Frame()
    secA, secP = gm.box(*case["arm"]), gm.box(*case["post"])
    base = f.node([0, 0, 0])
    top = f.node([0, 0, ARM_Z])
    f.beam(base, top, "steel", secP, n_sub=6)
    fixed = list(range(base * 6, base * 6 + 6))
    heads = []
    for k in range(4):
        ang = k * math.pi / 2
        c, s = math.cos(ang), math.sin(ang)
        r_end = OUTER_R if "outer" in case["support"] else max(HEAD_R) + 0.2
        tip = f.node([r_end * c, r_end * s, ARM_Z])
        ids = f.beam(top, tip, "steel", secA, n_sub=14)
        for r in HEAD_R:
            attach = min(ids, key=lambda i: abs(np.hypot(*f.nodes[i][:2]) - r))
            p = f.nodes[attach]
            hn = f.node([p[0], p[1], ARM_Z - HEAD_DROP])
            f.beam(attach, hn, "steel", gm.box(0.12, 0.12, 0.010), n_sub=2)
            f.masses.append((hn, HEAD_MASS, HEAD_I))
            heads.append(hn)
        if "outer" in case["support"]:
            cb = f.node([r_end * c, r_end * s, 0])
            f.beam(cb, tip, "steel", gm.box(*case["outer"]), n_sub=6)
            fixed += list(range(cb * 6, cb * 6 + 6))
    return f, heads, fixed


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for case in CASES:
        f, heads, fixed = build(case)
        freqs, phi, K, M, free = gm.solve(f, fixed, nmodes=10)
        rx, _ = gm.floor_response(freqs, phi, M, free, heads, FOCAL, direction=0)
        ry, _ = gm.floor_response(freqs, phi, M, free, heads, FOCAL, direction=1)
        rows.append({"id": case["id"], "support": case["support"], "arm_box_m": case["arm"], "post_box_m": case["post"],
                     "f_hz": [round(float(x), 1) for x in freqs[:6]],
                     "floor_100um_s_spot_rms_um_x": round(rx * 1e6, 2), "floor_100um_s_spot_rms_um_y": round(ry * 1e6, 2)})
        print(rows[-1])
    json.dump({"rows": rows, "notes": "steel; heads 30 kg at r 0.7 and 1.0 m, 0.35 m below the arm, 0.5 m throw; "
               "floor 100 um/s rms per 1/3-octave band, 4-100 Hz, 2 % damping; table rigid with the floor"},
              open(OUT / "rotary_modal.json", "w"), indent=1)
    L = ["| arms | arm box (m) | post box (m) | first modes (Hz) | spot rms on a 100 um/s floor, x / y (um) |",
         "|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['id']} | {' x '.join(str(v) for v in r['arm_box_m'])} | {' x '.join(str(v) for v in r['post_box_m'])} | "
                 f"{', '.join(str(v) for v in r['f_hz'][:4])} | {r['floor_100um_s_spot_rms_um_x']:.1f} / {r['floor_100um_s_spot_rms_um_y']:.1f} |")
    (OUT / "rotary_modal.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
