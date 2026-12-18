"""Context view for the defense-land field: a schematic light tracked vehicle's front running-gear corner with
printed spares from the catalog in place, occluders (hull side, track, transmission) ghosted.

    python context-view/build_context.py      (CadQuery env, DISPLAY=:97)

The vehicle geometry is generic and schematic: proportions of an M113-class light tracked vehicle (24 in road
wheels, a front drive sprocket as on the M113, Bradley, CV90 and CVR(T), torsion-bar road arms), not any vehicle's
drawings. Forward is -x (the sprocket at x = 0 leads; the road wheels trail it), outboard is +y, up is +z. The printed parts are
this folder's own reconstructions (their part.yaml files give the grades and sources), placed where they serve:

- the drive sprocket (from the CVR(T) main drive sprocket printed by cold spray at Project Convergence 2022),
- the road-wheel bearing cover (Australian Army M113, cold spray, 2021),
- the transmission mount (Bradley, cold spray, ARL and University of Tennessee, 2024),
- the final-drive saddle (M1 Abrams, Anniston Army Depot laser-deposition repair).

Parts from different vehicles are shown on one generic corner to show where each kind of printed spare sits; they
are not drawn to one vehicle's scale (each is scaled to fit this corner, with its scale noted in the legend).
Writes context-view/context.png (and context-view/scene.json with each placement), then a turntable of the
same scene, context-view/context-turntable.mp4 and a half-size context-turntable.gif (skip with --no-animation).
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
TRACK_W, SHOE_T, PITCH = 300.0, 40.0, 150.0
AXLE_Z = RW_D / 2 + SHOE_T  # road wheel axle height above ground
SPROCKET_PD = 560.0  # pitch diameter of the generic drive sprocket
SPROCKET_X = 0.0  # front corner: sprocket at the front (x = 0), road wheels behind it at +x
SPROCKET_Z = AXLE_Z + 260.0
WHEEL_XS = [520.0, 1220.0]  # the first two road-wheel stations behind the sprocket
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
    """The track as an open band: top run, wrap around the back of the sprocket, the run down to the first road
    wheel, and the ground run under the wheels, cut off at the scene's front edge (no closing segment)."""
    r_s, c_s = SPROCKET_PD / 2, np.array([SPROCKET_X, SPROCKET_Z])
    r_w, c_w = RW_D / 2, np.array([WHEEL_XS[0], AXLE_Z])
    x_end = WHEEL_XS[-1] + 450.0
    # lower external tangent from the sprocket circle to the first road wheel (both wrapped on their undersides)
    best = None
    for a in np.radians(np.linspace(180, 330, 1501)):
        p = c_s + r_s * np.array([math.cos(a), math.sin(a)])
        t = np.array([-math.sin(a), math.cos(a)])  # tangent direction for counterclockwise travel
        # the line p + s t must touch the wheel circle on its underside: distance from c_w equals r_w
        v_ = c_w - p
        dist = t[0] * v_[1] - t[1] * v_[0]  # signed: the wheel center must lie on the inner (left) side
        if best is None or abs(dist - r_w) < best[0]:
            best = (abs(dist - r_w), a, p, t)
    _, a_t, p_t, t_t = best
    s_t = float(np.dot(c_w - p_t, t_t))
    q = p_t + s_t * t_t  # tangent point on the wheel
    b_t = math.atan2(q[1] - c_w[1], q[0] - c_w[0])
    path = [(x_end, SPROCKET_Z + r_s - 120.0)]
    path += [tuple(c_s + r_s * np.array([math.cos(a), math.sin(a)])) for a in np.linspace(math.pi / 2, a_t, 40)]
    path += [tuple(c_w + r_w * np.array([math.cos(b), math.sin(b)])) for b in np.linspace(b_t, -math.pi / 2, 12)]
    path += [(x_end, AXLE_Z - r_w)]
    P = np.array(path)
    D = np.gradient(P, axis=0)
    D /= np.linalg.norm(D, axis=1)[:, None]
    N = np.stack([D[:, 1], -D[:, 0]], axis=1)  # outward (away from the wheels) for this travel direction
    outer = P + N * SHOE_T
    poly = [tuple(map(float, v)) for v in P] + [tuple(map(float, v)) for v in outer[::-1]]
    band = cq.Workplane("XZ").polyline(poly).close().extrude(-TRACK_W)
    return band.translate((0, 30.0, 0))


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


def _scene(actors, size):
    """VTK renderer and off-screen window holding the actors; returns (renderer, window, all vertices)."""
    import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
    from vtkmodules.vtkCommonCore import vtkPoints
    from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
    from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow, vtkLightKit
    from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
    from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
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
    return ren, win, np.vstack(allv)


def _grab(win, size):
    from vtkmodules.vtkRenderingCore import vtkWindowToImageFilter
    from vtkmodules.util.numpy_support import vtk_to_numpy
    w2i = vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.SetInputBufferTypeToRGB()
    w2i.ReadFrontBufferOff()
    w2i.Update()
    img = w2i.GetOutput()
    nx, ny, _ = img.GetDimensions()
    return vtk_to_numpy(img.GetPointData().GetScalars()).reshape(ny, nx, 3)[::-1]


def render(actors, png, view=(1.0, 1.6, 0.75), size=(1600, 1100), labels=()):
    from vtkmodules.vtkRenderingCore import vtkCoordinate
    ren, win, V = _scene(actors, size)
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
    arr = _grab(win, size)
    mmpp = 2 * cam.GetParallelScale() / size[1]
    win.Finalize()
    return arr, disp, mmpp


