"""Exactech Optetrak Logic metaphyseal cones (EBM titanium, FDA 510(k) K153595).
Reconstruction for issue 579, grade C: the drawn tibial cone, 02-012-66-4000, has its width (48 mm) stated in its GUDID
record (S3); its depth, height, taper and wall are not stated and stay estimates, kept in proportion to the stated width.
Nothing about porosity is published.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'predicates and reference device', 'S2': 'same EBM material as the Link cones'}, extra=(
    Source("S3", "GUDID record 02-012-66-4000: Optetrak Logic, Width=48 Millimeter (GMDN: sleeve femoral/tibial extension, coated)", "US FDA (GUDID, via openFDA)", "2026-12",
           "https://api.fda.gov/device/udi.json?search=version_or_model_number:%2202-012-66-4000%22",
           "US-gov public record", "width of the drawn cone (48 mm, taken as its ML width at the top), filed under K153595; the 02-012-66 series states widths of 29-65 mm, the same widths as the TIBIAL METAPHYSEAL broaches and TIBIAL CONE reamers filed under K153595 (the femoral cones, 02-010-66, are listed by size name and height instead)"),
))
d = {
    'top_ML': Dim(48.0, 'S3 GUDID 02-012-66-4000 (stated: Width=48 Millimeter; taken as the ML width at the top)', 'exact', unit='mm'),
    'top_AP': Dim(36.5, 'est.: AP depth not stated; the earlier class estimate (46 x 35 mm at the top) kept in proportion to the stated 48 mm width', '+-5', unit='mm'),
    'bot_ML': Dim(33.5, 'est.: not stated; the earlier class estimate (32 mm at the bottom for a 46 mm top) scaled to the stated 48 mm width', '+-6', unit='mm'),
    'bot_AP': Dim(26.0, 'est.: not stated; the earlier class estimate (25 mm at the bottom for a 46 mm top) scaled to the stated 48 mm width', '+-5', unit='mm'),
    'height': Dim(30.0, 'est.: not stated for the tibial cones (the femoral cone records give 32, 42 and 52 mm heights); a mid-size tibial cone is about 30 mm tall', '+-6', unit='mm'),
    'wall': Dim(4.0, 'est.: dense inner wall plus porous outer layer; leaves room inside for the tray keel and cement', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
# medlib.frustum_shell takes semi-axes, so the full widths are halved here
shape = medlib.frustum_shell(D['top_ML'] / 2, D['top_AP'] / 2, D['bot_ML'] / 2, D['bot_AP'] / 2, D['height'], D['wall'])


part = Part(
    slug=SLUG, name='Exactech Optetrak Logic metaphyseal tibial cone 02-012-66-4000, 48 mm wide (EBM titanium)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM (electron beam melting; S2)', grade='C',
    grade_reason='the width of the drawn cone (48 mm) is stated in its GUDID record (S3, 02-012-66-4000); its depth, height and taper are estimates kept in proportion',
    sources=S, dims=d,
    plausible=['elliptical frustum 36.5 mm front to back at the top, tapering over 30 mm, inside a tibia under the tray'],
    pins_down=['width 48 mm (S3 GUDID 02-012-66-4000: Width=48 Millimeter)', 'EBM titanium with a porous outer surface (S1, S2)'],
    still_guessed=['AP depth, bottom outline and height', 'that the stated width is the ML width at the top', 'wall and porous layer'],
    min_wall=0.5, min_hole=0.5, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up, at the 48 mm width stated for 02-012-66-4000 (S3); the other dimensions are class estimates scaled to it.',
    print_note="{fit} The cone is taller than FT-1's 11-15 mm build height in every orientation; print the half-ring-11mm piece (half of the cone's bottom 11 mm: the porous wall on its dense inner skin) at full size on T3.",
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='Fills a bone defect in revision knee surgery under the tibial or femoral component and gives bone a porous surface to grow into.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
