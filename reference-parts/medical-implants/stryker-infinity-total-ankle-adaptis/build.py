"""Stryker Infinity total ankle with Adaptis (3D-printed porous titanium, single monoblock construct).
Reconstruction for issue 579 (grade D): no dimensions are published; the tray is a typical size, with two plausible
bars on the bone side. Material is est. Ti-6Al-4V (S1 says titanium alloy in the base system, porous metal for Adaptis).
The porous scaffold is not modeled (type and sizes unpublished).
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "company page: Adaptis porous metal, 3D printed monoblock tibial tray and talar dome options", "S2": "supporting source"})
d = {
    "ML": Dim(38.0, "est.: tibial component width of a mid-size total ankle (typically 30-45 mm)", "+-6"),
    "AP_back": Dim(28.0, "est.: posterior edge length", "+-5"),
    "AP": Dim(33.0, "est.: anterior-posterior depth of the tray", "+-5"),
    "ML_post": Dim(31.0, "est.: posterior width (the tray is a rounded trapezoid, wider in front)", "+-5"),
    "t": Dim(4.0, "est.: tray thickness", "+-1"),
    "corner_r": Dim(5.0, "est.: corner radius", "+-2"),
    "bar_w": Dim(3.5, "est.: fixation bar width", "+-1"),
    "bar_h": Dim(7.0, "est.: fixation bar height above the tray", "+-2"),
    "bar_x": Dim(8.0, "est.: bar offset from the midline", "+-3"),
}
D = {k: float(v.value) for k, v in d.items()}

tray = (cq.Workplane("XY").polyline([(-D["ML_post"] / 2, -D["AP"] / 2), (D["ML_post"] / 2, -D["AP"] / 2),
                                     (D["ML"] / 2, D["AP"] / 2), (-D["ML"] / 2, D["AP"] / 2)]).close()
        .extrude(D["t"]).edges("|Z").fillet(D["corner_r"]))
shape = tray
for sx in (-1, 1):
    bar = cq.Workplane("XY").box(D["bar_w"], D["AP"] * 0.7, D["bar_h"], centered=(True, True, False)).translate((sx * D["bar_x"], 0, D["t"] - 0.01))
    shape = shape.union(bar.edges("|Y").fillet(1.0))
part = Part(
    slug=SLUG, name="Stryker Infinity total ankle with Adaptis, tibial tray (porous Ti, tray with two bars)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="3D printing (powder bed fusion assumed; not named)", grade="D",
    grade_reason="the sources give no dimensions; the tray is a typical total-ankle tibial component size and the fixation features are plausible",
    sources=S, dims=d,
    plausible=["rounded-trapezoid tray", "two fixation bars on the bone side", "material grade (est.)", "porous scaffold drawn solid"],
    pins_down=["a 3D-printed single monoblock porous-metal tibial tray (S1)"],
    still_guessed=["every dimension (tray size, thickness, stem or peg size and position), and the material grade where marked est."],
    min_wall=1.0, min_hole=1.0, section_axis="y",
    method="Rounded-trapezoid plate extruded to the tray thickness with the fixation features added on the bone side (up).",
    print_note="Fits FT-1 at full size lying flat (underside down, bars up, 11 mm tall).",
    section_suggestion="The tray plate with 5 mm of the stem or pegs, printed flat.",
    role="The tibial half of a total ankle: the porous tray sits against the cut tibia for ingrowth, and the bearing and talar dome sit below it.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
