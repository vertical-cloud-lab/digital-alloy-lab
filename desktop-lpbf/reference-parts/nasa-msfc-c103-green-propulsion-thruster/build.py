"""NASA MSFC additively manufactured C103 (Nb-10Hf-1Ti) green-propulsion thruster and thrust stand-off, for 1 N
AF-M315E-class thrusters (printed by Castheon on a GE Concept Laser M2; hot-fire tested, TRL 3 to 5).
Reconstruction for issue 430: both printed parts as shown in S1 Fig. 14, scaled by assuming the stand-off's six
bolt holes are #4 clearance (grade D). Every number is a Dim with its source; run with the CadQuery env:
python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PX = 0.112 / 0.5  # mm per px in the 335 px S1 Fig. 14 image, from the #4 bolt holes (14 px = 3.1 mm), +-30 %
S = [
    Source("S1", "Additive Manufacture of Refractory Alloy C103 for Propulsion Applications (AIAA 2020-3500)",
           "NASA MSFC (Mireles, Rodriguez), Castheon Inc. (Gao), ATI Specialty Alloys (Philips)", "2020",
           "https://ntrs.nasa.gov/citations/20205003679", "NTRS copy GOV_PERMITTED (public use permitted); Fig. 14 "
           "committed", "Fig. 14 photo of the printed thruster (chamber, nozzle, mounting cup) and stand-off (six-hole "
           "base, legs, top boss, feed tube); GE Concept Laser M2 at Castheon (80 um spot); maximum unsupported "
           "overhang 40-45 deg; hot-fire tests; TRL 3 to 5"),
    Source("S2", "Additive Manufacture of Refractory Metal Green Propulsion Thrusters (abstract)",
           "NASA MSFC (Mireles, Cavender, Perry, McKinney)", "2020", "https://ntrs.nasa.gov/citations/20205011825",
           "US government work (cited only)",
           "C103, Mo and W reaction chambers and thrust stand-offs plus iridium ultra-fine lattice catalysts for 1 N "
           "green propulsion thrusters"),
]
d = {
    "bolt_hole": Dim(3.1, "est.: #4 clearance; 14 px in S1 Fig. 14", "+-0.5 mm", note="sets the photo scale (0.224 mm/px)"),
    "chamber_od": Dim(65 * PX, "S1 Fig. 14, chamber 65 px across", "+-30 %"),
    "chamber_len": Dim(130 * PX, "S1 Fig. 14, chamber from the cup's rim to the convergent, 130 px", "+-30 %"),
    "nozzle_exit_od": Dim(55 * PX, "S1 Fig. 14, nozzle exit 55 px", "+-30 %"),
    "nozzle_len": Dim(62 * PX, "S1 Fig. 14, cone 62 px long", "+-30 %"),
    "throat_od": Dim(14 * PX, "S1 Fig. 14, neck 14 px across", "+-40 %"),
    "throat_id": Dim(0.8, "est.: 1 N (S2) at about 200 psia chamber pressure needs a throat near 0.8 mm", "+-0.3 mm"),
    "cup_od": Dim(125 * PX, "S1 Fig. 14, mounting cup 125 px", "+-30 %"),
    "cup_h": Dim(122 * PX, "S1 Fig. 14, cup 122 px tall", "+-30 %"),
    "wall": Dim(0.8, "plausible thin chamber wall, not published", "unknown"),
    "so_base_across": Dim(170 * PX, "S1 Fig. 14, stand-off base about 170 px across the bolt bosses", "+-30 %"),
    "so_height": Dim(260 * PX, "S1 Fig. 14, stand-off 260 px tall", "+-30 %"),
    "so_leg_w": Dim(15 * PX, "S1 Fig. 14, legs about 15 px wide", "+-30 %"),
    "so_top_od": Dim(70 * PX, "S1 Fig. 14, top boss 70 px", "+-30 %"),
    "feed_tube_od": Dim(8 * PX, "S1 Fig. 14, central tube about 8 px", "+-40 %"),
}
# ---- thruster: chamber, convergent, throat, conical nozzle, inside a mounting cup (axis Z, cup bottom at z = 0)
co, cl = d["chamber_od"].value, d["chamber_len"].value
ne, nl = d["nozzle_exit_od"].value, d["nozzle_len"].value
to, ti, w = d["throat_od"].value, d["throat_id"].value, d["wall"].value
cuo, cuh = d["cup_od"].value, d["cup_h"].value
z_ch0 = 4.0                    # chamber starts just above the cup floor (plausible)
z_ch1 = cuh + cl               # end of the cylinder
z_th = z_ch1 + 4.0             # throat
z_ex = z_th + nl               # nozzle exit
outer_prof = [(0, z_ch0), (co / 2, z_ch0), (co / 2, z_ch1), (to / 2, z_th), (ne / 2, z_ex), (0, z_ex)]
inner_prof = [(0, z_ch0 + 1.5), (co / 2 - w, z_ch0 + 1.5), (co / 2 - w, z_ch1 - 0.4), (ti / 2, z_th),
              (ne / 2 - w * 0.75, z_ex + 0.01), (0, z_ex + 0.01)]
rev = lambda pts: cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
thr = rev(outer_prof).cut(rev(inner_prof))
cup = (cq.Workplane("XY").circle(cuo / 2).extrude(cuh)
       .cut(cq.Workplane("XY").workplane(offset=2.0).circle(cuo / 2 - 1.2).extrude(cuh)))
cup = cup.union(cq.Workplane("XY").workplane(offset=-6).circle(0.6 * cuo / 2).circle(0.6 * cuo / 2 - 1.2).extrude(6.01))
cup = cup.cut(cq.Workplane("XY").workplane(offset=-1).circle(1.0).extrude(4))   # feed port (plausible)
thruster = cup.union(thr)

# ---- stand-off: six-boss base plate, three legs to a top boss, central feed tube (placed beside the thruster)
ba, sh, lw = d["so_base_across"].value, d["so_height"].value, d["so_leg_w"].value
tod, ft = d["so_top_od"].value, d["feed_tube_od"].value
bh = d["bolt_hole"].value
rb = ba / 2 - 3.0
base = cq.Workplane("XY").polygon(6, ba - 4).extrude(2.5)
base = base.union(cq.Workplane("XY").polarArray(rb, 0, 360, 6).circle(3.0).extrude(4.0))
base = base.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(rb, 0, 360, 6).circle(bh / 2).extrude(7))
top = cq.Workplane("XY").workplane(offset=sh - 6).circle(tod / 2).extrude(3.0)
top = top.union(cq.Workplane("XY").workplane(offset=sh - 3).circle(tod / 2 - 2.0).extrude(3.0))
top = top.cut(cq.Workplane("XY").workplane(offset=sh - 7).circle(0.5).extrude(8))  # injector orifice (plausible)
so = base.union(top)
r_foot, r_head = ba / 2 - 5.0, tod / 2 - 1.5
for k in range(3):
    a = math.radians(30 + k * 120)
    p0 = cq.Vector(r_foot * math.cos(a), r_foot * math.sin(a), 2.0)
    p1 = cq.Vector(r_head * math.cos(a), r_head * math.sin(a), sh - 5.0)
    L = (p1 - p0).Length
    leg = cq.Solid.makeBox(lw, lw, L, cq.Vector(-lw / 2, -lw / 2, 0))
    ax = cq.Vector(0, 0, 1).cross((p1 - p0).normalized())
    ang = math.degrees(math.asin(min(1.0, ax.Length)))
    leg = leg.rotate(cq.Vector(0, 0, 0), ax, ang) if ax.Length > 1e-9 else leg
    so = so.union(cq.Workplane("XY").add(leg.translate(p0)))
so = so.union(cq.Workplane("XY").workplane(offset=2.0).circle(ft / 2).circle(ft / 2 - 0.4).extrude(sh - 7.0))
so = so.translate((cuo / 2 + ba / 2 + 8.0, 0, 0))

assy = cq.Workplane("XY").add(cq.Compound.makeCompound([thruster.val(), so.val()]))

part = Part(
    slug="nasa-msfc-c103-green-propulsion-thruster",
    name="NASA MSFC AM C103 green-propulsion thruster and thrust stand-off (1 N class)",
    catalog_id="nasa-msfc-c103-green-propulsion-thruster",
    material="C103",
    process="LPBF (GE Concept Laser M2 at Castheon)",
    grade="D",
    grade_reason="both parts' layout and proportions come from S1 Fig. 14 (a photo), but the only scale is an assumed "
                 "#4 clearance for the stand-off's bolt holes (+-30 %); walls and internals are plausible.",
    sources=S,
    dims=d,
    plausible=["0.8 mm chamber and nozzle walls; the 0.8 mm throat (from the 1 N class, S2)", "the injector orifice, "
               "feed port and the mounting cup's lower spigot", "three stand-off legs (the photo shows at least three)",
               "the catalyst bed (S2: iridium ultra-fine lattice) is not drawn"],
    pins_down=["two printed C103 parts: a chamber with a conical nozzle seated in a mounting cup, and a truss "
               "stand-off with a six-bolt base, legs, a top boss and a central feed tube (S1 Fig. 14)",
               "1 N green-propellant class (S2); C103 by L-PBF on a Concept Laser M2 (S1)"],
    still_guessed=["absolute scale (hinges on the bolt size)", "all wall thicknesses and internal geometry",
                   "how the stand-off and the thruster join"],
    min_wall=d["wall"].value,
    min_hole=d["throat_id"].value,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.4, 0.7),
    role="Reaction chamber and thermal stand-off of a 1 N-class green monopropellant (AF-M315E-type) thruster developed "
         "at NASA Marshall: the stand-off holds the hot chamber off the valve and spacecraft through thin legs, and "
         "the chamber holds the catalyst bed (S2: printed iridium lattice catalysts). Printed in the niobium alloy "
         "C103, they were hot-fire tested and moved AM C103 from TRL 3 to 5 at an order of magnitude lower material "
         "cost than machining from bar (S1).",
    method="""
