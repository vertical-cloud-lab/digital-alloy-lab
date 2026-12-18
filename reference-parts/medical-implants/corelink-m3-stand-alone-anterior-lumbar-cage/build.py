"""CoreLink M3 Stand-Alone anterior lumbar cage, 27 x 35 mm, 11 mm, 8 deg, three screw holes (Ti-6Al-4V, wrought or
additively manufactured to ASTM F3001, FDA 510(k) K180814).
Reconstruction for issue 579, grade B: lordosis, footprint and height are stated in GUDID record 3AS2735-0811 (S2), a
Foundation 3D ALIF Stand-Alone Cage, taken to be this system; the windows, teeth and screw holes are plausible
(`medlib.cage_from_dims`, alif kind, three screws).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S2": "8 deg, 27 x 35 mm footprint, 11 mm tall",
                                                "S1": "printed Ti-6Al-4V (ASTM F3001); cage, lock and three screws"})
d = {
    "L": Dim(35, "S2 GUDID (stated 27 x 35 mm footprint; 35 mm taken as the side-to-side width)", "exact"),
    "W": Dim(27, "S2 GUDID (stated; 27 mm taken as the front-to-back depth)", "exact"),
    "H": Dim(11, "S2 GUDID (stated height; taken as the tallest, anterior height)", "exact"),
    "lordosis": Dim(8, "S2 GUDID (stated)", "exact", unit="deg"),
    "screws": Dim(3, "S1 (stated: three bone screws)", "exact", unit="count"),
    "screw_d": Dim(5.5, "est.: screw hole for a lumbar stand-alone bone screw", "+-1.0"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.5, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
body, h_low = medlib.cage_from_dims("alif", D["L"], D["W"], D["H"], D["lordosis"], tooth_pitch=D["tooth_pitch"],
                                     tooth_depth=D["tooth_depth"], screws=int(D["screws"]), screw_d=D["screw_d"])
part = Part(
    slug=SLUG, name="CoreLink M3 Stand-Alone anterior lumbar cage, 27 x 35 mm, 11 mm, 8 deg (Ti-6Al-4V, ASTM F3001)",
    catalog_id=SLUG, material="Ti-6Al-4V (ASTM F3001)", process="additive manufacturing (method not stated)",
    grade="B", grade_reason="lordosis, footprint and height are stated in the GUDID record (S2), taken to be this system; windows, teeth and screw holes are plausible",
    sources=S, dims=d,
    plausible=["D-shaped ALIF outline", "graft window", "endplate teeth", "three screw holes through the anterior face, alternating down and up",
               "the locking plate and screws are not modeled"],
    pins_down=["27 x 35 mm footprint, 11 mm tall, 8 deg (S2)", "three bone screws (S1)", "Ti-6Al-4V to ASTM F3001 (S1)"],
    still_guessed=["window sizes and positions", "tooth form", "screw hole size, angle and positions", "lock seat",
                   "which components are printed (the summary allows wrought or printed)"],
    min_wall=0.6, min_hole=3.0, section_axis="x",
    method="`medlib.cage_from_dims`, alif kind: a D-shaped outline cut by the lordosis wedge, with a graft window, endplate teeth and three screw holes through the anterior face.",
    print_note="{fit} Lay it on an endplate; the teeth, the graft window and the three screw holes are the features to check.",
    role="Placed from the front of the abdomen into a lumbar disc space (anterior lumbar interbody fusion) and held by three bone screws and a lock, to restore disc height and lordosis and hold bone graft while the vertebrae fuse.",
    view=(1, 1.3, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
