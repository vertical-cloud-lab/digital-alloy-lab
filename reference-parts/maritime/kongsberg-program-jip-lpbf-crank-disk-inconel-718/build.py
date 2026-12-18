"""Crank disk of a controllable-pitch propeller or thruster hub, laser powder bed fusion in Inconel 718, made by Aidro for
the ProGRAM joint industry project (DNV-led, with Kongsberg Maritime), 2020. Grade D: the source shows photos of the printed
disk but states no dimensions. The layout follows the photo of the machined disk (an off-axis crankpin stub near the rim, a
collared central bore, five threaded holes and one plain hole, a stepped rim); nothing in it has a known size, so the disk is
sized to fit an LPBF machine. Issue 574. Run with the CadQuery env: python build.py"""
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
           "ProGRAM JIP case study: Kongsberg crank disk, LPBF Inconel 718, printed by Aidro on an EOS M290; photo of the machined disk on a carpet (layout read from it; no object of known size); no dimensions"),
]
d = {
    "od": Dim(180.0, "est.: sized for an LPBF build plate of about 250 mm; nothing in the S1 photo has a known size", "+-35 %"),
    "t": Dim(30.0, "est.: disk thickness, about 0.17 of the diameter in the S1 photo", "+-30 %"),
    "flange_h": Dim(4.0, "S1 photo: a narrow step (flange) around the bottom of the rim; size est.", "+-2 mm"),
    "flange_w": Dim(3.0, "est.: radial width of the step", "+-2 mm"),
    "pin_d": Dim(40.0, "S1 photo: crankpin stub about 0.22 of the disk diameter", "+-25 %"),
    "pin_h": Dim(27.0, "S1 photo: stub height about 0.15 of the disk diameter (perspective makes this rough)", "+-50 %"),
    "pin_r": Dim(63.0, "S1 photo: stub center about 0.35 of the diameter off the axis, close to the rim", "+-15 %"),
    "ctr_bore": Dim(27.0, "S1 photo: central bore about 0.15 of the diameter", "+-25 %"),
    "collar_d": Dim(43.0, "S1 photo: raised collar around the central bore, about 0.24 of the diameter", "+-25 %"),
    "collar_h": Dim(2.0, "est.: collar height", "+-1.5 mm"),
    "tap_d": Dim(12.0, "S1 photo: five threaded holes about 0.07 of the diameter (taken as M14, tap drill 12 mm)", "+-3 mm"),
    "plain_d": Dim(16.0, "S1 photo: one plain hole about 0.09 of the diameter", "+-4 mm"),
}
v = lambda k: float(d[k].value)
D, T = v("od"), v("t")
R = D / 2
fl = cq.Workplane("XY").circle(R).extrude(v("flange_h"))
body = cq.Workplane("XY").circle(R - v("flange_w")).extrude(T).faces(">Z").edges().chamfer(1.5)
disk = fl.union(body)
# raised collar around the central bore
disk = disk.union(cq.Workplane("XY").workplane(offset=T).circle(v("collar_d") / 2).extrude(v("collar_h")))
# crankpin stub, off axis near the rim (S1 photo), with a small fillet at its root
a_pin = math.radians(150.0)
pin = (cq.Workplane("XY").workplane(offset=T).center(v("pin_r") * math.cos(a_pin), v("pin_r") * math.sin(a_pin))
       .circle(v("pin_d") / 2).extrude(v("pin_h")).faces(">Z").edges().chamfer(1.5))
disk = disk.union(pin)
disk = disk.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("ctr_bore") / 2).extrude(T + v("collar_h") + 2))
# five threaded holes and one plain hole, placed as in the S1 photo (three on an outer arc, two on an inner arc)
taps = [(60.0, 0.39), (85.0, 0.39), (110.0, 0.39), (225.0, 0.28), (260.0, 0.28)]
pts = [(f * D * math.cos(math.radians(a)), f * D * math.sin(math.radians(a))) for a, f in taps]
disk = disk.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(v("tap_d") / 2).extrude(T + 2))
disk = disk.cut(cq.Workplane("XY").workplane(offset=T - 1.5).pushPoints(pts).circle(v("tap_d") / 2 + 1.5).extrude(2))  # countersinks
a_pl = math.radians(320.0)
disk = disk.cut(cq.Workplane("XY").workplane(offset=-1).center(0.36 * D * math.cos(a_pl), 0.36 * D * math.sin(a_pl))
                .circle(v("plain_d") / 2).extrude(T + 2))
SHAPE = cq.Workplane("XY").add(disk.val())

part = Part(
    slug="kongsberg-program-jip-lpbf-crank-disk-inconel-718", sources=S, dims=d,
    name="Crank disk, LPBF Inconel 718 (ProGRAM JIP case study, Kongsberg, printed by Aidro)",
    catalog_id="kongsberg-program-jip-lpbf-crank-disk-inconel-718",
    material="IN718",
    process="LPBF (Aidro), Inconel 718",
    grade="D",
    grade_reason="S1's photo fixes the layout (crankpin stub, collared bore, five threaded and one plain hole, stepped rim) and its proportions, but it gives no size and nothing in the photo has a known size, so the disk is drawn at a size that fits an LPBF plate.",
    plausible=["the 180 mm diameter and every other absolute dimension", "the hole positions, read from an oblique photo", "the function (a crank disk of a CPP hub is our reading)"],
    pins_down=["a crank disk printed in Inconel 718 by LPBF (EOS M290) by Aidro for the Kongsberg case study of the ProGRAM JIP (S1)",
               "its layout and proportions: an off-axis crankpin stub near the rim, a collared central bore, five threaded holes and one plain hole, a stepped rim (S1 photo)"],
    still_guessed=["all absolute dimensions", "the thread size", "how it is used", "whether it is a full-size or a reduced-size part"],
    min_wall=5.0, min_hole=9.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.9),
    role="Crank disk of a pitch-changing hub (our reading): the blade foot bolts to it and the off-axis crankpin turns it to change the pitch.",
    method="Plain CadQuery, laid out from S1's photo of the machined disk: a 180 mm disk 30 mm thick with a stepped rim, a 40 mm crankpin stub 63 mm off axis, a 27 mm central bore in a raised collar, five 12 mm threaded holes (three on an outer arc, two on an inner one) and one 16 mm plain hole. The proportions come from the photo; the size is an estimate.",
    section_suggestion="a full-size 11 mm-thick slice through the crankpin stub and the central bore (about 108 x 57 mm laid flat) fits T3 and tests an Inconel 718 section",
    print_note="180 x 180 x 57 mm with the crankpin stub: the disk does not fit FT-1 whole. A full-size 11 mm-thick slice through the stub and the central bore fits T3; the whole disk fits at about 0.2x on D40.",
    notes="The row suspects this is the same crank-disk design as the WAAM carbon-steel disc (kongsberg-program-jip-waam-crank-disc-carbon-steel); the sources do not say.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
