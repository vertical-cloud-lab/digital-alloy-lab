"""NASA MSFC laser wire direct closeout (LWDC) channel-wall nozzles for the 1.2K lbf LOX/GH2 workhorse (PH034).
Reconstruction for issue 430 (upgraded 2026-12-13: outer shape scaled from NASA's photo of a finished nozzle, S4 Fig. 8;
scale from the 1.2K chamber it bolts to). Every number is a Dim with its source. Build only through the repo's wrapper.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
# ---- helpers (copied from the first build; refpart.py is not edited) ----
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
    if s.Volume() < 0:  # OCC can return an inside-out solid for this loop orientation
        s = cq.Workplane("XZ").polyline(list(reversed(loop))).close().revolve(angle, (0, 0, 0), (0, 1, 0)).val()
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

S = [
    Source("S1", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments "
           "and Hot-Fire Testing Results (AIAA-2018-4625)", "NASA MSFC", "2018",
           "https://ntrs.nasa.gov/citations/20180006344", "US-gov public domain", "Table 3 hot-fire record; Figs. 31-32"),
    Source("S4", "Channel Wall Nozzle Manufacturing and Hot-Fire Testing Using a Laser Wire Direct Closeout Technique "
           "for Liquid Rocket Engines (AIAA-2018-4860, NTRS copy)", "NASA MSFC", "2018",
           "https://ntrs.nasa.gov/citations/20180006343", "US-gov public domain",
           "Table 1 nozzle configuration; TCA text (bolted to the aft end of the 1.2K GRCop-84 chamber); proof test over "
           "1,800 psig; Fig. 8 photo of a finished nozzle (shape scaled from it); Figs. 6-11"),
    Source("S5", "Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers (AIAA-2017-4670)",
           "NASA MSFC / GRC", "2017", "https://ntrs.nasa.gov/citations/20170008950", "US-gov public domain",
           "Fig. 27: the 1.2K slip-jacket chamber whose exit is this nozzle's inlet (see nasa-grcop84-1-2k-workhorse-liners)"),
    Source("S6", "1.2K GRCop-42 slip-jacket chamber reconstruction in this folder (nasa-grcop42-slip-jacket-liner-2k, "
           "grade C from a NASA figure)", "this repository", "2026-12", "../nasa-grcop42-slip-jacket-liner-2k/RECONSTRUCTION.md",
           "derived from US-gov public domain figures", "aft flange OD 181.8 mm, used as a cross-check of the photo scale"),
]
d = {
    "px_bore": Dim(103, "S4 Fig. 8 (696 x 504 px): forward bore across, 103 px (measured)", "+-3 px", unit="px"),
    "px_flange": Dim(323, "S4 Fig. 8: lobed forward flange across the lobe tips, 323 px (measured)", "+-4 px", unit="px"),
    "inlet_id": Dim(63.6, "the 1.2K liner's exit diameter in its grade C reconstruction (area ratio 4.2 on a 31.1 mm "
                    "throat); S4: each nozzle bolted to the aft end of the 1.2K GRCop-84 chamber", "+-3 %"),
    "mm_per_px": Dim(0.59, "S4 Fig. 8 scale: bore 103 px = 63.6 mm gives 0.617 mm/px; lobed flange 323 px against the "
                     "1.2K chamber's 181.8 mm aft flange (S6) gives 0.563 mm/px; mean taken", "+-6 %", unit="mm/px"),
    "elev": Dim(24.0, "S4 Fig. 8: camera elevation from the flange ellipse (132 px tall, 323 px wide); heights divided by "
                "cos 24 deg", "+-4 deg", unit="deg"),
    "flange_t": Dim(6.4, "S4 Fig. 8: flange edge about 10 px (scaled); 1/4 in plate", "+-1.5"),
    "flange_lobes": Dim(12, "S4 Fig. 8: 12 bolt lobes (counted)", "exact", unit="count"),
    "bolt_bc": Dim(0.0, "S4 Fig. 8: outermost bolt holes 280 px apart (scaled)", "+-6 %"),
    "bolt_hole": Dim(8.7, "S4 Fig. 8: holes about 15 px (scaled); 5/16 in bolts", "+-1.5"),
    "lobe_r": Dim(12.0, "S4 Fig. 8: lobe radius about 20 px (scaled)", "+-2"),
    "disk_r": Dim(76.0, "S4 Fig. 8: flange body between the lobes about 0.8 of the tip radius (scaled)", "+-5"),
    "outer_r_top": Dim(0.0, "S4 Fig. 8: body just aft of the flange, half-width 86 px (scaled)", "+-6 %"),
    "outer_r_base": Dim(0.0, "S4 Fig. 8: body at the aft manifold, half-width 123 px (scaled)", "+-6 %"),
    "body_len": Dim(0.0, "S4 Fig. 8: flange to aft manifold 130 px, divided by cos 24 deg (scaled)", "+-8 %"),
    "aft_ring_t": Dim(8.0, "S4 Fig. 8: aft manifold ring about 12 px tall (scaled)", "+-3"),
    "aft_ring_r": Dim(80.0, "S4 Fig. 8: aft manifold ring, half-width about 135 px (scaled)", "+-6 %"),
    "torus_r": Dim(0.0, "S4 Fig. 8: coolant tube ring 365 px across outside (scaled), less half the tube", "+-6 %"),
    "tube_od": Dim(9.5, "S4 Fig. 8: tubes about 16 px (scaled); 3/8 in tube", "+-2"),
    "hot_wall": Dim(0.9, "est.", "+-0.3"), "chan_h": Dim(2.0, "est.", "unknown"),
    "chan_w_inlet": Dim(1.5, "est.", "unknown"),
    "chan_count": Dim(60, "plausible, not published", "unknown", unit="count"),
}
k = d["mm_per_px"].value
kz = k / math.cos(math.radians(d["elev"].value))
d["bolt_bc"].value = round(280 * k, 1)
d["outer_r_top"].value = round(86 * k, 1)
d["outer_r_base"].value = round(123 * k, 1)
d["body_len"].value = round(130 * kz, 1)
d["torus_r"].value = round(365 / 2 * k - d["tube_od"].value / 2, 1)
tf = d["flange_t"].value
z_base = tf + d["body_len"].value
z_exit = z_base + d["aft_ring_t"].value
r0 = d["inlet_id"].value / 2
t_stack = 0.9 + 2.0 + 2.0
r_exit = d["outer_r_base"].value - t_stack
d["exit_id"] = Dim(round(2 * r_exit, 1), "derived: outer diameter at the aft manifold less a 4.9 mm wall stack (0.9 mm hot "
                   "wall, 2 mm channel, 2 mm LWDC closeout, est.)", "+-8 %")
eps_in = 4.2
eps_exit = eps_in * (r_exit / r0) ** 2
d["eps_exit"] = Dim(round(eps_exit, 1), "derived: inlet area ratio 4.2 (the liner's exit) times (exit / inlet)^2", "+-15 %",
                    unit="-")
inner = [(0.0, r0), (z_exit, r_exit)]
half_angle = math.degrees(math.atan((r_exit - r0) / z_exit))
d["half_angle"] = Dim(round(half_angle, 1), "derived: straight cone from the inlet to the exit (the photo shows a "
                      "straight conical exterior)", "+-3 deg", unit="deg")


def revolve_rz(pts):
    s = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    if s.Volume() < 0:
        s = cq.Workplane("XZ").polyline(list(reversed(pts))).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return s


rt, rb = d["outer_r_top"].value, d["outer_r_base"].value
loop = [(r0, 0.0), (r_exit, z_exit), (d["aft_ring_r"].value, z_exit), (d["aft_ring_r"].value, z_base), (rb, z_base),
        (rt, tf), (d["disk_r"].value, tf), (d["disk_r"].value, 0.0)]
body = cq.Workplane("XY").add(revolve_rz(loop))
# flange lobes
lobes = []
for i in range(int(d["flange_lobes"].value)):
    a = 2 * math.pi * i / d["flange_lobes"].value
    c = (d["bolt_bc"].value / 2 * math.cos(a), d["bolt_bc"].value / 2 * math.sin(a))
    lobes.append(cq.Workplane("XY").center(*c).circle(d["lobe_r"].value).extrude(tf).val())
body = body.union(cq.Workplane("XY").add(cq.Compound.makeCompound(lobes)))
# coolant tube ring (aft) with two stubs and two outlet tubes; two radial inlet tubes at the forward manifold
to = d["tube_od"].value
zt_ = z_base + d["aft_ring_t"].value / 2
R_t = d["torus_r"].value
torus = cq.Solid.makeTorus(R_t, to / 2, pnt=cq.Vector(0, 0, zt_), dir=cq.Vector(0, 0, 1))
adds = [torus]
for ang in (0.0, 180.0):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    stub = cq.Solid.makeCylinder(to / 2, R_t - d["aft_ring_r"].value + 1.0,
                                 cq.Vector(ux * (d["aft_ring_r"].value - 1.0), uy * (d["aft_ring_r"].value - 1.0), zt_),
                                 cq.Vector(ux, uy, 0))
    tube = cq.Solid.makeCylinder(to / 2, 60.0, cq.Vector(ux * R_t, uy * R_t, zt_), cq.Vector(ux, uy, 0))
    nut = cq.Solid.makeCylinder(8.0, 16.0, cq.Vector(ux * (R_t + 52.0), uy * (R_t + 52.0), zt_), cq.Vector(ux, uy, 0))
    adds += [stub, tube, nut]
for ang in (60.0, 240.0):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    zi = tf + 9.0
    r_s = rt + (rb - rt) * (zi - tf) / (z_base - tf)
    adds.append(cq.Solid.makeCylinder(to / 2, 45.0, cq.Vector(ux * (r_s - 3.0), uy * (r_s - 3.0), zi), cq.Vector(ux, uy, 0)))
    adds.append(cq.Solid.makeCylinder(8.0, 16.0, cq.Vector(ux * (r_s + 30.0), uy * (r_s + 30.0), zi), cq.Vector(ux, uy, 0)))
body = body.union(cq.Workplane("XY").add(cq.Compound.makeCompound(adds)))
# gas path (keeps stubs and bosses out of the bore)
body = body.cut(cq.Workplane("XY").add(band([(-1.0, 0.5), (z_exit + 1.0, 0.5)],
                                            [(-1.0, r0 - 0.37), (z_exit + 1.0, r_exit + 0.37)])))
hw, hc = d["hot_wall"].value, d["chan_h"].value
n = int(d["chan_count"].value)
tools = channels(inner, 4.0, z_exit - 3.0, hw, hc, d["chan_w_inlet"].value, r0 + hw + hc / 2, n)
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tools)))
# manifolds: forward (fed by the radial tubes) and aft (fed by the tube ring)
man = [ring(tf + 3.0, tf + 15.0, r_at(inner, tf + 15.0) + hw + 0.3, r_at(inner, tf + 3.0) + hw + hc + 5.0),
       ring(z_base + 1.0, z_exit - 2.0, r_at(inner, z_exit) + hw + 0.3, r_at(inner, z_exit) + hw + hc + 6.0)]
for ang in (0.0, 180.0):
    a = math.radians(ang)
    man.append(cq.Solid.makeCylinder(to / 2 - 1.5, 200.0, cq.Vector(math.cos(a) * (r_exit + 4.0), math.sin(a) * (r_exit + 4.0),
                                                                    zt_), cq.Vector(math.cos(a), math.sin(a), 0)))
for ang in (60.0, 240.0):
    a = math.radians(ang)
    zi = tf + 9.0
    man.append(cq.Solid.makeCylinder(to / 2 - 1.5, 120.0, cq.Vector(math.cos(a) * (r_at(inner, zi) + 3.0),
                                                                    math.sin(a) * (r_at(inner, zi) + 3.0), zi),
                                     cq.Vector(math.cos(a), math.sin(a), 0)))
man += bolt_holes(-1.0, tf + 1.0, d["bolt_bc"].value / 2, d["bolt_hole"].value, int(d["flange_lobes"].value))
for _t in man:  # one at a time: the tube bores overlap the manifold cavities, and one compound cut broke the solid
    body = body.cut(cq.Workplane("XY").add(_t))
shape = body

part = Part(
    slug="nasa-1k-lbf-gh2-lwdc-channel-nozzles",
    name="NASA MSFC laser wire direct closeout (LWDC) channel-wall nozzle for the 1.2K lbf LOX/GH2 workhorse (PH034)",
    catalog_id="nasa-1k-lbf-gh2-lwdc-channel-nozzles",
    material="IN625",
    process="DED-wire-laser",
    grade="C",
    grade_reason="the outer shape (12-lobe forward flange and bolt circle, straight conical body, aft manifold ring, "
                 "coolant tube ring and the inlet and outlet tubes) is scaled from NASA's photo of a finished nozzle "
                 "(S4 Fig. 8); the scale comes from the 1.2K chamber it bolts to (bore = the liner's 63.6 mm exit, "
                 "cross-checked against that chamber's 181.8 mm aft flange, agreeing within 9 %), so sizes carry "
                 "+-6 %; the inner cone, channels and manifold cavities are plausible.",
    sources=S,
    dims=d,
    images=[("ref-ntrs-20180006343-fig8-nozzle.jpg", "S4", "US-gov public domain",
             "S4 Fig. 8: a finished LWDC nozzle (lobed forward flange, radial inlet tubes, aft coolant tube ring); the "
             "photo the shape is scaled from")],
    plausible=[f"{n} water-jet-milled channels ({d['chan_w_inlet'].value} mm wide at the inlet, 2 mm deep, 0.9 mm hot "
               "wall)", "straight inner cone from the inlet to the exit", "forward and aft manifold cavities and the "
               "tube bores", "manifolds (EB-welded on the real part, S4) drawn integral"],
    pins_down=[f"inlet 63.6 mm (the 1.2K liner's exit, area ratio 4.2); S4: bolted to the aft end of the 1.2K chamber",
               f"about {2 * rb:.0f} mm across the body at the aft manifold, {d['body_len'].value + tf + d['aft_ring_t'].value:.0f} mm "
               f"long, a {half_angle:.0f} deg cone to an exit of about {2 * r_exit:.0f} mm (area ratio about {eps_exit:.0f})",
               f"12-lobe forward flange about {323 * k:.0f} mm across the lobes, bolts on a {d['bolt_bc'].value:.0f} mm circle",
               "liner: forged CRES 347 (nozzle 1) or arc-deposited Inconel 625 (nozzle 2); channels water-jet milled; "
               "closeout by laser wire deposition (S4 Table 1)", "proof tested over 1,800 psig for 30 s (S4)"],
    still_guessed=["the photo scale (+-6 %)", "inner contour (a straight cone is assumed)", "channel layout",
                   "manifold cavities"],
    min_wall=d["hot_wall"].value,
    min_hole=d["chan_w_inlet"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Water-cooled channel-wall nozzle extension tested on MSFC Test Stand 115 behind the 1.2K lbf GRCop-84 "
         "workhorse chamber (LOX/GH2, 750-800 psig, MR up to 6.7): the liner's water-jet-milled channels are closed "
         "out by laser-wire deposition with no filler, and EB-welded forward and aft manifolds feed them. Nozzle 1 "
         "(SS347) 4 starts, 160 s; nozzle 2 (Inconel 625) 9 starts, 880 s (S1, S4).",
    method="""
