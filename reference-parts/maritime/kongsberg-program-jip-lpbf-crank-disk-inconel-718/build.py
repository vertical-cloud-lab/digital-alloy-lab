"""Crank disk of a controllable-pitch propeller or thruster hub, laser powder bed fusion in Inconel 718, made by Aidro for
the ProGRAM joint industry project (DNV-led, with Kongsberg Maritime), 2020. Grade D: the source shows photos of the printed
disk but states no dimensions; the disk is drawn as a round disk with a stepped blade-bolting boss and an eccentric crankpin
bore, sized to fit an LPBF machine. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Oil and gas industry consortium completes two projects to accelerate adoption of AM", "3D Printing Industry", "2020-03-13",
           "https://3dprintingindustry.com/news/oil-and-gas-industry-consortium-completes-two-projects-to-accelerate-adoption-of-am-169056/", "copyrighted, cited only",
           "ProGRAM JIP case study: Kongsberg crank disk, LPBF Inconel 718, printed by Aidro; photos of a round disk; no dimensions"),
]
d = {
    "od": Dim(180.0, "est.: sized for an LPBF build plate of about 250 mm; the S1 photos give no scale", "+-35 %"),
    "t": Dim(30.0, "est.: disk thickness", "+-30 %"),
    "boss_d": Dim(110.0, "est.: raised boss that the blade foot bolts to", "+-25 %"),
    "boss_h": Dim(8.0, "est.: boss height", "+-4 mm"),
    "bolts": Dim(6, "est.: bolts on the boss", "+-2", unit="count"),
    "bolt_d": Dim(9.0, "est.: M10 tap drill/clearance", "+-2 mm"),
    "bolt_circle": Dim(85.0, "est.: bolt circle on the boss", "+-12 mm"),
    "pin_bore": Dim(30.0, "est.: eccentric bore for the crankpin", "+-10 mm"),
    "pin_off": Dim(58.0, "est.: crankpin offset from the disk axis", "+-15 mm"),
    "ctr_bore": Dim(24.0, "est.: central bore (lube or the blade stud)", "+-10 mm"),
}
v = lambda k: float(d[k].value)
Ro, T = v("od") / 2, v("t")
disk = cq.Workplane("XY").circle(Ro).extrude(T).faces(">Z").edges().chamfer(2.0)
disk = disk.union(cq.Workplane("XY").workplane(offset=T).circle(v("boss_d") / 2).extrude(v("boss_h")))
nb = int(d["bolts"].value)
bc = v("bolt_circle")
pts = [(bc / 2 * math.cos(2 * math.pi * i / nb), bc / 2 * math.sin(2 * math.pi * i / nb)) for i in range(nb)]
disk = disk.cut(cq.Workplane("XY").workplane(offset=T + v("boss_h") - 18).pushPoints(pts).circle(v("bolt_d") / 2).extrude(19))
disk = disk.cut(cq.Workplane("XY").workplane(offset=-1).center(v("pin_off"), 0).circle(v("pin_bore") / 2).extrude(T + 2))
disk = disk.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("ctr_bore") / 2).extrude(T + v("boss_h") + 2))
SHAPE = cq.Workplane("XY").add(disk.val())

part = Part(
    slug="kongsberg-program-jip-lpbf-crank-disk-inconel-718", sources=S, dims=d,
    name="Crank disk, LPBF Inconel 718 (ProGRAM JIP case study, Kongsberg, printed by Aidro)",
    catalog_id="kongsberg-program-jip-lpbf-crank-disk-inconel-718",
    material="IN718",
    process="LPBF (Aidro), Inconel 718",
    grade="D",
    grade_reason="S1 shows photos of a round printed disk and names the alloy and process; it gives no size and the photo has no scale, so a plausible disk is drawn at a size that fits an LPBF plate.",
    plausible=["every dimension", "boss and its bolt circle", "eccentric crankpin bore and a central bore", "the function (a crank disk of a CPP hub is our reading)"],
    pins_down=["a crank disk (a round disk) printed in Inconel 718 by LPBF by Aidro for the Kongsberg case study of the ProGRAM JIP (S1)"],
    still_guessed=["all dimensions", "its features and how it is used", "whether it is a full-size or a reduced-size part"],
    min_wall=5.0, min_hole=9.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.9),
    role="Crank disk of a pitch-changing hub (our reading): the blade foot bolts to it and the eccentric crankpin turns it to change the pitch.",
    method="Plain CadQuery: a 180 mm disk, 30 mm thick, with a 110 mm boss, six M10 bolt holes on an 85 mm circle, a 30 mm eccentric crankpin bore 58 mm off axis and a 24 mm central bore. Illustrative only; no source dimension.",
    section_suggestion="a full-size 11 mm-thick slice of the disk through the pin bore and the boss (about 110 x 30 mm) fits T3 and tests an Inconel 718 section",
    print_note="180 x 180 x 38 mm: the disk does not fit FT-1 whole. A full-size 11 mm-thick slice through the boss and the pin bore fits T3; the whole disk at about 0.26x fits T3.",
    notes="The row suspects this is the same crank-disk design as the WAAM carbon-steel disc (kongsberg-program-jip-waam-crank-disc-carbon-steel); the sources do not say.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
