"""Toolcraft / IFW (Leibniz University Hannover) laser-melted 1.4404 (316L) surgical bone drill with a closed internal
cooling loop. Reconstruction for digital-alloy-lab issue 580. The 6 mm bit is stated, the 1.2 mm channels come from a
search snippet, and the fluted and shank lengths are scaled from Metal AM's photo of the drill using the 6 mm bit
(grade C); the flute shape, helix and port positions are estimated.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Metal additively manufactured bone drill with integrated cooling channels improves surgical processes",
           "Metal AM magazine, reporting toolcraft and IFW (Leibniz University Hannover)", "2017-07-10",
           "https://www.metal-am.com/metal-additively-manufactured-bone-drill-integrated-cooling-channels-improves-surgical-processes/",
           "copyrighted, cited only (read through the lab's browser rig)",
           "text: modeled on a conventional bone drill with a 6 mm bit; closed coolant circuit inside the tool, along the "
           "helix and back to the tool holder; non-rotating pre-spindle attachment with inflow and outflow; 1.4404, "
           "machined to final size; about 70 % lower bone temperature; photo of the drill in its coolant holder; "
           "schematic of the inflow and outflow channels joined near the tip"),
    Source("S2", "3D printed medical drills keep bone cool during surgery", "Additive Manufacturing (Gardner)", "2017-09-22",
           "https://additivemanufacturing.media/articles/3d-printed-medical-drills-keep-bone-cool-during-surgery",
           "copyrighted, cited only", "full text read on 2026-12-18 (earlier runs saw only the introduction): internal "
           "circular cooling channels of 1.2 mm diameter; 1.4404 (316L) stainless steel"),
]
# S1's photo: the 6 mm bit is 9.25 px across, so 0.65 mm/px along the drill
d = {
    "drill_dia": Dim(6.0, "S1 (stated): modeled on a conventional bone drill with a 6 mm diameter bit", "+-0.05 mm"),
    "channel_dia": Dim(1.2, "S2 search snippet: internal circular cooling channels 1.2 mm in diameter", "+-0.1 mm"),
    "channel_offset": Dim(1.2, "est.: channel axes 1.2 mm off the drill axis so two 1.2 mm channels clear the flutes", "+-0.3 mm"),
    "flute_len": Dim(89.0, "S1 photo, scaled from the 6 mm bit: fluted part 137 px from the point at 0.65 mm/px", "+-10 mm"),
    "shank_len": Dim(47.0, "S1 photo, scaled: plain shank 73 px from the flutes to the holder's collar", "+-6 mm"),
    "shank_dia": Dim(6.0, "S1 photo: the shank looks as wide as the bit", "+-0.7 mm"),
    "flute_r": Dim(1.45, "est.: radius of the two flute notches", "+-0.3 mm"),
    "twist_deg": Dim(983.0, "est.: a 30 deg helix on a 6 mm drill has a 32.6 mm lead; 89 mm / 32.6 mm = 2.7 turns",
                     "+-180 deg", unit="deg"),
    "point_len": Dim(1.8, "est.: 118 deg point on a 6 mm drill: 3 / tan(59 deg)", "+-0.3 mm"),
    "port_in": Dim(8.0, "S1 schematic: inflow ring near the shank end (est. 8 mm from it)", "+-4 mm"),
    "port_out": Dim(16.0, "S1 schematic: outflow ring next to it (est. 16 mm from the shank end)", "+-4 mm"),
    "cross_dia": Dim(1.08, "est.: the cross-bore a shade under the 1.2 mm channels (two equal bores meeting at a T "
                     "are tangent, which the CAD kernel handles badly)", "+-0.2 mm"),
    "turn_back": Dim(4.5, "S1 schematic: the two channels join just behind the point (est. 4.5 mm from the tip)", "+-2 mm"),
}
v = lambda k: float(d[k].value)
R, cr, off = v("drill_dia") / 2, v("channel_dia") / 2, v("channel_offset")
fl, sl = v("flute_len"), v("shank_len")
# fluted part: a 6 mm round with two circular flute notches swept along a helix (a horizontal circle swept with a
# Frenet frame stays horizontal, so every cross-section of the fluted part is the same notched round, turned)
lead = fl * 360.0 / v("twist_deg")


def helix(radius, z0, h):
    return cq.Workplane("XY").add(cq.Wire.makeHelix(lead, h, radius, center=cq.Vector(0, 0, z0)))


shank = cq.Workplane("XY").circle(v("shank_dia") / 2).extrude(sl)
fluted = cq.Workplane("XY").workplane(offset=sl).circle(R).extrude(fl)
flute = (cq.Workplane("XY").workplane(offset=sl - 1).center(R + 0.05, 0).circle(v("flute_r"))
         .sweep(helix(R + 0.05, sl - 1, fl + 2), isFrenet=True)
         .rotate((0, 0, 0), (0, 0, 1), 90 - 360.0 / lead))  # notch at +y where the flutes start
fluted = fluted.cut(flute).cut(flute.rotate((0, 0, 0), (0, 0, 1), 180))
shape = shank.union(fluted)
# closed coolant loop (S1): inflow channel A and return channel B, 1.2 mm off the axis, straight in the shank and
# following the flutes' helix in the fluted part, joined by a cross-bore just behind the point; each enters from a
# radial port in a shallow ring groove on the shank
z_u = sl + fl - v("turn_back")
zin, zout = v("port_in"), v("port_out")
a_u = 360.0 * (z_u - sl) / lead  # how far the channels have turned at the cross-bore
chA = (cq.Workplane("XY").workplane(offset=sl).center(off, 0).circle(cr)
       .sweep(helix(off, sl, z_u - sl), isFrenet=True))
ch = (cq.Workplane("XY").workplane(offset=zin).center(off, 0).circle(cr).extrude(sl - zin)
      .union(cq.Workplane("XY").workplane(offset=zout).center(-off, 0).circle(cr).extrude(sl - zout))
      .union(chA).union(chA.rotate((0, 0, 0), (0, 0, 1), 180)))
# (the cross-bore is a shade narrower than the channels: two equal round bores meeting at a T are tangent, which
# OCC's booleans handle badly)
cross = (cq.Workplane("YZ").workplane(offset=-off - 0.3).center(0, z_u).circle(v("cross_dia") / 2).extrude(2 * off + 0.6)
         .rotate((0, 0, 0), (0, 0, 1), a_u))
ch = ch.union(cross)
for z, sx in ((zin, 1), (zout, -1)):
    ch = ch.union(cq.Workplane("YZ").workplane(offset=min(0, sx) * (R + 1) + (off if sx > 0 else 0))
                  .center(0, z).circle(cr).extrude(R + 1 - off))
    groove = (cq.Workplane("XY").workplane(offset=z - 0.75).circle(R + 0.1).circle(R - 0.5).extrude(1.5))
    ch = ch.union(groove)
shape = shape.cut(ch)
# 118 deg point: intersect the tip with a cone
pl = v("point_len")
# (with a 0.1 mm flat on the axis, the chisel edge's stand-in, so the mesh has no apex point)
cone = (cq.Workplane("XZ").polyline([(0, 0), (R + 0.5, 0), (R + 0.5, sl + fl - pl), (0.05, sl + fl), (0, sl + fl)]).close()
        .revolve(360, (0, 0, 0), (0, 1, 0)))
shape = shape.intersect(cone)
assert shape.val().isValid()
# lay the drill along +x (shank end at x = 0, point at x = 136) so the render shows it lengthwise
shape = shape.rotate((0, 0, 0), (0, 1, 0), 90)

part = Part(
    slug="toolcraft-ifw-bone-drill-internal-cooling",
    name="Internally cooled 6 mm surgical bone drill (Toolcraft / IFW, 1.4404 stainless, laser melted then ground)",
    catalog_id="toolcraft-ifw-bone-drill-internal-cooling", material="316L", process="LPBF, then ground",
    grade="C",
    grade_reason="The 6 mm bit is stated (S1) and the 1.2 mm channels come from a search snippet (S2); the fluted "
                 "length (89 mm) and shank (47 mm) are scaled from S1's photo of the drill using the 6 mm bit, and "
                 "the closed coolant loop (in along the helix, back to the holder) follows S1's text and schematic. "
                 "The flute shape, helix angle, point and port positions are estimates.",
    sources=S, dims=d,
    plausible=["flute shape (two circular notches) and a 30 deg helix (2.7 turns)",
               "inflow and outflow ports 8 and 16 mm from the shank end, in 1.5 mm ring grooves",
               "the cross-bore joining the two channels 4.5 mm behind the point", "118 deg point"],
    pins_down=["6 mm bit (S1) and 1.2 mm channels (S2 snippet)", "1.4404 (316L), additively made then machined (S1)",
               "a closed loop: coolant goes in along the helix and back to the holder, none reaches the wound (S1)",
               "about 136 mm of drill outside the holder: 89 mm fluted, 47 mm shank (S1 photo, scaled)"],
    still_guessed=["channel paths and port positions", "flute and point geometry", "the shank inside the holder"],
    min_wall=0.6, min_hole=v("channel_dia"), section_axis="y", view=(0.35, -1, 0.45),
    role="A bone-drilling instrument with a closed coolant loop inside it: water runs down one channel along the "
         "helix to just behind the cutting edge and back up the other to a non-rotating attachment on the spindle, "
         "so the drill stays cool without fluid entering the wound. In IFW's tests on artificial and bovine bone it "
         "cut the temperature by around 70 %.",
    method="""
