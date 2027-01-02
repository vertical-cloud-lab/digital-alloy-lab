"""M109 howitzer specialist tool (a socket wrench for a large hex fastener on the vehicle's running gear),
cold-spray printed in aluminum 6061 by the British Army and SPEE3D at the US Army's Project Convergence 2022.
Reconstruction for issue 575 from SPEE3D's photo of the tool held over the fastener (a hand for scale), checked
against the stated 600 g print weight. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "SPEE3D chosen by the British Army for the US Army's Project Convergence exercise", "SPEE3D", "2022-11",
           "https://www.spee3d.com/spee3d-chosen-by-the-british-army-for-the-us-armys-project-convergence-exercise/",
           "copyrighted, cited only (photos kept out of the repo)",
           "caption 'Aluminium 6061 M109 specialist tool printed on WarpSPEE3D. Print time: 30 minutes. Print weight: "
           "600g/1.3lbs.'; photo of the tool held in two hands over the hex fastener (scale from the hand); photo "
           "'M109 Bolt that needed to be removed with specialty tool' (a large hex on a road-wheel hub); designed in "
           "9 minutes, heat treated in just under two hours"),
    Source("S2", "Additive manufacturing technology demonstrated at US Army Project Convergence exercise",
           "Defense Advancement", "2022-11",
           "https://www.defenseadvancement.com/news/additive-manufacturing-technology-demonstrated-at-us-army-project-convergence-exercise/",
           "copyrighted, cited only", "second account of the same parts"),
]
d = {
    "length": Dim(245.0, "S1 photo: the tool spans about 730 px; an adult thumb (about 21 mm wide) spans about 62 px",
                  "+-15 %", note="cross-checked with the parts-table photo (two such wrenches, 220-250 mm)"),
    "ring_od": Dim(108.0, "S1, the socket ring is about 0.44 of the tool length across", "+-15 %"),
    "hex_af": Dim(64.0, "S1, the hex opening (the fastener sits in it) is about 0.26 of the tool length across flats",
                  "+-15 %"),
    "thick": Dim(20.0, "from the stated 600 g print weight in Al 6061 (222 cm3) over the tool's planform (about "
                       "11,000 mm2)", "+-25 %"),
    "handle_w": Dim(36.0, "S1, the handle is about 0.33 of the ring diameter wide", "+-15 %"),
    "knob_d": Dim(40.0, "S1, a cylindrical knob across the handle end, about 1.1x the handle width", "+-20 %"),
}
v = lambda k: float(d[k].value)
L, Dr, af, t = v("length"), v("ring_od"), v("hex_af"), v("thick")
hw, kd = v("handle_w"), v("knob_d")
cx = Dr / 2  # ring center at x = Dr/2, handle along +x
ring = cq.Workplane("XY").center(cx, 0).circle(Dr / 2).extrude(t)
handle = cq.Workplane("XY").center((Dr * 0.8 + L - kd / 2) / 2, 0).rect(L - kd / 2 - Dr * 0.8, hw).extrude(t)
knob = cq.Workplane("XZ").center(L - kd / 2, t / 2).circle(kd / 2).extrude(hw * 0.75, both=True)
body = ring.union(handle).union(knob)
hexcut = cq.Workplane("XY").center(cx, 0).polygon(6, af / math.cos(math.pi / 6)).extrude(t + 2).translate((0, 0, -1))
body = body.cut(hexcut)
try:
    body = body.faces(">Z").edges().fillet(2.0)
except Exception:
    pass

part = Part(
    slug="spee3d-pc22-m109-specialist-bolt-tool",
    name="M109 howitzer specialist tool (hex socket wrench), cold-spray printed in Al 6061 at Project Convergence 2022",
    catalog_id="spee3d-pc22-m109-specialist-bolt-tool", material="Al 6061",
    process="Cold spray AM (SPEE3D WarpSPEE3D), heat treated",
    grade="C",
    grade_reason="shape and size read from SPEE3D's photo of the tool held over the fastener, scaled from the hand "
                 "in the frame (+-15 %), with the thickness set by the stated 600 g print weight; the parts-table "
                 "photo agrees on the length.",
    sources=S, dims=d,
    plausible=["a straight hex (the as-sprayed opening in S1 is near-net)", "edge rounds"],
    pins_down=["a ring wrench with a hexagonal opening for a large fastener, a straight handle and a cylindrical knob "
               "across the end (S1)", "aluminum 6061, 600 g, printed in 30 minutes and heat treated in under two "
               "hours, designed in 9 minutes (S1)"],
    still_guessed=["the hex size, which must match the fastener", "thickness (from the mass)"],
    min_wall=(Dr - af / math.cos(math.pi / 6)) / 2, min_hole=af, section_axis="y", view=(1.0, -1.3, 1.0),
    role="Special tool the US Army asked for at Project Convergence 2022 to remove a large hex fastener on an M109 "
         "self-propelled howitzer's road-wheel hub (S1). The tool, not a vehicle part, is what was printed: "
         "designed in 9 minutes, printed in 30 and heat treated in under two hours.",
    method="""
1. S1 shows the tool held in two hands over the fastener; the thumb (about 21 mm across) sets the scale: the tool is
   about 245 mm long, its ring about 108 mm across and its hex opening about 64 mm across flats.
2. The thickness (20 mm) follows from the stated 600 g in Al 6061 (222 cm3) over the planform.
3. The handle ends in a cylindrical knob across its width, as in S1.
""",
    section_suggestion="the hex ring alone: about 108 x 108 x 11 mm slices; whole tool at 0.44x on T3",
    print_note="""
At about 245 x 108 x 20 mm the whole tool fits the T3 plate at about 0.44x lying flat (11 mm build height). A
full-size print of the ring needs a larger bed; an 11 mm slice of the ring at full size spans 108 mm and just fits the
T3 plate's length but not its 47 mm width, so print the ring at 0.43x or a 47 mm wide chord of it.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
