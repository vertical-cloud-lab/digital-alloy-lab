"""restor3d TiDAL Lumbar Interbody Fusion System (additively manufactured Ti-6Al-4V per ASTM F2924, FDA 510(k)
K220523, 2022-06-17, and K234087, 2024-01-22).
Reconstruction for issue 579 (grade D): the summaries (S1, S2) describe large central graft windows, endplate
surface lattices and teeth, in PLIF, TLIF, ALIF, OLIF and LLIF footprints, but give no sizes. This models one
typical curved TLIF ("banana") cage, 28 mm chord, 10 mm wide and 10 mm tall, with two graft windows that follow the
curve, a lateral window and transverse teeth; every size is an estimate. The endplate lattice is drawn solid: no
pore size or porosity is published, so no lattice is solved.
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
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "lumbar interbody cage L2-S1, Ti-6Al-4V per ASTM F2924, additive; large central windows, endplate lattices "
          "and teeth (text only)",
    "S2": "the system's footprints by approach (PLIF, ALIF, TLIF, OLIF, LLIF), no sizes; cleaning and "
          "sterilization testing",
})
d = {
    "chord": Dim(28.0, "est.: typical TLIF cage length (outer chord); no sizes in S1 or S2", "+-6"),
    "W": Dim(10.0, "est.: typical TLIF cage width", "+-2"),
    "H": Dim(10.0, "est.: typical lumbar cage height (heights not in S1 or S2)", "+-3"),
    "lordosis": Dim(0.0, "est.: drawn without lordosis (TLIF cages are commonly 0-5 deg)", "+-5", unit="deg"),
    "radius_ratio": Dim(0.75, "est.: radius of the cage's center arc as a fraction of the chord (medlib default)",
                        "+-0.2", unit="ratio"),
    "window_l": Dim(7.5, "est.: two graft windows along the curve ('large central windows', S1)", "+-2"),
    "window_w": Dim(4.6, "est.: window width, leaving 2.7 mm walls", "+-1"),
    "window_x": Dim(5.2, "est.: window centers either side of the apex", "+-2"),
    "side_window_l": Dim(4.5, "est.: lateral window through the walls at the apex", "+-1.5"),
    "side_window_h": Dim(4.0, "est.", "+-1"),
    "tooth_pitch": Dim(1.6, "est.: transverse endplate teeth (S1 mentions teeth)", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
L, W, H = D["chord"], D["W"], D["H"]
radius = L * D["radius_ratio"]
# where the band's center arc sits after interbody_cage re-centers the banana on its bounding box
bb = medlib.banana_solid(L, W, H, radius=radius).val().BoundingBox()
dy = -(bb.ymin + bb.ymax) / 2.0


def y_center(x):
    """y of the banana's center arc at x (the arc has radius `radius`, centered at (0, -radius + dy))."""
    return -radius + dy + math.sqrt(radius ** 2 - x ** 2)


xw = D["window_x"]
windows = [(-xw, y_center(xw), D["window_l"], D["window_w"], 1.5),
           (xw, y_center(xw), D["window_l"], D["window_w"], 1.5)]
cage = medlib.interbody_cage(
    "banana", L, W, H, H, lord_axis="x", radius=radius, windows=windows,
    side_windows=[("y", 0.0, D["side_window_h"], D["side_window_l"], 1.0)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=0.0)
part = Part(
    slug=SLUG, name="restor3d TiDAL lumbar interbody cage, typical curved TLIF size 28 x 10 x 10 mm (AM Ti-6Al-4V, "
                    "K220523 / K234087)",
    catalog_id=SLUG, material="Ti-6Al-4V",
    process="powder bed fusion (S1, S2: additive, ASTM F2924 material; laser or electron beam not named)",
    grade="D",
    grade_reason="the summaries give the features (windows, endplate lattices, teeth) but no sizes; the curved TLIF "
                 "envelope is a typical part of its class",
    sources=S, dims=d,
    plausible=["curved TLIF footprint and all sizes", "two graft windows and a lateral window", "transverse teeth",
               "endplate lattices drawn solid", "the ends of the curve are trimmed flat by the cage-height slab "
               "(a simplification of medlib's banana family)"],
    pins_down=["lumbar cage with large central graft windows, endplate lattices and teeth (S1)",
               "Ti-6Al-4V per ASTM F2924, additive (S1, S2)"],
    still_guessed=["which footprint and size to show (PLIF, TLIF, ALIF, OLIF and LLIF versions exist)",
                   "window layout", "teeth", "endplate lattice (cell, pore size, depth)", "inserter interface"],
    min_wall=1.0, min_hole=4.0, section_axis="x",
    method="Banana outline (medlib.banana_solid) extruded 10 mm, two windows placed on the center arc, a lateral "
           "window at the apex and transverse teeth cut (medlib.interbody_cage).",
    print_note="Fits FT-1 at full size (T3, lying flat; or D40). Print the whole cage.",
    role="Inserted from a posterolateral (transforaminal) approach and turned to lie across the front of the lumbar "
         "disc space, it restores disc height and holds bone graft while the vertebrae fuse; pedicle screws and rods "
         "provide the supplemental fixation.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
