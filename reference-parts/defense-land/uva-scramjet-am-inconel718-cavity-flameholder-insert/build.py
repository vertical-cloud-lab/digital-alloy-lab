"""Strut-mounted cavity flameholder insert of the University of Virginia Supersonic Combustion Facility (UVaSCF), a
dual-mode direct-connect scramjet combustor run at Mach 5 flight enthalpy (1200 K, 300 kPa). Printed in Inconel 718
by DMLS on an EOS M290 (GPI Prototype), with hollow cooling volumes behind 1.27 mm skins, and run with an ethylene
flame for cycles of up to an hour (S1, S2). Reconstruction for issue 575 from the key dimensions, the to-scale
centerplane section and the isometric views in S1, the side view in S3 and the flow-path dimensions in S4.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "High-Resolution Velocimetry of a Dual-Mode Scramjet Flameholder (PhD dissertation; chapter 1, "
                 "'Design and Testing of an Additively Manufactured Flameholder for Scramjet Flows')",
           "University of Virginia, Department of Mechanical and Aerospace Engineering", "2018-12-09",
           "https://doi.org/10.18130/V3-2221-0G69", "all rights reserved, cited only (no figure copied)",
           "the design and its tests: Fig. 1.2 (key dimensions: span W = 37.72 mm, cavity H = 3.00 mm and L = 18.00 "
           "mm, a 157.5 degree aft ramp, 10H of surface ahead of the cavity, 27H to the trailing edge at a 2.9 degree "
           "divergence, a 4.44 mm round trailing edge, 14.48 and 14.60 mm above and below the leading edge, a 15.31 "
           "mm strut, 1.01 mm holes); Fig. 1.4 (the centerplane section, to scale, with the 3 pressure taps, 5 "
           "thermocouples and the fuel line); Fig. 1.5 (four cooling loops, the strut and the flanged wall); the "
           "1.27 mm skin over hollow cooling volumes; 0.19 mm side gaps to the windows; four rhombic fuel injectors "
           "on the ramp 0.75 mm above the cavity floor; DMLS by GPI Prototype on an EOS M290 with standard IN718 "
           "powder; 1.27 mm of stock on the cavity-side surfaces, EDM finished to 0.8 um; coolant 50/50 ethylene "
           "glycol and water at about 3.8 L/min per loop; Table 1.1 (two single-piece prints failed thermally, the "
           "three-part modular design worked); flame held for repeated cycles of up to an hour"),
    Source("S2", "Design and testing of an additively manufactured flameholder for scramjet flows",
           "Aerospace Science and Technology 126, 107656 (University of Virginia)", "2022",
           "https://doi.org/10.1016/j.ast.2022.107656", "publisher copyright, abstract only",
           "the journal version of S1 chapter 1: a small Inconel 718 cavity flameholder with internal cooling for "
           "premixed ethylene, tested at Mach 5 enthalpy, holding a flame through more than an hour of repeated "
           "cycles; also AIAA 2018-4455 (doi:10.2514/6.2018-4455)"),
    Source("S3", "High-Spatial-Resolution Laser Diagnostics for a Dual-Mode Scramjet (PhD dissertation)",
           "University of Virginia", "2020-12-07",
           "https://libraetd.lib.virginia.edu/public_view/q811kk29x", "all rights reserved, cited only",
           "sec. 2.2: the 'small-cavity combustor' is an Inconel 718 insert made by direct laser metal sintering, "
           "'necessary due to the complex geometry of the insert, including internal passages for cooling and "
           "pressure measurements'; H = 3 mm, L = 18 mm, spanning the full width of the 38 x 29 mm duct; 1200 K, "
           "300 kPa, combustor Mach 0.66. Fig. 2.4: side view of the insert, used here for the plate's underside "
           "(scaled at about 11.6 px/mm from the stated 14.66 mm channel and 3 mm step). AFOSR and NSF funding"),
    Source("S4", "Effect of inflow turbulence on premixed combustion in a cavity flameholder (arXiv:2001.05893)",
           "University of Virginia and U.S. Naval Research Laboratory", "2020-01",
           "https://arxiv.org/abs/2001.05893", "arXiv preprint, cited only",
           "Fig. 1: the 2D flow path over the insert in mm (27.79 mm to the step, a 14.66 mm channel, a 3.05 mm "
           "step, 10 mm of cavity floor and 7.78 mm of 22.5 degree ramp, then 64 mm of 2.9 degree expansion); notes "
           "that the insert is additively manufactured and actively cooled"),
]

d = {
    "W": Dim(37.72, "S1 Fig. 1.2 (span); S1: 0.19 mm gaps to each window of the 38.1 mm duct", "+-0.05 mm"),
    "H": Dim(3.00, "S1 Fig. 1.2 and text (S3 and S4 give 3 and 3.05 mm)", "+-0.05 mm"),
    "L": Dim(18.00, "S1 Fig. 1.2 (L = 6H, step to the ramp's top edge)", "+-0.1 mm"),
    "ramp_deg": Dim(22.5, "S1 Fig. 1.2 (157.5 degree inside angle) and text; S4 Fig. 1", "+-0.5 deg"),
    "L_up": Dim(30.0, "S1: a round leading edge then 10H of surface ahead of the cavity (Fig. 1.2 '10 X/H')",
                "+-0.5 mm"),
    "X_te": Dim(81.0, "S1 Fig. 1.2: 27H from the cavity step to the trailing edge; S4 gives 64 mm of expansion after "
                      "the 18 mm cavity (82 mm)", "+-1 mm"),
    "div_deg": Dim(2.9, "S1 Fig. 1.2 and text (matches the combustor's 2.9 degree divergence); S4 Fig. 1",
                   "+-0.1 deg"),
    "D_te": Dim(4.44, "S1 Fig. 1.2 (round trailing edge)", "+-0.05 mm"),
    "underside": Dim("0.55-9.2 mm thick", "S3 Fig. 2.4 side view, scaled at about 11.6 px/mm from the 14.66 mm "
                                          "channel and 3 mm step (14 points, TE to LE); S1 Fig. 1.4 agrees",
                     "+-0.5 mm"),
    "skin": Dim(1.27, "S1: hollow cooling volumes 'filling the entire inner volume of the flameholder and strut' "
                      "behind a 0.05 in. (1.27 mm) skin", "+-0.05 mm"),
    "strut_x0": Dim(-19.1, "S1 Fig. 1.4 centerplane section (8.75 px/mm from L = 18 mm); S3 Fig. 2.4 gives -19.3",
                    "+-1 mm"),
    "strut_x1": Dim(71.2, "S1 Fig. 1.4; S3 Fig. 2.4 gives 70.6", "+-1 mm"),
    "strut_t": Dim(15.0, "S1 Fig. 1.5: the strut's end against the 37.72 mm span along the same isometric axis "
                         "(S1 calls it a 'narrow cross-section', 'contoured with ellipses'); round ends assumed",
                   "+-3 mm"),
    "z_flange": Dim(63.0, "S1 Fig. 1.4: from the plate's upstream surface to the flange face", "+-1.5 mm"),
    "flange_L": Dim(112.8, "S1 Fig. 1.4 (X = -29.0 to +83.8)", "+-1.5 mm"),
    "flange_t": Dim(20.6, "S1 Fig. 1.4", "+-1 mm"),
    "flange_W": Dim(34.0, "S1 Fig. 1.5: the flange's end edge against the 37.72 mm span", "+-3 mm"),
    "bolt": Dim(4.5, "S1 Fig. 1.5: four corner bolt holes, about 23.5 mm apart across the span; diameter est. "
                     "(M4 clearance)", "+-1 mm"),
    "oring": Dim("2.3 x 1.1 mm, 3.4 mm out from the strut", "S1 Fig. 1.4 (two small notches in the flange face) and "
                                                          "Fig. 1.5 (a racetrack groove around the strut)", "+-0.5 mm"),
    "tap_d": Dim(1.01, "S1 Fig. 1.2 (three pressure taps, at X = -9.4, 30.6 and 43.2 mm in Fig. 1.4)", "+-0.05 mm"),
    "tc_d": Dim(1.6, "five thermocouple wells at X = -3.1, 3.0, 15.4, 21.5 and 48.3 mm (S1 Fig. 1.4); diameter "
                     "est. (1/16 in. probes), stopping 1 mm under the surface (est.)", "+-0.5 mm"),
    "fuel": Dim("1.5 mm line, 4 x 0.8 mm injectors", "S1: four injectors on the ramp, 0.75 mm above the floor, fed "
                                                     "by one line (X = 18.4 mm in Fig. 1.4); sizes est.", "+-0.5 mm"),
    "cool_d": Dim(3.0, "supply and return passages of the four loops down the strut to ports in the flange (S1 "
                       "Fig. 1.5); diameter and positions est.", "+-1 mm"),
}
v = lambda k: float(d[k].value)
W, H, L, Lup, Xte, Dte, sk = v("W"), v("H"), v("L"), v("L_up"), v("X_te"), v("D_te"), v("skin")
tr = math.tan(math.radians(v("ramp_deg")))
tdv = math.tan(math.radians(v("div_deg")))
xr = L - H / tr                       # end of the cavity floor (10.76 mm)
xb, rb = Xte - Dte / 2, Dte / 2       # trailing-edge round: center x and radius


def top(x):
    """Flow surface height (z) at streamwise station x; z = 0 is the surface ahead of the cavity."""
    if x < 0:
        return 0.0
    if x <= xr:
        return -H
    if x <= L:
        return -H + (x - xr) * tr
    return -(x - L) * tdv


zb = top(xb) - rb
# plate underside, trailing edge to leading edge (S3 Fig. 2.4, smoothed)
UND = [(xb, zb - rb), (70.0, -7.35), (60.0, -7.25), (50.0, -7.75), (40.0, -8.9), (32.0, -9.1), (20.0, -8.6),
       (8.0, -8.0), (0.0, -7.5), (-8.0, -6.9), (-14.0, -6.0), (-20.0, -4.7), (-24.0, -2.8), (-27.0, -1.6)]
rle = 0.575                           # leading-edge nose radius (S3 Fig. 2.4: about 1.1 mm thick at the nose)
xle = -Lup + rle
UND.append((xle, -2 * rle))
_ux = np.array([p[0] for p in UND][::-1])
_uz = np.array([p[1] for p in UND][::-1])


def under(x):
    return float(np.interp(x, _ux, _uz))


prof = (cq.Workplane("XZ").moveTo(xle, 0).lineTo(0, 0).lineTo(0, -H).lineTo(xr, -H).lineTo(L, 0)
        .lineTo(xb, top(xb)).threePointArc((Xte, zb), (xb, zb - rb))
        .spline(UND[1:], includeCurrent=True)
        .threePointArc((-Lup, -rle), (xle, 0)).close())
plate = prof.extrude(W / 2, both=True)

# strut: a round-ended web from the plate down to the flange (S1 Fig. 1.4 and 1.5)
x0, x1, ts, zf = v("strut_x0"), v("strut_x1"), v("strut_t"), -v("z_flange")
xc, Ls = (x0 + x1) / 2, x1 - x0
strut = cq.Workplane("XY").workplane(offset=zf).center(xc, 0).slot2D(Ls, ts).extrude(-4.0 - zf)
# flange (the wall part that seals on the combustor cage with an O-ring)
fL, ft, fW = v("flange_L"), v("flange_t"), v("flange_W")
fx0 = -29.0
flange = cq.Workplane("XY").box(fL, fW, ft, centered=(False, True, False)).translate((fx0, 0, zf - ft))
body = plate.union(strut).union(flange)
zbot = zf - ft

# vertical holes through the strut (centerplane, S1 Fig. 1.4)
TAPS = [-9.4, 30.6, 43.2]
TCS = [-3.1, 3.0, 15.4, 21.5, 48.3]
XFUEL = 18.4
rt, rtc = v("tap_d") / 2, v("tc_d") / 2


def zcyl(x, y, r, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


# hollow cooling volumes behind a 1.27 mm skin (four loops, S1 Fig. 1.5); layout plausible
VOLS = [(-20.0, -1.6), (sk, xr - sk), (20.0, 46.0), (48.5, Xte - Dte - 0.5)]
COOL = [-14.0, 5.5, 30.0, 62.0]       # supply and return pair under each volume (est.)
for (xa, xe), xcool in zip(VOLS, COOL):
    xs = np.linspace(xa, xe, 24)
    pts = [(float(x), top(float(x)) - sk) for x in xs] + [(float(x), under(float(x)) + sk) for x in xs[::-1]]
    vol = cq.Workplane("XZ").polyline(pts).close().extrude(W / 2 - sk, both=True)
    # keep a 0.6 mm sleeve of metal around every tap, thermocouple well or fuel line crossing the volume
    for x, r in [(t, rt) for t in TAPS] + [(t, rtc) for t in TCS] + [(XFUEL, 0.75)]:
        if xa - r - 0.6 < x < xe + r + 0.6:
            vol = vol.cut(zcyl(x, 0, r + 0.6, -20, 5))
    body = body.cut(vol)
    ztop = (top(xcool) - sk + under(xcool) + sk) / 2
    for y in (-4.5, 4.5):
        body = body.cut(zcyl(xcool, y, v("cool_d") / 2, zbot - 1, ztop))
        body = body.cut(zcyl(xcool, y, 3.5, zbot - 1, zbot + 8.0))      # threaded port (est.)

for x in TAPS:
    body = body.cut(zcyl(x, 0, rt, zbot - 1, 2.0))
for x in TCS:
    body = body.cut(zcyl(x, 0, rtc, zbot - 1, top(x) - 1.0))
# fuel line, spanwise gallery and four injectors on the ramp, 0.75 mm above the cavity floor
zi = -H + 0.75
body = body.cut(zcyl(XFUEL, 0, 0.75, zbot - 1, zi))
body = body.cut(cq.Workplane("XZ").center(XFUEL, zi).circle(0.6).extrude(10.5, both=True))
for y in (-9.0, -3.0, 3.0, 9.0):
    body = body.cut(cq.Workplane("YZ").center(y, zi).circle(0.4).extrude(XFUEL - 11.0).translate((11.0, 0, 0)))

# O-ring groove around the strut in the flange face, and four corner bolt holes
og_in, og_w, og_d = 3.4, 2.3, 1.1
outer = cq.Workplane("XY").workplane(offset=zf - og_d).center(xc, 0).slot2D(Ls + 2 * (og_in + og_w),
                                                                            ts + 2 * (og_in + og_w)).extrude(og_d)
inner = cq.Workplane("XY").workplane(offset=zf - og_d - 0.1).center(xc, 0).slot2D(Ls + 2 * og_in,
                                                                                  ts + 2 * og_in).extrude(og_d + 0.2)
body = body.cut(outer.cut(inner))
for x in (fx0 + 5.0, fx0 + fL - 5.0):
    for y in (-11.75, 11.75):
        body = body.cut(zcyl(x, y, v("bolt") / 2, zbot - 1, zf + 1))

part = Part(
    slug="uva-scramjet-am-inconel718-cavity-flameholder-insert",
    name="Strut-mounted cavity flameholder insert of UVa's direct-connect scramjet combustor, Inconel 718 DMLS "
         "with internal cooling",
    catalog_id="uva-scramjet-am-inconel718-cavity-flameholder-insert", material="IN718",
    process="Laser powder bed fusion (DMLS, EOS M290 at GPI Prototype), then EDM of the flow surfaces",
    grade="B",
    grade_reason="the flow path is a dimensioned drawing (S1 Fig. 1.2: span 37.72 mm, cavity 3.00 x 18.00 mm with a "
                 "22.5 degree ramp, 30 mm ahead of the cavity, 81 mm to the 4.44 mm round trailing edge at 2.9 "
                 "degrees), checked against the open flow-path figure in S4. The strut and flange are read from S1's "
                 "to-scale centerplane section (Fig. 1.4, 8.75 px/mm from the 18 mm cavity), the plate's underside "
                 "from S3's side view, and the strut thickness and flange width from S1's isometric against the "
                 "span. The internal cooling volumes follow the stated 1.27 mm skin, but their layout, the guide "
                 "walls and the port details are drawn plausibly.",
    sources=S, dims=d,
    plausible=["the layout of the four hollow cooling volumes (S1 Fig. 1.5 shows them in the leading-edge, cavity "
               "and expansion regions); their internal guide walls are not drawn",
               "the coolant passages and ports (positions, 3 mm bores, counterbored ports in the flange face)",
               "the fuel gallery and the injectors' size (the real injectors are rhombic, drawn round)",
               "the strut's round ends (S1 says the strut is contoured with ellipses)"],
    pins_down=["the flow surface: 10H ahead of a 3 x 18 mm cavity with a 22.5 degree ramp, a 2.9 degree expansion "
               "to a 4.44 mm round trailing edge 27H from the step, 37.72 mm span (S1, S4)",
               "Inconel 718 DMLS on an EOS M290, hollow volumes behind a 1.27 mm skin, EDM-finished flow surfaces "
               "(S1); run at 1200 K and 300 kPa with an ethylene flame for cycles up to an hour (S1, S2, S3)",
               "the strut and flange lengths and heights, and the tap, thermocouple and fuel-line stations (S1 "
               "Fig. 1.4)"],
    still_guessed=["the strut thickness (about 15 mm) and the flange width (about 34 mm)",
                   "the modular split: the working hardware is three prints (the flameholder with its strut, and an "
                   "upstream and a downstream wall half clamping the strut, S1 sec. 1.2.4); the model is one body"],
    min_wall=0.6, min_hole=0.8, section_axis="y", view=(1.1, -1.5, 0.9),
    role="The flameholder of a ground-test scramjet combustor: a cooled plate held on a strut in the middle of the "
         "UVaSCF's Mach 2 to Mach 0.6 dual-mode flow path, so that a small cavity anchors a premixed ethylene flame "
         "at Mach 5 flight enthalpy in a domain small enough for direct numerical simulation. The flow splits into "
         "two streamtubes above and below the plate; laser diagnostics (PLIF, PIV, CARS) look through the side "
         "windows (S1, S3, S4).",
    method="""
