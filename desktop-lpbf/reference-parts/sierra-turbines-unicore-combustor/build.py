"""Sierra Turbines 'unicore' (Aurelius Mk1 combustor core) for a 20 kW microturbine: 61 parts consolidated into one
Hastelloy X LPBF part on a Velo3D Sapphire. Reconstruction for issue 430 from Velo3D's case-study photos (S2,
copyrighted, cited only), scaled from the 315 mm Sapphire build plate under the parts. Run through the wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "This 3D Printed Turbine Replaced 61 Parts With 1: Here Is What That Means", "Additive Manufacturing Media",
           "", "https://additivemanufacturing.media/articles/one-3d-printed-turbine-replaced-61-parts-with-1-here-is-what-that-means",
           "copyrighted, cited only", "61 parts to 1; cross-section photo credited to Velo3D"),
    Source("S2", "Sierra Turbines VELO3D case study", "Velo3D (hosted by GoEngineer)", "2020",
           "https://cdn.goengineer.com/Sierra%20Turbines_VELO3D%20Case%20Study%20final.pdf", "copyrighted, cited only",
           "p.1 photo: two printed combustors on the Sapphire build plate; p.2 cutaway photo (liner with dilution "
           "holes, vane ring, lattice, central tunnel); p.4 photo of the front face (vane ring, hub, rim holes, side "
           "boss); text: Hastelloy X, 61 parts consolidated, walls under 1 mm in places, hundreds of small holes, "
           "dozens of internal cooling channels, about 50 h to print, about 50 % lighter"),
    Source("S3", "Sapphire metal AM system specifications", "Velo3D", "2020",
           "https://web.archive.org/web/20251213123912/https://velo3d.com/case_studies/sierra-turbines-drives-innovation-for-microturbines/",
           "copyrighted, cited only", "Sapphire build volume 315 mm diameter x 400 mm (machine spec, used for scale)"),
]
PLATE = 315.0
MMPX = PLATE / 765  # S2 p.1 photo, plate 765 px across in an 800 px copy
d = {
    "plate_ref": Dim(PLATE, "S3: Sapphire build plate diameter (the plate under the parts in S2 p.1)", "+-0"),
    "od": Dim(round(235 * MMPX), "S2 p.1, rear combustor 235 px across at about the plate's mid depth", "+-20 %"),
    "length": Dim(112.0, "S2 p.1, about 1.15 x the OD (top seen at a slight angle)", "+-20 %"),
    "casing_wall": Dim(2.0, "est.", "+-0.7"),
    "liner_wall": Dim(1.0, "S2 text: some walls under 1 mm; est. 1.0", "+-0.3"),
    "liner_outer_r": Dim(32.2, "S2 p.2 and p.4: inner edge of the vane ring about 0.65 x the casing radius", "+-4"),
    "liner_inner_r": Dim(16.2, "S2 p.2, inner liner wall about 0.33 x the casing radius", "+-3"),
    "tunnel_r": Dim(9.5, "S2 p.4, central bore about 0.2 x OD", "+-2"),
    "vane_count": Dim(24, "S2 p.4, about 16 vanes visible on two-thirds of the ring", "+-3", unit="count"),
    "vane_chord": Dim(13.0, "est. from S2 p.2", "+-4"),
    "vane_tmax": Dim(1.2, "est.: 'thin air foils' (S2)", "+-0.4"),
    "vane_te": Dim(0.5, "est.", "+-0.2"),
    "vane_turn": Dim(55.0, "est.: deswirl from the compressor", "+-15 deg", unit="deg"),
    "dome_holes": Dim(16, "plausible (S2 shows a lattice-like dome at the back)", "unknown", unit="count"),
    "dilution_outer": Dim(16, "S2 p.2, a row of round holes per row on the outer liner (est. count)", "+-4", unit="count"),
    "dilution_dia": Dim(4.0, "S2 p.2, holes about 0.04 x OD", "+-1.5"),
    "rim_holes": Dim(16, "S2 p.4, small holes round the front rim", "+-4", unit="count"),
    "rim_hole_dia": Dim(2.2, "S2 p.4", "+-0.8"),
    "side_boss": Dim(10.0, "S2 p.4, boss with a port on the casing side (fuel or igniter)", "+-3"),
}
R = d["od"].value / 2
H = d["length"].value
tc, tl = d["casing_wall"].value, d["liner_wall"].value
ro, ri, rt = d["liner_outer_r"].value, d["liner_inner_r"].value, d["tunnel_r"].value


def revolve_z(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


# barrel casing with a closed back and a thickened front rim
outer = [(rt + 1.5, 0), (R - 3.0, 0), (R, 10.0), (R, H - 12.0), (R - 2.5, H)]
inner = [(R - 2.5 - tc, H), (R - tc, H - 12.0), (R - tc, 10.0), (R - 3.0 - tc * 0.7, tc), (rt + 1.5, tc)]
body = revolve_z(outer + inner)
body = body.union(revolve_z([(R - 2.5 - tc - 2.5, H - 6.0), (R - tc - 0.5, H - 6.0), (R - 2.6, H),
                             (R - 2.5 - tc - 2.5, H)]))
for k in range(int(d["rim_holes"].value)):
    a = 2 * math.pi * k / d["rim_holes"].value
    rr = R - 2.5 - tc - 1.0
    body = body.cut(cq.Workplane("XY").workplane(offset=H - 5.5).center(rr * math.cos(a), rr * math.sin(a))
                    .circle(d["rim_hole_dia"].value / 2).extrude(6))
# central shaft tunnel from the back wall
body = body.union(revolve_z([(rt, 0), (rt + 1.5, 0), (rt + 1.5, H - 16.0), (rt, H - 16.0)]))
# annular reverse-flow liner: outer and inner walls, back dome, front hub disc with boss
z_d, z_f = 12.0, H - 8.0
body = body.union(revolve_z([(ro - tl, z_d), (ro, z_d), (ro, z_f + 4.0), (ro - tl, z_f + 4.0)]))
body = body.union(revolve_z([(ri - tl, z_d), (ri, z_d), (ri, H - 16.0), (ri - tl, H - 16.0)]))
body = body.union(revolve_z([(ri - tl, z_d - 2.0), (ro, z_d - 2.0), (ro, z_d), (ri - tl, z_d)]))
body = body.union(revolve_z([(rt, z_f), (ro, z_f), (ro, z_f + 4.0), (rt + 4.5, z_f + 4.0), (rt + 4.5, H + 1.0),
                             (rt, H + 1.0)]))
# dome holes (primary air), dilution holes in the liner walls
for k in range(int(d["dome_holes"].value)):
    a = 2 * math.pi * (k + 0.5) / d["dome_holes"].value
    rr = (ri + ro) / 2
    body = body.cut(cq.Workplane("XY").workplane(offset=z_d - 3).center(rr * math.cos(a), rr * math.sin(a))
                    .circle(1.5).extrude(4))
for z, n_, dia in ((48.0, int(d["dilution_outer"].value), d["dilution_dia"].value),
                   (68.0, int(d["dilution_outer"].value), d["dilution_dia"].value)):
    for k in range(n_):
        hole = (cq.Workplane("YZ").workplane(offset=ro - tl - 1).center(0, z).circle(dia / 2).extrude(tl + 2)
                .rotate((0, 0, 0), (0, 0, 1), 360.0 / n_ * (k + 0.5 * (z > 60))))
        body = body.cut(hole)
for k in range(12):
    hole = (cq.Workplane("YZ").workplane(offset=ri - tl - 1).center(0, 58.0).circle(1.5).extrude(tl + 2)
            .rotate((0, 0, 0), (0, 0, 1), 30.0 * k))
    body = body.cut(hole)
# side boss with a port into the casing annulus
boss = cq.Workplane("YZ").workplane(offset=R - 2.0).center(0, 40.0).circle(d["side_boss"].value / 2).extrude(5.0)
body = body.union(boss).cut(cq.Workplane("YZ").workplane(offset=R - tc - 1).center(0, 40.0).circle(2.5).extrude(9))
# deswirl vane ring at the front, between the liner's outer wall and the casing
c = d["vane_chord"].value
th = math.radians(d["vane_turn"].value)
Rc = c / (2 * math.sin(th / 2))
z_le = H - 1.0
r0v, r1v = ro - 0.5, R - tc + 0.6


def naca_t(s, tmax, te):
    y = 5 * tmax * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4)
    return y + 0.5 * te * s


up, lo = [], []
u0 = Rc * (1 - math.cos(th)) / 2
for i in range(11):
    s = (i / 10) ** 1.6
    ph = th * (1 - s)  # inflow swirled at the turning angle, outflow axial
    u = Rc * (math.cos(ph) - math.cos(th)) - u0
    v = z_le - Rc * (math.sin(th) - math.sin(ph))
    nu, nv = math.cos(ph), math.sin(ph)
    t_ = naca_t(s, d["vane_tmax"].value, d["vane_te"].value)
    up.append((u + nu * t_, v + nv * t_))
    lo.append((u - nu * t_, v - nv * t_))
pl = cq.Plane(origin=(r0v, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))
vane = (cq.Workplane(pl).moveTo(*up[0]).spline(up[1:], includeCurrent=True).lineTo(*lo[-1])
        .spline(lo[::-1][1:], includeCurrent=True).close().extrude(r1v - r0v))
# trim the vane tips to end inside the casing wall, which tapers toward the front
vane = vane.intersect(revolve_z([(0, H - 14.0), (R - 0.5, H - 14.0), (R - 0.5, H - 12.0), (R - 3.0, H), (0, H)]))
for k in range(int(d["vane_count"].value)):
    body = body.union(vane.rotate((0, 0, 0), (0, 0, 1), 360.0 / d["vane_count"].value * k))

part = Part(
    slug="sierra-turbines-unicore-combustor",
    name="Sierra Turbines unicore (Aurelius Mk1 combustor core), 61 parts in one, Hastelloy X on a Velo3D Sapphire",
    catalog_id="sierra-turbines-unicore-combustor",
    material="Hastelloy X",
    process="LPBF (Velo3D Sapphire, support-free)",
    grade="C",
    grade_reason="outside size scaled from the 315 mm Sapphire build plate in Velo3D's photo (S2 p.1, +-20 %); "
                 "layout (barrel casing, front vane ring, annular liner with dilution holes, central tunnel) from "
                 "the cutaway and front-face photos (S2 p.2, p.4); internal sizes and counts are estimates; the "
                 "lattice and cooling channels are not drawn.",
    sources=S,
    dims=d,
    plausible=["the flow path read from the photos: compressor air through the front deswirl vanes, back along "
               "the casing, into the liner through the dome and dilution holes, hot gas forward to a turbine at "
               "the front center", "the perforated back dome standing in for the 'smooth lattice' (S2 p.2)",
               "vane profile and count, dilution-hole rows and counts, side boss function",
               "the dozens of internal cooling channels S2 mentions (not drawn)"],
    pins_down=["about 97 mm across and 112 mm long (S2 p.1 against the 315 mm Sapphire plate, +-20 %)",
               "one part: barrel casing, vane ring between hub and casing, annular liner with rows of round holes, "
               "central tunnel, rim holes, side boss (S2 photos)", "Hastelloy X; walls under 1 mm in places; "
               "61 parts consolidated; about 50 h to print (S2)"],
    still_guessed=["internal radii and wall thicknesses", "the lattice geometry (nTopology, spatially varying)",
                   "fuel injection features", "the castellated ring at the back seen in S2 p.1"],
    min_wall=d["vane_te"].value,
    min_hole=d["rim_hole_dia"].value,
    section_axis="y",
    section_at=0.7,
    view=(1.0, -1.1, 0.9),
    role="Combustor core of Sierra Turbines' 20 kW-class Aurelius microturbine (for UAV propulsion, range extenders "
         "and APUs): casing, compressor deswirl vanes, annular combustor liner and shaft tunnel consolidated from "
         "61 parts into one Hastelloy X print, aimed at a 40x longer time between overhaul than small turbines' "
         "usual 40-50 h (S1, S2).",
    method="""
