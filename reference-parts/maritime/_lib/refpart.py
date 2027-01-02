"""Shared helpers for the reference-part reconstructions (aerospace issue 430; this copy: maritime, issue 574).

Copied from vertical-cloud-lab/aerospace-am-reference-parts@561a5fa (_lib/refpart.py). Changes in this copy, all
backward compatible: marine alloys added to DENSITY, and RECONSTRUCTION.md points at the field's release zip for
the STEP and STL files when RELEASE_ZIP_URL is set (they are not kept in git here).

Every part folder has a `build.py` that defines its dimensions as `Dim` records (value, source, uncertainty),
builds the solid with CadQuery and calls `finish()`, which writes:

- `<slug>.step` and `<slug>.stl` (full scale, mm),
- `render.png` (an orthographic isometric view and a half section, with a scale bar),
- `part.yaml` (sources, every dimension with its source and uncertainty, model extents, FT-1 fit).

Run a part with the CadQuery environment: `python <slug>/build.py`.
Renders use VTK on a virtual display (`DISPLAY=:97` by default; start `Xvfb :97 -screen 0 1600x1200x24`).
"""
from __future__ import annotations

import datetime as dt
import math
import os
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

import cadquery as cq
from cadquery.occ_impl.shapes import compound as _compound
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.GProp import GProp_GProps


def volume_mm3(shape) -> float:
    """Volume of a fine triangulation: absolute chord tolerance of 1/5000 of the bounding-box diagonal (at least
    0.005 mm), meshed on a copy so the shape's own mesh is untouched. Neither of OCC's exact integrations can be
    trusted on the spline solids here (2026-12-18): Shape.Volume() (fixed Gauss order) came out 30 % low on the DEEP
    blade section's lofted periodic splines and 2 % low on the 350 t hook's extruded spline outline, and the adaptive
    BRepGProp.VolumeProperties_s(shape, props, eps) did not converge on the hook (209e6 to 222e6 mm3 for eps 1e-3 to
    1e-9, against a mesh volume that stays at 194.37e6 mm3 from 0.4 mm down to 0.02 mm chords). The mesh volume
    converged to 0.05 % on every part checked."""
    s = shape.val() if isinstance(shape, cq.Workplane) else shape
    bb = s.BoundingBox()
    tol = max(0.005, math.dist((bb.xmin, bb.ymin, bb.zmin), (bb.xmax, bb.ymax, bb.zmax)) / 5000)
    c = s.copy()
    BRepMesh_IncrementalMesh(c.wrapped, tol, False, 0.05, True)
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(c.wrapped, props, False, False, True)  # all shells, all faces, from the triangulation
    return float(props.Mass())


def export_stl(shape, path, tol, angtol):
    """STL with an absolute chord tolerance (mm). cq.exporters.export meshes with a tolerance relative to each face's
    size, which drew large curved faces (propeller blades, hooks) as a few flat facets: up to 14 % of the volume was
    missing (2026-12-18)."""
    s = _compound(*shape) if isinstance(shape, cq.Workplane) else shape
    s.exportStl(str(path), tol, angtol, False, relative=False)
    # drop the zero-area triangles OCC leaves where faces meet at a point: they open an otherwise closed mesh (10 of the
    # 16 maritime STLs that were not watertight on 2026-12-18 were closed by this alone)
    import trimesh
    m = trimesh.load(str(path), force="mesh")
    keep = m.nondegenerate_faces()
    if not keep.all():
        m.update_faces(keep)
        m.remove_unreferenced_vertices()
        m.export(str(path))


