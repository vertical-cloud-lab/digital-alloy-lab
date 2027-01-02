"""Context view for the medical-implant field (issue 579): two printed implants in their systems, bone ghosted.

Left: a total hip. The printed part is the porous acetabular shell (the Trident II Tritanium reconstruction from
`../stryker-trident-ii-tritanium-acetabular-shell/`), with a polyethylene liner, a 36 mm femoral head and a
tapered-wedge femoral stem (both conventionally made, drawn as generic shapes), inside a ghosted hemipelvis and
proximal femur.
Right: a lumbar segment (L4-L5) with two printed posterior lumbar cages (the Tritanium PL reconstruction from
`../stryker-tritanium-pl-cage/`) in the disc space and an SI joint implant (the iFuse-3D reconstruction) shown
beside it, vertebrae ghosted.

The bones are schematic shapes drawn here (an envelope of typical adult size), not taken from any patient image.
Cup orientation 40 deg inclination, 15 deg anteversion and a 130 deg neck-shaft angle are textbook values (est.).

    python _lib/runbuild.py context      (CadQuery env; DISPLAY=:97 with Xvfb)

Writes context/hip-and-spine.png (two panels) and context/hip-turntable.gif (a short turntable of the hip).
"""
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
F = HERE.parent
sys.path.insert(0, str(F / "_lib"))
import cadquery as cq  # noqa: E402

os.environ.setdefault("DISPLAY", ":97")
TMP = Path("/tmp/context-meshes")
TMP.mkdir(exist_ok=True)


def stl(shape, name, tol=0.08):
    p = TMP / f"{name}.stl"
    cq.exporters.export(shape, str(p), tolerance=tol, angularTolerance=0.2)
    return p


def rot_to(shape, n_from, n_to):
    a, b = np.array(n_from, float), np.array(n_to, float)
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    ax = np.cross(a, b)
    if np.linalg.norm(ax) < 1e-9:
        return shape
    ang = math.degrees(math.acos(np.clip(a @ b, -1, 1)))
    return shape.rotate((0, 0, 0), tuple(ax), ang)


# ---------------------------------------------------------------------------------------------------- hip
CUP_OD, HEAD_D = 54.0, 36.0  # the reconstructed 54 mm shell; a 36 mm head (common pairing, est.)
incl, antev = 40.0, 15.0
n_open = np.array([math.sin(math.radians(incl)), -math.sin(math.radians(antev)) * 0.3, -math.cos(math.radians(incl))])
shell = cq.importers.importStep(str(F / "stryker-trident-ii-tritanium-acetabular-shell" /
                                    "stryker-trident-ii-tritanium-acetabular-shell.step"))
shell = rot_to(shell, (0, 0, 1), n_open)
liner = (cq.Workplane("XY").sphere(22.0).cut(cq.Workplane("XY").sphere(HEAD_D / 2 + 0.2))
         .intersect(cq.Workplane("XY").box(60, 60, 30, centered=(True, True, False)).translate((0, 0, -30))))
liner = rot_to(liner, (0, 0, 1), n_open)
head = cq.Workplane("XY").sphere(HEAD_D / 2)
# stem: neck from the head center down-laterally at 130 deg to the shaft, then a tapered wedge body
neck_len, nsa = 38.0, 130.0
v = np.array([-math.sin(math.radians(180 - nsa)), 0, math.cos(math.radians(180 - nsa))])  # shoulder -> head
shoulder = -neck_len * v
neck = cq.Solid.makeCone(7.0, 5.5, neck_len - 6, cq.Vector(*shoulder), cq.Vector(*v))
body = (cq.Workplane("XY").workplane(offset=shoulder[2] - 4).rect(34, 14).workplane(offset=-125).rect(10, 8)
        .loft(combine=True).translate((shoulder[0] + 6, 0, 0)))
shoulder_blk = cq.Workplane("XY").box(30, 14, 14).translate((shoulder[0] + 8, 0, shoulder[2] - 2))
stem = body.union(shoulder_blk).union(cq.Workplane("XY").add(neck))
# ghosted bone: proximal femur (shaft, trochanter, neck stump at the osteotomy) and a schematic hemipelvis
shaft_top = shoulder[2] + 8
sx = shoulder[0] + 6  # stem (and femoral canal) axis
femur = (cq.Workplane("XY").workplane(offset=shaft_top - 200).circle(15.5).extrude(140).translate((sx, 0, 0))
         .union(cq.Workplane("XY").workplane(offset=shaft_top - 60).circle(16).workplane(offset=60).ellipse(30, 22)
                .loft().translate((sx + 4, 0, 0)))
         .union(cq.Workplane("XY").sphere(16).translate((sx + 26, 0, shaft_top - 4))))
# schematic hemipelvis: acetabular block around the socket, iliac wing above, ischium below, pubic ramus medially
acet = cq.Workplane("XY").sphere(CUP_OD / 2 + 12).translate(tuple(-6 * n_open))
ilium = (cq.Workplane("XZ").ellipse(48, 62).extrude(6, both=True).rotate((0, 0, 0), (0, 0, 1), -20)
         .translate((-20, 4, 70)))
ischium = cq.Workplane("XY").circle(11).extrude(55).rotate((0, 0, 0), (1, 0, 0), 160).translate((-8, 6, -18))
pubis = cq.Workplane("YZ").circle(9).extrude(-60).translate((-10, -14, -14))
pelvis = acet.union(ilium).union(ischium).union(pubis).cut(cq.Workplane("XY").sphere(CUP_OD / 2 + 0.3))
hip = [("pelvis (ghosted)", stl(pelvis, "pelvis", 0.3), (0.93, 0.86, 0.74), 0.16),
       ("femur (ghosted)", stl(femur, "femur", 0.3), (0.93, 0.86, 0.74), 0.16),
       ("printed acetabular shell", stl(shell, "shell"), (0.89, 0.47, 0.18), 1.0),
       ("polyethylene liner", stl(liner, "liner"), (0.95, 0.95, 0.93), 1.0),
       ("femoral head", stl(head, "head"), (0.78, 0.80, 0.84), 1.0),
       ("femoral stem", stl(stem, "stem", 0.15), (0.62, 0.65, 0.70), 1.0)]

