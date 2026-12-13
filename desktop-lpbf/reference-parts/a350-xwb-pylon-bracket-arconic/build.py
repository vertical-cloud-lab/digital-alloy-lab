"""Airbus A350 XWB engine-pylon titanium bracket (Arconic, LPBF Ti-6Al-4V). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', 'First titanium 3D-printed part installed into serial production aircraft', 'Airbus', '2017-09-13', 'https://airbus.com/en/newsroom/press-releases/2017-09-first-titanium-3d-printed-part-installed-into-serial-production', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S2', 'Arconic and Airbus achieve 3D printing first (via search summary)', 'Arconic', '2017-09', 'https://arconic.com/-/arconic-and-airbus-achieve-3d-printing-first', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S3', 'Pioneering bionic 3D printing', 'Airbus', '2016-03-03', 'https://www.airbus.com/en/newsroom/news/2016-03-pioneering-bionic-3d-printing', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'base_len': Dim(160, 'est.: plausible, no published value; pylon fittings of this type are about 15 cm', '+-40 %'),
    'base_w': Dim(90, 'est.: plausible, no published value', '+-40 %'),
    'base_t': Dim(10, 'est.: plausible, no published value', '+-50 %'),
    'lug_h': Dim(60, 'est.: plausible, no published value', '+-40 %'),
    'lug_t': Dim(10, 'est.: plausible, no published value', '+-50 %'),
    'lug_gap': Dim(24, 'est.: plausible, no published value', '+-50 %'),
    'pin_dia': Dim(20, 'est.: plausible, no published value', '+-40 %'),
    'bolt_dia': Dim(8.5, 'est.: plausible, no published value', '+-30 %'),
    'rib_t': Dim(4, 'est.: plausible, no published value', '+-50 %'),
    'skin_pocket': Dim(3, 'est.: plausible, no published value', '+-50 %'),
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


L, W, T = v("base_len"), v("base_w"), v("base_t")
base = cq.Workplane("XY").box(L, W, T, centered=(True, True, False))
base = base.edges("|Z").fillet(10)
base = base.faces(">Z").workplane().rarray(L - 24, W - 24, 2, 2).hole(v("bolt_dia"))
lh, lt, gap = v("lug_h"), v("lug_t"), v("lug_gap")
lugs = []
for s in (-1, 1):
    y = s * (gap / 2 + lt / 2)
    lug = (cq.Workplane("XZ").center(0, T).moveTo(-28, 0).lineTo(28, 0).lineTo(16, lh - 14)
           .threePointArc((0, lh + 4), (-16, lh - 14)).close().extrude(lt / 2, both=True).translate((0, y, 0)))
    lug = lug.cut(cq.Workplane("XZ").center(0, T + lh - 14).circle(v("pin_dia") / 2).extrude(100, both=True))
    lugs.append(lug)
ribs = []
for x in (-1, 1):
    ribs.append(cq.Workplane("XY").box(v("rib_t"), W - 20, 30, centered=(True, True, False)).translate((x * 50, 0, T)))
assy = fuse([base] + lugs + ribs)
# lightening pockets in the base's underside, leaving a 3 mm skin
for x in (-1, 1):
    assy = assy.cut(cq.Workplane("XY").box(60, W - 36, T - v("skin_pocket"), centered=(True, True, False)).translate((x * 50, 0, 0)))

part = Part(
    slug="a350-xwb-pylon-bracket-arconic",
    name='A350 XWB engine pylon titanium bracket (clevis bracket envelope)',
    catalog_id="a350-xwb-pylon-bracket-arconic",
    material='Ti-6Al-4V',
    process='LPBF',
    grade="D",
    grade_reason='no dimensions or drawings are published; only press photos (S1 to S3). The envelope and the clevis-bracket form are typical for a pylon fitting and are estimates.',
    sources=S,
    dims=d,
    plausible=['the whole shape: a base plate, two pin lugs, ribs and underside lightening pockets (press photos show an organic, topology-optimized bracket with no dimension)'],
    pins_down=['Arconic and Airbus say it is a titanium bracket in the A350 XWB engine pylon, printed by LPBF'],
    still_guessed=['every dimension; the real part is likely organic with thin ribs'],
    min_wall=3.0,
    min_hole=8.5,
    section_axis='y',
    view=(1, -1.2, 0.9),
    role='Small structural bracket inside the engine pylon that joins wing and engine; the first titanium AM part installed into a serial Airbus aircraft (2017).',
    method='No geometry is published. A generic clevis bracket envelope (160 x 90 mm base, two 10 mm lugs with a 20 mm pin bore, two ribs, pocketed underside) stands in, sized to a typical pylon fitting.',
    section_suggestion='a 100 x 50 mm cut of the 10 mm pocketed base plate (3 mm skin, 4 mm ribs) at full size on T3',
    print_note='At 160 x 90 x 74 mm the bracket does not fit full size; the whole part goes on the D40 plate at about 0.2 scale (the 20 mm pin bore becomes 4 mm, the 4 mm ribs 0.8 mm). Better: print the pocketed base-plate section (100 x 50 x 10 mm) full size on T3 to test the 3 mm skin over pockets. Ti-6Al-4V is not an FT-1 alloy yet; use AlSi10Mg or 316L for geometry.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
