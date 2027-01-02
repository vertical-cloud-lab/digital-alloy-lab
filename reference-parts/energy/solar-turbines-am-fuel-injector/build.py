"""Solar Turbines fuel injector made by AM in Alloy X (Hastelloy X). Reconstruction for issue 578 (grade D): the sources
only name the part and alloy; no dimension is public. Drawn as a lean-premix injector: a feed stem with flange, a
fuel gallery, an axial swirler with fuel-bearing vanes and a premix cup. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufacture and the gas turbine combustor: challenges and opportunities to enable low-carbon "
           "fuel flexibility", "Cardiff University review (as cited by the Edison answer; not read for this "
           "reconstruction)", "2021", "", "copyrighted, cited only",
           "Solar Turbines AM fuel nozzle in Alloy X (catalog row)"),
    Source("S2", "Edison literature search: industrial and power-generation gas turbines", "this repository, "
           "edison/gas-turbines-power/answer.md", "2026-12-17", "edison/gas-turbines-power/answer.md",
           "search summary (ours)", "summary; names ASME GT2024-122064"),
    Source("S3", "Design and verification of a fully interchangeable additively manufactured production injector",
           "Solar Turbines, ASME Turbo Expo GT2024-122064", "2024", "https://doi.org/10.1115/GT2024-122064", "copyrighted, cited only",
           "abstract, read from Crossref's public metadata: an injector printed by laser powder bed fusion (PBF-LB) to match the "
           "legacy DLE production injector, fully interchangeable with it; in-house AM technology not bound by the 45 deg build-angle "
           "rule, used to print matching flow features; fuel-air mixing, velocity and exit profiles matched; rig and full-scale "
           "engine tests verified interchangeability and equivalent performance and emissions; no dimensions in the abstract"),
]
d = {
    "head_od": Dim(52.0, "est.: injector head of a ~5-15 MW Solar machine (SoLoNOx annular combustor)", "+-35 %"),
    "stem_od": Dim(22.0, "est.", "+-8"),
    "stem_len": Dim(110.0, "est.", "+-35 %"),
    "head_len": Dim(60.0, "est.", "+-35 %"),
    "flange_od": Dim(60.0, "est.", "+-30 %"),
    "vanes": Dim(10, "plausible", "+-3", unit="count"),
    "vane_t": Dim(2.0, "plausible", "+-0.8"),
    "vane_angle": Dim(45.0, "plausible", "+-10", unit="deg"),
    "fuel_hole": Dim(0.9, "plausible: holes in vane trailing region", "unknown"),
    "wall": Dim(1.8, "plausible", "+-0.6"),
}
Rh, Rs = d["head_od"].value / 2, d["stem_od"].value / 2
Ls, Lh = d["stem_len"].value, d["head_len"].value
N, vt, ang = int(d["vanes"].value), d["vane_t"].value, d["vane_angle"].value
fh, w = d["fuel_hole"].value, d["wall"].value
Rf = d["flange_od"].value / 2


def ring(r1, r2, a, b):
    return cq.Workplane("XY").workplane(offset=a).circle(r2).circle(r1).extrude(b - a)


# head at z = 0..Lh pointing to -z (flame side), stem toward +z
hub_r = 7.0
body = ring(Rh - w, Rh, 0, Lh)                                           # premix cup (outer)
body = body.union(ring(0, Rh, Lh - 14.0, Lh))                           # back wall with the stem
body = body.union(cq.Workplane("XY").workplane(offset=Lh).circle(Rs).extrude(Ls))     # stem
body = body.union(ring(Rs, Rf, Lh + Ls - 8.0, Lh + Ls))                 # mounting flange
# vane ring between hub and cup at z 30..50
zv0, zv1 = Lh - 34.0, Lh - 14.0
body = body.union(cq.Workplane("XY").workplane(offset=zv0).circle(hub_r + 0.5).extrude(Lh - zv0))     # hub
vs = []
for k in range(N):
    b = cq.Solid.makeBox(Rh - hub_r, vt, zv1 - zv0, cq.Vector(hub_r, -vt / 2, zv0))
    b = b.rotate(cq.Vector(hub_r, 0, (zv0 + zv1) / 2), cq.Vector(hub_r + 1, 0, (zv0 + zv1) / 2), ang)
    vs.append(b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 * k / N))
body = body.union(cq.Workplane().add(vs))
# cut the cup open on the flame side: the cup is a ring (hub_r..Rh) from z 0; inside is air path
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(hub_r - w).extrude(12.0))               # hub tip pocket
tools = []
tools.append(cq.Solid.makeCylinder(Rs - w, Ls + 2.0, cq.Vector(0, 0, Lh - 12.0)))                     # fuel feed bore
for k in range(N):                                                    # fuel holes in the hub, one per vane
    a = math.radians(360.0 * k / N)
    t = cq.Vector(math.cos(a), math.sin(a), 0)
    tools.append(cq.Solid.makeCylinder(fh / 2, hub_r + 1.0, cq.Vector(0, 0, zv0 + 8.0), t))
tools.append(cq.Solid.makeCylinder(3.0, 1.0, cq.Vector(0, 0, 0)))
tools = [t for t in tools if t is not None]
# hub gallery cut: a hollow hub (fed by the stem bore)
tools.append(cq.Solid.makeCylinder(hub_r - w, Lh - zv0 + 2.0 - 12.0, cq.Vector(0, 0, zv0 + 4.0)))
for t in tools:
    body = body.cut(cq.Workplane().add(t))
body = body.translate((0, 0, -(Lh + Ls) / 2))

part = Part(
    slug="solar-turbines-am-fuel-injector",
    name="Solar Turbines fuel injector made by AM in Alloy X",
    catalog_id="solar-turbines-am-fuel-injector",
    material="Hastelloy X",
    process="LPBF (est.)",
    grade="D",
    grade_reason="The sources name the part and the alloy (Alloy X is Hastelloy X), and S3's abstract says it is a "
                 "PBF-LB copy of the DLE production injector, interchangeable with it; no dimension, drawing or photo scale is "
                 "public. Shape is a typical lean-premix injector of its class.",
    sources=S,
    dims=d,
    plausible=["52 mm head, 22 mm stem, 170 mm long overall", "10 swirler vanes at 45 deg on a hollow hub, 0.9 mm fuel "
               "holes", "the geometry"],
    pins_down=["Solar Turbines makes a fuel nozzle/injector by AM in Alloy X (S1)", "Alloy X is Hastelloy X",
               "PBF-LB, matching and interchangeable with the DLE production injector, verified in rig and full-scale engine "
               "tests (S3)"],
    still_guessed=["everything but the alloy"],
    min_wall=d["wall"].value, min_hole=fh, section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.5),
    role="Fuel injector of a Solar Turbines gas turbine combustor, printed in Alloy X (S1). The drawing is a "
         "lean-premix injector with a feed stem, a swirler and a premix cup; the real design is not public.",
    method="""
1. S1 names the part and alloy; the Edison search named GT2024-122064 (Solar Turbines AM production injector), which
   was not read.
2. A stem-and-head injector is drawn at a plausible size: 10 vanes at 45 deg on a hollow hub fed from the stem bore,
   0.9 mm fuel holes, premix cup.
""",
    section_suggestion="the head's swirler zone, an 11 mm slice (z 26-37 from the flame face): 52 mm OD fits the D40 "
                       "plate only at 0.7x, the T3 plate at full size",
    print_note="""
170 mm long; print the 11 mm swirler slice at full size on the T3 plate. The 0.9 mm fuel holes are near the hole limit.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.25)
