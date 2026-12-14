"""GE F110 engine sump cover, printed in cobalt-chrome on a Concept Laser M2 (Pacer Edge Phase 1a, US Air Force
and GE): "basically a cap" in the oil system. A cup with raised lugs on its rim and a tall central cone inside.
Reconstruction for issue 430: shape read from GE's captioned photo of the printed cover and from a US Air Force
photo of a sectioned sample with the same engraved marking; no dimension is published, so the size is an estimate
(grade D). Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "First critical jet engine part made with metal 3D printing receives Air Force approval",
           "3DPrint.com", "2021-06-09",
           "https://3dprint.com/282283/first-critical-jet-engine-part-made-with-metal-3d-printing-receives-air-force-approval/",
           "copyrighted (cited only)", "cobalt-chrome on Concept Laser M2; Air Force approval in 2021"),
    Source("S2", "Accelerating additive: GE 3D-printed metal part receives Air Force airworthiness qualification",
           "GE Aerospace", "2021-06-09",
           "https://www.geaerospace.com/news/articles/manufacturing-technology/accelerating-additive-ge-3d-printed-metal-part-receives-air-force",
           "copyrighted (cited only)", "Engineering Change Proposal approval; first metal AM engine part qualified by "
                                       "a US DoD entity"),
    Source("S3", "RSO, Propulsion partnership yields results (AFLCMC Public Affairs, on dla.mil)",
           "Defense Logistics Agency / AFLCMC", "2021-11-12",
           "https://www.dla.mil/About-DLA/News/News-Article-View/Article/2841785/rso-propulsion-partnership-yields-results/",
           "US government work, public domain (photo 211112-F-ZU869-0002 committed)",
           "Pacer Edge with GE; the F110 sump pump cover approved through airworthiness in 2021 and flying on F-16s; "
           "photo 211112-F-ZU869-0002 of printed parts, among them a sectioned sump cover"),
    Source("S4", "Sump it up: GE teams up with US Air Force to 3D print parts for fighter planes", "GE Reports",
           "2020", "https://www.ge.com/news/reports/sump-it-up-ge-teams-up-with-us-air-force-to-3d-print-parts-for-fighter-planes",
           "copyrighted (cited only; photo GEADPR035a not committed)",
           "'the sump cover is basically a cap' in the oil lubrication system, conventionally cast from aluminum, "
           "printed in cobalt-chrome on a Concept Laser M2; photo of the printed cover on its build plate"),
    Source("S5", "U.S. Air Force, GE collaborate on parts certification, produce 3D printed F110 sump cover",
           "3DPrint.com", "2020",
           "https://3dprint.com/267470/u-s-air-force-ge-collaborate-parts-certification-produce-3d-printed-f110-sump-cover/",
           "copyrighted (cited only)", "caption identifying photo GEADPR035 as the cobalt-chrome F110 sump cover"),
]

# All proportions are read from S4's photo (cover on its build plate, open side up, camera about 42 deg above the
# rim plane from the rim's 935 x 630 px ellipse in an 1100 px copy) and checked against S3's sectioned sample.
D_EST = 180.0
d = {
    "rim_od": Dim(D_EST, "estimate: no dimension is published. S4's cover spans about 0.8 of the visible width of "
                         "its build plate and the M2's plate is 250 mm square, so at most about 210 mm; the "
                         "engraved marking's character pitch (if 2-2.5 mm characters) gives 160-205 mm", "+-20 %"),
    "height": Dim(0.24 * D_EST, "S4, outer wall about 210 px tall at the front of a 935 px rim (0.24-0.27 of the "
                                "rim diameter after the 42 deg view correction, less the support ring)", "+-15 %"),
    "depth": Dim(0.21 * D_EST, "S4, back inner wall about 150 px from the rim to the floor groove, 0.21 of the rim "
                               "diameter after the view correction", "+-15 %"),
    "wall": Dim(5.0, "plausible for a part replacing an aluminum casting, not published", "unknown"),
    "floor": Dim(0.24 * D_EST - 0.21 * D_EST, "height less depth", "+-50 %"),
    "lip_w": Dim(0.059 * D_EST, "S4, flat rim about 55 px wide at the side (no foreshortening there)", "+-25 %"),
    "lip_h": Dim(6.0, "S4, inner rim chamfer band (est.)", "+-3 mm"),
    "lug_count": Dim(4, "S4, four raised lugs visible on the rim; S3's half section shows three to four on its half, "
                        "so there may be more hidden", "+-2", unit="count"),
    "lug_len": Dim(0.13 * D_EST, "S4, lugs about 120 px long round the rim", "+-25 %"),
    "lug_h": Dim(0.05 * D_EST, "S4, lugs stand about 40 px proud (after the view correction)", "+-30 %"),
    "cone_base_r": Dim(0.32 * D_EST, "S4, cone base about 600 px across inside the 935 px rim", "+-10 %"),
    "cone_above_rim": Dim(0.20 * D_EST, "S4 (apex about 170 px above the rim ellipse's center) and S3 (apex in front "
                                        "of the rim ends on the table): the apex stands proud of the rim", "+-50 %"),
    "groove_w": Dim(0.03 * D_EST, "S4, textured groove round the cone base, about 30 px", "+-40 %"),
    "groove_d": Dim(2.0, "S4, shallow (est.)", "+-1.5 mm"),
}
R = d["rim_od"].value / 2
H, DEP, T = d["height"].value, d["depth"].value, d["wall"].value
TF = d["floor"].value
LW, LH = d["lip_w"].value, d["lip_h"].value
RC = d["cone_base_r"].value
HC = DEP + d["cone_above_rim"].value  # apex height above the floor top
GW, GD = d["groove_w"].value, d["groove_d"].value
alpha = math.atan(RC / HC)  # cone half-angle


def r_out(z):  # outer cone surface radius at height z (floor top at z = TF)
    return RC * (1 - (z - TF) / HC)


dr = T / math.cos(alpha)  # horizontal offset of the recess cone for a T-thick cone wall
z_inner_apex = TF + HC * (1 - dr / RC)
# one revolved section: floor, cylindrical wall with a thickened rim lip, cone hollow from below (uniform walls)
prof = [
    (r_out(0) - dr, 0.0),
    (R, 0.0),
    (R, H),
    (R - LW, H),
    (R - LW, H - LH),
    (R - T, H - LH),
    (R - T, TF),
    (RC + GW, TF),
    (RC + GW, TF - GD),
    (r_out(TF - GD), TF - GD),
    (0.0, TF + HC),
    (0.0, z_inner_apex),
]
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))

# raised lugs on the rim, at the angles read from S4 (35, 130, 175 and 270 deg, +-15 deg)
ring = (cq.Workplane("XY").workplane(offset=H).circle(R).circle(R - LW).extrude(d["lug_h"].value))
lugs = None
for ang in (35.0, 130.0, 175.0, 270.0)[: int(d["lug_count"].value)]:
    box = (cq.Workplane("XY").box(R + 5, d["lug_len"].value, d["lug_h"].value + 2, centered=(False, True, False))
           .translate((0, 0, H - 1)).rotate((0, 0, 0), (0, 0, 1), ang))
    lug = ring.intersect(box)
    lugs = lug if lugs is None else lugs.union(lug)
body = body.union(lugs)

part = Part(
    slug="ge-f110-sump-cover",
    name="GE F110 sump cover, cobalt-chrome L-PBF (Pacer Edge Phase 1a)",
    catalog_id="ge-f110-sump-cover",
    material="CoCr",
    process="LPBF",
    grade="D",
    grade_reason="the shape (cup, rim lugs, central cone standing proud of the rim, groove round its base) is read "
                 "from GE's captioned photo of the printed cover (S4, S5) and checked against a US Air Force photo "
                 "of a sectioned sample with the same engraved marking (S3); no dimension is published, so the "
                 "size is an estimate (about +-20 %) and the hidden walls are plausible.",
    sources=S,
    dims=d,
    plausible=["5 mm walls and floor, and a cone hollow from below (uniform walls, as in the aluminum casting it "
               "replaced); the outside of the floor is not seen in any photo",
               "the 180 mm size", "lug angles and count (four seen in S4)", "a 6 mm deep rim lip"],
    pins_down=["a cap: a round cup whose rim carries raised lugs, with a tall cone inside whose tip stands proud of "
               "the rim and a groove round its base (S4 photo, S3 sectioned sample)",
               "cobalt-chrome on a Concept Laser M2, printed open side up on the plate (S1, S4)",
               "it replaced an aluminum casting (S4) and was approved through airworthiness in 2021 (S2, S3)"],
    still_guessed=["every absolute dimension (no scale in either photo)", "how it is held (no bolt holes are seen; the "
                   "lugs may be bayonet or anti-rotation lugs)", "the row of small holes or dimples along the rim "
                   "in S3's section", "the support ring of scallops at the base in S4 is taken as build support"],
    min_wall=T,
    min_hole=0.0,
    section_axis="y",
    view=(0.9, -1.0, 0.9),
    role="Cover (cap) on a bearing sump of the F110 engine (F-16, F-15) in the oil lubrication system: it has to be "
         "durable and seal (S4). The first Pacer Edge part: GE printed it in cobalt-chrome on a Concept Laser M2 in "
         "place of an aluminum casting with long lead times, and the Air Force approved it through airworthiness "
         "in 2021; it flies on F-16s (S1-S4).",
    method="""
