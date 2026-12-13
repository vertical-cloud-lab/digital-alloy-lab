"""MHI/JAXA LE-9 (H3 first stage) additively manufactured components: drawn here is the injector body with its
coaxial element holes, LOX dome and hydrogen manifold. Envelope reconstruction for issue 430 (grade D): sized from the
stated 150 tonf vacuum thrust at an assumed chamber pressure; no LE-9 dimension is used.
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
    Source("S1", "Additive Manufacturing in Japanese Flagship Launch Vehicles (in Japanese)",
           "JAXA (Journal of the Gas Turbine Society of Japan)", "2022",
           "https://jaxa.repo.nii.ac.jp/record/2000207/files/AC2200023000.pdf", "copyrighted, cited only",
           "AM target parts (injector body and elements, chamber manifold, turbopump casing, bent pipes, valve casings); "
           "Table 2 LE-9 specification; Figs. 12-13"),
    Source("S2", "Additive manufacturing development for LE-9 engine (IAC-18) / Laser Metal Deposition for LE-9 (IAC-19)",
           "MHI / JAXA (IAF)", "2018-2019", "https://iafastro.directory/iac/archive/browse/IAC-18/C4/3/46867/",
           "copyrighted, cited only", "more than 10 AM parts in the qualification model"),
]
F, pc, cf = 1471000.0, 10.0e6, 1.85
at = F / (cf * pc)
rt = math.sqrt(at / math.pi) * 1000
d = {
    "thrust_vac": Dim(1471.0, "S1 Table 2 (stated, 150 tonf vacuum at 100 %)", "+-1 %", unit="kN"),
    "pc": Dim(10.0, "est.: chamber pressure of a large expander-bleed engine (not in S1)", "+-25 %", unit="MPa"),
    "cf": Dim(cf, "est.: vacuum thrust coefficient", "+-5 %", unit="-"),
    "throat_dia": Dim(round(2 * rt), "derived: At = F / (Cf x Pc) (sets the injector size)", "+-15 %"),
    "face_dia": Dim(round(2 * rt * 1.6), "est.: chamber diameter at contraction ratio about 2.6 = injector face", "+-15 %"),
    "flange_od": Dim(round(2 * rt * 1.6) + 240, "est.: bolted flange to the main combustion chamber, bolts outside the hydrogen manifold", "+-60 mm"),
    "face_t": Dim(60.0, "est.: face plate plus hydrogen cavity plus LOX plate", "+-20 mm"),
    "element_hole": Dim(10.0, "est.: coaxial element bores, 73 drawn (real count not public)", "+-4 mm"),
    "dome_wall": Dim(12.0, "est.: LOX dome wall", "+-4 mm"),
    "lox_inlet": Dim(150.0, "est.: LOX inlet bore", "+-40 mm"),
    "h2_ring": Dim(50.0, "est.: hydrogen manifold box section", "+-20 mm"),
}
rf = d["face_dia"].value / 2
ro, tf = d["flange_od"].value / 2, d["face_t"].value
wd, rl, hr = d["dome_wall"].value, d["lox_inlet"].value / 2, d["h2_ring"].value
body = cq.Workplane("XY").circle(ro).extrude(30).union(cq.Workplane("XY").circle(rf + 25).extrude(tf))
dome = cq.Workplane("XY").add(cq.Solid.makeSphere(rf + 25, cq.Vector(0, 0, tf), angleDegrees1=0, angleDegrees2=90))
body = body.union(dome).union(cq.Workplane("XY").circle(rl + wd).extrude(rf + 70).translate((0, 0, tf)))
body = body.cut(cq.Workplane("XY").add(cq.Solid.makeSphere(rf + 25 - wd, cq.Vector(0, 0, tf), angleDegrees1=0, angleDegrees2=90)))
body = body.cut(cq.Workplane("XY").circle(rl).extrude(rf + 80).translate((0, 0, tf)))
# hydrogen manifold: box ring around the face plate with one inlet
ring = cq.Workplane("XY").circle(rf + 25 + hr).circle(rf + 20).extrude(hr).translate((0, 0, 30))
ring = ring.cut(cq.Workplane("XY").circle(rf + 25 + hr - 8).circle(rf + 28).extrude(hr - 16).translate((0, 0, 38)))
body = body.union(ring)
body = body.union(cq.Workplane("YZ").circle(24).extrude(160).translate((rf + 25 + hr - 20, 0, 30 + hr / 2)))
body = body.cut(cq.Workplane("YZ").circle(18).extrude(140).translate((rf + 25 + hr - 30, 0, 30 + hr / 2)))
# hydrogen cavity inside the face plate, then the element bores through the face
body = body.cut(cq.Workplane("XY").circle(rf).extrude(20).translate((0, 0, 15)))
pts = [(0.0, 0.0)]
for r, nn in ((0.25 * rf, 12), (0.5 * rf, 24), (0.75 * rf, 36)):
    pts += [(r * math.cos(2 * math.pi * k / nn), r * math.sin(2 * math.pi * k / nn)) for k in range(nn)]
body = body.cut(cq.Workplane("XY").pushPoints(pts).circle(d["element_hole"].value / 2).extrude(tf + 2).translate((0, 0, -1)))
bolts = [((ro - 25) * math.cos(math.radians(a)), (ro - 25) * math.sin(math.radians(a))) for a in range(0, 360, 12)]
body = body.cut(cq.Workplane("XY").pushPoints(bolts).circle(9).extrude(32).translate((0, 0, -1)))

part = Part(
    slug="mhi-jaxa-le9-am-injector-components",
    name="MHI/JAXA LE-9 additively manufactured injector body (H3 first-stage LOX/LH2 expander-bleed engine)",
    catalog_id="mhi-jaxa-le9-am-injector-components",
    material="IN718",
    process="LPBF (est.; S1 says metal 3D printer)",
    grade="D",
    grade_reason="S1 names the AM parts and gives the engine's thrust but no part dimension; the injector body is sized "
                 "from 150 tonf at an assumed 10 MPa, and its internal layout is plausible.",
    sources=S,
    dims=d,
    plausible=["every dimension (10 MPa, contraction about 2.6)", "73 coaxial element bores on three rings plus the center",
               "LOX dome with axial inlet, hydrogen box-ring manifold with one inlet, hydrogen cavity in the face plate",
               "IN718: the alloy is not public"],
    pins_down=["the AM part set: injector body and elements, combustion chamber manifold, turbopump casing, bent pipes and "
               "valve casings (S1)", "150 tonf vacuum, LOX/LH2, mixture ratio 5.9, expander bleed cycle (S1 Table 2)"],
    still_guessed=["all geometry", "element count and type", "which pieces are printed in one part"],
    min_wall=8.0, min_hole=d["element_hole"].value,
    section_axis="y", view=(1.0, -1.0, 0.6),
    role="The LE-9 is the expander-bleed LOX/LH2 first-stage engine of Japan's H3 launcher (two or three per vehicle, 150 "
         "tonf vacuum). JAXA and MHI print its injector body and elements, combustion chamber manifold, turbopump casing, "
         "bent pipes and valve casings, all pressure shells that carry engine loads, to cut lead time and cost; the AM "
         "parts are qualified per part and then verified in engine firing tests (S1).",
    method="""
1. Thrust 1,471 kN vacuum (S1 Table 2). With an assumed 10 MPa and vacuum Cf 1.85 the throat is about 320 mm; the
   injector face is drawn at the chamber diameter (contraction about 2.6), about 510 mm.
2. A 60 mm face plate with a hydrogen cavity, 73 coaxial element bores on three rings and the center, a LOX dome
   with an axial inlet, a hydrogen box-ring manifold with one inlet, and a flange with 30 bolts (all est.).
""",
    section_suggestion="a full-size 11 mm slice of the face plate across two element rings (about 100 x 47 mm) on the T3 plate",
    print_note="""
The injector body (about 0.65 m across, est.) is beyond FT-1. A full-size 11 mm slice of the face plate across two
rings of element bores fits the T3 plate and shows the bores and hydrogen cavity at true size.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.2, angtol=0.25)
