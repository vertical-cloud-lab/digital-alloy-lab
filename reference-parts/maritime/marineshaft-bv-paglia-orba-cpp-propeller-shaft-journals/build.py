"""Propeller shaft (Ø1058/421 x 18,875 mm, with its twin tube) of Corsica Linea's ferry M/F Paglia Orba, bent in January
2021 at Bastia, which MarineShaft cold straightened in Denmark and whose bearing journals it restored by laser cladding;
NDT by an independent third party under a Bureau Veritas surveyor's supervision, and a pressure test of the twin tube
witnessed by Kongsberg (article of April 2026). Grade D: the source (S1) states the two diameters and the length, the
shaft's envelope, but not the flange, bore or journals, so a typical controllable-pitch propeller shaft of that envelope
is drawn. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from marine_shapes import propeller_shaft  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Class-Approved Cold Straightening: A Proven Alternative to Replacement", "FineEngineering Magazine (written in "
           "MarineShaft's voice)", "2026-04-24", "https://fineeng.eu/?p=41903", "copyrighted, cited only",
           "'The case involved the ferry M/F Paglia Orba, operated by Corsica Linea SAS', 'which sustained damage during port entry "
           "in Bastia in January 2021'; drydocked at CMR Tunisia Ship Repairs; 'severe damage to both the propeller shaft and the "
           "intermediate shaft'; 'a deflection of 7.7 degrees' on the nearly 19 m propeller shaft; 'Cold straightening and repair "
           "of one intermediate shaft (Ø390 x 7,450 mm)'; 'Cold straightening and repair of one propeller shaft (Ø1058/421 x "
           "18,875 mm), including twin tube'; 'Restoration of bearing journals using laser cladding'; NDT in Denmark 'by an "
           "independent third party' 'under supervision of a Bureau Veritas (BV) surveyor'; 'a pressure test of the twin tube was "
           "carried out' 'witnessed by the original equipment manufacturer, Kongsberg'; 'both shafts were successfully restored to "
           "full class-approved condition'"),
]
d = {
    "D": Dim(421.0, "S1 stated: Ø1058/421, read as the shaft body's 421 mm", "stated"),
    "flange_od": Dim(1058.0, "S1 stated: Ø1058/421, read as the 1,058 mm flange for the controllable-pitch hub", "stated"),
    "L": Dim(18875.0, "S1 stated: 18,875 mm long", "stated"),
    "flange_t": Dim(200.0, "est.: hub flange thickness, about 0.2 of its diameter", "+-40 %"),
    "bore": Dim(150.0, "est.: central bore for the twin (oil distribution) tube of a controllable-pitch propeller; S1 names the "
                       "twin tube", "+-30 %"),
}
v = lambda k: float(d[k].value)
SHAPE = propeller_shaft(v("D"), v("L"), aft_flange=(v("flange_od"), v("flange_t")), bore=v("bore"))

part = Part(
    slug="marineshaft-bv-paglia-orba-cpp-propeller-shaft-journals", sources=S, dims=d,
    name="Controllable-pitch propeller shaft (Ø1058/421 x 18,875 mm) of the ferry M/F Paglia Orba, cold straightened, bearing "
         "journals restored by laser cladding (Bureau Veritas survey)",
    catalog_id="marineshaft-bv-paglia-orba-cpp-propeller-shaft-journals",
    material="HSLA steel",
    process="Powder laser cladding (DED) of the bearing journals after cold straightening; machined after cladding",
    grade="D",
    grade_reason="S1 states the two diameters and the length (the shaft's envelope) but not the flange's thickness, the bore or "
                 "the journals, so a typical controllable-pitch propeller shaft of that envelope is drawn (a stated envelope and a "
                 "plausible shape).",
    plausible=["Ø1058/421 read as an aft hub flange of 1,058 mm on a 421 mm shaft; S1 gives the two numbers without labels",
               "a 200 mm flange and a 150 mm central bore for the twin tube (not stated)",
               "a plain forward end (the coupling to the intermediate shaft is not described)",
               "journals drawn at the body diameter; their positions and sizes are not stated",
               "forged steel drawn as HSLA steel (7.85 g/cm3); not stated"],
    pins_down=["the propeller shaft of Corsica Linea's ferry M/F Paglia Orba, Ø1058/421 x 18,875 mm, with a twin tube (S1)",
               "bent in January 2021 at Bastia (S1 gives 'a deflection of 7.7 degrees'); cold straightened, and its bearing journals "
               "restored by laser cladding (S1)",
               "NDT by an independent third party under a Bureau Veritas surveyor; the twin tube pressure-tested with Kongsberg as "
               "witness; restored 'to full class-approved condition' (S1)"],
    still_guessed=["the flange thickness and the bore", "the journals' positions", "the cladding alloy and layers", "the shaft's steel"],
    min_wall=None, min_hole=150.0,
    section_axis="y", section_at=0.0, view=(0.4, -1.0, 0.45),
    role="Propeller (tail) shaft of a ferry's controllable-pitch propeller: it carries the propeller hub on its aft flange and, "
         "inside its bore, the twin tube that feeds the hub's pitch-control oil (S1 names the twin tube and Kongsberg, the propeller's maker).",
    method="One profile revolved with marine_shapes.propeller_shaft(): a 421 mm shaft 18,875 mm long with a 1,058 mm aft flange and "
           "a 150 mm central bore. The clad journals were machined back to size, so they lie inside the drawn surface and are not "
           "marked.",
    section_suggestion="a full-size 11 mm slab through a clad journal (cladding over the shaft steel, about 100 x 40 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of a clad journal (cladding over steel, up to 110 x 49 x 11 mm) fits "
               "T3; the part itself is a laser-cladding repair.",
    notes="The same job cold straightened the intermediate shaft (Ø390 x 7,450 mm, S1); S1 does not say that it was clad, so it is "
          "not cataloged. S1 is written in MarineShaft's voice in a trade magazine and gives no repair duration. A 7.7 degree "
          "deflection is S1's figure.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
