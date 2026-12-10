"""Before/after stills of the laser source and beam path (#348): each part as the fast-track model drew it before the
reconstruction (PR #294's head when #348 started, BEFORE_REF) and as it is drawn now (lo_parts.py placed by
ft_model.py), from the same camera, side by side.

    xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_render.py [group ...]
      group: train laser head collimator lens dump (default: all)

Writes desktop-lpbf/fast-track/img/lo-<group>.png. The "before" model is read from git (git show BEFORE_REF:...).
"""
from __future__ import annotations

import math
import pathlib
import subprocess
import sys
import types

import numpy as np
import pyvista as pv
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1]
REPO = CAD.parents[2]
sys.path.insert(0, str(CAD))
import ft_model as M  # noqa: E402
import ft_render as R  # noqa: E402

pv.OFF_SCREEN = True
IMG = CAD.parent / "img"
BEFORE_REF = "99c41ed5"            # claude/desktop-lpbf-fast-track when #348 branched (2026-12-10)
PW, PH = 760, 560                  # one panel

# group: (state, before prefixes, after prefixes, faint context prefixes, views (camera direction from the target, zoom),
#         title, subtitle)
GROUPS = {
    "train": ("FT-1", ("IPG YLR", "Fibre bend restrictor", "Process fibre", "Collimator", "SCANLAB hurrySCAN",
                       "hurrySCAN", "LINOS", "PC with", "Rotary-vane"),
              ("IPG YLR", "Fibre bend restrictor", "IPG labels", "Process fibre", "Collimator", "SCANLAB hurrySCAN",
               "hurrySCAN", "LINOS", "PC with", "Rotary-vane"),
              ("Gantry", "Bench top", "Saginaw", "T-slot base", "Scan-head flange"),
              [((-0.55, -1.0, 0.55), 1.0)],
              "Laser to lens, FT-1", "4U box with the fiber out of its front (before); the 6U water-cooled chassis with "
              "the fiber out of its back, 4 bends at R 145 to the vertical collimator (after)"),
    "laser": ("S1", ("IPG YLR", "Fibre bend restrictor"),
              ("IPG YLR", "Fibre bend restrictor", "IPG labels", "Keep-out: the laser"), (),
              [((-0.7, -1.0, 0.55), 1.0), ((0.9, 1.0, 0.6), 1.0)],
              "IPG YLR-400-SM-EOS (L1), front and back",
              "before: a 4U box, depth est.; after: IPG's 6U water-cooled chassis from the cabinet table and the listing's "
              "photos (rack ears, handles, LEDs, rear block with the water, the connector strip, the ribbed restrictor)"),
    "head": ("FT-1", ("SCANLAB hurrySCAN", "hurrySCAN", "Collimator", "LINOS", "Head cables"),
             ("SCANLAB hurrySCAN", "hurrySCAN", "Keep-out: the head", "Collimator", "LINOS", "Head cables"),
             ("Scan-head flange plate",),
             [((-1.0, 0.75, 0.45), 1.0), ((-0.75, -1.0, 0.35), 1.0)],
             "SCANLAB hurrySCAN 25 (L3) with its input stack and the collimator",
             "after: sockets and their labels on the entrance face, push-ins on top, the stack as photographed (block "
             "square to the housing, kinematic mount on its chamfer, input plate on top), the collimator vertical"),
    "collimator": ("FT-1", ("Collimator",), ("Collimator", "hurrySCAN input plate"), ("hurrySCAN 45", "SCANLAB"),
                   [((-1.0, -0.8, 0.5), 1.0)],
                   "Collimator (L1's own) and its adapter (MK-22b)",
                   "before: Ø40 x 110 (a QBH collimator, L2); after: IPG's collimator affixed to the fiber, Ø27 est., "
                   "in a slit-sleeve adapter on the input plate's Ø35 port"),
    "lens": ("FT-1", ("LINOS",), ("LINOS",), (), [((-1.0, -1.0, 0.35), 1.0), ((-0.6, -0.8, -0.8), 1.0)],
             "LINOS F-Theta-Ronar 4401-288-000-20 (L4), f = 254 mm",
             "after: the datasheet's M85 x 1 nose, 45 deg cone, Ø118 body and the knurled ring holding the protective glass"),
    "dump": ("S2", ("Water-cooled beam dump", "Dump"),
             ("Water-cooled beam dump", "Dump", "Flowmeter", "Thermocouple tees"), ("Deck plate", "Saginaw"),
             [((0.8, -1.0, 0.75), 1.0)],
             "EKSMA 990-0820 beam dump and the calorimetric check (L9), S2",
             "after: the dump to its drawing on barb elbows and a 28 mm stand (MK-31); a type-T tee in each line, the "
             "flowmeter in the return, both off the PC's footprint"),
}


