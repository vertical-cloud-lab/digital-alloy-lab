"""CoAspire RAACM cruise missile airframe (printed fuselages, wings and fins by Divergent, USAF contract, flight-tested
2025). Envelope reconstruction for issue 430 (grade D): only the size class (MK-82 / GBU-38) is public.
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
    Source("S1", "CoAspire and Divergent Technologies achieve rapid development and successful flight test for RAACM",
           "3D Printing Industry", "2025-05-12",
           "https://3dprintingindustry.com/news/coaspire-and-divergent-technologies-achieve-rapid-development-and-successful-flight-test-for-raacm-239410/",
           "copyrighted, cited only", "fuselages, wings and fins in 10 weeks; flight test in 14 weeks; MK-82 / GBU-38 size class; DAPS"),
    Source("S2", "America's arsenal of tomorrow: Divergent 3D-prints cruise missiles", "Axios", "2026-03-23",
           "https://www.axios.com/2026/03/23/divergent-3d-printing-missiles-pentagon", "copyrighted, cited only", "cost context"),
]
d = {
    "body_dia": Dim(273.0, "est.: MK-82 body diameter (10.75 in), the size class S1 names", "+-40 mm"),
    "length": Dim(2200.0, "est.: MK-82 / GBU-38 length class (S1 names the class)", "+-300 mm"),
    "skin": Dim(3.0, "est.: printed aluminum skin", "+-1.5 mm"),
    "nose_len": Dim(380.0, "est.: ogive nose", "+-100 mm"),
    "tail_len": Dim(250.0, "est.: boat tail", "+-80 mm"),
    "frame_pitch": Dim(300.0, "est.: internal ring frames", "+-100 mm"),
    "frame_depth": Dim(15.0, "est.", "+-5 mm"),
    "wing_span": Dim(1500.0, "est.: deployed span of pop-out wings", "+-400 mm"),
    "wing_chord": Dim(200.0, "est.", "+-60 mm"),
    "wing_t": Dim(20.0, "est.: about 10 % thick", "+-6 mm"),
    "fin_span": Dim(200.0, "est.: four tail fins in an X", "+-60 mm"),
    "fin_root": Dim(250.0, "est.", "+-60 mm"),
    "fin_tip": Dim(140.0, "est.", "+-50 mm"),
    "fin_t": Dim(8.0, "est.", "+-3 mm"),
}
R, L, s = d["body_dia"].value / 2, d["length"].value, d["skin"].value
ln, lt = d["nose_len"].value, d["tail_len"].value
n = 16
nose = [(R * math.sqrt(1 - (1 - i / n) ** 2), L - ln * (i / n)) for i in range(n + 1)]  # from the tip back to the body
outer = [(0, L)] + nose[1:] + [(R, lt), (R * 0.72, 0), (0, 0)]
prof = cq.Workplane("XZ").polyline(outer).close()
body = prof.revolve(360, (0, 0, 0), (0, 1, 0))
innerp = [(0, L - s * 3)] + [(r - s, z) for (r, z) in nose[2:]] + [(R - s, lt), (R * 0.72 - s, s), (0, s)]
body = body.cut(cq.Workplane("XZ").polyline(innerp).close().revolve(360, (0, 0, 0), (0, 1, 0)))
fp, fd = d["frame_pitch"].value, d["frame_depth"].value
z = lt + 100.0
while z < L - ln:
    body = body.union(cq.Workplane("XY").circle(R - s + 0.5).circle(R - s - fd).extrude(s).translate((0, 0, z)))
    z += fp
# wings: one straight wing through the body top (pop-out wing, drawn deployed)
ws, wc, wt = d["wing_span"].value, d["wing_chord"].value, d["wing_t"].value
zw = 0.55 * L
wing = cq.Workplane("XZ").ellipse(wc / 2, wt / 2).extrude(ws / 2, both=True).rotate((0, 0, 0), (0, 0, 1), 90)
wing = wing.translate((0, 0, zw)).translate((0, 0, 0))
wing = wing.rotate((0, 0, zw), (1, 0, zw), 90).translate((0, R + wt / 2 - 4, 0))
body = body.union(wing)
# tail fins in an X
fs, fr, ftp, ft = d["fin_span"].value, d["fin_root"].value, d["fin_tip"].value, d["fin_t"].value
fin = (cq.Workplane("XZ").polyline([(R - 5, lt + 10), (R + fs, lt + 10 + (fr - ftp)), (R + fs, lt + 10 + fr), (R - 5, lt + 10 + fr)])
       .close().extrude(ft / 2, both=True))
for k in range(4):
    body = body.union(fin.rotate((0, 0, 0), (0, 0, 1), 45 + 90 * k))

part = Part(
    slug="divergent-coaspire-raacm-airframe",
    name="CoAspire RAACM cruise missile airframe (printed fuselages, wings and fins by Divergent DAPS; USAF; flight-tested 2025)",
    catalog_id="divergent-coaspire-raacm-airframe",
    material="AlSi10Mg",
    process="LPBF (est.; source says industrial 3D printing)",
    grade="D",
    grade_reason="S1 gives only the size class (MK-82 / GBU-38) and that the fuselages, wings and fins are printed; every "
                 "dimension and the layout are estimates.",
    sources=S,
    dims=d,
    plausible=["every dimension (MK-82 class)", "a single pop-out wing on top and four X tail fins",
               "a thin skin with ring frames (the real structure is likely a printed node-and-panel assembly)",
               "AlSi10Mg: the material is not public"],
    pins_down=["printed fuselage, wing and fin structures by Divergent (S1)", "MK-82 / GBU-38 size class (S1)"],
    still_guessed=["all geometry", "how the fuselage is split into printed segments and joined", "material"],
    min_wall=s, min_hole=None,
    section_axis="y", view=(1.0, -0.6, 0.5),
    role="The airframe of CoAspire's Rapidly Adaptable Affordable Cruise Missile, an air-launched, precision-guided "
         "cruise missile in the 500 lb bomb size class, built under a U.S. Air Force contract. Divergent designed and "
         "printed the fuselages, wings and fins with its Adaptive Production System; the first deliveries came within "
         "10 weeks and a flight test that met all requirements followed within 14 weeks (S1).",
    method="""
1. S1 names the size class (MK-82 / GBU-38). The body is drawn at the MK-82 diameter (273 mm) and a 2.2 m length.
2. Ogive nose (380 mm), boat tail (250 mm), 3 mm skin with ring frames every 300 mm (est.).
3. One deployed pop-out wing (1.5 m span, 200 mm chord) and four X tail fins (est.).
""",
    section_suggestion="a full-size 11 mm slice of the skin and one ring frame (a 100 mm arc) on the T3 plate",
    print_note="""
At about 2.2 m long the airframe is far beyond FT-1; the whole missile fits only at 0.02x. A full-size 11 mm slice
of the skin and a ring frame shows the wall at true thickness.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.5, angtol=0.3)
