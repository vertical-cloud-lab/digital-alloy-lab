"""Aidro HD3-AMES directional-control and counterbalance valve, printed 316L body (marine hydraulics). Grade D: the review gives
masses only (stackable valve 5 to 1.3 kg); drawn as a CETOP 3 (NG6) subplate valve block with a cartridge bore and internal passages. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import block_with_ports  # noqa: E402

S = [
    Source("S1", "Review of additive manufacturing in marine and offshore applications (Metals 16:596)", "MDPI Metals", "2026-05",
           "https://doi.org/10.3390/met16060596", "CC BY 4.0", "Aidro 316L HD3-AMES valves: stackable valve 5 to 1.3 kg, valve block 0.8 to 0.3 kg"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/marine-alloys-qualification/answer.md", "search summary (this repo)", "table rows on Aidro"),
    Source("S3", "ISO 4401 / CETOP RP121H size 03 (NG6) mounting interface (standard)", "ISO", "2005",
           "https://www.iso.org/standard/36118.html", "copyrighted, cited only", "NG6 interface: four ports, mounting bolt pattern about 40.5 x 30.2 mm (M5)"),
]
d = {
    "mass": Dim(1.3, "S1 text: stackable valve 5 kg conventional to 1.3 kg printed", "stated", unit="kg"),
    "L": Dim(100.0, "est.: a stackable NG6 valve body about 100 mm long; volume fitted to S1's 1.3 kg in 316L", "+-25 %"),
    "W": Dim(40.0, "S3: NG6 interface width (40 mm class)", "+-10 %"),
    "H": Dim(46.0, "est.: height to fit a cartridge and the passages", "+-25 %"),
    "port_d": Dim(7.5, "S3: NG6 port diameter about 7.5 mm", "+-10 %"),
    "port_depth": Dim(18.0, "est.: port depth before passages", "+-30 %"),
    "cart_d": Dim(20.0, "est.: counterbalance cartridge bore on the top face", "+-30 %"),
    "cart_depth": Dim(30.0, "est.: cartridge bore depth", "+-30 %"),
    "mount_d": Dim(5.5, "S3: M5 clearance holes for the mounting bolts", "+-10 %"),
    "bolt_x": Dim(40.5, "S3: NG6 mounting hole spacing along the length", "+-5 %"),
    "bolt_y": Dim(30.2, "S3: NG6 mounting hole spacing across", "+-5 %"),
}
v = lambda k: float(d[k].value)
L, W, H = v("L"), v("W"), v("H")
ports = [("-z", -21.5 + 0, 0.0, v("port_d"), v("port_depth")), ("-z", 0.0, 0.0, v("port_d"), v("port_depth")),
         ("-z", 10.8, 15.1 - 15.1, v("port_d"), v("port_depth")), ("-z", -10.8, 0.0, v("port_d"), v("port_depth")),
         ("+z", 24.0, 0.0, v("cart_d"), v("cart_depth")), ("+x", 0.0, -8.0, 9.0, 22.0), ("-x", 0.0, -8.0, 9.0, 22.0)]
s = block_with_ports(L, W, H, ports, fillet=4.0)
# internal passages between the interface ports and the cartridge bore, drawn plausibly
for xx in (-21.5, -10.8, 0.0, 10.8):
    s = s.cut(cq.Workplane("XY").workplane(offset=-H / 2 + v("port_depth") - 2).center(xx, 0).circle(3.0).extrude(18.0))
s = s.cut(cq.Workplane("YZ").workplane(offset=-L / 2 + 5).center(0, -8.0).circle(3.5).extrude(L - 10))
for xx in (-v("bolt_x") / 2, v("bolt_x") / 2):
    for yy in (-v("bolt_y") / 2, v("bolt_y") / 2):
        s = s.cut(cq.Workplane("XY").workplane(offset=-H / 2 - 1).center(xx + 0, yy).circle(v("mount_d") / 2).extrude(H + 2))
SHAPE = s

part = Part(
    slug="aidro-hd3-ames-316l-directional-valve", sources=S, dims=d,
    name="Aidro HD3-AMES directional-control and counterbalance valve body, 316L (marine hydraulics)",
    catalog_id="aidro-hd3-ames-316l-directional-valve",
    material="316L",
    process="LPBF (Aidro, now Danfoss)",
    grade="D",
    grade_reason="S1 gives masses only (stackable valve 5 kg conventional, 1.3 kg printed); the valve is drawn as an NG6 subplate block at about the printed mass "
                 "with the standard NG6 port and bolt pattern (S3).",
    plausible=["a 100 x 40 x 46 mm block with a top cartridge bore", "four interface ports with internal passages and two side ports", "all passage routing"],
    pins_down=["316L LPBF stackable valve for corrosive, shock-prone marine service; 1.3 kg printed against 5 kg conventional (S1)"],
    still_guessed=["the geometry beyond the NG6 interface", "internal routing", "port sizes of the side ports"],
    min_wall=3.0, min_hole=6.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Directional control and counterbalance (load holding) of hydraulic actuators, such as cranes and winches, on corrosion-exposed decks (S1).",
    method="`block_with_ports()` with the ISO 4401 size 03 (NG6) bolt pattern (40.5 x 30.2 mm) and four 7.5 mm ports on the underside, a 20 mm cartridge bore "
           "on top, side ports and connecting passages. The model's mass is in part.yaml, to compare with S1's 1.3 kg.",
    section_suggestion="a full-size 11 mm slice through the ports and cartridge bore (100 x 40 mm) fits T3 (112 x 51 mm)",
    print_note="The 46 mm tall block is too tall for FT-1; print an 11 mm full-size slice on T3 through the interface ports, or the block at 0.32x on D40.",
    notes="Aidro was acquired by Danfoss; no ship is named for this valve in S1.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.1)
