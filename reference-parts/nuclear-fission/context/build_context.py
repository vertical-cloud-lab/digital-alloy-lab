"""Context view for the nuclear-fission reference parts (issue 576): a 17x17 PWR fuel assembly with two printed
parts in place, the Westinghouse AM debris-filtering bottom nozzle (AMBN) at the lower end and the AM
thimble-plugging device (TPD) seated in the top nozzle, with the fuel rods, guide thimbles, grids and top nozzle
ghosted.

Writes `fuel_assembly_context.png`: a schematic full-length elevation (where the two windows are), the lower end
and the upper end, each 3D panel orthographic with a scale bar. With `--gif` it writes
`fuel_assembly_turntable.gif` instead: the two 3D windows turning together, one full turn.

Needs the two parts' STL files, which are git-ignored: run their build.py first (or `python3 _lib/runbuild.py
nuclear-fission/<slug>` from reference-parts/). Run with the CadQuery environment on a virtual display:

    DISPLAY=:97 python build_context.py          # the still
    DISPLAY=:97 python build_context.py --gif    # the turntable animation

Every length below is either from a public source or marked est. (see README.md next to this file):
- BEAVRS benchmark specification (MIT CRPG, MIT license; https://github.com/mit-crpg/BEAVRS): pin pitch, guide tube
  and fuel clad radii, axial positions of the rods, the eight grids and the upper nozzle.
- AP1000 DCD Tier 2 Table 4.1-1 (NRC ADAMS ML071580895): 17x17 assembly 8.426 in square, rod pitch 0.496 in.
- The two printed parts come from their own folders (their part.yaml lists their sources and grades).
"""
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FIELD = HERE.parent
sys.path.insert(0, str(FIELD))
import nf_common  # noqa: E402

nf_common.setup()
import cadquery as cq  # noqa: E402
import trimesh  # noqa: E402

os.environ.setdefault("DISPLAY", ":97")

# ---------------------------------------------------------------------------------------------------------------
# dimensions (mm)
# ---------------------------------------------------------------------------------------------------------------
PITCH = 12.5984            # BEAVRS pin pitch 1.25984 cm
ASSY_W = 214.0             # AP1000 DCD Table 4.1-1: 8.426 in = 214.0 mm square
CLAD_OR = 4.5720           # BEAVRS fuel clad outer radius 0.45720 cm
GT_OR = 6.0198             # BEAVRS guide tube outer radius 0.60198 cm (above the dashpot)
GT_IR = 5.6134             # BEAVRS guide tube inner radius 0.56134 cm
GRID_STRAP_T = 0.5         # est.: grid strap thickness, typical of Zircaloy/Inconel grid strip
NOZZLE_GAP = 5.0           # est.: gap between the bottom nozzle top and the rod bottom end plugs
# BEAVRS axial planes (cm), measured from the bottom of the fuel rods (35.000 cm)
ROD_BOTTOM_CM = 35.000
ROD_TOP_CM = 419.704
GRIDS_CM = [(37.1621, 40.5200), (98.0250, 103.740), (150.222, 155.937), (202.419, 208.134), (254.616, 260.331),
            (306.813, 312.528), (359.010, 364.725), (411.806, 415.164)]
TOP_NOZZLE_CM = (423.049, 431.876)
TN_ADAPTER_T = 12.7        # est.: top-nozzle adapter plate thickness (0.5 in, typical)
TN_WALL_T = 6.0            # est.: top-nozzle enclosure wall thickness
TN_TOP_W = 18.0            # est.: width of the top plate's square ring

AMBN = FIELD / "westinghouse-am-bottom-nozzle-ambn-farley" / "westinghouse-am-bottom-nozzle-ambn-farley.stl"
TPD = FIELD / "westinghouse-am-thimble-plugging-device-byron-1" / "westinghouse-am-thimble-plugging-device-byron-1.stl"


