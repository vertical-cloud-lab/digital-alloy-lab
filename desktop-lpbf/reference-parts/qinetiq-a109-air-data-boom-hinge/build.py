"""QinetiQ A109S air-data boom hinge from recycled titanium, LPBF. Grade D: shape traced from QinetiQ's photo, scale from an assumed bolt size. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'UK pioneers 3D printing of aircraft parts using recycled titanium', 'QinetiQ', '2026-02',
           'https://www.qinetiq.com/en/news/uk-pioneers-3d-printing-of-aircraft-parts-using-recycled-titanium',
           'copyrighted, cited only', 'photo of the hinge fitted to the A109S (shape traced; private copy in the vendor cache), no dimensions; titanium recovered from decommissioned aircraft, 98 % recycled'),
]
d = {
    'hex': Dim(9.5, 'assumed: the bolts are #10 (3/16 in) with 3/8 in hex heads; the scale for every photo measurement below', '+-25 %', unit='mm', note='no dimension is published'),
    'frame_l': Dim(75.0, 'S1 photo: 7.9 hex widths corner bolt to corner bolt, scaled from the assumed hex', '+-25 %', unit='mm', note=''),
    'frame_w': Dim(38.0, 'est.: S1 photo, foreshortened (about 4 hex widths)', '+-30 %', unit='mm', note=''),
    'frame_t': Dim(5.0, 'est.: S1 photo edge', '+-2 mm', unit='mm', note=''),
    'corner_r': Dim(9.0, 'S1 photo: rounded ends', '+-4 mm', unit='mm', note=''),
    'win_l': Dim(36.0, 'S1 photo: window in the frame, about half its length', '+-30 %', unit='mm', note=''),
    'win_w': Dim(14.0, 'est.: S1 photo, foreshortened', '+-5 mm', unit='mm', note=''),
    'lug_l': Dim(43.0, 'S1 photo: lug block 4.5 hex widths long', '+-25 %', unit='mm', note=''),
    'lug_h': Dim(21.0, 'S1 photo: lug block 2.2 hex widths tall', '+-25 %', unit='mm', note=''),
    'lug_t': Dim(11.0, 'est.: lug block thickness, not visible', '+-4 mm', unit='mm', note=''),
    'bolt_sp': Dim(17.0, 'S1 photo: the two lug bolts 1.8 hex widths apart', '+-25 %', unit='mm', note=''),
    'bolt': Dim(5.0, 'assumed: #10 bolt clearance hole', '+-0.5 mm', unit='mm', note=''),
    'end_inset': Dim(8.0, 'S1 photo: corner bolts near the rounded ends', '+-3 mm', unit='mm', note=''),
}
v = lambda k: d[k].value
FL, FW, FT = v("frame_l"), v("frame_w"), v("frame_t")
# frame plate with rounded ends, a central window and a bolt hole at each end (it sits on the painted base mount)
frame = cq.Workplane("XY").box(FL, FW, FT, centered=(True, True, False)).edges("|Z").fillet(v("corner_r"))
window = cq.Workplane("XY").box(v("win_l"), v("win_w"), FT + 2, centered=(True, True, False)).edges("|Z").fillet(3).translate((0, 0, -1))
frame = frame.cut(window)
frame = frame.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(-FL / 2 + v("end_inset"), 0), (FL / 2 - v("end_inset"), 0)]).circle(v("bolt") / 2).extrude(FT + 2))
# lug block standing on the frame's front edge; the boom arm's end is bolted to it with two bolts through its thickness
LL, LH, LT = v("lug_l"), v("lug_h"), v("lug_t")
y0 = -FW / 2
lug = cq.Workplane("XY").box(LL, LT, LH + 1, centered=(True, False, False)).translate((0, y0, FT - 1)).edges("|Y and >Z").fillet(4)
body = frame.union(lug)
zb = FT + 0.55 * LH
for x in (-v("bolt_sp") / 2, v("bolt_sp") / 2):
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("bolt") / 2, LT + 10, cq.Vector(x, y0 - 5, zb), cq.Vector(0, 1, 0))))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='qinetiq-a109-air-data-boom-hinge', sources=S, dims=d,
    name='QinetiQ A109S air-data boom hinge (recycled titanium)',
    catalog_id='qinetiq-a109-air-data-boom-hinge',
    material='Titanium recovered from decommissioned aircraft (98 % recycled); Ti-6Al-4V assumed',
    process='LPBF',
    grade='D',
    grade_reason="S1's photo of the fitted hinge gives its layout (a frame plate with a central window and a lug block that takes the boom arm's two bolts), but no dimension is published; the scale rests on an assumed #10 bolt.",
    plausible=['the lug block thickness and the frame width (both foreshortened or hidden in the photo)', 'the lug standing square to the frame', 'every size, through the assumed bolt'],
    pins_down=['titanium, hinge part of an air-data boom on an A109S helicopter'],
    still_guessed=['the scale (an assumed #10 bolt)', 'which parts of the fitting are printed: the painted base mount under it is taken to be a separate part'],
    min_wall=5.0,
    min_hole=5.0,
    section_axis='x',
    view=(1, -1, 0.8),
    role='Hinge part on the air-data boom of a Leonardo A109S helicopter (S1), printed from titanium recovered from scrapped aircraft; announced by QinetiQ in 2026 (S1).',
    method="QinetiQ's photo of the hinge fitted to the A109S (S1; private copy, not reproduced) shows a titanium frame plate with rounded ends and a central window, bolted at each end onto a painted base mount, and a lug block on its front edge that takes the boom arm's end with two bolts. Lengths are measured in the photo in bolt-head widths and scaled from an assumed #10 bolt (3/8 in hex), so the scale is only as good as that assumption (+-25 %); the frame width and lug thickness are foreshortened or hidden and are estimates.",
    section_suggestion='the lug block with its two bolt holes and the frame under it, cut to 11 mm tall, on the T3 plate at full size',
    print_note='About 75 x 38 x 26 mm: the lug stands 21 mm above the frame, above FT-1 build heights, so the whole part fits only at about 0.46x (D40); at full size, the frame plate (5 mm thick) with an 11 mm slice of the lug fits on T3. Titanium is not an FT-1 alloy; use 316L for geometry.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.04, angtol=0.2)
