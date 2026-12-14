"""Trident II D5 connector backshell (Lockheed Martin, first AM part flown on the missile, March 2016). Reconstruction
for issue 430, redrawn from Lockheed Martin's press photo of the printed part beside the connector it covers
(FBM-3D-Backshell-Composite), scaled from the stated "about an inch across".
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
# The press photo is a 400 x 267 px 3/4 view; the backshell is 142 px from ear tip to ear tip along its long axis.
# Lengths along that axis are read directly (ratios to the overall length); heights are corrected for an estimated
# 25 deg camera elevation (cos 25 = 0.91); depths are read from the narrow top face and are the least certain.
S = [
    Source("S1", "Big Time Savings on Small Part: First 3-D printed component flies on U.S. Navy's Trident II D5 missile",
           "Lockheed Martin", "2016-03-18",
           "https://news.lockheedmartin.com/2016-03-18-Big-Time-Savings-on-Small-Part-First-3-D-printed-Component-Flies-on-U-S-Navys-Trident-II-D5-Missile",
           "copyrighted, cited only", "text: 'measures about an inch across', aluminum alloy, protects cable connectors in "
           "the missile, flew on three test flights in March 2016"),
    Source("S3", "Press photo FBM-3D-Backshell-Composite-pr-large.jpg (printed backshell beside the connector it covers)",
           "Lockheed Martin", "2016-03-18",
           "https://filecache.mediaroom.com/mr5mr_lockheedmartin/177494/FBM-3D-Backshell-Composite-pr-large.jpg",
           "copyrighted, cited only (copy in the private vendor cache, not committed)",
           "the shape: a rectangular hood on a flat base with one mounting ear and hole at each end, and a round cable "
           "spout centered on top; the connector beside it is a rectangular two-row connector with a colored-wire "
           "pigtail. All proportions are read from this photo"),
]
d = {
    "overall_len": Dim(1.0 * IN, "S1 'about an inch across' (stated), taken as the ear-to-ear length", "+-20 %",
                       note="sets the scale: 142 px in S3, so about 0.18 mm/px"),
    "hood_len": Dim(0.745 * IN, "S3, hood 0.745 of the ear-to-ear length (106 of 142 px)", "+-25 %"),
    "hole_pitch": Dim(0.835 * IN, "S3, mounting-hole centers 0.835 of the overall length (118 of 142 px)", "+-25 %"),
    "hole_dia": Dim(0.068 * IN, "S3, hole about 9-10 px across (0.068 of the overall length)", "+-0.5 mm"),
    "depth": Dim(0.31 * IN, "S3, hood and base depth read from the top face (foreshortened)", "+-35 %"),
    "base_t": Dim(0.097 * IN, "S3, ear front face 12.5 px tall, corrected for the camera elevation", "+-30 %"),
    "hood_h": Dim(0.30 * IN, "S3, hood front face 39 px tall at the ends, corrected for the camera elevation", "+-25 %"),
    "spout_od": Dim(0.218 * IN, "S3, spout rim ellipse 31 px wide", "+-25 %"),
    "spout_h": Dim(0.18 * IN, "S3, spout 23 px above the hood top, corrected for the camera elevation", "+-30 %"),
    "spout_bore": Dim(0.15 * IN, "S3, inner rim ellipse 21-22 px wide", "+-30 %"),
    "wall": Dim(1.0, "est.: plausible hood wall for a small printed aluminum backshell, not visible in S3", "+-0.4 mm"),
    "edge_r": Dim(1.0, "S3, the hood's top edges and corners are visibly rounded (radius est.)", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)
L, Lh, Dp = v("overall_len"), v("hood_len"), v("depth")
tb, Hh, w = v("base_t"), v("hood_h"), v("wall")

# x along the length (ear to ear), y front to back, z up from the face that seats on the connector
base = cq.Workplane("XY").box(L, Dp, tb, centered=(True, True, False))
hood = cq.Workplane("XY").box(Lh, Dp, Hh, centered=(True, True, False))
hood = hood.edges("|Z").fillet(v("edge_r") * 0.8).faces(">Z").edges().fillet(v("edge_r"))
body = base.union(hood)
spout = (cq.Workplane("XY").workplane(offset=Hh - 0.6).circle(v("spout_od") / 2)
         .extrude(v("spout_h") + 0.6))
body = body.union(spout)
# hollow: the hood is open underneath (the connector's rear and the wire terminations sit inside), the spout is bored
cav = cq.Workplane("XY").workplane(offset=-0.1).rect(Lh - 2 * w, Dp - 2 * w).extrude(Hh - w + 0.1)
body = body.cut(cav)
body = body.cut(cq.Workplane("XY").workplane(offset=Hh - w - 0.5).circle(v("spout_bore") / 2)
                .extrude(v("spout_h") + w + 1.5))
for sx in (-1, 1):
    body = body.cut(cq.Workplane("XY").workplane(offset=-0.1).center(sx * v("hole_pitch") / 2, 0)
                    .circle(v("hole_dia") / 2).extrude(tb + 0.2))

part = Part(
    slug="trident-ii-d5-connector-backshell",
    name="Trident II D5 connector backshell (rectangular hood with cable spout, from Lockheed Martin's press photo)",
    catalog_id="trident-ii-d5-connector-backshell", material="Aluminum alloy (AlSi10Mg stand-in)",
    process="Metal powder-bed AM",
    grade="C",
    grade_reason="shape and proportions read from Lockheed Martin's press photo of the printed part (S3), scaled from "
                 "the stated 'about an inch across' (S1), taken as the ear-to-ear length (+-20 %). Stated: the 1 in "
                 "size and the aluminum alloy. Scaled from S3: hood length, hole pitch and size, hood height, spout "
                 "size and height (+-25-30 %). Estimated: the depth (read from a foreshortened top face, +-35 %), the "
                 "1 mm wall and the open underside (the inside is not visible).",
    sources=S, dims=d,
    plausible=["the hollow interior: a 1 mm wall and an underside open to the connector's rear (not visible in S3)",
               "the spout bore running straight into the hood cavity", "edge radii"],
    pins_down=["the topology: a rectangular hood on a flat two-ear base with a through hole in each ear and one round "
               "cable spout centered on top, i.e. a hood for a rectangular (D-style) connector, not a circular-"
               "connector backshell as the earlier version assumed",
               "length to height to spout proportions (S3, +-10 % on the ratios)",
               "absolute size: about 25 x 8 x 12 mm (S1 plus S3)"],
    still_guessed=["which dimension 'about an inch across' refers to (if it is the hood alone, the part is about "
                   "34 mm long)", "the depth, wall thickness, interior, thread or potting features",
                   "the connector size and series (the photo shows a two-row rectangular connector with a colored-"
                   "wire pigtail, consistent with a micro-D, but S1 does not name it)"],
    min_wall=w, min_hole=v("hole_dia"), section_axis="y", view=(1, -1.2, 0.8),
    role="Protects the cable connectors inside the Trident II D5 fleet ballistic missile: a small aluminum hood that "
         "bolts over the rear of a rectangular connector through the connector's two mounting holes and leads the "
         "wire bundle out through a round spout. In March 2016 it was the first additively manufactured part to fly "
         "on the missile (three test flights), designed and made in about half the usual time (S1).",
    method="""
