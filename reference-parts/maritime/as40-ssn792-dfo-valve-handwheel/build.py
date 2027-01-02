"""Stainless-steel handwheel for a diesel fuel oil transfer valve, printed and machined aboard USS Frank Cable (AS 40) in six days
and delivered for installation on USS Vermont (SSN 792) at HMAS Stirling, November 2025 (AUKUS demonstration). Grade D: the
release gives no photo or dimension, so this is a typical 5-spoke 6 in valve handwheel. The diesel fuel oil transfer system is
non-nuclear. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import handwheel  # noqa: E402

S = [
    Source("S1", "US Navy, Australia and United Kingdom advance AUKUS industrial cooperation with successful shipboard 3D printed part installation", "US Navy via DVIDS", "2025-11-19",
           "https://www.dvidshub.net/news/553116/us-navy-australia-and-united-kingdom-advance-aukus-industrial-cooperation-with-successful-shipboard-3d-printed-part-installation",
           "US-gov public domain", "stainless-steel handwheel for a diesel fuel oil transfer valve; hybrid additive/subtractive machine aboard Frank Cable; under 5 days printing and under 2 days machining; fit first time; text only"),
    Source("S2", "Navy expands 3D printing to frontline fleet operations in 2025", "NSWC Carderock / NAVSEA via DVIDS", "2026-01-21",
           "https://www.dvidshub.net/news/556479/navy-expands-3d-printing-frontline-fleet-operations-2025", "US-gov public domain", "the same installation, summarized"),
]
d = {
    "dia": Dim(150.0, "est.: a typical 6 in handwheel for a 1.5-2 in manual valve; S1 gives no size", "+-30 mm"),
    "rim": Dim(14.0, "est.: round rim section", "+-3 mm"),
    "spokes": Dim(5, "est.: five flat spokes (common handwheel style)", "3-6", unit="-"),
    "hub_d": Dim(34.0, "est.: hub for a 5/8 in stem", "+-6 mm"),
    "hub_h": Dim(30.0, "est.: hub length", "+-6 mm"),
    "bore": Dim(16.0, "est.: stem bore (machined; the nut recess is omitted)", "+-3 mm"),
    "dish": Dim(6.0, "est.: rim dished above the hub", "+-4 mm"),
    "spoke_w": Dim(11.0, "est.: spoke width", "+-3 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = handwheel(v("dia"), v("rim"), int(v("spokes")), v("hub_d"), v("hub_h"), bore_d=v("bore"), dish=v("dish"), spoke_w=v("spoke_w"))
part = Part(
    slug="as40-ssn792-dfo-valve-handwheel", sources=S, dims=d,
    name="Handwheel for a diesel fuel oil transfer valve, USS Vermont (SSN 792): stainless steel, hybrid print and machine aboard USS Frank Cable",
    catalog_id="as40-ssn792-dfo-valve-handwheel",
    material="316L",
    process="Hybrid additive/subtractive manufacturing (printed in under 5 days, machined in under 2), aboard USS Frank Cable (S1)",
    grade="D",
    grade_reason="S1 names the part and the alloy family (stainless steel) but gives no photo or dimension; the model is a typical 6 in five-spoke handwheel.",
    plausible=["150 mm, five spokes, 14 mm rim, dished 6 mm", "16 mm round stem bore", "316L (S1: 'stainless steel')"],
    pins_down=["a stainless-steel handwheel for a diesel fuel oil transfer valve, made on a hybrid system in six days and fitted first time (S1)"],
    still_guessed=["every dimension, spoke count and style", "stem fit (square, keyed or splined)", "alloy grade"],
    min_wall=11.0, min_hole=16.0,
    section_axis="y", section_at=0.4, view=(1, -1, 0.9),
    role="Manual operating handwheel of a diesel fuel oil transfer valve in a Virginia-class submarine's non-nuclear fuel system (S1).",
    method="Nothing about the shape is published. A typical valve handwheel stands in: round rim, five flat spokes, a dished rim and a hub bored for the stem.",
    section_suggestion="the whole handwheel (150 x 150 x 30 mm) is too wide for T3; a full-size 100 x 40 mm half of the handwheel's spoked sector, 11 mm tall, fits T3",
    print_note="150 x 150 x 30 mm: too wide for T3 (112 x 51). Print a full-size half sector with the hub, two spokes and rim, laid flat, "
               "or the whole wheel at about 0.31x on T3.",
    notes="A placeholder until a photo appears. S1 says the technical data went to Australian teams, who made a part installable on Virginia-class boats with their own machining.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
