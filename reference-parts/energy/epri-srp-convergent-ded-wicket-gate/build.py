"""EPRI/SRP hydropower wicket gate: wire-arc DED leaf printed onto a forged bar by Convergent, CF3M stainless
(casting about 550 lb before machining, about 250 lb of wire per AM gate), installed 2025. Reconstruction for issue
578 (grade D): 3DPrint.com gives masses and the material; no dimension is public. Solid leaf of about 100 kg on a
forged center bar with two trunnions, sized from the casting mass. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "How EPRI's convergent approach proves the potential of large-area DED 3D printing", "3DPrint.com",
           "2025", "https://3dprint.com/324049/how-epris-convergent-approach-proves-the-potential-of-large-area-ded-3d-"
           "printing/", "copyrighted, cited only",
           "wicket gate leaf printed by wire arc DED onto a forged bar; CF3M stainless (close to 316L); casting about "
           "550 lb before machining; about 250 lb of wire per AM gate; installation 2025 (catalog row; photos only, no "
           "dimensions)"),
    Source("S2", "Edison literature search: geothermal, hydro and plant spares", "this repository, "
           "edison/geothermal-hydro-plant-spares/answer.md", "2026-12-17", "", "search summary (ours)", "summary"),
]
d = {
    "height": Dim(1000.0, "est.: sized from the 550 lb (250 kg) casting; Salt River Project's units are mid-size", "+-30 %"),
    "leaf_len": Dim(780.0, "est.: leaf (hydrofoil) height between the trunnions", "+-30 %"),
    "chord": Dim(430.0, "est.", "+-30 %"),
    "tmax": Dim(0.20, "est.: max thickness / chord", "+-0.05", unit="-"),
    "camber": Dim(10.0, "est.: turning of the mean line", "+-5", unit="deg"),
    "bar_w": Dim(70.0, "plausible: forged bar the leaf is printed on", "+-30 %"),
    "trunnion_od": Dim(150.0, "est.", "+-30 %"),
    "trunnion_len": Dim(110.0, "est.", "+-30 %"),
    "bolt_bore": Dim(30.0, "plausible: axial bore in the upper trunnion", "unknown"),
}
Ht, Lf, c, tm = (d[k].value for k in ("height", "leaf_len", "chord", "tmax"))
tr, bw = d["camber"].value, d["bar_w"].value
Rt, Lt = d["trunnion_od"].value / 2, d["trunnion_len"].value


def profile(c, tm, turn, n=26):
    m = 60
    a1 = -math.radians(turn)
    xs, ys = [0.0], [0.0]
    for i in range(m):
        ph = a1 * (i + 0.5) / m
        xs.append(xs[-1] + math.cos(ph) / m)
        ys.append(ys[-1] + math.sin(ph) / m)
    Lc = c / math.hypot(xs[-1], ys[-1])
    xs = [x * Lc for x in xs]
    ys = [y * Lc for y in ys]
    # place the stem axis at 38 % chord
    cx, cy = xs[int(0.38 * m)], ys[int(0.38 * m)]
    up, lo = [], []
    for i in range(n + 1):
        s = (i / n) ** 1.4
        k = min(int(round(s * m)), m)
        ph = a1 * k / m
        yt = 5 * tm * c * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4) + 0.9 * s
        nx, ny = -math.sin(ph), math.cos(ph)
        up.append((xs[k] - cx + nx * yt, ys[k] - cy + ny * yt))
        lo.append((xs[k] - cx - nx * yt, ys[k] - cy - ny * yt))
    wp = cq.Workplane("XY")
    return wp.moveTo(*up[0]).spline(up[1:], includeCurrent=True).lineTo(*lo[-1]).spline(lo[::-1][1:], includeCurrent=True).close()


z0 = (Ht - Lf) / 2
leaf = profile(c, tm, tr).extrude(Lf).translate((0, 0, z0))
body = leaf
# forged center bar (rectangular, full height) fused into the leaf
body = body.union(cq.Workplane("XY").rect(bw, bw * 1.3).extrude(Ht))
# trunnions top and bottom (stem axis), round with a step
body = body.union(cq.Workplane("XY").circle(Rt).extrude(z0 + 5.0))
body = body.union(cq.Workplane("XY").workplane(offset=Ht - z0 - 5.0).circle(Rt).extrude(z0 + 5.0))
# upper trunnion: axial bolt bore and a keyway-free lever seat (smaller step)
body = body.cut(cq.Workplane("XY").workplane(offset=Ht - 180.0).circle(d["bolt_bore"].value / 2).extrude(181.0))
body = body.cut(cq.Workplane("XY").workplane(offset=-1.0).circle(d["bolt_bore"].value / 2).extrude(120.0))
body = body.translate((0, 0, -Ht / 2))

part = Part(
    slug="epri-srp-convergent-ded-wicket-gate",
    name="EPRI/SRP wicket gate: wire-arc DED leaf printed onto a forged bar (CF3M stainless)",
    catalog_id="epri-srp-convergent-ded-wicket-gate",
    material="316L",
    process="wire arc DED (Convergent), leaf on forged bar",
    grade="D",
    grade_reason="S1 gives the material (CF3M, close to 316L), masses (casting about 550 lb, about 250 lb of wire) and "
                 "the install date, with photos but no dimension. The gate is sized from the casting mass.",
    sources=S,
    dims=d,
    plausible=["1,000 mm overall, 780 mm leaf, 430 mm chord, 20 % thick, 10 deg camber", "a rectangular forged bar through "
               "the leaf and two 150 mm trunnions", "30 mm axial bores in the trunnions", "solid leaf; the AM gate is "
               "machined after printing", "density of 316L stands for CF3M (S1: close to 316L)"],
    pins_down=["wicket gate leaf printed by wire arc DED onto a forged bar, CF3M stainless (S1)", "casting about 550 lb "
               "before machining; about 250 lb of wire per AM gate (S1)", "installed 2025 at a hydro plant (S1)"],
    still_guessed=["all dimensions", "the bar's cross-section", "how the leaf is divided in layers", "trunnion detail"],
    min_wall=20.0, min_hole=d["bolt_bore"].value, section_axis="y", section_at=0.0, view=(1.0, -1.3, 0.5),
    role="Wicket gate of a hydropower turbine: one of the movable vanes ringing the runner that meter the water flow. "
         "Convergent printed the leaf by wire-arc DED onto a forged bar, cutting the lead time of a cast CF3M part, and "
         "SRP installed it in 2025 (S1).",
    method="""
1. S1 gives the alloy, the casting mass (550 lb = 250 kg) and the wire mass per AM gate (250 lb = 113 kg), not
   dimensions.
2. A 780 mm hydrofoil leaf (430 mm chord, 20 % thick) with a forged-bar spine and two 150 mm trunnions, 1 m overall, is
   sized so the gate is near the casting mass. The leaf is solid, as printed; features are plausible.
""",
    section_suggestion="an 11 mm slab of the leaf at mid-height, near the trailing edge (about 100 x 40 mm of the section), "
                       "full size on the T3 plate",
    print_note="""
The gate is 1 m tall, 430 mm in chord: far beyond FT-1. A full-size 11 mm slab of the trailing edge (the thin end,
about 100 mm of chord) fits the T3 plate; the whole airfoil section goes at 0.25x on the T3 plate.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.3, angtol=0.3)
