"""Before/after stills of the enclosure-frame subsystem's parts (#350): left, as PR #294 drew them (ft_model.py at
aa46fe0b, the envelopes); right, as drawn now (the derived models here). Same camera, same scale.

    git show aa46fe0b:desktop-lpbf/fast-track/cad/ft_model.py > /tmp/ef-old/ft_model_old.py
    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python ef_render.py /tmp/ef-old/ft_model_old.py

Writes img/before-after-*.png next to this file; names after the old model's path render just those pairs.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import cadquery as cq
import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent.parent
sys.path.insert(0, str(CAD))
sys.path.insert(0, str(HERE))
import ft_model as M  # noqa: E402
import ft_render as R  # noqa: E402
import ef_tslot as EFT  # noqa: E402

IMG = HERE / "img"
V = cq.Vector


def _old(path):
    spec = importlib.util.spec_from_file_location("ft_model_old", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["ft_model_old"] = mod                      # dataclasses look their module up here
    spec.loader.exec_module(mod)
    return mod


def _pick(parts, prefixes, skip=()):
    return [p for p in parts if p.name.startswith(prefixes) and not p.name.startswith(skip)]


def _pane(parts, view, title, sub, size=(900, 760), opaque=False):
    pl = R.plotter(size)
    if opaque:
        parts = [M.Part(p.name, p.shape, p.color, p.pid, p.sub, p.group, 1.0) for p in parts]
    R.add_parts(pl, parts)
    R.cam(pl, view)
    return R.caption(R.shot(pl), title, sub)


ONLY = set(sys.argv[2:])          # e.g. ef_render.py OLD frame: just those pairs


def _pair(name, before, after, view, t_before, t_after, s_before="", s_after="", opaque=False):
    if ONLY and name not in ONLY:
        return
    a = _pane(before, view, t_before, s_before, opaque=opaque)
    b = _pane(after, view, t_after, s_after, opaque=opaque)
    h = max(a.shape[0], b.shape[0])
    pad = lambda x: np.vstack([x, np.full((h - x.shape[0], x.shape[1], 3), 255, np.uint8)])  # noqa: E731
    img = np.hstack([pad(a), np.full((h, 6, 3), 255, np.uint8), pad(b)])
    IMG.mkdir(exist_ok=True)
    Image.fromarray(img).save(IMG / f"before-after-{name}.png")
    print("wrote", f"before-after-{name}.png")


BOX = ("Saginaw", "Box door", "Poured-in-place", "Quarter-turn latch", "Concealed hinges", "Panel studs")
CUBE = ("Ideal Vacuum 12", "Cube ", "Door hinges", "Door hinge screws", "Door quick", "KF-25 ports", "KF-25 bulkhead",
        "Cube O-rings", "Cube plate screws")
FRAME = ("T-slot", "Gantry", "Front-post", "Frame corner", "Bracket screws", "Drop-in T-nuts", "Brace pivot",
         "Front knee brace")
SAFE = ("Lid interlock", "Door interlock")


def main(old_path):
    O = _old(old_path)
    R._warm_up()
    xc, yc = M.P["deck_c"]
    # the box, FT-1 (lid shut), and the lid's hardware close up
    nb, ob = M.build("FT-1"), O.build("FT-1")
    v_box = dict(pos=(xc - 700, yc - 900, 700), focal=(xc, yc, 40), view_angle=30)
    _pair("box", _pick(ob, BOX), _pick(nb, BOX), v_box, "Before: Saginaw SCE-16EL1208SSLP (PR #294's builder)",
          "After: from Saginaw's STEP (ef_saginaw.py)", "box from the drawing's outside sizes; latch, hinges, studs est.",
          "collar, door pan, poured bead, 2 x SCE-DLSBB (moved), SCE-3918SS hinges and L-pins, collar studs",
          opaque=True)
    L = M.levels("FT-1")
    v_lid = dict(pos=(xc + 330, yc - 420, L["roof_out"] + 260), focal=(xc + 60, yc - 60, L["roof_out"] - 40),
                 view_angle=30)
    hw = ("Quarter-turn latch", "Concealed hinges", "Poured-in-place", "Panel studs", "Deck clamp", "Stud nuts",
          "Lid interlock", "Box door ground", "Saginaw ground")
    _pair("box-hardware", _pick(ob, hw) + _pick(ob, ("Box door",)), _pick(nb, hw) + _pick(nb, ("Box door",)), v_lid,
          "Before: the lid's hardware", "After: latches, hinges, gasket bead, studs, interlock",
          "latch and hinges as blocks; #10 studs; interlock an envelope",
          "D4NS-2CF on the wall, D4DS-K1 on its bracket on the door")
    # the cube, FT-1V
    nc, oc = M.build("FT-1V"), O.build("FT-1V")
    Lc = M.levels("FT-1V")
    v_cube = dict(pos=(xc - 900, yc - 1050, Lc["cube_c"] + 650), focal=(xc, yc, Lc["cube_c"]), view_angle=30)
    _pair("cube", _pick(oc, CUBE + ("KF-25",)), _pick(nc, CUBE), v_cube, "Before: the 12 in. cube (PR #294)",
          "After: from Ideal Vacuum's STEP files (ef_cube.py, ef_parts.py)",
          "a box with square openings, flat plates, a rod for the hinge, KF stubs",
          "P107540 frame, P108171 plates, door on 2 x P106868 (left edge), 4 x P107936, KF-25 U-clamps", opaque=True)
    # the cube's door hardware, close up: hinges on the left edge, the knobs, the KF clamps on the left plate
    dh = ("Door hinges", "Door hinge screws", "Door quick", "Cube front plate", "Cube left plate", "KF-25",
          "Ideal Vacuum 12", "Door interlock")
    v_dh = dict(pos=(xc - 520, yc - 640, Lc["cube_c"] + 260), focal=(xc - 150, yc - 150, Lc["cube_c"] - 10),
                view_angle=30)
    _pair("cube-door", _pick(oc, dh + ("Door hinges",)), _pick(nc, dh), v_dh, "Before: the cube's door (PR #294)",
          "After: 2 x P106868 on the left edge, 4 x P107936, KF-25 U-clamps",
          "one rod for the hinge kit, along the bottom edge", "the door swings 120 deg clear; the knobs use the plate's "
          "own holes and taps", opaque=True)
    # the frame and gantry, FT-1
    v_fr = dict(pos=(xc - 1500, yc - 1700, 900), focal=(xc, yc, 60), view_angle=30)
    _pair("frame", _pick(ob, FRAME), _pick(nb, FRAME), v_fr, "Before: T-slot frame and gantry (PR #294)",
          "After: 80/20 30-3030 / 45-4545 sections, brackets, feet",
          "profiles as a square with four slots; braces Ø30 tubes; feet blocks",
          "braces on 14014 pivots, front knees 30-2565; 30-4302s on the inner faces; our 3/8 in. L feet")
    # close-ups (FT-1): the back-left post's base, and the back-left knee brace
    ux0, ry1, hp, h = xc - 260.0, yc + M.P["rail_dy"], M.P["post"] / 2, 15.0
    zr, zbm = L["under"], L["head_bot"] + 90.0
    v_base = dict(pos=(ux0 + 260, ry1 - 330, zr + 210), focal=(ux0 + 10, ry1 - 10, zr + 30), view_angle=30)   # inside
    _pair("frame-post-base", _pick(ob, FRAME), _pick(nb, FRAME), v_base, "Before: the back-left post's base",
          "After: its inside 30-4302 and the diagonal's 14014", "the diagonal mitred flush, no fastening",
          "the post 7.5 mm in from the rail's end: no room outside; the diagonal's end 68 mm off the post")
    v_knee = dict(pos=(ux0 + 90, ry1 + 420, zbm - 40), focal=(ux0 + 90, ry1, zbm - h - 60), view_angle=30)   # from behind
    _pair("frame-knee", _pick(ob, FRAME), _pick(nb, FRAME), v_knee, "Before: a back knee brace",
          "After: on two 14014 pivots", "mitred 45 deg both ends, no fastening",
          "61.1 mm of 30-3030 between the pivots; the cross-beam's 30-4302 above")
    # the front-left knee brace, from the front, with the collimator it has to clear
    y_f = yc - M.P["rail_dy"] - 62.5
    jk = FRAME + ("Collimator",)
    v_fk = dict(pos=(ux0 + 110, y_f - 430, zbm - 30), focal=(ux0 + 110, y_f, zbm - h - 55), view_angle=30)
    _pair("frame-front-knee", _pick(ob, jk), _pick(nb, jk), v_fk, "Before: a front knee brace",
          "After: 80/20 30-2565 45 deg support", "80 mm, mitred, no fastening",
          "160 mm long edge, an M8 square into each slot; stops at x -152.4, the collimator at -152.3")
    # the fan (FT-1) on its strip on the back-left post
    jf = FRAME + ("Saginaw", "120 mm fan", "Fan strip")
    v_fan = dict(pos=(ux0 - 380, ry1 - 330, 300), focal=(ux0 + 35, ry1 - 55, 30), view_angle=30)
    _pair("fan", _pick(ob, jf), _pick(nb, jf), v_fan, "Before: the enclosure fan (an envelope)",
          "After: Noctua NF-F12 industrialPPC on a strip on the post", "a 120 x 120 x 25 block beside the box, no mount",
          "two back corner holes on the post's slot line: M4s into a 3 mm strip, the strip on two M6s and 13129s")
    # the T-slot sections, end on
    t_old = [M.Part("30 mm (old)", O.tslot((0, 0, 0), "x", 60), "#c3c9cf"),
             M.Part("45 mm (old)", O.tslot45((0, 80, 0), "x", 60), "#c3c9cf")]
    t_new = [M.Part("30-3030", EFT.profile(30, (0, 0, 0), "x", 60), "#c3c9cf"),
             M.Part("45-4545", EFT.profile(45, (0, 80, 0), "x", 60), "#c3c9cf")]
    v_ts = dict(pos=(-260, 40, 140), focal=(30, 40, 0), view_angle=30)
    _pair("tslot", t_old, t_new, v_ts, "Before: the T-slot profiles", "After: 80/20 30-3030 and 45-4545",
          "", "the sections from 80/20's drawings, cavities sized to the stated areas (314.5 / 769.9 mm²)")
    # the interlocks, close up (box)
    v_sw = dict(pos=(xc + 160 + 160, yc - 152.4 - 300, L["roof_out"] + 60), focal=(xc + 160, yc - 160, L["roof_out"] - 30),
                view_angle=30)
    _pair("interlock", _pick(ob, SAFE) + _pick(ob, ("Box door",)), _pick(nb, SAFE) + _pick(nb, ("Box door",)), v_sw,
          "Before: the lid's interlock (an envelope)", "After: Omron D4NS-2CF and D4DS-K1 (Omron's drawings)", "",
          "the switch on the box's front wall, the key on our L-bracket on the lid")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/ef-old/ft_model_old.py")
