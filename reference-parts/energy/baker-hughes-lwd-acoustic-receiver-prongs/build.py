"""Baker Hughes topology-optimized acoustic receiver prongs for a logging-while-drilling (LWD) tool (2016 report).
Reconstruction for issue 578 (grade D): S1 says the straight vertical prongs were redesigned by topology optimization
based on how the sound waves behave, and that the printed prongs look like "a bunch of wriggling worms"; nothing else.
The model is a plausible receiver mount: a base with a sensor pocket and six wavy prongs of varying phase in place of
straight ones. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D Printing in the Oil Field Kicks Into Production Mode", "Journal of Petroleum Technology (SPE)", "2016-07-31",
           "https://jpt.spe.org/3d-printing-oil-field-kicks-production-mode", "copyrighted, cited only",
           "Baker Hughes LWD acoustic receiver prongs: straight vertical prongs redesigned by topology optimization based on sound-wave "
           "behavior; the printed prongs look like 'a bunch of wriggling worms'"),
]
d = {
    "base_l": Dim(34.0, "est.: receiver mount base", "+-10"),
    "base_w": Dim(16.0, "est.", "+-5"),
    "base_t": Dim(4.0, "est.", "+-2"),
    "n_prongs": Dim(6, "est.: 'a bunch' (S1)", "+-3", unit="count"),
    "prong_d": Dim(1.6, "est.: prong diameter", "+-0.6"),
    "prong_len": Dim(22.0, "est.", "+-8"),
    "amp": Dim(1.4, "est.: lateral amplitude of the waves", "+-0.8"),
    "periods": Dim(2.0, "est.", "+-1", unit="count"),
    "pad_d": Dim(3.0, "est.: contact pad at each prong tip", "+-1"),
    "pocket_d": Dim(8.0, "est.: sensor (piezo) pocket", "+-3"),
}
v = {k: float(x.value) for k, x in d.items()}
L, W, T = v["base_l"], v["base_w"], v["base_t"]
base = cq.Workplane("XY").box(L, W, T).translate((0, 0, T / 2))
base = base.cut(cq.Workplane("XY").workplane(offset=-0.5).circle(v["pocket_d"] / 2).extrude(T - 1.0))  # pocket from below
n = int(v["n_prongs"])
xs = [-L / 2 + 4 + i * (L - 8) / (n - 1) for i in range(n)]
body = base
for i, x0 in enumerate(xs):
    y0 = (-1) ** i * W / 5
    phase = i * math.pi / 3
    pts = []
    m = 24
    for k in range(m + 1):
        s = k / m
        z = T - 0.6 + s * (v["prong_len"] + 0.6)
        a = v["amp"] * math.sin(2 * math.pi * v["periods"] * s + phase) * min(1.0, 4 * s)
        b = 0.6 * v["amp"] * math.cos(2 * math.pi * v["periods"] * s + phase) * min(1.0, 4 * s)
        pts.append(cq.Vector(x0 + a, y0 + b, z))
    path = cq.Edge.makeSpline(pts)
    t0 = (pts[1] - pts[0]).normalized()
    worm = cq.Workplane(cq.Plane(origin=pts[0], xDir=(1, 0, 0) if abs(t0.x) < 0.9 else (0, 1, 0), normal=t0)).circle(v["prong_d"] / 2) \
        .sweep(cq.Workplane().add(cq.Wire.assembleEdges([path])))
    pad = cq.Workplane("XY").add(cq.Solid.makeSphere(v["pad_d"] / 2, pts[-1]))
    body = body.union(worm).union(pad)

part = Part(
    slug="baker-hughes-lwd-acoustic-receiver-prongs",
    name="Baker Hughes topology-optimized acoustic receiver prongs for an LWD tool ('wriggling worms')",
    catalog_id="baker-hughes-lwd-acoustic-receiver-prongs",
    material="Steel (grade not stated)",
    process="Metal AM (type not stated; LPBF, est.)",
    grade="D",
    grade_reason="S1 gives only a description: straight prongs redesigned by topology optimization into shapes like wriggling worms. "
                 "The base, the number, size and wave of the prongs are plausible.",
    sources=S,
    dims=d,
    plausible=["34 x 16 x 4 mm base with an 8 mm sensor pocket", "six 1.6 mm prongs, 22 mm tall, waving 1.4 mm about two periods, each "
               "with a 3 mm pad"],
    pins_down=["prongs in an LWD acoustic receiver, redesigned from straight by topology optimization based on sound-wave behavior and "
               "printed (S1)", "their look: 'a bunch of wriggling worms' (S1)"],
    still_guessed=["everything about the geometry", "what the prongs connect to", "the alloy"],
    min_wall=v["prong_d"],
    min_hole=None,
    section_axis="y",
    section_at=W / 5,
    view=(1.0, -1.4, 0.7),
    role="Part of the receiver array of a logging-while-drilling sonic tool, which listens to acoustic waves through the formation while "
         "drilling. The prong shape was optimized for how the sound travels (S1).",
    method="""
1. S1 describes the redesign in words only.
2. The model is a 34 mm base with a sensor pocket and six 1.6 mm prongs swept along wavy splines (two periods, 1.4 mm amplitude, phases staggered), with pads at the tips.
""",
    section_suggestion="the whole part at 0.86x on D40; or, at full size, an 11 mm slice lying down holding three prongs on T3",
    print_note="""
At 34 x 16 x 27.5 mm, the part is too tall for FT-1's beds (11-15 mm) in any orientation; at 0.86x it fits D40 standing up. Standing
up, the 1.6 mm wavy prongs test thin curved overhangs without supports, which is what topology-optimized shapes demand; at full
size, an 11 mm slice lying down on T3 holds three prongs.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