# ---------------------------------------------------------------------------------------------------- spine
DISC = 10.0  # disc height at the cage (the 10 mm cage)
vb = lambda z: (cq.Workplane("XY").ellipse(25, 18).extrude(27).edges().fillet(2.5).translate((0, 0, z)))  # noqa: E731
upper, lower = vb(DISC / 2), vb(-DISC / 2 - 27)
cage = cq.importers.importStep(str(F / "stryker-tritanium-pl-cage" / "stryker-tritanium-pl-cage.step"))
# two cages, long axis anterior-posterior (y), nose forward, either side of the midline
c1 = cage.rotate((0, 0, 0), (0, 0, 1), 90).translate((-9, -2, 0))
c2 = cage.rotate((0, 0, 0), (0, 0, 1), 90).translate((9, -2, 0))
spine = [("L4 vertebral body (ghosted)", stl(upper, "l4", 0.3), (0.93, 0.86, 0.74), 0.18),
         ("L5 vertebral body (ghosted)", stl(lower, "l5", 0.3), (0.93, 0.86, 0.74), 0.18),
         ("printed PL cages", stl(c1, "cage1"), (0.89, 0.47, 0.18), 1.0),
         ("", stl(c2, "cage2"), (0.89, 0.47, 0.18), 1.0)]


def render(items, view, size=(620, 720), up=(0, 0, 1), zoom=1.0):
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
    allv = []
    for _, path, col, op in items:
        m = trimesh.load(path, force="mesh")
        V, Fc = np.asarray(m.vertices), np.asarray(m.faces, dtype=np.int64)
        allv.append(V)
        pts = vtkPoints()
        pts.SetData(numpy_to_vtk(V, deep=True))
        cells = vtkCellArray()
        cells.SetCells(len(Fc), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(Fc), 1), 3), Fc]).ravel(), deep=True))
        poly = vtkPolyData()
        poly.SetPoints(pts)
        poly.SetPolys(cells)
        nrm = vtkPolyDataNormals()
        nrm.SetInputData(poly)
        nrm.SetFeatureAngle(35)
        nrm.Update()
        mp = vtkPolyDataMapper()
        mp.SetInputConnection(nrm.GetOutputPort())
        a = vtkActor()
        a.SetMapper(mp)
        pr = a.GetProperty()
        pr.SetColor(*col)
        pr.SetOpacity(op)
        pr.SetSpecular(0.3 if op == 1.0 else 0.0)
        pr.SetSpecularPower(30)
        ren.AddActor(a)
    kit = vtkLightKit()
    kit.AddLightsToRenderer(ren)
    win = vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetAlphaBitPlanes(1)
    win.SetMultiSamples(0)
    win.AddRenderer(ren)
    win.SetSize(*size)
    V = np.vstack(allv)
    c = (V.min(0) + V.max(0)) / 2
    vd = np.array(view, float)
    vd /= np.linalg.norm(vd)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*c)
    cam.SetPosition(*(c + vd * 600))
    cam.SetViewUp(*up)
    cam.SetParallelProjection(1)
    ren.ResetCamera()
    cam.SetParallelScale(cam.GetParallelScale() / zoom)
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
    return arr, mmpp


def legend(ax, items):
    from matplotlib.patches import Patch
    hs = [Patch(facecolor=col, edgecolor="#888888", alpha=max(op, 0.35), label=lab) for lab, _, col, op in items if lab]
    ax.legend(handles=hs, loc="upper left", fontsize=8, frameon=False)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, str(F / "_lib"))
    from refpart import _nice
    fig, axs = plt.subplots(1, 2, figsize=(12, 7.2), dpi=110)
    for ax, items, view, title, zoom in ((axs[0], hip, (0.35, -1, 0.15), "Total hip: printed porous acetabular shell", 1.05),
                                         (axs[1], spine, (0.9, -1, 0.55), "L4-L5: two printed posterior lumbar cages", 1.0)):
        img, mmpp = render(items, view, zoom=zoom)
        ax.imshow(img)
        ax.set_axis_off()
        L = _nice(img.shape[1] * mmpp * 0.25)
        px = L / mmpp
        y0 = img.shape[0] - 25
        ax.plot([25, 25 + px], [y0, y0], color="#222222", lw=3)
        ax.text(25 + px / 2, y0 - 10, f"{L:g} mm", ha="center", va="bottom", fontsize=9)
        ax.set_title(title, fontsize=11)
        legend(ax, items)
    fig.tight_layout(rect=(0, 0.04, 1, 0.97))
    fig.text(0.5, 0.012, "Medical implants made by metal AM, in place: printed parts orange; bone ghosted and schematic "
             "(typical adult sizes, not from a patient image)", ha="center", fontsize=9, color="#333333")
    fig.savefig(HERE / "hip-and-spine.png", facecolor="white")
    plt.close(fig)
    # turntable of the hip
    from PIL import Image
    frames = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        img, _ = render(hip, (math.sin(a), -math.cos(a), 0.2), size=(360, 420), zoom=1.05)
        frames.append(Image.fromarray(img).quantize(colors=96, method=Image.Quantize.MEDIANCUT))
    frames[0].save(HERE / "hip-turntable.gif", save_all=True, append_images=frames[1:], duration=120, loop=0,
                   optimize=True)
    print("context written")


if __name__ == "__main__":
    main()
