"""Intuitive Machines Nova-C (IM-1 'Odysseus') VR900 main engine: the upper nozzle section built by Sciaky EBAM in a
refractory alloy. Reconstruction for issue 430 (grade D: no dimension published; sized from the engine's thrust class
and an assumed chamber pressure). Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

LBF = 4.448222
S = [
    Source("S1", "Metal Engine Nozzle 3D Printed for Intuitive Machines' Lunar Mission", "3DPrint.com", "2023",
           "https://3dprint.com/310466/metal-engine-nozzle-3d-printed-for-intuitive-machines-lunar-mission/",
           "copyrighted, cited only", "photo; three upper sections made, two for hot fire (page refused the runner)"),
    Source("S2", "Intuitive Machines Lands on the Moon Using Sciaky EBAM-Made Part (press release)", "Sciaky",
           "2024-02", "https://sciaky.com/news/press-releases/ebam-part-lands-on-moon-with-intuitive-machines",
           "copyrighted, cited only (search summary)",
           "upper section of the main engine nozzle in a refractory alloy, built in about 16 h by EBAM; two more "
           "sections for hot-fire testing; met expectations in flight"),
]
d = {
    "thrust": Dim(900 * LBF, "est.: VR900 read as a 900 lbf-class engine (designation); not stated in the sources read",
                  "+-20 %", unit="N"),
    "chamber_pressure": Dim(1.2, "est.: pressure-fed LOX/methane lander engine (about 175 psia)", "+-40 %", unit="MPa"),
    "thrust_coeff": Dim(1.85, "est.: vacuum Cf, LOX/methane, area ratio about 50", "+-0.08", unit="-"),
    "throat_dia": Dim(0.0, "derived: At = F/(Cf Pc) (estimate)", "+-25 %"),
    "eps_top": Dim(6.0, "plausible: the printed section starts where the cooled chamber hands over", "unknown",
                   unit="-"),
    "eps_bottom": Dim(20.0, "plausible: joint to a lower nozzle extension", "unknown", unit="-"),
    "angle_top": Dim(28.0, "est.: bell wall angle near the start of the section", "+-6", unit="deg"),
    "angle_bottom": Dim(14.0, "est.: bell wall angle at the joint", "+-5", unit="deg"),
    "wall": Dim(1.5, "est.: radiation-cooled refractory wall", "+-0.7"),
    "top_flange_w": Dim(18.0, "plausible", "unknown"),
    "top_flange_t": Dim(6.0, "plausible", "unknown"),
    "top_bolts": Dim(24, "plausible", "unknown", unit="count"),
    "bot_flange_w": Dim(12.0, "plausible", "unknown"),
    "bot_flange_t": Dim(4.0, "plausible", "unknown"),
    "bot_bolts": Dim(32, "plausible", "unknown", unit="count"),
    "bolt_hole": Dim(5.5, "plausible: M5 clearance", "unknown"),
}
At = d["thrust"].value / (d["thrust_coeff"].value * d["chamber_pressure"].value)
dt = math.sqrt(4 * At / math.pi)
d["throat_dia"].value = round(dt, 1)
r0 = dt / 2 * math.sqrt(d["eps_top"].value)
r1 = dt / 2 * math.sqrt(d["eps_bottom"].value)
a0, a1 = math.radians(d["angle_top"].value), math.radians(d["angle_bottom"].value)
# wall angle falling linearly with length: r(z) = r0 + tan(a0) z + (tan(a1) - tan(a0)) z^2 / (2 L); solve L for r(L) = r1
L = 2 * (r1 - r0) / (math.tan(a0) + math.tan(a1))
N = 14
zs = [L * i / N for i in range(N + 1)]
rs = [r0 + math.tan(a0) * z + (math.tan(a1) - math.tan(a0)) * z * z / (2 * L) for z in zs]
w = d["wall"].value
inner = list(zip(rs, zs))
outer = [(r + w, z) for r, z in reversed(inner)]
shell = cq.Workplane("XZ").polyline(inner + outer).close().revolve(360, (0, 0, 0), (0, 1, 0))
tf = (cq.Workplane("XY").circle(r0 + w + d["top_flange_w"].value).circle(r0 + w / 2).extrude(d["top_flange_t"].value)
      .cut(cq.Workplane("XY").polarArray(r0 + w + d["top_flange_w"].value * 0.55, 0, 360, int(d["top_bolts"].value))
           .circle(d["bolt_hole"].value / 2).extrude(d["top_flange_t"].value + 1)))
bf = (cq.Workplane("XY").workplane(offset=L - d["bot_flange_t"].value)
      .circle(r1 + w + d["bot_flange_w"].value).circle(r1 + w / 2).extrude(d["bot_flange_t"].value)
      .cut(cq.Workplane("XY").workplane(offset=L - d["bot_flange_t"].value - 1)
           .polarArray(r1 + w + d["bot_flange_w"].value * 0.55, 0, 360, int(d["bot_bolts"].value))
           .circle(d["bolt_hole"].value / 2).extrude(d["bot_flange_t"].value + 2)))
noz = shell.union(tf).union(bf)

part = Part(
    slug="intuitive-machines-nova-c-engine-nozzle-upper",
    name="Intuitive Machines Nova-C VR900 main engine: EBAM refractory upper nozzle section (envelope model)",
    catalog_id="intuitive-machines-nova-c-engine-nozzle-upper",
    material="C103",
    process="DED-wire-EB (EBAM)",
    grade="D",
    grade_reason="the role (upper section of the descent engine nozzle), refractory alloy, EBAM process and 16 h build are "
                 "stated (S2), but no dimension is published; the section is sized from a throat derived from an assumed "
                 "900 lbf thrust and 1.2 MPa chamber, between plausible area ratios 6 and 20.",
    sources=S,
    dims=d,
    plausible=["alloy drawn as C-103 niobium (S2 says only 'refractory alloy')", "area ratios of the section's ends",
               "bell wall angles", "both bolted flanges", "1.5 mm wall"],
    pins_down=["upper section of the main (descent) engine nozzle of the Nova-C lander, refractory alloy, Sciaky EBAM, "
               "about 16 h per part; three made, two hot-fired, one flew on IM-1, which landed in February 2024 (S1, S2)",
               f"throat about {dt:.0f} mm for 900 lbf at 1.2 MPa (estimate)"],
    still_guessed=["thrust and chamber pressure of the VR900", "where the section starts and ends", "contour, wall, "
                   "flanges and the alloy"],
    min_wall=w,
    min_hole=d["bolt_hole"].value,
    section_axis="y",
    view=(1.0, -1.0, 0.45),
    role="Upper section of the nozzle of the VR900 LOX/liquid-methane main engine of Intuitive Machines' Nova-C lander, "
         "the engine that braked IM-1 'Odysseus' to the first US lunar landing since 1972 (February 2024). Sciaky built "
         "it by EBAM wire deposition in a refractory alloy in about 16 h; it sits between the engine's chamber/throat "
         "and the lower nozzle (S1, S2).",
    method="""
1. Throat: At = F / (Cf Pc) with F = 900 lbf (read from the VR900 designation), Pc = 1.2 MPa and Cf = 1.85, all
   estimates: about 48 mm.
2. The printed section is assumed to run from area ratio 6 to 20 with a bell-like wall whose angle falls from 28 to
   14 deg; that sets its length (about 124 mm).
3. Flanges, wall and alloy (C-103 niobium drawn) are plausible; no figure with dimensions was found (S1 refused the
   runner).
""",
    section_suggestion="a 100 mm arc of the top flange and the first 9 mm of wall (R about 60 mm), on the T3 plate",
    print_note="""
At about 241 mm across the bottom flange and 124 mm tall, the section is about 0.12x on FT-1 as a whole. Print a
full-size arc of the top flange with the start of the 1.5 mm bell wall on the T3 plate. C-103 is not an FT-1 alloy;
IN718 stands in for geometry.
""",
)

if __name__ == "__main__":
    print(f"throat {dt:.1f}, r0 {r0:.1f}, r1 {r1:.1f}, L {L:.1f}")
    finish(part, noz, HERE, tol=0.05, angtol=0.12)
