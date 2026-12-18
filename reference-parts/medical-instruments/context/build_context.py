"""Context view for the medical-instruments field (issue 580): printed dental frameworks in the mouth.

Two jaws side by side, gums and natural teeth ghosted (the occluders), the printed metal parts opaque:
- lower jaw (Kennedy class I, both molar pairs missing): a printed CoCr removable partial denture framework with a
  lingual bar, occlusal rests and clasps on the second premolars, and retention mesh over the empty ridges;
- upper jaw: a printed CoCr three-unit bridge framework (first premolar to first molar, pontic at the second
  premolar) on the left and a single metal-ceramic coping, with its porcelain ghosted, on the right first molar.

The parts are drawn here with the same helpers as their reconstructions (`_lib/dental.py`), at the sizes of the
catalog's parts (0.5 mm copings, 3 x 3.5 mm connectors, a 4.5 x 2.2 mm half-pear lingual bar); the jaw itself is a
simplified illustration built from mean tooth sizes. Run with the CadQuery env:

    python context/build_context.py          # writes context/context.png
"""
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
import numpy as np  # noqa: E402

import dental as D  # noqa: E402

OUT = Path("/tmp/context-medical-instruments")
OUT.mkdir(exist_ok=True)

# arch through the tooth centers (illustrative; mean adult arches are about 55-60 mm across the second molars)
MAND_W, MAND_D = 56.0, 38.0
MAX_W, MAX_D = 60.0, 42.0
P = 2.6  # arch exponent: a rounder front than a parabola


def place(shape, x, y, ang):
    return shape.rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, 0))


def ridge(width, depth, w=11.0, h=9.0):
    """Gum and alveolar ridge: a rounded-top section swept along the arch, its crest at z = 0."""
    n = 14
    prof = [(-w / 2, -h), (w / 2, -h)] + [(w / 2 * math.cos(math.pi * i / n), 0.9 * math.sin(math.pi * i / n) - 0.9)
                                          for i in range(n + 1)]
    return D.sweep_profile_along(D.arch_points(width, depth, n=31, p=P), prof, 0.0)


def tooth(name, md, bl, h):
    cusps = 4 if "molar" in name and "pre" not in name else 2 if "premolar" in name else 1
    return D.anatomic_crown(md, bl, h, cusps=cusps)


def teeth_on(teeth, width, depth):
    out = {}
    for side, name, x, y, ang, md, bl, h, t in D.place_teeth_on_arch(teeth, width, depth, P):
        out[("L" if side > 0 else "R") + " " + name] = (x, y, ang, md, bl, h, name, t)
    return out


def inward(x, y, width, depth, d):
    """Point d mm toward the inside of the arch from (x, y) (numerical normal of the arch at x)."""
    t = 2 * x / width
    e = 1e-4
    xa, ya = D.arch_point(t - e, width, depth, P)
    xb, yb = D.arch_point(t + e, width, depth, P)
    tx, ty = xb - xa, yb - ya
    L = math.hypot(tx, ty)
    nx, ny = ty / L, -tx / L  # right normal of increasing t: points to the inside for this arch
    return x + d * nx, y + d * ny


def export(shape, name):
    p = OUT / f"{name}.stl"
    cq.exporters.export(shape, str(p), tolerance=0.05, angularTolerance=0.2)
    return p


