"""Lockheed Martin LM 2100 46 in titanium propellant tank: one EBAM-printed dome (Ti-6Al-4V, Sciaky EBAM 110),
with its equatorial weld land and polar boss. Reconstruction for issue 430. Every number is a Dim with its source;
run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
GAL_IN3 = 231.0
S = [
    Source("S1", "Giant Satellite Fuel Tank Sets New Record for 3-D Printed Space Parts (press release, with its "
           "multimedia: two infographics and two photos)", "Lockheed Martin", "2018-07-11",
           "https://news.lockheedmartin.com/2018-07-11-Giant-Satellite-Fuel-Tank-Sets-New-Record-for-3-D-Printed-Space-Parts",
           "copyrighted, cited only",
           "46 in (1.16 m) diameter; three welded parts (two printed domes, a variable-length machined cylinder); "
           "the conventional route used 4 ft diameter, 4 in thick forgings"),
    Source("S2", "Sciaky's titanium satellite parts for Lockheed Martin save time, money and material", "Metal AM magazine",
           "2016-07-13", "https://www.metal-am.com/sciakys-titanium-satellite-parts-lockheed-martin-save-time-money-material/",
           "copyrighted, cited only", "alloy: Ti-6Al-4V (development started September 2012)"),
    Source("S8", "Ti Tank infographic - height ('Big Tank, Big Value')", "Lockheed Martin (S1 multimedia)", "2018-07-11",
           "https://news.lockheedmartin.com/image/Ti+Tank+infographic+-+height.png", "copyrighted, cited only",
           "tank 46.0 in diameter and 94.8 in tall; printed domes outlined; polar boss proportions (stylized)"),
    Source("S9", "Ti Tank infographic - volume ('How Big Is It?')", "Lockheed Martin (S1 multimedia)", "2018-07-11",
           "https://news.lockheedmartin.com/file.php/178400/Ti+Tank+infographic+-+volume.png?thumbnail=modal",
           "copyrighted, cited only", "one dome holds 74.4 gal (1191 8 oz cups); 46 in diameter"),
    Source("S10", "Completed 46-inch dome exiting printer (photo)", "Lockheed Martin via PR Newswire (S1 multimedia)",
           "2018-07-11", "https://mma.prnewswire.com/media/717338/Lockheed_Martin_Tank_Dome.jpg?p=original",
           "copyrighted, cited only", "as-deposited dome on the EBAM positioner, side view: skirt and depth"),
    Source("S11", "Lockheed Martin Titanium Tank in Test (photo)", "Lockheed Martin via PR Newswire (S1 multimedia)",
           "2018-07-11", "https://mma.prnewswire.com/media/717336/Lockheed_Martin_Titanium_Tank_in_Test.jpg?p=original",
           "copyrighted, cited only", "machined dome welded to a cylinder on a bolted test fixture: dome depth to the weld"),
]

R_OUT = 46.0 * IN / 2
d = {
    "dome_od": Dim(46.0 * IN, "S1 text 'the 46-inch (1.16-meter) diameter' and S8 dimension line '46.0\"' (stated)",
                   "+-0.05 in"),
    "tank_height": Dim(94.8 * IN, "S8 dimension line '94.8\"' (stated), whole tank with two domes and a cylinder",
                       "+-0.05 in", note="not modeled; used only to check the boss height"),
    "dome_volume": Dim(74.4, "S9 '1191 8oz cups of coffee (74.4 gallons)' (stated), read as the volume of one dome",
                       "+-0.1 gal", unit="gal"),
    "head_depth": Dim(R_OUT / math.sqrt(2),
                      "derived: an ellipsoidal head of a/b = sqrt 2 (the usual minimum-mass propellant-tank dome) "
                      "of 46 in OD holds 74 gal inside a 1.5 mm wall, matching S9; S11 photo gives about 18 in from "
                      "the pole to the weld, which is this depth plus the land", "+-1.5 in",
                      note="S8 draws a near-hemisphere (21.7 in to the weld); the infographic is stylized"),
    "land_length": Dim(2.0 * IN, "S11 photo: weld line about 2 in below the end of the dome's curvature; S10 photo shows "
                                 "a short vertical skirt at the rim", "+-1 in"),
    "land_wall": Dim(3.0, "est.: weld land about twice the membrane, typical of welded Ti tanks", "+-1.5"),
    "land_taper": Dim(25.0, "est.: taper from land to membrane, length", "+-15"),
    "membrane": Dim(1.5, "est.: p a^2/(2 b t) at the pole with MDP 450 psi (assumed MEOP 300 psi x 1.5) and "
                         "130 ksi Ti-6Al-4V gives 1.4 mm; tank pressure is not published ('high-pressure', S1)",
                    "+-0.7"),
    "boss_od": Dim(4.7 * IN, "S8 infographic, scaled from the 46.0 in diameter (stylized drawing)", "+-30 %"),
    "boss_height": Dim(2.5 * IN, "S8 infographic, scaled from the 46.0 in diameter (stylized drawing)", "+-30 %"),
    "boss_inner_proud": Dim(4.0, "est.: boss stands a little proud inside the dome for a PMD or diffuser joint", "+-4"),
    "port_bore": Dim(1.0 * IN, "est.: propellant or pressurant port bore", "+-0.5 in"),
    "boss_bolts": Dim(8, "plausible: bolt pattern for a port fitting, not published", "unknown", unit="count"),
    "boss_bolt_circle": Dim(85.0, "plausible, not published", "unknown"),
    "boss_bolt_hole": Dim(5.0, "plausible: M6 tap drill, 15 mm deep", "unknown"),
}

R = d["dome_od"].value / 2
B = d["head_depth"].value
tm = d["membrane"].value
tl = d["land_wall"].value
Ls = d["land_length"].value
Lt = d["land_taper"].value
def P(r, z):
    return cq.Vector(r, 0, z)


def quarter_ellipse(a, b):
    """Exact quarter ellipse in the XZ plane from (a, 0) to the pole (0, b) (needs a >= b)."""
    return cq.Edge.makeEllipse(a, b, cq.Vector(0, 0, 0), cq.Vector(0, -1, 0), cq.Vector(1, 0, 0), 0, 90)


# profile in the XZ plane (x = radius, z = height); weld face at z = -Ls, tangent line at z = 0, pole at z = B
z_taper = -Ls + Lt if Ls > Lt else -Ls / 2
edges = [cq.Edge.makeLine(P(R - tl, -Ls), P(R, -Ls)),
         cq.Edge.makeLine(P(R, -Ls), P(R, 0)),
         quarter_ellipse(R, B),
         cq.Edge.makeLine(P(0, B), P(0, B - tm)),
         quarter_ellipse(R - tm, B - tm),
         cq.Edge.makeLine(P(R - tm, 0), P(R - tl, z_taper)),
         cq.Edge.makeLine(P(R - tl, z_taper), P(R - tl, -Ls))]
face = cq.Face.makeFromWires(cq.Wire.assembleEdges(edges))
dome = cq.Workplane("XY").add(cq.Solid.revolve(face, 360, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))

# polar boss: cylinder from just inside the inner pole to Hb above the outer pole, with a port bore and bolt holes
z0 = B - tm - d["boss_inner_proud"].value
Hb = d["boss_height"].value
boss = cq.Workplane("XY").workplane(offset=z0).circle(d["boss_od"].value / 2).extrude(B + Hb - z0)
dome = dome.union(boss)
dome = dome.cut(cq.Workplane("XY").workplane(offset=z0 - 30).circle(d["port_bore"].value / 2).extrude(B + Hb - z0 + 31))
dome = dome.cut(cq.Workplane("XY").workplane(offset=B + Hb - 15)
                .polarArray(d["boss_bolt_circle"].value / 2, 22.5, 360, int(d["boss_bolts"].value))
                .circle(d["boss_bolt_hole"].value / 2).extrude(16))

# checks: volume inside the head (tangent line to pole) against S9, and dome height
a_i, b_i = R - tm, B - tm
v_head_gal = 2 / 3 * math.pi * a_i**2 * b_i / IN**3 / GAL_IN3
v_head_land_gal = v_head_gal + math.pi * a_i**2 * Ls / IN**3 / GAL_IN3
dome_h = Ls + B + Hb

part = Part(
    slug="lockheed-lm2100-titanium-tank-dome",
    name="Lockheed Martin LM 2100 titanium propellant tank: one 46 in EBAM dome with weld land and polar boss",
    catalog_id="lockheed-lm2100-titanium-tank-dome",
    material="Ti-6Al-4V",
    process="DED-wire-EB (EBAM)",
    grade="C",
    grade_reason="the diameter and the tank height are stated (S1, S8) and the dome volume is stated (S9); the dome "
                 "depth follows from that volume and agrees with the photos (S10, S11) to about 2 in; the wall, land "
                 "and boss are estimates or scaled from a stylized infographic.",
    sources=S,
    dims=d,
    plausible=["8 tapped holes on the boss face for a port fitting",
               "the boss standing 4 mm proud inside the dome",
               "the 25 mm land-to-membrane taper"],
    pins_down=[f"outer diameter 46.0 in ({R * 2:.0f} mm) at the weld land (S1, S8)",
               f"head depth {B / IN:.2f} in (sqrt 2 ellipse): inside volume of the head {v_head_gal:.1f} gal against "
               f"74.4 gal stated (S9); including the 2 in land it would be {v_head_land_gal:.1f} gal",
               f"dome height pole-boss top to weld face {dome_h / IN:.1f} in; S11 shows about 18 in from the pole to "
               "the weld, S10 about 21 in for the as-deposited bowl (with machining stock and skirt)",
               "three-part tank: two printed domes welded to a variable-length machined cylinder (S1)"],
    still_guessed=["membrane, weld-land thickness and taper (tank pressure not published)",
                   "boss diameter and height (S8 is a stylized drawing), the port size and fitting interface",
                   "whether the printed dome includes a longer cylindrical skirt (S10 shows about 5 in of near-vertical "
                   "wall as deposited; S11 about 2 in after machining and welding)",
                   "any internal propellant management device (not shown in any source)"],
    min_wall=tm,
    min_hole=d["boss_bolt_hole"].value,
    section_axis="y",
    view=(1.0, -1.0, 0.55),
    role="One of the two hemispherical-type end domes of Lockheed Martin's 46 in (1.16 m) titanium propellant tank, "
         "offered as a standard option on the LM 2100 satellite bus (S1). Two domes printed by EBAM on a Sciaky EBAM 110 "
         "in Denver and machined are welded at their equatorial lands to a conventionally made titanium cylinder of "
         "variable length (tank 94.8 in tall in S8); the polar bosses carry the propellant and pressurant ports. The "
         "printed dome replaced a 4 ft, 4 in thick forging with a year-plus lead time (S1).",
    method="""
