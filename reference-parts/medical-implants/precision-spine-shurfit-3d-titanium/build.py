"""Precision Spine ShurFit curved 3D Ti lumbar interbody (AM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K212075).
Reconstruction for issue 579 (grade B): the 28 mm long, 15 mm tall, 6 degree curved 3D Ti cage of GUDID record
72-CTB-2815 (S3, "28 x 15mm 6 deg Curved 3D Ti Interbody"). The L x H order is read from the series (the second
number runs 06-16 mm, which can only be the height). The width is not in the record and is estimated. The lordosis
runs across the width, with the convex (anterior) side taller, as a curved TLIF cage sits across the front of the
disc. The arc radius, windows and teeth are plausible.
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
    refpart.Source("S3", "GUDID record 72-CTB-2815: 28 x 15mm 6 deg Curved 3D Ti Interbody (ShurFit Lumbar Interbody)",
                   "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%2272-CTB-2815%22",
                   "US-gov public record", "length, height, lordosis and the curved 3D Ti form of the modeled size"),
))
d = {
    "L": Dim(28.0, "S3 GUDID 72-CTB-2815 (stated; overall length along the chord)", "exact"),
    "W": Dim(10.0, "est.: not in the record; typical curved TLIF cage width (9-11 mm)", "+-1"),
    "H": Dim(15.0, "S3 GUDID 72-CTB-2815 (stated); taken as the anterior (convex-side, tallest) height (est.)", "exact"),
    "lordosis": Dim(6.0, "S3 GUDID 72-CTB-2815 (stated)", "exact", unit="deg"),
    "radius_k": Dim(0.75, "est.: arc radius of the cage midline as a fraction of the length (typical TLIF banana)", "+-0.2"),
    "win_l": Dim(7.0, "est.: two graft windows either side of a central strut", "+-2"),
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
    windows=[(-4.8, mid_y(-4.8), D["win_l"], D["win_w"], 1.2), (4.8, mid_y(4.8), D["win_l"], D["win_w"], 1.2)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="Precision Spine ShurFit curved 3D Ti cage, 28 mm, 15 mm, 6 deg (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; type not stated)", grade="B",
    grade_reason="length, height, lordosis and the curved form are stated in GUDID record 72-CTB-2815 (S3); the "
                 "width (not in the record), curvature, windows and teeth are plausible",
    sources=S, dims=d,
    plausible=["10 mm width", "banana curvature", "two graft windows", "teeth",
               "porous body drawn solid in the envelope"],
    pins_down=["28 mm long, 15 mm tall, 6 deg, curved 3D Ti (S3 GUDID 72-CTB-2815)", "AM Ti-6Al-4V ELI (S1)"],
    still_guessed=["width", "arc radius", "windows", "which side the stated height is measured on"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Banana outline extruded and cut by a wedge sloping across the width (convex side taller); two graft "
           "windows along the arc midline and teeth stepping along the length.",
    print_note="Fits FT-1 at full size only on a D40 plate, lying on its convex side (12 mm tall, about 31 mm "
               "across). It does not fit T3: 15 mm tall lying flat and 12 mm tall on its side, against T3's 11 mm.",
    section_suggestion="Full part fits D40 lying on its side; print it whole there.",
    role="Placed through one side of the spine into the disc space (transforaminal lumbar interbody fusion) to "
         "restore height and hold graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
