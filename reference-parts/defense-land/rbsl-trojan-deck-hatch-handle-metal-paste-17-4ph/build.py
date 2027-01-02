"""Trojan armored engineer vehicle deck hatch handle (locking lever), printed by Rheinmetall BAE Systems Land in 17-4PH
stainless steel by Metal Paste Deposition (Rapidia paste extrusion, then sintering). Reconstruction for issue 575
from the one public photo (S1, the handle fitted on a vehicle deck, orange painted, oblique view). There is no ruler
or person in the frame: the scale comes from the lanyard cable and its crimped ferrule beside the hub, whose sizes
are assumed, so the model is grade D with a photo-read shape.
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
    Source("S1", "Huge opportunities but no hype (fonmag, Formnext magazine)",
           "Mesago Messe Frankfurt (Formnext); images from Rheinmetall BAE Systems Land", "2026-09-09",
           "https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/huge-opportunities-but-no-hype.html",
           "copyrighted, cited only (photo kept out of the repo)",
           "photo 'Trojan deck hatch handle manufactured using Metal Paste Deposition in 17-4PH Stainless Steel. "
           "Image: RBSL' (Media-06.jpg, 1900 x 1069 px): the orange-painted lever fitted over a pivot with a round "
           "cap and three washers on top, a lanyard cable with a crimped ferrule under the hub and a steel stop block "
           "beside the long arm's end; the shape, proportions and the assumed scale are read from it"),
    Source("S2", "3D printing bolsters tank production amid new UK investments", "3D Printing Industry",
           "2025-01-15",
           "https://3dprintingindustry.com/news/3d-printing-bolsters-tank-production-amid-new-uk-investments-235670/",
           "copyrighted, cited only",
           "context: RBSL's printed spares fitted to Panther, Warrior, Challenger 2 and Titan vehicles; RBSL leads "
           "their design, testing and qualification (no geometry)"),
]
# Scale. S1 is taken looking down about 30 deg (the round cap's top face reads as an ellipse 0.50 as tall as it is
# wide), with the lever turned about 22 deg so its long arm's end comes toward the camera (the arm's edges slope
# 0.2 in the frame). The lanyard in front of the hub is about 30 px thick and its crimped ferrule about 75 px across;
# taking them as a 3 mm coated wire rope and an 8 mm ferrule gives about 0.11 mm/px. At that scale the three washers
# under the cap read about 2.5 mm thick each, which is plausible. Plan lengths are image lengths over cos 22 deg,
# plan widths are image depths over sin 30 x cos 22 deg, heights are image heights over cos 30 deg.
d = {
    "scale": Dim(0.11, "S1: lanyard about 30 px thick (3 mm coated wire rope, est.) and its crimped ferrule about 75 px "
                       "across (8 mm, est.); the washers then read about 2.5 mm thick each", "+-30 %",
                 unit="mm/px", note="sets every length below"),
    "hub_od": Dim(54.0, "S1: hub 490 px across at 0.11 mm/px", "+-30 %"),
    "hub_h": Dim(33.0, "S1: hub's front silhouette 260 px tall, over cos 30 deg", "+-35 %",
                 note="the hub stands about 22 mm below the long arm's underside; the arms are flush with its top"),
    "bore": Dim(30.0, "est.: pivot bore under the round cap (cap about 51 mm across in S1); not visible", "+-30 %"),
    "long_arm": Dim(113.0, "S1: 950 px from the hub's center to the long arm's end, over cos 22 deg", "+-30 %"),
    "arm_w": Dim(44.0, "S1: the long arm's top face reads 185 px deep, over sin 30 x cos 22 deg", "+-35 %"),
    "arm_t": Dim(11.0, "S1: the long arm's front face reads about 88 px tall below the end block, over cos 30 deg",
                 "+-35 %"),
    "block_x0": Dim(45.0, "S1: the end block's inner face sits about 410 px out from the hub's center", "+-30 %"),
    "block_h": Dim(13.0, "S1: the end block's front face reads about 100 px tall above the arm's, over cos 30 deg; "
                         "flush with the arm's front, back and end faces", "+-35 %"),
    "short_arm": Dim(86.0, "S1: 725 px from the hub's center to the short arm's tip, over cos 22 deg", "+-30 %"),
    "short_w_root": Dim(40.0, "S1: the short arm is a little narrower than the long arm at the hub", "+-35 %"),
    "short_w_tip": Dim(32.0, "S1: it tapers toward the tip", "+-35 %"),
    "short_t_root": Dim(22.0, "S1: the short arm's front face reads about 195 px tall at the hub, over cos 30 deg",
                        "+-35 %"),
    "short_t_tip": Dim(10.0, "S1: about 90 px tall at the tip, over cos 30 deg", "+-35 %"),
    "tip_twist": Dim(12.0, "S1: the tip's flattened top face is tilted up toward the back (read by eye)", "+-8 deg",
                     unit="deg"),
    "root_dip": Dim(0.5, "S1: the short arm's top dips a little below the hub's top beside it (read by eye; also keeps "
                         "the twisted top face off the hub's top plane so the two fuse)", "+-2 mm"),
    "tip_top": Dim(-1.0, "S1: the tip's top, on its center line, sits about level with the hub's top (read by eye)",
                   "+-3 mm", note="relative to the hub's top"),
    "tip_trim": Dim(2.0, "S1: the tip's top face is flat; the twisted section is trimmed 2 mm above the hub's top "
                         "(read by eye)", "+-3 mm", note="relative to the hub's top"),
    "edge_r": Dim(3.0, "est.: rounded vertical corners at the arm ends, as printed and painted", "+-2 mm"),
}
v = lambda k: float(d[k].value)
R, H, t = v("hub_od") / 2, v("hub_h"), v("arm_t")
L1, W1, xb, hb = v("long_arm"), v("arm_w"), v("block_x0"), v("block_h")
L2 = v("short_arm")

# hub axis along z through the origin, hub from z = 0 to z = H; the arm tops are flush with the hub's top (z = H);
# the long arm runs along +x, the short arm along -x
hub = cq.Workplane("XY").circle(R).extrude(H)

# long arm: a flat bar from the hub's center to x = L1, with the end block on top of its outer part
arm = cq.Workplane("XY").workplane(offset=H - t).center(L1 / 2, 0).rect(L1, W1).extrude(t)
blk = cq.Workplane("XY").workplane(offset=H).center((xb + L1) / 2, 0).rect(L1 - xb, W1).extrude(hb)
long_arm = arm.union(blk)
try:
    long_arm = long_arm.edges("|Z and >X").fillet(v("edge_r"))
except Exception:
    pass

# short arm: a ruled loft from a root section inside the hub to a thinner, narrower tip section, twisted about the
# arm's axis (its back edge up); both sections' tops are referenced to the hub's top (z = H)
def section(x, w, h, z_top, twist_deg):
    a = math.radians(twist_deg)
    zc = z_top - h / 2
    pts = []
    for py, pz in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        pts.append(cq.Vector(x, py * math.cos(a) - pz * math.sin(a), zc + py * math.sin(a) + pz * math.cos(a)))
    return cq.Wire.makePolygon(pts, close=True)


x_root = -R * 0.5
short_arm = cq.Workplane("XY").add(cq.Solid.makeLoft(
    [section(x_root, v("short_w_root"), v("short_t_root"), H - v("root_dip"), 0.0),
     section(-L2, v("short_w_tip"), v("short_t_tip"), H + v("tip_top"), v("tip_twist"))], True))

body = hub.union(long_arm).union(short_arm)
# the twist lifts the tip's back edge; trim it flat at the plane S1 shows (the flattened, upturned tip)
body = body.cut(cq.Workplane("XY").workplane(offset=H + v("tip_trim")).center(-(L2 + R) / 2 - 1, 0)
                .rect(L2 - R + 4, 90).extrude(30))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(H + hb + 2))

part = Part(
    slug="rbsl-trojan-deck-hatch-handle-metal-paste-17-4ph",
    name="Trojan armored engineer vehicle deck hatch handle (locking lever), printed by Metal Paste Deposition in "
         "17-4PH stainless steel",
    catalog_id="rbsl-trojan-deck-hatch-handle-metal-paste-17-4ph", material="17-4PH",
    process="Metal Paste Deposition (Rapidia paste extrusion, then sintering), painted",
    grade="D",
    grade_reason="the shape is read from the one public photo (S1: the handle fitted on a vehicle deck, oblique), "
                 "but nothing of known size is in the frame. The scale (about 0.11 mm/px, +-30 %) comes from the "
                 "lanyard cable and its crimped ferrule, whose sizes are assumed, so every length is an estimate: "
                 "the photo fixes proportions, not size. No dimension is published.",
    sources=S, dims=d,
    plausible=["the bore (hidden under the cap and washers) and its size", "the hub's underside and how far it "
               "stands below the arms (only its front is visible)", "the short arm's twist and its sections, "
               "lofted between two rectangles", "a straight lever (both arms on one line), read from the edge slopes",
               "the end rounds"],
    pins_down=["a one-piece lever on a vertical pivot: a round hub under a round cap and three washers, a long flat "
               "arm with a raised end block that is flush with the arm's front, back and end faces, and a shorter "
               "arm that thins toward a flattened, upturned tip (S1)", "the long arm's end rests beside a steel stop "
               "block on the deck, and a lanyard loops under the hub (S1)", "17-4PH stainless steel by Metal Paste "
               "Deposition, the first UK use of Rapidia's process (S1)"],
    still_guessed=["absolute size (the scale is from assumed cable and ferrule sizes)", "the bore and any key, "
                   "flat or spring seat inside the hub", "the arm sections away from the photographed faces",
                   "whether the lever is bent in plan"],
    min_wall=(v("hub_od") - v("bore")) / 2, min_hole=v("bore"), section_axis="y",
    view=(1.0, -1.3, 0.9),
    role="Handle that opens and locks a deck hatch on the British Army's Trojan armored engineer vehicle (Challenger 2 "
         "based): it turns on a pivot stud, its long arm's end block bears beside a stop block on the deck, and its "
         "short arm is the grip. Rheinmetall BAE Systems Land printed it in 17-4PH by Metal Paste Deposition, part of "
         "its printed-spares work for British Army vehicles (S1, S2).",
    method="""
