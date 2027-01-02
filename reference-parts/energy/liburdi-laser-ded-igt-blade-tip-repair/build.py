"""Liburdi laser-DED blade-tip rebuild on a generic row-1 industrial gas turbine blade. Reconstruction for issue 578
(grade D): Liburdi/McGill (S2, CC BY) show deposits on plates and blade-tip repair procedures, not a blade drawing;
this is the tip region of a plausible cooled row-1 blade (cut down at a plane, new squealer rim deposited as a distinct
body fused to the blade). Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "The development of weldable nickel-based superalloys and technologies for repair and additive "
           "manufacturing of turbine engine components", "Liburdi, ASM/EPRI Advances in Materials Technology for "
           "Fossil Power Plants 2024", "2024", "https://doi.org/10.31399/asm.cp.am-epri-2024p0650",
           "copyrighted, cited only", "LW-series repair alloys; tip repairs on IGT row-1 and single-crystal HP blades "
           "(catalog row; not read for this reconstruction)"),
    Source("S2", "Turbine blade tip repair by laser directed energy deposition additive manufacturing using a Rene 142-"
           "MERL 72 powder blend", "J. Manuf. Mater. Process. 5(1):21", "2021", "https://doi.org/10.3390/jmmp5010021",
           "CC BY 4.0", "4275M72 (75 wt% Rene 142 + 25 wt% MERL 72) laser DED deposits on Haynes 230 plates, "
           "creep at 1,255 K; no blade drawing (catalog row; figures not scaled for this model)"),
    Source("S3", "Edison literature search: industrial and power-generation gas turbines", "this repository, "
           "edison/gas-turbines-power/answer.md", "2026-12-17", "edison/gas-turbines-power/answer.md",
           "search summary (ours)", "summary"),
]
d = {
    "chord": Dim(62.0, "est.: row-1 blade of a ~100 MW class machine", "+-30 %"),
    "tmax": Dim(0.24, "est.: max thickness / chord at the tip", "+-0.06", unit="-"),
    "turning": Dim(55.0, "est.: typical rotor camber", "+-15", unit="deg"),
    "te_thk": Dim(1.2, "est.", "+-0.4"),
    "span_kept": Dim(40.0, "est.: blade height kept below the cut-down plane (the model starts there)", "+-30 %"),
    "cap": Dim(2.5, "plausible: original tip cap thickness", "+-1"),
    "wall": Dim(1.6, "plausible: airfoil wall at the tip", "+-0.6"),
    "rim_h": Dim(4.0, "plausible: rebuilt squealer rim height", "+-1.5"),
    "rim_t": Dim(1.2, "plausible: rebuilt squealer rim wall (laser DED bead width ~1 mm)", "+-0.5"),
    "cool_hole": Dim(0.9, "plausible: tip-cap cooling holes", "unknown"),
}
c, tm, tr, te = (d[k].value for k in ("chord", "tmax", "turning", "te_thk"))
H, cap, wall = d["span_kept"].value, d["cap"].value, d["wall"].value
rh, rt = d["rim_h"].value, d["rim_t"].value


def camber(c, turn, m=60):
    a1 = -math.radians(turn)
    xs, ys = [0.0], [0.0]
    for i in range(m):
        ph = a1 * (i + 0.5) / m
        xs.append(xs[-1] + math.cos(ph) / m)
        ys.append(ys[-1] + math.sin(ph) / m)
    L = c / math.hypot(xs[-1], ys[-1])
    xs = [x * L for x in xs]
    ys = [y * L for y in ys]
    cx, cy = xs[m // 2], ys[m // 2]
    return [(x - cx, y - cy) for x, y in zip(xs, ys)], a1


def half_t(s):
    return 5 * tm * c * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4) + 0.5 * te * s


def offs(inset, s0, s1, n, m=60):
    cam, a1 = camber(c, tr)
    up, lo = [], []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * ((i / n) ** 1.5 if s0 == 0 else i / n)
        k = min(int(round(s * m)), m)
        ph = a1 * k / m
        yt = max(half_t(s) - inset, 0.3)
        nx, ny = -math.sin(ph), math.cos(ph)
        up.append((cam[k][0] + nx * yt, cam[k][1] + ny * yt))
        lo.append((cam[k][0] - nx * yt, cam[k][1] - ny * yt))
    return up, lo


def profile(up, lo, z0):
    wp = cq.Workplane(cq.Plane(origin=(0, 0, z0), xDir=(1, 0, 0), normal=(0, 0, 1)))
    return wp.moveTo(*up[0]).spline(up[1:], includeCurrent=True).lineTo(*lo[-1]).spline(lo[::-1][1:], includeCurrent=True).close()


up, lo = offs(0.0, 0.0, 1.0, 14)
blade = profile(up, lo, 0.0).extrude(H)
# deposit: tip cap thickening is part of the cut-down; the new rim is a separate body (outer profile minus inner)
ri_u, ri_l = offs(rt, 0.0, 1.0, 14)
rim_outer = profile(up, lo, H - 0.5).extrude(rh + 0.5)
rim_inner = profile(ri_u, ri_l, H - 1.0).extrude(rh + 2.0)
deposit = rim_outer.cut(rim_inner)
body = blade.union(deposit)
# two internal passages (one forward, one aft) from the root up to below the cap
tools = []
for s0, s1 in ((0.10, 0.45), (0.52, 0.80)):
    cu, cl = offs(wall, s0, s1, 8)
    tools.append(profile(cu, cl, -1.0).extrude(H - cap + 1.0).val())
# tip-cap cooling holes through the cap into the squealer pocket
cam, a1 = camber(c, tr)
for s in (0.25, 0.65):
    k = int(s * 60)
    tools.append(cq.Solid.makeCylinder(d["cool_hole"].value / 2, cap + 2.0, cq.Vector(cam[k][0], cam[k][1], H - cap - 0.5)))
for t in tools:
    body = body.cut(cq.Workplane().add(t))

part = Part(
    slug="liburdi-laser-ded-igt-blade-tip-repair",
    name="Liburdi laser-DED blade-tip rebuild on a generic row-1 industrial gas turbine blade (tip region)",
    catalog_id="liburdi-laser-ded-igt-blade-tip-repair",
    material="Ni-based (alloy not stated)",
    process="laser DED (repair)",
    grade="D",
    grade_reason="S1 and S2 describe the repair alloys, deposits and properties; neither shows a blade drawing or "
                 "dimensions. The blade tip region and the squealer are a typical row-1 shape.",
    sources=S,
    dims=d,
    plausible=["62 mm chord, 24 % thick, 55 deg turning airfoil, 40 mm of span kept", "two internal passages with 1.6 mm "
               "walls and a 2.5 mm tip cap with 0.9 mm holes", "squealer rim 4 mm tall, 1.2 mm thick",
               "alloy: the real repair uses LW-series or 4275M72 powder (S1, S2) on Rene 80 / GTD111 / IN738 substrates; "
               "the model uses generic Ni-based density"],
    pins_down=["tip rebuilt by laser DED on a cut-down blade (S1, S2)", "powders LW-series and 4275M72 "
               "(75 wt% Rene 142 + 25 wt% MERL 72) (S1, S2)", "deposits tested to 1,366 K, creep at 1,255 K (S2)",
               "IGT row-1 and HP single-crystal blade tips (S1)"],
    still_guessed=["the blade", "deposit height and wall", "internal cooling", "the cut-down plane"],
    min_wall=rt, min_hole=d["cool_hole"].value, section_axis="x", section_at=-9.0, view=(1.0, -1.2, 0.9),
    role="Tip region of a row-1 turbine blade of an industrial gas turbine after Liburdi's laser-DED repair: the worn "
         "tip is cut down and a new squealer rim is deposited from a weldable superalloy powder (LW-series or "
         "4275M72). The deposit is drawn as a separate body fused to the blade (S1, S2).",
    method="""
1. S1 and S2 give the repair process, powders and properties on plates and blade tips; no blade geometry is public.
2. A hollow cambered airfoil (62 mm chord, two passages, 2.5 mm cap) is cut at a plane; the deposit is a 4 mm tall,
   1.2 mm thick squealer rim along the outer profile, unioned to the blade. All sizes are plausible.
""",
    section_suggestion="the whole tip region 11 mm tall (z 35-46): 62 x 20 mm outline with the cap, rim and holes, full "
                       "size on the T3 plate",
    print_note="""
The model is 44 mm tall; print the top 11 mm (cap and squealer, z 35-46) at full size on the T3 plate. The 1.2 mm
rim is above FT-1's wall limit; 0.9 mm holes are near the hole limit.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
