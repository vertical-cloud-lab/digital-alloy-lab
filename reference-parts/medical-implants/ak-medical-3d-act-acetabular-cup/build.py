"""AK Medical 3D ACT trabecular titanium acetabular cup (EBM titanium alloy).
Reconstruction for issue 579 (grade D): S1 states the size range (40-70 mm), the 1.5 mm porous layer and 600-800 um
pores; the wall and holes are estimates and the 58 mm size is the middle of the range.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'sizes 40-70 mm in 2 mm steps, 1.5 mm porous layer, pores 600-800 um, EBM', 'S2': 'certification'})
d = {
    'od': Dim(58.0, "est.: middle of S1's 40-70 mm range (16 sizes, 2 mm steps)", '+-12'),
    'wall': Dim(5.5, 'est.: 1.5 mm porous layer (S1) over a solid wall like the other EBM cups (4.6-4.9 mm)', '+-1'),
    'porous_layer': Dim(1.5, 'S1 (stated porous layer thickness)', '+-0.2'),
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
lat = medlib.Lattice('voronoi', {'pore_um': (700, 'S1 (600-800 um, midpoint, est.)'), 'porosity_pct': (80, 'S1 (about 80 %)'), 'porous_layer_mm': (1.5, 'S1')}, 'S1: trabecular (irregular) structure; a periodic Voronoi foam stands in', coupon={'shape': 'cylinder', 'dia': 10.0, 'height': 5.5, 'base': 4.0})
part = Part(
    slug=SLUG,
    name='AK Medical 3D ACT acetabular cup, 58 mm (EBM titanium alloy)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM', grade='D',
    grade_reason='only the size range and porous layer are stated (S1); the 58 mm size, wall and holes are estimates',
    sources=S, dims=d,
    plausible=['58 mm OD (mid of the range), 5.5 mm wall, three holes', 'liner taper band'],
    pins_down=['40-70 mm size range, 1.5 mm porous layer, 600-800 um pores (S1)'],
    still_guessed=['wall, hole layout, alloy grade'],
    min_wall=0.3, min_hole=0.6, section_axis='y',
    method='Hemispherical cup at the middle of the stated size range; the 1.5 mm porous layer sits on a solid wall (estimate).',
    print_note='The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.',
    view=(1, -1, 0.9),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
