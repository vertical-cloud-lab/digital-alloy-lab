"""A350 lower cargo door actuator and valve (Liebherr-Aerospace Lindenberg, metal AM). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', 'Liebherr to supply first complex 3D printed component for Airbus A350 fleet', 'Liebherr', '2022-07-20', 'https://liebherr.com/en/are/latest-news/news-press-releases/detail/liebherr-to-supply-first-complex-3d-printed-component-for-airbus%E2%80%99-a350-fleet.html?page=68', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'cyl_len': Dim(220, 'est.: plausible, no published value', '+-30 %'),
    'cyl_od': Dim(44, 'est.: plausible, no published value', '+-30 %'),
    'cyl_bore': Dim(32, 'est.: plausible, no published value', '+-30 %'),
    'blk_l': Dim(80, 'est.: plausible, no published value', '+-30 %'),
    'blk_w': Dim(50, 'est.: plausible, no published value', '+-30 %'),
    'blk_h': Dim(40, 'est.: plausible, no published value', '+-30 %'),
    'lug_od': Dim(30, 'est.: plausible, no published value', '+-30 %'),
    'lug_bore': Dim(16, 'est.: plausible, no published value', '+-30 %'),
    'lug_t': Dim(14, 'est.: plausible, no published value', '+-30 %'),
    'port_dia': Dim(8, 'est.: plausible, no published value', '+-30 %'),
    'pass_dia': Dim(4.5, 'est.: plausible, no published value', '+-40 %'),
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


Lc, Od, Bo = v("cyl_len"), v("cyl_od"), v("cyl_bore")
body = cq.Workplane("YZ").circle(Od / 2).extrude(Lc)
body = body.cut(cq.Workplane("YZ").workplane(offset=8).circle(Bo / 2).extrude(Lc - 16))
# clevis lug on the closed end
lug = (cq.Workplane("XY").box(v("lug_od") * 1.2, v("lug_od"), v("lug_t"), centered=(True, True, True))).translate((-14, 0, 0))
lug = lug.cut(cq.Workplane("XY").center(-14, 0).circle(v("lug_bore") / 2).extrude(30, both=True))
# valve block clamped on top, with ports and passages down to the bores
blk = cq.Workplane("XY").box(v("blk_l"), v("blk_w"), v("blk_h"), centered=(True, True, False)).translate((Lc * 0.55, 0, Od / 2 - 4))
blk = blk.edges("|Z").fillet(6)
for dx in (-25, -8, 8, 25):
    blk = blk.cut(cq.Workplane("XY").workplane(offset=Od / 2 - 4 + v("blk_h") - 10).center(Lc * 0.55 + dx, 0).circle(v("port_dia") / 2).extrude(11))
    blk = blk.cut(cq.Workplane("XY").workplane(offset=Od / 2 - 2).center(Lc * 0.55 + dx, 0).circle(v("pass_dia") / 2).extrude(v("blk_h") - 8))
blk = blk.cut(cq.Workplane("YZ").workplane(offset=Lc * 0.55 - v("blk_l") / 2 - 1).center(0, Od / 2 + 14).circle(9).extrude(v("blk_l") + 2))
body = body.union(lug).union(blk)
body = body.cut(cq.Workplane("XY").workplane(offset=Od / 2 - 6).center(Lc * 0.55 - 25, 0).circle(v("pass_dia") / 2).extrude(8))
assy = body.union(cq.Workplane("YZ").circle(Bo * 0.5 / 2).extrude(30).translate((Lc - 2, 0, 0)))

part = Part(
    slug="liebherr-a350-lower-cargo-door-actuator-valve",
    name='A350 lower cargo door actuator valve manifold (actuator body with printed valve block, envelope)',
    catalog_id="liebherr-a350-lower-cargo-door-actuator-valve",
    material='Ti-6Al-4V',
    process='other',
    grade="D",
    grade_reason='no geometry is published (S1 is a press release); material is not stated (titanium assumed from the A350 programs). Everything here is a plausible envelope of a hydraulic actuator body with a valve manifold.',
    sources=S,
    dims=d,
    plausible=['all sizes and every port, bore and passage', 'the cylinder-plus-valve-block layout (typical of hydraulic cargo-door actuators)'],
    pins_down=['Liebherr said (2022) it would supply a complex 3D-printed actuator and valve for the lower cargo door of the A350, produced by metal additive layer manufacturing'],
    still_guessed=['material, size, pressure, ports, internals'],
    min_wall=3.0,
    min_hole=4.5,
    section_axis='y',
    view=(1, -1.2, 0.8),
    role='Hydraulic actuator and valve of the A350 lower cargo door; Liebherr-Aerospace Lindenberg printed it as the first complex AM part for the A350 fleet.',
    method='A 220 mm hydraulic actuator body (44 mm OD, 32 mm bore) with a clevis lug and a clamped-on 80 x 50 x 40 mm valve block with four ports, 4.5 mm passages and a cross bore is drawn as a placeholder envelope.',
    section_suggestion="the valve block's top 11 mm slab (80 x 50 mm) at full size on T3 (ports and passage tops)",
    print_note='At 280 x 50 x 80 mm the assembly fits only at 0.22 scale on T3 (the 4.5 mm passages become 1 mm, near the limit). Print the valve-block top slab (80 x 50 x 11 mm, with the 8 mm port counterbores and the tops of the 4.5 mm passages) at full size on T3 instead. Titanium is not an FT-1 alloy yet.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
