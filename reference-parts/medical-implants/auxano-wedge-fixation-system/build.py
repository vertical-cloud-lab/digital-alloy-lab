"""Auxano Wedge Fixation System (ARKEO), Evans wedge 20 x 20 x 8 mm (Ti-6Al-4V ELI per ASTM F3001, powder bed
fusion; FDA 510(k) K251791).
Reconstruction for issue 579 (grade B): the 510(k) summary (S1) lists every footprint (16 x 11, 20 x 14, 18 x 18,
20 x 20, 22 x 22 mm) and height (4.5-12 mm) and describes a hollow, fenestrated wedge with an unenclosed proximal face,
packed with graft and used with a plate. GUDID record 02-12008 (S2, ARKEO Evan's Wedge, 20x20x08) gives the modeled
size. The thin-end height, the 1 mm wall and the fenestrations are estimates. No lattice is described, so no lattice
section is built.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(
    SLUG,
    used_for={"S1": "510(k) summary: Ti-6Al-4V ELI per ASTM F3001; footprints 16 x 11 to 22 x 22 mm and heights "
                    "4.5-12 mm; hollow, fenestrated, open proximal face, packed with graft"},
    extra=(refpart.Source(
        "S2", "GUDID record 02-12008: ARKEO Evan's Wedge, 20x20x08", "US FDA (GUDID, via openFDA)", "2026-12",
        "https://api.fda.gov/device/udi.json?search=version_or_model_number:%2202-12008%22", "US-gov public record",
        "the modeled size: 20 x 20 mm footprint, 8 mm height (the brand name in GUDID is ARKEO, Wedge Fixation "
        "System)"),),
)
d = {
    "L": Dim(20.0, "S2 GUDID 02-12008 (stated 20x20x08); S1 lists 20 x 20 mm; taken as the depth along the taper",
             "exact"),
    "W": Dim(20.0, "S2 GUDID 02-12008 (stated); S1", "exact"),
    "t_big": Dim(8.0, "S2 GUDID 02-12008 (stated 8 mm height, taken at the thick end); S1 lists 8 mm", "exact"),
    "t_small": Dim(3.0, "est.: thin (medial) end of an Evans wedge", "+-1"),
    "wall": Dim(1.0, "est.: shell wall of the hollow wedge (research hints)", "+-0.5"),
    "fen": Dim(5.0, "est.: square fenestrations in the bone faces", "+-1.5"),
    "fen_pitch": Dim(8.0, "est.: fenestration spacing (leaves a 3 mm web)", "+-2"),
    "side_fen_l": Dim(5.0, "est.: side-wall fenestration length", "+-2"),
    "side_fen_h": Dim(2.5, "est.: side-wall fenestration height", "+-1"),
    "corner_r": Dim(2.0, "est.", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
L, W, w = D["L"], D["W"], D["wall"]
body = medlib.wedge(L, W, D["t_big"], D["t_small"], corner_r=D["corner_r"])
# hollow: the inner wedge, wall-thick everywhere except the thick (proximal, +x) end, which is left open
cav = (cq.Workplane("XY").box(L + 2 - w, W - 2 * w, D["t_big"] + 2).translate(((w + 2) / 2, 0, 0))
       .edges("|Z").fillet(max(0.3, D["corner_r"] - w))
       .intersect(medlib.wedge_profile_solid(L, W, D["t_small"] - 2 * w, D["t_big"] - 2 * w, axis="x")))
body = body.cut(cav)
# fenestrations: a 2 x 2 grid through both bone faces, and two through each side wall
f, p = D["fen"], D["fen_pitch"]
for cx in (-p / 2 + 1.0, p / 2 + 1.0):
    for cy in (-p / 2, p / 2):
        body = body.cut(cq.Workplane("XY").box(f, f, D["t_big"] + 4).edges("|Z").fillet(1.2).translate((cx, cy, 0)))
for cx in (-1.0, 6.0):
    body = body.cut(cq.Workplane("XZ").rect(D["side_fen_l"], D["side_fen_h"]).extrude(W, both=True)
                    .edges("|Y").fillet(0.8).translate((cx, 0, 0)))
part = Part(
    slug=SLUG, name="Auxano ARKEO Evans wedge 02-12008, 20 x 20 x 8 mm (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (ASTM F3001)", grade="B",
    grade_reason="the footprint and height are a stated catalog size (S1 list, S2 GUDID 02-12008); the thin end, wall "
                 "and fenestrations are estimates",
    sources=S, dims=d,
    plausible=["3 mm thin end", "1 mm wall", "fenestration sizes and layout", "the open end being the thick end"],
    pins_down=["20 x 20 mm footprint, 8 mm height (S1, S2)", "hollow and fenestrated with an unenclosed proximal face, "
               "Ti-6Al-4V ELI per ASTM F3001 (S1)"],
    still_guessed=["thin-end height", "wall thickness", "fenestrations", "whether the 8 mm is the thick-end height"],
    min_wall=1.0, min_hole=2.5, section_axis="y",
    method="medlib.wedge minus an inner wedge offset by the wall and open through the thick end; square fenestrations "
           "cut through both bone faces and rounded slots through the side walls.",
    print_note="{fit} Print the whole wedge lying on one bone face; the 1 mm roof over the cavity needs support, "
               "which can be cleared out through the open end and the fenestrations.",
    section_suggestion="The whole wedge, lying on one bone face.",
    role="Holds an Evans calcaneal lengthening (or a Cotton cuneiform) opening-wedge osteotomy open while it fuses; "
         "its hollow, fenestrated body is packed with bone graft and a plate fixes the osteotomy.",
    view=(1.2, -1.0, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
