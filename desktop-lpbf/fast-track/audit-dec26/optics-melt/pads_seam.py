"""PR 508's commissioning pads (check 15) under the inward-hatch rule (finding F2).

commission.pad_layer (c7437d4) puts six 5 x 5 mm pads at x = -7, 0, +7 and y = +4, -3 (machine mm), hatched along X
at each pad's own pitch, and turns the hatch toward the lens axis (0, -30) with backref.make_inward. This script
builds the same pads from that description, applies my own implementation of the rule (inward_seam.turn), and
reports where the cut ends land in each pad, for the hatch along X as written and at other angles.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

import inward_seam as S
from seam_angles import hatch_rect

PADS = (("A", 0.08, (-7.0, 4.0)), ("B", 0.10, (0.0, 4.0)), ("C", 0.12, (7.0, 4.0)),
        ("D", 0.14, (-7.0, -3.0)), ("E", 0.10, (0.0, -3.0)), ("F", 0.10, (7.0, -3.0)))
SIZE = 5.0
GAP_MM = 0.30        # unmelted strip at a cut with the committed delays (seam_melt.py, 255 W)


def one(angle_deg):
    rows = {}
    for name, h, (cx, cy) in PADS:
        x0, x1, y0, y1 = cx - SIZE / 2, cx + SIZE / 2, cy - SIZE / 2, cy + SIZE / 2
        segs = hatch_rect(angle_deg, x0 + h / 2, x1 - h / 2, y0, y1, pitch=h)
        new, kind, src, feet, fsrc = S.turn(segs, np.zeros(len(segs), np.uint8))
        row = dict(hatch_vectors=int(len(segs)), cut=int(len(feet)))
        if len(feet):
            row["cut_x_mm"] = [round(float(feet[:, 0].min()), 3), round(float(feet[:, 0].max()), 3)]
            row["cut_y_mm"] = [round(float(feet[:, 1].min()), 3), round(float(feet[:, 1].max()), 3)]
            # share of the pad's area left unmelted if each cut leaves GAP_MM along the vector
            row["unmelted_share"] = round(len(feet) * GAP_MM * h / SIZE ** 2, 4)
        rows[name] = row
    return rows


out = {f"{a:g} deg from X": one(a) for a in (0.0, 15.0, 22.0, 30.0, 45.0, 60.0, 90.0)}
pathlib.Path(__file__).with_name("out").joinpath("pads_seam.json").write_text(json.dumps(out, indent=1))
for a, rows in out.items():
    print(a, {k: (v["cut"], v["hatch_vectors"], v.get("cut_x_mm"), v.get("unmelted_share")) for k, v in rows.items()})
