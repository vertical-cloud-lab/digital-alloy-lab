"""restor3d Kinos Axiom total ankle, tibial implant (additively manufactured Ti-6Al-4V per ASTM F2924, FDA 510(k) K232595, K241482).
Reconstruction for issue 579 (grade D): no dimensions are published (S1 says sizes are comparable to the predicate); the tray
is a typical size and the central stem (the 'modified stem for tibial fixation') is plausible. The porous bone-contacting
surface is not modeled (type and sizes unpublished).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: Ti-6Al-4V F2924, additive manufacturing, modified stem", "S2": "later clearance"})
d = {
    "ML": Dim(38.0, "est.: tibial component width of a mid-size total ankle (typically 30-45 mm)", "+-6"),
    "AP_back": Dim(28.0, "est.: posterior edge length", "+-5"),
    "AP": Dim(33.0, "est.: anterior-posterior depth of the tray", "+-5"),
    "ML_post": Dim(31.0, "est.: posterior width (the tray is a rounded trapezoid, wider in front)", "+-5"),
    "t": Dim(4.0, "est.: tray thickness", "+-1"),
    "corner_r": Dim(5.0, "est.: corner radius", "+-2"),
    "stem_d": Dim(11.0, "est.: tibial stem root diameter", "+-3"),
    "stem_len": Dim(30.0, "est.: stem length (S1 only says it is a modified stem)", "+-8"),
}
D = {k: float(v.value) for k, v in d.items()}

tray = (cq.Workplane("XY").polyline([(-D["ML_post"] / 2, -D["AP"] / 2), (D["ML_post"] / 2, -D["AP"] / 2),
                                     (D["ML"] / 2, D["AP"] / 2), (-D["ML"] / 2, D["AP"] / 2)]).close()
        .extrude(D["t"]).edges("|Z").fillet(D["corner_r"]))
shape = tray
stem = cq.Workplane("XY").workplane(offset=D["t"]).circle(D["stem_d"] / 2).workplane(offset=D["stem_len"]).circle(D["stem_d"] * 0.32).loft()
shape = shape.union(stem.translate((0, D["AP"] * 0.0, 0)))
part = Part(
    slug=SLUG, name="restor3d Kinos Axiom total ankle, tibial implant (tray with stem, AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="D",
    grade_reason="the sources give no dimensions; the tray is a typical total-ankle tibial component size and the fixation features are plausible",
    sources=S, dims=d,
    plausible=["rounded-trapezoid tray", "central tapered stem", "porous bone-contacting surface left out"],
    pins_down=["Ti-6Al-4V (ASTM F2924), additively manufactured, a modified tibial stem, cemented (S1)"],
    still_guessed=["every dimension (tray size, thickness, stem or peg size and position), and the material grade where marked est."],
    min_wall=1.0, min_hole=1.0, section_axis="y",
    method="Rounded-trapezoid plate extruded to the tray thickness with the fixation features added on the bone side (up).",
    print_note="About 38 x 33 mm in plan and under 40 mm tall with the stem: lay the tray flat (underside down) to fit FT-1's 11 mm build with pegs or bars up, or cut the stem to the top 7 mm.",
    section_suggestion="The tray plate with 5 mm of the stem or pegs, printed flat.",
    role="The tibial half of a fixed-bearing ankle replacement: the tray sits on the cut distal tibia, the stem goes up the canal, and a bearing insert mates with the talar implant below.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
