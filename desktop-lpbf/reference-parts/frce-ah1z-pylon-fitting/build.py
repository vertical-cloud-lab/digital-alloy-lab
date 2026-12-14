"""FRCE AH-1Z Viper weapons-pylon fitting, aluminum LPBF (first flight-certified metal AM part at FRC East). Grade C: scaled from a DVIDS photo of the part in a gloved hand. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'FRCE delivers first metal 3D printed parts to fleet', 'US Navy Fleet Readiness Center East (via DVIDS)', '2026-04-27',
           'https://www.dvidshub.net/news/563693/frce-delivers-first-metal-3d-printed-parts-fleet',
           'US-gov public domain (DVIDS Navy photo)', 'photo of the part in a nitrile-gloved hand (scale), aluminum, AH-1Z pylon attachment point'),
    Source('S2', 'US Navy depot delivers first flight-certified metal 3D printed parts to fleet', 'VoxelMatters', '2026-05-01',
           'https://www.voxelmatters.com/us-navy-depot-delivers-first-flight-certified-metal-3d-printed-parts-to-fleet/',
           'copyrighted, cited only', 'non-flight-critical certification context'),
]
d = {
    'lug_len': Dim(50.0, 'S1 photo, scaled from the glove (palm across the knuckles taken as 85 mm, about 0.18 mm per pixel; part is foreshortened)', '+-8 mm', unit='mm', note=''),
    'tab_w': Dim(17.0, 'S1 photo, same scaling', '+-3 mm', unit='mm', note=''),
    'thk': Dim(3.0, 'S1 photo, edge seen against the fingers', '+-1 mm', unit='mm', note=''),
    'step_h': Dim(3.0, 'S1 photo: the bushing end is a raised pad about one thickness above the tail', '+-1.5 mm', unit='mm', note=''),
    'pad_len': Dim(22.0, 'S1 photo', '+-4 mm', unit='mm', note=''),
    'bush_od': Dim(9.0, 'S1 photo, brass bushing about 50 px', '+-2 mm', unit='mm', note=''),
    'bush_id': Dim(5.0, 'est.: bushing bore', '+-1 mm', unit='mm', note=''),
    'tail_hole': Dim(4.5, 'S1 photo, about 25 px', '+-1 mm', unit='mm', note=''),
    'tail_hole_x': Dim(15.0, 'S1 photo: hole centered in the tail', '+-3 mm', unit='mm', note=''),
}
v = lambda k: d[k].value
L, W, T, H = v("lug_len"), v("tab_w"), v("thk"), v("step_h")
plate = cq.Workplane("XY").rect(L, W).extrude(T).translate((0, 0, 0))
pad = cq.Workplane("XY").workplane(offset=T).center(-L / 2 + v("pad_len") / 2, 0).rect(v("pad_len"), W).extrude(H)
body = plate.union(pad).edges("|Z").fillet(2.5)
bx = -L / 2 + v("pad_len") / 2
body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(bx, 0).circle(v("bush_id") / 2).extrude(T + H + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(L / 2 - v("tail_hole_x") / 1.5, 0).circle(v("tail_hole") / 2).extrude(T + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='frce-ah1z-pylon-fitting', sources=S, dims=d,
    name='AH-1Z Viper weapons-pylon fitting (FRCE)',
    catalog_id='frce-ah1z-pylon-fitting',
    material='Aluminum powder (alloy not stated); AlSi10Mg stand-in',
    process='LPBF',
    grade='C',
    grade_reason='outline, thickness and hole sizes are scaled from one DVIDS photo with a gloved hand for scale (S1); the bushing is modeled as a plain bore; the underside is not visible (D).',
    plausible=['part thickness and the step height of the raised pad', 'the bushing seat (brass bushing not modeled, a plain 5 mm bore)', 'the unseen underside, drawn flat', 'corner radii'],
    pins_down=['overall envelope about 50 x 17 x 6 mm, so it prints at full size on FT-1'],
    still_guessed=['thickness, exact outline, the bushing seat, the engraved marking on the tail'],
    min_wall=2.0,
    min_hole=4.5,
    section_axis='y',
    view=(1, -1, 0.9),
    role="Weapons pylon attachment fitting for the AH-1Z Viper helicopter; the depot's first flight-certified metal AM part (S1), delivered to the H-1 support team in early 2025.",
    method="1. The DVIDS photo (public domain) shows a small gray tab in a nitrile glove: a raised oval pad at one end holding a brass bushing, a flat tail with one through hole, engraved 'NOT FOR FLIGHT' text.\n2. Scale: the glove's palm width across the knuckles taken as 85 mm gives about 0.18 mm per pixel; the tab is about 250 px long (foreshortened), so about 50 mm, 17 mm wide.\n3. Built as a 3 mm plate with a 3 mm raised pad at the bushing end, 5 mm bushing bore and a 4.5 mm tail hole. Hand scale gives +-15 % on lengths.\n",
    section_suggestion='the whole fitting at full size (50 x 17 x 6 mm) on the T3 plate',
    print_note='Fits FT-1 **full size** on the T3 plate lying flat (11 mm builds, part 6 mm tall); several can be nested. The 3 mm plate and 4.5 mm hole are well above the resolution limits. Print in AlSi10Mg; the printed bushing bore will need reaming if you want to press a bushing in.',
    images=[('ref-dvids-563693-pylon-fitting.jpg', 'S1', 'US Navy photo via DVIDS (public domain; check the credit line on the DVIDS page)', 'the AH-1Z pylon fitting in a gloved hand, used for scaling')],
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.2)
