"""SLM CoCr Akers (circumferential) clasp with occlusal rest and holding bar, for a lower first molar (BEGO
Wirobond C+ on a Concept Laser M2 cusing Multilaser), from the retention and fit study of Zhang et al. 2022.
Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). The clasp tip, arm
length, undercut, rest seat and holding bar are stated in the paper's Methods; the abutment is a mean lower first
molar from a standard anatomy table, and the clasp's inner surface is that tooth's surface.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Retentive force and fitness accuracy of cobalt-chrome alloy clasps for removable partial denture "
           "fabricated with SLM technique (J Prosthodont Res 66(3):459-465)", "Zhang M, Gan N, Qian H, Jiao T",
           "2022", "https://doi.org/10.2186/jpr.JPR_D_21_00017",
           "copyrighted, cited only (free to read on J-STAGE)",
           "Methods 2.1-2.2: standard lower first premolar and first molar from the 3Shape library with a type I "
           "survey line and 0.25 or 0.5 mm undercut; occlusal rest seat 1.5 mm deep, 1/3 of the molar's "
           "buccolingual and 1/4 of its mesiodistal dimension; guide planes on the proximal and lingual surfaces; "
           "teeth on a 10 mm cube; Akers clasp with the buccal third of the retentive arm in the undercut; clasp "
           "tip 0.8 mm thick and 1.6 mm wide, semicircular section; arm 15 mm on tooth 46 (11 mm on 44); holding "
           "bar 3 mm x 25 mm parallel to the insertion path on the occlusal rest; Wirobond C+, M2 cusing "
           "Multilaser, 160 W, 800 mm/s, 30 um layers, built perpendicular to the holding bar. Fig. 2a STL of the "
           "SLM clasp"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown "
           "sizes of the permanent mandibular teeth)", "Nelson SJ (Elsevier)", "2015",
           "https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2",
           "copyrighted, cited only",
           "mean mandibular first molar crown: 11.0 mm mesiodistal (9.0 at the cervix), 10.5 mm buccolingual (9.0 "
           "at the cervix), 7.5 mm tall (also in _lib/dental.py MAND_TEETH)"),
]
d = {
    # abutment (S2 mean lower first molar), z = 0 at the cervical line, x mesiodistal (mesial -), y buccolingual
    # (buccal -)
    "tooth_md": Dim(11.0, "S2 table (mean): mandibular first molar crown, mesiodistal", "+-0.5 mm"),
    "tooth_bl": Dim(10.5, "S2 table (mean): mandibular first molar crown, buccolingual", "+-0.5 mm"),
    "tooth_md_cervix": Dim(9.0, "S2 table (mean): mesiodistal at the cervix", "+-0.5 mm"),
    "tooth_bl_cervix": Dim(9.0, "S2 table (mean): buccolingual at the cervix", "+-0.5 mm"),
    "tooth_h": Dim(7.0, "S2 table (mean) 7.5 mm crown, less 0.5 mm: the occlusal surface is drawn flat at mid-cusp "
                        "height (est.)", "+-0.5 mm"),
    "hoc_z": Dim(2.4, "est.: height of contour in the cervical third, as on a lower molar's buccal surface",
                 "+-0.7 mm"),
    "guide_plane_cut": Dim(0.4, "est.: the mesial guide plane takes 0.4 mm off the proximal contour (S1 states "
                                "guide planes but not their size)", "+-0.2 mm"),
    # clasp (S1)
    "tip_w": Dim(1.6, "S1 2.2 (stated): clasp tip 1.6 mm wide, semicircular section", "+-0.05 mm"),
    "tip_t": Dim(0.8, "S1 2.2 (stated): clasp tip 0.8 mm thick (= half the width: a half-round)", "+-0.05 mm"),
    "shoulder_w": Dim(2.4, "est.: the arm tapers to the tip from 1.5 times its width at the shoulder, a usual cast "
                           "clasp proportion (S1 gives only the tip)", "+-0.4 mm"),
    "arm_len": Dim(15.0, "S1 2.2 (stated): clasp arm 15 mm on tooth 46 (11 mm on tooth 44)", "+-0.5 mm"),
    "undercut": Dim(0.5, "S1 2.1-2.2 (stated): the tip third engages a 0.5 mm undercut (0.25 mm in the other group)",
                    "exact"),
    "arm_start_deg": Dim(200.0, "est.: the buccal arm leaves the clasp body at the mesiobuccal line angle",
                         "+-10 deg", unit="deg"),
    "shoulder_z": Dim(4.2, "est.: the shoulder sits above the survey line, at the junction of the occlusal and middle "
                           "thirds", "+-0.7 mm"),
    "lingual_z": Dim(3.2, "est.: the reciprocal (lingual) arm runs just above the survey line on the lingual guide "
                          "plane; drawn with the same length and taper as the buccal arm", "+-0.7 mm"),
    "rest_depth": Dim(1.5, "S1 2.1 (stated): occlusal rest seat 1.5 mm deep", "+-0.1 mm"),
    "rest_bl_frac": Dim(1 / 3, "S1 2.1 (stated): rest seat 1/3 of the molar's buccolingual width", "exact",
                        unit="ratio"),
    "rest_md_frac": Dim(1 / 4, "S1 2.1 (stated): rest seat 1/4 of the molar's mesiodistal length", "exact",
                        unit="ratio"),
    "plate_t": Dim(1.0, "est.: proximal (guide) plate 1.0 mm thick", "+-0.3 mm"),
    "plate_w": Dim(4.0, "est.: proximal plate 4 mm wide buccolingually", "+-1 mm"),
    "plate_bottom_z": Dim(1.5, "est.: the proximal plate ends 1.5 mm above the cervical line", "+-0.5 mm"),
    "bar_dia": Dim(3.0, "S1 2.2 (stated): holding bar 3 mm in diameter", "exact"),
    "bar_len": Dim(25.0, "S1 2.2 (stated): holding bar 25 mm long, parallel to the insertion path", "exact"),
}
v = lambda k: float(d[k].value)

# ---- abutment: ruled loft of ellipses, so the section at any height is exactly an ellipse with linearly
# interpolated semi-axes (the arm's centerline can then be put exactly on the tooth surface) ----
MD, BL, MDc, BLc, H, zh = (v("tooth_md"), v("tooth_bl"), v("tooth_md_cervix"), v("tooth_bl_cervix"), v("tooth_h"),
                           v("hoc_z"))
# (z, full md, full bl): cervix -> height of contour -> occlusal table (shape fractions est.)
SECT = [(0.0, MDc, BLc), (0.8, MDc + 0.6 * (MD - MDc), BLc + 0.6 * (BL - BLc)), (1.7, MD - 0.12, BL - 0.1),
        (zh, MD, BL), (3.6, MD - 0.1, BL - 0.3), (4.8, MD - 0.5, BL - 1.0), (6.0, MD - 1.2, BL - 2.2),
        (H, MD - 2.0, BL - 3.5)]


def semi_axes(z):
    zs = [s[0] for s in SECT]
    return float(np.interp(z, zs, [s[1] / 2 for s in SECT])), float(np.interp(z, zs, [s[2] / 2 for s in SECT]))


wp = cq.Workplane("XY").ellipse(SECT[0][1] / 2, SECT[0][2] / 2)
for (z, a, b), (zp, _, _) in zip(SECT[1:], SECT[:-1]):
    wp = wp.workplane(offset=z - zp).ellipse(a / 2, b / 2)
tooth = wp.loft(ruled=True, combine=True)
x_guide = -(MD / 2 - v("guide_plane_cut"))
tooth = tooth.intersect(cq.Workplane("XY").box(40, 40, 40).translate((x_guide + 20, 0, 0)))  # mesial guide plane
# occlusal rest seat at the mesial marginal ridge
rest_md, rest_bl, rest_t = MD * v("rest_md_frac"), BL * v("rest_bl_frac"), v("rest_depth")
x_edge = -semi_axes(H)[0]
rest = cq.Workplane("XY").box(rest_md + (x_edge - x_guide) + v("plate_t"), rest_bl, rest_t,
                              centered=(False, True, False)).translate((x_guide - v("plate_t"), 0, H - rest_t))
rest = rest.edges("|Z").fillet(0.6)
tooth_prep = tooth.cut(rest)

# proximal (guide) plate on the mesial guide plane, from the rest down
plate = cq.Workplane("XY").box(v("plate_t"), v("plate_w"), H - v("plate_bottom_z"), centered=(False, True, False)) \
    .translate((x_guide - v("plate_t"), 0, v("plate_bottom_z")))


def surface_pt(theta, z):
    a, b = semi_axes(z)
    return np.array([a * math.cos(theta), b * math.sin(theta), z])


def arm_path(th0, sign, z_of_f, length, n=26):
    """Points on the tooth surface from angle th0 (rad), running in direction sign, with height z_of_f(f) for
    f in [0, 1]; the end angle is found so the 3D length equals `length`."""
    def pts_for(th1):
        return [surface_pt(th0 + sign * (th1 * i / (n - 1)), z_of_f(i / (n - 1))) for i in range(n)]

    lo, hi = 0.1, 2 * math.pi * 0.95
    for _ in range(60):
        mid = (lo + hi) / 2
        P = pts_for(mid)
        L = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(n - 1))
        lo, hi = (mid, hi) if L < length else (lo, mid)
    return pts_for((lo + hi) / 2)


def tapered_rod(P, d0, d1):
    """Round rod along 3D points P, tapering from diameter d0 to d1: cones between points, full spheres at the
    joints and ends."""
    n = len(P)
    solid = None
    for i in range(n - 1):
        r0 = (d0 + (d1 - d0) * i / (n - 1)) / 2
        r1 = (d0 + (d1 - d0) * (i + 1) / (n - 1)) / 2
        a, b = cq.Vector(*P[i]), cq.Vector(*P[i + 1])
        L = (b - a).Length
        seg = cq.Solid.makeCone(r0, r1, L, a, (b - a).normalized())
        sph = cq.Solid.makeSphere(r0 * 1.001, a, angleDegrees1=-90, angleDegrees2=90)
        part_ = cq.Workplane("XY").add(seg).union(cq.Workplane("XY").add(sph))
        solid = part_ if solid is None else solid.union(part_)
    end = cq.Solid.makeSphere(d1 / 2 * 1.001, cq.Vector(*P[-1]), angleDegrees1=-90, angleDegrees2=90)
    return solid.union(cq.Workplane("XY").add(end))


# buccal retentive arm: from the shoulder above the survey line, around the buccal surface (-y), descending so the
# tip sits where the horizontal undercut below the height of contour is the stated 0.5 mm
th0 = math.radians(v("arm_start_deg"))


def z_tip_for_undercut(theta):
    a_h, b_h = semi_axes(zh)
    r_h = math.hypot(a_h * math.cos(theta), b_h * math.sin(theta))
    lo, hi = 0.0, zh
    for _ in range(60):
        mid = (lo + hi) / 2
        a, b = semi_axes(mid)
        r = math.hypot(a * math.cos(theta), b * math.sin(theta))
        lo, hi = (mid, hi) if r_h - r > v("undercut") else (lo, mid)
    return (lo + hi) / 2


# the end angle depends on the height profile only weakly; iterate twice
z_tip = 0.8
for _ in range(3):
    zs_, zt_ = v("shoulder_z"), z_tip
    P_b = arm_path(th0, +1, lambda f: zs_ - (zs_ - zt_) * (1 - math.cos(math.pi * f)) / 2, v("arm_len"))
    th_end = math.atan2(P_b[-1][1] / semi_axes(P_b[-1][2])[1], P_b[-1][0] / semi_axes(P_b[-1][2])[0])
    z_tip = z_tip_for_undercut(th_end)
buccal = tapered_rod(P_b, v("shoulder_w"), v("tip_w"))
# lingual reciprocal arm: mirror start (+y), constant height above the survey line
P_l = arm_path(2 * math.pi - th0, -1, lambda f: v("lingual_z"), v("arm_len"))
lingual = tapered_rod(P_l, v("shoulder_w"), v("tip_w"))

# holding bar on the occlusal rest, parallel to the insertion path (z)
bar_x = x_guide - v("plate_t") + (rest_md + (x_edge - x_guide) + v("plate_t")) / 2
bar = cq.Workplane("XY").workplane(offset=H - 0.2).center(bar_x, 0).circle(v("bar_dia") / 2) \
    .extrude(v("bar_len") + 0.2)

clasp = buccal.union(lingual).union(plate).union(rest).union(bar).cut(tooth_prep)
solids = clasp.solids().vals()
main = max(solids, key=lambda s: s.Volume())
shape = cq.Workplane("XY").add(main)
TIP_Z = z_tip

part = Part(
    slug="bego-wirobond-slm-akers-clasp",
    name="SLM CoCr Akers clasp with occlusal rest and holding bar, lower first molar (BEGO Wirobond C+, Concept "
         "Laser M2 cusing; in-vitro retention and fit study)",
    catalog_id="bego-wirobond-slm-akers-clasp", material="CoCr", process="SLM (LPBF)",
    grade="B",
    grade_reason="the clasp's own numbers are stated in S1's Methods: the half-round tip 0.8 mm thick and 1.6 mm "
                 "wide, the 15 mm arm (tooth 46), the 0.5 mm undercut engaged by the tip third, the occlusal rest "
                 "seat (1.5 mm deep, 1/3 of the buccolingual and 1/4 of the mesiodistal width) and the 3 x 25 mm "
                 "holding bar parallel to the insertion path. The abutment is S1's standard 3Shape molar, not "
                 "dimensioned: it is drawn as a mean lower first molar (S2) whose surface is the clasp's inner "
                 "surface. Estimated: the 2.4 mm shoulder (the taper), the arm's height profile, the proximal "
                 "plate, the lingual arm's course and the tooth's contour between the tabulated widths.",
    sources=S, dims=d,
    plausible=["the tooth contour (ruled loft of ellipses through the S2 widths, flat occlusal surface)",
               "the buccal arm's course: from the mesiobuccal line angle at 4.2 mm, down a cosine to the 0.5 mm "
               "undercut", "the lingual reciprocal arm at constant height with the buccal arm's length and taper",
               "the proximal plate (1.0 x 4 mm) on a flat mesial guide plane",
               "the rest drawn as a rounded block filling its seat"],
    pins_down=["the arm: 15 mm long, half-round, ending 0.8 mm thick and 1.6 mm wide in a 0.5 mm undercut (S1)",
               "the rest seat: 1.5 mm deep, 3.5 x 2.75 mm on an 11 x 10.5 mm molar (S1 ratios on the S2 tooth)",
               "the 3 mm x 25 mm holding bar standing on the rest, parallel to the insertion path (S1)",
               "the build: M2 cusing Multilaser, 30 um layers, built perpendicular to the holding bar (S1)"],
    still_guessed=["the 3Shape library tooth's real contour and size", "the shoulder dimensions (taper)",
                   "whether S1's lingual arm matches the buccal one (S1 describes only the retentive arm)",
                   "the guide plate's size"],
    min_wall=v("tip_t"), min_hole=None, section_axis="x", section_at=0.0, view=(-0.9, -1.2, 0.8),
    role="The retainer of a removable partial denture on a lower first molar: the occlusal rest carries the "
         "denture's vertical load into the tooth, the flexible buccal arm springs over the height of contour into "
         "a 0.5 mm undercut to hold the denture in, and the lingual arm braces against it. S1 printed it by SLM "
         "with a holding bar for its pull-off tests and found its retention held up better over 7,200 cycles than "
         "a cast clasp's.",
    method="""
