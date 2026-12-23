"""Medicrea IMPIX 3D Print lumbar cage (AM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K163595).
Reconstruction for issue 579 (grade B): one listed IMPIX 3D Print size, GUDID record B247C10062810 (S4: IB3D TO (C)
10 x 06° x 28 x 10). The order height x lordosis x length x width is read from the IB3D list, where the first number
runs 7-15 mm, the second is the angle and the last is always 10 (S4 record and its neighbors). TO is drawn as a
straight bullet cage for an oblique (transforaminal) approach (est.); nose, window and teeth are plausible estimates.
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "IMPIX 3D Print cages: AM Ti-6Al-4V ELI per ASTM F3001"}, extra=(
    refpart.Source("S4", "GUDID record B247C10062810: IMPIX 3D Print, IB3D TO (C) 10 x 06° x 28 x 10", "US FDA (GUDID, via openFDA)",
                   "2026-12", "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22B247C10062810%22",
                   "US-gov public record", "height, lordosis, length and width of the modeled size"),))
d = {
    "L": Dim(28.0, "S4 GUDID B247C10062810 (stated 28 mm length)", "exact"),
    "W": Dim(10.0, "S4 GUDID B247C10062810 (stated 10 mm width)", "exact"),
    "H": Dim(10.0, "S4 GUDID B247C10062810 (stated 10 mm height); taken as the tall end, est.", "exact"),
    "lordosis": Dim(6.0, "S4 GUDID B247C10062810 (stated 6 deg)", "exact", unit="deg"),
    "window_l": Dim(round(28.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
    "window_w": Dim(round(10.0 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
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
    slug=SLUG, name="Medicrea IMPIX 3D Print IB3D TO cage B247C10062810, 10 x 28 mm, 10 mm, 6 deg (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; process not named)", grade="B",
    grade_reason="height, lordosis, length and width are one GUDID record's stated size (S4; order read from the IB3D list); nose, window and teeth are plausible",
    sources=S, dims=d,
    plausible=["bullet outline", "window", "teeth"],
    pins_down=["10 x 28 mm, 10 mm, 6 deg (S4, GUDID B247C10062810)", "AM Ti-6Al-4V ELI (S1)"],
    still_guessed=["the TO shape (drawn as a straight bullet)", "whether 10 mm is the tall end", "nose, window and teeth", "patient-matched UNiD variants differ per patient"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Bullet outline extruded and cut by the lordotic wedge; window and teeth cut from it.",
    print_note="{fit} Print the whole cage lying on its side.",
    role="Stock cage placed in the disc space to restore height and hold graft; the UNiD variants are matched to a patient's planned alignment.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
