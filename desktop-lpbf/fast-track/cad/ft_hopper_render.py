"""#413: before and after views of the Ø40 hopper's outlet (MK-08a/b as folded sheet, cad/vendor/motion-powder/
mp_sheet.py), and its backup shutter (ft_shutter.py).

    python ft_hopper_render.py dump <out.json> [<cad dir>]   # one tree's hopper sections at y = 0 (run once per tree)
    python ft_hopper_render.py section <before.json> <after.json>   # -> ../img/hopper_413_section.png
    python ft_hopper_render.py iso [<cad dir> <label>]        # -> ../img/hopper_413_iso_<label>.png (3D, from below)

`dump` imports the tree's own ft_model and mp_sheet (pass the base branch's cad/ for the before), so each section is
what that tree folds.
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
IMG = HERE.parent / "img"


def _paths(cad):
    cad = pathlib.Path(cad).resolve()
    for p in (cad / "vendor" / "motion-powder", cad, cad.parent / "fab"):
        sys.path.insert(0, str(p))
    return cad


def _section_xz(solid, y=0.0):
    """the solid's section at y as a list of closed (x, z) polylines"""
    import cadquery as cq
    import numpy as np
    sec = cq.Workplane("XZ", origin=(0, y, 0)).add(solid).section()
    out = []
    for f in sec.faces().vals():
        pts = []
        for e in f.outerWire().Edges():
            n = 2 if e.geomType() == "LINE" else 12
            q = [(p.x, p.z) for p in (e.positionAt(t) for t in np.linspace(0, 1, n))]
            if pts and (q[-1][0] - pts[-1][0]) ** 2 + (q[-1][1] - pts[-1][1]) ** 2 < \
                    (q[0][0] - pts[-1][0]) ** 2 + (q[0][1] - pts[-1][1]) ** 2:
                q = q[::-1]                             # the edge runs against the wire
            pts += q
        out.append(pts)
    return out


def dump(out, cad=None):
    cad = _paths(cad or HERE)
    import ft_model as M
    import mp_sheet as S
    f = S.fold("d40")
    secs = {k: _section_xz(f[k]) for k in ("A", "B")}
    d = S.dims("d40")
    res = dict(cad=str(cad), sections=secs, dims={k: v for k, v in d.items() if k != "pid"},
               slit=M.P.get("hopper_slit", 3.0), lip_z=M.P.get("hopper_lip_z", 2.0))
    if cad == HERE:                                     # the shutter is this tree's (#413)
        import ft_shutter as FS
        res["shutter"] = {lab: {n: _section_xz(s_) for n, s_, _, _ in FS.shapes(open_) if "gate" in n}
                          for lab, open_ in (("closed", False), ("lifted", True))}
    pathlib.Path(out).write_text(json.dumps(res))
    print("wrote", out)


def _gap(secs):
    """the slit (narrowest gap between A's and B's lips below z 3) and the lips' lowest z"""
    import math
    a = [p for poly in secs["A"] for p in poly if p[1] < 3.0]
    b = [p for poly in secs["B"] for p in poly if p[1] < 3.0]
    g = min(math.hypot(p[0] - q[0], p[1] - q[1]) for p in a for q in b)
    zlo = min(p[1] for p in a + b)
    return g, zlo


def section(before, after):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, Rectangle
    B, A = json.loads(pathlib.Path(before).read_text()), json.loads(pathlib.Path(after).read_text())
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
    panels = [(axs[0], B, None, "Before: the model until #413 (fab drew a 3.0 slot at z 2)"),
              (axs[1], A, None, "After: re-cut, as the flat folds"),
              (axs[2], A, "shutter", "After, with the backup shutter (M3s)")]
    for ax, D, extra, title in panels:
        for k, col in (("A", "#8a96a3"), ("B", "#b5c0cc")):
            for poly in D["sections"][k]:
                ax.add_patch(Polygon(poly, closed=True, fc=col, ec="#2b3440", lw=0.8))
        ax.add_patch(Circle((-12.0, 1.5), 1.5, fc="#d95f5f", ec="#7a2020", lw=0.8))      # the silicone cord
        ax.add_patch(Rectangle((-14.0, 3.0), 4.0, 9.0, fc="#56606b", ec="#2b3440", lw=0.8))   # the cord clamp
        ax.axhline(0.0, color="#c08a2d", lw=2.0)
        ax.text(-9.5, -1.25, "powder plane", color="#a0701c", fontsize=9)
        g, zlo = _gap(D["sections"])
        ax.annotate("", xy=(-g / 2, zlo - 0.35), xytext=(g / 2, zlo - 0.35),
                    arrowprops=dict(arrowstyle="<->", color="#1b5fae", lw=1.2))
        ax.text(0, -1.25, f"slit {g:.2f} mm", ha="center", color="#1b5fae", fontsize=10)
        ax.annotate("", xy=(4.2, 0.0), xytext=(4.2, zlo), arrowprops=dict(arrowstyle="<->", color="#1b5fae", lw=1.2))
        ax.text(4.5, zlo / 2, f"lips {zlo:.2f} mm up", va="center", color="#1b5fae", fontsize=10)
        if extra and D.get("shutter"):
            for lab, ls, fc in (("closed", "-", "#2c8a4a"), ("lifted", "--", "none")):
                for n, polys in D["shutter"][lab].items():
                    for poly in polys:
                        ax.add_patch(Polygon(poly, closed=True, fc=fc if lab == "closed" else "none",
                                             ec="#1d6b37", lw=1.0, ls=ls, alpha=0.85 if lab == "closed" else 1.0))
            ax.text(-3.6, 9.0, "gate on the slit (solid)\nlifted 3 mm while the\nvibrator runs (dashed)",
                    color="#1d6b37", fontsize=9)
        ax.set_title(title, fontsize=11)
        ax.set_xlim(-16, 12)
        ax.set_ylim(-1.8, 12)
        ax.set_aspect("equal")
        ax.set_xlabel("x across the hopper (mm); the stroke runs to +x")
        ax.grid(alpha=0.25)
    axs[0].set_ylabel("z above the powder plane (mm)")
    fig.suptitle("Ø40 hopper MK-08, section at the middle of the slit (y = 0): walls A (left) and B, the 3 mm silicone "
                 "cord and its clamp", fontsize=12)
    fig.tight_layout()
    IMG.mkdir(exist_ok=True)
    out = IMG / "hopper_413_section.png"
    fig.savefig(out, dpi=110)
    print("wrote", out)