def zrod(cm):
    """BEAVRS axial plane (cm) -> mm above the AMBN base (AMBN top + gap = rod bottom)."""
    return AMBN_TOP + NOZZLE_GAP + (cm - ROD_BOTTOM_CM) * 10.0


def positions():
    gts = set(nf_common.GT_17x17) | {nf_common.INSTRUMENT_17x17}
    rods, tubes = [], []
    for r in range(1, 18):
        for c in range(1, 18):
            xy = nf_common.lattice_xy((r, c), PITCH)
            (tubes if (r, c) in gts else rods).append(xy)
    return rods, tubes


def cylinders(xys, r_out, z0, z1, r_in=None, sections=20):
    """One trimesh of many vertical cylinders (or tubes) between z0 and z1."""
    parts = []
    for x, y in xys:
        if r_in:
            m = trimesh.creation.annulus(r_min=r_in, r_max=r_out, height=z1 - z0, sections=sections)
        else:
            m = trimesh.creation.cylinder(radius=r_out, height=z1 - z0, sections=sections)
        m.apply_translation((x, y, (z0 + z1) / 2))
        parts.append(m)
    return trimesh.util.concatenate(parts)


def grid(z0, z1):
    """Egg-crate grid: 18 straps each way across the assembly (mixing vanes and springs not drawn)."""
    parts = []
    h = z1 - z0
    for i in range(18):
        off = (i - 8.5) * PITCH
        off = max(-ASSY_W / 2 + GRID_STRAP_T / 2, min(ASSY_W / 2 - GRID_STRAP_T / 2, off))
        a = trimesh.creation.box(extents=(ASSY_W, GRID_STRAP_T, h))
        a.apply_translation((0, off, (z0 + z1) / 2))
        b = trimesh.creation.box(extents=(GRID_STRAP_T, ASSY_W, h))
        b.apply_translation((off, 0, (z0 + z1) / 2))
        parts += [a, b]
    return trimesh.util.concatenate(parts)


def top_nozzle(z0, z1):
    """Adapter plate (holes at the 25 thimble/instrument positions and a simple flow-hole field), enclosure walls
    and a square top ring; the holddown leaf springs are not drawn."""
    _, tubes = positions()
    w, t = ASSY_W, TN_ADAPTER_T
    plate = cq.Workplane("XY").rect(w, w).extrude(t)
    plate = plate.cut(cq.Workplane("XY").pushPoints(tubes).circle(GT_OR + 0.3).extrude(t))
    flow = [nf_common.lattice_xy((r, c), PITCH) for r in range(2, 17, 2) for c in range(2, 17, 2)]
    plate = plate.cut(cq.Workplane("XY").pushPoints(flow).circle(4.5).extrude(t))
    walls = (cq.Workplane("XY").rect(w, w).rect(w - 2 * TN_WALL_T, w - 2 * TN_WALL_T).extrude(z1 - z0))
    ring = (cq.Workplane("XY").workplane(offset=z1 - z0 - 12).rect(w, w).rect(w - 2 * TN_TOP_W, w - 2 * TN_TOP_W)
            .extrude(12))
    body = plate.union(walls).union(ring).translate((0, 0, z0))
    return to_trimesh(body)


def to_trimesh(wp, tol=0.2):
    v, f = wp.val().tessellate(tol, 0.3)
    return trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(f), process=False)


