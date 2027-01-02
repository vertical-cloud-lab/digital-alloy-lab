"""Freemelt E-PBF tungsten components for JT-60SA (F4E series order, 33,000 parts). No geometry is published; F4E says
the process was proven on ITER-relevant tiles and blocks. Grade D: a small chamfered tungsten tile stands in.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Freemelt receives F4E order with a base value of SEK 55 million to manufacture fusion components",
           "Freemelt (company release)", "2026-09-09",
           "https://www.inderes.dk/en/releases/freemelt-receives-f4e-order-with-a-base-value-of-sek-55-million-to-manufacture-fusion-components",
           "copyrighted, cited only", "33,000 tungsten-based components for JT-60SA; deliveries through 2028"),
    Source("S2", "Technology offer: manufacturing of high-density tungsten parts with complex geometries using E-PBF technology",
           "Fusion for Energy technology transfer, with Freemelt", "2026-03",
           "https://fusion-technology-transfer.europa.eu/wp-content/uploads/2026/03/Technology-offer_Freemelt-.pdf",
           "copyrighted, cited only", "ITER-relevant tiles and blocks; density above 99.9 %"),
]
d = {
    "len": Dim(25.0, "est.: small tile", "+-10"),
    "wid": Dim(25.0, "est.", "+-10"),
    "thk": Dim(6.0, "est.", "+-3"),
    "chamfer": Dim(0.5, "est.: edge chamfer on the plasma face", "+-0.3"),
}
tile = (cq.Workplane("XY").box(d["len"].value, d["wid"].value, d["thk"].value, centered=(True, True, False))
        .faces(">Z").edges().chamfer(d["chamfer"].value))
part = Part(
    slug="freemelt-ebpbf-tungsten-components-jt60sa",
    name="Freemelt E-PBF tungsten component for JT-60SA (grade D stand-in tile)",
    catalog_id="freemelt-ebpbf-tungsten-components-jt60sa", material="W", process="EB-PBF", grade="D",
    grade_reason="the order (33,000 tungsten parts for JT-60SA), process and density are published (S1, S2); the part type "
                 "and size are not, so a small tile stands in.",
    sources=S, dims=d,
    plausible=["the whole shape and size"],
    pins_down=["E-PBF tungsten, density above 99.9 % (S2)", "33,000 parts for JT-60SA, deliveries through 2028 (S1)"],
    still_guessed=["what the parts are", "their geometry"],
    min_wall=None, min_hole=None, section_axis="y",
    method="A 25 x 25 x 6 mm tile with a chamfered plasma face, standing in for an unpublished part.",
    print_note="Fits FT-1 at full size; as a stand-in it only checks flatness and edge quality.",
    section_suggestion="whole part (stand-in)",
    role="Tungsten plasma-facing component, made in the thousands by electron-beam powder bed fusion.",
    view=(1, -1.2, 1.0),
)
finish(part, tile, HERE)
