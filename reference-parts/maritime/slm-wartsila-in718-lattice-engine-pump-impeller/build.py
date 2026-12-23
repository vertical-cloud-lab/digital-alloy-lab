"""Pump impeller for a Wärtsilä marine engine, printed by SLM Solutions in IN718 on an SLM 280 PS with an internal
lattice aligned with the axis of rotation and kept rotationally symmetric for balance (beam thickness set from stress
results). Tested for more than 500 hours in a real-scale laboratory engine at different loads, 120 °C and over
2,600 rpm, with no sign of wear or defects (SME, June 2023). Grade D: no photo or dimension is published; this is a
typical closed impeller of an engine-driven pump, sized to fit the SLM 280's 280 mm plate, with the lattice drawn as
axial struts in a cavity inside the back disc. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import closed_impeller  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Creating cutting-edge AM impellers for the marine industry", "SME (article by SLM Solutions)", "2023-06-14",
           "https://www.sme.org/technologies/articles/2023/june/creating-cutting-edge-am-impellers-for-the-marine-industry/",
           "copyrighted, cited only",
           "Wärtsilä needed a robust pump impeller; IN718 on an SLM 280 PS; a lattice inside the impeller aligned with the "
           "cylindrical axis and rotationally symmetric; tested more than 500 h in a real-scale laboratory engine at different "
           "loads, 120 °C and over 2,600 rpm, no wear or defects; early testing phase. No dimension or photo of the part"),
    Source("S2", "SLM 280 Production Series (build envelope 280 x 280 x 365 mm)", "SLM Solutions", "accessed 2026-12",
           "https://web.archive.org/web/20200806182545/https://www.slm-solutions.com/en/products/machines/slmr280-production-series/", "copyrighted, cited only (as indexed by a web search)",
           "the 280 x 280 mm build area that bounds the impeller's diameter"),
]
d = {
    "D2": Dim(200.0, "est.: outlet diameter of an engine-driven pump impeller, under the SLM 280's 280 mm plate (S2)", "+-35 %"),
    "b2": Dim(16.0, "est.: outlet width, 0.08 D2", "+-30 %"),
    "eye_d": Dim(100.0, "est.: eye diameter", "+-25 %"),
    "hub_d": Dim(60.0, "est.: hub diameter", "+-25 %"),
    "bore": Dim(25.0, "est.: shaft bore", "+-8 mm"),
    "blades": Dim(7, "est.: seven backward-curved blades", "+-2", unit="count"),
    "blade_t": Dim(4.0, "est.: blade thickness", "+-1.5 mm"),
    "back_t": Dim(14.0, "est.: back disc, thickened to hold the lattice (S1: the lattice is inside the impeller)", "+-5 mm"),
    "shroud_t": Dim(4.0, "est.: front shroud", "+-1.5 mm"),
    "cav_h": Dim(8.0, "est.: height of the lattice cavity inside the back disc", "+-3 mm"),
    "strut_d": Dim(3.0, "est.: lattice beams drawn as axial struts (S1: aligned with the cylindrical axis)", "+-1 mm"),
}
v = lambda k: float(d[k].value)
imp = closed_impeller(v("D2"), v("b2"), v("eye_d"), v("hub_d"), int(d["blades"].value), v("blade_t"), v("back_t"),
                      v("shroud_t"), bore_d=v("bore"))
r_in, r_out = v("hub_d") / 2 + 4.0, 0.42 * v("D2")
z0 = (v("back_t") - v("cav_h")) / 2
cav = cq.Workplane("XY").workplane(offset=z0).circle(r_out).circle(r_in).extrude(v("cav_h"))
struts = None
for r, n in ((r_in + 0.22 * (r_out - r_in), 16), (r_in + 0.5 * (r_out - r_in), 20), (r_in + 0.78 * (r_out - r_in), 24)):
    for k in range(n):
        a = 2 * math.pi * k / n
        s = cq.Workplane("XY").workplane(offset=z0 - 0.5).center(r * math.cos(a), r * math.sin(a)).circle(v("strut_d") / 2).extrude(v("cav_h") + 1)
        struts = s if struts is None else struts.union(s)
cav = cav.cut(struts)
SHAPE = cq.Workplane("XY").add(imp.cut(cav).val())
part = Part(
    slug="slm-wartsila-in718-lattice-engine-pump-impeller", sources=S, dims=d,
    name="Pump impeller with an internal lattice for a Wärtsilä marine engine, IN718 LPBF (SLM Solutions, SLM 280 PS)",
    catalog_id="slm-wartsila-in718-lattice-engine-pump-impeller",
    material="IN718",
    process="LPBF on an SLM 280 PS (S1)",
    grade="D",
    grade_reason="S1 gives the alloy, machine, lattice concept and engine test but no photo or dimension; the impeller is a "
                 "typical engine-pump impeller sized under the machine's plate, and the lattice is drawn schematically.",
    plausible=["a closed impeller 200 mm across with seven backward-curved blades (est.)",
               "a lattice cavity inside a 14 mm back disc, with 60 axial struts on three rings (est.)", "a 25 mm shaft bore (est.)"],
    pins_down=["a pump impeller for Wärtsilä's marine engines, in IN718 on an SLM 280 PS (S1)",
               "an internal lattice aligned with the axis of rotation, rotationally symmetric for balance (S1)",
               "more than 500 h in a laboratory engine at 120 °C and over 2,600 rpm, no wear or defects (S1)"],
    still_guessed=["every dimension", "blade count and shape", "the lattice's cell type and where in the impeller it is",
                   "which engine pump it serves (cooling water is a guess from the 120 °C test)"],
    min_wall=3.0, min_hole=3.0,
    section_axis="x", section_at=0.0, view=(0.8, -1.0, 0.9),
    role="Impeller of an engine-driven pump on a Wärtsilä marine engine; the engine and the pumped fluid are not named (S1).",
    method="The shared closed-impeller shape (backward-curved blades between a back disc and a front shroud) at a size that "
           "fits the SLM 280, with a cavity in the back disc spanned by axial struts to stand for the lattice S1 describes.",
    section_suggestion="a 39 mm core of the back disc with its struts fits D40 at full size; or the whole impeller at about 0.25x",
    print_note="About 200 x 200 x 40 mm: too big for FT-1. Whole at about 0.25x on T3 or D40, or a full-size disc of the "
               "back plate's lattice zone, which tests closed IN718 lattice cavities and powder removal.",
    notes="The test conditions are the only requirements published: 120 °C and over 2,600 rpm for more than 500 h. The lattice "
          "is rotationally symmetric so the part stays balanced. No installation is reported.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.08, angtol=0.25)
