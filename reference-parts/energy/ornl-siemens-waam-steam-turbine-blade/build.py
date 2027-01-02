"""ORNL/Siemens wire-arc AM (WAAM) L-1R low-pressure steam turbine blade, 17-4PH, machined from an oversize print.
Reconstruction for issue 578 (grade C): Siemens' DOE final report (S2) states two full L-1R blades built in ORNL's WAAM
cells, about 425 mm long with a root about 82.5 mm high whose curve subtends 34.1 deg, printed with at least 5 mm of
stock and machined. Its Fig. 37 (with 75 mm and 15 mm scale bars) gives the finished blade's spanwise section, the
three-serration fir-tree root and one airfoil section, measured here. The 425 mm is read as the airfoil length: with the
scale bar the whole blade is about 500 mm and the root 80 mm. Twist, camber change and root length are estimates.
Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Metal steam turbine blade shows cutting-edge potential for critical, large 3D-printed parts", "ORNL "
           "news release", "2023-12-12", "https://www.ornl.gov/news/metal-steam-turbine-blade-shows-cutting-edge-"
           "potential-critical-large-3d-printed-parts", "copyrighted, cited only",
           "a large rotating steam turbine blade printed with Siemens Technology by wire-arc AM in a steel alloy, then "
           "machined; 12 h print, about two weeks to finish; more than 25 lb; photos"),
    Source("S2", "Ensemble Manufacturing Techniques for Steam Turbine Components Across Length Scales (final technical "
           "report, DOE FECM)", "Siemens Corporation with ORNL and EPRI (OSTI 2328579, doi 10.2172/2328579)",
           "2024-03-31", "https://www.osti.gov/biblio/2328579", "contractor report; copyrighted, cited only",
           "p. 30-31: two full L-1R turbine blades built in WAAM cells at ORNL from CAD modified for machining, printed "
           "-1 to +3 mm against it and at least 5 mm oversize against the final blade (Figs. 36-38); p. 45: about 425 mm "
           "long, root about 82.5 mm high along the blade axis, root curvature subtending 34.1 deg; 17-4PH for "
           "large-area AM of last-stage blades (p. 7, Figs. 21-27); Fig. 37: final-blade section along the span with the "
           "fir-tree root (75 mm scale bar) and an airfoil section (15 mm scale bar), measured by us"),
    Source("S3", "Edison literature search: geothermal, hydro and plant spares", "this repository, "
           "edison/geothermal-hydro-plant-spares/answer.md", "2026-12-17", "", "search summary (ours)", "summary"),
]
d = {
    "span": Dim(425.0, "S2 p. 45 (stated: about 425 mm long), read as the airfoil above the root: S2 Fig. 37 gives "
                "about 420 mm with its scale bar", "+-10"),
    "root_h": Dim(82.5, "S2 p. 45 (stated: about 82.5 mm along the blade axis); 80 mm in S2 Fig. 37", "+-3"),
    "root_arc": Dim(34.1, "S2 p. 45 (stated: the root's curvature subtends 34.1 deg)", "0", unit="deg"),
    "root_len": Dim(175.0, "est. from ORNL photos (root block 150-160 mm when scaled to 425 mm overall, so about "
                    "175-190 mm at the 500 mm the scale bar gives)", "+-20"),
    "root_top_w": Dim(68.0, "S2 Fig. 37, measured: widest shoulder at the top of the root", "+-4"),
    "lobe_w": Dim(56.0, "S2 Fig. 37, measured: first serration; then 39 and 26 mm", "+-4"),
    "neck_w": Dim(38.0, "S2 Fig. 37, measured: blade width just above the root in the spanwise section", "+-3"),
    "chord": Dim(138.0, "S2 Fig. 37, measured against the 15 mm bar (one airfoil section; ORNL photos show little "
                 "taper)", "+-8"),
    "t_root": Dim(40.0, "S2 Fig. 37, measured: spanwise section 39-41 mm thick just above the root", "+-4"),
    "t_mid": Dim(27.0, "S2 Fig. 37, measured at mid-span (25-30 mm)", "+-4"),
    "t_tip": Dim(13.0, "S2 Fig. 37, measured: 12.6-13.7 mm near the tip", "+-2"),
    "camber_root": Dim(100.0, "S2 Fig. 37 airfoil section, measured roughly (turning of a strongly curved section)",
                       "+-20", unit="deg"),
    "camber_tip": Dim(35.0, "est.", "+-15", unit="deg"),
    "twist": Dim(40.0, "est.: stagger change root to tip (not measurable from the photos)", "+-15", unit="deg"),
    "stock": Dim(5.0, "S2 p. 31 (stated: at least 5 mm of excess material on the print, machined off)", "0"),
}
L, rh, arc, rl = d["span"].value, d["root_h"].value, d["root_arc"].value, d["root_len"].value
c = d["chord"].value
t0, tm, t1 = d["t_root"].value, d["t_mid"].value, d["t_tip"].value
k0, k1, tw = d["camber_root"].value, d["camber_tip"].value, d["twist"].value
rtw, lw, nw = d["root_top_w"].value, d["lobe_w"].value, d["neck_w"].value


def section(c, tm, turn, z, rot, n=22):
    """closed cambered section as two splines, rotated by rot about the z axis through its center."""
    a1 = -math.radians(turn)
    m = 60
    xs, ys = [0.0], [0.0]
    for i in range(m):
        ph = a1 * (i + 0.5) / m
        xs.append(xs[-1] + math.cos(ph) / m)
        ys.append(ys[-1] + math.sin(ph) / m)
    Lc = c / math.hypot(xs[-1], ys[-1])
    xs = [x * Lc for x in xs]
    ys = [y * Lc for y in ys]
    cx, cy = xs[m // 2], ys[m // 2]
    up, lo = [], []
    for i in range(n + 1):
        s = (i / n) ** 1.4
        k = min(int(round(s * m)), m)
        ph = a1 * k / m
        yt = 5 * tm * c * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4) + 0.4 * s
        nx, ny = -math.sin(ph), math.cos(ph)
        up.append((xs[k] - cx + nx * yt, ys[k] - cy + ny * yt))
        lo.append((xs[k] - cx - nx * yt, ys[k] - cy - ny * yt))
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    R = lambda p: (p[0] * cr - p[1] * sr, p[0] * sr + p[1] * cr)
    up, lo = [R(p) for p in up], [R(p) for p in lo]
    wp = cq.Workplane(cq.Plane(origin=(0, 0, z), xDir=(1, 0, 0), normal=(0, 0, 1)))
    return wp.moveTo(*up[0]).spline(up[1:], includeCurrent=True).lineTo(*lo[-1]).spline(lo[::-1][1:], includeCurrent=True).close()


# chord along y (the root's length), thickness along x (the root's width), as in S2 Fig. 37
secs = [section(c, t0 / c, k0, 0.0, 90.0), section(c, tm / c, 0.5 * (k0 + k1), L / 2, 90.0 + tw / 2),
        section(c, t1 / c, k1, L, 90.0 + tw)]
wires = [s.ctx.pendingWires[0] for s in secs]
airfoil = cq.Workplane(obj=cq.Solid.makeLoft(wires, False))
# fir-tree root (S2 Fig. 37): profile in the XZ plane, widths 68 (shoulder), 56, 39 and 26 mm at the three serrations,
# swept along a circular arc that subtends 34.1 deg over the root length
hw = [rtw / 2, lw / 2, 39.0 / 2, 26.0 / 2]
zt = [-6.0, -27.0, -49.0, -70.0]
nk = [nw / 2 - 2.0, 45.0 / 2 - 2.0, 32.0 / 2 - 2.0]
prof = [(-nw / 2, 1.0), (-nw / 2, zt[0] + 4.0), (-hw[0], zt[0]), (-hw[0], zt[0] - 5.0)]
for i in range(3):
    zn = 0.5 * (zt[i] + zt[i + 1])
    prof += [(-nk[i], zn), (-hw[i + 1], zt[i + 1]), (-hw[i + 1], zt[i + 1] - 4.0)]
prof += [(-hw[3] + 3.0, -rh), (hw[3] - 3.0, -rh)]
right = [(-x, z) for x, z in reversed(prof[:-2])]
prof = prof + right
R_arc = rl / math.radians(arc)
a = math.radians(arc) / 2
path = cq.Workplane("XY").moveTo(R_arc - R_arc * math.cos(-a), R_arc * math.sin(-a)) \
    .threePointArc((0.0, 0.0), (R_arc - R_arc * math.cos(a), R_arc * math.sin(a)))
start = cq.Vector(R_arc - R_arc * math.cos(-a), R_arc * math.sin(-a), 0.0)
plane = cq.Plane(origin=start, xDir=(math.cos(a), math.sin(a), 0.0), normal=(-math.sin(a), math.cos(a), 0.0))
root = cq.Workplane(plane).polyline([(x, -z) for x, z in prof]).close().sweep(path)  # plane's local y is global -z
body = airfoil.union(root)

part = Part(
    slug="ornl-siemens-waam-steam-turbine-blade",
    name="ORNL/Siemens wire-arc AM L-1R low-pressure steam turbine blade (17-4PH), finished shape",
    catalog_id="ornl-siemens-waam-steam-turbine-blade",
    material="17-4PH",
    process="WAAM (wire arc AM) at ORNL, then machining",
    grade="C",
    grade_reason="Siemens' DOE report (S2) states the blade's length, the root height and the root's 34.1 deg arc, and its "
                 "Fig. 37 (scale bars of 75 and 15 mm) gives the finished blade's spanwise section, the three-serration "
                 "fir-tree root and one airfoil section, measured here. The twist, the camber change along the span and "
                 "the root's length are estimates, and the 425 mm is read as the airfoil length (the figure's scale bar "
                 "gives about 500 mm overall).",
    sources=S,
    dims=d,
    plausible=["40 deg twist and camber easing from 100 to 35 deg, root to tip", "the airfoil lofted through three "
               "sections of constant 138 mm chord", "a 175 mm root, curved to the stated 34.1 deg arc", "no platform "
               "beyond the root's 68 mm shoulder (none shows in S2 Fig. 37)"],
    pins_down=["two full L-1R blades built in ORNL's WAAM cells, printed at least 5 mm oversize and machined (S2)",
               "about 425 mm long; root about 82.5 mm high, its curve subtending 34.1 deg (S2)",
               "fir-tree root with three serrations, 68 mm at the shoulder narrowing to 26 mm; airfoil 40 mm thick "
               "above the root and 13 mm near the tip; one section 138 mm in chord (S2 Fig. 37, measured)",
               "12 h print, about two weeks to finish; more than 25 lb (S1)"],
    still_guessed=["twist and section shapes along the span", "root length and slot position", "whether the 425 mm "
                   "includes the root", "the exact alloy of these two blades (S2 names 17-4PH for large-area AM blades)"],
    min_wall=8.0, min_hole=None, section_axis="y", section_at=0.0, view=(1.0, -1.3, 1.7),
    role="Rotating blade of the L-1 (next-to-last) stage of a low-pressure steam turbine. Siemens and ORNL printed two "
         "by wire-arc AM in 17-4PH and machined them, to show that large blades can be made near net shape without "
         "forging dies (S1, S2).",
    method="""
