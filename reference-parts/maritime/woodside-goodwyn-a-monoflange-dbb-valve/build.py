"""Woodside Goodwyn A monoflange double block and bleed valve body, redesigned for metal AM in stainless steel.
Grade D: no dimension or usable photo is published; a typical monoflange of its class is drawn (ASME B16.5 Class 1500
NPS 1/2 flange, two block valves and a bleed on a compact body, 1/2 in NPT instrument outlet). Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Woodside activates 3D printed valve on offshore Goodwyn A platform", "Offshore magazine", "2022-03-03",
           "https://offshore-mag.com/business-briefs/equipment-engineering/article/14234928/woodside-activates-3d-printed-valve-on-offshore-goodwyn-a-platform",
           "copyrighted, cited only", "stainless steel monoflange body; DBB valve to isolate instruments; critical pressure-containing service (its photo is a stock image)"),
    Source("S2", "Woodside installs its first 3D-printed part on a gas platform", "Process Online", "2022-04-11",
           "https://www.processonline.com.au/content/instrumentation/news/woodside-installs-its-first-3d-printed-part-on-a-gas-platform-978702837",
           "copyrighted, cited only", "photo credited Woodside: the installed assembly with a pressure gauge on top, held by a gloved hand (no measurable scale); three years of testing"),
    Source("S3", "First Metal 3D Printed Product, Up and Running", "Woodside Energy", "2022-03-11",
           "https://www.woodside.com/media-centre/news-stories/story/first-metal-3d-printed-product-up-and-running",
           "copyrighted, cited only", "redesign increases flow-through, avoids restrictive internal connections, reduces mass and size"),
]
d = {
    "fl_od": Dim(120.7, "standard: ASME B16.5 Class 1500 NPS 1/2 (est. that the monoflange is 1/2 in Class 1500)", "size and class est."),
    "fl_t": Dim(22.4, "standard: ASME B16.5 Class 1500 NPS 1/2", "with the class"),
    "fl_bc": Dim(82.6, "standard: ASME B16.5 Class 1500 NPS 1/2", "with the class"),
    "fl_n": Dim(4, "standard: ASME B16.5 Class 1500 NPS 1/2", "with the class", unit="bolts"),
    "fl_hole": Dim(22.4, "standard: ASME B16.5 Class 1500 NPS 1/2 (3/4 in bolts)", "with the class"),
    "rf_d": Dim(34.9, "standard: ASME B16.5 raised face for NPS 1/2", "with the class"),
    "body_w": Dim(50.0, "est.: compact monoflange body width, clear of the bolt holes (S3: redesign reduced mass and size)", "+-15 mm"),
    "body_d": Dim(44.0, "est.", "+-12 mm"),
    "body_len": Dim(78.0, "est.: room for two block valves and a bleed along the axis", "+-20 mm"),
    "boss_d": Dim(28.0, "est.: needle-valve bonnet boss of an instrument valve", "+-5 mm"),
    "boss_len": Dim(16.0, "est.", "+-6 mm"),
    "bonnet_bore": Dim(18.0, "est.: bonnet thread about M20 / 1/2 in", "+-3 mm"),
    "bore": Dim(10.0, "est.: through-bore (S3 says the redesign increased flow-through)", "+-3 mm"),
    "seat_d": Dim(5.0, "est.: needle-valve orifice", "+-1.5 mm"),
    "outlet_bore": Dim(18.6, "standard: tap drill of a 1/2 in NPT female instrument connection (est. that the outlet is 1/2 in NPT)", "+-1 mm"),
}
v = lambda k: float(d[k].value)
T, W, Dp, L = v("fl_t"), v("body_w"), v("body_d"), v("body_len")
fl = cq.Workplane("XY").circle(v("fl_od") / 2).extrude(T)
fl = fl.union(cq.Workplane("XY").circle(v("rf_d") / 2).extrude(-1.6))
fl = fl.cut(cq.Workplane("XY").workplane(offset=-5).polarArray(v("fl_bc") / 2, 45, 360, int(v("fl_n")))
            .circle(v("fl_hole") / 2).extrude(T + 10))
body = cq.Workplane("XY").workplane(offset=T - 1).rect(W, Dp).extrude(L + 1).edges("|Z").chamfer(10.0)
s = fl.union(body)
# valve bosses: block 1 (+x), bleed (+y), block 2 (-x), along the axis
z1, zb, z2 = T + 0.30 * L, T + 0.55 * L, T + 0.80 * L
bosses = [("+x", z1), ("+y", zb), ("-x", z2)]
for side, z in bosses:
    if side in ("+x", "-x"):
        sg = 1 if side == "+x" else -1
        wp = cq.Workplane("YZ").workplane(offset=sg * (W / 2 - 2)).center(0, z)
        s = s.union(wp.circle(v("boss_d") / 2).extrude(sg * (v("boss_len") + 2)))
        s = s.cut(cq.Workplane("YZ").workplane(offset=sg * (W / 2 + v("boss_len") + 1)).center(0, z)
                  .circle(v("bonnet_bore") / 2).extrude(-sg * 20.0))
        s = s.cut(cq.Workplane("YZ").workplane(offset=0).center(0, z).circle(v("seat_d") / 2).extrude(sg * (W / 2 + v("boss_len") - 18)))
    else:
        wp = cq.Workplane("XZ").workplane(offset=-(Dp / 2 - 2)).center(0, z)
        s = s.union(wp.circle(v("boss_d") / 2).extrude(-(v("boss_len") + 2)))
        s = s.cut(cq.Workplane("XZ").workplane(offset=-(Dp / 2 + v("boss_len") + 1)).center(0, z)
                  .circle(v("bonnet_bore") / 2).extrude(20.0))
        s = s.cut(cq.Workplane("XZ").center(0, z).circle(v("seat_d") / 2).extrude(-(Dp / 2 + v("boss_len") - 18)))
# through bore from the flange face to the instrument outlet (the real passage is interrupted by the seats)
s = s.cut(cq.Workplane("XY").workplane(offset=-3).circle(v("bore") / 2).extrude(T + L + 4))
s = s.cut(cq.Workplane("XY").workplane(offset=T + L + 1).circle(v("outlet_bore") / 2).extrude(-20.0))
SHAPE = s

part = Part(
    slug="woodside-goodwyn-a-monoflange-dbb-valve", sources=S, dims=d,
    name="Woodside Goodwyn A monoflange double block and bleed valve body (stainless steel, redesigned for metal AM)",
    catalog_id="woodside-goodwyn-a-monoflange-dbb-valve",
    material="316L",
    process="metal AM (process not stated; LPBF likely), machined sealing faces and threads",
    grade="D",
    grade_reason="no dimension and no usable photo of the body are published (S1-S3); a typical monoflange of its class "
                 "is drawn, with the flange from ASME B16.5 for an assumed NPS 1/2 Class 1500.",
    plausible=["NPS 1/2 Class 1500 raised-face flange (size and class assumed)",
               "two block valves on opposite sides and a bleed between them, 1/2 in NPT instrument outlet",
               "rectangular body with chamfered corners; straight through-bore"],
    pins_down=["stainless steel monoflange DBB body for isolating instruments, in critical service on Goodwyn A since early 2022 (S1, S3)",
               "redesigned for AM: more flow-through, fewer restrictive internal connections, less mass and size (S3)"],
    still_guessed=["every dimension of the body", "flange size, class and facing (raised face drawn; RTJ is common at this class)",
                   "the stainless grade (316L assumed)"],
    min_wall=4.0, min_hole=5.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="Monoflange double block and bleed valve that isolates an instrument from process gas piping on the Goodwyn A "
         "platform; Woodside's first printed part in critical service on a producing asset (2022).",
    method="Grade D. The S1 photo is a stock image and the S2 photo shows the installed assembly with a gauge but no "
           "measurable scale, so a typical monoflange is drawn: an ASME B16.5 Class 1500 NPS 1/2 flange (120.7 mm OD, "
           "22.4 mm thick, four 3/4 in bolts on 82.6 mm) with a raised face, a 50 x 44 x 78 mm body (chamfered to clear the bolt holes) with two needle-valve "
           "bosses on opposite sides (block valves) and one between them on a third side (bleed), seat channels to a "
           "10 mm through-bore, and a 1/2 in NPT instrument outlet at the end.",
    section_suggestion="the whole body (about 121 x 121 x 102 mm) does not fit; print a full-size 11 mm slice through the bore and the three valve bosses (about 90 x 47 mm, trimmed to T3)",
    notes="Woodside named an AM inducer for the Okha FPSO as its next part (S3); see woodside-okha-fpso-seawater-lift-pump-inducer.",
    print_note="On FT-1 print a full-size 11 mm slice through the axis and the valve bosses (trimmed to about 105 x 47 mm on "
               "T3): it carries the 5 mm seat channels and the 10 mm through-bore that the redesign was about, or the whole "
               "body at about 0.35x.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
