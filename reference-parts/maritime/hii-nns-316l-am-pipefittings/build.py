"""316/316L stainless steel AM pipe fitting, the family Newport News Shipbuilding got NAVSEA approval for in 2023,
drawn as the largest concentric reducer in HII's release photo. Grade C: the ends are standard pipe ODs (NPS 4 x 3,
ASME B36.10) matched to the photo's end-diameter ratio, and the length and transition are scaled from it.
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import PIPE_OD  # noqa: E402

S = [
    Source("S1", "HII Receives Additive Manufacturing Approval from Naval Sea Systems Command", "HII", "2023-03-07",
           "https://hii.com/news/hii-receives-additive-manufacturing-approval-from-naval-sea-systems-command",
           "copyrighted, cited only",
           "NAVSEA approval for 316/316L AM pipefittings for carriers, submarines and other platforms; lead photo DCS_23_22_15 "
           "(1000 x 563 px): five printed concentric reducers with an embossed logo, used for the proportions"),
]
# Scale (S1 photo, downscaled to 900 px): the largest reducer (center back) is 250 px across its large end and 192 px
# across its small end (ratio 0.77, matching NPS 4 x 3: 114.3 / 88.9 = 0.78), so 0.457 mm/px; the reducer on the left
# then reads 200 x 160 px = 91 x 73 mm, NPS 3 x 2-1/2, which agrees. +-10 % on scaled lengths.
MMPX = PIPE_OD[4.0] / 250
d = {
    "od_large": Dim(PIPE_OD[4.0], "standard: ASME B36.10 NPS 4 OD; S1 photo large end 250 px", "exact if NPS 4"),
    "od_small": Dim(PIPE_OD[3.0], "standard: ASME B36.10 NPS 3 OD; S1 photo small end 192 px", "exact if NPS 3"),
    "length": Dim(round(370 * MMPX), "S1 photo: 370 px end to end at 0.457 mm/px (longer than an ASME B16.9 NPS 4 x 3 reducer's 102 mm)", "+-10 %"),
    "l_large": Dim(round(60 * MMPX), "S1 photo: straight large-end band about 60 px", "+-6 mm"),
    "l_small": Dim(round(92 * MMPX), "S1 photo: straight small-end band about 92 px", "+-6 mm"),
    "t_large": Dim(6.02, "standard: ASME B36.19 Sch 40S wall for NPS 4 (est. schedule)", "Sch 10S would be 3.05"),
    "t_small": Dim(5.49, "standard: Sch 40S wall for NPS 3 (est. schedule)", "Sch 10S would be 3.05"),
    "bevel": Dim(37.5, "standard: ASME B16.25 butt-weld bevel (est.: the photo's ends look square, so it is not drawn)", "standard value; not drawn", unit="deg"),
}
v = lambda k: float(d[k].value)
L, R1, R2 = v("length"), v("od_large") / 2, v("od_small") / 2
t1, t2 = v("t_large"), v("t_small")
z1, z2 = v("l_large"), L - v("l_small")
# outer and inner profiles in (r, z): straight large end, an S-shaped transition, straight small end
outer = cq.Workplane("XZ").moveTo(R1 - t1, 0).lineTo(R1, 0).lineTo(R1, z1).spline(
    [(R1 - 0.25 * (R1 - R2), z1 + 0.35 * (z2 - z1)), (R2 + 0.2 * (R1 - R2), z1 + 0.75 * (z2 - z1)), (R2, z2)],
    tangents=[(0, 1), (0, 1)], includeCurrent=True).lineTo(R2, L).lineTo(R2 - t2, L).lineTo(R2 - t2, z2).spline(
    [(R2 - t2 + 0.2 * (R1 - R2), z1 + 0.75 * (z2 - z1)), (R1 - t1 - 0.25 * (R1 - R2), z1 + 0.35 * (z2 - z1)), (R1 - t1, z1)],
    tangents=[(0, -1), (0, -1)], includeCurrent=True).close()
SHAPE = cq.Workplane("XY").add(outer.revolve(360, (0, 0, 0), (0, 1, 0)).val())

part = Part(
    slug="hii-nns-316l-am-pipefittings", sources=S, dims=d,
    name="316L AM pipe fitting (concentric reducer, NPS 4 x 3), Newport News Shipbuilding's NAVSEA-approved family",
    catalog_id="hii-nns-316l-am-pipefittings",
    material="316L",
    process="Metal AM, likely LPBF (process not stated), NAVSEA-approved",
    grade="C",
    grade_reason="the end sizes are standard pipe ODs matched to the photo's ratio (S1); the length and transition are "
                 "scaled from the photo; walls follow Sch 40S.",
    plausible=["Sch 40S walls (schedule not stated)", "square ends (a weld bevel would be machined)",
               "the embossed logo on the cone is not drawn"],
    pins_down=["NAVSEA approval for 316/316L AM pipefittings, 2023 (S1)",
               "the fittings shown are concentric reducers, longer than ASME B16.9 reducers, with an S-shaped cone (S1 photo)"],
    still_guessed=["which sizes are approved and used; ships and systems are not named", "wall schedule"],
    min_wall=5.49, min_hole=77.9,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="Butt-weld pipe fitting for shipboard 316L piping on carriers, submarines and other NAVSEA ships; a part-family "
         "approval rather than one installed part (S1).",
    method="HII's lead photo (S1) shows five printed concentric reducers. The largest is 250 px across its large end and "
           "192 px across its small end; the ratio (0.77) matches NPS 4 x 3 (0.78), so the ends are drawn at the standard "
           "pipe ODs and the photo reads 0.457 mm/px. Its length (370 px, 169 mm), the straight end bands (60 and 92 px) "
           "and the S-shaped transition are scaled from it; the reducer on the left then reads NPS 3 x 2-1/2, which agrees. "
           "Walls are Sch 40S.",
    section_suggestion="an 11 mm slab through the axis, trimmed to 108 x 47 mm across the cone, fits T3 at full size; the smaller reducers in the family (NPS 1 and below) fit D40 laid on their side only if under 15 mm",
    print_note="114 x 114 x 169 mm: too big for FT-1. The whole reducer fits at about 0.09x on D40; better tests are a full-size "
               "slab through the cone wall (5.5-6 mm, 316L) or one of the family's small reducers at full size.",
    notes="NNS's first metal AM part (a piping assembly for USS Harry S. Truman, 2019) is a steam-plant part and is screened "
          "out of this catalog; this fitting family is not tied to any plant in S1.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
