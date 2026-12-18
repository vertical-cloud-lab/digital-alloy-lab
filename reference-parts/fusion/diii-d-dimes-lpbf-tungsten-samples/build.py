"""DIII-D DiMES: LPBF tungsten samples (UW-Madison, EOS M290) exposed at the lower divertor in L-mode and H-mode (S1, S2).
S2 gives the standard DiMES 6 mm diameter top-hat geometry, flush or angled 10 degrees; head height and brim are
estimates: grade D.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Performance analysis of additively manufactured tungsten through L-mode and H-mode plasma exposures in "
           "DIII-D (PSI conference contribution)", "DIII-D team and partners", "2026",
           "https://plan.events.mpg.de/event/187/contributions/2963/", "copyrighted, cited only",
           "LPBF W ~95 % dense; L-mode 1.1-1.3 MW/m2, H-mode 1.4-1.6 MW/m2 with ELMs 3.5-4.0 MW/m2"),
    Source("S2", "Comparative qualification of advanced plasma-facing materials for fusion pilot plants through public- "
           "and private-sector experiments in DIII-D (arXiv 2607.23400v3)", "PPPL, UW-Madison, University of Birmingham, "
           "NC State, ORNL, General Atomics and partners", "2026-12-06", "https://arxiv.org/abs/2607.23400",
           "arXiv preprint, cited only", "LPBF W on an EOS M290 at 602 J/mm3, 18.7 g/cm3 (~97 %); standard DiMES 6 mm diameter top hat; seven-button holder, flush or 10-degree angled"),
]
d = {
    "head_d": Dim(6.0, "S2: standard DiMES 6 mm diameter top-hat samples", "+-0"),
    "angle": Dim(10.0, "S2: flush or 10-degree angled samples in the seven-button holder", "+-0", unit="deg"),
    "head_h": Dim(2.0, "est.: height of the 6 mm head above the brim", "+-1"),
    "brim_d": Dim(8.0, "est.: top-hat brim that the holder clamps (S2 mentions the top-hat edge, size not given)", "+-1.5"),
    "brim_h": Dim(1.0, "est.: brim thickness", "+-0.5"),
    "pitch": Dim(12.0, "display only: the flush and angled samples drawn side by side", "+-0"),
}
hd, hh, bd, bh = d["head_d"].value, d["head_h"].value, d["brim_d"].value, d["brim_h"].value


def tophat(x, angled):
    b = cq.Workplane("XY").circle(bd / 2).extrude(bh).union(
        cq.Workplane("XY").workplane(offset=bh).circle(hd / 2).extrude(hh)).translate((x, 0, 0))
    if angled:  # top face tilted 10 degrees about y, high edge at full head height
        t = math.radians(d["angle"].value)
        cutter = (cq.Workplane("XY").box(40, 40, 20, centered=(True, True, False))
                  .rotate((0, 0, 0), (0, 1, 0), -d["angle"].value)
                  .translate((x + hd / 2, 0, bh + hh)))
        b = b.cut(cutter)
    return b


body = tophat(-d["pitch"].value / 2, False).union(tophat(d["pitch"].value / 2, True))
part = Part(
    slug="diii-d-dimes-lpbf-tungsten-samples",
    name="DIII-D DiMES LPBF tungsten samples (6 mm top hats, flush and 10-degree angled)",
    catalog_id="diii-d-dimes-lpbf-tungsten-samples", material="W", process="LPBF (EOS M290)", grade="D",
    grade_reason="the 6 mm diameter, the top-hat form and the flush and 10-degree angled positions are stated (S2); the "
                 "head height and the brim are estimates.",
    sources=S, dims=d,
    plausible=["the head height", "the brim diameter and thickness"],
    pins_down=["LPBF tungsten on an EOS M290, 18.7 g/cm3 (about 97 %) (S2)", "exposed in DiMES in L-mode and H-mode (S1, S2)"],
    still_guessed=["the head height and the brim"],
    min_wall=None, min_hole=None, section_axis="y", section_at=0.0,
    method="Two DiMES top-hat buttons side by side: a flush one and one with its 6 mm face tilted 10 degrees, as both are "
           "exposed in DiMES's seven-button holder.",
    print_note="Each button is 8 mm across and 3 mm tall, so whole samples fit either FT-1 bed many times over; at this "
               "size they only test small-feature accuracy: the 6 mm diameter, the brim step and the 10-degree face.",
    section_suggestion="whole buttons at full size",
    role="Material sample of printed tungsten exposed to divertor plasma through DIII-D's DiMES port.",
    view=(1, -1.3, 1.0),
)
finish(part, body, HERE)
