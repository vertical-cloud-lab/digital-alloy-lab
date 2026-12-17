"""Lightweight hollow trial femoral stem (hip arthroplasty sizing trial), 18 mm size, binder-jet 17-4PH, from Candidori et
al. 2025 (Politecnico di Milano). Reconstruction for digital-alloy-lab issue 580. The 18 mm diameter, 2 mm wall, three
internal ribs, rounded distal tip with three powder-escape openings and a proximal manipulator interface are stated in
the text; the length and the interface shape are estimated (two lengths were printed, neither is given).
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
    Source("S1", "Manufacturing of surgical instruments by Binder Jetting 3D printing: a feasibility study "
           "(Prog Addit Manuf)", "Candidori S, Cocchi L, Mariani M, Bestetti M, Vigano R, Graziosi S, Lecis N "
           "(Politecnico di Milano)", "2025", "https://doi.org/10.1007/s40964-025-01259-2", "copyrighted, cited only",
           "Table 1 and the Trial femoral stem section: 18 mm diameter of a 13-24 mm range, body hollowed to 2 mm (Table 1 "
           "says 3 mm), three internal ribs, rounded distal tip with three openings, proximal interface for the "
           "manipulator, about 43 % lighter than the original (longest sample), printed horizontally"),
]
d = {
    "od": Dim(18.0, "S1 Table 1 and text (stated)", "+-0.1 mm"),
    "wall": Dim(2.0, "S1 text (stated: hollowed to 2 mm; Table 1 says 3 mm, the text is used)", "+-0.5 mm"),
    "rib_t": Dim(1.5, "est.: internal rib thickness (not stated; ribs only support the sinter)", "+-0.5 mm"),
    "rib_n": Dim(3, "S1 (stated): three internal ribs", "", unit="count"),
    "tip_open_dia": Dim(4.0, "est.: three powder-escape openings in the distal dome (not dimensioned)", "+-1 mm"),
    "body_len": Dim(105.0, "est.: distal body length; a size-18 trial stem is about 130 mm overall (two lengths printed, "
                           "neither given)", "+-20 mm"),
    "neck_dia": Dim(14.0, "est.: proximal manipulator boss diameter", "+-3 mm"),
    "neck_len": Dim(20.0, "est.: proximal interface length", "+-5 mm"),
    "slot_w": Dim(6.0, "est.: manipulator slot width in the proximal interface", "+-2 mm"),
}
v = lambda k: float(d[k].value)
R, w, L = v("od") / 2, v("wall"), v("body_len")

# stem along +x, lying on its side (printed horizontally): axis at height R
body = cq.Workplane("YZ").circle(R).extrude(L)  # x = 0 .. L (proximal end at x = L)
tip = cq.Workplane("XY").sphere(R).translate((0, 0, 0))  # hemispherical distal dome centered at x = 0
solid = body.union(tip)
cavity = cq.Workplane("YZ").circle(R - w).extrude(L + 0.01)
cavity = cavity.union(cq.Workplane("XY").sphere(R - w))
cavity = cavity.cut(cq.Workplane("XY").box(10, 4 * R, 4 * R, centered=(False, True, True)).translate((L - 0.0, 0, 0)))
solid = solid.cut(cavity)
# three ribs, 120 deg apart, running along the cavity, reaching the axis (a three-wing web), stopping 8 mm short of the ends
rl = L - 8.0 - R
rib = cq.Workplane("XY").box(rl, v("rib_t"), R - w + 0.2, centered=(False, True, False)).translate((R * 0.6, 0, 0))
for i in range(int(v("rib_n"))):
    solid = solid.union(rib.rotate((0, 0, 0), (1, 0, 0), 90 + 120 * i))
# distal dome: three 4 mm powder-escape openings, 120 deg apart, 50 deg from the axis
for i in range(3):
    hole = cq.Workplane("YZ").circle(v("tip_open_dia") / 2).extrude(-(R + 1))
    hole = hole.rotate((0, 0, 0), (0, 0, 1), 0)
    hole = hole.rotate((0, 0, 0), (0, 1, 0), -50).rotate((0, 0, 0), (1, 0, 0), 60 + 120 * i)
    solid = solid.cut(hole)
# proximal interface: a solid neck boss with a transverse slot, ending the hollow body with a closed cap (est.)
cap = cq.Workplane("YZ").workplane(offset=L - 3.0).circle(R).extrude(3.0)
neck = cq.Workplane("YZ").workplane(offset=L).circle(v("neck_dia") / 2).extrude(v("neck_len"))
slot = cq.Workplane("XY").box(10.0, v("slot_w"), 2 * R, centered=(False, True, True)).translate((L + v("neck_len") - 10.0, 0, 0))
solid = solid.union(cap).union(neck.cut(slot))
shape = solid.translate((R, 0, R))
assert shape.val().isValid()

part = Part(
    slug="polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem",
    name="Lightweight hollow trial femoral stem, 18 mm size (binder-jet 17-4PH, Politecnico di Milano study)",
    catalog_id="polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem", material="17-4PH", process="binder jet",
    grade="D",
    grade_reason="S1 states the 18 mm diameter, the 2 mm hollow wall, three internal ribs, a rounded tip with three "
                 "openings and a proximal manipulator interface, but gives no length, rib thickness, opening size or "
                 "interface shape (Fig. 5a is a photo and a rendering, not read here). Those, which set most of the "
                 "part's volume and shape, are estimates, so the grade is D. Not patient specific.",
    sources=S, dims=d,
    plausible=["the 105 mm body length plus a 20 mm neck (134 mm overall with the dome)", "rib thickness and the three-wing web layout",
               "the 4 mm powder-escape openings", "the proximal boss with a transverse slot",
               "a straight cylindrical body (real stems taper along their length)"],
    pins_down=["18 mm OD, 2 mm wall, three internal ribs, rounded tip, three openings (S1)",
               "about 43 % lighter than a solid stem (S1): this model is about 40 % of a solid cylinder's mass"],
    still_guessed=["overall length (two printed, neither given)", "the proximal interface", "the rib layout",
                   "taper and any anatomic curvature of the real stem", "the separate Live Sinter supports"],
    min_wall=w, min_hole=v("tip_open_dia"), section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="A femoral trial (sizing) stem in a hip instrument set: the surgeon seats it in the broached canal to pick "
         "the stem size. It carries no load, so the study hollowed it to save weight, with ribs to keep it from sagging "
         "in the sintering furnace.",
    method="""
1. S1's text gives the 18 mm diameter, the 2 mm wall (Table 1 says 3 mm, the text is used), three internal ribs, a
   rounded distal tip with three openings and a proximal interface.
2. The stem is a 105 mm cylinder with a hemispherical distal dome, hollowed to a 2 mm wall, with three radial ribs 120 deg
   apart that meet on the axis and stop short of the ends (est.).
3. Three 4 mm openings in the dome let loose powder out; a closed cap and a 14 mm boss with a transverse slot stand in
   for the manipulator interface (est.).
""",
    section_suggestion="the distal 100 mm of the stem lying flat on the T3 plate (18 mm diameter), or a 40 mm hollow slice",
    print_note="""
The stem is 18 mm across and about 134 mm long as modeled, longer than the T3 plate's 108 mm. Print the distal 100 mm (dome,
openings and ribs) lying flat on T3 at full size, or a 40 mm slice standing on D25 (the 18 mm circle fits 20.8 mm). The
2 mm wall and 1.5 mm ribs are well above FT-1's limits; the 4 mm openings are fine. Horizontal printing, as in the
study, needs supports under the lower half of the shell. 17-4PH is the real material.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
