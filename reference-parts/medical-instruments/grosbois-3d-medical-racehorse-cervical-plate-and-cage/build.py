"""3D Medical equine cervical plate and spacer (Clinique equine de Grosbois), adult spine system: a 100 mm six-hole
plate arched over a porous interbody cage, three 6.5 mm cancellous screws at each end. Reconstruction for
digital-alloy-lab issue 580 (medical instruments, dental and other devices). The side profile is scaled from S1's
lateral fluoroscopy (Fig. 1A) by the 100 mm plate length S1 states; the plan widths are estimated (grade C).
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
    Source("S1", "Ex vivo biomechanical testing of a three-dimensional printed titanium plate and spacer construct and "
           "4.5 mm locking compression plate for ventral cervical fusion of C4-C5 in the horse (Vet Surg 54(7):1344-1352)",
           "Zedler S, Jukic C, van Eps A, Stefanovski D, Genton M, Rossignol F", "2025",
           "https://doi.org/10.1111/vsu.70014", "CC BY-NC-ND 4.0 (PMC12528816); cited only, no figure reproduced",
           "full text and figures read in PMC's open-data copy: 100 mm Adult Spine Plate and Adult Spine Cage (3D "
           "Medical); three 45 mm partially self-drilling 6.5 mm cancellous screws (4.0 mm core) at each end in a "
           "triangular pattern, held by a locking cap; cage secured by two 35 mm screws; disc space cleared by three "
           "parallel overlapping 11 mm drill holes; HIP-treated titanium; plate contoured with a bending press. Fig. 1A, "
           "a lateral fluoroscopy of the plate and cage on C4-C5, is scaled here: the plate spans 282 px, so 2.82 "
           "px/mm, and the 6.5 mm screw threads read 15-20 px (18.3 expected), which checks it"),
    Source("S2", "Metal 3D-printed implants are helping injured racehorses (GE Additive / Colibrium release)",
           "GE Additive", "2023", "https://www.pressreleasefinder.com/Colibrium_Additive/GEADPR059/en/",
           "copyrighted, cited only", "implants made by 3D Medical on GE Additive Mlab printers, titanium, cage in the "
           "ventral disc space"),
    Source("S3", "3D-printed titanium cervical integrated spacer for C6-C7 fusion in a horse with discospondylitis "
           "(Vet Surg)", "Vercherin et al.", "2025", "https://doi.org/10.1111/vsu.14284", "copyrighted, cited only",
           "the family includes a plate-and-spacer set (C2-C6) and a zero-profile anchored spacer (C6-T1)"),
    Source("S4", "DARKANN MAX for Cervical Arthrodesis from C2 to C6 in Horses (3D Horse product page)",
           "3D Horse (3D Medical's equine range)", "2026",
           "https://www.3dhorse.fr/darkann-max-for-cervical-arthrodesis-from-c2-to-c6-in-horses/",
           "copyrighted, cited only (render not reproduced)",
           "public part of the page: 'a modified DARKANN interbody cage with a separate six-hole Butterfly locking "
           "plate', for C2-C3 to C5-C6, which matches S1's tested set (a cage plus a plate with three screws at each "
           "end); its unscaled product render shows the plate arched over the cage, thick ends that each hold three "
           "screws and a locking cap, a small hole at mid-span, and a spiked porous surface on the cage. The sizes "
           "and technique guide are behind a login and were not read"),
]
d = {
    "plate_len": Dim(100.0, "S1 Methods (stated): 100 mm adult spine plate; sets Fig. 1A's scale (282 px)", "exact"),
    "arch_rise": Dim(4.0, "S1 Fig. 1A (scaled): the bar's top at mid-span is 3.3 mm above the end blocks' tops at "
                     "45 mm; the plate is also bent to each neck (S1)", "+-1.5 mm"),
    "bar_t": Dim(3.4, "S1 Fig. 1A (scaled): 9-10 px at mid-span", "+-0.4 mm"),
    "end_h": Dim(11.0, "S1 Fig. 1A (scaled): end block 31 px from its top to its foot, at both ends", "+-0.7 mm"),
    "end_len": Dim(21.0, "S1 Fig. 1A (scaled): 55-56 px along the top, out to the inner screw", "+-1 mm"),
    "foot_len": Dim(8.8, "S1 Fig. 1A (scaled): the block narrows to 25 px at its foot", "+-1 mm"),
    "screw_out_x": Dim(41.5, "S1 Fig. 1A (scaled): outer screws at -41.8 and +41.1 mm from mid-span", "+-1.5 mm"),
    "screw_in_x": Dim(28.1, "S1 Fig. 1A (scaled): inner screws at -28.4 and +27.9 mm, where the bar meets the block",
                      "+-1.5 mm"),
    "screw_dia": Dim(6.5, "S1 Methods (stated): 6.5 mm cancellous screws (4.0 mm core)", "exact"),
    "hole_dia": Dim(7.0, "est.: clearance for the 6.5 mm screw", "+-0.5 mm"),
    "screw_y": Dim(6.5, "est.: the outer pair's offset from the center line (S1's triangle; S4's render)", "+-2 mm"),
    "bar_w": Dim(16.0, "est.: from S4's render proportions (no scale)", "+-30 %"),
    "end_w": Dim(26.0, "est.: room for two 7 mm holes side by side with 3 mm walls (S4's render shows wider ends)",
                 "+-25 %"),
    "mid_hole": Dim(4.0, "est.: the small hole at mid-span in S4's render", "+-1.5 mm"),
    "cage_t": Dim(10.0, "S1 Fig. 1A (scaled): 28 px across the cage, square to its axis; S1's 11 mm drill holes "
                  "bound it", "+-1 mm"),
    "cage_len": Dim(27.6, "S1 Fig. 1A (scaled): 78 px tip to tip along its axis", "+-1.5 mm"),
    "cage_tilt": Dim(29.0, "S1 Fig. 1A (scaled): the cage's axis is 29 deg from the plate's normal", "+-4 deg",
                     unit="deg"),
    "cage_w": Dim(24.0, "est.: the slot left by three overlapping 11 mm drill holes (S1) at about 6.5 mm spacing",
                  "+-4 mm"),
}
v = lambda k: float(d[k].value)
L, rise, bt = v("plate_len"), v("arch_rise"), v("bar_t")
half = L / 2
# x along the neck (plate length), y across, z up (the plate's outer, ventral face up); mid-span at x = 0.
# The top is an arc through the plate ends (z = 0) and mid-span (z = rise); the underside is the same arc 3.4 mm lower.
R_top = (half ** 2 + rise ** 2) / (2 * rise)
zc = rise - R_top
z_top = lambda x: zc + math.sqrt(R_top ** 2 - x ** 2)
z_bot = lambda x: zc + math.sqrt((R_top - bt) ** 2 - x ** 2)
foot_z = z_top(45.0) - v("end_h")  # the feet are 11 mm below the block tops (read at x = 45 mm)
xi = half - v("end_len") + 0.5  # where the block's inner face leaves the bar's underside (29.5 mm)
f_in = v("screw_out_x") - v("foot_len") / 2 + 0.2  # foot from 37.3 to 46.1 mm, centered near the outer screw
f_out = f_in + v("foot_len")
xe = half + 0.5


def side_half(sx):
    """Points of one end's outer face, foot and inner face, in the XZ plane, for end sign sx."""
    outer = [(sx * xe, -2.0), (sx * (half - 0.6), -5.5), (sx * (half - 2.0), foot_z + 1.9), (sx * f_out, foot_z)]
    inner = [(sx * f_in, foot_z), (sx * (f_in - 2.8), foot_z + 2.9), (sx * (xi + 2.3), z_bot(xi) - 3.0),
             (sx * xi, z_bot(xi))]
    return outer, inner


