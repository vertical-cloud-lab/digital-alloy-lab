"""United Orthopedic U2 Total Knee System PF+ Patella, Onset (symmetric dome), Medium: the additively manufactured
Ti-6Al-4V back and its three pegs (FDA 510(k) K243656, 2025-07-31).
Reconstruction for issue 579, grade B: the modeled size's 32 mm diameter and 10 mm overall thickness are stated in its
GUDID record (S2, 2403-5430), and the three pegs in the summary (S1). Only the printed titanium part is modeled: a round
back at the stated diameter with three pegs. The back's own thickness and the peg size are estimates; the vitamin E
polyethylene dome that makes up the rest of the 10 mm thickness is not printed and is not modeled; the porous Ti on
the bone, peg and poly sides is drawn solid.
Run with the CadQuery env: python ../_lib/runbuild.py <slug>
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "AM metal back and three pegs, Ti-6Al-4V, porous on the bone, peg and poly sides; two types in five sizes",
    "S2": "32 mm diameter and 10 mm overall thickness of 2403-5430 (Medium)",
})
d = {
    "dia": Dim(32.0, "S2 GUDID 2403-5430 (stated: Patella, Onset, E-XPE, PF+, Medium, 32mm Dia. 10mm Thick); the back assumed to span the full diameter", "-1.5/+0"),
    "T": Dim(10.0, "S2 same record (overall thickness with the polyethylene dome, pegs excluded); not modeled: the dome is not printed", "exact"),
    "n_pegs": Dim(3, "S1 (stated: three pegs)", "exact", unit="count"),
    "t_back": Dim(3.0, "est.: metal back plate including the porous layers", "+-1"),
    "peg_d": Dim(6.0, "est.: peg root diameter", "+-1.5"),
    "peg_len": Dim(7.0, "est.: peg length below the back", "+-2"),
    "peg_r": Dim(9.0, "est.: radius of the peg circle on the back", "+-2.5"),
}
D = {k: float(v.value) for k, v in d.items()}
R, t = D["dia"] / 2, D["t_back"]
# the printed part is the titanium back only: a round plate t thick (porous bone side down, pegs below it); the
# polyethylene dome that makes up the rest of the 10 mm thickness (S2) is not printed, so it is not modeled
shape = cq.Workplane("XY").circle(R).extrude(t).faces(">Z").edges().fillet(0.6)
gap = R - D["peg_r"] - D["peg_d"] / 2
assert gap >= 1.0, gap
for k in range(int(D["n_pegs"])):
    ang = math.radians(90 + 120 * k)
    px, py = D["peg_r"] * math.cos(ang), D["peg_r"] * math.sin(ang)
    peg = cq.Solid.makeCone(D["peg_d"] / 2, D["peg_d"] * 0.35, D["peg_len"], cq.Vector(px, py, 0.01), cq.Vector(0, 0, -1))
    shape = shape.union(cq.Workplane("XY").add(peg))

part = Part(
    slug=SLUG,
    name="United Orthopedic U2 PF+ Patella 2403-5430, Medium, 32 mm: AM Ti-6Al-4V back and three pegs (K243656; polyethylene dome not modeled)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (powder bed fusion assumed; the summary names no machine)", grade="B",
    grade_reason="the modeled size's 32 mm diameter and 10 mm overall thickness are stated in its GUDID record (S2) and the three pegs in the summary (S1); the back's own thickness and the peg size are estimates",
    sources=S, dims=d,
    plausible=["3 mm back plate", "three tapered 6 mm pegs on a 9 mm radius", "the back spans the full stated diameter", "the porous Ti on the bone, peg and poly sides is drawn solid"],
    pins_down=["32 mm diameter, 10 mm overall thickness (S2 GUDID 2403-5430)", "three pegs (S1)", "additively manufactured Ti-6Al-4V back (S1)"],
    still_guessed=["back plate thickness", "peg diameter, length and position", "how far the polyethylene wraps the back's rim"],
    min_wall=0.4, min_hole=0.4, section_axis="y",
    method="The printed titanium part only: a round back at the 32 mm diameter stated for 2403-5430 (S2), 3 mm thick (est.), with three tapered pegs (S1) on the bone side. The polyethylene dome molded onto it is not printed and is left out.",
    print_note="{fit} Lay it plate down with the pegs up. The polyethylene dome is not part of the printed part.",
    section_suggestion="none needed: the whole titanium back fits at full size",
    role="Resurfaces the underside of the kneecap in a total knee: the porous titanium back and pegs (the printed part modeled here) are cemented or grow into the cut patella, while the polyethylene dome on the back glides in the femoral trochlear groove.",
    view=(1, -1.3, 0.6),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
