"""Siemens Energy V64.3 stage-1 vane with printed in-wall cooling (in service since 2021, 25 % less cooling air).
Reconstruction for issue 578 (grade D): the RAPID + TCT 2025 abstract gives the claim and the service date; no
dimension is public. Drawn as a ~65 MW class first vane: cambered airfoil with a hollow core, 1 mm channels inside
the walls and platforms at both ends. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additively Manufactured Turbine Vane 1 with In-Wall Cooling Design", "Siemens Energy, RAPID + TCT 2025 "
           "session page (SME)", "2025", "https://events.sme.org/event/rapid-tct-2025/planning/UGxhbm5pbmdfODgyOTM3",
           "copyrighted, cited only", "V64.3 vane 1 printed with in-wall cooling; 25 % less cooling air; in service since "
           "2021 (catalog row; abstract only)"),
    Source("S2", "Edison literature search: industrial and power-generation gas turbines", "this repository, "
           "edison/gas-turbines-power/answer.md", "2026-12-17", "edison/gas-turbines-power/answer.md",
           "search summary (ours)", "summary"),
]
d = {
    "span": Dim(95.0, "est.: stage-1 vane of a ~65 MW class machine (V64.3A)", "+-30 %"),
    "chord": Dim(78.0, "est.", "+-30 %"),
    "turning": Dim(70.0, "est.: typical first-stage nozzle", "+-10", unit="deg"),
    "tmax": Dim(0.28, "est.", "+-0.06", unit="-"),
    "te_thk": Dim(1.5, "est.", "+-0.5"),
    "wall": Dim(3.4, "plausible: wall thick enough to hold in-wall channels", "+-1"),
    "channel": Dim(1.0, "plausible: in-wall cooling channel diameter", "unknown"),
    "platform": Dim(5.0, "plausible", "+-2"),
    "channels_per_side": Dim(10, "plausible", "+-4", unit="count"),
}
c, tr, tm, te = (d[k].value for k in ("chord", "turning", "tmax", "te_thk"))
H, wall, ch, pt = d["span"].value, d["wall"].value, d["channel"].value, d["platform"].value
NC = int(d["channels_per_side"].value)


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
        up.append((cam[k][0] + nx * yt, cam[k][1] + ny * yt, nx, ny))
        lo.append((cam[k][0] - nx * yt, cam[k][1] - ny * yt, -nx, -ny))
    return up, lo


def profile(up, lo, z0):
    u = [p[:2] for p in up]
    l = [p[:2] for p in lo]
    wp = cq.Workplane(cq.Plane(origin=(0, 0, z0), xDir=(1, 0, 0), normal=(0, 0, 1)))
    return wp.moveTo(*u[0]).spline(u[1:], includeCurrent=True).lineTo(*l[-1]).spline(l[::-1][1:], includeCurrent=True).close()


up, lo = offs(0.0, 0.0, 1.0, 14)
body = profile(up, lo, 0.0).extrude(H)
# platforms: rounded rectangles around the airfoil
for z0 in (-pt, H):
    body = body.union(cq.Workplane("XY").workplane(offset=z0).rect(c + 16.0, 0.75 * c).extrude(pt))
cu, cl = offs(wall, 0.10, 0.72, 10)
tools = [profile(cu, cl, -pt - 1.0).extrude(H + 2 * pt + 2.0).val()]      # hollow core, open at both platforms (feed and plug)
# in-wall channels at mid-wall: z-parallel cylinders on each side, from below the inner platform up to 6 mm below the tip
mid = wall / 2
mu, ml = offs(mid, 0.16, 0.66, NC - 1)
for pts in (mu, ml):
    for p in pts:
        tools.append(cq.Solid.makeCylinder(ch / 2, H - 6.0 + pt + 1.0, cq.Vector(p[0], p[1], -pt - 1.0)))
        # exit: a short cross hole into the core at the channel's tip end
        tools.append(cq.Solid.makeCylinder(ch / 2, wall, cq.Vector(p[0] + p[2] * 0.0, p[1], H - 6.5), cq.Vector(-p[2], -p[3], 0)))
for t in tools:
    body = body.cut(cq.Workplane().add(t))

part = Part(
    slug="siemens-energy-v64-3-vane-1-in-wall-cooling",
    name="Siemens Energy V64.3 stage-1 vane with printed in-wall cooling",
    catalog_id="siemens-energy-v64-3-vane-1-in-wall-cooling",
    material="Ni-based (alloy not stated)",
    process="AM (technology not stated; LPBF est.)",
    grade="D",
    grade_reason="S1 states the in-wall cooling design, 25 % less cooling air and service since 2021 but no dimension "
                 "or figure; the airfoil, platforms and channel layout are typical for a ~65 MW class first vane.",
    sources=S,
    dims=d,
    plausible=["95 mm span, 78 mm chord, 70 deg turning, 3.4 mm wall", "twenty 1 mm channels in the wall mid-thickness "
               "with cross-hole exits into the core", "plain rectangular platforms; open core (a cover or insert "
               "would close it)", "alloy"],
    pins_down=["first-stage vane of the V64.3 gas turbine with additively manufactured in-wall cooling (S1)",
               "uses 25 % less cooling air; in service since 2021 (S1)"],
    still_guessed=["all dimensions", "the channel layout", "process", "alloy"],
    min_wall=(wall - ch) / 2, min_hole=ch, section_axis="z", section_at=H / 2, view=(1.0, -1.2, 0.8),
    role="First-stage stator vane (nozzle guide vane) of Siemens Energy's V64.3 (about 65 MW) gas turbine. A printed "
         "wall holds small cooling channels inside it ('in-wall cooling'), which Siemens says cuts the cooling air "
         "by 25 %; the part has been in service since 2021 (S1).",
    method="""
1. S1 gives the design idea, the air saving and the service date; no dimensions are public.
2. A cambered airfoil (78 mm chord, 95 mm span, 70 deg turning) with a 3.4 mm wall, a hollow core, and two rows of
   ten 1 mm channels at mid-wall, platforms at both ends; every size is plausible.
""",
    section_suggestion="an 11 mm span slice of the airfoil at mid-span, full size (78 x 35 mm): the 3.4 mm wall with "
                       "its twenty 1 mm channels, on the T3 plate",
    print_note="""
The vane is 105 mm tall with platforms; print the 11 mm mid-span slice at full size on the T3 plate. The 1 mm
channels are near FT-1's hole limit and the 1.2 mm ligaments at the channels are above its wall limit.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
