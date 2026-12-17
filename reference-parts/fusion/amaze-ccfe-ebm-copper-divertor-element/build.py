"""AMAZE prototype divertor element tested in UKAEA's HIVE facility: an EBM-printed copper block (Arcam) with a
through-bore for the brazed 10 mm ID copper feed pipe, carrying a 30 x 30 x 5 mm tungsten armor tile. The model is
the printed copper block; the armor tile and pipes are described, not modeled. Grade B (dimensions stated in S1).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Testing advanced divertor concepts for fusion power plants using a small high heat flux facility "
            "(UKAEA-CCFE-PR(23)183)", "UKAEA and University of Sheffield", "2023",
            "https://scientific-publications.ukaea.uk/wp-content/uploads/UKAEA-CCFE-PR23183.PDF",
            "copyrighted (UKAEA), cited only",
            "sec. 3 and fig. 5: 30 x 20 x 50 mm copper block, 10 mm ID feed pipes, 30 x 30 x 5 mm W armor; EBM on Arcam")]
d = {
    "block_w": Dim(30.0, "S1 sec. 3: 30 mm x 20 mm x 50 mm copper block (30 taken across the pipe, as fig. 5 shows)", "+-0"),
    "block_h": Dim(20.0, "S1 sec. 3: block 20 mm (height under the armor, fig. 5)", "+-0"),
    "block_l": Dim(50.0, "S1 sec. 3: block 50 mm (along the pipe; the 30 mm armor sits on its middle in fig. 5)", "+-0"),
    "pipe_id": Dim(10.0, "S1 sec. 3: 10 mm internal-diameter copper feed pipes", "+-0"),
    "pipe_wall": Dim(1.0, "est.: brazed copper tube wall; the bore takes the tube's outside diameter", "+-0.5"),
    "pipe_z": Dim(9.0, "S1 fig. 5: pipe axis a little below the block's mid-height (est.)", "+-2"),
    "armor": Dim(30.0, "S1 sec. 3: 30 mm x 30 mm x 5 mm tungsten armor (not modeled)", "+-0"),
}
W, H, Lb = d["block_w"].value, d["block_h"].value, d["block_l"].value
bore = d["pipe_id"].value + 2 * d["pipe_wall"].value
block = cq.Workplane("XY").box(Lb, W, H, centered=(True, True, False)).edges("|X").fillet(0.5)
block = block.cut(cq.Workplane("YZ").workplane(offset=-Lb / 2 - 1).center(0, d["pipe_z"].value).circle(bore / 2).extrude(Lb + 2))
# shallow seat on top for the 30 x 30 armor braze foil (est. 0.2 mm), centered along the pipe
block = block.cut(cq.Workplane("XY").box(d["armor"].value, W + 1, 0.2, centered=(True, True, False)).translate((0, 0, H - 0.2)))

part = Part(
    slug="amaze-ccfe-ebm-copper-divertor-element",
    name="AMAZE / UKAEA HIVE prototype divertor element: EBM copper heat-sink block (Arcam)",
    catalog_id="amaze-ccfe-ebm-copper-divertor-element", material="Cu", process="EBM (Arcam)", grade="B",
    grade_reason="block size, pipe bore and armor size are stated in S1 (sec. 3, fig. 5); only the pipe height and "
                 "tube wall are estimated.",
    sources=S, dims=d,
    plausible=["0.5 mm edge fillets", "a 0.2 mm braze seat under the armor tile"],
    pins_down=["a 30 x 20 x 50 mm copper block printed by EBM on an Arcam system (S1)",
               "brazed to 10 mm ID copper feed pipes in one brazing cycle with a 30 x 30 x 5 mm W tile (S1)",
               "helium leak tested to 1e-9 mbar l/s and pressure tested to 40 bar before HIVE (S1)"],
    still_guessed=["the pipe's height in the block and the tube wall", "which block face carries the armor (top, per fig. 5)"],
    min_wall=(H - d["pipe_z"].value - bore / 2), min_hole=bore, section_axis="y",
    method="Box block with a through-bore for the brazed feed tube, read from S1's text and the fig. 5 cutaway: the "
           "pipe runs the length of the block, the 30 mm armor tile sits on the middle of the top.",
    print_note="50 x 30 x 20 mm is too tall for T3's 11 mm builds; print the top 11 mm half (armor face down) at full "
               "size, which keeps the 4 mm ligament over the bore, or the whole block at 0.55x.",
    section_suggestion="the top 11 mm of the block (armor side) at full size",
    role="EBM copper heat sink of a small divertor test element, compared against a machined twin in HIVE.",
    view=(1, -1.3, 0.9),
)
finish(part, block, HERE)
