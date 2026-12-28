"""RS-25 pogo accumulator assembly: the printed pogo Z-baffle (Alloy 718, LPBF), redrawn for issue 430 from two NASA
photos (public domain). NASA's 2021 AM presentation (S14) names the hot-fired additive part on the RS-25 as the
"Pogo Z-Baffle" (127 welds cut to 4) and shows it under a structured-light scanner; a 2015 NASA photo (S15) shows
the same slotted, flanged part held by an MSFC propulsion engineer, whose thumb gives the scale (grade C). The part
is a bolted flange ring with a short body behind it, a slotted hood bulging forward over the upper opening and a
solid web below it (the Z in side section). Every number is a Dim with its source; run with the CadQuery env:
python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "NASA Tests 3-D Printed Rocket Part to Reduce Future SLS Engine Costs", "NASA", "2017-12-21",
           "https://www.nasa.gov/humans-in-space/nasa-tests-3-d-printed-rocket-part-to-reduce-future-sls-engine-costs/",
           "US-gov public domain (text); the photo of the part on Engine 0528 is credited to Aerojet Rocketdyne "
           "(copyrighted, cited only)",
           "'beachball-sized'; the assembly is the pogo accumulator and the pogo Z-baffle; more than 100 welds "
           "eliminated; hot-fired on development engine E0528"),
    Source("S12", "Analysis of pogo on the space shuttle: accumulator design guidelines and planar multiengine model "
                 "development (NASA CR, Aerospace Corp.)", "NASA / The Aerospace Corporation", "1977",
           "https://ntrs.nasa.gov/citations/19770006184", "NASA contractor report (cited only)",
           "baseline shuttle accumulator: 0.017 m3 (0.6 ft3) helium-charged, two line diameters ahead of the HPOTP "
           "inlet flange (context only; no longer used for the size)"),
    Source("S11", "Design Analysis of the Ares I Pogo Accumulator", "NASA", "2009",
           "https://ntrs.nasa.gov/citations/20090034946", "US government work (cited only)",
           "the Shuttle accumulator sits between the low- and high-pressure oxidizer turbopumps, is precharged with "
           "helium then fed GO2, and holds its liquid level with a multi-holed overflow pipe (context only)"),
    Source("S13", "Nondestructive Evaluation of Additive Manufacturing State-of-the-Discipline Report", "NASA",
           "2014-11", "https://ntrs.nasa.gov/citations/20140016447", "US-gov public domain",
           "Fig. 16: CT plan view and section of the DMLS Pogo-Z baffle, no scale: a flanged cartridge with about "
           "32 flange holes; height about 0.56 x the cartridge diameter"),
    Source("S14", "Additive Manufacturing for SLS and Beyond (MIT APETS presentation)", "NASA MSFC", "2021-12",
           "https://ntrs.nasa.gov/citations/20210025775", "US-gov work, NTRS 'public use permitted'",
           "p. 4: 'RS-25 Pogo Z-Baffle - used existing design with AM to reduce complexity from 127 welds to 4 "
           "welds', next to the RS-25 hot-fire; photo of the printed baffle under a structured-light scanner "
           "(slotted hood, bolted flange ring, short body); committed as ref-ntrs-20210025775-p4-zbaffle-scan.jpg"),
    Source("S15", "3-D printed engine part held by an MSFC propulsion engineer (NASA image MSFC-1500693)",
           "NASA MSFC", "2015-06-22", "https://images.nasa.gov/details/MSFC-1500693", "US-gov public domain",
           "an MSFC propulsion engineer holds the printed slotted, flanged RS-25 part in the MSFC additive "
           "manufacturing lab; his thumb on the flange gives the scale; committed as "
           "ref-nasa-msfc-1500693-zbaffle-held.jpg"),
]
# Scale from S15 (1920 x 1171 px 'large' image): the thumb lying on the flange's upper left is 25-27 px across at
# its nail; an adult man's thumb is about 22-24 mm across there (anthropometric average), so about 0.87 mm/px at the
# flange. The flange ellipse spans about 300 px across its long axis.
MM_PER_PX = 23.0 / 26.0
d = {
    "flange_od": Dim(265.0, "S15 photo, about 300 px across the flange at 0.87 mm/px (thumb scale); cross-check: "
                            "S14 scan photo, about 480 px across the flange against breadboard holes about 48 px "
                            "apart (25 mm pitch assumed), about 250 mm", "+-40 mm",
                     note=f"300 px x {MM_PER_PX:.2f} mm/px = {300 * MM_PER_PX:.0f} mm"),
    "bore": Dim(205.0, "S15 photo, flange ring band about 34 px wide at the flange's left side (30 mm); "
                       "265 - 2 x 30", "+-35 mm"),
    "flange_thk": Dim(14.0, "S15 photo, flange edge band about 15 px at the lower left (scaled)", "+-5 mm"),
    "flange_bolts": Dim(32, "S13 Fig. 16 CT plan view (about 32 holes); S15 shows 10 holes over about 120 deg "
                            "of the flange (consistent)", "+-4", unit="count"),
    "bolt_hole": Dim(8.0, "S15 photo, holes about 9 px across (scaled)", "+-2 mm"),
    "body_od": Dim(219.0, "est.: S14/S15 show a short body behind the flange a little inside the bolt circle", "+-20 mm"),
    "body_len": Dim(80.0, "S13 Fig. 16: overall height about 0.56 x the diameter (148 mm at 265 mm), less the hood "
                          "and flange", "+-30 mm"),
    "wall": Dim(4.0, "est.: plausible shell and hood wall for an Alloy 718 LOX part; not published", "unknown"),
    "hood_rise": Dim(54.0, "S14 and S15 photos: the slotted hood bulges forward of the flange face by about 0.2 x "
                           "the flange diameter (scaled)", "+-20 mm"),
    "hood_lip": Dim(-45.0, "S14/S15 photos: the hood covers the upper ~70 % of the opening; its lower lip about "
                           "0.22 x the bore below the axis (scaled)", "+-20 mm"),
    "slots": Dim(13, "S15 photo, 13 slots counted across the hood (S14 shows 13-14)", "+-1", unit="count"),
    "slot_w": Dim(6.5, "S15 photo, slots about 7 px wide (scaled)", "+-2 mm"),
    "slot_pitch": Dim(15.0, "S15 photo, slot pitch about 17-20 px across the foreshortened hood (scaled)", "+-3 mm"),
}
RF, RB = d["flange_od"].value / 2, d["bore"].value / 2
FT, T = d["flange_thk"].value, d["wall"].value
RBO, BL = d["body_od"].value / 2, d["body_len"].value
ZL = d["hood_lip"].value
# axis = Y; flange from y = 0 (back face) to y = FT (front face); the hood bulges toward +Y, the body runs to -Y


def ycyl(r, y0, y1):
    """Solid cylinder on the Y axis from y0 to y1 (XZ workplane normal is -Y, so a negative extrude goes to +Y)."""
    return cq.Workplane("XZ").workplane(offset=-y0).circle(r).extrude(-(y1 - y0))


flange = ycyl(RF, 0, FT).cut(ycyl(RB, -1, FT + 1))
bc = (RF + RBO) / 2
flange = flange.cut(cq.Workplane("XZ").workplane(offset=1).polarArray(bc, 360 / 64, 360, int(d["flange_bolts"].value))
                    .circle(d["bolt_hole"].value / 2).extrude(-(FT + 2)))
body = ycyl(RBO, -BL, 0.5).cut(ycyl(RB, -BL - 1, 1))

# slotted hood: a spherical shell cap whose rim meets the flange inside its thickness, clipped to the bore and above
# the lip line
YRIM = FT - 2
RS = (RB**2 + (FT + d["hood_rise"].value - YRIM) ** 2) / (2 * (FT + d["hood_rise"].value - YRIM))
YC = FT + d["hood_rise"].value - RS  # sphere center on the axis
shell = cq.Workplane("XY").sphere(RS).translate((0, YC, 0)).cut(
    cq.Workplane("XY").sphere(RS - T).translate((0, YC, 0)))
upper = cq.Workplane("XY").box(3 * RF, 3 * RF, 2 * RF, centered=(True, True, False)).translate((0, 0, ZL))
hood = shell.intersect(ycyl(RB + 0.5, 0, FT + d["hood_rise"].value + 5)).intersect(upper)
n, sw, sp = int(d["slots"].value), d["slot_w"].value, d["slot_pitch"].value
cuts = None
for k in range(n):
    x = (k - (n - 1) / 2) * sp
    ztop = math.sqrt(RB**2 - (abs(x) + sw / 2) ** 2) - 10
    zbot = ZL + 10
    if ztop - zbot < 15:
        continue
    b = cq.Workplane("XY").box(sw, 200, ztop - zbot).translate((x, 100 + 1, (ztop + zbot) / 2))
    cuts = b if cuts is None else cuts.union(b)
hood = hood.cut(cuts)

# web: a flat plate from the hood's lower lip back and down to the body floor (the lower stroke of the Z)
ylip = YC + math.sqrt((RS - T / 2) ** 2 - ZL**2)
p0 = (ylip, ZL)
p1 = (-BL + 10, -RB)
L = math.hypot(p0[0] - p1[0], p0[1] - p1[1])
ang = math.degrees(math.atan2(p0[1] - p1[1], p0[0] - p1[0]))
web = (cq.Workplane("XY").box(3 * RB, L + 20, T)
       .rotate((0, 0, 0), (1, 0, 0), ang)
       .translate((0, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)))
web = web.intersect(ycyl(RB + 0.5, -BL, ylip + T)).intersect(
    cq.Workplane("XY").box(3 * RF, 3 * RF, 2 * RF, centered=(True, True, False)).translate((0, 0, -2 * RF + ZL + T))).intersect(
    cq.Workplane("XY").sphere(RS - 0.5).translate((0, YC, 0)))

shape = flange.union(body).union(hood).union(web)

part = Part(
    slug="rs25-pogo-accumulator-assembly",
    name="RS-25 pogo accumulator assembly: printed pogo Z-baffle (LPBF Alloy 718)",
    catalog_id="rs25-pogo-accumulator-assembly",
    material="IN718",
    process="LPBF, then HIP and machining",
    grade="C",
    grade_reason="scaled from a NASA photo (S15, public domain) of the printed slotted, flanged part held by an MSFC "
                 "engineer: the thumb on the flange (about 23 mm) sets 0.87 mm/px, giving a flange about 265 mm "
                 "across (+-15 %); S14 (NASA, 2021) names this part as the hot-fired RS-25 pogo Z-baffle and shows "
                 "its shape, and its optical breadboard (25 mm hole pitch assumed) gives about 250 mm as a "
                 "cross-check; S13's CT gives the flange-hole count (about 32) and the height-to-diameter ratio "
                 "(about 0.56). Stated: nothing in mm. Scaled: flange OD, bore, flange band, hood rise, slot count, "
                 "width and pitch. Estimated: wall, body diameter and the web's exact path.",
    sources=S,
    dims=d,
    plausible=["the hood drawn as a spherical cap (the real hood has a pointed-arch outline at the top, S14)",
               "the web below the hood drawn as a flat inclined plate to the body floor", "the body behind the "
               "flange (diameter and length from S13's height ratio only)", "the 4 mm wall",
               "the internal plates and vanes S13's CT shows inside the cartridge (not drawn)"],
    pins_down=["what the printed part is: the slotted, flanged pogo Z-baffle of the RS-25 accumulator assembly "
               "(S1, S14), hot-fired on E0528 (S1)", "overall size: a flange about 265 mm across (S15 thumb scale), "
               "hood bulging about 54 mm forward of the flange face", "13 slots across the hood, about 6.5 mm wide "
               "at about 15 mm pitch (S15)", "about 32 flange holes (S13)"],
    still_guessed=["every dimension to +-15 % at best (a thumb is the only scale)", "the hood's exact outline and "
                   "curvature", "the internal plates, vanes and U-channels S13's CT shows", "the mating "
                   "accumulator shell, which is not drawn"],
    min_wall=d["wall"].value,
    min_hole=d["slot_w"].value,
    section_axis="x",
    view=(1.0, 0.9, 0.5),
    images=[("ref-nasa-msfc-1500693-zbaffle-held.jpg", "S15", "US-gov public domain (NASA photo)",
             "the printed Z-baffle held by an MSFC engineer; his thumb on the flange gives the scale"),
            ("ref-ntrs-20210025775-p4-zbaffle-scan.jpg", "S14", "US-gov public domain (NASA presentation photo)",
             "the printed Z-baffle on a fixture under a structured-light scanner: slotted hood, flange ring, body")],
    role="Pogo suppressor on each RS-25: a gas-charged accumulator on the LOX duct ahead of the high-pressure oxidizer "
         "turbopump adds compliance to the feed line so it cannot couple with the vehicle's structural modes (S11). "
         "The Z-baffle is the slotted cartridge at the accumulator's opening that lets liquid oxygen move in and out "
         "while keeping the gas pocket in place. Printed in Alloy 718, it replaced a welded assembly (127 welds cut "
         "to 4, S14; more than 100 welds eliminated, S1) and was hot-fired on development engine E0528 at Stennis "
         "on 2017-12-13 (S1).",
    method="""
