"""SeaSpine WaveForm TA interbody (curved TLIF) (AM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K201073).
Reconstruction for issue 579 (grade D): a 36 x 11 mm, 9 mm, 8 degree curved cage; the GUDID string order (S4) is uncertain, so only a typical cage of the class with the stated numbers is drawn.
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
    "L": Dim(36.0, "S4 GUDID string (36 mm; which dimension it is, is uncertain)", "+-2"),
    "W": Dim(11.0, "S4 GUDID string (11 mm; order uncertain)", "+-2"),
    "H": Dim(9.0, "S4 GUDID string (9 mm; order uncertain)", "+-2"),
    "lordosis": Dim(8.0, "S4 GUDID string (8 deg)", "exact", unit="deg"),
    "window_l": Dim(round(36.0 * 0.55, 1), "est.: central graft window, about 55 % of the length", "+-3"),
    "window_w": Dim(round(11.0 * 0.45, 1), "est.: about 45 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["L"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "banana", D["L"], D["W"], h_low, D["H"], lord_axis="x", 
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="SeaSpine WaveForm TA curved cage, 36 x 11 mm, 9 mm, 8 deg (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; process not named)", grade="D",
    grade_reason="only the GUDID string numbers (order uncertain) and a plausible curved shape; no drawing",
    sources=S, dims=d,
    plausible=["banana curvature", "graft window", "teeth"],
    pins_down=["36 x 11 x 9 mm and 8 deg as GUDID numbers (S4), order uncertain"],
    still_guessed=["which number is which", "curvature", "lattice endplates", "window"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Banana outline extruded and cut by the lordotic wedge; central window and teeth cut from it.",
    print_note="Fits FT-1 at full size (36 mm long): print the whole cage lying down.",
    role="Placed through one side of the spine into the disc space (transforaminal lumbar interbody fusion), it restores height and holds graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
