"""Spring base for diesel engines (Kawasaki Heavy Industries, Wilhelmsen printed spare; LPBF Ti-6Al-4V, 65 x 35 mm). Grade C: S1 states 65 x 35 mm, Ti64, LPBF, and slide 8 shows the part as a flanged bushing with a slotted tube (the bushing and tube are drawn separately, then as one piece); proportions are scaled from that render and the stated size. Issue 574.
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
           "copyrighted, cited only", "slide 8: spring base for diesel engines, Kawasaki, LPBF, Ti64, 65 x 35 mm"),
]
d = {
    "L": Dim(65.0, "S1 slide 8 (stated): 65 x 35 mm; 65 mm taken as the axial length of the one-piece print (the render's long axis)", "+-5 mm"),
    "D": Dim(35.0, "S1 slide 8 (stated): 35 mm taken as the flange diameter. Render check (173 x 139 px yellow image, one-piece print): flange ellipse 143 x 77 px "
                   "(view angle 58 deg off the axis), axis projected 177 px /sin 58 = 208 px, so flange/length = 0.69 vs 0.54 stated (the stated size is used, "
                   "the render proportions are about 25 % off)", "+-20 %"),
    "flange_t": Dim(8.0, "S1 render, scaled along the axis from the stated 65 mm: flange about 0.12 of the axial length", "+-3 mm"),
    "boss_l": Dim(20.0, "S1 render, scaled from the stated 65 mm: rear boss about 0.31 of the axial length", "+-4 mm"),
    "boss_d": Dim(24.0, "S1 render, scaled from the stated 35 mm flange: boss diameter about 0.68 of the flange", "+-4 mm"),
    "tube_od": Dim(17.0, "S1 render, scaled from the stated 35 mm flange: slotted tube about 0.48 of the flange", "+-3 mm"),
    "bore": Dim(13.0, "S1 render (blue bushing, 325 px view): bore about 0.37 of the flange", "+-3 mm"),
    "slot_w": Dim(2.0, "est. from the purple tube image: narrow axial slots between three tongues", "+-1 mm"),
    "slot_l": Dim(26.0, "S1 render, scaled: slots run about 0.4 of the axial length from the tube tips", "+-5 mm"),
    "n_slots": Dim(3, "S1 render: three tongues (purple tube image shows two slits and a wide tongue; yellow shows three tongues)", "+-1", unit="slots"),
}
v = lambda k: float(d[k].value)
L, D, ft, bl = v("L"), v("D"), v("flange_t"), v("boss_l")
# axis Z; rear boss end at z = 0, flange, then the slotted tube ending at z = L
boss = cq.Workplane("XY").circle(v("boss_d") / 2).extrude(bl + 1).faces("<Z").edges().chamfer(1.5)
flange = cq.Workplane("XY").workplane(offset=bl).circle(D / 2).extrude(ft).edges().fillet(1.5)
tube = cq.Workplane("XY").workplane(offset=bl).circle(v("tube_od") / 2).extrude(L - bl)
tube = tube.faces(">Z").edges().chamfer(1.0)
s = boss.union(flange).union(tube)
s = s.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(L + 2))
import math
for i in range(int(v("n_slots"))):
    a = 360.0 / v("n_slots") * i + 90
    slot = (cq.Workplane("XY").workplane(offset=L - v("slot_l")).center(v("tube_od") / 2, 0).rect(v("tube_od"), v("slot_w")).extrude(v("slot_l") + 1)
            .rotate((0, 0, 0), (0, 0, 1), a))
    s = s.cut(slot)
SHAPE = s.translate((0, 0, -L / 2))

part = Part(
    slug="wilhelmsen-kawasaki-diesel-engine-spring-base", sources=S, dims=d,
    name="Spring base for Kawasaki diesel engines (Wilhelmsen printed spare, Ti-6Al-4V)",
    catalog_id="wilhelmsen-kawasaki-diesel-engine-spring-base",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="C",
    grade_reason="size stated on the slide (S1: 65 x 35 mm, Ti64, LPBF); the form (flanged bushing with a slotted tube, one piece) and the proportions of boss, flange, tube, bore and slots are scaled from the slide's own render using the stated 65 mm axial length and 35 mm flange diameter; the render's proportions disagree with the stated ratio by about 25 %, so the stated sizes win.",
    plausible=["65 mm as the axial length and 35 mm as the flange diameter", "three slots; the inner bore and wall thickness (inside is not visible)"],
    pins_down=["65 x 35 mm, LPBF, Ti64, spring base for Kawasaki diesel engines (S1)"],
    still_guessed=["slot count and widths", "bore and wall", "tongue tip hooks (the render shows a chamfered tip, simplified)"],
    min_wall=2.0, min_hole=10.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Spring base (flanged bushing with a slotted tube) for a Kawasaki diesel engine, printed as one piece in titanium as a spare; the slide shows the tube and bushing separately and joined (S1).",
    method="Slide 8 states 65 x 35 mm and shows the part in three small renders (about 170 x 140 px): a slotted tube, a flanged bushing, and the combined one-piece print. Scaled from the stated 65 mm (axial) and 35 mm (flange): axis Z, boss, flange, slotted tube with three slots, through bore.",
    section_suggestion="the whole part at 0.43x fits D40 lying down; a full-size 11 mm slice through the flange (35 mm wide) fits T3",
    print_note="At full size 35 mm wide and 65 mm long, it fits neither D40 (39.8 x 15) nor T3's 11 mm height. Print at 0.43x on D40 (15 x 28 mm, lying down), or an 11 mm slice through the flange at full size on T3.",
    notes="65 mm is read as the axial length and 35 mm as the flange diameter (the earlier D-grade guess had them as diameter and height).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.1)
