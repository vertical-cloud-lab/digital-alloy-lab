"""Eurostar E3000 telemetry and telecommand (TMTC) antenna bracket (Airbus Defence and Space UK, printed by 3T RPD,
LPBF aluminum alloy, 2015). Reconstruction for issue 430: two leaning lens-shaped arches on four bolted feet, each
ending in a slanted two-bolt antenna pad, joined by cross struts, scaled from the press photo (feet holes read as M5
clearance). It replaced a riveted box of four parts and 44 rivets.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Airbus Defence and Space develops aluminium bracket for new Eurostar E3000 satellite platforms",
           "Metal AM magazine", "2015-03",
           "https://www.metal-am.com/airbus-defence-and-space-develops-aluminium-bracket-for-new-eurostar-e3000-satellite-platforms/",
           "copyrighted, cited only (read through the lab network 2026-12-13)",
           "aluminum alloy, single laser-melted part for mounting the TMTC antennas, 35 % lighter and 40 % stiffer "
           "than the four-part, 44-rivet bracket, flight qualification passed, made by 3T RPD"),
    Source("S4", "Airbus division 3D prints aluminium components for new Eurostar satellite (with Airbus images)",
           "TCT Magazine", "2015-03-19",
           "https://www.tctmagazine.com/airbus-division-3d-prints-aluminium-components-for-new-eurostar-satellite/",
           "copyrighted, cited only (images kept in the private cache)",
           "Airbus figure 'Evolution of existing multi-part bracket to ALM concept' (riveted box with a slanted top, "
           "the optimized members inside it, final design) and the photo of the printed bracket"),
    Source("S5", "Airbus Defence and Space receives 3-D printed satellite parts", "Via Satellite", "2015-03-20",
           "https://www.satellitetoday.com/technology/2015/03/20/airbus-defence-and-space-receives-3-d-printed-satellite-parts/",
           "copyrighted, cited only (photo kept in the private cache)",
           "768 x 1024 photo of the printed bracket (Airbus Defence and Space Ltd 2015): four feet with one hole "
           "each, two lens-shaped arches, slanted two-bolt pads at the top"),
]
PX = 0.42  # mm/px in S5's photo near mid height: foot holes (about 11 px at the near foot, 0.5 mm/px) read as M5
#            clearance, reduced for the perspective toward the top; +-30 %
d = {
    "foot_hole": Dim(5.5, "est.: M5 clearance; sets the photo scale (about 11 px at the nearest foot in S5)", "+-1 mm"),
    "height": Dim(round(800 * PX), "S5 photo, feet to arch tops about 800 px, scaled", "+-30 %"),
    "foot_dx": Dim(round(250 * PX), "S5 photo, front to back foot of one arch about 250 px (oblique)", "+-30 %"),
    "foot_dy": Dim(round(150 * PX), "S5 photo, left to right arch at the feet about 150 px", "+-30 %"),
    "top_dy": Dim(round(330 * PX), "S5 photo, the two top pads about 330 px apart (arches lean outward, S4 figure)",
                  "+-30 %"),
    "pad_len": Dim(round(150 * PX), "S5 photo, top pad about 150 px long with two holes about 130 px apart", "+-30 %"),
    "pad_w": Dim(22.0, "est.: S5 photo, top pad width about half its hole spacing", "+-6 mm"),
    "pad_t": Dim(7.0, "est.: pad thickness", "+-3 mm"),
    "pad_tilt": Dim(35.0, "S4 figure: the original box's top face slants about 35 deg", "+-10 deg", unit="deg"),
    "pad_hole": Dim(5.5, "est.: M5 clearance, two per top pad (S5 photo shows two inserts per pad)", "+-1 mm"),
    "foot_w": Dim(round(45 * PX), "S5 photo, foot pads about 45 px across", "+-30 %"),
    "foot_t": Dim(5.0, "est.: foot pad thickness", "+-2 mm"),
    "outer_r": Dim(7.0, "S5 photo, outer arch beam about 30 px wide at mid height (14 mm)", "+-2 mm"),
    "inner_r": Dim(5.0, "S5 photo, inner arch member about 22 px wide", "+-2 mm"),
    "strut_r": Dim(3.5, "S5 photo, cross struts about 15 px wide", "+-1.5 mm"),
    "bulge": Dim(round(70 * PX), "S5 photo / S4 figure, the outer beam bows about 70 px beyond its chord", "+-40 %"),
}
V = cq.Vector
H, dx, dy0, dy1 = d["height"].value, d["foot_dx"].value, d["foot_dy"].value, d["top_dy"].value
ro, ri, rs = d["outer_r"].value, d["inner_r"].value, d["strut_r"].value
fw, ft, pl, pw, pt = d["foot_w"].value, d["foot_t"].value, d["pad_len"].value, d["pad_w"].value, d["pad_t"].value
tilt = d["pad_tilt"].value


def strut(p0, p1, ra, rb_=None):
    v = V(*p1) - V(*p0)
    if rb_ is None or abs(rb_ - ra) < 1e-6:
        return cq.Solid.makeCylinder(ra, v.Length, V(*p0), v.normalized())
    return cq.Solid.makeCone(ra, rb_, v.Length, V(*p0), v.normalized())


def ball(p, r):
    return cq.Solid.makeSphere(r, V(*p), angleDegrees1=-90, angleDegrees2=90)


def lerp(a, b, t):
    return tuple(a[k] + t * (b[k] - a[k]) for k in range(3))


def chain(pts, r0, r1):
    """Polyline member through pts, radius tapering r0 -> r1, balls at the bends."""
    out, n = [], len(pts) - 1
    for i in range(n):
        ra, rb_ = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        out.append(strut(pts[i], pts[i + 1], ra, rb_))
        if 0 < i + 1 < n:
            out.append(ball(pts[i + 1], rb_))
    return out


solids = []
feet_xy = []
for s in (-1, 1):  # two arches, left (-Y) and right (+Y), leaning outward
    yb, yt = s * dy0 / 2, s * dy1 / 2
    fF, fB = (-dx / 2, yb, ft), (dx / 2, yb, ft)  # front and back feet
    feet_xy += [(fF[0], fF[1]), (fB[0], fB[1])]
    # top pad: slanted, centered a little behind mid-span, its two holes along X
    pc = (0.12 * dx, yt, H - 0.5 * pl * 0.57)
    pad = (cq.Workplane("XY").rect(pl, pw).extrude(pt).faces(">Z").workplane()
           .pushPoints([(-(pl / 2 - 8.0), 0), (pl / 2 - 8.0, 0)]).hole(d["pad_hole"].value))
    pad = pad.translate((0, 0, -pt)).rotate((0, 0, 0), (0, 1, 0), tilt).translate(pc)
    solids.append(pad.val())
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    pU = (pc[0] - (pl / 2 - 6) * ca, yt, pc[2] + (pl / 2 - 6) * sa - pt)  # pad's upper (front) end, underside
    pL = (pc[0] + (pl / 2 - 6) * ca, yt, pc[2] - (pl / 2 - 6) * sa - pt)  # pad's lower (back) end, underside
    # outer beam: front foot, bowing forward, to the pad's upper end (four segments)
    b = d["bulge"].value
    outer = [fF] + [(lerp(fF, pU, t)[0] - b * 4 * t * (1 - t), yb + (yt - yb) * t ** 1.3, lerp(fF, pU, t)[2])
                    for t in (0.25, 0.5, 0.75)] + [pU]
    inner = [fB, lerp(fB, pL, 0.5), pL]
    solids += chain(outer, ro, ro * 0.8) + chain(inner, ri, ri * 0.9)
    # in-arch zig-zag struts between the beams
    for (ta, tb) in ((0.25, 0.3), (0.5, 0.3), (0.5, 0.7), (0.75, 0.7)):
        ia = min(range(1, 4), key=lambda k: abs(k / 4 - ta))
        pa = outer[ia]
        pb = lerp(fB, pL, tb)
        solids += [strut(pa, pb, rs), ball(pb, ri)]
    if s == -1:
        left = (outer, inner)
    else:
        right = (outer, inner)
# struts between the arches: X braces low and high, a tie at mid height
lo, li = left
ro_, ri_ = right
solids += [strut(lo[1], ro_[2], rs), strut(ro_[1], lo[2], rs), strut(li[1], ri_[1], rs),
           strut(lo[3], ri_[1], rs), strut(ro_[3], li[1], rs), strut(lo[2], ro_[2], rs)]
feet = (cq.Workplane("XY").pushPoints(feet_xy).rect(fw, fw).extrude(ft)
        .faces(">Z").workplane().pushPoints(feet_xy).hole(d["foot_hole"].value))
solids.insert(0, feet.val())

body = solids[0].fuse(*solids[1:]).clean()
sols = body.Solids()
body = max(sols, key=lambda s_: s_.Volume()) if len(sols) > 1 else sols[0]

part = Part(
    slug="airbus-eurostar-e3000-tt-c-antenna-bracket",
    name="Eurostar E3000 TMTC antenna bracket (Airbus Defence and Space UK / 3T RPD, LPBF aluminum, 2015)",
    catalog_id="airbus-eurostar-e3000-tt-c-antenna-bracket",
    material="AlSi10Mg",
    process="LPBF (3T RPD)",
    grade="C",
    grade_reason="topology and proportions from Airbus's photo and design-evolution figure (S4, S5), scaled from "
                 "the foot holes read as M5 clearance (+-30 %); no dimension or mass is published, so member sizes "
                 "are photo readings and estimates.",
    sources=S,
    dims=d,
    plausible=["absolute scale (hinges on the foot holes being M5 clearance)",
               "the alloy grade: S1 says aluminum alloy; AlSi10Mg is the usual choice for LPBF in 2015 (not stated)",
               "member paths drawn as straight segments; the real beams are blended freeform shapes",
               "the cross-strut layout between the arches"],
    pins_down=["four bolted feet, two lens-shaped arches leaning outward, a slanted two-bolt antenna pad at the top of "
               "each arch, cross struts (S4, S5)", "single printed part replacing four parts and 44 rivets; 35 % lighter "
               "and 40 % stiffer (S1)"],
    still_guessed=["every size (scale +-30 %)", "the pad tilt (taken from the original box's slanted top)",
                   "fastener sizes"],
    min_wall=2 * rs, min_hole=d["pad_hole"].value,
    section_axis="y", section_at=0.0, view=(-1.0, -1.3, 0.6),
    role="Structural bracket that mounts the telemetry and telecommand (TMTC) antennas on Airbus Defence and Space's "
         "Eurostar E3000 telecom satellites. Developed in the UK under the National Space Technology Programme "
         "(Innovate UK, UK Space Agency) and printed by 3T RPD, it was Airbus DS UK's first flight-qualified printed "
         "aluminum part (2015): one laser-melted piece in place of a riveted box of four parts and 44 rivets, 35 % "
         "lighter and 40 % stiffer (S1).",
    method="""
