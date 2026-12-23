"""Second context view for the maritime field (issue 574): printed parts on a propeller shaft line.

The brief's other context-view idea was a propeller hub. Printed parts (solid, at full scale, from their own
reconstructions' STL files) sit on a ghosted shaft line: the five WAAM blades of the minehunter Andromede's propeller
(their hub, which was not printed, is ghosted from the same reconstruction), the lower bearing shell of the frigate
Canarias (F-86), whose Babbitt lining was redeposited by wire-laser DED, and a French Navy frigate's printed oil scraper
for shaft-line bearings. The scraper bears on the bearing's splash plate and housing (its source says so), but where it
sits inside the housing is not published, so it is drawn just outside the housing, aft of it, rather than placed in it.

The shaft, coupling, plummer block, splash disc, foundation, bulkhead, stern tube and rudder are generic shapes drawn
for this picture only, not taken from any source, and the layout is illustrative: the three parts come from three
different ships (a Tripartite-class minehunter and two frigates) and are not installed together anywhere. The shaft is
drawn at the F-86 bearing's 280 mm bore.

Build the parts first (their STL files are not in git), then run
    cd reference-parts/maritime/context && python shaft_line.py
Writes context/shaft-line-context.png (the full scene, with a close-up of the plummer block beside it).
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
from ghost_render import render_scene  # noqa: E402

TMP = Path("/tmp/maritime-context")
TMP.mkdir(exist_ok=True)


def load(slug, rot=None, t=(0, 0, 0)):
    """A part's STL, rotated (list of (axis, deg)) and translated, as a trimesh."""
    src = ROOT / slug / f"{slug}.stl"
    if not src.exists():
        raise SystemExit(f"missing {src}: build the part first (python3 _lib/runbuild.py {slug})")
    m = trimesh.load(src, force="mesh")
    for axis, deg in rot or []:
        ax = {"x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}[axis]
        m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), ax))
    m.apply_translation(t)
    return m


def save(mesh, name):
    out = TMP / f"{name}.stl"
    mesh.export(out)
    return out


def ghost_stl(shapes, name):
    comp = cq.Compound.makeCompound([s.val() if isinstance(s, cq.Workplane) else s for s in shapes])
    out = TMP / f"{name}.stl"
    cq.exporters.export(cq.Workplane("XY").add(comp), str(out), tolerance=0.8, angularTolerance=0.3)
    return out


def tube_x(x0, x1, r, r_in=0.0, y=0.0, z=0.0):
    t = cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(r).extrude(x1 - x0)
    if r_in > 0:
        t = t.cut(cq.Workplane("YZ").workplane(offset=x0 - 1).center(y, z).circle(r_in).extrude(x1 - x0 + 2))
    return t


def tube_z(z0, z1, x, y, r):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


# Shaft axis along +X (aft), at y = 0, z = 0. The F-86 shell's reconstruction already has its axis on X at z = 0 (the
# lower half below it); the Andromede propeller's has its hub axis on X, centered at the origin.
R_SHAFT = 280.32 / 2  # the F-86 shell's bore
XB = 0.0  # plummer block (bearing shell centered here)
XP = 3400.0  # propeller hub center
X_DISC = 345.0  # splash disc, aft of the shell inside the housing
R_DISC = 298.4  # the radius the scraper's drawing gives for the splash disc it follows

# ---- printed parts (solid) ----------------------------------------------------------------------------------
shell = load("spanish-navy-f86-canarias-babbitt-journal-bearing-ded", t=(XB, 0, 0))
prop = load("naval-group-andromede-m643-waam-propeller", t=(XP, 0, 0))
bodies = prop.split(only_watertight=False)
# the hub is the body centered on the shaft axis; the other five are the printed blades
hub_i = int(np.argmin([np.linalg.norm(b.centroid[1:]) for b in bodies]))
hub = bodies[hub_i]
blades = trimesh.util.concatenate([b for i, b in enumerate(bodies) if i != hub_i])
assert len(bodies) == 6, len(bodies)
# scraper: its drawing's side view is the part's XZ plane (flange on top, the R 298.4 pad below); turned so the pad's
# curvature lies across the shaft like the splash disc's, and drawn in front of the housing at the disc's station
scraper = load("french-navy-frigate-shaft-bearing-oil-scraper", rot=[("z", 90)], t=(760.0, -260.0, 330.0))

