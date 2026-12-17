"""Render a context scene: printed parts solid, the surrounding system ghosted (semi-transparent), orthographic,
with a legend and a scale bar. Used by context/build_context.py (issue 574)."""
from __future__ import annotations

import math
import os

import numpy as np


def render_scene(items, png, title, view=(1.0, -1.2, 0.8), size=(1500, 1000), dpi=110, legend_title=""):
    """items: list of dicts {stl, color (r,g,b 0-1), opacity (1 solid, <1 ghost), label}. Writes png."""
    os.environ.setdefault("DISPLAY", ":97")
    import trimesh
    import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
    import vtkmodules.vtkInteractionStyle  # noqa: F401
    from vtkmodules.vtkCommonCore import vtkPoints
    from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
    from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
    from vtkmodules.vtkRenderingCore import (vtkActor, vtkLightKit, vtkPolyDataMapper, vtkRenderer,
                                             vtkRenderWindow, vtkWindowToImageFilter)
    from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

    ren = vtkRenderer()
    ren.SetBackground(1, 1, 1)
    ren.SetUseDepthPeeling(1)
    ren.SetMaximumNumberOfPeels(12)
    ren.SetOcclusionRatio(0.0)
    allv = []
    for it in items:
        m = trimesh.load(it["stl"], force="mesh")
        V = np.asarray(m.vertices, float)
        F = np.asarray(m.faces, np.int64)
        allv.append(V)
        pts = vtkPoints()
        pts.SetData(numpy_to_vtk(V, deep=True))
        cells = vtkCellArray()
        conn = np.hstack([np.full((len(F), 1), 3, dtype=np.int64), F]).ravel()
        cells.SetCells(len(F), numpy_to_vtkIdTypeArray(conn, deep=True))
        poly = vtkPolyData()
        poly.SetPoints(pts)
        poly.SetPolys(cells)
        nrm = vtkPolyDataNormals()
        nrm.SetInputData(poly)
        nrm.SetFeatureAngle(35)
        nrm.SplittingOn()
        nrm.Update()
        mp = vtkPolyDataMapper()
        mp.SetInputConnection(nrm.GetOutputPort())
        mp.ScalarVisibilityOff()
        a = vtkActor()
        a.SetMapper(mp)
        pr = a.GetProperty()
        pr.SetColor(*it["color"])
        pr.SetOpacity(it.get("opacity", 1.0))
        pr.SetSpecular(0.3 if it.get("opacity", 1.0) >= 1 else 0.05)
        pr.SetSpecularPower(30)
        pr.SetDiffuse(0.85)
        pr.SetAmbient(0.12)
        if it.get("opacity", 1.0) < 1:
            pr.BackfaceCullingOn()
        ren.AddActor(a)
    kit = vtkLightKit()
    kit.SetKeyLightIntensity(0.85)
    kit.AddLightsToRenderer(ren)
    win = vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetAlphaBitPlanes(1)
    win.SetMultiSamples(0)
    win.AddRenderer(ren)
    win.SetSize(*size)
    V = np.vstack(allv)
    lo, hi = V.min(axis=0), V.max(axis=0)
    c = (lo + hi) / 2
    vd = np.array(view, float)
    vd /= np.linalg.norm(vd)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*c)
    cam.SetPosition(*(c + vd * np.linalg.norm(hi - lo) * 3))
    cam.SetViewUp(0, 0, 1)
    cam.SetParallelProjection(1)
    ren.ResetCamera()
    cam.SetParallelScale(cam.GetParallelScale() * 0.88)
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
    mmpp = 2 * cam.GetParallelScale() / size[1]
    win.Finalize()

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    fig, ax = plt.subplots(figsize=(size[0] / dpi, size[1] / dpi + 0.6), dpi=dpi)
    ax.imshow(arr)
    ax.set_axis_off()
    cands = [m * 10 ** e for e in range(-1, 5) for m in (1, 2, 5)]
    L = max([x for x in cands if x <= arr.shape[1] * mmpp * 0.2] or [cands[0]])
    px = L / mmpp
    y0 = arr.shape[0] - 30
    ax.plot([30, 30 + px], [y0, y0], color="#222222", lw=3)
    ax.text(30 + px / 2, y0 - 10, f"{L:g} mm", ha="center", va="bottom", fontsize=9, color="#222222")
    handles = [Patch(facecolor=it["color"], edgecolor="#555555", alpha=max(it.get("opacity", 1.0), 0.35),
                     label=it["label"]) for it in items if it.get("label")]
    if handles:
        ax.legend(handles=handles, loc="upper left", fontsize=8, frameon=True, title=legend_title or None,
                  title_fontsize=8)
    ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(png, facecolor="white")
    plt.close(fig)
    return mmpp