1. S4's figure shows the original riveted box (four feet flanges, a slanted top with the antenna holes), the
   optimized members inside the box's envelope, and the final design: two lens-shaped arches on four feet, each
   ending in a slanted pad, joined by cross struts. S5's photo shows the printed part with two inserts in each top pad
   and one hole in each foot.
2. Scale: the foot holes (about 11 px at the nearest foot) are read as M5 clearance (5.5 mm), 0.5 mm/px at the
   feet; 0.42 mm/px is used for the whole part to allow for the perspective toward the top (+-30 %).
3. Read off S5 at that scale: about 336 mm tall, feet about 105 x 63 mm apart, top pads about 139 mm apart and about
   63 mm long, outer beams about 14 mm and inner members about 10 mm thick, struts about 7 mm.
4. No mass is published (only "35 % lighter"), so the members follow the photo, not a mass check.
""",
    section_suggestion="one top antenna pad with its two holes and the roots of both arch members (about 70 x 30 x "
                       "11 mm) on the T3 plate",
    print_note="""
At about 0.34 m tall the bracket fits FT-1's T3 plate only at about 0.03x. A full-size slice of one top pad (two
M5 holes, the outer beam and inner member roots, about 70 x 30 x 11 mm) fits the T3 plate, as does a foot with its
hole and the two member roots. FT-1's AlSi10Mg is the likely alloy family.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body), HERE, tol=0.08, angtol=0.3)
