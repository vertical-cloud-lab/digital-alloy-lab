"""Rocket Lab Curie: the 3D printed, restartable 120 N liquid engine of the Electron kick stage (first flight January
2018). Envelope reconstruction for issue 430 (grade D): only the thrust class is public; the contour is sized from it.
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
    Source("S1", "Interview: Rocket Lab reaches orbit for first time, announces new advance in 3D printing powered mission",
           "3D Printing Industry", "2018-01-23",
           "https://3dprintingindustry.com/news/interview-rocket-lab-reaches-orbit-first-time-announces-new-advance-3d-printing-powered-mission-127880/",
           "copyrighted, cited only", "Curie is 3D printed like Rutherford; restartable; revealed on the 21 January 2018 flight"),
    Source("S2", "The Kick Stage: Responsible Orbital Deployment", "Rocket Lab", "2019",
           "https://rocketlabcorp.com/updates/the-kick-stage-responsible-orbital-deployment/", "copyrighted, cited only",
           "kick stage photos (page refused the runner)"),
    Source("S3", "Curie (rocket engine)", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/Curie_(rocket_engine)",
           "CC BY-SA 4.0 (text; no image used)", "thrust 120 N, Isp about 320 s, first flight January 2018"),
]
F, pc, cf = 120.0, 1.0e6, 1.8
at = F / (cf * pc) * 1e6
rt = math.sqrt(at / math.pi)
d = {
    "thrust": Dim(120.0, "S3 (stated, 120 N / 27 lbf)", "+-5 %", unit="N"),
    "pc": Dim(1.0, "est.: pressure-fed in-space engine", "+-50 %", unit="MPa"),
    "cf": Dim(cf, "est.: vacuum thrust coefficient at area ratio about 50", "+-5 %", unit="-"),
    "throat_dia": Dim(round(2 * rt, 2), "derived: At = F / (Cf x Pc)", "+-30 %"),
    "chamber_dia": Dim(22.0, "est.: contraction ratio about 6", "+-6 mm"),
    "chamber_len": Dim(35.0, "est.", "+-10 mm"),
    "conv_len": Dim(12.0, "est.", "+-4 mm"),
    "exit_dia": Dim(round(2 * rt * math.sqrt(50.0), 1), "derived: area ratio 50 (est.)", "+-30 %"),
    "nozzle_len": Dim(70.0, "est.: bell about 80 % of a 15 deg cone", "+-20 mm"),
    "wall": Dim(1.2, "est.: chamber and nozzle wall (no regenerative cooling drawn)", "+-0.5 mm"),
    "head_dia": Dim(36.0, "est.: injector head with two propellant ports", "+-8 mm"),
    "head_len": Dim(22.0, "est.", "+-6 mm"),
    "port_dia": Dim(3.0, "est.: propellant inlet bores", "+-1 mm"),
}
rc, lc, lv = d["chamber_dia"].value / 2, d["chamber_len"].value, d["conv_len"].value
re_, ln, w = d["exit_dia"].value / 2, d["nozzle_len"].value, d["wall"].value
rh, lh = d["head_dia"].value / 2, d["head_len"].value
body, inner = tca(rc, lc, lv, rt, re_, ln, w, 0.0, 0.8)
head = cq.Workplane("XY").circle(rh).extrude(lh)
flange = cq.Workplane("XY").rect(48, 48).extrude(3.0).edges("|Z").fillet(4.0).translate((0, 0, lh - 3.0))
head = head.union(flange)
for ang in (0, 180):  # two propellant inlet bosses
    boss = cq.Workplane("YZ").circle(3.5).extrude(rh + 6).translate((0, 0, lh * 0.45)).rotate((0, 0, 0), (0, 0, 1), ang)
    head = head.union(boss)
head = head.cut(cq.Workplane("XY").circle(rc).extrude(4.0))  # injector face recess
for ang in (0, 180):
    bore = cq.Workplane("YZ").circle(d["port_dia"].value / 2).extrude(rh + 7).translate((0, 0, lh * 0.45)).rotate((0, 0, 0), (0, 0, 1), ang)
    head = head.cut(bore)
pts = [(9.0 * math.cos(math.radians(a)), 9.0 * math.sin(math.radians(a))) for a in range(0, 360, 45)]
head = head.cut(cq.Workplane("XY").pushPoints(pts).circle(0.4).extrude(lh * 0.45 + 1).translate((0, 0, 3.0)))
head = head.cut(cq.Workplane("XY").pushPoints([(18.0, 18.0), (-18.0, 18.0), (18.0, -18.0), (-18.0, -18.0)]).circle(1.7)
                .extrude(4).translate((0, 0, lh - 3.5)))
shape = head.union(body)

part = Part(
    slug="rocket-lab-curie-kick-stage-engine",
    name="Rocket Lab Curie 120 N kick-stage engine (3D printed, restartable; Electron kick stage from 2018)",
    catalog_id="rocket-lab-curie-kick-stage-engine",
    material="IN718",
    process="LPBF (est.; sources say 3D printed)",
    grade="D",
    grade_reason="only the thrust (120 N) and the fact that the engine is printed are public; the contour is sized from the "
                 "thrust with assumed chamber pressure and area ratio, and the head is a plausible shape.",
    sources=S,
    dims=d,
    plausible=["every dimension (1 MPa chamber pressure, area ratio 50 assumed)", "an injector head with two side inlets and "
               "a square mounting flange", "IN718: the alloy is not public", "no regenerative cooling drawn"],
    pins_down=["thrust class 120 N (S3)", "a printed, restartable liquid engine on the kick stage (S1)"],
    still_guessed=["all geometry", "propellants (undisclosed)", "nozzle material and cooling"],
    min_wall=w, min_hole=0.8,
    section_axis="y", view=(1.0, -1.0, 0.5),
    role="Curie is the engine of the Electron kick stage, the small third stage that circularizes payload orbits after "
         "the second stage and can relight several times, then deorbit itself; it also propels Photon spacecraft. Rocket "
         "Lab prints it, as it prints the Rutherford (S1). It first flew on 21 January 2018 (S1, S3).",
    method="""
1. Thrust 120 N (S3). Chamber pressure 1 MPa and a vacuum Cf of 1.8 (area ratio about 50) are assumed, giving an
   8.4 mm throat.
2. A 22 mm chamber (35 mm long) with a 12 mm convergent and a 70 mm bell to a 60 mm exit; 1.2 mm liner plus 0.8 mm
   outer wall (no coolant passage drawn).
3. A 36 mm injector head with two side propellant inlets, eight 0.8 mm orifices and a 48 mm square flange (est.).
""",
    section_suggestion="the whole engine at 0.3x (about 18 x 18 x 39 mm) lying down on the D40 plate, or the head and chamber full size (48 x 48 x 70 mm) at 11 mm slices",
    print_note="""
At about 60 x 60 x 140 mm (est.) the engine does not fit FT-1 whole. The injector head and chamber, cut into a
full-size 11 mm slice through the axis, fit the T3 plate and keep the 0.8 mm orifices and 1.2 mm walls at true
size. The thin bell needs supports when printed on its side.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.2)
