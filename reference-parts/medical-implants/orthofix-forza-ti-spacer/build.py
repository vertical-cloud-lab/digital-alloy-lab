"""Orthofix FORZA Ti spacer (PLIF/TLIF) (3D-printed Ti-6Al-4V per ASTM F3001; FDA 510(k) K203576).
Reconstruction for issue 579 (grade D): a 28 x 10 mm, 10 mm cage inside the stated family range (S2: 10 and 12 mm widths, 24 and 28 mm lengths, 6.5-12.5 mm heights); the size and shape are typical of the class.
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
    "L": Dim(28.0, "S2 GUDID (24 or 28 mm offered; 28 chosen)", "exact"),
    "W": Dim(10.0, "S2 GUDID (10 or 12 mm offered; 10 chosen)", "exact"),
    "H": Dim(10.0, "S2 GUDID (6.5-12.5 mm range; 10 mm chosen as mid-range)", "+-3"),
    "lordosis": Dim(6.0, "est.: common lordotic option; not stated for this family", "+-6", unit="deg"),
    "window_l": Dim(round(28.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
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
    slug=SLUG, name="Orthofix FORZA Ti spacer, 10 x 28 mm, 10 mm (3D-printed Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (3D printing; S1)", grade="D",
    grade_reason="only family ranges are stated (S2); the chosen size and the shape are plausible",
    sources=S, dims=d,
    plausible=["bullet outline", "window", "teeth", "lordosis 6 deg"],
    pins_down=["10 and 12 mm widths, 24 and 28 mm lengths, 6.5-12.5 mm heights (S2)"],
    still_guessed=["lordosis", "nose", "window", "gradient pore structure"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Bullet outline extruded and cut by a wedge; window and teeth cut from it.",
    print_note="Fits FT-1 at full size.",
    role="A posterior lumbar interbody spacer that restores disc height and holds bone graft while the vertebrae fuse; pedicle screws carry most of the load.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
