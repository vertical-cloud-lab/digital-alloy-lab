"""restor3d Pin Implants (additively manufactured implant-grade titanium alloy with a porous surface; FDA 510(k)
K211789).
Reconstruction for issue 579 (grade D): the 510(k) summary (S1) describes straight printed titanium pins with a porous
surface of unique topology, offered in a range of diameters, and gives no dimensions; a typical small-bone pin, 3.0 mm
by 20 mm, is drawn (est.). The pin is press fit (no thread is described), so it is a plain rod with a conical tip and
a chamfered trailing end; the porous surface has no published pore size or porosity, so no lattice section is built
and the surface layer is drawn solid in the envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "510(k) summary: printed titanium alloy pins with a porous surface, a range of diameters, no dimensions"})
d = {
    "dia": Dim(3.0, "est.: typical small-bone fixation pin (research hints)", "+-1"),
    "L": Dim(20.0, "est.: typical length (research hints)", "+-8"),
    "tip_len": Dim(3.0, "est.: conical tip", "+-1"),
    "tip_d": Dim(0.6, "est.: blunted point", "+-0.3"),
    "chamfer": Dim(0.4, "est.: trailing-end chamfer", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
r = D["dia"] / 2
pts = [(0, 0), (D["tip_d"] / 2, 0), (r, D["tip_len"]), (r, D["L"] - D["chamfer"]), (r - D["chamfer"], D["L"]), (0, D["L"])]
shape = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
part = Part(
    slug=SLUG, name="restor3d pin implant (typical 3.0 x 20 mm; AM titanium alloy, porous surface)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="D",
    grade_reason="S1 gives no dimensions; the envelope is a typical small-bone pin and the shape a plausible one",
    sources=S, dims=d,
    plausible=["3.0 mm diameter and 20 mm length", "conical tip and chamfer",
               "the porous surface layer is drawn solid in the envelope"],
    pins_down=["straight printed titanium alloy pins with a porous surface in a range of diameters (S1)"],
    still_guessed=["every dimension", "the porous surface's depth, cell and pore size", "titanium alloy grade "
                   "(Ti-6Al-4V assumed from restor3d's other filings)"],
    min_wall=1.5, min_hole=None, section_axis="y",
    method="Revolved profile: cylinder with a conical tip and a chamfered trailing end.",
    print_note="{fit} Print the whole pin lying flat, several at a time.",
    section_suggestion="The whole pin, lying flat.",
    role="Pressed across a small-bone fracture, osteotomy or fusion (for example in the toes or midfoot) to hold the "
         "alignment, with bone growing into its porous surface.",
    view=(1, -1.6, 0.6),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
