"""Sciaky EBAM titanium wing spar claimed 12 ft (3.7 m) long. Grade D: a plausible I-section spar at the stated length. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'Sciaky to deliver large industrial-scale metal 3D printer to Airbus', 'Quality Magazine', '2016',
           'https://www.qualitymag.com/articles/93730-sciaky-to-deliver-large-industrial-scale-metal-3d-printer-to-airbus',
           'copyrighted, cited only', 'claim of a 12 ft titanium spar (via search summary)'),
]
d = {
    'length': Dim(3700.0, 'S1 (stated 12 ft)', '+-100 mm', unit='mm', note=''),
    'web_h': Dim(300.0, 'est.', '+-100 mm', unit='mm', note=''),
    'web_t': Dim(8.0, 'est.', '+-4 mm', unit='mm', note=''),
    'flange_w': Dim(140.0, 'est.', '+-50 mm', unit='mm', note=''),
    'flange_t': Dim(14.0, 'est.', '+-6 mm', unit='mm', note=''),
    'rib_pitch': Dim(250.0, 'est.', '+-100 mm', unit='mm', note=''),
    'rib_t': Dim(8.0, 'est.', '+-4 mm', unit='mm', note=''),
    'rib_h': Dim(80.0, 'est.', '+-30 mm', unit='mm', note=''),
}
v = lambda k: d[k].value
L, hw, tw, fw, ft = v("length"), v("web_h"), v("web_t"), v("flange_w"), v("flange_t")
web = cq.Workplane("XY").box(L, tw, hw, centered=(False, True, False))
fl_b = cq.Workplane("XY").box(L, fw, ft, centered=(False, True, False))
body = web.union(fl_b).union(fl_b.translate((0, 0, hw - ft)))
x = v("rib_pitch") / 2
while x < L:
    for s in (1, -1):
        body = body.union(cq.Workplane("XY").box(v("rib_t"), (fw - tw) / 2 - 10, v("rib_h"), centered=(True, False, False)).translate((x, tw / 2 if s > 0 else -tw / 2 - ((fw - tw) / 2 - 10), ft)))
    x += v("rib_pitch")
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='sciaky-ebam-ti-wing-spar-12ft', sources=S, dims=d,
    name='Sciaky EBAM titanium wing spar (3.7 m)',
    catalog_id='sciaky-ebam-ti-wing-spar-12ft',
    material='Titanium (Ti-6Al-4V assumed)',
    process='DED-wire-EB (EBAM)',
    grade='D',
    grade_reason='only the 12 ft length claim is available (S1, from a search summary); the spar section is a plausible I-beam with stiffener ribs.',
    plausible=['300 mm web, 140 mm flanges, ribs every 250 mm'],
    pins_down=['12 ft (3.7 m) length'],
    still_guessed=['cross-section, ribs, taper, whether it is a real part'],
    min_wall=8.0,
    min_hole=0.0,
    section_axis='y',
    view=(1, -1, 0.7),
    role='Titanium wing spar claimed by Sciaky as a demonstration of electron-beam additive manufacturing at 12 ft; no flight or certification record found (S1).',
    method='Only the length is available. An I-section spar at 3.7 m with stiffener ribs; low confidence, an envelope.',
    section_suggestion='a 1:6 scale 100 mm slice of the spar section on the T3 plate',
    print_note='3.7 m: impossible on FT-1. EBAM is also not LPBF. Print a **1:6 scale 100 mm length** (50 mm web, 23 mm flanges, 1.3 mm web) on T3 only as a shape check.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=1.5, angtol=0.5)
