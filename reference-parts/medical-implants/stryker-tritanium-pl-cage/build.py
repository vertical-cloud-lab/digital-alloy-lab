"""Stryker Tritanium PL posterior lumbar cage (additively manufactured Ti-6Al-4V, FDA 510(k) K152304 and later).
Reconstruction for issue 579 (grade B): the 9 x 28 mm, 10 mm, 6 degree size from the stated catalog dimensions (S6
GUDID); the bullet nose, graft window, side windows, teeth and inserter hole are plausible. The Tritanium structure
is represented by a stochastic (Voronoi) unit cell solved to the sell sheet's porosity and pore size (S5).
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
    "L": Dim(28.0, "S6 GUDID (stated; 23, 28 and 32 mm offered)", "exact"),
    "W": Dim(9.0, "S6 GUDID (stated; 9 or 11 mm)", "exact"),
    "H": Dim(10.0, "S6 GUDID (stated; 6-16 mm); taken as the leading (anterior) height (est.)", "exact"),
    "lordosis": Dim(6.0, "S6 GUDID (stated; 0, 6 or 12 deg)", "exact", unit="deg"),
    "nose": Dim(7.0, "est.: bullet nose length for distraction on insertion", "+-2"),
    "tip_w": Dim(3.5, "est.", "+-1"),
    "window_l": Dim(13.0, "est.: central graft window", "+-3"),
    "window_w": Dim(4.5, "est.", "+-1"),
    "side_window_l": Dim(9.0, "est.: lateral window", "+-3"),
    "side_window_h": Dim(4.0, "est.", "+-1"),
    "tooth_pitch": Dim(1.6, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
    "inserter_d": Dim(4.0, "est.: threaded inserter hole at the trailing end", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
h_back = D["H"] - D["L"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "bullet", D["L"], D["W"], h_back, D["H"], lord_axis="x", nose=D["nose"], tip_w=D["tip_w"],
    windows=[(-1.5, 0.0, D["window_l"], D["window_w"], 1.2)],
    side_windows=[("y", -2.0, D["side_window_h"], D["side_window_l"], 1.2)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=D["inserter_d"], inserter_side="-x")
lat = medlib.Lattice(
    "voronoi",
    {"pore_um": (450, "S5 sell sheet: 400-500 um (midpoint)"), "porosity_pct": (60, "S5 sell sheet: 55-65 % (midpoint)")},
    "Tritanium is a randomized (stochastic) structure (S5); a periodic Voronoi foam stands in for it",
)
part = Part(
    slug=SLUG, name="Stryker Tritanium PL posterior lumbar cage, 9 x 28 mm, 10 mm, 6 deg (AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="LPBF (Stryker's laser rapid manufacturing)", grade="B",
    grade_reason="footprint, height and lordosis are the stated catalog values (S6); windows, nose, teeth and the "
                 "inserter hole are plausible",
    sources=S, dims=d,
    plausible=["bullet nose", "graft and side windows", "teeth", "inserter hole",
               "the porous body is drawn solid in the envelope; see the lattice section"],
    pins_down=["28 x 9 mm footprint, 10 mm height, 6 deg lordosis (S6)", "pore 400-500 um and 55-65 % porosity (S5)"],
    still_guessed=["window sizes and the split between solid and porous regions"],
    min_wall=0.3, min_hole=0.4, section_axis="y",
    method="Bullet outline extruded and cut by the lordotic wedge; windows and teeth cut from it.",
    print_note="Fits FT-1 at full size (T3 plate on its side, or D40 standing up). Print the whole cage and the "
               "lattice coupon.",
    role="Placed in the disc space from behind (posterior lumbar interbody fusion), usually in pairs, it restores disc "
         "height and lordosis and holds bone graft while the two vertebrae fuse; pedicle screws and rods carry most "
         "of the load.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
