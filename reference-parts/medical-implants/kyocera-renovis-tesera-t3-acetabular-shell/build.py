"""Kyocera (Renovis) Tesera Trabecular Technology (T3) acetabular shell, 54 mm cluster-hole (Ti-6Al-4V ELI, EBM:
implant and porous structure built together; FDA 510(k) K132312, K200328, K201660).
Reconstruction for issue 579 (grade B). The 54 mm cluster-hole shell is a stated catalog size (GUDID, S3 and S4), and
the outer diameter fixes the hemispherical envelope. The wall and porous-layer thicknesses are not published (S1 says
only that both are thicker than on the A400 shell), so they are estimates, as are the three-hole cluster, the apical
hole, the liner taper band and the snap-lock groove. The porous layer is drawn solid: no lattice numbers are published.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "EBM Ti-6Al-4V ELI (F3001), shell and porous structure built together and thicker than the A400's; no-hole and cluster-hole shells 44-66 mm; snap-lock liners",
    "S2": "Kyocera clearance pairing the shell with the Initia stem (context)",
    "S3": "Initia T3 hemispherical shells, no-hole, cluster-hole and multi-hole, 40-66 mm in 2 mm steps",
}, extra=(refpart.Source("S4", "GUDID record: T3 Acetabular Hemispherical Shell, Cluster Hole, 54mm (Tesera; also listed as Initia T3)", "US FDA (GUDID, via openFDA)", "2026-12",
                         "https://api.fda.gov/device/udi.json?search=company_name:%22Kyocera%22+AND+device_description:%22Cluster%22", "US-gov public record",
                         "the 54 mm cluster-hole shell as a catalog size; the record lists no other dimension"),))
d = {
    "od": Dim(54.0, "S4 (stated: 54 mm cluster-hole shell), inside S1's 44-66 mm range", "+-0.1"),
    "wall": Dim(5.0, "est.: overall wall; S1 says the dense substrate and the porous layer are both thicker than the A400's", "+-1"),
    "porous_layer": Dim(1.5, "est.: porous layer depth (recorded only; drawn solid)", "+-0.5"),
    "n_holes": Dim(3, "est.: a cluster of three screw holes, typical of cluster-hole shells (S1 names the configuration, not the count)", "+-1", unit="count"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm bone screws", "+-0.3"),
    "apex_hole_d": Dim(6.0, "est.: threaded apical hole for the impactor", "+-1.5"),
    "rim_band": Dim(4.5, "est.: liner seat band at the rim", "+-2"),
    "rim_taper": Dim(9.0, "est.: seat taper half-angle", "+-3", unit="deg"),
    "groove_depth": Dim(0.8, "est.: radial depth of the snap-lock groove for the liner (S1 states a snap lock, not its form)", "+-0.4"),
    "groove_h": Dim(1.5, "est.: groove height", "+-0.5"),
    "n_scallops": Dim(8, "est.: anti-rotation scallops for the liner", "+-4", unit="count"),
}
D = {k: float(v.value) for k, v in d.items()}
shell = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
# snap-lock groove just below the seat band
gz = D["rim_band"] + 1.0
shell = shell.cut(cq.Workplane("XY").circle(Ri + D["groove_depth"]).extrude(D["groove_h"]).translate((0, 0, -gz - D["groove_h"])))


def unit(pol, az):
    p, a = math.radians(pol), math.radians(az)
    return np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])


# a triangle of three holes in one quadrant: two 28 deg from the pole, one 52 deg from it between them (est.)
HOLES = [(28.0, 135.0 - 42.0), (28.0, 135.0 + 42.0), (52.0, 135.0)]
assert len(HOLES) == int(D["n_holes"])
us = [unit(p, a) for p, a in HOLES]
alpha = math.asin(D["hole_d"] / 2.0 / Ri)
GAP = min(Ri * (math.acos(float(np.clip(us[i] @ us[j], -1, 1))) - 2 * alpha) for i in range(3) for j in range(i + 1, 3))
assert GAP >= 1.5, GAP
for u in us:
    shell = shell.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))

part = Part(
    slug=SLUG,
    name="Kyocera (Renovis) Tesera T3 acetabular shell, 54 mm cluster-hole (EBM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="EBM (shell and porous structure built together)", grade="B",
    grade_reason="the 54 mm outer diameter is a stated catalog size (S3, S4), which fixes the hemispherical envelope; the wall, porous layer, holes and liner lock are estimates",
    sources=S, dims=d,
    plausible=[f"5 mm wall with a 1.5 mm porous layer (drawn solid)", f"three cluster holes, at least {GAP:.1f} mm of metal between them at the inner surface",
               "apical hole", "liner seat band, snap-lock groove and eight scallops"],
    pins_down=["54 mm outer diameter (S4)", "cluster-hole configuration (S1, S4)", "EBM Ti-6Al-4V ELI, shell and porous layer built together (S1)"],
    still_guessed=["wall and porous-layer thickness", "hole count and positions", "the liner lock geometry", "lattice pore size and porosity"],
    min_wall=1.5, min_hole=None, section_axis="y",
    method="medlib.acetabular_shell from the stated 54 mm OD and an estimated 5 mm wall, with the apical hole, a tapered seat band and scallops; a snap-lock groove cut as a thin disk just below the band; three radial cluster holes, spaced so neighbors keep at least 1.5 mm of metal at the inner surface (the build checks it).",
    print_note="{fit} Worth printing at full size: the polar cap with the apical hole and the cluster holes, cut flat and laid rim side down.",
    section_suggestion="the polar cap inside a 35.8 mm circle (about 14 mm tall, with the apical hole and parts of the cluster holes) fits D40 at full size",
    role="The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous outer layer and optional screws, and carries the snap-locked polyethylene liner the femoral head turns in.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shell, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
