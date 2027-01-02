"""Exactech Novation Crown Cup with InteGrip (additive titanium alloy, FDA 510(k) K102975).
Reconstruction for issue 579, grade B: the modeled size's outer diameter (54 mm, size group 2) is stated in its GUDID
record (S4, 186-01-54, filed under this device's 510(k) K102975); the wall, hole cluster, rim and liner taper are
estimates. No lattice is modeled because no pore or porosity value exists for it.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'additive titanium alloy (ISO 5832-3), cluster-hole shell',
 'S2': "Lima's summary says its EBM technique equals this device's",
 'S3': 'cross-reference'}, extra=(
    Source("S4", "GUDID record 186-01-54: Novation, Group 2; Outer Diameter=54 Millimeter", "US FDA (GUDID, via openFDA)", "2026-12",
           "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22186-01-54%22",
           "US-gov public record", "outer diameter of the modeled size (54 mm, size group 2); filed under K102975, the 510(k) of the Novation Crown Cup with InteGrip cluster-hole shell (the series 186-01-48 to 186-01-68 runs 48-68 mm)"),
))
d = {
    'od': Dim(54.0, 'S4 GUDID 186-01-54 (stated: Outer Diameter=54 Millimeter, Group 2)', 'exact'),
    'wall': Dim(5.0, 'est.: comparable additive shells measure 5-6.4 mm overall', '+-1'),
    'n_holes': Dim(5, 'est.: cluster-hole shell, five holes on the superior side', '+-2', unit='count'),
    'hole_polar': Dim(45.0, 'est.: the cluster sits on one arc 45 deg from the pole; layout not published', '+-10', unit='deg'),
    'hole_step': Dim(36.0, 'est.: azimuth step between neighboring holes, which leaves about 2.7 mm of metal between them at the inner surface', '+-6', unit='deg'),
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


shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
# (polar deg from the pole, azimuth deg), est.: one arc of five holes centered on azimuth 166 deg (superior-posterior)
HOLES = [(D['hole_polar'], 166.0 + (k - 2) * D['hole_step']) for k in range(int(D['n_holes']))]
GAP = min_gap(HOLES, Ri, D['hole_d'])
assert GAP >= 1.5, GAP
for pol, az in HOLES:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))
lat = None
part = Part(
    slug=SLUG,
    name='Exactech Novation Crown Cup with InteGrip 186-01-54, 54 mm cluster-hole shell, size group 2 (additive titanium, K102975)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='powder bed fusion (AM; S2 implies EBM)', grade='B',
    grade_reason='the outer diameter of the modeled size (54 mm) is stated in its GUDID record (S4, 186-01-54); the wall, hole cluster, rim and liner taper are estimates for the class',
    sources=S, dims=d,
    plausible=['5 mm wall', 'five cluster holes on one arc, 36 deg apart, with about 2.7 mm of metal between neighbors at the inner surface', 'liner taper band and scallops'],
    pins_down=['OD 54 mm (S4 GUDID 186-01-54: Outer Diameter=54 Millimeter, Group 2)', 'additive titanium alloy, cluster-hole design (S1)'],
    still_guessed=['wall, rim band and liner taper', 'hole count and positions of the cluster', 'porous structure'],
    min_wall=1.0, min_hole=1.0, section_axis='y',
    method='Hemispherical shell at the 54 mm OD stated for 186-01-54 (S4); wall, rim and holes are estimates for the class, and the porous exterior is drawn solid. Five radial holes on one arc 45 deg from the pole, 36 deg apart; the build checks that neighbors keep at least 1.5 mm of metal between them at the inner surface.',
    print_note='The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`).',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.',
    view=(1, -1, 0.9),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
