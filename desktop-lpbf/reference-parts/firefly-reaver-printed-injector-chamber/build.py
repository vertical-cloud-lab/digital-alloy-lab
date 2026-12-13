"""Firefly Aerospace Reaver (Alpha first stage) printed injector head and combustion chamber, tap-off cycle, LOX/RP-1.
Envelope reconstruction for issue 430 (grade D): sized from the published vacuum thrust with an assumed chamber pressure;
the tap-off port is drawn on the chamber wall near the injector.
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
    Source("S1", "Firefly Aerospace buys SciTec, expanding into defense and data", "3DPrint.com", "2025-10-16",
           "https://3dprint.com/321416/firefly-aerospace-buys-scitec-expanding-into-defense-and-data/", "copyrighted, cited only",
           "Reaver and Miranda include 3D printed injector heads and combustion chambers"),
    Source("S2", "Firefly Aerospace success story: Low-Cost Expendable Launch Technology", "DARPA (SBIR)", "2021-04-16",
           "https://www.darpa.mil/sites/default/files/Firefly-Aerospace-Success-Report-1.pdf",
           "US-gov public domain (approved for public release)", "tap-off cycle; thrust-to-weight 94:1"),
    Source("S3", "Alpha", "Firefly Aerospace", "2026", "https://fireflyspace.com/alpha", "copyrighted, cited only",
           "4x Reaver, 801 kN vacuum total, Isp 295.6 s, LOX/RP-1"),
]
F, pc, cf = 801000.0 / 4, 6.0e6, 1.75
at = F / (cf * pc)
rt = math.sqrt(at / math.pi) * 1000
d = {
    "thrust_vac": Dim(200.25, "S3: 801 kN vacuum for four engines (stated), divided by four", "+-1 %", unit="kN"),
    "pc": Dim(6.0, "est.: moderate chamber pressure for a tap-off engine", "+-30 %", unit="MPa"),
    "cf": Dim(cf, "est.: vacuum thrust coefficient for the full nozzle", "+-5 %", unit="-"),
    "throat_dia": Dim(round(2 * rt), "derived: At = F / (Cf x Pc)", "+-15 %"),
    "chamber_dia": Dim(round(2 * rt * 1.6), "est.: contraction ratio about 2.6", "+-15 %"),
    "chamber_len": Dim(250.0, "est.", "+-70 mm"),
    "conv_len": Dim(110.0, "est.", "+-30 mm"),
    "exit_dia": Dim(round(2 * rt * math.sqrt(8.0)), "est.: printed regenerative section to area ratio 8", "+-20 %"),
    "nozzle_len": Dim(330.0, "est.", "+-80 mm"),
    "liner": Dim(1.5, "est.", "+-0.5 mm"),
    "gap": Dim(3.0, "est.: coolant passage (continuous annulus)", "+-1 mm"),
    "jacket": Dim(4.0, "est.", "+-1.5 mm"),
    "head_od": Dim(400.0, "est.: injector head flange", "+-60 mm"),
    "tapoff_dia": Dim(50.0, "est.: tap-off hot-gas port bore", "+-15 mm"),
}
rc, lc, lv = d["chamber_dia"].value / 2, d["chamber_len"].value, d["conv_len"].value
re_, ln = d["exit_dia"].value / 2, d["nozzle_len"].value
tl, g, tj = d["liner"].value, d["gap"].value, d["jacket"].value
ho = d["head_od"].value / 2
body, inner = tca(rc, lc, lv, rt, re_, ln, tl, g, tj, n=32)
t = tl + g + tj
head = rev([(0, 0), (ho, 0), (ho, 25), (rc + t + 10, 25), (rc + t + 10, 60), (0, 60)])
dome = cq.Workplane("XY").add(cq.Solid.makeSphere(rc + t + 10, cq.Vector(0, 0, 60), angleDegrees1=0, angleDegrees2=90))
head = head.union(dome).union(cq.Workplane("XY").circle(45).extrude(rc + t + 50).translate((0, 0, 60)))
head = head.cut(cq.Workplane("XY").add(cq.Solid.makeSphere(rc + t, cq.Vector(0, 0, 60), angleDegrees1=0, angleDegrees2=90)))
head = head.cut(cq.Workplane("XY").circle(35).extrude(rc + t + 60).translate((0, 0, 55)))
# tap-off port: a radial boss through the chamber wall 80 mm below the injector face
tr = d["tapoff_dia"].value / 2
boss = cq.Workplane("YZ").circle(tr + 12).extrude(110).translate((rc - 5, 0, -80))
shape = head.union(body).union(boss)
shape = shape.cut(cq.Workplane("YZ").circle(tr).extrude(130).translate((rc - 20, 0, -80)))
shape = shape.cut(cq.Workplane("XY").circle(rc).extrude(lc).translate((0, 0, -lc)))
bolts = [((ho - 14) * math.cos(math.radians(a)), (ho - 14) * math.sin(math.radians(a))) for a in range(0, 360, 20)]
shape = shape.cut(cq.Workplane("XY").pushPoints(bolts).circle(6).extrude(27).translate((0, 0, -1)))

part = Part(
    slug="firefly-reaver-printed-injector-chamber",
    name="Firefly Aerospace Reaver printed injector head and combustion chamber (tap-off cycle, LOX/RP-1, Alpha stage 1)",
    catalog_id="firefly-reaver-printed-injector-chamber",
    material="IN718",
    process="LPBF (est.; source says 3D printed)",
    grade="D",
    grade_reason="trade press says the injector head and chamber are printed (S1) and Firefly publishes the vacuum thrust "
                 "(S3), but no dimension is public; the chamber is sized for 200 kN at an assumed 6 MPa.",
    sources=S,
    dims=d,
    plausible=["every dimension (6 MPa, contraction 2.6, area ratio 8 assumed)", "one-piece head and chamber with a continuous "
               "coolant annulus", "a radial tap-off port 80 mm below the injector face", "IN718: the alloy is not public"],
    pins_down=["printed injector head and combustion chamber (S1)", "tap-off cycle (S2)", "200 kN vacuum per engine (S3)"],
    still_guessed=["all geometry", "the split between printed pieces", "the real tap-off location and cooling layout"],
    min_wall=tl, min_hole=None,
    section_axis="y", view=(1.0, -1.0, 0.45),
    role="Reaver is the first-stage engine of Firefly's Alpha (four per stage), a LOX/RP-1 tap-off-cycle engine that drives "
         "its turbopump with hot gas bled from the main chamber instead of a preburner (S2, S3). Trade press reports that "
         "its injector head and combustion chamber are 3D printed (S1).",
    method="""
1. Vacuum thrust per engine is 801/4 = 200 kN (S3). With an assumed 6 MPa chamber pressure and vacuum Cf 1.75 the
   throat is about 156 mm.
2. A 250 mm chamber (250 mm cylindrical, 110 mm convergent) and a regenerative section to area ratio 8 (441 mm exit);
   1.5 mm liner, 3 mm coolant annulus, 4 mm jacket (est.).
3. A 400 mm injector-head flange with 18 bolts under a LOX dome with an axial inlet, and a radial tap-off boss with a
   50 mm bore 80 mm below the face (plausible).
""",
    section_suggestion="a full-size 11 mm segment of the chamber wall through the tap-off boss on the T3 plate",
    print_note="""
The chamber is about 0.45 m across and 0.8 m long (est.), beyond FT-1. A full-size wall segment through the tap-off
boss keeps the liner, coolant passage and port at true size.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.2, angtol=0.25)
