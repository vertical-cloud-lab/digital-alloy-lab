"""University of Wisconsin-Madison 30 kW internally cooled sCO2 turbine wheel, metal AM in Haynes 282 (designed and built by
an industry partner, RTX's research center; geometry proprietary). Reconstruction for issue 578 (grade D): the wheel
diameter (53.594 mm), the seal and generator diameters and the clearances are stated in a 2026 paper (S3), the speed and
design point in S1 and S4, and a patent under the same DOE award (S5) shows a radial-inflow rotor with hollow, internally
cooled blades (eight as drawn). The blade shape and cooling passages are plausible: a typical radial-inflow wheel is
drawn at a 72 mm reference size and scaled to the stated diameter. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Experimental validation of a high-temperature test facility for future additive manufactured supercritical "
           "CO2 turbine testing", "ASME J. Eng. Gas Turbines Power 147(11) (accepted manuscript OSTI 3107265)", "2025",
           "https://doi.org/10.1115/1.4069021", "copyrighted, cited only",
           "30 kW internally cooled sCO2 turbine of Haynes 282 made by metal AM for the middle of three expansion stages; "
           "design point 800 C and 11 MPa, 80,000 rpm; the test facility was validated to 700 C, 9 MPa and 0.40 kg/s with "
           "an orifice standing in for the turbine"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
    Source("S3", "Scaling considerations for supercritical carbon dioxide cycles including turbomachinery loss models",
           "Applied Thermal Engineering 295, 130646 (accepted manuscript OSTI 3030710)", "2026",
           "https://doi.org/10.1016/j.applthermaleng.2026.130646", "copyrighted, cited only",
           "Table 1, the baseline turbine (the one installed in S1's facility): wheel diameter 53.594 mm with 0.508 mm "
           "radial and 0.762 mm axial clearance; labyrinth seal 13.462 mm (8 teeth, 1.69 mm pitch, 0.25 mm thick); "
           "generator rotor 42.600 mm with a 1.2 mm gap"),
    Source("S4", "Design of a high-temperature test facility for an additive manufactured supercritical carbon dioxide "
           "turbine (paper 104)", "8th International sCO2 Power Cycles Symposium", "2024",
           "https://sco2symposium.com/proceedings2024/104-paper.pdf", "copyrighted, cited only",
           "the turbine-generator was designed and built by an industry partner (RTX's research center) and is "
           "proprietary; 800 C, 11 MPa in, 8 MPa out, 0.43 kg/s; blade cooling flow 0.05 kg/s of CO2 at 500 C"),
    Source("S5", "Additively manufactured radial turbine rotor with cooling manifolds (US 11,680,487 B2)",
           "Hamilton Sundstrand Corporation (RTX); government interest under DOE award DE-EE0009138, this project's award",
           "2023-06-20", "https://patents.google.com/patent/US11680487B2", "US patent, cited only",
           "radial-inflow rotor (hub, swept blades, conical nose) with impingement holes in the back face feeding internal "
           "manifolds and a manifold inside each blade that exits through trailing-edge jets; eight blades as drawn; "
           "schematic, no dimensions"),
]
K = 53.594 / 72.0  # the wheel is drawn at a 72 mm reference size and scaled to the stated diameter
d = {
    "power_kw": Dim(30.0, "S1 (stated class)", "0", unit="kW"),
    "tip_dia": Dim(53.594, "S3 Table 1 (stated: turbomachine wheel diameter, 2.110 in)", "+-0.05"),
    "speed": Dim(80000, "S1, S4 (stated design speed; tip speed about 225 m/s, derived)", "0", unit="rpm"),
    "seal_od": Dim(13.462, "S3 Table 1 (labyrinth seal behind the wheel; not modeled)", "0"),
    "gen_rotor": Dim(42.6, "S3 Table 1 (generator rotor; not modeled)", "0"),
    "clear_rad": Dim(0.508, "S3 Table 1 (radial clearance; the final report's 2 mil tip clearance conflicts)", "-"),
    "height": Dim(round(42.0 * K, 1), "est.: a typical radial-inflow wheel's height for its diameter", "+-30 %"),
    "blades": Dim(8, "S5 (eight blades as drawn in the patent; the count is not stated)", "+-3", unit="count"),
    "blade_t": Dim(round(1.6 * K, 2), "est. (S5's blades are hollow; drawn solid here)", "+-0.4"),
    "inlet_b": Dim(round(5.0 * K, 1), "est.: inlet blade height", "+-1.5"),
    "bore": Dim(round(11.0 * K, 1), "est.: shaft bore", "+-2"),
    "cool_radial": Dim(12, "plausible: radial cooling holes from the bore (S5 feeds its manifolds from the back face)", "+-4", unit="count"),
    "cool_dia": Dim(round(1.0 * K, 2), "plausible", "+-0.3"),
    "design_c": Dim(800.0, "S1, S4 (stated design point)", "0", unit="C"),
    "design_mpa": Dim(11.0, "S1, S4 (stated design point)", "0", unit="MPa"),
}
V = cq.Vector
NB, tb, rbore = int(d["blades"].value), 1.6, 11.0 / 2  # 72 mm reference sizes; the whole wheel is scaled by K at the end
nc, dcl = int(d["cool_radial"].value), 1.0
sc = 1.0
H = [(36, 9), (33, 10), (28, 13), (23, 19), (18, 28), (14, 36), (11, 42)]
Sh = [(36, 14), (33, 15.5), (28, 19.5), (24, 26), (21, 33), (19, 42)]
H = [(r * sc, z) for r, z in H]
Sh = [(r * sc, z) for r, z in Sh]
RT = 36 * sc


def rev(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


hub = rev([(rbore, 0), (RT - 1, 0), (RT, 1.5), (RT, 9)] + H[1:] + [(rbore, 42)])
env = rev([(r, z - 1.7) for r, z in H[:-1]] + [(r, z + 0.0) for r, z in Sh[::-1]])
rin, rout, wrap, n = RT - 0.3, 15.5 * sc, 52.0, 30
cl = []
for i in range(n + 1):
    s = i / n
    r = rin + (rout - rin) * s
    th = -math.radians(wrap * s ** 1.2)
    cl.append((r * math.cos(th), r * math.sin(th)))
L, R_ = [], []
for i, (x, y) in enumerate(cl):
    a, b = cl[min(i + 1, n)], cl[max(i - 1, 0)]
    tx, ty = a[0] - b[0], a[1] - b[1]
    m = math.hypot(tx, ty)
    nx, ny = -ty / m, tx / m
    L.append((x + nx * tb / 2, y + ny * tb / 2))
    R_.append((x - nx * tb / 2, y - ny * tb / 2))


def make_blade(k):
    a = 2 * math.pi * k / NB
    ca, sa = math.cos(a), math.sin(a)
    rot = lambda p: (p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca)
    Lk, Rk = [rot(p) for p in L], [rot(p) for p in R_]
    return (cq.Workplane("XY").moveTo(*Lk[0]).spline(Lk[1:], includeCurrent=True).lineTo(*Rk[-1])
            .spline(Rk[::-1][1:], includeCurrent=True).close().extrude(50).intersect(env))


# all blades in one fuse (no clean): with the cooling cuts below, this is the order that stays a valid solid
body = cq.Workplane().add(hub.val().fuse(*[make_blade(k).val() for k in range(NB)]))
# internal cooling: 12 radial holes from the bore to a ring cavity in the disc, and 12 blind holes up toward the blade roots
rc, zc = 24.0 * sc, 4.5
# the ring cavity is a 3.6 x 3 mm annular slot: the earlier revolved round ring was not a valid solid and its cut removed
# nothing, and a torus cut failed where the holes meet it
cool = [cq.Workplane("XY").workplane(offset=zc - 1.5).circle(rc + 1.8).circle(rc - 1.8).extrude(3.0).val()]
for k in range(nc):
    a = 2 * math.pi * k / nc
    cool.append(cq.Solid.makeCylinder(dcl / 2, rc - rbore + 1.0, V((rbore - 0.5) * math.cos(a), (rbore - 0.5) * math.sin(a), zc), V(math.cos(a), math.sin(a), 0)))
    a2 = a + math.pi / nc
    cool.append(cq.Solid.makeCylinder(dcl / 2, 7.0, V(rc * math.cos(a2), rc * math.sin(a2), zc)))
for t in cool:  # one at a time: a fused cooling tool came out invalid (CadQuery 2.8), and so did the part cut by it
    body = body.cut(cq.Workplane().add(t))
body = cq.Workplane().add(body.val().scale(K))

part = Part(
    slug="uw-madison-30kw-am-sco2-turbine",
    name="UW-Madison 30 kW internally cooled sCO2 turbine wheel (Haynes 282, metal AM), 53.6 mm, plausible radial-inflow shape",
    catalog_id="uw-madison-30kw-am-sco2-turbine",
    material="Haynes 282",
    process="metal AM (process proprietary)",
    grade="D",
    grade_reason="S3 states the wheel diameter (53.594 mm) and S1 and S4 the speed, power and design point, but the "
                 "geometry was designed by an industry partner and is proprietary (S4); no drawing or photo of the wheel "
                 "is public. A patent under the same DOE award (S5) shows the type: a radial-inflow rotor with hollow, "
                 "internally cooled blades. The blades, hub and cooling passages here are plausible, drawn at a 72 mm "
                 "reference and scaled to the stated diameter.",
    sources=S,
    dims=d,
    plausible=["31 mm tall, 8 constant-thickness blades (the real blades are 3D-twisted and hollow, S5)",
               "an unshrouded blade ring trimmed to a meridional envelope", "a 2.7 x 2.2 mm annular cavity in the disc at "
               "36 mm diameter, fed by twelve 0.74 mm radial holes from the bore, with twelve blind holes up toward the "
               "blade roots (S5 feeds its manifolds from impingement holes in the back face instead)", "8.2 mm bore"],
    pins_down=["wheel diameter 53.594 mm, 0.508 mm radial and 0.762 mm axial clearance (S3)",
               "internally cooled 30 kW sCO2 turbine wheel in Haynes 282 for the middle of three expansion stages, 80,000 "
               "rpm (S1)", "design point 800 C, 11 MPa in and 8 MPa out, 0.43 kg/s, with 0.05 kg/s of 500 C CO2 for blade "
               "cooling (S4)", "radial-inflow rotor with hollow blades, cooling manifolds and trailing-edge jets in a patent "
               "under the same DOE award (S5)"],
    still_guessed=["every dimension except the diameter", "blade count and shape", "the cooling-passage layout",
                   "manufacturing process"],
    min_wall=round(2.0 * K, 1),
    min_hole=round(dcl * K, 2),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.1, 0.9),
    role="Middle expansion stage of a recompression sCO2 Brayton cycle test loop: an internally cooled 30 kW radial "
         "turbine meant to run at about 800 C and 11 MPa and 80,000 rpm (S1, S4).",
    method="""
1. S3's Table 1 gives the baseline turbine of S1's facility a 53.594 mm wheel; S1 and S4 give the 30 kW class, the
   Haynes 282 AM wheel, the design point and 80,000 rpm; S4 says the turbine-generator is an industry partner's
   proprietary design.
2. A typical radial-inflow wheel is drawn at a 72 mm reference: a revolved hub with a bore and backward-swept blades
   trimmed to a meridional envelope that turns the flow from radial to axial, with eight blades as in S5's drawing.
3. Plausible cooling: an annular cavity in the disc fed by twelve radial holes from the bore, with twelve blind holes
   toward the blade roots. The whole wheel is then scaled by 0.744 to the stated 53.594 mm.
""",
    section_suggestion="the whole wheel at about 0.48x on D40, or a full-size 15 mm slab of the disc with the cooling "
                       "cavity on D40",
    print_note="""
The wheel (53.6 mm, 31 mm tall) does not fit FT-1 whole: print at about 0.48x on D40, or a full-size 15 mm slab of the
disc with the cooling cavity. Its 0.74 mm cooling holes are below FT-1's expected powder-clearing size; Haynes 282 is not
an FT-1 alloy.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
