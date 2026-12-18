"""PSM GTOP7 row-1 turbine vane in ABD-900AM (Alloyed's nickel superalloy) for SGT6-5000F (501F-class) engines, in service
at Vistra's Ontelaunee Energy Center, developed with EPRI. Reconstruction for issue 578 (grade D): the role, alloy,
field hours and plant gains are published; no dimension or drawing is. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

CANTILEVER = False
S = [
    Source("S1", "Options for improving performance of additively manufactured nickel-base superalloys for gas turbine "
           "applications (Bridges, Shingledecker, Clark, Crudden, Kirka, Fernandez-Zelaia)", "EPRI and ORNL, ASME Turbo "
           "Expo GT2023-102648", "2023", "https://doi.org/10.1115/gt2023-102648", "copyrighted, cited only",
           "PSM GTOP7 row-1 AM guide vanes in ABD-900AM (about 35% gamma-prime) for two SGT6-5000F units at Vistra "
           "Ontelaunee; more than 25,000 h, planned life about 32,000 h; about 10 MW more gas-turbine and 4 MW more "
           "steam-turbine output, about 2.5% plant efficiency; LPBF and EBPBF material studied, super-solvus heat "
           "treatment gave about 3x creep-rupture strength for LPBF (pp. 1-2, 9, as cited in the Edison answer)"),
    Source("S2", "Alloyed ABD-900AM nickel superalloy", "Alloyed", "n.d.", "https://alloyed.com/", "copyrighted, cited only",
           "alloy name only"),
    Source("S3", "Special Closed Sessions: PSM", "Combined Cycle Journal", "n.d.",
           "https://www.ccj-online.com/ccj-65/special-closed-sessions-psm/", "copyrighted, cited only",
           "PSM used AM to improve first-stage vane cooling, redesigned the vane assembly and developed its own powder "
           "alloy and process; validated in a commercial engine in 2018; GTOP7 includes the redesigned AM first-stage "
           "vane and new first- and second-stage blades (snippet from a web search, page not read in full)"),
]
d = {
    "span": Dim(140.0, "est.: 501F-class row-1 vane, no size published", "+-30 %"),
    "chord": Dim(115.0, "est.", "+-30 %"),
    "turning": Dim(75.0, "est.: typical F-class first vane", "+-10 deg", unit="deg"),
    "tmax": Dim(0.26, "est.", "+-0.05", unit="-"),
    "te_thk": Dim(1.5, "est.: cooled trailing edge", "+-0.5"),
    "vane_count": Dim(16, "est.: not published", "+-6", unit="count"),
    "mean_radius": Dim(520.0, "est.", "+-60"),
    "platform_t": Dim(8.0, "est.", "+-2"),
    "hook_h": Dim(10.0, "est.", "+-3"),
    "channel_count": Dim(56, "plausible", "+-10",
                         unit="count"),
    "channel_dia": Dim(1.2, "plausible", "unknown"),
    "channel_depth": Dim(2.0, "plausible", "unknown"),
    "cavity_wall": Dim(4.0, "est.", "+-1"),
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
rib = cq.Workplane("XY").box(2.4, 60.0, H - 8.0).translate((cam[int(0.45 * 60)][0], yc, H / 2)).intersect(airfoil)
body = body.union(rib)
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
    slug="psm-gtop7-abd900-am-row1-vane",
    name="PSM GTOP7 row-1 turbine vane in ABD-900AM (SGT6-5000F / 501F class), AM",
    catalog_id="psm-gtop7-abd900-am-row1-vane",
    material="Ni-based (alloy not stated)",  # ABD-900AM is not in DENSITY
    process="Powder bed fusion (LPBF or EBPBF; route not stated)",
    grade="D",
    grade_reason="the sources give the role, the alloy, the process family, the field hours and the plant gains, not a drawing or dimension; size comes from the 501F class and the internal cooling is a plausible two-cavity layout.",
    sources=S,
    dims=d,
    plausible=["all sizes (140 mm span, 115 mm chord, 16 vanes at 520 mm radius; PSM's vane is a modular design, drawn here as one singlet)", '56 in-wall channels of 1.2 mm 2.0 mm under the surface, a dividing rib forming leading-edge and trailing-edge cavities, 10 trailing-edge slots', 'flat platforms with hooks', 'LPBF is assumed from the study; the installed route is not stated'],
    pins_down=["row-1 hot-section guide vane of PSM's GTOP7 upgrade for SGT6-5000F (501F-class) engines, made in ABD-900AM (S1, S2)", 'more than 25,000 h at Vistra Ontelaunee, planned life about 32,000 h; about 10 MW more gas-turbine and 4 MW more steam-turbine output (S1)', 'PSM redesigned the vane assembly (modular design) with improved cooling, validated in a commercial engine in 2018 (S3)'],
    still_guessed=['every dimension', 'the cooling layout', 'whether the vane is a singlet or a segment', 'platform and hook design', 'the build route (LPBF or EBPBF)'],
    min_wall=round(d["channel_depth"].value - d["channel_dia"].value / 2, 2),
    min_hole=d["channel_dia"].value,
    section_axis="z",
    section_at=H * 0.45,
    view=(0.9, -1.2, 0.7),
    role="First-row (R1) stationary guide vane of PSM's GTOP7 upgrade for SGT6-5000F (501F-class) F-class engines, printed in ABD-900AM with improved internal cooling; it ran more than 25,000 h at Vistra's Ontelaunee Energy Center and enabled about 10 MW more gas-turbine and 4 MW more steam-turbine output (S1, S2).",
    method="""
1. S1 and S2 give the part, alloy, field hours and plant gains; S3 says PSM redesigned the first-stage vane assembly
   for AM cooling and validated it in 2018. No dimensions are published.
2. Sizes are an F-class estimate: 140 mm span, 115 mm chord, 16 vanes on a 520 mm radius.
3. A cambered NACA-like section turning 75 deg, a cavity 4 mm inside the profile with a dividing rib at 45 % chord,
   56 in-wall channels of 1.2 mm, 10 trailing-edge slots; all plausible.
""",
    section_suggestion="an 11 mm span slice of the airfoil (115 mm chord, cooling channels, cavity, TE slots) full size on the T3 plate",
    print_note="""
The vane is beyond FT-1 whole. The useful print is a full-size 11 mm slice of the airfoil on the T3 plate (the
chord fits the 108 mm length): the channels leave under-millimeter walls near FT-1's resolution. Print with the
channels vertical so they stay round and can be cleared of powder.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
