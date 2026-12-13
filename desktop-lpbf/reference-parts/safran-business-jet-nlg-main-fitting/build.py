"""Business-jet nose-landing-gear main fitting (Safran Landing Systems with SLM Solutions, titanium LPBF on an SLM 800).
Reconstruction for issue 430, grade C: the front-view layout (lower strut tube, collar, V-shaped yoke with a web,
upper tube, end boss and fork) is scaled from SLM Solutions' photo of the printed part (S3) using the stated
805 mm height; the stated 455 mm width matches the photo within 1 %. Depths are estimates.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible, no published value"
S = [
    Source("S1", "Safran 3D prints a titanium nose landing gear component for a business jet", "3Dnatives", "2021-04-07",
           "https://www.3dnatives.com/en/safran-3d-prints-a-titanium-nose-landing-gear-component-070420216/amp/",
           "copyrighted, cited only", "stated size 455 x 295 x 805 mm, SLM 800, titanium, 15 % lighter"),
    Source("S3", "Tall AM build envelope cuts months of aerospace prototyping", "Modern Machine Shop", "2021-08-11",
           "https://mmsonline.com/articles/tall-am-build-envelope-cuts-months-of-aerospace-prototyping",
           "copyrighted, cited only (photo credit SLM Solutions)",
           "photo of the printed fitting standing upright in front of an SLM 800 (3395 x 2262 px, near-frontal): the "
           "front-view layout scaled here; text: 455 x 295 x 805 mm, patented design, SLM 800 500 x 280 x 850 mm"),
]
PX = 805.0 / 584.4 / 1.613  # mm per px in the tick crop used (1200 px view scaled 1.613); 0.854 mm/px
CX, CB = 298.0, 965.0  # crop px of the strut axis and of the base


def X(cx):
    return round((cx - CX) * PX, 1)


def Z(cy):
    return round((CB - cy) * PX, 1)


d = {
    "height": Dim(805.0, "S1, S3 (stated); 584 px in S3's photo, base to fork tips", "+-1 mm",
                  note="sets the photo scale, 1.38 mm/px in the 1200 px view"),
    "width": Dim(455.0, "S1, S3 (stated); 458 mm scaled from the photo", "+-1 mm"),
    "depth": Dim(295.0, "S1, S3 (stated)", "+-1 mm", note="reached by the collar lugs (est.)"),
    "tube_od": Dim(120.0, "S3 photo, lower strut tube 140 px", "+-8 mm"),
    "tube_top": Dim(Z(830), "S3 photo, collar starts 135 px above the base", "+-10 mm"),
    "collar_od": Dim(212.0, "S3 photo, collar flange 248 px across", "+-12 mm"),
    "collar_top": Dim(Z(755), "S3 photo, collar top", "+-10 mm"),
    "mid_od": Dim(105.0, "S3 photo, tube between the collar and the yoke 120-125 px", "+-8 mm"),
    "v_bottom": Dim(Z(610), "S3 photo, yoke vertex", "+-10 mm"),
    "v_top": Dim(Z(215), "S3 photo, top corners of the yoke arms", "+-10 mm"),
    "v_left": Dim(X(32), "S3 photo, left arm tip", "+-8 mm"),
    "v_right": Dim(X(568), "S3 photo, right arm tip", "+-8 mm"),
    "web_top": Dim(Z(255), "S3 photo, top edge of the web at the center", "+-10 mm"),
    "arm_w": Dim(45.0, "S3 photo, arm rims about 50 px wide in the plane of the yoke", "+-10 mm"),
    "upper_od": Dim(94.0, "S3 photo, upper tube 110 px", "+-8 mm"),
    "upper_top": Dim(Z(95), "S3 photo, top of the crowned upper tube", "+-10 mm"),
    "fork_gap": Dim(31.0, "S3 photo, gap between the two prongs 36 px", "+-6 mm"),
    "prong_t": Dim(21.0, "S3 photo, each prong 25 px wide", "+-5 mm"),
    "prong_x": Dim(X(505), "S3 photo, fork center line", "+-8 mm"),
    "boss_x": Dim(X(75), "S3 photo, left end boss", "+-8 mm"),
    "boss_z": Dim(Z(235), "S3 photo, left end boss", "+-8 mm"),
    "boss_d": Dim(40.0, "S3 photo, left end boss about 47 px", "+-8 mm"),
    "arm_depth": Dim(80.0, EST + " (depth of the yoke arms normal to the photo)", "+-25 mm"),
    "web_t": Dim(14.0, EST + " (recessed web between the arms)", "+-6 mm"),
    "tube_wall": Dim(14.0, EST + " (wall of the middle and upper tubes; the strut bore is 77 mm)", "+-6 mm"),
    "pin_d": Dim(20.0, EST + " (fork and boss pin holes)", "+-6 mm"),
}
v = lambda k: float(d[k].value)  # noqa: E731


def cyl(r, z0, z1, x=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, 0).circle(r).extrude(z1 - z0)


H = v("height")
ad, aw = v("arm_depth"), v("arm_w")
# strut tube, collar, middle tube, upper tube (axis Z through x = 0)
body = cyl(v("tube_od") / 2, 0, v("tube_top") + 1)
body = body.union(cyl(v("collar_od") / 2, v("tube_top"), v("tube_top") + 18))  # bottom flange of the collar
body = body.union(cyl(v("collar_od") / 2 - 8, v("tube_top") + 18, v("collar_top")))
body = body.union(cyl(v("mid_od") / 2, v("collar_top") - 1, v("v_bottom") + 40))
body = body.union(cyl(v("upper_od") / 2, v("v_bottom") + 30, v("upper_top")))
# collar lugs reaching the stated depth: a torque-link lug pair at the front, a ledge at the back (est.)
D2 = v("depth") / 2
for sgn, z0, z1 in ((-1, v("tube_top") + 8, v("collar_top") - 6), (1, v("collar_top") - 30, v("collar_top") + 20)):
    blk = (cq.Workplane("XY").workplane(offset=z0).center(0, sgn * (D2 + 60) / 2)
           .rect(60.0, D2 - 60).extrude(z1 - z0))
    body = body.union(blk)
# yoke: triangular web (recessed) plus rims along both arms and the top edge
L, R, zb, zt = v("v_left"), v("v_right"), v("v_bottom"), v("v_top")
web = (cq.Workplane("XZ").polyline([(0, zb), (R, zt), (R - 40, v("web_top") + 10), (0, v("web_top")),
                                    (L + 40, v("web_top") + 10), (L, zt)]).close()
       .extrude(v("web_t") / 2, both=True))
body = body.union(web)


def rim(p, q, w, dep):
    """Straight rim bar in the yoke plane from p to q (x, z), width w in plane, depth dep along Y."""
    import math
    (x0, z0), (x1, z1) = p, q
    L_ = math.hypot(x1 - x0, z1 - z0)
    ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
    bar = cq.Workplane("XY").box(L_, dep, w).translate(((x0 + x1) / 2, 0, (z0 + z1) / 2))
    return bar.rotate(((x0 + x1) / 2, 0, (z0 + z1) / 2), ((x0 + x1) / 2, 1, (z0 + z1) / 2), -ang)


inset = aw / 2
body = body.union(rim((inset * 0.3, zb + inset), (L + inset, zt - inset * 0.5), aw, ad))
body = body.union(rim((-inset * 0.3, zb + inset), (R - inset, zt - inset * 0.5), aw, ad))
body = body.union(rim((L + 30, v("web_top") + 12), (R - 30, v("web_top") + 12), 26.0, ad * 0.75))
# left end boss (axis along Y) and right fork (two prongs, pin along X)
bx, bz, bd = v("boss_x"), v("boss_z"), v("boss_d")
boss = cq.Workplane("XZ").center(bx, bz).circle(bd / 2 + 8).extrude(ad / 2 + 6, both=True)
body = body.union(boss)
px_, g, pt = v("prong_x"), v("fork_gap"), v("prong_t")
for s_ in (-1, 1):
    xc = px_ + s_ * (g / 2 + pt / 2)
    prong = cq.Workplane("XY").workplane(offset=zt - 40).center(xc, 0).rect(pt, 46.0).extrude(H - (zt - 40))
    body = body.union(prong)
body = body.cut(cq.Workplane("XZ").center(bx, bz).circle(v("pin_d") / 2).extrude(ad, both=True))
body = body.cut(cq.Workplane("YZ").workplane(offset=px_ - g / 2 - pt - 5).center(0, H - 25)
                .circle(v("pin_d") / 2).extrude(g + 2 * pt + 10))
# strut bore through the lower and middle tubes (hollow, open at the bottom)
body = body.cut(cyl(v("mid_od") / 2 - v("tube_wall"), -1, v("v_bottom")))
body = body.cut(cyl(v("upper_od") / 2 - v("tube_wall"), v("v_bottom") + 60, v("upper_top") + 1))
assy = body

part = Part(
    slug="safran-business-jet-nlg-main-fitting",
    name="Business-jet nose landing gear main fitting (Safran Landing Systems / SLM Solutions, LPBF titanium, 455 x 295 x 805 mm)",
    catalog_id="safran-business-jet-nlg-main-fitting",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="C",
    grade_reason="the overall size 455 x 295 x 805 mm is stated (S1, S3); the front-view layout (strut tube, collar, "
                 "V-shaped yoke with a recessed web, upper tube, end boss and fork) is scaled from SLM Solutions' "
                 "near-frontal photo of the printed part (S3) using the 805 mm height, and the stated 455 mm width "
                 "comes out within 1 %. Depths normal to the photo (arms, web, lugs) are estimates.",
    sources=S,
    dims=d,
    plausible=["depth of the yoke arms (80 mm) and the web (14 mm): the photo is a front view",
               "the collar's front and back lugs, drawn as blocks that reach the stated 295 mm depth",
               "tube bores and walls; the crown at the top of the upper tube and the small lugs on the yoke's lower "
               "edges are not drawn", "Ti-6Al-4V: the sources say titanium alloy"],
    pins_down=["overall size 455 x 295 x 805 mm (stated)",
               "layout in the front view: a 120 mm strut tube with a 212 mm collar at the bottom, a V-shaped yoke from "
               "about 300 to 640 mm height spanning the full width, an upper tube to about 740 mm, a boss on the left "
               "arm and a two-prong fork on the right reaching the top (S3, +-5 %)"],
    still_guessed=["all depths normal to the photo", "wall thicknesses and bores", "the fittings on the collar and the "
                   "yoke's lower edges", "pin sizes"],
    min_wall=v("web_t"),
    min_hole=v("pin_d"),
    section_axis="y",
    view=(0.6, -1.0, 0.35),
    role="Main structural fitting of a business jet's nose landing gear: it holds the shock strut, carries wheel loads "
         "into the airframe through the yoke's pivot points and retracts after takeoff. Safran Landing Systems "
         "redesigned it for LPBF (15 % lighter than the forged part, patented design) and SLM Solutions printed it "
         "upright on an SLM 800 in 2021; tests were planned for 2022 (S1, S3).",
    method="""
