"""Stryker INFINITY total ankle with ADAPTIS technology, tibial tray (3D-printed porous titanium, single monoblock construct).
Reconstruction for issue 579 (grade D): no tray dimensions are published (GUDID, S4, lists the ADAPTIS tibial trays only
by size number, 1-5 with long options for 3-5, and links them to 510(k) K181557), so the tray is a typical size. The fixation follows Stryker's operative
technique (S3): three pegs, one posterior and two anterior, each prepared with its own broach through the tray trial.
Peg sizes and positions are est. Material is est. Ti-6Al-4V (S1 says titanium alloy in the base system, porous metal for
ADAPTIS). The porous scaffold is not modeled (type and sizes unpublished).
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
OPTECH = refpart.Source(
    "S3", "INFINITY with ADAPTIS Technology Total Ankle System, operative technique (p. 31, Tibial Peg Broaching)",
    "Stryker", "2023",
    "https://www.stryker.com/content/dam/stryker/foot-and-ankle/products/infin/resources/Infinity-with-Adaptis-Technology-Operative-Technique.pdf",
    "copyrighted, cited only",
    "fixation: three tibial pegs, one posterior and two anterior (posterior and anterior peg broaches; 'ensuring all three pegs')")
GUDID = refpart.Source(
    "S4", "GUDID record 33680003: INFINITY ADAPTIS Tibial Tray, Size: 3 (510(k) K181557)", "US FDA (GUDID, via openFDA)",
    "2026-12", "https://api.fda.gov/device/udi.json?search=version_or_model_number:%2233680003%22",
    "US-gov public record", "modeled size 3; trays come in sizes 1-5 (long options for 3-5) with no millimeters; clearance K181557")
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "company page: ADAPTIS porous metal, 3D printed monoblock tibial tray and talar dome options",
                                                "S2": "supporting source"}, extra=(OPTECH, GUDID))
d = {
    "ML": Dim(38.0, "est.: anterior width of a mid-size total ankle tibial tray (typically 30-45 mm)", "+-6"),
    "ML_post": Dim(31.0, "est.: posterior width (the tray is a rounded trapezoid, wider in front)", "+-5"),
    "AP": Dim(33.0, "est.: anterior-posterior depth of the tray", "+-5"),
    "t": Dim(4.0, "est.: tray thickness", "+-1"),
    "corner_r": Dim(5.0, "est.: corner radius", "+-2"),
    "n_pegs": Dim(3, "S3 (stated): one posterior and two anterior tibial pegs", "exact", unit="count"),
    "peg_d": Dim(5.0, "est.: peg diameter (not stated in S3)", "+-1.5"),
    "peg_len": Dim(6.5, "est.: peg length above the tray", "+-2"),
    "peg_ant_x": Dim(9.0, "est.: anterior pegs either side of the midline", "+-3"),
    "peg_ant_y": Dim(8.0, "est.: anterior pegs set back from the anterior edge", "+-3"),
    "peg_post_y": Dim(7.0, "est.: posterior peg on the midline, set in from the posterior edge", "+-3"),
}
D = {k: float(v.value) for k, v in d.items()}

tray = (cq.Workplane("XY").polyline([(-D["ML_post"] / 2, -D["AP"] / 2), (D["ML_post"] / 2, -D["AP"] / 2),
                                     (D["ML"] / 2, D["AP"] / 2), (-D["ML"] / 2, D["AP"] / 2)]).close()
        .extrude(D["t"]).edges("|Z").fillet(D["corner_r"]))
shape = tray
# +y is anterior (the wide edge), -y posterior
pegs = [(0.0, -D["AP"] / 2 + D["peg_post_y"])] + [(sx * D["peg_ant_x"], D["AP"] / 2 - D["peg_ant_y"]) for sx in (-1, 1)]
for (px, py) in pegs:
    peg = (cq.Workplane("XY").circle(D["peg_d"] / 2).extrude(D["peg_len"] + 0.01)
           .faces(">Z").edges().chamfer(0.8).translate((px, py, D["t"] - 0.01)))
    shape = shape.union(peg)
part = Part(
    slug=SLUG, name="Stryker INFINITY total ankle with ADAPTIS, tibial tray size 3 (porous Ti, tray with three pegs)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="3D printing (powder bed fusion assumed; not named)", grade="D",
    grade_reason="the sources give no tray dimensions (GUDID, S4, lists sizes 1-5 by number only); the tray is a typical "
                 "total-ankle tibial component size; the three-peg layout is stated (S3) but the peg sizes are est.",
    sources=S, dims=d,
    plausible=["rounded-trapezoid tray", "peg diameter, length and exact positions", "material grade (est.)",
               "porous scaffold drawn solid"],
    pins_down=["a 3D-printed single monoblock porous-metal tibial tray (S1)",
               "three tibial pegs: one posterior on the midline and two anterior (S3)",
               "tibial trays in sizes 1-5, long options for 3-5, cleared under K181557 (S4)"],
    still_guessed=["every dimension (tray size, thickness, peg size and position), and the material grade where marked est."],
    min_wall=1.0, min_hole=1.0, section_axis="y",
    method="Rounded-trapezoid plate extruded to the tray thickness, with one posterior and two anterior chamfered "
           "cylindrical pegs on the bone side (up).",
    print_note="{fit} Lay the tray flat, underside down, with the pegs up.",
    section_suggestion="The whole tray, lying flat with the pegs up.",
    role="The tibial half of a total ankle: the porous tray sits against the cut tibia for ingrowth, held by its three pegs, and the bearing and talar dome sit below it.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