# ---------------------------------------------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------------------------------------------
def render(layers, view, size=(1400, 1500), zoom=0.95):
    """layers: list of (trimesh, rgb, opacity). Orthographic VTK render with depth peeling."""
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
    ren.SetMaximumNumberOfPeels(40)
    ren.SetOcclusionRatio(0.0)
    allv = []
    for mesh, col, op in layers:
        V = np.asarray(mesh.vertices, float)
        F = np.asarray(mesh.faces, np.int64)
        allv.append(V)
        pts = vtkPoints()
        pts.SetData(numpy_to_vtk(V, deep=True))
        cells = vtkCellArray()
        conn = np.hstack([np.full((len(F), 1), 3, np.int64), F]).ravel()
        cells.SetCells(len(F), numpy_to_vtkIdTypeArray(conn, deep=True))
        poly = vtkPolyData()
        poly.SetPoints(pts)
        poly.SetPolys(cells)
        nrm = vtkPolyDataNormals()
        nrm.SetInputData(poly)
        nrm.SetFeatureAngle(35)
        nrm.SplittingOn()
        nrm.Update()
        mapper = vtkPolyDataMapper()
        mapper.SetInputConnection(nrm.GetOutputPort())
        mapper.ScalarVisibilityOff()
        act = vtkActor()
        act.SetMapper(mapper)
        pr = act.GetProperty()
        pr.SetColor(*col)
        pr.SetOpacity(op)
        pr.SetDiffuse(0.85)
        pr.SetAmbient(0.15 if op < 1 else 0.10)
        pr.SetSpecular(0.25 if op >= 1 else 0.0)
        pr.SetSpecularPower(30)
        ren.AddActor(act)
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
    lo, hi = V.min(0), V.max(0)
    c = (lo + hi) / 2
    vd = np.array(view, float)
    vd /= np.linalg.norm(vd)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*c)
    cam.SetPosition(*(c + vd * np.linalg.norm(hi - lo) * 3))
    cam.SetViewUp(0, 0, 1)
    cam.SetParallelProjection(1)
    ren.ResetCamera()
    cam.SetParallelScale(cam.GetParallelScale() * zoom)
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
    return arr, mm_per_px


def nice(x):
    cands = [m * 10 ** e for e in range(-1, 5) for m in (1, 2, 5)]
    return max([c for c in cands if c <= x] or [cands[0]])


BLUE, ORANGE = (0.25, 0.47, 0.85), (0.93, 0.52, 0.16)
ROD, TUBE, GRID, NOZ = (0.55, 0.57, 0.60), (0.30, 0.55, 0.35), (0.45, 0.45, 0.52), (0.50, 0.50, 0.56)
VIEW = (1.0, -1.25, 0.55)


def scene():
    """The two 3D windows as lists of (trimesh, rgb, opacity), plus the axial numbers the elevation needs."""
    global AMBN_TOP
    for p in (AMBN, TPD):
        if not p.exists():
            sys.exit(f"missing {p.name}: run that part's build.py first")
    ambn = trimesh.load(AMBN, force="mesh")
    AMBN_TOP = float(ambn.bounds[1][2])
    tpd = trimesh.load(TPD, force="mesh")
    rods, tubes = positions()
    tn0, tn1 = zrod(TOP_NOZZLE_CM[0]), zrod(TOP_NOZZLE_CM[1])
    # the TPD's base plate (its z = 0) rests on the top-nozzle adapter plate
    tpd.apply_translation((0, 0, tn0 + TN_ADAPTER_T))
    rod0 = AMBN_TOP + NOZZLE_GAP

    # lower end: AMBN, rod bottoms, guide thimbles and grid 1, cut at z_lo_top
    z_lo_top = zrod(GRIDS_CM[0][1]) + 90
    lower = [
        (ambn, BLUE, 1.0),
        (cylinders(rods, CLAD_OR, rod0, z_lo_top), ROD, 0.10),
        (cylinders(tubes, GT_OR, AMBN_TOP, z_lo_top, r_in=GT_IR), TUBE, 0.28),
        (grid(zrod(GRIDS_CM[0][0]), zrod(GRIDS_CM[0][1])), GRID, 0.08),
    ]
    # upper end: grid 8, rod tops, guide thimbles up to the adapter plate, top nozzle, TPD
    z_up_bot = zrod(GRIDS_CM[7][0]) - 70
    upper = [
        (tpd, ORANGE, 1.0),
        (cylinders(rods, CLAD_OR, z_up_bot, zrod(ROD_TOP_CM)), ROD, 0.10),
        (cylinders(tubes, GT_OR, z_up_bot, tn0, r_in=GT_IR), TUBE, 0.28),
        (grid(zrod(GRIDS_CM[7][0]), zrod(GRIDS_CM[7][1])), GRID, 0.08),
        (top_nozzle(tn0, tn1), NOZ, 0.16),
    ]
    return dict(lower=lower, upper=upper, tpd=tpd, tn0=tn0, tn1=tn1, rod0=rod0, z_lo_top=z_lo_top,
                z_up_bot=z_up_bot)