1. The size 455 x 295 x 805 mm is stated (S1, S3).
2. S3's photo (SLM Solutions) shows the printed fitting upright and nearly square to the camera. Its height, from
   the base of the strut tube to the fork tips, is 584 px in a 1200 px view, so 805 mm gives 1.38 mm/px; the yoke
   then spans 458 mm against the stated 455 mm, which checks the scale and the frontal view.
3. Read off the photo at that scale: strut tube 120 mm, collar 212 mm to 155 mm height, middle tube 105 mm, yoke
   vertex at 303 mm, arm tips at 640 mm, upper tube 94 mm to 744 mm, the fork's two 21 mm prongs 31 mm apart.
4. The yoke arms are drawn 80 mm deep with a 14 mm recessed web between them, and the collar lugs as blocks that
   reach the stated 295 mm depth; these depths are estimates.
""",
    section_suggestion="the fork (two 21 mm prongs, 31 mm gap, about 160 mm tall) cut to 104 mm, lying flat on the T3 "
                       "plate, or a 40 mm piece of the yoke's rim and web on the D40 plate",
    print_note="""
At 805 mm tall the fitting needs about 0.06x on the T3 plate lying down, too small for its walls. Print pieces at full
size instead: the fork lying flat on the T3 plate (11 mm tall slices of the prongs), or a section through one yoke
arm with the web on the D40 plate. Titanium is not an FT-1 alloy yet; AlSi10Mg prints are shape checks only.
""",
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.5, angtol=0.3)
