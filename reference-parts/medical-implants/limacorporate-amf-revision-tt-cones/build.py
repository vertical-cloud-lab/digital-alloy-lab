"""Lima Corporate AMF Revision TT cones (Trabecular Titanium, FDA 510(k) K200653, K234011).
Reconstruction for issue 579, grade C: one-piece cones, cannulated through (S1). The GUDID records size each cone by
a single diameter; the drawn central tibial cone, 6C21.14.240, is "Central Tibia Dia. 24 mm" (S3), read here as the
outer diameter at the cone's wide end. Its height, taper and bore are not stated and stay estimates; no lattice
numbers are published.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'one-piece conically shaped cones, cannulated through', 'S2': 'Trabecular Titanium is EBM'}, extra=(
    Source("S3", "GUDID record 6C21.14.240: AMF TT CONES - Central Tibia Dia. 24 mm", "US FDA (GUDID, via openFDA)", "2026-12",
           "https://api.fda.gov/device/udi.json?search=version_or_model_number:%226C21.14.240%22",
           "US-gov public record", "diameter of the drawn central tibial cone (Dia. 24 mm), taken as its outer diameter at the wide end; the AMF cone records (central and peripheral tibia, central and bicondylar femur) state one diameter each, 15-30 mm, and no height"),
))
d = {
    'top_d': Dim(24.0, 'S3 GUDID 6C21.14.240 (stated: Central Tibia Dia. 24 mm; read as the outer diameter at the wide end)', 'exact', unit='mm'),
    'bot_d': Dim(20.0, 'est.: S1 says conically shaped; a taper of about 4 deg per side over the height is assumed', '+-3', unit='mm'),
    'height': Dim(28.0, 'est.: no height is stated; a central metaphyseal cone a little longer than its diameter', '+-8', unit='mm'),
    'wall': Dim(3.5, 'est.: dense inner skin plus porous outer layer; leaves a 17 mm bore at the top and 13 mm at the bottom for the stem', '+-1', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
# medlib.frustum_shell takes semi-axes, so the diameters are halved here (a circular cone: both axes equal)
shape = medlib.frustum_shell(D['top_d'] / 2, D['top_d'] / 2, D['bot_d'] / 2, D['bot_d'] / 2, D['height'], D['wall'])


part = Part(
    slug=SLUG, name='Lima AMF TT central tibial cone 6C21.14.240, Dia. 24 mm (EBM Trabecular Titanium)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM (Trabecular Titanium)', grade='C',
    grade_reason='the diameter of the drawn cone (24 mm) is stated in its GUDID record (S3, 6C21.14.240), but not its height, taper or bore, and the record does not say which diameter Dia. is (read here as the outer diameter at the wide end)',
    sources=S, dims=d,
    plausible=['circular cone 24 mm across at the wide end, tapering to 20 mm over 28 mm, with a through bore for the stem'],
    pins_down=['diameter 24 mm (S3 GUDID 6C21.14.240: Central Tibia Dia. 24 mm)', 'one-piece cone, cannulated through (S1)'],
    still_guessed=['height, taper and bore', 'which diameter the record means (outer at the wide end assumed)', 'the porous layer'],
    min_wall=0.5, min_hole=0.5, section_axis='y',
    method='Circular frustum shell (medlib.frustum_shell with equal semi-axes), wide end up, at the 24 mm diameter stated for 6C21.14.240 (S3); the height, taper and wall are estimates.',
    print_note="{fit} The cone is taller than FT-1's 11-15 mm build height in every orientation; print the half-ring-11mm piece (half of the cone's bottom 11 mm: the porous wall on its dense inner skin) at full size on T3.",
    section_suggestion='the bottom 11 mm of the cone, cut flat, fits D40 at full size',
    role='Fills a bone defect in revision knee surgery: bone grows into its porous surface and the revision stem passes through the bore.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
