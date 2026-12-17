"""Additive Orthopaedics Bone Wedge System (additively manufactured Ti-6Al-4V ELI, FDA 510(k) K153207).
Reconstruction for issue 579 (grade B): S1 gives 18 sizes and configurations; GUDID lists all 18 (nine Evans and nine
Cotton bone segments) with their sizes in the description. This models the mid-size Evans wedge AOEW-20-10, "Evans
Bone Segment - 20x20x10" (S2): a 20 x 20 mm footprint, 10 mm tall at the thick end. The thin end, the graft window and
the teeth are est.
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
import refpart  # noqa: E402

SLUG = HERE.name
GUDID = refpart.Source(
    "S2", "GUDID record AOEW-20-10: Evans Bone Segment - 20x20x10 (Additive Orthopaedic Bone Wedge System, K153207)",
    "US FDA (GUDID, via openFDA)", "2026-12",
    "https://api.fda.gov/device/udi.json?search=version_or_model_number.exact:%22AOEW-20-10%22",
    "US-gov public record", "footprint (20 x 20 mm) and thick-end height (10 mm) of the modeled Evans wedge")
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: Ti-6Al-4V ELI, additively manufactured, 18 sizes and configurations"},
                                extra=(GUDID,))
d = {
    "L": Dim(20.0, "S2 GUDID AOEW-20-10 (stated: 20x20x10); taken as the length along the taper", "exact"),
    "W": Dim(20.0, "S2 GUDID AOEW-20-10 (stated: 20x20x10); the width across", "exact"),
    "t_big": Dim(10.0, "S2 GUDID AOEW-20-10 (stated: 20x20x10); the thick (lateral) end of the Evans wedge", "exact"),
    "t_small": Dim(3.0, "est.: thin edge of an opening wedge (not in S1 or S2)", "+-1"),
    "win_l": Dim(9.0, "est.: graft window length", "+-2"),
    "win_w": Dim(8.0, "est.: graft window width", "+-2"),
    "teeth_pitch": Dim(1.5, "est.", "+-0.4"),
    "teeth_depth": Dim(0.5, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}

shape = medlib.wedge(D["L"], D["W"], D["t_big"], D["t_small"], corner_r=2.0, windows=[(0, 0, D["win_l"], D["win_w"], 2.0)], teeth_pitch=D["teeth_pitch"], teeth_depth=D["teeth_depth"])
part = Part(
    slug=SLUG, name="Additive Orthopaedics Evans bone wedge AOEW-20-10, 20 x 20 x 10 mm (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="additive manufacturing (process not named)", grade="B",
    grade_reason="the GUDID description of AOEW-20-10 (S2) states the 20 x 20 mm footprint and the 10 mm height; the thin end, window and teeth are est.",
    sources=S, dims=d,
    plausible=["thin-end height", "graft window", "teeth", "corner radius"],
    pins_down=["Ti-6Al-4V ELI, additively manufactured, 18 sizes and configurations (S1)",
               "Evans sizes 18, 20 and 22 mm square by 8, 10 or 12 mm; this one 20 x 20 x 10 mm (S2)"],
    still_guessed=["the thin-end height (wedge angle)", "window and teeth", "which footprint side runs along the taper"],
    min_wall=2.5, min_hole=8.0, section_axis="y",
    method="Trapezoidal wedge from medlib.wedge with one central through window and fine teeth on both faces.",
    print_note="{fit} Lay it flat on one toothed face.",
    section_suggestion="The whole wedge, lying flat.",
    role="Placed in an opening-wedge osteotomy in the foot (an Evans lengthening of the calcaneus, thick end lateral) to hold the opening and carry bone graft while the bone heals.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
