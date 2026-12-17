"""Osseus Aries-TC curved TLIF interbody (3D-printed Ti-6Al-4V per ASTM F3001; FDA 510(k) K181347 for the Aries
lumbar interbodies). Reconstruction for issue 579 (grade B): the 10 mm wide, 30 mm long, 10 mm tall, 7 degree
Aries-TC of GUDID record 1200-1203 (S3, "10x30x10, 7 Deg, Sterile, TLIF Interbody, Aries-TC"). The W x L x H order
is read from the series (the first number is 10 on every TC record, lengths are 30 or 36 mm, and the trials run
10x36x07 to 10x36x14, so the last number is the height). TC is drawn as a curved (banana) TLIF cage, read from the
TC/TS (curved/straight) naming of the Aries TLIF lines (est.), with the lordosis across the width and the convex
(anterior) side taller. The arc radius, windows, teeth and inserter hole are plausible.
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
    refpart.Source("S3", "GUDID record 1200-1203: 10x30x10, 7 Deg, Sterile, TLIF Interbody, Aries-TC",
                   "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%221200-1203%22",
                   "US-gov public record", "width, length, height and lordosis of the modeled size"),
))
d = {
    "L": Dim(30.0, "S3 GUDID 1200-1203 (stated; overall length along the chord)", "exact"),
    "W": Dim(10.0, "S3 GUDID 1200-1203 (stated)", "exact"),
    "H": Dim(10.0, "S3 GUDID 1200-1203 (stated); taken as the anterior (convex-side, tallest) height (est.)", "exact"),
    "lordosis": Dim(7.0, "S3 GUDID 1200-1203 (stated)", "exact", unit="deg"),
    "radius_k": Dim(0.75, "est.: arc radius of the cage midline as a fraction of the length (typical TLIF banana)", "+-0.2"),
    "win_l": Dim(7.5, "est.: two graft windows either side of a central strut", "+-2"),
    "win_w": Dim(4.5, "est.: about 45 % of the width", "+-1"),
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
    windows=[(-5.0, mid_y(-5.0), D["win_l"], D["win_w"], 1.2), (5.0, mid_y(5.0), D["win_l"], D["win_w"], 1.2)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="Osseus Aries-TC curved TLIF cage, 10 x 30 mm, 10 mm, 7 deg (3D-printed Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (3D printed; process not named)", grade="B",
    grade_reason="width, length, height and lordosis are stated in GUDID record 1200-1203 (S3); the curvature, "
                 "windows and teeth are plausible",
    sources=S, dims=d,
    plausible=["banana curvature (TC read as curved)", "two graft windows", "teeth",
               "porous body drawn solid in the envelope"],
    pins_down=["10 x 30 mm, 10 mm, 7 deg (S3 GUDID 1200-1203)", "3D-printed Ti-6Al-4V (S1)"],
    still_guessed=["that TC is curved, and its arc radius", "windows", "which side the stated height is measured on",
                   "inserter attachment (left out)"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Banana outline extruded and cut by a wedge sloping across the width (convex side taller); two graft "
           "windows along the arc midline and teeth stepping along the length.",
    print_note="Fits FT-1 at full size (10 mm tall lying flat): print the whole cage lying flat on T3.",
    role="Placed through one side of the spine into the disc space (transforaminal lumbar interbody fusion) to "
         "restore height and hold graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
