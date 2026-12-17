"""DePuy Synthes ATTUNE Porous fixed-bearing tibial base with AFFIXIUM 3DP (FDA 510(k) K213781, K240678).
Reconstruction for issue 579 (grade D). No envelope or lattice numbers are published; a typical mid-size tray with a short keel and four pegs.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': '3D printed fixation features, porous and solid geometry', 'S2': 'grade 5 chemistry'})
d = {
    'ML': Dim(70.0, 'est.: typical mid-size tibial tray; no size published for this product', '+-5', unit='mm'),
    'AP': Dim(46.0, 'est.: typical mid-size tibial tray; no size published for this product', '+-5', unit='mm'),
    't_plate': Dim(3.0, 'est.: tray plate thickness; trays are 2-4 mm at the plate', '+-1', unit='mm'),
    'rim_h': Dim(3.0, 'est.: insert locking rim height', '+-1', unit='mm'),
    'keel_d': Dim(14.0, 'est.: keel root diameter; typical for a stemmed tray', '+-3', unit='mm'),
    'keel_len': Dim(25.0, 'est.: keel length below the plate', '+-5', unit='mm'),
    'peg_d': Dim(7.0, 'est.: peg root diameter', '+-1.5', unit='mm'),
    'peg_len': Dim(14.0, 'est.: peg length', '+-4', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.tibial_baseplate(ML=D['ML'], AP=D['AP'], t_plate=D['t_plate'], rim_h=D['rim_h'], keel_d=D['keel_d'], keel_len=D['keel_len'], peg_d=D['peg_d'], peg_len=D['peg_len'], peg_xy=[(-20, 2), (20, 2), (-10, 12), (10, 12)])


part = Part(
    slug=SLUG, name='DePuy Synthes ATTUNE cementless tibial base with AFFIXIUM 3DP (estimated envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='3D printing of the fixation features (machine not named)', grade='D',
    grade_reason='the maker publishes no dimensions; only the presence of 3D printed porous fixation features is stated (S1)',
    sources=S, dims=d,
    plausible=['short keel', 'four pegs', 'plate thickness', 'rim'],
    pins_down=['porous and solid regions in one printed part (S1)'],
    still_guessed=['every dimension', 'pore structure (a controlled distribution, not published)'],
    min_wall=0.5, min_hole=0.4, section_axis='y',
    method='Kidney outline plate with rim, short keel and four pegs (medlib.tibial_baseplate).',
    print_note='{fit} Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3.',
    section_suggestion='a 36 x 30 mm window of the plate with a peg fits D40 at full size',
    role='The cementless tibial base of a total knee: printed porous pegs and keel let bone grow in without cement, and the insert snaps onto its top.',
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
