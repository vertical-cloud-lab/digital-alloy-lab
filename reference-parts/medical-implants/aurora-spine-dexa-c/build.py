"""Aurora Spine DEXA-C cervical interbody (3D-printed porous Ti per ASTM F3001; FDA 510(k) K210521).
Reconstruction for issue 579 (grade B): one listed size, GUDID record 116-14167-07-MD (S3: Mid Density 14mm x 16mm x
7 deg x 7mm, the MED footprint); the 14 mm is taken as the AP depth and 16 mm as the width (the usual depth x width
order of cervical cages, est.). Window, corner radius and teeth are plausible estimates.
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "3D-printed porous Ti per ASTM F3001, three density options"}, extra=(
    refpart.Source("S3", "GUDID record 116-14167-07-MD: DEXA-C Cervical Interbody System, Mid Density 14mm x 16mm x 7° x 7mm",
                   "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22116-14167-07-MD%22",
                   "US-gov public record", "footprint, height and lordosis of the modeled size"),))
d = {
    "L": Dim(16.0, "S3 GUDID 116-14167-07-MD (stated 14 x 16 mm); 16 taken as the mediolateral width (est. order)", "exact"),
    "W": Dim(14.0, "S3 GUDID 116-14167-07-MD (stated); 14 taken as the AP depth (est. order)", "exact"),
    "H": Dim(7.0, "S3 GUDID 116-14167-07-MD (stated 7 mm); taken as the anterior (tall) height, est.", "exact"),
    "lordosis": Dim(7.0, "S3 GUDID 116-14167-07-MD (stated 7 deg)", "exact", unit="deg"),
    "window_l": Dim(round(16.0 * 0.55, 1), "est.: central graft window, about 55 % of the width", "+-3"),
    "window_w": Dim(round(14.0 * 0.5, 1), "est.: about 50 % of the depth", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["W"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "rounded-rect", D["L"], D["W"], h_low, D["H"], lord_axis="y", r=2.5,
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="Aurora Spine DEXA-C cervical cage 116-14167-07-MD, 14 x 16 mm, 7 mm, 7 deg (3D-printed Ti)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (3D printed; process not named)", grade="B",
    grade_reason="footprint, height and lordosis are one GUDID record's stated size (S3); which of 14 and 16 mm is the depth, the window and the teeth are estimates",
    sources=S, dims=d,
    plausible=["rounded rectangle", "window", "teeth"],
    pins_down=["14 x 16 mm, 7 mm, 7 deg (S3, GUDID 116-14167-07-MD)", "porous, three density options (S1; low, mid and high in S3's list)"],
    still_guessed=["which of 14 and 16 mm is the AP depth", "whether 7 mm is the anterior height", "window", "teeth", "titanium alloy grade (S1 says Ti per ASTM F3001, taken as Ti-6Al-4V)"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Rounded rectangle extruded and cut by a wedge; window and teeth.",
    print_note="{fit} Print the whole cage lying on one endplate.",
    role="Placed from the front of the neck into the disc space (ACDF) to restore height and hold graft.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
