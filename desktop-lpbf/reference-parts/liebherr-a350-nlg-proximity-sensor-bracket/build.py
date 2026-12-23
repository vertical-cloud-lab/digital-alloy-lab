"""A350 nose-landing-gear proximity-sensor bracket (Liebherr, titanium LPBF). Reconstruction for issue 430 (grade D).

Topology from Liebherr's own January 2019 press image (S2), which shows the conventional machined bracket next to the
additive design: an inverted U, a flat top strap with three holes in a row, two sculpted legs that curve down and
outward, and feet with bolt lugs (one hole on the left foot, two on the right). The image has no scale object, so
every size below is an estimate; proportions are read off the image (S2) and the overall size from reading the
feet's bolt holes as #10 clearance holes. Every number is a Dim with its source; build through the repo wrapper.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible, no published value"
PROP = ("est.: proportion read off Liebherr's render of the AM design (S2, 425 x 195 px image, no scale object), "
        "scaled to the estimated height")
SIZE = ("est.: Liebherr's render (S2) has no scale object; reading the feet's bolt holes (5 to 8 px) as #10 clearance "
        "holes gives about 0.85 mm/px and a height near 70 mm; the hole size itself is assumed")
S = [
    Source('S1', 'Liebherr-Aerospace starts serial production of 3D printed components', 'Liebherr', '2019-01-17', 'https://www.aviationpros.com/aircraft-maintenance-technology/aircraft-technology/maintenance-providers/accessory-maintenance/press-release/12440689/liebherr-aerospace-transportation-sas-liebherr-aerospace-starts-serial-production-of-3d-printed-components', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S2', 'Liebherr-Aerospace Starts Serial Production of 3D Printed Components (press information, with the image liebherr-aerospace-sensor-bracket-nose-landing-gear.jpg)', 'Liebherr-Aerospace & Transportation SAS', '2019-01', 'https://www-assets.liebherr.com/media/bu-media/lhbu-corp/news/corp_news_2019/corp_01_23/corp_f_2019_01_17/liebherr-press-information-liebherr-start-3d-printed-series-production-jan2019.pdf', "copyrighted, cited only (image kept in the private cache)", 'topology (inverted U, top strap with three holes, curved sculpted legs, feet with one and two bolt lugs) and proportions; stated weight reduction -29 % and stiffness increase 100 % versus the conventional design'),
]
d = {
    'height': Dim(70, SIZE, '+-50 %'),
    'strap_l': Dim(56, PROP + '; strap about 0.8 of the height', '+-50 %'),
    'strap_d': Dim(14, PROP, '+-50 %'),
    'strap_t': Dim(3.5, EST, '+-50 %'),
    'strap_hole': Dim(4.2, EST + '; three equal holes in a row as in S2 (#8 clearance assumed)', '+-30 %'),
    'strap_pitch': Dim(13, PROP, '+-50 %'),
    'foot_span': Dim(84, PROP + '; left foot hole to right foot holes about 1.2 times the height', '+-50 %'),
    'leg_bow': Dim(5, PROP + '; legs bow outward', '+-60 %'),
    'leg_web': Dim(2.5, EST, '+-50 %'),
    'lip_h': Dim(4.5, EST + '; S2 shows raised edges on the legs, read as stiffening lips', '+-60 %'),
    'lip_t': Dim(2.0, EST, '+-50 %'),
    'foot_d': Dim(24, PROP + '; the legs widen toward the feet', '+-50 %'),
    'foot_t': Dim(4, EST, '+-50 %'),
    'bolt_dia': Dim(5.0, 'est.: #10 clearance assumed for the feet (S2 shows one hole on the left foot, two on the right)', '+-30 %'),
    'lug_r': Dim(6.5, EST, '+-40 %'),
    'lug_dy': Dim(8, PROP + '; the right foot holes sit one behind the other', '+-50 %'),
}
v = lambda k: float(d[k].value)

H, LS, DS, TS = v("height"), v("strap_l"), v("strap_d"), v("strap_t")
WEB, LIPH, LIPT = v("leg_web"), v("lip_h"), v("lip_t")
TB = WEB + LIPH          # radial thickness of a leg (web plus lips)
DF, TF = v("foot_d"), v("foot_t")
XH = v("foot_span") / 2  # x of the foot holes
LR = v("lug_r")
XB = XH - 9.0            # leg centerline at the foot, inboard of the bolt lug


def circ3(p1, p2, p3):
    """Center and radius of the circle through three points in the XZ plane."""
    (ax, az), (bx, bz), (cx, cz) = p1, p2, p3
    dd = 2 * (ax * (bz - cz) + bx * (cz - az) + cx * (az - bz))
    ux = ((ax**2 + az**2) * (bz - cz) + (bx**2 + bz**2) * (cz - az) + (cx**2 + cz**2) * (az - bz)) / dd
    uz = ((ax**2 + az**2) * (cx - bx) + (bx**2 + bz**2) * (ax - cx) + (cx**2 + cz**2) * (bx - ax)) / dd
    return ux, uz, math.hypot(ax - ux, az - uz)


def sector(c, r0, r1, a0, a1, depth):
    """Annular sector between radii r0 and r1 and angles a0 to a1 in the XZ plane, extruded symmetric in y."""
    ux, uz = c
    am = (a0 + a1) / 2
    P = lambda r, a: (ux + r * math.cos(a), uz + r * math.sin(a))
    w = (cq.Workplane("XZ").moveTo(*P(r1, a0)).threePointArc(P(r1, am), P(r1, a1))
         .lineTo(*P(r0, a1)).threePointArc(P(r0, am), P(r0, a0)).close())
    return w.extrude(depth / 2, both=True)


def taper(top_half, bot_half):
    """Prism along x whose y half-width runs linearly from top_half at z = H to bot_half at z = 0."""
    k = (top_half - bot_half) / H
    pts = [(-(bot_half - k), -1), (bot_half - k, -1), (top_half + k, H + 1), (-(top_half + k), H + 1)]
    return cq.Workplane("YZ").polyline(pts).close().extrude(200, both=True)


def left_leg():
    """Curved channel leg: a web on the outer side, stiffening lips along both edges facing the inside."""
    p_top = (-(LS / 2 - TB / 2), H - TS / 2)
    p_bot = (-XB, TF / 2)
    mx, mz = (p_top[0] + p_bot[0]) / 2, (p_top[1] + p_bot[1]) / 2
    tx, tz = p_bot[0] - p_top[0], p_bot[1] - p_top[1]
    n = math.hypot(tx, tz)
    nx, nz = tz / n, -tx / n                      # normal to the chord, pointing outward (-x)
    if nx > 0:
        nx, nz = -nx, -nz
    p_mid = (mx + v("leg_bow") * nx, mz + v("leg_bow") * nz)
    ux, uz, R = circ3(p_top, p_mid, p_bot)
    ang = lambda p: math.atan2(p[1] - uz, p[0] - ux)
    am = ang(p_mid)
    wrap = lambda a: am + (a - am + math.pi) % (2 * math.pi) - math.pi
    a_top, a_bot = wrap(ang(p_top)), wrap(ang(p_bot))
    band = sector((ux, uz), R - TB / 2, R + TB / 2, a_top, a_bot, 2 * DF).intersect(taper(DS / 2, DF / 2))
    s = 1 if a_bot > a_top else -1
    a0 = a_top + s * (TS / 2 + 4.0) / R
    a1 = a_bot - s * (TF / 2 + 4.0) / R
    pocket = sector((ux, uz), R - TB / 2 - 2.0, R + TB / 2 - WEB, a0, a1, 2 * DF).intersect(
        taper(DS / 2 - LIPT, DF / 2 - LIPT))
    return band.cut(pocket)


strap = (cq.Workplane("XY").box(LS, DS, TS, centered=(True, True, False)).translate((0, 0, H - TS))
         .faces(">Z").workplane().rarray(v("strap_pitch"), 1, 3, 1).hole(v("strap_hole")))
legL = left_leg()
legR = left_leg().mirror("YZ")
x_in = XB - TB / 2 - 1.0
padL = (cq.Workplane("XY").polyline([(-x_in, -DF / 2), (-x_in, DF / 2), (-XH, LR), (-XH, -LR)]).close().extrude(TF)
        .union(cq.Workplane("XY").center(-XH, 0).circle(LR).extrude(TF)))
padL = padL.cut(cq.Workplane("XY").center(-XH, 0).circle(v("bolt_dia") / 2).extrude(TF))
dy = v("lug_dy")
padR = (cq.Workplane("XY").polyline([(x_in, -DF / 2), (x_in, DF / 2), (XH, dy + LR), (XH, -dy - LR)]).close().extrude(TF)
        .union(cq.Workplane("XY").pushPoints([(XH, dy), (XH, -dy)]).circle(LR).extrude(TF))
        .union(cq.Workplane("XY").center(XH + LR / 2, 0).rect(LR, 2 * dy).extrude(TF)))
padR = padR.cut(cq.Workplane("XY").pushPoints([(XH, dy), (XH, -dy)]).circle(v("bolt_dia") / 2).extrude(TF))
assy = strap.union(legL).union(legR).union(padL).union(padR)
assy = assy.intersect(cq.Workplane("XY").box(400, 400, H, centered=(True, True, False)))

part = Part(
    slug="liebherr-a350-nlg-proximity-sensor-bracket",
    name='A350 NLG proximity sensor bracket (inverted-U AM design, sized by estimate)',
    catalog_id="liebherr-a350-nlg-proximity-sensor-bracket",
    material='Ti-6Al-4V',
    process='LPBF',
    grade="D",
    grade_reason=('topology from Liebherr\'s own render of the AM design (S2): an inverted U with a top strap carrying '
                  'three holes, two curved sculpted legs and feet with one and two bolt lugs. Nothing is stated: the '
                  'image has no scale object, so the proportions are read off the render and the size (height 70 mm, '
                  '+-50 %) is estimated by reading the feet\'s 5 to 8 px holes as #10 clearance holes. Web and lip '
                  'thicknesses, hole sizes and the foot orientation are estimates.'),
    sources=S,
    dims=d,
    plausible=['inverted-U bracket with a three-hole top strap, curved channel legs (2.5 mm web, 2 mm lips) and two '
               'bolted feet, in the proportions of the S2 render'],
    pins_down=['Liebherr shows the AM design next to the conventional machined bracket and states -29 % weight and '
               '100 % more stiffness (S2); the A350 XWB nose landing gear brackets were the first Airbus system parts '
               'qualified for printed titanium, in serial production from January 2019 (S1, S2)'],
    still_guessed=['all dimensions (no scale object in S2); the leg cross-section (read as a web with edge lips); the '
                   'feet are drawn flat with vertical bolts, though S2 may show them inclined; the use of the three '
                   'strap holes (sensor and its screws assumed)'],
    min_wall=LIPT,
    min_hole=v("strap_hole"),
    section_axis='y',
    view=(0.9, -1.3, 0.8),
    role='Holds the proximity sensor that detects gear position on the A350 nose landing gear; first titanium AM system part qualified on an Airbus aircraft.',
    method=('Inverted U drawn from Liebherr\'s render (S2): a 56 x 14 x 3.5 mm top strap with three 4.2 mm holes, two '
            'legs swept as circular arcs from the strap ends down and outward to the feet (5 mm outward bow), each a '
            'channel with a 2.5 mm web outside and 4.5 x 2 mm lips along both edges, widening from 14 to 24 mm deep, '
            'and flat feet with one 5 mm hole (left) and two (right). All sizes are estimates.'),
    section_suggestion='the top strap (56 x 14 x 3.5 mm) with its three holes and the first 6 mm of each leg (under 11 mm tall), full size on T3',
    print_note='At 97 x 29 x 70 mm the bracket does not fit FT-1 at full size; laid on its side it goes on T3 at about 0.38 scale (the 2 mm lips become 0.8 mm, the 2.5 mm webs 0.95 mm and the 4.2 mm strap holes 1.6 mm, all printable). Print the top strap with its three holes and 6 mm leg stubs (56 x 14 x 9.5 mm) full size on T3 as the section. Titanium is not an FT-1 alloy yet; use AlSi10Mg or 316L.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
