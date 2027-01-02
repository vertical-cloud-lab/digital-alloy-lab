"""JET's ITER-like first mirror test assembly: the multi-cone aperture block, printed by SLM in Inconel 718. One piece
bolts to the front of the mirror housing and carries three thin-walled funnels in front of three pairs of molybdenum
mirrors: two trapezoidal funnels that mimic the cut-outs in ITER's diagnostic first wall (A looks up the chamber, B
looks toroidally toward the outer poloidal limiter) and a simple orifice with a cone (C, looking down). The funnels
have no other structural role; they are inertially cooled, and their 3 mm walls reach about 1000 C under JET's
300 kW/m2, 20 s design load. Installed by remote handling in the 2014-15 shutdown and exposed through ILW-3.
Grade C: the layout and shapes come from S1 fig. 1 (labeled CAD) and fig. 4 (in-vessel photo), scaled against the
13-15 cm recess of the mirrors behind the assembly's front edge (S2); the 3 mm wall is stated (S1). Every other size
is scaled or estimated.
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
    Source("S1", "Engineering design and analysis of an ITER-like first mirror test assembly on JET (EUROfusion "
           "pre-print NJOC-CP(16) 15442; SOFT 2016, Fusion Engineering and Design, 2017)",
           "CCFE (now UKAEA) with the ITER Organization and partner universities", "2016",
           "https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/NJOCCP16_15442_submitted.pdf",
           "EUROfusion open pre-print; journal version https://doi.org/10.1016/j.fusengdes.2016.12.016",
           "fig. 1: exploded CAD (base plate, support, mirror housing, multi-cone apertures in Inconel 718; 8.75 kg); "
           "fig. 4: the assembly in JET; text: cone walls no thinner than 3 mm (peak near 1000 C at 300 kW/m2 for "
           "20 s), SLM on an M270 machine (270 x 270 mm table, about 30 um layers), cones chosen for SLM because they "
           "could not be machined; tensile, fatigue, outgassing and porosity qualification"),
    Source("S2", "First mirror erosion-deposition studies in JET using an ITER-like mirror test assembly (Nuclear Fusion "
           "61 (2021) 046022)", "KTH with JET contributors (EUROfusion)", "2021-03",
           "https://doi.org/10.1088/1741-4326/abdb92", "CC BY",
           "three apertures (A and B trapezoidal, C a simple orifice) in front of six Mo mirrors; mirrors 13-15 cm "
           "behind the assembly's front edge; exposure through ILW-3 (4416 pulses, 23.4 h of plasma)"),
]
d = {
    "wall": Dim(3.0, "S1: cone walls cannot be thinner than 3 mm (peak temperature near 1000 C)", "+-0 (stated minimum)"),
    "recess": Dim(140.0, "S2: mirrors 13-15 cm behind the assembly's front edge; the funnels reach about this far in "
                  "front of the plate", "+-10"),
    "plate_w": Dim(100.0, "scaled from S1 figs. 1 and 4: back plate about as wide as the mirror housing", "+-20"),
    "plate_h": Dim(160.0, "scaled from S1 figs. 1 and 4 against the 140 mm recess", "+-30"),
    "plate_t": Dim(6.0, "est.: back plate bolted to the mirror housing, at least the 3 mm wall", "+-3"),
    "tilt": Dim(35.0, "est.: funnel axes tilted from the plate normal (A up, B toroidally, C down), from S1 fig. 1",
                "+-10", unit="deg"),
    "a_len": Dim(130.0, "scaled: funnel A's length along its axis, so its front edge is about 125 mm in front of the "
                 "plate (S2's recess less the housing)", "+-25"),
    "a_long": Dim(100.0, "scaled from S1 fig. 4: long side of A's trapezoidal mouth", "+-30"),
    "a_short": Dim(60.0, "scaled from S1 fig. 4: short side of A's mouth", "+-20"),
    "a_h": Dim(60.0, "scaled from S1 fig. 1: A's mouth height", "+-20"),
    "b_len": Dim(100.0, "est.: funnel B (not visible in S1's figures), smaller than A", "+-30"),
    "b_long": Dim(60.0, "est.", "+-20"),
    "b_short": Dim(36.0, "est.", "+-15"),
    "b_h": Dim(40.0, "est.", "+-15"),
    "c_len": Dim(100.0, "scaled from S1 figs. 1 and 4: the lower cone", "+-25"),
    "c_dia": Dim(70.0, "scaled from S1 figs. 1 and 4: the lower cone's mouth (a half-disk in the photo)", "+-20"),
    "throat_w": Dim(10.0, "est.: pinhole size not stated (S1 says only that it is ITER-relevant)", "+-5"),
    "throat_h": Dim(5.0, "est.", "+-3"),
    "throat_dia": Dim(10.0, "est.: orifice C", "+-5"),
    "bolt": Dim(6.6, "est.: four clearance holes for M6 screws into the mirror housing", "+-1"),
}
v = {k: x.value for k, x in d.items()}
t = v["wall"]


def trap(wp, long, short, h, grow=0.0):
    """Trapezoid in the local XY plane, parallel sides along y: the long side at -x, the short side at +x
    (grow: outward offset)."""
    return wp.polyline([(-h / 2 - grow, -long / 2 - grow), (-h / 2 - grow, long / 2 + grow),
                        (h / 2 + grow, short / 2 + grow), (h / 2 + grow, -short / 2 - grow)]).close()


def rect(wp, w, h, grow=0.0):
    return wp.rect(h + 2 * grow, w + 2 * grow)


def funnel_trap(L, long, short, h):
    outer = trap(rect(cq.Workplane("XY"), v["throat_w"], v["throat_h"], t).workplane(offset=L), long, short, h, t).loft(ruled=True)
    inner = trap(rect(cq.Workplane("XY").workplane(offset=-0.01), v["throat_w"], v["throat_h"]).workplane(offset=L + 0.02),
                 long, short, h).loft(ruled=True)
    neck = cq.Workplane("XY").rect(v["throat_h"], v["throat_w"]).extrude(-(v["plate_t"] * 3))
    return outer.cut(inner), neck


def funnel_halfcone(L, dia):
    """A cone shell cut along its axis; the kept half (local x >= 0) is closed on the cut side by a flat wall."""
    r0, r1 = v["throat_dia"] / 2, dia / 2
    outer = cq.Workplane("XY").circle(r0 + t).workplane(offset=L).circle(r1 + t).loft(ruled=True)
    inner = (cq.Workplane("XY").workplane(offset=-0.01).circle(r0).workplane(offset=L + 0.02).circle(r1)
             .loft(ruled=True))
    half = cq.Workplane("XY").box(2 * r1 + 4 * t, 2 * r1 + 4 * t, L + 2, centered=(False, True, False)).translate((0, 0, -1))
    shell = outer.cut(inner).intersect(half)
    flat = outer.intersect(cq.Workplane("XY").box(t, 2 * r1 + 4 * t, L + 2, centered=(False, True, False))
                           .translate((-t, 0, -1)))
    neck = cq.Workplane("XY").circle(r0).extrude(-(v["plate_t"] * 3))
    return shell.union(flat), neck


def place(shape, rot_y, rot_z, at):
    return shape.rotate((0, 0, 0), (0, 1, 0), rot_y).rotate((0, 0, 0), (0, 0, 1), rot_z).translate(at)


tilt = v["tilt"]
plate = cq.Workplane("XY").box(v["plate_t"], v["plate_w"], v["plate_h"]).translate((-v["plate_t"] / 2, 0, 0))
body = plate
# A: upper trapezoidal funnel, looking up the chamber
fa, na = funnel_trap(v["a_len"], v["a_long"], v["a_short"], v["a_h"])
pa = (0, 0, v["plate_h"] / 2 - 35)
body = body.union(place(fa, 90 - tilt, 0, pa)).cut(place(na, 90 - tilt, 0, pa))
# B: toroidal trapezoidal funnel, looking toward the outer poloidal limiter
fb, nb = funnel_trap(v["b_len"], v["b_long"], v["b_short"], v["b_h"])
pb = (0, 0, 0)
body = body.union(place(fb, 90, -tilt, pb)).cut(place(nb, 90, -tilt, pb))
# C: lower orifice with a half cone, looking down
fc, nc = funnel_halfcone(v["c_len"], v["c_dia"])
pc = (0, 0, -v["plate_h"] / 2 + 35)
body = body.union(place(fc, 90 + tilt, 0, pc)).cut(place(nc, 90 + tilt, 0, pc))
# four bolt holes to the mirror housing
for yy in (-v["plate_w"] / 2 + 8, v["plate_w"] / 2 - 8):
    for zz in (-v["plate_h"] / 2 + 8, v["plate_h"] / 2 - 8):
        body = body.cut(cq.Workplane("YZ").circle(v["bolt"] / 2).extrude(30, both=True).translate((0, yy, zz)))

part = Part(
    slug="jet-slm-inconel718-iter-like-first-mirror-aperture-cones",
    name="JET ITER-like first mirror test: multi-cone aperture block (SLM Inconel 718)",
    catalog_id="jet-slm-inconel718-iter-like-first-mirror-aperture-cones", material="IN718", process="LPBF",
    grade="C",
    grade_reason="The layout (a plate with two trapezoidal funnels and an orifice cone) and the shapes are taken from "
                 "S1's labeled CAD (fig. 1) and in-vessel photo (fig. 4), scaled against the stated 13-15 cm recess of "
                 "the mirrors (S2); the 3 mm wall is stated (S1). Mouth, throat and plate sizes are scaled or "
                 "estimated, and funnel B is not visible in the figures.",
    sources=S, dims=d,
    plausible=["funnel B's size and direction (S2 says only that it is trapezoidal and looks toward the outer "
               "poloidal limiter)", "the throat sizes (pinholes 10 x 5 mm and 10 mm)",
               "funnel C drawn as a half cone closed by a flat wall, as the photo suggests",
               "the 35-degree axis tilts", "the four bolt holes"],
    pins_down=["one SLM Inconel 718 piece carrying three apertures: two trapezoidal (A up, B toroidal) and one "
               "simple orifice (C, down), in front of six Mo mirrors (S1, S2)",
               "walls no thinner than 3 mm, near 1000 C at the 300 kW/m2, 20 s design load (S1)",
               "mirrors 13-15 cm behind the assembly's front edge (S2)",
               "no cooling: the block radiates to the 200 C vessel (S1)"],
    still_guessed=["every outer size (scaled from figures, +-20-30 %)", "the throat (pinhole) sizes",
                   "how the funnels meet the plate", "the mirror housing and holders behind the plate (not part "
                   "of this piece)"],
    min_wall=t, min_hole=v["throat_h"], section_axis="y", section_at=0.0,
    method="A 6 mm plate, 100 x 160 mm; funnel A is a ruled loft from a 10 x 5 mm throat to a 100/60 x 60 mm "
           "trapezoidal mouth 130 mm along an axis tilted 35 degrees up; B is a smaller trapezoid tilted 35 degrees "
           "toroidally; C is a half cone from a 10 mm orifice to a 70 mm half-disk mouth, tilted 35 degrees down and closed by a "
           "flat wall on its upper side, as in the photo. "
           "Each funnel is the difference of an outer and an inner loft (3 mm walls), and its throat is cut "
           "through the plate.",
    print_note="About 130 x 140 x 280 mm, so it does not fit FT-1 whole, and FT-1's 11-15 mm build height rules out "
               "printing a funnel upright. An 11 mm slab through funnel A's axis, trimmed to 108 x 47 mm and laid flat on "
               "T3, holds the plate, the throat and the first 100 mm of the funnel's two 3 mm walls diverging at the "
               "drawn angle. The original is SLM Inconel 718; FT-1 would print it in 316L or AlSi10Mg.",
    section_suggestion="an 11 mm slab through funnel A's axis (108 x 47 mm): plate, throat and both 3 mm walls",
    role="Thin-walled funnels in front of first-mirror samples that reproduced ITER's diagnostic aperture geometry in "
         "JET's Be/W wall.",
    view=(1.2, -1.1, 0.5),
)
finish(part, body, HERE)
