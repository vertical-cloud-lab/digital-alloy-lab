"""Anchor handling frame, about 55 t, of the DOF anchor-handling vessel Skandi Vega, whose damaged starboard and port arms
and bearing boss MarineShaft rebuilt by laser cladding and machined back to their original dimensions; the frame was then
assembled, inspected and class-approved by DNV (case note of April 2025). Grade D: the source (S1) states the mass and
the parts that were clad but no size, so a typical portal frame (two arms, a crossbeam and hinge bosses at the feet) is
drawn, with its plate thickness solved so it weighs the stated 55 t. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import DENSITY, Dim, Part, Source, finish, volume_mm3  # noqa: E402

S = [
    Source("S1", "Precision Engineering: MarineShaft's expertise in heavy equipment repairs", "Cyprus Shipping News (MarineShaft's case note)",
           "2025-04-09", "https://cyprusshippingnews.com/2025/04/09/precision-engineering-marineshafts-expertise-in-heavy-equipment-repairs/",
           "copyrighted, cited only",
           "DOF vessel Skandi Vega, 'designed for deep-water anchor handling', docked at a Danish shipyard; 'In-house repair of 55-tonne "
           "heavy Anchor Handling Frame'; delivered to the Hirtshals workshop in three truckloads; laser cladding used 'for the repair and "
           "welding of damages to the STB and PS arms and for the repair of the bearing boss'; machined back to original dimensions; "
           "'the equipment was fully assembled, inspected, and class-approved by DNV'. The same job machined three shark jaw cylinders "
           "(Ø1035 x about 2,580 mm) and six towing pin cylinders (Ø530 x about 2,450 mm) on board (not additive)"),
]
d = {
    "mass": Dim(55000.0, "S1 stated: 55-tonne anchor handling frame", "+-5 %", unit="kg"),
    "W": Dim(9000.0, "est.: distance between the arms' centerlines, for a large anchor handler's stern", "+-30 %"),
    "H": Dim(9000.0, "est.: arm length from the hinge to the crossbeam's top", "+-30 %"),
    "arm_w": Dim(900.0, "est.: box arm, across the hinge axis", "+-30 %"),
    "arm_d": Dim(1000.0, "est.: box arm, along the hinge axis", "+-30 %"),
    "beam_h": Dim(900.0, "est.: box crossbeam height", "+-30 %"),
    "beam_d": Dim(800.0, "est.: box crossbeam depth", "+-30 %"),
    "boss_d": Dim(1000.0, "est.: hinge boss at each arm's foot", "+-30 %"),
    "boss_len": Dim(1200.0, "est.: boss length along the hinge axis", "+-30 %"),
    "bore": Dim(450.0, "est.: hinge pin bore", "+-30 %"),
    "t": Dim(0.0, "S1 mass: plate thickness of the box sections solved so the frame weighs 55 t; it stands for the plating and "
                  "internal stiffeners, which are not drawn", "+-40 %", note="filled in at build time"),
}
v = lambda k: float(d[k].value)
RHO = DENSITY["HSLA steel"] * 1e-6  # kg/mm3
W, H = v("W"), v("H")
TOP = 150.0  # arms stand this far above the crossbeam's top, so their top faces do not meet it flush


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def frame(t):
    aw, ad, bh, bd = v("arm_w"), v("arm_d"), v("beam_h"), v("beam_d")
    shape = None
    for sx in (-1, 1):
        xc = sx * W / 2
        arm = box(xc - aw / 2, xc + aw / 2, -ad / 2, ad / 2, 0.0, H + TOP)
        # hollow above the hinge boss (the foot around the boss is solid)
        arm = arm.cut(box(xc - aw / 2 + t, xc + aw / 2 - t, -ad / 2 + t, ad / 2 - t, v("boss_d") + t, H + TOP - t))
        boss = (cq.Workplane("YZ").workplane(offset=xc - v("boss_len") / 2).center(0, v("boss_d") / 2)
                .circle(v("boss_d") / 2).extrude(v("boss_len")))
        arm = arm.union(boss)
        shape = arm if shape is None else shape.union(arm)
    beam = box(-W / 2, W / 2, -bd / 2, bd / 2, H - bh, H)
    beam = beam.cut(box(-W / 2 + aw / 2 + t, W / 2 - aw / 2 - t, -bd / 2 + t, bd / 2 - t, H - bh + t, H - t))
    shape = shape.union(beam)
    # hinge pin bores through both bosses
    for sx in (-1, 1):
        xc = sx * W / 2
        shape = shape.cut(cq.Workplane("YZ").workplane(offset=xc - v("boss_len") / 2 - 1).center(0, v("boss_d") / 2)
                          .circle(v("bore") / 2).extrude(v("boss_len") + 2))
    return shape


ta, tb = 40.0, 70.0
ma, mb = volume_mm3(frame(ta)) * RHO, volume_mm3(frame(tb)) * RHO
for _ in range(4):
    tn = tb + (v("mass") - mb) * (tb - ta) / (mb - ma)
    ta, ma = tb, mb
    tb, mb = tn, volume_mm3(frame(tn)) * RHO
    if abs(mb - v("mass")) < 20.0:
        break
t = round(tb, 0)
d["t"].value = t
SHAPE = frame(t)

part = Part(
    slug="marineshaft-dnv-skandi-vega-anchor-handling-frame", sources=S, dims=d,
    name="Anchor handling frame (about 55 t) of the anchor-handling vessel Skandi Vega, arms and bearing boss repaired by laser "
         "cladding (DNV, 2025)",
    catalog_id="marineshaft-dnv-skandi-vega-anchor-handling-frame",
    material="HSLA steel",
    process="Laser cladding (DED) of damage on the starboard and port arms and the bearing boss; machined to original dimensions",
    grade="D",
    grade_reason="S1 states the mass and which parts were clad but no size or shape, so a typical portal frame is drawn with its plate "
                 "thickness solved from the stated 55 t (a stated mass and a plausible shape).",
    plausible=["a portal of two 9 m box arms 9 m apart and a box crossbeam (not stated)",
               "a 1,000 mm hinge boss with a 450 mm bore at each arm's foot",
               "one plate thickness for every box wall, solved from the mass, standing for plating and stiffeners",
               "the frame drawn in one piece; it came in three truckloads, so it is built in parts (S1)",
               "steel drawn as HSLA steel (7.85 g/cm3); not stated"],
    pins_down=["a 55-tonne anchor handling frame of DOF's Skandi Vega (S1)",
               "laser cladding of damage to the starboard and port arms and the bearing boss, machined to original dimensions (S1)",
               "assembled, inspected and class-approved by DNV (S1)"],
    still_guessed=["every size and the frame's layout", "the cladding alloy and layers", "where the damage was"],
    min_wall=None, min_hole=450.0,
    section_axis="y", section_at=0.0, view=(0.7, -1.0, 0.6),
    role="Stern frame of an anchor-handling vessel, hinged at its feet, used to lift and guide anchors and their chains over the stern "
         "(S1 names the part; its use is inferred).",
    method="Two hollow box arms rising from hinge bosses, joined at the top by a hollow box crossbeam; every size is an estimate, and "
           "the wall thickness is solved so the frame weighs 55 t (S1). The clad areas on the arms and the boss were machined back to "
           "original dimensions and are not marked.",
    section_suggestion="a full-size 11 mm slab through the bearing boss's clad bore (cladding over the boss steel, about 100 x 49 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of a clad area (up to 110 x 49 x 11 mm) fits T3; the part itself is "
               "a laser-cladding repair.",
    notes="The arms (above their solid feet) and the crossbeam are hollow, so the model has three internal voids. The same visit machined the vessel's shark jaw and "
          "towing pin cylinders on board, which is not additive.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=1.0, angtol=0.4)
