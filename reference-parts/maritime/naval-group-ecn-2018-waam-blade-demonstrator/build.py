"""Full-scale propeller blade for military use, printed by wire-arc DED (WAAM) in copper-aluminum alloy (aluminum bronze) by
Naval Group and the Ecole Centrale de Nantes, June 2018; more than 300 kg. Grade D: the press release says "full scale",
"large, complex-geometry", and gives a mass over 300 kg and the alloy family, but no dimensions; the blade is drawn as a
highly skewed bolted blade of a naval propeller whose diameter is chosen so that the solid blade is a little over 300 kg.
Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import cpp_blade  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Naval Group et l'Ecole Centrale de Nantes impriment les propulseurs de demain (press kit)", "Ecole Centrale de Nantes / Naval Group", "2018-06",
           "https://ec-nantes.fr/presse/presse-kit/naval-group-et-lecole-centrale-de-nantes-impriment-les-propulseurs-de-demain", "copyrighted, cited only",
           "full-scale ('a l'echelle 1') large, complex-geometry blade by WAAM; more than 300 kg"),
    Source("S2", "Naval Group and Centrale Nantes (3Dnatives)", "3Dnatives", "2018-06-26", "https://www.3dnatives.com/naval-group-et-centrale-nantes-26062018/",
           "copyrighted, cited only", "copper-aluminum alloy; mass over 300 kg; WAAM process image; no dimensions"),
    Source("S3", "3D printed military propeller (3DPrint.com)", "3DPrint.com", "2018-06-22", "https://3dprint.com/217390/3d-printed-military-propeller/",
           "copyrighted, cited only", "300 kg blade, WAAM with a robot, image via Centrale Nantes"),
]
d = {
    "D": Dim(2800.0, "est.: propeller diameter chosen so that one solid NAB blade of this form is about 300 kg (S1-S3 give the mass, not the size)", "+-35 %"),
    "blades": Dim(5, "est.: five-blade naval propeller", "+-2", unit="count"),
    "hub_d": Dim(640.0, "est.: hub 0.23 D", "+-20 %"),
    "palm_d": Dim(400.0, "est.: bolted palm", "+-25 %"),
    "palm_t": Dim(55.0, "est.: palm thickness", "+-15 mm"),
    "bolts": Dim(8, "est.: bolts in the palm", "+-2", unit="count"),
    "bolt_d": Dim(34.0, "est.: M30 clearance", "+-3 mm"),
    "bolt_circle": Dim(320.0, "est.: bolt circle in the palm", "+-30 mm"),
    "pitch_ratio": Dim(1.0, "est.: naval propeller P/D", "+-0.2"),
    "bar": Dim(0.8, "est.: expanded area ratio of a quiet naval propeller", "+-0.15"),
    "skew": Dim(35.0, "est.: highly skewed blade ('complex geometry', quiet naval propeller)", "+-10", unit="deg"),
}
v = lambda k: float(d[k].value)
SHAPE = cpp_blade(v("D"), int(d["blades"].value), v("hub_d"), v("palm_d"), v("palm_t"), int(d["bolts"].value), v("bolt_d"), v("bolt_circle"),
                  pitch_ratio=v("pitch_ratio"), bar=v("bar"), skew_deg=v("skew"))
SHAPE = cq.Workplane("XY").add(SHAPE.val() if len(SHAPE.solids().vals()) <= 1 else cq.Compound.makeCompound(SHAPE.solids().vals()))

part = Part(
    slug="naval-group-ecn-2018-waam-blade-demonstrator", sources=S, dims=d,
    name="Full-scale WAAM propeller blade for military use in aluminum bronze (Naval Group, Centrale Nantes, 2018)",
    catalog_id="naval-group-ecn-2018-waam-blade-demonstrator",
    material="NAB (C95800)",
    process="WAAM (wire-arc DED), copper-aluminum (aluminum bronze) wire",
    grade="D",
    grade_reason="S1-S3 state full scale, a large complex-geometry blade, a copper-aluminum alloy and a mass over 300 kg, with no dimensions; the "
                 "blade is a skewed bolted blade whose size is picked from the mass.",
    plausible=["propeller diameter, blade count, hub, pitch, skew and the bolted palm (S1-S3 show a blade on a robot cell, not a design)",
               "alloy grade C95800 (nickel-aluminum bronze) for 'copper-aluminum alloy'"],
    pins_down=["a full-scale blade of a naval propeller, large with complex geometry (S1)", "WAAM in a copper-aluminum alloy; over 300 kg (S1-S3)"],
    still_guessed=["diameter and every blade parameter", "whether the blade was a solid or had a palm", "machining stock"],
    min_wall=8.0, min_hole=34.0,
    section_axis="x", section_at=None, view=(1.0, -1.0, 0.6),
    role="One blade of a naval propeller; the 2018 demonstration showed WAAM can make a blade of this size, ahead of the hollow stainless blades of 2019 (S1).",
    method="cpp_blade from the shared library: an eight-bolt palm on the hub surface and a skewed blade (5-blade propeller, P/D 1.0, EAR 0.8, 35 deg tip skew) of a 2.8 m propeller. "
           "The diameter is the one at which the solid blade comes to about 300 kg in aluminum bronze, the stated mass.",
    section_suggestion="a full-size 11 mm slice across the blade at 0.7R (about 100 x 40 mm) fits T3 and tests the thin trailing region of a bronze blade",
    print_note="About 1.1 m tall: it does not fit FT-1. A full-size 11 mm chordwise slice of the tip region (where the blade is under 10 mm thick) fits T3; "
               "NAB is not a usual LPBF alloy, so a test would use CuNi or Al-bronze powder.",
    notes="Precursor of the later Naval Group propeller work; unlike the 2019 RAMSSES blades (stainless, hollow), this one is solid aluminum bronze (S1-S3).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=1.0, angtol=0.3)
