"""Low-noise propeller of an underwater vehicle in CuNi30 (70/30 copper-nickel), laser powder bed fusion by VELO3D, with a
porous honeycomb interior that damps the vibration and noise coming from the hub and shaft. Grade D: the source (a 2026
review) states the alloy, the process and the honeycomb, with no diameter, blade count or mass; a 250 mm five-blade
propeller with a honeycomb-filled hub is drawn as the plausible form. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import *  # noqa: E402,F401,F403
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufacturing in the maritime sector (review)", "Metals 16:596 (MDPI)", "2026-05", "https://doi.org/10.3390/met16060596", "CC BY 4.0",
           "VELO3D CuNi30 low-noise propeller with a porous honeycomb interior that damps hub and shaft vibration; no dimensions"),
    Source("S2", "Edison literature summary, propulsors, pumps and valves", "Edison Scientific (this repo; edison/propulsors-pumps-valves/answer.md)", "2026-12-17",
           "edison/propulsors-pumps-valves/answer.md", "search summary (this repo)", "table row 4 on the propeller"),
]
d = {
    "D": Dim(250.0, "est.: a small underwater vehicle propeller (S1 gives no size)", "+-50 %"),
    "blades": Dim(5, "est.: five blades, a common low-noise count", "+-2", unit="count"),
    "hub_d": Dim(60.0, "est.: 0.24 D", "+-20 %"),
    "hub_len": Dim(70.0, "est.: hub length", "+-20 %"),
    "bore": Dim(20.0, "est.: shaft bore", "+-8 mm"),
    "pitch_ratio": Dim(1.2, "est.: P/D of a vehicle propeller", "+-0.2"),
    "bar": Dim(0.55, "est.: expanded area ratio", "+-0.15"),
    "skew": Dim(25.0, "est.: skewed blade for low noise", "+-10", unit="deg"),
    "r_ann_out": Dim(24.0, "est.: honeycomb annulus outer radius, inside the hub wall", "+-3 mm"),
    "r_ann_in": Dim(13.0, "est.: honeycomb annulus inner radius, 3 mm outside the bore", "+-2 mm"),
    "cell": Dim(5.0, "est.: honeycomb cell flat to flat (S1 says only 'porous honeycomb')", "+-2 mm"),
    "cell_wall": Dim(0.8, "est.: honeycomb wall, near the LPBF minimum", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
prop = propeller(v("D"), int(d["blades"].value), v("hub_d"), v("hub_len"), v("pitch_ratio"), v("bar"), v("skew"), bore_d=v("bore"))
L = 50.0
ann = cq.Workplane("YZ").workplane(offset=-L / 2).circle(v("r_ann_out")).circle(v("r_ann_in")).extrude(L)
cell, cw = v("cell"), v("cell_wall")
dx, dy = cell + cw, (cell + cw) * math.sqrt(3) / 2
pts = []
for j in range(-8, 9):
    for i in range(-8, 9):
        x, y = i * dx + (dx / 2 if j % 2 else 0.0), j * dy
        if v("r_ann_in") - cell <= math.hypot(x, y) <= v("r_ann_out") + cell:
            pts.append((x, y))
pk = cq.Workplane("YZ").workplane(offset=-L / 2).pushPoints(pts).polygon(6, cell * 2 / math.sqrt(3)).extrude(L).intersect(ann)
SHAPE = cq.Workplane("XY").add(prop.cut(pk).val())

part = Part(
    slug="velo3d-cuni30-low-noise-uuv-propeller", sources=S, dims=d,
    name="Low-noise underwater-vehicle propeller in CuNi30 with a porous honeycomb interior (VELO3D, LPBF)",
    catalog_id="velo3d-cuni30-low-noise-uuv-propeller",
    material="CuNi 70/30 (C71500)",
    process="LPBF (VELO3D), CuNi30",
    grade="D",
    grade_reason="S1 states the alloy (CuNi30), the process and the honeycomb interior but no size or blade count; a 250 mm five-blade skewed propeller is drawn "
                 "with a honeycomb-filled hub (the source does not say where the honeycomb is).",
    plausible=["diameter, blade count, pitch, skew", "the honeycomb in the hub's annulus (S1: 'interior'; could extend into the blades)", "5 mm cells with 0.8 mm walls"],
    pins_down=["a propeller of an underwater vehicle with a porous honeycomb interior to damp vibration and noise from the hub and shaft (S1)", "CuNi30 by VELO3D powder bed fusion (S1)"],
    still_guessed=["every dimension", "where the honeycomb sits", "cell type and size"],
    min_wall=0.8, min_hole=4.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Propeller of an underwater vehicle; the honeycomb interior damps vibration from the hub and shaft, for low acoustic signature (S1).",
    method="propeller() from the shared library (250 mm, five skewed blades, P/D 1.2, EAR 0.55) on a bored hub; an annulus of the hub (13 to 24 mm radius, 50 mm long) is "
           "cut away except for hexagonal cell walls (5 mm cells, 0.8 mm walls), so the honeycomb is closed inside the hub.",
    section_suggestion="the hub with its honeycomb (60 mm across, 70 mm long): a full-size 11 mm axial slice of the honeycomb annulus fits T3; the whole propeller at 0.16x fits T3",
    print_note="The propeller is 250 mm across; at about 0.16x it fits T3 whole, too small for the honeycomb. A full-size 11 mm-thick slice through the hub's honeycomb annulus "
               "(about 60 x 70 mm) fits T3 and tests 0.8 mm walls in a copper alloy (a reflective powder for a fiber laser).",
    notes="The honeycomb cells are closed inside the hub, so powder removal needs openings that the model does not draw.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