def build():
    files = {}
    # ---------------- lower jaw (Kennedy class I) with an RPD framework
    files["mand_gum"] = export(ridge(MAND_W, MAND_D), "mand_gum")
    allm = teeth_on(D.MAND_TEETH, MAND_W, MAND_D)
    present = {k: v for k, v in allm.items() if not k.endswith(" molar") or "premolar" in k}
    tl = None
    for k, (x, y, ang, md, bl, h, name, t) in present.items():
        tt = place(tooth(name, md, bl, h), x, y, ang - 90)
        tl = tt if tl is None else tl.union(tt)
    files["mand_teeth"] = export(tl, "mand_teeth")
    tL = allm["L second premolar"][7]
    tR = allm["R second premolar"][7]
    # lingual bar: lingual of the teeth (5.5 mm in from their centers), its top 3 mm below the gingival margin
    bar_pts = D.arch_points(MAND_W, MAND_D, n=31, t0=tR, t1=tL, inset=6.2, p=P)
    rpd = D.sweep_profile_along(bar_pts, D.half_pear(4.5, 2.2), -7.6)
    for side, end in (("L", bar_pts[-1]), ("R", bar_pts[0])):
        x, y, ang, md, bl, h, name, t = allm[f"{side} second premolar"]
        s = 1 if side == "L" else -1
        tx, ty = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        if side == "R":
            tx, ty = -tx, -ty
        # (tx, ty) now points distally (away from the midline) along the arch
        rx, ry = x + tx * md * 0.30, y + ty * md * 0.30
        rest = place(cq.Workplane("XY").box(2.6, 3.4, 1.1), 0, 0, ang).translate((rx, ry, h - 1.0))
        # minor connector: down the lingual (inside) surface to the bar
        lx, ly = inward(x + tx * md * 0.3, y + ty * md * 0.3, MAND_W, MAND_D, bl / 2 + 0.6)
        mc = D.tapered_arm([(rx, ry), (lx, ly)], h - 1.2, 1.8, 1.8)
        post = cq.Workplane("XY").circle(1.0).extrude(h - 1.2 + 6.0).translate((lx, ly, -6.0))
        foot = D.tapered_arm([(lx, ly), end], -5.0, 2.0, 2.0)
        # circumferential clasp: from the rest around the buccal surface to the mesiobuccal undercut
        bx, by = inward(x, y, MAND_W, MAND_D, -(bl / 2 + 0.45))  # buccal side
        r = max(md, bl) / 2 + 0.35
        a_b = math.degrees(math.atan2(by - y, bx - x))
        a_d = math.degrees(math.atan2(ty, tx))
        span = ((a_b - a_d + 180) % 360) - 180
        arm = D.tapered_arm(D.arc_points(x, y, r, a_d, a_d + 2 * span * 0.95, 11), h * 0.42, 1.4, 0.8)
        # retention mesh over the missing molars, 0.6 mm above the ridge crest, and its link to the minor connector
        m0, m1 = (allm[f"{side} first molar"][7], allm[f"{side} second molar"][7] + 0.06 * s)
        mesh_pts = D.arch_points(MAND_W, MAND_D, n=12, t0=m0 - 0.05 * s, t1=m1, p=P)
        mesh = D.mesh_strip(mesh_pts, 0.6, 6.5, 1.3, 0.9, 3.2)
        link = D.tapered_arm([(lx, ly), inward(*mesh_pts[0], MAND_W, MAND_D, 3.25)], 0.9, 1.6, 1.6)
        for piece in (rest, mc, post, foot, arm, mesh, link):
            rpd = rpd.union(piece)
    files["rpd"] = export(rpd, "rpd")

    # ---------------- upper jaw with a bridge and a coping (shown occlusal side up)
    files["max_gum"] = export(ridge(MAX_W, MAX_D), "max_gum")
    allt = teeth_on(D.MAX_TEETH, MAX_W, MAX_D)
    bridge_keys = ["L first premolar", "L second premolar", "L first molar"]
    crown_key = "R first molar"
    tu = None
    for k, (x, y, ang, md, bl, h, name, t) in allt.items():
        if k in bridge_keys or k == crown_key:
            continue
        tt = place(tooth(name, md, bl, h), x, y, ang - 90)
        tu = tt if tu is None else tu.union(tt)
    files["max_teeth"] = export(tu, "max_teeth")
    br, centers = None, []
    for k in bridge_keys:
        x, y, ang, md, bl, h, name, t = allt[k]
        if "second premolar" in k:
            u = D.pontic(md * 0.86, bl * 0.80, h * 0.80, ridge_lap=0.8, cusps=2)
        else:
            u, _ = D.revolved_coping(D.die_profile(min(md, bl) * 0.78, min(md, bl) * 0.62, h * 0.70, "chamfer", 0.4,
                                                   0.6), 0.5, 0.05)
        br = place(u, x, y, ang - 90) if br is None else br.union(place(u, x, y, ang - 90))
        centers.append((x, y, h))
    for (x0, y0, h0), (x1, y1, h1) in zip(centers[:-1], centers[1:]):
        br = br.union(D.connector((x0, y0), (x1, y1), 3.0, 3.5, min(h0, h1) * 0.45))
    files["bridge"] = export(br, "bridge")
    x, y, ang, md, bl, h, name, t = allt[crown_key]
    cop, _ = D.revolved_coping(D.die_profile(min(md, bl) * 0.78, min(md, bl) * 0.62, h * 0.70, "chamfer", 0.4, 0.6),
                               0.5, 0.05)
    files["coping"] = export(place(cop, x, y, ang - 90), "coping")
    files["porcelain"] = export(place(tooth(name, md, bl, h), x, y, ang - 90), "porcelain")
    return files


