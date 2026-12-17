"""Alphatec IdentiTi lateral interbody (LIF) (additive porous CP Ti Grade 2 per ASTM F67; FDA 510(k) K183705 and later).
Reconstruction for issue 579 (grade B): one listed LIF size, GUDID record 100-10184515-S (S4: IDENTITi LIF POROUS Ti
SPACER, 10 x 18 x 45 mm, 15 deg, with height, width, length and angle in its structured size fields); the lateral
lordosis runs across the width. Window, corner radius and teeth are plausible estimates.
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
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "material (CP Ti per ASTM F67) and the layer-wise porous build",
                                                "S2": "the IdentiTi size list (brand search)"}, extra=(
    refpart.Source("S4", "GUDID record 100-10184515-S: IDENTITi LIF POROUS Ti SPACER, 10 x 18 x 45 mm, 15° "
                   "(structured sizes: height 10 mm, width 18 mm, length 45 mm, angle 15°)", "US FDA (GUDID, via openFDA)",
                   "2026-12", "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22100-10184515-S%22",
                   "US-gov public record", "length, width, height and lordosis of the modeled size"),))
d = {
    "L": Dim(45.0, "S4 GUDID 100-10184515-S (stated length)", "exact"),
    "W": Dim(18.0, "S4 GUDID 100-10184515-S (stated width)", "exact"),
    "H": Dim(10.0, "S4 GUDID 100-10184515-S (stated height); taken as the tall (anterior) side, est.", "exact"),
    "lordosis": Dim(15.0, "S4 GUDID 100-10184515-S (stated angle)", "exact", unit="deg"),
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
    slug=SLUG, name="Alphatec IdentiTi LIF porous Ti spacer 100-10184515-S, 10 x 18 x 45 mm, 15 deg (additive CP Ti)",
    catalog_id=SLUG, material="CP Ti", process="powder bed fusion (layer-wise additive porous Ti; process not named)", grade="B",
    grade_reason="length, width, height and lordosis are one GUDID record's stated sizes (S4, structured fields); the window, corner radius and teeth are plausible",
    sources=S, dims=d,
    plausible=["rounded rectangle", "central window", "teeth"],
    pins_down=["10 x 18 x 45 mm, 15 deg (S4, GUDID 100-10184515-S)"],
    still_guessed=["whether 10 mm is the anterior or the posterior height", "window", "corner radius", "porous structure"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Rounded rectangle extruded and cut by a wedge across the width; window and teeth cut from it.",
    print_note="{fit} Print the whole cage lying on one endplate.",
    role="Placed from the side (lateral lumbar interbody fusion) into the disc space, it restores height and holds bone graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
