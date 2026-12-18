"""One of the two hydraulic actuators of USS Seawolf (SSN 21) repaired by cold spray by Norfolk Naval Shipyard for PSNS & IMF
(2021). This is an additive repair of an existing part, not a newly printed one. Grade D: the source mentions only interconnected
bores and a turntable masking setup, so this is a typical manifold-style actuator body (a forged block with a main cylinder
bore, cross-drilled interconnecting passages and ports) with a cold-sprayed repair pad on one face. The system the actuator
serves is not named; it is treated as non-nuclear (an estimate). Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "NNSY Cold Spray Team repairs hydraulic actuators for USS Seawolf", "Norfolk Naval Shipyard via DVIDS", "2021-09-09",
           "https://www.dvidshub.net/news/printable/404761", "US-gov public domain",
           "emergent cold spray repair of a hydraulic actuator, then a second one; two weeks; robot on a turntable; polymer mockup for masking; interconnected bores; text only, no dimensions"),
]
d = {
    "L": Dim(320.0, "est.: actuator body length", "+-100 mm"),
    "W": Dim(150.0, "est.: body width", "+-50 mm"),
    "H": Dim(130.0, "est.: body height", "+-40 mm"),
    "main_bore": Dim(70.0, "est.: main cylinder bore of a medium hydraulic actuator", "+-25 mm"),
    "cross_bore": Dim(16.0, "est.: interconnecting passages (S1: interconnected bores)", "+-6 mm"),
    "port_d": Dim(24.0, "est.: SAE-style service ports", "+-8 mm"),
    "repair_d": Dim(60.0, "est.: round repair zone on a sealing face (S1 does not say where)", "+-25 mm"),
    "repair_t": Dim(1.5, "est.: build-up before machining back", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, W, H = v("L"), v("W"), v("H")
body = cq.Workplane("XY").box(L, W, H).edges().fillet(6.0)
body = body.cut(cq.Workplane("YZ").workplane(offset=-L / 2 - 1).circle(v("main_bore") / 2).extrude(L + 2))
cb, pd = v("cross_bore"), v("port_d")
for x in (-L * 0.3, L * 0.3):  # cross passages from the top into the main bore, and ports on the sides
    body = body.cut(cq.Workplane("XY").workplane(offset=0).center(x, 0).circle(cb / 2).extrude(H / 2 + 1))
for x in (-L * 0.3, 0.0, L * 0.3):
    body = body.cut(cq.Workplane("XZ").workplane(offset=-W / 2 - 1).center(x, -H * 0.25).circle(pd / 2).extrude(W * 0.5))  # side ports reach the bore
body = body.cut(cq.Workplane("XZ").workplane(offset=W / 2 - 1).center(-L * 0.3, H * 0.25).circle(cb / 2).extrude(-W / 2))
# interconnect from the +y face
body = body.cut(cq.Workplane("XY").workplane(offset=H * 0.25 - cb / 2).center(0, 0).rect(L * 0.6, cb).extrude(cb))
# mounting holes
for sx in (-1, 1):
    for sy in (-1, 1):
        body = body.cut(cq.Workplane("XY").workplane(offset=-H / 2 - 1).center(sx * (L / 2 - 20), sy * (W / 2 - 20)).circle(7).extrude(H + 2))
# cold-sprayed repair pad on the top face (as sprayed, proud of the surface)
pad = cq.Workplane("XY").workplane(offset=H / 2).center(-L * 0.12, W * 0.0).circle(v("repair_d") / 2).extrude(v("repair_t"))
body = body.union(pad)
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="nnsy-ssn21-seawolf-hydraulic-actuators-cold-spray-repair", sources=S, dims=d,
    name="Hydraulic actuator of USS Seawolf (SSN 21): typical bored block body with a cold-spray repair pad (repair, not a new part)",
    catalog_id="nnsy-ssn21-seawolf-hydraulic-actuators-cold-spray-repair",
    material="17-4PH",
    process="Cold spray additive repair of an existing actuator, robot-applied on a turntable (S1)",
    grade="D",
    grade_reason="S1 says only that a hydraulic actuator (then a second) was repaired by cold spray and mentions interconnected bores; "
                 "size, shape, alloy and repair location are not published.",
    plausible=["a 320 x 150 x 130 mm block with a 70 mm main bore", "16 mm cross passages and 24 mm ports", "a 60 mm round repair pad, 1.5 mm proud (the real repair is machined flush)", "17-4PH as a stand-in (not stated)"],
    pins_down=["a hydraulic actuator of USS Seawolf, repaired by cold spray by NNSY in two weeks, and a second one found to need the same repair (S1)", "interconnected bores, so the repair needed masking (S1)"],
    still_guessed=["every dimension and the form of the actuator", "alloy", "where the repair is", "the system it serves (treated as non-nuclear, est.)"],
    min_wall=10.0, min_hole=16.0,
    section_axis="y", section_at=0.0, view=(1, -1, 0.7),
    role="Hydraulic actuator of an attack submarine (system not stated, treated as non-nuclear, est.); an existing part returned to service by cold spray (S1).",
    method="Nothing about the shape is published. A typical manifold-style actuator body stands in: a block with a main bore, cross-drilled interconnecting passages, service ports, mounting holes and a round cold-sprayed pad on one face.",
    section_suggestion="the half section through the main bore shows the interconnected passages; a 39 mm cube corner with a port, a cross bore and a 1.5 mm sprayed pad fits D40",
    print_note="320 x 150 x 130 mm: no. A cold spray repair is not an LPBF process; the useful FT-1 piece is a full-size 39 mm coupon of body wall with a 1.5 mm sprayed layer.",
    notes="An additive repair of two existing actuators; the model shows one. The 3-D printed polymer mockup in S1 is not the part. Non-nuclear status is an estimate: if the actuator turns out to serve a reactor or propulsion plant it must be dropped.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.3)
