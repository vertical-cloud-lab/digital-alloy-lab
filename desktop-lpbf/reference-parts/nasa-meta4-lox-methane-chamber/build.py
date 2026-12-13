"""NASA MSFC META4 (Methane Engine Thrust Assembly, 4K lbf) regeneratively cooled LOX/methane chamber, LPBF
GRCop-84 in two printed sections joined by a bolted mid-section joint (unit #2/#3 configuration).
Reconstruction for issue 430 (upgraded 2026-12-13: proportions scaled from the NASA photo of units #1 and #2,
S1 Fig. 15; nominal chamber pressure from S1 Fig. 16). Every number is a Dim with its source.
Build only through the repo's wrapper (see README).
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments "
           "and Hot-Fire Testing Results (AIAA-2018-4625)", "NASA MSFC", "2018",
           "https://ntrs.nasa.gov/citations/20180006344", "US-gov public domain",
           "Table 1 (PF037 Methane 4K injector: 40 swirl-coax elements, Pc 175-335 psia); Table 2 hot-fire record; "
           "META4X4 'chamber diameter reduced by 30%'; Fig. 15 photo of units #1 and #2 (proportions); Fig. 16 "
           "'Nominal Pc = 285 psig'; Fig. 14 aft flange"),
    Source("S2", "Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid "
           "Rocket Engine Applications (AIAA-2017-4670)", "NASA MSFC / GRC", "2017",
           "https://ntrs.nasa.gov/citations/20170008950", "US-gov public domain",
           "META4 text: injector-end inner diameter close to 6 in, META4x4 4 in; two printed sections; aft inlet "
           "manifold with welded closeout; forward open manifold and welded copper flange; Fig. 20 (aft end on TS115)"),
    Source("S3", "Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid "
           "Rocket Engine Applications (JPC 2017 slides)", "NASA MSFC", "2017-07-10",
           "https://ntrs.nasa.gov/citations/20170008942", "US-gov public domain",
           "slide 10: 'Full length - 4K-lbf thrust methane chamber' photo (aft flange and throat neck of unit #1)"),
    Source("S4", "Performance and Stability Analyses of Rocket Thrust Chambers with Oxygen/Methane Propellants (JPC 2010)",
           "NASA MSFC", "2010-07-25", "https://ntrs.nasa.gov/citations/20100034924", "US-gov public domain",
           "MSFC's in-house 28- and 40-element LOX/LCH4 swirl-coax injectors ran in 5.66 in diameter combustor "
           "hardware (the 'available, high performance injector' of S2)"),
]
d = {
    "thrust": Dim(4000, "S1/S2: 4K lbf class (stated)", "nominal", unit="lbf"),
    "Dc": Dim(round(4.0 / 0.7 * IN, 1), "S1: META4X4 has a 4 in bore and a chamber diameter 'reduced by 30%' from META4, "
              "so 4 / 0.7 = 5.71 in; S2: 'close to 6 in'; S4: MSFC's 40-element LOX/LCH4 injectors ran in 5.66 in "
              "hardware (derived from stated numbers)", "+-0.1 in",
              note="S1 Table 1 lists 6.6 in for the PF037 Methane 4K injector, which contradicts both statements; "
                   "read as a misprint of 5.66"),
    "pc": Dim(300, "S1 Fig. 16: 'Nominal Pc = 285 psig' on META4 #2, so about 300 psia (stated); throttled to 150 psig",
              "+-5", unit="psia"),
    "cf": Dim(1.40, "est.: sea-level test with a short nozzle (area ratio about 2.5)", "+-0.06", unit="-"),
    "Dt": Dim(0.0, "derived: At = F / (Cf Pc) from the stated thrust class and nominal Pc", "+-5 % (from Cf)"),
    "mm_per_px": Dim(0.0, "S1 Fig. 15 (unit #2), scale set by the barrel waist = bore + 2 x wall stack", "+-5 %",
                     unit="mm/px"),
    "waist_px": Dim(205, "S1 Fig. 15, unit #2: barrel exterior at its waist (measured)", "+-6 px", unit="px"),
    "wall_stack": Dim(5.5, "est.: 1 mm hot wall + 2.5 mm channel + 2 mm outer wall at the barrel waist", "+-1.5"),
    "persp": Dim(1.035, "S1 Fig. 15: camera about 15 deg above the units (top-face ellipses about 0.26 of their "
                 "width), so heights are divided by cos 15 deg", "+-0.02", unit="-"),
    "L_overall": Dim(410.0, "S1 Fig. 15, unit #2: forward flange top to aft flange bottom, 550 px, less about 25 mm of "
                     "flange top faces seen from above (scaled)", "+-25"),
    "fwd_flange_od": Dim(0.0, "S1 Fig. 15, unit #2: forward flange / separate fuel manifold ring, 366 px (scaled)", "+-6 %"),
    "fwd_flange_t": Dim(20.0, "S1 Fig. 15, unit #2: knurled copper ring 25 px (scaled)", "+-5"),
    "skin_r": Dim("91 / 82 / 78 / 85 / 99", "S1 Fig. 15, unit #2: barrel exterior radius at z 20, 60, 100, 140, 175 mm "
                  "(240, 215, 205, 225, 260 px, scaled); the barrel section is waisted", "+-5 %"),
    "joint_z": Dim(210.0, "S1 Fig. 15, unit #2: bolted joint plane between the copper (barrel-side) and dark "
                   "(throat-side) flanges (scaled)", "+-15"),
    "joint_flange_od": Dim(0.0, "S1 Fig. 15, unit #2: 322 px (scaled)", "+-6 %"),
    "joint_flange_t": Dim(35.0, "S1 Fig. 15, unit #2: copper flange side 45 px (scaled); holds the crossover manifold",
                          "+-6"),
    "joint_flange2_t": Dim(12.0, "S1 Fig. 15, unit #2: dark flange below it, 15 px (scaled)", "+-4"),
    "joint_bolts": Dim(16, "S1 Fig. 15, unit #2: 8 bolt heads on the visible half (counted)", "+-2", unit="count"),
    "joint_bc": Dim(225.0, "S1 Fig. 15, unit #2: bolt heads span about 296 px (scaled)", "+-12"),
    "joint_hole": Dim(7.1, "est.: 1/4 in bolts (heads about 12 px)", "+-2"),
    "sleeve_r": Dim(80.0, "S1 Fig. 15, unit #2: brass-colored ring below the joint, 210 px (scaled)", "+-5 %"),
    "sleeve_len": Dim(51.0, "S1 Fig. 15, unit #2: 65 px (scaled)", "+-6"),
    "neck_r_aft": Dim(63.5, "S1 Fig. 15, unit #2: neck where it enters the aft flange, 167 px (scaled)", "+-5 %"),
    "aft_flange_od": Dim(0.0, "S1 Fig. 15, units #1 and #2: aft flange (stands on the table), 310 px (scaled)", "+-6 %"),
    "aft_flange_t": Dim(43.0, "S1 Fig. 15, unit #2: cylindrical side 55 px (scaled); conical back face above it",
                        "+-6"),
    "aft_cone_len": Dim(37.0, "S1 Fig. 15 / S2 Fig. 20: conical back face from the neck to the flange rim (scaled, "
                        "corrected for the view from above)", "+-10"),
    "aft_bolts": Dim(12, "S1 Fig. 14 and S2 Fig. 20: 12 bolt holes on the aft flange face; S1 Fig. 15: 12 oval openings "
                     "where they break out on the conical back face (counted)", "exact", unit="count"),
    "aft_bc_frac": Dim(0.88, "S2 Fig. 20 / S1 Fig. 14: bolt circle about 0.88-0.92 of the aft flange OD (measured)",
                       "+-0.04", unit="-"),
    "aft_hole": Dim(16.0, "S1 Fig. 15: openings about 20 px wide (scaled)", "+-3"),
    "De": Dim(0.0, "S2 Fig. 20 / S1 Fig. 14: exit opening about 0.6 of the aft flange OD (0.57 across, 0.69 along the "
              "oblique view; scaled)", "+-10 %"),
    "z_throat": Dim(334.0, "S1 Fig. 15: just inside the aft flange, aft of the neck (the neck's exterior at the flange "
                    "rim is still about 127 mm across); scaled position", "+-15"),
    "conv_half_angle": Dim(25.0, "est.: the neck exterior tapers at about 18 deg in S1 Fig. 15; a 25 deg wall fits "
                           "inside it with the channel stack", "+-7 deg", unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.: barrel-to-cone blend radius over throat radius", "0.5-1.5", unit="-"),
    "R2_over_Rt": Dim(1.5, "est.: Rao convention", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "bell_theta_n": Dim(28.0, "est.", "", unit="deg"), "bell_theta_e": Dim(14.0, "est.", "", unit="deg"),
    "hot_wall": Dim(1.0, "est.", "+-0.3"), "chan_h": Dim(2.5, "est.", "unknown"),
    "chan_w_barrel": Dim(2.2, "est.: narrows by the radius ratio to about 1.4 mm at the throat", "unknown"),
    "chan_count": Dim(96, "plausible, not published", "unknown", unit="count"),
}

# ---- regen-chamber helpers (copied from the first build; refpart.py is not edited) ----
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
    """Offset a (z, r) wall polyline outward by a normal distance d (r + d / cos(local slope)); z is kept, so the
    result is still single-valued in z and never self-intersects."""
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


def channels(wall, z0, z1, hw, hc, width, r_ref, n, phase=0.0):
    """n axial coolant channels following the wall contour between z0 and z1: hot wall hw, height hc, and a
    constant angular width set so the channel is `width` wide at radius r_ref (so it narrows toward the throat,
    as real channels do). Returns a list of solids (tools for one boolean cut)."""
    seg = clip(wall, z0, z1)
    a, b = offset(seg, hw), offset(seg, hw + hc)
    ang = math.degrees(width / r_ref)
    one = band(a, b, ang, -ang / 2)
    return [one.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), phase + k * 360.0 / n) for k in range(n)]


def bolt_holes(z0, z1, rbc, dh, n, phase=0.0):
    out = []
    for k in range(n):
        a = math.radians(phase + k * 360.0 / n)
        out.append(cq.Workplane("XY").workplane(offset=z0).center(rbc * math.cos(a), rbc * math.sin(a))
                   .circle(dh / 2).extrude(z1 - z0).val())
    return out
# ---- end of helpers ----


# ---------------- scale and derived numbers ----------------
F, PC, CF = d["thrust"].value, d["pc"].value, d["cf"].value
Dt = math.sqrt(4 * F / (CF * PC) / math.pi) * IN
d["Dt"].value = round(Dt, 1)
Rc = d["Dc"].value / 2
Rt = Dt / 2
k = (d["Dc"].value + 2 * d["wall_stack"].value) / d["waist_px"].value  # mm per px (widths)
d["mm_per_px"].value = round(k, 3)
d["fwd_flange_od"].value = round(366 * k, 0)
d["joint_flange_od"].value = round(322 * k, 0)
d["aft_flange_od"].value = round(310 * k, 0)
d["De"].value = round(0.60 * d["aft_flange_od"].value, 0)
Re = d["De"].value / 2
L = d["L_overall"].value
zt_target = d["z_throat"].value
Ln = L - zt_target
args_c = (d["conv_half_angle"].value, d["R1_over_Rt"].value * Rt, d["R2_over_Rt"].value * Rt,
          d["Rd_over_Rt"].value * Rt, Re)
bell = (d["bell_theta_n"].value, d["bell_theta_e"].value, Ln)
# barrel length so that the throat lands at the scaled position
lo, hi = 0.0, zt_target
for _ in range(50):
    mid = (lo + hi) / 2
    _, ztm = contour(Rc, Rt, mid, *args_c, bell=bell, n_arc=3)
    lo, hi = (mid, hi) if ztm < zt_target else (lo, mid)
Lc = (lo + hi) / 2
wall, zt = contour(Rc, Rt, Lc, *args_c, bell=bell, n_arc=4)
d["L_cyl"] = Dim(round(Lc, 1), "derived: barrel length that puts the throat at the scaled position", "+-20")
z_exit = wall[-1][0]


def chamber_volume(wall, zt):
    v = 0.0
    for (za, ra), (zb, rb) in zip(wall, wall[1:]):
        if zb <= zt + 1e-9:
            v += math.pi / 3 * (zb - za) * (ra * ra + ra * rb + rb * rb)
    return v


Lstar = chamber_volume(wall, zt) / (math.pi * Rt * Rt)
d["Lstar"] = Dim(round(Lstar / IN, 1), "derived from this contour (check: typical LOX/CH4 values are 30-50 in)", "+-15 %",
                 unit="in")
eps = (Re / Rt) ** 2
CR = (Rc / Rt) ** 2

# ---------------- solids ----------------
def revolve_rz(pts):
    """Closed (r, z) loop revolved about Z."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()


