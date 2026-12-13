"""A330 fuel scavenge jet pump (Eaton, LPBF AlSi10Mg). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', 'Eaton Aerospace Additive Manufacturing, 7th Joint EASA-FAA AM Workshop', 'Eaton', '2024-09-17', 'https://www.wichita.edu/industry_and_defense/NIAR/Documents/1120-DAH-Eaton-2024-Eaton-Aerospace-FAA-EASA-AM-Workshop-Final.pdf', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'length': Dim(150, 'est.: plausible, no published value', '+-30 %'),
    'body_od': Dim(34, 'est.: plausible, no published value', '+-30 %'),
    'inlet_dia': Dim(14, 'est.: plausible, no published value', '+-30 %'),
    'nozzle_dia': Dim(4.5, 'est.: plausible, no published value; motive orifice', '+-40 %'),
    'throat_dia': Dim(9.0, 'est.: plausible, no published value', '+-30 %'),
    'throat_len': Dim(45, 'est.: plausible, no published value', '+-30 %'),
    'outlet_dia': Dim(20, 'est.: plausible, no published value', '+-30 %'),
    'suction_dia': Dim(18, 'est.: plausible, no published value', '+-30 %'),
    'wall': Dim(1.6, 'est.: plausible, no published value; AM thin wall', '+-40 %'),
    'flange_t': Dim(4, 'est.: plausible, no published value', '+-40 %'),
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


L, Od, W = v("length"), v("body_od"), v("wall")
xn = 40.0  # nozzle exit station
xt = 62.0  # throat start
xd = xt + v("throat_len")  # diffuser start
# inner flow path (revolved about X): inlet, converging nozzle, suction chamber, throat, diffuser
inner = [(0, 0), (0, v("inlet_dia") / 2), (22, v("inlet_dia") / 2), (xn, v("nozzle_dia") / 2),
         (xn + 2, v("nozzle_dia") / 2), (xn + 2, Od / 2 - W - 2), (xt - 8, Od / 2 - W - 2), (xt, v("throat_dia") / 2),
         (xd, v("throat_dia") / 2), (L, v("outlet_dia") / 2), (L, 0)]
outer = [(0, 0), (0, v("inlet_dia") / 2 + W), (22, v("inlet_dia") / 2 + W), (xn - 6, Od / 2), (xt - 6, Od / 2),
         (xt + 8, v("throat_dia") / 2 + W), (xd, v("throat_dia") / 2 + W), (L, v("outlet_dia") / 2 + W), (L, 0)]
body = cq.Workplane("XY").polyline(outer).close().revolve(360, (0, 0, 0), (1, 0, 0))
body = body.cut(cq.Workplane("XY").polyline(inner).close().revolve(360, (0, 0, 0), (1, 0, 0)))
# suction port: a pipe stub from the suction chamber, open on the side
sp = cq.Workplane("XZ").center(xn + 12, 0).circle(v("suction_dia") / 2 + W).extrude(-(Od / 2 + 14))
sp = sp.cut(cq.Workplane("XZ").center(xn + 12, 0).circle(v("suction_dia") / 2).extrude(-(Od / 2 + 15)))
body = body.union(sp).cut(cq.Workplane("XZ").center(xn + 12, 0).circle(v("suction_dia") / 2).extrude(-(Od / 2 + 15)))
for x in (4, L - 6):
    body = body.union(cq.Workplane("YZ").workplane(offset=x).circle(v("inlet_dia") / 2 + W + 4 if x < 10 else v("outlet_dia") / 2 + W + 4).circle(v("inlet_dia") / 2 if x < 10 else v("outlet_dia") / 2).extrude(v("flange_t")))
assy = body

part = Part(
    slug="eaton-a330-fuel-scavenge-jet-pump",
    name='A330 fuel scavenge jet pump (motive nozzle, mixing throat and diffuser in one printed body)',
    catalog_id="eaton-a330-fuel-scavenge-jet-pump",
    material='AlSi10Mg',
    process='LPBF',
    grade="D",
    grade_reason='S1 (a workshop slide deck) shows a photo comparison of the conventional and additive pump with no dimensions. The geometry is a standard jet-pump layout (nozzle, suction chamber, throat, diffuser) at an estimated size.',
    sources=S,
    dims=d,
    plausible=['body contours and station positions of the nozzle, throat and diffuser', 'the single-piece consolidation; wall 1.6 mm'],
    pins_down=['Eaton states an additive jet pump replaced a conventional fuel scavenge jet pump on the A330 (S1), where an orifice accelerates fuel and transports it'],
    still_guessed=['every dimension; the real pump may be a freeform bent body'],
    min_wall=1.6,
    min_hole=4.5,
    section_axis='y',
    section_at=0.0,
    view=(0.4, -1, 0.5),
    role='Scavenge jet pump of the A330 fuel system: a motive-flow nozzle entrains residual fuel from the tank bottom through a suction port into a throat and diffuser.',
    method='Textbook jet-pump layout with a 14 mm motive inlet, a 4.5 mm nozzle, an 18 mm side suction port, a 9 mm, 45 mm-long throat and a 20 mm outlet diffuser, 150 mm long in a 1.6 mm shell.',
    section_suggestion='the nozzle end (motive inlet, 4.5 mm nozzle, 34 mm chamber), 60 mm long, as a half-shell split along the axis, printed at 0.6 scale on T3',
    print_note='The pump is 150 x 48 x 35 mm, so the whole part fits only at 0.32 scale on T3 lying down (nozzle 1.5 mm, 1.6 mm walls become 0.5 mm: near the limit). A full-size test is a half-pump split along its axis (17 mm tall still too high for T3, fine on D40 at 15 mm only for the nozzle end), or the nozzle-to-throat portion at 0.6 scale. AlSi10Mg is an FT-1 alloy.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
