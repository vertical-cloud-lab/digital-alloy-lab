"""Medtronic Anteralign TL lateral lumbar cage, 20 x 50 mm, 14 mm, 6 deg (additively manufactured titanium, FDA 510(k)
K212524 and K214010).
Reconstruction for issue 579, grade B: width, height, length and lordosis are stated in GUDID record 46361450 (S3); the
windows, teeth and inserter hole are plausible (`medlib.cage_from_dims`, lateral kind).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S3": "20 mm wide, 14 mm tall, 50 mm long, 6 deg", "S1": "printed titanium"})
d = {
    "L": Dim(50, "S3 GUDID (stated length)", "exact"),
    "W": Dim(20, "S3 GUDID (stated width)", "exact"),
    "H": Dim(14, "S3 GUDID (stated height; taken as the tallest, anterior height)", "exact"),
    "lordosis": Dim(6, "S3 GUDID (stated)", "exact", unit="deg"),
    "tooth_pitch": Dim(1.6, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
body, h_low = medlib.cage_from_dims("lateral", D["L"], D["W"], D["H"], D["lordosis"],
                                     tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="Medtronic Anteralign TL cage, 20 x 50 mm, 14 mm, 6 deg (additively manufactured titanium)",
    catalog_id=SLUG, material="titanium (alloy not stated; Ti-6Al-4V assumed for the FT-1 mass)", process="additive manufacturing (method not stated)",
    grade="B", grade_reason="width, height, length and lordosis are stated in the GUDID record (S3); windows and teeth are plausible",
    sources=S, dims=d,
    plausible=["rectangular lateral outline", "two graft windows and side windows", "endplate teeth", "inserter hole",
               "the nanoLOCK surface texture is not modeled"],
    pins_down=["20 x 50 mm footprint, 14 mm tall, 6 deg (S3)", "additive manufactured titanium (S1, S2)"],
    still_guessed=["window sizes and positions", "tooth form", "inserter thread", "the LS (oval) cage is not modeled"],
    min_wall=0.6, min_hole=3.0, section_axis="x",
    method="`medlib.cage_from_dims`, lateral kind: a rounded rectangle cut by the lordosis wedge, with two graft windows, side windows, teeth and an inserter hole.",
    print_note="{fit} Print the full-size lower 10.9 mm slab in `print/` on T3: the whole footprint, the windows and one toothed endplate.",
    section_suggestion="the lower 10.9 mm of the cage over its whole 50 x 20 mm footprint fits T3 at full size",
    role="Placed from the side or obliquely into a lumbar disc space (OLIF or DLIF) to restore disc height and lordosis and hold bone graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