1. S2 (p. 45) gives about 425 mm length, a root about 82.5 mm high and a root curve subtending 34.1 deg. Its Fig. 37
   has a spanwise section of the finished blade with a 75 mm scale bar: about 500 mm overall with an 80 mm root, so
   the 425 mm is read as the airfoil above the root.
2. From the same figure: the root is a fir-tree with three serrations, 68 mm wide at the shoulder and 56, 39 and
   26 mm at the serrations; the airfoil is 40 mm thick just above the root, 27 mm at mid-span and 13 mm near the tip.
   An airfoil section with a 15 mm bar is 138 mm in chord and strongly curved.
3. The airfoil is lofted through root, mid and tip sections of 138 mm chord with those thicknesses; the twist (40 deg)
   and the camber change are estimates. The root profile is swept along a 175 mm arc subtending 34.1 deg.
""",
    section_suggestion="print/midspan-slab-0p75x, an 11 mm slab of the airfoil at mid-span (about 139 x 32 mm in full, "
                       "longer than T3's 108 mm), at 0.75x on T3",
    print_note="""
At about 500 mm the blade is far beyond FT-1. An 11 mm slab of the airfoil fits the T3 plate at full size, and so does
an 11 mm slice of the fir-tree root (about 68 x 83 mm). The blade is a wire-arc part machined from 5 mm of stock: LPBF
is a stand-in, and 17-4PH is not an FT-1 alloy yet.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.1, angtol=0.25)
