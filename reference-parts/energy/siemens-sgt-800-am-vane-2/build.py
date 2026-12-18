"""Siemens Energy SGT-800 second-stage turbine vane (Vane 2) redesigned for AM, LPBF on an EOS M400-4, cantilevered from the outer platform. Reconstruction for issue 578 (grade D): the paper (Lindbaeck et al., ASME GT2023-103771) states the
process (LPBF, EOS M400-4), the in-wall cooling concept and the temperature results; no dimension is public, so sizes
are estimates for a ~50 MW engine. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

CANTILEVER = True
S = [
    Source("S1", "Development and validation under engine operation environment of additively manufactured hot "
           "turbine parts (Lindbaeck, Frankolin, Tuneskog, Karlsson, Wang)", "Siemens Energy, ASME Turbo Expo "
           "GT2023-103771", "2023", "https://doi.org/10.1115/gt2023-103771", "copyrighted, cited only",
           "AM vane 2: about 70 C lower average metal temperature than the cast vane (no significant cooling-air saving); cut-ups shown for vane 2; "
           "read in full from the Chalmers research repository copy (research.chalmers.se/en/publication/538796): the cast aerodynamic shape was kept and only the cooling changed, the impingement plate giving way to in-wall channels whose pitch and size were set locally; built on EOS M400-4 machines; checked by cold flow, hot-air thermography, water test, cut-ups and test bars; thermo-crystal test at full load in the SGT-800 test rig at Finspang in June 2021 (three AM vane 1, four AM HS1 and three AM vane 2, 1,342 crystals in all); long-term validation in a customer engine planned; no dimension, drawing, scale, alloy or mass is given"),
    Source("S2", "Gas turbines performance improvement enabled by additive manufacturing (Navrotsky et al.)",
           "Siemens Energy, E3S Web of Conferences 663, 01011 (IGTC 2025)", "2025",
           "https://doi.org/10.1051/e3sconf/202566301011", "CC BY 4.0",
           "the SGT-800 second-stage vane is attached by a console at the outer platform only, so aerodynamic loads raise its stress (pp. 7-9, as cited in the Edison answer)"),
]
d = {
    "span": Dim(96.0, "est.: second vane of a ~50 MW engine, taller than the first (S1 gives no size)", "+-30 %"),
    "chord": Dim(68.0, "est.", "+-30 %"),
    "turning": Dim(62.0, "est.: typical turbine nozzle, axial inflow", "+-10 deg", unit="deg"),
    "tmax": Dim(0.26, "est.", "+-0.05", unit="-"),
    "te_thk": Dim(1.5, "est.: cooled trailing edge", "+-0.5"),
    "vane_count": Dim(34, "est.: not published", "+-6", unit="count"),
    "mean_radius": Dim(370.0, "est.", "+-60"),
    "platform_t": Dim(5.0, "est.", "+-2"),
    "hook_h": Dim(8.0, "est.", "+-3"),
    "channel_count": Dim(34, "plausible: in-wall channels near the hot surface (S1, concept only)", "+-10",
                         unit="count"),
    "channel_dia": Dim(1.1, "plausible", "unknown"),
    "channel_depth": Dim(1.8, "plausible: channels close to the hot-gas surface (S1)", "unknown"),
    "cavity_wall": Dim(3.2, "est.", "+-1"),
    "te_exits": Dim(10, "plausible", "+-4", unit="count"),
}
V = cq.Vector


def camber(c, turn, a_in=0.0, m=60):
    a0 = math.radians(a_in)
    a1 = a0 - math.radians(turn)
    xs, ys = [0.0], [0.0]
    for i in range(m):
        ph = a0 + (a1 - a0) * (i + 0.5) / m
        xs.append(xs[-1] + math.cos(ph) / m)
        ys.append(ys[-1] + math.sin(ph) / m)
    L = c / math.hypot(xs[-1], ys[-1])
    xs = [x * L for x in xs]
    ys = [y * L for y in ys]
    cx, cy = xs[m // 2], ys[m // 2]
    return [(x - cx, y - cy) for x, y in zip(xs, ys)], a0, a1


def half_t(s, c, tmax, te):
    return 5 * tmax * c * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4) + 0.5 * te * s


def offset_pts(c, turn, tmax, te, inset, s0, s1, n, m=60):
    cam, a0, a1 = camber(c, turn)
    up, lo = [], []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * ((i / n) ** 1.5 if s0 == 0 else i / n)
        k = min(int(round(s * m)), m)
        ph = a0 + (a1 - a0) * k / m
        yt = max(half_t(s, c, tmax, te) - inset, 0.35)
        nx, ny = -math.sin(ph), math.cos(ph)
        up.append((cam[k][0] + nx * yt, cam[k][1] + ny * yt))
        lo.append((cam[k][0] - nx * yt, cam[k][1] - ny * yt))
    return up, lo, cam, a1


def profile(up, lo, z0):
    wp = cq.Workplane(cq.Plane(origin=(0, 0, z0), xDir=(1, 0, 0), normal=(0, 0, 1)))
    return wp.moveTo(*up[0]).spline(up[1:], includeCurrent=True).lineTo(*lo[-1]) \
        .spline(lo[::-1][1:], includeCurrent=True).close()


c, tr, tm, te = d["chord"].value, d["turning"].value, d["tmax"].value, d["te_thk"].value
H, pt, hh = d["span"].value, d["platform_t"].value, d["hook_h"].value
up, lo, cam, a1 = offset_pts(c, tr, tm, te, 0.0, 0.0, 1.0, 14)
z_lo = 0.5 if CANTILEVER else -pt + 0.5
airfoil = profile(up, lo, z_lo).extrude(H + pt - 0.5 - z_lo if CANTILEVER else H + 2 * pt - 1.0)
xs = [p[0] for p in up + lo]
ys = [p[1] for p in up + lo]
ax0, ax1 = min(xs) - 6.0, max(xs) + 4.0
pitch = 2 * math.pi * d["mean_radius"].value / d["vane_count"].value
yc = (min(ys) + max(ys)) / 2
plat_out = cq.Workplane("XY").box(ax1 - ax0, pitch, pt).translate(((ax0 + ax1) / 2, yc, H + pt / 2))
for x_h in (ax0 + 2.0, ax1 - 2.0):
    plat_out = plat_out.union(cq.Workplane("XY").box(4.0, pitch, hh).translate((x_h, yc, H + pt + hh / 2 - 0.5)))
body = airfoil.union(plat_out)
if not CANTILEVER:
    plat_in = cq.Workplane("XY").box(ax1 - ax0, pitch, pt).translate(((ax0 + ax1) / 2, yc, -pt / 2))
    for x_h in (ax0 + 2.0, ax1 - 2.0):
        plat_in = plat_in.union(cq.Workplane("XY").box(4.0, pitch, hh).translate((x_h, yc, -pt - hh / 2 + 0.5)))
    body = body.union(plat_in)
z_bot = 3.0 if CANTILEVER else 3.0
cu, cl, _, _ = offset_pts(c, tr, tm, te, d["cavity_wall"].value, 0.10, 0.74, 10)
body = body.cut(profile(cu, cl, z_bot).extrude(H - z_bot + 1.0 + (pt if CANTILEVER else -3.0) * (0 if not CANTILEVER else 1)))
feed_z0 = H if CANTILEVER else -pt - hh
body = body.cut(cq.Workplane("XY").workplane(offset=feed_z0).center(cam[30][0], cam[30][1]).rect(6.0, 3.0)
                .extrude((pt + hh + 1.0) if CANTILEVER else (hh + pt + 3.5)))
ne = int(d["te_exits"].value)
tex, tey = cam[-1]
ex = (math.cos(a1), math.sin(a1))
for i in range(ne):
    z = 6.0 + (H - 12.0) * i / (ne - 1)
    L_ = 0.26 * c + 2.0
    p = V(tex - ex[0] * (L_ / 2 - 1.0), tey - ex[1] * (L_ / 2 - 1.0), z)
    body = body.cut(cq.Workplane("XY").box(L_, 0.9, 2.2)
                    .rotate((0, 0, 0), (0, 0, 1), math.degrees(a1)).translate(p))
inset = d["channel_depth"].value
cu2, cl2, _, _ = offset_pts(c, tr, tm, te, inset, 0.02, 0.72, 400)
ring = cu2[::-1] + cl2[1:]
seg = [math.dist(ring[i], ring[i + 1]) for i in range(len(ring) - 1)]
tot = sum(seg)
nch = int(d["channel_count"].value)
tools, acc, j = [], 0.0, 0
targets = [tot * (k + 0.5) / nch for k in range(nch)]
zc0 = (-pt - hh - 1) if not CANTILEVER else -1.0
zc1 = H + 2 * pt + 2 * hh + 2 if not CANTILEVER else H + pt + hh + 1.0
for i, sgl in enumerate(seg):
    while j < nch and acc + sgl >= targets[j]:
        f = (targets[j] - acc) / sgl
        x = ring[i][0] + f * (ring[i + 1][0] - ring[i][0])
        y = ring[i][1] + f * (ring[i + 1][1] - ring[i][1])
        tools.append(cq.Solid.makeCylinder(d["channel_dia"].value / 2, zc1 - zc0, V(x, y, zc0)))
        j += 1
    acc += sgl
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(tools)))

part = Part(
    slug="siemens-sgt-800-am-vane-2",
    name="Siemens SGT-800 AM Vane 2 (second-stage vane, LPBF, cantilevered, in-wall cooling channels)",
    catalog_id="siemens-sgt-800-am-vane-2",
    material="Ni-based (alloy not stated)",
    process="LPBF (EOS M400-4)",
    grade="D",
    grade_reason="Lindbaeck et al. (S1) publish the process and the temperature result (about 70 C lower average metal temperature) and Navrotsky et al. (S2) that the vane is attached by a console at the outer platform, but no dimension; every size and the channel layout are estimates.",
    sources=S,
    dims=d,
    plausible=['all sizes (96 mm span, 68 mm chord, 34 vanes at 370 mm radius)', '34 channels of 1.1 mm, 1.8 mm under the surface, fed from the outer platform and opening at the free tip', 'a free inner end without a platform (the real vane may carry a small seal land)', 'alloy (not published)'],
    pins_down=['AM redesign of the SGT-800 second-stage vane, LPBF on an EOS M400-4, about 70 C lower average metal temperature than the cast vane (S1)', 'console attachment at the outer platform only, with higher stress from aerodynamic loads (S2)', 'validated at full load in an engine; customer-engine implementation planned (S1)'],
    still_guessed=['every dimension', 'the channel layout', 'the alloy', 'the inner tip and seal'],
    min_wall=round(d["channel_depth"].value - d["channel_dia"].value / 2, 2),
    min_hole=d["channel_dia"].value,
    section_axis="z",
    section_at=H * 0.45,
    view=(0.9, -1.2, 0.7),
    role="Second-stage turbine guide vane of the Siemens Energy SGT-800 (43 MW at its 1997 launch, up to 62 MW today, S1), held by a console at its outer platform only. Redesigned for LPBF with in-wall cooling channels it ran about 70 C cooler on average than the cast vane (S1, S2).",
    method="""
1. S1 gives the process (LPBF on an EOS M400-4), the full-load engine validation and the result: about 70 C lower
   average metal temperature. S2 gives the console attachment at the outer platform. No dimensions are published.
2. Sizes are estimates for a ~50 MW engine's second vane: 96 mm span, 68 mm chord, 34 vanes on a 370 mm radius.
3. The section is a circular-arc camber (62 deg turning) with a NACA-like thickness; 34 channels of 1.1 mm sit 1.8 mm
   below the surface and open at the free inner tip; a cavity feeds 10 trailing-edge slots.
""",
    section_suggestion="an 11 mm span slice of the airfoil (68 mm chord, cooling channels, cavity, TE slots) full size on the T3 plate",
    print_note="""
The vane is beyond FT-1 whole. The useful print is a full-size 11 mm slice of the airfoil on the T3 plate (the
chord fits the 108 mm length): the channels leave under-millimeter walls near FT-1's resolution. Print with the
channels vertical so they stay round and can be cleared of powder.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