1. S1 Fig. 14 (335 px photo) shows both parts side by side. The stand-off's six bolt holes (14 px) are taken as #4
   clearance (3.1 mm), giving 0.224 mm/px (+-30 %).
2. Read off Fig. 14: chamber 65 px wide and 130 px long above the cup, nozzle 55 px at the exit and 62 px long,
   neck 14 px, cup 125 x 122 px; stand-off 170 px across the bolt bosses and 260 px tall, legs 15 px, top boss
   70 px, central tube 8 px.
3. The throat bore (0.8 mm) follows from 1 N at about 200 psia; walls are plausible.
""",
    section_suggestion="the whole thruster (about 28 x 28 x 74 mm) at 0.2x on the D25 sleeve, or a full-size 11 mm-tall slice of the stand-off base with its six bolt bosses (38 mm across) on the D40 plate",
    print_note="""
Both parts are small: the thruster is about 28 mm across and 74 mm tall, the stand-off about 38 mm across and 58 mm
tall. Neither fits FT-1's 11-15 mm build heights whole at full size. The stand-off base with its bosses and the
feet of the legs (an 11 mm-tall slice, 38 mm across) fits the D40 plate at full size; the whole stand-off at 0.25x
fits the D25 sleeve as a strut-overhang test (S1 found 40-45 deg the limit for unsupported C103 overhangs). C103
itself is not an FT-1 alloy; 316L stands in for geometry checks.
""",
    images=[("ref-ntrs-20205003679-fig14.jpg", "S1", "US government work, public use permitted (NTRS GOV_PERMITTED)",
             "S1 Fig. 14, the printed C103 thruster (left) and stand-off (right)")],
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.02, angtol=0.15)
