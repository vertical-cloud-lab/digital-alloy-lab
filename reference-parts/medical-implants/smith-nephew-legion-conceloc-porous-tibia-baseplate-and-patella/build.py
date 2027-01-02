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
    'post_fin': Dim(17.0, 'est.: reach of each of the two large posterior fins from the stem axis (S1 states two posterior and two anterior fins)', '+-5', unit='mm'),
    'ant_fin': Dim(10.0, 'est.: reach of each of the two small anterior fins from the stem axis', '+-4', unit='mm'),
    'fin_t': Dim(2.0, 'est.: fin thickness', '+-0.5', unit='mm'),
    'fin_depth': Dim(16.5, 'est.: fins run down the upper 55 % of the stem', '+-5', unit='mm'),
    'peg_d': Dim(8.0, 'est.: peg root diameter', '+-1.5', unit='mm'),
    'peg_len': Dim(12.0, 'est.: peg length', '+-4', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.tibial_baseplate(ML=D['ML'], AP=D['AP'], t_plate=D['t_plate'], rim_h=D['rim_h'], keel_d=D['keel_d'], keel_len=D['keel_len'], peg_d=D['peg_d'], peg_len=D['peg_len'], peg_xy=[(-24, -2), (24, -2)])
# four fins (S1: two posterior, two anterior) as thin tapered plates radiating from the stem, in plain CadQuery:
# x is medial-lateral, +y anterior (the PCL notch is at -y); each fin is full reach at the plate and tapers into the stem
def fin(az_deg, reach):
    prof = (cq.Workplane('XZ').polyline([(0, 0), (reach, 0), (D['keel_d'] * 0.35, -D['fin_depth']), (0, -D['fin_depth'])])
            .close().extrude(D['fin_t'] / 2, both=True))
    return prof.rotate((0, 0, 0), (0, 0, 1), az_deg).translate((0, D['AP'] * 0.05, -D['t_plate'] + 0.01))


for az, reach in ((-30, D['post_fin']), (-150, D['post_fin']), (45, D['ant_fin']), (135, D['ant_fin'])):
    shape = shape.union(fin(az, reach))

lat = medlib.Lattice('voronoi', {'pore_um': (430, 'S2 stated range 228-633 um (midpoint)'), 'porosity_pct': (80, 'S2 stated')},
    'CONCELOC is fully randomized (stochastic) (S2); a Voronoi foam stands in')

part = Part(
    slug=SLUG, name='Smith+Nephew LEGION CONCELOC porous tibial baseplate (estimated envelope, 4 fins and 2 lugs)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='3D printed (powder bed fusion; machine not named)', grade='D',
    grade_reason='only fin and lug counts are stated (S1); the footprint and fin sizes are plausible',
    sources=S, dims=d,
    plausible=['central stem as a cone', 'two lugs as pegs', 'four fins as thin tapered plates: two large posterior-medial and posterior-lateral, two small anterior (S1 gives the count and sides; their size and angles are estimates)'],
    pins_down=['4 fins and 2 lugs (S1)', 'porosity 80 %, pore 228-633 um (S2)'],
    still_guessed=['every envelope dimension', 'fin positions'],
    min_wall=0.4, min_hole=0.23, section_axis='y',
    method='Kidney outline plate, tapered central stem and two lug pegs (medlib.tibial_baseplate), plus four fins drawn in plain CadQuery: two large posterior fins at 30 deg behind the medial-lateral line and two small anterior fins at 45 deg in front of it.',
    print_note='{fit} Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3, and the lattice coupon at full size.',
    section_suggestion='a 36 x 30 mm window around the stem root fits D40 at full size',
    role='The cementless tibial tray of a total knee: fins, lugs and a porous underside anchor it in the tibia; it holds the polyethylene insert.',
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
