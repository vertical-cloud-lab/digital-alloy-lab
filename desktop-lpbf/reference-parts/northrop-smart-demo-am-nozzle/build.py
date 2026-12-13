"""Northrop Grumman SMART Demo solid rocket motor: additively manufactured nozzle structure (housing) of the 2024
SMART Demo motor (30 in diameter, 150 in long; static-fired 2025). Reconstruction for issue 430, grade C: the
housing's profile is traced from the maker's cutaway of that motor (2024 datasheet, p. 2), scaled from the stated
30 in motor diameter. The cutaway is marked 'Not to Scale', but its length-to-diameter ratio agrees with the stated
150 x 30 in to 2-3 %, and the scaled throat (123 mm) matches a thrust/pressure estimate; the liners, throat insert
and exit cone (not printed) are left out. The attach flange and bolts are plausible, not drawn in the source.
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
    Source("S1", "Northrop Grumman tests rocket motor with AM nozzle", "Metal AM magazine", "2025-09",
           "https://www.metal-am.com/northrop-grumman-tests-rocket-motor-with-am-nozzle/",
           "copyrighted, cited only (page refused the runner, 403; read from a search summary)",
           "second SMART Demo static test at Promontory, Utah, with an additively manufactured primary nozzle"),
    Source("S2", "Northrop Grumman tests new solid rocket motor (SMART Demo, 2023-12-07)", "SpaceNews", "2023-12",
           "https://spacenews.com/?p=213768", "copyrighted, cited only (read from a search summary; 429 on fetch)",
           "static fire on 7 December 2023 at Promontory, about half a minute; additively manufactured parts "
           "including a titanium structure in the nozzle; internally funded"),
    Source("S3", "Northrop Grumman tests solid rocket motor", "Digital Engineering 24/7", "2023-12",
           "https://www.digitalengineering247.com/article/northrop-grumman-tests-solid-rocket-motor",
           "copyrighted, cited only (search summary)", "nozzle structure components and long-lead tooling made by AM; "
           "developed in under a year; lead times cut 75 % across the demo's technologies"),
    Source("S4", "Solid Motor Annual Rocket Technology (SMART) Demonstrator", "Northrop Grumman", "2025",
           "https://northropgrumman.com/space/smart-demo", "copyrighted, cited only",
           "annual design-build-test series; additively manufactured motor components and tooling"),
    Source("S5", "2024 SMART Demo datasheet (approved for public release)", "Northrop Grumman", "2025",
           "https://media.northropgrumman.com/e1b04591-29f4-4c4b-926c-b3850018c858/SMART-Demo-datasheet-2024_Original%20file.pdf",
           "copyrighted, cited only", "p. 2: cutaway of the 2024 motor (marked 'Not to Scale') with the "
           "'Additively Manufactured Nozzle Structure' labeled, traced and scaled for the housing profile; Motor "
           "Specifications table: 4,200 lbm propellant, 40 s burn, 38,000 lbf max vacuum thrust, total length 150 in, "
           "motor diameter 30 in; AM components list 'high-strength nozzle structure'"),
    Source("S6", "2025 SMART Demo datasheet (NG25-2002)", "Northrop Grumman", "2025",
           "https://media.northropgrumman.com/5a6931e5-3bdc-4d91-9ec6-b427002e47b8/smart-demo-data-sheet_2025_v15_Original%20file.pdf",
           "copyrighted, cited only", "2025 motors BAMM 2.0 and SMASH!22, building on previous projects; BAMM 2.0 "
           "lists additively manufactured components"),
    Source("S7", "Northrop solid rocket motor test (BAMM!29 2.0)", "The Defense Post", "2026-02-02",
           "https://thedefensepost.com/2026/02/02/northrop-solid-rocket-motor-test/", "copyrighted, cited only",
           "BAMM!29 2.0 is a 29 in motor, static-fired two months after SMASH!22 (22 in); both in the program's "
           "third year"),
]
# The cutaway on p. 2 of the 2024 datasheet (S5) was rendered at 300 dpi; the light-gray band its "Additively
# Manufactured Nozzle Structure" arrow touches was traced column by column (top and bottom bands averaged).
PX = 762.0 / 425.0  # mm per pixel: the 30 in case (S5 table) spans 425 +- 5 px in the cutaway
d = {
    "motor_dia": Dim(762.0, "S5 p. 2 Motor Specifications (stated: 30 in, the 2024 motor with the AM nozzle "
                            "structure)", "+-0.5 in"),
    "motor_len": Dim(3810.0, "S5 p. 2 (stated: total length 150 in)", "+-0.5 in",
                     note="check only: the cutaway's length/diameter is 4.89 vs 5.00 stated"),
    "throat_dia": Dim(round(68.5 * PX, 0), "S5 p. 2 cutaway, scaled from the 30 in case (68.5 px gas-side throat)",
                      "+-20 % (figure marked not to scale)",
                      note="check: 38,000 lbf max vacuum thrust (S5) at Cf 1.6-1.7 and 1,000-1,500 psi gives 117-140 mm"),
    "exit_dia": Dim(round(240 * PX, 0), "S5 p. 2 cutaway, scaled (gas side at the exit plane; not part of the print)",
                    "+-20 %", note="area ratio about 12"),
    "fwd_ro": Dim(round(106 * PX, 0), "S5 p. 2 cutaway, scaled: outer radius at the forward end", "+-20 %"),
    "fwd_ri": Dim(round(95 * PX, 0), "S5 p. 2 cutaway, scaled: inner radius at the forward end", "+-20 %"),
    "aft_ro": Dim(round(78 * PX, 0), "S5 p. 2 cutaway, scaled: outer radius of the aft (cylindrical) part", "+-20 %"),
    "thr_ri": Dim(round(64 * PX, 0), "S5 p. 2 cutaway, scaled: inner radius at the thickest point (near the throat "
                                     "plane), where the liner and throat insert sit", "+-20 %"),
    "cone_len": Dim(round(90 * PX, 0), "S5 p. 2 cutaway, scaled: length of the conical forward part", "+-20 %"),
    "len": Dim(round(140 * PX, 0), "S5 p. 2 cutaway, scaled: overall length of the band (forward end to where the "
                                   "exit cone takes over)", "+-20 %"),
    "aft_lip": Dim(10.0, "est.: the band thins to a feather edge in the cutaway; a 10 mm aft lip is assumed", "+-5"),
    "flange_t": Dim(15.0, "est.: forward attach flange to the aft polar boss (not drawn in the source)", "+-5"),
    "flange_w": Dim(40.0, "est.", "+-10"),
    "flange_bolts": Dim(24, "est.", "+-8", unit="count"),
    "bolt_hole": Dim(13.0, "est.: M12 clearance", "+-2"),
}
L, Lc, lip = d["len"].value, d["cone_len"].value, d["aft_lip"].value
fro, fri, aro, tri = d["fwd_ro"].value, d["fwd_ri"].value, d["aft_ro"].value, d["thr_ri"].value
# traced profile (z from the forward end, mm): outer and inner radii, px values x PX from the 300 dpi trace
tr = [(0, 106, 95), (10, 102, 92), (20, 99, 88), (30, 96, 85), (40, 92, 82), (50, 89, 79), (60, 85, 75),
      (70, 83, 72), (80, 80, 68), (90, 79, 66), (100, 78, 64), (110, 78, 66), (120, 78, 68), (130, 78, 72)]
outer = [(z * PX, ro * PX) for z, ro, ri in tr] + [(L, aro)]
inner = [(z * PX, ri * PX) for z, ro, ri in tr] + [(L, aro - lip)]
loop = [(r, z) for z, r in inner] + [(r, z) for z, r in reversed(outer)]
shell = cq.Workplane("XZ").polyline(loop).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
# plausible forward flange: a ring outside the forward end, bolting to the aft polar boss
ft, fw, nb = d["flange_t"].value, d["flange_w"].value, int(d["flange_bolts"].value)
flange = cq.Solid.makeCylinder(fro + fw, ft).cut(cq.Solid.makeCylinder(fri + 2.0, ft))
body = shell.fuse(flange)
rbc = fro + fw / 2
holes = [cq.Solid.makeCylinder(d["bolt_hole"].value / 2, ft + 2,
                               cq.Vector(rbc * math.cos(math.radians(k * 360.0 / nb)),
                                         rbc * math.sin(math.radians(k * 360.0 / nb)), -1)) for k in range(nb)]
tool = holes[0]
for h in holes[1:]:
    tool = tool.fuse(h)
noz = body.cut(tool).clean()
noz = max(noz.Solids(), key=lambda s_: s_.Volume()) if hasattr(noz, "Solids") else noz

part = Part(
    slug="northrop-smart-demo-am-nozzle",
    name="Northrop Grumman 2024 SMART Demo solid rocket motor (30 in): additively manufactured nozzle structure "
         "(housing), traced from the maker's cutaway",
    catalog_id="northrop-smart-demo-am-nozzle",
    material="Ti-6Al-4V",
    process="AM (process not published)",
    grade="C",
    grade_reason="the motor that carried the AM nozzle structure is stated to be 30 in in diameter and 150 in long "
                 "(S5 p. 2), and the housing's profile is traced from the maker's cutaway of that motor, scaled from "
                 "the 30 in case. The cutaway is marked 'Not to Scale': its length/diameter agrees with the stated "
                 "numbers to 2-3 % and the scaled 123 mm throat matches a thrust/pressure estimate, but the housing's "
                 "radii, length and wall (about 20 mm) carry +-20 %. The forward flange and bolts are not in the "
                 "source (estimates); the alloy is titanium only by association with the 2023 motor (S2).",
    sources=S,
    dims=d,
    plausible=["the forward attach flange (24 x M12 on a ring outside the forward end): the cutaway shows no flange",
               "the 10 mm aft lip (the band thins to a feather edge under the exit cone in the cutaway)",
               "Ti-6Al-4V: S2 says the 2023 motor's AM nozzle structure was titanium; the 2024 alloy is not stated"],
    pins_down=["motor diameter 30 in and total length 150 in, 38,000 lbf max vacuum thrust, 40 s burn (S5 p. 2, "
               "stated)", "which part of the nozzle is the AM structure: the housing band around the entrance and "
               "throat, from the aft dome to the start of the exit cone (S5 p. 2 cutaway, labeled)",
               "housing about 380 mm across at the forward end, 280 mm aft, 250 mm long; throat about 123 mm, exit "
               "about 430 mm (scaled from S5 p. 2)", "an AM primary nozzle on the second SMART Demo motor, static-"
               "fired at Promontory, Utah (S1)"],
    still_guessed=["the true proportions (the cutaway is marked not to scale)", "the attach features, wall "
                   "thickness and any stiffening or lattice", "the AM process and alloy",
                   "the liners, throat insert and exit cone are not part of the print and are left out"],
    min_wall=d["aft_lip"].value,
    min_hole=d["bolt_hole"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="SMART Demo (Solid Motor Annual Rocket Technology) is Northrop Grumman's internally funded series of solid "
         "rocket motor demonstrators, each designed, built and static-fired within about a year at Promontory, "
         "Utah. The 2024 motor (30 in across, 150 in long, 38,000 lbf) has an additively manufactured "
         "'high-strength nozzle structure': the housing that holds the throat insert and liners, carries the nozzle's "
         "pressure and thrust loads into the case's aft polar boss and holds the exit cone (S5). The 2023 motor had "
         "an AM titanium structure in its nozzle (S2).",
    method="""
