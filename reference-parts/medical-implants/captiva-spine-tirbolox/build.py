"""Captiva Spine TirboLOX-L lumbar interbody fusion device (3D-printed Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K180990).
Reconstruction for issue 579 (grade C): the 9.5 x 28 mm, 14 mm size from the GUDID string (S3); a 6 degree lordotic option is among those offered (S1).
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
    "L": Dim(28.0, "S3 GUDID (stated)", "exact"),
    "W": Dim(9.5, "S3 GUDID (stated)", "exact"),
    "H": Dim(14.0, "S3 GUDID (stated height); taken as the tall end, est.", "+-1"),
    "lordosis": Dim(6.0, "S1 (3, 6 and 15 deg offered; 6 deg chosen as a typical option)", "est.", unit="deg"),
    "window_l": Dim(round(28.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
    "window_w": Dim(round(9.5 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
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
    slug=SLUG, name="Captiva Spine TirboLOX-L lumbar cage, 9.5 x 28 mm, 14 mm, 6 deg (3D-printed Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; 3D printing, process not named)", grade="C",
    grade_reason="width, length and height are the GUDID string (S3); lordosis is one of the offered options; nose, windows and teeth are plausible",
    sources=S, dims=d,
    plausible=["bullet nose", "central window", "teeth", "inserter hole"],
    pins_down=["9.5 x 28 x 14 mm (S3)", "lordosis offered in 3, 6 and 15 deg (S1)"],
    still_guessed=["nose", "windows", "which lordosis the 14 mm GUDID size has"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Bullet outline extruded and cut by the lordotic wedge; window and teeth cut from it.",
    print_note="Fits FT-1 at full size (28 x 9.5 x 14 mm). Print the whole cage.",
    role="Placed in the disc space from behind (PLIF), usually in pairs, it restores disc height and holds bone graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
