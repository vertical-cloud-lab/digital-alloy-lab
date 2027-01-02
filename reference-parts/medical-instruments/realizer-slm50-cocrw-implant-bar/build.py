"""SLM CoCrW dental implant bar with two hollow round-tack attachments (Realizer SLM 50), the framework of Edelmann,
Riedel and Hellmann 2020. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other
devices). The paper states no dimension; the plan view is traced from its Fig. 8 deviation map and scaled from an
assumed 5 mm tack flange. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Realization of a Dental Framework by 3D Printing in Material Cobalt-Chromium with Superior Precision and "
           "Fitting Accuracy (Materials 13(23):5390)", "Edelmann A, Riedel L, Hellmann R", "2020-11-27",
           "https://doi.org/10.3390/ma13235390", "CC BY 4.0 (cited only; no figure reproduced)",
           "Fig. 1 (photo) and Fig. 8 (top and side deviation maps): a short arched bar with two raised hollow round-tack "
           "cylinders on flanges and flared end wings; Realizer SLM 50, 55 W, 50 um layers, CoCrW; text: 'thin walled "
           "hollow cylinder attachment', deviations <= 0.25 mm overall and <= 15 um at the implant fixture areas. "
           "No dimension is stated"),
]
d = {
    "flange_od": Dim(5.0, "est.: tack flange diameter, assumed (a 4 mm implant platform plus a rim); sets the scale of the Fig. 8 trace", "+-1.0 mm"),
    "tack_spacing": Dim(23.5, "S1 Fig. 8 top view, scaled from the assumed 5 mm flange (1080 px between the tack centers at 46 px/mm)", "+-4 mm"),
    "wing_end_x": Dim(16.3, "S1 Fig. 8 top view, scaled the same way: bar end 16.3 mm from the midline", "+-3 mm"),
    "wing_end_y": Dim(5.4, "S1 Fig. 8, scaled: ends sit 5.4 mm behind the tack line", "+-1.5 mm"),
    "mid_x": Dim(3.6, "S1 Fig. 8, scaled: the straight central bar segment runs +-3.6 mm", "+-1 mm"),
    "mid_y": Dim(-4.3, "S1 Fig. 8, scaled: central segment 4.3 mm in front of the tack line", "+-1 mm"),
    "bar_w": Dim(2.0, "S1 Fig. 8, scaled: bar thickness in plan", "+-0.5 mm"),
    "bar_h": Dim(5.0, "S1 Fig. 8 side view, scaled: bar height", "+-1.0 mm"),
    "tube_od": Dim(2.6, "S1 Fig. 8, scaled: tack tube outer diameter (about half the flange)", "+-0.5 mm"),
    "tube_bore": Dim(1.6, "est.: round-tack bore; S1 says thin walled, so a 0.5 mm wall", "+-0.3 mm"),
    "tube_top": Dim(8.0, "S1 Fig. 1, scaled: tube top about 3 mm above the bar top", "+-1.5 mm"),
    "flange_t": Dim(0.8, "est.: flange thickness", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
hx = v("tack_spacing") / 2
path = [(-v("wing_end_x"), v("wing_end_y")), (-hx, 0.0), (-v("mid_x"), v("mid_y")), (v("mid_x"), v("mid_y")),
        (hx, 0.0), (v("wing_end_x"), v("wing_end_y"))]
bw, bh = v("bar_w"), v("bar_h")
body = None
for (x0, y0), (x1, y1) in zip(path[:-1], path[1:]):
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    seg = (cq.Workplane("XY").box(L, bw, bh, centered=(False, True, False))
           .rotate((0, 0, 0), (0, 0, 1), ang).translate((x0, y0, 0)))
    body = seg if body is None else body.union(seg)
for (x, y) in path:
    body = body.union(cq.Workplane("XY").center(x, y).circle(bw / 2).extrude(bh))
for sx in (-1, 1):
    x = sx * hx
    body = body.union(cq.Workplane("XY").workplane(offset=bh - v("flange_t")).center(x, 0).circle(v("flange_od") / 2).extrude(v("flange_t")))
    body = body.union(cq.Workplane("XY").center(x, 0).circle(v("tube_od") / 2).extrude(v("tube_top")))
for sx in (-1, 1):
    body = body.cut(cq.Workplane("XY").workplane(offset=1.0).center(sx * hx, 0).circle(v("tube_bore") / 2).extrude(v("tube_top")))

wall = (v("tube_od") - v("tube_bore")) / 2
part = Part(
    slug="realizer-slm50-cocrw-implant-bar",
    name="SLM CoCrW dental implant bar with hollow round-tack attachments (Realizer SLM 50; precision framework study)",
    catalog_id="realizer-slm50-cocrw-implant-bar", material="CoCrW", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states no dimension. The plan outline is traced from Fig. 8 and the height from its side view, but "
                 "the scale rests on an assumed 5 mm tack flange, so every length is an estimate; the bar section, tube "
                 "bore and flange are estimated. The overall layout (arched bar, two hollow tacks on flanges, flared "
                 "end wings) is from the figures. D rather than C because no stated length scales the photos.",
    sources=S, dims=d,
    plausible=["the whole scale, from an assumed 5 mm flange", "2 x 5 mm bar section with square edges; the flared end "
               "wings drawn as plain bar ends", "tube bore 1.6 mm and flange thickness 0.8 mm"],
    pins_down=["layout: a polyline bar with a straight central segment, two upright hollow tacks on flanges, and "
               "flared ends (S1 Figs. 1, 8)", "CoCrW (Co 62.4, Cr 27.5, W 8.1 wt%), Realizer SLM 50 at 55 W, 50 um layers (S1)"],
    still_guessed=["every length", "the tack's inner profile and thread", "build orientation and supports"],
    min_wall=round(wall, 2), min_hole=v("tube_bore"), section_axis="y", section_at=0.0, view=(0.2, -1.2, 1.0),
    role="An implant-supported bar with attachments that carries a removable denture. S1 uses it to show that micro-scale "
         "SLM can make a thin-walled hollow tack and hold the implant seat to within 15 um.",
    method="""
1. S1's Fig. 8 top view gives the bar's plan: two wings flaring up from the tacks, a short straight central segment
   lower down. The outline is traced as a 6-point polyline and scaled with an assumed 5 mm tack flange.
2. The bar is a 2.0 x 5.0 mm wall extruded along that polyline, with rounded joints.
3. Each tack is a 2.6 mm tube rising 8 mm from the plate, with a 5 mm flange 0.8 mm thick at the bar top and a 1.6 mm
   bore from 1 mm above the base.
""",
    section_suggestion="the whole bar at full size (about 35 x 12 x 8 mm), on any FT-1 bed",
    print_note="""
At about 35 x 12 x 8 mm the whole bar fits the D40 plate or the T3 plate at full size. The tack walls are 0.5 mm,
above FT-1's 0.40 mm line but only just, and the 1.6 mm bore is clear of the hole limit. Print upright (tacks up),
as S1's photos suggest. CoCrW is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.01, angtol=0.1)
