"""MicroPort BIOFOAM additive manufacturing, tibial base (FDA 510(k) K170288).
Reconstruction for issue 579 (grade D). Only a process change to additive manufacturing is stated (S1); the tibial base is drawn as a typical tray (the acetabular shell of the same row is not drawn).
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'process change to additive manufacturing for BIOFOAM devices'})
d = {
    'ML': Dim(70.0, 'est.: typical mid-size tibial tray; no size published', '+-5', unit='mm'),
    'AP': Dim(45.0, 'est.: typical mid-size tibial tray; no size published', '+-5', unit='mm'),
    't_plate': Dim(3.0, 'est.: tray plate thickness; trays are 2-4 mm at the plate', '+-1', unit='mm'),
    'rim_h': Dim(3.0, 'est.: insert locking rim height', '+-1', unit='mm'),
    'keel_d': Dim(14.0, 'est.: keel root diameter; typical for a stemmed tray', '+-3', unit='mm'),
    'keel_len': Dim(28.0, 'est.: keel length below the plate', '+-5', unit='mm'),
    'peg_d': Dim(7.0, 'est.: peg root diameter', '+-1.5', unit='mm'),
    'peg_len': Dim(12.0, 'est.: peg length', '+-4', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.tibial_baseplate(ML=D['ML'], AP=D['AP'], t_plate=D['t_plate'], rim_h=D['rim_h'], keel_d=D['keel_d'], keel_len=D['keel_len'], peg_d=D['peg_d'], peg_len=D['peg_len'], peg_xy=[(-20, 2), (20, 2)])


part = Part(
    slug=SLUG, name='MicroPort BIOFOAM tibial base (estimated mid-size envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='additive manufacturing (BIOFOAM; process not detailed)', grade='D',
    grade_reason='no dimensions are published',
    sources=S, dims=d,
    plausible=['keel', 'two pegs', 'rim'],
    pins_down=['additively manufactured BIOFOAM tibial base (S1)'],
    still_guessed=['every dimension', 'material (not read)'],
    min_wall=0.5, min_hole=0.5, section_axis='y',
    method='Kidney outline plate with keel and pegs (medlib.tibial_baseplate).',
    print_note='{fit} Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3.',
    section_suggestion='a 36 x 30 mm window of the plate fits D40 at full size',
    role='The tibial base of a total knee with a porous foam surface for cementless fixation, holding the polyethylene insert.',
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
