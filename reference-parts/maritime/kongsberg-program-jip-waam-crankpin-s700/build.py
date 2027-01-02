"""Crankpin made by wire-arc DED (WAAM) in S700 low-alloy steel, a Kongsberg Maritime case study of the ProGRAM joint industry
project (DNV-led), 2020. Grade D: the source gives the part and the wire only, with no photo or dimensions; the crankpin is
drawn as a short stepped pin with a flanged head, sized for a mid-size CPP hub, with a lube hole. Issue 574.
Run with the CadQuery env: python build.py"""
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
           "one of four WAAM case studies of the ProGRAM JIP: a Kongsberg crankpin in S700 low-alloy steel wire; no photo or dimensions"),
]
d = {
    "pin_d": Dim(50.0, "est.: pin of a mid-size CPP crank mechanism (S1 gives no size)", "+-30 %"),
    "pin_len": Dim(110.0, "est.: working length of the pin in the sliding block", "+-30 %"),
    "head_d": Dim(80.0, "est.: head flange diameter", "+-25 %"),
    "head_t": Dim(16.0, "est.: head thickness", "+-6 mm"),
    "neck_d": Dim(42.0, "est.: relief/thread neck at the free end", "+-8 mm"),
    "neck_len": Dim(28.0, "est.: neck length", "+-10 mm"),
    "lube_d": Dim(8.0, "est.: axial lube bore with a cross hole", "+-3 mm"),
    "bolts": Dim(4, "est.: bolts through the head flange", "+-1", unit="count"),
    "bolt_d": Dim(9.0, "est.: M8 clearance", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
rp = v("pin_d") / 2
head = cq.Workplane("XY").circle(v("head_d") / 2).extrude(v("head_t")).faces("<Z").edges().chamfer(1.5)
shank = cq.Workplane("XY").workplane(offset=v("head_t")).circle(rp).extrude(v("pin_len"))
neck = cq.Workplane("XY").workplane(offset=v("head_t") + v("pin_len")).circle(v("neck_d") / 2).extrude(v("neck_len")).faces(">Z").edges().chamfer(2.0)
body = head.union(shank).union(neck)
nb = int(d["bolts"].value)
bc = (v("head_d") + v("pin_d")) / 2
pts = [(bc / 2 * math.cos(2 * math.pi * (i + 0.5) / nb), bc / 2 * math.sin(2 * math.pi * (i + 0.5) / nb)) for i in range(nb)]
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(v("bolt_d") / 2).extrude(v("head_t") + 2))
Ltot = v("head_t") + v("pin_len") + v("neck_len")
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("lube_d") / 2).extrude(Ltot * 0.8))
body = body.cut(cq.Solid.makeCylinder(v("lube_d") / 2, 2 * rp + 4, cq.Vector(0, -rp - 2, v("head_t") + v("pin_len") * 0.5), cq.Vector(0, 1, 0)))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="kongsberg-program-jip-waam-crankpin-s700", sources=S, dims=d,
    name="Crankpin by WAAM in S700 low-alloy steel (Kongsberg Maritime, ProGRAM JIP case study)",
    catalog_id="kongsberg-program-jip-waam-crankpin-s700",
    material="HSLA steel",
    process="WAAM (wire-arc DED), S700 low-alloy steel wire, machined",
    grade="D",
    grade_reason="S1 names the part, the process and the S700 wire, with no photo or dimensions; the pin is drawn as a plausible stepped pin with a flanged head.",
    plausible=["every dimension", "flanged head with four bolt holes, a neck and an axial lube bore with a cross hole", "HSLA steel (S700) as the density key"],
    pins_down=["a crankpin made by WAAM from S700 low-alloy steel wire, one of four WAAM case studies in the Kongsberg part of the ProGRAM JIP (S1)"],
    still_guessed=["all dimensions", "how the pin is mounted", "its function in the hub (our reading)"],
    min_wall=14.0, min_hole=8.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Crankpin of a pitch-changing hub (our reading): joins the crank disc to the sliding block of the pitch-change mechanism.",
    method="Plain CadQuery: a 50 mm pin, 110 mm long, with an 80 mm head flange (16 mm), a 42 mm neck, four M8 holes in the flange and an 8 mm axial lube bore with a cross hole. Illustrative; no source dimension.",
    section_suggestion="a full-size 11 mm axial slice of the pin through its lube bore (about 50 x 154 mm; the head and half the pin, 110 x 50 mm) fits T3",
    print_note="About 80 x 80 x 154 mm: too tall for FT-1. A full-size 11 mm slice through the lube bore and the head fits T3 (if cut to 110 mm), or the whole pin at about 0.19x on D40.",
    notes="Crankpins are machined parts; the WAAM would make a near-net bar, and the model shows the finished form.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