1. S4 Fig. 8 shows a finished nozzle from above at about 24 deg (the lobed flange's ellipse is 0.41 as tall as wide).
   Widths were measured in pixels; heights were divided by cos 24 deg.
2. Scale: the forward bore (103 px) is the 1.2K liner's exit, 63.6 mm, in that liner's grade C reconstruction
   (0.617 mm/px); the lobed flange (323 px) bolts to the chamber's aft flange, 181.8 mm in the slip-jacket
   chamber's reconstruction (0.563 mm/px). The mean, 0.59 mm/px, is used (+-6 %).
3. Outer body: a straight cone from 101 mm just aft of the flange to 145 mm at the aft manifold, 84 mm long; aft
   manifold ring, a 3/8 in coolant tube ring and two outlet tubes; two radial inlet tubes near the flange.
4. Inside: a straight cone from the 63.6 mm inlet to an exit 4.9 mm inside the outer surface (est. wall stack), so
   about a 20 deg half angle and an exit area ratio near 19; 60 channels and manifold cavities are plausible.
""",
    section_suggestion="the inlet ring with the forward flange and manifold, cut to 11 mm tall (190 mm flange: a 60 deg sector on the T3 plate)",
    print_note="""
About 190 mm across the flange lobes and 100 mm long: beyond FT-1 whole (scale about 0.2). A 60 deg sector of the
inlet end, 11 mm tall, with its 1.5 mm channels, fits the T3 plate. FT-1 is a powder-bed machine, so this checks
the channel geometry, not the LWDC process.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.25)
