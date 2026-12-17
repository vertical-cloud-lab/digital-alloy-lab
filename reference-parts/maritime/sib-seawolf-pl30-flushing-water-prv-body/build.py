"""PL-30 flushing-water pressure-reducing valve body for a Seawolf-class submarine, copper-nickel PBF-LB (Penn
United for the SIB program and VACCO, 2026). Grade C: the body's outline, port heights and the gooseneck inlet are
scaled from VACCO's product photo (union nuts as the scale); the seat stack inside is that of a spring-loaded PRV.
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "US Navy cuts Seawolf submarine valve replacement lead time with Additive Manufacturing", "Metal AM",
           "2026-10-06", "https://www.metal-am.com/us-navy-cuts-seawolf-submarine-valve-replacement-lead-time-with-additive-manufacturing/",
           "copyrighted, cited only",
           "PL-30 flushing-water PRV, CuNi body by PBF-LB (Penn United), machined and assembled by VACCO, hydrotested at PSNS; "
           "photo sub-valve.jpg (580 x 350 px, courtesy VACCO Industries) used to scale the body"),
]
# Scale (S1 photo, valve crop enlarged 3x): the right-hand union nut is about 170 px tall (across corners); taken as a
# 3/4 in bronze union nut (44 mm across flats, about 52 mm across corners), so about 0.31 mm per enlarged px. The valve
# is turned about 30 deg to the camera, so lengths along the ports are foreshortened: +-25 % on every scaled length.
d = {
    "body_d": Dim(67.0, "S1 photo: main body about 220 px wide at 0.31 mm/px", "+-17 mm"),
    "body_h": Dim(125.0, "S1 photo: about 410 px from the bonnet joint to the bottom cover", "+-30 mm"),
    "top_block": Dim(72.0, "S1 photo: the top of the body is square with flat faces, a little wider than the round body", "+-18 mm"),
    "top_block_h": Dim(34.0, "S1 photo: flat-faced upper part about 110 px tall", "+-10 mm"),
    "bottom_flange_d": Dim(76.0, "S1 photo: bottom cover ring with small cap screws, a little wider than the body", "+-18 mm"),
    "bottom_flange_t": Dim(9.0, "est.", "+-3 mm"),
    "inlet_z": Dim(112.0, "S1 photo: left union about 40 px below the top of the body", "+-12 mm"),
    "inlet_entry_z": Dim(48.0, "S1 photo: the gooseneck joins the body about 190 px above the bottom", "+-12 mm"),
    "outlet_z": Dim(73.0, "S1 photo: right union about 240 px above the bottom", "+-12 mm"),
    "inlet_end_x": Dim(72.0, "S1 photo: inlet spigot ends about mid-nut, 218 px from the body axis", "+-18 mm"),
    "outlet_end_x": Dim(56.0, "S1 photo: outlet spigot ends about mid-nut, 177 px from the axis", "+-14 mm"),
    "nozzle_od": Dim(30.0, "S1 photo: gooseneck and outlet stub 75-90 px across; 3/4 in CuNi pipe size", "+-6 mm"),
    "spigot_od": Dim(34.0, "est.: union thread on the body ends", "+-4 mm"),
    "spigot_len": Dim(16.0, "est.: thread engagement inside the union nut", "+-4 mm"),
    "port_bore": Dim(19.0, "est.: 3/4 in", "+-4 mm"),
    "bonnet_bore": Dim(50.0, "est.: piston or diaphragm bore under the bonnet", "+-8 mm"),
    "bonnet_depth": Dim(22.0, "est.", "+-6 mm"),
    "chamber_d": Dim(40.0, "est.: outlet chamber above the seat and inlet chamber below it", "+-8 mm"),
    "partition_z": Dim(58.0, "est.: seat partition between the inlet entry and the outlet port", "+-8 mm"),
    "partition_t": Dim(8.0, "est.", "+-3 mm"),
    "seat_d": Dim(16.0, "est.: seat orifice of a 3/4 in PRV", "+-4 mm"),
    "bottom_bore": Dim(46.0, "est.: recess for the bottom cover", "+-6 mm"),
    "screw_hole": Dim(5.0, "est.: tap drill for M6 cap screws (bottom cover and bonnet)", "+-1 mm"),
}
v = lambda k: float(d[k].value)
Hb, Rb = v("body_h"), v("body_d") / 2
body = cq.Workplane("XY").circle(Rb).extrude(Hb)
top = (cq.Workplane("XY").workplane(offset=Hb - v("top_block_h")).rect(v("top_block"), v("top_block")).extrude(v("top_block_h"))
       .edges("|Z").fillet(10.0))
bot = cq.Workplane("XY").circle(v("bottom_flange_d") / 2).extrude(v("bottom_flange_t"))
body = body.union(top).union(bot)
# outlet: horizontal stub at outlet_z ending in a union spigot
ro, xo, zo = v("nozzle_od") / 2, v("outlet_end_x"), v("outlet_z")
sl, rs = v("spigot_len"), v("spigot_od") / 2
out_stub = cq.Workplane("YZ").workplane(offset=0).center(0, zo).circle(ro).extrude(xo - sl)
out_sp = cq.Workplane("YZ").workplane(offset=xo - sl).center(0, zo).circle(rs).extrude(sl)
# inlet: union spigot and short horizontal stub at inlet_z, then a straight gooseneck leg down into the body
xi, zi, ze = -v("inlet_end_x"), v("inlet_z"), v("inlet_entry_z")
bend = cq.Vector(xi + sl + 8.0, 0, zi)
entry = cq.Vector(-Rb + 10.0, 0, ze)
leg = cq.Solid.makeCylinder(ro, (entry - bend).Length, bend, (entry - bend).normalized())
in_stub = cq.Workplane("YZ").workplane(offset=xi + sl).center(0, zi).circle(ro).extrude(8.0)
in_sp = cq.Workplane("YZ").workplane(offset=xi).center(0, zi).circle(rs).extrude(sl)
knee = cq.Workplane("XY").sphere(ro).translate((bend.x, bend.y, bend.z))
body = (body.union(out_stub).union(out_sp).union(in_stub).union(in_sp).union(cq.Workplane("XY").add(leg)).union(knee))
# inside: bonnet bore, outlet chamber, seat partition with orifice, inlet chamber, bottom-cover recess
zp, tp = v("partition_z"), v("partition_t")
cuts = [
    cq.Workplane("XY").workplane(offset=Hb - v("bonnet_depth")).circle(v("bonnet_bore") / 2).extrude(v("bonnet_depth") + 1),
    cq.Workplane("XY").workplane(offset=zp + tp).circle(v("chamber_d") / 2).extrude(Hb),
    cq.Workplane("XY").workplane(offset=zp - 1).circle(v("seat_d") / 2).extrude(tp + 2),
    cq.Workplane("XY").workplane(offset=6.0).circle(v("chamber_d") / 2).extrude(zp - 6.0),
    cq.Workplane("XY").workplane(offset=-1).circle(v("bottom_bore") / 2).extrude(7.0),
]
rb = v("port_bore") / 2
cuts.append(cq.Workplane("YZ").workplane(offset=0).center(0, zo).circle(rb).extrude(xo + 1))
cuts.append(cq.Workplane("YZ").workplane(offset=xi - 1).center(0, zi).circle(rb).extrude(sl + 9.0))
deep = entry + (entry - bend).normalized() * 12.0
cuts.append(cq.Workplane("XY").add(cq.Solid.makeCylinder(rb, (deep - bend).Length, bend, (deep - bend).normalized())))
cuts.append(cq.Workplane("XY").sphere(rb).translate((bend.x, bend.y, bend.z)))
for c in cuts:
    body = body.cut(c)
# cap-screw holes: six in the bottom flange, four in the top block for the bonnet
import math  # noqa: E402
bc = (v("bottom_flange_d") + v("bottom_bore")) / 4
pts6 = [(bc * math.cos(math.radians(30 + 60 * i)), bc * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts6).circle(v("screw_hole") / 2).extrude(v("bottom_flange_t") + 2))
pts4 = [(x, y) for x in (-28.0, 28.0) for y in (-28.0, 28.0)]
body = body.cut(cq.Workplane("XY").workplane(offset=Hb - 14).pushPoints(pts4).circle(v("screw_hole") / 2).extrude(15))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="sib-seawolf-pl30-flushing-water-prv-body", sources=S, dims=d,
    name="PL-30 flushing-water pressure-reducing valve body (CuNi PBF-LB), Seawolf-class submarine",
    catalog_id="sib-seawolf-pl30-flushing-water-prv-body",
    material="CuNi 70/30 (C71500)",
    process="PBF-LB (Penn United), machined and finished by VACCO",
    grade="C",
    grade_reason="the body's outline, the port heights and the gooseneck inlet are scaled from VACCO's photo (S1) with a "
                 "3/4 in union nut as the scale; the seat stack inside is that of a spring-loaded PRV.",
    plausible=["3/4 in union spigots and 19 mm port bores", "inlet chamber, 16 mm seat in an 8 mm partition, outlet chamber, 50 mm bonnet bore",
               "six bottom-cover and four bonnet cap-screw holes", "70/30 CuNi (S1 says copper-nickel only)"],
    pins_down=["round body with a flat-faced square top, a gooseneck inlet entering low and a straight outlet at mid height, "
               "union ends, a bolted bottom cover and a bonnet with a brass spring housing on top (S1 photo)",
               "CuNi PBF-LB body, machined, NDT, hydrotested, delivered and installed within nine months (S1)"],
    still_guessed=["absolute size (+-25 %): the scale is a union nut of assumed size",
                   "every internal passage, the seat and the wall thickness"],
    min_wall=4.0, min_hole=5.0,
    section_axis="y", section_at=0.0, view=(0.7, -1.0, 0.45),
    role="Body of the pressure-reducing valve that feeds the flushing-water (sanitary) system of a Seawolf-class submarine; "
         "printed because no casting had been made in over a decade and a new one would take 16 months (S1).",
    method="Scaled from VACCO's photo in S1 (sub-valve.jpg, enlarged 3x): the right-hand union nut is about 170 px across "
           "corners, taken as a 3/4 in union nut (about 52 mm), so about 0.31 mm/px. The round body is about 220 px wide and "
           "410 px from the bonnet joint to the bottom cover; the left union sits about 40 px below the top and its gooseneck "
           "joins the body about 190 px above the bottom; the right union is about 240 px above the bottom. The gooseneck is "
           "drawn as a short horizontal stub, a sphere at the bend and a straight leg into the inlet chamber. Inside, a "
           "spring-loaded PRV's stack: inlet chamber, seat partition, outlet chamber, and the bonnet's piston or diaphragm "
           "bore at the top. The valve faces the camera at about 30 deg, so lengths along the ports carry +-25 %.",
    section_suggestion="an 11 mm slab through the port axes, trimmed to 108 x 47 mm around the seat partition and outlet port, fits T3 at full size",
    print_note="About 145 x 76 x 125 mm: too big for FT-1 at full size. Print the whole body at about 0.1x on D40, or a "
               "full-size 11 mm slab through the seat partition and outlet port trimmed to 108 x 47 mm, which tests CuNi "
               "walls and a 16 mm seat bore of the size that must pass the hydrostatic test (S1).",
    notes="The hull and system are not named in S1 beyond 'flushing water'; on submarines that is the sanitary system's "
          "seawater supply, not a reactor-plant system. Only the CuNi body is modeled; the bonnet, the brass spring "
          "housing, the bottom cover and the union nuts are separate parts.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
