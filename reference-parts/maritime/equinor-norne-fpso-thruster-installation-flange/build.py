"""Equinor Norne FPSO thruster installation (mounting) flange, about 3 m across and 3 t, printed in Larvik in steel and
Inconel (2023). Grade C: the TU press photo (credit Kongsberg Maritime) shows the unpainted flange mounted on the thruster
housing: a thick ring with a small-hole bolt row on its face, a deep cylindrical drum and two lifting/pivot ears with
large eyes at the bottom. The scale (about 4.8 mm/px) is the stated 3 m diameter against the ring's 624 px vertical
extent; the flange thickness is solved from the stated 3 t. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish, volume_mm3  # noqa: E402

S = [
    Source("S1", "3D printing and metal additive manufacturing (AM)", "Equinor", "n.d. (read 2026-12)",
           "https://www.equinor.com/energy/3d-printing", "copyrighted, cited only",
           "flange used when installing a thruster on the Norne ship; about 3 m diameter and 3 t; printed in Larvik; steel and "
           "Inconel; lead time 40 -> 10 weeks; Equinor, Welmax, DNV and Kongsberg Maritime"),
    Source("S2", "3D-printing (Norwegian version)", "Equinor", "n.d. (read 2026-12)", "https://www.equinor.com/no/energi/3d-printing",
           "copyrighted, cited only", "same figures in Norwegian: a flange used when installing a side thruster ('sidepropell')"),
    Source("S3", "Printet tre tonn stor reservedel ferdig på ti uker", "Teknisk Ukeblad (tu.no)", "2023-02-22",
           "https://www.tu.no/artikler/printet-tre-tonn-stor-reservedel-ferdig-pa-ti-uker/526709", "copyrighted, cited only",
           "teaser: a converted concrete printer saved Equinor 30 weeks on a new mounting flange ('monteringsflens') for a thruster on "
           "Norne; its lead photo (credit Kongsberg Maritime, 1200 x 683 px) shows the unpainted flange on the red thruster "
           "housing, a man in a hi-vis jacket beside it: the ring with a row of small holes, a deep drum, two pivot ears"),
]
RHO = 7.85e-6  # kg/mm3, steel
# Photo readings (S3 lead photo, 1200 x 683 px; the flange's top is cropped by the frame). The ring's outer edge is
# 624 px tall (top, off the frame, extrapolated from the right-hand extreme at y about 180 and the bottom at y about 492)
# and is 3,000 mm (S1), so the scale is about 4.8 mm/px. The man beside it (about 420 px from crown to the frame bottom,
# knees hidden) agrees to about 15 % at 4.3-4.8 mm/px but is only a check, not the scale. The ring is seen about 45
# degrees off its axis, about a vertical axis, so lengths along the horizontal are foreshortened by about 0.7.
d = {
    "od": Dim(3000.0, "S1 (stated: approximately three meters in diameter); scale reference of the photo: the ring's outer edge "
                      "is 624 px tall = 3,000 mm, so 4.8 mm/px (+-15 %)", "+-150 mm"),
    "mass": Dim(3000.0, "S1 (stated: 'weighing three tonnes')", "+-10 %", unit="kg",
                note="the flange thickness is solved so the steel solid weighs this"),
    "rim_w": Dim(160.0, "S3 photo: the flat face between the drum and the outer edge at the bottom is about 33 px wide "
                        "(vertical, little foreshortening) at 4.8 mm/px", "+-45 mm"),
    "drum_wall": Dim(45.0, "est.: the drum's edge is thin in the photo (about 9 px at 4.8 mm/px, about 45 mm)", "+-20 mm"),
    "neck_len": Dim(300.0, "S3 photo: the drum's visible depth is about 45 px along the horizontal at 4.8 mm/px, divided "
                           "by sin 45 deg for the view angle", "+-100 mm"),
    "bc_off": Dim(80.0, "S3 photo: the hole row sits at about the middle of the flat face (80 mm in from the outer edge)", "+-25 mm"),
    "n_bolts": Dim(64, "S3 photo: 5 holes at about 20 px spacing along the bottom, 100 mm foreshortened by about 0.7 gives "
                       "about 140 mm pitch on a 2,840 mm circle; the full circle is not in frame", "+-16", unit="holes"),
    "hole_d": Dim(26.0, "S3 photo: the holes are about 5 px across at 4.8 mm/px (M24 clearance)", "+-8 mm"),
    "ear_ang": Dim(20.0, "S3 photo: two ears at the bottom, one each side of the vertical, about 20 deg off it (the two eyes "
                         "are 171 px apart horizontally on a ring 624 px tall)", "+-8 deg", unit="deg"),
    "ear_r": Dim(1620.0, "S3 photo: the right eye's center is about 350 px from the ring's center, 4.8 mm/px (the left eye reads "
                         "about 300 px; perspective)", "+-120 mm"),
    "eye_d": Dim(260.0, "S3 photo: the right ear's boss is about 55 px across at 4.8 mm/px", "+-50 mm"),
    "eye_bore": Dim(70.0, "S3 photo: the bore is about 14 px across at 4.8 mm/px", "+-20 mm"),
    "ear_w": Dim(440.0, "S3 photo: the ear's neck where it leaves the ring is about 90 px wide", "+-100 mm"),
    "t": Dim(0.0, "S1 mass: flange thickness solved so the solid weighs 3 t with the drum and ears", "+-30 %",
             note="filled in at build time"),
}
v = lambda k: float(d[k].value)
R = v("od") / 2
r_drum = R - v("rim_w")                     # outer radius of the drum
r_in = r_drum - v("drum_wall")              # bore
n = int(v("n_bolts"))
ang = math.radians(v("ear_ang"))
# lugs: web (trapezoid) from the ring out to the eye boss, in the flange plane, with the eye's axis along the ring axis
def ear_poly(a_deg):
    r0, r1 = R - 120.0, v("ear_r")
    w0, w1 = v("ear_w") / 2, v("eye_d") / 2
    pts = [(r0, -w0), (r1, -w1), (r1, w1), (r0, w0)]
    return cq.Workplane("XY").polyline(pts).close()
def ears(t):
    out = None
    for sgn in (-1, 1):
        a = -90.0 + sgn * v("ear_ang")        # bottom of the ring = -90 deg
        e = ear_poly(a).extrude(t)
        e = e.union(cq.Workplane("XY").center(v("ear_r"), 0).circle(v("eye_d") / 2).extrude(t))
        e = e.rotate((0, 0, 0), (0, 0, 1), a)
        out = e if out is None else out.union(e)
    return out
def eyes(t):
    out = None
    for sgn in (-1, 1):
        a = -90.0 + sgn * v("ear_ang")
        c = cq.Workplane("XY").workplane(offset=-1).center(v("ear_r"), 0).circle(v("eye_bore") / 2).extrude(t + 2)
        c = c.rotate((0, 0, 0), (0, 0, 1), a)
        out = c if out is None else out.union(c)
    return out
def build(t):
    fl = cq.Workplane("XY").circle(R).circle(r_in).extrude(t)
    dr = cq.Workplane("XY").workplane(offset=t - 0.5).circle(r_drum).circle(r_in).extrude(v("neck_len") + 0.5)
    s = fl.union(dr).union(ears(t))
    s = s.cut(eyes(t))
    s = s.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(R - v("bc_off"), 0, 360, n)
              .circle(v("hole_d") / 2).extrude(t + 2))
    return s
# solve t so the solid weighs 3 t: the volume is linear in t, so one secant step from two builds is exact
v1, v2 = volume_mm3(build(100.0)), volume_mm3(build(200.0))
t = round(100.0 + (v("mass") / RHO - v1) / (v2 - v1) * 100.0, 1)
d["t"].value = t
s = build(t)
SHAPE = s

part = Part(
    slug="equinor-norne-fpso-thruster-installation-flange", sources=S, dims=d,
    name="Equinor Norne FPSO thruster installation flange, about 3 m and 3 t (printed in Larvik, steel and Inconel)",
    catalog_id="equinor-norne-fpso-thruster-installation-flange",
    material="HSLA steel",
    process="large-scale arc DED (process not stated; S3 mentions a converted concrete printer), machined",
    grade="C",
    grade_reason="the ring, drum, hole row and two eyed ears are scaled from the press photo (S3) at about 4.8 mm/px, taken from the "
                 "stated 3 m diameter (S1) against the ring's 624 px height (+-15 % overall; the top of the ring is out of "
                 "frame, so it is extrapolated); the hole count, the drum's depth (view angle) and the flange thickness (solved "
                 "from the stated 3 t) are estimates.",
    plausible=["a ring flange with a thin cylindrical drum on one face (S3 photo), 64 M24 holes on a circle 80 mm in from the edge",
               "the flange thickness (solved from the stated 3 t; the photo shows only its face)",
               "Inconel drawn nowhere: it is probably a corrosion-resistant overlay on the sealing faces (not stated)"],
    pins_down=["about 3 m in diameter and 3 t, steel and Inconel, printed in Larvik in 10 weeks instead of a 40-week "
               "conventional lead time (S1, S2)", "mounting flange for a side thruster on the Norne FPSO, changed together with the thruster (S1, S3)",
               "a flat ring face about 160 mm wide with a row of small holes, a drum about 300 mm deep, and two eyed ears at the bottom, "
               "unpainted and mounted on the thruster housing (S3 photo)"],
    still_guessed=["flange thickness (from the mass)", "hole count (the full circle is not in frame)", "the drum's wall and depth (oblique view)",
                   "where the Inconel is", "that the unpainted ring is the printed part (the caption names the spare part, not the ring)"],
    min_wall=45.0, min_hole=26.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Mounting flange that seats a replacement side (tunnel) thruster on the Norne FPSO; replaced together with the "
         "thruster. Equinor calls it the largest steel object printed in its industry.",
    method="Grade C. S1 gives about 3 m diameter and about 3 t. S3's lead photo (1200 x 683 px) shows the unpainted flange on the "
           "thruster housing. Its outer edge is 624 px tall (extrapolated: the top is cropped), which with 3,000 mm is 4.8 mm/px; "
           "the flat face is about 33 px (160 mm), the hole row of about 5 px (26 mm) holes at about 20 px pitch, the drum about 45 px deep "
           "(300 mm after the 45 degree view) and the two eyed ears (boss 55 px, 260 mm; bore 14 px, 70 mm) are scaled from it. "
           "The flange thickness that makes the steel solid weigh 3 t is solved in `build.py` (see `t` in part.yaml).",
    section_suggestion="a full-size 11 mm slice across the flange land with two bolt holes (about 108 x 47 mm) fits T3; the whole ring only at 0.015x",
    notes="The scale rests on the stated 3 m and an extrapolated ring height; a man beside it agrees to about 15 % (only a check). S3's teaser says a converted concrete printer was used (body text paywalled); Welmax as the printing partner is "
          "inferred from S1's list of collaborators.",
    print_note="On FT-1 the useful print is a full-size coupon from the flange face (11 mm slab with one or two 26 mm bolt "
               "holes, trimmed to T3), or a steel-on-Inconel bimetal coupon if the Inconel turns out to be an overlay; the "
               "whole ring is only a 0.015x model.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.2)