# --------------------------------------------------------------------------------------------------------------
# FT-1's beds (desktop-lpbf/fast-track/README.md on claude/desktop-lpbf-fast-track, read 2026-12-13):
# the T3 plate is 112 x 51 mm with 11 mm builds; the D40 plate is 39.8 mm across with 15 mm builds (20 mm piston
# travel); a D25 sleeve takes a 24.8 mm plate. The usable areas below keep a 2 mm margin to each edge (our
# estimate, not a FT-1 number). Laser spot 76 um, layers 30 um, hatch 0.10 mm (same README).
# --------------------------------------------------------------------------------------------------------------
MARGIN = 2.0
BEDS = {
    "T3 (112 x 51 mm, 11 mm tall)": {"kind": "rect", "w": 112.0 - 2 * MARGIN, "d": 51.0 - 2 * MARGIN, "h": 11.0},
    "D40 (39.8 mm, 15 mm tall)": {"kind": "circle", "dia": 39.8 - 2 * MARGIN, "h": 15.0},
    "D25 (24.8 mm, 15 mm tall)": {"kind": "circle", "dia": 24.8 - 2 * MARGIN, "h": 15.0},
}
SPOT_MM = 0.076
# Our thresholds (estimates from the 76 um spot and common LPBF practice, not FT-1 measurements):
WALL_NEAR, WALL_BELOW = 0.40, 0.20  # mm: a wall under 0.40 is near the resolution, under 0.20 is below it
HOLE_NEAR, HOLE_BELOW = 0.80, 0.40  # mm: channels/holes under 0.8 are hard to clear of powder, under 0.4 below

DENSITY = {  # g/cm3, handbook values used only for mass estimates
    "AlSi10Mg": 2.67, "Scalmalloy": 2.67, "A20X": 2.83, "F357": 2.68, "6061-RAM2": 2.70,
    "Ti-6Al-4V": 4.43, "TiAl (Ti-48Al-2Cr-2Nb)": 3.90, "IN718": 8.19, "IN625": 8.44, "Hastelloy X": 8.22,
    "Haynes 282": 8.29, "CoCr": 8.30, "GRCop-42": 8.80, "GRCop-84": 8.81, "CuCrZr": 8.89, "C18150": 8.89,
    "NASA HR-1": 7.90, "316L": 7.95, "17-4PH": 7.80, "15-5PH": 7.80, "Maraging 300": 8.00, "C103": 8.85,
    "Mar-M-247": 8.54, "Invar 36": 8.05, "Ti-6242": 4.54, "Ta": 16.6, "W": 19.3, "Mo": 10.2, "GRX-810": 8.4,
    "IN939": 8.15, "Stellite 6": 8.44,
    # marine alloys (maritime copy, handbook values)
    "NAB (C95800)": 7.64, "NAB (C63000)": 7.58, "CuNi 70/30 (C71500)": 8.94, "CuNi 90/10 (C70600)": 8.94,
    "Duplex 2205": 7.80, "Super duplex 2507": 7.80, "Monel K-500": 8.44, "Monel 400": 8.80, "CP Ti": 4.51,
    "HSLA steel": 7.85, "Low-carbon steel": 7.85, "Al 5183": 2.66, "Al 5356": 2.64, "Bronze (C90300)": 8.80,
    "316L/IN625": 8.20, "Ti-6Al-4V ELI": 4.43, "AISI 4340": 7.85, "Al 6061": 2.70, "Al 7075": 2.81,
    "CuAl8 (C61000)": 7.78, "CuSn10 bronze (m4p Brz10)": 8.78, "Super duplex F55 (S32760)": 7.84,
}
# Where the STEP and STL files live when they are not in git (set by the field; None keeps the aerospace links).
# Maritime: they go in one zip on the draft release `reference-parts-maritime`, linked from the field README.
RELEASE_ZIP_URL = os.environ.get("REFPART_RELEASE_ZIP_URL", "../README.md#cad-files-step-and-stl") or None


@dataclass
class Dim:
    """One dimension: value in mm (or as unit says), where it came from, and how sure we are."""
    value: float
    source: str  # e.g. "S1 fig. 4 (stated)", "S2 photo, scaled from the 1/4-20 bolt", "est.: plausible"
    unc: str = ""  # e.g. "+-0.5", "+-10 %"
    unit: str = "mm"
    note: str = ""

    def __float__(self):
        return float(self.value)


@dataclass
class Source:
    id: str
    title: str
    org: str
    date: str
    url: str
    license: str  # "US-gov public domain", "US patent (public domain drawings)", "CC BY 4.0", "copyrighted, cited only"
    used_for: str = ""


