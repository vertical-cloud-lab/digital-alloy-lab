"""restor3d TIDAL Fusion Cage System for tibiotalocalcaneal (TTC) fusion (additively manufactured Ti-6Al-4V; FDA
510(k) K242356, 2025-03-24; used with the DynaNail TTC nail).
Reconstruction for issue 579 (grade D): S1 describes porous cages in "varying shapes, heights and diameters" with a
central clearance hole for the nail, packed with graft, but states no numbers. This models one typical cylindrical
cage, 40 mm across and 30 mm tall with a 12 mm nail hole; the graft channels and chamfers are plausible. The body is
porous in the real part; no pore size or porosity is published, so the envelope is drawn solid and no lattice is
solved. Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "porous Ti-6Al-4V cage, additive, with a central clearance hole for the TTC nail; varying shapes, heights "
          "and diameters (no numbers); DynaNail TTC and 4WEB Ankle Truss predicates",
})
d = {
    "od": Dim(40.0, "est.: diameter of a cage filling a talar or tibiotalar void; no sizes in S1", "+-10"),
    "H": Dim(30.0, "est.: cage height", "+-10"),
    "nail_hole": Dim(12.0, "est.: clearance hole for the TTC nail (S1 states the hole, not its size)", "+-2"),
    "chamfer": Dim(1.5, "est.: edge chamfer", "+-1"),
    "n_channels": Dim(6, "est.: axial graft channels around the nail hole", "+-3", unit="count"),
    "channel_d": Dim(5.0, "est.", "+-2"),
    "channel_r": Dim(13.5, "est.: radius of the channel circle", "+-3"),
    "n_windows": Dim(6, "est.: radial windows for graft packing", "+-3", unit="count"),
    "window_w": Dim(5.0, "est.: leaves a 1.75 mm web beside the graft channels", "+-2"),
    "window_h": Dim(12.0, "est.", "+-4"),
}
D = {k: float(v.value) for k, v in d.items()}
R, H = D["od"] / 2.0, D["H"]
body = cq.Workplane("XY").circle(R).extrude(H).translate((0, 0, -H / 2)).edges().chamfer(D["chamfer"])
body = body.cut(cq.Workplane("XY").circle(D["nail_hole"] / 2).extrude(H + 4).translate((0, 0, -H / 2 - 2)))
n = int(D["n_channels"])
for k in range(n):
    ang = 2 * math.pi * (k + 0.5) / n
    body = body.cut(cq.Workplane("XY").circle(D["channel_d"] / 2).extrude(H + 4)
                    .translate((D["channel_r"] * math.cos(ang), D["channel_r"] * math.sin(ang), -H / 2 - 2)))
m = int(D["n_windows"])
for k in range(m):
    ang = 360.0 * k / m
    win = (cq.Workplane("YZ").rect(D["window_w"], D["window_h"]).extrude(R + 2).edges("|X").fillet(D["window_w"] / 2 - 0.05)
           .rotate((0, 0, 0), (0, 0, 1), ang))
    body = body.cut(win)
part = Part(
    slug=SLUG, name="restor3d TIDAL fusion cage for TTC fusion, typical 40 x 30 mm cylinder (AM Ti-6Al-4V, K242356)",
    catalog_id=SLUG, material="Ti-6Al-4V",
    process="powder bed fusion (S1: additive manufacturing; laser or electron beam not named)",
    grade="D",
    grade_reason="S1 states the central nail hole and the porous, graft-filled design but no sizes; the cylinder is "
                 "a typical part of the class",
    sources=S, dims=d,
    plausible=["cylindrical shape, 40 mm across and 30 mm tall", "12 mm nail hole", "six axial graft channels and "
               "six radial windows", "the porous body is drawn solid"],
    pins_down=["porous Ti-6Al-4V cage with a central clearance hole for a TTC nail (S1)"],
    still_guessed=["shape (S1: varying shapes), diameter and height", "nail hole size", "porous structure",
                   "graft openings"],
    min_wall=1.75, min_hole=5.0, section_axis="y",
    method="Chamfered cylinder with a central nail hole, axial graft channels and radial windows to the nail hole "
           "(plain CadQuery).",
    print_note="The cage does not fit FT-1 at full size (40 x 30 mm). Print an 11 mm slab through its middle at full "
               "size on T3 (40 x 40 mm footprint): the nail hole, the graft channels and a window row.",
    section_suggestion="an 11 mm thick mid-height slab (40 x 40 mm footprint) fits T3 at full size",
    role="Fills a large bone void between the tibia, talus and calcaneus in a salvage hindfoot fusion (after a "
         "failed ankle fusion or replacement); the TTC nail passes through its central hole, and the graft packed "
         "into it and its porous body fuse the three bones.",
    view=(1, -1, 0.8),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
