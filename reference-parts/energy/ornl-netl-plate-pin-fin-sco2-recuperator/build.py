"""ORNL / NETL 5 kW plate pin-fin sCO2 recuperator prototype (LPBF, optimized near 1 kg). Reconstruction for issue 578
(grade D): the design-optimization paper (S1) gives the duty (5 kW), pressures (9 MPa hot, 25 MPa cold), hot-side
temperature (800 K), the 0.3 mm minimum feature assumed and a mass near 1 kg; no drawing was read. This model is a
representative sector (about a quarter of the mass) with pins drawn at 0.8 mm, not the optimized sub-mm pattern. Run through
the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design optimization of an additively manufactured prototype recuperator for supercritical CO2 power cycles",
           "Energy (Elsevier)", "2022", "https://doi.org/10.1016/j.energy.2022.123961", "copyrighted, cited only",
           "5 kW plate pin-fin counterflow recuperator; optimized mass near 1 kg; hot side 9 MPa at 800 K, cold side 25 MPa; LPBF minimum feature 0.3 mm assumed; manufactured at ORNL, tested at NETL; read through the Edison literature answer"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "duty_kw": Dim(5.0, "S1 (stated)", "0", unit="kW"),
    "mass_kg": Dim(1.0, "S1 (stated: optimized design near 1 kg for the full unit)", "+-0.3", unit="kg"),
    "min_feature": Dim(0.3, "S1 (stated LPBF minimum feature assumed in the optimization)", "0"),
    "core_x": Dim(56.0, "est.: representative sector, not the full recuperator", "+-40 %"),
    "core_y": Dim(40.0, "est.", "+-40 %"),
    "layers": Dim(6, "est.: three hot and three cold plates", "+-4", unit="count"),
    "layer_pitch": Dim(3.4, "est.", "+-1"),
    "void_h": Dim(2.0, "est.", "+-0.8"),
    "pin_dia": Dim(0.8, "est.: drawn at 0.8 mm for a representative field (S1 optimizes sub-mm pins)", "+-0.4"),
    "pin_pitch": Dim(2.0, "est.", "+-0.8"),
}
X, Y = d["core_x"].value, d["core_y"].value
nl, lp, vh = int(d["layers"].value), d["layer_pitch"].value, d["void_h"].value
dp, pp = d["pin_dia"].value, d["pin_pitch"].value
Z = nl * lp + 1.4
core = cq.Workplane("XY").box(X, Y, Z, centered=False)
V = cq.Vector


def layer_z(k):
    return 0.7 + k * lp + (lp - vh) / 2


voids, fields = [], []
for k in range(nl):
    z = layer_z(k)
    if k % 2 == 0:  # hot layers: flow along x (open at both x faces), y band 6..Y-6
        x0, x1, y0, y1 = -1.0, X + 1.0, 6.0, Y - 6.0
    else:           # cold layers: flow along y, x band 8..X-8
        x0, x1, y0, y1 = 8.0, X - 8.0, -1.0, Y + 1.0
    voids.append(cq.Solid.makeBox(x1 - x0, y1 - y0, vh, V(x0, y0, z)))
    pins = []
    nx, ny = int((max(x0, 0) - 0 + (min(x1, X) - max(x0, 0))) / pp), int((min(y1, Y) - max(y0, 0)) / pp)
    xa, ya = max(x0, 0.0), max(y0, 0.0)
    for i in range(int((min(x1, X) - xa) / pp) ):
        for j in range(int((min(y1, Y) - ya) / pp)):
            px = xa + (i + 0.5) * pp + (0.5 * pp * 0.5 if j % 2 else 0.0)
            py = ya + (j + 0.5) * pp
            if px < min(x1, X) - 0.5:
                pins.append(cq.Solid.makeCylinder(dp / 2, vh + 0.8, V(px, py, z - 0.4)))
    fields.append(pins)
core = core.cut(cq.Workplane().add(cq.Compound.makeCompound(voids)))
for pins in fields:
    core = core.union(cq.Workplane().add(cq.Compound.makeCompound(pins)))

part = Part(
    slug="ornl-netl-plate-pin-fin-sco2-recuperator",
    name="ORNL/NETL plate pin-fin sCO2 recuperator (5 kW prototype, LPBF), representative sector",
    catalog_id="ornl-netl-plate-pin-fin-sco2-recuperator",
    material="Steel (grade not stated)",
    process="LPBF (minimum feature 0.3 mm assumed)",
    grade="D",
    grade_reason="S1 gives the duty (5 kW), the stream conditions, the optimized mass near 1 kg and the 0.3 mm minimum feature, but no drawing or dimension was read. The modeled core is a representative sector of six plates with a 0.8 mm staggered pin field and crossflow layers.",
    sources=S,
    dims=d,
    plausible=["56 x 40 x 21.8 mm sector, about a quarter of the 1 kg unit's mass", "three hot plates (flow along x) and three cold plates (flow along y), 2.0 mm gaps on a 3.4 mm pitch", "0.8 mm round pins on a 2.0 mm staggered pitch (the optimized design is sub-millimeter)", "no headers, ports or pressure shell; alloy not stated (steel density used)"],
    pins_down=["5 kW counterflow plate pin-fin recuperator for sCO2 (S1)", "hot side 9 MPa at 800 K, cold side 25 MPa (S1)", "optimized mass near 1 kg; LPBF minimum feature 0.3 mm assumed (S1)", "manufactured at ORNL, tested at NETL (S1)"],
    still_guessed=["plate size, count and gap", "pin shape, diameter and layout", "headers and ports", "alloy"],
    min_wall=round(pp - dp, 2) if False else 1.4,
    min_hole=round(pp - dp, 2),
    section_axis="y",
    section_at=20.0,
    view=(1.0, -1.1, 0.8),
    role="Recuperator of a 5 kW-scale supercritical-CO2 power cycle: pin-fin plates pass heat from 9 MPa hot CO2 to 25 MPa cold CO2 in a small, light (about 1 kg) printed core (S1).",
    method="""
1. S1 gives the duty, pressures, the 800 K hot side, a mass near 1 kg and the 0.3 mm minimum feature of the LPBF assumption.
2. A representative sector (56 x 40 mm) has six 2.0 mm gaps: hot gaps open at the x faces, cold gaps at the y faces; 0.8 mm
   pins on a 2.0 mm staggered pitch fill each gap.
3. The sector is about a quarter of the 1 kg unit by mass; headers, ports and the shell are not modeled.
""",
    section_suggestion="a 40 x 40 x 11 mm slab (three layers) through the pin fields, full size on the T3 plate",
    print_note="""
The sector (56 x 40 x 22 mm) does not fit T3's 11 mm height; print a full-size 40 x 40 x 11 mm slab of three layers.
0.8 mm pins with 1.2 mm clear spaces are at FT-1's wall (0.4 mm) and powder-clearing (0.8 mm) thresholds. The real design
assumes 0.3 mm features, below FT-1's resolution.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(core.val()), HERE, tol=0.03, angtol=0.2)
