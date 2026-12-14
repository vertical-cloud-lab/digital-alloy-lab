"""Siemens Energy SGT-700 first-stage turbine guide vane (GV1), LPBF IN939 with radial in-wall cooling channels;
field-tested from 2021 (a full AM set from 2022). Reconstruction for issue 430 (grade D): cooling layout from the
E3S 2025 paper's Fig. 6 (CC BY 4.0, committed); sizes are estimates. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Gas turbines performance improvement enabled by additive manufacturing (Navrotsky, Piegert, Fedorov, "
           "Naryzhnyy)", "Siemens Energy, E3S Web of Conferences 663, 01011 (IGTC 2025)", "2025",
           "https://doi.org/10.1051/e3sconf/202566301011", "CC BY 4.0",
           "Fig. 5 GV1 and GV2 in the engine; Fig. 6 GV1 cooling concept (meridional view with air fed at both "
           "platforms, airfoil section with in-wall channels along LE, PS and SS, TE exit); Fig. 12 full GV1 ring and "
           "a single vane; Fig. 19 GV2; text: IN939, three instrumented GV1 at positions 25-27 (March 2021), full set "
           "2022, 28,000 h and 63 starts on vane 26, channel oxidation at most 100 um; GV2 cantilevered with "
           "sub-millimeter channels, +0.6 % turbine efficiency, 30,000 h and 70 starts; walls under 0.5 mm a "
           "manufacturing challenge (read via a Wayback copy; publisher site refused the runner)"),
    Source("S2", "Streamlined frameworks for advancing metal based additive manufacturing technologies",
           "Siemens, Journal of the Global Power and Propulsion Society", "2018", "https://doi.org/10.22261/JGPPS.QJLS4L",
           "CC BY 4.0", "context: Siemens AM qualification framework"),
]
d = {
    "span": Dim(62.0, "est.: SGT-700 first-stage vane; S1 Fig. 6 shows span about 0.95 x the axial chord", "+-30 %"),
    "chord": Dim(70.0, "est.: S1 Fig. 6 meridional view (axial chord about 1.05 x span) with the section's stagger",
                 "+-30 %"),
    "turning": Dim(72.0, "S1 Fig. 6 section, axial inflow to about 72 deg exit (read off the drawing)", "+-8 deg",
                   unit="deg"),
    "tmax": Dim(0.28, "S1 Fig. 6 section, thick leading edge (read off the drawing)", "+-0.04", unit="-"),
    "te_thk": Dim(1.6, "est.: cooled trailing edge with an exit slot (S1 Fig. 6 arrow)", "+-0.5"),
    "vane_count": Dim(36, "S1: instrumented vanes at positions 25-27 so at least 27; S1 Fig. 12 ring about 18 on "
                          "half (est.)", "+-4", unit="count"),
    "mean_radius": Dim(350.0, "est.", "+-60"),
    "platform_t": Dim(5.0, "S1 Fig. 6, about 0.08 x span", "+-2"),
    "hook_h": Dim(9.0, "S1 Fig. 6, hooks at both ends of each platform", "+-3"),
    "channel_count": Dim(38, "S1 Fig. 6 section: about 38 channel dots round the profile", "+-6", unit="count"),
    "channel_dia": Dim(1.0, "est.: S1 says GV2's channels are sub-millimeter; GV1's taken as 1.0 mm", "+-0.3"),
    "channel_depth": Dim(1.6, "S1 Fig. 6: channels just under the hot surface (centerline depth est.)", "+-0.5"),
    "cavity_wall": Dim(3.4, "est.: internal cavity inside the channel ring", "+-1"),
    "te_exits": Dim(12, "S1 Fig. 6, trailing-edge exit (pin bank per text); count est.", "+-4", unit="count"),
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
airfoil = profile(up, lo, -pt + 0.5).extrude(H + 2 * pt - 1.0)
xs = [p[0] for p in up + lo]
ys = [p[1] for p in up + lo]
ax0, ax1 = min(xs) - 6.0, max(xs) + 4.0
pitch = 2 * math.pi * d["mean_radius"].value / d["vane_count"].value
yc = (min(ys) + max(ys)) / 2
plat_in = cq.Workplane("XY").box(ax1 - ax0, pitch, pt).translate(((ax0 + ax1) / 2, yc, -pt / 2))
plat_out = cq.Workplane("XY").box(ax1 - ax0, pitch, pt).translate(((ax0 + ax1) / 2, yc, H + pt / 2))
for x_h in (ax0 + 2.0, ax1 - 2.0):  # hooks/rails at both ends of each platform (S1 Fig. 6)
    plat_in = plat_in.union(cq.Workplane("XY").box(4.0, pitch, hh).translate((x_h, yc, -pt - hh / 2 + 0.5)))
    plat_out = plat_out.union(cq.Workplane("XY").box(4.0, pitch, hh).translate((x_h, yc, H + pt + hh / 2 - 0.5)))
body = airfoil.union(plat_in).union(plat_out)
# internal cavity and trailing-edge exits
cu, cl, _, _ = offset_pts(c, tr, tm, te, d["cavity_wall"].value, 0.10, 0.74, 10)
body = body.cut(profile(cu, cl, 3.0).extrude(H - 6.0))
body = body.cut(cq.Workplane("XY").workplane(offset=-pt - hh).center(cam[30][0], cam[30][1]).rect(6.0, 3.0)
                .extrude(hh + pt + 3.5))  # cavity feed through the inner platform ("air feeding 2")
ne = int(d["te_exits"].value)
tex, tey = cam[-1]
ex = (math.cos(a1), math.sin(a1))
for i in range(ne):
    z = 6.0 + (H - 12.0) * i / (ne - 1)
    L_ = 0.26 * c + 2.0
    p = V(tex - ex[0] * (L_ / 2 - 1.0), tey - ex[1] * (L_ / 2 - 1.0), z)
    body = body.cut(cq.Workplane("XY").box(L_, 0.9, 2.5)
                    .rotate((0, 0, 0), (0, 0, 1), math.degrees(a1)).translate(p))
# radial in-wall channels round the profile, fed from both platforms (S1 Fig. 6: 'air feeding 1' and '2')
inset = d["channel_depth"].value
cu2, cl2, _, _ = offset_pts(c, tr, tm, te, inset, 0.02, 0.72, 400)
ring = cu2[::-1] + cl2[1:]
seg = [math.dist(ring[i], ring[i + 1]) for i in range(len(ring) - 1)]
tot = sum(seg)
nch = int(d["channel_count"].value)
tools, acc, j = [], 0.0, 0
targets = [tot * (k + 0.5) / nch for k in range(nch)]
for i, sgl in enumerate(seg):
    while j < nch and acc + sgl >= targets[j]:
        f = (targets[j] - acc) / sgl
        x = ring[i][0] + f * (ring[i + 1][0] - ring[i][0])
        y = ring[i][1] + f * (ring[i + 1][1] - ring[i][1])
        tools.append(cq.Solid.makeCylinder(d["channel_dia"].value / 2, H + 2 * pt + 2 * hh, V(x, y, -pt - hh - 1)))
        j += 1
    acc += sgl
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(tools)))

part = Part(
    slug="siemens-sgt-700-in939-am-guide-vanes-gv1-gv2",
    name="Siemens Energy SGT-700 GV1 turbine guide vane (LPBF IN939, radial in-wall cooling channels)",
    catalog_id="siemens-sgt-700-in939-am-guide-vanes-gv1-gv2",
    material="IN939",
    process="LPBF",
    grade="D",
    grade_reason="the cooling layout (radial in-wall channels round the profile fed from both platforms, internal "
                 "cavity, trailing-edge exit) and the section and meridional shapes follow S1 Fig. 6 (CC BY 4.0), "
                 "but no dimension is published: span, chord, platform and channel sizes are estimates.",
    sources=S,
    dims=d,
    plausible=["all sizes (62 mm span, 70 mm chord, 1.0 mm channels 1.6 mm under the surface, 36 vanes at 350 mm)",
               "flat rectangular platforms with simple hooks (the real platforms are conical and shaped to the "
               "neighboring vanes)", "channels drawn straight through both platforms; the cavity fed through the "
               "inner platform; 12 trailing-edge slots in place of the pin bank"],
    pins_down=["singlet vane in IN939 with radial in-wall channels along the LE, PS and SS whose pitch is optimized "
               "round the profile, fed at the outer and inner platforms, emptying into an internal cavity and out "
               "through the trailing edge (S1 text and Fig. 6)", "at least 27 vanes in the row (S1 positions 25-27)",
               "field record: 28,000 h and 63 starts on vane 26; channel oxidation at most 100 um (S1)"],
    still_guessed=["absolute size", "the true section (Fig. 6 is an 'abstract geometry')", "the GV2 vane "
                   "(cantilevered, sub-millimeter channels) is not drawn", "film holes, coating"],
    min_wall=1.1,
    min_hole=d["channel_dia"].value,
    section_axis="z",
    section_at=H * 0.45,
    view=(0.9, -1.2, 0.7),
    role="First-stage turbine guide vane (nozzle) of the Siemens Energy SGT-700 33 MW industrial gas turbine: it "
         "turns the combustor gas onto the first rotor. Siemens redesigned it for LPBF in IN939 with radial cooling "
         "channels in the airfoil wall; three instrumented vanes entered a customer engine in March 2021 and a full "
         "set in 2022, and the AM GV2 behind it raised turbine efficiency 0.6 % (S1).",
    method="""
