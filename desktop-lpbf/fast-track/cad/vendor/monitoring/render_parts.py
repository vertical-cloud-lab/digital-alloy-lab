"""Before/after stills of the monitoring parts (issue 353). Left: what ft_model drew before, at PR 294's head (99c41ed),
saved by before_dump.py. Right: the parts drawn to the makers' numbers (mon_parts.py), in place, under the same
camera. Nearby parts are drawn faint on both sides for context.

    git worktree add /tmp/base 99c41ed5
    (cd /tmp/base/desktop-lpbf/fast-track/cad && python3 <this dir>/before_dump.py /tmp/mon/before)
    xvfb-run -a python3 render_parts.py /tmp/mon/before        # writes img/*.png
    xvfb-run -a python3 render_parts.py /tmp/mon/before mon6-patches-ft-1,mon10-closed-loop-box   # only these
"""
from __future__ import annotations

import json
import pathlib
import sys

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import ft_model as M  # noqa: E402
import ft_render as R  # noqa: E402

BEFORE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/mon/before")
ONLY = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
OUT = HERE / "img"
CTX_SKIP = ("Bench top", "T-slot base", "Gantry", "IPG YLR", "Process fiber")

GROUPS = [
    ("mon1-camera-ft-1", "MON1 layer camera on FT-1T3's door: 8 mm lens", "FT-1",
     ("Camera port", "Layer camera", "Camera post"), (-1.0, -1.25, 0.55)),
    ("mon1-camera-ft-0", "MON1 layer camera on FT-0's door: 16 mm lens", "FT-0",
     ("Camera port", "Layer camera", "Camera post"), (-1.0, -1.25, 0.55)),
    ("mon1-camera-ft-1v", "MON1 layer camera on FT-1V's cube: 25 mm lens", "FT-1V",
     ("Camera port", "Layer camera", "Camera post"), (-1.0, -1.25, 0.55)),
    ("mon2-light-ft-1", "MON2 raking light from -x at 15 deg (FT-1)", "FT-1",
     ("Raking light from -x", "Light port ring and window (MK-21, MON2)"),
     (-1.0, -0.9, 0.6)),
    ("mon3-light-ft-1", "MON3 raking light from -y at 30 deg (FT-1)", "FT-1",
     ("Raking light from -y", "Light port ring and window (MK-21, MON3)"),
     (-0.9, -1.0, 0.6)),
    ("mon4-photodiode-ft-1", "MON4 coaxial photodiode on the input-mirror block's back face (FT-1)", "FT-1",
     ("Photodiode branch",), (-0.8, -1.2, 0.7)),
    ("mon5-ae-ft-1", "MON5 acoustic-emission sensor on the rod-end block (FT-1)", "FT-1", ("AE sensor", "AE cable"),
     (1.0, -1.2, 0.5)),
    ("mon6-patches-ft-1", "MON6 patch thermocouples on the beam tube and the window ring (FT-1)", "FT-1",
     ("Surface thermocouples",), (1.0, -1.1, 0.45)),
    ("mon6-patches-ft-1v", "MON6 patch thermocouples on FT-1V's short beam tube and window ring", "FT-1V",
     ("Surface thermocouples",), (1.0, -1.1, 0.45)),
    ("mon6-box-air-ft-1", "MON6 box-air probe through its bulkhead union in the box's back wall (FT-1)", "FT-1",
     ("Box-air",), (0.9, 1.2, 0.5)),
    ("mon8-picoscope", "MON8 PicoScope 4824A on the bench", "FT-1", ("Digitizer",), (-0.5, -1.3, 0.8)),
    ("mon10-closed-loop-box", "MON10 closed-loop box (new; lid lifted): Red Pitaya, front-end board, enable relay",
     "FT-1", ("Closed-loop box", "Red Pitaya", "Front-end board", "Standoffs"), (-0.6, -1.3, 1.1)),
    ("led-drivers", "LEDD1B drivers for MON2 and MON3 (new) on the bench", "FT-1", ("LED drivers",), (-0.6, -1.3, 0.9)),
    ("l9b-step-response-s2", "L9b (new, S2): DET10A2 with an SM1L20 hood on a post, aimed into the beam dump's mouth",
     "S2", ("Step-response",), (0.2, -1.3, 0.75)),
]


