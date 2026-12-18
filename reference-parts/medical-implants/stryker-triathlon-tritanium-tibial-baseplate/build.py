"""Stryker Triathlon Tritanium cementless tibial baseplate (AM porous titanium, FDA 510(k) K123486).
Reconstruction for issue 579 (grade C). Footprint from the Triathlon size table (S2, all-poly tibia profile, size 5); four pegs from S2; keel size and plate thickness are plausible.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'sizes 1-8', 'S2': 'M/L and A/P size table, four cruciform pegs, 1/8 in peg drill', 'S3': 'pore 458 um, porosity 64 %, porous layer 1.212 mm', 'S4': 'four pegs, 3D printed'})
d = {
    'ML': Dim(74.0, 'S2 size-5 M/L x A/P table (all-poly tibia, same profile; est. for the Tritanium baseplate)', '+-2', unit='mm'),
    'AP': Dim(49.0, 'S2 size-5 M/L x A/P table (all-poly tibia, same profile; est. for the Tritanium baseplate)', '+-2', unit='mm'),
    't_plate': Dim(3.0, 'est.: tray plate thickness; trays are 2-4 mm at the plate', '+-1', unit='mm'),
    'rim_h': Dim(3.0, 'est.: insert locking rim height', '+-1', unit='mm'),
    'keel_d': Dim(16.0, 'est.: keel root diameter; typical for a stemmed tray', '+-3', unit='mm'),
    'keel_len': Dim(38.0, 'est.: keel length below the plate', '+-5', unit='mm'),
    'wing_span': Dim(26.0, 'est.: keel wing (fin) span', '+-6', unit='mm'),
    'peg_d': Dim(7.0, 'est.: peg root diameter', '+-1.5', unit='mm'),
    'peg_len': Dim(14.0, 'est.: peg length', '+-4', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.tibial_baseplate(ML=D['ML'], AP=D['AP'], t_plate=D['t_plate'], rim_h=D['rim_h'], keel_d=D['keel_d'], keel_len=D['keel_len'], wing_span=D['wing_span'], peg_d=D['peg_d'], peg_len=D['peg_len'], peg_xy=[(-22, 2), (22, 2), (-12, 12), (12, 12)])

lat = medlib.Lattice('voronoi', {'pore_um': (458, 'S3 stated (Tritanium averages)'), 'porosity_pct': (64, 'S3 stated'), 'porous_layer_mm': (1.212, 'S3 stated (cone brochure averages; est. for the baseplate)')},
    'Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it (S3)', coupon={'shape': 'cylinder', 'dia': 8.0, 'height': 2.2, 'base': 1.0})

part = Part(
    slug=SLUG, name='Stryker Triathlon Tritanium tibial baseplate, size 5 (about 74 x 49 mm, AM titanium)',
    catalog_id=SLUG, material='CP Ti', process='AMagine laser powder bed fusion (Tritanium)', grade='C',
    grade_reason='the footprint comes from a size table (S2) for the same outline, but the table is the all-poly tibia, not the Tritanium baseplate itself, and the keel and pegs are scaled from nothing published; the envelope is a figure-grade estimate',
    sources=S, dims=d,
    plausible=['keel root diameter, length and wings', 'peg diameter, length and positions', 'plate thickness', 'rim', 'the porous layers are drawn solid in the envelope'],
    pins_down=['size 5 footprint about 74 x 49 mm (S2, shared profile)', 'four pegs (S2, S4)', 'porous layer 1.2 mm, pore 458 um, porosity 64 % (S3)'],
    still_guessed=['keel geometry', 'peg shape and spacing', 'the solid versus porous split on the underside'],
    min_wall=0.4, min_hole=0.4, section_axis='y',
    method='Kidney outline extruded as a plate with a locking rim, a tapered keel with wings and four tapered pegs from medlib.tibial_baseplate.',
    print_note='{fit} Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3, and the lattice coupon at full size.',
    section_suggestion='a 36 x 30 mm window of the plate with one peg fits D40 at full size',
    role='The cementless tibial component of a total knee: it sits on the cut proximal tibia, bone grows into its porous underside, keel and pegs, and it locks the polyethylene insert that the femoral component rides on.',
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
