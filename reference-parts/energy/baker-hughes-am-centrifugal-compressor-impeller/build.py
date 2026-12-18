"""Baker Hughes topology-optimized closed 3D centrifugal-compressor impeller (IN718, LPBF on an EOS M400), about 30%
lighter than the reference impeller (Meli et al., IEEE Access 2020, CC BY 4.0; authors from the University of Florence and
Baker Hughes' Nuovo Pignone). Reconstruction for issue 578 (grade C): S1's Table 2 states the 390 mm outside diameter and
15 vanes, its text the 15,120 rpm design speed and the 0.16 flow coefficient, and its Fig. 7 (the baseline model, seen
from the eye) gives the eye, eye seal, hub nose and bore scaled from the 390 mm. The axial profile and blade shape are
plausible for that flow coefficient, and back-face blind holes stand in for the optimized hub. Run through the build wrapper only.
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
           "read in full (the University of Florence repository copy, flore.unifi.it): Table 2, the case-study impeller: flow coefficient 0.16, Mach 1.00, external diameter 390 mm, 15 vanes; 15,120 rpm at full capacity; Fig. 6, a 3D impeller in a multistage barrel compressor; Fig. 7, the baseline model (measured); static and modal topology optimization cut the peak stress from 905 to 680 MPa and the displacement from 0.17 to 0.14 mm and moved modes 9-14 away from the 3,780 Hz vane-passing frequency, with mass down almost 30%; printed in IN718 on an EOS M400 (400 x 400 x 400 mm), disk at about 45 deg to the horizontal; Fig. 11, the printed prototype"),
    Source("S2", "Edison literature search: oil and gas", "this repository, edison/oil-gas/answer.md", "2026-12-17",
           "edison/oil-gas/answer.md", "search summary (ours)", "summary"),
]
d = {
    "od": Dim(390.0, "S1 Table 2: external diameter 390 mm (stated)", "+-0.5"),
    "blades": Dim(15, "S1 Table 2 and text: 15 vanes (stated)", "exact", unit="count"),
    "speed": Dim(15120, "S1: 15,120 rpm at full capacity (stated)", "exact", unit="rpm"),
    "flow_coefficient": Dim(0.16, "S1 Table 2 (stated)", "exact", unit="-"),
    "eye_dia": Dim(304.0, "S1 Fig. 7: the shroud eye is 342 px across against the 439 px outside diameter", "+-8"),
    "eye_seal_dia": Dim(317.0, "S1 Fig. 7: the grooved eye seal, 357 px", "+-8"),
    "nose_dia": Dim(152.0, "S1 Fig. 7: the hub nose, 171 px", "+-6"),
    "bore": Dim(140.0, "S1 Fig. 7: the bore at the nose, 157 px", "+-6"),
    "b2": Dim(31.0, "plausible: exit width about 0.08 of the diameter for a 0.16 flow coefficient", "+-6"),
    "height": Dim(126.0, "plausible: about a third of the diameter for a high-flow 3D impeller", "+-15"),
    "blade_t": Dim(4.0, "plausible", "+-1"),
    "shroud_t": Dim(5.0, "plausible", "+-1.5"),
    "hub_pockets": Dim(15, "plausible: blind holes per ring (two rings, 34 mm and 26 mm), standing in for the topology-optimized hub (S1 Fig. 10b)", "+-5", unit="count"),
    "pocket_skin": Dim(8.0, "plausible: hub skin left under the gas path", "+-3"),
    "mass_saving": Dim(30.0, "S1: overall mass reduced by almost 30% (stated)", "+-5", unit="%"),
}
V = cq.Vector
RO = d["od"].value / 2
NB, tb, ts = int(d["blades"].value), d["blade_t"].value, d["shroud_t"].value
rbore = d["bore"].value / 2
r_eye, r_seal, r_nose = d["eye_dia"].value / 2, d["eye_seal_dia"].value / 2, d["nose_dia"].value / 2
b2, Hh = d["b2"].value, d["height"].value
# meridional profile (r, z), back face at z = 0: hub gas-path surface from the exit to the nose, shroud from the exit to the eye
z_hub2 = 22.0
hub = [(RO, z_hub2), (175, 23.0), (150, 27.0), (125, 36.0), (105, 50.0), (92, 68.0), (82, 92.0), (r_nose, 116.0), (r_nose, Hh)]
z_eye = Hh - 8.0
shr = [(RO, z_hub2 + b2), (180, z_hub2 + b2 + 2.0), (166, z_hub2 + b2 + 9.0), (157, z_hub2 + b2 + 21.0), (r_eye + 0.5, z_hub2 + b2 + 36.0), (r_eye, z_eye)]
shr_out = [(RO, z_hub2 + b2 + ts), (181, z_hub2 + b2 + ts + 2.2), (167.5, z_hub2 + b2 + ts + 9.0), (r_seal + 1.5, z_hub2 + b2 + ts + 20.0),
           (r_seal, z_hub2 + b2 + ts + 30.0), (r_seal, z_eye)]


def rev(pts, ang=360):
    return cq.Workplane("XZ").polyline(pts).close().revolve(ang, (0, 0, 0), (0, 1, 0))


def spl(pts, ang=360):  # smooth region: spline along the contour, straight closing edges
    return rev(pts, ang)


hubsol = rev([(rbore, 0), (RO, 0)] + hub + [(rbore, Hh)])
shrsol = rev(shr + shr_out[::-1])
# labyrinth grooves on the eye seal (four, 1.5 mm wide and 1 mm deep, S1 Fig. 7 shows a grooved band)
grooves = [cq.Workplane("XY").workplane(offset=z_eye - 4.0 - 4.0 * k).circle(r_seal + 1.0).circle(r_seal - 1.0).extrude(1.5).val() for k in range(4)]
shrsol = shrsol.cut(cq.Workplane().add(cq.Compound.makeCompound(grooves)))
# topology-optimized hub stand-in: blind holes from the back face, leaving a skin under the gas path
npk = int(d["hub_pockets"].value)
skin = d["pocket_skin"].value


def hz(r):
    pts = hub[:-1][::-1]
    for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
        if r0 <= r <= r1:
            return z0 + (z1 - z0) * (r - r0) / (r1 - r0)
    return hub[0][1]


# two rings of blind holes from the back face, one hole per passage in each ring, each as deep as the hub allows
# under the gas path at its outer edge less the skin (sector pockets made by partial revolves broke the booleans here)
holes = []
for rc_, dia_, ph in ((112.0, 34.0, 0.0), (158.0, 26.0, 0.5)):
    depth = hz(rc_ + dia_ / 2) - skin
    for k in range(npk):
        a = math.radians(360.0 * (k + ph) / npk)
        holes.append(cq.Solid.makeCylinder(dia_ / 2, depth + 1.0, V(rc_ * math.cos(a), rc_ * math.sin(a), -1.0)))
pockets = holes
hub_solid = hubsol
hubsol = hubsol.cut(cq.Workplane().add(cq.Compound.makeCompound(pockets)))
body = hubsol.union(shrsol)
# blades: backward-swept, constant thickness, trimmed to the gas path (the real vanes are 3D-twisted into the eye)
env = rev([(r, z - 1.7) for r, z in hub[:-2]] + [(r, z + 1.3) for r, z in shr[::-1]])
rin, wrap = r_nose + 4.0, 62.0
cl = []
n = 40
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
    rot = lambda p: (p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca)  # noqa: E731
    Lk, Rk = [rot(p) for p in L], [rot(p) for p in R_]
    return (cq.Workplane("XY").moveTo(*Lk[0]).spline(Lk[1:], includeCurrent=True).lineTo(*Rk[-1])
            .spline(Rk[::-1][1:], includeCurrent=True).close().extrude(Hh + 10).intersect(env))


blades = [make_blade(k).val() for k in range(NB)]
body = body.union(cq.Workplane().add(cq.Compound.makeCompound(blades)))
solid_ref = hub_solid.union(shrsol).union(cq.Workplane().add(cq.Compound.makeCompound(blades)))
saving = 1.0 - body.val().Volume() / solid_ref.val().Volume()
print(f"mass saving from the blind holes = {100 * saving:.1f}%")
# the bore is already part of the hub's revolved profile (a separate bore cut shares its faces and crashed OCC)

part = Part(
    slug="baker-hughes-am-centrifugal-compressor-impeller",
    name="Baker Hughes topology-optimized closed 3D centrifugal-compressor impeller (IN718, LPBF, EOS M400)",
    catalog_id="baker-hughes-am-centrifugal-compressor-impeller",
    material="IN718",
    process="LPBF (DMLS, EOS M400)",
    grade="C",
    grade_reason="S1 (Meli et al., CC BY 4.0, read in full) states the 390 mm diameter, 15 vanes, 15,120 rpm and the 0.16 flow "
                 "coefficient, and its baseline-model figure, scaled from the 390 mm, gives the eye, eye seal, hub nose and bore. The "
                 "axial profile, exit width and blade shape are plausible for that flow coefficient, and back-face blind holes stand in "
                 "for the optimized hub, so the model is a C, not a B.",
    sources=S,
    dims=d,
    plausible=["the meridional profile: 126 mm tall, 31 mm exit width, 22 mm hub disc at the tip, 5 mm shroud",
               "fifteen constant-thickness (4 mm) backward-swept vanes with a 62 deg wrap, trimmed to the gas path (the real vanes are 3D-twisted into the eye)",
               "two rings of fifteen blind holes (34 mm at 224 mm and 26 mm at 316 mm pitch diameter) in the hub back face, with an 8 mm skin, standing in for the organic topology-optimized hub of S1 Fig. 10b",
               "four 1.5 mm labyrinth grooves on the eye seal"],
    pins_down=["closed 3D impeller of a multistage barrel compressor, re-designed by static and modal topology optimization and printed in IN718 on an EOS M400 (S1)",
               "390 mm diameter, 15 vanes, flow coefficient 0.16, Mach 1.00, 15,120 rpm (S1 Table 2 and text)",
               "eye about 304 mm, eye seal 317 mm, hub nose 152 mm, bore 140 mm (scaled from S1 Fig. 7)",
               "mass down almost 30%; peak stress 905 to 680 MPa; displacement 0.17 to 0.14 mm; modes 9-14 moved off the 3,780 Hz vane-passing frequency (S1)",
               "printed with the disk at about 45 deg to the horizontal (S1)"],
    still_guessed=["the axial profile and exit width", "the vanes' 3D shape and thickness", "the optimized hub's shape", "heat-treatment and finishing route (S1 names HIP and annealing as typical)"],
    min_wall=min(tb, ts),
    min_hole=round(b2, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.1, 0.9),
    role="Rotating impeller of a process-gas multistage barrel compressor stage (390 mm, 15,120 rpm): topology optimization cut the "
         "mass by almost 30% and moved the vane modes away from the vane-passing frequency (S1).",
    method=f"""
