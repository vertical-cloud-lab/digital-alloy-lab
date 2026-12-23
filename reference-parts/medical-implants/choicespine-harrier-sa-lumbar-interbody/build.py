"""Choice Spine HARRIER-SA stand-alone lumbar spacer, titanium, 28 x 36 x 13 mm, 10 deg (Ti-6Al-4V ELI to ASTM F3001,
FDA 510(k) K180519).
Reconstruction for issue 579, grade B: depth, width, height and lordosis are stated in GUDID record S-YT10-28361013
(S2), which cites K180519; the graft window, teeth and four screw holes are plausible (`medlib.cage_from_dims`, alif
kind, four screws). The cover plate and screws (wrought F136) and the PEEK spacer option are not modeled.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S2": "28 mm deep, 36 mm wide, 13 mm tall, 10 deg",
                                                "S1": "titanium spacer to ASTM F3001; four bone screws"})
d = {
    "L": Dim(36, "S2 GUDID (stated width)", "exact"),
    "W": Dim(28, "S2 GUDID (stated depth)", "exact"),
    "H": Dim(13, "S2 GUDID (stated height; taken as the tallest, anterior height)", "exact"),
    "lordosis": Dim(10, "S2 GUDID (stated)", "exact", unit="deg"),
    "screws": Dim(4, "S1 (stated: four bone screws)", "exact", unit="count"),
    "screw_d": Dim(5.5, "est.: screw hole for a lumbar stand-alone bone screw", "+-1.0"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.5, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
body, h_low = medlib.cage_from_dims("alif", D["L"], D["W"], D["H"], D["lordosis"], tooth_pitch=D["tooth_pitch"],
                                     tooth_depth=D["tooth_depth"], screws=int(D["screws"]), screw_d=D["screw_d"])
part = Part(
    slug=SLUG, name="Choice Spine HARRIER-SA titanium lumbar spacer, 28 x 36 x 13 mm, 10 deg (Ti-6Al-4V ELI, ASTM F3001; plate and screws not modeled)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI (ASTM F3001 Class C)", process="powder bed fusion (ASTM F3001; method not stated)",
    grade="B", grade_reason="depth, width, height and lordosis are stated in the GUDID record (S2); window, teeth and screw holes are plausible",
    sources=S, dims=d,
    plausible=["D-shaped ALIF outline", "graft window", "endplate teeth", "four screw holes through the anterior face, alternating down and up",
               "the anterior cover plate and the screws are not modeled"],
    pins_down=["28 mm deep, 36 mm wide, 13 mm tall, 10 deg (S2)", "four bone screws (S1)", "titanium spacer to ASTM F3001 (S1)"],
    still_guessed=["outline", "window size and position", "tooth form", "screw hole size, angle and positions", "cover plate seat"],
    min_wall=0.6, min_hole=3.0, section_axis="x",
    method="`medlib.cage_from_dims`, alif kind: a D-shaped outline cut by the lordosis wedge, with a graft window, endplate teeth and four screw holes through the anterior face.",
    print_note="{fit} Print the full-size lower 10.9 mm slab in `print/` on T3: the whole 36 x 28 mm footprint, the graft window, one toothed endplate and the lower screw holes.",
    section_suggestion="the lower 10.9 mm of the spacer over its whole 36 x 28 mm footprint fits T3 at full size",
    role="Placed from the front of the abdomen into a lumbar disc space (anterior lumbar interbody fusion) and held by four bone screws under a cover plate, to restore disc height and lordosis and hold bone graft while the vertebrae fuse.",
    view=(1, 1.3, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
