"""Water jet impeller demonstrator, 2205 duplex stainless steel, powder-fed laser metal deposition (FlexiMan project: SINTEF
with Kongsberg Maritime, MarTERA). Grade D: the project pages name the part, the alloy and the process but publish no
dimensions or images; the impeller is drawn as an open mixed-flow waterjet impeller of 420 mm, a typical size for a
fast-craft jet. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import *  # noqa: E402,F401,F403
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "FlexiMan project: news and events", "SINTEF (FlexiMan, MarTERA)", "2023", "https://www.sintef.no/projectweb/fleximan/news-and-events/", "copyrighted, cited only",
           "water jet impeller demonstrator by laser metal deposition in 2205 duplex; Kongsberg Maritime a partner"),
    Source("S2", "FlexiMan project: publications", "SINTEF (FlexiMan)", "2023", "https://www.sintef.no/projectweb/fleximan/publications/", "copyrighted, cited only",
           "2205 duplex impeller by LMD; the reference part is cast and machined in the same grade (not verified here)"),
]
d = {
    "D": Dim(420.0, "est.: diameter of a waterjet impeller for a 30-40 knot patrol craft", "+-40 %"),
    "blades": Dim(5, "est.: five blades, as most jet impellers", "+-1", unit="count"),
    "hub_d": Dim(190.0, "est.: large hub of a mixed-flow impeller, 0.45 D", "+-15 %"),
    "hub_len": Dim(250.0, "est.: hub length", "+-20 %"),
    "bore": Dim(80.0, "est.: shaft bore", "+-20 mm"),
    "pitch_ratio": Dim(1.4, "est.: high pitch of a waterjet impeller", "+-0.3"),
    "bar": Dim(1.0, "est.: high solidity of an axial-mixed flow jet impeller", "+-0.2"),
    "skew": Dim(0.0, "est.: unskewed", "+-10", unit="deg"),
    "rake": Dim(12.0, "est.: some blade rake", "+-8", unit="deg"),
}
v = lambda k: float(d[k].value)
SHAPE = propeller(v("D"), int(d["blades"].value), v("hub_d"), v("hub_len"), v("pitch_ratio"), v("bar"), v("skew"), v("rake"), bore_d=v("bore"), hub_taper=0.7)

part = Part(
    slug="kongsberg-fleximan-waterjet-impeller-2205-lmd", sources=S, dims=d,
    name="Waterjet impeller demonstrator in 2205 duplex stainless steel, laser metal deposition (FlexiMan, with Kongsberg Maritime)",
    catalog_id="kongsberg-fleximan-waterjet-impeller-2205-lmd",
    material="Duplex 2205",
    process="Laser metal deposition (powder DED), 2205 duplex",
    grade="D",
    grade_reason="S1 and S2 name the part, alloy and process; neither shows or sizes the impeller, so a 420 mm five-blade mixed-flow jet impeller is drawn from typical proportions.",
    plausible=["diameter, blade count, pitch, solidity, rake, hub shape and bore", "shaft bore with no keyway", "2205 as stated; the same grade as the cast reference (S2, not verified)"],
    pins_down=["a waterjet impeller made by laser metal deposition in 2205 duplex stainless steel (S1, S2)", "a demonstrator of the FlexiMan project with Kongsberg Maritime (S1)"],
    still_guessed=["all dimensions", "the blade form and hub", "how it is split into deposited and machined volume"],
    min_wall=2.0, min_hole=80.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Rotor of a waterjet: it pumps water through the jet unit to make thrust; cavitation erosion resistance is the main property tested (S2, not verified).",
    method="propeller() from the shared library with jet-impeller proportions: 420 mm, 5 blades, P/D 1.4, solidity 1.0, 12 deg rake, a wide 190 mm conical hub and an 80 mm bore. The sources give no geometry.",
    section_suggestion="a full-size 11 mm tangential slice through a blade root and the hub wall (about 100 x 45 mm) fits T3 and tests thick-to-thin transitions in 2205",
    print_note="About 420 mm across: far above FT-1. A full-size 11 mm blade-root slice fits T3 and tests the fillet between hub and blade in duplex steel.",
    notes="No geometry is public; the model shows the class (open mixed-flow jet impeller) only.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
