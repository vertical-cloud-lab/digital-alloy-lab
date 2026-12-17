"""Captiva Spine TirboLOX-L lumbar interbody fusion device (3D-printed Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K180990).
Reconstruction for issue 579 (grade B): one listed size, GUDID record 19169-3011 (S5: 3D Lordotic 6° Cage 30mm x 9.5mm x
11mm). The order length x width x height is read from the TirboLOX-L list, where the middle number is always one of
the widths 8.5, 9.5, 10 or 11 mm and the last runs 7-14 mm (S3). Nose, window and teeth are plausible estimates.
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "3D-printed Ti-6Al-4V ELI; 3, 6 and 15 deg lordotic options",
                                                "S3": "the TirboLOX size list (brand search), used to read the number order"}, extra=(
    refpart.Source("S5", "GUDID record 19169-3011: TirboLOX-L Lumbar IBFD, 3D Lordotic 6° Cage 30mm x 9.5mm x 11mm",
                   "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%2219169-3011%22",
                   "US-gov public record", "length, width, height and lordosis of the modeled size"),))
d = {
    "L": Dim(30.0, "S5 GUDID 19169-3011 (stated 30 mm length)", "exact"),
    "W": Dim(9.5, "S5 GUDID 19169-3011 (stated 9.5 mm width; order read from S3's list)", "exact"),
    "H": Dim(11.0, "S5 GUDID 19169-3011 (stated 11 mm height); taken as the tall end, est.", "exact"),
    "lordosis": Dim(6.0, "S5 GUDID 19169-3011 (stated 6 deg)", "exact", unit="deg"),
    "window_l": Dim(round(30.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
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
    slug=SLUG, name="Captiva Spine TirboLOX-L 3D lordotic cage 19169-3011, 30 x 9.5 mm, 11 mm, 6 deg (3D-printed Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; 3D printing, process not named)", grade="B",
    grade_reason="length, width, height and lordosis are one GUDID record's stated size (S5; number order read from the size list, S3); nose, window and teeth are plausible",
    sources=S, dims=d,
    plausible=["bullet nose", "central window", "teeth", "inserter hole"],
    pins_down=["30 x 9.5 mm, 11 mm, 6 deg (S5, GUDID 19169-3011)", "lordosis offered in 3, 6 and 15 deg (S1)"],
    still_guessed=["nose", "windows", "teeth", "whether 11 mm is the tall end or the mean height"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Bullet outline extruded and cut by the lordotic wedge; window and teeth cut from it.",
    print_note="{fit} Print the whole cage lying on its side.",
    role="Placed in the disc space from behind (PLIF), usually in pairs, it restores disc height and holds bone graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
