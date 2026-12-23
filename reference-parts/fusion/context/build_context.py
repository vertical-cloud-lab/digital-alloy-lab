"""Context view: printed parts in place in a sector of DIII-D's lower divertor (schematic).

The printed tungsten tile pair (DIII-D Tile Testing Campaign, 2026) sits in a row of conventional tiles, and the DiMES
port holds a seven-button sample holder with 6 mm printed samples (LPBF W, LPBF W-10Ta and EB-PBF W were all exposed this
way). The conventional tiles and the floor are ghosted. Radii, tile pitch, the DiMES position and the 48 mm head are
schematic (est.), not DIII-D drawings; the tile pair is this folder's reconstruction and the buttons follow the 6 mm
top-hat samples (arXiv 2607.23400).

    python context/build_context.py        (CadQuery env, DISPLAY with GLX, e.g. Xvfb :97; after both parts are built)
writes context/context.png
"""
import math
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
import cadquery as cq  # noqa: E402

TILES = "diii-d-ebpbf-tungsten-divertor-tiles"
DIMES = "diii-d-dimes-lpbf-tungsten-samples"
R_IN, R_OUT = 1050.0, 1750.0          # floor sector radii, mm (est.)
PHI = 12.0                            # half-angle of the sector, deg
PITCH_R, TILE = 150.0, 140.0          # ghost tile pitch and size, mm (est.)
TILE_T = 20.0
R_ROW = 1320.0                        # radius of the row holding the printed pair (est.)
PHI_ROW = 4.0                         # its toroidal position, deg
R_DIMES, PHI_DIMES = 1485.0, -5.0     # DiMES port (est.)
HEAD_D, BTN_D, BTN_R = 48.0, 6.0, 14.0  # DiMES head (est., samples up to 50 mm), 6 mm samples, button circle (est.)


def place(shape, r, phi_deg, z=0.0, spin=0.0):
    """Put a part (centered at the origin, top face at z = top) at radius r, toroidal angle phi."""
    return (shape.rotate((0, 0, 0), (0, 0, 1), spin + phi_deg)
            .translate((r * math.cos(math.radians(phi_deg)), r * math.sin(math.radians(phi_deg)), z)))


def centered(step):
    s = cq.importers.importStep(str(step)).val()
    bb = s.BoundingBox()
    return s.translate(cq.Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmax))


def main():
    os.environ.setdefault("DISPLAY", ":97")
    # ghosted floor (annular sector) and conventional tiles
    floor = (cq.Workplane("XY").circle(R_OUT).circle(R_IN).extrude(-40).translate((0, 0, -TILE_T))
             .intersect(cq.Workplane("XY").polyline([(0, 0), (3000 * math.cos(math.radians(-PHI)), 3000 * math.sin(math.radians(-PHI))),
                                                     (3000 * math.cos(math.radians(PHI)), 3000 * math.sin(math.radians(PHI)))]).close()
                        .extrude(200, both=True)))
    ghosts = []
    r = R_IN + PITCH_R / 2
    while r + TILE / 2 < R_OUT:
        n = max(1, int(2 * math.radians(PHI) * r / PITCH_R))
        for k in range(n):
            phi = -PHI + (k + 0.5) * 2 * PHI / n
            if abs(r - R_ROW) < 1 and abs(phi - PHI_ROW) < 2 * PHI / n / 2 + 1e-6:
                continue  # the printed pair goes here
            t = cq.Workplane("XY").box(TILE, TILE, TILE_T, centered=(True, True, False)).translate((0, 0, -TILE_T)).val()
            ghosts.append(place(t, r, phi))
        r += PITCH_R
    tiles = place(centered(ROOT / TILES / f"{TILES}.step"), R_ROW, PHI_ROW, z=0.0)
    head = cq.Workplane("XY").circle(HEAD_D / 2).extrude(-TILE_T).val()
    btn_xy = [(0.0, 0.0)] + [(BTN_R * math.cos(math.radians(60 * k)), BTN_R * math.sin(math.radians(60 * k))) for k in range(6)]
    btns = [cq.Workplane("XY").circle(BTN_D / 2).extrude(0.4).translate((x, y, 0)).val() for x, y in btn_xy]  # 0.4 mm proud to show
    holder = place(head, R_DIMES, PHI_DIMES)
    dimes = place(cq.Compound.makeCompound(btns), R_DIMES, PHI_DIMES)
    tmp = Path(tempfile.mkdtemp())
    groups = {"floor": [floor.val()], "ghost": ghosts, "tiles": [tiles], "holder": [holder], "dimes": [dimes]}
    files = {}
    for name, shapes in groups.items():
        comp = cq.Compound.makeCompound(shapes)
        f = tmp / f"{name}.stl"
        cq.exporters.export(cq.Workplane().add(comp), str(f), tolerance=0.05 if name in ("holder", "dimes") else 0.5,
                            angularTolerance=0.2)
        files[name] = f
    render(files, HERE / "context.png", tiles_c=(R_ROW, PHI_ROW), dimes_c=(R_DIMES, PHI_DIMES))