1. S3 (Lockheed Martin's press photo) shows the printed backshell in a 3/4 view beside a rectangular connector with
   a colored-wire pigtail: a rectangular hood on a flat base with a mounting ear and hole at each end and a round
   cable spout centered on top. This replaces the earlier circular-backshell guess.
2. Lengths along the long axis are read as ratios of the ear-to-ear length (142 px): hood 0.745, hole pitch 0.835,
   hole 0.068, spout outside diameter 0.218, bore 0.15. Heights (hood 0.30, ear 0.097, spout 0.18) are corrected for
   an estimated 25 deg camera elevation; the depth (0.31) comes from the foreshortened top face and is the weakest.
3. The scale comes from S1's 'about an inch across', taken as the ear-to-ear length: 25.4 mm (+-20 %).
4. The interior is not visible: the hood is drawn hollow with a 1 mm wall and open underneath, where the
   connector's rear and wire terminations sit, and the spout bore runs into the cavity.
""",
    section_suggestion="the whole backshell at full size: about 25 x 8 x 12 mm, upright on the D40 plate or on its back on T3",
    print_note="""
At about 25.4 x 7.9 x 12.2 mm the whole backshell fits FT-1 at full size: upright (spout up) on the D40 plate within
its 15 mm build height, or lying on its back on the T3 plate (7.9 mm tall). Printed upright, the open underside sits on
the plate and the hood roof bridges about 6 mm over the cavity, which may need a support or a 45 deg chamfered roof;
lying on its back, the cavity is open sideways and the spout prints horizontally. The 1 mm wall and 1.7 mm holes are
well above FT-1's limits. AlSi10Mg is close to the real part's aluminum alloy.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