1. The flow surface is drawn from S1's dimensioned Fig. 1.2: 30 mm (10H) of flat surface behind a round leading
   edge, a 3.00 mm step, a cavity 18.00 mm long whose aft ramp rises at 22.5 degrees, then a 2.9 degree expansion to a
   4.44 mm round trailing edge 81 mm (27H) from the step, all 37.72 mm wide. S4's open flow-path figure gives the
   same numbers to within 0.3 mm.
2. The plate's underside is traced from S3's side view at about 11.6 px/mm (scaled from the 14.66 mm channel and the
   3 mm step) and smoothed: about 1.1 mm thick at the nose, up to 9.2 mm under the expansion.
3. S1's centerplane section (Fig. 1.4), leveled and scaled at 8.75 px/mm from the 18 mm cavity, gives the strut
   from X = -19.1 to +71.2 mm, the flange face 63 mm below the plate's surface, the 112.8 x 20.6 mm flange, the
   O-ring notches and the stations of the 3 pressure taps, 5 thermocouples and the fuel line.
4. S1's isometric (Fig. 1.5) gives the strut's thickness (about 15 mm) and the flange's width (about 34 mm) against
   the 37.72 mm span along the same axis, and shows the four corner bolt holes and the racetrack O-ring groove.
5. Four hollow volumes behind the stated 1.27 mm skin fill the plate's leading-edge, cavity and expansion regions,
   each with a supply and a return passage down the strut to ports in the flange; every tap, well and fuel line
   crossing a volume keeps a 0.6 mm sleeve of metal. The four fuel injectors sit on the ramp 0.75 mm above the cavity
   floor and feed from a spanwise gallery on the fuel line.
""",
    section_suggestion="the cavity plate: a 60 x 37.72 mm slab from just behind the leading edge to past the ramp, "
                       "cut 9.5 mm under the surface so it stands on the top of the strut",
    print_note="""
At about 113 x 38 x 84 mm the whole insert is far beyond FT-1 (the real one took 10-20 hours on an EOS M290). The
cavity plate, cut 9.5 mm under the flow surface from X = -16 to +44 mm (60 x 37.72 x 9.5 mm), fits T3 full size: it
holds the step, the cavity, the 22.5 degree ramp with its four 0.8 mm injectors, three of the hollow cooling volumes
behind 1.27 mm skins (open through their coolant passages, so the powder can be cleared) and the tap and
thermocouple holes. FT-1's first powders are AlSi10Mg and 316L, which test the geometry; an IN718 or IN625 powder
(the lab's nickel work and atomizer) would match the real part.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
