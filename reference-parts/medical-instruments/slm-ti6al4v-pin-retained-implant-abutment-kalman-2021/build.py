"""SLM Ti-6Al-4V pin-retained implant abutment (Kalman 2021, J Clin Exp Dent 13(2):e99-e103). Reconstruction for
digital-alloy-lab issue 580. The paper states that the abutment has three pin projections, gives the welded comparator's
6 mm x 1.5 mm Straumann regular neck closure cap and 0.60 mm pins, and shows the printed abutment in Fig. 1B (a flared
top with three thick pins on a threaded stem) and as a funnel in the Fig. 2 test diagrams. The printed part's own sizes
are not stated: they are read from Fig. 1B taking its top as the comparator's 6 mm, so the model stays grade D.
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
           "with 0.60 mm titanium dentine pins welded on; the novel abutment has three pin projections that retain the "
           "temporary crown; the AM abutment is dental-grade Ti-6Al-4V by SLM, thread-tapped, heat treated and bead "
           "blasted; the torque wrench sits in a receptacle on the abutment. Results: AM pins failed at 364 N on average "
           "(welded pins 62.5 N); torque 49.9 Ncm. Fig. 1B photo of the printed abutment; Fig. 2 test diagrams (read "
           "2026-12-18 from PMC's open-access copy)"),
    Source("S2", "Straumann Bone Level / Standard Plus regular neck implant (public product literature)",
           "Institut Straumann AG", "n.d.", "https://www.straumann.com", "copyrighted, cited only",
           "regular neck platform class; used for the size of the threaded stem (est.)"),
]
d = {
    "n_pins": Dim(3, "S1 Methods (stated): three pin projections retain the temporary crown", "exact", unit="-"),
    "top_dia": Dim(6.0, "S1 Methods (stated for the welded comparator's closure cap); taken as the printed abutment's top "
                        "and used as the scale for Fig. 1B", "+-0.5 mm"),
    "funnel_h": Dim(2.0, "est. from S1 Fig. 1B (scaled against the 6 mm top) and the funnel of Fig. 2; the comparator's "
                         "cap is 1.5 mm high", "+-0.5 mm"),
    "funnel_bottom": Dim(3.0, "est. from S1 Fig. 1B: the flare narrows to about half the top", "+-0.5 mm"),
    "pin_dia": Dim(1.0, "est. from S1 Fig. 1B (about 45 px against a 262 px top); the welded comparator's pins are "
                        "0.60 mm (stated)", "+-0.3 mm"),
    "pin_len": Dim(5.5, "est. from S1 Fig. 1B: the side pins stand about 5.5-6 mm above the rim", "+-1 mm"),
    "pin_circle": Dim(4.8, "est. from S1 Fig. 1B: pins at the rim, 120 deg apart", "+-0.6 mm"),
    "stem_dia": Dim(2.0, "est.: the printed and tapped thread that screws into the implant (S1 Fig. 1B shows a thread "
                         "about a third of the top's width; M2-class, S2)", "+-0.3 mm"),
    "stem_len": Dim(4.5, "est. from S1 Fig. 1B", "+-1 mm"),
    "socket": Dim(1.25, "est.: hex receptacle for the torque wrench (S1 mentions the receptacle; its form is not given)",
                  "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
rt, rb, hf = v("top_dia") / 2, v("funnel_bottom") / 2, v("funnel_h")
funnel = cq.Workplane("XY").add(cq.Solid.makeCone(rb, rt, hf, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))
top = cq.Workplane("XY").circle(rt).extrude(0.4).translate((0, 0, hf)).faces(">Z").edges().fillet(0.15)
stem = cq.Workplane("XY").circle(v("stem_dia") / 2).extrude(v("stem_len") + 0.1).translate((0, 0, -v("stem_len")))
stem = stem.faces("<Z").chamfer(0.2)
body = funnel.union(top).union(stem)
zt = hf + 0.4
for i in range(int(v("n_pins"))):
    a = math.radians(90 + 120 * i)
    x, y = v("pin_circle") / 2 * math.cos(a), v("pin_circle") / 2 * math.sin(a)
    pin = (cq.Workplane("XY").circle(v("pin_dia") / 2).extrude(v("pin_len") + 0.1).translate((x, y, zt - 0.1))
           .faces(">Z").edges().fillet(v("pin_dia") / 2 - 0.05))
    body = body.union(pin)
body = body.cut(cq.Workplane("XY").polygon(6, v("socket") / math.cos(math.pi / 6)).extrude(1.5).translate((0, 0, zt - 1.5)))
assert body.val().isValid()
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="slm-ti6al4v-pin-retained-implant-abutment-kalman-2021",
    name="SLM Ti-6Al-4V pin-retained implant abutment (novel AM abutment, in-vitro test on Straumann analogs)",
    catalog_id="slm-ti6al4v-pin-retained-implant-abutment-kalman-2021", material="Ti-6Al-4V", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the three pins, the welded comparator's 6 mm x 1.5 mm cap and 0.60 mm pins, and shows the "
                 "printed abutment in one photo (Fig. 1B) and a diagram. The printed part's own sizes are not stated; "
                 "they are read from the photo taking its top as the comparator's 6 mm, which is an assumption, so the "
                 "pin, flare and stem sizes stay estimates.",
    sources=S, dims=d,
    plausible=["the 6 mm top (the comparator's size)", "the funnel height and the 2 mm stem",
               "1.0 mm pins 5.5 mm tall at the rim", "the hex receptacle"],
    pins_down=["three pins (S1)", "Ti-6Al-4V by SLM, then thread tapping, heat treatment and bead blasting (S1)",
               "the layout: a flared top on a threaded stem, pins standing at the rim (S1 Fig. 1B, Fig. 2)"],
    still_guessed=["all sizes of the printed part", "the thread and the receptacle form"],
    min_wall=v("pin_dia"), min_hole=v("socket"), section_axis="y", view=(1, -1.2, 0.8),
    role="A temporary abutment that screws into a dental implant and carries three titanium pins that retain a "
         "provisional crown. S1 printed it in one piece: its pins held 364 N against 62 N for pins laser-welded to a "
         "closure cap, and it cost about a seventeenth as much to make.",
    method="""
1. S1 states three pins and gives the welded comparator's 6 mm x 1.5 mm closure cap and 0.60 mm pins.
2. S1 Fig. 1B (the printed abutment) scaled with its top taken as 6 mm gives pins about 1.0 mm thick and 5.5-6 mm
   tall at the rim, a flare narrowing to about 3 mm, and a threaded stem about 2 mm across (est.); Fig. 2 draws the
   body as a funnel.
3. The stem's thread is not modeled; a 1.25 mm hex stands in for the wrench receptacle (est.).
""",
    section_suggestion="the whole abutment at full size, about 6 x 6 x 12.5 mm, pins up",
    print_note="""
At about 6 x 6 x 12.5 mm the whole abutment prints at full size on FT-1, pins up on the D25 sleeve (12.5 mm of its
15 mm height). The 1.0 mm pins are above FT-1's wall limit; the 2 mm stem would be printed oversize and thread-cut, as
S1 did.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
