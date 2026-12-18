"""Sandia National Laboratories: fully LPBF-printed power-flow cathode (base and tip) for pulsed-power load hardware,
tested on the Mykonos linear transformer driver at about 800 kA (S1). Sandia believes it is the first fully additive
power-flow cathode at Z-like current densities; the work aims at mass-optimized hardware that leaves less debris on
next-generation pulsed-power drivers for magnetized-liner inertial fusion (MagLIF) and other high-energy-density shots.
Grade D: only the material, the process, the hollow tip's 500 um wall and the shot currents are stated; the shape here
is a stand-in drawn from the slide photos (no dimensions are published).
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
    "tip_wall": Dim(0.5, "S1 slide 13: hollow tip with 500 um of 316L", "+-0"),
    "shell": Dim(1.0, "S1 slide 10: the fully LPBF 'thick' cathode base had ~1 mm walls (taken for this base, est.)",
                 "+-0.5"),
    "base_d": Dim(100.0, "est.: cone base diameter from the slide photos", "+-30"),
    "cone_l": Dim(45.0, "est.: cone length", "+-15"),
    "apex_d": Dim(8.0, "est.: cone diameter at the neck", "+-3"),
    "neck_l": Dim(10.0, "est.: neck length", "+-5"),
    "tip_d": Dim(3.0, "est.: tip outer diameter (S1 slide 11 micrograph of the hollow tip)", "+-1.5"),
    "tip_l": Dim(25.0, "est.: tip length in the experimental high-field region", "+-10"),
    "flange_d": Dim(110.0, "est.: mounting flange", "+-20"),
    "flange_t": Dim(5.0, "est.", "+-2"),
    "n_ribs": Dim(6.0, "est.: internal ribs seen in the section drawing (S1 slide 11)", "+-2", unit="count"),
}
v = {k: x.value for k, x in d.items()}
Rb, ra, L, t = v["base_d"] / 2, v["apex_d"] / 2, v["cone_l"], v["shell"]

# axis along +x: flange at x in [-flange_t, 0], cone from x = 0 to L, neck, short taper, then the hollow tip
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
    fl = fl.cut(cq.Workplane("YZ").center(rr * math.cos(a), rr * math.sin(a)).circle(2.75).extrude(v["flange_t"] + 2)
                .translate((-v["flange_t"] - 1, 0, 0)))
body = body.union(fl)
# neck, taper and hollow tip (closed at the far end)
x0 = L
neck = cq.Workplane("YZ").circle(ra).extrude(v["neck_l"]).translate((x0 - 0.5, 0, 0))
taper = cq.Workplane("XY").add(cq.Solid.makeCone(ra, v["tip_d"] / 2, 3.0, cq.Vector(x0 + v["neck_l"] - 0.5, 0, 0),
                                                 cq.Vector(1, 0, 0)))
xt = x0 + v["neck_l"] + 2.5
tip = cq.Workplane("YZ").circle(v["tip_d"] / 2).extrude(v["tip_l"]).translate((xt, 0, 0))
tip = tip.cut(cq.Workplane("YZ").circle(v["tip_d"] / 2 - v["tip_wall"]).extrude(v["tip_l"] - v["tip_wall"] - 1.0)
              .translate((xt + 1.0, 0, 0)))
body = body.union(neck).union(taper).union(tip)
assert len(body.val().Solids()) == 1 and body.val().isValid()

part = Part(
    slug="sandia-mykonos-lpbf-316l-powerflow-cathode",
    name="Sandia fully LPBF 316L power-flow cathode (base and hollow tip) tested on the Mykonos LTD at about 800 kA "
         "(stand-in shape)",
    catalog_id="sandia-mykonos-lpbf-316l-powerflow-cathode", material="316L", process="LPBF", grade="D",
    grade_reason="the material, process, the hollow tip's 500 um wall, the ~1 mm walls of the printed bases and the shot "
                 "currents are stated (S1); no dimensions are published, so the shape is a stand-in from the photos.",
    sources=S, dims=d,
    plausible=["a 100 mm hollow cone with six internal ribs and a 110 mm flange",
               "a 3 mm hollow tip 25 mm long on a short neck"],
    pins_down=["base and tip printed by LPBF (S1)", "hollow tip with 500 um of 316L, also printed solid (S1)",
               "transmitted about 800 kA on Mykonos, essentially non-perturbative (S1)",
               "electropolished and mechanically polished to about 0.2 um Ra (S1)"],
    still_guessed=["every outside dimension", "rib layout", "how the tip joins the base"],
    min_wall=v["tip_wall"], min_hole=v["tip_d"] - 2 * v["tip_wall"], section_axis="z", section_at=0.0,
    method="Stand-in: a 316L hollow cone 100 mm across and 45 mm long with a 1 mm wall and six 1 mm internal ribs, on a "
           "110 mm flange with six bolt holes. An 8 mm neck and a short taper lead to a 3 mm tip, 25 mm long, hollow "
           "with a 0.5 mm wall and closed at its end.",
    print_note="Does not fit FT-1 whole (110 mm flange). A full-size piece of the neck and hollow tip is cut (print/), "
               "lying along the bed: it tests the 0.5 mm tube wall and the closed tip end, in 316L like the original.",
    section_suggestion="the neck and the hollow 3 mm tip, lying flat",
    role="Cathode of the experimental high-field region of a pulsed-power load: carries the full drive current.",
    view=(0.35, -1, 0.55),
)
finish(part, body, HERE)
