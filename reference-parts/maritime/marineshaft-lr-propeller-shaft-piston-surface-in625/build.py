"""Propeller shaft (539 mm x 17,529 mm) whose damaged piston surface MarineShaft rebuilt with two layers of Inconel
625 by laser cladding, under a repair plan approved by Lloyd's Register; the yoke was replaced at the same time.
Grade D: the source (S1, a MarineShaft press release) states the shaft's diameter and length, the clad material and
the layer count, but not where the piston surface is or anything else about the shaft, so the ends are typical
values. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import propeller_shaft  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "MarineShaft repaired propeller shaft, replaced yoke (MarineShaft press release)", "Ship Technology (GlobalData)",
           "undated (page seen 2026-12-18)", "https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/marineshaft-repaired-propeller-shaft-replaced-yoke/",
           "copyrighted, cited only",
           "'a ship propeller shaft (Ø539 x 17529mm) with damages to the piston surface'; repair plan approved by LR; two layers of Inconel 625 "
           "by laser cladding, machined to the original size; penetrant inspection before machining; independent NDT by FORCE Technology; new "
           "yoke in S355 from the customer's drawings; under 20 working days. Read with a fetch tool because the page refuses the runner"),
]
d = {
    "D": Dim(539.0, "S1 stated: Ø539 mm", "+-0 (stated)"),
    "L": Dim(17529.0, "S1 stated: 17,529 mm long", "+-0 (stated)"),
    "n_layers": Dim(2, "S1 stated: two layers of Inconel 625", "stated", unit="count"),
    "layer_t": Dim(0.8, "est.: 0.8 mm per layer, the figure MarineShaft gives for its laser cladding in other case notes", "+-0.3 mm"),
    "fwd_flange_od": Dim(900.0, "est.: integral forward coupling flange, about 1.7 shaft diameters", "+-15 %"),
    "fwd_flange_t": Dim(110.0, "est.: flange thickness, about 0.2 shaft diameters", "+-20 %"),
    "aft_flange_od": Dim(1000.0, "est.: aft flange for a bolted hub (the replaced yoke suggests a controllable-pitch propeller; our reading)", "+-20 %"),
    "aft_flange_t": Dim(120.0, "est.", "+-20 %"),
    "bore": Dim(150.0, "est.: central bore for a pitch-control oil tube (a controllable-pitch shaft is hollow; not stated)", "+-50 %"),
}
v = lambda k: float(d[k].value)
SHAPE = propeller_shaft(v("D"), v("L"), fwd_flange=(v("fwd_flange_od"), v("fwd_flange_t")),
                        aft_flange=(v("aft_flange_od"), v("aft_flange_t")), bore=v("bore"))
SHAPE = cq.Workplane("XY").add(SHAPE.val())

part = Part(
    slug="marineshaft-lr-propeller-shaft-piston-surface-in625", sources=S, dims=d,
    name="Propeller shaft (Ø539 x 17,529 mm), damaged piston surface rebuilt with two layers of Inconel 625 by laser cladding (LR-approved repair plan)",
    catalog_id="marineshaft-lr-propeller-shaft-piston-surface-in625",
    material="HSLA steel",
    process="Powder laser cladding (DED) of Inconel 625, two layers, on the shaft's piston surface; machined to the original size",
    grade="D",
    grade_reason="S1 states only the envelope (Ø539 x 17,529 mm) and the cladding; where the piston surface is, the shaft's ends and its bore "
                 "are not described, so a plain shaft with typical flanges is drawn (the stated envelope and a plausible shape).",
    plausible=["integral forward and aft flanges (a bolted controllable-pitch hub at the aft end is our reading of the replaced yoke)",
               "a 150 mm central bore for the pitch-control oil tube", "no journals, liners or keyways drawn",
               "shaft steel drawn as HSLA steel (7.85 g/cm3); the grade is not stated"],
    pins_down=["the shaft is Ø539 mm and 17,529 mm long (S1)", "two layers of Inconel 625 by laser cladding on the damaged piston surface, machined to the original size (S1)",
               "Lloyd's Register approved the repair plan; FORCE Technology did the independent NDT; under 20 working days (S1)"],
    still_guessed=["where along the shaft the piston surface is, and its length", "the shaft's ends, flanges and bore", "the vessel (not named)"],
    min_wall=194.0, min_hole=150.0,
    section_axis="y", section_at=0.0, view=(0.5, -1.0, 0.5),
    role="Propeller shaft of a ship (not named), carrying thrust and torque to the propeller; its damaged piston surface was rebuilt by laser cladding (S1).",
    method="A plain shaft at the stated diameter and length (S1), with an integral forward coupling flange, an aft flange for a bolted hub and a "
           "central bore, all estimated. The clad layers (two of Inconel 625, about 1.6 mm) were machined back to the original diameter, so "
           "they lie inside the drawn surface; where the piston surface is along the shaft is not stated and is not marked.",
    section_suggestion="the shaft is 0.54 m across and 17.5 m long; a full-size 11 mm radial slab through the outer few millimeters (Inconel 625 over steel, about 100 x 20 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of the clad zone (two Inconel 625 layers over a few millimeters of steel, up to "
               "110 x 20 x 11 mm) fits T3; the part itself is a laser-cladding repair, not powder bed.",
    notes="The yoke that was replaced at the same time was machined new in S355 from the customer's drawings (S1); it is not a printed part and is not "
          "modeled. The same press release describes a second shaft (Ø340 x 15,166 mm, BV-approved) that was cold straightened and given a new "
          "coupling, with no cladding, so it is not cataloged.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=1.0, angtol=0.3)
