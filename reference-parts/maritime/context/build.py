"""Context view for the maritime field (issue 574): printed parts in a generic shipboard pump room.

Printed parts (solid, at full scale, from their own reconstructions' STL files) sit in a ghosted system: an inline
pump with its motor, the four globe valves' bonnets and handwheels on the CVN 80 manifold, piping, a small-bore
chilled-water line, a flushing-water line, the deck plating and pipe supports. The ghosted parts are generic shapes
drawn for this picture only, not taken from any source, and the layout is illustrative: these parts come from
different ships (a carrier, a destroyer, two submarines and an FPSO) and are not installed together anywhere.

Build the parts first (their STL files are not in git), then run
    cd reference-parts/maritime && python3 _lib/runbuild.py context
Writes context/pump-room-context.png.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "_lib"))
from ghost_render import render_scene  # noqa: E402
from marine_shapes import ASME_B16_5_CL150, flange, handwheel  # noqa: E402

TMP = Path("/tmp/maritime-context")
TMP.mkdir(exist_ok=True)

Z0 = 1000.0  # height of the manifold header's axis above the deck plating (mm)


def part_stl(slug, rot=None, t=(0, 0, 0), name=None):
    """Load a part's STL, rotate (list of (axis, deg)) and translate it, write it to /tmp, return the path."""
    src = ROOT / slug / f"{slug}.stl"
    if not src.exists():
        raise SystemExit(f"missing {src}: build the part first (python3 _lib/runbuild.py {slug})")
    m = trimesh.load(src, force="mesh")
    for axis, deg in rot or []:
        ax = {"x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}[axis]
        m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), ax))
    m.apply_translation(t)
    out = TMP / f"{name or slug}.stl"
    m.export(out)
    return out, m


def ghost_stl(shapes, name):
    comp = cq.Compound.makeCompound([s.val() if isinstance(s, cq.Workplane) else s for s in shapes])
    out = TMP / f"{name}.stl"
    cq.exporters.export(cq.Workplane("XY").add(comp), str(out), tolerance=0.8, angularTolerance=0.3)
    return out


def tube_x(x0, x1, y, z, r):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(r).extrude(x1 - x0)


def tube_y(y0, y1, x, z, r):
    return cq.Workplane("XZ").workplane(offset=-y0).center(x, z).circle(r).extrude(-(y1 - y0))


def tube_z(z0, z1, x, y, r):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


# ---- printed parts (solid) ----------------------------------------------------------------------------------
# CVN 80 manifold: header along +X from the closed end (x 0) to the inlet flange (x 1524), valves on top at
# x = 330, 630, 930, 1230 (boss tops at z 161.5), outlet flanges below at z -240 (its build.py).
XS = [330.0, 630.0, 930.0, 1230.0]
manifold, _ = part_stl("hii-nns-dm3d-cvn80-valve-manifold", t=(0, 0, Z0))
# Woodside Okha inducer, axis vertical, in the inline pump's casing beyond the manifold's inlet.
PX = 1980.0
inducer, _ = part_stl("woodside-okha-fpso-seawater-lift-pump-inducer", t=(PX, 0, Z0 - 70))
# Marotta MV286A body on a small-bore chilled-water line in front of the manifold (flow axis along X).
YL, ZL, XM = -700.0, 300.0, 1250.0
marotta, _ = part_stl("marotta-ddg102-mv286a-chilled-water-valve", t=(XM, YL, ZL))
# Seawolf flushing-water PRV body on a second small-bore line (inlet x -72 at z 112, outlet x 56 at z 73).
YP, ZP = -520.0, Z0 - 380.0
prv, _ = part_stl("sib-seawolf-pl30-flushing-water-prv-body", t=(1150.0, YP, ZP))
# SSN 802 deck drain set in the deck plating in front of the manifold (its top at z 78 in its own frame).
DX, DY = 250.0, -620.0
drain, dm = part_stl("hii-nns-gdeb-ssn802-cuni-deck-drain", t=(DX, DY, 12.0 - 78.0))
low = dm.vertices[dm.vertices[:, 2] < dm.bounds[0][2] + 4]
dout = low.mean(axis=0)  # center of the drain's outlet end

# ---- ghosted system -----------------------------------------------------------------------------------------
g_pipe, g_equip, g_struct = [], [], []
Ro = 273.0 / 2
# pump: inline vertical pump casing, lantern and motor; discharge spool to the manifold inlet; suction spool beyond
g_equip += [tube_z(Z0 - 150, Z0 + 140, PX, 0, 255), tube_z(Z0 + 140, Z0 + 260, PX, 0, 130),
            tube_z(Z0 + 260, Z0 + 820, PX, 0, 195), tube_z(Z0 + 820, Z0 + 880, PX, 0, 120)]
g_pipe += [tube_x(1524, PX - 240, 0, Z0, Ro - 2), tube_x(PX + 240, PX + 700, 0, Z0, Ro - 2),
           cq.Workplane("YZ").workplane(offset=PX + 240).center(0, Z0).circle(180).extrude(36),
           cq.Workplane("YZ").workplane(offset=PX - 276).center(0, Z0).circle(180).extrude(36)]