def spline_skin(zr):
    """Exterior radius through the scaled photo points, cosine-eased between them."""
    out = []
    for i in range(len(zr) - 1):
        (z0, r0), (z1, r1) = zr[i], zr[i + 1]
        for j in range(8):
            s = j / 8
            # cosine ease between points keeps the waist smooth
            w = (1 - math.cos(math.pi * s)) / 2
            out.append((z0 + (z1 - z0) * s, r0 + (r1 - r0) * w))
    out.append(zr[-1])
    return out


tf = d["fwd_flange_t"].value
zj = d["joint_z"].value
tj1, tj2 = d["joint_flange_t"].value, d["joint_flange2_t"].value
z_j1 = zj - tj1          # top of the barrel-side joint flange
z_j2 = zj + tj2          # bottom of the throat-side joint flange
z_sl = z_j2 + d["sleeve_len"].value
z_rim = zt_target - 4.0  # neck enters the aft flange's conical back face
z_af = L - d["aft_flange_t"].value
R_af = d["aft_flange_od"].value / 2

# forward (barrel) section: gas wall to the waisted skin
skin_pts = spline_skin([(tf, 91.0), (60.0, 82.0), (100.0, 78.0), (140.0, 85.0), (z_j1, 99.0)])
fwd = revolve_rz([(Rc, tf), (Rc, z_j1)] + [(r, z) for z, r in reversed(skin_pts)])
fwd_fl = ring(0.0, tf, Rc, d["fwd_flange_od"].value / 2)
j1 = ring(z_j1, zj, Rc, d["joint_flange_od"].value / 2)
j2 = ring(zj, z_j2, Rc, d["joint_flange_od"].value / 2 - 2.0)
# aft (throat) section: sleeve, neck, conical back face, aft flange; inner surface = gas wall
gas_a = clip(wall, z_j2, L)
outer_a = [(z_j2, d["sleeve_r"].value), (z_sl, d["sleeve_r"].value), (z_rim, d["neck_r_aft"].value),
           (z_rim, d["neck_r_aft"].value + 2.5), (z_af, R_af), (L, R_af)]
