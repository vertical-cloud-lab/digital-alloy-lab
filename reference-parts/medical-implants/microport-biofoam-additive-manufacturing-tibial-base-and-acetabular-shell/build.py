"""MicroPort BIOFOAM additive manufacturing: DYNASTY BIOFOAM acetabular shell (FDA 510(k) K170288).
Reconstruction for issue 579, grade B: the row covers the ADVANCE and EVOLUTION BIOFOAM tibial bases and the DYNASTY
BIOFOAM acetabular shells. The tibial bases' GUDID records give only a size number ("SIZE 3"), while the DYNASTY BF
shell records state the outer diameter, so the shell is drawn: DBFPGE54, a 54 mm primary shell, group E (S2). The wall,
holes, rim and porous layer are estimates. The record lists no 510(k), so it does not say whether this catalog number
is made by the additive BIOFOAM process (K170288, S1, moved existing BIOFOAM devices to additive manufacturing).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'process change to additive manufacturing for BIOFOAM devices, including the DYNASTY BIOFOAM shell'}, extra=(
    Source("S2", "GUDID record DBFPGE54: DYNASTY BF SHELL PRIMARY 54MM GROUP E", "US FDA (GUDID, via openFDA)", "2026-12",
           "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22DBFPGE54%22",
           "US-gov public record", "outer diameter of the drawn shell (Outer Diameter=54 Millimeter; primary shell, group E); the DYNASTY BF shells are listed 46-68 mm (primary) and 46-76 mm (revision). The record lists no 510(k), so it does not say whether the shell is made by the additive process"),
))
d = {
    'od': Dim(54.0, 'S2 GUDID DBFPGE54 (stated: 54MM, Outer Diameter=54 Millimeter, group E)', 'exact'),
    'wall': Dim(5.0, 'est.: comparable porous shells measure 5-6.4 mm overall (Trident II 4.96 mm, Delta TT 5.97 mm)', '+-1'),
    'n_holes': Dim(3, 'est.: a primary shell with a small superior cluster of screw holes; count not published', '+-2', unit='count'),
    'hole_polar': Dim(40.0, 'est.: the cluster sits 40 deg from the pole; layout not published', '+-10', unit='deg'),
    'hole_step': Dim(40.0, 'est.: azimuth step between neighboring holes, which leaves about 2.8 mm of metal between them at the inner surface', '+-8', unit='deg'),
    'hole_d': Dim(6.9, 'est.: clearance for 6.5 mm bone screws', '+-0.3'),
    'apex_hole_d': Dim(6.0, 'est.: apical hole for the introducer, typical of the cup family', '+-1.5'),
    'rim_band': Dim(5.0, 'est.: liner taper seat at the rim', '+-2'),
    'rim_taper': Dim(9.0, 'est.: liner taper half-angle', '+-3', unit='deg'),
    'n_scallops': Dim(12, 'est.: anti-rotation scallops for the liner', '+-4', unit='count'),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]


def min_gap(holes, r_in, hole_d):
    """Smallest metal (mm) between two radial holes, measured along the inner surface (where it is narrowest)."""
    us = [np.array([math.sin(math.radians(p)) * math.cos(math.radians(a)), math.sin(math.radians(p)) * math.sin(math.radians(a)),
                    -math.cos(math.radians(p))]) for p, a in holes]
    alpha = math.asin(hole_d / 2.0 / r_in)  # angular radius of a hole at the inner surface
    return min(r_in * (math.acos(max(-1.0, min(1.0, float(us[i] @ us[j])))) - 2 * alpha)
               for i in range(len(us)) for j in range(i + 1, len(us)))


n = int(D["n_holes"])
HOLES = [(D["hole_polar"], 90.0 + (k - (n - 1) / 2) * D["hole_step"]) for k in range(n)]
GAP = min_gap(HOLES, Ri, D["hole_d"])
assert GAP >= 1.5, GAP
shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=n, hole_d=D["hole_d"], hole_polar_deg=D["hole_polar"],
                                hole_az0_deg=90.0, hole_spread_deg=D["hole_step"], apex_hole_d=D["apex_hole_d"],
                                rim_band=D["rim_band"], rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))

part = Part(
    slug=SLUG, name='MicroPort DYNASTY BIOFOAM acetabular shell DBFPGE54, 54 mm primary, group E (BIOFOAM additive manufacturing, K170288)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='additive manufacturing (BIOFOAM; process not detailed)', grade='B',
    grade_reason='the outer diameter of the drawn shell (54 mm) is stated in its GUDID record (S2, DBFPGE54); the wall, holes, rim and porous layer are estimates, and the row\'s tibial bases (not drawn) have only size numbers in GUDID',
    sources=S, dims=d,
    plausible=['5 mm wall', f'three screw holes in a superior cluster, with about {GAP:.1f} mm of metal between neighbors at the inner surface', 'apex hole', 'liner taper band and scallops', 'porous BIOFOAM layer drawn solid in the envelope'],
    pins_down=['OD 54 mm (S2 GUDID DBFPGE54: DYNASTY BF SHELL PRIMARY 54MM GROUP E, Outer Diameter=54 Millimeter)', 'BIOFOAM devices moved to additive manufacturing (S1)'],
    still_guessed=['wall, rim band and liner taper', 'hole count and positions', 'porous layer (no pore size or porosity is sourced)', 'material (not read)', 'whether DBFPGE54 is made by the additive process (its record lists no 510(k))', 'the tibial bases of the row are not drawn'],
    min_wall=1.0, min_hole=1.0, section_axis='y',
    method='Hemispherical shell at the 54 mm OD stated for DYNASTY BF shell DBFPGE54 (S2) (medlib.acetabular_shell), with an estimated 5 mm wall, three radial screw holes 40 deg from the pole and 40 deg apart, an apex hole, a liner taper band and twelve scallops; the build checks that neighboring holes keep at least 1.5 mm of metal between them at the inner surface. The row\'s ADVANCE and EVOLUTION tibial bases are not drawn: their GUDID records give only size numbers.',
    print_note='{fit} Print a full-size section of the polar cap; the apex hole, the screw holes and the liner taper seat are the features to check.',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous BIOFOAM surface and optional screws, and carries the liner that the femoral head articulates in.',
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
