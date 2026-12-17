"""Spinal Elements Ventana A anterior lumbar interbody (AM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K253559).
Reconstruction for issue 579 (grade D): a typical ALIF size with lordosis up to 20 degrees (S1); the three screws are not modeled.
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
    "L": Dim(34.0, "est.: typical ALIF width; none stated (S1)", "+-6"),
    "W": Dim(26.0, "est.", "+-4"),
    "H": Dim(14.0, "est.", "+-4"),
    "lordosis": Dim(12.0, "S1 states 20 deg or less for the screwed version; 12 deg chosen, est.", "+-8", unit="deg"),
    "window_l": Dim(round(34.0 * 0.55, 1), "est.: central graft window, about 55 % of the length", "+-3"),
    "window_w": Dim(round(26.0 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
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
    slug=SLUG, name="Spinal Elements Ventana A ALIF cage, typical size (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; process not named)", grade="D",
    grade_reason="no size stated; a typical ALIF envelope",
    sources=S, dims=d,
    plausible=["d-shape outline", "window", "teeth"],
    pins_down=["lordosis 20 deg or less, three screws (S1)"],
    still_guessed=["all dimensions", "screw holes omitted"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="D-shape outline extruded with a wedge across the depth; window and teeth cut from it.",
    print_note="Envelope only; fits FT-1 at reduced scale.",
    role="Placed from the front (ALIF) into the disc space, with three screws into the adjacent vertebrae.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
