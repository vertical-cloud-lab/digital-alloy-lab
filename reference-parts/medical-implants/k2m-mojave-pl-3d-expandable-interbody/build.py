"""K2M MOJAVE PL 3D expandable posterior lumbar cage, collapsed state (3D-printed titanium endplates, ASTM F3001).
Reconstruction for issue 579 (grade B): 11 x 24 mm, 9 mm collapsed and 12 mm expanded, from GUDID record
7012-2112409C-G3 (S5). The bullet nose, graft window, side window, teeth and inserter hole are plausible; the expansion
mechanism is not public and is not modeled.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S5": "11 x 24 mm, 9 mm collapsed, 12 mm expanded",
                                                "S1": "materials (ASTM F3001)", "S3": "3D printing"})
d = {
    "L": Dim(24.0, "S5 GUDID (stated length)", "exact"),
    "W": Dim(11.0, "S5 GUDID (stated width)", "exact"),
    "H": Dim(9.0, "S5 GUDID (stated collapsed height; 12 mm expanded)", "exact"),
    "nose": Dim(6.0, "est.: bullet nose length", "+-2"),
    "tip_w": Dim(4.0, "est.", "+-1"),
    "window_l": Dim(9.0, "est.: central graft window", "+-3"),
    "window_w": Dim(4.5, "est.", "+-1"),
    "side_window_l": Dim(7.0, "est.: lateral window", "+-2"),
    "side_window_h": Dim(3.5, "est.", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.5, "est.", "+-0.2"),
    "inserter_d": Dim(4.0, "est.: inserter and expansion-driver hole at the trailing end", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
cage = medlib.interbody_cage(
    "bullet", D["L"], D["W"], D["H"], D["H"], lord_axis="x", nose=D["nose"], tip_w=D["tip_w"],
    windows=[(-1.5, 0.0, D["window_l"], D["window_w"], 1.2)],
    side_windows=[("y", -1.5, D["side_window_h"], D["side_window_l"], 1.2)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=D["inserter_d"], inserter_side="-x")
part = Part(
    slug=SLUG, name="K2M MOJAVE PL 3D expandable cage, 11 x 24 mm, 9 mm collapsed (3D-printed Ti, ASTM F3001)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI (ASTM F3001)", process="powder bed fusion (Lamellar 3D Titanium Technology)",
    grade="B",
    grade_reason="11 x 24 mm and the 9 mm collapsed / 12 mm expanded heights are stated in the GUDID record (S5); the "
                 "outline details and the expansion mechanism are not public.",
    sources=S, dims=d,
    plausible=["bullet nose", "graft and side windows", "teeth", "inserter hole",
               "the expansion wedge and set screw are not modeled: the cage is in its collapsed state"],
    pins_down=["11 x 24 mm footprint; 9 mm collapsed and 12 mm expanded (S5)", "ASTM F3001 titanium (S1)"],
    still_guessed=["nose, windows and teeth", "the split into printed endplates and machined mechanism parts",
                   "the Lamellar porous structure, which has no published pore size"],
    min_wall=0.3, min_hole=0.4, section_axis="y",
    method="Bullet outline extruded flat at the 9 mm collapsed height; windows, teeth and the inserter hole cut from it.",
    print_note="{fit} Print the whole cage lying flat.",
    role="Inserted collapsed from behind into the lumbar disc space, then expanded so the front and back heights restore "
         "disc height and lordosis; it holds bone graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
