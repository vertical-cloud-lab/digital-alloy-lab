"""Stryker Triathlon Tritanium cone augments (AMagine CP titanium, FDA 510(k) K143393, K190991).
Reconstruction for issue 579 (grade D). Only the porous-layer numbers are published (S3); the cone size is a typical medium tibial cone.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'CP Ti F1800 test', 'S2': 'femoral cone clearance', 'S3': 'pore 458 um, porous thickness 1.212 mm, porosity 64 %, family names'})
d = {
    'a_top': Dim(38.0, 'est.: typical medium tibial metaphyseal cone (about 76 x 66 mm proximal, 30 mm tall); dimensions not published', '+-6', unit='mm'),
    'b_top': Dim(33.0, 'est.: typical medium tibial metaphyseal cone (about 76 x 66 mm proximal, 30 mm tall); dimensions not published', '+-6', unit='mm'),
    'a_bot': Dim(22.0, 'est.: typical medium tibial metaphyseal cone (about 76 x 66 mm proximal, 30 mm tall); dimensions not published', '+-6', unit='mm'),
    'b_bot': Dim(19.0, 'est.: typical medium tibial metaphyseal cone (about 76 x 66 mm proximal, 30 mm tall); dimensions not published', '+-6', unit='mm'),
    'height': Dim(30.0, 'est.: typical medium tibial metaphyseal cone (about 76 x 66 mm proximal, 30 mm tall); dimensions not published', '+-6', unit='mm'),
    'wall': Dim(5.0, 'est.: dense wall plus porous layer; typical cone wall', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.frustum_shell(D['a_top'], D['b_top'], D['a_bot'], D['b_bot'], D['height'], D['wall'])

lat = medlib.Lattice('voronoi', {'pore_um': (458, 'S3 stated'), 'porosity_pct': (64, 'S3 stated'), 'porous_layer_mm': (1.212, 'S3 stated')},
    'Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it (S3)', coupon={'shape': 'cylinder', 'dia': 8.0, 'height': 2.2, 'base': 1.0})

part = Part(
    slug=SLUG, name='Stryker Triathlon Tritanium tibial cone, medium (symmetric, estimated envelope)',
    catalog_id=SLUG, material='CP Ti', process='AMagine laser powder bed fusion (Tritanium)', grade='D',
    grade_reason='the maker publishes no cone dimensions; only the porous layer is stated, so the envelope is a typical class shape',
    sources=S, dims=d,
    plausible=['elliptical frustum', '30 mm height', '5 mm wall', 'no lobes (the T2B asymmetric version has them)'],
    pins_down=['porous layer 1.212 mm, pore 458 um, porosity 64 % (S3)'],
    still_guessed=['every envelope dimension', 'dense core thickness'],
    min_wall=0.4, min_hole=0.4, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up (proximal).',
    print_note='The cone (76 x 66 mm at the top) exceeds FT-1; print at 50 % or the lattice coupon at full size.',
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='A metaphyseal cone fills a bone defect under the tibial or femoral component in revision knee surgery: bone grows into its porous outside and cement holds the baseplate keel inside the central cavity.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
