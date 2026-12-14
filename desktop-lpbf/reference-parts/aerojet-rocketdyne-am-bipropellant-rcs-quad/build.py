"""Aerojet Rocketdyne additively manufactured bipropellant RCS quad (four 100 lbf-class MON-25/MMH thrusters):
the Mk II Ti-6Al-4V injector block printed on a Velo3D Sapphire. Reconstruction for issue 430 (grade D: shape from
trade-press photos, size from a thrust-based estimate). Every number is a Dim with its source; run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

LBF = 4.448222
PSI = 0.00689476
S = [
    Source("S1", "Additively manufactured RCS for small spacecraft (as cited in the Edison answer)", "conference paper",
           "2022", "", "copyrighted, cited only", "Mark I-III figures pp. 4-7 (not retrieved here)"),
    Source("S2", "To the Moon and Beyond with Additive Manufacturing", "Power Transmission Engineering (June 2022; "
           "Velo3D / Aerojet Rocketdyne feature)", "2022-06",
           "https://ik.imagekit.io/agmamedia/issues/0622/To-the-Moon-and-Beyond-with-Additive-Manufacturing-June-2022-Power-Transmission-Engineering.pdf",
           "copyrighted, cited only",
           "p. 35 nTopology top view of the quad injector body (four injector faces, shell and lattice); p. 36 photo of "
           "the Mk II Ti-6Al-4V block as built (octagonal body, lattice top, four bolted injector faces) and hot fire; "
           "text: Apollo R-4D quad heritage, MON-25, Mk I in Inconel 718 printed at 45 deg with supports, Mk II in "
           "Ti-6Al-4V on a Sapphire without supports, mass halved by nTopology, thruster 1/5 mass, 1/2 size, 1/3 cost"),
]
F = 100 * LBF
d = {
    "thrust": Dim(F, "S1/S2: 100 lbf-class thrusters, four per quad (R-4D heritage)", "+-10 %", unit="N"),
    "chamber_pressure": Dim(100 * PSI, "est.: R-4D-class chamber pressure about 100 psia", "+-30 %", unit="MPa"),
    "thrust_coeff": Dim(1.85, "est.: vacuum Cf of MON/MMH at a high area ratio", "+-0.1", unit="-"),
    "throat_dia": Dim(0.0, "derived: At = F/(Cf Pc) (estimate)", "+-15 %"),
    "chamber_dia": Dim(0.0, "derived: contraction ratio 3.5 (est.)", "+-20 %"),
    "injector_boss_od": Dim(0.0, "S2 p. 36 photo: injector face about 1.9x the chamber diameter (scaled from the "
                                 "derived chamber)", "+-20 %"),
    "block_width": Dim(0.0, "S2 p. 36 photo: block about 2.1x the injector-face diameter across the flats", "+-20 %"),
    "block_height": Dim(0.0, "S2 p. 36 photo: height about 0.8x the width", "+-20 %"),
    "chamfer": Dim(0.0, "S2 p. 35/36: corners cut at 45 deg, about 0.22 of the width", "+-25 %"),
    "boss_proud": Dim(6.0, "S2 p. 36 photo", "+-3"),
    "face_bolts": Dim(12, "S2 p. 36 photo: a ring of holes round each injector face (about 12)", "+-4", unit="count"),
    "bolt_hole": Dim(4.5, "est.: M4 clearance", "+-1"),
    "orifices": Dim(16, "plausible: impinging doublet orifices on each injector face", "unknown", unit="count"),
    "orifice_dia": Dim(0.8, "plausible", "unknown"),
    "lattice_pitch": Dim(10.0, "S2 p. 36 photo: square lattice cells on the top about 1/16 of the width", "+-4"),
    "lattice_depth": Dim(6.0, "plausible: lattice-filled pockets of the shelled body, shown here as pockets", "unknown"),
    "inlet_dia": Dim(9.5, "plausible: 3/8 in fuel and oxidizer inlets underneath", "unknown"),
    "manifold_dia": Dim(5.0, "plausible: internal feed passages, one per propellant per thruster", "unknown"),
}
At = d["thrust"].value / (d["thrust_coeff"].value * d["chamber_pressure"].value)
dt = math.sqrt(4 * At / math.pi)
dc = dt * math.sqrt(3.5)
d["throat_dia"].value = round(dt, 1)
d["chamber_dia"].value = round(dc, 1)
d["injector_boss_od"].value = round(1.9 * dc, 1)
d["block_width"].value = round(2.1 * d["injector_boss_od"].value, 0)
d["block_height"].value = round(0.8 * d["block_width"].value, 0)
d["chamfer"].value = round(0.22 * d["block_width"].value, 0)
W, H, C = d["block_width"].value, d["block_height"].value, d["chamfer"].value
Rb = d["injector_boss_od"].value / 2

# octagonal body (square with chamfered vertical edges)
body = cq.Workplane("XY").rect(W, W).extrude(H).edges("|Z").chamfer(C)
# top: grid of square pockets standing for the lattice-filled shell
p = d["lattice_pitch"].value
n = int((W - 2 * C) // p)
cells = [(-(n - 1) * p / 2 + i * p, -(n - 1) * p / 2 + j * p) for i in range(n) for j in range(n)]
body = body.cut(cq.Workplane("XY").workplane(offset=H - d["lattice_depth"].value).pushPoints(cells)
                .rect(p - 1.6, p - 1.6).extrude(d["lattice_depth"].value + 1))
# four injector faces, one per side: boss, chamber bore recess, bolt ring, orifices
zc = H * 0.5
for k in range(4):
    ang = 90 * k
    wp = cq.Workplane("YZ").workplane(offset=W / 2)
    boss = wp.center(0, zc).circle(Rb).extrude(d["boss_proud"].value)
    feat = boss.cut(cq.Workplane("YZ").workplane(offset=W / 2 + d["boss_proud"].value - 2).center(0, zc)
                    .circle(dc / 2).extrude(3))
    feat = feat.cut(cq.Workplane("YZ").workplane(offset=W / 2 - 8).center(0, zc)
                    .polarArray(Rb - 5, 0, 360, int(d["face_bolts"].value)).circle(d["bolt_hole"].value / 2)
                    .extrude(d["boss_proud"].value + 10))
    feat = feat.rotate((0, 0, 0), (0, 0, 1), ang)
    body = body.union(feat)
    orf = (cq.Workplane("YZ").workplane(offset=W / 2 - 6).center(0, zc)
           .polarArray(dc / 2 * 0.6, 0, 360, int(d["orifices"].value)).circle(d["orifice_dia"].value / 2)
           .extrude(d["boss_proud"].value + 8)).rotate((0, 0, 0), (0, 0, 1), ang)
    body = body.cut(orf)
    # feed passages: from the two inlets under the block to behind each injector face (plausible)
    for s in (-1, 1):
        yy = s * dc * 0.25
        dn = cq.Workplane("XY").add(cq.Solid.makeCylinder(d["manifold_dia"].value / 2, zc, cq.Vector(W / 2 - 14, yy, 0),
                                                          cq.Vector(0, 0, 1))).rotate((0, 0, 0), (0, 0, 1), ang)
        ac = cq.Workplane("XY").add(cq.Solid.makeCylinder(d["manifold_dia"].value / 2, 10, cq.Vector(W / 2 - 15, yy, zc),
                                                          cq.Vector(1, 0, 0))).rotate((0, 0, 0), (0, 0, 1), ang)
        body = body.cut(dn).cut(ac)
# ring manifolds in the base joining the four feeds of each propellant (plausible), and the two inlets
for r_ring, z_ring in ((W / 2 - 14 - dc * 0.25, 10.0), (W / 2 - 14 + dc * 0.25, 18.0)):
    ring = cq.Workplane("XY").add(cq.Solid.makeTorus(r_ring, d["manifold_dia"].value / 2,
                                                     cq.Vector(0, 0, z_ring), cq.Vector(0, 0, 1)))
    body = body.cut(ring)
for (x, z_ring) in ((-(W / 2 - 14 - dc * 0.25), 10.0), ((W / 2 - 14 + dc * 0.25) * 0.7071, 18.0)):
    y = 0.0 if x < 0 else (W / 2 - 14 + dc * 0.25) * 0.7071
    body = body.cut(cq.Workplane("XY").center(x, y).circle(d["inlet_dia"].value / 2).extrude(z_ring)
                    .translate((0, 0, -0.5)))

part = Part(
    slug="aerojet-rocketdyne-am-bipropellant-rcs-quad",
    name="Aerojet Rocketdyne AM bipropellant RCS quad: Mk II Ti-6Al-4V injector block for four 100 lbf thrusters",
    catalog_id="aerojet-rocketdyne-am-bipropellant-rcs-quad",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="D",
    grade_reason="the shape (octagonal block, lattice-filled shell, four bolted injector faces) is read off trade-press "
                 "photos (S2) but no dimension is published; the size follows from a throat derived from the 100 lbf "
                 "thrust and an assumed 100 psia chamber, so the scale is an estimate (+-20 %).",
    sources=S,
    dims=d,
    plausible=["injector orifice pattern", "internal feed passages and base ring manifolds",
               "lattice drawn as square pockets", "inlet positions"],
    pins_down=["four injector faces on one printed block (quad), octagonal body with a lattice-filled shell (S2 photos)",
               "Mk I Inconel 718 printed at 45 deg with supports; Mk II Ti-6Al-4V on a Velo3D Sapphire without supports; "
               "nTopology shell-and-fill halved the block's mass (S2)",
               f"throat about {dt:.0f} mm and chamber about {dc:.0f} mm for 100 lbf at 100 psia (estimate)"],
    still_guessed=["all dimensions (scaled from the derived chamber)", "injector element type and count",
                   "manifold routing", "valve and chamber interfaces",
                   "the interior: S2 says the body was shelled to stress-driven walls and filled with a thin lattice; it "
                   "is drawn solid here, so the model's mass (about 12 kg in Ti-6Al-4V) far overstates the real block"],
    min_wall=1.6,
    min_hole=d["orifice_dia"].value,
    section_axis="y",
    view=(1.0, -1.25, 0.75),
    role="Injector block of an Aerojet Rocketdyne reaction control quad for landers and small spacecraft, a modern "
         "take on the Apollo R-4D quad: one printed block feeds four 100 lbf-class MON-25/MMH thrusters pointing in four "
         "directions, with propellant manifolds inside; chambers (C-103 option) and valves bolt on (S1, S2).",
    method="""
