"""ArianeGroup / ESA Prometheus (LOX/CH4, ~1 MN) turbopump: the printed pump main casing, the biggest part built
on an EOS M400 in one run (IN718). Reconstruction for issue 430, scaled from ESA's photo of the casing on its
400 mm build plate; every number is a Dim with its source. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Prometheus: Precursor of New Low-Cost Rocket Engine Family (as cited in the Edison answer)",
           "ArianeGroup / CNES / ESA", "2019", "", "copyrighted, cited only",
           "printed impellers, turbine disks, housings and casings; cavitation tests (catalog row)"),
    Source("S2", "Prometheus casing prototype (image and caption)", "ESA", "2017-12",
           "https://www.esa.int/ESA_Multimedia/Images/2017/12/Prometheus_casing_prototype",
           "ESA Standard Licence (copyrighted, cited only; copy in the private vendor cache)",
           "the pump main casing on its build plate; 'the biggest part produced with an M400 ALM machine at one "
           "time', Inconel powder, built in one run; proportions read from the 216 px image"),
    Source("S3", "Prometheus (rocket engine)", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/Prometheus_(rocket_engine)",
           "copyrighted, cited only", "LOX/CH4 gas-generator cycle, about 980 kN sea-level thrust, 100 bar"),
]
PX = 400.0 / 150.0  # mm per px in S2: the EOS M400 plate (400 mm, machine spec) spans about 150 px; +-15 %
d = {
    "plate": Dim(400.0, "EOS M 400 build plate 400 x 400 mm (machine spec); about 150 px wide in S2", "+-0"),
    "casing_od": Dim(110 * PX, "S2, top ring about 110 px across, scaled from the plate", "+-15 %"),
    "casing_h": Dim(95 * PX, "S2, casing about 95 px tall above the support zone (the diamond-shaped members "
                             "below are read as build supports, not part)", "+-20 %"),
    "flange_t": Dim(18.0, "est.: top flange", "+-6 mm"),
    "wall": Dim(6.0, "est.: casing wall", "+-2 mm"),
    "volute_r0": Dim(14.0, "est.: volute section radius at the tongue", "+-5 mm"),
    "volute_r1": Dim(38.0, "est.: volute section radius at the discharge", "+-10 mm"),
    "eye_d": Dim(120.0, "est.: pump inlet (eye) diameter", "+-25 mm"),
    "outlet_d": Dim(70.0, "est.: discharge bore", "+-15 mm"),
    "ribs": Dim(8, "S2: diamond-shaped members around the lower casing (read as supports; drawn as 8 ribs)", "+-4", unit="count"),
    "bolts": Dim(24, "est.: top flange bolts", "+-6", unit="count"),
}
Do, H, w = d["casing_od"].value, d["casing_h"].value, d["wall"].value
R = Do / 2
# main shell: a cylinder with a top flange, a conical inlet at the bottom
shell = (cq.Workplane("XZ").moveTo(d["eye_d"].value / 2, 0).lineTo(d["eye_d"].value / 2 + w + 10, 0)
         .lineTo(R - 22, 0.35 * H).lineTo(R - 22, H - d["flange_t"].value).lineTo(R + 18, H - d["flange_t"].value)
         .lineTo(R + 18, H).lineTo(R - 22 - w, H).lineTo(R - 22 - w, 0.35 * H + 4)
         .lineTo(d["eye_d"].value / 2, 12).close().revolve(360, (0, 0, 0), (0, 1, 0)))
# volute: a spiral of growing circular section around the casing at mid height, swept as lofted rings
zv = 0.6 * H
secs = []
n = 12
for i in range(n + 1):
    a = 2 * math.pi * i / n * 0.95
    rs = d["volute_r0"].value + (d["volute_r1"].value - d["volute_r0"].value) * i / n
    rc = R - 22 + rs - 4
    secs.append((a, rc, rs))
vol = None
for (a0, rc0, rs0), (a1, rc1, rs1) in zip(secs[:-1], secs[1:]):
    seg = (cq.Workplane("XZ").moveTo(rc0, zv).circle(rs0).revolve(math.degrees(a1 - a0) + 0.5, (0, 0, 0), (0, 1, 0))
           .rotate((0, 0, 0), (0, 0, 1), -math.degrees(a0)))
    vol = seg if vol is None else vol.union(seg)
body = shell.union(vol)
# discharge pipe tangent at the end of the spiral
a_end, rc_end, rs_end = secs[-1]
pipe = (cq.Workplane("XZ").moveTo(0, 0).circle(rs_end).extrude(-(R + 60))
        .translate((rc_end, 0, zv)).rotate((0, 0, 0), (0, 0, 1), -math.degrees(a_end)))
body = body.union(pipe)
# hollow out the volute passage and the pipe bore, the casing bore
for (a0, rc0, rs0), (a1, rc1, rs1) in zip(secs[:-1], secs[1:]):
    body = body.cut(cq.Workplane("XZ").moveTo(rc0, zv).circle(max(rs0 - w, 4)).revolve(math.degrees(a1 - a0) + 0.5, (0, 0, 0), (0, 1, 0))
                    .rotate((0, 0, 0), (0, 0, 1), -math.degrees(a0)))
body = body.cut(cq.Workplane("XZ").moveTo(0, 0).circle(d["outlet_d"].value / 2).extrude(-(R + 62))
                .translate((rc_end, 0, zv)).rotate((0, 0, 0), (0, 0, 1), -math.degrees(a_end)))
# diffuser slot: the impeller discharge opens into the volute all round
body = body.cut(cq.Workplane("XY").workplane(offset=zv - 6).circle(R - 22 + 8).circle(R - 22 - w - 2).extrude(12))
# stiffening ribs between the inlet cone and the volute (the S2 diamond members, read here as ribs)
for k in range(int(d["ribs"].value)):
    rib = (cq.Workplane("XZ").polyline([(d["eye_d"].value / 2 + w + 8, 2), (R + 10, zv - 25), (R - 23, zv - 25),
                                        (R - 23, 0.35 * H)]).close().extrude(4)
           .translate((0, 2, 0)).rotate((0, 0, 0), (0, 0, 1), 360 / d["ribs"].value * k + 11))
    body = body.union(rib)
body = body.cut(cq.Workplane("XY").workplane(offset=H - d["flange_t"].value - 1)
                .polarArray(R + 6, 0, 360, int(d["bolts"].value)).circle(5.5).extrude(d["flange_t"].value + 2))

part = Part(
    slug="arianegroup-prometheus-am-turbopump-parts",
    name="Prometheus turbopump: printed pump main casing (IN718, EOS M400, biggest one-run M400 part)",
    catalog_id="arianegroup-prometheus-am-turbopump-parts",
    material="IN718",
    process="LPBF",
    grade="C",
    grade_reason="outline scaled from ESA's photo of the casing on its EOS M400 plate (400 mm, S2), but the image is "
                 "216 px wide and in perspective (+-15-20 %); the volute, bores and ribs are plausible.",
    sources=S,
    dims=d,
    plausible=["the volute: a spiral passage growing from 14 to 38 mm section radius with a tangential discharge, "
               "fed through a 12 mm diffuser slot all round the bore",
               "inlet cone, eye and bore sizes; top flange bolting; eight ribs standing in for the diamond-shaped "
               "members seen in S2 (which may be build supports)"],
    pins_down=["the part is the pump main casing, printed in IN718 in one M400 run, the biggest part made on the M400 "
               "at one time (S2)", f"outside diameter about {Do:.0f} mm and height about {H:.0f} mm (S2, scaled from "
               "the 400 mm plate)"],
    still_guessed=["internal hydraulics (which pump: LOX or methane), wall thickness, interfaces",
                   "the other printed turbopump parts (impellers, turbine disks, housings) are not drawn"],
    min_wall=d["wall"].value,
    min_hole=d["outlet_d"].value,
    section_axis="y",
    view=(1.0, -1.0, 0.6),
    role="Main casing of a pump in Prometheus's single-shaft turbopump (ESA / CNES / ArianeGroup LOX/methane "
         "demonstrator of about 1 MN, 100 bar, S3): it carries the impeller's discharge in a volute to the engine "
         "feed line and holds the bearings and seals of the rotor. ESA reported it as the biggest part built on "
         "an EOS M400 in one run (S2).",
    method="""
1. S2's image shows the casing standing on its build plate; the plate is an EOS M400 plate, 400 mm wide (machine
   spec), about 150 px in the image, so 2.7 mm/px (+-15 %, perspective).
2. Read off: top ring about 110 px across (293 mm) and the casing about 95 px tall (253 mm) above the
   diamond-shaped members (read as build supports).
3. Plausible inside: a volute spiral (12 swept steps) at 0.6 of the height with a tangential discharge, an inlet
   cone with eight ribs, a 24-bolt top flange.
""",
    section_suggestion="a 100 mm-long, 10 mm-tall slice of the volute wall and tongue on the T3 plate",
    print_note="""
At about 0.36 m across the casing is far beyond FT-1 (best whole-part scale about 0.1 on the D40 plate). A 0.1x
model shows the volute and ribs; a full-size 10 mm slice of the volute and tongue on the T3 plate checks thin
overhanging passages.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.08, angtol=0.25)
