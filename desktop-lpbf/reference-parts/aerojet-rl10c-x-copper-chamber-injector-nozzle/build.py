"""Aerojet Rocketdyne RL10C-X thrust chamber assembly: printed copper-alloy combustion chamber (with injector head)
and printed nickel-alloy regeneratively cooled nozzle. Reconstruction for issue 430: the gas-side contour is the
RL10 family's, tabulated in NASA TM-107318 (RL10A-3-3A: throat area, chamber and throat radii, area ratio against
axial position); the C-X keeps the family's 19.2 in^2 throat (est.). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

# ---- regen-chamber helpers (pasted into each wave-2A build.py; _lib/refpart.py is shared and not edited) ----
def contour(Rc, Rt, Lc, thc, R1, R2, Rd, Re, thd=None, bell=None, n_arc=4):
    """(z, r) points of the hot-gas wall, z = 0 at the injector face: cylinder of radius Rc to z = Lc, an arc of
    radius R1 into a cone at half angle thc (deg), throat arcs of radius R2 (upstream) and Rd (downstream), then a
    cone at thd (deg) or a quadratic-Bezier bell, bell = (theta_n, theta_e, Ln), out to radius Re.
    Returns (points, z_throat)."""
    t = math.radians(thc)
    pts = [(0.0, Rc), (Lc, Rc)]
    for i in range(1, n_arc + 1):
        f = t * i / n_arc
        pts.append((Lc + R1 * math.sin(f), Rc - R1 * (1 - math.cos(f))))
    z1, r1 = pts[-1]
    r2 = Rt + R2 * (1 - math.cos(t))
    z2 = z1 + (r1 - r2) / math.tan(t)
    zt = z2 + R2 * math.sin(t)
    for i in range(0, n_arc + 1):
        f = t * (1 - i / n_arc)
        pts.append((zt - R2 * math.sin(f), Rt + R2 * (1 - math.cos(f))))
    tn = math.radians(bell[0] if bell else thd)
    for i in range(1, n_arc + 1):
        f = tn * i / n_arc
        pts.append((zt + Rd * math.sin(f), Rt + Rd * (1 - math.cos(f))))
    zn, rn = pts[-1]
    if bell:
        te, Ln = math.radians(bell[1]), bell[2]
        ze = zt + Ln
        m1, m2 = math.tan(tn), math.tan(te)
        zq = (Re - rn + m1 * zn - m2 * ze) / (m1 - m2)
        rq = rn + m1 * (zq - zn)
        for i in range(1, 7):
            s = i / 6
            pts.append(((1 - s) ** 2 * zn + 2 * (1 - s) * s * zq + s ** 2 * ze,
                        (1 - s) ** 2 * rn + 2 * (1 - s) * s * rq + s ** 2 * Re))
    else:
        pts.append((zn + (Re - rn) / math.tan(tn), Re))
    return pts, zt


def r_at(pts, z):
    for (za, ra), (zb, rb) in zip(pts, pts[1:]):
        if za <= z <= zb and zb > za:
            return ra + (rb - ra) * (z - za) / (zb - za)
    return pts[0][1] if z < pts[0][0] else pts[-1][1]


def clip(pts, z0, z1):
    """The part of a (z, r) polyline between z0 and z1, with interpolated end points."""
    inner = [p for p in pts if z0 < p[0] < z1]
    return [(z0, r_at(pts, z0))] + inner + [(z1, r_at(pts, z1))]


def offset(pts, d):
    """Offset a (z, r) wall polyline outward by a normal distance d (r + d / cos(local slope)); z is kept."""
    out = []
    n = len(pts)
    for i, (z, r) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dz, dr = b[0] - a[0], b[1] - a[1]
        c = abs(dz) / math.hypot(dz, dr) if (dz or dr) else 1.0
        out.append((z, r + d / max(c, 0.6)))
    return out


def band(inner, outer, angle=360.0, start=0.0):
    """Solid of revolution about Z between an inner and an outer (z, r) polyline."""
    loop = [(r, z) for z, r in inner] + [(r, z) for z, r in reversed(outer)]
    s = cq.Workplane("XZ").polyline(loop).close().revolve(angle, (0, 0, 0), (0, 1, 0)).val()
    if start:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), start)
    return s


def ring(z0, z1, ri, ro):
    """Annular ring (or annular cavity tool) from z0 to z1 between radii ri and ro."""
    return cq.Workplane("XY").workplane(offset=z0).circle(ro).circle(ri).extrude(z1 - z0).val()


def shell(wall, z0, z1, d0, d1):
    """Contour-following shell between normal offsets d0 and d1 of the wall, from z0 to z1 (bosses, manifolds)."""
    seg = clip(wall, z0, z1)
    return band(offset(seg, d0), offset(seg, d1))


def channels(wall, z0, z1, hw, hc, width, r_ref, n, phase=0.0):
    """n axial coolant channels following the wall between z0 and z1: hot wall hw, height hc, constant angular
    width set so the channel is `width` wide at radius r_ref (so it narrows toward the throat)."""
    seg = clip(wall, z0, z1)
    a, b = offset(seg, hw), offset(seg, hw + hc)
    ang = math.degrees(width / r_ref)
    one = band(a, b, ang, -ang / 2)
    return [one.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), phase + k * 360.0 / n) for k in range(n)]


def bolt_holes(z0, z1, rbc, dh, n, phase=0.0):
    out = []
    for k in range(n):
        a = math.radians(phase + k * 360.0 / n)
        out.append(cq.Solid.makeCylinder(dh / 2, z1 - z0, cq.Vector(rbc * math.cos(a), rbc * math.sin(a), z0)))
    return out


def radial_port(z, ang_deg, r0, length, od, bore):
    """A radial boss (solid) and its bore (tool) at height z and angle ang_deg, from radius r0 outward."""
    a = math.radians(ang_deg)
    dv = cq.Vector(math.cos(a), math.sin(a), 0)
    base = cq.Vector(r0 * math.cos(a), r0 * math.sin(a), z)
    boss = cq.Solid.makeCylinder(od / 2, length, base, dv)
    tool = cq.Solid.makeCylinder(bore / 2, length + 4, base + dv * 0.5, dv)  # starts inside the manifold cavity
    return boss, tool


def chamber_volume(wall, zt):
    v = 0.0
    for (za, ra), (zb, rb) in zip(wall, wall[1:]):
        if zb <= zt + 1e-9:
            v += math.pi / 3 * (zb - za) * (ra * ra + ra * rb + rb * rb)
    return v


def lcyl_for_lstar(Lstar, Rc, Rt, args, bell=None, thd=None):
    """Barrel length that gives a target L* (mm), by bisection on the contour."""
    lo, hi = 0.0, 3000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        w, zt = contour(Rc, Rt, mid, *args, thd=thd, bell=bell)
        if chamber_volume(w, zt) / (math.pi * Rt * Rt) < Lstar:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def regen_chamber(wall, hw, hc, ow, n_ch, ch_w, ch_z0, ch_z1, manifolds, flanges, ports=(), extra_adds=(),
                  extra_tools=()):
    """Channel-wall chamber: wall band (hot wall + channel + outer wall) along the whole contour, manifold bosses
    with annular cavities (manifolds = [(z_center, width, height)]), flanges = [(z0, z1, r_in, r_out, n_bolts,
    hole_d, bolt_circle_r)], radial ports = [(z, angle, length, od, bore)] reaching into a manifold, and axial
    channels from ch_z0 to ch_z1. Returns the solid."""
    t_all = hw + hc + ow
    body = band(wall, offset(wall, t_all))
    adds, tools = list(extra_adds), list(extra_tools)
    for zc, mw, mh in manifolds:
        adds.append(shell(wall, zc - mw / 2 - 2.5, zc + mw / 2 + 2.5, 0.5, hw + mh + ow))
        tools.append(shell(wall, zc - mw / 2, zc + mw / 2, hw + 0.25, hw + mh))
    for z0, z1, ri, ro, nb, dh, rbc in flanges:
        adds.append(ring(z0, z1, ri, ro))
        if nb:
            tools += bolt_holes(z0 - 1, z1 + 1, rbc, dh, nb)
    for z, ang, length, od, bore in ports:
        r0 = r_at(wall, z) + hw + 0.5
        boss, tool = radial_port(z, ang, r0, length, od, bore)
        adds.append(boss)
        tools.append(tool)
    body = body.fuse(*adds).clean()
    tools += channels(wall, ch_z0, ch_z1, hw, hc, ch_w, r_at(wall, ch_z0) + hw + hc / 2, n_ch)
    return body.cut(*tools)
# ---- end of helpers ----


IN = 25.4
S = [
    Source("S1", "Aerojet Rocketdyne's 3D-printed RL10C-X engine passes altitude hot-fire test series", "Satnews "
           "(Aerojet Rocketdyne release)", "2021-05-11",
           "https://satnews.com/2021/05/11/aerojet-rocketdynes-3d-printed-rl10c-x-engine-passes-altitude-hot-fire-test-series/",
           "copyrighted, cited only", "copper-alloy chamber, nickel-alloy nozzle, about 24,000 lbf, over 5,000 s and "
           "32 starts, 2021 altitude series"),
    Source("S2", "RL10A-3-3A Rocket Engine Modeling Project (NASA TM-107318)", "NASA Lewis (Glenn) Research Center",
           "1997-01", "https://ntrs.nasa.gov/citations/19970010379", "US government work (public domain)",
           "Table 2.5.1: chamber 5.13 in and throat 2.47 in (radii; the throat area is 19.19 in^2, p. 15), area ratio "
           "61, 482 psia, O/F 5.26; Table 2.4.1: hot wall 0.013 in; Table E1: area ratio at 17 axial stations from "
           "-12 to +41.8 in; app. D: 360-tube pass-and-a-half jacket, inlet manifold just below the throat"),
]
# Table E1 of S2: (axial position wrt throat, in; area ratio)
E1 = [(-12.00, 4.27), (-10.00, 4.14), (-8.032, 4.00), (-6.068, 3.65), (-4.054, 2.72), (-2.018, 1.62), (-0.500, 1.11),
      (0.0, 1.0), (0.485, 1.29), (2.035, 2.35), (4.215, 4.29), (6.588, 6.93), (8.989, 9.95), (16.54, 20.7),
      (25.05, 33.2), (33.41, 45.0), (41.84, 56.1)]
d = {
    "Rt": Dim(2.47 * IN, "S2 Table 2.5.1 '2.47 in' read as the radius: pi r^2 = 19.17 in^2 matches the 19.19 in^2 "
                         "throat area on p. 15 of S2", "+-0.01 in", note="RL10A-3-3A; the C-X is assumed to keep it"),
    "Rc": Dim(5.13 * IN, "S2 Table 2.5.1 '5.13 in' read as the radius (contraction ratio 4.31, matching the 4.27 "
                         "at -12 in in Table E1)", "+-0.05 in"),
    "eps_exit": Dim(61.0, "S2 Table 2.5.1: nozzle area ratio 61 (end of the regenerative section)", "exact", unit="-"),
    "contour": Dim("17 stations", "S2 Table E1: area ratio at axial positions -12.00 to +41.84 in", "+-0.5 % (3 digits)",
                   unit=""),
    "face_to_throat": Dim(13.0 * IN, "S2 Fig. E1: the 'Injector' line at -13.0 in, read off the plot (15.4 px/in at "
                                     "200 dpi)", "+-0.3 in"),
    "z_exit": Dim(46.2, "S2 Fig. E1: the 'Nozzle Exit' line at +46.2 in, read off the plot; extrapolating Table E1 "
                        "to area ratio 61 gives 45.6 in", "+-0.6 in", unit="in wrt throat"),
    "z_joint": Dim(8.989 * IN, "est.: copper chamber to nickel nozzle joint put at the Table E1 station with area "
                               "ratio 9.95; S1 gives no split", "+-4 in"),
    "thrust": Dim(24000, "S1: about 24,000 lbf (RL10A-3-3A: 16,500 lbf at 482 psia on the same throat, S2)", "nominal",
                  unit="lbf"),
    "pc_cx": Dim(0.0, "derived: Pc = F / (Cf At) with the family throat and Cf 1.92 (est., vacuum at area ratio 61 "
                      "plus extension)", "+-8 %", unit="psia"),
    "hot_wall": Dim(1.0, "plausible for a printed copper liner (the tube wall was 0.013 in, S2), not published", "+-0.3"),
    "chan_h": Dim(3.0, "plausible, not published", "unknown"),
    "outer_wall": Dim(2.0, "plausible, not published", "+-0.5"),
    "chan_count": Dim(120, "plausible, not published (the tube jacket had 180 long tubes, S2)", "unknown", unit="count"),
    "chan_w_barrel": Dim(3.5, "plausible, not published; about 1.9 mm at the throat", "unknown"),
    "nozzle_wall": Dim(4.0, "est.: nickel-alloy channel wall, drawn solid", "+-1.5"),
    "manifold_w": Dim(22.0, "est.", "+-6"), "manifold_h": Dim(12.0, "est.", "+-4"),
    "inj_flange_t": Dim(16.0, "est.", "+-5"),
    "inj_dome_h": Dim(3.0 * IN, "est.: LOX dome of the injector head", "+-1 in"),
    "weld_land_w": Dim(12.0, "est.: weld land at the copper-to-nickel joint", "+-4"),
    "exit_ring_w": Dim(30.0, "est.: turn-around / extension attach ring at the exit", "+-10"),
}
Rt, Rc = d["Rt"].value, d["Rc"].value
L0 = d["face_to_throat"].value
# exit station read off Fig. E1 (the extrapolation of the last two Table E1 stations is kept as a check)
(z1, e1), (z2, e2) = E1[-2], E1[-1]
z_extrap = z2 + (d["eps_exit"].value - e2) / (e2 - e1) * (z2 - z1)
z_e = d["z_exit"].value
wall = [(0.0, Rc)] + [(L0 + z * IN, Rt * math.sqrt(e)) for z, e in E1] + [(L0 + z_e * IN, Rt * math.sqrt(d["eps_exit"].value))]
zt = L0
F_lbf = d["thrust"].value
At_in2 = math.pi * (Rt / IN) ** 2
d["pc_cx"].value = round(F_lbf / (1.92 * At_in2), 0)
hw, hc, ow = d["hot_wall"].value, d["chan_h"].value, d["outer_wall"].value
t_all = hw + hc + ow
mw, mh = d["manifold_w"].value, d["manifold_h"].value
zj = L0 + d["z_joint"].value
z_end = wall[-1][0]
tfl = d["inj_flange_t"].value
z_fwd = tfl + mw / 2 + 3.0
z_in = zj - d["weld_land_w"].value - mw / 2 - 3.0
cu_wall = clip(wall, 0.0, zj)
r_fl = Rc + hw + mh + ow + 10.0
flanges = [(0.0, tfl, Rc + 0.5, r_fl, 24, 8.6, r_fl - 6.0)]
ports = [(z_in, 0.0, mh + ow + 24.0, 30.0, 18.0), (z_fwd, 180.0, mh + ow + 22.0, 30.0, 18.0)]
H = d["inj_dome_h"].value
dome_out = (cq.Workplane("XZ").polyline([(0, 0), (r_fl, 0), (r_fl, -H * 0.35), (Rc * 0.55, -H * 0.85), (0, -H * 0.9)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
dome_cav = (cq.Workplane("XZ").polyline([(0, -6.0), (Rc - 5.0, -6.0), (Rc - 5.0, -H * 0.30), (Rc * 0.45, -H * 0.70),
                                         (0, -H * 0.72)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
lox_boss = cq.Solid.makeCylinder(1.5 * IN, H * 0.45, cq.Vector(0, 0, -H * 1.30))
lox_bore = cq.Solid.makeCylinder(1.0 * IN, H * 0.8, cq.Vector(0, 0, -H * 1.40))
weld = ring(zj - d["weld_land_w"].value, zj + d["weld_land_w"].value, r_at(wall, zj) + 0.5,
            r_at(wall, zj) + t_all + 4.0)
copper = regen_chamber(cu_wall, hw, hc, ow, int(d["chan_count"].value), d["chan_w_barrel"].value, z_fwd, z_in,
                       [(z_fwd, mw, mh), (z_in, mw, mh)], flanges, ports,
                       extra_adds=[dome_out, lox_boss, weld], extra_tools=[dome_cav, lox_bore])
ni_wall = clip(wall, zj, z_end)
tn = d["nozzle_wall"].value
nozzle = band(ni_wall, offset(ni_wall, tn))
Re = wall[-1][1]
exit_ring = ring(z_end - 12.0, z_end, Re + 0.5, Re + tn + d["exit_ring_w"].value)
nozzle = nozzle.fuse(exit_ring, ring(zj, zj + 20.0, r_at(wall, zj) + 0.5, r_at(wall, zj) + t_all + 4.0)).clean()
assy = cq.Workplane("XY").add(copper.fuse(nozzle).clean())
w_throat = d["chan_w_barrel"].value * (Rt + hw + hc / 2) / (Rc + hw + hc / 2)

part = Part(
    slug="aerojet-rl10c-x-copper-chamber-injector-nozzle",
    name="Aerojet Rocketdyne RL10C-X thrust chamber: printed copper-alloy chamber with injector head and printed "
         "nickel-alloy regeneratively cooled nozzle",
    catalog_id="aerojet-rl10c-x-copper-chamber-injector-nozzle",
    material="GRCop-42",
    process="LPBF",
    grade="C",
    grade_reason="the gas-side contour is the RL10 family's, tabulated in a NASA report (S2: throat, chamber radius "
                 "and area ratio at 17 axial stations, grade B for the RL10A-3-3A); that the printed C-X keeps it is "
                 "an assumption, and the walls, channels, joint and injector head are plausible.",
    sources=S,
    dims=d,
    plausible=["the copper-to-nickel joint at area ratio 10", "120 channels (3.5 mm wide in the barrel, about 1.9 mm "
               "at the throat, 3 mm tall) under a 1.0 mm hot wall in the copper chamber; the nickel nozzle's channel "
               "wall is drawn solid (4 mm)", "inlet manifold at the joint and outlet manifold behind the injector "
               "flange, one port each", "GRCop-42 for the unnamed copper alloy (S1 says 'copper alloy')",
               ],
    pins_down=[f"throat {2 * Rt / IN:.2f} in and contraction ratio {(Rc / Rt) ** 2:.2f} (S2)",
               f"contour from 17 tabulated stations (S2 Table E1); injector face 13.0 in ahead of and exit {z_e:.1f} in "
               f"behind the throat (S2 Fig. E1; Table E1 extrapolated gives {z_extrap:.1f} in): exit {2 * Re / IN:.1f} in",
               f"24,000 lbf on the family throat implies about {d['pc_cx'].value:.0f} psia (RL10A-3-3A: 482 psia "
               "for 16,500 lbf, S2), in the range of the RL10C-1"],
    still_guessed=["whether the C-X keeps the family contour exactly", "where the copper chamber ends", "every wall, "
                   "channel and manifold", "the radiation-cooled nozzle extension beyond area ratio 61 is not drawn"],
    min_wall=hw,
    min_hole=round(w_throat, 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="The RL10C-X is Aerojet Rocketdyne's additively manufactured upgrade of the RL10 LOX/LH2 expander-cycle "
         "upper-stage engine (about 24,000 lbf). The brazed stainless-tube thrust chamber is replaced by a printed "
         "copper-alloy combustion chamber and a printed nickel-alloy regeneratively cooled nozzle; hydrogen flowing "
         "through their channels is heated to drive the turbopump. Over 5,000 s and 32 starts by 2021, including a "
         "600 s altitude series (S1).",
    method=f"""