def main():
    sc = scene()
    lower, upper, tpd = sc["lower"], sc["upper"], sc["tpd"]
    tn0, tn1, rod0, z_lo_top, z_up_bot = sc["tn0"], sc["tn1"], sc["rod0"], sc["z_lo_top"], sc["z_up_bot"]
    img_lo, mpp_lo = render(lower, VIEW)
    img_up, mpp_up = render(upper, VIEW)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch, Rectangle

    fig = plt.figure(figsize=(15.5, 8.6), dpi=130)
    gs = fig.add_gridspec(1, 3, width_ratios=[0.42, 1, 1], wspace=0.04)
    # schematic elevation, true to scale vertically and horizontally
    ax0 = fig.add_subplot(gs[0])
    total = tn1
    ax0.add_patch(Rectangle((-ASSY_W / 2, 0), ASSY_W, AMBN_TOP, color=BLUE))
    ax0.add_patch(Rectangle((-ASSY_W / 2 + 6, rod0), ASSY_W - 12, zrod(ROD_TOP_CM) - rod0, color=ROD, alpha=0.35))
    for g0, g1 in GRIDS_CM:
        ax0.add_patch(Rectangle((-ASSY_W / 2, zrod(g0)), ASSY_W, zrod(g1) - zrod(g0), color=GRID, alpha=0.8))
    ax0.add_patch(Rectangle((-ASSY_W / 2, tn0), ASSY_W, tn1 - tn0, color=NOZ, alpha=0.6))
    ax0.add_patch(Rectangle((-0.42 * ASSY_W, tn0 + TN_ADAPTER_T - 180), 0.84 * ASSY_W, 180 + 78, color=ORANGE,
                            alpha=0.9))
    for (a, b), lab in (((0, z_lo_top), "lower end"), ((z_up_bot, tpd.bounds[1][2]), "upper end")):
        ax0.add_patch(Rectangle((-ASSY_W * 0.75, a), ASSY_W * 1.5, b - a, fill=False, ls="--", lw=1.0,
                                color="#333333"))
        ax0.text(ASSY_W * 0.8, (a + b) / 2, lab, fontsize=8, va="center", color="#333333")
    ax0.set_xlim(-ASSY_W * 1.6, ASSY_W * 2.6)
    ax0.set_ylim(-60, total + 80)
    ax0.set_aspect("equal")
    ax0.axis("off")
    ax0.plot([-ASSY_W * 1.3] * 2, [0, 1000], color="#222222", lw=3)
    ax0.text(-ASSY_W * 1.4, 500, "1 m", rotation=90, ha="right", va="center", fontsize=9)
    ax0.set_title("17x17 assembly, about 4 m\n(grids, nozzles, rods to scale)", fontsize=9, color="#333333")

    for k, (img, mpp, title) in enumerate(((img_lo, mpp_lo, "Lower end: printed bottom nozzle (AMBN)"),
                                           (img_up, mpp_up, "Upper end: printed thimble-plugging device"))):
        ax = fig.add_subplot(gs[k + 1])
        ax.imshow(img)
        ax.set_axis_off()
        ax.set_title(title, fontsize=10, color="#333333")
        L = nice(img.shape[1] * mpp * 0.25)
        px = L / mpp
        y0 = img.shape[0] - 40
        ax.plot([40, 40 + px], [y0, y0], color="#222222", lw=3)
        ax.text(40 + px / 2, y0 - 14, f"{L:g} mm", ha="center", va="bottom", fontsize=9, color="#222222")
    handles = [Patch(color=BLUE, label="AM debris-filtering bottom nozzle (Westinghouse, Farley; grade C)"),
               Patch(color=ORANGE, label="AM thimble-plugging device (Westinghouse, Byron 1; grade C)"),
               Patch(color=ROD, alpha=0.5, label="fuel rods (ghosted)"),
               Patch(color=TUBE, alpha=0.6, label="guide thimbles and instrument tube (ghosted)"),
               Patch(color=GRID, alpha=0.6, label="spacer grids (ghosted)"),
               Patch(color=NOZ, alpha=0.5, label="top nozzle (ghosted; springs not drawn)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8.5, frameon=False)
    fig.suptitle("Where the printed parts sit: a Westinghouse 17x17 PWR fuel assembly (BEAVRS and AP1000 DCD "
                 "dimensions; reconstructions from this folder)", fontsize=11)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.10)
    out = HERE / "fuel_assembly_context.png"
    fig.savefig(out, facecolor="white")
    print("wrote", out)


def animate(n=24, panel=(500, 540), ms=140):
    """Turntable GIF: both windows turning together about the assembly axis, one frame every 360/n degrees.
    Same scene, colors and ghosting as the still; the camera's parallel scale is fixed by the scene's bounding
    box, so the scale bar holds for every frame."""
    from PIL import Image, ImageDraw, ImageFont
    import matplotlib
    sc = scene()
    font_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    f_title = ImageFont.truetype(str(font_dir / "DejaVuSans.ttf"), 17)
    f_small = ImageFont.truetype(str(font_dir / "DejaVuSans.ttf"), 13)
    W, H = panel
    head, foot = 56, 46
    frames = []
    v0 = np.array(VIEW, float)
    for k in range(n):
        a = 2 * math.pi * k / n
        view = (v0[0] * math.cos(a) - v0[1] * math.sin(a), v0[0] * math.sin(a) + v0[1] * math.cos(a), v0[2])
        canvas = Image.new("RGB", (2 * W, H + head + foot), "white")
        d = ImageDraw.Draw(canvas)
        for j, (key, title) in enumerate((("lower", "Lower end: printed bottom nozzle (AMBN)"),
                                          ("upper", "Upper end: printed thimble-plugging device"))):
            img, mpp = render(sc[key], view, size=panel)
            canvas.paste(Image.fromarray(np.ascontiguousarray(img)), (j * W, head))
            d.text((j * W + W / 2, head - 6), title, fill=(51, 51, 51), font=f_small, anchor="md")
            L = nice(W * mpp * 0.25)
            px = L / mpp
            y0 = head + H - 22
            d.line([(j * W + 24, y0), (j * W + 24 + px, y0)], fill=(34, 34, 34), width=3)
            d.text((j * W + 24 + px / 2, y0 - 5), f"{L:g} mm", fill=(34, 34, 34), font=f_small, anchor="md")
        d.text((W, 8), "Printed parts in a Westinghouse 17x17 PWR fuel assembly (everything else ghosted)",
               fill=(17, 17, 17), font=f_title, anchor="ma")
        x = 24
        for col, op, lab in ((BLUE, 1.0, "AM bottom nozzle (grade C)"), (ORANGE, 1.0, "AM thimble-plugging device (grade C)"),
                             (ROD, 0.45, "fuel rods"), (TUBE, 1.0, "guide thimbles"), (GRID, 0.55, "grids, top nozzle")):
            rgb = tuple(int(255 * (op * c + (1 - op))) for c in col)
            yb = H + head + 16
            d.rectangle([x, yb, x + 14, yb + 14], fill=rgb)
            d.text((x + 20, yb + 7), lab, fill=(51, 51, 51), font=f_small, anchor="lm")
            x += 28 + d.textlength(lab, font=f_small)
        frames.append(canvas.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
        print(f"frame {k + 1}/{n}", flush=True)
    out = HERE / "fuel_assembly_turntable.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=ms, loop=0, optimize=True)
    print("wrote", out, f"{out.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    if "--gif" in sys.argv:
        animate()
    else:
        main()
