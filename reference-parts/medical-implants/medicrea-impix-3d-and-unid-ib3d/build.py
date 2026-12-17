"""Medicrea IMPIX 3D Print lumbar cage (AM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K163595).
Reconstruction for issue 579 (grade D): a typical TLIF/PLIF-class cage; no size table was found (S1).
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
    "L": Dim(26.0, "est.: typical lumbar cage length; none stated (S1)", "+-4"),
    "W": Dim(10.0, "est.", "+-2"),
    "H": Dim(11.0, "est.", "+-3"),
    "lordosis": Dim(6.0, "est.", "+-6", unit="deg"),
    "window_l": Dim(round(26.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
    "window_w": Dim(round(10.0 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["L"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "bullet", D["L"], D["W"], h_low, D["H"], lord_axis="x", nose=7.0, tip_w=4.0,
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=4.0, inserter_side="-x")
part = Part(
    slug=SLUG, name="Medicrea IMPIX 3D Print cage, typical size (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; process not named)", grade="D",
    grade_reason="no size stated; typical envelope of the class",
    sources=S, dims=d,
    plausible=["bullet outline", "window", "teeth"],
    pins_down=["material and process only (S1)"],
    still_guessed=["all dimensions", "patient-matched UNiD variants differ per patient"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Bullet outline extruded and cut by the lordotic wedge; window and teeth cut from it.",
    print_note="Fits FT-1 at full size.",
    role="Stock cage placed in the disc space to restore height and hold graft; the UNiD variants are matched to a patient's planned alignment.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
