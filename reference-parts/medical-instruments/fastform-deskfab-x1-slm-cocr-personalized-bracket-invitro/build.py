"""Personalized upper second-premolar bracket printed by SLM in CoCr on a FastForm DeskFab X1 (Nguyen et al. 2026,
Sci Rep): the in-vitro study of slot fidelity and friction that printed 36 of them from one design and compared
them with 36 cast brackets. Reconstruction for digital-alloy-lab issue 580 (medical instruments).
The slot (0.48 mm high, 0.66 mm deep, 2.00 mm long), the machine, the laser settings, the build orientation and the
supports are stated; the pad and body around the slot are a typical premolar bracket, estimated, so grade D.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Slot fidelity and ligation-dependent tribology in personalized brackets made by casting versus "
           "selective laser melting: an in vitro study (Sci Rep 16:4780)",
           "Nguyen VA, Tran MN, Pham NTM, Ha TBN, Hoang V, Vuong TQT", "2026",
           "https://doi.org/10.1038/s41598-025-34810-w", "CC BY 4.0 (text read through PMC12873377; no figure "
           "reproduced)",
           "Methods: a second-premolar personalized bracket designed from a premolar crown in the Autolign library; "
           "nominal slot height 480 um (0.0189 in), depth 660 um (0.0260 in), mesiodistal slot length 2.00 mm; 72 "
           "brackets from one design. SLM: cobalt-chromium powder on a DeskFab X1 (FastForm 3D Technology), single "
           "300 W CW fiber laser, 60 um spot, 950 mm/s, 50 um hatch, 50 um layers; built at 90 degrees with the "
           "lateral surface down and 0.4 mm support struts on it; stress-relief heat treatment; supports removed "
           "and the lateral surface deburred; 72 h rotary tumbling. Results: SLM slot height 421.47 +- 32.03 um "
           "against 480 um nominal (cast 480.88 +- 73.90 um); slot-wall angle error larger on the supported side"),
]
d = {
    "slot_h": Dim(0.48, "S1 Methods (stated): nominal slot height 480 um (0.0189 in)", "exact (design); as printed "
                        "0.421 +- 0.032 mm (S1 Results)"),
    "slot_d": Dim(0.66, "S1 Methods (stated): nominal slot depth 660 um (0.0260 in)", "exact (design)"),
    "slot_l": Dim(2.00, "S1 Methods (stated): mesiodistal slot length 2.00 mm; the body is drawn as wide as the slot",
                  "exact (design)"),
    "pad_w": Dim(3.2, "est.: pad width mesiodistally, a usual premolar bracket base (S1 gives none)", "+-0.5 mm"),
    "pad_h": Dim(3.8, "est.: pad height occlusogingivally", "+-0.5 mm"),
    "pad_t": Dim(0.4, "est.: pad thickness of a personalized printed base", "+-0.15 mm"),
    "pad_r": Dim(9.0, "est.: radius of the premolar's buccal convexity the pad follows (mesiodistal)", "+-3 mm"),
    "stem_h": Dim(2.0, "est.: stem height (occlusogingival) between pad and tie wings", "+-0.4 mm"),
    "wing_h": Dim(3.0, "est.: tie-wing span occlusogingivally", "+-0.4 mm"),
    "stem_y": Dim(0.7, "est.: stem projection from the pad before the tie wings start", "+-0.3 mm"),
    "body_y": Dim(1.9, "est.: bracket body projection from the pad's outer face to the labial face (in-out)",
                  "+-0.4 mm"),
}
v = lambda k: float(d[k].value)

# local frame: x mesiodistal, y out of the tooth (buccal), z occlusogingival; the pad's outer face is near y = 0
R, pt = v("pad_r"), v("pad_t")
pad = (cq.Workplane("XY").circle(R + pt).circle(R).extrude(v("pad_h")).translate((0, -R, -v("pad_h") / 2))
       .intersect(cq.Workplane("XY").box(v("pad_w"), 4.0, v("pad_h"))))  # keep the arc near y = 0
y0 = pt - 0.08  # body starts just inside the pad's outer face
sh, wh, sy, by = v("stem_h"), v("wing_h"), v("stem_y"), v("body_y")
prof = [(y0, -sh / 2), (y0 + sy, -sh / 2), (y0 + sy, -wh / 2), (y0 + by, -wh / 2), (y0 + by, wh / 2),
        (y0 + sy, wh / 2), (y0 + sy, sh / 2), (y0, sh / 2)]
body = cq.Workplane("YZ").polyline(prof).close().extrude(v("slot_l") / 2, both=True)
# rounded tie-wing tips (0.25 mm) on the edges along x
body = body.edges("|X").fillet(0.15)
slot = cq.Workplane("XY").box(v("slot_l") + 1.0, v("slot_d") + 0.5, v("slot_h")).translate(
    (0, y0 + by - v("slot_d") + (v("slot_d") + 0.5) / 2, 0))
bracket = pad.union(body).cut(slot)
sols = bracket.solids().vals()
assert len(sols) == 1, len(sols)
shape = cq.Workplane("XY").add(sols[0])

part = Part(
    slug="fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro",
    name="Personalized second-premolar bracket printed by SLM in CoCr (FastForm DeskFab X1; in-vitro slot study)",
    catalog_id="fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro", material="CoCr",
    process="SLM (LPBF)", grade="D",
    grade_reason="The slot, the part that matters, is stated in S1's Methods (0.48 mm high, 0.66 mm deep, 2.00 mm "
                 "long), as are the machine, the laser settings, the build orientation and the supports. The bracket "
                 "around it came from a software library and is not dimensioned or shown to scale, so the pad and "
                 "body are a typical premolar bracket: D for the part, with a B-quality slot.",
    sources=S, dims=d,
    plausible=["the pad (3.2 x 3.8 x 0.4 mm, curved to a 9 mm radius)", "the body: a 2.0 mm stem and tie wings "
               "3.0 mm across, 1.9 mm from the pad to the labial face", "the slot running the body's full width"],
    pins_down=["the slot: 0.48 x 0.66 mm, 2.00 mm long (S1), printed 0.421 +- 0.032 mm high (S1 Results)",
               "the build: DeskFab X1, 300 W, 60 um spot, 950 mm/s, 50 um layers, at 90 degrees with the lateral "
               "surface down on 0.4 mm struts (S1)"],
    still_guessed=["the Autolign library bracket's outline, base and wing shape", "the premolar's buccal contour"],
    min_wall=pt, min_hole=v("slot_h"), section_axis="x", section_at=0.0, view=(1.0, 0.9, 0.6),
    role="A labial orthodontic bracket bonded to an upper second premolar: the archwire sits in its slot and the "
         "slot's height and wall parallelism set how much torque the wire can express. S1 printed 36 from one "
         "personalized design to test whether laser melting can hold a 0.48 mm slot as well as casting.",
    method="""
1. S1 states the slot: 0.48 mm high, 0.66 mm deep and 2.00 mm long (mesiodistal), from one library design.
2. The pad is a 0.4 mm shell 3.2 x 3.8 mm, curved to a 9 mm radius as on a premolar's buccal face (estimated).
3. The body is a stem 2.0 mm tall opening into tie wings 3.0 mm across, 1.9 mm from the pad to the labial face and as
   wide as the slot is long (2.0 mm); the slot is cut 0.66 mm deep from the labial face, centered.
""",
    section_suggestion="the whole bracket (about 3 x 2.5 x 4 mm) at full size",
    print_note="""
The bracket is about 3.2 x 2.4 x 3.8 mm and fits any FT-1 bed many times over: a plate of brackets is a direct
repeat of S1's test. The 0.48 mm slot is under FT-1's 0.80 mm "hard to clear" line for channels, which is exactly what
S1 measured (its SLM slots came out 0.42 mm high, 12 % undersize, with worse wall angles on the supported side), so
printing it at 90 degrees with the lateral surface down, as S1 did, and measuring the slot is a sharp FT-1 test.
CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.005, angtol=0.1)
