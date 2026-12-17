"""DIII-D DiMES: LPBF tungsten sample exposed at the lower divertor in L-mode and H-mode (S1). The sample geometry is not
stated: grade D, a DiMES-size cap (about 48 mm across, est.) with the printed face flush with the divertor floor and a
mounting boss behind. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Performance analysis of additively manufactured tungsten through L-mode and H-mode plasma exposures in "
            "DIII-D (PSI conference contribution)", "DIII-D team and partners", "2026",
            "https://plan.events.mpg.de/event/187/contributions/2963/", "copyrighted, cited only",
            "LPBF W ~95 % dense; L-mode 1.1-1.3 MW/m2, H-mode 1.4-1.6 MW/m2 with ELMs 3.5-4.0 MW/m2")]
d = {
    "dia": Dim(47.8, "est.: DiMES head size (about 4.8 cm)", "+-2"),
    "thk": Dim(6.0, "est.", "+-3"),
    "boss_d": Dim(16.0, "est.: mounting boss", "+-6"),
    "boss_h": Dim(6.0, "est.", "+-3"),
    "hole_d": Dim(5.0, "est.: tapped hole, drawn plain", "+-2"),
    "edge_ch": Dim(0.5, "est.", "+-0.3"),
}
D, T = d["dia"].value, d["thk"].value
cap = cq.Workplane("XY").circle(D / 2).extrude(T).faces(">Z").edges().chamfer(d["edge_ch"].value)
cap = cap.union(cq.Workplane("XY").circle(d["boss_d"].value / 2).extrude(-d["boss_h"].value))
cap = cap.cut(cq.Workplane("XY").workplane(offset=-d["boss_h"].value).circle(d["hole_d"].value / 2).extrude(d["boss_h"].value + T - 2))
part = Part(
    slug="diii-d-dimes-lpbf-tungsten-samples",
    name="DIII-D DiMES LPBF tungsten sample (grade D stand-in, DiMES-size cap)",
    catalog_id="diii-d-dimes-lpbf-tungsten-samples", material="W", process="LPBF", grade="D",
    grade_reason="the exposure, heat fluxes and density are stated (S1); the sample geometry is not, so this is a DiMES-size "
                 "placeholder.",
    sources=S, dims=d,
    plausible=["every dimension", "the mounting boss"],
    pins_down=["LPBF tungsten, about 95 % of theoretical density (S1)",
               "exposed in DiMES in L-mode (1.1-1.3 MW/m2) and H-mode (1.4-1.6 MW/m2, ELMs to 3.5-4.0 MW/m2) (S1)"],
    still_guessed=["the sample's shape and size"],
    min_wall=None, min_hole=d["hole_d"].value, section_axis="y", section_at=0.0,
    method="A flat disk of DiMES-head size with a chamfered edge and a boss with a mounting hole behind; the printed "
           "tungsten face sits flush with the divertor floor.",
    print_note="About 48 mm across and 12 mm tall with its boss, just over the 47 mm usable width and 11 mm height of "
               "FT-1's T3 bed: it fits at 0.92x, or print a full-size half disk with the boss trimmed by 1 mm. Useful "
               "only as a fit check until the real sample geometry is known.",
    section_suggestion="a full-size half disk, boss trimmed to 11 mm overall",
    role="Material sample exposed to divertor plasma through DIII-D's DiMES port.",
    view=(1, -1.2, 1.1),
)
finish(part, cap, HERE)
