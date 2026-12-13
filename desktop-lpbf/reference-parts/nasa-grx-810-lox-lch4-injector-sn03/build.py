"""NASA GRX-810 (oxide-dispersion-strengthened NiCoCr) pentad injector SN03, LOX/liquid methane (ORCA test series): 84 starts, 2,227.9 s,
LPBF on an EOS M280, HIP, with a center torch igniter. Reconstruction for issue 430. Every number is a Dim with its
source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
# ---- local helpers (kept in this file per the worker brief; _lib/refpart.py is shared and not edited) ----
def ring(n, r, phase_deg=0.0):
    """n points on a circle of radius r (mm), starting at phase_deg."""
    return [(r * math.cos(math.radians(phase_deg + 360.0 * i / n)),
             r * math.sin(math.radians(phase_deg + 360.0 * i / n))) for i in range(int(n))]


def cyl(r, h, base, direction=(0, 0, 1)):
    """A solid cylinder of radius r and length h from `base` along `direction`."""
    return cq.Solid.makeCylinder(r, h, cq.Vector(*base), cq.Vector(*direction))


def group(solids):
    """One compound of many tool solids, so a pattern costs one boolean."""
    return cq.Compound.makeCompound(list(solids))


def plenum(r_out, z0, h, r_in=0.0, posts=(), post_r=0.0):
    """A disc or annular cavity between z0 and z0 + h, with the element posts left standing (excluded)."""
    s = cq.Solid.makeCylinder(r_out, h, cq.Vector(0, 0, z0))
    if r_in > 0:
        s = s.cut(cq.Solid.makeCylinder(r_in, h, cq.Vector(0, 0, z0)))
    if posts:
        s = s.cut(group(cyl(post_r, h + 2, (x, y, z0 - 1)) for x, y in posts))
    return s


def annuli(pts, r_in, r_out, z0, h):
    """Annular slots (the fuel gap round each coaxial post), one solid per element."""
    return group(cyl(r_out, h, (x, y, z0)).cut(cyl(r_in, h + 2, (x, y, z0 - 1))) for x, y in pts)


def revolve_profile(pts):
    """Revolve an (r, z) polyline about the z axis (XZ workplane: local y is global z)."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


S = [
    Source("S1", "Extreme Temperature Additively Manufactured GRX-810 Alloy Development and Hot-fire Testing for "
                 "Liquid Rocket Engines (AIAA 2024-0997)", "NASA Marshall Space Flight Center and Glenn Research Center",
           "2024-01", "https://ntrs.nasa.gov/citations/20230017675",
           "US government work, NTRS determination GOV_PUBLIC_USE_PERMITTED",
           "Table 1 (SN01-SN03 hot-fire record); text p. 10-13 (four injectors printed on an EOS M280, HIP, pentad "
           "elements, center torch igniter, ORCA and RAMFIRE series at MSFC TS115); Fig. 7C (injector body); Fig. 8 "
           "(build steps: post-HIP manifold rings, face polish); Fig. 10 (thrust chamber render); Figs. 14-15 (faces)"),
    Source("S2", "Extreme Temperature Additively Manufactured GRX-810 Alloy Development and Hot-fire Testing for "
                 "Liquid Rocket Engines (presentation)", "NASA Marshall Space Flight Center", "2024-01",
           "https://ntrs.nasa.gov/citations/20240000067", "US government work (NTRS)",
           "test conditions (Pc about 750 psig, MR ranges); injector A/B/C start counts"),
    Source("S3", "Reactive Additive Manufacturing for Fourth Industrial Revolution Exploration Systems (RAMFIRE) "
                 "Aluminum 6061-RAM2 Nozzle Testing", "NASA Marshall Space Flight Center", "2023",
           "https://ntrs.nasa.gov/citations/20230009166", "NTRS (may include copyrighted material; cited only)",
           "thrust class of the shared TS115 test hardware: 5,400 lbf, LOX/LH2 9 tests and 313 s (PL154)"),
]
d = {
    "thrust_class": Dim(5400, "S3 (stated 5.4k lbf lander-scale hardware at TS115; its 9 LOX/LH2 tests match SN01's "
                              "9 starts in S1 Table 1)", "+-10 %", unit="lbf"),
    "face_dia": Dim(4.35 * IN, "est.: throat from F = Cf Pc At with 5,400 lbf, 750 psia, Cf 1.5 (2.47 in), and the "
                               "barrel/neck ratio of S1 Fig. 10 (215/135 px outside, 0.35 in wall)", "+-20 %"),
    "body_d": Dim(5.4 * IN, "S1 Fig. 10 and Fig. 7C, main body about 1.25 x the face (est.)", "+-20 %"),
    "top_d": Dim(4.15 * IN, "S1 Fig. 7C, top cylinder 0.63 of the lug span", "+-20 %"),
    "lug_span": Dim(6.6 * IN, "S1 Fig. 10, injector flange 283-320 px at 42.6 px/in (est.)", "+-20 %"),
    "lugs": Dim(12, "S1 Fig. 7C and Fig. 8 post-HIP (scalloped flange, counted)", "+-1", unit="count"),
    "lug_w": Dim(18.0, "S1 Fig. 7C (est.)", "+-5"),
    "lug_hole": Dim(8.4, "est.: 5/16 in bolt clearance", "+-1.5"),
    "height": Dim(86.0, "S1 Fig. 10, injector about 3.4 in long between the igniter assembly and the chamber flange",
                  "+-20 %"),
    "torch_hole": Dim(14.0, "S1 Figs. 14-15, center torch-tube hole about 0.13 of the face", "+-3"),
    "impinge_dist": Dim(8.0, "est.: pentad satellites aimed 8 mm off the face", "+-4"),
}
d.update({
    "elements": Dim(100, "S1 Fig. 14(b-c), about 100 pentads in five rings round the torch hole (counted, +-10)",
                    "+-10 %", unit="count"),
    "ring_counts": Dim("8, 14, 20, 26, 32", "S1 Fig. 14, ring counts estimated from the element spacing", "+-2 per ring",
                       unit="count"),
    "ring_r": Dim("0.24, 0.40, 0.57, 0.74, 0.91 R", "S1 Fig. 14 (b), ring radii as fractions of the face radius",
                  "+-0.03 R", unit="-"),
    "center_orifice": Dim(1.3, "est.: center (LOX) orifice, about 1/85 of the face in S1 Fig. 14", "+-0.4"),
    "sat_orifice": Dim(0.9, "est.: four satellite (fuel) orifices per element", "+-0.3"),
    "sat_offset": Dim(2.6, "S1 Fig. 14, satellites about 1/42 of the face from the element center", "+-0.6"),
})
RING_N = (8, 14, 20, 26, 32)
RING_R = tuple(f * d["face_dia"].value / 2 for f in (0.24, 0.40, 0.57, 0.74, 0.91))

