"""Prototype Land Rover brake pedal printed by Rheinmetall BAE Systems Land (RBSL) in four sections by Metal Paste
Deposition in 17-4PH stainless steel and TIG welded together, a split chosen to optimize production cost and time
(S1). Reconstruction for issue 575 from one close photo of the pad and the arm's root. No dimension, drawing or scale
object is published, so every size is an estimate, and the arm above the photo's frame is a plausible shape.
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
    Source("S1", "Huge opportunities but no hype (fonmag, Formnext magazine)",
           "Mesago Messe Frankfurt (Formnext); images from Rheinmetall BAE Systems Land", "2026-09-09",
           "https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/"
           "huge-opportunities-but-no-hype.html",
           "copyrighted, cited only (photos kept out of the repo)",
           "photo 'Pedal', captioned 'Prototype Land Rover brake peddle printed in 4 sections with Metal Paste "
           "Deposition in 17-4PH Stainless Steel and TIG welded together to optimized production cost and time.': "
           "the pad tray with its rim and perforated floor, and the T-section arm welded across it; the material, "
           "process and four-section split"),
]

d = {
    "pad_l": Dim(80.0, "est.: no dimension or scale object is published. A light-vehicle brake pedal pad, and with "
                       "6 mm floor holes about 0.075 of the pad's length in S1", "+-25 %",
                 note="sets the scale of the rest"),
    "pad_w": Dim(60.0, "S1, the pad about 0.75 as wide as it is long", "+-20 %"),
    "rim_h": Dim(10.0, "S1, the rim about 0.13 of the pad's length tall", "+-30 %"),
    "rim_t": Dim(3.5, "S1, a thin printed rim, about 0.045 of the pad's length", "+-40 %"),
    "floor_t": Dim(3.0, "est.: floor thickness (the holes show its depth, about half a hole diameter)", "+-40 %"),
    "hole": Dim(6.0, "S1, round floor holes about 0.075 of the pad's length", "+-30 %"),
    "pitch": Dim(10.0, "S1, about 7 holes along the pad and 5 across", "+-20 %"),
    "corner_r": Dim(8.0, "S1, the pad's rounded corners", "+-40 %"),
    "flange_w": Dim(18.0, "S1, the arm's top flange about 0.22 of the pad's length across", "+-25 %"),
    "flange_t": Dim(4.0, "est.: flange thickness", "+-40 %"),
    "web_h": Dim(16.0, "S1, the web under the flange about as deep as the flange is wide", "+-30 %"),
    "web_t": Dim(4.0, "est.: web thickness", "+-40 %"),
    "arm_angle": Dim(35.0, "S1, the arm leaves the pad at about 35 deg to its floor", "+-10 deg", unit="deg"),
    "arm_len": Dim(200.0, "est.: pad to pivot of a hanging light-vehicle brake pedal; the arm above the photo's "
                          "frame is not shown", "+-30 %"),
    "pivot_od": Dim(26.0, "est.: pivot boss at the top of the arm (not shown)", "+-25 %"),
    "pivot_bore": Dim(14.0, "est.: bushing bore for the pedal shaft (not shown)", "+-25 %"),
    "pivot_len": Dim(34.0, "est.: pivot boss length across the arm (not shown)", "+-25 %"),
}
v = lambda k: float(d[k].value)
Lp, Wp, rh, rt, ft = v("pad_l"), v("pad_w"), v("rim_h"), v("rim_t"), v("floor_t")

# pad tray: rounded rectangle, floor at the bottom, rim around it
pad = cq.Workplane("XY").rect(Lp, Wp).extrude(rh).edges("|Z").fillet(v("corner_r"))
pad = pad.cut(cq.Workplane("XY").workplane(offset=ft).rect(Lp - 2 * rt, Wp - 2 * rt).extrude(rh)
              .edges("|Z").fillet(v("corner_r") - rt))

# T-section arm, built along +x with the web's lower edge on z = 0, then tipped up by arm_angle about y
a = v("arm_angle")
La, fw, ftk, wh, wt = v("arm_len"), v("flange_w"), v("flange_t"), v("web_h"), v("web_t")
web = cq.Workplane("XY").box(La, wt, wh, centered=(False, True, False))
flange = cq.Workplane("XY").box(La, fw, ftk, centered=(False, True, False)).translate((0, 0, wh))
arm = web.union(flange)
# pivot boss across the arm's top end
po, pb, pl = v("pivot_od"), v("pivot_bore"), v("pivot_len")
boss = (cq.Workplane("XZ").center(La, (wh + ftk) / 2).circle(po / 2).extrude(pl / 2, both=True))
arm = arm.union(boss).cut(cq.Workplane("XZ").center(La, (wh + ftk) / 2).circle(pb / 2).extrude(pl, both=True))
x_root = -Lp / 2 + 18.0
arm = arm.rotate((0, 0, 0), (0, 1, 0), -a).translate((x_root, 0, ft - 0.5))
body = pad.union(arm)
# the arm's root, below the floor's top, is trimmed flush with the pad's underside
body = body.cut(cq.Workplane("XY").box(4 * Lp, 4 * Wp, 50).translate((0, 0, -25)))

# floor holes on a grid, leaving out the ones under the arm's root
p, hd = v("pitch"), v("hole")
nx, ny = 7, 5
for i in range(nx):
    for j in range(ny):
        x = (i - (nx - 1) / 2) * p
        y = (j - (ny - 1) / 2) * p * 0.95
        if abs(y) < wt / 2 + hd / 2 + 1 and x_root - (wh + ftk) * math.sin(math.radians(a)) - hd < x < x_root + hd:
            continue
        body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, y).circle(hd / 2).extrude(ft + 1.5))

part = Part(
    slug="rbsl-land-rover-brake-pedal-metal-paste-17-4ph-four-sections",
    name="Prototype Land Rover brake pedal printed by RBSL in four sections by Metal Paste Deposition in 17-4PH and "
         "TIG welded together (2026)",
    catalog_id="rbsl-land-rover-brake-pedal-metal-paste-17-4ph-four-sections", material="17-4PH",
    process="Metal Paste Deposition in four sections, sintered, TIG welded together",
    grade="D",
    grade_reason="the pad and the arm's root are read from one close photo (S1) with no dimension, drawing or scale "
                 "object; the 80 mm pad length is an estimate (+-25 %), and the arm above the photo's frame, its "
                 "length and the pivot are plausible shapes.",
    sources=S, dims=d,
    plausible=["the overall size", "a straight arm at 35 deg from the pad to a pivot boss 200 mm away", "the pivot "
               "boss and bore", "which joints are the welds (S1 shows the weld beads at the arm's root; the other "
               "two sections are out of frame)", "a 7 x 5 grid of floor holes"],
    pins_down=["a rectangular pad tray with rounded corners, a raised rim and a floor pierced by a grid of round "
               "holes (S1)", "a T-section arm, a flange over a web, welded to the pad with visible TIG beads (S1)",
               "printed in four sections by Metal Paste Deposition in 17-4PH and TIG welded to cut production cost "
               "and time (S1)"],
    still_guessed=["every absolute size", "the arm's shape and length above the pad", "the pivot and the pushrod "
                   "attachment", "the Land Rover model and its user"],
    min_wall=v("rim_t"), min_hole=v("hole"), section_axis="y", view=(1.3, -1.2, 0.9),
    role="Brake pedal for a Land Rover: the driver's foot presses the pad, and the arm turns about its pivot to push "
         "the master cylinder's pushrod (est.). RBSL printed this prototype in four sections, welded together, to "
         "show how splitting a part cuts the cost and time of paste printing it (S1).",
    method="""
1. S1's photo shows the pad and the arm's root close up: a rounded rectangular tray with a raised rim and a floor
   pierced by round holes (about 7 along and 5 across), and a T-section arm (a flange over a web) welded across it
   with visible TIG beads, rising away at about 35 deg. Heat tint covers the arm and the welds.
2. Read from the photo: the pad about 0.75 as wide as it is long, the rim about 0.13 of the length tall, the holes
   about 0.075 of the length across, and the flange about 0.22 of it.
3. With no scale object, the pad is taken as 80 mm long (+-25 %), a light-vehicle pedal pad with 6 mm holes.
4. Above the frame, the arm is drawn straight to a pivot boss 200 mm away; that part and the pivot are guesses.
""",
    section_suggestion="a corner of the pad at full size: the rim and a block of perforated floor, about 46 x 27 x 10 "
                       "mm on the T3 plate",
    print_note="""
The whole pedal is far larger than FT-1's beds, and its arm is a guess. A full-size piece is a corner of the pad
(about 46 x 27 x 10 mm, T3): the 3.5 mm rim and a block of 6 mm holes through the 3 mm floor, printed as one of
RBSL's four sections would be. The real part is sintered 17-4PH paste; FT-1's 316L is the matching steel family.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