1. Identity: S14 (NASA, 2021) shows the RS-25 hot fire beside a photo of the printed part, captioned 'RS-25 Pogo
   Z-Baffle - 127 welds to 4 welds'. S15 (NASA, 2015) shows the same slotted, flanged part held by an MSFC
   propulsion engineer. S1 says the assembly is the pogo accumulator and the pogo Z-baffle; this model is the
   baffle.
2. Scale: in S15 (1920 x 1171 px) the engineer's thumb on the flange is 25-27 px across at the nail; an adult
   man's thumb is about 22-24 mm there, so about 0.87 mm/px at the flange. The flange spans about 300 px across
   its long axis: 265 mm (+-40 mm). The flange band is about 34 px (30 mm), giving a 205 mm bore. Cross-check:
   in S14's scan photo the part stands on an optical breadboard; assuming the usual 25 mm (or 1 in) hole pitch,
   the holes near the part are about 48 px apart and the flange about 480 px across, about 250 mm.
3. Slots: 13 counted across the hood in S15, about 7 px wide at 17-20 px pitch: 6.5 mm at 15 mm.
4. Height: S13's CT section gives the height as about 0.56 x the diameter (148 mm at 265 mm); the hood rise
   (54 mm, from the S14 and S15 views) plus the 14 mm flange leaves an 80 mm body behind the flange.
5. Flange holes: about 32 (S13 CT plan view), 8 mm (scaled from S15).
6. Wall, body diameter and the inclined web below the hood are estimates; the internal plates and vanes in S13's
   CT are not drawn.
""",
    section_suggestion="a full-size 11 mm-tall slice of the slotted hood (13 slots, 6.5 mm wide at 15 mm pitch, "
                       "about 100 x 50 mm) on the T3 plate",
    print_note="""
At about 265 x 148 x 264 mm the baffle is far beyond FT-1's beds (best whole-part scale 0.10 on the D40 plate,
where the 4 mm wall would be 0.4 mm and the slots 0.65 mm). Print a full-size 11 mm-tall slice of the slotted hood (about
100 x 50 mm, 6.5 mm slots at 15 mm pitch) on the T3 plate as a slotted-baffle coupon, or a 30 mm flange-ring arc
with three bolt holes. Alloy 718 is not an FT-1 alloy yet; 316L stands in.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(shape.val()), HERE, tol=0.1, angtol=0.3)
