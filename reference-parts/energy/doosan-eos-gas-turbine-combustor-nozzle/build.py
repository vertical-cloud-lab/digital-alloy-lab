"""Doosan gas turbine combustor nozzle with internal channels, LPBF on EOS systems (case study: 50 % shorter lead
time, 68 % less unmixed fuel). Reconstruction for issue 578 (grade D): the EOS page gives results only, no dimension,
alloy or part count. Drawn as a premix nozzle with axial fuel channels in the shell wall, radial jets into the bore and
an inner swirler. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Doosan Achieves Unmatched Efficiency in Gas Turbine Parts", "EOS case study", "n.d.",
           "https://3d.eos.info/case-study-doosan", "copyrighted, cited only",
           "page read for this reconstruction: several EOS 3D printing systems (no model named); nozzle production lead "
           "time cut by 50 %; complex internal channel design cut unmixed fuel by 68 %; NOx as low as 15 ppm and CO "
           "10 ppm; no dimensions, material or part count"),
    Source("S2", "Edison literature search: industrial and power-generation gas turbines", "this repository, "
           "edison/gas-turbines-power/answer.md", "2026-12-17", "edison/gas-turbines-power/answer.md",
           "search summary (ours)", "summary"),
]
d = {
    "od": Dim(64.0, "est.: premix nozzle of a heavy-duty can combustor", "+-35 %"),
    "bore": Dim(42.0, "plausible", "+-12"),
    "length": Dim(95.0, "est.", "+-35 %"),
    "channels": Dim(8, "plausible: axial fuel channels in the shell wall", "+-4", unit="count"),
    "channel_dia": Dim(3.0, "plausible", "+-1"),
    "jet_dia": Dim(1.0, "plausible: radial fuel jets into the bore", "unknown"),
    "vanes": Dim(10, "plausible: inner swirler", "+-4", unit="count"),
    "vane_t": Dim(2.2, "plausible", "+-0.8"),
    "hub_od": Dim(14.0, "plausible", "+-5"),
}
Ro, Ri, L = d["od"].value / 2, d["bore"].value / 2, d["length"].value
N, cd, jd = int(d["channels"].value), d["channel_dia"].value, d["jet_dia"].value
NV, vt, Rh = int(d["vanes"].value), d["vane_t"].value, d["hub_od"].value / 2


def ring(r1, r2, a, b):
    return cq.Workplane("XY").workplane(offset=a).circle(r2).circle(r1).extrude(b - a)


body = ring(Ri, Ro, 0, L)
body = body.union(ring(Ri, Ro + 6.0, 0, 8.0))                     # feed collar
body = body.union(cq.Workplane("XY").circle(Rh).extrude(34.0))    # swirler hub
vs = []
for k in range(NV):
    b = cq.Solid.makeBox(Ri - Rh + 1.0, vt, 20.0, cq.Vector(Rh - 0.5, -vt / 2, 8.0))
    b = b.rotate(cq.Vector(Rh, 0, 18.0), cq.Vector(Rh + 1, 0, 18.0), 40.0)
    vs.append(b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 * k / NV))
body = body.union(cq.Workplane().add(vs)).intersect(cq.Workplane("XY").circle(Ro + 6.0).extrude(L))
tools = []
rc = (Ri + Ro) / 2
tools.append(ring(rc - 1.5 * cd, rc + 1.5 * cd, 3.0, 6.0).val())            # feed gallery ring
for k in range(N):
    a = math.radians(360.0 * k / N + 11.25)
    x, y = rc * math.cos(a), rc * math.sin(a)
    tools.append(cq.Solid.makeCylinder(cd / 2, L - 8.0 - 3.0, cq.Vector(x, y, 4.0)))
    for z in (38.0, 52.0, 66.0, 80.0):
        tools.append(cq.Solid.makeCylinder(jd / 2, Ro - Ri, cq.Vector(x, y, z), cq.Vector(-math.cos(a), -math.sin(a), 0)))
tools.append(cq.Solid.makeCylinder(3.5, 8.0, cq.Vector(Ro + 8.0, 0, 5.0), cq.Vector(-1, 0, 0)))  # feed port in the collar
for t in tools:
    body = body.cut(cq.Workplane().add(t))
body = body.translate((0, 0, -L / 2))

part = Part(
    slug="doosan-eos-gas-turbine-combustor-nozzle",
    name="Doosan gas turbine combustor nozzle with internal channels (LPBF on EOS systems)",
    catalog_id="doosan-eos-gas-turbine-combustor-nozzle",
    material="Ni-based (alloy not stated)",
    process="LPBF",
    grade="D",
    grade_reason="The EOS case study (read) gives results (50 % shorter lead time, 68 % less unmixed fuel, NOx 15 ppm) "
                 "but no dimension, alloy or drawing; the nozzle is a typical premix nozzle with internal channels.",
    sources=S,
    dims=d,
    plausible=["64 mm OD, 95 mm long", "eight 3 mm axial channels in the shell wall, four rows of 1 mm radial jets", "an "
               "inner 10-vane swirler on a 14 mm hub", "alloy (not named)"],
    pins_down=["internal-channel combustor nozzle, LPBF on several EOS systems (S1)", "lead time down 50 %, unmixed "
               "fuel down 68 %, NOx as low as 15 ppm and CO 10 ppm (S1)"],
    still_guessed=["all dimensions", "channel layout", "alloy", "whether these nozzles are in service"],
    min_wall=(Ro - Ri - cd) / 2, min_hole=jd, section_axis="y", section_at=round(((Ri + Ro) / 2) * math.sin(math.radians(11.25)), 3), view=(1.0, -1.2, 0.6),
    role="Air-fuel mixing nozzle of a Doosan gas turbine combustor, printed with internal fuel channels that mix the "
         "fuel into the air better; Doosan reports 68 % less unmixed fuel and a 50 % shorter production lead time (S1).",
    method="""
1. S1 was read: it gives only results and that EOS machines were used.
2. A nozzle shell of 64 mm OD with eight 3 mm channels in the 11 mm wall, a feed gallery and collar, 1 mm jets into the
   bore and an inner swirler is drawn at a plausible size.
""",
    section_suggestion="an 11 mm slice through the jet row (z 37-48 from the inlet), 64 mm OD, full size on the T3 plate",
    print_note="""
64 x 95 mm: print the 11 mm slice through a jet row at full size on the T3 plate (or the D40 plate at 0.56x).
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.25)
