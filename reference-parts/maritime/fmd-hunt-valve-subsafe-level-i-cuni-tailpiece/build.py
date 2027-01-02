"""2-inch angled copper-nickel tailpiece with a square flange, Hunt Valve (Fairbanks Morse Defense), the first additively
manufactured part to meet SUBSAFE Level I (shipped 2026-10-30). Grade C: the shape and proportions are read from the
company's announcement graphic (one machined part, 800 x 800 px, copyrighted, cited only); the only scale is the stated
2-inch nominal size, taken as the bore of the spigot, so every size is good to about +-25 %. The inside of the elbow is
not visible and is drawn plausibly. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Fairbanks Morse Defense ships first 3D-printed SUBSAFE Level I submarine part", "3DPrinting.com (relaying Fairbanks Morse Defense on LinkedIn, via MarineLink)", "2026-11-10",
           "https://3dprinting.com/news/fairbanks-morse-defense-ships-first-3d-printed-subsafe-level-i-submarine-part/",
           "copyrighted, cited only",
           "2-inch angled tailpiece, copper-nickel, machined, square flange, replaces a casting; announcement graphic "
           "(fairbanks-morse-defense-3d-printed-subsafe-level-i-part-1.webp, 800 x 800 px) for the shape"),
]
# Scale (S1 graphic, 800 px square): the spigot bore ellipse is about 83 px across; taken as the 2-inch nominal size
# (52.5 mm, the ID of a 2-inch schedule 40 pipe), so about 0.63 mm/px at the spigot. Perspective: the near flange is
# magnified, so sizes read off it are reduced by about 15 %.
d = {
    "bore": Dim(52.5, "S1 photo: spigot bore about 83 px across, taken as the stated 2-inch nominal size (52.5 mm); the graphic gives no other scale", "+-12 mm"),
    "spigot_od": Dim(105.0, "S1 photo: spigot outer about 172 px, 2.07x the bore", "+-20 mm"),
    "spigot_h": Dim(25.0, "S1 photo: spigot stands about 40 px above the raised ring", "+-8 mm"),
    "plate": Dim(175.0, "S1 photo: square flange about 290 px along its top edge, reduced about 5 % for perspective", "+-35 mm"),
    "plate_t": Dim(24.0, "S1 photo: flange edge about 35 px thick", "+-8 mm"),
    "corner_r": Dim(10.0, "S1 photo: flange corners slightly rounded", "+-5 mm"),
    "ring_d": Dim(140.0, "S1 photo: raised circular land on the flange face about 275 px across", "+-28 mm"),
    "ring_h": Dim(5.0, "S1 photo: raised land is a few mm proud (shadow line)", "+-3 mm"),
    "hole_d": Dim(34.0, "S1 photo: four corner holes about 55 px across", "+-8 mm"),
    "hole_pitch": Dim(130.0, "S1 photo: holes sit about 1/8 of the side in from each edge", "+-25 mm"),
    "foot_d": Dim(165.0, "S1 photo: round bottom flange about 310 px across, nearer the camera, reduced about 15 %", "+-35 mm"),
    "foot_t": Dim(25.0, "S1 photo: round flange edge about 40 px thick", "+-8 mm"),
    "leg_d": Dim(46.0, "S1 photo: each of the two parallel legs about 75 px wide", "+-12 mm"),
    "leg_gap": Dim(48.0, "S1 photo: leg centers about 75 px apart", "+-15 mm"),
    "drop": Dim(95.0, "S1 photo: legs span about 130 px between the flange underside and the foot top, foreshortened", "+-30 mm"),
    "offset": Dim(95.0, "S1 photo: foot sits toward the camera under the flange, 'angled' tailpiece; est. from the view", "+-40 mm"),
    "tap_d": Dim(8.0, "S1 photo: small tapped holes on the flange face (two visible)", "+-3 mm"),
}
v = lambda k: float(d[k].value)
P, T = v("plate"), v("plate_t")
plate = cq.Workplane("XY").rect(P, P).extrude(T).edges("|Z").fillet(v("corner_r"))
ring = cq.Workplane("XY").workplane(offset=T).circle(v("ring_d") / 2).extrude(v("ring_h"))
spig = cq.Workplane("XY").workplane(offset=T + v("ring_h")).circle(v("spigot_od") / 2).extrude(v("spigot_h"))
body = plate.union(ring).union(spig)
hp = v("hole_pitch") / 2
for sx in (-1, 1):
    for sy in (-1, 1):
        body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(sx * hp, sy * hp).circle(v("hole_d") / 2).extrude(T + 2))
drop, off = v("drop"), v("offset")
foot_top = -drop
foot = cq.Workplane("XY").workplane(offset=foot_top - v("foot_t")).center(0, -off).circle(v("foot_d") / 2).extrude(v("foot_t"))
for sx in (-1, 1):
    a = cq.Vector(sx * v("leg_gap") / 2, -5, 3)
    b = cq.Vector(sx * v("leg_gap") / 2, -off, foot_top - 2)
    dv = b - a
    leg = cq.Workplane("XY").add(cq.Solid.makeCylinder(v("leg_d") / 2, dv.Length, a, dv.normalized()))
    body = body.union(leg)
body = body.union(foot)
# internal passage (plausible): the spigot bore down through the flange, then one slanted bore to the foot. The
# passage runs between the two legs, so a neck around it (wall 6 mm) joins them and keeps the passage enclosed; the
# legs read as its outer lobes, as in the photo.
rp = v("bore") / 2 - 3
A = cq.Vector(0, 0, 5)
B = cq.Vector(0, -off, foot_top - v("foot_t") - 1)
ax = (B - A).normalized()
neck_a = A - ax * 20  # on the passage's axis, starting inside the flange so its end cap is buried
z_foot_bottom = foot_top - v("foot_t")
neck_b = A + (B - A) * ((z_foot_bottom - 20 - A.z) / (B.z - A.z))  # same axis, run past the foot ...
nd = neck_b - neck_a
neck = cq.Workplane("XY").add(cq.Solid.makeCylinder(rp + 6, nd.Length, neck_a, nd.normalized()))
neck = neck.intersect(cq.Workplane("XY").box(400, 400, 200, centered=(True, True, False)).translate((0, 0, z_foot_bottom)))  # ... and trimmed flush with the foot's underside
body = body.union(neck)
body = body.cut(cq.Workplane("XY").workplane(offset=-5).circle(v("bore") / 2).extrude(5 + T + v("ring_h") + v("spigot_h") + 1))
dv = B - A
body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(rp, dv.Length, A, dv.normalized())))
body = body.cut(cq.Workplane("XY").workplane(offset=foot_top - v("foot_t") - 1).center(0, -off).circle(rp).extrude(v("foot_t") - 2))  # straight bore out of the foot, kept inside it
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="fmd-hunt-valve-subsafe-level-i-cuni-tailpiece", sources=S, dims=d,
    name="2-inch angled copper-nickel tailpiece with a square flange (Hunt Valve / Fairbanks Morse Defense, first AM SUBSAFE Level I part)",
    catalog_id="fmd-hunt-valve-subsafe-level-i-cuni-tailpiece",
    material="CuNi 70/30 (C71500)",
    process="Additive manufacturing of copper-nickel (process not stated), machined; SUBSAFE Level I (S1)",
    grade="C",
    grade_reason="Shape and proportions are read from one company graphic; the only scale is the stated 2-inch nominal size taken "
                 "as the spigot bore (about 83 px = 52.5 mm), so the sizes are good to about 25 %, not better. The inside is not shown.",
    plausible=["bore down the spigot and one slanted bore to the foot, enclosed by a neck that joins the two legs (the inside and the space between the legs are not visible)", "the leg and foot geometry past the view", "CuNi 70/30 density as a stand-in (S1 says only copper-nickel)"],
    pins_down=["a square flange with four corner holes, a raised round land and a short spigot with a bore", "an offset round flange below, joined by two parallel legs", "machined copper-nickel, a replacement for a casting (S1)"],
    still_guessed=["every dimension (scale from the stated 2-inch size only)", "the inside passage and the angle of the elbow", "the exact alloy (70/30 or 90/10)"],
    min_wall=6.0, min_hole=8.0,
    section_axis="x", section_at=0.0, view=(1, -1, 0.6),
    role="Pipe-end fitting (tailpiece) of a submarine valve or pipe joint; it replaces a casting and is the first AM part to meet SUBSAFE Level I (S1).",
    method="The graphic shows the part from above at an angle: a square flange with four holes, a raised round land and a spigot, and below it an offset round flange joined by two parallel legs. The 2-inch nominal size was taken as the spigot bore to scale everything; perspective reduces the near features by an estimated 15 %.",
    section_suggestion="a half section through the spigot and flange; for FT-1 the spigot with its raised land and one corner hole, at full size, is a 105 mm round, so cut a 39 mm sector or print at 0.35x",
    print_note="175 x 265 x 174 mm: no (a CuNi part; LPBF of copper-nickel is not an FT-1 material anyway). A 0.15x scale model fits D40.",
    notes="Material: the source says only copper-nickel; 70/30 (C71500) is used as the density key and is an estimate. The overall angle between the two flanges is a guess.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.3)