1. The 2024 datasheet (S5 p. 2) states the motor's diameter (30 in) and total length (150 in) and labels its
   'Additively Manufactured Nozzle Structure' in a cutaway marked 'Not to Scale'.
2. The cutaway was rendered at 300 dpi. The case spans 425 +- 5 px, so 1 px = 1.79 mm; the motor's length in the
   figure is 2,079 px, 4.89 diameters against 5.00 stated, so the figure is close to proportional.
3. The light-gray band touched by the AM nozzle structure arrow was traced every 5 px (top and bottom averaged):
   a cone from about 380 mm outside diameter at the forward end to 280 mm at the throat plane, then a cylinder to
   where the exit cone takes over, about 250 mm long, with a wall of 18-25 mm. Those radii are revolved.
4. Checks: the scaled gas-side throat is 123 mm; 38,000 lbf at a thrust coefficient of 1.6-1.7 and 1,000-1,500 psi
   gives 117-140 mm. The scaled exit (430 mm) gives an area ratio of about 12.
5. A forward attach flange with 24 M12 holes is added as a plausible feature; the cutaway shows none.
""",
    section_suggestion="a 10 mm-tall, 100 mm-long arc of the cylindrical aft part (280 mm across, 20 mm wall) on "
                       "the T3 plate",
    print_note="""
At about 0.46 m across the flange and 0.25 m long the housing is beyond FT-1. A full-size 100 mm arc of the
cylindrical aft part, 10 mm tall with its 20 mm wall, fits the T3 plate; titanium is not an FT-1 alloy, so 316L or
AlSi10Mg stand in for a geometry check.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(noz), HERE, tol=0.1, angtol=0.3)
