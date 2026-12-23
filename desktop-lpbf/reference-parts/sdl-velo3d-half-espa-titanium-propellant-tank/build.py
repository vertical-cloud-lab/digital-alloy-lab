"""Space Dynamics Laboratory / Velo3D half-ESPA volume-optimized (cuboid) Ti-6Al-4V propellant tank with an integral
printed vane PMD. Reconstruction for issue 430, grade C: the SmallSat 2024 paper (S1) states the footprint, wall,
internal volume, metal volume and mass; the shape is scaled from its Figure 14 and 15 CAD views. Every number is a
Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
PSI = 0.00689476  # MPa
S1_URL = "https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5934&context=smallsat"
S = [
    Source("S1", "Qualification of 3D-Printed Titanium Volume-Optimized Propulsion Tanks for Small Satellites "
           "(38th Annual Small Satellite Conference, paper SSC24-XI-06)", "Space Dynamics Laboratory, Velo3D and ATI",
           "2024-08", S1_URL, "copyrighted, cited only (read through the lab network on 2026-12-13)",
           "footprint (10.5 in square with rounded corners inside the 12.4 in Sapphire build circle), 0.125 in wall, "
           "ports just under 1/4 in, 699 in3 measured internal volume, 98 in3 part volume, 7.12 kg, eight interface "
           "bolts; Figs. 14-15 (exterior and interior CAD views) for the shape; Figs. 1, 36-40 photos; the "
           "qualification record (MEOP, proof, burst, cycles, random vibration, CT)"),
    Source("S2", "SmallSat 2024 paper page (abstract)", "Utah State University DigitalCommons", "2024",
           "https://digitalcommons.usu.edu/smallsat/2024/all2024/128", "copyrighted, cited only",
           "abstract: cuboid tank with integral PMD, MEOP 400 psi, half-ESPA class, full-ESPA tank also printed"),
]
# Figure 14 front view (viewed square to a flat face): 430 px across the flats = 10.5 in (S1), so 0.620 mm/px
PX = 10.5 * IN / 430
d = {
    "flats": Dim(10.5 * IN, "S1 'a square of 10.5\"x10.5\" with rounded corners' (stated)", "+-1"),
    "corner_r": Dim(3.0 * IN, "est.: S1's 12.4 in build circle needs >= 2.96 in for a 10.5 in square; Fig. 15 "
                    "interior view shows long straight flats; Fig. 14 top view would allow up to about 3.8 in", "+0.8 in"),
    "wall": Dim(0.125 * IN, "S1 'crack through the 0.125\" wall thickness'; CT 'walls printed at nominal wall "
                "thickness' (stated)", "+-0.1"),
    "floor": Dim(0.25 * IN, "est.: Fig. 15 front section shows a thicker flat floor; a 0.125 in flat floor spanning "
                 "65 mm between vanes would bend to about 580 MPa at MEOP (0.5 p (s/t)^2), so 0.25 in (about "
                 "145 MPa)", "+-2"),
    "wall_h": Dim(234 * PX, "Fig. 14 front view: flange bottom to the top-shoulder tangent, 234 px (scaled)", "+-5"),
    "shoulder_a": Dim(180 * PX, "Fig. 14 front view: top shoulder runs in about 180 px horizontally (scaled; an "
                      "elliptical shoulder fitted to the silhouette)", "+-10"),
    "shoulder_b": Dim(78 * PX, "Fig. 14 front view: top shoulder rises about 78 px (scaled)", "+-5"),
    "flange_dia": Dim(12.0 * IN, "est.: Fig. 14 top and bottom views show a circular bolting flange whose rim the "
                      "body corners nearly reach; must fit S1's 12.4 in build circle", "+-0.4 in"),
    "flange_thk": Dim(10 * PX, "Fig. 14 front view: flange lip about 10 px (scaled)", "+-2"),
    "bolt_count": Dim(8, "S1 'fixed at the eight interface bolts' (stated); pairs at the four flats in Fig. 14",
                      "+-0", unit="count"),
    "bolt_hole": Dim(5.5, "plausible: #10 or M5 clearance; not stated", "+-1"),
    "bolt_pair_gap": Dim(29.0, "Fig. 14 top view: 35 px between the holes of a pair at the flange scale (scaled, "
                         "flange diameter estimated)", "+-6"),
    "bolt_radius": Dim(143.0, "Fig. 14 top view: holes at 172 of 184 px of the flange radius (scaled, flange "
                       "diameter estimated)", "+-6"),
    "cone_top_d": Dim(216 * PX, "Fig. 14 front view: outlet cone under the flange, 216 px wide (scaled)", "+-6"),
    "cone_bot_d": Dim(162 * PX, "Fig. 14 front view: 162 px at its lower face (scaled)", "+-6"),
    "cone_h": Dim(48 * PX, "Fig. 14 front view: 48 px tall (scaled)", "+-4"),
    "port_bore": Dim(6.0, "S1 'ports are just under 1/4\" in diameter ... machined true to 1/4\" for the brazed "
                     "tube connections' (stated, as printed)", "+-0.2"),
    "port_od": Dim(18 * PX, "Fig. 14 front view: outlet stub 18 px wide (scaled)", "+-2"),
    "port_len": Dim(12.0, "Fig. 14 front view: stub about 15 px below the cone, partly cropped (scaled)", "+-4"),
    "fill_port_z": Dim(200 * PX, "Fig. 14 front view: upper (fill) port boss 200 px above the flange bottom (scaled)",
                       "+-5"),
    "drain_port_z": Dim(45 * PX, "Fig. 14 front view: lower (drain) port boss 45 px above the flange bottom (scaled)",
                        "+-5"),
    "fill_port_x": Dim(43 * PX, "Fig. 14 front view: fill port 43 px right of center (scaled)", "+-4"),
    "drain_port_x": Dim(-47 * PX, "Fig. 14 front view: drain port 47 px left of center (scaled)", "+-4"),
    "boss_od": Dim(20 * PX, "Fig. 14 front view: port bosses about 20 px (scaled)", "+-3"),
    "vanes": Dim(8, "Fig. 15 interior view: eight vanes from the outlet, four to the flat centers and four to the "
                 "corners (counted)", "+-0", unit="count"),
    "vane_thk": Dim(2.0, "plausible: S1 mentions variable-thickness vanes that double as stiffening ribs; "
                    "thickness not stated", "+-1"),
    "vane_depth": Dim(25.0, "Fig. 15 interior view: vanes stand out from the walls about 1/10 of the width "
                      "(est.)", "+-10"),
    "rib_proud": Dim(4.0, "Fig. 14 front view: top rib crest about 6 px above the crown (scaled)", "+-2"),
    "rib_w": Dim(5.0, "Fig. 14 views: exterior ribs about 8 px wide (scaled)", "+-2"),
    "side_rib_x": Dim(50 * PX, "Fig. 14 front view: exterior rib pair 50 px either side of the face center "
                      "(scaled)", "+-4"),
    "meop": Dim(400 * PSI, "S1 MEOP 400 psi (stated)", "+-0", unit="MPa"),
    "v_int_stated": Dim(699 * IN ** 3 / 1000, "S1 'final tank internal volume was measured to be 699 in3' "
                        "(stated)", "+-0", unit="cm3"),
    "v_part_stated": Dim(98 * IN ** 3 / 1000, "S1 Table 1 part volume 98 in3 (stated)", "+-0", unit="cm3"),
    "mass_stated": Dim(7.12, "S1 Table 1 tank mass 7.12 kg (stated)", "+-0", unit="kg"),
}
F = d["flats"].value
h = F / 2
r = d["corner_r"].value
t = d["wall"].value
zs = d["wall_h"].value
A, B = d["shoulder_a"].value, d["shoulder_b"].value
fl_t = d["flange_thk"].value


def rr_wire(half, rad, z):
    """Rounded-square wire, half-width `half`, corner radius `rad`, at height z."""
    pts = [cq.Vector(-half, -half, z), cq.Vector(half, -half, z), cq.Vector(half, half, z), cq.Vector(-half, half, z)]
    face = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
    return face.fillet2D(rad, face.Vertices()).outerWire()


def body(half, rad, a, b, z0, zsh):
    """Prism from z0 to the shoulder height zsh, then an elliptical-shoulder dome lofted through rounded squares
    that shrink uniformly (so the corner radius scales with the section)."""
    prism = cq.Workplane("XY").add(cq.Solid.makeLoft([rr_wire(half, rad, z0), rr_wire(half, rad, zsh)], True))
    wires = []
    for deg in (0, 15, 30, 45, 60, 72, 82, 90):
        th = math.radians(deg)
        s = 1 - (a / half) * (1 - math.cos(th))
        wires.append(rr_wire(half * s, rad * s, zsh + b * math.sin(th)))
    dome = cq.Workplane("XY").add(cq.Solid.makeLoft(wires, False))
    return prism.union(dome)


outer = body(h, r, A, B, 0.0, zs)
tf = d["floor"].value
cavity = body(h - t, r - t, A - t, B - t, tf, zs)
dv = d["vane_depth"].value
core = body(h - t - dv, max(r - t - dv, 8.0), A - t - dv, B - t - dv, tf + dv, zs)

# circular bolting flange at the base
flange = cq.Workplane("XY").circle(d["flange_dia"].value / 2).extrude(fl_t)
tank = outer.union(flange)

# exterior ribs: proud strips that follow the surface (offset body intersected with a thin slab, minus the body)
e, rw = d["rib_proud"].value, d["rib_w"].value
outer_big = body(h + e, r + e, A + e, B + e, fl_t, zs)
ribs = None
for ang in (0, 90):  # the '+' over the crown, down to the shoulder
    slab = (cq.Workplane("XY").box(rw, F + 40, B + 30).translate((0, 0, zs + (B + 30) / 2 - 10))
            .rotate((0, 0, 0), (0, 0, 1), ang))
    piece = outer_big.intersect(slab)
    ribs = piece if ribs is None else ribs.union(piece)
xr = d["side_rib_x"].value
for ang in (0, 90, 180, 270):  # a vertical pair on each flat face, flange to shoulder
    for sx in (-1, 1):
        hz = zs + 25 - fl_t
        slab = (cq.Workplane("XY").box(rw * 0.8, 40, hz).translate((sx * xr, -h, fl_t + hz / 2))
                .rotate((0, 0, 0), (0, 0, 1), ang))
        ribs = ribs.union(outer_big.intersect(slab))
tank = tank.union(ribs.cut(outer))

# outlet cone (sump) under the flange that reaches into the Lightband ring, and its brazed-tube stub
ct, cb, chh = d["cone_top_d"].value / 2, d["cone_bot_d"].value / 2, d["cone_h"].value
cone = cq.Workplane("XY").add(cq.Solid.makeCone(cb, ct, chh, pnt=cq.Vector(0, 0, -chh)))
po, pb, pl = d["port_od"].value / 2, d["port_bore"].value / 2, d["port_len"].value
stub = cq.Workplane("XY").workplane(offset=-chh - pl).circle(po).extrude(pl + 1)
tank = tank.union(cone).union(stub)

# hollow: main cavity, the cone's inside, the bores
cone_in = cq.Workplane("XY").add(cq.Solid.makeCone(cb - t, ct - t, chh - t + tf + 0.5, pnt=cq.Vector(0, 0, -chh + t)))
tank = tank.cut(cavity).cut(cone_in)
tank = tank.cut(cq.Workplane("XY").workplane(offset=-chh - pl - 1).circle(pb).extrude(pl + t + 3))
cone_frac = (chh - t) / (chh - t + tf + 0.5)  # the part of cone_in below the floor (the rest overlaps the cavity)

# side fill (upper) and drain (lower) ports on the -Y face; the XZ workplane's normal is -Y
bo = d["boss_od"].value / 2
for zk, xk in (("fill_port_z", "fill_port_x"), ("drain_port_z", "drain_port_x")):
    xp, zp = d[xk].value, d[zk].value
    boss = cq.Workplane("XZ", origin=(0, -h + t, 0)).center(xp, zp).circle(bo).extrude(t + 6)
    tank = tank.union(boss)
    tank = tank.cut(cq.Workplane("XZ", origin=(0, -h + t + 2, 0)).center(xp, zp).circle(pb).extrude(t + 10))

# integral vane PMD: thin plates on four planes through the axis (eight vanes), only within vane_depth of the
# floor, walls and ceiling, so they double as internal ribs (S1) and leave the core open
vt = d["vane_thk"].value
band = cavity.cut(core)
vanes = None
for k in range(int(d["vanes"].value) // 2):
    slab = (cq.Workplane("XY").box(F + 20, vt, zs + B + 20).translate((0, 0, (zs + B) / 2))
            .rotate((0, 0, 0), (0, 0, 1), 45 * k))
    piece = band.intersect(slab)
    vanes = piece if vanes is None else vanes.union(piece)
tank = tank.union(vanes)

# bolt holes: four pairs at the flats
br, bg = d["bolt_radius"].value, d["bolt_pair_gap"].value
holes = []
for ang in (0, 90, 180, 270):
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for sg in (-1, 1):
        x, y = br, sg * bg / 2
        holes.append((x * c - y * s_, x * s_ + y * c))
tank = tank.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(holes).circle(d["bolt_hole"].value / 2)
                .extrude(fl_t + 2))

# checks against the stated volumes and mass
v_cav = cavity.val().Volume() + cone_in.val().Volume() * cone_frac - vanes.val().Volume()
v_metal = tank.val().Volume()
RHO_TI64 = 4.43e-3  # g/mm3
checks = (f"internal volume {v_cav / 1000:.0f} cm3 vs {d['v_int_stated'].value:.0f} stated; metal "
          f"{v_metal / 1000:.0f} cm3 vs {d['v_part_stated'].value:.0f} stated; mass {v_metal * RHO_TI64 / 1000:.2f} "
          f"kg vs 7.12 stated")

part = Part(
    slug="sdl-velo3d-half-espa-titanium-propellant-tank",
    name="SDL / Velo3D half-ESPA volume-optimized Ti-6Al-4V propellant tank with integral printed vane PMD",
    catalog_id="sdl-velo3d-half-espa-titanium-propellant-tank",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="C",
    grade_reason="S1 states the 10.5 in square footprint, the 0.125 in wall, the port size, the 699 in3 internal "
                 "volume, the 98 in3 part volume and the 7.12 kg mass; heights, the shoulder, flange, cone and ribs "
                 "are scaled from S1's Fig. 14 CAD views; the corner radius, vane thickness and depth are estimates.",
    sources=S,
    dims=d,
    plausible=["vane thickness (2 mm) and depth (25 mm); the real vanes vary in thickness (S1)",
               "the 3.0 in corner radius (the build-circle minimum) and the 0.25 in floor",
               "the exterior ribs simplified to a '+' over the crown and a pair on each face",
               "bolt hole size", "the internal low-overhang ceiling profile is not modeled (drawn as the shoulder)"],
    pins_down=["10.5 x 10.5 in rounded-square footprint fitted into the 12.4 in Velo3D Sapphire build circle; 0.125 in "
               "wall; ports just under 1/4 in, machined to 1/4 in for brazed tubes; fill port (threaded) above the "
               "drain port on one side, exit port at the bottom (S1)",
               "699 in3 measured internal volume, 98 in3 part volume, 7.12 kg, eight interface bolts (S1)",
               "vane PMD printed integral with the tank, vanes doubling as stiffening ribs, no internal supports (S1)",
               "Ti-6Al-4V; stress relief per AMS 2801 and HIP per AMS 7028; MEOP 400 psi, proof 600 psi, burst 800 psi "
               "held; burst to failure at 1,875 psi with leak-before-burst through the sidewall (S1)"],
    still_guessed=["exact corner radius and shoulder profile", "vane thickness, depth and shape", "rib layout details",
                   "flange diameter and bolt size"],
    min_wall=d["vane_thk"].value,
    min_hole=d["port_bore"].value,
    section_axis="x",
    section_at=8.0,  # just off the x = 0 vane plane
    view=(1.0, -1.3, 0.75),
    role="Propellant tank for a half-ESPA-class small satellite (80 kg wet mass, about 250 m/s delta-V with hydrazine at "
         "70 % fill), printed by Velo3D on a Sapphire in Ti-6Al-4V as a rounded cuboid that fills the bus volume "
         "(49.5 % envelope efficiency against 18.1 % for a sphere) with its vane PMD printed inside; it mounts on a "
         "motorized Lightband ring, with the outlet cone reaching into the ring (S1).",
    method=f"""
