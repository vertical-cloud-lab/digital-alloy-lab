"""Pangea Aerospace DemoP1: dual regeneratively cooled LOX/methane aerospike engine, printed in GRCop-42 in two pieces by
Aenium, hot-fired at DLR Lampoldshausen (P8) in 2021. Envelope reconstruction for issue 430 (grade D): no dimension
or thrust is in the sources read, so the engine is drawn at an assumed 20 kN class.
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
    Source("S1", "Pangea Aerospace successfully hot fires AM aerospike engine", "Metal AM magazine", "2021",
           "https://www.metal-am.com/pangea-aerospace-successfully-hot-fires-am-aerospike-engine/", "copyrighted, cited only",
           "dual regenerative cooling with LOX and methane; GRCop-42 by Aenium; two printed pieces"),
    Source("S2", "A 3D Printed Aerospike Nozzle Rocket Engine Ready to Take Flight", "3Dnatives", "2021-06-17",
           "https://www.3dnatives.com/en/a-3d-printed-aerospike-engine-ready-to-take-flight-170620214/", "copyrighted, cited only",
           "Pangea/Aenium partnership, LOX/methane, GRCop-42"),
    Source("S3", "MethaLox aerospike engine during a hot-run test", "DLR", "2021",
           "https://www.dlr.de/en/images/2021/4/la-pangea-aerospike-hot-run-test", "copyrighted, cited only",
           "hot run on the P8 test stand (photo credit Pangea Aerospace)"),
    Source("S4", "Aerospike engine design drawing", "DLR", "2021", "https://www.dlr.de/en/images/2021/3/aerospike-engine-design-drawing",
           "copyrighted, cited only", "design drawing: annular chamber around a spike, GRCop42 walls cooled by the propellants"),
]
F, pc, cf = 20000.0, 3.0e6, 1.5
at = F / (cf * pc) * 1e6  # mm2
d = {
    "thrust": Dim(20.0, "est.: assumed 20 kN class (not in the sources read)", "+-50 %", unit="kN"),
    "pc": Dim(3.0, "est.", "+-40 %", unit="MPa"),
    "throat_area": Dim(round(at), "derived: F / (Cf 1.5 x Pc)", "+-50 %", unit="mm2"),
    "spike_r": Dim(56.0, "est.: spike radius at the annular throat", "+-20 mm"),
    "lip_r": Dim(round(math.sqrt(at / math.pi + 56.0 ** 2), 1), "derived: annular throat area around the 56 mm spike", "+-20 %"),
    "chamber_ri": Dim(55.0, "est.: annular chamber inner wall radius", "+-20 mm"),
    "chamber_ro": Dim(80.0, "est.: annular chamber outer wall radius", "+-20 mm"),
    "chamber_len": Dim(70.0, "est.: annular combustor length", "+-25 mm"),
    "spike_len": Dim(165.0, "est.: truncated spike length below the throat", "+-50 mm"),
    "tip_r": Dim(20.0, "est.: truncated (base) radius of the spike", "+-10 mm"),
    "liner": Dim(1.5, "est.: hot wall", "+-0.5 mm"),
    "gap": Dim(2.5, "est.: coolant passage (drawn as a continuous annulus)", "+-1 mm"),
    "head_od": Dim(220.0, "est.: injector head flange", "+-30 mm"),
    "orifice": Dim(1.5, "est.: 48 injector orifices on one ring", "+-0.5 mm"),
}
rs, rl = d["spike_r"].value, d["lip_r"].value
ri, ro, lc = d["chamber_ri"].value, d["chamber_ro"].value, d["chamber_len"].value
ls, rtip = d["spike_len"].value, d["tip_r"].value
tl, g, ho = d["liner"].value, d["gap"].value, d["head_od"].value / 2
zt = -(lc + 25.0)  # throat plane


def rev(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


# piece A: injector head + outer cowl
wall = 6.0
A = rev([(30, 25), (ho, 25), (ho, 10), (ro + wall, 10), (ro + wall, -lc), (rl + wall, zt), (rl, zt), (ro, -lc), (ro, 0), (30, 0)])
A = A.cut(rev([(ro + tl, 5), (ro + tl + g, 5), (ro + tl + g, -lc + 2), (ro + tl, -lc + 2)]))
ring = [(68.0 * math.cos(math.radians(7.5 * k)), 68.0 * math.sin(math.radians(7.5 * k))) for k in range(48)]
A = A.cut(cq.Workplane("XY").pushPoints(ring).circle(d["orifice"].value / 2).extrude(27).translate((0, 0, -1)))
for (x, y) in ((0.0, 95.0), (0.0, -95.0)):
    A = A.union(cq.Workplane("XY").center(x, y).circle(11).circle(7).extrude(30).translate((0, 0, 25)))
bolts = [((ho - 10) * math.cos(math.radians(a)), (ho - 10) * math.sin(math.radians(a))) for a in range(15, 360, 30)]
A = A.cut(cq.Workplane("XY").pushPoints(bolts).circle(4.5).extrude(17).translate((0, 0, 9)))
# piece B: spike with a stem through the head, coolant annulus and hollow core
n = 30
spk = [(rtip + (rs - rtip) * ((i / n) ** 2.2), zt - ls * (1 - i / n)) for i in range(n + 1)][::-1]  # concave plug, from throat down
outerB = [(0, 25), (30, 25), (30, 0), (ri, 0), (ri, -lc), (rs, zt)] + spk[1:] + [(0, zt - ls)]
B = rev(outerB)
gap_o = [(r - tl, z) for (r, z) in [(ri, -3), (ri, -lc), (rs, zt)] + spk[1:-1]]
gap_i = [(r - tl - g, z) for (r, z) in [(ri, -3), (ri, -lc), (rs, zt)] + spk[1:-1]]
B = B.cut(rev(gap_o + gap_i[::-1]))
core = [(max(r - 9.0, 6.0), z) for (r, z) in [(ri, -8), (ri, -lc), (rs, zt)] + spk[1:-3]]
B = B.cut(rev([(0, -8)] + core + [(0, core[-1][1])]))
B = B.cut(cq.Workplane("XY").circle(8).extrude(40).translate((0, 0, -12)))
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([A.val(), B.val()]))

part = Part(
    slug="pangea-demop1-grcop42-aerospike",
    name="Pangea Aerospace DemoP1 dual regeneratively cooled LOX/methane aerospike (LPBF GRCop-42, two pieces, Aenium, 2021)",
    catalog_id="pangea-demop1-grcop42-aerospike",
    material="GRCop-42",
    process="LPBF",
    grade="D",
    grade_reason="the sources give the topology (annular chamber, spike, both regeneratively cooled), the alloy and the "
                 "two-piece split, but no dimension or thrust; the engine is drawn at an assumed 20 kN class.",
    sources=S,
    dims=d,
    plausible=["every dimension (20 kN and 3 MPa assumed)", "the split into a head-plus-cowl piece and a spike piece",
               "continuous coolant annuli in place of channels", "one ring of 48 injector orifices and two inlet bosses"],
    pins_down=["annular combustor around a central spike, both cooled by the cryogenic propellants (S1, S4)",
               "GRCop-42 printed by Aenium in two pieces (S1, S2)"],
    still_guessed=["size and thrust", "spike contour and truncation", "cooling channel layout", "injector pattern"],
    min_wall=tl, min_hole=d["orifice"].value,
    section_axis="y", view=(1.0, -1.0, 0.45),
    role="Pangea Aerospace's first aerospike demonstrator: an annular LOX/methane combustor exhausting along a central "
         "spike, with both the outer wall and the spike regeneratively cooled by the propellants, printed in GRCop-42 by "
         "Aenium in two pieces (S1, S2) and hot-fired at DLR Lampoldshausen in 2021 (S3). It led to the ARCOS flight "
         "aerospike.",
    method="""
1. Topology from S1 and S4: an annular chamber around a spike; propellants cool both walls; two printed pieces.
2. No size is published in the sources read. A 20 kN, 3 MPa engine needs about 4,400 mm2 of throat; with a 56 mm
   spike radius at the throat the cowl lip radius is about 68 mm.
3. The annular combustor runs 70 mm between 55 and 80 mm radii; the spike is truncated 165 mm below the throat at
   20 mm radius. Walls are a 1.5 mm liner over a 2.5 mm coolant annulus (est.).
""",
    section_suggestion="a full-size 11 mm slice through the cowl lip and spike at the throat (about 150 mm across, so 0.7x on the T3 plate), or the spike tip region full size on the D40 plate",
    print_note="""
The whole engine (220 mm across, about 0.38 m long, est.) is beyond FT-1. The throat region is the interesting
section: a 0.7x, 11 mm slice fits the T3 plate. FT-1 prints AlSi10Mg; GRCop-42 is a copper alloy, so a print is a
shape check only.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
