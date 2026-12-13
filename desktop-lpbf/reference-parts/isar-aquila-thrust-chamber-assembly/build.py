"""Isar Aerospace Aquila thrust chamber assembly, printed in house on AMCM M 450 and EOS M 290 machines (Spectrum reached
orbit on 5 September 2026). Envelope reconstruction for issue 430 (grade D): no dimension or thrust is in the sources
read; the TCA is drawn as a one-piece regeneratively cooled chamber at an assumed 75 kN class.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

def rev(pts):
    """closed (r, z) polygon revolved about z"""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def tca(rc, lc, lv, rt, re_, ln, tl, g, tj, n=40):
    """thrust chamber from the injector face (z = 0) downward: cylinder rc x lc, cosine convergent lv to throat rt,
    power-law bell ln to exit re_. Liner tl, coolant annulus g (0 for none), jacket tj. Returns (solid, inner contour)."""
    def r_of(z):
        if z <= lc:
            return rc
        if z <= lc + lv:
            s = (z - lc) / lv
            return rc - (rc - rt) * (0.5 - 0.5 * math.cos(math.pi * s))
        s = (z - lc - lv) / ln
        return rt + (re_ - rt) * (1 - (1 - s) ** 1.7)
    zs = [i * lc / 6 for i in range(6)] + [lc + i * (lv + ln) / n for i in range(n + 1)]
    inner = [(r_of(z), -z) for z in zs]
    t = tl + g + tj
    outer = [(r + t, z) for (r, z) in inner]
    body = rev(inner + outer[::-1])
    if g > 0:
        gi = [(r + tl, z) for (r, z) in inner[1:-1]]
        go = [(r + tl + g, z) for (r, z) in inner[1:-1]]
        body = body.cut(rev(gi + go[::-1]))
    return body, inner


S = [
    Source("S1", "How EOS and AMCM technology helped Isar Aerospace reach orbit on second attempt", "VoxelMatters", "2026-09-07",
           "https://www.voxelmatters.com/how-eos-and-amcm-technology-helped-isar-aerospace-reach-orbit-on-second-attempt/",
           "copyrighted, cited only", "TCA printed on AMCM M 450 and EOS M 290; propane/LOX; nine engines on stage 1; flights"),
    Source("S2", "Isar Aerospace Completes 260-Second Hot Fire Test", "European Spaceflight", "2023-10",
           "https://europeanspaceflight.com/isar-aerospace-completes-260-second-hot-fire-test/", "copyrighted, cited only",
           "260 s firing and six restarts at Esrange"),
    Source("S3", "Isar Aerospace launches Spectrum, fails early in first stage flight", "NASASpaceflight.com", "2025-03",
           "https://www.nasaspaceflight.com/2025/03/isar-first-launch/", "copyrighted, cited only", "first flight (context)"),
]
F, pc, cf = 75000.0, 7.0e6, 1.6
at = F / (cf * pc)
rt = math.sqrt(at / math.pi) * 1000
d = {
    "thrust": Dim(75.0, "est.: assumed sea-level thrust class (not in the sources read)", "+-30 %", unit="kN"),
    "pc": Dim(7.0, "est.: gas-generator-class chamber pressure", "+-30 %", unit="MPa"),
    "cf": Dim(cf, "est.", "+-5 %", unit="-"),
    "throat_dia": Dim(round(2 * rt, 1), "derived: At = F / (Cf x Pc)", "+-20 %"),
    "chamber_dia": Dim(round(2 * rt * 1.7, 1), "est.: contraction ratio about 2.9", "+-20 %"),
    "chamber_len": Dim(180.0, "est.", "+-50 mm"),
    "conv_len": Dim(70.0, "est.", "+-20 mm"),
    "exit_dia": Dim(round(2 * rt * math.sqrt(12.0), 1), "est.: area ratio 12 for a sea-level booster engine", "+-20 %"),
    "nozzle_len": Dim(330.0, "est.", "+-80 mm"),
    "liner": Dim(1.2, "est.: hot wall", "+-0.4 mm"),
    "gap": Dim(2.0, "est.: coolant passage (continuous annulus)", "+-0.8 mm"),
    "jacket": Dim(2.5, "est.: outer wall", "+-1 mm"),
    "head_od": Dim(200.0, "est.: injector head", "+-40 mm"),
    "head_h": Dim(70.0, "est.: injector head with LOX dome and propane manifold", "+-20 mm"),
}
rc, lc, lv = d["chamber_dia"].value / 2, d["chamber_len"].value, d["conv_len"].value
re_, ln = d["exit_dia"].value / 2, d["nozzle_len"].value
tl, g, tj = d["liner"].value, d["gap"].value, d["jacket"].value
ho, hh = d["head_od"].value / 2, d["head_h"].value
body, inner = tca(rc, lc, lv, rt, re_, ln, tl, g, tj, n=36)
t = tl + g + tj
head = rev([(0, 0), (ho, 0), (ho, 18), (rc + t + 6, 18), (rc + t + 6, hh * 0.5), (0, hh * 0.5)])
dome = cq.Workplane("XY").add(cq.Solid.makeSphere(rc + t + 6, cq.Vector(0, 0, hh * 0.5), angleDegrees1=0, angleDegrees2=90))
head = head.union(dome).union(cq.Workplane("XY").circle(24).extrude(rc + t + 40).translate((0, 0, hh * 0.5)))
head = head.cut(cq.Workplane("XY").circle(18).extrude(rc + t + 60).translate((0, 0, hh * 0.5 - 5)))
head = head.cut(cq.Workplane("XY").add(cq.Solid.makeSphere(rc + t - 2, cq.Vector(0, 0, hh * 0.5), angleDegrees1=0, angleDegrees2=90)))
# propane inlet: a boss on the coolant manifold near the nozzle exit (regenerative counterflow), drawn as a ring with a port
zx = -(lc + lv + ln)
ring = rev([(re_ + t, zx + 5), (re_ + t + 22, zx + 5), (re_ + t + 22, zx + 40), (re_ + t, zx + 40)])
port = cq.Workplane("YZ").circle(14).extrude(45).translate((re_ + t + 10, 0, zx + 22))
shape = head.union(body).union(ring).union(port)
shape = shape.cut(cq.Workplane("YZ").circle(9).extrude(60).translate((re_ + t + 2, 0, zx + 22)))
bolts = [((ho - 10) * math.cos(math.radians(a)), (ho - 10) * math.sin(math.radians(a))) for a in range(0, 360, 30)]
shape = shape.cut(cq.Workplane("XY").pushPoints(bolts).circle(5).extrude(20).translate((0, 0, -1)))

part = Part(
    slug="isar-aquila-thrust-chamber-assembly",
    name="Isar Aerospace Aquila thrust chamber assembly (LPBF in house on AMCM M 450 and EOS M 290; Spectrum, orbit 2026)",
    catalog_id="isar-aquila-thrust-chamber-assembly",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="the source says the TCA is printed on the two machines but gives no dimension or thrust; the chamber is "
                 "sized for an assumed 75 kN, 7 MPa engine and drawn as one piece.",
    sources=S,
    dims=d,
    plausible=["every dimension (75 kN, 7 MPa, area ratio 12 assumed)", "a one-piece TCA (injector head, chamber, nozzle)",
               "coolant drawn as a continuous annulus with a propane inlet manifold at the nozzle exit",
               "IN718: the alloy is not public (a copper alloy liner is also plausible)"],
    pins_down=["the TCA is printed in house on AMCM M 450 and EOS M 290 machines (S1)", "LOX/propane; nine engines on stage 1 (S1)"],
    still_guessed=["all geometry", "thrust", "cooling layout", "how many printed pieces make up the TCA"],
    min_wall=tl, min_hole=None,
    section_axis="y", view=(1.0, -1.0, 0.45),
    role="The thrust chamber assembly of Isar Aerospace's Aquila, the LOX/propane engine of the Spectrum launcher (nine on "
         "the first stage, one vacuum version on the second). Isar prints the TCA in house on AMCM M 450 and EOS M 290 "
         "machines, the part EOS calls the heaviest, longest-lead and most expensive to make by other means (S1). Spectrum "
         "reached orbit on its second flight on 5 September 2026 (S1).",
    method="""
1. S1 gives the machines and the part (TCA) but no size; S2 gives the test record.
2. An assumed 75 kN, 7 MPa engine with Cf 1.6 has a 92 mm throat; a 157 mm chamber (180 mm cylindrical, 70 mm
   convergent) and a 330 mm bell to area ratio 12 (320 mm exit).
3. Walls: 1.2 mm liner, 2 mm coolant annulus, 2.5 mm jacket; a 200 mm injector head with a LOX dome and axial inlet;
   a propane manifold ring and port at the nozzle exit (all est.).
""",
    section_suggestion="a full-size 11 mm segment of the chamber wall at the throat on the T3 plate",
    print_note="""
The TCA is about 0.33 m across and 0.65 m long (est.), beyond FT-1. A full-size wall segment at the throat keeps the
1.2 mm liner and 2 mm coolant passage at true size; the whole TCA at 0.06x fits the D40 plate as a shape model.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.1, angtol=0.25)