Rf = d["face_dia"].value / 2
FT, zb, zt = 15.0, 61.0, 86.0  # flange top, body top, top-cylinder top (mm), from the dims below
prof = [(0, 0), (d["body_d"].value / 2, 0), (d["body_d"].value / 2, FT), (d["body_d"].value / 2, zb),
        (d["top_d"].value / 2, zb), (d["top_d"].value / 2, zt), (0, zt)]
body = revolve_profile(prof)
# scalloped flange: lugs with bolt holes
lugs = []
nl = int(d["lugs"].value)
lug_r = d["lug_span"].value / 2
for i in range(nl):
    a = 360.0 * i / nl
    tab = (cq.Workplane("XY").center((62.0 + lug_r) / 2, 0).rect(lug_r - 62.0, d["lug_w"].value).extrude(FT)
           .union(cq.Workplane("XY").center(lug_r - d["lug_w"].value / 2, 0).circle(d["lug_w"].value / 2).extrude(FT)))
    lugs.append(tab.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a))
body = body.union(cq.Workplane("XY").add(group(lugs)))
bosses = [cyl(12.5, 79.0 - 55.0, (55.0, 0, 38.0), (1, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a)
          for a in (45, 135, 225, 315)]
body = body.union(cq.Workplane("XY").add(group(bosses)))

# pentad elements on rings
pts = []
for n, r in zip(RING_N, RING_R):
    pts += ring(n, r, 180.0 / n)
tf, hf, tip = 6.0, 8.0, 8.0
post_r = 2.0
body = body.cut(plenum(Rf - 2.0, tf, hf, r_in=d["torch_hole"].value / 2 + 1.5, posts=pts, post_r=post_r))  # fuel
body = body.cut(plenum(56.0, tf + hf + tip, 30.0, r_in=d["torch_hole"].value / 2 + 4.0))                   # LOX dome
body = body.cut(group(cyl(d["center_orifice"].value / 2, tf + hf + tip + 2.0, (x, y, -1.0)) for x, y in pts))
sat = []
zi = -d["impinge_dist"].value
off, ds = d["sat_offset"].value, d["sat_orifice"].value
for x, y in pts:
    a0 = math.atan2(y, x) + math.pi / 4
    for k in range(4):
        a = a0 + k * math.pi / 2
        xf, yf = x + off * math.cos(a), y + off * math.sin(a)
        v = cq.Vector(xf - x, yf - y, -zi).normalized()
        base = cq.Vector(xf, yf, 0) - v * (1.0 / v.z)
        sat.append(cq.Solid.makeCylinder(ds / 2, (tf + 2.0) / v.z, base, v))
body = body.cut(group(sat))
# torch igniter: center hole through the body, counterbore at the top for the igniter assembly; 8 tapped holes
body = body.cut(cq.Workplane("XY").add(cyl(d["torch_hole"].value / 2, zt + 2.0, (0, 0, -1.0))))
body = body.cut(cq.Workplane("XY").add(cyl(9.5, 10.0, (0, 0, zt - 10.0))))
body = body.cut(group(cyl(2.5, 12.0, (x, y, zt - 12.0)) for x, y in ring(8, 40.6, 22.5)))
body = body.cut(group(cyl(d["lug_hole"].value / 2, FT + 2.0, (x, y, -1.0))
                      for x, y in ring(nl, lug_r - d["lug_w"].value / 2, 0.0)))
# inlets: fuel (45 deg) radial, down a vertical drop to the plenum; LOX (225 deg) radial into the dome;
# 135 and 315 deg bosses drawn as blind instrumentation ports
a = math.radians(45)
body = body.cut(group([cyl(5.0, 20.0, (62.0, 0, 38.0), (1, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 45),
                       cyl(4.0, 38.0 - 9.0, (62.0 * math.cos(a), 62.0 * math.sin(a), 9.0)),
                       cyl(3.0, 14.0, (50.0, 0, 10.0), (1, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 45),
                       cyl(5.0, 32.0, (50.0, 0, 38.0), (1, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 225),
                       cyl(2.0, 14.0, (66.0, 0, 38.0), (1, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 135),
                       cyl(2.0, 14.0, (66.0, 0, 38.0), (1, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 315)]))

part = Part(
    slug="nasa-grx-810-lox-lch4-injector-sn03",
    name="NASA GRX-810 LOX/liquid-methane pentad injector SN03 (ORCA series, 84 starts)",
    catalog_id="nasa-grx-810-lox-lch4-injector-sn03",
    material="GRX-810",
    process="LPBF",
    grade="D",
    grade_reason="no dimension is published; the topology (pentad elements in five rings round a center torch hole, "
                 "squat body with a 12-lug flange, side ports, igniter mount on top) is from NASA photos (S1), and the "
                 "absolute size is an estimate from the 5,400 lbf thrust class (S3) and the chamber render (+-20 %).",
    sources=S,
    dims=d,
    plausible=["absolute scale (face 4.35 in from a thrust/Pc estimate)", "internal plenums: one fuel plenum behind "
               "the faceplate and a LOX dome (S1 Fig. 8 shows concentric ring manifolds instead)", "ox in the center, "
               "fuel in the satellites; orifice sizes; impingement distance", "port assignments"],
    pins_down=["pentad elements (1 + 4 orifices) in about five rings, a center torch-igniter hole (S1 Figs. 8, 14)",
               "body form: top cylinder with an 8-hole igniter mount, side bosses with plugs, 12-lug flange "
               "(S1 Fig. 7C, Fig. 8)", "hot-fire record SN03: 84 starts, 2,227.9 s, 43.2-52.1 bar, MR 2.68-3.19 "
               "(S1 Table 1)"],
    still_guessed=["every absolute size", "element count (+-10 %)", "internal manifolding"],
    min_wall=1.5,
    min_hole=d["sat_orifice"].value,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.2, -0.9),
    role="Pentad-element LOX/liquid-methane injector printed in NASA's GRX-810 oxide-dispersion-strengthened alloy to "
         "show it survives where Inconel injectors erode: on MSFC Test Stand 115 (ORCA series, with a GRX-810 "
         "nozzle and a GRCop-42 chamber, lander-scale 5,400 lbf class) SN03 ran 84 starts and 2,227.9 s with only "
         "outer-row scalloping, where an Inconel 625 injector eroded after 10 starts (S1, S3).",
    method="""
1. Topology from S1: Fig. 14 (face after 13 and 84 tests: pentads in about five rings, center torch hole), Fig. 8
   (post-HIP view with concentric manifold rings, polished face), Fig. 7C (body with a 12-lug flange).
2. Size: S3 gives the shared TS115 hardware a 5,400 lbf class. With Pc about 750 psia (S2) and Cf about 1.5 the
   throat is about 2.47 in; the barrel-to-neck ratio of S1 Fig. 10 (215/135 px outside, less a 0.35 in wall)
   then gives a 4.35 in chamber and face, and 42.6 px/in for the rest of the render (grade D, +-20 %).
3. Element rings 8-32 (about 100 pentads) from the spacing in Fig. 14; orifices and plenums are estimates.
""",
    section_suggestion="a 35 mm-wide, 15 mm-tall face segment with 6-8 pentads, angled 0.9 mm satellites and the "
                       "plenum, on the D40 plate",
    print_note="""
At about 168 mm across the lugs and 86 mm tall the injector fits FT-1 only at about 0.09 scale. A full-size face
segment (pentads with 0.9 mm angled satellites, 1.3 mm centers, the plenum and posts) fits the D40 plate; FT-1
would print it in 316L or IN718 as a geometry and powder-removal check, since GRX-810 powder is a NASA alloy.
""",
    images=[("ref-ntrs-20230017675-fig14-face.jpg", "S1", "US government work, public use permitted (NTRS)",
             "S1 Fig. 14: Inconel 625 injector after 10 tests, GRX-810 after 13 and after 84 tests")],
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.05, angtol=0.25)
