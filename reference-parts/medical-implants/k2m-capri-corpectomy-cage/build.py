"""K2M CAPRI corpectomy cage, 14 x 18 mm, collapsed 18 mm (titanium alloy to ASTM F3001, the powder bed fusion standard).
Reconstruction for issue 579 (grade B): the 14 x 18 mm footprint and the 18-21 mm height range are stated in GUDID
record 7512-21821L0-G3 (S4). The rounded outline, graft bore, side windows and teeth are plausible; the expansion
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
S = medlib.sources_from_catalog(SLUG, used_for={"S4": "14 x 18 mm footprint, 18-21 mm height",
                                                "S1": "materials (ASTM F3001)"})
d = {
    "L": Dim(18.0, "S4 GUDID (stated width, 18 mm)", "exact"),
    "W": Dim(14.0, "S4 GUDID (stated length, 14 mm)", "exact"),
    "H": Dim(18.0, "S4 GUDID (stated range 18-21 mm; modeled collapsed)", "exact"),
    "corner_r": Dim(5.0, "est.: rounded outline", "+-2"),
    "bore_l": Dim(9.0, "est.: central graft bore", "+-2"),
    "bore_w": Dim(6.0, "est.", "+-1.5"),
    "side_window_l": Dim(6.0, "est.: lateral windows", "+-2"),
    "side_window_h": Dim(8.0, "est.", "+-2"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.5, "est.", "+-0.2"),
    "inserter_d": Dim(3.5, "est.: inserter and set-screw hole", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
cage = medlib.interbody_cage(
    "rounded-rect", D["L"], D["W"], D["H"], D["H"], lord_axis="x", r=D["corner_r"],
    windows=[(0.0, 0.0, D["bore_l"], D["bore_w"], 2.0)],
    side_windows=[("y", 0.0, D["side_window_h"], D["side_window_l"], 1.5),
                  ("x", 0.0, D["side_window_h"], 4.0, 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=D["inserter_d"], inserter_side="-y")
part = Part(
    slug=SLUG, name="K2M CAPRI corpectomy cage, 14 x 18 mm, 18 mm collapsed (Ti-6Al-4V ELI, ASTM F3001)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI (ASTM F3001)", process="powder bed fusion (ASTM F3001 alloy)",
    grade="B",
    grade_reason="the 14 x 18 mm footprint and 18-21 mm height range are stated in the GUDID record (S4); the outline, "
                 "windows, teeth and mechanism are plausible.",
    sources=S, dims=d,
    plausible=["rounded outline", "central graft bore", "side windows", "teeth", "inserter hole",
               "the expansion mechanism and end caps are not modeled: the cage is drawn collapsed, as one solid"],
    pins_down=["14 x 18 mm footprint; 18 mm collapsed, 21 mm expanded (S4)", "ASTM F3001 titanium alloy (S1, S3)"],
    still_guessed=["outline shape", "bore and windows", "teeth", "which features are printed"],
    min_wall=0.5, min_hole=0.4, section_axis="y",
    method="Rounded-rectangle outline extruded to the 18 mm collapsed height; graft bore, side windows, teeth and the "
           "inserter hole cut from it.",
    print_note="{fit} Print the whole cage lying on one 18 x 18 mm side, so it stands 14 mm tall.",
    role="Replaces a vertebral body removed for tumor, fracture or deformity; it spans the gap between the vertebrae "
         "above and below and holds bone graft while they fuse, with plates or screws and rods for support.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