oR, iR = side_half(1)  # the profile runs 0.5 mm past each end, so the plan's end faces set the 100 mm length
oL, iL = side_half(-1)
prof = (cq.Workplane("XZ").moveTo(-xe, z_top(xe)).threePointArc((0.0, rise), (xe, z_top(xe)))
        .lineTo(*oR[0]).spline(oR[1:], includeCurrent=True)
        .lineTo(*iR[0]).spline(iR[1:], includeCurrent=True)
        .threePointArc((0.0, z_bot(0.0)), (-xi, z_bot(xi)))
        .spline([iL[2], iL[1], iL[0]], includeCurrent=True)
        .lineTo(*oL[3]).spline([oL[2], oL[1], oL[0]], includeCurrent=True)
        .close())
side = prof.extrude(v("end_w") / 2 + 1.0, both=True)
# plan: two rounded end pads (x 29..50 mm) joined by the bar
ex = half - v("end_len") / 2
plan_sk = (cq.Sketch().push([(ex, 0), (-ex, 0)]).rect(v("end_len"), v("end_w")).reset()
           .vertices().fillet(6.0).reset()
           .push([(0, 0)]).rect(2 * ex, v("bar_w")).clean())
plan = cq.Workplane("XY").workplane(offset=foot_z - 2).placeSketch(plan_sk).extrude(rise - foot_z + 4)
plate = side.intersect(plan)
pts = []
for sx in (-1, 1):
    pts += [(sx * v("screw_out_x"), v("screw_y")), (sx * v("screw_out_x"), -v("screw_y")), (sx * v("screw_in_x"), 0.0)]
hz0, hz1 = foot_z - 2, rise + 2
plate = plate.cut(cq.Workplane("XY").workplane(offset=hz0).pushPoints(pts).circle(v("hole_dia") / 2)
                  .extrude(hz1 - hz0))
plate = plate.cut(cq.Workplane("XY").workplane(offset=hz0).circle(v("mid_hole") / 2).extrude(hz1 - hz0))
# cage: a stadium in side view (10 mm thick, 27.6 mm tip to tip), 24 mm wide, tilted 29 deg; its upper tip touches
# the bar's underside 3.5 mm from mid-span (Fig. 1A)
ang = math.radians(v("cage_tilt"))
ax = (math.sin(ang), -math.cos(ang))
top_tip = (-3.5, z_bot(3.5) - 0.2)
cl = v("cage_len")
ctr = (top_tip[0] + ax[0] * cl / 2, top_tip[1] + ax[1] * cl / 2)
cage = (cq.Workplane("XZ").center(*ctr).slot2D(cl, v("cage_t"), angle=math.degrees(math.atan2(ax[1], ax[0])))
        .extrude(v("cage_w") / 2, both=True))
