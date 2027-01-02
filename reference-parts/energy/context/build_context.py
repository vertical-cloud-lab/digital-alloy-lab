"""Context view for the energy field (issue 578): printed parts in their system.

An SGT-800-class annular combustor and turbine inlet, drawn around three of this folder's reconstructions: a ring of
one-piece AM DLE burners (siemens-sgt-600-700-800-am-dle-burner), the first-stage AM vane ring
(siemens-sgt-800-am-vane-1) and the AM heat-shield ring over the first blade row (siemens-sgt-800-am-heat-shield-1).
The casing, combustor liner, rotor drum and first blade row are occluders: drawn ghosted, as plain shells with
estimated sizes. The layout is illustrative, not a reconstruction: counts and radii are our estimates (below).

    python context/build_context.py            (CadQuery env, DISPLAY=:97; needs the three parts' STL files,
                                                so build them first with _lib/runbuild.py)

Writes context/context.png (cutaway view with legend and scale bar) and context/context-turntable.gif.
"""
import math
import os
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
RP = HERE.parent
os.environ.setdefault("DISPLAY", ":97")

# ---- layout (mm), our estimates for an SGT-800-class engine; not sourced dimensions
N_BURNERS = 30          # est.: annular combustor with a ring of DLE burners
R_BURNER = 960.0        # burner ring radius, est. (30 burners of 170 mm OD need >= ~0.9 m)
N_VANES = 60            # vane-1 count, est. from the reconstructed platform pitch (~69 mm) at r = 700 mm
R_VANE_HUB = 690.0      # vane-1 hub radius, est.
Z_VANE = 900.0          # axial position of vane 1 (combustor exit), est.
N_HS = 46               # heat-shield segments over blade 1, est. from the reconstructed segment width (~111 mm)
R_HS = 812.0            # heat-shield inner radius, est.
Z_HS = 1010.0           # axial position of heat shield 1, est.

PARTS = {"burner": "siemens-sgt-600-700-800-am-dle-burner", "vane": "siemens-sgt-800-am-vane-1",
         "hs": "siemens-sgt-800-am-heat-shield-1"}
COLORS = {"burner": (0.91, 0.50, 0.20), "vane": (0.25, 0.47, 0.80), "hs": (0.30, 0.66, 0.42),
          "ghost": (0.62, 0.65, 0.70), "blade": (0.55, 0.55, 0.58)}


def load(key):
    p = RP / PARTS[key] / f"{PARTS[key]}.stl"
    if not p.exists():
        sys.exit(f"{p} not found: build {PARTS[key]} first (python _lib/runbuild.py {PARTS[key]})")
    return trimesh.load(p, force="mesh")


def ring_copies(mesh, n, place, keep=None):
    """n copies of mesh; place(k) returns a 4x4 transform. keep(theta) filters copies (for the cutaway)."""
    out = []
    for k in range(n):
        th = 2 * math.pi * k / n
        if keep is not None and not keep(th):
            continue
        m = mesh.copy()
        m.apply_transform(place(th))
        out.append(m)
    return trimesh.util.concatenate(out)


def rot_z(th):
    c, s = math.cos(th), math.sin(th)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=float)


def frame(th, r, z, local_to_world):
    """Place a part whose local axes map to (axial, radial, tangential) as given by local_to_world (3x3 with
    columns = where local x, y, z go in the (radial, tangential, axial) frame) at angle th, radius r, axial z."""
    er = np.array([math.cos(th), math.sin(th), 0.0])
    et = np.array([-math.sin(th), math.cos(th), 0.0])
    ez = np.array([0.0, 0.0, 1.0])
    B = np.column_stack([er, et, ez]) @ local_to_world
    T = np.eye(4)
    T[:3, :3] = B
    T[:3, 3] = er * r + ez * z
    return T


def shell(r_in, r_out, z0, z1, sections=96):
    """Thin annular shell (a tube wall) as a mesh."""
    a = trimesh.creation.annulus(r_min=r_in, r_max=r_out, height=z1 - z0, sections=sections)
    a.apply_translation((0, 0, (z0 + z1) / 2))
    return a


def cone_shell(r0, r1, z0, z1, t=6.0, sections=96):
    """Thin conical wall from radius r0 at z0 to r1 at z1 (revolved quad)."""
    prof = np.array([[r0, z0], [r1, z1], [r1 + t, z1], [r0 + t, z0]])
    return trimesh.creation.revolve(prof, sections=sections)


def build_scene(cut=True):
    keep = (lambda th: not (0.15 * math.pi < th < 0.85 * math.pi)) if cut else None   # open the top for the cutaway
    burner, vane, hs = load("burner"), load("vane"), load("hs")
    # burner: local z = flow axis (swirler at z=0, premix-tube exit at z=272) -> engine axial; exit at z = 0
    zmax = burner.bounds[1][2]
    B = ring_copies(burner, N_BURNERS, lambda th: frame(th, R_BURNER, -zmax, np.eye(3)[:, [0, 1, 2]]), keep)
    # vane: local z = span (hub platform at z<0, tip platform at z~86) -> radial; local x = chord -> axial;
    # local y -> tangential
    M_v = np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0]], dtype=float)  # columns: local x->axial, y->tangential, z->radial
    V = ring_copies(vane, N_VANES, lambda th: frame(th, R_VANE_HUB + 12.5, Z_VANE, M_v), keep)
    # heat shield: local x = thickness (hot face at x<0) -> radial outward; local y -> tangential; local z -> axial
    M_h = np.eye(3)
    H = ring_copies(hs, N_HS, lambda th: frame(th, R_HS + 4.6, Z_HS, M_h), keep)
    # ghosted occluders (estimated sizes): outer casing, combustor liner walls, rotor drum, blade-1 row as a ring
    ghosts = [shell(1290, 1300, -420, 1180), shell(1110, 1116, 0, 640), shell(770, 776, 0, 640),
              shell(776, 1110, -6, 0),                       # combustor dome (burner exits sit on it)
              cone_shell(1110, 845, 640, Z_VANE - 30), cone_shell(770, 688, 640, Z_VANE - 30),
              shell(600, 606, -420, 1180)]
    blades = shell(700, 808, Z_HS + 8, Z_HS + 56)   # first rotor blade row, as a ghosted annulus
    return {"burner": B, "vane": V, "hs": H, "ghost": trimesh.util.concatenate(ghosts), "blade": blades}