1. S1's abutment is a standard 3Shape lower first molar with a 0.5 mm undercut, a 1.5 mm deep rest seat 1/3 of the
   buccolingual and 1/4 of the mesiodistal width, and guide planes. Here it is a mean lower first molar (S2: 11.0 x
   10.5 mm, 9.0 x 9.0 mm at the cervix): a ruled loft of ellipses with its height of contour at 2.4 mm, a flat
   mesial guide plane (0.4 mm deep) and a 3.5 x 2.75 x 1.5 mm rest seat at the mesial marginal ridge.
2. The arms are round rods (cones between points with spheres at the joints) whose centerline lies on the tooth
   surface, tapering from 2.4 mm at the shoulder to S1's 1.6 mm at the tip; subtracting the tooth leaves a
   half-round arm that hugs the tooth and is 0.8 mm thick and 1.6 mm wide at the tip, as S1 states.
3. The buccal arm runs 15 mm (S1) from the mesiobuccal line angle around the buccal surface, descending from 4.2 mm
   to the height where the tooth lies 0.5 mm inside its height of contour (the undercut). The lingual arm runs
   15 mm at 3.2 mm, above the survey line.
4. A 1.0 x 4 mm proximal plate on the guide plane joins the rest and both arms, and S1's 3 mm x 25 mm holding bar
   stands on the rest, parallel to the insertion path.
""",
    section_suggestion="the clasp with a shortened holding bar (about 13 x 12 x 10 mm) at full size on the D25 "
                       "sleeve, or the whole specimen lying on the D40 plate",
    print_note="""
The whole specimen is about 13 x 12 mm across the clasp and 32 mm tall with its 25 mm holding bar. Lying with the
bar horizontal it fits the D40 plate's 35.8 mm circle within the 15 mm height; with the bar cut to 5 mm the clasp
fits upright on any FT-1 bed. S1 built it perpendicular to the holding bar, that is with the bar lying down and the
arms standing up, which keeps the arms' curved, thin inner faces off the supports. The 0.8 mm tip thickness is above
FT-1's 0.40 mm line, so the taper and the half-round section are a fair test of a real clasp. CoCr is the real
alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    print("tip height above the cervical line", round(TIP_Z, 2), "mm; solids", len(solids))
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
