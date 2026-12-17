"""Camber Spine SPIRA-C Open Matrix cervical interbody (AM Ti-6Al-4V per ASTM F3001; FDA 510(k) K234077).
Reconstruction for issue 579 (grade C): the 15 x 18 mm, 9 mm, 7 degree SPIRA-C size from the GUDID string (S2); the open spiral matrix is represented by a periodic cell solved to the maker's claims (S3).
The open spiral matrix is represented by a periodic diamond cell solved to the maker's claimed pore size and porosity (S3).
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
    "L": Dim(18.0, "S2 GUDID string (stated 15 x 18; which is width and which depth is inferred)", "+-1"),
    "W": Dim(15.0, "S2 GUDID string (stated)", "+-1"),
    "H": Dim(9.0, "S2 GUDID string (stated height); taken as the tall (anterior) side, est.", "+-1"),
    "lordosis": Dim(7.0, "S2 GUDID string (stated)", "exact", unit="deg"),
    "window_l": Dim(round(18.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
    "window_w": Dim(round(15.0 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["W"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "rounded-rect", D["L"], D["W"], h_low, D["H"], lord_axis="y", r=3.0,
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
lat = medlib.Lattice(
    "diamond",
    {"pore_um": (500, "S3 (maker claim)"), "porosity_pct": (80, "S3 (maker claim)")},
    "est.: the spiral open matrix with arched supports is not a standard cell; a diamond cell stands in for it",
)
part = Part(
    slug=SLUG, name="Camber SPIRA-C Open Matrix cervical cage, 15 x 18 mm, 9 mm, 7 deg (AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (additive manufacturing; process not named)", grade="C",
    grade_reason="footprint, height and lordosis are the GUDID string (S2), order inferred; the spiral-arch frame is an envelope with a window",
    sources=S, dims=d,
    plausible=["rounded rectangle", "one large graft window in place of the spiral-arch openings", "teeth"],
    pins_down=["15 x 18 x 9 mm, 7 deg (S2)", "pore about 500 um and 80 % porosity are maker claims (S3)"],
    still_guessed=["the spiral-arch structure", "window", "whether 80 % applies to the whole body"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Rounded rectangle extruded and cut by a wedge; a window and teeth. The lattice section is a separate coupon.",
    print_note="Fits FT-1 at full size; print the whole cage and the lattice coupon.",
    role="Placed from the front of the neck into the disc space (ACDF) to restore height and hold graft.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
