"""Port and starboard propeller shafts (each 200 mm x 8,535 mm) of a car carrier, cold straightened and laser clad
with two layers of Inconel 625 on their journals and coupling ends by MarineShaft, under a repair plan approved by
Bureau Veritas. Grade D: the source (S1, a MarineShaft press release) states each shaft's diameter and length, the
clad material and the layer count; the cone, nut end and coupling end are typical values. One shaft is drawn.
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import propeller_shaft  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Class-approved laser cladding (MarineShaft press release)", "Ship Technology (GlobalData)",
           "undated (its image's path suggests 2023; page seen 2026-12-18)",
           "https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/class-approved-laser-cladding/",
           "copyrighted, cited only",
           "'the cold straightening and laser cladding of two propeller shafts', 'Ø200, x 8535mm, belonging to a car carrier'; PS and STB shafts "
           "with wear and minor deflection; repair plan approved by BV; journals and coupling ends machined after cold straightening, then two "
           "layers of Inconel 625; MarineShaft says it has full class approval for laser cladding on various materials. Read with a fetch tool "
           "because the page refuses the runner"),
]
d = {
    "D": Dim(200.0, "S1 stated: Ø200 mm", "+-0 (stated)"),
    "L": Dim(8535.0, "S1 stated: 8,535 mm long", "+-0 (stated)"),
    "n_layers": Dim(2, "S1 stated: two layers of Inconel 625", "stated", unit="count"),
    "layer_t": Dim(0.8, "est.: 0.8 mm per layer, MarineShaft's figure in other case notes", "+-0.3 mm"),
    "cone_len": Dim(400.0, "est.: propeller cone about 2 shaft diameters", "+-25 %"),
    "taper": Dim(1 / 12, "est.: 1:12 on diameter, a common propeller-cone taper", "1:10 to 1:15", unit="ratio"),
    "nut_d": Dim(120.0, "est.: threaded end for the propeller nut, about 0.6 D", "+-20 %"),
    "nut_len": Dim(70.0, "est.", "+-30 %"),
}
v = lambda k: float(d[k].value)
SHAPE = cq.Workplane("XY").add(propeller_shaft(v("D"), v("L"), cone_len=v("cone_len"), taper=v("taper"), nut_d=v("nut_d"),
                                               nut_len=v("nut_len")).val())

part = Part(
    slug="marineshaft-bv-car-carrier-propeller-shafts-in625", sources=S, dims=d,
    name="Propeller shaft (one of two, Ø200 x 8,535 mm) of a car carrier, journals and coupling end rebuilt with Inconel 625 by laser cladding (BV-approved repair plan)",
    catalog_id="marineshaft-bv-car-carrier-propeller-shafts-in625",
    material="HSLA steel",
    process="Cold straightening, then powder laser cladding (DED) of Inconel 625, two layers, on the journals and coupling ends; machined",
    grade="D",
    grade_reason="S1 states each shaft's envelope (Ø200 x 8,535 mm) and the cladding; the cone, nut end, coupling end and where the journals are "
                 "are not described, so a plain shaft with a typical propeller cone is drawn (the stated envelope and a plausible shape).",
    plausible=["a 1:12 propeller cone 400 mm long and a 120 mm nut end", "a plain forward coupling end (for a sleeve coupling; not described)",
               "no journals, liners or keyways drawn (the clad journals were machined back to the shaft's size)",
               "shaft steel drawn as HSLA steel (7.85 g/cm3); the grade is not stated"],
    pins_down=["two shafts, port and starboard, each Ø200 x 8,535 mm (S1)", "cold straightened, then two layers of Inconel 625 laser clad on the journals and coupling ends (S1)",
               "Bureau Veritas approved the repair plan (S1)"],
    still_guessed=["the cone, nut end and coupling end", "where the journals are and how long", "the vessel (not named) and the date"],
    min_wall=60.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.5, -1.0, 0.5),
    role="Port or starboard propeller shaft of a car carrier (not named); its worn journals and coupling ends were rebuilt by laser cladding (S1).",
    method="A plain shaft at the stated diameter and length (S1) with a typical 1:12 propeller cone and nut end at the aft end and a plain "
           "coupling end forward. The two clad layers (about 1.6 mm of Inconel 625) were machined back to size, so they lie inside the drawn "
           "surface and are not marked. The two shafts are the same size; one is drawn.",
    section_suggestion="the shaft is 200 mm across and 8.5 m long; a full-size 11 mm radial slab through the clad journal (Inconel 625 over steel, about 100 x 20 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of the clad zone (two Inconel 625 layers over a few millimeters of steel, up to "
               "110 x 20 x 11 mm) fits T3; the part itself is a laser-cladding repair, not powder bed.",
    notes="Car carriers usually have one shaft; this one has port and starboard shafts (S1), so it may be a smaller ro-ro type. Not named.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
