"""Toolcraft / IFW (TU Dortmund) 3D-printed 1.4404 (316L) surgical bone drill with internal cooling channels.
Reconstruction for digital-alloy-lab issue 580. The 6 mm drill diameter and the 1.2 mm circular cooling channels are
stated in the trade-press article; everything else (length, flute geometry, shank) is estimated.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printed medical drills keep bone cool during surgery", "Additive Manufacturing (Gardner), reporting "
           "Toolcraft and IFW TU Dortmund", "2017",
           "https://additivemanufacturing.media/articles/3d-printed-medical-drills-keep-bone-cool-during-surgery",
           "copyrighted, cited only",
           "prototype modeled on a conventional 6 mm bone drill; internal circular cooling channels 1.2 mm in diameter "
           "with flow and return pipes; 1.4404 stainless steel; diameters from 5 mm possible by laser melting; ground "
           "to final shape; tests at 0.07 and 0.35 mm/rev with water coolant"),
    Source("S2", "Metal additively manufactured bone drill with integrated cooling channels improves surgical processes",
           "Metal AM magazine", "2017",
           "https://www.metal-am.com/metal-additively-manufactured-bone-drill-integrated-cooling-channels-improves-surgical-processes/",
           "copyrighted, cited only", "same project (page refused the runner; only a search snippet was read)"),
]
d = {
    "drill_dia": Dim(6.0, "S1 (stated): prototype modeled on a conventional 6 mm bone drill", "+-0.05 mm"),
    "channel_dia": Dim(1.2, "S1 (stated): internal circular cooling channels 1.2 mm in diameter", "+-0.1 mm"),
    "channel_offset": Dim(1.2, "est.: channel axes 1.2 mm off the drill axis so two 1.2 mm channels clear the flutes", "+-0.3 mm"),
    "flute_len": Dim(40.0, "est.: working length of a 6 mm surgical twist drill", "+-10 mm"),
    "shank_len": Dim(30.0, "est.: shank to the hand-piece coupling", "+-10 mm"),
    "shank_dia": Dim(6.0, "est.: same as the drill diameter (S1 does not give the shank)", "+-1 mm"),
    "flute_r": Dim(1.45, "est.: radius of the two flute notches", "+-0.3 mm"),
    "twist_deg": Dim(360.0, "est.: about one turn over the flute length (a 30 deg helix angle on a 6 mm drill gives "
                            "about 33 mm lead; 40 mm / 33 mm = 1.2 turns)", "+-90 deg", unit="deg"),
    "point_len": Dim(1.8, "est.: 118 deg point on a 6 mm drill: 3 / tan(59 deg)", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
R, cr, off = v("drill_dia") / 2, v("channel_dia") / 2, v("channel_offset")
fl, sl = v("flute_len"), v("shank_len")
# flute section: stacked slices, each a 6 mm round minus two flute notches minus two channel holes, turned a little more
# than the one below (a staircase approximation of the helix; twistExtrude of a notched profile was too slow)
NS = 20
dz = fl / NS
shank = cq.Workplane("XY").circle(v("shank_dia") / 2).extrude(sl)
shape = shank
for i in range(NS):
    sl_i = (cq.Workplane("XY").workplane(offset=sl + i * dz).circle(R).extrude(dz)
            .cut(cq.Workplane("XY").workplane(offset=sl + i * dz).center(0, R + 0.05).circle(v("flute_r")).extrude(dz))
            .cut(cq.Workplane("XY").workplane(offset=sl + i * dz).center(0, -R - 0.05).circle(v("flute_r")).extrude(dz))
            .rotate((0, 0, 0), (0, 0, 1), v("twist_deg") * (i + 0.5) / NS))
    shape = shape.union(sl_i)
# channels: two bores 1.2 mm off the axis, following the twist through the same slices
ch = cq.Workplane("XY").pushPoints([(off, 0), (-off, 0)]).circle(cr).extrude(sl + 0.01)
for i in range(NS):
    ch = ch.union(cq.Workplane("XY").workplane(offset=sl + i * dz - 0.01).pushPoints([(off, 0), (-off, 0)]).circle(cr)
                  .extrude(dz + 0.02).rotate((0, 0, 0), (0, 0, 1), v("twist_deg") * (i + 0.5) / NS))
shape = shape.cut(ch)
# 118 deg point: intersect the tip with a cone
pl = v("point_len")
cone = (cq.Workplane("XZ").polyline([(0, 0), (R + 0.5, 0), (R + 0.5, sl + fl - pl), (0, sl + fl + 0.0)]).close()
        .revolve(360, (0, 0, 0), (0, 1, 0)))
shape = shape.intersect(cone)
assert shape.val().isValid()

part = Part(
    slug="toolcraft-ifw-bone-drill-internal-cooling",
    name="Internally cooled 6 mm surgical bone drill (Toolcraft / IFW, 1.4404 stainless, laser melted then ground)",
    catalog_id="toolcraft-ifw-bone-drill-internal-cooling", material="316L", process="LPBF, then ground",
    grade="D",
    grade_reason="Only two numbers are stated (6 mm drill diameter, 1.2 mm circular cooling channels; S1). The length, "
                 "shank, flute shape, helix and point are estimates from a typical 6 mm surgical twist drill; the "
                 "article's photos were not available to scale.",
    sources=S, dims=d,
    plausible=["flute shape (two circular notches) and one-turn helix", "straight shank with the same channels",
               "channels are left open at the tip cone; the real drill joins flow and return behind the tip",
               "118 deg point and total length of about 70 mm"],
    pins_down=["drill diameter 6 mm and 1.2 mm channels (S1)", "1.4404 (316L) laser melted and ground (S1)"],
    still_guessed=["channel layout (S1 mentions flow and return pipes), flute and point geometry, overall length",
                   "how the coolant enters the shank"],
    min_wall=0.6, min_hole=v("channel_dia"), section_axis="y", view=(1, -1.1, 0.5),
    role="A bone-drilling instrument whose coolant channels run inside the drill to the cutting edge, which in S1's tests "
         "cut the bone temperature by up to 70 percent against a conventional drill.",
    method="""
1. S1 gives the 6 mm diameter and the 1.2 mm circular channels; the channels are two parallel bores 1.2 mm off the axis.
2. A 40 mm fluted section is a 6 mm round with two flute notches, built as 20 stacked slices turned one full turn in all (est.), the channel holes
   turning with them, so the channels follow the flutes (a staircase approximation of the helix). A 30 mm plain shank carries straight channels.
3. The tip is trimmed to a 118 deg cone (est.).
""",
    section_suggestion="the whole drill at full size (about 70 x 6 x 6 mm lying along the T3 plate)",
    print_note="""
The drill is about 70 mm long and 6 mm across: it fits the T3 plate lying flat (108 mm), not the D40 or D25 beds, except
as a 25 mm tip section. The 1.2 mm channels are above FT-1's 0.8 mm hole line, so this tests whether coolant channels
open on a 6 mm round. Print the drill tilted or upright on the T3 plate (11 mm tall, so tilted or a short section) with
supports; 316L is the real alloy (1.4404).
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