def render(files, png):
    os.environ.setdefault("DISPLAY", ":97")
    import trimesh
    import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
    import vtkmodules.vtkInteractionStyle  # noqa: F401
    from vtkmodules.vtkCommonCore import vtkPoints
    from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
    from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
    from vtkmodules.vtkRenderingCore import (vtkActor, vtkLightKit, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow,
                                             vtkWindowToImageFilter)
    from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def actor(path, color, opacity, shift=(0, 0, 0), flip=False):
        m = trimesh.load(path, force="mesh")
        V = np.asarray(m.vertices, float)
        if flip:  # the upper jaw: teeth point down
            V = V * np.array([1, 1, -1])
        V = V + np.array(shift)
        F = np.asarray(m.faces, np.int64)
        if flip:
            F = F[:, ::-1]
        pts = vtkPoints()
        pts.SetData(numpy_to_vtk(V, deep=True))
        cells = vtkCellArray()
        cells.SetCells(len(F), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(F), 1), 3), F]).ravel(), deep=True))
        poly = vtkPolyData()
        poly.SetPoints(pts)
        poly.SetPolys(cells)
        nrm = vtkPolyDataNormals()
        nrm.SetInputData(poly)
        nrm.SetFeatureAngle(40)
        nrm.Update()
        mp = vtkPolyDataMapper()
        mp.SetInputConnection(nrm.GetOutputPort())
        a = vtkActor()
        a.SetMapper(mp)
        p = a.GetProperty()
        p.SetColor(*color)
        p.SetOpacity(opacity)
        p.SetSpecular(0.35 if opacity > 0.9 else 0.05)
        p.SetSpecularPower(40)
        return a

    panels = [
        ("Lower jaw: printed CoCr partial-denture framework (lingual bar, rests, clasps, retention mesh)",
         [("mand_gum", (0.93, 0.62, 0.62), 0.22, False), ("mand_teeth", (0.97, 0.95, 0.88), 0.30, False),
          ("rpd", (0.55, 0.58, 0.64), 1.0, False)], (0.0, -1.25, 1.35)),
        ("Upper jaw (drawn occlusal side up): printed CoCr 3-unit bridge framework (patient's left, image right) "
         "and a single coping under ghosted porcelain (patient's right first molar)",
         [("max_gum", (0.93, 0.62, 0.62), 0.22, False), ("max_teeth", (0.97, 0.95, 0.88), 0.30, False),
          ("bridge", (0.55, 0.58, 0.64), 1.0, False), ("coping", (0.55, 0.58, 0.64), 1.0, False),
          ("porcelain", (0.97, 0.95, 0.88), 0.28, False)], (0.0, -1.25, 1.35)),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.2), dpi=110)
    for ax, (title, items, view) in zip(axes, panels):
        ren = vtkRenderer()
        ren.SetBackground(1, 1, 1)
        ren.SetUseDepthPeeling(1)
        ren.SetMaximumNumberOfPeels(60)
        ren.SetOcclusionRatio(0.0)
        for key, col, op, flip in items:
            ren.AddActor(actor(files[key], col, op, flip=flip))
        kit = vtkLightKit()
        kit.AddLightsToRenderer(ren)
        win = vtkRenderWindow()
        win.SetOffScreenRendering(1)
        win.SetAlphaBitPlanes(1)
        win.SetMultiSamples(0)
        win.AddRenderer(ren)
        win.SetSize(760, 640)
        cam = ren.GetActiveCamera()
        cam.SetFocalPoint(0, MAND_D * 0.45, 0)
        vd = np.array(view) / np.linalg.norm(view)
        cam.SetPosition(*(np.array([0, MAND_D * 0.45, 0]) + vd * 200))
        cam.SetViewUp(0, 0, 1)
        cam.SetParallelProjection(1)
        ren.ResetCamera()
        cam.SetParallelScale(cam.GetParallelScale() * 0.80)
        win.Render()
        w2i = vtkWindowToImageFilter()
        w2i.SetInput(win)
        w2i.SetInputBufferTypeToRGB()
        w2i.ReadFrontBufferOff()
        w2i.Update()
        img = w2i.GetOutput()
        nx, ny, _ = img.GetDimensions()
        arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(ny, nx, 3)[::-1]
        mmpp = 2 * cam.GetParallelScale() / 640
        win.Finalize()
        ax.imshow(arr)
        ax.set_axis_off()
        import textwrap
        ax.set_title("\n".join(textwrap.wrap(title, 62)), fontsize=10)
        L = 10.0
        ax.plot([30, 30 + L / mmpp], [arr.shape[0] - 28] * 2, color="#222222", lw=3)
        ax.text(30 + L / mmpp / 2, arr.shape[0] - 40, "10 mm", ha="center", fontsize=9)
    fig.suptitle("Where this field's printed parts sit: metal-AM dental frameworks in the mouth (gums and natural "
                 "teeth ghosted; illustrative jaw from mean tooth sizes)", fontsize=11, y=0.985)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(png, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    f = build()
    render(f, HERE / "context.png")
    print("wrote", HERE / "context.png")
