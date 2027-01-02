"""Servogear tool for differential pressure on the propulsion system (Wilhelmsen's printed spare; LPBF AlSi alloy, 28 x 50 x 52 mm).
Grade C: the slide states 28 x 50 x 52 mm and shows a CAD render (335 x 424 px image); the turned body, square flange and side stub are scaled from that render. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402,F401
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)", "Wilhelmsen / SINTEF", "2023",
           "https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf",
           "copyrighted, cited only", "slide 8: Servogear tool for differential pressure on the propulsion system, LPBF, AlSi aluminum, 28 x 50 x 52 mm"),
]
d = {
    "H": Dim(50.0, "S1 slide 8 (stated): 28 x 50 x 52 mm; 50 mm taken as the vertical axis (the render's vertical extent is the scale: 522 px between the "
                   "flange-top and foot-bottom axis points on the 2x enlargement = 50 mm x cos(28 deg elevation) x 11.9 px/mm)", "+-3 mm"),
    "L": Dim(52.0, "S1 slide 8 (stated): 52 mm taken along the side stub, from stub end to the far flange side; render check: horizontal span "
                   "595 px / 11.9 px/mm = 50 mm projected", "+-3 mm"),
    "Wf": Dim(28.0, "S1 slide 8 (stated): 28 mm taken as the square flange side; render check: flange diagonal 435 px / 11.9 = 36.6 mm vs 39.6 mm "
                    "predicted for a 28 mm square (8 % low)", "+-3 mm"),
    "body_r": Dim(12.2, "S1 render, scaled: body width 280 px / 11.9 px/mm = 23.5 to 24 mm diameter", "+-1.5 mm"),
    "bore_d": Dim(19.0, "S1 render, scaled: top opening 220 px wide / 11.9 = 18.5 mm", "+-2 mm"),
    "z_cone_top": Dim(20.0, "S1 render, scaled: lower cylinder bottom edge 20 mm above the foot", "+-3 mm"),
    "z_band_top": Dim(30.5, "S1 render, scaled: top of the lower (banded) cylinder", "+-3 mm"),
    "z_pyr": Dim(39.0, "S1 render, scaled: start of the square-to-round faceted transition under the flange", "+-3 mm"),
    "z_flange": Dim(46.0, "S1 render, scaled: flat flange rim from 46 to 50 mm", "+-3 mm"),
    "neck_r": Dim(3.5, "S1 render, scaled: neck 85 px wide / 11.9 = 7 mm diameter", "+-1 mm"),
    "foot_r": Dim(6.2, "S1 render, scaled: foot 145 px wide / 11.9 = 12 mm diameter", "+-1 mm"),
    "stub_d": Dim(16.0, "S1 render, scaled: side stub end cap about 190 px / 11.9 = 16 mm", "+-2 mm"),
    "stub_bore": Dim(10.0, "est.: pressure-line passage in the stub (not visible)", "+-30 %"),
    "stub_z": Dim(41.5, "S1 render, scaled: stub axis just below the flange top (its top flush with the 50 mm envelope)", "+-3 mm"),
}
v = lambda k: float(d[k].value)
H, L, W = v("H"), v("L"), v("Wf")
R = v("body_r")
# turned body (axis Z, foot at z = 0): foot flare, neck, cone, banded cylinder, upper cylinder
prof = [(0, 0), (v("foot_r"), 0), (v("foot_r") * 0.8, 2.5), (v("neck_r"), 7.0), (v("neck_r") + 0.5, 10.0), (R, v("z_cone_top")),
        (R + 0.4, v("z_cone_top")), (R + 0.4, v("z_band_top")), (R, v("z_band_top")), (R, v("z_pyr")), (0, v("z_pyr"))]
s = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
# faceted transition from the round body to the square flange, then the flat rim
tr = (cq.Workplane("XY").workplane(offset=v("z_pyr")).circle(R)
      .workplane(offset=v("z_flange") - v("z_pyr")).rect(W, W).loft(combine=True))
# the loft ends in a sharp-cornered square, but the rim above has 5 mm corner fillets, so trim the loft to the rim's
# rounded outline (its sharp corners stood out under the rim as thin fins)
tr = tr.intersect(cq.Workplane("XY").workplane(offset=v("z_pyr")).rect(W, W).extrude(v("z_flange") - v("z_pyr")).edges("|Z").fillet(5.0))
rim = cq.Workplane("XY").workplane(offset=v("z_flange")).rect(W, W).extrude(H - v("z_flange")).edges("|Z").fillet(5.0)
s = s.union(tr).union(rim)
# side stub along -X
stub_len = L - W / 2
sx = W / 2 - L  # far end of the stub, so the envelope in X is L
stub = cq.Workplane("YZ").workplane(offset=sx).center(0, v("stub_z")).circle(v("stub_d") / 2).extrude(L - W / 2 + 2)
s = s.union(stub)
# bore from the top to the cone, stub passage into the bore
s = s.cut(cq.Workplane("XY").workplane(offset=v("z_cone_top") - 2).circle(v("bore_d") / 2).extrude(H))
# the passage runs 2 mm into the bore: when it stopped at the bore's wall, its end face was tangent to the bore and left
# a non-manifold edge in the STL
s = s.cut(cq.Workplane("YZ").workplane(offset=sx - 1).center(0, v("stub_z")).circle(v("stub_bore") / 2).extrude(L - W / 2 - v("bore_d") / 2 + 3))
SHAPE = s.translate((0, 0, -H / 2))

part = Part(
    slug="wilhelmsen-servogear-differential-pressure-tool", sources=S, dims=d,
    name="Servogear differential-pressure tool for the propulsion system (Wilhelmsen printed spare)",
    catalog_id="wilhelmsen-servogear-differential-pressure-tool",
    material="AlSi10Mg",
    process="LPBF",
    grade="C",
    grade_reason="envelope stated on the slide (S1: 28 x 50 x 52 mm, AlSi, LPBF) and the slide shows a CAD render of this part; the turned body, faceted square flange, banded cylinder, foot and side stub are scaled from the render using the stated 50 mm as the vertical scale (11.9 px/mm at 28 deg elevation) and cross-checked against the 28 mm flange and 52 mm span.",
    plausible=["the axis assignment of 28, 50 and 52 mm (50 vertical, 52 along the stub, 28 the flange side)", "the stub passage and the bore depth (inside is not visible)",
               "AlSi10Mg as the alloy (S1: an AlSi alloy)"],
    pins_down=["28 x 50 x 52 mm, LPBF, AlSi aluminum alloy, tool for differential pressure on a Servogear propulsion system (S1)",
               "outer form from the slide render: round foot, neck, cone, banded cylinder, square flange with faceted transition, side stub (S1)"],
    still_guessed=["the interior (bore depth, passages)", "the small rectangular windows on the cylinder, not modeled"],
    min_wall=3.0, min_hole=6.0,
    section_axis="x", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="A tool used to measure or apply a differential pressure on the controllable-pitch propulsion system (Servogear), printed as an on-demand spare (S1).",
    method="Slide 8 states the size (28 x 50 x 52 mm) and shows a CAD render of the part (335 x 424 px, isometric, about 28 deg elevation). "
           "The stated 50 mm is the vertical scale (about 11.9 px/mm after the elevation correction); the turned body is a revolved profile, the flange a loft "
           "from the round body to a 28 mm square, and the stub a cylinder along -X. The flange diagonal and the horizontal span cross-check the scale (8 % and 4 %).",
    section_suggestion="a full-size 11 mm slice through the ports (28 x 52 mm) fits T3; the whole tool at 0.30x fits D40",
    print_note="The tool is 50 mm tall in the printed orientation, too tall for D40 (15 mm) and T3 (11 mm). Print a full-size 11 mm slice through "
               "the stub on T3 (28 x 52 mm fits), or the whole tool at about 0.53x on D40 lying on its side (0.30x standing up, limited by the 50 mm height against 15 mm).",
    notes="The assignment of 28, 50 and 52 to axes is inferred from the render, which shows a tall turned body with a side stub.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.1)
