"""Enovis (DJO Surgical) Porous Patella e+: the printed Ti-6Al-4V backing with its stochastic lattice and three pegs
(ASTM F2924, FDA 510(k) K212941).
Reconstruction for issue 579 (grade B). The 35 mm size is a stated catalog size (GUDID 110-03-735, S2) inside the
summary's 29-41 mm range (S1), and the three pegs are stated (S1). Only the printed metal part is modeled: a round
backing disc with three pegs on the bone side. The UHMWPE dome is compression overmolded onto it afterwards and is
not part of the print. Backing thickness and peg size are estimates; the lattice has no published numbers.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "printed Ti-6Al-4V (F2924) backing with a randomized stochastic lattice, three pegs, five sizes 29-41 mm in diameter and 8-11 mm thick (with the polyethylene)",
}, extra=(refpart.Source("S2", "GUDID record 110-03-735: PATELLA, AM POROUS METAL BACKED, 35mm, E-PLUS", "US FDA (GUDID, via openFDA)", "2026-12",
                         "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22110-03-735%22", "US-gov public record",
                         "the 35 mm size of the AM porous metal-backed patella (29, 35 and 38 mm records seen); the record lists no other dimension"),))
d = {
    "dia": Dim(35.0, "S2 (stated: GUDID 110-03-735, 35 mm), inside S1's 29-41 mm range; taken as the backing's diameter (est.: the polyethylene dome is the same diameter or slightly larger)", "+-0.5"),
    "t_back": Dim(3.0, "est.: backing plate including the porous face; the whole patella is 8-11 mm thick with the polyethylene (S1)", "+-1"),
    "porous_layer": Dim(1.0, "est.: lattice depth on the bone side (recorded only; drawn solid)", "+-0.4"),
    "n_pegs": Dim(3, "S1 (stated: three pegs)", "exact", unit="count"),
    "peg_d": Dim(5.0, "est.: peg root diameter", "+-1"),
    "peg_len": Dim(6.0, "est.: peg length below the backing (typical tri-peg patellae 5-7 mm)", "+-2"),
    "peg_r": Dim(9.5, "est.: radius of the peg circle", "+-2"),
    "edge_chamfer": Dim(0.6, "est.: edge break on the backing rim", "+-0.3"),
}
D = {k: float(v.value) for k, v in d.items()}
t = D["t_back"]
# the backing: bone side down at z = 0 (porous face), the face the polyethylene is molded onto up at z = t
back = cq.Workplane("XY").circle(D["dia"] / 2).extrude(t).edges().chamfer(D["edge_chamfer"])
for k in range(int(D["n_pegs"])):
    ang = math.radians(90 + 120 * k)
    px, py = D["peg_r"] * math.cos(ang), D["peg_r"] * math.sin(ang)
    peg = cq.Solid.makeCone(D["peg_d"] / 2, D["peg_d"] * 0.38, D["peg_len"], cq.Vector(px, py, 0.01), cq.Vector(0, 0, -1))
    back = back.union(cq.Workplane("XY").add(peg))

part = Part(
    slug=SLUG,
    name="Enovis (DJO) Porous Patella e+, 35 mm: printed Ti-6Al-4V backing with three pegs (polyethylene dome not modeled)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named), backing and lattice in one build; UHMWPE overmolded afterwards", grade="B",
    grade_reason="the 35 mm diameter is a stated catalog size (S2) and the three pegs are stated (S1); backing thickness and peg size are estimates",
    sources=S, dims=d,
    plausible=["3 mm backing thickness", "5 mm pegs, 6 mm long, on a 9.5 mm radius at 120 deg", "the porous bone side is drawn solid"],
    pins_down=["35 mm diameter (S2)", "three pegs (S1)", "printed Ti-6Al-4V backing with an integral stochastic lattice (S1)"],
    still_guessed=["backing thickness and the polyethylene interlock on its front", "peg size and spacing (S1 says they differ from the predicate's)", "lattice pore size and porosity"],
    min_wall=1.5, min_hole=None, section_axis="y",
    method="The printed titanium part only: a round backing disc (diameter from S2) with an edge chamfer and three tapered pegs on the bone side. The polyethylene dome molded onto it is left out.",
    print_note="{fit} Lay it backing down with the pegs up. The polyethylene dome is molded on after printing, so it is not part of the print.",
    section_suggestion="none needed: the whole backing fits FT-1 at full size",
    role="Resurfaces the underside of the kneecap in a total knee: the porous titanium backing and its three pegs (the printed part) grow into the cut patella, and the polyethylene dome molded onto it glides in the femoral component's trochlear groove.",
    view=(1, -1.3, -0.7),
)
medlib.finish_implant(part, back, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
