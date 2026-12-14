"""A380 spoiler-actuator hydraulic valve block (Liebherr-Aerospace with TU Chemnitz and Airbus; titanium LPBF; first
3D printed primary flight control hydraulic component flown on an Airbus, 30 March 2017). Reconstruction for issue 430,
redrawn from Liebherr's photos of the printed block alone and mounted on the actuator (published by TU Chemnitz): a
cluster of cylindrical valve bores joined by curved external tubes, not a drilled rectangular block. A CC BY-SA 4.0
photo of the flight-test actuator with the printed block on Liebherr's ILA 2018 stand (Matti Blume, Wikimedia Commons,
S8, committed as ref-ila2018-spoiler-actuator.jpg) confirms that layout on the whole actuator. No dimension or scale
object is published in any of them, so the size is still an estimate (grade D).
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
    Source("S1", "World premiere: first 3D printed primary flight control component flown on an Airbus aircraft",
           "Liebherr / 3DPrint.com coverage", "2017-04-14", "https://3dprint.com/171292/3d-print-hydraulic-aircraft-part/",
           "copyrighted, cited only", "stated facts: titanium powder, laser melted, 35 % lighter than the forged block, "
           "fewer parts, flown on an A380 on 30 March 2017"),
    Source("S5", "World Premier: First Ever 3D Printed Primary Flight Control Component from Liebherr-Aerospace Flown on an "
           "Airbus Aircraft (press information)", "Liebherr-Aerospace", "2017-04",
           "https://www-assets.liebherr.com/media/bu-media/lhbu-corp/news/corp_news_2017/corp_f_2017_04/corp_13_17/corp_aer_9/liebherr-airbus-first-flight-3d-flight-control-actuator-april2017.pdf",
           "copyrighted, cited only", "same performance as the titanium-forged block, 35 % lighter, fewer parts; developed "
           "with Airbus and Chemnitz University of Technology"),
    Source("S6", "Lift off: 3D Printing for Airbus A380 Systems", "TU Chemnitz (photos credited to Liebherr-Aerospace)",
           "2017-04-27", "https://www.tu-chemnitz.de/tu/pressestelle/aktuell/7973/en",
           "copyrighted, cited only (photo copies in the private vendor cache, not committed)",
           "photo 7973-1: the printed valve block alone (cylindrical valve bores with capped ends, curved external tubes, "
           "an electrical connector boss, screwed cover pads); photo 7973-0: the block mounted under the actuator "
           "cylinder; proportions and the size estimate"),
    Source("S8", "ILA 2018, Schönefeld (1X7A5261): Spoiler actuator with 3D printed valve block", "Matti Blume, via "
           "Wikimedia Commons (photo taken on Liebherr-Aerospace's stand, ILA Berlin 2018)", "2018-04-25",
           "https://commons.wikimedia.org/wiki/File:ILA_2018,_Sch%C3%B6nefeld_(1X7A5261).jpg",
           "CC BY-SA 4.0 (author's own work)", "the complete spoiler actuator (rear eye, cylinder, rod-end clevis) "
           "with the printed valve block, its curved external tubes, capped valve ends, cover plate and yellow port "
           "cap, on a placard 'Spoiler Actuator with 3D Printed Valve Block' and 'Flying on A380 Test Aircraft'; "
           "topology check only (no scale object)"),
]
EST = "est.: no published value"
d = {
    "length": Dim(140.0, "S6 photo 7973-0: the block is about 2.3 actuator-cylinder diameters long; cylinder OD est. 60 mm", "+-40 %",
                  note="sets the scale; all other sizes are proportions of S6 photo 7973-1 times this estimate"),
    "main_od": Dim(30.0, "S6 photo 7973-1, main spool-valve cylinder about 0.21 of the block length", "+-40 %"),
    "main_bore": Dim(14.0, EST + "; spool bore", "+-40 %"),
    "aux_od": Dim(24.0, "S6 photo 7973-1, second parallel valve cylinder about 0.17 of the length", "+-40 %"),
    "aux_bore": Dim(10.0, EST, "+-40 %"),
    "cross_od": Dim(26.0, "S6 photo 7973-1, the two capped cross valves (red caps) about 0.19 of the length", "+-40 %"),
    "cross_bore": Dim(12.0, EST, "+-40 %"),
    "conn_od": Dim(22.0, "S6 photo 7973-1, electrical connector boss (yellow cap) about 0.16 of the length", "+-40 %"),
    "tube_od": Dim(10.0, "S6 photo 7973-1, curved external tubes about 0.07 of the length", "+-40 %"),
    "tube_bore": Dim(6.0, EST + "; leaves a 2 mm tube wall", "+-40 %"),
    "tab_t": Dim(6.0, EST + "; mounting tabs", "+-50 %"),
    "bolt_dia": Dim(6.5, EST + "; 1/4 in or M6 bolt clearance", "+-30 %"),
}
v = lambda k: float(d[k].value)
L = v("length")


def strut(p, q, r):
    """Cylinder of radius r between points p and q (mm)."""
    p = cq.Vector(*p); q = cq.Vector(*q)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (q - p).Length, p, q - p))


def arc_tube(p1, p2, p3, r):
    """Solid tube of radius r swept along the 3-point arc p1-p2-p3."""
    e = cq.Edge.makeThreePointArc(cq.Vector(*p1), cq.Vector(*p2), cq.Vector(*p3))
    path = cq.Wire.assembleEdges([e])
    t = e.tangentAt(0)
    ref = cq.Vector(0, 0, 1) if abs(t.z) < 0.9 else cq.Vector(1, 0, 0)
    xd = ref.cross(t).normalized()
    prof = cq.Workplane(cq.Plane(origin=cq.Vector(*p1), xDir=xd, normal=t)).circle(r)
    return prof.sweep(cq.Workplane("XY").add(path))


# x along the block, y across, z up from the face that seats against the actuator
zA, zB, zC = 0.5 * v("main_od"), 0.5 * v("aux_od") + 2, 0.5 * v("cross_od") + 1
yB = 0.5 * v("main_od") + 0.5 * v("aux_od") + 6
xC = 0.32 * L
parts = [
    strut((-L / 2, 0, zA), (L / 2, 0, zA), v("main_od") / 2),                       # main spool valve
    strut((-0.36 * L, yB, zB), (0.36 * L, yB, zB), v("aux_od") / 2),                # second valve
    strut((-xC, -0.20 * L, zC), (-xC, yB + 6, zC), v("cross_od") / 2),              # cross valve 1 (red cap)
    strut((xC, -0.20 * L, zC), (xC, yB + 6, zC), v("cross_od") / 2),                # cross valve 2 (red cap)
    strut((0.07 * L, 0.55 * yB, 0), (0.07 * L, 0.55 * yB, 2.6 * zA), v("conn_od") / 2),  # connector boss
]
body = parts[0]
for p_ in parts[1:]:
    body = body.union(p_)
# curved external tubes (fluid passages routed outside the valve bodies)
to, tb = v("tube_od") / 2, v("tube_bore") / 2
arcs = [((-0.20 * L, 0, 2 * zA - 2), (-0.12 * L, 0.5 * yB, 2 * zA + 12), (-0.04 * L, yB, 2 * zB - 2)),
        ((-xC, 0.25 * yB, 2 * zC - 2), (-0.18 * L, 0.6 * yB, 2 * zC + 14), (0.07 * L - 6, 0.55 * yB, 2.2 * zA)),
        ((0.15 * L, 0, 2 * zA - 2), (0.24 * L, 0.45 * yB, 2 * zA + 10), (xC - 6, yB, 2 * zB - 1))]
for a in arcs:
    body = body.union(arc_tube(*a, to))
for a in arcs:
    body = body.cut(arc_tube(*a, tb))
# mounting tabs with bolt holes at the ends of the main valve and under cross valve 1
for (x, y) in ((-L / 2 + 8, -0.5 * v("main_od") - 7), (L / 2 - 8, -0.5 * v("main_od") - 7), (-xC, yB + 16)):
    tab = cq.Workplane("XY").center(x, y).rect(16, 22).extrude(v("tab_t"))
    tab = tab.union(cq.Workplane("XY").center(x, (y + (0 if y > 0 else 0)) * 0.6).rect(10, abs(y) * 0.8 + 4).extrude(v("tab_t")))
    body = body.union(tab).cut(cq.Workplane("XY").workplane(offset=-1).center(x, y).circle(v("bolt_dia") / 2).extrude(v("tab_t") + 2))
# valve bores (blind from the capped ends) and the connector seat
body = body.cut(strut((-L / 2 - 1, 0, zA), (L / 2 - 12, 0, zA), v("main_bore") / 2))
body = body.cut(strut((-0.36 * L - 1, yB, zB), (0.30 * L, yB, zB), v("aux_bore") / 2))
for x in (-xC, xC):
    body = body.cut(strut((x, -0.20 * L - 1, zC), (x, yB - 4, zC), v("cross_bore") / 2))
body = body.cut(strut((0.07 * L, 0.55 * yB, 2.6 * zA - 14), (0.07 * L, 0.55 * yB, 2.6 * zA + 1), 7.0))

part = Part(
    slug="a380-liebherr-spoiler-actuator-valve-block",
    name="A380 spoiler actuator valve block (Liebherr, titanium LPBF; valve bores and curved tubes, size estimated)",
    catalog_id="a380-liebherr-spoiler-actuator-valve-block", material="Ti-6Al-4V", process="LPBF",
    grade="D",
    grade_reason="topology from Liebherr's photos of the printed block alone and on the actuator (S6), confirmed on the "
                 "whole flight-test actuator by an openly licensed ILA 2018 photo (S8): cylindrical valve "
                 "bores with capped ends, joined by curved external tubes, with a connector boss and screwed cover pads. "
                 "No dimension or scale object is published (S8 has none either: only the placard and the actuator); the 140 mm length is estimated from the block's size "
                 "relative to the actuator cylinder (+-40 %) and every other size is a photo proportion times that "
                 "estimate. Bores and tube walls are estimates.",
    sources=S, dims=d,
    plausible=["the internal bores, their depths and the tube bores (none visible)", "the routing of the three tubes "
               "(S6 shows several; three representative arcs are drawn)", "the mounting tabs and hole size"],
    pins_down=["the topology: a near-net manifold of cylindrical valve bores (two parallel, two crossing) tied together "
               "by curved external tubes, with an electrical connector boss, rather than a drilled block (S6, S8)",
               "proportions of the valve cylinders to the block (+-15 %)"],
    still_guessed=["the absolute size (no scale object; 140 mm from the actuator proportion and an assumed 60 mm "
                   "cylinder)", "bores, wall and tube thickness, port sizes, the exact valve layout and tube count",
                   "Ti-6Al-4V (S1 says titanium powder)"],
    min_wall=(v("tube_od") - v("tube_bore")) / 2, min_hole=v("tube_bore"), section_axis="y", view=(1, -1.3, 1.0),
    images=[("ref-ila2018-spoiler-actuator.jpg", "S8", "CC BY-SA 4.0 (Matti Blume, Wikimedia Commons)",
             "the A380 flight-test spoiler actuator with the printed valve block on Liebherr's ILA 2018 stand "
             "(960 px copy of the Commons file)")],
    role="Hydraulic valve block of the A380 spoiler actuator (primary flight control): it carries the actuator's control "
         "valves and routes hydraulic fluid between them and the cylinder it is mounted under. Liebherr printed it in "
         "titanium with TU Chemnitz and Airbus; it performs like the forged block, is 35 % lighter with fewer parts "
         "(S1, S5) and flew on an A380 on 30 March 2017.",
    method="""
