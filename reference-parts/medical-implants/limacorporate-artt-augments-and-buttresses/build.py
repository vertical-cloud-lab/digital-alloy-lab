"""LimaCorporate (Enovis) ArTT acetabular augment (3D-printed Ti-6Al-4V per ISO 5832-3; FDA 510(k) K251718,
2025-08-29), used with the EMPOWR acetabular cup.
Reconstruction for issue 579 (grade B): one augment, 58 mm diameter with 15 mm eccentricity, both values from the
stated size matrix (S1: nine diameters from 50 to 66 mm; eccentricities 10, 15 and 20 mm). The augment is modeled as
the crescent between the cup's sphere and the same sphere offset by the eccentricity (the reamed defect), cut to a
band 30 mm tall that spans 120 deg. That reading of "eccentricity", the band's height and arc, and the two screw holes
are plausible. Buttresses (S1: 50, 56 and 62 mm diameters, 15, 30 and 60 mm tall, neutral, left and right) are not
modeled. S1 says "3D printed"; EBM is Lima's usual process but is not stated. No lattice: S1 gives no pore or
porosity values. Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "size matrix (augments: nine diameters 50-66 mm, eccentricities 10/15/20 mm; buttresses: 50/56/62 mm, "
          "15/30/60 mm tall), Ti-6Al-4V per ISO 5832-3, 3D printed, 4 and 6.5 mm bone screws, cemented to the cup",
})
d = {
    "dia": Dim(58.0, "S1 size matrix (stated: nine diameters from 50 to 66 mm); 58 mm is the middle size", "nominal"),
    "ecc": Dim(15.0, "S1 size matrix (stated: eccentricity 10, 15 or 20 mm); read here as the offset between the "
                     "cup-side and bone-side spheres, i.e. the augment's greatest thickness (est. reading)", "exact"),
    "height": Dim(30.0, "est.: band height along the axis normal to the eccentricity, about half the diameter", "+-8"),
    "span": Dim(120.0, "est.: arc of the defect the augment covers", "+-30", unit="deg"),
    "hole_d": Dim(6.9, "est.: clearance for S1's 6.5 mm bone screws", "+-0.3"),
    "hole_az": Dim(22.0, "est.: two screw holes either side of the thickest point", "+-10", unit="deg"),
}
D = {k: float(v.value) for k, v in d.items()}
R, e = D["dia"] / 2.0, D["ecc"]
# The crescent between the cup's sphere (center 0, radius R; the cup is cemented to this concave face) and the reamed
# defect's sphere (center (e, 0, 0), same radius) is symmetric about the x axis, so it is made by revolving its 2D
# profile about x (a boolean of two equal offset spheres is unreliable in OpenCASCADE).
h0 = math.sqrt(R ** 2 - e ** 2 / 4.0)  # the two circles meet at (e/2, +-h0)
thB = math.atan2(h0, -e / 2.0)  # that point's angle seen from the defect sphere's center
thA = math.atan2(h0, e / 2.0)  # and from the cup sphere's center
prof = (cq.Workplane("XY").moveTo(R, 0).lineTo(R + e, 0)
        .threePointArc((e + R * math.cos(thB / 2), R * math.sin(thB / 2)), (e / 2.0, h0))
        .threePointArc((R * math.cos(thA / 2), R * math.sin(thA / 2)), (R, 0)).close())
crescent = prof.revolve(360.0, (0, 0, 0), (1, 0, 0))
half = math.radians(D["span"] / 2.0)
big = 3 * R
pts = [(0.0, 0.0)] + [(big * math.cos(-half + 2 * half * i / 12), big * math.sin(-half + 2 * half * i / 12))
                      for i in range(13)]
band = cq.Workplane("XY").polyline(pts).close().extrude(D["height"] / 2, both=True)
aug = crescent.intersect(band)
for s in (-1, 1):
    a = math.radians(s * D["hole_az"])
    u = np.array([math.cos(a), math.sin(a), 0.0])
    aug = aug.cut(medlib.wp(medlib.cyl_between(u * (R - 3), u * (R + e + 4), D["hole_d"] / 2)))
part = Part(
    slug=SLUG, name="LimaCorporate ArTT acetabular augment, 58 mm diameter, 15 mm eccentricity (3D-printed "
                    "Ti-6Al-4V, K251718)",
    catalog_id=SLUG, material="Ti-6Al-4V",
    process="powder bed fusion (S1: 3D printed Ti-6Al-4V; EBM is Lima's usual process but is not stated)",
    grade="B",
    grade_reason="the diameter and eccentricity are the stated size-matrix values (S1), which fix the crescent's "
                 "curvature and greatest thickness; the band's height and arc and the screw holes are plausible",
    sources=S, dims=d,
    plausible=["eccentricity read as the offset of two equal spheres (the augment's greatest thickness)",
               "30 mm band height and 120 deg arc", "two 6.5 mm screw holes",
               "the porous bone face is drawn solid (no pore or porosity values in S1)"],
    pins_down=["nine diameters 50-66 mm and eccentricities 10/15/20 mm (S1)", "Ti-6Al-4V, 3D printed (S1)",
               "cemented to the cup, screwed to bone with 4 and 6.5 mm screws (S1)"],
    still_guessed=["the augment's outline (height, arc, end shape)", "screw-hole count and positions",
                   "the porous structure", "the buttress shapes (not modeled)", "the printing process (EBM likely)"],
    min_wall=2.0, min_hole=6.9, section_axis="z",
    method="The augment is the region inside the bone-side sphere (58 mm, offset 15 mm) and outside the cup's 58 mm "
           "sphere, made by revolving that crescent's profile about the offset axis, intersected with a 120 deg, 30 mm "
           "tall band, with two radial screw holes (plain CadQuery).",
    print_note="The augment does not fit FT-1 at full size (about 30 x 58 x 30 mm). Print an 11 mm slab through its "
               "middle (the whole crescent with both screw holes, about 58 x 30 mm) at full size on T3.",
    section_suggestion="an 11 mm slab through the augment's middle (crescent and both screw holes) fits T3 at full "
                       "size",
    role="Fills a segmental acetabular defect in revision hip surgery in place of structural allograft: screwed to "
         "the pelvis, it gives the EMPOWR cup a rim of support, and the cup is cemented to its concave face.",
    view=(1, -1, 0.8),
)
medlib.finish_implant(part, aug, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
