"""SeaSpine WaveForm TA curved TLIF interbody (AM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K201755 for the lumbar
WaveForm systems). Reconstruction for issue 579 (grade B): the 11 mm wide, 36 mm long, 9 mm tall, 8 degree WaveForm
TA of GUDID record WT1-136098 (S6). The W x L x H order is read from the TA series (widths 9 and 11 mm, lengths 32
and 36 mm, heights stepping 9-14 mm, and the model numbers encode the same order). The lordosis runs across the
width, with the convex (anterior) side taller, because a TLIF banana sits across the front of the disc. The arc
radius, windows and teeth are plausible.
No pore size or porosity is published in the sources read, so no lattice section is built; the porous body is
drawn solid in the envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import refpart  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, extra=(
    refpart.Source("S6", "GUDID record WT1-136098: Interbody, 11mm x 36mm x 9mm, 8 Deg, 3D (WaveForm TA)",
                   "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22WT1-136098%22",
                   "US-gov public record", "width, length, height and lordosis of the modeled size"),
))
d = {
    "L": Dim(36.0, "S6 GUDID WT1-136098 (stated; overall length along the chord)", "exact"),
    "W": Dim(11.0, "S6 GUDID WT1-136098 (stated)", "exact"),
    "H": Dim(9.0, "S6 GUDID WT1-136098 (stated); taken as the anterior (convex-side, tallest) height (est.)", "exact"),
    "lordosis": Dim(8.0, "S6 GUDID WT1-136098 (stated)", "exact", unit="deg"),
    "radius_k": Dim(0.75, "est.: arc radius of the cage midline as a fraction of the length (typical TLIF banana)", "+-0.2"),
    "win_l": Dim(9.0, "est.: two graft windows either side of a central strut", "+-3"),
    "win_w": Dim(round(11.0 * 0.45, 1), "est.: about 45 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["L"] * D["radius_k"]
_bb = medlib.banana_solid(D["L"], D["W"], 4.0, radius=R).val().BoundingBox()
_yc = (_bb.ymin + _bb.ymax) / 2
depth = _bb.ylen  # the banana's full extent across (front to back), over which the lordosis runs
h_front = D["H"] - depth * math.tan(math.radians(D["lordosis"]))  # concave (posterior) side


def mid_y(x):  # arc midline after the library centers the bounding box
    return -R + math.sqrt(R * R - x * x) - _yc


cage = medlib.interbody_cage(
    "banana", D["L"], D["W"], h_front, D["H"], lord_axis="y", teeth_axis="x", radius=R,
    windows=[(-6.5, mid_y(-6.5), D["win_l"], D["win_w"], 1.5), (6.5, mid_y(6.5), D["win_l"], D["win_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="SeaSpine WaveForm TA curved cage, 11 x 36 mm, 9 mm, 8 deg (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; process not named)", grade="B",
    grade_reason="width, length, height and lordosis are stated in GUDID record WT1-136098 (S6); the curvature, "
                 "windows and teeth are plausible",
    sources=S, dims=d,
    plausible=["banana curvature", "two graft windows", "teeth", "porous body drawn solid in the envelope"],
    pins_down=["11 x 36 mm, 9 mm, 8 deg (S6 GUDID WT1-136098)", "AM Ti-6Al-4V ELI (S1-S3)"],
    still_guessed=["arc radius", "windows", "which side the stated height is measured on", "lattice endplates"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Banana outline extruded and cut by a wedge sloping across the width (convex side taller); two graft "
           "windows along the arc midline and teeth stepping along the length.",
    print_note="Fits FT-1 at full size (9 mm tall lying flat): print the whole cage lying flat on T3.",
    role="Placed through one side of the spine into the disc space (transforaminal lumbar interbody fusion), it "
         "restores height and holds graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
