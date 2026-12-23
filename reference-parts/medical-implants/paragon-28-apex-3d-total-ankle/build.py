"""Paragon 28 APEX 3D total ankle, ARC tibial tray (3D-printed porous implants, FDA 510(k) K192994).
Reconstruction for issue 579 (grade D): no dimensions are published. GUDID (S4) shows the tibia is the 3D-printed
component ("Tibia, Arc, Left, Size 3, Standard, 3DP"; the talar domes are plasma sprayed, TPS) and lists it by size number
only (sizes 1-6, short, standard or long). Paragon 28's system overview (S5) gives the fixation: two non-coated vertical
pegs set slightly posterior to the mid-line. The tray is a typical size; peg sizes and positions are est. Material is
est. Ti-6Al-4V. The porous structure and the low ARC profile of the bone side are not modeled.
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
EXTRA = (
    refpart.Source("S4", "GUDID record P10-100-BL3S-S: Tibia, Arc, Left, Size 3, Standard, 3DP (APEX 3D Total Ankle Replacement System, K192994)",
                   "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22P10-100-BL3S-S%22",
                   "US-gov public record", "the tibia is the 3D-printed component (3DP); modeled size 3, standard length, ARC tibia"),
    refpart.Source("S5", "APEX 3D Total Ankle Replacement System, system overview (P10-STM-0001 Rev A)", "Paragon 28", "2021",
                   "https://paragon28.com/app/uploads/2021/08/DIGITAL-P10-STM-0001-Rev-A_APEX_TAR_SystemOverview.pdf",
                   "copyrighted, cited only",
                   "ARC tibial tray with two non-coated vertical pegs positioned slightly posterior to the mid-line"),
)
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) device description (cemented fixed-bearing total ankle)", "S2": "porous structure characterization", "S3": "company release"},
                                extra=EXTRA)
d = {
    "ML": Dim(38.0, "est.: anterior width of a mid-size total ankle tibial tray (typically 30-45 mm)", "+-6"),
    "ML_post": Dim(31.0, "est.: posterior width (the tray is a rounded trapezoid, wider in front)", "+-5"),
    "AP": Dim(33.0, "est.: anterior-posterior depth of the tray", "+-5"),
    "t": Dim(4.0, "est.: tray thickness", "+-1"),
    "corner_r": Dim(5.0, "est.: corner radius", "+-2"),
    "n_pegs": Dim(2, "S5 (stated): two vertical pegs", "exact", unit="count"),
    "peg_d": Dim(5.0, "est.: peg diameter", "+-1.5"),
    "peg_len": Dim(8.0, "est.: peg length above the tray", "+-2"),
    "peg_x": Dim(8.0, "est.: pegs either side of the medial-lateral center", "+-3"),
    "peg_y": Dim(3.0, "est.: how far behind the anterior-posterior mid-line the pegs sit (S5: slightly posterior)", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}

tray = (cq.Workplane("XY").polyline([(-D["ML_post"] / 2, -D["AP"] / 2), (D["ML_post"] / 2, -D["AP"] / 2),
                                     (D["ML"] / 2, D["AP"] / 2), (-D["ML"] / 2, D["AP"] / 2)]).close()
        .extrude(D["t"]).edges("|Z").fillet(D["corner_r"]))
shape = tray
# +y is anterior (the wide edge), -y posterior
for sx in (-1, 1):
    peg = (cq.Workplane("XY").circle(D["peg_d"] / 2).extrude(D["peg_len"] + 0.01)
           .faces(">Z").edges().chamfer(0.8).translate((sx * D["peg_x"], -D["peg_y"], D["t"] - 0.01)))
    shape = shape.union(peg)
part = Part(
    slug=SLUG, name="Paragon 28 APEX 3D total ankle, ARC tibial tray size 3 (porous Ti, tray with two vertical pegs)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="3D printing (powder bed fusion assumed; not named)", grade="D",
    grade_reason="the sources give no dimensions (GUDID lists sizes by number only); the tray is a typical total-ankle "
                 "tibial component size; the two-peg layout is stated (S5) but the peg sizes are est.",
    sources=S, dims=d,
    plausible=["rounded-trapezoid tray", "peg diameter, length and exact positions", "material (est.)",
               "flat bone side (the ARC tibia's low arc is not modeled)", "porous structure drawn solid"],
    pins_down=["cemented fixed-bearing total ankle with 3D-printed porous implants (S1-S3)",
               "the tibia is the 3D-printed component, sizes 1-6 (S4)",
               "two non-coated vertical pegs slightly posterior to the mid-line (S5)"],
    still_guessed=["every dimension (tray size, thickness, peg size and position), and the material grade where marked est."],
    min_wall=1.0, min_hole=1.0, section_axis="y",
    method="Rounded-trapezoid plate extruded to the tray thickness, with two chamfered vertical pegs on the bone side "
           "(up), set slightly behind the anterior-posterior mid-line.",
    print_note="{fit} For a full-size piece, print `print/tray-and-pegs-11mm.stl` (the tray with its pegs cut to "
               "11 mm), flat on its underside with the pegs up.",
    section_suggestion="The tray with its pegs cut to 11 mm, printed flat with the pegs up.",
    role="The tibial half of a cemented total ankle, seated on the cut distal tibia with the polyethylene bearing and talar component below.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
