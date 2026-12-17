"""NC State / ORNL / JEOL EB-PBF tungsten tiles for DIII-D's lower divertor (DIII-D Tile Testing Campaign, July 2026):
a flat split tile pair, about 136 x 143 mm overall and 20 mm thick. Grade D: only the envelope and thickness are
published; the split, bevels, mounting holes and castellation are plausible for a pedestal-mounted divertor tile.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D-printed tungsten tiles tested at DIII-D", "American Nuclear Society, Nuclear News", "2026-11-05",
           "https://www.ans.org/news/2026-11-05/article-8560/3dprinted-tungsten-tiles-tested-at-diiid/",
           "copyrighted, cited only", "tile about 140 x 130 mm; photo of a printed flat split tile pair; JAM-5200EBM"),
    Source("S3", "JEOL, NC State and ORNL test PBF-EB tungsten tiles in fusion device", "Metal AM magazine", "2026-11",
           "https://www.metal-am.com/jeol-nc-state-and-ornl-test-pbf-eb-tungsten-tiles-in-fusion-device/",
           "copyrighted, cited only (page refused the runner; via search summary)",
           "tile pair about 136 x 143 mm and 20 mm thick; 250 um ground off the plasma-facing surface"),
]
d = {
    "pair_w": Dim(136.0, "S3 (search summary): tile pair about 136 by 143 mm", "+-5"),
    "pair_l": Dim(143.0, "S3 (search summary): tile pair about 136 by 143 mm; S1 says about 140 x 130 mm", "+-5"),
    "thk": Dim(20.0, "S3 (search summary): 20 mm thick", "+-2"),
    "split_gap": Dim(1.0, "S1 photo: flat 'split' tile pair, two halves with a narrow gap (est.)", "+-0.5"),
    "edge_bevel": Dim(1.5, "est.: leading-edge bevel/chamfer usual on divertor tiles to shadow exposed edges", "+-1"),
    "bolt_hole": Dim(8.5, "est.: counterbored M8 clearance holes to the copper-alloy pedestal (S1 says pedestal-mounted)", "+-2"),
    "cbore": Dim(14.0, "est.: counterbore for the bolt head", "+-3"),
    "cbore_depth": Dim(8.0, "est.", "+-3"),
}
Wp, Lp, T = d["pair_w"].value, d["pair_l"].value, d["thk"].value
g = d["split_gap"].value
half_w = (Wp - g) / 2
tiles = None
for sgn in (-1, 1):
    t = cq.Workplane("XY").box(half_w, Lp, T, centered=(True, True, False)).translate((sgn * (g / 2 + half_w / 2), 0, 0))
    t = t.edges(">Z").chamfer(d["edge_bevel"].value)
    # two counterbored bolt holes per half, on the tile's center line (plausible)
    for y in (-Lp / 4, Lp / 4):
        x = sgn * (g / 2 + half_w / 2)
        t = t.cut(cq.Workplane("XY").center(x, y).circle(d["bolt_hole"].value / 2).extrude(T))
        t = t.cut(cq.Workplane("XY").workplane(offset=T - d["cbore_depth"].value).center(x, y)
                  .circle(d["cbore"].value / 2).extrude(d["cbore_depth"].value))
    tiles = t if tiles is None else tiles.union(t)

part = Part(
    slug="diii-d-ebpbf-tungsten-divertor-tiles",
    name="DIII-D lower-divertor tungsten tile pair printed by EB-PBF (JEOL JAM-5200EBM), NC State / ORNL",
    catalog_id="diii-d-ebpbf-tungsten-divertor-tiles", material="W", process="EB-PBF (JEOL JAM-5200EBM)", grade="D",
    grade_reason="only the envelope (about 136 x 143 mm per pair, 20 mm thick) and the split-pair layout are published; "
                 "bevels, holes and the pedestal interface are plausible.",
    sources=S, dims=d,
    plausible=["the 1 mm split between the halves", "1.5 mm chamfers on the plasma-facing edges",
               "two counterbored bolt holes per half to the copper-alloy pedestal"],
    pins_down=["a flat split tile pair about 136 x 143 mm and 20 mm thick, printed in W by EB-PBF (S1, S3)",
               "mounted on copper-alloy pedestals in DIII-D's lower divertor; 74 H-mode discharges in July 2026 (S1)"],
    still_guessed=["the real tile outline (DIII-D divertor tiles follow the toroidal curvature)", "the attachment",
                   "whether the flat or the domed variant was installed"],
    min_wall=d["edge_bevel"].value, min_hole=d["bolt_hole"].value, section_axis="x",
    method="Two flat W tiles side by side with a narrow split, chamfered plasma-facing edges and counterbored holes. "
           "The envelope is the published one; nothing else about the shape is.",
    print_note="Far larger than FT-1's beds (best about 0.33x on T3, with the 20 mm thickness the limit). Print a full-size "
               "corner coupon, 40 x 40 x 11 mm, with the chamfered edge and one counterbore, to test edge quality on a "
               "dense block (tungsten itself needs a heated EB-PBF bed; FT-1 would print a steel or aluminum surrogate).",
    section_suggestion="a 40 x 40 x 11 mm corner of one half, with its chamfer and a counterbore",
    role="Plasma-facing tungsten armor tile of DIII-D's lower divertor, the first full-size printed W tiles run in a tokamak.",
    view=(1, -0.8, 0.9),
)
finish(part, tiles, HERE)