1. S1 is the only image: the lever fitted on the deck, seen from the front and about 30 deg above (the round cap's
   top reads as an ellipse 0.50 as tall as wide), turned about 22 deg so the long arm's end comes toward the camera.
2. Read from it: a round hub flush with the arms' tops and standing about 22 mm below the long arm; a flat long arm
   with a raised end block over its outer 68 mm; a short arm that thins from about 22 to 10 mm toward a flattened
   tip whose top tilts up toward the back.
3. Scale: about 0.11 mm/px from the lanyard (30 px, taken as a 3 mm coated wire rope) and its crimped ferrule
   (75 px, taken as 8 mm); the washers then read about 2.5 mm thick each. Plan lengths are divided by cos 22 deg,
   plan widths by sin 30 x cos 22 deg and heights by cos 30 deg. The lever comes out about 200 mm long with a
   54 mm hub, close to the catalog's earlier estimate (about 200 mm, 60 mm hub).
4. Built as a hub cylinder, a bar with a block for the long arm, and a ruled loft for the short arm, twisted
   12 deg at the tip; the tip's top is trimmed flat 2 mm above the hub's top plane.
""",
    section_suggestion="an 11 mm slab of the hub and long arm, 108 x 47 x 11 mm (x -27.5 to 80.5, z 22 to 33 mm: the "
                       "arm's full thickness, the bore and the hub-to-arm junction, the hub's sides clipped), flat on T3",
    print_note="""
At about 199 x 54 x 46 mm (the hub 33 mm tall, the end block 13 mm above the arm) the lever fits FT-1 whole only at
about 0.24x, limited by the T3 plate's 11 mm build height. The useful full-size piece is an 11 mm slab through the hub
and the long arm, 108 x 47 x 11 mm (x -27.5 to 80.5 mm, z 22 to 33 mm): the arm's whole 11 mm thickness, the 30 mm
bore and the hub-to-arm junction, where a lever like this is loaded hardest, with the hub's sides clipped to the
plate's usable width. The real part is paste-extruded and sintered 17-4PH; an LPBF copy in 17-4PH tests the geometry,
not the process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