1. S6 (TU Chemnitz's release, photos credited to Liebherr-Aerospace) shows the printed block alone and mounted under
   the actuator cylinder. The block is a cluster of cylindrical valve bores with capped ends (two parallel, two
   crossing them), joined by curved external tubes, with a round electrical connector boss and screwed cover pads.
   This replaces the first version's drilled rectangular block.
2. No scale object appears and no size is published. In the actuator photo the block is about 2.3 cylinder diameters
   long; with an assumed 60 mm cylinder that gives 140 mm (+-40 %).
3. Valve, boss and tube diameters are proportions read off the block photo times that length. Three representative
   tube arcs are drawn; bores, depths and walls are estimates.
4. Upgrade pass (2026-12-13): an openly licensed photo of the same flight-test actuator on Liebherr's ILA 2018 stand
   (S8, CC BY-SA 4.0, committed as ref-ila2018-spoiler-actuator.jpg) shows the printed block in place between the
   rear eye and the rod-end clevis, with its curved tubes, capped valve ends, cover plate and yellow port cap. It
   confirms the S6 topology, but it has no scale object (only the placard and the 3D printed stand), and no
   dimension of the actuator is published, so the size stays an estimate and the grade stays D.
""",
    section_suggestion="one valve cylinder with a curved tube root: an 11 mm slice, about 100 x 50 mm, at full size on T3",
    print_note="""
At an estimated 140 x 100 x 45 mm the block is far taller than FT-1's builds; the whole part fits only at about 0.2x,
where the 2 mm tube walls fall below FT-1's limits. A useful full-size print is a slice through one valve cylinder and
the root of a curved tube (about 100 x 50 x 11 mm on T3), which tests the near-net tube walls and the self-supporting
tube arches. Titanium is the real material; AlSi10Mg is a shape check only.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
