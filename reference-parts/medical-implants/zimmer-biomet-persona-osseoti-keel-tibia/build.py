"""Zimmer Biomet Persona OsseoTi keeled tibial baseplate (AM porous Ti-6Al-4V, FDA 510(k) K221479, K240299).
Reconstruction for issue 579 (grade D). No envelope is published; a typical mid-size anatomic tray with a keel is drawn. The porous structure numbers are from S3.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'OsseoTi non-cemented stemmed baseplate', 'S2': 'OsseoTi three-peg patella', 'S3': 'pore 475 um, porosity 70 %'})
d = {
    'ML': Dim(72.0, 'est.: typical mid-size tibial tray (about 72 x 47 mm); no size published for this product', '+-5', unit='mm'),
    'AP': Dim(47.0, 'est.: typical mid-size tibial tray (about 72 x 47 mm); no size published for this product', '+-5', unit='mm'),
    't_plate': Dim(3.0, 'est.: tray plate thickness; trays are 2-4 mm at the plate', '+-1', unit='mm'),
    'rim_h': Dim(3.0, 'est.: insert locking rim height', '+-1', unit='mm'),
    'keel_d': Dim(18.0, 'est.: keel root diameter; typical for a stemmed tray', '+-3', unit='mm'),
    'keel_len': Dim(40.0, 'est.: keel length below the plate', '+-5', unit='mm'),
    'wing_span': Dim(28.0, 'est.: keel wing (fin) span', '+-6', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.tibial_baseplate(ML=D['ML'], AP=D['AP'], t_plate=D['t_plate'], rim_h=D['rim_h'], keel_d=D['keel_d'], keel_len=D['keel_len'], wing_span=D['wing_span'])

lat = medlib.Lattice('voronoi', {'pore_um': (475, 'S3 stated (average pore)'), 'porosity_pct': (70, 'S3 stated (animal-study footnote)')},
    'OsseoTi is a stochastic structure built from CT-derived trabecular geometry (S3); a Voronoi foam stands in')

part = Part(
    slug=SLUG, name='Zimmer Biomet Persona OsseoTi keeled tibial baseplate (estimated size 5 envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='additive manufacturing (OsseoTi)', grade='D',
    grade_reason='no dimensions are published; the footprint is a class estimate and the keel is plausible',
    sources=S, dims=d,
    plausible=['keel and wings', 'plate thickness', 'rim'],
    pins_down=['pore 475 um, porosity 70 % (S3)'],
    still_guessed=['every envelope dimension', 'which surfaces are porous'],
    min_wall=0.4, min_hole=0.4, section_axis='y',
    method='Kidney outline plate with rim, tapered keel and wings (medlib.tibial_baseplate).',
    print_note='{fit} Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3, and the lattice coupon at full size.',
    section_suggestion='a 36 x 30 mm window around the keel root fits D40 at full size',
    role='The cementless stemmed tibial tray of a total knee: bone grows into its porous underside and keel, and it holds the insert.',
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