loop_a = [(r, z) for z, r in gas_a] + [(r, z) for z, r in reversed(outer_a)]
aft = revolve_rz(loop_a)
# barrel between the joint flanges' inner faces is already inside j1/j2; gas wall cut below
body = cq.Workplane("XY").add(fwd).union(cq.Workplane("XY").add(fwd_fl)).union(cq.Workplane("XY").add(j1)) \
    .union(cq.Workplane("XY").add(j2)).union(cq.Workplane("XY").add(aft))
# bore of the forward and joint flanges (gas side) is the barrel radius; make sure nothing protrudes into it
bore = band([(z, 0.5) for z, _ in clip(wall, -1.0, L + 1.0)], clip(wall, -1.0, L + 1.0))
body = body.cut(cq.Workplane("XY").add(bore))

hw, hc = d["hot_wall"].value, d["chan_h"].value
tools = []
# channel path resampled to a dozen points (memory: 96 channels following every contour point overflowed the 3 GB cap)
z_ch = [24.0, Lc - 2.0, Lc + 12.0, Lc + 30.0, Lc + 50.0, zt - 10.0, zt, zt + 10.0, zt + 28.0, zt + 48.0, L - 22.0]
wall_ch = [(z, r_at(wall, z)) for z in z_ch]
tools += channels(wall_ch, 24.0, L - 22.0, hw, hc, d["chan_w_barrel"].value, Rc + hw + hc / 2, int(d["chan_count"].value))
# manifolds: forward open manifold (feeds the injector), crossover at the joint, aft inlet manifold
tools.append(ring(tf + 2.0, tf + 16.0, Rc + hw + 0.3, Rc + 12.0))
tools.append(ring(zj - 22.0, zj - 6.0, Rc + hw + 0.3, Rc + 18.0))
tools.append(ring(L - 36.0, L - 18.0, r_at(wall, L - 18.0) + hw + 0.3, r_at(wall, L - 18.0) + 20.0))
# bolt holes: forward flange (two circles), joint (16), aft (12, break out on the conical back face)
fo = d["fwd_flange_od"].value / 2
tools += bolt_holes(-1.0, tf + 1.0, fo - 15.0, 17.5, 12)
tools += bolt_holes(-1.0, tf + 1.0, 98.0, 13.5, 12, 15.0)
tools += bolt_holes(z_j1 - 1.0, z_j2 + 1.0, d["joint_bc"].value / 2, d["joint_hole"].value,
                    int(d["joint_bolts"].value), 11.25)
