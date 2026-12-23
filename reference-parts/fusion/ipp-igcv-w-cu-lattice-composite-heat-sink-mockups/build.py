"""IPP Garching / Fraunhofer IGCV flat-tile PFC mock-up with a tailored W-Cu composite heat sink: a honeycomb tungsten
lattice printed by PBF-LB directly onto castellated W armor tiles, later melt-infiltrated with copper. This models the
printed tungsten preform (armor tiles plus the graded honeycomb) of the "heuristic" design, in the orientation of use
(armor up). Grade B: block length, height and lattice dimensions are stated in S1 (fig. 10, sec. 2); the block width
and the tile pitch are read from the drawing. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "High heat flux testing of plasma-facing component mock-ups with tailored tungsten-copper composite heat "
           "sinks (J. Nucl. Mater. 618, 156233)", "TU Munich, IPP Garching, Fraunhofer IGCV", "2025",
           "https://doi.org/10.1016/j.jnucmat.2025.156233", "CC BY 4.0 (cited only)",
           "fig. 10 mock-up dimensions (200 mm pipe, 60 mm block, 22 and 17 mm heights, 15/12 mm pipe); sec. 2 lattice "
           "(2.5 mm cells, 8 mm graded 1.0 to 0.3 mm walls, 9 mm at 0.3 mm); fig. 12 two tiles plus gap = 8.25 mm"),
]
d = {
    "block_len": Dim(60.0, "S1 fig. 10: 130 mm (block start to pipe end) minus 70 mm (block end to pipe end)", "+-0.8"),
    "block_h": Dim(22.0, "S1 fig. 10: overall height 22 (+0.40/-0.00)", "+0.4/-0"),
    "comp_h": Dim(17.0, "S1 fig. 10: 17 (+0.40/-0.00); equals the 8 mm graded plus 9 mm constant lattice of sec. 2", "+0.4/-0"),
    "block_w": Dim(22.0, "S1 fig. 10 end view: drawn square, as wide as it is tall (est.)", "+-2"),
    "cell": Dim(2.5, "S1 sec. 2: unit cell size of the honeycomb 2.5 mm (taken as the flat-to-flat pitch)", "+-0"),
    "wall_top": Dim(1.0, "S1 sec. 2: graded section starts at 1 mm wall thickness (next to the armor)", "+-0"),
    "wall_min": Dim(0.3, "S1 sec. 2: graded to 0.3 mm, then 9 mm at a constant 0.3 mm", "+-0"),
    "graded_h": Dim(8.0, "S1 sec. 2: linear graded section 8 mm high", "+-0"),
    "layer_h": Dim(1.0, "S1 sec. 2: volume fractions constant in 1 mm layers (used here for the gradient steps)", "+-0"),
    "tile_w": Dim(4.0, "S1 fig. 12: simulated width 8.25 mm = two armor tiles and one castellation gap (est. split)", "+-0.2"),
    "gap": Dim(0.25, "S1 fig. 12: 8.25 mm minus two 4 mm tiles (est.)", "+-0.1"),
    "pipe_od": Dim(15.0, "S1 fig. 10: pipe 15 +-0.10 (copper heat sink pipe, not printed)", "+-0.1"),
    "pipe_id": Dim(12.0, "S1 fig. 10: 12 +0.20/-0.20 (11 mm after the galvanic repair)", "+-0.2"),
}
L, H, HC, W = (d[k].value for k in ("block_len", "block_h", "comp_h", "block_w"))
HA = H - HC  # armor tile thickness
cell, t0, t1, hg, lh = (d[k].value for k in ("cell", "wall_top", "wall_min", "graded_h", "layer_h"))
tw, gp = d["tile_w"].value, d["gap"].value
d["armor_h"] = Dim(HA, "derived: 22 mm overall minus 17 mm composite (S1 also fixes the top 5 mm as pure W)", "+-0.4")

# castellated armor: tiles across the full width, castellation gaps every tile pitch along the block (x)
n_tiles = int(round((L + gp) / (tw + gp)))
pitch = (L + gp) / n_tiles
armor = None
for i in range(n_tiles):
    x0 = -L / 2 + i * pitch
    t = cq.Workplane("XY").box(pitch - gp, W, HA, centered=(False, True, False)).translate((x0, 0, HC))
    armor = t if armor is None else armor.union(t)

# honeycomb lattice under the armor: hex cells (axis along z, the heat-flux direction), wall thickness stepped in
# 1 mm layers from 1.0 mm at the armor to 0.3 mm 8 mm down, then 0.3 mm for the last 9 mm
a = cell / math.sqrt(3)  # hex side for a flat-to-flat pitch `cell`
pts = []
nx = int(L / (1.5 * a)) + 3
ny = int(W / cell) + 3
for i in range(-nx // 2 - 1, nx // 2 + 2):
    for j in range(-ny // 2 - 1, ny // 2 + 2):
        x = i * 1.5 * a
        y = j * cell + (cell / 2 if i % 2 else 0.0)
        if abs(x) < L / 2 + a and abs(y) < W / 2 + a:
            pts.append((x, y))
layers = []
n_grad = int(round(hg / lh))
for k in range(n_grad):  # from the armor downward
    tk = t0 - (t0 - t1) * (k + 0.5) / n_grad
    layers.append((HC - (k + 1) * lh, lh, tk))
layers.append((0.0, HC - n_grad * lh, t1))
lattice = None
for z0, hh, tk in layers:
    slab = cq.Workplane("XY").box(L, W, hh, centered=(True, True, False)).translate((0, 0, z0))
    holes = (cq.Workplane("XY").workplane(offset=z0 - 0.01).pushPoints(pts)
             .polygon(6, 2 * (cell - tk) / math.sqrt(3)).extrude(hh + 0.02))
    slab = slab.cut(holes)
    lattice = slab if lattice is None else lattice.union(slab)
# the outer skin: the preform keeps a closed wall at the block faces (est., so the infiltrated block has a W rim)
skin = (cq.Workplane("XY").box(L, W, HC, centered=(True, True, False))
        .cut(cq.Workplane("XY").box(L - 2 * t1, W - 2 * t1, HC + 1, centered=(True, True, False)).translate((0, 0, -0.5))))
preform = armor.union(lattice).union(skin)

part = Part(
    slug="ipp-igcv-w-cu-lattice-composite-heat-sink-mockups",
    name="IPP / Fraunhofer IGCV PFC mock-up: PBF-LB tungsten honeycomb preform on castellated W armor (before Cu infiltration)",
    catalog_id="ipp-igcv-w-cu-lattice-composite-heat-sink-mockups",
    material="W", process="LPBF (PBF-LB, AconityONE)", grade="B",
    grade_reason="the block length, heights, honeycomb cell size and wall gradient are stated in S1 (fig. 10 and sec. 2); "
                 "the block width and tile pitch are read from the drawing (est.).",
    sources=S, dims=d,
    plausible=["a closed 0.3 mm skin round the lattice at the block faces", "the hexagon orientation (flat sides along y)",
               "the gradient drawn as eight 1 mm steps rather than a continuous taper"],
    pins_down=[f"a {L:.0f} mm long block, {H:.0f} mm tall: {HA:.0f} mm of W armor over a {HC:.0f} mm composite (S1 fig. 10)",
               "2.5 mm honeycomb cells with walls graded from 1.0 to 0.3 mm over 8 mm, then 9 mm at 0.3 mm (S1 sec. 2)",
               "the mock-up sits on a 200 mm long copper cooling pipe, 15 mm OD and 12 mm ID (S1 fig. 10)"],
    still_guessed=["the block width (drawn square)", "where the cooling channel runs through the composite (not modeled: it is "
                   "machined after Cu infiltration)", "the optimized (non-heuristic) preform's layer-by-layer wall map (S1 fig. 4)"],
    min_wall=t1, min_hole=cell - t0, section_axis="y",
    method="The model is the printed tungsten part only: castellated armor tiles on top and the honeycomb lattice that S1's "
           "Fraunhofer IGCV builds directly on them (the tiles sit in recesses of the build substrate, rolling direction along "
           "the heat flux). The copper matrix, the cooling channel and the pipe come after printing (vacuum melt "
           "infiltration, machining, brazing/turning) and are not part of the solid. The 22 x 60 mm drawn block matches the "
           "GLADIS mock-up of S1 fig. 10.",
    print_note="The whole preform is 60 x 22 x 22 mm, too tall for FT-1's 11 mm T3 builds, so print a full-size slice of "
               "the graded lattice: the top 11 mm (5 mm armor plus 6 mm of graded honeycomb with 1.0 to 0.48 mm walls), built "
               "armor-down as Fraunhofer did. In AlSi10Mg or 316L it tests how FT-1 holds a 0.3-1.0 mm graded honeycomb wall; "
               "the 0.3 mm walls are near FT-1's resolution.",
    section_suggestion="the top 11 mm (armor plus graded lattice) of the full 60 x 22 mm block, built armor-down",
    role="Printed tungsten preform for a W-Cu composite heat sink under flat W armor tiles, tested at 20 MW/m2 for 500 cycles.",
    view=(1, -1.2, 0.9),
)
finish(part, preform, HERE)
