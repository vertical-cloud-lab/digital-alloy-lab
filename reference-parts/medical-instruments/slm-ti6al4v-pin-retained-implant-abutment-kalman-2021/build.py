"""SLM Ti-6Al-4V pin-retained implant abutment (Kalman 2021, J Clin Exp Dent 13(2):e99-e103). Reconstruction for
digital-alloy-lab issue 580. The paper states the comparator's 6 mm x 1.5 mm Straumann regular neck closure cap and
0.60 mm pins; the AM abutment's own dimensions are not stated, so it is drawn on the same envelope: grade D.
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
    Source("S1", "In vitro assessment of a novel additive manufactured titanium implant abutment (J Clin Exp Dent "
           "13(2):e99-e103)", "Kalman L", "2021-02-01", "https://doi.org/10.4317/jced.57389", "CC BY",
           "Methods: the conventional abutment is a 6 mm diameter x 1.5 mm high Straumann regular neck closure cap "
           "with 0.60 mm titanium dentine pins welded on; the AM abutment (dental-grade Ti-6Al-4V, SLM, tapped, "
           "heat treated, bead blasted) carries pins as well; seated at 25 Ncm on a Straumann analog; pin failure "
           "load 364 N (AM) and torque 49.9 Ncm. Fig. 1 photos (not used for scaling here)"),
    Source("S2", "Straumann Bone Level / Standard Plus regular neck implant (public product literature)",
           "Institut Straumann AG", "n.d.", "https://www.straumann.com", "copyrighted, cited only",
           "regular neck platform class: 4.8 mm outer platform; used for the connection stub (est.)"),
]
d = {
    "cap_dia": Dim(6.0, "S1 Methods (stated, comparator): 6 mm closure cap diameter; the AM abutment is assumed "
                        "to share it", "+-0.5 mm"),
    "cap_h": Dim(1.5, "S1 Methods (stated, comparator): 1.5 mm high cap", "+-0.3 mm"),
    "pin_dia": Dim(0.60, "S1 Methods (stated): 0.60 mm titanium pins", "+-0.05 mm"),
    "pin_len": Dim(3.0, "est.: pins stand about 3 mm above the cap to retain a prosthesis", "+-1 mm"),
    "n_pins": Dim(4, "est.: S1 Fig. 1 shows several pins; count not stated", "+-2", unit="-"),
    "pin_circle": Dim(4.2, "est.: pin circle diameter inside the 6 mm cap edge", "+-0.6 mm"),
    "stub_dia": Dim(4.8, "S2 (regular neck platform class, est. for the connection)", "+-0.3 mm"),
    "stub_h": Dim(2.0, "est.: internal-connection stub below the cap", "+-0.5 mm"),
    "screw_hole": Dim(2.0, "est.: screw channel through the abutment (torqued to 25 Ncm onto the analog)",
                      "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
cap = cq.Workplane("XY").circle(v("cap_dia") / 2).extrude(v("cap_h")).faces(">Z").edges().chamfer(0.25)
stub = cq.Workplane("XY").add(cq.Solid.makeCone(v("stub_dia") / 2 * 0.85, v("stub_dia") / 2, v("stub_h") + 0.05,
                                                cq.Vector(0, 0, -v("stub_h")), cq.Vector(0, 0, 1)))
body = cap.union(stub)
n = int(v("n_pins"))
for i in range(n):
    a = 2 * math.pi * i / n + math.pi / 4
    x, y = v("pin_circle") / 2 * math.cos(a), v("pin_circle") / 2 * math.sin(a)
    pin = cq.Workplane("XY").add(cq.Solid.makeCylinder(v("pin_dia") / 2, v("pin_len") + 0.3,
                                                       cq.Vector(x, y, v("cap_h") - 0.3), cq.Vector(0, 0, 1)))
    body = body.union(pin)
body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("screw_hole") / 2, 20, cq.Vector(0, 0, -10),
                                                             cq.Vector(0, 0, 1))))
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="slm-ti6al4v-pin-retained-implant-abutment-kalman-2021",
    name="SLM Ti-6Al-4V pin-retained implant abutment (novel AM abutment, in-vitro test on Straumann analogs)",
    catalog_id="slm-ti6al4v-pin-retained-implant-abutment-kalman-2021", material="Ti-6Al-4V", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the comparator's 6 mm x 1.5 mm cap and the 0.60 mm pin diameter; the AM abutment's own "
                 "size, pin count, pin length, connection and screw channel are not given. Those are estimated, so "
                 "most of the geometry is plausible rather than measured.",
    sources=S, dims=d,
    plausible=["the 4.8 mm connection stub and 2 mm screw channel", "four pins on a 4.2 mm circle, 3 mm tall",
               "cap edge chamfer"],
    pins_down=["6 mm x 1.5 mm cap envelope and 0.60 mm pins (S1, comparator)", "Ti-6Al-4V by SLM, tapped, heat "
               "treated and bead blasted (S1)"],
    still_guessed=["the connection (hex or conical) and the thread", "pin count, length and layout",
                   "whether the AM version's pins are printed solid with the cap"],
    min_wall=v("pin_dia"), min_hole=v("screw_hole"), section_axis="y", view=(1, -1.2, 0.8),
    role="A temporary abutment that screws onto a dental implant and carries titanium pins that retain a provisional "
         "prosthesis. S1 printed it in one piece (pins withstood 364 N, against 62 N for welded pins).",
    method="""
1. S1 gives the comparator's 6 mm x 1.5 mm closure cap and 0.60 mm pins; the AM part is drawn on that envelope.
2. A regular-neck connection stub (4.8 mm, est.), a 2 mm screw channel (est.) and four 3 mm pins (est.) complete it.
""",
    section_suggestion="the whole abutment at full size, about 6 x 6 x 6.5 mm",
    print_note="""
At about 6 x 6 x 6.5 mm the whole abutment prints at full size on FT-1, pins up on the D25 sleeve. The 0.60 mm pins
are near FT-1's wall limit (0.40 mm) and may need a 1.5x scaled copy; the 2 mm channel is fine.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
