"""Baker Hughes topology-optimized closed centrifugal-compressor impeller (IN718, LPBF on an EOS M400), about 30% lighter
than the reference impeller (Meli et al., IEEE Access 2020, CC BY). Reconstruction for issue 578 (grade D): S1 gives the
method, the machine, the alloy, the mass saving and the 45 deg build recommendation, but no overall dimensions were
read; a 250 mm closed impeller is a typical size for the class. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "A general framework for designing 3D impellers using topology optimization and additive manufacturing (Meli, Furferi, Rindi, Ridolfi, Volpe, Buonamici)",
           "IEEE Access 8:60259-60269", "2020", "https://doi.org/10.1109/ACCESS.2020.2982841", "CC BY 4.0",
           "static and modal topology optimization of a closed centrifugal-compressor impeller, printed in IN718 on an EOS M400 (DMLS); about 30% lighter than the reference impeller; recommended build orientation about 45 deg to horizontal; optimized geometry in Fig. 10, printed prototype in Fig. 11, results in Tables 6-7; read through search summaries and the Edison answer, not the full text"),
    Source("S2", "Edison literature search: oil and gas", "this repository, edison/oil-gas/answer.md", "2026-12-17",
           "edison/oil-gas/answer.md", "search summary (ours)", "summary"),
]
d = {
    "od": Dim(250.0, "est.: typical process-gas compressor stage (S1's size not read)", "+-40 %"),
    "blades": Dim(10, "est.: not read from S1", "+-4", unit="count"),
    "b2": Dim(14.0, "est.: exit passage width", "+-5"),
    "eye_dia": Dim(132.0, "est.", "+-25"),
    "height": Dim(95.0, "est.", "+-20"),
    "bore": Dim(44.0, "est.", "+-10"),
    "blade_t": Dim(3.5, "est.", "+-1"),
    "shroud_t": Dim(4.0, "est.", "+-1.5"),
    "hub_pockets": Dim(8, "plausible: stands in for the topology-optimized hub lightening (S1 Fig. 10 is organic)", "+-4", unit="count"),
    "pocket_depth": Dim(10.0, "plausible: leaves a 10 mm hub skin under the gas path", "+-4"),
    "mass_saving": Dim(30.0, "S1 (stated, vs the reference impeller)", "+-5", unit="%"),
}
V = cq.Vector
RO = d["od"].value / 2
NB, tb, ts = int(d["blades"].value), d["blade_t"].value, d["shroud_t"].value
rbore = d["bore"].value / 2
sc = RO / 125.0
hub = [(125, 22), (110, 23.5), (90, 29), (70, 40), (52, 57), (40, 72), (30, 84)]
shr = [(125, 36), (110, 38), (95, 46), (80, 60), (70, 75), (66, 92)]
shr_out = [(125, 36 + ts), (112, 38 + ts), (98, 46 + ts), (84, 60 + ts), (74, 75 + ts), (70, 92 + 3)]
hub = [(r * sc, z) for r, z in hub]
shr = [(r * sc, z) for r, z in shr]
shr_out = [(r * sc, z) for r, z in shr_out]


def rev(pts, ang=360):
    return cq.Workplane("XZ").polyline(pts).close().revolve(ang, (0, 0, 0), (0, 1, 0))


def spl(pts, ang=360):  # smooth region: spline along the contour, straight closing edges
    return rev(pts, ang)


hubsol = rev([(rbore, 0), (hub[0][0], 0)] + hub + [(rbore, hub[-1][1])])
shrsol = rev(shr + shr_out[::-1])
# topology-optimized hub stand-in: sector pockets from the back face under the gas path
npk = int(d["hub_pockets"].value)
depth = d["pocket_depth"].value
pk_r0, pk_r1 = 48 * sc, 118 * sc


def hz(r):
    for (r0, z0), (r1, z1) in zip(hub[::-1], hub[::-1][1:]):
        if r0 <= r <= r1:
            return z0 + (z1 - z0) * (r - r0) / (r1 - r0)
    return hub[0][1]


rs = [pk_r0 + (pk_r1 - pk_r0) * i / 12 for i in range(13)]
pocket_pts = [(pk_r0, -1), (pk_r1, -1)] + [(r, max(hz(r) - depth, 3.0)) for r in rs[::-1]]
sector = 0.5 * 360.0 / npk
pocket_ring = rev(pocket_pts)
pockets = []
for k in range(npk):
    a0 = math.radians(360.0 * k / npk - 0.25 * 360.0 / npk)
    a1 = a0 + math.radians(sector)
    big = 2 * RO
    wedge = cq.Workplane("XY").polyline([(0, 0), (big * math.cos(a0), big * math.sin(a0)), (big * math.cos((a0 + a1) / 2), big * math.sin((a0 + a1) / 2)) if False else (big * math.cos(a1), big * math.sin(a1))]).close().extrude(200).translate((0, 0, -50))
    pockets.append(pocket_ring.intersect(wedge).val())
hubsol = hubsol.cut(cq.Workplane().add(cq.Compound.makeCompound(pockets)))
body = hubsol.union(shrsol)
# blades: backward-swept, trimmed to the gas path
env = rev([(r, z - 1.7) for r, z in hub[:-2]] + [(r, z + 1.3) for r, z in shr[::-1]])
rin, wrap = 71.3 * sc, 58.0
cl = []
n = 36
for i in range(n + 1):
    s = i / n
    r = rin + (RO - 0.6 - rin) * s
    th = -math.radians(wrap * s ** 1.1)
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
            .spline(Rk[::-1][1:], includeCurrent=True).close().extrude(110).intersect(env))


for k in range(NB):
    body = body.union(make_blade(k))
# the bore is already part of the hub's revolved profile (a separate bore cut shares its faces and crashed OCC)

part = Part(
    slug="baker-hughes-am-centrifugal-compressor-impeller",
    name="Baker Hughes topology-optimized closed centrifugal-compressor impeller (IN718, LPBF, EOS M400)",
    catalog_id="baker-hughes-am-centrifugal-compressor-impeller",
    material="IN718",
    process="LPBF (DMLS, EOS M400)",
    grade="D",
    grade_reason="S1 (Meli et al., open access) gives the method, the alloy, the machine, the 30% mass saving and the 45 deg build orientation, but no overall size, blade data or dimension was read from it; the closed-impeller form (250 mm, 10 backward-swept blades, hub pockets for the topology-optimized hub) is a typical shape for the class.",
    sources=S,
    dims=d,
    plausible=["250 mm outside diameter, 95 mm tall, 44 mm plain bore", "ten constant-thickness backward-swept blades between hub and shroud (the real blade is 3D-twisted)", "eight sector pockets in the hub back face standing in for the organic topology-optimized hub of S1 Fig. 10", "4 mm shroud, 14 mm exit passage"],
    pins_down=["closed 3D centrifugal-compressor impeller with a topology-optimized hub, printed in IN718 on an EOS M400 (S1)", "about 30% lighter than the reference impeller (S1)", "recommended build orientation about 45 deg to horizontal (S1)"],
    still_guessed=["every dimension", "blade count, shape and twist", "the topology-optimized hub's shape", "heat-treatment and finishing route (HIP and annealing only discussed as typical)"],
    min_wall=min(tb, ts),
    min_hole=round(d["b2"].value, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.1, 0.9),
    role="Rotating impeller of a process-gas centrifugal compressor stage: the topology-optimized hub cut the mass by about 30% and the rotor-dynamic response was checked by modal analysis (S1).",
    method="""
1. S1 reports the method (static and modal topology optimization), IN718 on an EOS M400, a mass saving near 30% and a
   recommended build angle of about 45 deg; no dimensions.
2. A typical 250 mm closed impeller is drawn: revolved hub and 4 mm shroud around a gas path, ten backward-swept
   blades of constant 3.5 mm thickness trimmed to the path, and a plain bore.
3. Eight sector pockets are cut from the back face under the gas path as a stand-in for the organic optimized hub.
""",
    section_suggestion="a 35.8 mm circle, 15 mm tall, cut from the rim through hub, two blades and the shroud, full size on D40",
    print_note="""
The impeller (about 250 mm) is far beyond FT-1. A full-size sector at the rim with two blades fits the D40 circle (the exit
passage is 14 mm tall, just under D40's 15 mm build height). S1 recommends printing at about 45 deg to the horizontal to
support the shroud; print the section with the back face down. IN718 is a nickel alloy outside FT-1's first alloys.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.08, angtol=0.2)
