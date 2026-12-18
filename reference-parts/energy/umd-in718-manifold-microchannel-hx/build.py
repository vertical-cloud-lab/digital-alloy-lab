"""University of Maryland IN718 manifold-microchannel gas-to-gas heat exchanger (DMLS), core 67 x 74 x 27 mm.
Reconstruction for issue 578 (grade D): the core envelope is stated (via the Edison answer citing the thesis); the layer
stack, channel sizes and manifolds are plausible. Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)",
           "core 67 x 74 x 27 mm, IN718 DMLS, nitrogen at 600 C and air at 38 C, 25% more heat-transfer density than an optimized plate-fin exchanger at equal COP (from the thesis it cites)"),
    Source("S2", "Additively manufactured high pressure high temperature heat exchangers for solar thermal applications (thesis, reviews the UMD exchanger)",
           "Carnegie Mellon University (as cited by the Edison answer)", "2024", "", "copyrighted, cited only",
           "review that cites the Zhang et al. manifold-microchannel exchanger"),
]
d = {
    "core_x": Dim(67.0, "S1 (stated core size)", "+-1"),
    "core_y": Dim(74.0, "S1 (stated core size)", "+-1"),
    "core_z": Dim(27.0, "S1 (stated core size)", "+-1"),
    "layers": Dim(10, "est.: 5 hot + 5 cold layers at a 2.4 mm pitch fill the stated height", "+-4", unit="count"),
    "layer_pitch": Dim(2.4, "est.", "+-0.6"),
    "chan_h": Dim(1.2, "plausible", "+-0.5"),
    "chan_w": Dim(0.6, "plausible: microchannels", "+-0.3"),
    "chan_pitch": Dim(1.2, "plausible (0.6 mm rib)", "+-0.3"),
    "manifold_w": Dim(4.0, "plausible", "+-1.5"),
    "band": Dim(10.0, "est.: header margin where the manifold sits", "+-3"),
}
X, Y, Z = d["core_x"].value, d["core_y"].value, d["core_z"].value
nl, lp, ch, cw, cpitch = int(d["layers"].value), d["layer_pitch"].value, d["chan_h"].value, d["chan_w"].value, d["chan_pitch"].value
mw, bd = d["manifold_w"].value, d["band"].value
xl = 4.0  # left manifold slot x0
core = cq.Workplane("XY").box(X, Y, Z, centered=False)
z0 = (Z - nl * lp) / 2 + (lp - ch) / 2


def box(x0, y0, z, dx, dy, dz):
    return cq.Solid.makeBox(dx, dy, dz, cq.Vector(x0, y0, z))


cut = []
for k in range(nl):
    z = z0 + k * lp
    if k % 2 == 0:  # hot layers: channels along x between two manifold slots, y band bd..Y-bd
        n = int((Y - 2 * bd) // cpitch)
        for j in range(n):
            y = bd + j * cpitch + (cpitch - cw) / 2
            cut.append(box(xl + mw - 0.5, y, z, X - 2 * (xl + mw) + 1.0, cw, ch))
    else:  # cold layers: channels along y through both y faces, x band bd..X-bd
        n = int((X - 2 * bd) // cpitch)
        for j in range(n):
            x = bd + j * cpitch + (cpitch - cw) / 2
            cut.append(box(x, -1.0, z, cw, Y + 2.0, ch))
# hot manifolds: a vertical slot at each x end joins every hot layer; the left one opens on the top face (inlet), the right one on the bottom face (outlet)
core = core.cut(cq.Workplane().add(cq.Compound.makeCompound(cut)))
# slots are cut separately: overlapping tools in one compound left a skin over the top slot
core = core.cut(cq.Workplane().add(box(xl, bd, 1.5, mw, Y - 2 * bd, Z)))
core = core.cut(cq.Workplane().add(box(X - xl - mw, bd, -1.0, mw, Y - 2 * bd, Z - 0.5)))

part = Part(
    slug="umd-in718-manifold-microchannel-hx",
    name="UMD IN718 manifold-microchannel gas-to-gas heat exchanger core (DMLS), 67 x 74 x 27 mm",
    catalog_id="umd-in718-manifold-microchannel-hx",
    material="IN718",
    process="LPBF (DMLS)",
    grade="D",
    grade_reason="The core size (67 x 74 x 27 mm), the alloy and process, and the test fluids (nitrogen at 600 C, air at 38 C) are stated through the Edison answer; the layer count, channel dimensions and manifold layout are plausible, none of them read from a drawing.",
    sources=S,
    dims=d,
    plausible=["10 layers (5 hot, 5 cold) at a 2.4 mm pitch", "0.6 x 1.2 mm channels on a 1.2 mm pitch, 40-45 per layer", "hot flow along x between two vertical manifold slots, cold flow along y through the side faces", "no headers or flanges outside the core"],
    pins_down=["core about 67 x 74 x 27 mm (S1)", "IN718 by DMLS (S1)", "600 C nitrogen hot inlet and 38 C air cold inlet (S1)", "25% more heat-transfer density than an optimized plate-fin exchanger at equal COP (S1)"],
    still_guessed=["layer count, channel size, pitch", "manifold shape and ports", "flow arrangement (crossflow here)"],
    min_wall=round(cpitch - cw, 2),
    min_hole=cw,
    section_axis="y",
    section_at=37.0,
    view=(1.0, -1.1, 0.8),
    role="Compact gas-to-gas recuperator core for high-temperature heat recovery: nitrogen at 600 C heats air from 38 C through thin IN718 walls (S1).",
    method="""
1. S1 states the 67 x 74 x 27 mm core in IN718 by DMLS; the internal layout is not available here.
2. Ten layers at a 2.4 mm pitch alternate hot (channels along x, fed by two vertical manifold slots) and cold
   (channels along y, open at the y faces); channels are 0.6 x 1.2 mm on a 1.2 mm pitch.
3. The block is cut with one compound of boxes per layer type; the walls between layers are 1.2 mm.
""",
    section_suggestion="a 47 x 27 x 11 mm slab through the channel field, full size on T3 (laid on its 27 mm side it is too tall; print the 11 mm layer-stack slice)",
    print_note="""
The core (67 x 74 x 27 mm) does not fit T3's 47 mm width or 11 mm height. Cut a full-size 40 x 40 x 11 mm slice through four
layers. 0.6 mm channels and 0.6 mm ribs are near FT-1's wall limit and below its powder-clearing threshold: a good IN718
resolution and powder-removal test; print with the channels horizontal rotated 45 deg or with a 1.2 mm roof as drawn.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(core.val()), HERE, tol=0.03, angtol=0.2)
