"""One of the two stainless steel propeller shafts, each more than 20 m long, of the Danish Navy frigate HDMS Peter
Willemoes (an Iver Huitfeldt-class frigate), whose worn aft bearing journals MarineShaft repaired with its laser cladding equipment, after cold
straightening the shaft that showed deflection (news item of November 2020). Grade D: the source (S1) gives only the
length (more than 20 m) and the material, so a flanged hollow shaft of typical proportions is drawn. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import propeller_shaft  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "MarineShaft Carries Out Navy Repairs", "The Maritime Executive (MarineShaft corporate news)", "2020-11-06",
           "https://maritime-executive.com/corporate/marineshaft-carries-out-navy-repairs",
           "copyrighted, cited only",
           "Danish Navy, 'HDMS Peter Willemoes F363' (as written; see S2): 'Repair of two stainless steel propeller shafts measuring each more than 20 "
           "meters.'; one shaft showed deflection after run-out measurement and was cold straightened; 'Both propeller shafts had "
           "suffered from wear on the aft bearing journals.'; 'These damages we repaired fast and efficiently using the laser cladding "
           "equipment.' The same item describes micro welding on HMS Protector's propeller shaft coupling end (not additive)"),
    Source("S2", "Iver Huitfeldt-class frigate", "Wikipedia", "accessed 2026-12-18",
           "https://en.wikipedia.org/wiki/Iver_Huitfeldt-class_frigate", "CC BY-SA 4.0 (text)",
           "infobox: four MTU 8000 20V M70 diesels, 8.2 MW each, two shafts (CODAD); the ships are Iver Huitfeldt (F361), Peter "
           "Willemoes (F362) and Niels Juel (F363), so S1's 'F363' does not match the name; the name is taken as right"),
]
d = {
    "L": Dim(20500.0, "S1 stated: each shaft 'more than 20 meters'; drawn at 20.5 m", "+0 to +20 %"),
    "D": Dim(450.0, "est.: 16.4 MW per shaft (two of the four 8.2 MW diesels, S2) at about 200 rpm (not stated) needs roughly "
                    "450 mm in stainless steel", "+-25 %"),
    "bore": Dim(180.0, "est.: a hollow shaft, as for a controllable-pitch propeller's oil tube (the propeller type is not stated)",
                "0 to 250 mm"),
    "aft_fl_od": Dim(850.0, "est.: aft flange for the propeller hub", "+-25 %"),
    "aft_fl_t": Dim(110.0, "est.", "+-30 %"),
    "fwd_fl_od": Dim(800.0, "est.: forward coupling flange", "+-25 %"),
    "fwd_fl_t": Dim(100.0, "est.", "+-30 %"),
}
v = lambda k: float(d[k].value)
SHAPE = cq.Workplane("XY").add(propeller_shaft(v("D"), v("L"), fwd_flange=(v("fwd_fl_od"), v("fwd_fl_t")),
                                               aft_flange=(v("aft_fl_od"), v("aft_fl_t")), bore=v("bore")).val())

part = Part(
    slug="marineshaft-hdms-peter-willemoes-propeller-shafts", sources=S, dims=d,
    name="Stainless steel propeller shaft (one of two, over 20 m) of the Danish frigate HDMS Peter Willemoes, worn aft "
         "bearing journals repaired by laser cladding (2020)",
    catalog_id="marineshaft-hdms-peter-willemoes-propeller-shafts",
    material="316L",
    process="Cold straightening (one shaft), then laser cladding (DED) of the worn aft bearing journals; machined",
    grade="D",
    grade_reason="S1 gives the material and a length of more than 20 m, nothing else, so a flanged hollow shaft of typical "
                 "proportions is drawn (part of an envelope and a plausible shape).",
    plausible=["450 mm across with a 180 mm bore, flanged at both ends (not stated)", "20.5 m long (S1: more than 20 m)",
               "the journals not marked (their position and length are not stated)",
               "stainless steel drawn at 316L's density (7.95 g/cm3); the grade is not stated"],
    pins_down=["two stainless steel propeller shafts of HDMS Peter Willemoes, each more than 20 m (S1)",
               "worn aft bearing journals repaired with laser cladding; one shaft cold straightened (S1)",
               "the class has two shafts driven by four 8.2 MW diesels (S2)"],
    still_guessed=["the diameter, bore, flanges and journals", "the cladding alloy and the number of layers (S1 names neither)",
                   "the propeller type (fixed or controllable pitch)"],
    min_wall=135.0, min_hole=180.0,
    section_axis="y", section_at=0.0, view=(0.5, -1.0, 0.5),
    role="Port or starboard propeller shaft of an Iver Huitfeldt-class frigate (S1, S2).",
    method="A hollow shaft with flanges at both ends, 20.5 m long (S1 says more than 20 m), at an estimated 450 mm diameter sized from "
           "the power per shaft. The laser-clad aft bearing journals were machined back to size and are not marked. One shaft is drawn.",
    section_suggestion="the shaft is about 450 mm across; a full-size 11 mm radial slab through the clad aft journal (cladding over stainless steel, about 100 x 30 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of a clad journal (up to 110 x 49 x 11 mm) fits T3; the part itself "
               "is a laser-cladding repair.",
    notes="A naval surface combatant's propulsion part, but not a weapon and not nuclear. The same item reports micro welding on HMS "
          "Protector's shaft coupling end and machining of its blades' sealing surfaces, which are not additive. S1 gives the pennant "
          "number F363, which belongs to Niels Juel (S2); the ship is identified by name.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
