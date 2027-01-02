"""Propeller blade demonstrator in aluminum bronze made by laser powder DED (FlexiMan project, SINTEF-led, Kongsberg Maritime a
partner), from conventional powder and from recycled powder ground from chips. Grade D: no dimensions or images are published;
a bolted blade of a 900 mm four-blade propeller is drawn as the plausible demonstrator. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import *  # noqa: E402,F401,F403
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "FlexiMan project: publications", "SINTEF (FlexiMan)", "2023", "https://www.sintef.no/projectweb/fleximan/publications/", "copyrighted, cited only",
           "aluminum bronze propeller blade by laser powder DED from conventional and recycled (ground chips) powder; no dimensions"),
    Source("S2", "FlexiMan project: news and events", "SINTEF (FlexiMan, MarTERA)", "2023", "https://www.sintef.no/projectweb/fleximan/news-and-events/", "copyrighted, cited only",
           "project; Kongsberg Maritime as a partner"),
]
d = {
    "D": Dim(900.0, "est.: a demonstrator blade of a small propeller (no size published)", "+-50 %"),
    "blades": Dim(4, "est.: four blades", "+-1", unit="count"),
    "hub_d": Dim(220.0, "est.: hub", "+-20 %"),
    "palm_d": Dim(150.0, "est.: bolted palm", "+-25 %"),
    "palm_t": Dim(22.0, "est.: palm thickness", "+-8 mm"),
    "bolts": Dim(6, "est.: bolts in the palm", "+-2", unit="count"),
    "bolt_d": Dim(18.0, "est.: M16 clearance", "+-2 mm"),
    "bolt_circle": Dim(115.0, "est.: bolt circle", "+-15 mm"),
    "pitch_ratio": Dim(1.0, "est.: P/D", "+-0.2"),
    "bar": Dim(0.6, "est.: expanded area ratio", "+-0.15"),
    "skew": Dim(20.0, "est.: skew", "+-10", unit="deg"),
}
v = lambda k: float(d[k].value)
SHAPE = cpp_blade(v("D"), int(d["blades"].value), v("hub_d"), v("palm_d"), v("palm_t"), int(d["bolts"].value), v("bolt_d"), v("bolt_circle"),
                  pitch_ratio=v("pitch_ratio"), bar=v("bar"), skew_deg=v("skew"))
SHAPE = cq.Workplane("XY").add(SHAPE.val() if len(SHAPE.solids().vals()) <= 1 else cq.Compound.makeCompound(SHAPE.solids().vals()))

part = Part(
    slug="fleximan-aluminum-bronze-propeller-blade-ded", sources=S, dims=d,
    name="Propeller blade demonstrator in aluminum bronze, laser powder DED, conventional and recycled powder (FlexiMan)",
    catalog_id="fleximan-aluminum-bronze-propeller-blade-ded",
    material="NAB (C95800)",
    process="Laser powder DED (LMD), aluminum bronze (conventional and chip-recycled powder)",
    grade="D",
    grade_reason="S1 states the part, the alloy family and the process but no dimensions; a bolted 900 mm-propeller blade is drawn from typical proportions.",
    plausible=["every dimension", "bolted palm", "C95800 as the aluminum bronze grade (S1 does not name it)"],
    pins_down=["a propeller blade in aluminum bronze by laser powder DED (S1)", "made from conventional powder and from recycled powder ground from chips (S1)"],
    still_guessed=["all dimensions", "whether it is a full-scale or a model blade", "palm"],
    min_wall=4.0, min_hole=18.0,
    section_axis="x", section_at=None, view=(1.0, -1.0, 0.6),
    role="Demonstrator of the circular-economy route: a propeller blade deposited from recycled aluminum bronze powder made from machining chips (S1).",
    method="cpp_blade from the shared library: a six-bolt palm on the hub surface and a skewed four-blade-propeller blade (D 900 mm, P/D 1.0, EAR 0.6, skew 20 deg). No source dimension is used.",
    section_suggestion="a full-size 11 mm chordwise slice of the blade at 0.7R (about 100 x 25 mm) fits T3",
    print_note="About 400 mm tall: it does not fit FT-1. A full-size 11 mm chordwise slice fits T3 and tests the thin blade section in a bronze or CuNi powder.",
    notes="Nothing but the part's existence and process is public.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