1. Diameter 46.0 in from S1 (text) and S8 (dimension line). S2 names the alloy, Ti-6Al-4V.
2. Head shape: S9 says one dome holds 74.4 gal (17,190 in^3). A sqrt 2 : 1 ellipsoidal head (depth R/sqrt 2 =
   16.3 in), the usual minimum-mass propellant-tank dome, holds 74 gal inside a 1.5 mm wall, so that shape is used.
   The S11 test photo (dome welded to a cylinder) gives about 18 in from the pole to the weld line, which is the head
   plus a 2 in weld land; S10's as-deposited bowl is about 21 in deep (machining stock and skirt). S8 draws a
   near-hemisphere, but it is a stylized infographic.
3. Weld land 2 in long, 3 mm wall, tapering over 25 mm to a 1.5 mm membrane: estimates (no pressure is published;
   the membrane follows from an assumed 300 psi MEOP with a 1.5 burst factor at the pole of the sqrt 2 head).
4. Polar boss 4.7 in OD, 2.5 in tall, scaled from S8 against the 46.0 in diameter; 1 in port bore and the bolt
   pattern are plausible only.
""",
    section_suggestion="a 100 mm arc of the equatorial weld land and taper (R 584 mm, 3 mm land to 1.5 mm membrane), "
                       "11 mm tall, standing on its weld face on the T3 plate",
    print_note="""
