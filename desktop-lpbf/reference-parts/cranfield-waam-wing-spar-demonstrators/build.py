"""Cranfield WAAM titanium wing spar demonstrator (1.2 m, not flown). Grade D: an I-section spar with stiffener ribs sized to the reported length and mass. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'WAAMMat', 'Cranfield University', 'unknown',
           'https://www.cranfield.ac.uk/case-studies/waammat',
           'copyrighted, cited only', 'stated lengths: 1.2 m titanium and over 2.5 m aluminum demonstrators'),
    Source('S2', 'Wire + Arc Additive Manufacturing (review) and WAAM3D article', 'Materials Science and Technology (Taylor & Francis); Metal AM magazine', '2016',
           'https://www.tandfonline.com/doi/full/10.1179/1743284715Y.0000000073',
           'copyrighted, cited only', '1.2 m, 20 kg Ti-6Al-4V fast-jet wing spar (via search summary, unverified)'),
]
d = {
    'length': Dim(1200.0, 'S1 (stated 1.2 m)', '+-30 mm', unit='mm', note=''),
    'web_h': Dim(200.0, 'est.', '+-60 mm', unit='mm', note=''),
    'web_t': Dim(6.0, 'est.', '+-3 mm', unit='mm', note=''),
    'flange_w': Dim(100.0, 'est.', '+-30 mm', unit='mm', note=''),
    'flange_t': Dim(12.0, 'est.: tuned so mass is about 20 kg', '+-3 mm', unit='mm', note=''),
    'rib_pitch': Dim(100.0, 'est.', '+-40 mm', unit='mm', note=''),
    'rib_t': Dim(6.0, 'est.', '+-3 mm', unit='mm', note=''),
    'rib_h': Dim(60.0, 'est.', '+-20 mm', unit='mm', note=''),
}
v = lambda k: d[k].value
L, hw, tw, fw, ft = v("length"), v("web_h"), v("web_t"), v("flange_w"), v("flange_t")
web = cq.Workplane("XY").box(L, tw, hw, centered=(False, True, False))
fl_b = cq.Workplane("XY").box(L, fw, ft, centered=(False, True, False))
fl_t = fl_b.translate((0, 0, hw - ft))
body = web.union(fl_b).union(fl_t)
x = v("rib_pitch") / 2
while x < L:
    for s in (1, -1):
        body = body.union(cq.Workplane("XY").box(v("rib_t"), (fw - tw) / 2 - 8, v("rib_h"), centered=(True, False, False)).translate((x, tw / 2 if s > 0 else -tw / 2 - ((fw - tw) / 2 - 8), ft)))
    x += v("rib_pitch")
SHAPE = cq.Workplane("XY").add(body.val())
mass_kg = body.val().Volume() * 4.43e-6

part = Part(
    slug='cranfield-waam-wing-spar-demonstrators', sources=S, dims=d,
    name='Cranfield WAAM titanium wing spar demonstrator (1.2 m)',
    catalog_id='cranfield-waam-wing-spar-demonstrators',
    material='Ti-6Al-4V (titanium part); aluminum for the 2.5 m part (not drawn)',
    process='WAAM (wire + arc DED)',
    grade='D',
    grade_reason='only the lengths (1.2 m titanium, over 2.5 m aluminum) are stated (S1); the I-section with ribs is a plausible shape tuned to about 20 kg (S2, unverified).',
    plausible=['200 mm web, 100 mm flanges, stiffener ribs every 100 mm', 'the over-2.5 m aluminum spar is not drawn'],
    pins_down=['1.2 m length of the titanium demonstrator; about 20 kg reported'],
    still_guessed=['cross-section, rib layout, taper'],
    min_wall=6.0,
    min_hole=None,
    section_axis='y',
    view=(1, -1, 0.7),
    role='Demonstrator wing spars built by Cranfield by wire + arc additive manufacturing (1.2 m titanium, over 2.5 m aluminum); a research demonstration, not flown (S1).',
    method="A constant I-section spar at the stated 1.2 m length, flanges 100 x 12 mm, web 6 mm, with stiffener ribs every 100 mm, sized so the mass is near the reported 20 kg (S2, unverified). WAAM's as-built surface is rough and the real part is machined, so these are net dimensions.",
    section_suggestion='a 100 mm long, 1:5 scale spar section (20 mm flanges, 40 mm web) on the T3 plate; the full-size web does not fit',
    print_note='Full size is 1200 x 100 x 200 mm, impossible on FT-1. A **1:5 scale 100 mm long section** (20 mm flanges, 40 mm web, 1.2 mm web wall, 2.4 mm flanges) fits T3 on its side. LPBF is not the process here (WAAM), so this only checks the geometry.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.8, angtol=0.5)
