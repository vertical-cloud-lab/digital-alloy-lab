"""NASA GRX-810 (oxide-dispersion-strengthened NiCoCr) pentad injector SN01, LOX/liquid hydrogen (RAMFIRE test series): 9 starts, 302.8 s,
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
    "elements": Dim(128, "S1 Fig. 15(a), about 128 pentads in six rings (counted from about 640 orifices, +-15 %)",
                    "+-15 %", unit="count"),
    "ring_counts": Dim("8, 12, 18, 24, 30, 36", "S1 Fig. 15, estimated", "+-3 per ring", unit="count"),
    "ring_r": Dim("13.0 to 50.0 mm at a 7.4 mm pitch", "S1 Fig. 15 (a), outer ring at about 0.9 R", "+-1.5"),
    "center_orifice": Dim(1.0, "est.: center (LOX) orifice; LH2 face holes are smaller than the CH4 unit's (S1 Fig. "
                               "15 vs 14)", "+-0.3"),
    "sat_orifice": Dim(0.8, "est.: four satellite (hydrogen) orifices per element", "+-0.3"),
    "sat_offset": Dim(3.2, "S1 Fig. 15, satellites spread wider than on the CH4 unit", "+-0.8"),
})
RING_N = (8, 12, 18, 24, 30, 36)
RING_R = (13.0, 20.4, 27.8, 35.2, 42.6, 50.0)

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
    slug="nasa-grx-810-lox-lh2-injector-sn01",
    name="NASA GRX-810 LOX/liquid-hydrogen pentad injector SN01 (RAMFIRE series, 9 starts)",
    catalog_id="nasa-grx-810-lox-lh2-injector-sn01",
    material="GRX-810",
    process="LPBF",
    grade="D",
    grade_reason="no dimension is published; topology from NASA photos (S1 Fig. 15 face, Fig. 7C/8 body), size from "
                 "the 5,400 lbf thrust class of the RAMFIRE hardware it fired with (S3) and the chamber render "
                 "(+-20 %).",
    sources=S,
    dims=d,
    plausible=["absolute scale", "element count and ring layout (about 640 face orifices read as 128 pentads)",
               "internal plenums (S1 Fig. 8 shows concentric ring manifolds)", "orifice sizes and the impingement "
               "distance", "body shared with the methane units (S1 says all test assemblies used one igniter "
               "assembly; the body is assumed common)"],
    pins_down=["pentad elements round a center torch hole on a polished face (S1 Fig. 15)",
               "hot-fire record SN01: 9 starts, 302.8 s, 49.5-57.2 bar, MR 5.33-7.02 (S1 Table 1), matching the "
               "9 LOX/LH2 tests of the 5,400 lbf RAMFIRE nozzle program PL154 (S3)"],
    still_guessed=["every absolute size", "element count (+-15 %)", "internal manifolding"],
    min_wall=1.5,
    min_hole=d["sat_orifice"].value,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.2, -0.9),
    role="LOX/liquid-hydrogen version of NASA's GRX-810 pentad injector, fired on MSFC Test Stand 115 with the "
         "RAMFIRE aluminum (6061-RAM2) regeneratively cooled nozzle in the 5,400 lbf lander-scale series: 9 starts, "
         "302.8 s at up to 57.2 bar, with face bluing but no erosion (S1, S3).",
    method="""
1. Topology from S1 Fig. 15 (face before and after 3, 6 and 9 tests: pentads round a center torch hole, smaller
   and more widely spread orifices than the methane units) and the common body of Figs. 7C and 8.
2. Size as for the methane unit SN03: 5,400 lbf class (S3), Pc about 750 psia (S2), throat about 2.47 in, chamber
   and face 4.35 in from the S1 Fig. 10 render (grade D, +-20 %).
3. About 640 orifices counted on the face, drawn as 128 pentads in six rings at a 7.4 mm pitch (estimate).
""",
    section_suggestion="a 35 mm-wide, 15 mm-tall face segment with 8 pentads and the plenum, on the D40 plate",
    print_note="""
Same envelope as SN03 (about 168 x 168 x 86 mm, 0.09 scale on FT-1). Print a full-size face segment on the D40
plate: 0.8 mm angled satellites at a 3.2 mm offset are near FT-1's hole limit (est.).
""",
    images=[("ref-ntrs-20230017675-fig15-face.jpg", "S1", "US government work, public use permitted (NTRS)",
             "S1 Fig. 15: LOX/LH2 GRX-810 injector face before test and after 3, 6 and 9 cycles")],
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.05, angtol=0.25)
