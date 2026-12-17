"""Medtronic ARTiC-L 3D Ti spinal system with TiONIC technology (AM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K171689).
Reconstruction for issue 579 (grade C): the 25 x 12 mm, 8 mm, 5 degree size from the GUDID string (S4); which GUDID number is which dimension is read from the string order, so the envelope is C.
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
    "L": Dim(25.0, "S4 GUDID string (stated length 25-30 mm)", "exact"),
    "W": Dim(12.0, "S4 GUDID string (stated width 12 mm)", "exact"),
    "H": Dim(8.0, "S4 GUDID string (8-15 mm high); taken as the tall (leading) end, est.", "+-1"),
    "lordosis": Dim(5.0, "S4 GUDID string (stated)", "exact", unit="deg"),
    "window_l": Dim(round(25.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
    "window_w": Dim(round(12.0 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["L"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "bullet", D["L"], D["W"], h_low, D["H"], lord_axis="x", nose=7.0, tip_w=5.0,
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=4.0, inserter_side="-x")
part = Part(
    slug=SLUG, name="Medtronic ARTiC-L 3D Ti TLIF/PLIF cage, 12 x 25 mm, 8 mm, 5 deg (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; process not named)", grade="C",
    grade_reason="footprint, height and lordosis come from the GUDID description string (S4), whose number order is inferred; nose, windows and teeth are plausible",
    sources=S, dims=d,
    plausible=["bullet nose", "central graft window", "endplate teeth", "inserter hole"],
    pins_down=["12 mm width, 25-30 mm length, 8-15 mm height, 5 deg (S4)"],
    still_guessed=["nose shape", "window sizes", "porous endplate structure"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Bullet outline extruded and cut by the lordotic wedge; central window and teeth cut from it.",
    print_note="Fits FT-1 at full size (25 x 12 x 8 mm). Print the whole cage.",
    role="Placed in the disc space from behind (posterior or transforaminal lumbar interbody fusion), it restores disc height and lordosis and holds bone graft while the vertebrae fuse; pedicle screws and rods carry most of the load.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
