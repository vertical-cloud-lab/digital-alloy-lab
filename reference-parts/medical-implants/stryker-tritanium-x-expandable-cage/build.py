"""Stryker Tritanium X TL expandable curved cage, collapsed state (additively manufactured Ti-6Al-4V).
Material Ti-6Al-4V; Laser Rapid Manufacturing (Tritanium In-Growth Technology); FDA 510(k) K183249.
Reconstruction for issue 579 (grade B): 12 x 32 mm and the 8 mm collapsed / 10 mm expanded heights are stated (S2); the expansion mechanism is not public and is not modeled.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S2': 'TL expandable curved cage: 12 x 32 mm, 8 to 10 mm', 'S1': '510(k) summary'})
d = {
    'L': Dim(32.0, 'S2 (stated)', 'exact'),
    'W': Dim(12.0, 'S2 (stated)', 'exact'),
    'H': Dim(8.0, 'S2 (stated collapsed height; 10 mm expanded)', 'exact'),
    'lordosis': Dim(0.0, 'est.: collapsed body modeled without lordosis', '+-6', unit="deg"),
    'radius_k': Dim(0.75, 'est.: arc radius as a fraction of the chord', '+-0.2'),
    'win_l': Dim(8.0, 'est.', '+-2'),
    'win_w': Dim(3.6, 'est.', '+-1'),
    'tooth_pitch': Dim(1.6, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["L"] * math.tan(math.radians(D["lordosis"]))
_bb = medlib.banana_solid(D["L"], D["W"], 4.0, radius=D["L"] * D["radius_k"]).val().BoundingBox()
_yc = (_bb.ymin + _bb.ymax) / 2
def mid_y(x):  # arc midline after the library centers the bounding box
    R = D["L"] * D["radius_k"]
    return -R + math.sqrt(R * R - x * x) - _yc
cage = medlib.interbody_cage(
    'banana', D["L"], D["W"], h_lo, D["H"], lord_axis='x', radius=D["L"] * D["radius_k"],
    windows=[(-6.0, mid_y(-6.0), D["win_l"], D["win_w"], 1.4), (6.0, mid_y(6.0), D["win_l"], D["win_w"], 1.4)],
    side_windows=[],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
lat = medlib.Lattice('voronoi', {'pore_um': (450, 'S1 (Tritanium family, TL) sell sheet: 400-500 um (midpoint)'), 'porosity_pct': (60, 'S1 (Tritanium family, TL) sell sheet: 55-65 % (midpoint)')}, 'Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it')
part = Part(
    slug=SLUG, name='Stryker Tritanium X expandable TL cage, 12 x 32 mm, collapsed 8 mm (AM Ti-6Al-4V)',
    catalog_id=SLUG, material='Ti-6Al-4V', process="LPBF (Stryker's laser rapid manufacturing)", grade='B',
    grade_reason='12 x 32 mm and the 8 mm collapsed / 10 mm expanded heights are stated (S2); the expansion mechanism is not public and is not modeled.',
    sources=S, dims=d,
    plausible=['banana outline', 'two windows', 'teeth', 'the expansion wedge and screw are not modeled: the cage is in its collapsed state; expanded it is 10 mm tall'],
    pins_down=['12 x 32 mm; 8 mm collapsed and 10 mm expanded (S2)'],
    still_guessed=['arc radius', 'windows', 'the whole expansion mechanism', 'lordosis'],
    min_wall=1.0, min_hole=0.4, section_axis='y',
    method='Banana outline, flat 8 mm height (collapsed state), two windows and teeth. Expansion in situ raises the height to 10 mm.',
    print_note='Fits FT-1 at full size; print the whole cage and the lattice coupon.',
    section_suggestion='Full part fits FT-1; print whole.',
    role='Curved cage inserted collapsed through a small opening from behind, then expanded in the disc space to set height; it holds graft while the vertebrae fuse.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
