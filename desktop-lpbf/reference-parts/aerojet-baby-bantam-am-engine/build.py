"""Aerojet Rocketdyne 'Baby Bantam' 5,000 lbf LOX/kerosene demonstration engine, printed in three pieces (injector and
dome, combustion chamber, throat and nozzle), hot-fired June 2014. Envelope reconstruction for issue 430 (grade D):
only the thrust, propellants and the three-piece split are public; the contour is sized from the thrust.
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
    Source("S1", "Aerojet Rocketdyne Successfully Tests Fully 3D Printed Rocket Engine", "3D Printing Industry", "2014-06-24",
           "https://3dprintingindustry.com/news/aerojet-rocketdyne-successfully-tests-3d-printed-rocket-engine-28780/",
           "copyrighted, cited only", "5,000 lbf LOX/kerosene; three printed pieces; hot-fire series; time and cost savings"),
    Source("S2", "Aerojet Rocketdyne increases thrust level of 3-D printed Bantam rocket engine by 500 percent",
           "Space Foundation (partner news)", "2017-05-15",
           "https://www.spacefoundation.org/2017/05/15/aerojet-rocketdyne-increases-thrust-level-of-3-d-printed-bantam-rocket-engine-by-500-percent/",
           "copyrighted, cited only", "30,000 lbf-class follow-on (context only)"),
]
F, pc, cf = 22240.0, 3.45e6, 1.55
at = F / (cf * pc)
rt = math.sqrt(at / math.pi) * 1000
d = {
    "thrust": Dim(22.24, "S1 (stated, 5,000 lbf)", "+-2 %", unit="kN"),
    "pc": Dim(3.45, "est.: 500 psia, typical of a pressure-fed or small pump-fed LOX/kerosene engine", "+-30 %", unit="MPa"),
    "cf": Dim(cf, "est.: thrust coefficient at area ratio 8 near sea level", "+-5 %", unit="-"),
    "throat_dia": Dim(round(2 * rt, 1), "derived: At = F / (Cf x Pc)", "+-20 %"),
    "chamber_dia": Dim(140.0, "est.: contraction ratio about 3.7", "+-20 mm"),
    "chamber_len": Dim(200.0, "est.: cylindrical length for L* about 1.0 m with the convergent", "+-50 mm"),
    "conv_len": Dim(70.0, "est.", "+-20 mm"),
    "exit_dia": Dim(round(2 * rt * math.sqrt(8.0), 1), "derived: area ratio 8 (est.)", "+-25 %"),
    "nozzle_len": Dim(200.0, "est.: about 80 % bell of a 15 deg cone", "+-40 mm"),
    "liner": Dim(1.5, "est.: hot-wall thickness", "+-0.5 mm"),
    "gap": Dim(2.5, "est.: coolant passage height (drawn as a continuous annulus)", "+-1 mm"),
    "jacket": Dim(3.0, "est.: structural jacket", "+-1 mm"),
    "flange_od": Dim(190.0, "est.: bolted joints between the three pieces", "+-20 mm"),
    "flange_t": Dim(14.0, "est.", "+-4 mm"),
    "orifice": Dim(2.0, "est.: injector orifices, 36 drawn", "+-0.8 mm"),
}
rc, lc, lv = d["chamber_dia"].value / 2, d["chamber_len"].value, d["conv_len"].value
re_, ln = d["exit_dia"].value / 2, d["nozzle_len"].value
tl, g, tj = d["liner"].value, d["gap"].value, d["jacket"].value
fo, ft = d["flange_od"].value / 2, d["flange_t"].value


def rev(pts):
    """closed (r, z) polygon revolved about z"""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def contour(z):
    """inner radius of piece 3 (convergent + bell), z from its top face"""
    if z <= lv:
        s = z / lv
        return rc - (rc - rt) * (0.5 - 0.5 * math.cos(math.pi * s))
    s = (z - lv) / ln
    return rt + (re_ - rt) * (1 - (1 - s) ** 1.7)


# piece 2: chamber, z from 0 (injector face) down to -lc; drawn with +z up so the nozzle points down
z2 = 0.0
p2 = rev([(rc, z2), (fo, z2), (fo, z2 - ft), (rc + tl + g + tj, z2 - ft), (rc + tl + g + tj, z2 - lc + ft),
          (fo, z2 - lc + ft), (fo, z2 - lc), (rc, z2 - lc)])
p2 = p2.cut(rev([(rc + tl, z2 - ft + 3), (rc + tl + g, z2 - ft + 3), (rc + tl + g, z2 - lc + ft - 3), (rc + tl, z2 - lc + ft - 3)]))
# piece 3: throat and nozzle, from z = -lc down
zs = [i * (lv + ln) / 40 for i in range(41)]
inner = [(contour(z), -lc - z) for z in zs]
outer = [(r + tl + g + tj, zz) for (r, zz) in inner]
p3 = rev([(rc, -lc), (fo, -lc), (fo, -lc - ft), (rc + tl + g + tj, -lc - ft)] + outer[3:] + inner[::-1])
gap_in = [(r + tl, zz) for (r, zz) in inner[4:-1]]
gap_out = [(r + tl + g, zz) for (r, zz) in inner[4:-1]]
p3 = p3.cut(rev(gap_in + gap_out[::-1]))
# piece 1: injector body and dome above z = 0
hd = 60.0
p1 = rev([(0, 0), (fo, 0), (fo, ft), (rc + 10, ft), (rc + 10, 30), (0, 30)])
dome = cq.Workplane("XY").add(cq.Solid.makeSphere(rc + 8, cq.Vector(0, 0, 30), angleDegrees1=0, angleDegrees2=90))
dome = dome.cut(cq.Workplane("XY").add(cq.Solid.makeSphere(rc, cq.Vector(0, 0, 30), angleDegrees1=0, angleDegrees2=90)))
p1 = p1.union(dome).union(cq.Workplane("XY").circle(22).circle(15).extrude(40).translate((0, 0, 30 + rc)))
p1 = p1.cut(cq.Workplane("XY").circle(15).extrude(rc + 50).translate((0, 0, 20)))
pts = [(r * math.cos(math.radians(a + 7 * k)), r * math.sin(math.radians(a + 7 * k)))
       for k, r in enumerate((25.0, 45.0, 62.0)) for a in range(0, 360, 30)]
p1 = p1.cut(cq.Workplane("XY").pushPoints(pts).circle(d["orifice"].value / 2).extrude(32).translate((0, 0, -1)))
# fuel inlet boss on the side of the injector body
p1 = p1.union(cq.Workplane("YZ").circle(14).extrude(40).translate((rc + 5, 0, 22)))
p1 = p1.cut(cq.Workplane("YZ").circle(8).extrude(60).translate((rc - 10, 0, 22)))
bolts = [((fo - 10) * math.cos(math.radians(a)), (fo - 10) * math.sin(math.radians(a))) for a in range(0, 360, 30)]
p1 = p1.cut(cq.Workplane("XY").pushPoints(bolts).circle(4.5).extrude(ft + 2).translate((0, 0, -1)))
p2 = p2.cut(cq.Workplane("XY").pushPoints(bolts).circle(4.5).extrude(lc + 2).translate((0, 0, -lc - 1)))
p3 = p3.cut(cq.Workplane("XY").pushPoints(bolts).circle(4.5).extrude(ft + 2).translate((0, 0, -lc - ft - 1)))
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([p1.val(), p2.val(), p3.val()]))

part = Part(
    slug="aerojet-baby-bantam-am-engine",
    name="Aerojet Rocketdyne 'Baby Bantam' 5,000 lbf LOX/kerosene engine, printed in three pieces (2014)",
    catalog_id="aerojet-baby-bantam-am-engine",
    material="IN718",
    process="LPBF (est.; sources say additive manufacturing)",
    grade="D",
    grade_reason="only the thrust, the propellants and the three-piece split are public (S1); the contour is sized from "
                 "the thrust with an assumed chamber pressure and area ratio, and the cooling and injector are plausible.",
    sources=S,
    dims=d,
    plausible=["chamber pressure 500 psia and area ratio 8 (set every diameter)", "regenerative cooling drawn as a continuous "
               "annular gap", "injector with 36 orifices, a dome with an axial LOX inlet and a side fuel boss",
               "bolted flanges between the three pieces", "IN718: the sources give no alloy"],
    pins_down=["5,000 lbf thrust and LOX/kerosene (S1)", "three printed pieces: injector and dome, chamber, throat and nozzle (S1)"],
    still_guessed=["every dimension", "the real cooling-channel layout and injector pattern", "how the pieces are joined"],
    min_wall=tl, min_hole=d["orifice"].value,
    section_axis="y", view=(1.0, -1.0, 0.5),
    role="A small LOX/kerosene thrust chamber that Aerojet Rocketdyne built from three printed pieces (injector and dome, "
         "combustion chamber, throat and nozzle) instead of dozens of parts, cutting design and build time from over a "
         "year to a couple of months and cost by about 65 %; it was hot-fired in June 2014 (S1). A 30,000 lbf printed "
         "Bantam followed under DARPA in 2017 (S2).",
    method="""
1. Thrust 5,000 lbf (22.2 kN) and the three-piece split are stated (S1).
2. With an assumed 500 psia chamber pressure and Cf 1.55 the throat is about 73 mm; a 140 mm chamber (contraction
   about 3.7), 200 mm cylindrical length and a 70 mm convergent give L* near 1 m; area ratio 8 gives a 206 mm exit.
3. Each piece is a revolved wall (1.5 mm liner, 2.5 mm coolant annulus, 3 mm jacket) with 190 mm bolted flanges.
   The injector is a 30 mm plate with 36 orifices under a hemispherical dome with an axial LOX inlet and a side fuel boss.
""",
    section_suggestion="a full-size 11 mm ring slice of the chamber wall (liner, coolant gap, jacket) on the T3 plate, or the injector plate at 0.2x on the D40 plate",
    print_note="""
The engine (about 0.2 m across and 0.6 m long, est.) does not fit FT-1. A full-size 11 mm segment of the chamber
wall keeps the 1.5 mm liner and 2.5 mm coolant passage at true size; the injector face at 0.2x fits the D40 plate
but its 2 mm orifices would shrink to 0.4 mm, at FT-1's limit.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
