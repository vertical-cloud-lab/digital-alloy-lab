"""FloSpine Ti-Largo cervical cage, 11 x 14 mm, 5 mm, 7 deg (additively manufactured grade 23 Ti-6Al-4V, ASTM F3001;
FDA 510(k) K223231).
Reconstruction for issue 579, grade B: the footprint, thickness and lordosis are stated (S1 range, S2 GUDID record); the
keystone outline is drawn as a rounded rectangle, and the windows and teeth are plausible (`medlib.cage_from_dims`).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "ASTM F3001 additive manufacturing; footprint, thickness and lordosis ranges",
                                                "S2": "11 x 14 x 5 mm, 7 deg"})
d = {
    "L": Dim(14, "S2 GUDID (stated: 14 mm, taken as the width)", "exact"),
    "W": Dim(11, "S2 GUDID (stated: 11 mm, taken as the depth)", "exact"),
    "H": Dim(5, "S2 GUDID (stated thickness, taken as the tallest height)", "exact"),
    "lordosis": Dim(7, "S1 and S2 (stated)", "exact", unit="deg"),
    "tooth_pitch": Dim(1.2, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.4, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
body, h_low = medlib.cage_from_dims("cervical", D["L"], D["W"], D["H"], D["lordosis"],
                                     tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="FloSpine Ti-Largo cervical cage, 11 x 14 mm, 5 mm, 7 deg (printed Ti-6Al-4V ELI, ASTM F3001)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI (grade 23, ASTM F3001)", process="powder bed fusion (ASTM F3001)",
    grade="B", grade_reason="footprint, thickness and lordosis are stated (S1, S2); the keystone outline, windows and teeth are plausible",
    sources=S, dims=d,
    plausible=["rounded-rectangle stand-in for the keystone outline", "central lumen", "endplate teeth", "inserter hole",
               "the smaller graft windows and the 3D surface texture are not modeled"],
    pins_down=["11 x 14 mm footprint, 5 mm thick, 7 deg (S2)", "ADM grade 23 titanium per ASTM F3001 (S1)"],
    still_guessed=["keystone taper", "window pattern", "tooth form"],
    min_wall=0.6, min_hole=3.0, section_axis="x",
    method="`medlib.cage_from_dims`, cervical kind: a rounded rectangle cut by the lordosis wedge, with a graft window, teeth and an inserter hole.",
    print_note="{fit} Lay it on an endplate; the teeth and the central lumen are the features to check.",
    role="Placed from the front of the neck into a cervical disc space (ACDF) to restore disc height and hold bone graft until the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
