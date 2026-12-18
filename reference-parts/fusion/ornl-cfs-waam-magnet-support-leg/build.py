"""ORNL-CFS CRADA: wire-arc AM near-net-shape section of a magnet support leg (316LMn), U shape, printed with 5 mm overbuild
and machined. Grade D: S1 gives the U shape, the overbuild and the ~600 lb (60 %) material saving, but no dimensions; the
size here is chosen so the printed U weighs about 400 lb. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Advanced manufacturing workflows for tokamak internal components (ORNL/TM-2023/3200, CRADA final report)",
            "Oak Ridge National Laboratory with Commonwealth Fusion Systems", "2023",
            "https://info.ornl.gov/sites/publications/Files/Pub205707.pdf", "US government report, cited only",
            "sec. 2: U-shaped support-leg section, small features removed, 5 mm overbuild; ~600 lb (~60 %) material saved; "
            "fig. 1-3")]
d = {
    "width": Dim(550.0, "est.: outer width of the U", "+-150"),
    "leg_h": Dim(450.0, "est.: height of the U legs", "+-150"),
    "wall": Dim(40.0, "est.: wall of the U (machined part about 30 mm plus 5 mm overbuild a side)", "+-15"),
    "depth": Dim(400.0, "est.: extrusion depth; chosen so the printed U is about 400 lb (1000 lb stock less the ~600 lb saved)", "+-150"),
    "overbuild": Dim(5.0, "S1: 5 mm overbuild for machining", "+-0"),
    "saved_lb": Dim(600.0, "S1: about 600 lb (about 60 %) of material saved", "+-0", unit="lb"),
}
W, H, t, D = (d[k].value for k in ("width", "leg_h", "wall", "depth"))
u = (cq.Workplane("XZ").polyline([(-W / 2, 0), (W / 2, 0), (W / 2, H), (W / 2 - t, H), (W / 2 - t, t), (-W / 2 + t, t),
                                  (-W / 2 + t, H), (-W / 2, H)]).close().extrude(-D))
u = u.edges("|Y").fillet(8)
part = Part(
    slug="ornl-cfs-waam-magnet-support-leg",
    name="ORNL-CFS wire-arc AM 316LMn near-net-shape magnet support-leg section (U shape)",
    catalog_id="ornl-cfs-waam-magnet-support-leg", material="316LMn", process="WAAM", grade="D",
    grade_reason="the U shape, 5 mm overbuild and ~600 lb (60 %) saving are stated (S1); no dimensions are published, so the "
                 "size is chosen to match the implied ~400 lb print.",
    sources=S, dims=d,
    plausible=["all dimensions", "uniform wall", "flat ends"],
    pins_down=["U-shaped near-net section printed in 316LMn by WAAM with 5 mm overbuild, then machined (S1)",
               "about 600 lb (about 60 %) less material than machining from stock (S1)"],
    still_guessed=["everything about the size and the features removed for printing"],
    min_wall=t, min_hole=None, section_axis="y",
    method="A plain U-channel sized so the printed part is about 400 lb, i.e. 1000 lb of conventional stock less the "
           "stated ~600 lb saving. S1 fig. 1 shows the defeatured section; its features are not modeled.",
    print_note="Far larger than FT-1 (0.08x would fit). Not useful to print scaled; the WAAM-to-machined workflow is the "
               "point, and FT-1 has no WAAM analog.",
    section_suggestion="none (a WAAM-scale part)",
    role="Near-net-shape printed support structure for a tokamak magnet, machined to final size.",
    view=(1, -1.3, 0.8),
)
finish(part, u, HERE)
