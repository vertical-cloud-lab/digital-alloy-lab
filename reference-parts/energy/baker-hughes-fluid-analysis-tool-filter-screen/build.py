"""Baker Hughes LPBF filter screen for a downhole fluid analysis tool: printed walls 100 um thick, so a finer mesh fits
the same footprint, with more filtering area, a lower price and a shorter delivery (2016 report). Reconstruction for
issue 578 (grade D, one stated dimension): S1 states the wall width and the benefit, nothing else. The model is a round
screen with a stiff rim and a square-cell mesh of 0.10 mm walls (stated) and 0.30 mm openings (our estimate). Run through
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
    Source("S1", "3D Printing in the Oil Field Kicks Into Production Mode", "Journal of Petroleum Technology (SPE)", "2016-07-31",
           "https://jpt.spe.org/3d-printing-oil-field-kicks-production-mode", "copyrighted, cited only",
           "Baker Hughes fluid analysis tool filter screen: printed walls 100 micrometers thick; a finer mesh in the same footprint "
           "raised the filtering surface, cut the price and shortened delivery; laser-melted metal powder"),
]
d = {
    "wall": Dim(0.10, "S1 (stated: walls 100 micrometers thick)", "+-0.02"),
    "opening": Dim(0.30, "est.: square opening (S1 gives only the wall)", "+-0.15"),
    "mesh_t": Dim(1.0, "est.: mesh depth", "+-0.5"),
    "od": Dim(16.0, "est.: screen diameter", "+-8"),
    "active_d": Dim(12.0, "est.: meshed area diameter", "+-6"),
    "rim_t": Dim(2.0, "est.: rim height", "+-1"),
}
v = {k: float(x.value) for k, x in d.items()}
pitch = v["opening"] + v["wall"]
ra = v["active_d"] / 2
rim = cq.Workplane("XY").circle(v["od"] / 2).circle(ra).extrude(v["rim_t"])
mesh = cq.Workplane("XY").workplane(offset=(v["rim_t"] - v["mesh_t"]) / 2).circle(ra + 0.05).extrude(v["mesh_t"])
n = int(ra / pitch) + 1
pts = []
for i in range(-n, n + 1):
    for j in range(-n, n + 1):
        x, y = (i + 0.5) * pitch, (j + 0.5) * pitch  # walls on the axes, openings between them
        if math.hypot(abs(x) + v["opening"] / 2, abs(y) + v["opening"] / 2) < ra - 0.05:
            pts.append((x, y))
holes = (cq.Workplane("XY").workplane(offset=(v["rim_t"] - v["mesh_t"]) / 2 - 0.1).pushPoints(pts)
         .rect(v["opening"], v["opening"]).extrude(v["mesh_t"] + 0.2))
screen = rim.union(mesh.cut(holes))
print(f"{len(pts)} openings; open area {len(pts) * v['opening'] ** 2 / (math.pi * ra * ra):.0%} of the meshed area")

part = Part(
    slug="baker-hughes-fluid-analysis-tool-filter-screen",
    name="Baker Hughes LPBF filter screen for a downhole fluid analysis tool (100 um walls)",
    catalog_id="baker-hughes-fluid-analysis-tool-filter-screen",
    material="Steel (grade not stated)",
    process="LPBF (laser-melted metal powder)",
    grade="D",
    grade_reason="S1 states one dimension, the 100 um wall, and the benefit (a finer mesh in the same footprint). The screen's size, "
                 "shape, opening size and depth are plausible.",
    sources=S,
    dims=d,
    plausible=["round screen, 16 mm across, with a 2 mm rim", "12 mm meshed area, 1 mm deep, with 0.30 mm square openings at 0.40 mm pitch"],
    pins_down=["printed walls 100 um thick; a finer mesh than the machined screen in the same footprint, with more filtering area, a lower "
               "price and a shorter delivery (S1)", "laser-melted metal powder (S1)"],
    still_guessed=["the screen's size and shape", "the opening size and cell shape", "the depth", "the alloy"],
    min_wall=v["wall"],
    min_hole=v["opening"],
    section_axis="y",
    section_at=0.2,
    view=(0.7, -1.0, 1.3),
    role="Inlet screen of a downhole fluid analysis tool: it keeps formation solids out of the sampled fluid's flowline and sensors. "
         "Printing allowed walls of 100 um, so more open area fits in the same footprint (S1).",
    method="""
1. S1 states the 100 um wall and the benefit; nothing else about the geometry is public.
2. The model is a 16 mm round screen with a 2 mm rim and a 12 mm meshed area, 1 mm deep, of square cells: 0.10 mm walls (stated) around 0.30 mm openings (our estimate).
""",
    section_suggestion="the whole screen fits D25 and D40 at full size (16 mm across, 2 mm tall)",
    print_note="""
The screen fits FT-1's D25 and D40 plates whole at full size. Its 0.10 mm walls are below our estimate of FT-1's limit (0.2 mm;
the laser spot is 76 um), so this is a deliberate limit test: print it at full size to find where the mesh stops resolving,
and at 2x or 3x for a mesh FT-1 should hold.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(screen.val()), HERE, tol=0.005, angtol=0.1)