1. S2 (NASA TM-107318, RL10A-3-3A) gives the throat (radius 2.47 in, area 19.19 in^2), chamber radius (5.13 in),
   regenerative-section area ratio (61) and, in Table E1, the area ratio at 17 axial stations from 12 in ahead of
   the throat to 41.8 in behind it. Radii are Rt sqrt(area ratio).
2. Fig. E1 of S2 marks the injector face 13.0 in ahead of the throat and the nozzle exit {z_e:.1f} in behind it (read
   off the plot, +-0.3 in); the exit radius follows from area ratio 61 (extrapolating Table E1 puts that area ratio
   at {z_extrap:.1f} in, a check).
3. The C-X is assumed to keep the family throat: at 24,000 lbf (S1) this needs about {d['pc_cx'].value:.0f} psia with
   a vacuum Cf of 1.92, close to the RL10C-1's.
4. The copper chamber is drawn to area ratio 10 with channels and manifolds; the nickel nozzle continues to 61 as a
   4 mm wall with an exit ring. Channels, joint position and injector head are plausible.
""",
    images=[("ref-ntrs-19970010379-figE1.png", "S2", "US government work (public domain)",
             "S2 Fig. E1: RL10A-3-3A chamber and nozzle profile with property nodes, injector and exit marked; detail "
             "of the cast silver throat insert")],
    section_suggestion="a 10 mm-tall ring cut at the throat, split into arcs of 100 mm on the T3 plate (copper "
                       "channel wall with 120 channels)",
    print_note="""
At about 1 m across and 1.5 m long this is the largest part in the batch; FT-1 can only take coupons. Print a
full-size 100 mm arc of the throat ring (10 mm tall, 1.9 mm channels under a 1 mm wall) on the T3 plate, or the
copper chamber alone at about 0.04x as a shape model. GRCop-42 is not an FT-1 alloy yet.
""",
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.2, angtol=0.3)
