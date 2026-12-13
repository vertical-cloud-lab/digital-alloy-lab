"""NASA MSFC LOX/methane gas generator injector PG056 (22 klbf-class GG, 2017): 20 fuel-oxidizer-fuel (FOF)
impinging elements with printed orifices and a direct spark igniter, LPBF Inconel 718. Reconstruction for issue
430. Every number is a Dim with its source; run with the CadQuery env: python build.py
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
    Source("S1", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process "
                 "Developments and Hot-Fire Testing Results (AIAA-2018-4625)", "NASA Marshall Space Flight Center",
           "2018", "https://ntrs.nasa.gov/citations/20180006344",
           "US government work, NTRS determination PUBLIC_USE_PERMITTED",
           "Table 1 (PG056: FOF, 20 elements, Dc 1.8 in, 1,200 psia, Inco 718); p. 11 text (fully AM impinging "
           "injector for a 22 klbf LOX/CH4 gas generator, printed FOF orifices, direct spark ignition; performance "
           "below target, orifice resize planned); Fig. 7 face photo; Fig. 11 water flow and hot fire"),
]
d = {
    "face_dia": Dim(1.8 * IN, "S1 Table 1, Dc (stated 1.8 in), taken as the dark as-printed face disc", "+-0.02 in"),
    "elements": Dim(20, "S1 Table 1 (stated), FOF triplets", "exact", unit="count"),
    "flange_od": Dim(3.66 * IN, "S1 Fig. 7 face photo: flange about 340 px vs 167 px for the face", "+-0.3 in"),
    "bolts": Dim(12, "S1 Fig. 7 (counted)", "exact", unit="count"),
    "bolt_circle": Dim(3.13 * IN, "S1 Fig. 7, holes at 145 px from the center", "+-0.15 in"),
    "bolt_hole": Dim(0.36 * IN, "S1 Fig. 7, 33 px holes", "+-0.05 in"),
    "pilot_od": Dim(2.15 * IN, "S1 Fig. 7, bright ring round the face (pilot into the chamber, est.)", "+-0.1 in"),
    "pilot_len": Dim(6.0, "est.: pilot length", "+-3"),
    "flange_t": Dim(16.0, "est.: flange thickness for 1,200 psia with 12 bolts", "+-5"),
    "fuel_r_in": Dim(0.45, "S1 Fig. 7 zoom, inner ring of small holes at 0.45 of the face radius", "+-0.05",
                     unit="x face radius"),
    "ox_r": Dim(0.62, "S1 Fig. 7 zoom, ring of larger holes at 0.62 R", "+-0.05", unit="x face radius"),
    "fuel_r_out": Dim(0.80, "S1 Fig. 7 zoom, outer ring of small holes at about 0.80-0.85 R", "+-0.05",
                      unit="x face radius"),
    "ox_orifice": Dim(1.1, "S1 Fig. 7 zoom, larger holes about 16 of 670 px across the face", "+-0.3"),
    "fuel_orifice": Dim(0.8, "S1 Fig. 7 zoom, smaller holes about 12 of 670 px", "+-0.3"),
    "impinge_dist": Dim(8.0, "est.: impingement 8 mm off the face (water-flow fans in S1 Fig. 11 form close to the "
                             "face)", "+-4"),
    "igniter_cup": Dim(0.40, "S1 Fig. 7 zoom, central igniter recess 0.40 of the face", "+-0.04", unit="x face dia"),
    "igniter_cup_depth": Dim(6.0, "est.: recess depth (spark plug tip visible inside)", "+-3"),
    "plug_thread": Dim(14.0, "est.: 14 mm spark plug in the rear boss", "+-2"),
    "body_d": Dim(70.0, "est.: manifold body behind the flange (not shown in any photo)", "+-15"),
    "body_len": Dim(38.0, "est.", "+-15"),
}
Rf = d["face_dia"].value / 2
RF, FT = d["flange_od"].value / 2, d["flange_t"].value
zp = d["pilot_len"].value
zf = zp + FT
zb = zf + d["body_len"].value
prof = [(0, 0), (Rf, 0), (Rf, 0.5), (d["pilot_od"].value / 2, 0.5), (d["pilot_od"].value / 2, zp), (RF, zp),
        (RF, zf), (d["body_d"].value / 2, zf), (d["body_d"].value / 2, zb), (14.0, zb), (14.0, zb + 15.0),
        (0, zb + 15.0)]
body = revolve_profile(prof)
for ang, z in ((0, zf + 12.0), (180, zf + 26.0)):  # GCH4 and LOX inlet bosses (plausible)
    body = body.union(cq.Workplane("XY").add(
        cyl(11.0, 14.0, (d["body_d"].value / 2 - 4, 0, z), (1, 0, 0)).rotate(cq.Vector(0, 0, 0),
                                                                              cq.Vector(0, 0, 1), ang)))

# FOF triplets laid out radially: fuel - ox - fuel, 20 per ring
tf = 5.0  # est.: faceplate
ox_pts = ring(20, d["ox_r"].value * Rf, 9.0)
post_r = 1.6  # est.: ox post through the fuel plenum
body = body.cut(plenum(Rf - 1.2, tf, 6.0, r_in=d["igniter_cup"].value * d["face_dia"].value / 2 + 1.5,
                       posts=ox_pts, post_r=post_r))                                # fuel plenum
body = body.cut(plenum(Rf + 3.0, tf + 12.0, 33.0, r_in=6.0))                        # ox dome
body = body.cut(group(cyl(d["ox_orifice"].value / 2, tf + 14.0, (x, y, -1.0)) for x, y in ox_pts))
zi = -d["impinge_dist"].value
holes = []
for i, (xo, yo) in enumerate(ox_pts):
    a = math.atan2(yo, xo)
    for rr in (d["fuel_r_in"].value * Rf, d["fuel_r_out"].value * Rf):
        xf, yf = rr * math.cos(a), rr * math.sin(a)
        v = cq.Vector(xf - xo, yf - yo, -zi).normalized()  # from the impingement point through the face orifice
        base = cq.Vector(xf, yf, 0) - v * (1.0 / v.z)
        holes.append(cq.Solid.makeCylinder(d["fuel_orifice"].value / 2, (tf + 2.0) / v.z, base, v))
body = body.cut(group(holes))
cup = revolve_profile([(0, -0.5), (d["igniter_cup"].value * Rf + 0.2, -0.5), (d["igniter_cup"].value * Rf, 0),
                       (d["igniter_cup"].value * Rf, d["igniter_cup_depth"].value), (0, d["igniter_cup_depth"].value)])
body = body.cut(cup)
body = body.cut(cq.Workplane("XY").add(cyl(4.0, zb + 16.0, (0, 0, 1.0))))
body = body.cut(cq.Workplane("XY").add(cyl(d["plug_thread"].value / 2, 14.0, (0, 0, zb + 1.01))))
body = body.cut(group(cyl(d["bolt_hole"].value / 2, FT + 2, (x, y, zp - 1)) for x, y in
                      ring(int(d["bolts"].value), d["bolt_circle"].value / 2, 15.0)))
# inlet bores: GCH4 boss down into the fuel plenum through a vertical drop, LOX boss into the ox dome
body = body.cut(cq.Workplane("XY").add(cyl(4.5, 20.0, (Rf + 6.0, 0, zf + 12.0), (1, 0, 0))))
body = body.cut(cq.Workplane("XY").add(cyl(3.0, zf + 12.0 - tf - 2.0, (Rf + 9.0, 0, tf + 2.0))))
body = body.cut(cq.Workplane("XY").add(cyl(2.5, 12.0, (Rf - 3.0, 0, tf + 5.0), (1, 0, 0))))
body = body.cut(cq.Workplane("XY").add(cyl(4.5, 30.0, (-(Rf - 3.0), 0, zf + 26.0), (-1, 0, 0))))

part = Part(
    slug="nasa-lox-ch4-gas-generator-injector-pg056",
    name="NASA MSFC LOX/methane gas generator injector PG056 (20 FOF impinging elements, LPBF Inconel 718)",
    catalog_id="nasa-lox-ch4-gas-generator-injector-pg056",
    material="IN718",
    process="LPBF",
    grade="C",
    grade_reason="face diameter (1.8 in) and element count/type are stated in S1 Table 1; the orifice rings, igniter "
                 "recess, pilot and 12-bolt flange are scaled from the S1 Fig. 7 face photo using the face; the body "
                 "behind the flange is not shown anywhere and is plausible (D).",
    sources=S,
    dims=d,
    plausible=["the manifold body, inlet bosses and their routing behind the flange (no photo of the back)",
               "the impingement distance and the radial FOF layout (fuel holes on the inner and outer rings aimed at "
               "the middle ox ring)", "orifice diameters (photo shows dots only)", "spark plug size"],
    pins_down=["20 FOF elements on a 1.8 in face (S1 Table 1)", "three rings of orifices round a central spark-"
               "igniter recess, a pilot ring and a 12-bolt flange about 2 x the face (S1 Fig. 7)"],
    still_guessed=["flange thickness", "everything behind the face", "which ring is fuel and which is oxidizer"],
    min_wall=1.0,
    min_hole=d["fuel_orifice"].value,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.2, -0.9),
    role="Injector of a 22,000 lbf-class LOX/methane gas generator (a turbine-drive hot-gas source) that MSFC printed "
         "complete, impinging orifices included: 20 fuel-oxidizer-fuel triplets on a 1.8 in face around a direct "
         "spark igniter, 1,200 psia. Hot-fired with a workhorse chamber in summer 2017 with good temperature "
         "uniformity but lower performance than predicted, to be fixed by resizing orifices (S1).",
    method="""