tools += bolt_holes(z_rim, L + 1.0, d["aft_bc_frac"].value * R_af, d["aft_hole"].value, int(d["aft_bolts"].value), 15.0)
# two separate cuts: the channels first, then manifolds and bolt holes (one boolean with overlapping channel and
# manifold tools overflowed the 3 GB cap)
nch = int(d["chan_count"].value)
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tools[:nch])))
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tools[nch:])))
shape = body

part = Part(
    slug="nasa-meta4-lox-methane-chamber",
    name="NASA MSFC META4 4K lbf LOX/methane regeneratively cooled chamber (LPBF GRCop-84, two sections, bolted joint)",
    catalog_id="nasa-meta4-lox-methane-chamber",
    material="GRCop-84",
    process="LPBF",
    grade="C",
    grade_reason="the exterior (overall length, waisted barrel section, joint flanges, neck, aft flange, flange "
                 "diameters, bolt counts) is scaled from NASA's photo of units #1 and #2 (S1 Fig. 15), with the scale "
                 "set by the bore (5.71 in, from the stated 4 in META4X4 bore being 30 % smaller; 'close to 6 in' in "
                 "S2) plus an estimated 5.5 mm wall stack at the barrel waist (+-5 %); the throat follows from the "
                 "stated 4K lbf and the stated nominal 285 psig (S1 Fig. 16) with an estimated Cf; the throat position, "
                 "exit size and convergence are read from the photos; channels and manifold cavities are plausible.",
    sources=S,
    dims=d,
    images=[("ref-ntrs-20180006344-fig15-units.jpg", "S1", "US-gov public domain",
             "S1 Fig. 15: META4 units #1 (welded joint) and #2 (bolted joint) standing on their aft flanges; the "
             "photo the exterior is scaled from")],
    plausible=["96 channels (2.2 mm wide at the barrel, about 1.4 mm at the throat, 2.5 mm tall, 1 mm hot wall), run "
               "straight through the joint plane", "manifold cavities: forward open manifold, crossover at the joint, "
               "aft inlet manifold (positions only)", "bell contour of the short nozzle",
               "S2's 'unique coolant channel features' (restrictions that kept the two-phase methane stable) are not "
               "drawn", "the separate forward fuel manifold of unit #2 is drawn as one ring with the forward flange"],
    pins_down=[f"bore {d['Dc'].value / IN:.2f} in; nominal Pc 285 psig with 4,000 lbf and Cf 1.40 gives a "
               f"{Dt / IN:.2f} in throat (contraction ratio {CR:.2f})",
               f"overall about {L:.0f} mm on the photo; barrel {Lc:.0f} mm to the convergence; L* {Lstar / IN:.0f} in; "
               f"exit about {2 * Re:.0f} mm (area ratio {eps:.1f}), a short sea-level test nozzle inside the aft flange",
               "two printed sections joined at a bolted 16-bolt flange pair about half way along (S1 Fig. 15)",
               "coolant (liquid methane) enters an aft manifold, crosses over at the mid-section joint and leaves at the "
               "forward end into the injector (S1, S2)"],
    still_guessed=["Cf, so the throat (+-5 %)", "the wall stack that sets the photo scale (+-1.5 mm, so +-2 % on every "
                   "scaled size)", "throat position and convergence angle (hidden inside the neck and aft flange)",
                   "channel count and sizes", "bolt sizes"],
    min_wall=d["hot_wall"].value,
    min_hole=round(d["chan_w_barrel"].value * (Rt + 2.25) / (Rc + 2.25), 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Regeneratively cooled LOX/liquid-methane thrust chamber for lander-class in-space engines, MSFC Test Stand "
         "115: liquid methane enters an aft manifold, cools the throat section, crosses over at the bolted "
         "mid-section joint into the barrel channels and feeds the 40-element swirl-coax injector as gas. META4 #1 "
         "(welded joint, PG055) 4 starts, 26 s; META4 #2 (bolted joint, PH135) 17 starts, 141 s with throttling "
         "from 285 to 150 psig (S1).",
    method="""
1. Bore: S1 says META4X4's chamber diameter is 30 % smaller than META4's and S2 gives META4X4 a 4 in bore, so META4's
   is 4 / 0.7 = 5.71 in; S2's 'close to 6 in' and MSFC's 5.66 in LOX/LCH4 injector hardware (S4) agree.
2. Throat: At = F / (Cf Pc) with the 4K lbf class, the nominal 285 psig printed on S1 Fig. 16 (about 300 psia) and an
   estimated Cf of 1.40 for a short sea-level nozzle.
3. Exterior: S1 Fig. 15 shows units #1 and #2 standing on their aft flanges (the 12-bolt aft flange seen end-on in S1
   Fig. 14 / S2 Fig. 20 is the ring they stand on; the forward flange and fuel manifold are on top, as the slide's
   labels say). Widths and heights of unit #2 were measured in pixels; the scale comes from the barrel waist (205 px),
   taken as the bore plus a 5.5 mm wall stack each side; heights are divided by cos 15 deg for the camera's elevation.
4. Inside: barrel to the convergence, a 25 deg cone (the neck's exterior tapers at about 18 deg), the throat just inside
   the aft flange where the photo puts it, then a short bell to an exit about 0.6 of the aft flange's diameter (S2 Fig.
   20). The barrel length then gives L* of about 33 in, a normal LOX/CH4 value.
5. Channels, manifold cavities and bolt sizes are plausible.
""",
    section_suggestion="a 10 mm-tall slice of the throat section wall (about 100 mm of arc) on the T3 plate",
    print_note="""
About 280 mm across the forward flange and 410 mm long, META4 is beyond FT-1 whole. A full-size 10 mm slice of the
throat wall (1.4 mm channels under a 1 mm hot wall) fits the T3 plate. GRCop-84 stand-in: 316L or AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.08, angtol=0.25)