1. S5's caption identifies GE photo GEADPR035 (S4) as the printed cobalt-chrome F110 sump cover. It shows the
   cover on its build plate, open side up: a cup with four raised lugs on the rim, a tall cone inside with a
   textured groove round its base, an engraved marking (7LNE5 SER FT.A00..) on the rim, and a scalloped support
   ring at the base.
2. S3's US Air Force photo 211112-F-ZU869-0002 shows a sectioned half of the same design (rim lugs, cone, the same
   7LNE5 / S/N FT.A00.. marking) lying on its cut face; there the cone tip sits in front of the rim, so it stands
   proud of the rim plane, as S4 suggests.
3. From S4 (camera about 42 deg above the rim, 935 px rim): height 0.24 D, depth to the floor 0.21 D, rim 0.059 D
   wide, cone base 0.64 D across with its apex 0.20 D above the rim, lugs 0.13 D long and 0.05 D tall.
4. D = 180 mm is an estimate bounded by the M2's 250 mm plate (the cover spans about 0.8 of the visible plate).
5. One revolved section (floor, wall, lip, cone hollow from below) plus four lug sectors on the rim.
""",
    section_suggestion="a 40 mm wide arc of the rim with one lug and the wall, cut to 11 mm tall (T3), or the top "
                       "15 mm of the cone at full size on the D40 plate (about 24 mm across)",
    print_note="""
At about 180 x 180 x 77 mm (estimated) the cover is far too big for FT-1 whole; the best whole-part scale is about
0.2 on the D40 plate. Full-size features that test the process: the rim with a lug (a 5-10 mm wall with a proud
block), and the cone tip (a steep 38 deg half-angle cone, printed tip-up as GE did). GE printed it open side up on
a scalloped support ring. CoCr is not an FT-1 alloy yet; 316L stands in for geometry.
""",
    images=[("ref-dla-211112-F-ZU869-0002-sectioned-sample.jpg", "S3", "U.S. Air Force photo, public domain",
             "S3 photo 211112-F-ZU869-0002: a sectioned printed F110 sump cover (back) with two printed links "
             "engraved NOT FOR FLIGHT, SAMPLE ONLY; identified by its shape and engraved marking matching S4's "
             "captioned photo")],
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
