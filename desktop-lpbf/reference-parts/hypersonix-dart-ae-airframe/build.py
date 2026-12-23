"""Hypersonix DART AE all-printed hypersonic airframe, envelope only. Grade D: plausible waverider-style hollow shell at the stated 3 m length. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'DART AE', 'Hypersonix', '2026',
           'https://hypersonix.com/dart-ae/',
           'copyrighted, cited only', 'stated length (3 m) and mass; the first entirely 3D-printed airframe of a hypersonic launch vehicle'),
    Source('S2', 'Cassowary Vex mission success', 'US Defense Innovation Unit', '2026',
           'https://diu.mil/latest/cassowary-vex-mission-success-diu-achieves-suborbital-launch-of-hypersonic',
           'US-gov public domain', 'mission summary (search summary only)'),
]
d = {
    'length': Dim(3000.0, 'S1 (stated 3 m; trade press gives 3.5 m)', '+-500 mm', unit='mm', note=''),
    'body_w': Dim(420.0, 'est.: fuselage width', '+-40 %', unit='mm', note=''),
    'body_h': Dim(260.0, 'est.: fuselage height', '+-40 %', unit='mm', note=''),
    'span': Dim(900.0, 'est.: wing span (declared but the wings are not drawn; body only)', '+-40 %', unit='mm', note=''),
    'wall': Dim(3.0, 'est.: printed skin', 'unknown', unit='mm', note=''),
    'duct_w': Dim(140.0, 'est.: scramjet flowpath width', '+-50 %', unit='mm', note=''),
    'duct_h': Dim(70.0, 'est.', '+-50 %', unit='mm', note=''),
    'nose_len': Dim(900.0, 'est.: forebody ramp length', '+-40 %', unit='mm', note=''),
}
v = lambda k: d[k].value
Lx, Bw, Bh, Sp, T = v("length"), v("body_w"), v("body_h"), v("span"), v("wall")
def shell_solid(off):
    hw, hh = Bw / 2 - off, Bh / 2 - off
    # side profile (X, Z): pointed nose, ramp, flat top, blunt tail
    prof = [(off, 0), (v("nose_len"), hh), (Lx - 300, hh), (Lx - off, hh * 0.8), (Lx - off, -hh), (v("nose_len") * 0.8, -hh * 0.9)]
    side = cq.Workplane("XZ").polyline(prof).close().extrude(hw * 2, both=False).translate((0, hw, 0))
    plan = [(off, 0), (v("nose_len"), hw), (Lx - 600, hw), (Lx - 300, Sp / 2 - off), (Lx - off, Sp / 2 - off), (Lx - off, -(Sp / 2 - off)), (Lx - 300, -(Sp / 2 - off)), (Lx - 600, -hw), (v("nose_len"), -hw)]
    top = cq.Workplane("XY").polyline(plan).close().extrude(2 * hh + 10).translate((0, 0, -hh - 5))
    return side.intersect(top)
outer = shell_solid(0.0)
inner = shell_solid(T)
body = outer.cut(inner)
duct = cq.Workplane("XY").box(Lx - 1200, v("duct_w"), v("duct_h"), centered=(False, True, True)).translate((v("nose_len") + 100, 0, -Bh * 0.18))
body = body.cut(duct)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='hypersonix-dart-ae-airframe', sources=S, dims=d,
    name='Hypersonix DART AE airframe (3 m envelope)',
    catalog_id='hypersonix-dart-ae-airframe',
    material='High-temperature alloys; Inconel 718 reported for the printed engine (trade press)',
    process='Metal AM (process not stated)',
    grade='D',
    grade_reason='only the 3 m length and the all-printed claim are stated (S1); the outline is a plausible hypersonic wedge body with wedge fuselage.',
    plausible=['body 420 x 260 mm (wings not drawn), 3 mm skin, a through-flow duct', 'all outlines (the OEM photos are copyrighted and not used)'],
    pins_down=['3 m overall length (3.5 m in some trade press)'],
    still_guessed=['everything but the length'],
    min_wall=3.0,
    min_hole=70.0,
    section_axis='y',
    view=(1, -1, 0.9),
    role='Airframe of the DART AE hypersonic test vehicle, described by Hypersonix as the first entirely 3D-printed airframe of a hypersonic launch vehicle; flew on a DIU-supported suborbital launch in 2026 (S1, S2).',
    method='Only length is stated. A hollow shell is built by intersecting a side profile with a swept planform, minus the same with 3 mm inward offsets, plus a rectangular duct through the body; sizes are guesses.',
    section_suggestion='a 40 x 40 mm patch of the 3 mm skin with one rib (full size) on the D40 plate',
    print_note='3 m long: impossible on FT-1 whole (best scale about 0.01). Print a **flat 3 mm skin coupon with a 2 mm rib** at full size as a thin-wall test, or a 1:30 model (100 mm long) as a shape check on T3, where the 3 mm skin becomes 0.1 mm (below resolution).',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=3.0, angtol=0.5)
