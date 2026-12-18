"""CMU / UC Davis micro-pin-array solar receiver panel for direct sCO2 heating, Haynes 282 (LPBF). Reconstruction for issue 578
(grade D): the thesis (S1, via the Edison answer) gives the alloy, the conditions (500 C in, 720 C design out, held 750 C at
200 bar) and the test history, but no panel size; headers, pin core and ports are plausible. Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design of additively manufactured micro-pin array solar thermal receiver panels for sCO2 power cycle (thesis)",
           "as cited by the Edison answer (CMU and UC Davis, with NREL)", "2024", "", "copyrighted, cited only",
           "Haynes 282 panels with headers feeding an internal micro-pin heat-transfer core; 500 C inlet, 720 C design outlet, 200 bar; the second panel (machined and heat treated) held 750 C and 200 bar for 2 h and survived 20 pressure-relief cycles; the first panel failed in hot testing; read through the Edison literature answer"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "panel_x": Dim(76.0, "est.: laboratory receiver panel", "+-40 %"),
    "panel_y": Dim(44.0, "est.", "+-40 %"),
    "panel_z": Dim(9.0, "est.", "+-30 %"),
    "face_t": Dim(1.5, "est.: irradiated-side plate over the pins", "+-0.5"),
    "core_h": Dim(1.6, "plausible: pin height", "+-0.8"),
    "pin_dia": Dim(0.7, "plausible: micro-pin", "+-0.3"),
    "pin_pitch": Dim(1.7, "plausible", "+-0.5"),
    "core_x": Dim(40.0, "est.", "+-30 %"),
    "core_y": Dim(30.0, "est.", "+-30 %"),
    "header_w": Dim(8.0, "est.", "+-3"),
    "header_h": Dim(4.0, "est.: header depth", "+-1.5"),
    "port_dia": Dim(6.0, "est.", "+-2"),
    "inlet_c": Dim(500.0, "S1 (stated)", "0", unit="C"),
    "outlet_c": Dim(720.0, "S1 (stated design outlet)", "0", unit="C"),
    "pressure_bar": Dim(200.0, "S1 (stated)", "0", unit="bar"),
}
X, Y, Z = d["panel_x"].value, d["panel_y"].value, d["panel_z"].value
ft, ch, dp, pp = d["face_t"].value, d["core_h"].value, d["pin_dia"].value, d["pin_pitch"].value
cx, cy, hw, hh, dpo = d["core_x"].value, d["core_y"].value, d["header_w"].value, d["header_h"].value, d["port_dia"].value
V = cq.Vector
panel = cq.Workplane("XY").box(X, Y, Z, centered=(True, True, False))
ztop = Z - ft  # underside of the irradiated plate
core_void = cq.Workplane("XY").box(cx + 2 * hw - 1.0, cy, ch, centered=(True, True, False)).translate((0, 0, ztop - ch))
head_void = [cq.Workplane("XY").box(hw, cy, hh, centered=(True, True, False)).translate((sgn * (cx / 2 + hw / 2), 0, ztop - hh)) for sgn in (-1, 1)]
panel = panel.cut(core_void)
for h in head_void:
    panel = panel.cut(h)
ports = [cq.Workplane("XY").center(sgn * (cx / 2 + hw / 2), 0).circle(dpo / 2).extrude(ztop - hh + 0.5).translate((0, 0, -0.0 - 0.5)) for sgn in (-1, 1)]
for p in ports:
    panel = panel.cut(p)
pins = []
nx, ny = int(cx / pp), int(cy / pp)
for i in range(nx):
    for j in range(ny):
        x = -cx / 2 + (i + 0.5) * pp + (0.25 * pp if j % 2 else 0.0)
        y = -cy / 2 + (j + 0.5) * pp
        if abs(x) < cx / 2 - 0.4:
            pins.append(cq.Solid.makeCylinder(dp / 2, ch + 0.7, V(x, y, ztop - ch - 0.35)))
panel = panel.union(cq.Workplane().add(cq.Compound.makeCompound(pins)))

part = Part(
    slug="cmu-ucdavis-micro-pin-sco2-receiver-panel",
    name="CMU/UC Davis micro-pin-array sCO2 solar receiver panel (Haynes 282, LPBF)",
    catalog_id="cmu-ucdavis-micro-pin-sco2-receiver-panel",
    material="Haynes 282",
    process="LPBF (as reported for the project)",
    grade="D",
    grade_reason="S1 (via the Edison answer) gives the alloy, the 500 C inlet, 720 C design outlet, 200 bar and the hot-test history, but no panel size or drawing was read. The panel, headers, pin core and ports are plausible shapes.",
    sources=S,
    dims=d,
    plausible=["76 x 44 x 9 mm panel with a 1.5 mm irradiated plate", "a 40 x 30 mm pin core 1.6 mm tall with about 400 staggered 0.7 mm pins on a 1.7 mm pitch", "two 8 mm x 4 mm headers with 6 mm ports on the back face", "no flanges, tube stubs or mounting features"],
    pins_down=["micro-pin-array receiver panel with headers feeding an internal pin core, Haynes 282 (S1)", "design 500 C in, 720 C out, 200 bar; second panel held 750 C and 200 bar for 2 h and survived 20 pressure-relief cycles; the first failed hot testing (S1)", "the second panel was machined and heat treated after printing (S1)"],
    still_guessed=["panel size", "pin size, pitch and height", "header and port design", "face-plate thickness"],
    min_wall=ft,
    min_hole=round(pp - dp, 2),
    section_axis="y",
    section_at=0.0,
    view=(0.9, -1.1, 0.9),
    role="Receiver panel of a solar tower that heats supercritical CO2 directly: sunlight falls on the front plate and heats the CO2 flowing through the pin core behind it, from 500 C in to about 720 C out at 200 bar (S1).",
    method="""
1. S1 gives the alloy, conditions and test results; no size.
2. A 76 x 44 x 9 mm panel has a 1.5 mm irradiated plate over a 40 x 30 x 1.6 mm pin core of staggered 0.7 mm pins;
   an 8 x 4 mm header at each end joins the core to a 6 mm port in the back face.
""",
    section_suggestion="the whole panel (76 x 44 x 9 mm), full size on the T3 plate",
    print_note="""
The whole panel (76 x 44 x 9 mm) fits the T3 plate at full size (9 mm is under T3's 11 mm height). Print it flat with the
pin core up or on its edge so the pins stand horizontal; 0.7 mm pins with 1.0 mm gaps are near FT-1's powder-clearing
threshold, so this is a good depowdering test. Haynes 282 is not an FT-1 alloy: use IN718 or 316L for the first print.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(panel.val()), HERE, tol=0.02, angtol=0.2)
