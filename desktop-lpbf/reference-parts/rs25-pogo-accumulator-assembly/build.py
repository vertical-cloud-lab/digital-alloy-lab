"""RS-25 pogo accumulator assembly (accumulator and pogo Z-baffle), printed by Aerojet Rocketdyne and first hot-fired
on development engine E0528 at Stennis on 2017-12-13. Reconstruction for issue 430: an envelope (grade D) of a
gas-charged spherical branch accumulator on the LOX duct ahead of the high-pressure oxidizer turbopump, with a
plausible Z-baffle, overflow standpipe and charge port. Every number is a Dim with its source; run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

FT3 = 28.3168e6  # mm3 per cubic foot
S = [
    Source("S1", "NASA Tests 3-D Printed Rocket Part to Reduce Future SLS Engine Costs", "NASA", "2017-12-21",
           "https://www.nasa.gov/humans-in-space/nasa-tests-3-d-printed-rocket-part-to-reduce-future-sls-engine-costs/",
           "US-gov public domain (text); the photo of the part on Engine 0528 is credited to Aerojet Rocketdyne "
           "(copyrighted, cited only)",
           "'beachball-sized'; regulates LOX movement; more than 100 welds eliminated; photo of the installed part with "
           "a technician's hand on it (used for a rough scale, 25-35 cm)"),
    Source("S12", "Analysis of pogo on the space shuttle: accumulator design guidelines and planar multiengine model "
                 "development (NASA CR, Aerospace Corp.)", "NASA / The Aerospace Corporation", "1977",
           "https://ntrs.nasa.gov/citations/19770006184", "NASA contractor report (cited only)",
           "baseline shuttle accumulator: 0.017 m3 (0.6 ft3) helium-charged, located two line diameters ahead of "
           "the HPOTP inlet flange (prime contractor's recommendation)"),
    Source("S11", "Design Analysis of the Ares I Pogo Accumulator", "NASA", "2009",
           "https://ntrs.nasa.gov/citations/20090034946", "US government work (cited only)",
           "the Shuttle accumulator sits between the low- and high-pressure oxidizer turbopumps, is precharged with "
           "helium then fed GO2 from the heat exchanger, and holds its liquid level with overflow ports on a "
           "multi-holed pipe penetrating to the accumulator's center"),
]
V_GAS = 0.6 * FT3
D_GAS = (6 * V_GAS / math.pi) ** (1 / 3)  # 318.9 mm: a sphere holding the baseline gas volume
d = {
    "sphere_od": Dim(330.0, "S1 'beachball-sized'; S12 baseline gas volume 0.6 ft3 = a 319 mm sphere ID (derived); "
                            "S1 photo, about 25-35 cm against the technician's hand", "+-50 mm",
                     note=f"sphere holding 0.6 ft3: {D_GAS:.0f} mm"),
    "shell_wall": Dim(4.0, "plausible for a LOX-pressure Alloy 718 shell of this size, not published", "unknown"),
    "neck_od": Dim(200.0, "plausible: opening to the LOX duct, not published", "unknown"),
    "neck_len": Dim(70.0, "plausible, not published", "unknown"),
    "flange_od": Dim(260.0, "plausible, not published", "unknown"),
    "flange_thk": Dim(16.0, "plausible, not published", "unknown"),
    "flange_bolts": Dim(24, "plausible, not published", "unknown", unit="count"),
    "bolt_hole": Dim(9.0, "plausible (5/16 in bolts), not published", "unknown"),
    "baffle_thk": Dim(3.0, "plausible Z-baffle plate, not published", "unknown"),
    "baffle_hole": Dim(8.0, "plausible perforation, not published", "unknown"),
    "standpipe_od": Dim(25.0, "plausible; S11 says a multi-holed overflow pipe reaches the accumulator's center", "unknown"),
    "standpipe_wall": Dim(2.0, "plausible, not published", "unknown"),
    "standpipe_hole": Dim(5.0, "plausible overflow ports, not published", "unknown"),
    "port_boss_od": Dim(50.0, "plausible GO2 / helium charge boss at the top (S1 photo shows fittings there)", "unknown"),
    "port_bore": Dim(12.0, "plausible, not published", "unknown"),
}
RO = d["sphere_od"].value / 2
T = d["shell_wall"].value
RI = RO - T
NO, NL = d["neck_od"].value, d["neck_len"].value
FO, FT = d["flange_od"].value, d["flange_thk"].value
YF = math.sqrt(RO**2 - (NO / 2) ** 2) + NL  # flange face plane (neck axis = +Y, toward the LOX duct)

# shell: sphere plus neck and flange, hollowed
body = cq.Workplane("XY").sphere(RO)
neck = cq.Workplane("XZ").circle(NO / 2).extrude(-(YF - FT))  # XZ normal is -Y; negative extrude goes to +Y
flange = cq.Workplane("XZ").workplane(offset=-(YF - FT)).circle(FO / 2).extrude(-FT)
body = body.union(neck).union(flange)
boss = cq.Workplane("XY").workplane(offset=RO - 10).circle(d["port_boss_od"].value / 2).extrude(30)
body = body.union(boss)
body = body.cut(cq.Workplane("XY").sphere(RI))
body = body.cut(cq.Workplane("XZ").circle(NO / 2 - T).extrude(-(YF + 1)))
body = body.cut(cq.Workplane("XY").workplane(offset=RI - 5).circle(d["port_bore"].value / 2).extrude(50))
bc = (FO + NO) / 2 / 2
body = body.cut(cq.Workplane("XZ").workplane(offset=-(YF - FT - 1)).polarArray(bc, 7.5, 360, int(d["flange_bolts"].value))
                .circle(d["bolt_hole"].value / 2).extrude(-(FT + 2)))

# Z-baffle (plausible): two perforated half-plates across the neck at different depths, joined by a web (Z in section)
bt, bh = d["baffle_thk"].value, d["baffle_hole"].value
rin = NO / 2 - T
y1, y2 = YF - FT - 10, YF - FT - 45  # plate depths in the neck
disk = cq.Workplane("XZ").circle(rin + 0.5)
upper = cq.Workplane("XZ").workplane(offset=-y1).circle(rin + 0.5).extrude(-bt).intersect(
    cq.Workplane("XY").box(2 * rin + 2, 400, rin + 1, centered=(True, True, False)))
lower = cq.Workplane("XZ").workplane(offset=-y2).circle(rin + 0.5).extrude(-bt).intersect(
    cq.Workplane("XY").box(2 * rin + 2, 400, rin + 1, centered=(True, True, False)).translate((0, 0, -(rin + 1))))
web = (cq.Workplane("XY").box(2 * rin + 2, y1 - y2 + bt, bt).translate((0, (y1 + y2 + bt) / 2, 0))
       .intersect(cq.Workplane("XZ").circle(rin + 0.5).extrude(-(YF + 1))))
holes_up = (cq.Workplane("XZ").workplane(offset=-(y1 - 1)).rarray(bh * 2.2, bh * 2.2, 7, 4)
            .circle(bh / 2).extrude(-(bt + 2)).translate((0, 0, rin * 0.45)))
holes_lo = (cq.Workplane("XZ").workplane(offset=-(y2 - 1)).rarray(bh * 2.2, bh * 2.2, 7, 4)
            .circle(bh / 2).extrude(-(bt + 2)).translate((0, 0, -rin * 0.45)))
baffle = upper.union(lower).union(web).cut(holes_up).cut(holes_lo)
body = body.union(baffle)

# overflow standpipe (plausible): from the lower plate into the sphere's center, with a ring of ports near its end
so, sw = d["standpipe_od"].value, d["standpipe_wall"].value
pipe = cq.Workplane("XZ").workplane(offset=-(y2 + bt)).center(0, -rin * 0.45).circle(so / 2).circle(so / 2 - sw).extrude(y2 + bt)
ports = cq.Workplane("XY")
for k in range(6):
    a = k * 60.0
    ports = ports.union(cq.Workplane("XY").cylinder(so + 4, d["standpipe_hole"].value / 2)
                        .rotate((0, 0, 0), (0, 1, 0), 90).rotate((0, 0, 0), (0, 0, 1), 0)
                        .rotate((0, 0, 0), (0, 1, 0), a).translate((0, 15 + 12 * (k % 2), -rin * 0.45)))
pipe = pipe.cut(ports)
body = body.union(pipe)

part = Part(
    slug="rs25-pogo-accumulator-assembly",
    name="RS-25 pogo accumulator assembly (accumulator and Z-baffle), LPBF Alloy 718, Aerojet Rocketdyne",
    catalog_id="rs25-pogo-accumulator-assembly",
    material="IN718",
    process="LPBF, then HIP and machining",
    grade="D",
    grade_reason="envelope only: a 'beachball-sized' sphere (S1) sized from the Shuttle baseline 0.6 ft3 gas volume "
                 "(S12) and a rough scale from a copyrighted photo with a hand for scale; the neck, flange, Z-baffle, "
                 "overflow standpipe and charge boss are plausible.",
    sources=S,
    dims=d,
    plausible=["the neck, mating flange and bolt pattern to the LOX duct", "the Z-baffle drawn as two offset "
               "perforated half-plates joined by a web (S1 names a 'pogo-z baffle'; its form is not "
               "published)", "the overflow standpipe's size, port count and position (S11 says a multi-holed pipe "
               "reaches the center)", "the shell wall (4 mm) and the top charge boss"],
    pins_down=["function and location: a gas-charged branch accumulator on the LOX duct between the low- and "
               "high-pressure oxidizer turbopumps, helium-precharged then fed GO2 from the heat exchanger (S11)",
               "size class: beachball-sized (S1); the baseline Shuttle gas volume 0.6 ft3 fills a 319 mm sphere (S12)"],
    still_guessed=["every dimension (+-15 % on the sphere at best)", "whether the printed shell is a sphere or an "
                   "ellipsoid and how it meets the duct", "the Z-baffle's real form and perforation"],
    min_wall=d["standpipe_wall"].value,
    min_hole=d["standpipe_hole"].value,
    section_axis="x",
    view=(1.0, -0.8, 0.6),
    role="Pogo suppressor on each RS-25: a gas-charged accumulator on the LOX duct ahead of the high-pressure oxidizer "
         "turbopump that adds compliance to the feed line so it cannot couple with the vehicle's structural modes. "
         "The printed assembly (accumulator plus Z-baffle, Alloy 718) removed more than 100 welds, cut cost nearly "
         "35 % and production time more than 80 %, and was first hot-fired on development engine E0528 at Stennis "
         "on 2017-12-13 (S1).",
    method="""
