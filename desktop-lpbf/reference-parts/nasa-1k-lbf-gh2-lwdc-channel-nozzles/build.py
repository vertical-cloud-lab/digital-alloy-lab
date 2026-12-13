"""NASA MSFC laser wire direct closeout (LWDC) channel-wall nozzles for the 1.2K lbf LOX/GH2 workhorse chamber
(PH034): nozzle 1 forged SS347 liner, nozzle 2 arc-deposited Inconel 625 liner; water-jet-milled channels closed
out by laser-wire deposition.
Reconstruction for issue 430. Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
# ---- regen-chamber helpers (shared text pasted into each wave-1B build.py; refpart.py is not edited) ----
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


def shell(wall, z0, z1, d0, d1):
    """Contour-following shell between normal offsets d0 and d1 of the wall, from z0 to z1 (bosses, manifolds)."""
    seg = clip(wall, z0, z1)
    return band(offset(seg, d0), offset(seg, d1))


def bezier_wall(z0, r0, th0, z1, r1, th1, n=10):
    """Quadratic-Bezier nozzle wall from (z0, r0) at angle th0 to (z1, r1) at angle th1 (deg), as (z, r) points."""
    m0, m1 = math.tan(math.radians(th0)), math.tan(math.radians(th1))
    zq = (r1 - r0 + m0 * z0 - m1 * z1) / (m0 - m1)
    rq = r0 + m0 * (zq - z0)
    return [((1 - s) ** 2 * z0 + 2 * (1 - s) * s * zq + s ** 2 * z1, (1 - s) ** 2 * r0 + 2 * (1 - s) * s * rq + s ** 2 * r1)
            for s in (i / n for i in range(n + 1))]


def build_nozzle(d, iw, sector_deg=None):
    """Channel-wall nozzle from an inlet-to-exit wall polyline: band (hot wall, channel, outer wall), forward flange
    with bolts, forward (outlet) and aft (inlet) manifolds as bosses with annular cavities, axial channels between the
    manifolds (all of them, or only those inside a representative sector)."""
    z0, z1 = iw[0][0], iw[-1][0]
    hw, hc, ow = d["hot_wall"].value, d["chan_h"].value, d["outer_wall"].value
    t_all = hw + hc + ow
    outer = offset(iw, t_all)
    body = band(iw, outer)
    mw, mh, tf = d["manifold_w"].value, d["manifold_h"].value, d["flange_t"].value
    zc_f, zc_a = z0 + tf + mw / 2 + 3.0, z1 - mw / 2 - 3.0
    adds, tools = [], []
    for zc in (zc_f, zc_a):
        adds.append(shell(iw, zc - mw / 2 - 3.0, min(zc + mw / 2 + 3.0, z1), 0.5, hw + mh + ow))
        tools.append(shell(iw, zc - mw / 2, zc + mw / 2, hw + 0.25, hw + mh))
    adds.append(ring(z0, z0 + tf, r_at(iw, z0 + tf) + 0.5, d["flange_od"].value / 2))
    body = body.fuse(*adds).clean()
    n = int(d["chan_count"].value)
    ch = channels(iw, zc_f, zc_a, hw, hc, d["chan_w_inlet"].value, iw[0][1] + hw + hc / 2, n)
    if sector_deg:
        ch = ch[:max(1, int(round(n * sector_deg / 360.0)))]
    tools += ch
    nb = int(d["bolts"].value)
    tools += bolt_holes(z0 - 1, z0 + tf + 1, (d["flange_od"].value / 2 + r_at(outer, z0 + tf)) / 2, d["bolt_hole"].value, nb)
    return body.cut(*tools), t_all

S = [
    Source("S1", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments "
           "and Hot-Fire Testing Results (AIAA-2018-4625)", "NASA MSFC", "2018",
           "https://ntrs.nasa.gov/citations/20180006344", "US-gov public domain", "Table 3 hot-fire record; Figs. 31-32"),
    Source("S4", "Channel Wall Nozzle Manufacturing and Hot-Fire Testing Using a Laser Wire Direct Closeout Technique "
           "for Liquid Rocket Engines (AIAA-2018-4860, NTRS copy)", "NASA MSFC", "2018",
           "https://ntrs.nasa.gov/citations/20180006343", "US-gov public domain",
           "Table 1 nozzle configuration; TCA text (bolted to the aft end of the 1.2K GRCop-84 slip-jacket chamber); "
           "proof test over 1,800 psig; Figs. 6-9"),
    Source("S5", "Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers (AIAA-2017-4670)",
           "NASA MSFC / GRC", "2017", "https://ntrs.nasa.gov/citations/20170008950", "US-gov public domain",
           "Fig. 27: the 1.2K slip-jacket chamber whose exit is this nozzle's inlet (see nasa-grcop84-1-2k-workhorse-liners)"),
]
d = {
    "Dt": Dim(31.07, "1.2K workhorse liner reconstruction (S5 Fig. 27 scaled from the stated 2.25 in bore)", "+-3 %"),
    "inlet_id": Dim(63.6, "the liner's exit diameter in the same reconstruction (area ratio 4.2); S4: the nozzle bolts to "
                    "the aft end of that chamber", "+-3 %"),
    "eps_exit": Dim(16.0, "est.: plausible for a sea-level-tested extension at 750-800 psig (Pc/Pa about 55)", "+-5", unit="-"),
    "inlet_angle": Dim(24.0, "est.: continues the liner's 26 deg divergence", "+-4 deg", unit="deg"),
    "exit_angle": Dim(9.0, "est.", "+-4 deg", unit="deg"),
    "length": Dim(150.0, "est.: plausible bell length for this area ratio", "+-40"),
    "hot_wall": Dim(0.9, "est.", "+-0.3"), "chan_h": Dim(2.0, "est.", "unknown"),
    "outer_wall": Dim(2.0, "est.: LWDC closeout and jacket", "+-1"),
    "chan_w_inlet": Dim(1.5, "est.", "unknown"),
    "chan_count": Dim(60, "plausible, not published", "unknown", unit="count"),
    "manifold_w": Dim(10.0, "est.", "+-4"), "manifold_h": Dim(8.0, "est.", "+-3"),
    "flange_od": Dim(110.0, "est.: bolted to the chamber's aft ring (S4)", "+-15"), "flange_t": Dim(10.0, "est.", "+-3"),
    "bolts": Dim(12, "est.", "+-4", unit="count"), "bolt_hole": Dim(6.6, "est.: M6 / 1/4 in bolts", ""),
}
r0 = d["inlet_id"].value / 2
r1 = d["Dt"].value / 2 * math.sqrt(d["eps_exit"].value)
iw = bezier_wall(0.0, r0, d["inlet_angle"].value, d["length"].value, r1, d["exit_angle"].value, n=10)
noz, t_all = build_nozzle(d, iw)
shape = cq.Workplane("XY").add(noz)
part = Part(
    slug="nasa-1k-lbf-gh2-lwdc-channel-nozzles",
    name="NASA MSFC laser wire direct closeout (LWDC) channel-wall nozzle for the 1.2K lbf LOX/GH2 workhorse (PH034)",
    catalog_id="nasa-1k-lbf-gh2-lwdc-channel-nozzles",
    material="IN625",
    process="DED-wire-laser",
    grade="D",
    grade_reason="the inlet follows from the 1.2K chamber it bolts to (S4, and that chamber's grade C reconstruction); "
                 "the exit area ratio, length, channel layout and manifolds are not published and are plausible.",
    sources=S,
    dims=d,
    plausible=["exit area ratio 16 and the bell shape", "60 water-jet-milled channels (1.5 mm wide at the inlet, 2 mm "
               "deep, 0.9 mm hot wall) and the LWDC closeout thickness", "manifolds (EB-welded on the real part, S4) "
               "drawn integral", "flange and bolt pattern"],
    pins_down=["inlet 63.6 mm, the 1.2K liner's exit (area ratio 4.2): S4 says each nozzle bolted to the aft end of "
               "the 1.2K GRCop-84 slip-jacket chamber", "liner: forged CRES 347 (nozzle 1) or arc-deposited Inconel 625 "
               "(nozzle 2); channels water-jet milled; closeout by laser wire deposition (S4 Table 1)",
               "proof tested over 1,800 psig for 30 s (S4)"],
    still_guessed=["everything downstream of the inlet"],
    min_wall=d["hot_wall"].value,
    min_hole=d["chan_w_inlet"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Water-cooled channel-wall nozzle extension tested on MSFC Test Stand 115 behind the 1.2K lbf GRCop-84 "
         "slip-jacket chamber (LOX/GH2, 750-800 psig, MR up to 6.7): the liner's water-jet-milled channels are closed "
         "out by laser-wire deposition with no filler, and EB-welded forward and aft manifolds feed them. Nozzle 1 "
         "(SS347) 4 starts, 160 s; nozzle 2 (Inconel 625) 9 starts, 880 s (S1, S4).",
    method="""
1. The inlet is the 1.2K slip-jacket liner's exit from its reconstruction (S5 Fig. 27 scaled from the stated 2.25 in
   bore): 63.6 mm, area ratio 4.2 on a 31.1 mm throat.
2. Exit area ratio 16 and a 150 mm quadratic-Bezier bell (24 deg to 9 deg) are estimates.
3. Wall: 0.9 mm hot wall, 2 mm channels, 2 mm closeout (estimates); 60 channels; manifolds at both ends.
""",
    section_suggestion="the inlet ring with the forward flange and manifold, cut to 11 mm tall (110 mm OD exceeds T3's 47 mm depth, so a 90 deg sector)",
    print_note="""
About 150 mm long and 140 mm across at the exit: beyond FT-1 whole (scale about 0.10). A 90 deg sector of the inlet
end, 11 mm tall, with its 1.5 mm channels, fits the T3 plate. FT-1 is a powder-bed machine, so this checks the
channel geometry, not the LWDC process.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.25)