# globe valves on the manifold: bonnet, yoke, stem and handwheel
hw = handwheel(D=320.0, rim_d=24.0, n_spokes=4, hub_d=60.0, hub_h=40.0, bore_sq=0.0, bore_d=20.0, dish=20.0, spoke_w=22.0)
for x in XS:
    zt = Z0 + 161.5
    g_equip += [tube_z(zt, zt + 110, x, 0, 115), box(x - 70, x - 45, -18, 18, zt + 110, zt + 420),
                box(x + 45, x + 70, -18, 18, zt + 110, zt + 420), box(x - 70, x + 70, -18, 18, zt + 420, zt + 450),
                tube_z(zt + 110, zt + 560, x, 0, 14), hw.translate((x, 0, zt + 560))]
# outlet piping: NPS 4 down from each outlet flange, elbow, then aft toward +Y
o4 = ASME_B16_5_CL150[4.0]
for x in XS:
    zf = Z0 - 240
    g_pipe += [flange(o4[0], 102.0, o4[1], o4[2], o4[3], o4[4]).translate((x, 0, zf - 2 * o4[1])),
               tube_z(Z0 - 520, zf - o4[1], x, 0, 57.0), tube_y(-57, 700, x, Z0 - 520, 57.0)]
# small-bore chilled-water line through the Marotta body, low in front of the manifold, rising at the far end
g_pipe += [tube_x(500, XM - 62, YL, ZL, 17), tube_x(XM + 62, 2400 + 17, YL, ZL, 17), tube_z(ZL - 17, Z0 + 1100, 2400, YL, 17),
           tube_z(12, ZL + 17, 500, YL, 17)]
# flushing-water line through the PRV body (inlet higher than outlet)
g_pipe += [tube_x(700, 1150 - 72, YP, ZP + 112, 15), tube_x(1150 + 56, 1500, YP, ZP + 73, 15),
           tube_y(YP, 0, 700, ZP + 112, 15)]
# deck drain tail pipe down from the drain outlet, below the deck plating
g_pipe += [tube_z(-450, dout[2] + 2, dout[0], dout[1], 24.0)]
# deck plating (with the drain's opening) and pipe supports
g_struct += [box(-250, 2700, -800, 800, 0, 12).cut(tube_z(-5, 20, DX, DY, 58))]
for x in (480.0, 1080.0):
    g_struct += [box(x - 60, x + 60, -90, 90, 12, Z0 - Ro - 4), box(x - 160, x + 160, -110, 110, Z0 - Ro - 40, Z0 - Ro - 4)]
g_struct += [box(PX - 300, PX + 300, -300, 300, 12, Z0 - 150)]

items = [
    {"stl": str(ghost_stl(g_struct, "ghost-struct")), "color": (0.55, 0.58, 0.62), "opacity": 0.10,
     "label": "deck plating and supports (ghosted, generic)"},
    {"stl": str(ghost_stl(g_equip, "ghost-equip")), "color": (0.35, 0.45, 0.70), "opacity": 0.16,
     "label": "pump, motor, valve bonnets and handwheels (ghosted, generic)"},
    {"stl": str(ghost_stl(g_pipe, "ghost-pipe")), "color": (0.45, 0.62, 0.55), "opacity": 0.16,
     "label": "piping (ghosted, generic)"},
    {"stl": str(manifold), "color": (0.30, 0.42, 0.62), "opacity": 1.0,
     "label": "valve manifold body, CVN 80 Enterprise (HII / DM3D, laser-powder DED, installed 2025), grade C"},
    {"stl": str(inducer), "color": (0.20, 0.55, 0.30), "opacity": 1.0,
     "label": "seawater lift pump inducer, Woodside Okha FPSO (super duplex, DED, in service 2022), grade C"},
    {"stl": str(marotta), "color": (0.90, 0.50, 0.10), "opacity": 1.0,
     "label": "MV286A chilled-water valve body, DDG 102 Sampson (Marotta, IN625 LPBF, installed 2025), grade C"},
    {"stl": str(prv), "color": (0.75, 0.35, 0.20), "opacity": 1.0,
     "label": "flushing-water PRV body, Seawolf class (CuNi LPBF, installed 2026), grade C"},
    {"stl": str(drain), "color": (0.80, 0.60, 0.25), "opacity": 1.0,
     "label": "deck drain, SSN 802 Oklahoma (CuNi, HII / GDEB, installed), grade C"},
]
render_scene(items, str(HERE / "pump-room-context.png"),
             "Printed maritime parts in a generic shipboard pump room (illustrative layout: the parts come from different "
             "ships)\nprinted parts solid at full scale; pump, valves, piping, deck and supports ghosted",
             view=(1.0, -1.25, 0.75), size=(1600, 1100), legend_title="Printed parts (solid) and ghosted system")
print("wrote", HERE / "pump-room-context.png")
if "--turntable" in sys.argv:
    # the same scene turned once around the vertical axis (python build.py --turntable)
    from ghost_render import render_turntable  # noqa: E402
    render_turntable(items, str(HERE / "pump-room-turntable.gif"),
                     "Printed maritime parts in a generic shipboard pump room (illustrative layout: the parts come from different "
                     "ships)\nprinted parts solid at full scale; pump, valves, piping, deck and supports ghosted",
                     legend_title="Printed parts (solid) and ghosted system")
    print("wrote", HERE / "pump-room-turntable.gif")