1. Scale: S2 p.1 shows two printed cores on a Sapphire build plate, 315 mm across (S3) and 765 px wide in an
   800 px copy. The rear core, about mid-depth on the plate, is 235 px across: about 97 mm (+-20 %); its length
   is about 1.15 x that.
2. Layout from S2 p.2 (cutaway) and p.4 (front face): barrel casing; ring of about 24 thin vanes between the hub
   (0.65 x the casing radius) and the casing; annular liner with rows of round holes; central tunnel (0.2 x OD);
   small holes round the rim; a side boss.
3. Liner radii, wall thicknesses (1.0 mm liner, S2: some walls under 1 mm), hole counts and the deswirl vane
   profile (13 mm chord, 55 deg turning) are estimates.
""",
    section_suggestion="the front vane ring with the hub disc (97 mm across, 12 mm tall) needs a 0.36x print on the D40 plate; full size, a 6-vane, 11 mm-tall sector on the T3 plate",
    print_note="""
At 97 x 112 mm the core is far beyond FT-1 whole. Full size, an 11 mm-tall slice of the front vane ring
(six vanes with hub and casing walls) fits the T3 plate and tests the thin (0.5-1.2 mm) airfoils that S2 says
broke on other printers. A full-size 11 mm ring of the liner with one row of dilution holes (64 mm across) is too
wide for the D40 plate; a 90 deg arc of it fits the T3 plate. Hastelloy X is the real alloy.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