1. S1 (CC BY 4.0) gives the concept, not dimensions: Fig. 6 shows the vane's meridional outline (span about 0.95 x
   the axial chord, hooked platforms, air fed at both platforms) and an airfoil section with about 38 in-wall
   channels round the LE, SS and PS and a trailing-edge exit.
2. Sizes are estimates for a 33 MW engine's first vane: 62 mm span, 70 mm chord, 36 vanes on a 350 mm mean radius.
3. The section is a circular-arc camber (axial inflow, 72 deg exit) with a thick (28 %) NACA-like thickness;
   channels (1.0 mm) are spaced evenly round an offset of the profile 1.6 mm inside it; the cavity is an offset
   3.4 mm inside; 12 trailing-edge slots stand in for the pin bank.
""",
    section_suggestion="an 11 mm span slice of the airfoil (70 mm chord, 38 channels, cavity, TE slots) full size on the T3 plate",
    print_note="""
The vane (about 80 x 61 x 90 mm with hooks) is beyond FT-1 whole. The useful print is a full-size 11 mm slice of
the airfoil on the T3 plate (70 mm chord fits the 108 mm length): 38 channels of 1.0 mm, 1.6 mm under the
surface, leave about 1.1 mm walls, near what S1 calls challenging (under 0.5 mm in places). Print the slice with
the channels vertical so they stay round and can be cleared of powder.
""",
    images=[("ref-e3s-2025-fig6-gv1-cooling.png", "S1", "CC BY 4.0 (Navrotsky et al., E3S Web Conf. 663, 01011, 2025)",
             "S1 Fig. 6: GV1 cooling concept, meridional view and airfoil section with in-wall channels")],
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