def animate(actors, placed, mp4, gif, n=96, fps=12, size=(1120, 720), header=112, view=(-1.0, 1.5, 0.95)):
    """Turntable of the same scene: the camera circles the vertical axis through the scene's center at the still's
    elevation, with a fixed zoom, so the 500 mm scale bar holds in every frame. Writes an MP4 and a smaller GIF."""
    import imageio_ffmpeg
    import matplotlib
    from PIL import Image, ImageDraw, ImageFont
    fonts = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    f_title = ImageFont.truetype(str(fonts / "DejaVuSans-Bold.ttf"), 17)
    f_text = ImageFont.truetype(str(fonts / "DejaVuSans.ttf"), 13)
    ren, win, V = _scene(actors, size)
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
    mmpp = 2 * cam.GetParallelScale() / size[1]
    W, H = size[0], size[1] + header
    frames = []
    for i in range(n):
        if i:
            cam.Azimuth(360.0 / n)
        ren.ResetCameraClippingRange()
        win.Render()
        img = Image.new("RGB", (W, H), "white")
        img.paste(Image.fromarray(np.ascontiguousarray(_grab(win, size))), (0, header))
        d = ImageDraw.Draw(img)
        d.text((14, 8), "Printed spares on a schematic light tracked vehicle's front running-gear corner (turntable)",
               font=f_title, fill="#111111")
        d.text((14, 32), "Hull side, track, wheels and transmission ghosted. Generic M113-class geometry; the printed "
               "parts are this folder's reconstructions from several vehicles, all at 1.0x.", font=f_text, fill="#333333")
        x, y = 14, 56
        for p in placed:  # legend: one swatch and one line per placed part
            col = tuple(int(255 * v) for v in p["color"])
            text = p["label"].replace("\n", " ")
            w = d.textlength(text, font=f_text)
            if x + 22 + w > W - 10:
                x, y = 14, y + 19
            d.rectangle([x, y + 2, x + 13, y + 15], fill=col)
            d.text((x + 19, y), text, font=f_text, fill="#111111")
            x += 19 + w + 22
        px = 500.0 / mmpp
        d.line([(24, H - 28), (24 + px, H - 28)], fill="#222222", width=4)
        d.text((24 + px / 2 - 26, H - 48), "500 mm", font=f_text, fill="#222222")
        frames.append(np.asarray(img))
    win.Finalize()
    wr = imageio_ffmpeg.write_frames(str(mp4), (W, H), fps=fps, codec="libx264", pix_fmt_out="yuv420p",
                                     output_params=["-crf", "28", "-preset", "slow", "-movflags", "+faststart"],
                                     macro_block_size=16)
    wr.send(None)
    for fr in frames:
        wr.send(np.ascontiguousarray(fr))
    wr.close()
    small = [Image.fromarray(fr).resize((W // 2, H // 2), Image.LANCZOS) for fr in frames[::2]]
    pal = [im.convert("P", palette=Image.ADAPTIVE, colors=96) for im in small]
    pal[0].save(gif, save_all=True, append_images=pal[1:], duration=int(2000 / fps), loop=0, optimize=True)
    print("wrote", mp4, gif, len(frames), "frames")


def main():
    import trimesh
    ghost = (0.55, 0.60, 0.68)
    steel = (0.45, 0.47, 0.50)
    actors, labels, placed = [], [], []
    for name, shape, col, op in (("hull side", hull_side(), ghost, 0.12), ("track", track_band(), (0.25, 0.25, 0.25), 0.18),
                                 ("transmission", transmission(), ghost, 0.10), ("final drive", final_drive(), steel, 0.35)):
        actors.append((trimesh.load(export(shape, name.replace(" ", "-")), force="mesh"), col, op))
    for i, x in enumerate(WHEEL_XS):
        actors.append((trimesh.load(export(wheel(x), f"wheel{i}"), force="mesh"), (0.20, 0.20, 0.22), 0.30))
        actors.append((trimesh.load(export(road_arm(x), f"arm{i}"), force="mesh"), steel, 0.30))
    hi = [(0.93, 0.45, 0.13), (0.10, 0.55, 0.65), (0.75, 0.20, 0.45), (0.25, 0.60, 0.20), (0.85, 0.70, 0.10),
          (0.45, 0.30, 0.75)]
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
    img, disp, mmpp = render(actors, OUT / "context.png", view=(-1.0, 1.5, 0.95), labels=labels)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(14.5, 10.5), dpi=110)
    ax.imshow(img)
    ax.set_axis_off()
    W_img = img.shape[1]
    for (text, x, y), p in zip(disp, placed):  # labels sit in the left and right margins, at the given heights
        left = p.get("side", "left") == "left"
        tx = 20 if left else W_img - 20
        ax.annotate(text, (x, y), xytext=(tx, p.get("ly", 150)), fontsize=9, color="#111111",
                    ha="left" if left else "right", va="center",
                    arrowprops=dict(arrowstyle="-", color=p["color"], lw=1.6),
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=p["color"], lw=1.4))
    L = 500.0
    px = L / mmpp
    ax.plot([40, 40 + px], [img.shape[0] - 40] * 2, color="#222222", lw=3)
    ax.text(40 + px / 2, img.shape[0] - 52, "500 mm",
            ha="center", va="bottom", fontsize=8.5)
    ax.set_title("Printed spares in place on a schematic light tracked vehicle's front running-gear corner "
                 "(hull side, track, wheels and transmission ghosted)\nGeneric M113-class geometry; the printed parts "
                 "are this folder's reconstructions from several vehicles, all at 1.0x (grades and sources in each "
                 "part.yaml)", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "context.png", facecolor="white")
    (OUT / "scene.json").write_text(json.dumps(placed, indent=1))
    print("wrote", OUT / "context.png", len(placed), "parts placed")
    if "--no-animation" not in sys.argv:
        animate(actors, placed, OUT / "context-turntable.mp4", OUT / "context-turntable.gif")


if __name__ == "__main__":
    main()
