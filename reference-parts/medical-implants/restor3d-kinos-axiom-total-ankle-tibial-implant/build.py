"""restor3d Kinos Axiom total ankle, tibial implant (additively manufactured Ti-6Al-4V per ASTM F2924, FDA 510(k) K232595, K241482).
Reconstruction for issue 579 (grade B): S1 says the line-extension tibial implant is additively manufactured and has a
'modified stem for tibial fixation'. GUDID (S3) names it the "X-Stem Implant", in standard and tall stem heights, sizes
1-5, with long and extra-long trays. restor3d's X-Stem Tall technique guide (S4) tabulates each 3D-printed tibial
implant's AP and ML lengths (size 3: 38 x 28 mm) and prepares the stem by drilling and broaching the four corners and the
center of a drill plate, then an X broach. This models 1834-0130, "X-Stem Implant, Tall, Size 3": the 38 x 28 mm
footprint is stated; the tray thickness, the posterior width and the X-stem's height, span and fin thickness are est.
The porous bone-contacting surface is not modeled (type and sizes unpublished).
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
    refpart.Source(
        "S3", "GUDID record 1834-0130: X-Stem Implant, Tall, Size 3, with Tidal Technology (Kinos Axiom Total Ankle Replacement, K232595)",
        "US FDA (GUDID, via openFDA)", "2026-12",
        "https://api.fda.gov/device/udi.json?search=version_or_model_number:%221834-0130%22",
        "US-gov public record",
        "the tibial implant's stem is an 'X-Stem', in standard and tall heights; modeled: size 3, tall"),
    refpart.Source(
        "S4", "Kinos Total Ankle, X-Stem Tall, surgical technique guide (ordering information: tibial implants)",
        "restor3d", "2024",
        "https://www.restor3d.com/wp-content/uploads/2024/07/Kinos-X-Stem-Tall-Total-Ankle-Replacement-System-Surgical-Technique-Guide.pdf",
        "copyrighted, cited only",
        "AP 38 mm and ML 28 mm for 1834-0130 (size 3) from the ordering table; stem prepared through the four corners and "
        "the center of the X-Stem drill plate, then X-Stem starter and finish broaches"),
)
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: Ti-6Al-4V F2924, additive manufacturing, modified stem", "S2": "later clearance"},
                                extra=EXTRA)
d = {
    "AP": Dim(38.0, "S4 ordering table, 1834-0130 (stated: AP length 38)", "exact"),
    "ML": Dim(28.0, "S4 ordering table, 1834-0130 (stated: ML length 28); taken as the anterior (widest) width", "exact"),
    "ML_post": Dim(24.0, "est.: posterior width (ankle trays narrow toward the back)", "+-3"),
    "t": Dim(4.0, "est.: tray thickness", "+-1"),
    "corner_r": Dim(5.0, "est.: corner radius", "+-2"),
    "stem_h": Dim(14.0, "est.: height of the tall X-stem above the tray (S3, S4 give no mm)", "+-4"),
    "span_root": Dim(20.0, "est.: tip-to-tip span of each arm of the X at the tray (S4: broached through the four corners of the drill plate)", "+-4"),
    "span_tip": Dim(11.0, "est.: span of each arm at the top of the stem (tapered)", "+-3"),
    "fin_t": Dim(3.0, "est.: arm thickness", "+-1"),
    "core_d": Dim(6.0, "est.: round core at the center (S4: a center hole is drilled and broached)", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}

# x = medial-lateral, y = anterior-posterior (+y anterior, the wide edge), z up into the tibia
def tray_plate(ml_front, ml_post):
    return (cq.Workplane("XY").polyline([(-ml_post / 2, -D["AP"] / 2), (ml_post / 2, -D["AP"] / 2),
                                         (ml_front / 2, D["AP"] / 2), (-ml_front / 2, D["AP"] / 2)]).close()
            .extrude(D["t"]).edges("|Z").fillet(D["corner_r"]))


tray = tray_plate(D["ML"], D["ML_post"])
dx = D["ML"] - tray.val().BoundingBox().xlen  # the corner fillets trim the widest point: widen so the ML is the stated 28 mm
tray = tray_plate(D["ML"] + dx, D["ML_post"] + dx)
shape = tray
z0, h = D["t"] - 0.01, D["stem_h"] + 0.01
fin_profile = [(-D["span_root"] / 2, 0), (D["span_root"] / 2, 0), (D["span_tip"] / 2, h), (-D["span_tip"] / 2, h)]
for ang in (45.0, -45.0):  # an X in plan: two tapered arms crossed at 90 degrees, toward the four corners
    fin = (cq.Workplane("XZ").polyline(fin_profile).close().extrude(D["fin_t"] / 2, both=True)
           .edges("|Y").fillet(0.6)
           .rotate((0, 0, 0), (0, 0, 1), ang).translate((0, 0, z0)))
    shape = shape.union(fin)
core = cq.Workplane("XY").circle(D["core_d"] / 2).extrude(h).faces(">Z").edges().chamfer(1.0).translate((0, 0, z0))
shape = shape.union(core)
part = Part(
    slug=SLUG, name="restor3d Kinos Axiom total ankle, X-Stem tibial implant 1834-0130, tall, size 3, 38 x 28 mm (AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="B",
    grade_reason="restor3d's technique guide (S4) tabulates the size 3 implant's AP and ML lengths (38 x 28 mm); the tray "
                 "thickness and the X-stem's height, span and arm thickness are est.",
    sources=S, dims=d,
    plausible=["trapezoidal tray narrowing toward the back", "X-shaped stem: two crossed tapered arms on a round core",
               "stem height, span and arm thickness", "porous bone-contacting surface left out"],
    pins_down=["Ti-6Al-4V (ASTM F2924), additively manufactured, a modified tibial stem, cemented (S1)",
               "the stem is the 'X-Stem', in standard and tall heights; sizes 1-5 with long and extra-long trays (S3)",
               "size 3 footprint 38 mm AP by 28 mm ML; the stem is prepared through four corners and a center hole (S4)"],
    still_guessed=["tray thickness and posterior width", "the X-stem's height, span, arm thickness and orientation"],
    min_wall=1.0, min_hole=1.0, section_axis="y",
    method="Trapezoidal plate (38 mm AP, 28 mm ML at the front) extruded to the tray thickness, with an X-shaped stem on "
           "the bone side (up): two tapered arms crossed at 90 degrees, toward the four corners, around a short round core.",
    print_note="{fit} For a full-size piece, print `print/tray-and-stem-root-11mm.stl` (the tray with the root of the "
               "stem, cut 11 mm tall), flat on its underside with the stem up.",
    section_suggestion="The tray with the root of the X-stem, cut 11 mm tall, printed flat with the stem up.",
    role="The tibial half of a fixed-bearing ankle replacement: the tray sits on the cut distal tibia, the X-stem is impacted into the bone above it, and a bearing insert mates with the talar implant below.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