The dome is 1168 mm across and 527 mm tall: about 0.04x on FT-1, which leaves a 0.06 mm membrane, so a whole-dome
print is only a shape model. Useful prints:
- **Weld-land coupon, full size:** a 100 mm arc of the land and taper (sagitta 2 mm over 100 mm), 11 mm tall, on the
  T3 plate, to check the thin-wall step from 3 mm to 1.5 mm.
- **Polar boss at 0.3x** (36 mm) with a patch of membrane, on the D40 plate.
EBAM deposits about 3-9 kg/h of wire (S2); FT-1 is a powder-bed machine, so the part tests geometry, not process.
""",
)



def _exact_bbox(self, tolerance=None):
    """OCC's default optimal box uses the triangulation and comes out about 25 mm loose on this 1168 mm dome; the
    exact (geometry-only) box is used instead so part.yaml reports the true extents."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(self.wrapped, b, False, False)
    return cq.occ_impl.geom.BoundBox(b)


if __name__ == "__main__":
    _loose = dome.val().BoundingBox()
    cq.Shape.BoundingBox = _exact_bbox
    _tight = dome.val().BoundingBox()
    print(f"bbox default {_loose.xlen:.1f} x {_loose.ylen:.1f} x {_loose.zlen:.1f}; exact {_tight.xlen:.1f} x "
          f"{_tight.ylen:.1f} x {_tight.zlen:.1f}")
    print(f"head volume {v_head_gal:.1f} gal; with land {v_head_land_gal:.1f} gal; dome height {dome_h:.0f} mm")
    finish(part, dome, HERE, tol=0.3, angtol=0.08)
