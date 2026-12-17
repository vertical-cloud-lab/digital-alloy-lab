"""Orthofix FORZA Ti spacer, straight (PLIF/TLIF) (3D-printed Ti-6Al-4V per ASTM F3001; FDA 510(k) K203576).
Reconstruction for issue 579 (grade B): the straight 9 mm wide, 27 mm long, 12 mm tall, 0 degree spacer of GUDID
record 38-2112SP (S4, "9W X 27L X 12H, 0 deg STRAIGHT, STERILE"). The bullet nose, graft window, teeth and inserter
hole are plausible.
No pore size or porosity is published in the sources read, so no lattice section is built; the porous body is
drawn solid in the envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import refpart  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, extra=(
    refpart.Source("S4", "GUDID record 38-2112SP: 9W X 27L X 12H, 0 deg STRAIGHT, STERILE (FORZA Ti)",
                   "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%2238-2112SP%22",
                   "US-gov public record", "width, length, height and lordosis (0 deg) of the modeled size"),
))
d = {
    "L": Dim(27.0, "S4 GUDID 38-2112SP (stated)", "exact"),
    "W": Dim(9.0, "S4 GUDID 38-2112SP (stated)", "exact"),
    "H": Dim(12.0, "S4 GUDID 38-2112SP (stated)", "exact"),
    "lordosis": Dim(0.0, "S4 GUDID 38-2112SP (stated 0 deg)", "exact", unit="deg"),
    "nose": Dim(7.0, "est.: bullet nose length for distraction on insertion", "+-2"),
    "tip_w": Dim(4.0, "est.", "+-1"),
    "window_l": Dim(13.5, "est.: central graft window, about 50 % of the length", "+-3"),
    "window_w": Dim(4.5, "est.: about 50 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
    "inserter_d": Dim(4.0, "est.: threaded inserter hole at the trailing end", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
cage = medlib.interbody_cage(
    "bullet", D["L"], D["W"], D["H"], D["H"], lord_axis="x", nose=D["nose"], tip_w=D["tip_w"],
    windows=[(-1.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=D["inserter_d"], inserter_side="-x")
part = Part(
    slug=SLUG, name="Orthofix FORZA Ti straight spacer, 9 x 27 mm, 12 mm, 0 deg (3D-printed Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (3D printing; S1)", grade="B",
    grade_reason="width, length, height and lordosis are stated in GUDID record 38-2112SP (S4); the nose, window, "
                 "teeth and inserter hole are plausible",
    sources=S, dims=d,
    plausible=["bullet outline", "window", "teeth", "inserter hole", "porous body drawn solid in the envelope"],
    pins_down=["9 x 27 mm, 12 mm, 0 deg, straight (S4 GUDID 38-2112SP)", "3D-printed Ti-6Al-4V (S1)"],
    still_guessed=["nose", "window", "teeth", "gradient pore structure"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Bullet outline extruded to the stated height (0 deg, so no wedge slope); window, teeth and inserter "
           "hole cut from it.",
    print_note="{fit} Lay it on its side (lying flat it is 12 mm tall, over T3's 11 mm) and print the whole spacer.",
    role="A posterior lumbar interbody spacer that restores disc height and holds bone graft while the vertebrae "
         "fuse; pedicle screws carry most of the load.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