shape = cq.Workplane("XY").add(plate.union(cage).val())

part = Part(
    slug="grosbois-3d-medical-racehorse-cervical-plate-and-cage",
    name="3D Medical equine cervical plate and cage (Clinique equine de Grosbois; 100 mm six-hole adult spine plate "
         "arched over a porous titanium cage)",
    catalog_id="grosbois-3d-medical-racehorse-cervical-plate-and-cage", material="Ti-6Al-4V",
    process="LPBF (GE Additive Mlab), HIP",
    grade="C",
    grade_reason="The side profile is scaled from S1's Fig. 1A, a lateral fluoroscopy of the plate and cage on C4-C5, "
                 "set at 2.82 px/mm by the 100 mm plate length S1 states; the stated 6.5 mm screws read 15-20 px "
                 "there (18.3 expected), which checks the scale. That gives the bar, the arch, the 11 mm end blocks, "
                 "the screw positions along the plate and the cage's size and tilt. The widths (bar, ends, cage) and "
                 "the pair's spacing across the plate are estimated: the only plan view is S4's unscaled product "
                 "render. Each plate is bent to the neck in surgery (S1), so the arch is one specimen's.",
    sources=S, dims=d,
    plausible=["a 16 mm bar widening to 26 mm ends (S4's render shows wider ends; no plan size is published)",
               "the outer pair 13 mm apart across the plate, the single inner screw on the center line (S1 says "
               "triangular; which corner holds the single screw is not stated)",
               "a 24 mm wide cage", "a 4 mm hole at mid-span (S4's render)", "alloy Ti-6Al-4V (S1 says 'titanium')"],
    pins_down=["100 mm plate, six 6.5 mm screws, three per end (S1)",
               "side profile scaled from S1 Fig. 1A: 3.4 mm bar arched about 4 mm, end blocks 11 mm deep tapering to a "
               "9 mm foot, screws at 28 and 41.5 mm from mid-span",
               "cage about 10 mm thick and 27.6 mm long, tilted 29 deg, its tip against the bar near mid-span "
               "(S1 Fig. 1A); S1's three 11 mm drill holes bound its thickness"],
    still_guessed=["all widths (bar, ends, cage) and the pair's spacing", "the screw angles (all holes drawn square "
                   "to the plate)", "the locking caps, the cage's two screw holes and its spiked porous surface (not "
                   "drawn)", "the plate's bend, which is set in surgery"],
    min_wall=3.0, min_hole=v("mid_hole"), section_axis="y",
    view=(1, -1.3, 0.9),
    role="Fuses two cervical vertebrae in a horse (wobbler syndrome, fracture, discospondylitis): the cage keeps the "
         "disc space open and carries bone growth, and the plate screwed to both vertebrae holds them rigid while "
         "they fuse. In S1's cadaver tests it matched a 4.5 mm broad locking plate in yield, failure moment and "
         "stiffness, and no plate-and-cage construct failed by screw pullout or displaced fracture.",
    method="""
1. S1's Fig. 1A (lateral fluoroscopy) was scaled from the stated 100 mm plate: 282 px, so 2.82 px/mm. The 6.5 mm
   screw threads read 15-20 px against 18.3 px expected.
2. The plate is drawn from that side view: a 3.4 mm bar whose top arches 4 mm over the 100 mm, and at each end a
   block 21 mm long along the top and 11 mm deep, tapering to a 8.8 mm foot under the outer screws. The outer screws
   sit 41.5 mm and the inner ones 28.1 mm from mid-span (means of the two ends).
3. The plan is estimated: a 16 mm bar and 26 mm ends with 6 mm corner radii, the outer screws as a pair 13 mm apart
   and the inner screw on the center line, all 7 mm holes square to the plate, and a 4 mm hole at mid-span (S4's render).
4. The cage is a 10 mm thick stadium in side view, 27.6 mm tip to tip and tilted 29 deg, 24 mm wide (three
   overlapping 11 mm drill holes, S1), with its tip against the bar's underside, as in Fig. 1A. It is a separate
   implant: the model joins the two where they touch.
""",
    section_suggestion="one end block with its three screw holes (21 x 26 x about 13 mm) on the D40 bed; the whole "
                       "plate is 100 mm long and 14.5 mm tall with its feet, over T3's 11 mm height",
    print_note="""
The plate is 100 mm long and about 14.5 mm tall from the feet to the arch, so it fits T3's length but not its 11 mm
height; an end block (21 x 26 x about 13 mm, three 7 mm holes) fits the D40 bed. The 3.4 mm bar and 3 mm walls are
well above FT-1's 0.4 mm wall line, and the 4 mm hole is the smallest. Print the cage (10 x 24 x 27.6 mm) separately.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
