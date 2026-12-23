"""Stainless-steel impeller made by wire-arc DED (RAMLAB, Royal Netherlands Navy). Grade D: the only source is a single sentence
(Formnext, 2024) naming the part and the alloy family; a 360 mm closed centrifugal impeller of six backward-curved blades is
drawn as the plausible form. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import *  # noqa: E402,F401,F403
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Improving the operational readiness of ships", "Formnext (fonmag), Mesago", "2024-02-18",
           "https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles/articles/improving-the-operational-readiness-of-ships.html",
           "copyrighted, cited only", "RAMLAB printed a stainless-steel impeller for the Royal Netherlands Navy; one sentence, no dimensions or image"),
    Source("S2", "Building the case for additive manufacturing", "ABB", "2020-04-28", "https://new.abb.com/news/detail/61151/building-the-case-for-additive-manufacturing",
           "copyrighted, cited only", "RAMLAB serves military customers; client list confidential"),
]
d = {
    "D2": Dim(360.0, "est.: outlet diameter of a pump impeller for a ship service pump", "+-40 %"),
    "b2": Dim(36.0, "est.: outlet width, 0.1 D2", "+-30 %"),
    "eye_d": Dim(170.0, "est.: eye diameter", "+-25 %"),
    "hub_d": Dim(90.0, "est.: hub diameter", "+-25 %"),
    "bore": Dim(48.0, "est.: shaft bore", "+-12 mm"),
    "blades": Dim(6, "est.: six backward-curved blades", "+-1", unit="count"),
    "blade_t": Dim(7.0, "est.: blade thickness (as-printed WAAM walls are thicker than cast)", "+-3 mm"),
    "back_t": Dim(10.0, "est.: back disc", "+-4 mm"),
    "shroud_t": Dim(8.0, "est.: front shroud", "+-3 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = closed_impeller(v("D2"), v("b2"), v("eye_d"), v("hub_d"), int(d["blades"].value), v("blade_t"), v("back_t"), v("shroud_t"), bore_d=v("bore"))

part = Part(
    slug="rnln-ramlab-stainless-steel-impeller", sources=S, dims=d,
    name="Stainless-steel impeller by wire-arc DED for the Royal Netherlands Navy (RAMLAB)",
    catalog_id="rnln-ramlab-stainless-steel-impeller",
    material="316L",
    process="WAAM (wire-arc DED), stainless steel (RAMLAB's process, our estimate)",
    grade="D",
    grade_reason="S1 is one sentence naming the part and the alloy family; no image or dimension, so a 360 mm closed centrifugal impeller is drawn from typical proportions.",
    plausible=["every dimension and the impeller type (closed or open centrifugal; S1 does not say)", "316L for 'stainless steel'", "six backward-curved blades"],
    pins_down=["an impeller in stainless steel printed by RAMLAB for the Royal Netherlands Navy (S1)"],
    still_guessed=["everything about its size, type and the alloy grade"],
    min_wall=7.0, min_hole=48.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Impeller of a pump aboard a naval ship; availability of such spare parts is RAMLAB's military use of WAAM (S1, S2).",
    method="closed_impeller from the shared library: 360 mm outlet, 36 mm outlet width, 170 mm eye, six backward-curved 7 mm blades, a 10 mm back disc and 8 mm shroud, 48 mm bore. Typical for a ship service pump; no source dimension.",
    section_suggestion="a full-size 11 mm slice through the back disc and two blades (about 100 x 45 mm) fits T3",
    print_note="360 mm across and about 70 mm tall: too big for FT-1. At about 0.13x the whole impeller fits T3, too small for the blades; print a full-size slice of the disc and two blades on T3 instead.",
    notes="Only one sentence documents this part; the type (closed or open) is a guess.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.15, angtol=0.2)
