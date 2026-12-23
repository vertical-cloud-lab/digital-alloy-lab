"""Boeing 787 aft galley floor fitting (Norsk Titanium, RPD Ti-6Al-4V, 1.6 mm wire). Reconstruction for issue 430 (grade C). Every number is a Dim with its source; run with the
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
    Source('S1', 'Making 3D printed parts for Boeing 787s', 'Aerospace America (AIAA)', '2018-08-31', 'https://aerospaceamerica.aiaa.org/departments/making-3d-printed-parts-for-boeing-787s/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S2', 'Norsk Titanium to deliver FAA-approved 3D printed structural titanium components to Boeing', '3DPrint.com', '2017-04-10', 'https://3dprint.com/170652/norsk-titanium-boeing-aircraft/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S3', 'Design for additive manufacturing with case studies on aircrafts and propulsion systems', 'Scientific Research and Education in the Air Force', '2019', 'https://doi.org/10.19062/2247-3173.2019.21.23', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'length': Dim(330, 'S1 (stated, about 33 cm)', '+-10 mm'),
    'web_h': Dim(45, 'est.: plausible, no published value', '+-40 %'),
    'web_t': Dim(6, 'est.: plausible, no published value', '+-50 %'),
    'flange_w': Dim(22, 'est.: plausible, no published value', '+-40 %'),
    'flange_t': Dim(6, 'est.: plausible, no published value', '+-50 %'),
    'lug_od': Dim(38, 'est.: plausible, no published value', '+-30 %'),
    'lug_t': Dim(14, 'est.: plausible, no published value', '+-40 %'),
    'lug_bore': Dim(16, 'est.: plausible, no published value', '+-30 %'),
    'lug_gap': Dim(26, 'est.: plausible, no published value', '+-40 %'),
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


L, H, wt, fw, ft = v("length"), v("web_h"), v("web_t"), v("flange_w"), v("flange_t")
# I-section strut along X
web = cq.Workplane("XY").box(L - 60, wt, H, centered=(True, True, True))
fl = [cq.Workplane("XY").box(L - 60, fw, ft, centered=(True, True, True)).translate((0, 0, s * (H / 2 - ft / 2))) for s in (-1, 1)]
body = fuse([web] + fl)
# end clevis lugs (one end twin lugs, other end single lug with offset hole)
lo, lt = v("lug_od"), v("lug_t")
for end, s in (("a", -1), ("b", 1)):
    x = s * (L / 2 - lo / 2)
    leaves = [-1, 1] if end == "a" else [0]
    for k in leaves:
        lug = cq.Workplane("XZ").center(x, 0).circle(lo / 2).extrude(lt / 2, both=True).translate((0, k * (v("lug_gap") / 2 + lt / 2), 0))
        lug = lug.cut(cq.Workplane("XZ").center(x, 0).circle(v("lug_bore") / 2).extrude(30, both=True))
        tab = cq.Workplane("XY").box(lo, lt, H * 0.8, centered=(True, True, True)).translate((s * (L / 2 - lo - 8), k * (v("lug_gap") / 2 + lt / 2), 0))
        body = body.union(lug).union(tab)
assy = body

part = Part(
    slug="norsk-787-aft-galley-floor-fitting",
    name='787 aft galley floor fitting, about 33 cm (diagonal strut fitting with clevis ends)',
    catalog_id="norsk-787-aft-galley-floor-fitting",
    material='Ti-6Al-4V',
    process='DED-wire-plasma',
    grade="C",
    grade_reason='the length (about 33 cm) is stated in S1; the section and ends are plausible. A second source calls it a galley floor diagonal fitting, so a clevis-ended web strut is drawn.',
    sources=S,
    dims=d,
    plausible=['section, lug size and end form', 'web pierced lightening pockets are not drawn'],
    pins_down=['length about 33 cm (stated); RPD with 1.6 mm Ti-6Al-4V wire, made in Oslo and Plattsburgh (S1); the ResearchGate paper calls it a 787-9 galley diagonal fitting'],
    still_guessed=['every dimension but the length'],
    min_wall=5.0,
    min_hole=16.0,
    section_axis='y',
    section_at=None,
    view=(0.5, -1, 0.6),
    role="787 aft galley floor fitting: ties the galley floor to the airframe and carries structural loads; one of Norsk Titanium's first serial RPD parts for Boeing.",
    method='A 330 mm I-section strut (45 mm web, 22 mm flange) with clevis lugs (38 mm OD, 16 mm bore) at both ends, built about the stated 33 cm length. The 1.6 mm wire diameter indicates the preform has 3 to 5 mm-wide beads, not LPBF resolution.',
    section_suggestion='an end clevis pair (two 14 mm leaves, 38 mm OD, 16 mm bore) at full size on T3, 11 mm tall when printed lying on a leaf',
    print_note='At 330 mm long the strut needs a scale of about 0.24 on T3 (the 45 mm web height must also fit 11 mm), where the 6 mm webs become 1.5 mm. Print a single clevis leaf (38 mm OD, 14 mm thick, 16 mm bore) at full size on a plate whose height is 14 mm (D40, 15 mm builds), or on T3 as a 11 mm-thick slice.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
