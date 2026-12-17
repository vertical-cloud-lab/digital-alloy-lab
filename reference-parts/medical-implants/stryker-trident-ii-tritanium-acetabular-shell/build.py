"""Stryker Trident II Tritanium acetabular shell (Ti-6Al-4V ELI, laser powder bed fusion, FDA 510(k) K161569).
Reconstruction for issue 579 (grade B): the 54 mm Clusterhole shell, whose overall wall, dense wall and porous-layer
thickness are stated in two micro-CT papers (S2, S3); screw-hole positions, the apical hole and the liner seat are
plausible. The porous Tritanium layer is represented by a stochastic (Voronoi) unit cell solved to S2's porosity and
pore size. Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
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
    "S1": "material (Ti-6Al-4V ELI), 6.5 mm screws, laser rapid manufacturing (AM) of the shell",
    "S2": "54 mm shell: dense wall 3.8 mm, porous layer 1.12 mm; lattice medians (pore 0.36 mm, strut 0.36 mm, porosity 53.5 %)",
    "S3": "54 mm shell: overall wall 4.955 mm (Table 2), five screw holes, lattice 1.04 mm; pore 521 um, strut 421 um, porosity 63 %",
    "S4": "Clusterhole pattern; Tritanium pore and porosity marketing values",
})
d = {
    "od": Dim(54.0, "S3 (stated, the 54 mm cup measured); S2 lists 54 mm as a nominal size", "+-0.1"),
    "wall": Dim(4.955, "S3 Table 2, overall wall (dense + porous)", "+-0.1"),
    "dense_wall": Dim(3.8, "S2, median dense wall of the 54 mm shell; S3 gives 3.97 mm", "+-0.2"),
    "porous_layer": Dim(1.12, "S2, median porous layer of the 54 mm shell; S3 gives 1.04 mm", "+-0.15"),
    "n_holes": Dim(5, "S3 (stated: five screw holes on the 54 mm Clusterhole cup)", "exact", unit="count"),
    "hole_d": Dim(6.9, "est.: clearance for S1's 6.5 mm screws", "+-0.3"),
    "hole_polar_in": Dim(30.0, "est.: Clusterhole holes sit in one quadrant; a row of three about 30 deg from the pole; S4 "
                               "names the pattern but positions are not published", "+-10", unit="deg"),
    "hole_polar_out": Dim(55.0, "est.: a row of two about 55 deg from the pole, between the inner three", "+-10", unit="deg"),
    "hole_spread": Dim(50.0, "est.: azimuth step between neighbors in a row, which leaves about 2.4 mm of metal between "
                             "the inner three at the inner surface", "+-8", unit="deg"),
    "apex_hole_d": Dim(6.0, "est.: threaded apical hole for the impactor, typical of the shell family", "+-1.5"),
    "rim_band": Dim(5.0, "est.: liner seat (taper and locking band) at the rim", "+-2"),
    "rim_taper": Dim(9.0, "est.: liner taper half-angle", "+-3", unit="deg"),
    "n_scallops": Dim(12, "est.: anti-rotation scallops for the polyethylene insert", "+-4", unit="count"),
}
D = {k: float(v.value) for k, v in d.items()}
shell = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]


def min_gap(holes, r_in, hole_d):
    """Smallest metal (mm) between two radial holes, measured along the inner surface (where it is narrowest)."""
    us = [np.array([math.sin(math.radians(p)) * math.cos(math.radians(a)), math.sin(math.radians(p)) * math.sin(math.radians(a)),
                    -math.cos(math.radians(p))]) for p, a in holes]
    alpha = math.asin(hole_d / 2.0 / r_in)  # angular radius of a hole at the inner surface
    return min(r_in * (math.acos(max(-1.0, min(1.0, float(us[i] @ us[j])))) - 2 * alpha)
               for i in range(len(us)) for j in range(i + 1, len(us)))


# five radial holes in one cluster centered on azimuth 135 deg (est.): three in a row near the pole, two below them
st = D["hole_spread"]
HOLES = ([(D["hole_polar_in"], 135.0 + k * st) for k in (-1, 0, 1)] +
         [(D["hole_polar_out"], 135.0 + k * st / 2) for k in (-1, 1)])
assert len(HOLES) == int(D["n_holes"])
GAP = min_gap(HOLES, Ri, D["hole_d"])
assert GAP >= 1.5, GAP
for pol, az in HOLES:
    u = np.array([math.sin(math.radians(pol)) * math.cos(math.radians(az)), math.sin(math.radians(pol)) * math.sin(math.radians(az)),
                  -math.cos(math.radians(pol))])
    shell = shell.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))
lat = medlib.Lattice(
    "voronoi",
    {"pore_um": (360, "S2, median pore size of the 54 mm shell (S3: 521 um; S4: about 434 um)"),
     "porosity_pct": (53.5, "S2, median porosity of the 54 mm shell (S3: 63 %; S4: about 60 %)"),
     "strut_um": (360, "S2, median strut size (S3: 421 um); not used in the solve, compared below"),
     "porous_layer_mm": (1.12, "S2")},
    "Tritanium is a randomized (stochastic) open-cell structure (S2, S3); a periodic Voronoi foam stands in for it",
    coupon={"shape": "cylinder", "dia": 10.0, "height": round(D["dense_wall"] + D["porous_layer"], 2), "base": D["dense_wall"]},
)
part = Part(
    slug=SLUG,
    name="Stryker Trident II Tritanium acetabular shell, 54 mm Clusterhole (LPBF Ti-6Al-4V ELI, K161569)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="LPBF (Stryker's laser rapid manufacturing)", grade="B",
    grade_reason="the outer diameter and the overall, dense and porous wall thicknesses are stated (S2, S3); hole "
                 "positions, the apical hole and the liner seat are plausible",
    sources=S, dims=d,
    plausible=["screw-hole positions (one cluster: three holes 30 deg from the pole and two 55 deg from it, at least 2.4 mm of metal between neighbors at the inner surface)", "apical hole", "liner taper band and 12 "
               "anti-rotation scallops", "the porous layer is drawn as solid in the envelope; see the lattice section"],
    pins_down=["54 mm OD and 4.96 mm overall wall (S3)", "3.8 mm dense wall under a 1.1 mm porous layer (S2)",
               "five screw holes (S3)"],
    still_guessed=["the liner locking geometry", "hole positions and the exact apical feature"],
    min_wall=0.36, min_hole=0.36, section_axis="y",
    method="Hemispherical shell from the stated 54 mm OD and 4.955 mm overall wall (S3). The dense/porous split "
           "(3.8 + 1.12 mm, S2) is recorded for the lattice coupon. Holes are radial cylinders; positions are estimates, "
           "spaced so that neighbors keep at least 1.5 mm of metal between them at the inner surface (the build checks it).",
    print_note="The shell does not fit FT-1 at full size. Print the polar cap as a full-size section "
               "(`print/pole-cap-36mm.stl`: the dome inside a 35.8 mm circle, 15 mm tall, with the apical hole) and the "
               "lattice coupon (`print/lattice-coupon.stl`: the 1.1 mm Voronoi layer on a 3.8 mm dense disc, the cup's "
               "wall at full scale).",
    section_suggestion="the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size",
    role="The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone "
         "ingrowth into its porous Tritanium surface and optional screws, and carries the polyethylene or ceramic "
         "liner that the femoral head articulates in.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shell, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
