"""Jaw ("gripper 1") of the SLM-printed 2-DOF laparoscopic gripper designed for mass finishing (TU Delft MSc thesis,
Bruins 2021). The thesis was read in full; its Appendix E has dimensioned drawings of every part (5:1, mm). This model
follows the drawing of gripper 1 with the gear and cable-guide drawings it calls up (gear type 2, cable guide C):
  front view: 5.00 wide head, 20.33 from the gear center to the jaw tip, an R4.50 arc on the outer side of the head,
  sawtooth teeth at 1.00 pitch and 0.50 deep starting 4.18 below the gear center, and an 8.00 x 5.00 ellipse at the tip;
  side view: 5.00 thick jaw, a 1.70 head plate (0.40 cable-guide layer + 1.30 gear layer) set 0.80 in from one face,
  45 deg steps 13.65 and 17.14 from the tip;
  gear type 2: r = 3.675 - 0.3 cos(12 t), helically turned 30 deg over the 1.3 mm gear width;
  cable guide C: an egg 3.02 above and 1.20 + R1.85 below the gear center, sides R3.39.
The egg and the wall of the cable channel under it were traced from the drawing at 167 px/mm (they are dimensioned
by radii whose centers the drawing does not locate). The drawings are cited, not reproduced (no license stated).
Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Designing for Post-Processing: A Case Study of a 3D Printed Surgical Instrument", "Bruins M, TU Delft MSc thesis",
           "2021-02-11", "https://resolver.tudelft.nl/uuid:7c2e5cc4-abf4-425e-98fa-f4ca5490529c",
           "TU Delft repository, no license stated; cited only, drawings not reproduced",
           "read in full: requirements (5 mm trocar, cable actuation, fully SLM printable), the sinusoidal helical gear, the "
           "0.4 mm cable paths with a 0.2 mm inside radius, mass finishing, SS 316L on an EOS M280 (test pieces), and the "
           "Appendix E drawings of gripper 1, gear type 2 and cable guide C (PDF pp. 70-82)"),
]
d = {
    "width": Dim(5.00, "S1 drawing 'gripper 1', front view (dimensioned): head width; R1 limits the tip to a 5 mm trocar", "exact"),
    "thick": Dim(5.00, "S1 drawing 'gripper 1', side view (dimensioned): jaw thickness", "exact"),
    "tip_from_gear": Dim(20.33, "S1 drawing 'gripper 1' (dimensioned): gear center to jaw tip", "exact"),
    "teeth_start": Dim(4.18, "S1 drawing 'gripper 1' (dimensioned): gear center to the top of the toothed face", "exact"),
    "first_root": Dim(4.75, "S1 drawing 'gripper 1' (dimensioned): gear center to the first tooth", "exact"),
    "tooth_pitch": Dim(1.00, "S1 drawing 'gripper 1' (dimensioned)", "exact"),
    "tooth_depth": Dim(0.50, "S1 drawing 'gripper 1' (dimensioned); placed across the jaw center line (traced)", "exact"),
    "tip_ellipse": Dim("8.00 x 5.00", "S1 drawing 'gripper 1' (dimensioned 8.00; the 5.00 width is the head width)", "exact"),
    "head_arc_r": Dim(4.50, "S1 drawing 'gripper 1' (dimensioned R4.50); its center, about (1.26, 0.13) mm from the gear "
                            "center, is read from the leader and the arc's ends", "R exact, center +-0.05 mm"),
    "plate": Dim(1.70, "S1 drawing 'gripper 1', side view (dimensioned): head plate = 0.40 cable layer + 1.30 gear layer", "exact"),
    "plate_inset": Dim(0.80, "S1 drawing 'gripper 1', side view (dimensioned): plate face to jaw face", "exact"),
    "cable_layer": Dim(0.40, "S1 drawing 'gripper 1' side view and drawing 'cable guide C' (dimensioned 0.40); text: each "
                             "cable path is 0.4 mm wide with a 0.2 mm inside radius", "exact"),
    "step_1": Dim(13.65, "S1 drawing 'gripper 1', side view (dimensioned): 45 deg step on the cable-layer side, from the tip", "exact"),
    "step_2": Dim(17.14, "S1 drawing 'gripper 1', side view (dimensioned): 45 deg step on the far side, from the tip", "exact"),
    "gear": Dim("r = 3.675 - 0.3 cos(12t)", "S1 drawing 'gear types' (equation given): type 2, 12 waves on a 7.35 mm circle, "
                                            "0.3 mm amplitude, turned 30 deg over the 1.3 mm width", "exact"),
    "egg": Dim("3.02 / 1.20 / R1.85 / R3.39", "S1 drawing 'cable guide C' (dimensioned); outline traced from the drawing "
                                              "(top 2.99, sides +-2.08, bottom -3.00 from the gear center)", "+-0.03 mm"),
    "channel_wall": Dim(0.40, "S1 drawing 'cable guide C' (dimensioned 0.40): channel under the egg; the wall traced from the "
                              "drawing, meeting the head sides 1.68 below the gear center", "+-0.05 mm"),
    "finish_loss": Dim(0.05, "S1 abstract and ch. 6: mass finishing left surfaces 0.05-0.1 mm under size; not applied (model is "
                             "the drawing)", "0.05-0.1 mm"),
}
v = lambda k: float(d[k].value)
W, T, L = v("width"), v("thick"), v("tip_from_gear")
HW = W / 2
# model frame: x across the head (front view), y along the jaw (gear center at 0, tip at -20.33), z through the thickness
# (z = 5 is the face whose 45 deg step is 13.65 from the tip; the cable layer faces that way)
Z_PLATE0 = v("plate_inset")              # 0.80: back face of the gear layer
Z_GEAR1 = Z_PLATE0 + 1.30                # 2.10: gear layer / cable layer interface
Z_PLATE1 = Z_PLATE0 + v("plate")         # 2.50: front face of the cable layer = jaw mid-plane
Y_STEP1, Y_STEP2 = -L + v("step_1"), -L + v("step_2")  # -6.68, -3.19

# --- front outline of everything below the gear center (head sides, R4.5 arc, teeth, tip ellipse) ---
ACX, ACY, AR = 1.26, 0.13, v("head_arc_r")
y_a0 = ACY - math.sqrt(AR ** 2 - (-HW - ACX) ** 2)          # where the arc meets the head side (-2.34)
y_t = -v("teeth_start")                                     # -4.18
x_a1 = ACX - math.sqrt(AR ** 2 - (y_t + 0.04 - ACY) ** 2)   # arc end at the top of the teeth (about -0.16)
mid = math.atan2(y_a0 - ACY, -HW - ACX) / 2 + math.atan2(y_t + 0.04 - ACY, x_a1 - ACX) / 2
p_mid = (ACX + AR * math.cos(mid), ACY + AR * math.sin(mid))
td, tp = v("tooth_depth"), v("tooth_pitch")
zig = []
y = y_t - 0.05                                               # first tip just under the 4.18 line, first root at 4.75 - 0.02
k = 0
while y > -L + 0.15:
    zig.append((-td / 2 if k % 2 == 0 else td / 2, y))
    y -= tp / 2
    k += 1
if zig[-1][0] > 0:
    zig.pop()
a, b = 2.5, 4.0                                              # tip ellipse semi-axes (5.00 x 8.00), center (0, -L + 4)
ell_c = -L + b
ell_pts = [(a * math.cos(math.radians(t)), ell_c + b * math.sin(math.radians(t))) for t in range(-80, 1, 10)]
front = (cq.Workplane("XY").moveTo(-HW, 0.0).lineTo(-HW, y_a0).threePointArc(p_mid, (x_a1, y_t + 0.04))
         .polyline([(x_a1, y_t + 0.04)] + zig, includeCurrent=False))
front = front.lineTo(0.0, -L).spline(ell_pts, tangents=[(1, 0), (0, 1)], includeCurrent=True).lineTo(HW, 0.0).close()
body = front.extrude(T)
# --- side profile (z, y), cut across x ---
side_pts = [(0.0, -L - 0.1), (T, -L - 0.1), (T, Y_STEP1), (Z_PLATE1, y_t), (Z_PLATE1, 4.6), (Z_PLATE0, 4.6),
            (Z_PLATE0, Y_STEP2 + 0.8), (0.0, Y_STEP2)]
side = cq.Workplane("YZ").polyline([(yy, zz) for zz, yy in side_pts]).close().extrude(3.5, both=True)
body = body.intersect(side)
# --- gear layer: type-2 sinusoidal gear, turned 30 deg over 1.3 mm; the visible face (z = 2.10) is the drawing's profile ---
TW = 30.0
gear_pts = []
for i in range(360):
    t = math.radians(i) - math.radians(TW)                  # start the twist 30 deg back so it ends on the drawn profile
    r = 3.675 - 0.3 * math.cos(12 * (t + math.radians(TW)))
    gear_pts.append((r * math.cos(t), r * math.sin(t)))
gear = (cq.Workplane("XY").workplane(offset=Z_PLATE0).spline(gear_pts, periodic=True).close()
        .twistExtrude(Z_GEAR1 - Z_PLATE0, TW))
gear = gear.intersect(cq.Workplane("XY").box(W, 4.5, Z_GEAR1 - Z_PLATE0, centered=(True, False, False))
                      .translate((0, 0, Z_PLATE0)))
body = body.union(gear)
# --- cable layer: the egg-shaped guide stands on the gear layer; around its top the layer is open, and under it a 0.4 mm
#     channel separates it from the rest of the head ---
egg_r = [(0.0, 2.99), (0.328, 2.819), (0.622, 2.627), (0.881, 2.412), (1.11, 2.192), (1.306, 1.962), (1.477, 1.732),
         (1.617, 1.495), (1.742, 1.266), (1.845, 1.04), (1.916, 0.806), (1.981, 0.582), (2.028, 0.359), (2.058, 0.137),
         (2.077, -0.082), (2.08, -0.3), (2.073, -0.518), (2.054, -0.737), (2.016, -0.955), (1.959, -1.172), (1.891, -1.392),
         (1.809, -1.614), (1.71, -1.84), (1.588, -2.063), (1.443, -2.286), (1.264, -2.489), (1.053, -2.664), (0.815, -2.807),
         (0.556, -2.914), (0.282, -2.981), (0.0, -3.0)]
egg_l = [(-x, yy) for x, yy in reversed(egg_r)]
egg = (cq.Workplane("XY").workplane(offset=Z_GEAR1).moveTo(*egg_r[0]).spline(egg_r[1:], includeCurrent=True)
       .spline(egg_l[1:], includeCurrent=True).close())
wall_half = [(0.0, -3.464), (0.2, -3.457), (0.4, -3.428), (0.6, -3.384), (0.8, -3.32), (1.0, -3.236), (1.2, -3.121),
             (1.4, -2.984), (1.6, -2.804), (1.8, -2.579), (2.0, -2.288), (2.2, -2.024), (2.4, -1.796), (2.6, -1.564)]
wall = [(-x, yy) for x, yy in reversed(wall_half[1:])] + wall_half
open_reg = (cq.Workplane("XY").workplane(offset=Z_GEAR1).moveTo(*wall[0]).spline(wall[1:], includeCurrent=True)
            .lineTo(2.6, 4.6).lineTo(-2.6, 4.6).close().extrude(Z_PLATE1 - Z_GEAR1 + 0.3))
body = body.cut(open_reg).union(egg.extrude(Z_PLATE1 - Z_GEAR1))
solid = body.val()
assert solid.isValid(), "invalid solid"
assert len(body.solids().vals()) == 1, "expected one solid"
# lay the jaw along x (the render puts z up), tip toward -x
shape = body.rotate((0, 0, 0), (0, 0, 1), -90)

part = Part(
    slug="tudelft-bite-printed-2dof-laparoscopic-gripper",
    name="Jaw (gripper 1) of an SLM 2-DOF laparoscopic gripper with a sinusoidal helical gear and an open cable guide, "
         "5 mm (TU Delft thesis on designing for mass finishing)",
    catalog_id="tudelft-bite-printed-2dof-laparoscopic-gripper", material="316L stainless steel",
    process="SLM (LPBF), then centrifugal disc mass finishing", grade="B",
    grade_reason="The thesis' Appendix E has a dimensioned drawing of this jaw (gripper 1) and of the gear and cable guide it "
                 "uses, and the model follows those dimensions. The egg-shaped cable guide, the channel wall under it and the "
                 "center of the R4.50 arc are dimensioned by radii without located centers, so they were traced from the "
                 "drawing (+-0.05 mm). The 0.2 mm inside radius of the cable path and edge breaks are left out. It is one of the "
                 "instrument's printed parts; the centre bodies, shaft and handle are not modeled.",
    sources=S, dims=d,
    plausible=["the hand of the 30 deg gear helix (the drawing gives the angle; the twist direction here was not checked)",
               "the traced egg and channel outlines between the dimensioned radii"],
    pins_down=["5.00 x 5.00 section and 20.33 mm from the gear center to the tip (S1 drawing)",
               "the 1.70 mm head plate: a 0.40 mm cable layer and a 1.30 mm helical gear layer, 0.80 mm in from one face",
               "teeth 1.00 pitch, 0.50 deep from 4.18 mm below the gear center; an 8.00 x 5.00 elliptical tip",
               "45 deg steps 13.65 and 17.14 mm from the tip",
               "gear type 2: r = 3.675 - 0.3 cos(12t), 30 deg helix over 1.3 mm",
               "316L stainless steel, printed by SLM and mass finished (S1)"],
    still_guessed=["the 0.2 mm inside radius of the cable path (left out)", "the helix hand",
                   "the as-finished size: mass finishing took surfaces 0.05-0.1 mm under the drawing"],
    min_wall=0.4, min_hole=0.4, section_axis="z", section_at=2.3, view=(0.6, -1.0, 1.1),
    role="The jaw of a 5 mm laparoscopic grasper with two steering degrees of freedom, actuated by cables. The jaw rolls on its "
         "partner through a sinusoidal helical gear (chosen over involute teeth because the polishing media can reach it), and "
         "its cable wraps an open, egg-shaped guide on the outside of the part so that centrifugal disc finishing can polish "
         "every surface the cable or the other parts touch. The whole instrument was meant to need only SLM, support removal, "
         "heat treatment and mass finishing.",
    method="""
