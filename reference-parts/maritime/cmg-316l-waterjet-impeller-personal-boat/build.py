"""Three-vane waterjet pump impeller in 316L for a privately owned 2 m jet boat, printed by CMG Technologies (UK) by
bound-metal filament extrusion, then debound and sintered (2023). Grade D: no dimension is published; vane count,
wrap, conical hub, boss and proportions are read from CMG's two photos, and the absolute size (85 mm) is a rough
scale from a pen tip in the product photo, consistent with a small boat's jet unit. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Boat impeller (case study)", "CMG Technologies", "2023", "https://cmgtechnologies.co.uk/case_study/boat-impeller/",
           "copyrighted, cited only",
           "CMG Tech-X 316L filament on a 3DGence MP260x (0.5 mm nozzle, 80 % infill), debound and sintered; the owner's own "
           "design, replacing a PETG/nylon impeller; product photo of two impellers (three vanes, conical hub, front boss, a "
           "pen tip for scale) and the owner's photo of the impeller in the pump seen from the outlet (hub end, shaft, vane roots)"),
]
d = {
    "D": Dim(85.0, "est.: S1 product photo, impeller about 280 px across against a pen tip whose cone base (about 32 px) is taken "
                   "as 8.5 mm; a typical small jet unit for a 2 m boat", "+-25 %"),
    "Z": Dim(3, "S1 photos (three vanes)", "exact", unit="vanes"),
    "hub_out": Dim(38.0, "S1 outlet photo: hub end face about 270 px against a 640 px pump bore, so about 0.45 D", "+-15 %"),
    "hub_in": Dim(19.0, "S1 product photo: front boss about 0.2 D across", "+-20 %"),
    "bore_d": Dim(10.0, "S1 product photo: bore about 0.1 D (the owner's photo shows a thicker shaft end, about 0.18 D)", "+-4 mm"),
    "hub_len": Dim(62.0, "S1 product photo: hub from boss to outlet face about 0.75 D", "+-15 %"),
    "vane_len": Dim(50.0, "S1 photos: vanes run from the outlet face to just behind the boss (about 0.6 D)", "+-15 %"),
    "wrap": Dim(130.0, "S1 photos: each vane wraps a little over a third of a turn; neighbors overlap in the axial view", "+-25", unit="deg"),
    "t_tip": Dim(2.5, "est.: printed vane tip, about five 0.5 mm extrusion widths", "+-1 mm"),
}
v = lambda k: float(d[k].value)
R, L_h, L_v = v("D") / 2, v("hub_len"), v("vane_len")
r_out, r_in = v("hub_out") / 2, v("hub_in") / 2
lead = L_v * 360.0 / v("wrap")
t_c = v("t_tip") / math.sin(math.atan2(lead, 2 * math.pi * R))  # circumferential vane width in a horizontal plane


def hub_r(z):
    """Hub radius at height z: a cone from the outlet face (z = 0, r_out) to the boss (z = 0.85 L_h, r_in)."""
    return r_out + (r_in - r_out) * min(z / (0.85 * L_h), 1.0)


hub = (cq.Workplane("XZ").polyline([(0, 0), (r_out, 0), (r_in, 0.85 * L_h), (r_in, L_h), (0, L_h)]).close()
       .revolve(360, (0, 0, 0), (0, 1, 0)))


def vane(a0):
    wires = []
    n = 9
    for i in range(n):
        f = i / (n - 1)
        z = f * L_v
        th = a0 + math.radians(v("wrap")) * f
        ri = hub_r(z) - 2.0
        pts = [(ri, -t_c / 2), (R, -t_c / 2), (R, t_c / 2), (ri, t_c / 2)]
        wires.append(cq.Wire.makePolygon([cq.Vector(x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th), z)
                                          for x, y in pts], close=True))
    return cq.Solid.makeLoft(wires, False)


vanes = [vane(2 * math.pi * k / int(v("Z"))) for k in range(int(v("Z")))]
body = hub
for vn in vanes:
    body = body.union(cq.Workplane("XY").add(vn))
SHAPE = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore_d") / 2).extrude(L_h + 2))
if not SHAPE.solids().vals():
    SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound(
        [hub.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore_d") / 2).extrude(L_h + 2)).val()] + vanes))

part = Part(
    slug="cmg-316l-waterjet-impeller-personal-boat", sources=S, dims=d,
    name="Three-vane 316L waterjet pump impeller for a 2 m personal jet boat (CMG Technologies, bound-metal filament, sintered)",
    catalog_id="cmg-316l-waterjet-impeller-personal-boat",
    material="316L",
    process="metal material extrusion (bound 316L filament, 0.5 mm nozzle, 80 % infill), debound and sintered",
    grade="D",
    grade_reason="no dimension is published; the shape (three wrapped vanes, conical hub, front boss) is read from S1's photos, "
                 "and the 85 mm size is a rough scale from a pen tip, typical of a small boat's jet unit.",
    plausible=["diameter 85 mm (scales every length)", "helicoidal vanes of constant lead and constant circumferential width",
               "plain round bore (the real drive, a spline, thread or key, is not visible)"],
    pins_down=["three overlapping helical vanes on a conical hub with a small front boss; vane roots flush with the flat outlet face "
               "(S1 photos)", "316L bound-metal extrusion at 80 % infill, debound and sintered; replaced a PETG/nylon impeller "
               "that lacked strength (S1)"],
    still_guessed=["absolute size", "vane lead, thickness and leading-edge shape", "bore and drive"],
    min_wall=2.5, min_hole=10.0,
    section_axis="y", section_at=0.0, view=(1.0, -0.8, 0.9),
    role="Axial-flow impeller of the waterjet pump on a 2 m personal boat, the owner's own design printed in 316L to replace a "
         "plastic print that was not strong enough (S1).",
    method="The hub is a revolved cone (outlet face 0.45 D, front boss 0.2 D, 0.75 D long). Each vane is a loft of nine radial "
           "rectangles in horizontal planes, turned through 130 deg over 50 mm (a lead of 138 mm, 27 deg at the tip), each "
           "starting just inside the cone so the vane meets the hub. The rectangles keep one circumferential width, so the vane "
           "is 2.5 mm thick at the tip and about 4.5 mm at the root. S1's product photo shows the vane count, the conical hub "
           "and the boss; the owner's photo, looking into the pump from the outlet, gives the hub end at about 0.45 of the pump "
           "bore. A pen tip in the product photo (cone base about 32 px, taken as 8.5 mm) against the impeller (about 280 px) "
           "suggests 75-100 mm; 85 mm is used.",
    section_suggestion="the whole impeller at 0.24x fits D40 (15 mm tall); a full-size 47 x 47 x 11 mm slice through one vane tip and the hub fits T3",
    print_note="At about 85 mm across and 62 mm long it does not fit FT-1 whole at full size; the whole impeller fits "
               "the D40 plate at about 0.24x (its 15 mm height is the limit). Printing it at 0.24x in 316L is a direct comparison "
               "with S1's sintered filament part, and a full-size slice through a vane tests a 2.5 mm overhanging helical wall.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.2)
