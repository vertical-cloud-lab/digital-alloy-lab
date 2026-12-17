"""DePuy Synthes CONDUIT lateral interbody cage (additively manufactured Ti-6Al-4V ELI).
Material Ti-6Al-4V ELI (ASTM F3001); selective laser melting; FDA 510(k) K222276 and related.
Reconstruction for issue 579 (grade C): only GUDID gives 22 x 45 mm, 16 mm and 22 deg; the windows, teeth and porous regions are typical for the class.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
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
S = medlib.sources_from_catalog(SLUG, used_for={'S3': 'GUDID: 22 x 45 mm, 16 mm, 22 deg', 'S1': '510(k) summary: SLM Ti-6Al-4V ELI'})
d = {
    'L': Dim(45.0, 'S3 GUDID (stated)', 'exact'),
    'W': Dim(22.0, 'S3 GUDID (stated)', 'exact'),
    'H': Dim(16.0, 'S3 GUDID (stated); taken as the tall edge (est.)', 'exact'),
    'lordosis': Dim(22.0, 'S3 GUDID (stated)', 'exact', unit="deg"),
    'corner_r': Dim(5.0, 'est.', '+-2'),
    'win_l': Dim(17.0, 'est.', '+-4'),
    'win_w': Dim(11.0, 'est.', '+-2'),
    'tooth_pitch': Dim(1.6, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["W"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    'rounded-rect', D["L"], D["W"], h_lo, D["H"], lord_axis='y', r=D["corner_r"],
    windows=[(-0.0, 0, D["win_l"] * 1.6, D["win_w"], 3.0)],
    side_windows=[],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
lat = None
part = Part(
    slug=SLUG, name='DePuy Synthes CONDUIT lateral cage, 22 x 45 mm, 16 mm, 22 deg (AM Ti-6Al-4V ELI)',
    catalog_id=SLUG, material='Ti-6Al-4V ELI', process='selective laser melting', grade='C',
    grade_reason='only GUDID gives 22 x 45 mm, 16 mm and 22 deg; the windows, teeth and porous regions are typical for the class.',
    sources=S, dims=d,
    plausible=['corner radius', 'single large window', 'teeth', 'porous body drawn solid; pore data not published'],
    pins_down=['22 x 45 mm, 16 mm, 22 deg (S3)'],
    still_guessed=['which edge is 16 mm', 'window', 'porous layout'],
    min_wall=1.0, min_hole=0.4, section_axis='x',
    method='Rounded rectangle, 22 deg lordotic wedge across the width, large window, teeth.',
    print_note='45 mm long and 16 mm tall: does not fit FT-1 whole; print a section.',
    section_suggestion='Half-length section (22 x 22 mm) at full size on T3.',
    role="Lateral lumbar cage placed from the patient's side across the disc space; the 22 deg lordosis restores the curve of the lower spine.", view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
