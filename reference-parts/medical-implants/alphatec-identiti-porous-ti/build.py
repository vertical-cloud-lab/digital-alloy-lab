"""Alphatec IdentiTi lateral interbody (LIF) (additive porous CP Ti Grade 2 per ASTM F67; FDA 510(k) K183705 and later).
Reconstruction for issue 579 (grade C): the 18 x 45 mm, 10 mm, 15 degree LIF size from the GUDID list (S2); lateral lordosis runs across the width.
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
    "L": Dim(45.0, "S2 GUDID LIF example (stated; order height x width x length inferred)", "+-1"),
    "W": Dim(18.0, "S2 GUDID LIF example (stated)", "+-1"),
    "H": Dim(10.0, "S2 GUDID LIF example (stated); taken as the tall side, est.", "+-1"),
    "lordosis": Dim(15.0, "S2 GUDID LIF example (stated)", "exact", unit="deg"),
    "window_l": Dim(round(45.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
    "window_w": Dim(round(18.0 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["W"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "rounded-rect", D["L"], D["W"], h_low, D["H"], lord_axis="y", r=5.0,
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="Alphatec IdentiTi LIF cage, 18 x 45 mm, 10 mm, 15 deg (additive CP Ti)",
    catalog_id=SLUG, material="CP Ti", process="powder bed fusion (layer-wise additive porous Ti; process not named)", grade="C",
    grade_reason="size from a GUDID example string (S2) whose order is inferred; shape and windows plausible",
    sources=S, dims=d,
    plausible=["rounded rectangle", "central window", "teeth"],
    pins_down=["10 x 18 x 45 mm, 15 deg LIF example (S2)"],
    still_guessed=["number order", "window", "corner radius", "porous structure"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Rounded rectangle extruded and cut by a wedge across the width; window and teeth cut from it.",
    print_note="Too long for FT-1 whole (45 mm); print a 25 mm section.",
    role="Placed from the side (lateral lumbar interbody fusion) into the disc space, it restores height and holds bone graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
