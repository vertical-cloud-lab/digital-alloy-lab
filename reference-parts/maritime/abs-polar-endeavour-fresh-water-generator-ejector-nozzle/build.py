"""Nozzle for the combined brine/air ejector of the fresh water generator on the tanker Polar Endeavour (ConocoPhillips
Polar Tankers, ABS, Sembcorp Marine; printed by 3D Metalforge), ABS-approved after six months in service (2021).
Grade D: ABS's photo shows the outside (a thin-lipped inlet spigot, a hex with chamfered corners, a round collar and a
male thread) but nothing of known size; the thread is taken as G 1-1/2 and the converging bore is a plausible
ejector nozzle. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "ABS Approves 3D Printed Spare Parts After Successful Testing on an Oil Tanker", "ABS (American Bureau of Shipping)",
           "2021-11-24", "https://pressreleases.eagle.org/news/abs-approves-3d-printed-spare-parts-after-successful-testing-on-an-oil-tanker",
           "copyrighted, cited only", "ejector nozzle for the fresh water generator: raises fluid velocity to pull vacuum and remove brine; "
           "six months in service, crew inspection, remote ABS survey"),
    Source("S2", "3D printed marine parts validated after successful tests on board Endeavour oil tanker", "3D Printing Industry",
           "2021-11-28", "https://3dprintingindustry.com/news/3d-printed-marine-parts-validated-after-successful-tests-on-board-endeavour-oil-tanker-200328/",
           "copyrighted, cited only", "'combined brine/air injector nozzle'; validated in good working condition"),
    Source("S3", "3D Printed Parts Installed on Oil Tanker", "MarineLink", "2021-02-16",
           "https://www.marinelink.com/news/3d-printed-parts-installed-on-oil-tanker-485345", "copyrighted, cited only",
           "ABS image, panel 'Nozzle for Combined Brine/Air Ejector': the machined nozzle from above (all outside proportions here)"),
    Source("S4", "Polar Tankers trials 3D-printed pump parts on tanker", "The Maritime Executive", "2021-02-16",
           "https://maritime-executive.com/article/polar-tankers-trials-3d-printed-pump-parts-on-tanker", "copyrighted, cited only",
           "same ABS image; the shop's print materials: stainless steel, maraging steel, bronze, Inconel"),
]
d = {
    "thread_od": Dim(47.8, "est.: male thread taken as G 1-1/2 (BSP); in S3's photo it is about 235 px across", "+-25 %"),
    "thread_len": Dim(14.0, "S3 photo: visible thread about 55 px tall (view about 20 deg above the horizontal)", "+-4 mm"),
    "collar_d": Dim(57.0, "S3 photo: round collar under the hex about 280 px, 1.19 thread diameters", "+-15 %"),
    "collar_t": Dim(7.0, "S3 photo: collar about 35 px tall", "+-2 mm"),
    "hex_af": Dim(47.0, "S3 photo: hex about 265 px across corners (54 mm), so about 47 mm across flats", "+-15 %"),
    "hex_h": Dim(19.0, "S3 photo: hex about 90 px tall", "+-4 mm"),
    "spigot_od": Dim(42.0, "S3 photo: upper spigot about 205 px across, tapering slightly to the lip", "+-15 %"),
    "spigot_h": Dim(20.0, "S3 photo: spigot about 90 px tall", "+-5 mm"),
    "bore": Dim(35.0, "S3 photo: inlet bore about 170 px across, a thin lip", "+-15 %"),
    "throat": Dim(20.0, "est.: motive-water jet of a fresh water generator's brine/air ejector (about 30 m3/h at about 25 m/s)", "+-6 mm"),
    "throat_len": Dim(8.0, "est.: short parallel throat at the outlet face", "+-4 mm"),
}
v = lambda k: float(d[k].value)
z1 = v("thread_len")
z2 = z1 + v("collar_t")
z3 = z2 + v("hex_h")
z4 = z3 + v("spigot_h")
thread = cq.Workplane("XY").circle(v("thread_od") / 2).extrude(z1)
collar = cq.Workplane("XY").workplane(offset=z1).circle(v("collar_d") / 2).extrude(v("collar_t"))
ac = v("hex_af") / math.cos(math.radians(30))
hexp = cq.Workplane("XY").workplane(offset=z2).polygon(6, ac).extrude(v("hex_h"))
# 30 deg chamfer on the hex corners at the top, as in S3's photo
chamf = (cq.Workplane("XZ").polyline([(0, z2 - 1), (ac / 2 + 1, z2 - 1), (ac / 2 + 1, z3 - 4.0), (v("hex_af") / 2 - 0.5, z3), (0, z3)])
         .close().revolve(360, (0, 0, 0), (0, 1, 0)))
hexp = hexp.intersect(chamf)
spigot = cq.Workplane("XY").workplane(offset=z3).circle(v("spigot_od") / 2).workplane(offset=v("spigot_h")).circle(v("spigot_od") / 2 - 1.2).loft()
body = thread.union(collar).union(hexp).union(spigot)
inner = (cq.Workplane("XZ").polyline([(0, -1), (v("throat") / 2, -1), (v("throat") / 2, v("throat_len")), (v("bore") / 2, z2 + 6.0),
                                      (v("bore") / 2, z4 + 1), (0, z4 + 1)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
SHAPE = body.cut(inner)

part = Part(
    slug="abs-polar-endeavour-fresh-water-generator-ejector-nozzle", sources=S, dims=d,
    name="Printed nozzle for the combined brine/air ejector of the fresh water generator, tanker Polar Endeavour (3D Metalforge, Sembcorp Marine, ABS)",
    catalog_id="abs-polar-endeavour-fresh-water-generator-ejector-nozzle",
    material="316L",
    process="metal AM (process not stated; 3D Metalforge runs LPBF and DED), machined (thread, hex, bore)",
    grade="D",
    grade_reason="S3's photo fixes the outside form and proportions (spigot, chamfered hex, collar, male thread), but nothing in it has a "
                 "known size; the thread is taken as G 1-1/2 and the converging bore is plausible, not seen.",
    plausible=["316L as the alloy (not disclosed; S4 lists stainless steel, maraging steel, bronze and Inconel)",
               "G 1-1/2 thread (scales every length); thread drawn as a plain cylinder",
               "converging bore to a 20 mm throat at the threaded end (the photo shows only the inlet bore)"],
    pins_down=["a turned nozzle with a thin-lipped inlet spigot, a hex with chamfered corners, a round collar and a male thread (S3 photo)",
               "the motive-water nozzle of a fresh water generator's combined brine/air ejector; ABS approval after six months in service (S1)"],
    still_guessed=["absolute size and thread", "the internal converging profile and throat", "alloy and process"],
    min_wall=3.5, min_hole=20.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Motive-water nozzle of the combined brine/air ejector of the tanker's fresh water generator: the jet it forms pulls the vacuum in "
         "the evaporator and draws off the brine (S1).",
    method="A revolved and extruded stack: male thread (plain cylinder at the major diameter), a round collar, a hex prism whose top corners "
           "are chamfered by intersecting it with a revolved cone, and a slightly tapered spigot with a thin lip; the bore is a revolved cut "
           "from the 35 mm inlet down to a 20 mm throat at the threaded end. Outside proportions are from S3's photo (thread about 235 px, "
           "collar 280 px, hex 265 px across corners, spigot 205 px, inlet bore 170 px; heights corrected for a view about 20 deg above "
           "horizontal). The photo has no known size, so the thread is taken as G 1-1/2 (47.8 mm).",
    section_suggestion="a full-size 11 mm slice across the hex and bore fits T3 (57 mm collar); the whole nozzle at about 0.25x fits D40",
    print_note="At about 57 mm across and 60 mm tall it does not fit FT-1 whole at full size. A full-size 11 mm slice across the hex and "
               "converging bore fits T3 and shows the bore's finish, which sets the ejector's efficiency; the whole nozzle at about 0.25x "
               "fits D40.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.15)