1. S1 states the 6 mm bit and describes a closed loop (in along the helix, back to the holder); S2's snippet gives
   1.2 mm channels. S1's photo shows the drill in its holder: the 6 mm bit is 9.25 px across, so the fluted part
   (137 px) is about 89 mm and the plain shank (73 px) about 47 mm.
2. The fluted part is a 6 mm round with two flute notches swept along a helix of 2.7 turns (a 30 deg helix, est.);
   the two 1.2 mm channels follow the same helix, and a cross-bore joins them 4.5 mm behind the point.
3. The shank carries the two channels straight, each fed by a radial port in a ring groove (8 and 16 mm from its end,
   est.) where the non-rotating attachment supplies and collects the coolant. The tip is a 118 deg cone (est.).
""",
    section_suggestion="the distal 100 mm (fluted part with the loop's turn-back) lying flat on the T3 plate",
    print_note="""
The drill is about 136 mm long and 6 mm across, longer than the T3 plate's 108 mm. Its distal 100 mm (all the flutes,
the turn-back of the coolant loop and 11 mm of shank) fits T3 lying flat, 6 mm tall. The 1.2 mm channels are above
FT-1's 0.8 mm hole line, so the test is whether a closed 1.2 mm loop inside a 6 mm fluted round prints open and can be
cleared of powder (it has no outlet near the tip, so clearing it is the hard part). 316L is the real alloy (1.4404);
the original was machined to final size after printing.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
