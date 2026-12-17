"""Context view for the defense-land field: a schematic light tracked vehicle's rear running-gear corner with
printed spares from the catalog in place, occluders (hull side, track, transmission) ghosted.

    python context-view/build_context.py      (CadQuery env, DISPLAY=:97)

The vehicle geometry is generic and schematic: proportions of an M113-class light tracked vehicle (24 in road
wheels, a front or rear drive sprocket, torsion-bar road arms), not any vehicle's drawings. The printed parts are
this folder's own reconstructions (their part.yaml files give the grades and sources), placed where they serve:

- the drive sprocket (from the CVR(T) main drive sprocket printed by cold spray at Project Convergence 2022),
- the road-wheel bearing cover (Australian Army M113, cold spray, 2021),
- the transmission mount (Bradley, cold spray, ARL and University of Tennessee, 2024),
- the final-drive saddle (M1 Abrams, Anniston Army Depot laser-deposition repair).

Parts from different vehicles are shown on one generic corner to show where each kind of printed spare sits; they
are not drawn to one vehicle's scale (each is scaled to fit this corner, with its scale noted in the legend).
Writes context-view/context.png (and context-view/scene.json with each placement).
"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "_lib"))
os.environ.setdefault("DISPLAY", ":97")
import cadquery as cq  # noqa: E402

OUT = HERE
TMP = Path("/tmp/context-view")
TMP.mkdir(exist_ok=True)

# ---------------- schematic vehicle corner (mm); x forward, y outboard, z up; ground at z = 0
RW_D, RW_W, RW_GAP = 610.0, 110.0, 60.0  # road wheel: 24 in, dual wheels with a gap
TRACK_W, SHOE_T, PITCH = 380.0, 40.0, 150.0
AXLE_Z = RW_D / 2 + SHOE_T  # road wheel axle height above ground
SPROCKET_PD = 560.0  # pitch diameter of the generic drive sprocket
SPROCKET_X = 0.0  # rear corner: sprocket at the back (x = 0), wheels forward of it
SPROCKET_Z = AXLE_Z + 260.0
WHEEL_XS = [520.0, 1220.0]  # two road-wheel stations shown
HULL_Y = -60.0  # hull side plate's outer face (wheels are outboard, y > 0)


def wheel(x):
    w = cq.Workplane("XZ").center(x, AXLE_Z)
    a = w.circle(RW_D / 2).circle(RW_D / 2 - 70).extrude(-RW_W).translate((0, 0, 0))
    disc = cq.Workplane("XZ").center(x, AXLE_Z).circle(RW_D / 2 - 60).extrude(-12).translate((0, RW_W / 2 - 6, 0))
    one = a.union(disc)
    two = one.translate((0, RW_W + RW_GAP, 0))
    return one.union(two).translate((0, 40.0, 0))


def road_arm(x):
    # trailing arm from the torsion-bar housing (behind and above the wheel) to the wheel spindle
    pivot = (x + 330.0, AXLE_Z + 110.0)
    L = math.dist(pivot, (x, AXLE_Z))
    ang = math.degrees(math.atan2(AXLE_Z - pivot[1], x - pivot[0]))
    arm = (cq.Workplane("XZ").rect(L, 70).extrude(-45).translate((L / 2, 0, 0))
           .rotate((0, 0, 0), (0, 1, 0), -ang).translate((pivot[0], 0, pivot[1])))
    hub = cq.Workplane("XZ").center(x, AXLE_Z).circle(55).extrude(-60)
    tb = cq.Workplane("XZ").center(*pivot).circle(60).extrude(-80).translate((0, -20, 0))
    return arm.union(hub).union(tb).translate((0, -20.0, 0))


def hull_side():
    return (cq.Workplane("XY").box(1900, 30, 1300, centered=(False, True, False))
            .translate((-250.0, HULL_Y - 15, AXLE_Z - 120)))


def track_band():
    # a band around the sprocket and the two road wheels, drawn as a swept rectangle along a rounded polyline
    pts = [(SPROCKET_X - SPROCKET_PD / 2 - SHOE_T / 2, SPROCKET_Z), (SPROCKET_X, SPROCKET_Z + SPROCKET_PD / 2 + SHOE_T / 2),
           (WHEEL_XS[-1] + 400, SPROCKET_Z + SPROCKET_PD / 2 + SHOE_T / 2 - 40), (WHEEL_XS[-1] + 400, SHOE_T / 2),
           (SPROCKET_X + 150, SHOE_T / 2)]
    outer = cq.Workplane("XZ").polyline(pts).close().offset2D(SHOE_T / 2, "arc").extrude(-TRACK_W)
    inner = cq.Workplane("XZ").polyline(pts).close().offset2D(-SHOE_T / 2, "arc").extrude(-TRACK_W)
    band = outer.cut(inner)
    return band.translate((0, 20.0, 0))


def final_drive():
    housing = cq.Workplane("XZ").center(SPROCKET_X, SPROCKET_Z).circle(230).extrude(220).translate((0, HULL_Y, 0))
    return housing


def transmission():
    return cq.Workplane("XY").box(900, 700, 520, centered=(False, False, False)).translate((-200.0, HULL_Y - 900, SPROCKET_Z - 300))


def export(shape, name):
    p = TMP / f"{name}.stl"
    cq.exporters.export(shape, str(p), tolerance=1.0, angularTolerance=0.3)
    return p


def load_part(slug):
    """A reconstruction's STL (built by its build.py), or None if it isn't built yet."""
    p = ROOT / slug / f"{slug}.stl"
    return p if p.exists() else None


def place(stl, scale=1.0, rot=((0, 0, 1), 0.0), at=(0, 0, 0), rot2=None, center=True):
    import trimesh
    m = trimesh.load(stl, force="mesh")
    if center:
        m.apply_translation(-m.bounds.mean(axis=0))
    m.apply_scale(scale)
    for r in (rot, rot2):
        if r:
            ax, deg = r
            m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), ax))
    m.apply_translation(at)
    return m


def render(actors, png, view=(1.0, 1.6, 0.75), size=(1600, 1100), labels=()):
    import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
    from vtkmodules.vtkCommonCore import vtkPoints
    from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
    from vtkmodules.vtkRenderingCore import (vtkActor, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow,
                                             vtkWindowToImageFilter, vtkLightKit, vtkCoordinate)
    from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
    from vtkmodules.util.numpy_support import vtk_to_numpy, numpy_to_vtk, numpy_to_vtkIdTypeArray
    ren = vtkRenderer()
    ren.SetBackground(1, 1, 1)
    ren.SetUseDepthPeeling(1)
    ren.SetMaximumNumberOfPeels(8)
    allv = []
    for mesh, color, opacity in actors:
        V = np.asarray(mesh.vertices, float)
        F = np.asarray(mesh.faces, np.int64)
        allv.append(V)
        pts = vtkPoints()
        pts.SetData(numpy_to_vtk(V, deep=True))
        cells = vtkCellArray()
        cells.SetCells(len(F), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(F), 1), 3, np.int64), F]).ravel(), deep=True))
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
        pr.SetColor(*color)
        pr.SetOpacity(opacity)
        pr.SetSpecular(0.2)
        pr.SetDiffuse(0.85)
        pr.SetAmbient(0.15)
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
    diag = np.linalg.norm(V.max(0) - V.min(0))
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*c)
    cam.SetPosition(*(c + vd * diag * 3))
    cam.SetViewUp(0, 0, 1)
    cam.SetParallelProjection(1)
    ren.ResetCamera()
    cam.SetParallelScale(cam.GetParallelScale() * 0.80)
    ren.ResetCameraClippingRange()
    win.Render()
    # label anchor points -> display coordinates
    disp = []
    for text, xyz in labels:
        co = vtkCoordinate()
        co.SetCoordinateSystemToWorld()
        co.SetValue(*xyz)
        x, y = co.GetComputedDoubleDisplayValue(ren)
        disp.append((text, x, size[1] - y))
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
    return arr, disp, mmpp


def main():
    import trimesh
    ghost = (0.55, 0.60, 0.68)
    steel = (0.45, 0.47, 0.50)
    actors, labels, placed = [], [], []
    for name, shape, col, op in (("hull side", hull_side(), ghost, 0.12), ("track", track_band(), (0.25, 0.25, 0.25), 0.18),
                                 ("transmission", transmission(), ghost, 0.10), ("final drive", final_drive(), steel, 0.35)):
        actors.append((trimesh.load(export(shape, name.replace(" ", "-")), force="mesh"), col, op))
    for i, x in enumerate(WHEEL_XS):
        actors.append((trimesh.load(export(wheel(x), f"wheel{i}"), force="mesh"), (0.20, 0.20, 0.22), 0.55))
        actors.append((trimesh.load(export(road_arm(x), f"arm{i}"), force="mesh"), steel, 0.45))
    hi = [(0.93, 0.45, 0.13), (0.10, 0.55, 0.65), (0.75, 0.20, 0.45), (0.25, 0.60, 0.20)]
    spec = json.loads((HERE / "placements.json").read_text()) if (HERE / "placements.json").exists() else []
    for k, s in enumerate(spec):
        stl = load_part(s["slug"])
        if stl is None:
            print("not built yet:", s["slug"])
            continue
        m = place(stl, s.get("scale", 1.0), tuple(s.get("rot", ((0, 0, 1), 0.0))), tuple(s["at"]),
                  tuple(s["rot2"]) if s.get("rot2") else None)
        actors.append((m, hi[k % len(hi)], 1.0))
        labels.append((s["label"], tuple(m.bounds.mean(axis=0))))
        placed.append({**s, "color": hi[k % len(hi)]})
    img, disp, mmpp = render(actors, OUT / "context.png", labels=labels)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(14.5, 10.5), dpi=110)
    ax.imshow(img)
    ax.set_axis_off()
    for (text, x, y), p in zip(disp, placed):
        ax.annotate(text, (x, y), xytext=(x + p.get("dx", 60), y + p.get("dy", -60)), fontsize=9,
                    color="#111111", ha="left", arrowprops=dict(arrowstyle="-", color=p["color"], lw=1.6),
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=p["color"], lw=1.4))
    L = 500.0
    px = L / mmpp
    ax.plot([40, 40 + px], [img.shape[0] - 40] * 2, color="#222222", lw=3)
    ax.text(40 + px / 2, img.shape[0] - 52, "500 mm (vehicle; printed parts at the scales in their labels)",
            ha="center", va="bottom", fontsize=8.5)
    ax.set_title("Printed spares in place on a schematic light tracked vehicle's running-gear corner "
                 "(hull side, track and transmission ghosted)\nGeneric vehicle geometry; printed parts are this "
                 "folder's reconstructions (grades and sources in each part.yaml)", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "context.png", facecolor="white")
    (OUT / "scene.json").write_text(json.dumps(placed, indent=1))
    print("wrote", OUT / "context.png", len(placed), "parts placed")


if __name__ == "__main__":
    main()
