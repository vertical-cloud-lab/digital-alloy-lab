"""Gallery of the 21 candidate anchors (issue 569): one isometric render each, grouped by size class, with one
scale bar per class (every render in a class is drawn at the same mm per pixel).

    DISPLAY=:97 python gallery.py --zips /tmp/xf/zips --scratch /tmp/xf/gallery

`--zips` holds each field's release zip (named <field>.zip; asset ids below). Each anchor's whole-part STL
(`<slug>/<slug>.stl`, the field thread's reconstruction) is read from its zip into `--scratch`. Writes
gallery/anchors_gallery.png, gallery/gallery_sources.csv (zip asset, entry, sha256, size class), and the single
renders in `--scratch`/renders for the draft release.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import os
import textwrap
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402

from anchor_inputs import ANCHORS  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "gallery"
REPO = "vertical-cloud-lab/digital-alloy-lab"
# release zips the field threads published (all draft releases on this repo), read 2026-12-18
ZIP_ASSETS = {
    "maritime": (902157459, "reference-parts-maritime.zip"),
    "defense-land": (901833006, "reference-parts-defense-land.zip"),
    "nuclear-fission": (898758708, "reference-parts-nuclear-fission.zip"),
    "fusion": (900823023, "reference-parts-fusion.zip"),
    "energy": (900950236, "reference-parts-energy.zip"),
    "medical-implants": (898981064, "medical-implants-step-stl.zip"),
    "medical-instruments": (900835635, "reference-parts-medical-instruments.zip"),
}
FIELD_LABEL = {"maritime": "maritime", "defense-land": "defense, land", "nuclear-fission": "nuclear fission",
               "fusion": "fusion", "energy": "energy", "medical-implants": "medical implants",
               "medical-instruments": "medical instruments"}
# size classes by largest dimension, mm
CLASSES = [("under 40 mm", 0, 40), ("40 to 150 mm", 40, 150), ("150 to 400 mm", 150, 400),
           ("400 mm and over", 400, 1e9)]
VIEW = np.array([1.0, -1.0, 0.8])  # isometric-style view from front right, above
CELL = (420, 340)  # render size in px (w, h)
INK, INK2 = "#191919", "#666666"


def extract(zips: Path, scratch: Path, field: str, slug: str):
    z = zipfile.ZipFile(zips / f"{field}.zip")
    hits = [n for n in z.namelist() if ("/" + n).endswith(f"/{slug}/{slug}.stl")]
    if len(hits) != 1:
        raise SystemExit(f"{field} {slug}: {len(hits)} whole-part STL entries")
    data = z.read(hits[0])
    dst = scratch / "stl" / f"{slug}.stl"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    return hits[0], dst, hashlib.sha256(data).hexdigest(), len(data)


def view_axes():
    vd = VIEW / np.linalg.norm(VIEW)
    up = np.array([0.0, 0.0, 1.0])
    u = np.cross(up, vd)
    u /= np.linalg.norm(u)
    v = np.cross(vd, u)
    return vd, u, v


def projected_extent(V):
    _, u, v = view_axes()
    pu, pv = V @ u, V @ v
    return np.ptp(pu), np.ptp(pv), (pu.min() + pu.max()) / 2, (pv.min() + pv.max()) / 2


def render(stl: Path, mm_per_px: float):
    os.environ.setdefault("DISPLAY", ":97")
    import vtkmodules.vtkInteractionStyle  # noqa: F401
    import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
    from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy
    from vtkmodules.vtkCommonCore import vtkPoints
    from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
    from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
    from vtkmodules.vtkRenderingCore import (vtkActor, vtkLightKit, vtkPolyDataMapper, vtkRenderer,
                                             vtkRenderWindow, vtkWindowToImageFilter)

    mesh = trimesh.load(stl, force="mesh")
    V = np.asarray(mesh.vertices, dtype=float)
    F = np.asarray(mesh.faces, dtype=np.int64)
    pts = vtkPoints()
    pts.SetData(numpy_to_vtk(V, deep=True))
    cells = vtkCellArray()
    cells.SetCells(len(F), numpy_to_vtkIdTypeArray(
        np.hstack([np.full((len(F), 1), 3, dtype=np.int64), F]).ravel(), deep=True))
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
    pr.SetColor(0.70, 0.73, 0.78)
    pr.SetSpecular(0.25)
    pr.SetSpecularPower(30)
    pr.SetDiffuse(0.85)
    pr.SetAmbient(0.10)
    ren = vtkRenderer()
    ren.SetBackground(1, 1, 1)
    ren.AddActor(act)
    kit = vtkLightKit()
    kit.SetKeyLightIntensity(0.80)
    kit.AddLightsToRenderer(ren)
    win = vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.AddRenderer(ren)
    win.SetSize(*CELL)
    win.SetMultiSamples(8)
    vd, u, v = view_axes()
    _, _, cu, cv = projected_extent(V)
    depth_c = (V @ vd).mean()
    center = cu * u + cv * v + depth_c * vd  # centered on the part's projected box
    diag = float(np.linalg.norm(np.ptp(V, axis=0)))
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*center)
    cam.SetPosition(*(center + vd * diag * 3))
    cam.SetViewUp(0, 0, 1)
    cam.SetParallelProjection(1)
    cam.SetParallelScale(CELL[1] / 2 * mm_per_px)
    ren.ResetCameraClippingRange()
    win.Render()
    w2i = vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.SetInputBufferTypeToRGB()
    w2i.ReadFrontBufferOff()
    w2i.Update()
    img = w2i.GetOutput()
    nx, ny, _ = img.GetDimensions()
    arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(ny, nx, 3)[::-1].copy()
    win.Finalize()
    return arr


def nice(x):
    cands = [m * 10 ** e for e in range(-1, 5) for m in (1, 2, 5)]
    return max([c for c in cands if c <= x] or [cands[0]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zips", type=Path, required=True)
    ap.add_argument("--scratch", type=Path, required=True)
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    (args.scratch / "renders").mkdir(parents=True, exist_ok=True)

    items = []
    for a in ANCHORS:
        entry, stl, sha, size = extract(args.zips, args.scratch, a["field"], a["rep_slug"])
        V = np.asarray(trimesh.load(stl, force="mesh").vertices, dtype=float)
        ext = np.ptp(V, axis=0)
        pw, ph, _, _ = projected_extent(V)
        big = float(ext.max())
        cls = next(c for c in CLASSES if c[1] <= big < c[2])
        items.append(dict(a=a, entry=entry, stl=stl, sha=sha, size=size, ext=ext, pw=pw, ph=ph, big=big,
                          cls=cls[0]))

    # one scale per class: the largest projected part in the class fills 88 % of its cell
    scale = {}
    for c in CLASSES:
        group = [it for it in items if it["cls"] == c[0]]
        if group:
            scale[c[0]] = max(max(it["pw"] / (CELL[0] * 0.88), it["ph"] / (CELL[1] * 0.80)) for it in group)

    for it in items:
        it["img"] = render(it["stl"], scale[it["cls"]])
        plt.imsave(args.scratch / "renders" / f"{it['a']['id']}.png", it["img"])

    with open(OUT / "gallery_sources.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["anchor", "field", "slug", "zip_asset_id", "zip_asset_name", "zip_asset_api_url", "entry",
                    "stl_bytes", "stl_sha256", "extent_x_mm", "extent_y_mm", "extent_z_mm", "size_class",
                    "mm_per_px_in_gallery"])
        for it in items:
            f = it["a"]["field"]
            aid, aname = ZIP_ASSETS[f]
            w.writerow([it["a"]["id"], f, it["a"]["rep_slug"], aid, aname,
                        f"https://api.github.com/repos/{REPO}/releases/assets/{aid}", it["entry"], it["size"],
                        it["sha"]] + [f"{x:.1f}" for x in it["ext"]] + [it["cls"], f"{scale[it['cls']]:.4f}"])

    compose(items, scale)
    for c in CLASSES:
        n = sum(it["cls"] == c[0] for it in items)
        print(f"{c[0]:16s} {n:2d} parts  {scale.get(c[0], 0):.4f} mm/px")


def load_picks():
    """The six picks from score_anchors.py (anchors/anchor_scores.csv), marked in the gallery."""
    path = HERE / "anchors" / "anchor_scores.csv"
    if not path.exists():
        return set()
    with open(path, newline="", encoding="utf-8") as fh:
        return {r["id"] for r in csv.DictReader(fh) if r["pick"] == "yes"}


def compose(items, scale):
    ncol = 6
    bands = [(c[0], [it for it in items if it["cls"] == c[0]]) for c in CLASSES]
    bands = [(name, g) for name, g in bands if g]
    rows = [(name, g[i:i + ncol], i == 0) for name, g in bands for i in range(0, len(g), ncol)]
    cw, ch = 3.0, 3.25  # inches per cell (render plus label)
    head = 0.42  # inches for each band heading
    nhead = sum(1 for r in rows if r[2])
    fig_h = len(rows) * ch + nhead * head + 1.0 + 0.45
    fig = plt.figure(figsize=(ncol * cw, fig_h), dpi=110)
    fig.text(0.01, 1 - 0.25 / fig_h, "The 21 candidate anchors: one representative part each, the field threads' "
             "reconstructions", fontsize=15, color=INK, va="top")
    fig.text(0.01, 1 - 0.62 / fig_h, "Grouped by size class (largest dimension). Within a class every render is "
             "drawn at the same scale, so one scale bar serves the class. Isometric view, orthographic. "
             "(pick): one of the six recommended in ANCHORS_NEXT.md.",
             fontsize=10, color=INK2, va="top")
    y = fig_h - 1.0
    picks = load_picks()
    for name, group, first in rows:
        if first:
            mmpp = scale[name]
            L = nice(CELL[0] * mmpp * 0.3)
            fig.text(0.01, (y - 0.12) / fig_h, f"Largest dimension {name}", fontsize=12, color=INK,
                     fontweight="bold", va="top")
            # scale bar, drawn at the band's render scale: L mm = L / mmpp px of a CELL[0]-px-wide render in cw in
            bar_in = (L / mmpp) / CELL[0] * cw * 0.98
            x0 = 0.30 * ncol * cw
            ax = fig.add_axes([x0 / (ncol * cw), (y - 0.30) / fig_h, bar_in / (ncol * cw), 0.12 / fig_h])
            ax.axhline(0.5, color=INK, lw=3)
            ax.set_xlim(0, 1)
            ax.set_axis_off()
            fig.text((x0 + bar_in + 0.1) / (ncol * cw), (y - 0.24) / fig_h, f"{L:g} mm  (scale bar for every part "
                     f"in this band)", fontsize=10, color=INK, va="center")
            y -= head
        for j, it in enumerate(group):
            left = j * cw / (ncol * cw)
            ax = fig.add_axes([left + 0.002, (y - ch * 0.78) / fig_h, cw * 0.98 / (ncol * cw), ch * 0.76 / fig_h])
            ax.imshow(it["img"])
            ax.set_axis_off()
            a = it["a"]
            lab = textwrap.wrap(a["title"], 44)[:2]
            fig.text(left + 0.006, (y - ch * 0.80) / fig_h,
                     a["id"] + ("   (pick)" if a["id"] in picks else ""), fontsize=10, color=INK,
                     fontweight="bold", va="top")
            fig.text(left + 0.006, (y - ch * 0.80 - 0.20) / fig_h,
                     f"{FIELD_LABEL[a['field']]} · {it['big']:.0f} mm\n" + "\n".join(lab),
                     fontsize=8, color=INK2, va="top", linespacing=1.25)
        y -= ch
    fig.savefig(OUT / "anchors_gallery.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
