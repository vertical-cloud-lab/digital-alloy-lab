"""Laser-powder-deposited ring blank for an azimuth thruster part (Zvezdochka Ship Repair Center, Center of Propulsion
Systems, United Shipbuilding Corporation; production started March 2024). Grade D: the source names no part, alloy
or dimension other than the cell's envelope (up to 1,100 mm across and 500 mm high); the ring is the blank being
deposited in OSK's photo, scaled from the fixture table's hole grid with an assumed 50 mm pitch. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Zvezdochka engineers began printing metal parts for Russian vessels (in Russian)", "www1.ru", "2024-03-26",
           "https://www1.ru/news/2024/03/26/inzenery-zvezdocki-nacali-pecatat-metallom-detali-dlia-rossiiskix-sudov.html",
           "copyrighted, cited only",
           "blanks for parts of ship azimuth thrusters by laser powder deposition; parts up to 1,100 mm across and 500 mm high; "
           "photo 1 (OSK): a robot depositing a ring blank on a fixture table with a hole grid (ring proportions and scale)"),
]
d = {
    "envelope_d": Dim(1100.0, "S1 (stated: parts up to 1,100 mm across)", "exact", note="cell limit, not this ring"),
    "envelope_h": Dim(500.0, "S1 (stated: up to 500 mm high)", "exact", note="cell limit, not this ring"),
    "OD": Dim(490.0, "est.: S1 photo 1, ring about 324 px across where the table's hole pitch is about 33 px; pitch taken as 50 mm "
                     "(holes about a third of the pitch, as on a 16 mm-hole fixture table); a 100 mm grid would make it about 980 mm",
              "-10 % / +100 %"),
    "wall": Dim(40.0, "S1 photo 1: top of the wall about 0.08 of the ring diameter", "+-15 mm"),
    "H": Dim(90.0, "S1 photo 1: ring about 0.18 of its diameter tall", "+-25 mm"),
    "lip": Dim(10.0, "S1 photo 1: a slightly wider band at the top of the ring", "+-5 mm"),
    "lip_h": Dim(15.0, "S1 photo 1", "+-5 mm"),
}
v = lambda k: float(d[k].value)
Ro, H = v("OD") / 2, v("H")
Ri = Ro - v("wall")
body = cq.Workplane("XY").circle(Ro).circle(Ri).extrude(H - v("lip_h"))
lip = cq.Workplane("XY").workplane(offset=H - v("lip_h")).circle(Ro + v("lip")).circle(Ri).extrude(v("lip_h"))
SHAPE = body.union(lip)

part = Part(
    slug="zvezdochka-azimuth-thruster-part-blanks", sources=S, dims=d,
    name="Laser-powder-deposited ring blank for an azimuth thruster part (Zvezdochka Center of Propulsion Systems, OSK)",
    catalog_id="zvezdochka-azimuth-thruster-part-blanks",
    material="316L",
    process="laser powder deposition (powder DED) on a robot cell, then final machining",
    grade="D",
    grade_reason="S1 names no part, alloy or dimension except the cell's 1,100 x 500 mm envelope; the ring is the blank in S1's photo, "
                 "scaled from the fixture table's hole grid with an assumed pitch.",
    plausible=["316L as the alloy (S1: metal powders, alloy not stated)", "50 mm hole pitch of the fixture table (the scale)",
               "a plain ring with a top lip, as photographed during deposition"],
    pins_down=["blanks for ship azimuth thruster parts made by laser powder deposition since March 2024, up to 1,100 mm across and "
               "500 mm high, machined afterwards (S1)", "a thick-walled ring blank on a robot cell (S1 photo 1)"],
    still_guessed=["which thruster part the ring becomes", "its size (a factor of two, depending on the table's grid)", "alloy"],
    min_wall=40.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Near-net-shape blank for a part of a ship's azimuth thruster (steerable propeller column), machined to the finished part; S1 does "
         "not say which part.",
    method="A revolved ring with an outward lip at the top. In S1's photo 1 the ring spans about 324 px where the fixture table's holes are "
           "about 33 px apart, and stands about 0.18 of its diameter. The holes are about a third of their pitch, as on a 16 mm-hole "
           "fixture table with a 50 mm grid, which gives 490 mm; if the table is a 28 mm-hole, 100 mm-grid system the ring is about "
           "980 mm, close to the cell's stated 1,100 mm limit.",
    section_suggestion="a full-size 108 x 40 x 11 mm slab of the ring wall (40 mm thick) fits T3",
    print_note="The ring is about 0.5 m across. FT-1 can print a full-size slab of its 40 mm wall on T3, which compares LPBF with the "
               "powder-DED blank before machining; the whole ring prints only at about 0.08x.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