1. The jaw's drawing (S1 Appendix E, 'gripper 1', 5:1) gives the outline: a 5.00 wide head on the gear center, an R4.50 arc on
   the outer side, sawtooth teeth (1.00 pitch, 0.50 deep) from 4.18 below the gear center, and an 8.00 x 5.00 ellipse at the
   tip, 20.33 from the gear center. That outline is extruded 5.00 and cut by the side view: the 1.70 head plate set 0.80 in
   from one face, and 45 deg steps 13.65 and 17.14 from the tip.
2. The gear layer (1.30 mm) is the type-2 curve r = 3.675 - 0.3 cos(12t) from the 'gear types' drawing, twist-extruded 30 deg
   so that its face toward the cable layer matches the drawn profile, and kept above the gear center and inside the 5.00 width.
3. The cable layer (0.40 mm) keeps only the egg-shaped guide ('cable guide C': 3.02 above, 1.20 + R1.85 below the gear center,
   sides R3.39) and the head below a 0.40 mm channel under the egg. Both outlines were traced from the 900 dpi page at
   167 px/mm and checked against the stated radii (bottom 3.00 vs 1.20 + 1.85 = 3.05; top 2.99 vs 3.02).
4. Nothing is offset for finishing: the model is the drawing, and the thesis reports surfaces 0.05-0.1 mm under size after
   mass finishing.
""",
    section_suggestion="the whole jaw at full size (about 24.3 x 5.0 x 5.0 mm) lying on its side on T3 or D40",
    print_note="""
The jaw is about 24.3 x 5.0 x 5.0 mm, so it fits every FT-1 bed lying down. It tests the 5 mm instrument class: the 0.4 mm cable
layer, the 0.3 mm gear waves and the 0.5 mm teeth sit at FT-1's feature limit. The thesis printed its jaws 20 or 60 deg to the
plate and saw a 0.5 mm plate curl from thermal stress, so compare a flat and a tilted piece.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.005, angtol=0.1)
