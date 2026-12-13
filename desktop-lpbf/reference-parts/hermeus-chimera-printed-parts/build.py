"""Hermeus Chimera engine printed Inconel 718 parts (unspecified). Grade D: a plausible bolted duct ring with flanges and struts. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'Hermeus passes new hypersonic testing milestone with 3D printed Mach 5 Chimera engine', '3D Printing Industry', '2022-12-07',
           'https://3dprintingindustry.com/news/hermeus-passes-new-hypersonic-testing-milestone-with-3d-printed-mach-5-chimera-engine-218281/',
           'copyrighted, cited only', '3D-printed Inconel 718 engine parts; which parts is not stated'),
]
d = {
    'od': Dim(160.0, 'est.: engine duct ring', '+-60 mm', unit='mm', note=''),
    'wall': Dim(2.0, 'est.', 'unknown', unit='mm', note=''),
    'len': Dim(70.0, 'est.', '+-30 mm', unit='mm', note=''),
    'fl_od': Dim(200.0, 'est.', '+-60 mm', unit='mm', note=''),
    'fl_t': Dim(8.0, 'est.', '+-3 mm', unit='mm', note=''),
    'bolts': Dim(12, 'est.', '+-4', unit='mm', note=''),
    'bolt': Dim(6.5, 'est.', '+-1 mm', unit='mm', note=''),
    'nstrut': Dim(4, 'est.', '+-2', unit='mm', note=''),
    'strut_t': Dim(2.5, 'est.', 'unknown', unit='mm', note=''),
}
v = lambda k: d[k].value
Ro, T, Lh = v("od") / 2, v("wall"), v("len")
ring = cq.Workplane("XY").circle(Ro).circle(Ro - T).extrude(Lh)
fl = lambda z: cq.Workplane("XY").workplane(offset=z).circle(v("fl_od") / 2).circle(Ro - T).extrude(v("fl_t"))
body = ring.union(fl(0)).union(fl(Lh - v("fl_t")))
n = int(v("nstrut"))
import math
for i in range(n):
    a = 180.0 * i / n
    body = body.union(cq.Workplane("XY").workplane(offset=v("fl_t")).transformed(rotate=(0, 0, a)).rect(2 * (Ro - T), v("strut_t")).extrude(Lh - 2 * v("fl_t")).intersect(
        cq.Workplane("XY").circle(Ro).extrude(Lh)))
bc = (v("fl_od") / 2 + Ro) / 2
for z in (0, Lh - v("fl_t")):
    body = body.cut(cq.Workplane("XY").workplane(offset=z - 1).polarArray(bc, 0, 360, int(v("bolts"))).circle(v("bolt") / 2).extrude(v("fl_t") + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='hermeus-chimera-printed-parts', sources=S, dims=d,
    name='Hermeus Chimera engine duct ring (stand-in)',
    catalog_id='hermeus-chimera-printed-parts',
    material='Inconel 718',
    process='LPBF',
    grade='D',
    grade_reason='S1 says printed Inconel 718 parts exist but not which; no geometry is public, so a bolted duct ring with struts stands in.',
    plausible=['160 mm duct ring, 2 mm wall, two 200 mm flanges with 12 bolt holes each, four thin struts', 'the identity of the part'],
    pins_down=['Inconel 718 LPBF engine parts for a Mach 5 turbine-based combined-cycle engine'],
    still_guessed=['which parts are printed, all dimensions'],
    min_wall=2.0,
    min_hole=6.5,
    section_axis='y',
    view=(1, -1, 0.8),
    role="Hermeus's Chimera combined-cycle engine uses printed Inconel 718 parts (S1); the specific parts are not identified.",
    method='Nothing geometric is published. A generic bolted duct ring: 160 mm tube, flanges at both ends, four thin cross struts, bolt circle between wall and rim.',
    section_suggestion='a 40 mm arc of the ring with both flanges and one strut at full size on the T3 plate',
    print_note='The ring is 200 mm across: best FT-1 scale about 0.2 on T3 (walls then 0.4 mm). At full size print a **40 mm arc with both flanges and a strut** (flange 8 mm thick, wall 2 mm) on T3, 70 mm long: lie it on its side. Inconel 718 is not on FT-1 yet; use 316L for geometry.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.15, angtol=0.2)
