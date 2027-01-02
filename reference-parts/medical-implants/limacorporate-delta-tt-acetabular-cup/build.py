"""LimaCorporate Delta TT acetabular cup (Trabecular Titanium, EBM Ti-6Al-4V, FDA 510(k) K112898).
Reconstruction for issue 579 (grade B): the 58 mm cup measured by micro-CT (S2): overall wall, solid wall and lattice
thickness are stated. One polar threaded hole and three lateral holes are stated (S1); their positions are estimates.
The porous layer is a hexagonal unit cell solved to S2's porosity and pore size.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'Ti-6Al-4V, one polar threaded hole and three lateral holes, 6.5 mm screws, EBM',
 'S2': '58 mm cup: wall 5.973 mm, solid 4.626 mm, lattice 1.347 mm; porosity 72.3 %, pore 0.841 mm, strut '
       '472 um',
 'S3': 'size range 44-64 mm'})
d = {
    'od': Dim(58.0, 'S2 (stated: the 58 mm cup measured)', '+-0.1'),
    'wall': Dim(5.973, 'S2 Table 2 (overall wall, solid + lattice)', '+-0.3'),
    'dense_wall': Dim(4.626, 'S2 Table 2 (solid wall)', '+-0.3'),
    'porous_layer': Dim(1.347, 'S2 Table 2 (lattice thickness)', '+-0.1'),
    'hole_d': Dim(6.9, 'est.: clearance for 6.5 mm bone screws', '+-0.3'),
    'apex_hole_d': Dim(6.5, 'S1 (one polar threaded hole; diameter est. from the 6.5 mm screw size)', '+-1'),
    'rim_band': Dim(5.0, 'est.: liner taper seat at the rim', '+-2'),
    'rim_taper': Dim(9.0, 'est.: liner taper half-angle', '+-3', unit='deg'),
    'n_scallops': Dim(0, 'est.: none modeled', '+-4', unit='count'),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
HOLES = [(38.0, 90.0), (38.0, 210.0), (38.0, 330.0)]  # (polar deg from the pole, azimuth deg), est.
for pol, az in HOLES:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))
lat = medlib.Lattice('hexagonal', {'pore_um': (841, 'S2 Table 1'), 'strut_um': (472, 'S2 Table 1'), 'porosity_pct': (72.3, 'S2 Table 1'), 'porous_layer_mm': (1.347, 'S2 Table 2')}, 'S2 describes regular hexagon-like unit cells', coupon={'shape': 'cylinder', 'dia': 10.0, 'height': 5.97, 'base': 4.626})
part = Part(
    slug=SLUG,
    name='LimaCorporate Delta TT acetabular cup, 58 mm (EBM Ti-6Al-4V, K112898)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM', grade='B',
    grade_reason='OD, overall, solid and lattice wall thicknesses and the hole count are stated (S1, S2); hole positions, liner seat are plausible',
    sources=S, dims=d,
    plausible=['lateral hole positions (38 deg from the pole, 120 deg apart)', 'liner taper band', 'the porous layer is drawn solid in the envelope'],
    pins_down=['58 mm OD, 5.97 mm wall = 4.63 solid + 1.35 lattice (S2)', 'one polar and three lateral threaded holes (S1)', '72 % porosity, 0.84 mm pores (S2)'],
    still_guessed=['hole positions', 'liner locking geometry'],
    min_wall=0.47, min_hole=0.84, section_axis='y',
    method='Hemispherical shell from the stated 58 mm OD and 5.973 mm wall (S2); polar hole plus three lateral radial holes (S1) at estimated positions.',
    print_note='The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.',
    view=(1, -1, 0.9),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
