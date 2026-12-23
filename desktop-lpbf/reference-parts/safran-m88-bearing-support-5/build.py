"""Safran M88 (Rafale) bearing support five, LPBF nickel alloy, more than 60 per year at the Safran Additive Manufacturing
Campus (2026). Envelope reconstruction for issue 430 (grade D): no image or dimension is public; drawn as a bearing
support ring with radial struts sized for the M88 class.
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
    Source("S1", "AMAA 2026: Safran scales additive manufacturing across flight-critical engine parts", "3D Printing Industry",
           "2026-07-07",
           "https://3dprintingindustry.com/news/amaa-2026-safran-scales-additive-manufacturing-across-flight-critical-engine-parts-252495/",
           "copyrighted, cited only", "M88 bearing support five, nickel L-PBF, more than 60 per year"),
    Source("S2", "La fabrication additive facilite le ramp-up du M88", "Safran One", "2022",
           "https://one.safran-group.com/13/en/section-section-62b9c3af56738/la-fabrication-additive-facilite-le-ramp-up-du-m88",
           "copyrighted, cited only", "context: AM accessory gearbox rear case (not drawn)"),
]
d = {
    "outer_dia": Dim(420.0, "est.: outer mounting ring of a rear bearing support in a 0.7 m class engine", "+-100 mm"),
    "outer_t": Dim(4.0, "est.: outer ring wall", "+-1.5 mm"),
    "flange_w": Dim(18.0, "est.: radial width of the bolted flange", "+-6 mm"),
    "length": Dim(90.0, "est.: axial length", "+-30 mm"),
    "seat_dia": Dim(150.0, "est.: bearing seat bore (roller bearing outer race)", "+-40 mm"),
    "hub_t": Dim(8.0, "est.: hub wall around the seat", "+-3 mm"),
    "struts": Dim(10, "est.: number of radial struts", "+-4", unit="-"),
    "strut_t": Dim(6.0, "est.: strut thickness", "+-2 mm"),
    "oil_hole": Dim(5.0, "est.: oil feed bore through one strut", "+-2 mm"),
    "bolt": Dim(6.6, "est.: M6 clearance, 24 bolts", "+-1 mm"),
}
Ro, to, fw, L = d["outer_dia"].value / 2, d["outer_t"].value, d["flange_w"].value, d["length"].value
rs, th, n, ts = d["seat_dia"].value / 2, d["hub_t"].value, int(d["struts"].value), d["strut_t"].value
outer = cq.Workplane("XY").circle(Ro).circle(Ro - to).extrude(L)
flange = cq.Workplane("XY").circle(Ro + fw).circle(Ro - to).extrude(6.0)
hub = cq.Workplane("XY").circle(rs + th).circle(rs).extrude(L * 0.8).translate((0, 0, L * 0.1))
lip = cq.Workplane("XY").circle(rs + th).circle(rs - 4.0).extrude(4.0).translate((0, 0, L * 0.1))  # bearing shoulder
body = outer.union(flange).union(hub).union(lip)
for k in range(n):
    strut = (cq.Workplane("XY").rect(Ro - to - rs - th + 2.0, ts).extrude(L * 0.6)
             .translate(((Ro - to + rs + th) / 2, 0, L * 0.2)).rotate((0, 0, 0), (0, 0, 1), 360.0 * k / n))
    body = body.union(strut)
# oil feed bore through strut 0, radially, into the bearing seat
body = body.cut(cq.Workplane("YZ").circle(d["oil_hole"].value / 2).extrude(Ro - rs + 10).translate((rs - 5, 0, L * 0.5)))
bolts = [((Ro + fw / 2) * math.cos(math.radians(a)), (Ro + fw / 2) * math.sin(math.radians(a))) for a in range(0, 360, 15)]
body = body.cut(cq.Workplane("XY").pushPoints(bolts).circle(d["bolt"].value / 2).extrude(8.0).translate((0, 0, -1)))

part = Part(
    slug="safran-m88-bearing-support-5",
    name="Safran M88 (Rafale) bearing support five (LPBF nickel alloy, serial production, 2026)",
    catalog_id="safran-m88-bearing-support-5",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="the source names the part, the alloy family, the process and the rate but gives no image or dimension; "
                 "the ring-and-strut shape and every size are estimates.",
    sources=S,
    dims=d,
    plausible=["the whole shape: outer ring with a bolted flange, ten radial struts, a bearing hub with a shoulder and an oil bore",
               "every dimension (M88 class)", "IN718: the source says a nickel alloy"],
    pins_down=["an M88 bearing support printed in a nickel alloy by L-PBF at more than 60 per year (S1)"],
    still_guessed=["all geometry", "which bearing position and engine module", "the alloy"],
    min_wall=to, min_hole=d["oil_hole"].value,
    section_axis="y", view=(1.0, -1.0, 0.9),
    role="A bearing support of the Safran M88, the Rafale's turbofan: the structure that holds bearing 5 and carries its "
         "loads to the casing. Safran prints it in a nickel alloy by L-PBF at its Additive Manufacturing Campus at more "
         "than 60 a year, saying casting could not supply it with equivalent sovereignty (S1).",
    method="""
1. S1 gives only the part name, nickel L-PBF and the rate. Everything else is an estimate.
2. Drawn as a 420 mm, 4 mm-wall outer ring with an 18 mm bolted flange (24 M6 holes), ten 6 mm radial struts and a
   150 mm bearing seat with a shoulder; one strut carries a 5 mm oil bore into the seat.
""",
    section_suggestion="a full-size 11 mm slice of the hub, one strut and the outer ring (a 60 x 140 mm segment needs 0.75x on the T3 plate)",
    print_note="""
The support (about 0.46 m across, est.) is beyond FT-1. A wedge through the hub, one strut and the outer ring at
0.75x fits the T3 plate as an 11 mm slice; the 4 mm walls stay well above FT-1's limits.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.1, angtol=0.25)