def _bb(shapes):
    bbs = [s.BoundingBox() for s in shapes]
    return np.array([min(b.xmin for b in bbs), max(b.xmax for b in bbs), min(b.ymin for b in bbs),
                     max(b.ymax for b in bbs), min(b.zmin for b in bbs), max(b.zmax for b in bbs)])


def _add(pl, shape, color, opacity=1.0, edges=True):
    m = R.tess(shape, 0.15, 0.2)
    if m is None:
        return
    pl.add_mesh(m, color=R.hex2rgb(color), opacity=opacity, **R.MAT)
    if edges and opacity > 0.3:
        fe = m.extract_feature_edges(feature_angle=40, boundary_edges=False, non_manifold_edges=False,
                                     manifold_edges=False)
        if fe.n_points:
            pl.add_mesh(fe, color=(0.12, 0.13, 0.15), line_width=1.0, opacity=0.45)


def main():
    OUT.mkdir(exist_ok=True)
    idx = json.load(open(BEFORE / "index.json")) if (BEFORE / "index.json").exists() else {}
    built = {}
    for slug, title, state, prefixes, view in GROUPS:
        if ONLY and slug not in ONLY:
            continue
        if state not in built:
            built[state] = M.build(state)
        parts = built[state]
        after = [p for p in parts if p.name.startswith(prefixes)]
        before = [(r, cq.Shape.importBrep(str(BEFORE / r["file"]))) for r in idx.get(state, [])
                  if r["name"].startswith(prefixes)]
        shapes = [p.shape for p in after] + [s for _, s in before]
        bb = _bb(shapes)
        pad = 25.0
        ctx = []
        for p in parts:
            if p in after or p.sub == "monitoring" or p.name.startswith(CTX_SKIP):
                continue
            b = p.shape.BoundingBox()
            if (b.xmax > bb[0] - pad and b.xmin < bb[1] + pad and b.ymax > bb[2] - pad and b.ymin < bb[3] + pad
                    and b.zmax > bb[4] - pad and b.zmin < bb[5] + pad):
                ctx.append(p)
        c = np.array([(bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2, (bb[4] + bb[5]) / 2])
        diag = float(np.linalg.norm(bb[1::2] - bb[0::2]))
        d = np.array(view) / np.linalg.norm(view)
        pos = c + d * diag * 2.2
        two = bool(before)
        pl = pv.Plotter(off_screen=True, shape=(1, 2) if two else (1, 1), window_size=(1600 if two else 900, 700),
                        lighting="three lights", border=False)
        panels = [("before", before), ("after", after)] if two else [("after", after)]
        for k, (which, items) in enumerate(panels):
            pl.subplot(0, k)
            pl.set_background("#f7f9fb", top="#dce5ee")
            for p in ctx:
                try:
                    _add(pl, p.shape.intersect(cq.Solid.makeBox(*(bb[1::2] - bb[0::2] + 2 * pad),
                                                                 pnt=cq.Vector(*(bb[0::2] - pad)))),
                         "#c9ced4", 0.22, edges=False)
                except Exception:              # noqa: BLE001  (a context part that will not cut is left out)
                    pass
            if which == "before":
                for r, s in items:
                    _add(pl, s, r["color"], r["opacity"])
            else:
                for p in items:
                    _add(pl, p.shape, p.color, 0.35 if "lid" in p.name else p.opacity)
            pl.add_text(which, position="upper_left", font_size=12, color="#26323f")
            pl.camera.position = tuple(pos)
            pl.camera.focal_point = tuple(c)
            pl.camera.up = (0, 0, 1)
            pl.camera.view_angle = 30
        img = pl.screenshot(return_img=True)
        pl.close()
        vb = sum(s.Volume() for _, s in before) / 1000 if before else 0.0
        va = sum(p.shape.Volume() for p in after) / 1000
        sub = (f"before: {len(before)} part(s), {vb:.0f} cm3 (ft_model at 99c41ed); after: {len(after)} part(s), "
               f"{va:.0f} cm3 (mon_parts.py)") if before else f"{len(after)} part(s), {va:.0f} cm3 (mon_parts.py); not drawn before"
        Image.fromarray(R.caption(img, title, sub)).save(OUT / f"{slug}.png")
        print("wrote", slug, flush=True)


if __name__ == "__main__":
    R._warm_up()
    main()
