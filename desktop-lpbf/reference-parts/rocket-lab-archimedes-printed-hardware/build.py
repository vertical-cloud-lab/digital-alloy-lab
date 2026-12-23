"""Rocket Lab Archimedes (Neutron) printed hardware: turbopump housings, preburner and main-chamber components, valve
housings and structures are printed. Envelope reconstruction for issue 430 (grade D): the main combustion chamber and
injector head of a 733 kN LOX/methane ORSC engine, sized from the thrust with an assumed chamber pressure.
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
    Source("S1", "Rocket Lab Completes Archimedes Engine Build, Initiates Engine Test Campaign", "SatNews (Rocket Lab release)",
           "2024-05-07", "https://satnews.com/2024/05/07/rocket-lab-completes-archimedes-engine-build-initiates-engine-test-campaign/",
           "copyrighted, cited only", "printed parts list; ORSC LOX/methane; 733 kN sea level, 900 kN vacuum; nine per first stage"),
    Source("S2", "Rocket Lab Completes Successful First Hot Fire of Archimedes Engine", "Rocket Lab (investor release)", "2024-08",
           "https://investors.rocketlabcorp.com/news-releases/news-release-details/rocket-lab-completes-successful-first-hot-fire-archimedes-engine",
           "copyrighted, cited only", "first hot fire at Stennis, 102 % power (page refused the runner)"),
]
F, pc, cf = 733000.0, 10.0e6, 1.62
at = F / (cf * pc)
rt = math.sqrt(at / math.pi) * 1000
d = {
    "thrust": Dim(733.0, "S1 (stated, 165,000 lbf at full power)", "+-1 %", unit="kN"),
    "pc": Dim(10.0, "est.: an ORSC booster engine of this class", "+-25 %", unit="MPa"),
    "cf": Dim(cf, "est.: sea-level thrust coefficient for the full nozzle", "+-5 %", unit="-"),
    "throat_dia": Dim(round(2 * rt), "derived: At = F / (Cf x Pc)", "+-15 %"),
    "chamber_dia": Dim(round(2 * rt * 1.55), "est.: contraction ratio about 2.4", "+-15 %"),
    "chamber_len": Dim(300.0, "est.", "+-80 mm"),
    "conv_len": Dim(160.0, "est.", "+-50 mm"),
    "exit_dia": Dim(round(2 * rt * math.sqrt(5.0)), "est.: printed/regenerative section ends at area ratio 5, where a nozzle extension would join", "+-20 %"),
    "nozzle_len": Dim(320.0, "est.", "+-80 mm"),
    "liner": Dim(2.0, "est.: hot wall", "+-0.7 mm"),
    "gap": Dim(4.0, "est.: coolant passage (drawn as a continuous annulus)", "+-1.5 mm"),
    "jacket": Dim(8.0, "est.: structural jacket", "+-3 mm"),
    "head_od": Dim(620.0, "est.: injector head and flange", "+-80 mm"),
    "head_h": Dim(160.0, "est.: injector head with the hot-gas (oxidizer-rich) inlet dome", "+-50 mm"),
}
rc, lc, lv = d["chamber_dia"].value / 2, d["chamber_len"].value, d["conv_len"].value
re_, ln = d["exit_dia"].value / 2, d["nozzle_len"].value
tl, g, tj = d["liner"].value, d["gap"].value, d["jacket"].value
ho, hh = d["head_od"].value / 2, d["head_h"].value
body, inner = tca(rc, lc, lv, rt, re_, ln, tl, g, tj, n=30)
t = tl + g + tj
# injector head: flange disc plus a dome where the preburner's hot gas enters (simplified)
head = rev([(0, 0), (ho, 0), (ho, 40), (rc + t + 20, 40), (rc + t + 20, hh * 0.55), (0, hh * 0.55)])
dome = cq.Workplane("XY").add(cq.Solid.makeSphere(rc + t + 20, cq.Vector(0, 0, hh * 0.55), angleDegrees1=0, angleDegrees2=90))
head = head.union(dome.intersect(cq.Workplane("XY").circle(rc + t + 20).extrude(hh * 0.45).translate((0, 0, hh * 0.55))))
head = head.union(cq.Workplane("XY").circle(140).extrude(hh * 0.45 + 90).translate((0, 0, hh * 0.55)))  # hot-gas duct stub
head = head.cut(cq.Workplane("XY").circle(120).extrude(hh + 200).translate((0, 0, 40)))
# exit manifold ring for the coolant (fuel) at the end of the regenerative section
zx = -(lc + lv + ln)
ring = rev([(re_ + t, zx), (re_ + t + 45, zx), (re_ + t + 45, zx + 50), (re_ + t, zx + 50)])
shape = head.union(body).union(ring)
bolts = [((ho - 25) * math.cos(math.radians(a)), (ho - 25) * math.sin(math.radians(a))) for a in range(0, 360, 15)]
shape = shape.cut(cq.Workplane("XY").pushPoints(bolts).circle(9).extrude(42).translate((0, 0, -1)))

part = Part(
    slug="rocket-lab-archimedes-printed-hardware",
    name="Rocket Lab Archimedes main combustion chamber and injector head (printed hardware of a 733 kN LOX/methane ORSC engine)",
    catalog_id="rocket-lab-archimedes-printed-hardware",
    material="IN718",
    process="LPBF (est.; source says 3D printed)",
    grade="D",
    grade_reason="the source lists the printed parts and the thrust but no dimension; the chamber is sized from 733 kN with "
                 "an assumed 10 MPa chamber pressure, and the head and manifold are plausible shapes.",
    sources=S,
    dims=d,
    plausible=["every dimension (10 MPa, contraction 2.4, regenerative section to area ratio 5 assumed)",
               "a one-piece chamber with the injector head; the real split between printed parts is unknown",
               "coolant passages drawn as a continuous annulus", "IN718: alloys are not public (copper liners are likely)"],
    pins_down=["thrust 733 kN, LOX/methane oxidizer-rich staged combustion (S1)",
               "printed parts include turbopump housings, preburner and main-chamber components, valve housings (S1)"],
    still_guessed=["all geometry", "which chamber pieces are printed and in what alloy", "turbopump and valve housings (not drawn)"],
    min_wall=tl, min_hole=None,
    section_axis="y", view=(1.0, -1.0, 0.45),
    role="Archimedes is the reusable LOX/methane oxidizer-rich staged-combustion engine of Rocket Lab's Neutron (nine on the "
         "first stage, one vacuum version on the second). Rocket Lab prints its turbopump housings, preburner and "
         "main-chamber components, valve housings and structural parts (S1). The first engine was hot-fired at NASA Stennis "
         "in August 2024, reaching 102 % power (S2).",
    method="""
1. Thrust 733 kN (S1). With an assumed 10 MPa chamber pressure and a sea-level Cf of 1.62 the throat is about 240 mm.
2. A 370 mm chamber (300 mm cylindrical, 160 mm convergent) and a regenerative section to area ratio 5 (535 mm exit,
   where a nozzle extension would join), with a 2 mm liner, 4 mm coolant annulus and 8 mm jacket (est.).
3. A 620 mm injector-head flange with 24 bolts and a dome with a hot-gas duct stub from the oxidizer-rich preburner
   (plausible), and a coolant manifold ring at the end of the regenerative section.
""",
    section_suggestion="a full-size 11 mm segment of the chamber wall (liner, coolant passage, jacket) on the T3 plate",
    print_note="""
The chamber is about 0.6 m across and 1 m long (est.), so only a scale model (about 0.04x) or a full-size wall
segment fits FT-1. The wall segment keeps the 2 mm liner and 4 mm coolant passage at true size.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.3, angtol=0.3)
