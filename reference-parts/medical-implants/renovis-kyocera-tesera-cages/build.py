"""Renovis / Kyocera Tesera X lateral interbody cage (AM then machined Ti-6Al-4V per ASTM F2924; FDA 510(k) K153250 and later).
Reconstruction for issue 579 (grade B): the 50 x 18 mm, 20 mm, 7 degree size is one listed implant's stated size
(GUDID record 1081-501-820, S6); lateral lordosis runs across the width. The record calls the cage convex, but the
endplate faces are drawn flat; windows and teeth are plausible.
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
S = medlib.sources_from_catalog(SLUG, extra=(refpart.Source(
    "S6", "GUDID record catalog 1081-501-820: Tesera X Cage, 50mm x 18mm x 20mm, Convex 7\u00b0, T3 (sterile; K181655)",
    "US FDA (GUDID, via openFDA)", "2026-12",
    "https://api.fda.gov/device/udi.json?search=catalog_number:%221081-501-820%22",
    "US-gov public record",
    "length 50 mm, width 18 mm, height 20 mm and 7 deg lordosis of the modeled size"),))
d = {
    "L": Dim(50.0, "S6 GUDID 1081-501-820 (stated: 50mm, the first number; Tesera X trials in S4 keep 60 x 22 mm "
                   "and step only the third number, so the order is length x width x height)", "exact"),
    "W": Dim(18.0, "S6 GUDID 1081-501-820 (stated: 18mm)", "exact"),
    "H": Dim(20.0, "S6 GUDID 1081-501-820 (stated: 20mm); taken as the tall (anterior) side, est.", "exact"),
    "lordosis": Dim(7.0, "S6 GUDID 1081-501-820 (stated: 7 deg)", "exact", unit="deg"),
    "window_l": Dim(round(50.0 * 0.55, 1), "est.: central graft window, about 55 % of the length", "+-3"),
    "window_w": Dim(round(18.0 * 0.55, 1), "est.: about 55 % of the width", "+-1"),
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
    slug=SLUG, name="Renovis Tesera X lateral cage, 50 x 18 mm, 20 mm, 7 deg (AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (AM, then machined; S1, S2)", grade="B",
    grade_reason="length, width, height and lordosis are one listed implant's stated size (GUDID 1081-501-820, S6); "
                 "the endplates are drawn flat (the record says convex); windows and teeth are plausible",
    sources=S, dims=d,
    plausible=["rounded-rectangle outline", "two graft windows merged into one", "teeth"],
    pins_down=["50 x 18 mm footprint, 20 mm height, 7 deg (S6, GUDID 1081-501-820)"],
    still_guessed=["whether 20 mm is the anterior or the posterior height", "the convex endplate curvature (drawn flat)",
                   "window layout", "corner radius", "teeth", "porous structure"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Rounded rectangle extruded and cut by a wedge across the width (lateral lordosis); a graft window and teeth cut from it.",
    print_note="Does not fit FT-1 whole at full size: its thinnest extent is the 18 mm width, so it stands at least "
               "18 mm tall in any orientation, over T3's 11 mm and D40's 15 mm. Print print/lower-half-11mm.stl (the "
               "lower half at full size, on T3), or the whole cage at 0.70x on D40.",
    role="Placed from the side of the patient (lateral lumbar interbody fusion) into the disc space, it spans the vertebral ring, restores height and holds bone graft; supplemental fixation is usually added.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
