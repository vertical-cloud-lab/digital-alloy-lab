"""Globus Medical ONVOY 3D Acetabular Shell, Cluster Hole, 54 mm (titanium alloy powder per ASTM F3001, FDA 510(k)
K243456, 2025-06-06).
Reconstruction for issue 579, grade B: the outer diameter of the modeled size (54 mm, 1235.0454S) is stated in its GUDID
record (S2); the series runs 42-74 mm in 2 mm steps. The wall, the three-hole cluster, the apical hole and the liner
seat are estimates; the porous outer structure is drawn solid (no lattice numbers are published).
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
    "S1": "additively manufactured from titanium alloy powder per ASTM F3001; cluster-hole design; takes polyethylene and CoCr dual mobility liners",
    "S2": "54 mm outer diameter of 1235.0454S (series 42-74 mm)",
})
d = {
    "od": Dim(54.0, "S2 GUDID 1235.0454S (stated: ONVOY 3D Acetabular Shell, Cluster Hole, 54mm)", "exact"),
    "wall": Dim(5.0, "est.: comparable additive shells measure 5-6.4 mm overall (Trident II 4.96 mm, Delta TT 5.97 mm)", "+-1"),
    "n_holes": Dim(3, "est.: a cluster of three screw holes in the dome (S1 says cluster-hole; count not stated)", "+-1", unit="count"),
    "hole_polar_top": Dim(24.0, "est.: the cluster's upper hole, near the pole; layout not published", "+-8", unit="deg"),
    "hole_polar_low": Dim(46.0, "est.: the cluster's two lower holes, flanking the upper one", "+-8", unit="deg"),
    "hole_az_spread": Dim(26.0, "est.: azimuth of each lower hole either side of the cluster's center line", "+-8", unit="deg"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm bone screws", "+-0.3"),
    "apex_hole_d": Dim(6.0, "est.: apical threaded hole for the inserter, typical of the cup family", "+-1.5"),
    "rim_band": Dim(5.0, "est.: liner taper seat at the rim (S1 names polyethylene and CoCr dual mobility liners)", "+-2"),
    "rim_taper": Dim(9.0, "est.: liner taper half-angle", "+-3", unit="deg"),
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
# (polar deg from the pole, azimuth deg), est.: one hole near the pole and two below it, all in one quadrant (the cluster)
HOLES = [(D["hole_polar_top"], 90.0), (D["hole_polar_low"], 90.0 - D["hole_az_spread"]), (D["hole_polar_low"], 90.0 + D["hole_az_spread"])]
GAP = min_gap(HOLES, Ri, D["hole_d"])
assert GAP >= 1.5, GAP
for pol, az in HOLES:
    u = unit(pol, az)
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))

part = Part(
    slug=SLUG,
    name="Globus Medical ONVOY 3D acetabular shell 1235.0454S, 54 mm, cluster hole (AM titanium alloy, K243456)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM per ASTM F3001; the summary names no machine)", grade="B",
    grade_reason="the outer diameter of the modeled size (54 mm) is stated in its GUDID record (S2); the wall, the hole cluster, the liner seat and the porous structure are estimates",
    sources=S, dims=d,
    plausible=["5 mm wall", f"three screw holes clustered in one quadrant of the dome, at least {GAP:.1f} mm of metal between neighbors at the inner surface",
               "an apical inserter hole", "liner taper band and anti-rotation scallops", "porous outer structure drawn solid in the envelope"],
    pins_down=["OD 54 mm (S2 GUDID 1235.0454S)", "additive titanium alloy per ASTM F3001 (S1)", "cluster-hole design (S1)"],
    still_guessed=["wall and porous-layer thickness", "hole count and positions within the cluster", "apical hole, liner taper and scallops"],
    min_wall=1.0, min_hole=6.0, section_axis="y",
    method="Hemispherical shell at the 54 mm OD stated for 1235.0454S (S2) with an estimated 5 mm wall (medlib.acetabular_shell), an apical hole, a liner taper band with 12 scallops, and three radial screw holes clustered in one quadrant (one at 24 deg from the pole, two at 46 deg, 26 deg either side); the build checks that the holes keep at least 1.5 mm of metal between them.",
    print_note="{fit} Print the full-size polar cap in `print/` (`pole-cap-36mm.stl`) on D40: it carries the apical hole, the upper hole of the screw cluster and parts of the two lower ones, and shows the dome's curvature at the stated 54 mm size; the porous structure is not published, so no lattice coupon is given.",
    section_suggestion="the polar cap inside a 35.7 mm circle, 14.8 mm tall, fits D40 at full size",
    role="The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws through the cluster holes, and carries the polyethylene or dual mobility liner that the femoral head articulates in.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