# ---- ghosted system -----------------------------------------------------------------------------------------
g_line, g_mach, g_hull = [], [], []
# shaft from the forward coupling into the hub, and a stub toward the gearbox
g_line += [tube_x(-1250.0, XP + 150.0, R_SHAFT), tube_x(-1700.0, -1340.0, R_SHAFT)]
g_line += [tube_x(-1340.0, -1250.0, 320.0)]  # coupling flanges
# stern tube (hollow) from the aft peak bulkhead to the stern boss, with its aft seal housing
g_line += [tube_x(1500.0, 2860.0, 235.0, r_in=R_SHAFT + 10.0), tube_x(2860.0, 2985.0, 300.0, r_in=R_SHAFT + 5.0)]
# plummer block: housing around the shell and the splash disc, its foundation, and the disc on the shaft
housing = box(-350.0, 470.0, -430.0, 430.0, -400.0, 370.0).cut(tube_x(-360.0, 480.0, R_SHAFT + 6.0))
g_mach += [housing, box(-460.0, 580.0, -540.0, 540.0, -560.0, -400.0), tube_x(X_DISC - 15.0, X_DISC + 15.0, R_DISC)]
# aft peak bulkhead (the shaft passes into the stern tube here) and a rudder aft of the propeller
g_hull += [box(1488.0, 1500.0, -950.0, 950.0, -950.0, 1100.0).cut(tube_x(1480.0, 1510.0, 236.0))]
rudder = cq.Workplane("XY").workplane(offset=-1350.0).center(XP + 1350.0, 0).ellipse(650.0, 115.0).extrude(2800.0)
g_hull += [rudder, tube_z(1450.0, 1900.0, XP + 1250.0, 0, 125.0)]

items = [
    {"stl": str(ghost_stl(g_hull, "shaft-ghost-hull")), "color": (0.55, 0.58, 0.62), "opacity": 0.10,
     "label": "aft peak bulkhead and rudder (ghosted, generic)"},
    {"stl": str(ghost_stl(g_mach, "shaft-ghost-mach")), "color": (0.35, 0.45, 0.70), "opacity": 0.14,
     "label": "plummer block, splash disc and foundation (ghosted, generic)"},
    {"stl": str(ghost_stl(g_line, "shaft-ghost-line")), "color": (0.45, 0.62, 0.55), "opacity": 0.16,
     "label": "shaft, coupling, stern tube and seal housing (ghosted, generic)"},
    {"stl": str(save(hub, "shaft-ghost-hub")), "color": (0.55, 0.45, 0.35), "opacity": 0.22,
     "label": "propeller hub (from the reconstruction; not printed, ghosted)"},
    {"stl": str(save(blades, "shaft-blades")), "color": (0.80, 0.55, 0.22), "opacity": 1.0,
     "label": "five propeller blades, minehunter Andromède M643 (Naval Group / Centrale Nantes, WAAM, in service "
              "since 2021), grade C"},
    {"stl": str(save(shell, "shaft-shell")), "color": (0.30, 0.42, 0.62), "opacity": 1.0,
     "label": "shaft-line bearing shell (lower half), frigate Canarias F-86 (Babbitt lining redeposited by wire-laser "
              "DED, in operation since 2025), grade B"},
    {"stl": str(save(scraper, "shaft-scraper")), "color": (0.90, 0.35, 0.12), "opacity": 1.0,
     "label": "oil scraper for shaft-line bearings, French Navy frigate (AddUp, aluminum LPBF, tested aboard), grade C; "
              "drawn beside the housing (its place inside is not published)"},
]
TITLE = ("Printed maritime parts on a propeller shaft line (illustrative layout: the parts come from three different "
         "ships)\nprinted parts solid at full scale; hub, shaft, bearing housing, stern tube, bulkhead and rudder ghosted")
OUT = HERE / "shaft-line-context.png"
render_scene(items, str(OUT), TITLE, view=(0.85, -1.3, 0.55), size=(1600, 1050), zoom=1.45,
             legend_title="Printed parts (solid) and ghosted system")

# close-up of the plummer block, set beside the full scene (its own scale bar)
detail_items = [
    {"stl": str(ghost_stl([housing, tube_x(X_DISC - 15.0, X_DISC + 15.0, R_DISC)], "shaft-detail-mach")),
     "color": (0.35, 0.45, 0.70), "opacity": 0.14},
    {"stl": str(ghost_stl([tube_x(-520.0, 900.0, R_SHAFT)], "shaft-detail-shaft")), "color": (0.45, 0.62, 0.55),
     "opacity": 0.16},
    dict(items[5]), dict(items[6]),
]
for it in detail_items:
    it.pop("label", None)
DET = TMP / "shaft-line-detail.png"
render_scene(detail_items, str(DET), "Close-up: the plummer block with the bearing shell in it,\nand the oil scraper drawn beside it",
             view=(0.85, -1.3, 0.55), size=(700, 560), zoom=1.2, title_size=9)
from PIL import Image, ImageDraw  # noqa: E402

main, det = Image.open(OUT).convert("RGB"), Image.open(DET).convert("RGB")
canvas = Image.new("RGB", (main.width + det.width + 24, max(main.height, det.height)), "white")
canvas.paste(main, (0, 0))
x0, y0 = main.width + 12, (main.height - det.height) // 2 + 60
canvas.paste(det, (x0, y0))
ImageDraw.Draw(canvas).rectangle([x0 - 2, y0 - 2, x0 + det.width + 1, y0 + det.height + 1], outline=(110, 110, 110), width=2)
canvas.save(OUT)
print("wrote", OUT, canvas.size)
