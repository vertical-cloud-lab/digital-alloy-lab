"""Centinel Spine STALIF L FLX anterior integrated interbody (laser-sintered porous Ti-6Al-4V; FDA 510(k) K173347).
Reconstruction for issue 579 (grade D): a typical anterior lumbar interbody (ALIF) size; sizes are not tabulated in the summary (S1).
No pore size or porosity is published in the sources read, so no lattice section is built; the porous body is
drawn solid in the envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG)
d = {
    "L": Dim(32.0, "est.: typical ALIF width; none stated (S1)", "+-6"),
    "W": Dim(25.0, "est.: typical ALIF depth; none stated (S1)", "+-4"),
    "H": Dim(14.0, "est.: typical ALIF height; none stated (S1)", "+-4"),
    "lordosis": Dim(10.0, "est.: typical lordosis; none stated (S1)", "+-6", unit="deg"),
    "window_l": Dim(round(32.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
    "window_w": Dim(round(25.0 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["W"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "d-shape", D["L"], D["W"], h_low, D["H"], lord_axis="y", 
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="Centinel Spine STALIF L FLX ALIF cage, typical size (laser-sintered Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="LPBF (laser sintered; S1)", grade="D",
    grade_reason="no dimension stated; a typical ALIF envelope",
    sources=S, dims=d,
    plausible=["d-shape outline", "central graft window", "teeth"],
    pins_down=["family type, material and process only (S1)"],
    still_guessed=["all dimensions", "the integrated plate and screws are omitted"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="D-shape outline extruded, wedge across the depth, with a graft window and teeth.",
    print_note="Fits FT-1 on a T3 plate at reduced scale if needed; envelope only.",
    role="Placed from the front of the abdomen into the disc space (ALIF), with integrated screws that fix it to the adjacent vertebrae without a separate plate.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
