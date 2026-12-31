#!/usr/bin/env python3
"""Where the beam tube's two switches go: on the lid, behind the tube (README, "The switches").

    xvfb-run -a python3 -P switch_figure.py      # img/switches_on_the_lid.png, in about a minute

Draws asm_check.py's scene (FT-1's model with the Wiegmann box, the redrawn MK-10c, and MK-10a as bought with its
flat strips) and asm_check's proposed switch place (lid_switch_solids), in three views:

1. from behind and above, the lid shut, the head hidden;
2. from above, with the head, the lens and the collar hidden;
3. from the +x side, with the lid at 21 deg (the swing needed) and the half-shells off, as they are before the lid
   is opened.

Nothing is checked here: asm_check.py and asm.json have the numbers. Needs pyvista and a display (xvfb-run).
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import asm_check as K  # noqa: E402
import pyvista as pv  # noqa: E402

OUT = HERE / "img" / "switches_on_the_lid.png"
NOISE = ("cable", "hose", "harness", "plug", "lamp", "emission", "vibration", "fan ", "heater", "well-block",
         "thermocouple", "argon", "fiber", "photodiode", "collimator", "raking", "t-nuts", "screws", "brace",
         "bracket", "gantry", "frame", "uprights", "flange-to-beam", "far-side", "head-plate", "lid interlock",
         "push-ins", "labels", "sockets", "type k")
COL = dict(lid="#c9ccd1", box="#9da3ab", stack="#5c6168", cam="#8e6cc7", plus="#3b6fb6", minus="#9dbbe0",
           collar="#e0892e", lens="#2a2a2a", head="#6b7280", switch="#d62728", key="#f2c12e")


def pvmesh(m):
    f = np.c_[np.full(len(m.faces), 3), np.asarray(m.faces)].ravel()
    return pv.PolyData(np.asarray(m.vertices, float), f)


def color_of(name, kind):
    n = name.lower()
    if kind == "wlid":
        return COL["lid"]
    if kind == "wbox":
        return COL["box"]
    if n.startswith(("window", "cover")):
        return COL["stack"]
    if "camera" in n:
        return COL["cam"]
    if n.startswith("mk-10c"):
        return COL["collar"]
    if kind == "lens":
        return COL["lens"]
    return COL["head"]


def pick(sc, head=True):
    """the parts to draw: the Wiegmann box and lid, the window stack and the camera on the lid, the collar, the lens
    and the scan head (not the frame, cables or hoses)"""
    out = []
    for k, p in sc["parts"].items():
        if any(w in k.lower() for w in NOISE) or k.startswith("D4NS on the lid"):
            continue
        if p["kind"] == "fixed" and not k.startswith(("MK-10c", "SCANLAB", "hurrySCAN")):
            continue
        if not head and (p["kind"] == "lens" or k.startswith(("MK-10c", "SCANLAB", "hurrySCAN"))):
            continue
        out.append((k, p))
    return out


def lid_motion(sc, deg):
    yh, zh = sc["hinge"]
    piv = np.array([0.0, yh, zh])
    R = K.rot_x(-deg)
    return R, piv - R @ piv


def view(pl, sc, sw, mode):
    R, t = lid_motion(sc, 21.0 if mode == "open" else 0.0)
    for k, p in pick(sc, head=(mode != "plan")):
        if mode == "back" and k.startswith(("SCANLAB", "hurrySCAN")):
            continue                                    # the head would hide the collar from behind
        m = p["mesh"]
        if p["kind"] in ("door", "wlid"):
            m = K.moved(m, R, t)
        pl.add_mesh(pvmesh(m), color=color_of(k, p["kind"]))
    if mode != "open":                                  # the half-shells come off before the lid is opened
        pl.add_mesh(pvmesh(sc["halves"]["+x"]), color=COL["plus"])
        pl.add_mesh(pvmesh(sc["halves"]["-x"]), color=COL["minus"])
    for lab, (m, slot) in sw.items():
        pl.add_mesh(pvmesh(K.moved(m, R, t)), color=COL["switch"])
        s = R @ np.asarray(slot, float) + t
        side = 1.0 if lab == "+x" else -1.0
        if mode != "open":                              # the key goes in along x as its half slides home
            pl.add_mesh(pv.Arrow(start=s + np.array([side * 32.0, 0, 0]), direction=(-side * 26.0, 0, 0),
                                 scale=26.0, tip_length=0.35, tip_radius=0.18, shaft_radius=0.07), color=COL["key"])


def label(pl, pts, texts, size=30):
    pl.add_point_labels(np.asarray(pts, float), texts, font_size=size, point_size=1, shape_opacity=0.8,
                        always_visible=True, show_points=False, margin=3)


def render(sc, sw, mode, size=(1150, 1000)):
    """one view as an image: "back" (lid shut, from behind and above), "plan" (from above, the head hidden) or
    "open" (from +x, the lid at 21 deg, the half-shells off)"""
    pl = pv.Plotter(window_size=size, off_screen=True)
    pl.set_background("white")
    view(pl, sc, sw, mode)
    R, t = lid_motion(sc, 21.0 if mode == "open" else 0.0)
    top = {lab: R @ np.array([np.mean(m.bounds[:, 0]), np.mean(m.bounds[:, 1]), m.bounds[1, 2] + 4.0]) + t
           for lab, (m, _) in sw.items()}
    if mode == "back":
        label(pl, [top["+x"], top["-x"], (52, -40, 262), (-52, -40, 262), (0, -30, 333)],
              ["switch for the +x half", "switch for the -x half", "+x half", "-x half", "MK-10c"])
        pl.camera_position = [(300.0, 470.0, 400.0), (0.0, 45.0, 215.0), (0.0, 0.0, 1.0)]
        pl.camera.zoom(1.35)
    elif mode == "plan":
        label(pl, [(55, 140, 200), (-55, 140, 200), (60, -10, 290), (-60, -10, 290), (-112, -62, 240),
                   (0, 158, 200)],
              ["key slot faces +x", "key slot faces -x", "+x half", "-x half", "layer camera", "lid hinge (back)"])
        pl.enable_parallel_projection()
        pl.camera_position = [(0.0, 35.0, 900.0), (0.0, 35.0, 180.0), (0.0, 1.0, 0.0)]
        pl.camera.parallel_scale = 140.0
    else:
        label(pl, [0.5 * (top["+x"] + top["-x"]) + np.array([0, 0, 6.0]), (40, -20, 345), (40, -30, 420)],
              ["switches (on the lid)", "MK-10c", "scan head"])
        pl.enable_parallel_projection()
        pl.camera_position = [(900.0, 45.0, 280.0), (0.0, 45.0, 280.0), (0.0, 0.0, 1.0)]
        pl.camera.parallel_scale = 175.0
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pv.OFF_SCREEN = True
    sc = K.scene()
    sol, y0 = K.lid_switch_solids(sc)
    sw = {lab: (K.mesh_of(s, tol=0.2), slot) for lab, (s, slot) in sol.items()}
    asm = json.loads((HERE / "asm.json").read_text())
    on = asm["switches_on_the_lid"]
    lid = on["lid_swing_with_them"]
    titles = [
        "1. From behind, lid shut. Both switches lie on the lid,\n2.5 mm behind the window flange, %.1f and %.1f mm "
        "from\ntheir halves. Key slots face out, along x" % (on["+x"]["gap_to_its_half_shell_mm"],
                                                             on["-x"]["gap_to_its_half_shell_mm"]),
        "2. From above, the head, lens and collar hidden. Each\nhalf slides off along x. Its key (yellow, on a bracket "
        "about\n%.0f mm long in plan) goes in as the half slides home"
        % max(on[lab]["key_bracket_reach_in_plan_mm"] for lab in ("+x", "-x")),
        "3. From +x, the lid at %.0f deg (the swing needed), the halves\noff. The switches ride on the lid, which "
        "swings free\nto %.1f deg (first contact at %.1f deg: %s)"
        % (lid["needed_deg"], lid["last_free_deg"], lid["first_contact"]["angle_deg"], "the hasp against MK-10c"),
    ]
    imgs = [render(sc, sw, m) for m in ("back", "plan", "open")]
    fig, axs = plt.subplots(1, 3, figsize=(17.5, 6.1), dpi=130)
    for ax, im, ti in zip(axs, imgs, titles):
        ax.imshow(im)
        ax.set_axis_off()
        ax.set_title(ti, fontsize=11, loc="left")
    fig.text(0.01, 0.015, "The beam tube's two D4NS switches (S5-SHELL-SW), as proposed for decision 4: a place, not a "
             "drawn part. FT-1's model with the Wiegmann box, the redrawn MK-10c and MK-10a as bought, from "
             "asm_check.py; the numbers are asm.json's. Drawn by switch_figure.py.", fontsize=9, color="#444444")
    fig.subplots_adjust(left=0.005, right=0.995, top=0.885, bottom=0.055, wspace=0.02)
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT)
    print("%s written" % OUT.name)


if __name__ == "__main__":
    main()
