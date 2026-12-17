"""Paragon 28 APEX 3D total ankle, tibial tray (3D-printed porous implants, FDA 510(k) K192994).
Reconstruction for issue 579 (grade D): no dimensions are published and the sources do not say which component is printed;
the tibial tray is taken as the likely one, at a typical size, with four plausible pegs on the bone side. Material is
est. Ti-6Al-4V. The porous structure is not modeled.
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) device description (cemented fixed-bearing total ankle)", "S2": "porous structure characterization", "S3": "company release"})
d = {
    "ML": Dim(38.0, "est.: tibial component width of a mid-size total ankle (typically 30-45 mm)", "+-6"),
    "AP_back": Dim(28.0, "est.: posterior edge length", "+-5"),
    "AP": Dim(33.0, "est.: anterior-posterior depth of the tray", "+-5"),
    "ML_post": Dim(31.0, "est.: posterior width (the tray is a rounded trapezoid, wider in front)", "+-5"),
    "t": Dim(4.0, "est.: tray thickness", "+-1"),
    "corner_r": Dim(5.0, "est.: corner radius", "+-2"),
    "peg_d": Dim(4.0, "est.: peg diameter", "+-1"),
    "peg_len": Dim(9.0, "est.: peg length", "+-3"),
}
D = {k: float(v.value) for k, v in d.items()}

tray = (cq.Workplane("XY").polyline([(-D["ML_post"] / 2, -D["AP"] / 2), (D["ML_post"] / 2, -D["AP"] / 2),
                                     (D["ML"] / 2, D["AP"] / 2), (-D["ML"] / 2, D["AP"] / 2)]).close()
        .extrude(D["t"]).edges("|Z").fillet(D["corner_r"]))
shape = tray
for sx in (-1, 1):
    for sy in (-1, 1):
        peg = cq.Workplane("XY").workplane(offset=D["t"] - 0.01).center(sx * 9.0, sy * 8.0).circle(D["peg_d"] / 2).workplane(offset=D["peg_len"]).circle(D["peg_d"] * 0.35).loft()
        shape = shape.union(peg)
part = Part(
    slug=SLUG, name="Paragon 28 APEX 3D total ankle, tibial tray (porous Ti, tray with four pegs)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="3D printing (powder bed fusion assumed; not named)", grade="D",
    grade_reason="the sources give no dimensions; the tray is a typical total-ankle tibial component size and the fixation features are plausible",
    sources=S, dims=d,
    plausible=["rounded-trapezoid tray", "four pegs on the bone side", "which component is printed (tibial tray assumed)", "material (est.)"],
    pins_down=["cemented fixed-bearing total ankle with 3D-printed porous implants (S1-S3)"],
    still_guessed=["every dimension (tray size, thickness, stem or peg size and position), and the material grade where marked est."],
    min_wall=1.0, min_hole=1.0, section_axis="y",
    method="Rounded-trapezoid plate extruded to the tray thickness with the fixation features added on the bone side (up).",
    print_note="About 38 x 33 mm in plan and under 40 mm tall with the stem: lay the tray flat (underside down) to fit FT-1's 11 mm build with pegs or bars up, or cut the stem to the top 7 mm.",
    section_suggestion="The tray plate with 5 mm of the stem or pegs, printed flat.",
    role="The tibial half of a cemented total ankle, seated on the cut distal tibia with the polyethylene bearing and talar component below.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
