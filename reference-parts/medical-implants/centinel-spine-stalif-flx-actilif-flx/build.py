"""Centinel Spine STALIF M FLX anterior lumbar integrated interbody (laser-sintered porous Ti-6Al-4V; FDA 510(k) K173347).
The catalog row covers the whole FLX platform (S1: STALIF C FLX, M FLX, L FLX, Lateral-Oblique FLX and ACTILIF FLX).
This reconstruction is the STALIF M FLX, the anterior lumbar (ALIF) cage with integrated screw fixation. STALIF L FLX
is the lateral lumbar device (its GUDID sizes run 45-60 mm long, 18 or 22 mm AP) and is not modeled here.
Reconstruction for issue 579 (grade B): one listed size, GUDID record SMF331312-21 (S4: STALIF M FLX 33 x 13 x 12
Degrees, 21 AP): 33 mm wide, 13 mm tall, 12 deg lordosis and 21 mm AP. The D-shaped outline, the three integrated
screw holes (two caudal, one cranial), their 5.5 mm bore and 40 deg tilt, the graft window and the teeth are estimates.
The porous lattice is described only qualitatively (S1: complex randomized lattice), so no lattice section is built;
the porous body is drawn solid in the envelope.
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
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "the FLX family (C, M, L, Lateral-Oblique FLX and ACTILIF FLX), laser-sintered porous Ti-6Al-4V, integrated fixation",
}, extra=(
    refpart.Source("S4", "GUDID record SMF331312-21: STALIF M FLX 33 x 13 x 12 Degrees, 21 AP", "US FDA (GUDID, via openFDA)",
                   "2026-12", "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22SMF331312-21%22",
                   "US-gov public record", "width, height, lordosis and AP depth of the modeled size"),))
d = {
    "L": Dim(33.0, "S4 GUDID SMF331312-21 (stated 33 mm; the mediolateral width, the first number of every M FLX size)", "exact"),
    "W": Dim(21.0, "S4 GUDID SMF331312-21 (stated 21 AP)", "exact"),
    "H": Dim(13.0, "S4 GUDID SMF331312-21 (stated 13 mm); taken as the anterior (tall) height, est.", "exact"),
    "lordosis": Dim(12.0, "S4 GUDID SMF331312-21 (stated 12 degrees)", "exact", unit="deg"),
    "window_l": Dim(15.0, "est.: central graft window behind the screw-bearing anterior wall", "+-3"),
    "window_w": Dim(9.0, "est.", "+-2"),
    "window_y": Dim(-1.5, "est.: window center, behind the anterior wall that carries the screws", "+-1.5"),
    "screw_d": Dim(5.5, "est.: bore for a lumbar integrated screw (screw sizes not read)", "+-0.8"),
    "screw_x": Dim(8.5, "est.: the two caudal screws either side of the midline; the cranial one on it", "+-2"),
    "screw_tilt": Dim(40.0, "est.: screw tilt from the horizontal, toward the endplates", "+-8", unit="deg"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["W"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "d-shape", D["L"], D["W"], h_low, D["H"], lord_axis="y",
    windows=[(0.0, D["window_y"], D["window_l"], D["window_w"], 2.0)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
# integrated screw holes: each axis crosses the convex anterior face (+y) 0.5 mm off mid-height, runs back through the
# anterior wall and leaves through an endplate; two caudal (down) at +-screw_x and one cranial (up) on the midline
t = math.radians(D["screw_tilt"])
for x, up in ((-D["screw_x"], -1), (D["screw_x"], -1), (0.0, 1)):
    y_face = -D["W"] / 2 + D["W"] * (1 - (2 * x / D["L"]) ** 2) ** 0.375  # the d-shape outline at this x
    f = (x, y_face, -up * 0.5)
    v = (0.0, -math.cos(t), up * math.sin(t))
    p0 = tuple(f[i] - 8.0 * v[i] for i in range(3))
    p1 = tuple(f[i] + 25.0 * v[i] for i in range(3))
    cage = cage.cut(medlib.wp(medlib.cyl_between(p0, p1, D["screw_d"] / 2)))
part = Part(
    slug=SLUG, name="Centinel Spine STALIF M FLX anterior lumbar integrated cage SMF331312-21, 33 x 21 mm, 13 mm, 12 deg (laser-sintered Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="LPBF (laser sintered; S1)", grade="B",
    grade_reason="width, AP depth, height and lordosis are one GUDID record's stated size (S4); the outline, screw holes, window and teeth are estimates",
    sources=S, dims=d,
    plausible=["D-shaped outline (flat posterior edge, convex anterior face)", "three integrated screw holes through the anterior wall, two caudal and one cranial",
               "central graft window", "teeth"],
    pins_down=["33 mm wide, 21 mm AP, 13 mm, 12 deg (S4, GUDID SMF331312-21)", "laser-sintered porous Ti-6Al-4V with integrated fixation (S1)"],
    still_guessed=["outline", "number, size and angle of the screw holes", "whether 13 mm is the anterior height",
                   "window", "the randomized porous lattice (drawn solid)"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="D-shaped outline extruded and cut by a lordotic wedge across the AP depth, with a graft window and teeth "
           "(medlib.interbody_cage); three 5.5 mm screw bores cut through the anterior wall at 40 deg toward the endplates.",
    print_note="{fit} Print the whole cage lying on one endplate.",
    role="Placed from the front of the abdomen into a lower lumbar disc space (ALIF); screws through its anterior wall fix it to the vertebrae above and below, so no separate anterior plate is needed.",
    view=(1, 1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
