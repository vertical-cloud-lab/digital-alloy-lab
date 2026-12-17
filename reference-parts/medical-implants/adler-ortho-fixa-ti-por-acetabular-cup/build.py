"""Adler Ortho Fixa Ti-Por acetabular cup (EBM Ti-6Al-4V).
Reconstruction for issue 579 (grade D): only the porous structure is described (S1: 0.4 mm spikes, 0.7 mm holes,
about 65 % porosity); the cup size, wall and holes are typical estimates.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'EBM Ti6Al4V, 0.4 mm spikes, 0.7 mm holes, 65 % porosity (comparison paper)'})
d = {
    'od': Dim(52.0, 'est.: typical mid size; Ti-Por sizes are not stated in S1', '+-8'),
    'wall': Dim(4.5, 'est.: porous EBM exterior over a solid shell', '+-1.2'),
    'porous_layer': Dim(1.5, 'est.: S1 describes a thick porous exterior without a number', '+-0.7'),
    'spike_h': Dim(0.4, 'S1 (stated spike height)', '+-0.1'),
    'n_holes': Dim(3, 'est.: three-hole variant', '+-2', unit='count'),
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
lat = medlib.Lattice('dodecahedron', {'pore_um': (700, 'S1 (stated hole size 0.7 mm)'), 'porosity_pct': (65, 'S1'), 'porous_layer_mm': (1.5, 'est.')}, 'est.: S1 describes a spiked porous structure with no named cell; a dodecahedral cell stands in', coupon={'shape': 'cylinder', 'dia': 10.0, 'height': 5.5, 'base': 4.0})
part = Part(
    slug=SLUG,
    name='Adler Ortho Fixa Ti-Por acetabular cup, 52 mm (EBM Ti-6Al-4V)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM', grade='D',
    grade_reason='only porous-structure numbers are published; the cup envelope is typical for the class',
    sources=S, dims=d,
    plausible=['52 mm OD, 4.5 mm wall, three holes', 'liner taper band'],
    pins_down=['EBM Ti6Al4V (S1)', '0.4 mm spikes, 0.7 mm holes, 65 % porosity (S1)'],
    still_guessed=['cup size, wall, holes', 'porous layer thickness'],
    min_wall=0.4, min_hole=0.7, section_axis='y',
    method='Typical hemispherical cup (estimates); the spiked porous exterior is represented by the lattice coupon.',
    print_note='The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.',
    view=(1, -1, 0.9),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
