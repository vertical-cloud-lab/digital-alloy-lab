"""KIT EBM tungsten divertor mock-up II (S1): EBM-printed tungsten armor (three flat tiles, 26 x 12 mm, 11.5 mm tall)
on a copper hypervapotron heat sink (22 mm wide, 7 mm tall channel; 4 mm fins at 3 mm pitch, 3 mm left for the bulk
flow). Grade B for the stated cross-section; the mock-up length and copper envelope are estimated.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Additive manufacturing of novel complex tungsten components via electron beam melting: basic properties "
            "and evaluation of the high heat flux behavior (Nucl. Mater. Energy 39, 101683)", "KIT, IPP, FZJ", "2024",
            "https://doi.org/10.1016/j.nme.2024.101683", "CC BY 4.0 (cited only)",
            "mock-up II: hypervapotron channel 22 mm wide, 7 mm tall, fins 3 mm pitch and 4 mm tall; W slab 26 mm wide; "
            "flat tiles 26 x 12 mm, 11.5 mm tall; 18 mm surface-to-water distance; Arcam A2X")]
d = {
    "tile_w": Dim(26.0, "S1: flat tiles each 26 mm x 12 mm; W slab 26 mm wide", "+-0"),
    "tile_l": Dim(12.0, "S1: flat tiles each 26 mm x 12 mm", "+-0"),
    "tile_h": Dim(11.5, "S1: height 11.5 mm (mock-up II)", "+-0"),
    "n_tiles": Dim(3, "S1: three flat tiles", "+-0", unit="count"),
    "gap": Dim(0.5, "est.: castellation gap between tiles", "+-0.3"),
    "ch_w": Dim(22.0, "S1: 22 mm wide channel", "+-0"),
    "ch_h": Dim(7.0, "S1: 7 mm height", "+-0"),
    "fin_pitch": Dim(3.0, "S1: fins 3 mm pitch", "+-0"),
    "fin_h": Dim(4.0, "S1: fins 4 mm tall, leaving 3 mm for the bulk flow", "+-0"),
    "fin_t": Dim(1.5, "est.: half the pitch", "+-0.5"),
    "surf_to_water": Dim(18.0, "S1: surface-to-water distance about 18 mm for mock-up II (text partly read)", "+-1"),
    "cu_bottom": Dim(4.0, "est.: copper below the channel", "+-2"),
    "cu_overhang": Dim(10.0, "est.: copper body longer than the tile row for the water connections", "+-5"),
}
tw, tl, th, gp = d["tile_w"].value, d["tile_l"].value, d["tile_h"].value, d["gap"].value
n = int(d["n_tiles"].value)
Lt = n * tl + (n - 1) * gp
roof = d["surf_to_water"].value - th  # copper between tiles and channel roof
cw, chh, fp, fh, ft = (d[k].value for k in ("ch_w", "ch_h", "fin_pitch", "fin_h", "fin_t"))
cb, ov = d["cu_bottom"].value, d["cu_overhang"].value
Hc = cb + chh + roof
Lc = Lt + 2 * ov
cu = cq.Workplane("XY").box(Lc, tw, Hc, centered=(True, True, False))
cu = cu.cut(cq.Workplane("XY").box(Lc + 2, cw, chh, centered=(True, True, False)).translate((0, 0, cb)))
for i in range(int(Lc / fp)):
    x = -Lc / 2 + fp / 2 + i * fp
    cu = cu.union(cq.Workplane("XY").box(ft, cw, fh, centered=(True, True, False)).translate((x, 0, cb + chh - fh)))
body = cu
for i in range(n):
    x = -Lt / 2 + tl / 2 + i * (tl + gp)
    body = body.union(cq.Workplane("XY").box(tl, tw, th, centered=(True, True, False)).translate((x, 0, Hc)))

part = Part(
    slug="kit-ebm-tungsten-armor-mockups",
    name="KIT mock-up II: EBM tungsten flat tiles on a copper hypervapotron heat sink (GLADIS-tested)",
    catalog_id="kit-ebm-tungsten-armor-mockups", material="W (EBM) on Cu", process="EBM (Arcam A2X) + Cu heat sink", grade="B",
    grade_reason="tile size and height, slab width, channel and fin dimensions are stated in S1's text; the mock-up length, "
                 "copper envelope below the channel and castellation gap are estimated.",
    sources=S, dims=d,
    plausible=["the 10 mm copper overhang at each end", "0.5 mm gaps between tiles", "1.5 mm fin thickness"],
    pins_down=["three EBM W flat tiles 26 x 12 x 11.5 mm on a Cu heat sink (S1)",
               "hypervapotron channel 22 x 7 mm with 4 mm fins at 3 mm pitch (S1)",
               "tested in GLADIS with 14 bar water at 8 m/s; 12 and 15 MW/m2 (S1)"],
    still_guessed=["the copper body outside the stated channel", "the water connections"],
    min_wall=ft, min_hole=chh - fh, section_axis="y", section_at=0.0,
    method="Copper block with the stated hypervapotron channel and fins; three W tiles on top at the stated size. The two "
           "materials are one solid here (the model's mass is not computed).",
    print_note="The mock-up is about 57 x 26 x 30 mm. FT-1's T3 bed takes a full-size slice 11 mm tall through the "
               "hypervapotron (fins and channel) or the tile row; in one alloy it is a fin-and-channel coupon.",
    section_suggestion="an 11 mm slice through the channel and fins, full size",
    role="Small divertor target mock-up testing EBM tungsten armor on a hypervapotron copper heat sink.",
    view=(1, -1.3, 0.9),
)
finish(part, body, HERE)
