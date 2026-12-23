"""NASA MSFC Nanolaunch 100 lbf LOX/propane injector (2012): six swirl-coax elements with discretized fuel
orifices, direct spark igniter, separate fuel film-cooling circuit, one-piece LPBF Inconel 625 with as-printed
orifices. Reconstruction for issue 430. Every number is a Dim with its source; run with the CadQuery env.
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
           "Table 1 (6 swirl-coax elements, Dc 1.125 in, 130 psia, Inco 625); p. 8 text (fuel annulus split into "
           "discrete orifices, convoluted Pc port, printed film-coolant partition with its own feeds, one piece, "
           "as-printed orifices, only igniter threads and LOX-bore honing machined); Fig. 7 photos of the back and "
           "face; Fig. 8 water flow"),
]
d = {
    "chamber_dia": Dim(1.125 * IN, "S1 Table 1, Dc (stated 1.125 in)", "+-0.01 in"),
    "elements": Dim(6, "S1 Table 1 (stated)", "exact", unit="count"),
    "flange_od": Dim(72.0, "S1 Fig. 7 face photo: disc 250 px; elements on a 28 px radius set at 0.56 of the chamber "
                           "radius (est.), giving 0.29 mm/px; a 1/4 in feed tube in Fig. 8 gives about the same",
                     "+-15 %"),
    "flange_t": Dim(5.3, "S1 Fig. 7 back photo, rim 0.073 of the flange OD", "+-1.5"),
    "bolts": Dim(8, "S1 Fig. 7 (counted)", "exact", unit="count"),
    "bolt_hole": Dim(5.8, "S1 Fig. 7 face photo, 20 px", "+-1.0"),
    "bolt_circle": Dim(61.6, "S1 Fig. 7 face photo, holes at 0.855 of the disc radius", "+-3"),
    "elem_ring_r": Dim(8.0, "S1 Fig. 7 face photo, 28 px", "+-1.2"),
    "lox_hole": Dim(2.1, "S1 Fig. 7 face photo, 7.5 px", "+-0.5"),
    "fuel_orifices": Dim(8, "S1 Fig. 7 face photo, small orifices round each LOX hole (6-9 resolved)", "+-2",
                         unit="count per element"),
    "fuel_orifice_d": Dim(0.5, "S1 Fig. 7 face photo, about 1.7 px (at the limit of the photo)", "+-0.2"),
    "fuel_orifice_r": Dim(2.5, "S1 Fig. 7 face photo, 8.5 px from the LOX hole center", "+-0.6"),
    "igniter_hole": Dim(3.0, "S1 Fig. 7 face photo, center hole 10.6 px", "+-0.6"),
    "pc_port": Dim(1.2, "S1 Fig. 7 face photo, small hole near the center (the Pc tap, est.)", "+-0.4"),
    "body_d": Dim(42.0, "S1 Fig. 7 back photo, lower body 0.58 of the flange OD", "+-4"),
    "body_h": Dim(24.7, "S1 Fig. 7 back photo, flange top to shoulder (corrected for a 35 deg view)", "+-4"),
    "tier_d": Dim(30.0, "S1 Fig. 7 back photo, upper tier 0.42 of the flange", "+-3"),
    "boss_d": Dim(24.5, "S1 Fig. 7 back photo, top boss 0.34 of the flange", "+-3"),
    "boss_top": Dim(64.0, "S1 Fig. 7 back photo, overall height about 0.89 of the flange OD", "+-8"),
    "igniter_thread": Dim(14.0, "est.: the top boss bore (0.20 of the flange) fits a 14 mm spark plug; S1 says the "
                                "igniter threads were machined", "+-2"),
    "film_holes": Dim(24, "est.: film-cooling orifices just inside the chamber wall (not resolved in the photo)",
                      "unknown", unit="count"),
    "port_boss_d": Dim(8.5, "S1 Fig. 7 back photo, radial port bosses 0.12 of the flange", "+-1.5"),
    "film_tube_d": Dim(4.5, "S1 Fig. 7 back photo, two radial tubes on the flange (film-coolant feeds, est.)", "+-1"),
}
R = d["flange_od"].value / 2
FT = d["flange_t"].value
zb1 = FT + d["body_h"].value
prof = [(0, 0), (R, 0), (R, FT), (d["body_d"].value / 2, FT), (d["body_d"].value / 2, zb1),
        (d["tier_d"].value / 2, zb1 + 8.0), (d["tier_d"].value / 2, zb1 + 16.0), (d["boss_d"].value / 2, zb1 + 16.0),
        (d["boss_d"].value / 2, d["boss_top"].value), (0, d["boss_top"].value)]
body = revolve_profile(prof)


def radial_boss(ang, z, r0, length, rad):
    return cyl(rad, length, (r0, 0, z), (1, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang)


rp = d["port_boss_d"].value / 2
bosses = [radial_boss(250, FT + 3.2, d["body_d"].value / 2 - 2, 6.0, rp),    # fuel inlet
          radial_boss(200, FT + 11.7, d["body_d"].value / 2 - 2, 6.0, rp),   # LOX inlet
          radial_boss(120, zb1 + 12.0, d["tier_d"].value / 2 - 2, 6.0, rp)]  # Pc port
for ang in (160, -20):  # film-coolant feed tubes lying on the flange
    bosses.append(radial_boss(ang, FT + d["film_tube_d"].value / 2 - 0.5, d["body_d"].value / 2 - 2,
                              R - d["body_d"].value / 2 + 1.5, d["film_tube_d"].value / 2))
for b in bosses:
    body = body.union(cq.Workplane("XY").add(b))

pts = ring(6, d["elem_ring_r"].value, 90)
post_r = 1.8  # est.: LOX post wall round the 2.1 mm bore through the fuel plenum
# fuel plenum behind the faceplate, fuel ring manifold above it, LOX cavity, film-coolant partition cavity
body = body.cut(plenum(11.0, 2.5, 2.5, r_in=4.5, posts=pts, post_r=post_r))
body = body.cut(plenum(17.0, 7.0, 3.0, r_in=10.5))
body = body.cut(group(cyl(0.8, 3.5, (x, y, 4.0)) for x, y in ring(6, 10.5, 0)))
body = body.cut(plenum(14.0, 12.0, 10.0, r_in=3.5))
body = body.cut(plenum(13.4, 1.5, 2.5, r_in=11.8))
# face orifices: LOX bores up into the LOX cavity, eight fuel orifices round each, film holes, igniter, Pc tap
body = body.cut(group(cyl(d["lox_hole"].value / 2, 14.0, (x, y, -1.0)) for x, y in pts))
fo = []
for x, y in pts:
    fo += [cyl(d["fuel_orifice_d"].value / 2, 4.0, (x + u, y + v, -1.0))
           for u, v in ring(int(d["fuel_orifices"].value), d["fuel_orifice_r"].value, 22.5)]
fo += [cyl(0.25, 3.5, (x, y, -1.0)) for x, y in ring(int(d["film_holes"].value), 12.6, 7.5)]
fo.append(cyl(d["pc_port"].value / 2, 2.0, (3.6 * math.cos(math.radians(120)), 3.6 * math.sin(math.radians(120)),
                                            -1.0)))
body = body.cut(group(fo))
body = body.cut(cq.Workplane("XY").add(cyl(d["igniter_hole"].value / 2, zb1 + 20.0, (0, 0, -1.0))))
body = body.cut(cq.Workplane("XY").add(cyl(d["igniter_thread"].value / 2, d["boss_top"].value - zb1 - 18.0,
                                           (0, 0, zb1 + 18.0 + 0.01))))
bolt_pts = ring(int(d["bolts"].value), d["bolt_circle"].value / 2, 22.5)
body = body.cut(group(cyl(d["bolt_hole"].value / 2, FT + 2, (x, y, -1.0)) for x, y in bolt_pts))
# port bores: fuel to the ring manifold, LOX to the LOX cavity, blind Pc bore, film feeds down to the partition
bores = [radial_boss(250, FT + 3.2, 15.5, 30.0, 2.5), radial_boss(200, FT + 11.7, 12.5, 30.0, 2.5),
         radial_boss(120, zb1 + 12.0, 9.0, 20.0, 1.0)]
for ang in (160, -20):
    zt = FT + d["film_tube_d"].value / 2 - 0.5
    bores.append(radial_boss(ang, zt, 19.0, R, 1.2))
    a = math.radians(ang)
    bores.append(cyl(1.0, zt - 2.5 + 1.0, (19.0 * math.cos(a), 19.0 * math.sin(a), 2.5)))
    bores.append(radial_boss(ang, 3.0, 12.6, 6.8, 0.8))
body = body.cut(group(bores))

part = Part(
    slug="nasa-nanolaunch-100lbf-injector",
    name="NASA MSFC Nanolaunch 100 lbf LOX/propane six-element swirl-coax injector (one-piece LPBF, 2012)",
    catalog_id="nasa-nanolaunch-100lbf-injector",
    material="IN625",
    process="LPBF",
    grade="C",
    grade_reason="chamber diameter (1.125 in) and element count are stated in S1 Table 1; the flange, body, ports "
                 "and face pattern are scaled from the S1 Fig. 7 photos, with the scale set by placing the element "
                 "ring inside the stated chamber (+-15 %); internal routing is plausible.",
    sources=S,
    dims=d,
    plausible=["internal routing: fuel plenum, fuel ring manifold, LOX cavity, film-coolant partition cavity and "
               "their feeds (S1 describes them; no section is published)", "the Pc tap's convoluted path (not drawn: "
               "the face tap and the port bore are drawn blind)", "24 film-cooling holes", "port assignments"],
    pins_down=["six swirl-coax elements on a 1.125 in chamber (S1 Table 1)",
               "each LOX hole ringed by discrete fuel orifices instead of an annulus; a center spark-igniter hole "
               "and a small Pc tap (S1 text and Fig. 7)",
               "8-bolt flange, stepped conical body with three radial port bosses, two radial film-feed tubes on the "
               "flange, top igniter boss (S1 Fig. 7)"],
    still_guessed=["absolute scale (+-15 %)", "internal walls and cavity sizes", "orifice diameters (the photo "
                   "resolves them only as dots)"],
    min_wall=0.7,
    min_hole=d["fuel_orifice_d"].value,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.2, 0.9),
    role="Injector for a 100 lbf LOX/propane thruster built for NASA's Nanolaunch (cubesat-scale launcher) work, one "
         "of MSFC's first AM injectors: six swirl-coax elements with the fuel annulus split into discrete orifices, a "
         "direct spark igniter, a printed partition that gives the film cooling its own circuit, and a Pc port routed "
         "between the manifolds, all in one printed piece with as-printed orifices; two units were hot-fired in "
         "November 2013 at 130 psia (S1).",
    method="""
