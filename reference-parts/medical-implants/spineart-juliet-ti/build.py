"""Spineart JULIET Ti PO posterior lumbar cage (SLM Ti-6Al-4V ELI; FDA 510(k) K153621 and later).
Reconstruction for issue 579 (grade B): the 24 mm long, 8 mm wide, 8 mm tall, 6 degree JULIET Ti PO of GUDID record
JUN-P6 24 08-S (S5, "LUMBAR POSTERIOR Ti CAGE", structured sizes Length 24 mm, Width 8 mm, Height 8 mm, Angle
6 deg). PO is the posterior (PLIF) cage, drawn as a straight bullet with the lordosis along its length. The nose,
window, teeth and inserter hole are plausible; 72.5 % porosity and 650 um pores are the maker's press-release
figures (S3).
The porous scaffold is represented by a dodecahedral cell solved to the maker's 72.5 % porosity and 650 um pores (S3).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import refpart  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, extra=(
    refpart.Source("S5", "GUDID record JUN-P6 24 08-S: LUMBAR POSTERIOR Ti CAGE (JULIET Ti PO; Length 24 mm, "
                   "Width 8 mm, Height 8 mm, Angle 6 deg)", "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22JUN-P6%2024%2008-S%22",
                   "US-gov public record", "length, width, height and lordosis of the modeled size"),
))
d = {
    "L": Dim(24.0, "S5 GUDID JUN-P6 24 08-S (stated Length)", "exact"),
    "W": Dim(8.0, "S5 GUDID JUN-P6 24 08-S (stated Width)", "exact"),
    "H": Dim(8.0, "S5 GUDID JUN-P6 24 08-S (stated Height); taken as the leading (anterior) height (est.)", "exact"),
    "lordosis": Dim(6.0, "S5 GUDID JUN-P6 24 08-S (stated Angle)", "exact", unit="deg"),
    "nose": Dim(6.0, "est.: bullet nose length for distraction on insertion", "+-2"),
    "tip_w": Dim(3.5, "est.", "+-1"),
    "window_l": Dim(11.0, "est.: central graft window, about 45 % of the length", "+-3"),
    "window_w": Dim(3.6, "est.: about 45 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.5, "est.", "+-0.2"),
    "inserter_d": Dim(3.5, "est.: threaded inserter hole at the trailing end", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
h_back = D["H"] - D["L"] * math.tan(math.radians(D["lordosis"]))  # trailing (posterior) end
cage = medlib.interbody_cage(
    "bullet", D["L"], D["W"], h_back, D["H"], lord_axis="x", nose=D["nose"], tip_w=D["tip_w"],
    windows=[(-1.0, 0.0, D["window_l"], D["window_w"], 1.2)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=D["inserter_d"], inserter_side="-x")
lat = medlib.Lattice(
    "dodecahedron",
    {"pore_um": (650, "S3 (maker press release)"), "porosity_pct": (72.5, "S3 (maker press release)")},
    "est.: S3 says interconnected porous scaffold; the cell is not named",
)
part = Part(
    slug=SLUG, name="Spineart JULIET Ti PO cage, 24 x 8 mm, 8 mm, 6 deg (SLM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="SLM (selective laser melting; S2)", grade="B",
    grade_reason="length, width, height and lordosis are the structured sizes of GUDID record JUN-P6 24 08-S (S5); "
                 "the nose, window, teeth and inserter hole are plausible",
    sources=S, dims=d,
    plausible=["bullet outline", "window", "teeth", "inserter hole",
               "the porous body is drawn solid in the envelope; see the lattice section"],
    pins_down=["24 x 8 mm, 8 mm, 6 deg (S5 GUDID JUN-P6 24 08-S)", "porosity 72.5 % and pore 650 um (S3, maker)",
               "SLM (S2)"],
    still_guessed=["nose, window and teeth", "which end the stated height is measured at", "cell type"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Bullet outline with a lordotic wedge along the length, window, teeth and inserter hole; lattice as a "
           "separate coupon.",
    print_note="Fits FT-1 at full size (8 mm tall lying flat): print the whole cage and the lattice coupon.",
    role="Placed in the disc space from behind (posterior lumbar interbody fusion), usually in pairs, to restore "
         "height and hold graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
