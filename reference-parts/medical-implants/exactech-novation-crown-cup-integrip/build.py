"""Exactech Novation Crown Cup with InteGrip (additive titanium alloy, FDA 510(k) K102975).
Reconstruction for issue 579 (grade D): no dimensions or lattice numbers are published; the envelope is a typical 54 mm
cluster-hole shell. No lattice is modeled because no pore or porosity value exists for it.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'additive titanium alloy (ISO 5832-3), cluster-hole shell',
 'S2': "Lima's summary says its EBM technique equals this device's",
 'S3': 'cross-reference'})
d = {
    'od': Dim(54.0, 'est.: typical mid size; no Novation Crown Cup dimensions are in S1-S3', '+-8'),
    'wall': Dim(5.0, 'est.: comparable additive shells measure 5-6.4 mm overall', '+-1'),
    'n_holes': Dim(5, 'est.: cluster-hole shell, five holes in one quadrant', '+-2', unit='count'),
    'hole_d': Dim(6.9, 'est.: clearance for 6.5 mm bone screws', '+-0.3'),
    'apex_hole_d': Dim(6.0, 'est.: apical hole for the introducer, typical of the cup family', '+-1.5'),
    'rim_band': Dim(5.0, 'est.: liner taper seat at the rim', '+-2'),
    'rim_taper': Dim(9.0, 'est.: liner taper half-angle', '+-3', unit='deg'),
    'n_scallops': Dim(12, 'est.: anti-rotation scallops for the liner', '+-4', unit='count'),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
HOLES = [(38, 110), (38, 138), (38, 166), (38, 194), (38, 222)]  # (polar deg from the pole, azimuth deg), est.
for pol, az in HOLES:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))
lat = None
part = Part(
    slug=SLUG,
    name='Exactech Novation Crown Cup with InteGrip, 54 mm cluster-hole shell (additive titanium, K102975)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='powder bed fusion (AM; S2 implies EBM)', grade='D',
    grade_reason='no dimensions are published; typical shell of the class',
    sources=S, dims=d,
    plausible=['54 mm OD, 5 mm wall, five cluster holes', 'liner taper band and scallops'],
    pins_down=['additive titanium alloy, cluster-hole design (S1)'],
    still_guessed=['every dimension', 'porous structure'],
    min_wall=1.0, min_hole=1.0, section_axis='y',
    method='Typical hemispherical shell (estimates); porous exterior drawn solid.',
    print_note='The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`).',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.',
    view=(1, -1, 0.9),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