def render(scene, size=(1280, 860), azim=-58.0, elev=22.0, out=None, legend=True):
    import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
    import vtkmodules.vtkInteractionStyle  # noqa: F401
    from vtkmodules.vtkCommonCore import vtkPoints
    from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
    from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
    from vtkmodules.vtkRenderingCore import (vtkActor, vtkLightKit, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow,
                                             vtkWindowToImageFilter)
    from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

    def actor(mesh, col, opacity=1.0):
        pts = vtkPoints()
        pts.SetData(numpy_to_vtk(np.asarray(mesh.vertices, float), deep=True))
        F = np.asarray(mesh.faces, np.int64)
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
        p = a.GetProperty()
        p.SetColor(*col)
        p.SetOpacity(opacity)
        p.SetSpecular(0.2)
        p.SetDiffuse(0.85)
        p.SetAmbient(0.15)
        return a

    ren = vtkRenderer()
    ren.SetBackground(1, 1, 1)
    ren.SetUseDepthPeeling(1)
    ren.SetMaximumNumberOfPeels(8)
    ren.SetOcclusionRatio(0.05)
    for k in ("burner", "vane", "hs"):
        ren.AddActor(actor(scene[k], COLORS[k]))
    ren.AddActor(actor(scene["blade"], COLORS["blade"], 0.22))
    ren.AddActor(actor(scene["ghost"], COLORS["ghost"], 0.10))
    kit = vtkLightKit()
    kit.SetKeyLightIntensity(0.85)
    kit.AddLightsToRenderer(ren)
    win = vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetAlphaBitPlanes(1)
    win.SetMultiSamples(0)
    win.AddRenderer(ren)
    win.SetSize(*size)
    cam = ren.GetActiveCamera()
    c = np.array([0.0, 0.0, 380.0])
    az, el = math.radians(azim), math.radians(elev)
    # camera on a sphere round the scene center: azimuth about the vertical (y), elevation above the x-z plane
    cam.SetFocalPoint(*c)
    cam.SetPosition(*(c + 6000 * np.array([math.cos(el) * math.sin(az), math.sin(el), math.cos(el) * math.cos(az)])))
    cam.SetViewUp(0, 1, 0)
    cam.SetParallelProjection(1)
    ren.ResetCamera()
    cam.SetParallelScale(cam.GetParallelScale() * 0.80)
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
    mm_per_px = 2 * cam.GetParallelScale() / size[1]
    win.Finalize()
    return arr, mm_per_px


def annotate(arr, mm_per_px, path, title=True):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(arr)
    W, H = im.size
    pad = 70 if title else 0
    canvas = Image.new("RGB", (W, H + pad), "white")
    canvas.paste(im, (0, pad))
    dr = ImageDraw.Draw(canvas)
    try:
        f = ImageFont.truetype("DejaVuSans.ttf", 19)
        fs = ImageFont.truetype("DejaVuSans.ttf", 15)
    except OSError:
        f = fs = ImageFont.load_default()
    if title:
        dr.text((20, 10), "Printed parts in their system: SGT-800-class annular combustor and turbine inlet (cutaway)",
                fill="black", font=f)
        dr.text((20, 38), "Layout illustrative (counts and radii estimated); parts are this folder's grade-D "
                "reconstructions. Ghosted: casing, liner, rotor drum, blade-1 row.", fill=(60, 60, 60), font=fs)
    items = [("burner", f"{N_BURNERS} one-piece AM DLE burners (siemens-sgt-600-700-800-am-dle-burner)"),
             ("vane", f"{N_VANES} AM first-stage vanes (siemens-sgt-800-am-vane-1)"),
             ("hs", f"{N_HS} AM heat-shield segments over blade 1 (siemens-sgt-800-am-heat-shield-1)"),
             ("ghost", "occluders, ghosted (estimated shells)")]
    y = pad + 14
    for k, txt in items:
        col = tuple(int(255 * c) for c in COLORS[k])
        dr.rectangle((22, y, 40, y + 16), fill=col, outline="black")
        dr.text((48, y - 1), txt, fill="black", font=fs)
        y += 24
    # scale bar (parallel projection: valid in the image plane)
    bar_mm = 500.0
    L = bar_mm / mm_per_px
    x0, y0 = 30, H + pad - 30
    dr.rectangle((x0, y0, x0 + L, y0 + 6), fill="black")
    dr.text((x0, y0 - 22), "500 mm", fill="black", font=fs)
    canvas.save(path, optimize=True)


if __name__ == "__main__":
    scene = build_scene(cut=True)
    arr, mpp = render(scene)
    annotate(arr, mpp, HERE / "context.png")
    print("context.png written")
    if "--no-gif" not in sys.argv:
        from PIL import Image
        frames = []
        for i in range(24):
            a, m = render(scene, size=(640, 430), azim=-58.0 + 15.0 * i, elev=22.0)
            frames.append(Image.fromarray(a).quantize(colors=96, method=Image.Quantize.MEDIANCUT))
        frames[0].save(HERE / "context-turntable.gif", save_all=True, append_images=frames[1:], duration=160, loop=0,
                       optimize=True)
        print("context-turntable.gif written")
