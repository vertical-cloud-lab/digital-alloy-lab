"""Stryker Triathlon Tritanium cone augments (AMagine CP titanium, FDA 510(k) K143393, K190991).
Reconstruction for issue 579 (grade D). Only the porous-layer numbers are published (S3) and GUDID lists five symmetric sizes A-E (S4); the size-C envelope is a class estimate.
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
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'CP Ti F1800 test', 'S2': 'femoral cone clearance', 'S3': 'pore 458 um, porous thickness 1.212 mm, porosity 64 %, family names'},
    extra=(refpart.Source('S4', 'GUDID record 5549-A-130: Tritanium Tibial Symmetric Cone Augment, Alpha Code: C', 'US FDA (GUDID, via openFDA)', '2026-12',
                          'https://api.fda.gov/device/udi.json?search=version_or_model_number:%225549-A-130%22', 'US-gov public record',
                          'the symmetric tibial cone comes in five sizes, A-E (5549-A-110 to -150); size C, the middle one, is modeled; the record lists no dimensions'),))
d = {
    'top_ML': Dim(50.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size C (the middle of five, A-E; S4) cone is drawn 50 x 38 mm at the top, tapering to 34 x 26 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'top_AP': Dim(38.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size C (the middle of five, A-E; S4) cone is drawn 50 x 38 mm at the top, tapering to 34 x 26 mm at the bottom over 30 mm; no footprint is published', '+-5', unit='mm'),
    'bot_ML': Dim(34.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size C (the middle of five, A-E; S4) cone is drawn 50 x 38 mm at the top, tapering to 34 x 26 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'bot_AP': Dim(26.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size C (the middle of five, A-E; S4) cone is drawn 50 x 38 mm at the top, tapering to 34 x 26 mm at the bottom over 30 mm; no footprint is published', '+-5', unit='mm'),
    'height': Dim(30.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size C (the middle of five, A-E; S4) cone is drawn 50 x 38 mm at the top, tapering to 34 x 26 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'wall': Dim(4.0, 'est.: a dense inner wall plus the 1.212 mm porous layer (S3); leaves room inside for the tray keel and cement', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
# medlib.frustum_shell takes semi-axes, so the full widths are halved here
shape = medlib.frustum_shell(D['top_ML'] / 2, D['top_AP'] / 2, D['bot_ML'] / 2, D['bot_AP'] / 2, D['height'], D['wall'])

lat = medlib.Lattice('voronoi', {'pore_um': (458, 'S3 stated'), 'porosity_pct': (64, 'S3 stated'), 'porous_layer_mm': (1.212, 'S3 stated')},
    'Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it (S3)', coupon={'shape': 'cylinder', 'dia': 8.0, 'height': 2.2, 'base': 1.0})

part = Part(
    slug=SLUG, name='Stryker Triathlon Tritanium symmetric tibial cone, size C (estimated envelope)',
    catalog_id=SLUG, material='CP Ti', process='AMagine laser powder bed fusion (Tritanium)', grade='D',
    grade_reason='the maker publishes no cone dimensions; only the porous layer is stated, so the envelope is a typical class shape',
    sources=S, dims=d,
    plausible=['elliptical frustum about 50 x 38 mm at the top, inside a tibia under a 70 x 46 mm tray', '30 mm height', '4 mm wall', 'no lobes (the asymmetric version has them)'],
    pins_down=['porous layer 1.212 mm, pore 458 um, porosity 64 % (S3)', 'five symmetric tibial sizes, A-E (S4)'],
    still_guessed=['every envelope dimension (GUDID gives size letters only)', 'dense core thickness'],
    min_wall=0.4, min_hole=0.4, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up (proximal).',
    print_note="The whole cone (50 x 38 mm at the top, 30 mm tall) is taller than FT-1's 11-15 mm build height in every orientation, and wider than D40; print it at 0.5x on D40, or the half-ring-11mm piece (half of the cone's bottom 11 mm) at full size on T3, or the lattice coupon at full size.",
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='A metaphyseal cone fills a bone defect under the tibial or femoral component in revision knee surgery: bone grows into its porous outside and cement holds the baseplate keel inside the central cavity.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
