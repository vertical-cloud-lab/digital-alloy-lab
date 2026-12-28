"""GE9X cyclonic inducer (CoCr LPBF, 13 parts into one, 8 per engine). D-grade envelope. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"

S = [
    Source("S1", "A flying start: GE Aerospace's additive manufacturing journey", "TCT Magazine", "2023",
           "https://www.tctmagazine.com/ge-aerospace-additive-manufacturing-journey/", "copyrighted, cited only",
           "eight per engine; cobalt-chrome on a Concept Laser M2; 13 parts into one; centrifugal particle separation"),
    Source("S2", "GE Announces Additive Manufacturing Breakthrough in Commercial Aviation", "Additive Manufacturing Media",
           "2015", "https://additivemanufacturing.media/news/ge-announces-additive-manufacturing-breakthrough-in-commercial-aviation",
           "copyrighted, cited only", "cobalt-chrome inducer and mixer"),
]
d = {
    "tube_od": Dim(46.0, EST, "+-15 mm"), "tube_wall": Dim(1.6, EST, "+-0.6 mm"), "tube_len": Dim(95.0, EST, "+-30 mm"),
    "vane_n": Dim(4, EST, "+-2", unit="count"), "vane_t": Dim(1.2, EST, "unknown"), "vane_len": Dim(40.0, EST, "unknown"),
    "vane_twist": Dim(120.0, EST, "unknown", unit="deg"),
    "flange_od": Dim(64.0, EST, "unknown"), "flange_t": Dim(3.0, EST, "unknown"),
    "scavenge_w": Dim(8.0, EST, "unknown"), "scavenge_l": Dim(30.0, EST, "unknown"),
}
R, t, L = d["tube_od"].value / 2, d["tube_wall"].value, d["tube_len"].value
tube = cq.Workplane("XY").circle(R).circle(R - t).extrude(L)
flange = cq.Workplane("XY").circle(d["flange_od"].value / 2).circle(R - t).extrude(d["flange_t"].value)
shape = tube.union(flange)
vane = (cq.Workplane("XY").workplane(offset=L * 0.2).center((R - t) / 2, 0).rect(R - t + 0.5, d["vane_t"].value)
        .twistExtrude(d["vane_len"].value, d["vane_twist"].value))
for i in range(int(d["vane_n"].value)):
    shape = shape.union(vane.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / d["vane_n"].value))
# swirl-driven scavenge slots in the tube wall downstream of the vanes
slot = (cq.Workplane("XZ").workplane(offset=-R - 1).center(0, L * 0.8).rect(d["scavenge_w"].value, d["scavenge_l"].value).extrude(2 * R + 2))
for i in range(2):
    shape = shape.cut(slot.rotate((0, 0, 0), (0, 0, 1), 90 * i))
part = Part(
    slug="ge9x-cyclonic-inducer", name="GE9X cyclonic inducer (envelope reconstruction)",
    catalog_id="ge9x-cyclonic-inducer", material="cobalt-chrome", process="LPBF", grade="D",
    grade_reason="the press gives the count (8 per engine), the alloy, the machine, that 13 parts became one and the purpose; "
                 "size and shape are a plausible swirl tube with vanes and scavenge slots.",
    sources=S, dims=d,
    plausible=["46 mm tube with four twisted vanes and scavenge slots, flange", "every dimension"],
    pins_down=["cobalt-chrome LPBF, one piece from 13, 8 per engine, centrifugal separation of dust"],
    still_guessed=["all dimensions and the vane form", "whether it is a single tube or a curved cyclonic scoop"],
    min_wall=t, min_hole=d["scavenge_w"].value, section_axis="y", view=(1, -1, 0.8),
    role="Cyclonic inducer in the GE9X: swirls the air so centrifugal force pushes dust to the outside of the flow before "
         "it enters the main stream, doubling durability (S1).",
    method="No dimensions are public. A swirl tube with four twisted vanes, two pairs of scavenge slots and a flange are "
           "drawn at estimated size (grade D).",
    section_suggestion="the vane section (40 mm of tube with four twisted vanes) at 0.6 scale on D40, or full size on its side on T3",
    print_note="At 64 x 64 x 95 mm the part is taller than any FT-1 build; the best whole-part scale is about 0.23x. "
               "Print the 40 mm vane section lying on the T3 plate at full size (1.2 mm vanes, 1.6 mm wall) to test twisted "
               "thin vanes without supports.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
