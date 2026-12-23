"""Fan et al. 2015 customized EBM titanium prostheses for limb salvage (Ti-6Al-4V on an Arcam EBM S12; three sarcoma cases).
Reconstruction for issue 579 (grade D): S1 gives case figures only (clavicle and scapula, and a pelvic reconstruction screwed to the remaining pelvis
and sacrum); no dimensions. The pelvic case is drawn: an acetabular cup (est. 52 mm OD) with iliac, ischial and pubic flanges with screw holes.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "case series: Ti-6Al-4V powder, Arcam EBM S12, custom prostheses screwed to bone"})
d = {
    "od": Dim(52.0, "est.: acetabular cup outer diameter for an adult", "+-4"),
    "wall": Dim(4.0, "est.", "+-1"),
    "fl_t": Dim(4.0, "est.: flange thickness", "+-1"),
    "hole_d": Dim(5.0, "est.: screw hole for 4.5-5.0 mm screws", "+-1"),
    "il_len": Dim(55.0, "est.: iliac flange length", "+-15"),
    "il_w": Dim(32.0, "est.: iliac flange width", "+-8"),
    "is_len": Dim(38.0, "est.: ischial flange length", "+-10"),
    "pu_len": Dim(28.0, "est.: pubic flange length", "+-8"),
}
D = {k: float(v.value) for k, v in d.items()}


def flange(R, az, tilt, length, width, t, holes, hole_d, base=3.0):
    """Flat flange plate attached to the cup rim at azimuth az (deg), tilted up by `tilt` deg, with screw holes."""
    plate = cq.Workplane("XY").box(length, width, t, centered=(False, True, True)).edges("|Z").fillet(min(width, length) * 0.2)
    for i in range(holes):
        x = 6 + i * (length - 12) / max(holes - 1, 1)
        plate = plate.cut(cq.Workplane("XY").circle(hole_d / 2).extrude(t + 2).translate((x, 0, -t / 2 - 1)))
    plate = plate.rotate((0, 0, 0), (0, 1, 0), -tilt).translate((R - base, 0, 0))
    return plate.rotate((0, 0, 0), (0, 0, 1), az)

shell = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=0)
R = D["od"] / 2
shape = shell
# est.: all three flanges slope back from the opening plane (toward the dome) to lie on the remaining bone, as on the
# custom triflange cups in this catalog; the iliac flange is the longest
for az, tilt, ln, w, nh in [(90, -25, D["il_len"], D["il_w"], 4), (-90, -25, D["is_len"], 22, 3), (180, -20, D["pu_len"], 18, 2)]:
    shape = shape.union(flange(R, az, tilt, ln, w, D["fl_t"], nh, D["hole_d"]))
part = Part(
    slug=SLUG, name="Fan 2015 EBM titanium pelvic prosthesis (generic cup with iliac, ischial and pubic flanges)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (Arcam EBM S12)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["cup size", "three flanges and their directions, sizes and holes", "the whole pelvic shape (case figures only)"],
    pins_down=["Ti-6Al-4V powder, Arcam EBM S12, custom prostheses fixed with screws (S1)"],
    still_guessed=["all dimensions and flange layout; the clavicle and scapula cases are not drawn; porous contact areas not modeled"],
    min_wall=3.0, min_hole=5.0, section_axis="y",
    method="Hemispherical cup from medlib.acetabular_shell plus three flat screw-hole flanges tilted from the rim.",
    print_note="About 52 mm cup plus flanges, larger than FT-1: print the polar cap at full size (`print/pole-cap-36mm.stl`), or the whole part at about 0.3 scale.",
    section_suggestion="the polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size",
    role="Replaces the resected hemipelvis and hip socket after sarcoma resection; the flanges are screwed to the remaining ilium, ischium, pubis or sacrum and a liner and femoral head sit in the cup.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
