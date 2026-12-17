"""Spineart Juliet Ti cage (typical TLIF size) (SLM Ti-6Al-4V ELI; FDA 510(k) K153621 and later).
Reconstruction for issue 579 (grade D): a typical 28 x 10 mm cage (no size in the summaries read); 72.5 % porosity and 650 um pores are the maker's press-release figures (S3).
The porous scaffold is represented by a dodecahedral cell solved to the maker's 72.5 % porosity and 650 um pores (S3).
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
    "L": Dim(28.0, "est.: typical; none stated", "+-4"),
    "W": Dim(10.0, "est.", "+-2"),
    "H": Dim(11.0, "est.", "+-3"),
    "lordosis": Dim(6.0, "est.", "+-6", unit="deg"),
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
lat = medlib.Lattice(
    "dodecahedron",
    {"pore_um": (650, "S3 (maker press release)"), "porosity_pct": (72.5, "S3 (maker press release)")},
    "est.: S3 says interconnected porous scaffold; the cell is not named",
)
part = Part(
    slug=SLUG, name="Spineart Juliet Ti cage, typical size (SLM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="SLM (selective laser melting; S2)", grade="D",
    grade_reason="no size stated; typical envelope",
    sources=S, dims=d,
    plausible=["bullet outline", "window", "teeth"],
    pins_down=["porosity 72.5 % and pore 650 um (S3, maker)", "SLM (S2)"],
    still_guessed=["all dimensions", "cell type"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Bullet outline with a lordotic wedge, window and teeth; lattice as a separate coupon.",
    print_note="Fits FT-1 at full size; print the whole cage and the lattice coupon.",
    role="Placed in the disc space (posterior, oblique or transforaminal approaches) to restore height and hold graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
