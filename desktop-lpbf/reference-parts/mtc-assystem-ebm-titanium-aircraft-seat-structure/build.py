"""Topology-optimized titanium aircraft seat structure (MTC and Assystem, EBM). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', 'Next Generation Additively Manufactured Aircraft Seat Structure', 'Manufacturing Technology Centre', '', 'https://the-mtc.org/case-studies/next-generation-additively-manufactured-aircraft-seat-structure/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'height': Dim(260, 'est.: plausible, no published value', '+-30 %'),
    'foot_len': Dim(170, 'est.: plausible, no published value', '+-30 %'),
    'foot_w': Dim(90, 'est.: plausible, no published value', '+-30 %'),
    'foot_t': Dim(12, 'est.: plausible, no published value', '+-40 %'),
    'top_w': Dim(110, 'est.: plausible, no published value', '+-30 %'),
    'strut_r': Dim(10, 'est.: plausible, no published value; EBM prefers fat struts', '+-40 %'),
    'lug_od': Dim(46, 'est.: plausible, no published value', '+-30 %'),
    'lug_bore': Dim(20, 'est.: plausible, no published value', '+-30 %'),
    'bolt_dia': Dim(9, 'est.: plausible, no published value', '+-30 %'),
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


H, FL, FW, FT = v("height"), v("foot_len"), v("foot_w"), v("foot_t")
foot = cq.Workplane("XY").box(FL, FW, FT, centered=(True, True, False)).edges("|Z").fillet(10)
foot = foot.faces(">Z").workplane().rarray(FL - 30, FW - 30, 2, 2).hole(v("bolt_dia"))
r = v("strut_r")
# nodes: four on the foot corners, two inner mid nodes, two top lug nodes
a = [(-FL / 2 + 25, -FW / 2 + 22, FT), (FL / 2 - 25, -FW / 2 + 22, FT), (-FL / 2 + 25, FW / 2 - 22, FT), (FL / 2 - 25, FW / 2 - 22, FT)]
m = [(-18, -22, H * 0.5), (18, -22, H * 0.5), (-18, 22, H * 0.5), (18, 22, H * 0.5)]
t = [(-v("top_w") / 2 + 25, 0, H - 20), (v("top_w") / 2 - 25, 0, H - 20)]
st = []
for i, p in enumerate(a):
    st.append(strut(p, m[i], r))
for p, q in ((0, 1), (2, 3), (0, 2), (1, 3), (0, 3), (1, 2)):
    st.append(strut(m[p], m[q], r * 0.7))
for i, p in enumerate(m):
    st.append(strut(p, t[0 if p[0] < 0 else 1], r * 0.9))
st.append(strut(t[0], t[1], r))
lugs = []
for x in (t[0][0], t[1][0]):
    lg = cq.Workplane("XZ").center(x, H - 20).circle(v("lug_od") / 2).extrude(14, both=True)
    lg = lg.cut(cq.Workplane("XZ").center(x, H - 20).circle(v("lug_bore") / 2).extrude(30, both=True))
    lugs.append(lg)
assy = fuse([foot] + st + lugs)

part = Part(
    slug="mtc-assystem-ebm-titanium-aircraft-seat-structure",
    name='Topology-optimized aircraft seat leg bracket (strut network between a base foot and seat-pan lugs, envelope)',
    catalog_id="mtc-assystem-ebm-titanium-aircraft-seat-structure",
    material='Ti-6Al-4V',
    process='EBM',
    grade="D",
    grade_reason='the MTC case study page is not retrievable beyond its title and teaser; no dimensions. A lattice-of-struts leg bracket sized for a single passenger-seat leg is a plausible shape of a topology-optimized seat bracket.',
    sources=S,
    dims=d,
    plausible=['strut layout and cross-sections, a topology-optimized shape is organic; this is a strut-network surrogate'],
    pins_down=['MTC and Assystem: an EBM titanium topology-optimized aircraft seat structure (case study listing only; page content not retrievable)'],
    still_guessed=['every dimension and the organic form'],
    min_wall=10.0,
    min_hole=20.0,
    section_axis='y',
    section_at=None,
    view=(1, -1, 0.8),
    role='Topology-optimized seat bracket or leg for a passenger aircraft seat, made by electron-beam melting at the Manufacturing Technology Centre with Assystem.',
    method='A 170 x 90 mm foot plate, eight stout struts (20 mm and 14 mm diameter) in two tiers and a top pair of lugs with 20 mm bores stands for an organic seat leg of 260 mm height; EBM powder bed fusion suits fat struts, so the 10 mm radius is plausible.',
    section_suggestion='a 100 x 50 x 11 mm cut of the foot plate with a strut root, at full size on T3',
    print_note='At 263 mm tall the leg needs about 0.12 scale on T3 (its 20 mm struts become 2.4 mm, still printable, and the 20 mm lug bores 2.4 mm), a workable geometry check of the strut network. Print the foot plate with strut roots (100 x 50 x 11 mm) at full size on T3 for the node-to-plate joints.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
