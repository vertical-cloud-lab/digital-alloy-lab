"""restor3d Utility Wedge (additively manufactured Ti-6Al-4V, FDA 510(k) K201314; follows the TiDAL design).
Reconstruction for issue 579 (grade D): S1 gives only varied footprints and heights; a mid-size wedge with a rectangular graft window is
drawn at est. dimensions.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: Ti-6Al-4V, varied footprints and heights"})
d = {
    "L": Dim(18.0, "est.: length along the taper", "+-4"),
    "W": Dim(16.0, "est.: width", "+-4"),
    "t_small": Dim(3.0, "est.: thin edge", "+-1"),
    "t_big": Dim(8.0, "est.: thick edge", "+-3"),
    "win_l": Dim(7.0, "est.: window length", "+-2"),
    "win_w": Dim(6.0, "est.: window width", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}

shape = medlib.wedge(D["L"], D["W"], D["t_big"], D["t_small"], corner_r=2.0, windows=[(0, 0, D["win_l"], D["win_w"], 2.0)])
part = Part(
    slug=SLUG, name="restor3d Utility Wedge (mid-size, AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["window", "all dimensions", "porous body drawn solid"],
    pins_down=["Ti-6Al-4V, varied footprints and heights (S1)"],
    still_guessed=["all dimensions"],
    min_wall=2.5, min_hole=6.0, section_axis="y",
    method="Trapezoidal wedge from medlib.wedge with one rectangular through window.",
    print_note="Fits FT-1 at full size lying on its side (18 x 16 x 8 mm).",
    section_suggestion="The whole wedge, on its side.",
    role="A general-purpose opening wedge for foot osteotomies and fusions, sized to the correction, packed with graft.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
