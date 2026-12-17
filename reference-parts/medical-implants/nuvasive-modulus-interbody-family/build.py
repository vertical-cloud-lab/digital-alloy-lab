"""NuVasive Modulus ALIF interbody (additively manufactured Ti-6Al-4V ELI); the family also has XLIF and TLIF cages.
Material Ti-6Al-4V ELI (ASTM F3001); powder bed fusion, solid and porous structures built together; FDA 510(k) K172123 and related.
Reconstruction for issue 579 (grade C): only a GUDID description gives 8 x 34 x 28 mm and 10 deg (AP and lateral order uncertain); the shape and the porous regions are typical for the class.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S4': 'GUDID description: 8 mm, 34 x 28 mm, 10 deg', 'S3': 'ALIF 510(k) summary', 'S1': 'powder bed fusion, Ti-6Al-4V ELI'})
d = {
    'L': Dim(34.0, 'S4 GUDID (stated; AP/lateral order uncertain)', '+-6'),
    'W': Dim(28.0, 'S4 GUDID (stated)', '+-6'),
    'H': Dim(10.4, 'est.: the stated 8 mm taken as the mean height (anterior 10.4 mm at 10 deg over 28 mm)', '+-2'),
    'lordosis': Dim(10.0, 'S4 GUDID (stated)', 'exact', unit="deg"),
    'win_l': Dim(22.0, 'est.: large central vertical cavity', '+-4'),
    'win_w': Dim(14.0, 'est.', '+-3'),
    'tooth_pitch': Dim(1.6, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["W"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    'd-shape', D["L"], D["W"], h_lo, D["H"], lord_axis='y',
    windows=[(0, 1.5, D["win_l"], D["win_w"], 4.0)],
    side_windows=[],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=5.0, inserter_side="+y")
lat = None
part = Part(
    slug=SLUG, name='NuVasive Modulus ALIF, 28 x 34 mm, about 8 mm mean height, 10 deg (AM Ti-6Al-4V ELI)',
    catalog_id=SLUG, material='Ti-6Al-4V ELI', process='powder bed fusion (AM; solid and porous structures built together)', grade='C',
    grade_reason='only a GUDID description gives 8 x 34 x 28 mm and 10 deg (AP and lateral order uncertain); the shape and the porous regions are typical for the class.',
    sources=S, dims=d,
    plausible=['D-shaped outline', 'central cavity', 'teeth', 'inserter hole', 'porous surfaces drawn solid; pore size and porosity are not published'],
    pins_down=['28 x 34 mm and 10 deg (S4); 8 mm (S4, which dimension it is is uncertain)'],
    still_guessed=['which of 8 mm is anterior or mean', 'AP vs lateral order', 'cavity', 'porous layers'],
    min_wall=1.0, min_hole=0.4, section_axis='x',
    method='D-shaped outline, lordotic wedge sized so the mean height is the stated 8 mm, central cavity, teeth.',
    print_note='Fits FT-1 at full size; print the whole cage and the lattice coupon.',
    section_suggestion='Full part fits FT-1; print whole.',
    role='Anterior lumbar interbody spacer placed through the abdomen to hold disc height and graft until the vertebrae fuse.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