1. Stated (S1 Table 1): six swirl-coax elements, Dc 1.125 in, 130 psia, Inconel 625.
2. Scale: in the S1 Fig. 7 face photo the element ring has a 28 px radius on a 250 px disc. Setting the element
   ring at 0.56 of the stated chamber radius gives 0.29 mm/px, a 72 mm flange; a 1/4 in feed tube in the Fig. 8
   water-flow photo gives about the same (+-15 %).
3. Body tiers, bosses and the igniter boss scaled from the Fig. 7 back photo (35 deg view; heights corrected).
4. Internal routing drawn to match S1's description (separate fuel, LOX and film circuits); sizes are estimates.
""",
    section_suggestion="the whole face disc at full size: a 72 mm flange is too wide, so print the central 36 mm "
                       "(elements, igniter, film ring) 15 mm tall on the D40 plate",
    print_note="""
At 72 mm across and 64 mm tall the injector fits FT-1 whole only at about 0.23 scale. A full-size core (the
central 36 mm: six elements with 0.5 mm fuel orifices, the 3 mm igniter hole and the film-cooling ring, 15 mm
tall) fits the D40 plate. The 0.5 mm as-printed orifices are near FT-1's limit and match how NASA used them
(as printed, S1). Print face up.
""",
    images=[("ref-ntrs-20180006344-fig7-nanolaunch.jpg", "S1", "US government work, public use permitted (NTRS)",
             "S1 Fig. 7, the Nanolaunch injector: back (left) and face (right)")],
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.03, angtol=0.25)