1. Throat from thrust: At = F / (Cf Pc) with F = 100 lbf, Pc = 100 psia (R-4D class, est.) and Cf = 1.85 gives about
   21 mm; chamber diameter from a 3.5 contraction ratio, about 39 mm.
2. Proportions from S2's photo of the Mk II block (p. 36) and the nTopology view (p. 35): injector face about 1.9x the
   chamber, block about 2.1x the face across the flats, height about 0.8x the width, 45 deg corner chamfers, square
   lattice cells on top. Everything is scaled from step 1, so the whole part carries about +-20 %.
3. Orifices, feed passages, ring manifolds and inlets are plausible only (S1's Mark I-III figures were not retrieved).
""",
    section_suggestion="one injector face with its boss, bolt ring and a 15 mm slab of the block behind it, on the D40 "
                       "plate (face down)",
    print_note="""
The block is about 160 mm across and 130 mm tall, so whole-block prints are about 0.1x (the 0.8 mm orifices vanish).
Print one injector face full size: the 74 mm boss does not fit the D40 plate, so take a 40 mm square of the face
with the chamber recess, a few orifices and two feed passages, 11 mm thick, on the T3 plate, and flow-check the
orifices.
""",
)

if __name__ == "__main__":
    print(f"throat {dt:.1f}, chamber {dc:.1f}, boss {2 * Rb:.1f}, block {W} x {H}, chamfer {C}")
    finish(part, body, HERE, tol=0.05, angtol=0.2)
