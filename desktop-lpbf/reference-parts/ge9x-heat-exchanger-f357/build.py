"""GE9X additively made heat exchanger, F357 aluminum LPBF. D-grade envelope with plausible cross-flow channels. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"

S = [
    Source("S1", "GE Aerospace additive manufacturing journey", "TCT Magazine", "2023",
           "https://www.tctmagazine.com/ge-aerospace-additive-manufacturing-journey/", "copyrighted, cited only",
           "F357 aluminum heat exchanger among the GE9X additive parts; no dimensions"),
    Source("S2", "GE Announces Additive Manufacturing Breakthrough in Commercial Aviation", "Additive Manufacturing Media",
           "2015", "https://additivemanufacturing.media/news/ge-announces-additive-manufacturing-breakthrough-in-commercial-aviation",
           "copyrighted, cited only", "context: GE9X additive part count"),
]
d = {
    "core_l": Dim(80.0, EST, "+-30 mm"), "core_w": Dim(60.0, EST, "+-20 mm"), "core_h": Dim(30.0, EST, "+-10 mm"),
    "ch_w": Dim(2.0, "est.: typical LPBF aluminum cross-flow core channel", "unknown"),
    "ch_h": Dim(3.0, EST, "unknown"),
    "wall": Dim(0.8, "est.: thin separating walls of LPBF heat exchangers", "unknown"),
    "header_t": Dim(5.0, EST, "unknown"),
    "port_dia": Dim(14.0, EST, "unknown"),
}
L, W, H = d["core_l"].value, d["core_w"].value, d["core_h"].value
cw, chh, wl, ht = d["ch_w"].value, d["ch_h"].value, d["wall"].value, d["header_t"].value
pitch_z = 2 * (chh + wl)
shape = cq.Workplane("XY").box(L + 2 * ht, W + 2 * ht, H, centered=(True, True, False))
# hot circuit: slots along X, cold circuit: slots along Y; layers alternate in Z, pitch = chh + wall each
cut_all = None
nl = int((H - 2 * wl) // (chh + wl))
slots = []
for k in range(nl):
    z = wl + k * (chh + wl)
    if k % 2 == 0:  # along X (air side), open on both x end faces
        for j in range(int((W - 2 * ht) // (cw + wl))):
            y = -W / 2 + ht + j * (cw + wl) + cw / 2
            slots.append(cq.Workplane("XY").box(L + 2 * ht + 2, cw, chh, centered=(True, True, False)).translate((0, y, z)))
    else:  # along Y (oil side), open on both y end faces
        for j in range(int((L - 2 * ht) // (cw + wl))):
            x = -L / 2 + ht + j * (cw + wl) + cw / 2
            slots.append(cq.Workplane("XY").box(cw, W + 2 * ht + 2, chh, centered=(True, True, False)).translate((x, 0, z)))
cutter = cq.Workplane("XY").add(cq.Compound.makeCompound([s.val() for s in slots]))
shape = shape.cut(cutter)
# solid header blocks at the ends of the oil circuit with a port each
for sgn in (1, -1):
    shape = shape.union(cq.Workplane("XY").box(L, ht + 6, 14, centered=(True, True, False)).translate((0, sgn * (W / 2 + ht + 3), 0)))
part = Part(
    slug="ge9x-heat-exchanger-f357", name="GE9X F357 aluminum heat exchanger (plausible cross-flow core)",
    catalog_id="ge9x-heat-exchanger-f357", material="F357 aluminum", process="LPBF", grade="D",
    grade_reason="only the part's existence and alloy are public; a cross-flow brick core with thin walls is the plausible "
                 "type-shape. Every dimension is an estimate.",
    sources=S, dims=d,
    plausible=["80 x 60 x 30 mm core (a model-size choice to keep the files small; a real core is larger) with alternating X and Y channel layers of 2.0 x 3.0 mm and 0.8 mm walls",
               "end headers and size", "the real unit is probably curved or conformal to the engine"],
    pins_down=["F357 aluminum LPBF heat exchanger on the GE9X"],
    still_guessed=["size, channel size and topology (cross-flow vs. counter-flow, fins vs. channels)", "headers and manifolds"],
    min_wall=wl, min_hole=cw, section_axis="z", view=(1, -1, 0.8),
    role="Compact heat exchanger on the GE9X, printed in F357 aluminum; the monolithic additive build replaces a brazed core "
         "(S1, S2).",
    method="No geometry is public. A cross-flow core is drawn: layers alternate between slots running along X and along Y "
           "with 0.8 mm walls, typical of LPBF aluminum heat exchangers, with solid end blocks. All sizes are estimates.",
    section_suggestion="a 40 x 40 x 10 mm core coupon (about 3 layers) with alternating cross-flow layers at full size on the T3 plate",
    print_note="The model is 90 x 87 x 30 mm (core with end blocks); a whole-part print needs about 0.37x on T3 (0.8 mm "
               "walls would drop to 0.3 mm). At full size, print a 40 x 40 x 10 mm core coupon on T3 to test powder "
               "removal from 2.0 x 3.0 mm channels and 0.8 mm walls. F357 is not an FT-1 alloy: AlSi10Mg stands in.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.1, angtol=0.3)
