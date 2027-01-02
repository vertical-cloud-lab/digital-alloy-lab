"""BvS10 / Beowulf component made of two different materials, printed by BAE Systems Hagglunds (Microfactory
development). Reconstruction for issue 575 from EDR Magazine's uncaptioned photo beside the BvS10/Beowulf paragraph:
a curved bar with beveled end faces of a second material. No scale object: the size is a guess from the tapped hole.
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
    Source("S1", "BAE Systems Hagglunds Microfactory: a new way to fully support customers on the battlefield",
           "EDR Magazine", "2026-05-04",
           "https://www.edrmagazine.eu/bae-systems-hagglunds-microfactory-a-new-way-to-fully-support-customers-on-the-battlefield",
           "copyrighted, cited only (photos kept out of the repo)",
           "'A smaller component for the BvS10 and the Beowulf was also showcased; its peculiarity was that it was made "
           "of two different materials, which allows to optimise mechanical performances and surface coating'; "
           "uncaptioned photo BSH_AM_06 beside that paragraph (our attribution): a curved bar, machined all over, "
           "with a counterbored stepped hole near one end, a small tapped hole near the other, a shallow relief on "
           "the underside and beveled end faces of a lighter, matte material"),
    Source("S2", "BAE Systems Hagglunds and Saab: Additive Manufacturing, the future of spare parts", "EDR Magazine",
           "2024-11-07",
           "https://www.edrmagazine.eu/bae-systems-hagglunds-and-saab-additive-manufacturing-the-future-of-spare-parts",
           "copyrighted, cited only", "program context only"),
    Source("S3", "3D printing: Sweden wants to produce spare parts close to the front line", "Militaer Aktuell",
           "2026-02-21", "https://militaeraktuell.at/en/3d-printing-sweden-wants-to-produce-spare-parts-close-to-the-front-line/",
           "copyrighted, cited only", "program context: the FMV microfactory (four joined containers, a six-axis metal "
           "printer for objects up to 1 m and 300 kg), an FMV test and trial project handed to the Swedish Armed "
           "Forces in 2026; no photo of this part"),
]
d = {
    "arc_len": Dim(170.0, "est.: S1's photo has no scale object; if the small tapped hole is M8 (about 40 px "
                          "against a part about 870 px long), the bar is about 170 mm long", "+-35 %",
                   note="sets the scale; other lengths are ratios read from S1 photo BSH_AM_06"),
    "radius": Dim(300.0, "S1, the bar's centerline bends through about 30 degrees over its length", "+-40 %"),
    "width": Dim(40.0, "S1, the bar is about 0.24 of its length wide", "+-25 %"),
    "thick": Dim(22.0, "S1, about 0.13 of its length thick", "+-30 %"),
    "bevel": Dim(20.0, "S1, each end is beveled over about 0.12 of the length; the bevel faces are the second material",
                 "+-30 %"),
    "cbore": Dim(20.0, "S1, the counterbore is about half the bar's width", "+-25 %"),
    "hole": Dim(11.0, "S1, the through hole inside the counterbore (stepped), est.", "+-25 %"),
    "tap": Dim(6.8, "S1, a small tapped hole (M8 tap drill, assumed)", "+-2 mm"),
    "relief": Dim(2.5, "S1, a shallow relief along part of the underside", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
R, A, W, T = v("radius"), v("arc_len"), v("width"), v("thick")
ang = A / R  # radians
# plan view in XY: an annular sector of mean radius R, centered on the y axis; z is the thickness
ri, ro = R - W / 2, R + W / 2
a0, a1 = math.pi / 2 - ang / 2, math.pi / 2 + ang / 2
def P(r, a):
    return (r * math.cos(a), r * math.sin(a) - R)
am = math.pi / 2
sector = (cq.Workplane("XY").moveTo(*P(ri, a0)).lineTo(*P(ro, a0)).threePointArc(P(ro, am), P(ro, a1))
          .lineTo(*P(ri, a1)).threePointArc(P(ri, am), P(ri, a0)).close().extrude(T))
# beveled ends: cut a wedge off the top at each end (the bevel face), then add back a layer of the second material
bev = v("bevel")
da = bev / R
body = sector
caps = None
for a_end, sgn in ((a0, 1), (a1, -1)):
    tx, ty = -math.sin(a_end) * sgn, math.cos(a_end) * sgn  # unit tangent pointing from the end into the bar
    cx, cy = R * math.cos(a_end), R * math.sin(a_end) - R  # end point on the centerline
    th = math.degrees(math.atan2(ty, tx))
    # local frame: x' along the tangent (0 at the end face), z up; prisms extruded across the bar's width
    wedge = (cq.Workplane("XZ").polyline([(-2, T + 1), (bev, T + 1), (bev, T), (-2, T * 0.55 - 2 * 0.45 * T / bev)])
             .close().extrude(W, both=True).rotate((0, 0, 0), (0, 0, 1), th).translate((cx, cy, 0)))
    body = body.cut(wedge)
    layer = (cq.Workplane("XZ").polyline([(-2, T * 0.55 - 2 * 0.45 * T / bev), (bev, T), (bev, T - 3.0),
                                         (-2, T * 0.55 - 2 * 0.45 * T / bev - 3.0)])
             .close().extrude(W, both=True).rotate((0, 0, 0), (0, 0, 1), th).translate((cx, cy, 0)))
    layer = layer.intersect(sector)
    caps = layer if caps is None else caps.union(layer)
body = body.cut(caps).union(caps)  # the second-material layers are separate bodies fused to the bar
# holes: a stepped counterbored through hole near one end, a tapped hole near the other
for a_h, kind in ((a0 + 0.28 * ang, "cb"), (a1 - 0.22 * ang, "tap")):
    hx, hy = R * math.cos(a_h), R * math.sin(a_h) - R
    if kind == "cb":
        body = body.cut(cq.Workplane("XY").center(hx, hy).circle(v("hole") / 2).extrude(T + 2).translate((0, 0, -1)))
        body = body.cut(cq.Workplane("XY").workplane(offset=T - 8).center(hx, hy).circle(v("cbore") / 2).extrude(9))
    else:
        body = body.cut(cq.Workplane("XY").workplane(offset=T - 14).center(hx, hy).circle(v("tap") / 2).extrude(15))
# shallow relief on the underside over the middle third. The cutter's ends are straight chords, so it reaches
# 5 mm past both edges: a chord 1 mm out sagged 0.4 mm inside the outer arc and left a sliver lip (fixed 2026-12-18)
rel = (cq.Workplane("XY").moveTo(*P(ri - 5, am - ang / 6)).lineTo(*P(ro + 5, am - ang / 6))
       .lineTo(*P(ro + 5, am + ang / 6)).lineTo(*P(ri - 5, am + ang / 6)).close().extrude(v("relief"))
       .translate((0, 0, -0.01)))
body = body.cut(rel)

part = Part(
    slug="bae-hagglunds-bvs10-beowulf-two-material-waam-part",
    name="BvS10 / Beowulf two-material component, printed by BAE Systems Hagglunds",
    catalog_id="bae-hagglunds-bvs10-beowulf-two-material-waam-part", material="Carbon steel",
    process="Two-material AM (wire arc DED, est.), machined",
    grade="D",
    grade_reason="shape read from EDR Magazine's uncaptioned photo placed beside the BvS10/Beowulf paragraph (S1; "
                 "the attribution is ours); the photo has no scale object, so the size rests on reading the small "
                 "tapped hole as M8 (+-35 %). Both materials are unpublished: a steel bar with layers of a second "
                 "alloy on the beveled ends is assumed, and the mass is computed for steel.",
    sources=S, dims=d,
    plausible=["the curvature radius and the bevel angle", "the second material as a 3 mm layer on the bevels",
               "hole sizes and depths", "the underside relief"],
    pins_down=["a smaller BvS10/Beowulf component made of two different materials (S1)", "in S1's photo: a curved, "
               "machined bar with a counterbored hole, a tapped hole and beveled ends of a different-looking material"],
    still_guessed=["absolute size", "what the part does and where it fits", "both alloys"],
    min_wall=3.0, min_hole=v("tap"), section_axis="x", view=(1.0, -1.2, 1.0),
    role="A component of the BvS10 and Beowulf articulated all-terrain vehicles (function not published), printed "
         "by BAE Systems Hagglunds in two materials so that the bulk and the working surfaces can each have the "
         "properties they need, something the article says conventional methods cannot do (S1). It was shown with "
         "the Microfactory spares at Ornskoldsvik in April 2026.",
    method="""
1. S1's photo beside the BvS10/Beowulf paragraph shows a curved bar about 6-7 times as long as it is wide, machined
   all over, with beveled ends whose faces are a lighter, matte material, a counterbored stepped hole near one end
   and a tapped hole near the other.
2. Reading the tapped hole as M8 gives a length of about 170 mm; width and thickness are ratios from the photo.
3. The second material is drawn as a 3 mm layer on each beveled end face, a separate body fused to the bar.
""",
    section_suggestion="one beveled end with its two-material layer: an 11 mm slice about 45 x 40 mm, on T3",
    print_note="""
At about 170 x 50 x 22 mm the bar fits the T3 plate at about 0.5x lying flat (11 mm build height). A full-size piece
of one beveled end (about 45 x 40 x 11 mm) fits T3; FT-1 prints one alloy, so the two-material layer is shape only.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