@dataclass
class Part:
    slug: str
    name: str
    catalog_id: str
    material: str
    process: str
    grade: str  # A-D
    grade_reason: str
    sources: list
    dims: dict
    plausible: list = field(default_factory=list)  # features drawn as plausible, not from evidence
    pins_down: list = field(default_factory=list)
    still_guessed: list = field(default_factory=list)
    min_wall: float | None = None  # smallest designed wall (mm, full scale)
    min_hole: float | None = None  # smallest designed channel or hole (mm, full scale)
    section_axis: str = "y"  # plane normal for the half-section render
    section_at: float | None = None  # plane position along section_axis (default: bbox center)
    method: str = ""  # how the geometry was derived (markdown)
    print_note: str = ""  # what to print on FT-1: scale, section, orientation (markdown)
    section_suggestion: str = ""  # one line for the catalog: a full-size section that fits FT-1
    images: list = field(default_factory=list)  # committed reference images: (file, source id, license, what)
    role: str = ""  # one-line system role, for the page header
    view: tuple = (1, -1, 0.8)  # isometric view direction
    notes: str = ""


def D(dims, key):
    return float(dims[key].value)


# --------------------------------------------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------------------------------------------
def mesh_points(stl_path):
    import trimesh
    m = trimesh.load(stl_path, force="mesh")
    return m


def _min_enclosing_circle(pts):
    """Welzl-free approximation good to <0.5 %: iterative farthest-point refinement over the hull."""
    from scipy.spatial import ConvexHull
    if len(pts) < 3:
        c = pts.mean(axis=0)
        return c, float(np.max(np.linalg.norm(pts - c, axis=1)))
    hull = pts[ConvexHull(pts).vertices]
    c = hull.mean(axis=0)
    step = 0.5
    for _ in range(4000):
        d = np.linalg.norm(hull - c, axis=1)
        far = hull[np.argmax(d)]
        c = c + step * (far - c) * 0.02
        step *= 0.999
    r = float(np.max(np.linalg.norm(hull - c, axis=1)))
    # polish with scipy minimize of max distance
    from scipy.optimize import minimize
    res = minimize(lambda x: np.max(np.linalg.norm(hull - x, axis=1)), c, method="Nelder-Mead",
                   options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 4000})
    return res.x, float(res.fun)


def ft1_fit(vertices, min_wall=None, min_hole=None):
    """Best FT-1 bed and orientation for a part (any face down, any turn about the vertical).

    Returns a dict: per bed the largest scale that fits (1.0 = full size) and the orientation, plus the
    overall verdict and fine-feature flags at full scale and at the best scale."""
    v = np.asarray(vertices, dtype=float)
    out = {"beds": {}, "margin_mm": MARGIN}
    best = None
    for up in range(3):
        others = [i for i in range(3) if i != up]
        h = float(v[:, up].max() - v[:, up].min())
        fp = v[:, others]
        fp = fp - fp.mean(axis=0)
        from scipy.spatial import ConvexHull
        try:
            hull = fp[ConvexHull(fp).vertices]
        except Exception:
            hull = fp
        for bed, spec in BEDS.items():
            if spec["kind"] == "rect":
                s_best, ang_best, wd = 0.0, 0.0, None
                for ang in np.arange(0.0, 180.0, 1.0):
                    a = math.radians(ang)
                    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
                    p = hull @ R.T
                    w, d = np.ptp(p[:, 0]), np.ptp(p[:, 1])
                    s = min(spec["w"] / max(w, 1e-9), spec["d"] / max(d, 1e-9), spec["h"] / max(h, 1e-9))
                    if s > s_best:
                        s_best, ang_best, wd = s, ang, (w, d)
                rec = {"scale": s_best, "up_axis": "xyz"[up], "turn_deg": ang_best,
                       "footprint_mm": [round(wd[0], 2), round(wd[1], 2)], "height_mm": round(h, 2)}
            else:
                _, r = _min_enclosing_circle(hull)
                s_best = min(spec["dia"] / max(2 * r, 1e-9), spec["h"] / max(h, 1e-9))
                rec = {"scale": s_best, "up_axis": "xyz"[up], "footprint_dia_mm": round(2 * r, 2),
                       "height_mm": round(h, 2)}
            cur = out["beds"].get(bed)
            if cur is None or rec["scale"] > cur["scale"]:
                out["beds"][bed] = rec
            if best is None or rec["scale"] > best[1]["scale"]:
                best = (bed, rec)
    for rec in out["beds"].values():
        rec["scale"] = round(min(rec["scale"], 99.0), 4)
        rec["fits_full_size"] = rec["scale"] >= 1.0
    full = [b for b, r in out["beds"].items() if r["fits_full_size"]]
    out["fits_full_size_on"] = full
    bbed, brec = best
    out["best_bed"] = bbed
    out["best_scale"] = round(min(brec["scale"], 1.0), 4)
    s = out["best_scale"]
    flags = []
    for label, val, near, below in (("wall", min_wall, WALL_NEAR, WALL_BELOW), ("channel/hole", min_hole, HOLE_NEAR, HOLE_BELOW)):
        if val is None:
            continue
        for tag, scale in (("full size", 1.0), (f"at {s:.3g} scale", s)):
            x = val * scale
            if x < below:
                flags.append(f"smallest {label} {x:.3g} mm {tag}: BELOW FT-1's resolution (< {below} mm, est.)")
            elif x < near:
                flags.append(f"smallest {label} {x:.3g} mm {tag}: near FT-1's resolution (< {near} mm, est.)")
            if scale == s and s == 1.0:
                break
    out["fine_features"] = flags or ["none flagged"]
    if full:
        out["verdict"] = "fits full size on " + ", ".join(full)
    else:
        out["verdict"] = f"does not fit full size; best is {s:.3g}x on {bbed} (or print a full-size section)"
    return out


