"""Airbus A350 XWB engine-pylon titanium bracket (Arconic, Austin, Texas; LPBF Ti-6Al-4V, then machined; first titanium
3D printed part installed on a series-production Airbus, September 2017). Reconstruction for issue 430, redrawn from
Airbus's two installation photos (F. Lancelot / master films): an angle bracket with a pocketed foot (one bolt, one
collar fastener) and a triangular upright leg with three small holes. Scale from the installer's gloved hand and the
socket on the bolt.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PX1 = 0.27  # mm/px in photo 1 (1070 x 1536): glove palm (~95 mm over ~300 px) gives 0.32, the 3/8 in drive socket (~23 mm over 84 px) 0.29, the collar 0.21; mean 0.27 +-30 %
S = [
    Source("S1", "First titanium 3D-printed part installed into serial production aircraft", "Airbus", "2017-09-13",
           "https://airbus.com/en/newsroom/press-releases/2017-09-first-titanium-3d-printed-part-installed-into-serial-production",
           "copyrighted, cited only", "the bracket is part of the A350 XWB pylon (the wing-to-engine junction); first "
           "titanium printed part on a series-production Airbus"),
    Source("S2", "Arconic and Airbus achieve 3D printing first (via search summary)", "Arconic", "2017-09",
           "https://arconic.com/-/arconic-and-airbus-achieve-3d-printing-first", "copyrighted, cited only",
           "context and stated facts only"),
    Source("S3", "Pioneering bionic 3D printing", "Airbus", "2016-03-03",
           "https://www.airbus.com/en/newsroom/news/2016-03-pioneering-bionic-3d-printing", "copyrighted, cited only",
           "context only"),
    Source("S9", "ALM Bracket Assembly 1 and 2 (Airbus press photos, F. Lancelot / master films), as reproduced by 3D "
           "Printing Industry", "Airbus", "2017-09",
           "https://3dprintingindustry.com/news/airbus-installs-first-3d-printed-titanium-bracket-production-a350-aircraft-121212/",
           "copyrighted, cited only (copies in the private vendor cache, not committed)",
           "photo 1: an installer tightens the bracket's bolt with a socket wrench (pocketed foot, bolt and collar "
           "fastener, upright leg along one edge seen edge-on); photo 2: the triangular upright leg with three small "
           "holes, standing on the pylon flange beside the pocket with the nut"),
    Source("S10", "Arconic 3D prints part for Airbus production aircraft", "Aerospace Manufacturing and Design", "2017-09",
           "https://aerospacemanufacturinganddesign.com/article/arconic-3d-prints-part-for-airbus-production-aircraft",
           "copyrighted, cited only", "a non-load-bearing component in the engine pylon; Ti-6Al-4V by laser powder bed, "
           "then machined; printed at Arconic's Austin, Texas facility; its photo 1 is the installation photo"),
]
WEB_PX = 113.0 / 630.0  # mm/px in photo 2's crop, from the leg length set equal to the foot length
d = {
    "foot_len": Dim(420 * PX1, "S9 photo 1, foot about 420 px long; scale from the glove and the socket", "+-30 %",
                    note="sets the scale"),
    "foot_w": Dim(190 * PX1, "S9 photo 1, foot 150-230 px wide (tapered; mean used)", "+-30 %"),
    "foot_h": Dim(8.0, "est.: rim height of the pocketed foot (the rims read 3-4 mm wide in photo 1)", "+-3 mm"),
    "floor_t": Dim(3.0, "est.: pocket floor under the fasteners", "+-1 mm"),
    "rim_t": Dim(12 * PX1, "S9 photo 1, pocket rims about 12 px", "+-1 mm"),
    "pocket1_frac": Dim(0.56, "S9 photo 1, bolt pocket 235 of 420 px", "+-0.05", unit="ratio"),
    "bolt_hole": Dim(9.7, "est.: 3/8 in bolt clearance (the socket hides the bolt)", "+-2 mm"),
    "collar_hole": Dim(9.7, "est.: same size for the collar fastener", "+-2 mm"),
    "web_t": Dim(10 * PX1, "S9 photo 1, the upright leg's edge about 10 px", "+-1 mm"),
    "web_h": Dim(0.43 * 420 * PX1, "S9 photo 2, leg height 0.43 of its length (270 of 630 px)", "+-30 %"),
    "web_land": Dim(50 * WEB_PX, "S9 photo 2, the leg's low end about 50 px tall", "+-30 %"),
    "web_hole": Dim(25 * WEB_PX, "S9 photo 2, three holes about 25 px across", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, W, H, tf = v("foot_len"), v("foot_w"), v("foot_h"), v("floor_t")
r, tw = v("rim_t"), v("web_t")
# x along the bracket, y across the foot, z up from the face that seats on the pylon web
foot = cq.Workplane("XY").rect(L, W).extrude(H).edges("|Z").fillet(8.0)
x_split = L / 2 - v("pocket1_frac") * L  # cross rib between the bolt pocket (+x) and the collar pocket (-x)
p1 = (cq.Workplane("XY").workplane(offset=tf).center((L / 2 - r + x_split + r / 2) / 2, -tw / 2)
      .rect(L / 2 - r - x_split - r / 2, W - 2 * r - tw).extrude(H).edges("|Z").fillet(4.0))
p2 = (cq.Workplane("XY").workplane(offset=tf).center((-L / 2 + r + x_split - r / 2) / 2, -tw / 2)
      .rect(x_split - r / 2 + L / 2 - r, W - 2 * r - tw).extrude(H).edges("|Z").fillet(4.0))
foot = foot.cut(p1).cut(p2)
xb = (L / 2 - r + x_split + r / 2) / 2
xc = (-L / 2 + r + x_split - r / 2) / 2
foot = foot.cut(cq.Workplane("XY").workplane(offset=-1).center(xb, -tw / 2).circle(v("bolt_hole") / 2).extrude(H + 2))
foot = foot.cut(cq.Workplane("XY").workplane(offset=-1).center(xc, -tw / 2).circle(v("collar_hole") / 2).extrude(H + 2))
# triangular upright leg along the +y edge: tall at -x, a small land at +x, three holes near the tall end
hw, land = v("web_h"), v("web_land")
web = (cq.Workplane("XZ").polyline([(-L / 2 + 8, 0), (L / 2 - 8, 0), (L / 2 - 8, H + land), (-L / 2 + 8, H + hw)]).close()
       .extrude(-tw).translate((0, W / 2 - tw, 0)))
for (dx, dz) in ((37, 35), (167, 77), (52, 131)):
    x = -L / 2 + 8 + dx * WEB_PX * (L - 16) / L
    z = H + hw - dz * WEB_PX
    web = web.cut(cq.Workplane("XZ").workplane(offset=-(W / 2 + 1)).center(x, z).circle(v("web_hole") / 2).extrude(tw + 2))
body = foot.union(web)

part = Part(
    slug="a350-xwb-pylon-bracket-arconic",
    name="Airbus A350 XWB pylon bracket (Arconic, Ti-6Al-4V LPBF; pocketed foot and triangular leg)",
    catalog_id="a350-xwb-pylon-bracket-arconic", material="Ti-6Al-4V", process="LPBF",
    grade="C",
    grade_reason="shape from Airbus's two installation photos (S9), which S10 captions as the printed bracket; scale "
                 "from the installer's gloved hand and the socket on the bolt, which agree within 10 % (0.32 and 0.29 "
                 "mm/px; a collar fastener suggests 0.21), so +-30 %. Stated: Ti-6Al-4V, laser powder bed then "
                 "machined, non-load-bearing, in the pylon (S10, S1). Scaled: foot length and width, pocket split, "
                 "rim and leg thickness, leg height and hole positions. Estimated: foot height, pocket floor and "
                 "fastener hole sizes. That the triangular leg in photo 2 belongs to the bracket in photo 1 is our "
                 "reading of the two photos.",
    sources=S, dims=d,
    plausible=["the foot height (8 mm) and the 3 mm pocket floors", "the 9.7 mm fastener holes (hidden by the socket "
               "and collar)", "the leg standing along the full foot length"],
    pins_down=["the topology: an angle bracket with a two-pocket foot (one bolt, one collar fastener) and a thin "
               "triangular upright leg with three small holes near its tall end (S9)",
               "size about 113 x 51 mm foot and a 49 mm leg (+-30 %)"],
    still_guessed=["absolute scale (+-30 %)", "foot height, pocket depth, fastener sizes", "what attaches to the leg's "
                   "three holes (a harness or pipe clamp, est.)", "whether the leg and the foot in the two photos are "
                   "one part"],
    min_wall=tw, min_hole=v("web_hole"), section_axis="x", view=(1, -1.2, 0.9),
    role="A small non-load-bearing titanium bracket on the A350 XWB engine pylon (the wing-to-engine junction): a "
         "pocketed foot bolted to the pylon's machined web and a triangular leg with three holes for the equipment "
         "it carries. Printed by Arconic in Austin, Texas (laser powder bed, then machined) and installed on a series-"
         "production A350 XWB in September 2017, the first titanium printed part on a production Airbus (S1, S10).",
    method="""