def before_model():
    """ft_model.py as it was at BEFORE_REF, imported under another name (it resolves its paths from __file__)."""
    src = subprocess.check_output(["git", "-C", str(REPO), "show", f"{BEFORE_REF}:desktop-lpbf/fast-track/cad/ft_model.py"])
    mod = types.ModuleType("ft_model_before")
    mod.__file__ = str(CAD / "ft_model.py")
    sys.modules["ft_model_before"] = mod
    exec(compile(src, f"{BEFORE_REF}:ft_model.py", "exec"), mod.__dict__)  # noqa: S102  (our own file at a commit)
    return mod


def pick(parts, prefixes):
    return [p for p in parts if p.name.startswith(tuple(prefixes))]


def bbox(parts):
    bbs = [p.shape.BoundingBox() for p in parts]
    lo = np.array([min(b.xmin for b in bbs), min(b.ymin for b in bbs), min(b.zmin for b in bbs)])
    hi = np.array([max(b.xmax for b in bbs), max(b.ymax for b in bbs), max(b.zmax for b in bbs)])
    return lo, hi


def panel(parts, faint, c, rad, view, title):
    d, zoom = view
    pl = R.plotter((PW, PH))
    R.add_parts(pl, faint, opac={R.key(p): 0.12 for p in faint}, edges=False)
    R.add_parts(pl, parts)
    dv = np.array(d, float) / np.linalg.norm(d)
    va = 28.0
    dist = rad / math.tan(math.radians(va / 2)) * 1.02 / zoom
    pl.camera.position = tuple(c + dv * dist)
    pl.camera.focal_point = tuple(c)
    pl.camera.up = (0, 0, 1)
    pl.camera.view_angle = va
    img = R.shot(pl)
    return R.caption(img, title)


def render(group, before, cache):
    st, bpre, apre, fpre, views, title, sub = GROUPS[group]
    if ("b", st) not in cache:
        cache[("b", st)] = before.build(st)
        cache[("a", st)] = M.build(st)
    bp, ap = pick(cache[("b", st)], bpre), pick(cache[("a", st)], apre)
    fb, fa = pick(cache[("b", st)], fpre), pick(cache[("a", st)], fpre)
    (lb, hb), (la, ha) = bbox(bp), bbox(ap)
    rad = max(np.linalg.norm(hb - lb), np.linalg.norm(ha - la)) / 2
    if group == "train":                    # the same frame for both: the machine stays put, the laser moved
        lu, hu = bbox(bp + ap)
        cb = ca = (lu + hu) / 2
        rad = np.linalg.norm(hu - lu) / 2
    else:                                   # each on its own center, at the same scale
        cb, ca = (lb + hb) / 2, (la + ha) / 2
    rows = []
    for v in views:
        left = panel(bp, fb, cb, rad, v, f"before ({BEFORE_REF})")
        right = panel(ap, fa, ca, rad, v, "after (#348)")
        gap = np.full((left.shape[0], 8, 3), 255, np.uint8)
        rows.append(np.hstack([left, gap, right]))
    grid = np.vstack([np.vstack([r, np.full((8, r.shape[1], 3), 255, np.uint8)]) for r in rows])[:-8]
    out = R.caption(grid, title, sub)
    IMG.mkdir(exist_ok=True)
    path = IMG / f"lo-{group}.png"
    Image.fromarray(out).save(path, optimize=True)
    print(path.relative_to(REPO), f"{len(bp)} -> {len(ap)} parts", flush=True)


def main():
    groups = sys.argv[1:] or list(GROUPS)
    before = before_model()
    cache = {}
    for g in groups:
        render(g, before, cache)


if __name__ == "__main__":
    main()
