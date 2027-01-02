"""Two stainless steel propeller shafts, Ø120 x 3,190 mm, of MT Keilir, Iceland's only oil tanker, whose corroded
journals MarineShaft machined down and rebuilt to their original size by laser cladding with Inconel 625 powder,
after straightening a small deflection, in eight days (press release, image dated December 2021). Grade D: the source
(S1) states each shaft's envelope but not its cone, ends or journals, so a plain shaft with a typical propeller cone
is drawn. One shaft is drawn. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import propeller_shaft  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Tanker Propeller Shaft Repair", "Ship Technology (MarineShaft press release)",
           "undated (feature image uploaded 2021-12)",
           "https://www.ship-technology.com/contractors/data//pressreleases/tanker-propeller-shaft-repair",
           "copyrighted, cited only",
           "'MT Keilir is the only oil tanker in Iceland'; 'The vessel has two stainless steel propeller shafts with a diameter of Ø120 x "
           "3190 mm long.'; both shafts corroded under the seals; the superintendent knew of MarineShaft's 'class-approved repair "
           "capabilities'; run-out test showed a minor deflection on both; 'The shafts were put straight'; 'the journal areas were "
           "machined down and rebuilt by laser cladding using Inconel 625 powder'; 'In only eight days, MarineShaft completed this repair job.'"),
]
d = {
    "D": Dim(120.0, "S1 stated: Ø120 mm", "+-0 (stated)"),
    "L": Dim(3190.0, "S1 stated: 3,190 mm long", "+-0 (stated)"),
    "cone_len": Dim(240.0, "est.: propeller cone about 2 shaft diameters", "+-25 %"),
    "taper": Dim(1 / 12, "est.: 1:12 on diameter, a common propeller-cone taper", "1:10 to 1:15", unit="ratio"),
    "nut_d": Dim(72.0, "est.: threaded end for the propeller nut, about 0.6 D", "+-20 %"),
    "nut_len": Dim(42.0, "est.", "+-30 %"),
    "layer_t": Dim(0.8, "est.: 0.8 mm per layer, MarineShaft's figure in other case notes", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = cq.Workplane("XY").add(propeller_shaft(v("D"), v("L"), cone_len=v("cone_len"), taper=v("taper"), nut_d=v("nut_d"),
                                               nut_len=v("nut_len")).val())

part = Part(
    slug="marineshaft-keilir-tanker-propeller-shafts-in625", sources=S, dims=d,
    name="Stainless steel propeller shaft (one of two) of the oil tanker MT Keilir, Ø120 x 3,190 mm, corroded journals rebuilt with "
         "Inconel 625 by laser cladding (about 2021)",
    catalog_id="marineshaft-keilir-tanker-propeller-shafts-in625",
    material="316L",
    process="Straightening, then powder laser cladding (DED) of Inconel 625 on the journals, machined to the original size",
    grade="D",
    grade_reason="S1 states each shaft's envelope (Ø120 x 3,190 mm) and the cladding; the cone, ends and journals are not described, "
                 "so a plain shaft with a typical propeller cone is drawn (the stated envelope and a plausible shape).",
    plausible=["a 1:12 propeller cone and a nut end; the forward end drawn plain", "the journals' positions and lengths (not stated)",
               "stainless steel drawn at 316L's density (7.95 g/cm3); the grade is not stated"],
    pins_down=["two stainless steel propeller shafts, Ø120 x 3,190 mm (S1)", "corroded journals machined down and rebuilt to the "
               "original size by laser cladding with Inconel 625 powder, after straightening (S1)", "eight days (S1)"],
    still_guessed=["the cone, the ends and where the journals are", "the number of layers", "the class society (S1 names none)"],
    min_wall=36.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.5, -1.0, 0.5),
    role="Port or starboard propeller shaft of a small twin-screw tanker; its journals under the seals had corroded (S1).",
    method="A plain shaft at the stated 120 mm diameter and 3,190 mm length (S1), with a typical 1:12 propeller cone and nut end. The "
           "Inconel 625 cladding was machined back to the original size, so it lies inside the drawn surface and is not marked. One of "
           "the two shafts is drawn.",
    section_suggestion="the shaft is 120 mm across; a full-size 11 mm radial slab through a clad journal (Inconel 625 over stainless steel, about 60 x 20 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of the clad journal (Inconel 625 over stainless steel, up to "
               "110 x 20 x 11 mm) fits T3; the part itself is a laser-cladding repair, not powder bed.",
    notes="S1 says the superintendent knew of MarineShaft's class-approved capabilities but names no class society for this job.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