1. Stated (S1 Table 1): FOF, 20 elements, Dc 1.8 in, 1,200 psia, Inconel 718.
2. Face photo (S1 Fig. 7, near face-on): the dark face disc (167 px) is set to 1.8 in; flange, bolt circle, holes
   and pilot ring scaled from it. Three rings of about 20 orifices each sit at 0.45, 0.62 and 0.80 R; they are
   drawn as radial fuel-ox-fuel triplets with the fuel jets aimed at the ox jet 8 mm off the face (est.).
3. Body behind the flange, inlets and internal plenums are plausible (D).
""",
    section_suggestion="the whole face region at full size: the central 36 mm of the 46 mm face with its triplets "
                       "and igniter recess, 15 mm tall, on the D40 plate",
    print_note="""
The flange (93 mm) and body put the whole injector at about 0.27 scale on FT-1. A full-size face core (36 mm of
the 46 mm face with 0.8 and 1.1 mm angled orifices and the plenum behind) fits the D40 plate; angled 0.8 mm
orifices are exactly where NASA found printed impinging injectors hardest (S1).
""",
    images=[("ref-ntrs-20180006344-fig7-pg056.jpg", "S1", "US government work, public use permitted (NTRS)",
             "S1 Fig. 7, the PG056 LOX/methane gas generator injector face")],
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.03, angtol=0.25)