# --------------------------------------------------------------------------------------------------------------
# rendering (VTK, orthographic), composed with matplotlib
# --------------------------------------------------------------------------------------------------------------
# Render caps (resumed run, 2026-12-13): the first run's runner died with nine builds rendering at once, so each
# view is at most 640 x 560 px with 4x multisampling and the figure is saved at 110 dpi (about 1300 x 620 px).
RENDER_PX = (640, 560)
RENDER_MSAA = 4
RENDER_DPI = 110


def _vtk_render(stl_path, view, size=RENDER_PX, color=(0.70, 0.73, 0.78), cut=None, parallel=True):
    """Orthographic render of an STL. `cut` = (axis index, plane coordinate): faces lying on that plane are
    drawn orange so a half section reads as a section."""
    os.environ.setdefault("DISPLAY", ":97")
    import trimesh
    import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
    import vtkmodules.vtkInteractionStyle  # noqa: F401
    from vtkmodules.vtkCommonCore import vtkPoints, vtkUnsignedCharArray
    from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
    from vtkmodules.vtkRenderingCore import (vtkActor, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow,
                                             vtkWindowToImageFilter)
    from vtkmodules.vtkRenderingCore import vtkLightKit
    from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
    from vtkmodules.util.numpy_support import vtk_to_numpy, numpy_to_vtk, numpy_to_vtkIdTypeArray

    mesh = trimesh.load(stl_path, force="mesh")
    V = np.asarray(mesh.vertices, dtype=float)
    F = np.asarray(mesh.faces, dtype=np.int64)
    on = np.zeros(len(F), dtype=bool)
    if cut is not None:
        ax, pos = cut
        n = mesh.face_normals
        cen = mesh.triangles_center
        on = (np.abs(n[:, ax]) > 0.999) & (np.abs(cen[:, ax] - pos) < 1e-3 * max(1.0, np.ptp(V[:, ax])))

    def actor_for(faces, col):
        pts = vtkPoints()
        pts.SetData(numpy_to_vtk(V, deep=True))
        cells = vtkCellArray()
        conn = np.hstack([np.full((len(faces), 1), 3, dtype=np.int64), faces]).ravel()
        cells.SetCells(len(faces), numpy_to_vtkIdTypeArray(conn, deep=True))
        poly = vtkPolyData()
        poly.SetPoints(pts)
        poly.SetPolys(cells)
        nrm = vtkPolyDataNormals()
        nrm.SetInputData(poly)
        nrm.SetFeatureAngle(35)
        nrm.SplittingOn()
        nrm.ConsistencyOn()
        nrm.Update()
        mapper = vtkPolyDataMapper()
        mapper.SetInputConnection(nrm.GetOutputPort())
        mapper.ScalarVisibilityOff()
        act = vtkActor()
        act.SetMapper(mapper)
        pr = act.GetProperty()
        pr.SetColor(*col)
        pr.SetSpecular(0.25)
        pr.SetSpecularPower(30)
        pr.SetDiffuse(0.85)
        pr.SetAmbient(0.10)
        return act, poly

    ren = vtkRenderer()
    ren.SetBackground(1, 1, 1)
    act, poly = actor_for(F[~on], color)
    ren.AddActor(act)
    if on.any():
        ren.AddActor(actor_for(F[on], (0.90, 0.47, 0.24))[0])
    kit = vtkLightKit()
    kit.SetKeyLightIntensity(0.80)
    kit.AddLightsToRenderer(ren)
    win = vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.AddRenderer(ren)
    win.SetSize(*size)
    win.SetMultiSamples(RENDER_MSAA)
    b = (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max())
    cam = ren.GetActiveCamera()
    c = np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2])
    vd = np.array(view, dtype=float)
    vd /= np.linalg.norm(vd)
    diag = math.dist((b[0], b[2], b[4]), (b[1], b[3], b[5]))
    cam.SetFocalPoint(*c)
    cam.SetPosition(*(c + vd * diag * 3))
    cam.SetViewUp(0, 0, 1) if abs(vd[2]) < 0.95 else cam.SetViewUp(0, 1, 0)
    cam.SetParallelProjection(1 if parallel else 0)
    ren.ResetCamera()
    cam.SetParallelScale(cam.GetParallelScale() * 0.92)
    ren.ResetCameraClippingRange()
    win.Render()
    w2i = vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.SetInputBufferTypeToRGB()
    w2i.ReadFrontBufferOff()
    w2i.Update()
    img = w2i.GetOutput()
    nx, ny, _ = img.GetDimensions()
    arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(ny, nx, 3)[::-1]
    mm_per_px = 2 * cam.GetParallelScale() / size[1]
    win.Finalize()
    del w2i, win, ren, img
    return arr, mm_per_px


