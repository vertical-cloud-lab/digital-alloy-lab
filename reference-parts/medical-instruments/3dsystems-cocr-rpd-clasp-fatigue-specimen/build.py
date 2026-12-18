"""Laser-sintered CoCr half-round dumbbell clasp-arm fatigue specimen (3D Systems ProX, Sint-Tech ST2724G), from the
cantilever fatigue study of removable partial denture clasps (Clin Exp Dent Res, CC BY 4.0).
Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). S1's Fig. 1 is a
dimensioned drawing of the specimen: 5 mm round grips, 15 mm from the end to the gauge, a 10 mm gauge of half-round
section 2 mm wide and 1.25 mm tall. The second grip's length is scaled from the same drawing and the transitions'
shape is estimated: grade B. (Fig. 1 was read from the PMC open-access copy, PMC9760146; it is not reproduced here.)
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
    Source("S1", "Fatigue behavior of removable partial denture cast and laser-sintered cobalt-chromium (CoCr) and "
           "polyetheretherketone (PEEK) clasp materials", "Clin Exp Dent Res 8(6):1496-1504, DOI 10.1002/cre2.645 "
           "(PMC9760146)", "2022-08-08",
           "https://doi.org/10.1002/cre2.645", "CC BY 4.0 (read from the PMC open-access copy; no figure reproduced)",
           "Fig. 1 ('Shape and dimensions of dumbbell test specimens'): 5 mm grip diameter, 15 mm from the grip's end, "
           "10 mm gauge length, half-round gauge section 2 mm wide and 1.25 mm tall. Methods: dumbbell 'according to "
           "the dimension outlined in ISO 1143:2021', center part half-round, 1.25 mm cross-sectional dimension; 3D "
           "Systems ProX direct metal printer, Sint-Tech ST2724G CoCr powder; one end clamped in a cantilever jig, "
           "the other deflected 0.25, 0.50 or 0.75 mm for up to 30,000 cycles"),
]
d = {
    "center_w": Dim(2.0, "S1 fig. 1 (dimensioned): half-round gauge section 2 mm wide (flat side)", "+-0.05 mm"),
    "center_h": Dim(1.25, "S1 fig. 1 (dimensioned) and Methods: half-round section 1.25 mm tall", "+-0.05 mm"),
    "center_len": Dim(10.0, "S1 fig. 1 (dimensioned): 10 mm gauge length", "+-0.5 mm"),
    "grip_dia": Dim(5.0, "S1 fig. 1 (dimensioned): 5 mm round grip", "+-0.1 mm"),
    "grip_a_to_gauge": Dim(15.0, "S1 fig. 1 (dimensioned): 15 mm from the first grip's end to the gauge (read as "
                                 "grip plus transition; the drawing's arrow is schematic)", "+-1.5 mm"),
    "transition": Dim(3.0, "est.: length of each transition from the round grip to the half-round gauge (S1 fig. 1 "
                           "shows short smooth tapers, about a fifth of the 15 mm span)", "+-1.5 mm"),
    "grip_b_len": Dim(8.0, "S1 fig. 1 (scaled from the 10 mm gauge arrow): the second grip is about 8 mm long",
                      "+-3 mm"),
    "deflection": Dim(0.75, "S1 (stated): largest test deflection, 0.75 mm (the most typical undercut depth); "
                            "load case only, not drawn", "exact"),
}
v = lambda k: float(d[k].value)
w, h = v("center_w"), v("center_h")
Lc, T, R = v("center_len"), v("transition"), v("grip_dia") / 2
La = v("grip_a_to_gauge") - T
Lb = v("grip_b_len")

# Section points (y, z), same count and order on the grip circle and on the half-round so the lofts match point for
# point: the round underside (angles pi..2pi) and then the flat top. The half-round is a half-ellipse (2 mm wide,
# 1.25 mm tall), its bounding box centered on the grip axis; flat side up as in S1 fig. 1.
N_ARC, N_FLAT = 40, 8
arc_t = [math.pi + math.pi * i / (N_ARC - 1) for i in range(N_ARC)]
flat_t = [math.pi * j / (N_FLAT + 1) for j in range(1, N_FLAT + 1)]
D_pts = [(w / 2 * math.cos(t), h / 2 + h * math.sin(t)) for t in arc_t] + \
        [(w / 2 * math.cos(t), h / 2) for t in flat_t]
C_pts = [(R * math.cos(t), R * math.sin(t)) for t in arc_t] + [(R * math.cos(t), R * math.sin(t)) for t in flat_t]


def section(x, pts):
    return cq.Workplane("YZ").workplane(offset=x).polyline(pts).close()


# axis along x
x1 = La             # end of grip A
x2 = x1 + T         # start of gauge
x3 = x2 + Lc        # end of gauge
x4 = x3 + T         # start of grip B
grip_a = cq.Workplane("YZ").polyline(C_pts).close().extrude(La)
tr1 = section(x1, C_pts).workplane(offset=T).polyline(D_pts).close().loft(ruled=True)
center = section(x2, D_pts).extrude(Lc)
tr2 = section(x3, D_pts).workplane(offset=T).polyline(C_pts).close().loft(ruled=True)
grip_b = section(x4, C_pts).extrude(Lb)
shape = grip_a.union(tr1).union(center).union(tr2).union(grip_b)
sols = shape.solids().vals()
assert len(sols) == 1, f"{len(sols)} solids"
total = x4 + Lb

part = Part(
    slug="3dsystems-cocr-rpd-clasp-fatigue-specimen",
    name="Laser-sintered CoCr half-round dumbbell clasp-arm fatigue specimen (3D Systems ProX, Sint-Tech ST2724G)",
    catalog_id="3dsystems-cocr-rpd-clasp-fatigue-specimen", material="CoCr", process="LPBF (DMP)",
    grade="B",
    grade_reason="S1's Fig. 1 is a dimensioned drawing: 5 mm round grips, 15 mm from the grip's end to the gauge, a "
                 "10 mm gauge and a half-round gauge section 2 mm wide and 1.25 mm tall. Only the second grip's "
                 "length (scaled from the same drawing) and the transitions' shape are estimated: B.",
    sources=S, dims=d,
    plausible=["straight (ruled) 3 mm transitions from the round grip to the half-round gauge",
               "the half-round drawn as a half-ellipse with its bounding box centered on the grip axis"],
    pins_down=["5 mm round grips, 15 mm to the gauge, a 10 mm gauge (S1 fig. 1)",
               "a uniform half-round gauge section 2 mm wide and 1.25 mm tall (S1 fig. 1 and Methods)",
               "CoCr by DMP on a 3D Systems ProX (S1)"],
    still_guessed=["the second grip's length (scaled, about 8 mm)", "the transitions' profile and length",
                   "where the half-round sits relative to the grip axis", "build orientation (not stated)"],
    min_wall=h, min_hole=None, section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="A test specimen standing in for an RPD clasp arm: S1 clamped one grip in a cantilever jig and deflected the "
         "other 0.25 to 0.75 mm for up to 30,000 cycles to compare laser-sintered CoCr, cast CoCr and milled PEEK. "
         "Laser-sintered CoCr lasted as long as cast CoCr at 0.75 mm.",
    method="""
1. S1's Fig. 1 dimensions the specimen: 5 mm round grips, 15 mm from the first grip's end to the gauge, a 10 mm
   gauge, and a half-round gauge section 2 mm wide and 1.25 mm tall (the Methods also give the 1.25 mm).
2. The 15 mm is read as a 12 mm grip plus a 3 mm transition; the second grip is scaled from the drawing (about
   8 mm) with the same 3 mm transition, so the specimen is about 36 mm long.
3. The half-round is a half-ellipse, flat side up as drawn; the transitions are ruled lofts point for point from the
   grip circle to the half-round.
""",
    section_suggestion="the whole specimen at full size, lying down on the T3 plate or across the D40 plate",
    print_note="""
The specimen is about 36 mm long and 5 mm across, so it prints whole lying down on the T3 plate or across the D40
plate (5 mm tall). The 1.25 mm half-round gauge is well above FT-1's wall limit, so the print tests a slender
cantilever's straightness and surface rather than resolution; a set of them is a ready fatigue-coupon batch. CoCr
is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.005, angtol=0.1)
