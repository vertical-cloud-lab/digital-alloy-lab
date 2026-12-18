"""Crank disc of a pitch-changing propeller hub, wire-arc DED (WAAM) from DNV type-approved solid carbon-steel wire (voestalpine
Bohler Welding), Kongsberg Maritime with DNV, 2022. Grade D: the DNV article names the part, the process and the wire, with
no photo or dimensions; the disc is drawn at a size of a mid-size CPP hub (about 300 mm) with 3 mm of machining stock. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufacturing enters the maritime mainstream", "DNV", "2022-03-24",
           "https://www.dnv.com/expert-story/maritime-impact/Additive-Manufacturing-enters-the-maritime-mainstream/", "copyrighted, cited only",
           "Kongsberg Maritime crank disc by WAAM from DNV type-approved carbon-steel wire (voestalpine Bohler Welding); no image or dimensions"),
]
d = {
    "od": Dim(300.0, "est.: crank disc of a mid-size CPP hub (S1 gives no size)", "+-40 %"),
    "t": Dim(55.0, "est.: disc thickness", "+-30 %"),
    "stock": Dim(3.0, "est.: machining stock left on the WAAM near-net shape (WAAM practice)", "+-1.5 mm"),
    "boss_d": Dim(180.0, "est.: boss", "+-25 %"),
    "boss_h": Dim(12.0, "est.: boss height", "+-5 mm"),
    "bolts": Dim(8, "est.: bolts on the boss", "+-2", unit="count"),
    "bolt_d": Dim(17.0, "est.: M20 tap drill", "+-3 mm"),
    "bolt_circle": Dim(140.0, "est.: bolt circle", "+-20 mm"),
    "pin_bore": Dim(50.0, "est.: eccentric crankpin bore", "+-15 mm"),
    "pin_off": Dim(95.0, "est.: crankpin offset", "+-25 mm"),
    "ctr_bore": Dim(30.0, "est.: central bore", "+-15 mm"),
}
v = lambda k: float(d[k].value)
Ro, T = v("od") / 2, v("t")
disk = cq.Workplane("XY").circle(Ro).extrude(T).faces(">Z").edges().chamfer(3.0)
disk = disk.union(cq.Workplane("XY").workplane(offset=T).circle(v("boss_d") / 2).extrude(v("boss_h")))
nb = int(d["bolts"].value)
bc = v("bolt_circle")
pts = [(bc / 2 * math.cos(2 * math.pi * i / nb), bc / 2 * math.sin(2 * math.pi * i / nb)) for i in range(nb)]
disk = disk.cut(cq.Workplane("XY").workplane(offset=T + v("boss_h") - 30).pushPoints(pts).circle(v("bolt_d") / 2).extrude(31))
# near-net WAAM: pin bore and central bore left undersize by the stock on the radius (bored at machining), bolt holes drilled
disk = disk.cut(cq.Workplane("XY").workplane(offset=-1).center(v("pin_off"), 0).circle(v("pin_bore") / 2 - v("stock")).extrude(T + 2))
disk = disk.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("ctr_bore") / 2).extrude(T + v("boss_h") + 2))
SHAPE = cq.Workplane("XY").add(disk.val())

part = Part(
    slug="kongsberg-program-jip-waam-crank-disc-carbon-steel", sources=S, dims=d,
    name="Crank disc by WAAM from DNV type-approved carbon-steel wire (Kongsberg Maritime, ProGRAM JIP)",
    catalog_id="kongsberg-program-jip-waam-crank-disc-carbon-steel",
    material="Low-carbon steel",
    process="WAAM (wire-arc DED), solid carbon-steel wire (voestalpine Bohler Welding), machined",
    grade="D",
    grade_reason="S1 names the part, the process and the type-approved wire; there is no image or size, so a plausible 300 mm disc is drawn, the same design class as the LPBF Inconel disk.",
    plausible=["every dimension", "boss, bolts, eccentric pin bore and central bore", "pin bore left 3 mm undersize on the radius as machining stock", "the same design as the LPBF disk (the sources do not say)"],
    pins_down=["a crank disc made by WAAM from DNV type-approved solid carbon-steel wire made by voestalpine Bohler Welding (S1)", "Kongsberg Maritime's ProGRAM JIP case study (S1)"],
    still_guessed=["all dimensions", "the features", "the grade of the wire (only 'carbon steel')"],
    min_wall=10.0, min_hole=17.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.9),
    role="Crank disc of a pitch-changing hub (our reading): carries the blade foot and the eccentric crankpin.",
    method="Plain CadQuery: a 300 mm disc, 55 mm thick, with a 180 mm boss, eight M20 holes on a 140 mm circle, an eccentric 50 mm pin bore (3 mm undersize on the radius as machining stock) and a 30 mm central bore. No source dimension.",
    section_suggestion="a full-size 11 mm slice through the boss and pin bore (about 110 x 67 mm; fits T3 cut to size) tests a thick low-alloy steel section",
    print_note="300 x 300 x 67 mm: far above FT-1; a full-size 11 mm slice through the boss and the eccentric bore fits T3 or the whole disc at 0.157x fits T3. WAAM is a bead-by-bead process, not powder bed.",
    notes="The part is a near-net WAAM shape: the model leaves 3 mm of stock on the pin bore; the real stock is not stated.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.15, angtol=0.2)
