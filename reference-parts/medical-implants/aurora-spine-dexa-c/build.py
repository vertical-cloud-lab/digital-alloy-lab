"""Aurora Spine DEXA-C cervical interbody (3D-printed porous Ti per ASTM F3001; FDA 510(k) K210521).
Reconstruction for issue 579 (grade D): a typical anterior cervical (ACDF) size; none stated in the summary (S1).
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
    "L": Dim(14.0, "est.: typical cervical cage width", "+-2"),
    "W": Dim(12.0, "est.: typical cervical depth", "+-2"),
    "H": Dim(7.0, "est.", "+-2"),
    "lordosis": Dim(6.0, "est.", "+-4", unit="deg"),
    "window_l": Dim(round(14.0 * 0.55, 1), "est.: central graft window, about 55 % of the length", "+-3"),
    "window_w": Dim(round(12.0 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["W"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "rounded-rect", D["L"], D["W"], h_low, D["H"], lord_axis="y", r=2.5,
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="Aurora Spine DEXA-C cervical cage, typical size (3D-printed Ti)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (3D printed; process not named)", grade="D",
    grade_reason="no size stated; a typical cervical envelope",
    sources=S, dims=d,
    plausible=["rounded rectangle", "window", "teeth"],
    pins_down=["porous, three density options (S1)"],
    still_guessed=["all dimensions", "titanium alloy grade (S1 says Ti per ASTM F3001, taken as Ti-6Al-4V)"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Rounded rectangle extruded and cut by a wedge; window and teeth.",
    print_note="Fits FT-1 at full size.",
    role="Placed from the front of the neck into the disc space (ACDF) to restore height and hold graft.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
