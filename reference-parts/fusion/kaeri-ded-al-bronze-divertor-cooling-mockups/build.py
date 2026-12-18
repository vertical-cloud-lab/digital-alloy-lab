"""KAERI divertor cooling mock-ups printed by directed energy deposition in aluminum bronze: an "enhanced" mock-up with
printed tubes integral with the block and an "optimized" one with a printed swirl tape in its tube, tested on KAERI's
KoHLT-EB electron-beam facility up to 6.5 MW/m2 over a 98 x 35 mm heated area (S1, S2). Modeled: the enhanced
mock-up, a block heated on one long face with two integral tubes through it.
Grade D: only the 98 x 35 mm heated area is stated; the block, tube sizes and positions are estimated from
undimensioned photos (S1 fig. 3). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Manufacturing and High Heat Load Testing of 3D Printed Divertor Mockups for Nuclear Fusion Reactor "
           "(KNS Spring Meeting 2018)", "Korea Atomic Energy Research Institute (KAERI)", "2018-05",
           "https://kns.org/files/pre_paper/39/18S-367%EA%B9%80%EC%84%9D%EA%B6%8C.pdf", "copyrighted, cited only",
           "DED-printed Al-bronze mock-ups; fig. 3 enhanced mock-up photos (two tubes each end); fig. 4 optimized mock-up "
           "with a swirl tape (CAD cut-away); KoHLT-EB: 485 C at 5 MW/m2"),
    Source("S2", "Fabrication and Qualification Testing of Plasma Facing Components for the Nuclear Fusion Research "
           "(KNS Autumn Meeting 2018)", "Korea Atomic Energy Research Institute (KAERI)", "2018-10",
           "https://kns.org/files/pre_paper/40/18A-383%EA%B9%80%EC%84%9D%EA%B6%8C.pdf", "copyrighted, cited only",
           "table 1: 98 x 35 mm target area, water 0.22 kg/s at 8.5 bar; enhanced and optimized mock-ups to 6.5 MW/m2"),
]
d = {
    "heated_len": Dim(98.0, "S2 table 1: target area 98 x 35 mm", "+-0"),
    "heated_w": Dim(35.0, "S2 table 1: target area 98 x 35 mm", "+-0"),
    "block_l": Dim(100.0, "est.: just longer than the 98 mm heated length (S1 fig. 3)", "+-10"),
    "block_w": Dim(40.0, "est.: just wider than the 35 mm heated width", "+-5"),
    "block_h": Dim(25.0, "est.: S1 fig. 3 end view", "+-8"),
    "tube_od": Dim(10.0, "est.: S1 fig. 3, tubes about a quarter of the block width", "+-3"),
    "tube_id": Dim(6.0, "est.: KAERI's earlier printed-tube design used 6 mm ID and a 2 mm wall (KNS 2016)", "+-2"),
    "tube_pitch": Dim(20.0, "est.: two tubes side by side (S1 fig. 3)", "+-5"),
    "tube_depth": Dim(7.0, "est.: tube axis under the heated face", "+-3"),
    "tube_len": Dim(120.0, "est.: S1 fig. 3, tubes about as long as the block on each side", "+-40"),
}
v = {k: x.value for k, x in d.items()}
L, W, H = v["block_l"], v["block_w"], v["block_h"]
zc = H - v["tube_depth"]
body = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
for sy in (-1, 1):
    y = sy * v["tube_pitch"] / 2
    body = body.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(v["tube_od"] / 2, L + 2 * v["tube_len"],
                                                                     cq.Vector(-L / 2 - v["tube_len"], y, zc),
                                                                     cq.Vector(1, 0, 0))))
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v["tube_id"] / 2, L + 2 * v["tube_len"] + 2,
                                                                   cq.Vector(-L / 2 - v["tube_len"] - 1, y, zc),
                                                                   cq.Vector(1, 0, 0))))
# the 98 x 35 mm heated footprint, marked as a 0.2 mm raised pad on the top face
body = body.union(cq.Workplane("XY").workplane(offset=H).rect(v["heated_len"], v["heated_w"]).extrude(0.2))

part = Part(
    slug="kaeri-ded-al-bronze-divertor-cooling-mockups",
    name="KAERI DED aluminum-bronze divertor cooling mock-up (enhanced: integral printed tubes), KoHLT-EB tested",
    catalog_id="kaeri-ded-al-bronze-divertor-cooling-mockups", material="aluminum bronze", process="DED", grade="D",
    grade_reason="only the 98 x 35 mm heated area is stated (S2); the block, the two tubes and their positions are "
                 "estimated from undimensioned photos (S1 fig. 3).",
    sources=S, dims=d,
    plausible=["100 x 40 x 25 mm block", "two 10/6 mm tubes 20 mm apart, 7 mm under the heated face",
               "120 mm tube stubs at each end", "the 0.2 mm pad that marks the heated footprint"],
    pins_down=["DED-printed aluminum bronze, tubes printed integral with the block (S1)",
               "heated area 98 x 35 mm; water 0.22 kg/s at 8.5 bar; tested to 6.5 MW/m2 in KoHLT-EB (S1, S2)"],
    still_guessed=["every dimension except the heated area", "the swirl tape of the optimized mock-up (not modeled)"],
    min_wall=(v["tube_od"] - v["tube_id"]) / 2, min_hole=v["tube_id"], section_axis="x", section_at=0.0,
    method="A 100 x 40 x 25 mm block with two integral tubes (10 mm OD, 6 mm bore) along its length, 7 mm under the "
           "heated face and 20 mm apart, continuing 120 mm past each end. A 0.2 mm pad marks the 98 x 35 mm heated area.",
    print_note="Print a full-size 11 mm slab of the heated side (the face and both 6 mm bores), face down, on T3; "
               "FT-1's powders don't include aluminum bronze, so this checks the geometry only.",
    section_suggestion="a 100 x 40 x 11 mm slab of the heated side with both bores",
    role="Thermo-hydraulic mock-up for a water-cooled divertor target, printed by DED in aluminum bronze.",
    view=(1.0, -1.3, 0.8),
)
finish(part, body, HERE)
