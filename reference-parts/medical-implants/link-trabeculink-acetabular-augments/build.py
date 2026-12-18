"""LINK TrabecuLink acetabular augment for the MobileLink cup, typical size 54 mm x 15 mm (additively manufactured Ti6Al4V,
FDA 510(k) K241636, 2024-11-08).
Reconstruction for issue 579, grade D: S1 says the augments are wedge-shaped, conform to the shell and are printed with a
porous bone face, but no dimension is stated. GUDID lists catalog numbers 185-044/10 to 185-074/15 without sizes (S2);
the 54 mm shell diameter and 15 mm thickness are read from number 185-054/15, which is an assumption. Plausible: a segment
of a thick hemispherical shell whose concave face sits on the 54 mm shell, with radial screw holes. The porous structure
is drawn solid.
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
    "S1": "additively manufactured Ti6Al4V, wedge-shaped, conforms to the shell, porous bone face",
    "S2": "catalog numbers 185-044/10 to 185-074/15 (no sizes); '3D-printed'",
})
d = {
    "shell_d": Dim(54.0, "est.: read from catalog number 185-054/15 (S2) as the shell diameter; not stated", "+-10"),
    "thickness": Dim(15.0, "est.: read from catalog number 185-054/15 (S2) as the thickness; not stated", "+-5"),
    "arc_span": Dim(100.0, "est.: arc of a typical acetabular augment", "+-30", unit="deg"),
    "polar_min": Dim(25.0, "est.: the augment stops short of the dome's pole", "+-10", unit="deg"),
    "n_holes": Dim(3, "est.: screw holes through the thickness (count not stated)", "+-1", unit="count"),
    "hole_d": Dim(7.0, "est.: clearance for the 6.5 mm MobileLink screws (S1 also allows 4.5 mm screws)", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}

Ri = D["shell_d"] / 2.0
Ro = Ri + D["thickness"]
# a thick hemispherical shell, opening up at z = 0 (the rim plane of the mating shell), dome down
body = cq.Workplane("XY").sphere(Ro).cut(cq.Workplane("XY").sphere(Ri))
body = body.intersect(cq.Workplane("XY").box(4 * Ro, 4 * Ro, 2 * Ro, centered=(True, True, False)).translate((0, 0, -2 * Ro)))
half = math.radians(D["arc_span"] / 2.0)
Lw = 3 * Ro
pts = [(0.0, 0.0)] + [(Lw * math.cos(-half + 2 * half * i / 12), Lw * math.sin(-half + 2 * half * i / 12)) for i in range(13)]
body = body.intersect(cq.Workplane("XY").polyline(pts).close().extrude(2 * Ro, both=True))
h = 2 * Ro
cone = cq.Solid.makeCone(0.0, h * math.tan(math.radians(D["polar_min"])), h, cq.Vector(0, 0, 0), cq.Vector(0, 0, -1))
body = body.cut(medlib.wp(cone))
HOLES = [(52.0, -25.0), (52.0, 25.0), (74.0, 0.0)]
for pol, az in HOLES[: int(D["n_holes"])]:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    body = body.cut(medlib.wp(medlib.cyl_between(u * (Ri - 2), u * (Ro + 2), D["hole_d"] / 2)))

part = Part(
    slug=SLUG,
    name="LINK TrabecuLink acetabular augment, typical 54 x 15 mm (AM Ti6Al4V, K241636)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (method not stated)", grade="D",
    grade_reason="no dimension is stated; the 54 mm shell diameter and 15 mm thickness are read from a GUDID catalog "
                 "number (S2), and the arc span, height and holes are estimates",
    sources=S, dims=d,
    plausible=["a thick hemispherical-shell segment spanning 100 deg, from the rim plane to 25 deg off the pole",
               "three radial screw holes", "drawn solid: the real augment has a porous TrabecuLink bone face (S1)"],
    pins_down=["wedge-shaped, conforming to the shell (S1)", "additively manufactured Ti6Al4V (S1, S2)"],
    still_guessed=["every dimension", "the reading of the catalog numbers as diameter and thickness",
                   "hole count and positions", "which faces are porous"],
    min_wall=1.0, min_hole=7.0, section_axis="y",
    method="A thick spherical shell (inner radius 27 mm, 15 mm thick, both read from a catalog number) cut to a 100 deg arc "
           "below the rim plane, with the region near the pole removed, and three radial screw holes.",
    print_note="{fit} Print the full-size lower 10.9 mm slab in `print/` on T3: it shows the curved seat and the screw "
               "holes. No lattice is published for TrabecuLink augments, so no coupon is given.",
    section_suggestion="the lower 10.9 mm of the augment, cut flat, fits T3 at full size",
    role="Fills a segmental acetabular defect in revision hip surgery: its porous face is pressed against bone for "
         "ingrowth and the MobileLink shell seats against its concave face.",
    view=(-1.2, -0.9, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