def iso(cad=None, label="after"):
    cad = _paths(cad or HERE)
    import numpy as np
    import pyvista as pv
    import cadquery as cq
    import mp_sheet as S
    import ft_render as R
    f = S.fold("d40")
    see_in = label == "after_shutter"                     # the walls see-through, to show the gate in the V
    wo = 0.28 if see_in else 1.0
    items = [(f["A"], "#9aa6b2", wo), (f["B"], "#c3ccd6", wo), (f["rivets"], "#56606b", 1.0)]
    cord = cq.Solid.makeCylinder(1.5, 46.0, cq.Vector(-12.0, -23.0, 1.5), cq.Vector(0, 1, 0))
    items.append((cord, "#d95f5f", 1.0))
    sh = []
    if label.startswith("after"):
        try:
            import ft_shutter as FS
            if label == "after_shutter":
                sh = [(s_, "#2c8a4a" if "gate" in n else ("#202428" if "solenoid," in n else "#7d8790"), 1.0)
                      for n, s_, _, _ in FS.shapes(open_=True)]
        except ImportError:
            pass
    pl = R.plotter((1100, 820))
    for s_, col, op in items + sh:
        m = R.tess(s_, 0.05, 0.2)
        if m is None:
            continue
        pl.add_mesh(m, color=R.hex2rgb(col), opacity=op, **R.MAT)
        fe = m.extract_feature_edges(feature_angle=40, boundary_edges=False, non_manifold_edges=False,
                                     manifold_edges=False)
        if fe.n_points:
            pl.add_mesh(fe, color=(0.12, 0.13, 0.15), line_width=1.0, opacity=0.5)
    if see_in:
        plane = pv.Plane(center=(0, 0, -0.01), direction=(0, 0, 1), i_size=60, j_size=80)
        pl.add_mesh(plane, color=(0.86, 0.72, 0.45), opacity=0.5)
    pl.camera.position = (-38, -62, -52) if not see_in else (-75, -95, 62)
    pl.camera.focal_point = (0, -4, 3) if not see_in else (0, 0, 22)
    pl.camera.up = (0, 0, 1)
    pl.camera.view_angle = 30
    img = pl.screenshot(return_img=True)
    pl.close()
    titles = {"before": ("Before: MK-08 as modeled until #413, seen from below",
                         "3.46 mm between the lips' tips (fab drew a 3.0 mm slot), lips 2.0 mm up; this model closed "
                         "the V's ends, fab's flat pattern for wall A did not"),
              "after": ("After: MK-08 re-cut (#413), seen from below", "1.5 mm slit, lips 1.0 mm up, as the flat "
                        "folds; wall A's end walls carry the V's trapezoids in the flat pattern too"),
              "after_shutter": ("After, with the backup shutter (parts.csv M3s, not in the first order)",
                                "gate (green) lifted 3 mm on a wire frame by a 12 V pull solenoid on a clip-on bridge; "
                                "wired across the vibrator motor")}
    t, sub = titles[label]
    img = R.caption(img, t, sub)
    IMG.mkdir(exist_ok=True)
    out = IMG / f"hopper_413_iso_{label}.png"
    from PIL import Image
    Image.fromarray(np.asarray(img)).save(out)
    print("wrote", out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "dump":
        dump(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == "section":
        section(sys.argv[2], sys.argv[3])
    elif cmd == "iso":
        iso(sys.argv[2] if len(sys.argv) > 2 else None, sys.argv[3] if len(sys.argv) > 3 else "after")
