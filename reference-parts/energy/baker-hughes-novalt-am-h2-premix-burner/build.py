"""Baker Hughes NovaLT12/16 four-channel premix burner printed in one piece (H2 and NH3 blends). Reconstruction for
issue 578 (grade D): S3 (Machines 13:1111, CC BY) was read in full for dimensions and states none; it gives the
13-component assembly, a flange mount on the combustor vessel and a steel/nickel-alloy material mix. Run through
the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Hydrogen combustion for an industrial gas turbine burner: OH* chemiluminescence preliminary "
           "measurements", "Baker Hughes and Univ. of Florence, 9th World Congress on Momentum, Heat and Mass Transfer",
           "2024", "https://doi.org/10.11159/icmfht24.159", "copyrighted, cited only",
           "four-channel burner: a premixer channel for main fuel (line 1) and a secondary injection near the tip "
           "(line 2); combustion air 390 C, 3.6-4 % pressure drop (catalog row; not read for this reconstruction)"),
    Source("S2", "Ammonia blends for gas-turbines: preliminary test and CFD-CRN modelling", "Proceedings of the "
           "Combustion Institute 40:105494", "2024", "https://doi.org/10.1016/j.proci.2024.105494",
           "copyrighted, cited only", "same burner with ammonia blends (catalog row)"),
    Source("S3", "Experimental validation and dynamic analysis of additive manufacturing burner for gas turbine "
           "applications", "Machines 13(12):1111", "2025", "https://doi.org/10.3390/machines13121111", "CC BY 4.0",
           "read in full: no physical dimension, hole size or mass is stated; the burner is an assembly of 13 "
           "components with seals and connectors, of which the FE model keeps four; flange face bolted to the "
           "combustor vessel; three structural steels and one nickel superalloy; metal-powder AM (process not named)"),
]
d = {
    "flange_od": Dim(170.0, "est.: flange of a single-cup rig burner (S3 Figs. 1-2 show a flange; no scale)", "+-30 %"),
    "flange_t": Dim(14.0, "est.", "+-5"),
    "body_od": Dim(84.0, "est.", "+-25 %"),
    "length": Dim(210.0, "est.: premix length plus lance", "+-25 %"),
    "wall": Dim(3.0, "plausible", "+-1"),
    "lance_od": Dim(26.0, "plausible", "+-8"),
    "lance_bore": Dim(10.0, "plausible: secondary (line 2) fuel channel", "unknown"),
    "main_gallery_w": Dim(6.0, "plausible: annular gallery for main fuel (line 1)", "unknown"),
    "vanes": Dim(12, "plausible: axial swirler", "+-4", unit="count"),
    "vane_angle": Dim(40.0, "plausible", "+-10", unit="deg"),
    "inj_hole": Dim(1.2, "plausible: main-fuel holes in the swirler vanes", "unknown"),
    "tip_hole": Dim(1.0, "plausible: line-2 holes near the tip", "unknown"),
}
FO, FT = d["flange_od"].value / 2, d["flange_t"].value
RO = d["body_od"].value / 2
L = d["length"].value
w = d["wall"].value
rl, rb = d["lance_od"].value / 2, d["lance_bore"].value / 2
N = int(d["vanes"].value)
ang = d["vane_angle"].value


def ring(r1, r2, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(r2).circle(r1).extrude(z1 - z0)


# z = 0 flange face, burner points to +z
body = ring(rl, FO, 0, FT)                                      # flange, bore left for the lance
body = body.union(ring(RO - w, RO, FT - 1, L))                  # outer premix tube
body = body.union(cq.Workplane("XY").circle(rl).extrude(L - 14.0))          # central lance
body = body.union(cq.Workplane("XY").workplane(offset=L - 14.0).circle(rl).workplane(offset=7.0).circle(rl - 4.0).loft())  # nose taper
body = body.union(ring(rl, rl + 10.0, FT, FT + 130.0))   # main-fuel sleeve round the lance, through the swirler zone
body = body.union(ring(0.0, RO - w + 0.5, FT + 40.0, FT + 48.0).cut(cq.Workplane("XY").circle(rl + 10.0).extrude(L)))   # swirler hub plate ring
# swirler vanes between lance sleeve and outer tube, z FT+48 .. FT+80
zs0, zs1 = FT + 40.0, FT + 90.0
rin, rout = rl + 10.0 - 0.5, RO - w + 0.5
vs = []
for k in range(N):
    b = cq.Solid.makeBox(rout - rin, 2.6, zs1 - zs0, cq.Vector(rin, -1.3, zs0))
    b = b.rotate(cq.Vector(rin, 0, (zs0 + zs1) / 2), cq.Vector(rin + 1, 0, (zs0 + zs1) / 2), ang)
    vs.append(b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 * k / N))
body = body.union(cq.Workplane().add(vs))
tools = []
tools.append(cq.Solid.makeCylinder(rb, L - 10.0, cq.Vector(0, 0, -1)))                  # line 2 bore
for k in range(8):                                                                # line 2 tip holes (radial)
    a = 360.0 * k / 8
    c = cq.Solid.makeCylinder(d["tip_hole"].value / 2, rl, cq.Vector(0, 0, L - 20.0), cq.Vector(1, 0, 0))
    tools.append(c.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a + 22.5))
# line 1: annular gallery inside the sleeve, fed by a side port, with holes through the vane roots
tools.append(ring(rl + 1.5, rl + 1.5 + d["main_gallery_w"].value, FT + 4.0, zs0 + 30.0).val())
for k in range(N):
    th = math.radians(360.0 * k / N)
    for z in (zs0 + 14.0, zs0 + 26.0):
        x, y = (rin + 1.0) * math.cos(th), (rin + 1.0) * math.sin(th)
        t = cq.Vector(-math.sin(th), math.cos(th), 0)
        tools.append(cq.Solid.makeCylinder(d["inj_hole"].value / 2, 8.0, cq.Vector(x, y, z) - t * 4.0, t))
tools.append(cq.Solid.makeCylinder(4.0, rl + 12.0, cq.Vector(0, rl + 12.0, FT + 10.0), cq.Vector(0, -1, 0)).translate(cq.Vector(0, 0, 0)))
body = body.union(cq.Workplane().add(cq.Solid.makeCylinder(7.0, RO - rl + 2.0, cq.Vector(0, rl + 6.0, FT + 10.0), cq.Vector(0, 1, 0))))  # feed boss to the outside
tools.append(cq.Solid.makeCylinder(4.0, RO + 4.0, cq.Vector(0, 0, FT + 10.0), cq.Vector(0, 1, 0)))
for t in tools:
    body = body.cut(cq.Workplane().add(t))

part = Part(
    slug="baker-hughes-novalt-am-h2-premix-burner",
    name="Baker Hughes NovaLT12/16 four-channel premix burner printed in one piece (hydrogen and ammonia blends)",
    catalog_id="baker-hughes-novalt-am-h2-premix-burner",
    material="Ni-based (alloy not stated)",
    process="metal AM (process not named)",
    grade="D",
    grade_reason="S3 (read in full) and the S1 abstract give the burner's function and channels but no dimension; "
                 "the flange, premix tube, lance and swirler are drawn at a plausible size for a single-cup rig burner.",
    sources=S,
    dims=d,
    plausible=["170 mm flange, 84 mm tube, 210 mm length", "central 10 mm line-2 bore with 8 tip holes of 1 mm", "annular "
               "main-fuel (line 1) gallery with 1.2 mm holes in 12 swirler vanes", "the other two channels of the "
               "four (S1 names two) are not drawn", "Ni-based alloy: S3 says one nickel superalloy and three steels "
               "in the assembly"],
    pins_down=["four-channel burner, main fuel premix channel (line 1) and secondary injection near the tip (line 2) (S1)",
               "printed as one piece in place of a multi-part assembly; 13 components including seals and connectors (S3)",
               "flange face bolted to the combustor vessel (S3)", "H2 to 100 % and NH3 blends; 390 C air, 3.6-4 % "
               "pressure drop (S1, S2)"],
    still_guessed=["all dimensions", "the other two channels", "swirler vane count and angle", "alloy and process"],
    min_wall=1.5, min_hole=d["tip_hole"].value, section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.5),
    role="Premix burner of the Baker Hughes NovaLT12 and NovaLT16 gas turbines, run on hydrogen and ammonia blends in "
         "single-cup rig tests (S1, S2). Air passes an axial swirler where main fuel (line 1) is injected; a "
         "secondary injection (line 2) near the tip stabilizes the flame. The AM burner replaces an assembly of "
         "parts and was modal-tested to validate its dynamics (S3).",
    method="""
1. S3 (CC BY) was read in full for dimensions: it gives none, only the part structure (13 components, a flange face),
   so the geometry is a plausible axisymmetric burner built from the S1 channel description.
2. Flange 170 mm, premix tube 84 mm OD, 210 mm long; central lance with a 10 mm line-2 bore and eight 1 mm tip holes;
   a main-fuel gallery feeding 1.2 mm holes in 12 swirler vanes.
""",
    section_suggestion="an 11 mm slice through the swirler vane roots (z 69-80) at full size on the T3 plate would be "
                       "108 mm of the 84 mm tube: the whole ring fits",
    print_note="""
At 170 mm across and 210 mm long the burner does not fit FT-1. An 11 mm slice through the swirler (84 mm tube, vanes
and 1.2 mm injection holes) fits the T3 plate at full size.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.25)
