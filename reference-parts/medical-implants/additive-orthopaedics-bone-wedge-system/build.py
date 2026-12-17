"""Additive Orthopaedics Bone Wedge System (additively manufactured Ti-6Al-4V ELI, FDA 510(k) K153207).
Reconstruction for issue 579 (grade D): S1 gives only 18 sizes and configurations; a mid-size wedge with a graft window and
teeth is drawn at estimated dimensions.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: Ti-6Al-4V ELI, additively manufactured, 18 sizes and configurations"})
d = {
    "L": Dim(20.0, "est.: length along the taper", "+-4"),
    "W": Dim(18.0, "est.: width", "+-4"),
    "t_small": Dim(3.0, "est.: thin edge", "+-1"),
    "t_big": Dim(9.0, "est.: thick edge", "+-3"),
    "win_l": Dim(9.0, "est.: graft window length", "+-2"),
    "win_w": Dim(8.0, "est.: graft window width", "+-2"),
    "teeth_pitch": Dim(1.5, "est.", "+-0.4"),
    "teeth_depth": Dim(0.5, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}

shape = medlib.wedge(D["L"], D["W"], D["t_big"], D["t_small"], corner_r=2.0, windows=[(0, 0, D["win_l"], D["win_w"], 2.0)], teeth_pitch=D["teeth_pitch"], teeth_depth=D["teeth_depth"])
part = Part(
    slug=SLUG, name="Additive Orthopaedics bone wedge (mid-size, AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="additive manufacturing (process not named)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["graft window", "teeth", "corner radius", "all sizes"],
    pins_down=["Ti-6Al-4V ELI, additively manufactured, 18 sizes and configurations (S1)"],
    still_guessed=["all dimensions, window and teeth"],
    min_wall=2.5, min_hole=8.0, section_axis="y",
    method="Trapezoidal wedge from medlib.wedge with one central through window and fine teeth on both faces.",
    print_note="Fits FT-1 at full size lying on its side (20 x 18 x 9 mm).",
    section_suggestion="The whole wedge, on its side.",
    role="Placed in an opening-wedge osteotomy in the foot (for example calcaneus or cuneiform) to hold the opening and carry bone graft while the bone heals.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
