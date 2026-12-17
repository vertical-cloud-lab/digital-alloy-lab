"""Smith+Nephew LEGION CONCELOC porous tibia baseplate (3D printed Ti-6Al-4V, FDA 510(k) K211221).
Reconstruction for issue 579 (grade D). Four fins and two lugs are stated (S1); the footprint is a class estimate. Porosity 80 % and pore 228-633 um are from S2.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'patella 26-41 mm, three pegs; baseplate with 4 fins and 2 lugs', 'S2': 'porosity 80 %, pore 228-633 um'})
d = {
    'ML': Dim(72.0, 'est.: typical mid-size tibial tray; no size published for this product', '+-5', unit='mm'),
    'AP': Dim(47.0, 'est.: typical mid-size tibial tray; no size published for this product', '+-5', unit='mm'),
    't_plate': Dim(3.0, 'est.: tray plate thickness; trays are 2-4 mm at the plate', '+-1', unit='mm'),
    'rim_h': Dim(3.0, 'est.: insert locking rim height', '+-1', unit='mm'),
    'keel_d': Dim(14.0, 'est.: keel root diameter; typical for a stemmed tray', '+-3', unit='mm'),
    'keel_len': Dim(30.0, 'est.: keel length below the plate', '+-5', unit='mm'),
    'wing_span': Dim(34.0, 'est.: keel wing (fin) span', '+-6', unit='mm'),
    'peg_d': Dim(8.0, 'est.: peg root diameter', '+-1.5', unit='mm'),
    'peg_len': Dim(12.0, 'est.: peg length', '+-4', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.tibial_baseplate(ML=D['ML'], AP=D['AP'], t_plate=D['t_plate'], rim_h=D['rim_h'], keel_d=D['keel_d'], keel_len=D['keel_len'], wing_span=D['wing_span'], peg_d=D['peg_d'], peg_len=D['peg_len'], peg_xy=[(-24, -2), (24, -2)])

lat = medlib.Lattice('voronoi', {'pore_um': (430, 'S2 stated range 228-633 um (midpoint)'), 'porosity_pct': (80, 'S2 stated')},
    'CONCELOC is fully randomized (stochastic) (S2); a Voronoi foam stands in')

part = Part(
    slug=SLUG, name='Smith+Nephew LEGION CONCELOC porous tibial baseplate (estimated envelope, 4 fins and 2 lugs)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='3D printed (powder bed fusion; machine not named)', grade='D',
    grade_reason='only fin and lug counts are stated (S1); the footprint and fin sizes are plausible',
    sources=S, dims=d,
    plausible=['central stem as a cone', 'two lugs as pegs', 'fin shape: one wing plate stands in for four fins'],
    pins_down=['4 fins and 2 lugs (S1)', 'porosity 80 %, pore 228-633 um (S2)'],
    still_guessed=['every envelope dimension', 'fin positions'],
    min_wall=0.4, min_hole=0.23, section_axis='y',
    method='Kidney outline plate, tapered central stem with a wing plate and two lug pegs (medlib.tibial_baseplate).',
    print_note='Does not fit FT-1 at full size; print the lattice coupon at full size and the tray at 50 %.',
    section_suggestion='a 36 x 30 mm window around the stem root fits D40 at full size',
    role='The cementless tibial tray of a total knee: fins, lugs and a porous underside anchor it in the tibia; it holds the polyethylene insert.',
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
