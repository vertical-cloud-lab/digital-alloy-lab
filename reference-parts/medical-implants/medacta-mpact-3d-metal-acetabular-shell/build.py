"""Medacta Mpact 3D Metal multi-hole acetabular shell (EBM Ti-6Al-4V, FDA 510(k) K171966, K202568).
Reconstruction for issue 579 (grade B): the 58 mm EBM cup measured by micro-CT (S3) gives OD, wall and lattice
thickness, porosity, pore and strut sizes, and 17 screw holes; hole positions are estimates (three rings).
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'EBM Ti-6Al-4V, shells and augments',
 'S2': '6.5 mm screws; DMLS line extension',
 'S3': '58 mm cup: wall 6.424 mm, solid 4.88 mm, lattice 1.468 mm; porosity 76.4 %, pore 1.004 mm, strut 648 '
       'um, 17 holes'})
d = {
    'od': Dim(58.0, 'S3 (stated: the 58 mm EBM cup measured)', '+-0.1'),
    'wall': Dim(6.424, 'S3 Table 2 (overall wall)', '+-0.3'),
    'dense_wall': Dim(4.88, 'S3 Table 2 (solid wall)', '+-0.3'),
    'porous_layer': Dim(1.468, 'S3 Table 2 (lattice thickness)', '+-0.2'),
    'n_holes': Dim(17, 'S3 (stated: 17 screw holes)', 'exact', unit='count'),
    'hole_d': Dim(6.9, 'est.: clearance for 6.5 mm bone screws', '+-0.3'),
    'apex_hole_d': Dim(0.0, 'est.: no apical hole modeled (S3 does not describe one)', 'n/a'),
    'rim_band': Dim(5.0, 'est.: liner taper seat at the rim', '+-2'),
    'rim_taper': Dim(9.0, 'est.: liner taper half-angle', '+-3', unit='deg'),
    'n_scallops': Dim(0, 'est.: none modeled', '+-4', unit='count'),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
HOLES = [(18, 0), (18, 120), (18, 240), (40, 20), (40, 92), (40, 164), (40, 236), (40, 308), (62, 0), (62, 40), (62, 80), (62, 120), (62, 160), (62, 200), (62, 240), (62, 280), (62, 320)]  # (polar deg from the pole, azimuth deg), est.
for pol, az in HOLES:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))
lat = medlib.Lattice('octet', {'pore_um': (1004, 'S3 Table 1'), 'strut_um': (648, 'S3 Table 1'), 'porosity_pct': (76.4, 'S3 Table 1'), 'porous_layer_mm': (1.468, 'S3 Table 2')}, 'S3 describes a regular pyramidal/tetrahedral framework with roughly rectangular pores; octet is the closest truss cell (est.)', coupon={'shape': 'cylinder', 'dia': 10.0, 'height': 6.35, 'base': 4.88})
part = Part(
    slug=SLUG,
    name='Medacta Mpact 3D Metal multi-hole acetabular shell, 58 mm (EBM Ti-6Al-4V, K171966)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM', grade='B',
    grade_reason='OD, wall, lattice thickness, porosity, pore and strut sizes and 17 holes are stated (S3); hole positions are plausible',
    sources=S, dims=d,
    plausible=['17 holes in rings at 18, 40 and 62 deg from the pole', 'liner taper band', 'the porous layer is drawn solid in the envelope'],
    pins_down=['58 mm OD, 6.42 mm wall = 4.88 solid + 1.47 lattice (S3)', '17 screw holes (S3)', '76 % porosity, 1.0 mm pores, 0.65 mm struts (S3)'],
    still_guessed=['hole positions', 'liner locking geometry', 'the exact lattice topology'],
    min_wall=0.65, min_hole=1.0, section_axis='y',
    method='Hemispherical shell from the stated 58 mm OD and 6.424 mm wall (S3) with 17 radial holes in three rings (positions est.).',
    print_note='The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.',
    view=(1, -1, 0.9),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
