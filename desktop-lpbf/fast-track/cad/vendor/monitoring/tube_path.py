"""How the beam tube's center section comes out past MK-19b (issue 353): writes out/tube_path.json.

ft_checks.tube_removal slides each half-shell straight out sideways 60 mm. In FT-1 the -x half meets MK-19b, the camera
port block, 56 mm out: any port whose window and filter sit square to a 36.6 deg line of sight rises to z 170-176 on the
side facing the tube, above the section's bottom at 163.5. The +x half comes straight out. Once it is out, the -x half
can turn 180 deg about the tube's axis (it sweeps only the space the tube itself filled) and leave along the +x half's
path. This script checks that path with the same python-fcl sweep against every fixed part, in both turning senses.

Run from cad/: python3 -P vendor/monitoring/tube_path.py
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import ft_checks as K  # noqa: E402
import ft_model as M  # noqa: E402


def rz(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a), 0.0], [math.sin(a), math.cos(a), 0.0], [0.0, 0.0, 1.0]])


def brief(rows, hits):
    return dict(n_contacts=len(hits), contacts=hits[:6],
                nearest=[{k: v for k, v in r.items() if k != "sweep"} for r in rows[:4]])


def turn_and_slide(state="FT-1", travel=60.0):
    parts = M.build(state)
    sec = [p for p in parts if p.name.startswith("Beam tube centre section")][0]
    tx, ty = M.tube_centre(state)
    bb = sec.shape.BoundingBox()
    statics = [p for p in parts if p is not sec and not p.name.startswith(("Surface thermocouples", "Bench top"))]
    half = sec.shape.intersect(M.box(bb.xmin - 1, tx, bb.ymin - 1, bb.ymax + 1, bb.zmin + 0.2, bb.zmax - 0.2))
    mover = M.Part("Tube section -x half-shell", half, sec.color)
    c = np.array([tx, ty, 0.0])
    out = {}
    for sgn in (1, -1):
        poses = [(a, rz(sgn * a), c - rz(sgn * a) @ c) for a in np.arange(0.0, 180.0 + 1e-6, 5.0)]
        out["turn %s180 deg about the tube's axis" % ("+" if sgn > 0 else "-")] = brief(
            *K.fcl_sweep(statics, [mover], poses, "turn"))
    R = rz(180.0)
    poses = [(d, R, c - R @ c + np.array([d, 0.0, 0.0])) for d in np.arange(0.0, travel + 1e-6, 2.0)]
    out["then slide +x %g mm" % travel] = brief(*K.fcl_sweep(statics, [mover], poses, "slide"))
    return out


def main():
    straight = K.tube_removal("FT-1")
    res = dict(note=__doc__.strip().splitlines()[0],
               straight_out=dict(slide_axis=straight["slide_axis"], section_length_mm=straight["section_length_mm"],
                                 **{k: dict(n_contacts=v["n_contacts"],
                                            first_contact_mm=min((h["pose"] for h in v["contacts"]), default=None),
                                            nearest=v["nearest"])
                                    for k, v in straight.items() if k.endswith("half-shell")}),
               minus_x_half_turned=turn_and_slide("FT-1"))
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(res, open(HERE / "out" / "tube_path.json", "w"), indent=1, default=float)
    for k, v in res["straight_out"].items():
        if k.endswith("half-shell"):
            print("straight", k, v["n_contacts"], "contacts, first at", v["first_contact_mm"])
    for k, v in res["minus_x_half_turned"].items():
        print(k, v["n_contacts"], "contacts; nearest", [(n["part"][:40], n["min_dist_mm"]) for n in v["nearest"][:2]])


if __name__ == "__main__":
    main()