def render(files, out, tiles_c, dimes_c, size=(1500, 950)):
    import trimesh
    import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
    import vtkmodules.vtkInteractionStyle  # noqa: F401
    from vtkmodules.vtkCommonCore import vtkPoints
    from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
    from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
    from vtkmodules.vtkRenderingCore import (vtkActor, vtkCoordinate, vtkLightKit, vtkPolyDataMapper, vtkRenderer,
                                             vtkRenderWindow, vtkWindowToImageFilter)
    from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

    def actor(stl, col, opacity):
        m = trimesh.load(stl, force="mesh")
        V, F = np.asarray(m.vertices, float), np.asarray(m.faces, np.int64)
        pts = vtkPoints(); pts.SetData(numpy_to_vtk(V, deep=True))
        cells = vtkCellArray()
        cells.SetCells(len(F), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(F), 1), 3, np.int64), F]).ravel(), deep=True))  # noqa
        poly = vtkPolyData(); poly.SetPoints(pts); poly.SetPolys(cells)
        nrm = vtkPolyDataNormals(); nrm.SetInputData(poly); nrm.SetFeatureAngle(35); nrm.SplittingOn(); nrm.Update()
        mp = vtkPolyDataMapper(); mp.SetInputConnection(nrm.GetOutputPort()); mp.ScalarVisibilityOff()
        a = vtkActor(); a.SetMapper(mp)
        p = a.GetProperty(); p.SetColor(*col); p.SetOpacity(opacity); p.SetSpecular(0.2); p.SetDiffuse(0.85); p.SetAmbient(0.15)
        return a

    ren = vtkRenderer(); ren.SetBackground(1, 1, 1)
    ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(8); ren.SetOcclusionRatio(0.05)
    ren.AddActor(actor(files["floor"], (0.75, 0.77, 0.80), 0.12))
    ren.AddActor(actor(files["ghost"], (0.55, 0.58, 0.62), 0.16))
    ren.AddActor(actor(files["tiles"], (0.20, 0.33, 0.55), 1.0))
    ren.AddActor(actor(files["holder"], (0.62, 0.64, 0.67), 1.0))
    ren.AddActor(actor(files["dimes"], (0.85, 0.50, 0.15), 1.0))
    kit = vtkLightKit(); kit.SetKeyLightIntensity(0.85); kit.AddLightsToRenderer(ren)
    win = vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetSize(*size); win.SetAlphaBitPlanes(1); win.SetMultiSamples(0)
    win.AddRenderer(ren)
    cam = ren.GetActiveCamera()
    c = np.array([1400.0, 0.0, -10.0])
    d = np.array([0.55, -1.0, 0.75]); d /= np.linalg.norm(d)
    cam.SetFocalPoint(*c); cam.SetPosition(*(c + 4000 * d)); cam.SetViewUp(0, 0, 1)
    cam.ParallelProjectionOn(); cam.SetParallelScale(480)
    ren.ResetCameraClippingRange()
    win.Render()
    w2i = vtkWindowToImageFilter(); w2i.SetInput(win); w2i.ReadFrontBufferOff(); w2i.Update()
    img = w2i.GetOutput(); W, H, _ = img.GetDimensions()
    arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(H, W, -1)[::-1, :, :3].copy()
    # zoomed view of the DiMES head for an inset, then the main camera back for the annotations
    dc = np.array([dimes_c[0] * math.cos(math.radians(dimes_c[1])), dimes_c[0] * math.sin(math.radians(dimes_c[1])), -2.0])
    cam.SetFocalPoint(*dc); cam.SetPosition(*(dc + 4000 * d)); cam.SetParallelScale(34)
    ren.ResetCameraClippingRange(); win.Render()
    w2z = vtkWindowToImageFilter(); w2z.SetInput(win); w2z.ReadFrontBufferOff(); w2z.Update()
    zimg = w2z.GetOutput()
    zarr = vtk_to_numpy(zimg.GetPointData().GetScalars()).reshape(H, W, -1)[::-1, :, :3].copy()
    cam.SetFocalPoint(*c); cam.SetPosition(*(c + 4000 * d)); cam.SetParallelScale(480)
    ren.ResetCameraClippingRange(); win.Render()

    def to_px(r, phi, z):
        co = vtkCoordinate(); co.SetCoordinateSystemToWorld()
        co.SetValue(r * math.cos(math.radians(phi)), r * math.sin(math.radians(phi)), z)
        x, y = co.GetComputedDisplayValue(ren)
        return x, H - y

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(arr); ax.set_axis_off()
    tx, ty = to_px(*tiles_c, 20)
    dx, dy = to_px(*dimes_c, 0)
    kw = dict(fontsize=13, arrowprops=dict(arrowstyle="-", color="0.2", lw=1.0), color="0.1")
    ax.annotate("printed tungsten tile pair (EB-PBF, JEOL)\nDIII-D Tile Testing Campaign, 2026\nreconstruction grade C",
                xy=(tx, ty), xytext=(tx + 330, ty - 210), **kw)
    ax.annotate("DiMES port: seven-button holder with 6 mm printed\nsamples (LPBF W, LPBF W-10Ta, EB-PBF W; grade D);\nthe printed W lithium CPS was exposed here too",
                xy=(dx, dy), xytext=(dx + 160, dy + 170), **kw)
    zx0, zy0 = int(W * 0.28), int(H * 0.22)   # crop the zoomed render around its center
    crop = zarr[zy0:H - zy0, zx0:W - zx0]
    ins = fig.add_axes([0.02, 0.10, 0.24, 0.30]); ins.imshow(crop); ins.set_xticks([]); ins.set_yticks([])
    for sp in ins.spines.values():
        sp.set_color("0.3")
    ins.set_title("DiMES head, zoomed (48 mm, est.)", fontsize=11, color="0.1")
    zpx = crop.shape[0] / (2 * 34 * (1 - 2 * 0.22))
    ins.plot([12, 12 + 10 * zpx], [crop.shape[0] - 14] * 2, color="0.1", lw=2.5)
    ins.text(12, crop.shape[0] - 22, "10 mm", fontsize=9, color="0.1")
    ax.text(30, 40, "Printed parts in a sector of DIII-D's lower divertor (schematic)", fontsize=17, color="0.1")
    ax.text(30, 75, "conventional tiles and floor ghosted; radii, tile pitch and DiMES position are estimates",
            fontsize=12, color="0.35")
    px_per_mm = H / (2 * 480)
    L = 200
    ax.plot([40, 40 + L * px_per_mm], [H - 40, H - 40], color="0.1", lw=3)
    ax.text(40, H - 52, f"{L} mm (at the focal plane)", fontsize=11, color="0.1")
    fig.savefig(out, dpi=100)
    print("wrote", out)


if __name__ == "__main__":
    main()
