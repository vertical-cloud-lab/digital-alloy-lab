"""KIT: SLM Eurofer97 double-walled flow channel insert (FCI) mock-up for a dual-coolant lead-lithium (DCLL) blanket
channel. 110 mm tall; two walls of 0.8 mm with a 0.8 mm gap (2.4 mm in total), later filled with ZrO2 powder for
electrical insulation; built inclined at 45 deg by BKL (S1). The U-shaped flow path follows S1 fig. 2; its widths are
estimated: grade C. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Fabrication of thin-walled fusion blanket components like flow channel inserts by selective laser "
            "manufacturing (EUROfusion preprint WPBB-CPR(18) 20380)", "Karlsruhe Institute of Technology", "2018",
            "https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/WPBBCPR18_20380_submitted-4.pdf",
            "copyrighted, cited only", "Eurofer97 FCI mock-up 110 mm tall, double wall 0.8 mm each with 0.8 mm gap; fig. 2 CAD "
            "cut view (U-shaped flow path), fig. 3 built at 45 deg (BKL); 316L Y-shaped model ~140 mm, 1.5 mm walls, 1 mm gap")]
d = {
    "height": Dim(110.0, "S1: FCI model height 110 mm", "+-0"),
    "wall": Dim(0.8, "S1: 0.8 mm wall thickness each", "+-0"),
    "gap": Dim(0.8, "S1: gap of 0.8 mm", "+-0"),
    "leg_w": Dim(18.0, "est.: width of each leg of the U-shaped flow path (S1 fig. 2)", "+-6"),
    "leg_d": Dim(24.0, "est.: depth of the flow path", "+-8"),
    "leg_sep": Dim(6.8, "est.: spacing between the two legs' flow paths (outer walls 2 mm apart)", "+-3"),
    "turn_h": Dim(16.0, "est.: height of the U-turn at the top", "+-5"),
    "spacer_h": Dim(1.5, "est.: spacers joining the walls at the openings (S1 says spacers, size not given)", "+-1"),
}
H, t, g = d["height"].value, d["wall"].value, d["gap"].value
lw, ld, ls, th = d["leg_w"].value, d["leg_d"].value, d["leg_sep"].value, d["turn_h"].value
T = 2 * t + g  # 2.4 mm total
xs = lw / 2 + ls / 2  # leg centers at +-xs
top_in = H - T  # top of the flow path


def flow(o):
    """Flow path (U) grown by o on every side; legs run out through the bottom."""
    legs = None
    for x in (-xs, xs):
        b = cq.Workplane("XY").box(lw + 2 * o, ld + 2 * o, top_in - 5 + o + 3, centered=(True, True, False)).translate((x, 0, -3))
        legs = b if legs is None else legs.union(b)
    turn = cq.Workplane("XY").box(2 * xs + lw + 2 * o, ld + 2 * o, th + 2 * o, centered=(True, True, False)).translate(
        (0, 0, top_in - th - o))
    return legs.union(turn)


inner = flow(t).cut(flow(0))
outer = flow(T).cut(flow(t + g))
spacers = flow(T).cut(flow(0)).intersect(cq.Workplane("XY").box(200, 200, d["spacer_h"].value, centered=(True, True, False)))
body = inner.union(outer).union(spacers).intersect(cq.Workplane("XY").box(300, 300, H, centered=(True, True, False)))

part = Part(
    slug="kit-slm-dcll-flow-channel-insert",
    name="KIT SLM Eurofer97 double-walled flow channel insert mock-up (DCLL blanket, 110 mm)",
    catalog_id="kit-slm-dcll-flow-channel-insert", material="Eurofer97", process="LPBF", grade="C",
    grade_reason="height, wall and gap thicknesses are stated (S1); the U-shaped flow path is read from the CAD cut view in "
                 "S1 fig. 2 without dimensions, so its widths are estimated.",
    sources=S, dims=d,
    plausible=["leg width, depth and spacing", "the height of the U-turn", "the end spacers as a 1.5 mm ring"],
    pins_down=["Eurofer97 by SLM, 110 mm tall, double wall 0.8 + 0.8 gap + 0.8 mm (S1)",
               "built inclined at 45 deg with supports, by BKL (S1 fig. 3)",
               "gap filled with ZrO2 powder and capped; electrical insulation not yet achieved (S1)"],
    still_guessed=["the exact flow-path shape and size", "the spacer shape"],
    min_wall=t, min_hole=g, section_axis="y", section_at=0.0,
    method="The U-shaped liquid-metal flow path is modeled as two legs and a top turn; the inner wall is that path grown "
           "by 0.8 mm, and the outer wall the band from 1.6 to 2.4 mm, leaving the stated 0.8 mm gap. A thin ring at the "
           "openings stands for the spacers that hold the walls together until the gap is filled.",
    print_note="47 x 29 x 110 mm. The bottom 11 mm of both legs fits FT-1's T3 bed at full size: built spacer-down, "
               "the two 0.8 mm walls rise from the 1.5 mm spacer ring with a 0.8 mm gap between them, the feature S1 says "
               "sits at the limit of SLM, and the gap stays open at the top so the powder can come out. Print it in "
               "316L. A slice from mid-height would fall apart into four loose rings.",
    section_suggestion="the bottom 11 mm of both legs at full size (spacer ring, 0.8 mm double walls, 0.8 mm gap)",
    role="Electrically insulating liner for the lead-lithium channels of a DCLL breeding blanket.",
    view=(1, -1.4, 0.9),
)
finish(part, body, HERE)