1. S1 (read through the lab network) states the footprint (a 10.5 in square with rounded corners, sized to fit the
   12.4 in Sapphire build circle), the 0.125 in wall, the port bore, the measured internal volume (699 in3), the
   part volume (98 in3), the mass (7.12 kg) and the eight interface bolts.
2. Fig. 14's front view is square to a flat face, so its 430 px across the flats is the stated 10.5 in (0.620 mm/px).
   Wall height, the elliptical top shoulder, flange lip, outlet cone and stub, side-port positions and the exterior
   rib pair were measured from it row by row. The top and bottom views give the circular flange and the bolt pairs.
3. Fig. 15's interior views show eight vanes from the outlet (four to the flat centers, four to the corners) running
   along the floor, walls and ceiling. They are drawn as {d['vane_thk'].value:.1f} mm plates within
   {d['vane_depth'].value:.0f} mm of the walls (plausible thickness and depth).
4. Check against S1: {checks}.
   The internal volume is close; the missing metal is most likely in what is simplified here: S1's "several
   additional ribs on the exterior surface", thicker vane roots (S1's vanes vary in thickness), fillets and bosses.
   S1 also says the height was increased to 10.5 in; the figure gives about 9.4 in from the top rib to the outlet,
   and the model follows the figure (the 10.5 in may be the allotted envelope).
""",
    section_suggestion="a 100 x 45 mm patch of the 3.2 mm sidewall with one vane root and an exterior rib, 11 mm tall, "
                       "on the T3 plate",
    print_note="""
The tank (about 305 x 305 x 245 mm) is far beyond FT-1; scaled to the 40 mm plate (about 0.12x) the 3.2 mm wall
would be 0.4 mm and the 2 mm vanes 0.24 mm, near the FT-1 wall threshold. Print a full-size coupon instead: a
100 x 45 mm patch of 3.2 mm sidewall with one vane root (the 2 mm vane where it meets the wall) and one exterior
rib, 11 mm tall, on the T3 plate. That joint is where S1's burst test yielded first.
""",
)

if __name__ == "__main__":
    print(checks)
    finish(part, tank, HERE, tol=0.1, angtol=0.25)