def _nice(x):
    for f in (1, 2, 5, 10):
        for e in range(-3, 5):
            pass
    cands = [m * 10 ** e for e in range(-2, 5) for m in (1, 2, 5)]
    return max([c for c in cands if c <= x] or [cands[0]])


def render(part: Part, stl_path, cut_stl_path, png_path, subtitle, cut_plane=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    views = [("isometric", stl_path, None, part.view)]
    if cut_stl_path:
        ax_i = "xyz".index(part.section_axis)
        vd = list(part.view)
        vd[ax_i] = abs(vd[ax_i]) if abs(vd[ax_i]) > 0.2 else 1.0
        views.append(("half section (cut faces orange)", cut_stl_path, cut_plane, tuple(vd)))
    fig, axes = plt.subplots(1, len(views), figsize=(6.0 * len(views), 5.6), dpi=RENDER_DPI)
    axes = np.atleast_1d(axes)
    for ax, (label, path, cut, vd) in zip(axes, views):
        img, mmpp = _vtk_render(path, vd, cut=cut)
        ax.imshow(img)
        ax.set_axis_off()
        ax.set_title(label, fontsize=10, color="#333333")
        # scale bar, bottom left; true in the view plane (orthographic camera)
        L = _nice(img.shape[1] * mmpp * 0.25)
        px = L / mmpp
        y0 = img.shape[0] - 30
        ax.plot([30, 30 + px], [y0, y0], color="#222222", lw=3)
        ax.text(30 + px / 2, y0 - 12, f"{L:g} mm", ha="center", va="bottom", fontsize=9, color="#222222")
    import textwrap
    title = "\n".join(textwrap.wrap(part.name, 95) + textwrap.wrap(subtitle, 120))
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(png_path, facecolor="white")
    plt.close(fig)


# --------------------------------------------------------------------------------------------------------------
# finish: export, check, render, record
# --------------------------------------------------------------------------------------------------------------
def _section(shape: cq.Workplane, axis: str, at=None):
    """Remove the half of the part on the + side of a plane normal to `axis` (through the bbox center unless
    `at` is given). Returns (cut shape, (axis index, plane coordinate))."""
    bb = shape.val().BoundingBox()
    big = 4 * max(bb.xlen, bb.ylen, bb.zlen) + 10
    cx, cy, cz = bb.center.x, bb.center.y, bb.center.z
    i = "xyz".index(axis)
    c = [cx, cy, cz]
    if at is not None:
        c[i] = at
    off = list(c)
    off[i] = c[i] + big / 2
    cutter = cq.Workplane("XY").box(big, big, big).translate(tuple(off))
    try:
        return shape.cut(cutter), (i, c[i])
    except Exception:
        return None, None


def _plain(o):
    if isinstance(o, dict):
        return {str(k): _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    if isinstance(o, np.generic):
        return o.item()
    return o


def finish(part: Part, shape: cq.Workplane, here: Path, tol=0.05, angtol=0.2, section=True):
    here = Path(here)
    # coarser tessellation for big parts so meshes (and memory) stay bounded: chord tolerance at least
    # 1/5000 of the bounding-box diagonal
    _bb0 = shape.val().BoundingBox()
    tol = max(tol, math.dist((_bb0.xmin, _bb0.ymin, _bb0.zmin), (_bb0.xmax, _bb0.ymax, _bb0.zmax)) / 5000)
    step = here / f"{part.slug}.step"
    stl = here / f"{part.slug}.stl"
    cq.exporters.export(shape, str(step))
    export_stl(shape, stl, tol, angtol)
    solid = shape.val()
    vol = volume_mm3(solid)
    m = mesh_points(stl)
    # extents from the exported mesh: OCC's BoundingBox() can be several percent loose on curved surfaces
    _ext = m.bounds[1] - m.bounds[0]

    class _BB:  # same attribute names as cq.BoundBox for the code below
        xlen, ylen, zlen = (float(x) for x in _ext)
    bb = _BB()
    fit = ft1_fit(m.vertices, part.min_wall, part.min_hole)
    cut_path, plane = None, None
    if section:
        cut, plane = _section(shape, part.section_axis, getattr(part, "section_at", None))
        if cut is not None:
            cut_path = Path("/tmp") / f"{part.slug}-section.stl"
            export_stl(cut, cut_path, tol, angtol)
    dens = DENSITY.get(part.material)
    subtitle = (f"reconstruction, fidelity {part.grade} ({part.process}, {part.material}); "
                f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm; FT-1: {fit['verdict']}")
    render(part, stl, cut_path, here / "render.png", subtitle, cut_plane=plane)
    rec = {
        "slug": part.slug,
        "part": part.name,
        "catalog_id": part.catalog_id,
        "generated_utc": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fidelity": {"grade": part.grade, "reason": part.grade_reason,
                     "scale": "A maker's CAD; B dimensioned drawing, table or stated dimensions; C photos or figures "
                              "scaled from a known dimension; D envelope or plausible shape"},
        "process": part.process,
        "material": part.material,
        "sources": {s.id: {k: getattr(s, k) for k in ("title", "org", "date", "url", "license", "used_for")}
                    for s in part.sources},
        "dimensions": {k: {"value": d.value, "unit": d.unit, "source": d.source, "uncertainty": d.unc,
                           **({"note": d.note} if d.note else {})} for k, d in part.dims.items()},
        "plausible_features": part.plausible,
        "pins_down": part.pins_down,
        "still_guessed": part.still_guessed,
        "model": {
            "bbox_mm": [round(bb.xlen, 3), round(bb.ylen, 3), round(bb.zlen, 3)],
            "volume_mm3": round(vol, 1),
            "valid_solid": bool(solid.isValid()),
            "mass_g_in_original_material": round(vol / 1000 * dens, 1) if dens else None,
            "mass_g_in_AlSi10Mg": round(vol / 1000 * DENSITY["AlSi10Mg"], 1),
            "stl_triangles": int(len(m.faces)),
        },
        "ft1": fit,
        "files": {"step": step.name, "stl": stl.name, "render": "render.png"},
    }
    if part.notes:
        rec["notes"] = part.notes
    if part.section_suggestion:
        rec["section_suggestion"] = part.section_suggestion
    if part.images:
        rec["committed_images"] = [{"file": f, "source": sid, "license": lic, "shows": what} for f, sid, lic, what in part.images]
    rec = _plain(rec)
    (here / "part.yaml").write_text(yaml.safe_dump(rec, sort_keys=False, allow_unicode=True, width=110))
    write_md(part, rec, here)
    print(part.slug, "bbox", rec["model"]["bbox_mm"], "vol", rec["model"]["volume_mm3"], "valid",
          rec["model"]["valid_solid"], "|", fit["verdict"])
    return rec


def write_md(part: Part, rec: dict, here: Path):
    """RECONSTRUCTION.md for one part, in the layout of autonomous-cnt-growth's
    cad/library/kurt-j-lesker/RECONSTRUCTION.md: sources, method, dimensions with uncertainty, what the evidence
    pins down, what is still guessed, and (here) the FT-1 fit."""
    L = [f"# {part.name}: reconstruction", ""]
    if part.role:
        L += [part.role, ""]
    L += [f"Catalog row `{part.catalog_id}` in [`../catalog.md`](../catalog.md). Process {part.process}, material "
          f"{part.material}. **Fidelity {part.grade}**: {part.grade_reason}", "",
          "Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), "
          + (f"`{part.slug}.step` and `{part.slug}.stl` (in the [release zip]({RELEASE_ZIP_URL}); `build.py` "
             "regenerates them), " if RELEASE_ZIP_URL else
             f"[`{part.slug}.step`]({part.slug}.step), [`{part.slug}.stl`]({part.slug}.stl), ")
          + "[`part.yaml`](part.yaml), "
          "[`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.", "",
          "![render](render.png)", "", "## Sources", "", "| Id | Source | License | Used for |", "|---|---|---|---|"]
    for s_ in part.sources:
        # a source inside the field folder (an Edison answer) is linked relative to the field root; this file is one
        # level down, in the part's folder
        url = s_.url if "://" in s_.url or s_.url.startswith(("/", "#", "../")) else "../" + s_.url
        L.append(f"| {s_.id} | [{s_.title}]({url}) ({s_.org}, {s_.date}) | {s_.license} | {s_.used_for} |")
    if part.images:
        L += ["", "Committed reference images (public domain or openly licensed only):", ""]
        for f, sid, lic, what in part.images:
            L.append(f"- [`{f}`]({f}): {what} ({sid}; {lic})")
    L += ["", "No third-party image that is not public domain or openly licensed is committed; such sources are "
          "cited above by link and figure.", ""]
    if part.method:
        L += ["## Method", "", part.method.strip(), ""]
    L += ["## Dimensions", "", "| Dimension | Value | Source | Uncertainty |", "|---|---|---|---|"]
    for k, d in part.dims.items():
        val = f"{d.value:g} {d.unit}" if isinstance(d.value, (int, float)) else f"{d.value} {d.unit}"
        L.append(f"| `{k}` | {val} | {d.source}{(' — ' + d.note) if d.note else ''} | {d.unc} |")
    if part.pins_down:
        L += ["", "## What the evidence pins down", ""] + [f"- {x}" for x in part.pins_down]
    if part.still_guessed or part.plausible:
        L += ["", "## Still guessed", ""] + [f"- {x}" for x in part.still_guessed] + \
             [f"- **Plausible, not from evidence:** {x}" for x in part.plausible]
    m = rec["model"]
    fit = rec["ft1"]
    L += ["", "## Model and FT-1", "",
          f"- Bounding box {m['bbox_mm'][0]:.1f} × {m['bbox_mm'][1]:.1f} × {m['bbox_mm'][2]:.1f} mm, volume "
          f"{m['volume_mm3'] / 1000:.1f} cm³ ("
          + (f"{m['mass_g_in_original_material']} g in {part.material} by handbook density"
             if m['mass_g_in_original_material'] is not None else f"no handbook density for {part.material}")
          + f"; {m['mass_g_in_AlSi10Mg']} g in AlSi10Mg), valid solid: {m['valid_solid']}.",
          f"- **FT-1:** {fit['verdict']}."]
    for bed, r in fit["beds"].items():
        L.append(f"  - {bed}: largest scale {r['scale']:.3g} (up axis {r['up_axis']}, height {r['height_mm']} mm)")
    L.append("- Fine features: " + "; ".join(fit["fine_features"]))
    if part.section_suggestion:
        L.append(f"- Full-size section that fits: {part.section_suggestion}")
    if part.print_note:
        L += ["", "## Printing it on FT-1", "", part.print_note.strip()]
    if part.notes:
        L += ["", "## Notes", "", part.notes.strip()]
    (here / "RECONSTRUCTION.md").write_text("\n".join(L) + "\n")