1. S9 photo 1 shows the installer tightening the bracket's bolt: a pocketed foot (a bolt pocket and a collar-fastener
   pocket split by a cross rib) with a thin upright leg along one edge, seen edge-on. S10 captions this photo as the
   printed bracket. Photo 2 shows the leg face-on: a right triangle with three small holes near its tall end.
2. Scale in photo 1: the gloved palm (about 95 mm over about 300 px) gives 0.32 mm/px and the 3/8 in drive socket
   (about 23 mm over 84 px) 0.29; the collar fastener suggests 0.21. The mean, 0.27 mm/px (+-30 %), is used.
3. The foot is 420 x 190 px (113 x 51 mm), with the bolt pocket taking 0.56 of the length and 3 mm rims. The leg's
   height is 0.43 of its length (photo 2), so about 49 mm; its three 4.5 mm holes are placed from photo 2.
4. Foot height, pocket floors and the fastener holes are estimates.
""",
    section_suggestion="the foot's bolt pocket with the leg root, an 11 mm-tall slice about 63 x 51 mm, at full size on T3",
    print_note="""
At about 113 x 51 x 57 mm the bracket lies on the T3 plate's footprint but is far taller than its 11 mm builds.
Print the foot alone (113 x 51 x 8 mm, two pockets and holes) at full size on T3 (it just fits the 47 mm usable width
at 0.9x, or turned on the diagonal), or the leg lying flat (113 x 57 x 2.7 mm) with its three 4.5 mm holes, which
tests a thin titanium-like web. AlSi10Mg is a shape check only; the real part is Ti-6Al-4V.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
