"""DTT ECRH connection-line mirror: an elliptical LPBF CuCrZr mirror, 178 x 126 x 7.5 mm, cooled by one water channel
of half-circular section (7 mm across) that spirals out from an inlet at the center, under the reflecting face. It turns
the 1 MW, 170 GHz gyrotron beam by 90 degrees between the matching optics unit and the RF load. Two were printed (this
spiral one and a TPMS-cooled one); the spiral one was milled, leak and pressure tested and installed in the connection
line built for the high-power tests at FALCON (EPFL).
Grade B: the outline, the thickness, the channel section and the central inlet are stated in S1's text; the spiral's
pitch and turns, the outlet and the back features (pads, bosses, rib, tubes) are scaled from S1 fig. 9.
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
    Source("S1", "First RF operations of the gyrotron for the DTT ECRH System (Fusion Eng. Des. 222, 115488)",
           "CNR-ISTP, Fusion for Energy, INFN Padova, Swiss Plasma Center (EPFL), DTT S.C.a r.l., ENEA", "2026",
           "https://doi.org/10.1016/j.fusengdes.2025.115488", "CC BY 4.0 (open access)",
           "sec. 4.1: elliptical mirror 178 x 126 mm, CuCrZr 7.5 mm thick, EOSINT M280; spiral channel of half-circular "
           "section 7 mm across, inlet at the center; fig. 9 CAD section (channel, welded tube joints, threaded holes for "
           "the cradle); fig. 11 two as-printed mirrors and one milled; 4.2 l/min, 0.86 bar; 52 C maximum at 1 MW"),
    Source("S2", "Overview of the design and procurement of ECRH system for DTT (IAEA FEC 2025 pre-print)",
           "CNR-ISTP, DTT S.C.a r.l., ENEA", "2025",
           "https://conferences.iaea.org/event/392/papers/36082/files/13565-Manuscript_ECRH-DTT_v.1.1.pdf",
           "copyrighted, cited only",
           "spiral channels chosen as the baseline for the transmission-line mirrors; the second LPBF CuCrZr prototype "
           "has a TPMS cooling structure; launcher mirrors M1 and M2 to be printed with spiral channels"),
]
d = {
    "a": Dim(178.0, "S1 sec. 4.1: elliptical mirror, 178 mm major axis", "+-0.5"),
    "b": Dim(126.0, "S1 sec. 4.1: 126 mm minor axis", "+-0.5"),
    "t": Dim(7.5, "S1 sec. 4.1: CuCrZr 7.5 mm thick (taken as the plate)", "+-0.5"),
    "ch_w": Dim(7.0, "S1 sec. 4.1: half-circular channel section, 7 mm across", "+-0.2"),
    "skin": Dim(1.5, "est.: reflecting face to the channel's flat side, scaled from S1 fig. 9", "+-0.5"),
    "turns": Dim(6.0, "est.: about 5 to 7 channel crossings each side of the center on S1 fig. 9's section", "+-1",
                 unit="count"),
    "rim": Dim(7.0, "est.: rim to the outermost channel edge, S1 fig. 9", "+-2"),
    "tube_od": Dim(10.0, "est.: S1 fig. 9, in proportion to the 7 mm channel", "+-2"),
    "tube_id": Dim(7.0, "est.: S1 fig. 9", "+-1"),
    "tube_len": Dim(45.0, "est.: tube stubs as drawn in S1 fig. 9 (the real tubes run on to the flange)", "+-15"),
    "pad_d": Dim(18.0, "est.: round pad around the inlet joint, S1 fig. 9", "+-3"),
    "pad_h": Dim(5.0, "est.: pad and block height, S1 fig. 9", "+-2"),
    "blk": Dim(18.0, "est.: square block around the outlet joint at the rim, S1 fig. 9", "+-4"),
    "boss_d": Dim(16.0, "est.: bosses for the cradle screws, S1 fig. 9", "+-3"),
    "boss_h": Dim(14.0, "est.: S1 fig. 9", "+-4"),
    "boss_x": Dim(35.0, "est.: bosses on the major axis either side of the center, S1 fig. 9", "+-8"),
    "thread": Dim(5.0, "est.: tap drill of an M6 thread (the threaded holes are named in S1 fig. 9's caption)", "+-1"),
    "rib_t": Dim(4.0, "est.: radial rib bracing one boss, S1 fig. 9", "+-1.5"),
}
v = {k: x.value for k, x in d.items()}
A, B, T = v["a"] / 2, v["b"] / 2, v["t"]
r_ch = v["ch_w"] / 2
z_flat = T - v["skin"]                     # flat side of the half-circular channel, toward the reflecting face
n = v["turns"]
# elliptical Archimedean spiral in scaled coordinates: x = s*a_end*cos(th), y = s*b_end*sin(th), s = th / (2 pi n),
# from one turn out (tighter turns would fold the 7 mm channel on itself) to n turns; a straight lead-in joins it to
# the central inlet
a_end = A - v["rim"] - r_ch                # centerline of the outermost pass on the major axis
b_end = B - v["rim"] - r_ch
th0 = 2 * math.pi
pts = []
N = 300
for i in range(N + 1):
    th = th0 + (2 * math.pi * n - th0) * i / N
    s = th / (2 * math.pi * n)
    pts.append(cq.Vector(s * a_end * math.cos(th), s * b_end * math.sin(th), z_flat))
edge = cq.Edge.makeSpline(pts)
p0, tan = edge.startPoint(), edge.tangentAt(0)
side = tan.cross(cq.Vector(0, 0, 1)).normalized()
# half disc: flat chord at z_flat (toward the face), round side down
prof = cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(p0 - side * r_ch, p0 - cq.Vector(0, 0, r_ch), p0 + side * r_ch),
                              cq.Edge.makeLine(p0 + side * r_ch, p0 - side * r_ch)])
spiral = cq.Solid.sweep(prof, [], cq.Wire.assembleEdges([edge]), makeSolid=True, isFrenet=True)
lead = (cq.Workplane("YZ").workplane(offset=-r_ch).center(0, z_flat).circle(r_ch).extrude(p0.x + 2 * r_ch)
        .intersect(cq.Workplane("XY").box(4 * A, 4 * B, z_flat, centered=(True, True, False))))
channel = cq.Workplane("XY").add(spiral).union(lead)
pts = [(q.x, q.y, q.z) for q in pts]

plate = cq.Workplane("XY").ellipse(A, B).extrude(T)
body = plate.cut(channel)

# back features (the back face is z = 0; tubes run down, -z)
out_xy = pts[-1][:2]
pad = cq.Workplane("XY").circle(v["pad_d"] / 2).extrude(-v["pad_h"])
blk = (cq.Workplane("XY").center(out_xy[0] - v["blk"] / 2 + 3.0, out_xy[1]).rect(v["blk"], v["blk"]).extrude(-v["pad_h"]))
blk = blk.intersect(cq.Workplane("XY").ellipse(A, B).extrude(-v["pad_h"]))
bosses = [cq.Workplane("XY").center(sx * v["boss_x"], 0).circle(v["boss_d"] / 2).extrude(-v["boss_h"]) for sx in (-1, 1)]
rib = (cq.Workplane("XY").center(-(v["boss_x"] + (A - 6 - v["boss_x"]) / 2), 0)
       .rect(A - 6 - v["boss_x"], v["rib_t"]).extrude(-(v["boss_h"] - 4)))
tubes = []
for (x, y) in ((0.0, 0.0), out_xy):
    tubes.append(cq.Workplane("XY").center(x, y).circle(v["tube_od"] / 2).extrude(-(v["pad_h"] + v["tube_len"])))
for f in [pad, blk, rib, *bosses, *tubes]:
    body = body.union(f)
# bores: tubes into the channel; tapped holes in the bosses (blind, stopping 3 mm short of the plate)
for (x, y) in ((0.0, 0.0), out_xy):
    body = body.cut(cq.Workplane("XY").workplane(offset=z_flat - 0.01).center(x, y).circle(v["tube_id"] / 2)
                    .extrude(-(z_flat + v["pad_h"] + v["tube_len"] + 1)))
for sx in (-1, 1):
    body = body.cut(cq.Workplane("XY").workplane(offset=-v["boss_h"] - 0.5).center(sx * v["boss_x"], 0)
                    .circle(v["thread"] / 2).extrude(v["boss_h"] - 3 + 0.5))

part = Part(
    slug="dtt-ecrh-lpbf-cucrzr-spiral-cooled-mirror",
    name="DTT ECRH connection-line mirror: LPBF CuCrZr ellipse with a spiral half-circular cooling channel",
    catalog_id="dtt-ecrh-lpbf-cucrzr-spiral-cooled-mirror", material="CuCrZr", process="LPBF", grade="B",
    grade_reason="the 178 x 126 mm outline, the 7.5 mm thickness, the 7 mm half-circular channel and the central inlet "
                 "are stated in S1's text; the spiral's turns and pitch, the outlet and the back features are scaled from "
                 "S1 fig. 9.",
    sources=S, dims=d,
    plausible=["elliptical Archimedean spiral of six turns", "outlet on the major axis at the rim",
               "pads, bosses, rib and tube stubs on the back", "flat reflecting face (the real face is a shaped "
               "quasi-optical surface; its sag is not published)"],
    pins_down=["elliptical CuCrZr mirror 178 x 126 mm, 7.5 mm thick, printed on an EOSINT M280 (S1)",
               "one channel of half-circular section 7 mm across, spiraling from an inlet at the center (S1)",
               "face milled to 300 +- 20 nm roughness; tubes electron-beam welded to the back (S1)"],
    still_guessed=["the face curvature", "channel pitch and turn count", "the cradle interface"],
    min_wall=min(v["skin"], 2 * (b_end / n) - v["ch_w"]), min_hole=v["ch_w"], section_axis="y", section_at=0.0,
    method="Elliptical plate 178 x 126 x 7.5 mm. A half-disc profile (7 mm across, flat side 1.5 mm under the face) is "
           "swept along an elliptical Archimedean spiral of six turns from a short lead-in at the center to the major "
           "axis near the rim. The back carries a round pad and a tube at the inlet, a block and a tube at the outlet, "
           "two bosses with M6 tap-drill holes for the cradle and one bracing rib.",
    print_note="The mirror is 178 x 126 mm: print an 11 mm slab of the plate-and-channel layer across the center (the "
               "spiral crossings and the inlet bore) on T3, face down, or the whole mirror at 0.56 scale on T3 is too "
               "thin to keep the channel.",
    section_suggestion="a 100 x 45 mm slab of the 7.5 mm plate across the center, face down (spiral crossings)",
    role="Water-cooled quasi-optical mirror of DTT's 170 GHz ECRH connection line (gyrotron to RF load).",
    view=(1.0, -1.3, -0.9),
)
finish(part, body, HERE)
