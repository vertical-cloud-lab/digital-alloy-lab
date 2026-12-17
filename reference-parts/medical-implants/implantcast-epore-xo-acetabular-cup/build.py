"""implantcast EPORE XO acetabular cup (additive titanium, FDA 510(k) K252451).
Reconstruction for issue 579 (grade D): S1 gives only the size range (42-72 mm) and the three-hole and multi-hole
configurations; the 56 mm size, wall and hole positions are estimates. No lattice numbers are published.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'diameters 42-72 mm, three-hole and multi-hole configurations, additive porous cup'})
d = {
    'od': Dim(56.0, "est.: middle of S1's 42-72 mm range", '+-14'),
    'wall': Dim(5.0, 'est.: comparable additive shells measure 5-6.4 mm overall', '+-1'),
    'n_holes': Dim(3, 'S1 (three-hole configuration; multi-hole also exists)', 'exact', unit='count'),
    'hole_d': Dim(6.9, 'est.: clearance for 6.5 mm bone screws', '+-0.3'),
    'apex_hole_d': Dim(6.0, 'est.: apical hole for the introducer, typical of the cup family', '+-1.5'),
    'rim_band': Dim(5.0, 'est.: liner taper seat at the rim', '+-2'),
    'rim_taper': Dim(9.0, 'est.: liner taper half-angle', '+-3', unit='deg'),
    'n_scallops': Dim(0, 'est.: none modeled', '+-4', unit='count'),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
HOLES = [(35, 50), (35, 90), (35, 130)]  # (polar deg from the pole, azimuth deg), est.
for pol, az in HOLES:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))
lat = None
part = Part(
    slug=SLUG,
    name='implantcast EPORE XO acetabular cup, 56 mm three-hole (additive titanium, K252451)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='powder bed fusion (AM; process not named)', grade='D',
    grade_reason='only the size range and hole configurations are stated (S1)',
    sources=S, dims=d,
    plausible=['56 mm OD (mid-range), 5 mm wall'],
    pins_down=['42-72 mm size range; three-hole and multi-hole variants (S1)'],
    still_guessed=['wall, hole positions, alloy, lattice'],
    min_wall=1.0, min_hole=1.0, section_axis='y',
    method='Typical hemispherical three-hole cup at mid-range size (estimates).',
    print_note='The cup does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`).',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.',
    view=(1, -1, 0.9),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
