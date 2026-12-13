"""B-1 bomber cold-spray repairs of hydraulic lines and panels. Grade D: a hydraulic tube with a cold-sprayed sleeve and a skin panel coupon with a patched pocket. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'Army researchers develop cold-spray system, transition to industry', 'US Army', '2015-05',
           'https://www.army.mil/article/148465/Army_researchers_develop_cold_spray_system__transition_to_industry/',
           'US-gov public domain', 'B-1 repairs (hydraulic lines and panels) in service about 3,000 flight hours; text only, no certification'),
]
d = {
    'tube_od': Dim(19.05, 'est.: 3/4 in hydraulic tube', '+-6 mm', unit='mm', note=''),
    'tube_wall': Dim(1.2, 'est.', '+-0.5 mm', unit='mm', note=''),
    'tube_len': Dim(120.0, 'est.', '+-40 mm', unit='mm', note=''),
    'sleeve_len': Dim(30.0, 'est.: sprayed repair band', '+-15 mm', unit='mm', note=''),
    'sleeve_thk': Dim(1.0, 'est.', '+-0.6 mm', unit='mm', note=''),
    'panel_l': Dim(90.0, 'est.', '+-40 mm', unit='mm', note=''),
    'panel_w': Dim(60.0, 'est.', '+-25 mm', unit='mm', note=''),
    'panel_t': Dim(2.0, 'est.: skin panel', '+-0.8 mm', unit='mm', note=''),
    'patch_dia': Dim(24.0, 'est.', '+-10 mm', unit='mm', note=''),
    'patch_depth': Dim(1.0, 'est.', '+-0.6 mm', unit='mm', note=''),
}
v = lambda k: d[k].value
Ro = v("tube_od") / 2
tube = cq.Workplane("YZ").circle(Ro).circle(Ro - v("tube_wall")).extrude(v("tube_len")).translate((-v("tube_len") / 2, 0, 0))
band = cq.Workplane("YZ").circle(Ro + v("sleeve_thk")).circle(Ro + 0.15).extrude(v("sleeve_len")).translate((-v("sleeve_len") / 2, 0, 0))
off = (0, 0, 0)
panel = cq.Workplane("XY").box(v("panel_l"), v("panel_w"), v("panel_t"), centered=(True, True, False)).translate((0, 50, -35))
panel = panel.cut(cq.Workplane("XY").workplane(offset=-35 + v("panel_t") - v("patch_depth")).center(0, 50).circle(v("patch_dia") / 2).extrude(v("patch_depth") + 1))
patch = cq.Workplane("XY").workplane(offset=-35 + v("panel_t") - v("patch_depth") + 0.15).center(0, 50).circle(v("patch_dia") / 2 - 0.15).extrude(v("patch_depth") - 0.15 + 0.3)
SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound([tube.val(), band.val(), panel.val(), patch.val()]))

part = Part(
    slug='b1-cold-spray-hydraulic-line-and-panel-repairs', sources=S, dims=d,
    name='B-1 cold-spray repair coupons: hydraulic tube sleeve and skin panel patch',
    catalog_id='b1-cold-spray-hydraulic-line-and-panel-repairs',
    material='Hydraulic tube and panel alloys not stated; aluminum stand-in',
    process='Cold spray (repair)',
    grade='D',
    grade_reason='S1 is text only and gives no geometry; the two coupons are envelopes of the repair types it names.',
    plausible=['a 3/4 in tube with a 30 mm sprayed band', 'a 90 x 60 x 2 mm skin panel with a patched 24 mm pocket', 'all dimensions'],
    pins_down=['Army cold-spray repairs of B-1 hydraulic lines and panels flew about 3,000 hours (S1)'],
    still_guessed=['everything geometric'],
    min_wall=1.2,
    min_hole=None,
    section_axis='y',
    view=(1, -1, 0.7),
    role='Cold-spray repairs applied to B-1 hydraulic lines and panels; in service for about 3,000 flight hours, no formal certification (S1).',
    method='Two repair coupons: a hydraulic tube with a cold-sprayed sleeve band, and a skin panel with a blended-out pocket filled by a deposit (separate solids). All sizes are estimates.',
    section_suggestion='the 90 x 60 x 2 mm panel patch coupon at full size on the T3 plate (60 mm is wider than 51 mm, so print a 50 x 50 mm square)',
    print_note='The tube is 120 mm long and the panel 90 x 60 mm; neither fits T3 (112 x 51 mm) whole except the tube lying down (120 mm too long). Print the **tube cut to 100 mm** and a **50 x 50 mm panel with the patch** at full size. The 2 mm panel and 1.2 mm tube wall are above the 0.4 mm threshold but thin plates warp, so add a base.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
