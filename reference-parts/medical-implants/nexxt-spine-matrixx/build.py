"""Nexxt Spine MATRIXX lateral interbody (AM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K171140 and later).
Reconstruction for issue 579 (grade C): the 22 x 60 mm, 12 mm lateral size from the GUDID string (S3); the lattice inside the frame uses S1's 300-700 um pores.
The internal lattice is represented by an octet cell with the 500 um pore size from S1 (300-700 um); porosity is not published, so 65 % is an estimate.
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
    "L": Dim(60.0, "S3 GUDID string (stated)", "exact"),
    "W": Dim(22.0, "S3 GUDID string (stated)", "exact"),
    "H": Dim(12.0, "S3 GUDID string (stated)", "exact"),
    "lordosis": Dim(0.0, "S3 GUDID string (the 12 mm size lists no angle; 14 deg exists on the 16 mm size)", "exact", unit="deg"),
    "window_l": Dim(round(60.0 * 0.55, 1), "est.: central graft window, about 55 % of the length", "+-3"),
    "window_w": Dim(round(22.0 * 0.55, 1), "est.: about 55 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["W"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "rounded-rect", D["L"], D["W"], h_low, D["H"], lord_axis="y", r=6.0,
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
lat = medlib.Lattice(
    "octet",
    {"pore_um": (500, "S1 (300-700 um, midpoint)"), "porosity_pct": (65, "est.: not published")},
    "est.: S1 says a geometric lattice inside a structural frame; the cell is not named",
)
part = Part(
    slug=SLUG, name="Nexxt Spine MATRIXX lateral cage, 22 x 60 mm, 12 mm (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (additive manufacturing; process not named)", grade="C",
    grade_reason="width, length and height are the GUDID string (S3); frame, window and teeth are plausible",
    sources=S, dims=d,
    plausible=["rounded rectangle", "large vertical cavity", "teeth"],
    pins_down=["22 x 60 x 12 mm (S3)", "pores 300-700 um and roughness about 7 um (S1)"],
    still_guessed=["porosity (est. 65 %)", "cell type", "frame thickness"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Rounded rectangle with a large vertical cavity and teeth; the lattice section is a coupon.",
    print_note="Too long for FT-1 whole (60 mm); print a 25 mm section and the lattice coupon.",
    role="Placed from the side (lateral lumbar interbody fusion) into the disc space, it restores height and holds bone graft inside its lattice and cavity.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
