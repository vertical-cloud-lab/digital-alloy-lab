"""Sandia National Laboratories: fully LPBF-printed power-flow cathode (base and tip) for pulsed-power load hardware,
tested on the Mykonos linear transformer driver at about 800 kA (S1). Sandia believes it is the first fully additive
power-flow cathode at Z-like current densities; the work aims at mass-optimized hardware that leaves less debris on
next-generation pulsed-power drivers for magnetized-liner inertial fusion (MagLIF) and other high-energy-density shots.
Grade C: slide 11's SEM section of the hollow tip carries its field width (4.702 mm), which sizes the tube (2.9 mm OD,
2.0 mm bore), and slide 11's section drawing of base and tip is scaled from that tube; the slide 13 photo of the
hardware agrees. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Hybrid metalized polymer core hardware: design and initial results for prototype mass optimized pulsed "
           "power hardware (IEEE Pulsed Power Conference 2023, slides, SAND2023-05568C, unclassified unlimited release)",
           "Sandia National Laboratories", "2023-06",
           "https://www.sandia.gov/app/uploads/sites/293/2025/04/Rose-PPC-Presentation-2023-SAND2023-05568C.pdf",
           "U.S. government work, cited only",
           "slides 2-3: next-generation drivers must run at more than twice Z's ~20 MA in ~100 ns, so load hardware must "
           "be mass optimized to limit debris; slide 7: Mykonos LTD delivers 0.5-0.9 MA in practice; slide 10: fully "
           "LPBF cathode bases with ~1 mm and 200 um walls; slide 11: third series prints both cathode base and tip by "
           "LPBF, tip solid and hollow, section drawing and photos, 'first fully additive powerflow cathode with Z-like "
           "current densities'; slide 12: as printed plus electropolish ~1.8 um Ra, mechanical polish ~0.75 um, both "
           "~0.2 um; slide 13: cathode tip transmitted ~800 kA, essentially non-perturbative for both solid and hollow "
           "cores with 500 um of 316L; slide 14: load inductance limits the peak to 750-800 kA (that shot ~775 kA)"),
]
d = {
    "tip_d": Dim(2.9, "S1 slide 11 SEM section of the hollow tip, sized by its 4.702 mm field width", "+-0.1"),
    "tip_wall": Dim(0.45, "S1 slide 11 SEM: 2.0 mm bore in the 2.9 mm tube (slide 13 says 500 um of 316L)", "+-0.05"),
    "tip_l": Dim(16.0, "S1 slide 11 drawing, scaled from the 2.9 mm tube: tube length to the flare", "+-2"),
    "flare_l": Dim(7.7, "S1 slide 11 drawing, scaled: flare from the tube to the rod", "+-1.5"),
    "rod_d": Dim(8.4, "S1 slide 11 drawing, scaled: the rod the bracket clamps (slide 13 photo)", "+-1"),
    "rod_l": Dim(22.0, "S1 slide 11 drawing, scaled: rod length shown (the drawing is cut at the right)", "+-4"),
    "base_d": Dim(104.0, "S1 slide 11 drawing, scaled from the 2.9 mm tube: cone diameter at the base", "+-10"),
    "cone_l": Dim(65.0, "S1 slide 11 drawing, scaled: cone length", "+-6"),
    "apex_d": Dim(9.4, "S1 slide 11 drawing, scaled: cone diameter where the tube leaves it", "+-1.5"),
    "shell": Dim(1.0, "S1 slide 10: the fully LPBF 'thick' cathode base had ~1 mm walls (taken for this base, est.)",
                 "+-0.5"),
    "flange_d": Dim(109.0, "S1 slide 11 drawing, scaled: lip at the cone's base", "+-10"),
    "flange_t": Dim(4.0, "est.", "+-2"),
    "n_ribs": Dim(6.0, "est.: internal ribs; the section drawing cuts webs near the base (S1 slide 11)", "+-2",
                  unit="count"),
    "cross_hole": Dim(3.0, "est.: hole for the bracket's clamping screw (slide 11 drawing, slide 13 photo)", "+-1"),
}
v = {k: x.value for k, x in d.items()}
Rb, ra, L, t = v["base_d"] / 2, v["apex_d"] / 2, v["cone_l"], v["shell"]

# axis along +x: flange at x in [-flange_t, 0], cone from x = 0 to L, then the tube, the flare and the rod
cone_out = cq.Solid.makeCone(Rb, ra, L, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
slope = (Rb - ra) / L
dt = t * math.sqrt(1 + slope * slope)  # radial offset that gives a wall of thickness t normal to the cone
cone_in = cq.Solid.makeCone(Rb - dt, ra - dt * 0.6, L - 1.0, cq.Vector(-0.01, 0, 0), cq.Vector(1, 0, 0))
body = cq.Workplane("XY").add(cone_out).cut(cq.Workplane("XY").add(cone_in))
# internal radial ribs, clipped to the cone's inside
ribs = None
for k in range(int(v["n_ribs"])):
    rib = (cq.Workplane("XY").box(L - 2, Rb, t, centered=(False, False, True)).translate((0.5, 1.5, 0))
           .rotate((0, 0, 0), (1, 0, 0), 30.0 + k * 360.0 / v["n_ribs"]))  # off the section plane
    ribs = rib if ribs is None else ribs.union(rib)
ribs = ribs.intersect(cq.Workplane("XY").add(cone_in))
body = body.union(ribs)
# flange ring with bolt holes
fl = (cq.Workplane("YZ").circle(v["flange_d"] / 2).circle(Rb - dt).extrude(v["flange_t"])
      .translate((-v["flange_t"], 0, 0)))
for k in range(6):
    a = math.radians(30 + 60 * k)
    rr = (v["flange_d"] / 2 + Rb) / 2
    fl = fl.cut(cq.Workplane("YZ").center(rr * math.cos(a), rr * math.sin(a)).circle(1.75).extrude(v["flange_t"] + 2)
                .translate((-v["flange_t"] - 1, 0, 0)))
body = body.union(fl)
# tip: the 2.9 mm tube (hollow, 0.45 mm wall), a flare and the clamped rod with its screw hole
x0 = L - 0.5
tube = cq.Workplane("XY").add(cq.Solid.makeCylinder(v["tip_d"] / 2, v["tip_l"] + 0.5, cq.Vector(x0, 0, 0),
                                                    cq.Vector(1, 0, 0)))
xf = L + v["tip_l"]
flare = cq.Workplane("XY").add(cq.Solid.makeCone(v["tip_d"] / 2, v["rod_d"] / 2, v["flare_l"], cq.Vector(xf, 0, 0),
                                                 cq.Vector(1, 0, 0)))
xr = xf + v["flare_l"]
rod = cq.Workplane("XY").add(cq.Solid.makeCylinder(v["rod_d"] / 2, v["rod_l"], cq.Vector(xr - 0.01, 0, 0),
                                                   cq.Vector(1, 0, 0)))
body = body.union(tube).union(flare).union(rod)
bore = cq.Solid.makeCylinder(v["tip_d"] / 2 - v["tip_wall"], v["tip_l"] + 2.0, cq.Vector(L - 2.0, 0, 0), cq.Vector(1, 0, 0))
xh = cq.Solid.makeCylinder(v["cross_hole"] / 2, v["rod_d"] + 2, cq.Vector(xr + 6.0, 0, -v["rod_d"] / 2 - 1),
                           cq.Vector(0, 0, 1))
body = body.cut(cq.Workplane("XY").add(bore.fuse(xh)))
assert len(body.val().Solids()) == 1 and body.val().isValid()

part = Part(
    slug="sandia-mykonos-lpbf-316l-powerflow-cathode",
    name="Sandia fully LPBF 316L power-flow cathode (base and hollow tip) tested on the Mykonos LTD at about 800 kA "
         "(grade C)",
    catalog_id="sandia-mykonos-lpbf-316l-powerflow-cathode", material="316L", process="LPBF", grade="C",
    grade_reason="slide 11's SEM section sizes the hollow tip (its field width is printed on it), and the slide's "
                 "section drawing of base and tip is scaled from that tube; the ribs, flange thickness and screw hole "
                 "are estimates.",
    sources=S, dims=d,
    plausible=["six internal ribs", "the flange's thickness and bolt holes", "the rod's screw hole"],
    pins_down=["base and tip printed by LPBF (S1)", "hollow tip with 500 um of 316L, also printed solid (S1)",
               "the tube is 2.9 mm across with a 2.0 mm bore (S1 slide 11 SEM)",
               "a hollow cone about 104 mm across and 65 mm long, then the tube, a flare and a clamped rod (S1 slide "
               "11 drawing, scaled)",
               "transmitted about 800 kA on Mykonos, essentially non-perturbative (S1)",
               "electropolished and mechanically polished to about 0.2 um Ra (S1)"],
    still_guessed=["the base's internal webs", "how the tip joins the base", "cone sizes to +-10 %"],
    min_wall=v["tip_wall"], min_hole=v["tip_d"] - 2 * v["tip_wall"], section_axis="z", section_at=0.0,
    method="Scaled from slide 11: the SEM section's 4.702 mm field width sizes the hollow tube at 2.9 mm with a 2.0 "
           "mm bore, and the section drawing, scaled from that tube, gives a 316L hollow cone 104 mm across and 65 mm "
           "long (1 mm wall, from slide 10) narrowing to 9.4 mm, on a 109 mm lip. The tube runs 16 mm, flares over "
           "7.7 mm and ends in the 8.4 mm rod the bracket clamps. Six internal ribs and the flange's bolt holes are "
           "estimates.",
    print_note="Does not fit FT-1 whole (109 mm across). A full-size piece of the tip, from the cone's apex through "
               "the hollow tube and flare to the rod, lies along the bed: it tests the 0.45 mm tube wall in 316L like "
               "the original.",
    section_suggestion="the hollow 2.9 mm tube with its flare and rod, lying flat",
    role="Cathode of the experimental high-field region of a pulsed-power load: carries the full drive current.",
    view=(0.35, -1, 0.55),
)
finish(part, body, HERE)
