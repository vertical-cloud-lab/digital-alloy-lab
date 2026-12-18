"""University of Wisconsin-Madison 30 kW internally cooled sCO2 turbine wheel, metal AM in Haynes 282 (process proprietary).
Reconstruction for issue 578 (grade D): the paper (S1, via the Edison answer) gives the 30 kW class, the Haynes 282 wheel, the
800 C and 11 MPa design point and the test-loop results; the geometry is proprietary, so a typical small radial-inflow wheel
with plausible internal cooling passages is drawn. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Experimental validation of a high-temperature test facility for future additive manufactured supercritical CO2 turbomachinery",
           "ASME J. Eng. Gas Turbines Power (as cited by the Edison answer)", "2025", "https://doi.org/10.1115/1.4069021",
           "copyrighted, cited only",
           "30 kW internally cooled sCO2 turbine of Haynes 282 made by metal AM (process proprietary) for the middle expansion stage of a recompression Brayton cycle; design point 800 C and 11 MPa; the test facility was validated to 700 C, 9 MPa and 0.40 kg/s with an orifice; turbine test pending; geometry proprietary"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "power_kw": Dim(30.0, "S1 (stated class)", "0", unit="kW"),
    "tip_dia": Dim(72.0, "est.: a typical small radial-inflow wheel at 30 kW (S1 is proprietary)", "+-30 %"),
    "height": Dim(42.0, "est.", "+-30 %"),
    "blades": Dim(13, "est.", "+-3", unit="count"),
    "blade_t": Dim(1.6, "est.", "+-0.5"),
    "inlet_b": Dim(5.0, "est.: inlet blade height", "+-2"),
    "bore": Dim(11.0, "est.: shaft bore", "+-3"),
    "cool_radial": Dim(12, "plausible: radial cooling holes from the bore", "+-4", unit="count"),
    "cool_dia": Dim(1.0, "plausible", "+-0.4"),
    "design_c": Dim(800.0, "S1 (stated design point)", "0", unit="C"),
    "design_mpa": Dim(11.0, "S1 (stated design point)", "0", unit="MPa"),
}
V = cq.Vector
NB, tb, rbore = int(d["blades"].value), d["blade_t"].value, d["bore"].value / 2
nc, dcl = int(d["cool_radial"].value), d["cool_dia"].value
sc = d["tip_dia"].value / 72.0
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

part = Part(
    slug="uw-madison-30kw-am-sco2-turbine",
    name="UW-Madison 30 kW internally cooled sCO2 turbine wheel (Haynes 282, metal AM), plausible radial-inflow reconstruction",
    catalog_id="uw-madison-30kw-am-sco2-turbine",
    material="Haynes 282",
    process="metal AM (process proprietary)",
    grade="D",
    grade_reason="S1 states the 30 kW class, the Haynes 282 AM wheel, internal cooling, and the 800 C and 11 MPa design point; the geometry is proprietary and no dimension was read. A typical 72 mm radial-inflow wheel with 13 blades and plausible internal cooling passages is drawn.",
    sources=S,
    dims=d,
    plausible=["72 mm tip diameter, 42 mm tall, 13 constant-thickness blades (the real blades are 3D-twisted)", "an unshrouded blade ring trimmed to a meridional envelope", "a 3.6 x 3 mm annular cavity in the disc at 48 mm diameter, fed by twelve 1 mm radial holes from the bore, with twelve blind 1 mm holes up toward the blade roots", "11 mm bore"],
    pins_down=["internally cooled 30 kW sCO2 turbine wheel in Haynes 282 for the middle expansion stage of a recompression Brayton cycle (S1)", "design point 800 C and 11 MPa; test loop validated to 700 C, 9 MPa, 0.40 kg/s with an orifice; turbine test pending (S1)"],
    still_guessed=["every dimension", "blade shape", "the cooling-passage layout", "manufacturing process"],
    min_wall=2.0,
    min_hole=dcl,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.1, 0.9),
    role="Middle expansion stage of a recompression sCO2 Brayton cycle test loop: an internally cooled 30 kW radial turbine meant to run at about 800 C and 11 MPa (S1).",
    method="""
1. S1 gives the 30 kW class, alloy, design point and loop validation; the wheel's geometry is proprietary.
2. A 72 mm radial-inflow wheel: a revolved hub with a bore, 13 backward-swept 1.6 mm blades trimmed to a meridional
   envelope that turns the flow from radial to axial.
3. Plausible cooling: a 3.6 x 3 mm annular cavity in the disc fed by twelve radial 1 mm holes from the bore, with twelve blind holes
   toward the blade roots.
""",
    section_suggestion="a 35.8 mm circle, 15 mm tall, cut from the wheel through the ring cavity and two blades, full size on D40",
    print_note="""
The wheel (72 mm, 42 mm tall) does not fit FT-1 whole: print at 0.36x on D40 or cut a full-size 15 mm slab through the disc
with the cooling ring. 1 mm cooling holes sit near FT-1's powder-clearing threshold; Haynes 282 is not an FT-1 alloy.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
