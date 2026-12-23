"""Aidro / Leonardo Helicopters flight-ready aluminum fluid-power parts. Grade D: a plausible hydraulic manifold block with internal channels (the parts are undisclosed). Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'Aidro selected to supply flight-ready metal 3D printed parts for Leonardo Helicopters', '3D Printing Industry', '2022-06-07',
           'https://3dprintingindustry.com/news/aidro-selected-to-supply-flight-ready-metal-3d-printed-parts-for-leonardo-helicopters-210265/',
           'copyrighted, cited only', 'says aluminum fluid-power (hydraulic) parts; no geometry'),
]
d = {
    'blk_l': Dim(60.0, 'est.: compact manifold', '+-25 mm', unit='mm', note=''),
    'blk_w': Dim(40.0, 'est.', '+-15 mm', unit='mm', note=''),
    'blk_h': Dim(30.0, 'est.', '+-12 mm', unit='mm', note=''),
    'chan_dia': Dim(6.0, 'est.: main passage', '+-2 mm', unit='mm', note=''),
    'port_dia': Dim(9.0, 'est.: port counterbore', '+-3 mm', unit='mm', note=''),
    'wall': Dim(3.0, 'est.: minimum wall around a channel', 'unknown', unit='mm', note=''),
    'bolt': Dim(5.5, 'est.', '+-1 mm', unit='mm', note=''),
}
v = lambda k: d[k].value
L, W, H = v("blk_l"), v("blk_w"), v("blk_h")
c, p = v("chan_dia"), v("port_dia")
body = cq.Workplane("XY").box(L, W, H).edges().fillet(3)
# plausible organic channel run: port A (top) -> elbow -> port B (side), port C straight through
def bore(x0, y0, z0, x1, y1, z1, dia):
    import math
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    n = math.sqrt(dx * dx + dy * dy + dz * dz)
    return cq.Workplane(cq.Plane(origin=(x0, y0, z0), xDir=(1, 0, 0) if abs(dx) < n * 0.9 else (0, 1, 0), normal=(dx / n, dy / n, dz / n))).circle(dia / 2).extrude(n)
cuts = [bore(-15, -8, H / 2, -15, -8, -3, c), bore(-15, -8, -3, 15, 8, -3, c), bore(15, 8, -3, 15, 8, H / 2, c), bore(15, 8, -3, L / 2, 8, -3, c),
        bore(-15, 8, H / 2, -15, 8, 2, c), bore(-15, 8, 2, -L / 2, 8, 2, c)]
for k in cuts:
    body = body.cut(k)
for (x, y) in ((-15, -8), (15, 8), (-15, 8)):
    body = body.cut(cq.Workplane("XY").workplane(offset=H / 2 - 4).center(x, y).circle(p / 2).extrude(5))
body = body.cut(cq.Workplane("XY").workplane(offset=-H / 2 - 1).pushPoints([(-L / 2 + 6, -W / 2 + 6), (L / 2 - 6, W / 2 - 6)]).circle(v("bolt") / 2).extrude(H + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='aidro-leonardo-helicopter-fluid-power-parts', sources=S, dims=d,
    name='Aidro helicopter hydraulic manifold block (stand-in)',
    catalog_id='aidro-leonardo-helicopter-fluid-power-parts',
    material='Aluminum (alloy not stated); AlSi10Mg stand-in',
    process='LPBF (Aidro runs EOS M290; process for these parts not stated)',
    grade='D',
    grade_reason='S1 says only that the supplied parts are aluminum fluid-power parts; the named parts are undisclosed, so the shape is a generic AM hydraulic manifold.',
    plausible=['a 60 x 40 x 30 mm block with three ports and 6 mm internal passages', 'everything'],
    pins_down=['aluminum hydraulic-type parts for Leonardo helicopters'],
    still_guessed=['every part, dimension and passage'],
    min_wall=3.0,
    min_hole=6.0,
    section_axis='y',
    section_at=8.0,
    view=(1, -1, 0.8),
    role='Aidro supplies additively manufactured aluminum fluid-power parts for Leonardo Helicopters (S1); the parts are not named. This block is a generic manifold, low value as a likeness.',
    method='No part is identified. A compact manifold block with a plausible internal passage network and port counterbores stands in, chosen to test channel clearing in aluminum.',
    section_suggestion='a 60 x 40 x 11 mm slice through the passages at full size on the T3 plate',
    print_note="Block is 60 x 40 x 30 mm; FT-1's best whole-part scale is about 0.5 on D40 or T3 (the 6 mm passages drop to 3 mm, still fine). Better: print a **60 x 40 x 11 mm slab** at full size with the passages cut open to the surface (a sectioned manifold), which checks powder removal from 6 mm bores.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