1. Size: NASA calls the part beachball-sized (S1). The 1977 Shuttle pogo study (S12) gives the baseline accumulator
   gas volume as 0.6 ft3, which fills a 319 mm sphere; S1's photo (credited to Aerojet Rocketdyne, cited only)
   shows a sphere roughly 25-35 cm across under a technician's hand. A 330 mm OD sphere is drawn (+-50 mm).
2. Layout from S11: a branch accumulator on the LOX duct ahead of the HPOTP, with a multi-holed overflow pipe
   reaching its center to hold the liquid level, and a charge inlet at the high point.
3. Everything else (neck, flange, bolt pattern, Z-baffle form, standpipe size, wall) is plausible only.
""",
    section_suggestion="a full-size 11 mm-tall slice of the perforated Z-baffle plates and web (about 100 x 45 mm) on the T3 plate",
    print_note="""
At about 335 x 368 x 353 mm the assembly is far beyond FT-1's beds (best whole-part scale 0.046, on the D40
plate). Print a full-size 11 mm-tall slice through the Z-baffle (perforated plates with 8 mm holes, 3 mm plate,
the connecting web) on the T3 plate as a perforated-baffle coupon, or the whole assembly at 0.046x as a shape check
only (the shell wall would then be 0.18 mm, below FT-1's resolution). Alloy 718 is not an FT-1 alloy yet; 316L
stands in.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.1, angtol=0.3)
