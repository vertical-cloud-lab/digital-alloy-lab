"""Micro-LPBF 17-4PH compliant continuum mechanism built from shape-programmable micro-sized building blocks (Danun,
Elmiger, Leuenberger, Niederhauser, Szlauzys, Fasel, Meboldt; Virtual and Physical Prototyping 2023, CC BY 4.0). Only the
abstract was read: 80 um compliant beams and a 100 um actuation hole. The block size and layout are estimates.
Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufactured continuum mechanisms based on shape-programmable and micro-sized building blocks",
           "Danun AN, Elmiger R, Leuenberger F, Niederhauser L, Szlauzys J, Fasel L, Meboldt M (ETH Zurich), Virtual and Physical "
           "Prototyping 18(1)", "2023", "https://doi.org/10.1080/17452759.2023.2174146", "CC BY 4.0 (cited only; no figure reproduced)",
           "abstract only: mechanisms made by micro-laser powder bed fusion in 17-4 PH, a compliant beam thickness of 80 um and an "
           "actuation hole of 100 um"),
]
d = {
    "beam_t": Dim(0.08, "S1 abstract (stated): compliant beam thickness 80 um", "+-0.01 mm"),
    "act_hole_d": Dim(0.10, "S1 abstract (stated): actuation hole 100 um", "+-0.01 mm"),
    "block_d": Dim(1.2, "est.: the building block is a round disc about a dozen beam-widths across, for an instrument-size continuum robot", "+-0.4 mm"),
    "block_h": Dim(0.5, "est.: rigid disc height", "+-0.15 mm"),
    "beam_w": Dim(0.4, "est.: beam width (aspect 5:1 to the 80 um thickness)", "+-0.15 mm"),
    "beam_len": Dim(0.35, "est.: beam length between discs", "+-0.15 mm"),
    "n_blocks": Dim(7.0, "est.: blocks shown in the chain (representative, not the paper's count)", "+-3", unit="count"),
    "hole_r": Dim(0.45, "est.: actuation hole radius from the axis (a tendon hole near the rim)", "+-0.1 mm"),
}
v = lambda k: float(d[k].value)
R, H, bw, bl, bt = v("block_d") / 2, v("block_h"), v("beam_w"), v("beam_len"), v("beam_t")
n = int(v("n_blocks"))
shape = None
z = 0.0
for i in range(n):
    disc = cq.Workplane("XY").workplane(offset=z).circle(R).extrude(H)
    shape = disc if shape is None else shape.union(disc)
    if i < n - 1:
        for sgn in (1, -1):  # two beams on opposite sides, plane alternates by 90 deg for a 2-axis bend
            if i % 2 == 0:
                b = cq.Workplane("XY").box(bw, bt, bl + 0.02, centered=(True, True, False)).translate((0, sgn * (R - bt / 2 - 0.1), z + H - 0.01))
            else:
                b = cq.Workplane("XY").box(bt, bw, bl + 0.02, centered=(True, True, False)).translate((sgn * (R - bt / 2 - 0.1), 0, z + H - 0.01))
            shape = shape.union(b)
    z += H + bl
# actuation (tendon) hole at 45 deg, through the whole chain
import math  # noqa: E402
ha = v("hole_r")
shape = shape.cut(cq.Workplane("XY").center(ha * math.cos(math.pi / 4), ha * math.sin(math.pi / 4)).circle(v("act_hole_d") / 2)
                  .extrude(z))
assert shape.val().isValid()

part = Part(
    slug="ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism",
    name="Micro-LPBF 17-4PH compliant continuum mechanism (ETH Zurich), representative chain of building blocks",
    catalog_id="ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism", material="17-4PH", process="micro-LPBF",
    grade="D",
    grade_reason="Stated in the abstract: the 80 um compliant beam thickness and the 100 um actuation hole, and that the "
                 "mechanisms are 17-4 PH from micro-LPBF. The block diameter and height, beam width and length, block count and the "
                 "beam layout are estimates; the full paper was not read.",
    sources=S, dims=d,
    plausible=["7 rigid discs joined by pairs of beams in alternating planes", "the 1.2 mm disc diameter and 0.5 mm height",
               "beam width and length", "the single 100 um hole at 45 deg"],
    pins_down=["compliant beams 80 um thick and an actuation hole 100 um across in 17-4 PH, by micro-LPBF (S1)"],
    still_guessed=["building-block size and shape (the 'shape-programmable' geometry)", "number of blocks", "how the mechanism is actuated"],
    min_wall=bt, min_hole=v("act_hole_d"), section_axis="y", view=(1, -1.1, 0.7),
    role="A millimeter-scale continuum mechanism that bends compliantly under a pull on an actuation wire through the 100 um hole; "
         "S1 builds such mechanisms from small repeated blocks with micro-LPBF.",
    method="""
1. The abstract gives the beam thickness (80 um) and the actuation hole (100 um), nothing else, so a chain of 1.2 mm discs is drawn.
2. Each pair of discs is joined by two 80 um x 0.4 mm x 0.35 mm beams on opposite sides, alternating by 90 deg so the chain bends in
   both planes; a 100 um tendon hole runs through all discs (est. layout, representative).
""",
    section_suggestion="the whole chain at full size (1.2 x 1.2 x 5.6 mm), but only after scaling it 5x for FT-1 to resolve the beams",
    print_note="""
At full size the 80 um beams and the 100 um hole are below FT-1's 0.20 mm wall and 0.4 mm hole resolution (spot 76 um), so FT-1
cannot print this part as designed. A 5x scaled copy (6 x 6 x 28 mm) turns the beams into 0.4 mm walls (near the limit) and the
hole into 0.5 mm, and fits any FT-1 bed; it checks the layout, not the micro-LPBF resolution.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.002, angtol=0.1)
