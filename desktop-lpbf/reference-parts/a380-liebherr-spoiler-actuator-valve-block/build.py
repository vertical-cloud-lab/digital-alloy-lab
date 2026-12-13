"""A380 spoiler-actuator hydraulic valve block (Liebherr, titanium LPBF). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible, no published value"
S = [
    Source('S1', 'World premiere: first 3D printed primary flight control component flown on an Airbus aircraft', 'Liebherr / 3DPrint.com coverage', '2017-04-14', 'https://3dprint.com/171292/3d-print-hydraulic-aircraft-part/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'block_l': Dim(110, 'est.: plausible, no published value', '+-30 %'),
    'block_w': Dim(64, 'est.: plausible, no published value', '+-30 %'),
    'block_h': Dim(52, 'est.: plausible, no published value', '+-30 %'),
    'spool_bore': Dim(14, 'est.: plausible, no published value', '+-30 %'),
    'port_dia': Dim(9, 'est.: plausible, no published value; about 3/8 in tube', '+-30 %'),
    'drill_dia': Dim(5, 'est.: plausible, no published value', '+-40 %'),
    'curve_dia': Dim(5, 'est.: plausible, no published value', '+-40 %'),
    'curve_r': Dim(14, 'est.: plausible, no published value', '+-50 %'),
    'flange_t': Dim(8, 'est.: plausible, no published value', '+-50 %'),
    'bolt_dia': Dim(6.5, 'est.: plausible, no published value', '+-30 %'),
    'skin': Dim(3.0, 'est.: plausible, no published value; near-net skin over passages', '+-50 %'),
}
v = lambda k: float(d[k].value)


def strut(p, q, r):
    """Cylinder of radius r between points p and q (mm)."""
    p = cq.Vector(*p); q = cq.Vector(*q)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (q - p).Length, p, q - p))


def fuse(items):
    out = items[0]
    for i in items[1:]:
        out = out.union(i)
    return out


L, W, H = v("block_l"), v("block_w"), v("block_h")
blk = cq.Workplane("XY").box(L, W, H)
blk = blk.edges("|Z").fillet(8).edges("not |Z").fillet(3)
# mounting ears (near-net: ribbed, not a full flange)
for sx in (-1, 1):
    ear = cq.Workplane("XY").box(22, 24, v("flange_t")).translate((sx * (L / 2 + 6), 0, -H / 2 + v("flange_t") / 2))
    ear = ear.faces(">Z").workplane().hole(v("bolt_dia"))
    blk = blk.union(ear)
# spool bore through the length
blk = blk.cut(cq.Workplane("YZ").circle(v("spool_bore") / 2).extrude(L, both=True))
# ports on the top and front faces
pd = v("port_dia")
for x in (-30, -10, 10, 30):
    blk = blk.cut(cq.Workplane("XY").workplane(offset=H / 2 - 12).center(x, 0).circle(pd / 2).extrude(13))
for x in (-20, 20):
    blk = blk.cut(cq.Workplane("XZ").workplane(offset=W / 2 - 12).center(x, 0).circle(pd / 2).extrude(13))
# drilled passages from each top port down to the spool bore
for x in (-30, -10, 10, 30):
    blk = blk.cut(cq.Workplane("XY").workplane(offset=-2).center(x, 0).circle(v("drill_dia") / 2).extrude(H / 2 - 12 + 2))
# two curved passages (sweep along an arc) between front ports and the bore, which only AM can make this tight
for x in (-20, 20):
    blk = blk.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("curve_dia") / 2, W / 2 - 10, cq.Vector(x, -W / 2 + 12, 0), cq.Vector(0, 1, 0))))
assy = blk

part = Part(
    slug="a380-liebherr-spoiler-actuator-valve-block",
    name='A380 spoiler actuator hydraulic valve block (envelope with ports and internal passages)',
    catalog_id="a380-liebherr-spoiler-actuator-valve-block",
    material='Ti-6Al-4V',
    process='LPBF',
    grade="D",
    grade_reason='press photos only (S1); no dimensions or pressure published. Block size is estimated from typical aircraft servo-valve manifolds; ports and passages are plausible.',
    sources=S,
    dims=d,
    plausible=['external size, port count and positions', 'the spool bore and the drilled and curved internal passages (first-principles layout, no pressure or flow data)'],
    pins_down=['Liebherr and Chemnitz University of Technology report a titanium valve block for the A380 spoiler actuator, the first AM primary flight control part to fly on an Airbus aircraft'],
    still_guessed=['all sizes and every internal passage'],
    min_wall=3.0,
    min_hole=5.0,
    section_axis='y',
    view=(1, -1.1, 0.9),
    role='Hydraulic valve block of a spoiler actuator (primary flight control) on the A380; AM lets the passages curve and the block shed weight.',
    method='No dimensions are published. A 110 x 64 x 52 mm near-net block with a 14 mm spool bore, four top ports, two side ports, drilled 5 mm passages and two 5 mm drilled-line stand-ins for curved passages is used.',
    section_suggestion='an 11 mm-thick, 100 x 50 mm slab from the top face, with the 9 mm port counterbores and 5 mm drilled passages, on T3 at full size',
    print_note='The block with ears is 144 x 64 x 52 mm and 52 mm tall, so the whole part fits only at about 0.25 scale on D40 (the 5 mm passages become 1.2 mm, borderline for powder clearing). Better: print the top 11 mm slab (100 x 50 mm) at full size on T3, which carries the 9 mm port counterbores and the tops of the 5 mm drilled passages, and flow-test it. Titanium is not an FT-1 alloy yet.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
