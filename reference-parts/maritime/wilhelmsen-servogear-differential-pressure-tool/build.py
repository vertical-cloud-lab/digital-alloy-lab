"""Servogear tool for differential pressure on the propulsion system (Wilhelmsen's printed spare; LPBF AlSi alloy, 28 x 50 x 52 mm).
Grade D (stated envelope, plausible shape): the slide states the overall size; the ports and passages are drawn plausibly. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402,F401
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import block_with_ports  # noqa: E402

S = [
    Source("S1", "Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)", "Wilhelmsen / SINTEF", "2023",
           "https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf",
           "copyrighted, cited only", "slide 8: Servogear tool for differential pressure on the propulsion system, LPBF, AlSi aluminum, 28 x 50 x 52 mm"),
]
d = {
    "x": Dim(28.0, "S1 slide 8 (stated): 28 x 50 x 52 mm; the order of the three numbers is assumed", "stated"),
    "y": Dim(50.0, "S1 slide 8 (stated)", "stated"),
    "z": Dim(52.0, "S1 slide 8 (stated)", "stated"),
    "port_d": Dim(8.0, "est.: 1/4 in BSP port drilled for a pressure line (the tool measures the pressure difference between two points)", "+-30 %"),
    "port_depth": Dim(24.0, "est.: port depth", "+-30 %"),
    "bore": Dim(6.0, "est.: connecting passage", "+-30 %"),
    "mount_d": Dim(5.5, "est.: M5 mounting holes through the block", "+-20 %"),
}
v = lambda k: float(d[k].value)
X, Y, Z = v("x"), v("y"), v("z")
s = block_with_ports(X, Y, Z,
                     ports=[("+z", 0.0, -15.0, v("port_d"), v("port_depth")), ("+z", 0.0, 15.0, v("port_d"), v("port_depth")),
                            ("+x", -15.0, 0.0, v("port_d"), v("port_depth")), ("-x", -15.0, 0.0, v("port_d"), v("port_depth"))],
                     fillet=3.0)
# connecting passages: along Y at two depths linking the top ports with the side ports
s = s.cut(cq.Workplane("XZ").workplane(offset=Y / 2 + 1).center(0, Z / 2 - 14).circle(v("bore") / 2).extrude(-(Y + 2)).intersect(
    cq.Workplane("XY").box(X, 2 * 15.0 + 2 * v("port_d") / 2, Z).translate((0, 0, 0))))
s = s.cut(cq.Workplane("YZ").workplane(offset=-X / 2 - 1).center(0, Z / 2 - 14).circle(v("bore") / 2).extrude(X + 2))
for yy in (-19.0, 19.0):
    s = s.cut(cq.Workplane("XY").workplane(offset=-Z / 2 - 1).center(8.0, yy).circle(v("mount_d") / 2).extrude(Z / 3))
SHAPE = s

part = Part(
    slug="wilhelmsen-servogear-differential-pressure-tool", sources=S, dims=d,
    name="Servogear differential-pressure tool for the propulsion system (Wilhelmsen printed spare)",
    catalog_id="wilhelmsen-servogear-differential-pressure-tool",
    material="AlSi10Mg",
    process="LPBF",
    grade="D",
    grade_reason="only the envelope is stated (S1: 28 x 50 x 52 mm, AlSi, LPBF); the block form, ports and passages are plausible (the slide's photo was not scaled), so grade D under the aerospace rules (a stated envelope and a plausible shape).",
    plausible=["a filleted block with four 1/4 in ports, connecting passages and two mounting holes", "port positions and the axis assignment of 28, 50 and 52 mm",
               "AlSi10Mg as the alloy (S1: an AlSi alloy)"],
    pins_down=["28 x 50 x 52 mm, LPBF, AlSi aluminum alloy, tool for differential pressure on a Servogear propulsion system (S1)"],
    still_guessed=["everything inside the envelope", "port count and sizes"],
    min_wall=3.0, min_hole=6.0,
    section_axis="x", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="A tool used to measure or apply a differential pressure on the controllable-pitch propulsion system (Servogear), printed as an on-demand spare (S1).",
    method="`block_with_ports()` from `_lib/marine_shapes.py` at the stated 28 x 50 x 52 mm with four ports and two cross passages. "
           "The slide gives the size only.",
    section_suggestion="a full-size 11 mm slice through the ports (28 x 50 mm) fits T3; the whole tool at 0.29x fits D40",
    print_note="The tool is 52 mm tall in the printed orientation, too tall for D40 (15 mm) and T3 (11 mm). Print a full-size 11 mm slice through the "
               "ports on T3 (28 x 50 mm fits), or the whole tool at 0.29x on D40 (limited by the 52 mm height against 15 mm).",
    notes="The assignment of 28, 50 and 52 to axes is assumed.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.1)
