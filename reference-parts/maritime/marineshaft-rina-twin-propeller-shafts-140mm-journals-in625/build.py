"""Two propeller shafts (port and starboard) whose worn bearing journals MarineShaft rebuilt with two layers of
Inconel 625 by laser cladding and machined to Ø140.0 mm, after cold straightening the bent one, under a repair plan
approved by RINA (docking at a German shipyard; case note of December 2025). Grade D: the source (S1) states the
journals' final diameter, the clad material and the layer count, but not the shafts' length or ends, so those are
typical values. One shaft is drawn. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import propeller_shaft  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Fast and permanent propeller shaft repair - class-approved techniques", "Cyprus Shipping News (MarineShaft's case note)",
           "2025-12-02", "https://cyprusshippingnews.com/2025/12/02/fast-and-permanent-propeller-shaft-repair-class-approved-techniques/",
           "copyrighted, cited only",
           "two damaged propeller shafts received with their propellers and couplings during docking at a German shipyard; crack detection; repair plan "
           "approved by RINA; one shaft bent, cold straightened and inspected again; bearing journals machined and rebuilt with two layers of "
           "Inconel 625 by laser cladding, then 'machined to their final dimension of Ø140.0 mm'; coupling flange face re-machined; STB and PS "
           "propellers welded, ground and polished; 9 working days"),
]
d = {
    "D": Dim(140.0, "S1 stated: journals machined to a final Ø140.0 mm (the shaft is drawn at the journal diameter)", "+-0 (stated)"),
    "n_layers": Dim(2, "S1 stated: two layers of Inconel 625", "stated", unit="count"),
    "layer_t": Dim(0.8, "est.: 0.8 mm per layer, MarineShaft's figure in other case notes", "+-0.3 mm"),
    "L": Dim(4500.0, "est.: a twin-screw propeller shaft of a small vessel (not stated)", "+-50 %"),
    "cone_len": Dim(280.0, "est.: propeller cone about 2 shaft diameters", "+-25 %"),
    "taper": Dim(1 / 12, "est.: 1:12 on diameter, a common propeller-cone taper", "1:10 to 1:15", unit="ratio"),
    "nut_d": Dim(85.0, "est.: threaded end for the propeller nut, about 0.6 D", "+-20 %"),
    "nut_len": Dim(50.0, "est.", "+-30 %"),
}
v = lambda k: float(d[k].value)
SHAPE = cq.Workplane("XY").add(propeller_shaft(v("D"), v("L"), cone_len=v("cone_len"), taper=v("taper"), nut_d=v("nut_d"),
                                               nut_len=v("nut_len")).val())

part = Part(
    slug="marineshaft-rina-twin-propeller-shafts-140mm-journals-in625", sources=S, dims=d,
    name="Propeller shaft (one of two), bearing journals rebuilt with Inconel 625 by laser cladding and machined to Ø140.0 mm (RINA-approved repair plan, 2025)",
    catalog_id="marineshaft-rina-twin-propeller-shafts-140mm-journals-in625",
    material="HSLA steel",
    process="Cold straightening (one shaft), then powder laser cladding (DED) of Inconel 625, two layers, on the bearing journals; machined to Ø140.0 mm",
    grade="D",
    grade_reason="S1 states the journals' final diameter and the cladding but not the shafts' length, cone or coupling end, so a plain shaft of a "
                 "typical length is drawn at the journal diameter (a stated dimension and a plausible shape).",
    plausible=["4.5 m long (not stated)", "the whole shaft drawn at the 140 mm journal diameter (steps between journals not described)",
               "a 1:12 propeller cone and a nut end; the coupling (a separate part with the re-machined flange face) is not drawn",
               "shaft steel drawn as HSLA steel (7.85 g/cm3); the grade is not stated"],
    pins_down=["two propeller shafts, port and starboard, received with propellers and couplings (S1)", "bearing journals rebuilt with two layers of Inconel 625 by laser cladding and machined to Ø140.0 mm (S1)",
               "RINA approved the repair plan; the bent shaft was cold straightened and inspected again; 9 working days (S1)"],
    still_guessed=["the shafts' length, cone and coupling end", "how many journals and where", "the vessel and the shipyard (not named)"],
    min_wall=42.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.5, -1.0, 0.5),
    role="Port or starboard propeller shaft of a twin-screw vessel (not named); its worn bearing journals were rebuilt by laser cladding (S1).",
    method="A plain shaft drawn at the stated journal diameter (140.0 mm, S1) and an estimated 4.5 m length, with a typical 1:12 propeller cone "
           "and nut end. The two clad layers (about 1.6 mm of Inconel 625) were machined to the final 140.0 mm, so they lie inside the drawn "
           "surface and are not marked. One of the two shafts is drawn.",
    section_suggestion="the shaft is 140 mm across; a full-size 11 mm radial slab through a clad journal (Inconel 625 over steel, about 100 x 20 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of the clad zone (two Inconel 625 layers over a few millimeters of steel, up to "
               "110 x 20 x 11 mm) fits T3; the part itself is a laser-cladding repair, not powder bed.",
    notes="The same job welded, ground and polished both propellers (S1); that is a conventional repair and is not cataloged.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