1. S1 (read in full) states the case-study impeller: 390 mm diameter, 15 vanes, flow coefficient 0.16, Mach 1.00 and
   15,120 rpm; it was printed in IN718 on an EOS M400 at about 45 deg.
2. S1 Fig. 7 (the baseline model seen from the eye; horizontal diameters are not foreshortened) is scaled from the 439 px
   outside diameter: eye 342 px (304 mm), grooved eye seal 357 px (317 mm), hub nose 171 px (152 mm), bore 157 px (140 mm).
3. The meridional profile is drawn for a high-flow 3D impeller: 31 mm exit width, 126 mm overall, a 5 mm shroud and a 22 mm
   hub disc at the tip; fifteen backward-swept vanes of constant 4 mm thickness are trimmed to the gas path.
4. Two rings of fifteen blind holes in the back face stand in for the optimized hub; they remove {100 * saving:.0f}% of the solid model's mass (S1 reports
   almost 30% for the real optimization, which also reshaped the shroud and vane roots).
""",
    section_suggestion="print/rim-window-11mm, an 11 x 108 x 47 mm slab just inside the rim at full size on T3: hub disc, two "
                       "vanes and the shroud over the 31 mm exit",
    print_note="""
The impeller (390 mm) is far beyond FT-1, which S1's own build (an EOS M400, 400 mm cube, disk at about 45 deg) shows is a
big-machine part. A full-size slab of the rim with the hub disc, two vanes and the shroud over the 31 mm exit fits T3 lying
on its side. IN718 is a nickel alloy outside FT-1's first alloys.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.1, angtol=0.2)
