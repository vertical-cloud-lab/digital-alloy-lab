"""Front bumper for a 1953 Willys military Jeep, printed by robotic wire-arc (TIG) DED in ER70S-6 mild steel and
machined, by Oak Ridge National Laboratory for an Army-funded large-scale metal AM program (installed Dec 2016).
Reconstruction for issue 575 from the program's final report (ORNL/TM-2017/5, Figs. 24-27): the finished bumper
lies beside a 48 in ruler, which sets the scale. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "Development and Demonstration of Large-Scale Metal Additive Manufacturing for Military Vehicle "
           "Applications, Final Report (ORNL/TM-2017/5)", "Oak Ridge National Laboratory", "2017",
           "https://info.ornl.gov/sites/publications/Files/Pub72376.pdf",
           "US-government report (DOE laboratory), public release; figures not copied into the repo",
           "Fig. 25: finished bumper beside a 48 in ruler (length, face height, end holes); Figs. 26-27: installed on "
           "the Jeep's frame horns (box section); Fig. 24: a horizontally printed section with two walls"),
    Source("S2", "Edison literature search: ground vehicles and depots (answer and trajectory)", "Edison Scientific",
           "2026-12-17", "../edison/ground-vehicles-depots/answer.md", "search summary of S1",
           "robot, TIG source and wire, 0.045 in ER70S-6, coupon tensile and Charpy data"),
]
# Fig. 25 (1296 x 425 px): the ruler's 1 in and 39 in marks are 975 px apart (25.7 px/in) just in front of the
# bumper's lower front edge, so lengths along the bumper read directly against it (+-3 %).
d = {
    "length": Dim(38.5 * IN, "S1 Fig. 25, the bumper runs from the ruler's 0.5 in to its 39 in mark", "+-3 %"),
    "height": Dim(3.5 * IN, "S1 Fig. 25, front face about 90 px tall at 25.7 px/in", "+-10 %"),
    "depth": Dim(3.75 * IN, "S1 Fig. 26, the end face reads slightly deeper than tall (about 1.07x)", "+-15 %"),
    "wall": Dim(0.30 * IN, "est.: one TIG bead width after machining (S1 Fig. 24 shows single-bead walls); S2 gives "
                           "0.045 in wire", "+-0.1 in"),
    "hole_d": Dim(0.53 * IN, "est.: 1/2 in bolts to the frame horns (holes visible near each end in Fig. 25)", "+-2 mm"),
    "hole_from_end": Dim(6.0 * IN, "S1 Fig. 25, holes about 6 in in from each end (they line up with the frame horns "
                                   "in Fig. 27)", "+-1 in"),
    "rib_w": Dim(0.6 * IN, "S1 Fig. 25, a raised rough strip runs along the back edge of the top face (as-deposited "
                           "wall left proud)", "+-0.3 in"),
    "rib_h": Dim(0.15 * IN, "S1 Fig. 25, the strip stands a few mm proud", "+-0.1 in"),
}
v = lambda k: float(d[k].value)
L, H, Dp, t = v("length"), v("height"), v("depth"), v("wall")
# x along the bumper, y back (+) to front (-), z up
box = cq.Workplane("XY").box(L, Dp, H)
inner = cq.Workplane("XY").box(L + 2, Dp - 2 * t, H - 2 * t)
body = box.cut(inner)
# end caps (the installed bumper's ends read closed in Fig. 26)
for sx in (-1, 1):
    cap = cq.Workplane("XY").box(t, Dp, H).translate((sx * (L / 2 - t / 2), 0, 0))
    body = body.union(cap)
rib = cq.Workplane("XY").box(L - 2 * t, v("rib_w"), v("rib_h")).translate((0, Dp / 2 - v("rib_w") / 2, H / 2 + v("rib_h") / 2))
body = body.union(rib)
for sx in (-1, 1):  # bolt holes through the front and back walls into the frame horns
    x = sx * (L / 2 - v("hole_from_end"))
    body = body.cut(cq.Workplane("XZ").center(x, 0).circle(v("hole_d") / 2).extrude(Dp, both=True))

part = Part(
    slug="ornl-willys-jeep-waam-steel-front-bumper",
    name="1953 Willys military Jeep front bumper, robotic wire-arc (TIG) DED in mild steel, machined (ORNL)",
    catalog_id="ornl-willys-jeep-waam-steel-front-bumper", material="Carbon steel",
    process="Wire-arc DED (robotic TIG, ER70S-6 wire), machined",
    grade="C",
    grade_reason="length and face height read from the report's photo of the finished bumper beside a 48 in ruler "
                 "(S1 Fig. 25, +-3 % and +-10 %); the depth from the side view (Fig. 26, +-15 %); the box section and "
                 "single-bead walls from Figs. 24 and 26. Wall thickness and bolt size are estimates.",
    sources=S, dims=d,
    plausible=["closed end caps", "the wall thickness (one machined bead)", "bolt holes through both walls"],
    pins_down=["a straight rectangular box beam about 38.5 in long and 3.5 in tall, bolted to the frame horns near "
               "each end (S1 Figs. 25-27)", "printed with walls built up bead on bead (Fig. 24) and machined"],
    still_guessed=["the internal section (hollow box assumed from Fig. 24)", "hole size and exact positions"],
    min_wall=t, min_hole=v("hole_d"), section_axis="x", view=(0.9, -1.3, 0.8),
    role="Front bumper of a refurbished 1953 Willys military Jeep, bolted to the frame horns. It was the metal "
         "deliverable of an Army-funded ORNL program on large-scale AM for military vehicles (the same program printed "
         "the Jeep's body and an LVAD cab roof in carbon-fiber ABS): printed by a robotic TIG wire-arc cell, machined "
         "and installed by December 2016 (S1).",
    method="""
1. S1 Fig. 25 shows the finished bumper lying just behind a 48 in Johnson ruler: it spans the ruler's 0.5 to 39 in
   marks (38.5 in) and its front face is about 3.5 in tall.
2. S1 Fig. 26 (side view, installed) shows a rectangular box end slightly deeper than tall (3.75 in, est.); Fig. 24
   shows a horizontally printed section built as two single-bead walls, so the bumper is drawn as a hollow box with
   about 0.3 in walls and closed ends.
3. Two bolt holes near each end (Fig. 25) line up with the frame horns in Fig. 27; 1/2 in bolts are assumed.
4. A rough strip along the back of the top face (left proud after machining) is drawn as a low rib.
""",
    section_suggestion="a 108 mm length of the box section, cut to 11 mm slices, or the box's cross-section ring (95 x 89 mm) on the T3 plate at 0.5x",
    print_note="""
At about 978 x 95 x 93 mm the bumper is far beyond FT-1's beds whole (about 0.11x on the T3 plate). A full-size
cross-section slice (the 95 x 89 mm box ring with 7.6 mm walls) does not fit the T3 plate's 47 mm width either; print
a half ring (about 95 x 45 mm) at full size in 11 mm, or the whole ring at 0.5x. The real part is mild steel by
wire-arc DED; FT-1 would print it in 316L as the nearest steel.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.1, angtol=0.2)
