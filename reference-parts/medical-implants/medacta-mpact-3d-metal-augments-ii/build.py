"""Medacta Mpact 3D Metal Augments II acetabular augment, Ø56 x 15 mm (EBM Ti6Al4V per ASTM F2924, FDA 510(k) K242232,
2025-04-23).
Reconstruction for issue 579, grade B: the augment's diameter (56 mm, the shell it fits) and thickness (15 mm) are a
GUDID catalog size (01.38.55615 'Augments II Ø56 15mm'); the arc span, height and hole layout are estimates.
Plausible: a segment of a thick hemispherical shell whose concave face sits on the 56 mm shell, with radial screw holes.
The real augment is a porous net structure (K242232, K171966); it is drawn solid here.
Run with the CadQuery env: python ../_lib/runbuild.py <slug>
"""
import math
import sys
from pathlib import Path

import numpy as np
import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "EBM additive manufacturing, Ti6Al4V per ASTM F2924, sizes Ø46-Ø80, cemented to the shell, double augment technique",
    "S2": "the first-generation augments are EBM porous defect fillers (the primary predicate)",
    "S3": "GUDID 01.38.55615 'Augments II Ø56 15mm' (the modeled size)",
})
d = {
    "shell_d": Dim(56.0, "S3 GUDID 'Augments II Ø56 15mm' (stated size: the shell OD the concave face fits)", "+-0.5"),
    "thickness": Dim(15.0, "S3 GUDID 'Augments II Ø56 15mm' (stated; read as the radial thickness)", "+-0.5"),
    "arc_span": Dim(110.0, "est.: arc of a typical acetabular augment", "+-30", unit="deg"),
    "polar_min": Dim(25.0, "est.: the augment stops short of the dome's pole", "+-10", unit="deg"),
    "n_holes": Dim(3, "est.: screw holes through the thickness (count not stated)", "+-1", unit="count"),
    "hole_d": Dim(7.0, "est.: clearance for a 6.5 mm cancellous screw (Mpact screws are 6.5 mm)", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}

Ri = D["shell_d"] / 2.0
Ro = Ri + D["thickness"]
# a thick hemispherical shell, opening up at z = 0 (the rim plane of the mating shell), dome down
body = cq.Workplane("XY").sphere(Ro).cut(cq.Workplane("XY").sphere(Ri))
body = body.intersect(cq.Workplane("XY").box(4 * Ro, 4 * Ro, 2 * Ro, centered=(True, True, False)).translate((0, 0, -2 * Ro)))
# keep an arc of arc_span degrees centered on +x (a wedge prism through the z axis)
half = math.radians(D["arc_span"] / 2.0)
Lw = 3 * Ro
pts = [(0.0, 0.0)] + [(Lw * math.cos(-half + 2 * half * i / 12), Lw * math.sin(-half + 2 * half * i / 12)) for i in range(13)]
body = body.intersect(cq.Workplane("XY").polyline(pts).close().extrude(2 * Ro, both=True))
# stop short of the pole: remove the cone of half-angle polar_min around -z
h = 2 * Ro
cone = cq.Solid.makeCone(0.0, h * math.tan(math.radians(D["polar_min"])), h, cq.Vector(0, 0, 0), cq.Vector(0, 0, -1))
body = body.cut(medlib.wp(cone))
# radial screw holes through the thickness: (polar angle from the pole, azimuth), est.
HOLES = [(52.0, -28.0), (52.0, 28.0), (74.0, 0.0)]
for pol, az in HOLES[: int(D["n_holes"])]:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    body = body.cut(medlib.wp(medlib.cyl_between(u * (Ri - 2), u * (Ro + 2), D["hole_d"] / 2)))

part = Part(
    slug=SLUG,
    name="Medacta Mpact 3D Metal Augments II, Ø56 x 15 mm (EBM Ti6Al4V, K242232)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM", grade="B",
    grade_reason="the diameter and thickness are a stated GUDID catalog size (S3); the arc span, height and holes are estimates",
    sources=S, dims=d,
    plausible=["a thick hemispherical-shell segment spanning 110 deg, from the rim plane to 25 deg off the pole",
               "three radial screw holes", "drawn solid: the real augment is a porous net structure (S1, S2)"],
    pins_down=["concave face fits a 56 mm shell (S3)", "15 mm thick (S3)", "EBM Ti6Al4V per ASTM F2924 (S1, S2)"],
    still_guessed=["arc span and height of the augment", "hole count and positions", "the Double Augment Technique Screw's seat",
                   "which faces are porous and which solid", "the lattice"],
    min_wall=1.0, min_hole=7.0, section_axis="y",
    method="A thick spherical shell (inner radius 28 mm from the stated Ø56 size, 15 mm thick) cut to a 110 deg arc below the rim plane, with the region near the pole removed, and three radial screw holes.",
    print_note="{fit} A full-size end piece of the arc, with one screw hole, laid on its flat end shows the concave seat and the 15 mm thickness; the porous structure is not published for the augment, so no lattice coupon is given.",
    section_suggestion="one end of the arc with a screw hole, cut to about 38 x 15 x 15 mm, fits D40 at full size",
    role="Fills a segmental defect in the acetabulum during revision hip surgery: its porous face is pressed against bone for ingrowth, and the shell is cemented to its concave face (or two augments are screwed together in the double augment technique).",
    view=(-1.2, -0.9, 0.9),  # from the shell side, to show the concave seat
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
