#!/usr/bin/env python3
"""The knob sets in FT-1's model: img/knob_sets.png (closed, from behind and above) and img/knob_open.png (the +x
set with its slide pulled out and the knob lifted, as the half is taken off).

    xvfb-run -a /tmp/venv/bin/python -P figure.py      # about a minute; needs pyvista

Nothing is checked here: knob.py and checks.json have the numbers.
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import knob as K  # noqa: E402
import pyvista as pv  # noqa: E402

A = K.A
OUT = HERE / "img"
COL = {"MK-10e": "#3b6fb6", "MK-10k": "#d9d9d9", "MK-10f": "#2ca02c", "D4DS-K1": "#f2c12e", "D4NS": "#d62728",
       "MK-10h": "#9467bd", "coupling": "#555555", "MK-10g": "#8c564b", "shoulder": "#444444", "spring": "#000000"}


def pvmesh(m):
    f = np.c_[np.full(len(m.faces), 3), np.asarray(m.faces)].ravel()
    return pv.PolyData(np.asarray(m.vertices, float), f)


def near(m, lo=(-150, -40, 150), hi=(150, 200, 300)):
    v = m.vertices
    return (v.max(0) > lo).all() and (v.min(0) < hi).all()


def draw(sc, sets, path, cam, title, hide_halves=()):
    p = pv.Plotter(off_screen=True, window_size=(1600, 1100))
    p.set_background("white")
    for k, pp in sc["parts"].items():
        m = pp["mesh"]
        if not near(m) or k.startswith(("SCANLAB", "LINOS", "Scan-head", "MK-10c")):
            continue
        c = "#c9ccd1" if pp["kind"] == "wlid" else ("#9da3ab" if pp["kind"] == "wbox" else "#7f7f7f")
        p.add_mesh(pvmesh(m), color=c, opacity=0.35 if pp["kind"] == "wlid" else 1.0)
    for lab, h in sc["halves"].items():
        if lab not in hide_halves:
            p.add_mesh(pvmesh(h), color="#b0c4de" if lab == "+x" else "#dfe7f2", opacity=0.55)
    p.add_mesh(pvmesh(A.mesh_of(K.fin(), tol=0.1)), color=COL["MK-10g"])
    for name, s in sets.items():
        c = [v for kk, v in COL.items() if name.startswith(kk) or kk in name]
        p.add_mesh(pvmesh(A.mesh_of(s, tol=0.08)), color=c[0] if c else "#ff00ff")
    p.add_text(title, font_size=11, color="black")
    p.camera_position = cam
    p.screenshot(str(path))
    p.close()


def main():
    OUT.mkdir(exist_ok=True)
    sc = A.scene()
    closed = {}
    for s in (1, -1):
        for g in K.assembly(s).values():
            closed.update(g)
    draw(sc, closed, OUT / "knob_sets.png", [(210, 420, 430), (0, 70, 200), (0, 0, 1)],
         "Decision 4: both knob sets closed (knob.py). Blue MK-10e bracket, green MK-10f key slide, yellow D4DS-K1, "
         "red D4NS-2CF,\nbrown MK-10g fin, purple MK-10h nut block, light gray MK-10k knob. From behind and above.")
    opened = {}
    for g in K.assembly(1, K.TRAVEL, K.RISE_NEED + 1.0).values():
        opened.update(g)
    for g in K.assembly(-1).values():
        opened.update(g)
    draw(sc, opened, OUT / "knob_open.png", [(260, 300, 330), (55, 75, 200), (0, 0, 1)],
         "The +x set opened: slide pulled out 30 mm (key out of its switch), knob unscrewed 20 turns and lifted "
         "19.5 mm;\nthe half can now slide off along +x.")


if __name__ == "__main__":
    main()
