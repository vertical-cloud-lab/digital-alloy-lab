"""NextStep Arthropedix (Theken) iNSitu Total Hip System acetabular cup, Size 54, Holed (additively manufactured
titanium alloy, FDA 510(k) K161184, 2016-10-14; multi-holed cups added in K191936).
Reconstruction for issue 579, grade B: the outer diameter of the modeled size (54 mm, 10-32-0054) is stated in its
GUDID record (S4); the holed family has three holes (S3). The wall, hole positions, apical hole and liner seat are
estimates; the porous structured surface is drawn solid (no lattice numbers are published).
Run with the CadQuery env: python ../_lib/runbuild.py <slug>
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "additively manufactured cups with porous structured surface, screw-hole and apical hole covers",
    "S2": "cups additively manufactured from Ti",
    "S3": "cup families: solid, 3-holed and multi-holed",
    "S4": "54 mm outer diameter of 10-32-0054 (holed series 46-68 mm)",
})
d = {
    "od": Dim(54.0, "S4 GUDID 10-32-0054 (stated: Outer Diameter 54 Millimeter; Acetabular Cup, Size 54, Holed)", "exact"),
    "n_holes": Dim(3, "S3 (stated: the holed family is 3-holed)", "exact", unit="count"),
    "wall": Dim(5.0, "est.: comparable additive shells measure 5-6.4 mm overall (Trident II 4.96 mm, Delta TT 5.97 mm)", "+-1"),
    "hole_polar": Dim(38.0, "est.: polar angle of the three holes from the pole; layout not published", "+-10", unit="deg"),
    "hole_spread": Dim(40.0, "est.: azimuth between neighboring holes, grouped in the superior dome", "+-20", unit="deg"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm bone screws (S1 names acetabular bone screws)", "+-0.5"),
    "apex_hole_d": Dim(6.0, "est.: apical hole with a cover (S1 names apical hole covers); size not stated", "+-1.5"),
    "rim_band": Dim(5.0, "est.: polyethylene liner seat at the rim", "+-2"),
    "rim_taper": Dim(9.0, "est.: liner seat half-angle", "+-3", unit="deg"),
    "n_scallops": Dim(12, "est.: anti-rotation scallops for the polyethylene liner", "+-4", unit="count"),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]


def unit(pol, az):
    p, a = math.radians(pol), math.radians(az)
    return np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])


def min_gap(holes, r_in, hole_d):
    """Smallest metal (mm) between two radial holes, measured along the inner surface (where it is narrowest)."""
    us = [unit(p, a) for p, a in holes]
    alpha = math.asin(hole_d / 2.0 / r_in)
    return min(r_in * (math.acos(max(-1.0, min(1.0, float(us[i] @ us[j])))) - 2 * alpha)
               for i in range(len(us)) for j in range(i + 1, len(us)))


shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
HOLES = [(D["hole_polar"], 90.0 + (k - 1) * D["hole_spread"]) for k in range(int(D["n_holes"]))]  # (polar, azimuth) deg, est.
GAP = min_gap(HOLES, Ri, D["hole_d"])
assert GAP >= 1.5, GAP
for pol, az in HOLES:
    u = unit(pol, az)
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))

part = Part(
    slug=SLUG,
    name="NextStep Arthropedix iNSitu acetabular cup 10-32-0054, 54 mm, 3-holed (AM titanium alloy, K161184)",
    catalog_id=SLUG, material="titanium alloy (Ti-6Al-4V assumed)", process="additive manufacturing (the summaries name no machine or energy source)", grade="B",
    grade_reason="the outer diameter of the modeled size (54 mm) is stated in its GUDID record (S4) and the holed family has three holes (S3); the wall, hole positions, liner seat and porous structure are estimates",
    sources=S, dims=d,
    plausible=["5 mm wall", f"three screw holes grouped in the superior dome, at least {GAP:.1f} mm of metal between neighbors at the inner surface",
               "an apical hole (it takes a cover)", "liner seat band and anti-rotation scallops", "porous structured surface drawn solid in the envelope"],
    pins_down=["OD 54 mm (S4 GUDID 10-32-0054)", "three holes in the holed family (S3)", "additively manufactured titanium (S1, S2)"],
    still_guessed=["wall and porous-layer thickness", "hole positions", "apical hole size, liner seat and scallops", "the exact titanium alloy grade (the summaries say titanium alloy)"],
    min_wall=1.0, min_hole=6.0, section_axis="y",
    method="Hemispherical shell at the 54 mm OD stated for 10-32-0054 (S4) with an estimated 5 mm wall (medlib.acetabular_shell), an apical hole, a liner seat band with 12 scallops, and the three screw holes of the holed family (S3) at 38 deg from the pole, 40 deg apart in azimuth; the build checks that the holes keep at least 1.5 mm of metal between them.",
    print_note="{fit} Print the full-size polar cap in `print/` (`pole-cap-36mm.stl`) on D40: it carries the apical hole and the three screw holes, and shows the dome's curvature at the stated 54 mm size; the porous structure is not published, so no lattice coupon is given.",
    section_suggestion="the polar cap inside a 35.7 mm circle, 14.8 mm tall, fits D40 at full size",
    role="The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous structured surface and optional screws, and carries the vitamin E polyethylene liner that the femoral head articulates in.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
