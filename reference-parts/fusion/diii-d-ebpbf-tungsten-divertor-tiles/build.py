"""NC State / ORNL / JEOL EB-PBF tungsten tiles for DIII-D's lower divertor (DIII-D Tile Testing Campaign, July 2026):
a flat split tile pair, about 136 x 143 mm overall and 20 mm thick (S3). Grade C: S1's photo of the finished flat and
domed tiles (credited to NC State) shows each half as a long plate with a rail along its underside, a tunnel running
through the rail and no holes in the plasma face (the shelf photos agree); the rail, tunnel and plate proportions are
scaled from that photo against the stated pair width and thickness. Run with the CadQuery env: python build.py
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
           "copyrighted, cited only (photos viewed, not redistributed)",
           "tile about 140 x 130 mm; shelf photos before and after exposure; photo of the finished flat and domed "
           "tiles (credited to NC State) showing the rail and tunnel on the underside; JAM-5200EBM"),
    Source("S3", "JEOL, NC State and ORNL test PBF-EB tungsten tiles in fusion device", "Metal AM magazine", "2026-11",
           "https://www.metal-am.com/jeol-nc-state-and-ornl-test-pbf-eb-tungsten-tiles-in-fusion-device/",
           "copyrighted, cited only (page refused the runner; via search summary)",
           "tile pair about 136 x 143 mm and 20 mm thick; 250 um ground off the plasma-facing surface"),
]
d = {
    "pair_w": Dim(136.0, "S3 (search summary): tile pair about 136 by 143 mm", "+-5"),
    "pair_l": Dim(143.0, "S3 (search summary): tile pair about 136 by 143 mm; S1 says about 140 x 130 mm", "+-5"),
    "thk": Dim(20.0, "S3 (search summary): 20 mm thick, taken as plate plus rail", "+-2"),
    "split_gap": Dim(1.0, "S1 shelf photo: the pair's two halves meet along a narrow split (est.)", "+-0.5"),
    "plate_t": Dim(11.0, "S1 tile photo, scaled: the plate is a little over half the 20 mm thickness", "+-2"),
    "rail_w": Dim(34.0, "S1 tile photo, scaled: the rail is half the width of a half tile, centered", "+-4"),
    "tunnel_w": Dim(22.0, "S1 tile photo, scaled: tunnel width under the plate, about a third of the half tile", "+-4"),
    "tunnel_b": Dim(14.0, "S1 tile photo: the tunnel narrows downward (est.)", "+-4"),
    "tunnel_h": Dim(5.5, "S1 tile photo, scaled: tunnel height, with about 3.5 mm of rail under it", "+-1.5"),
    "edge_chamfer": Dim(1.0, "est.: small chamfer on the plasma-facing edges (the domed variant has larger bevels)",
                        "+-0.5"),
}
Wp, Lp, T = d["pair_w"].value, d["pair_l"].value, d["thk"].value
g = d["split_gap"].value
half_w = (Wp - g) / 2
tp, rw, tw, tb, th = (d[k].value for k in ("plate_t", "rail_w", "tunnel_w", "tunnel_b", "tunnel_h"))
rh = T - tp  # rail height
tiles = None
for sgn in (-1, 1):
    xc = sgn * (g / 2 + half_w / 2)
    plate = cq.Workplane("XY").box(half_w, Lp, tp, centered=(True, True, False)).translate((xc, 0, rh))
    plate = plate.edges(">Z").chamfer(d["edge_chamfer"].value)
    rail = cq.Workplane("XY").box(rw, Lp, rh + 0.5, centered=(True, True, False)).translate((xc, 0, 0))
    t = plate.union(rail)
    # tunnel along the full length, flat on top at the plate's underside, narrowing downward
    tun = (cq.Workplane("XZ").workplane(offset=Lp / 2 + 1)
           .polyline([(xc - tw / 2, rh), (xc + tw / 2, rh), (xc + tb / 2, rh - th), (xc - tb / 2, rh - th)]).close()
           .extrude(-(Lp + 2)))  # the XZ normal is -Y, so extrude back along +Y
    t = t.cut(tun)
    tiles = t if tiles is None else tiles.union(t)
assert all(s.isValid() for s in tiles.solids().vals()) and len(tiles.solids().vals()) == 2, "two valid halves"

part = Part(
    slug="diii-d-ebpbf-tungsten-divertor-tiles",
    name="DIII-D lower-divertor tungsten tile pair printed by EB-PBF (JEOL JAM-5200EBM), NC State / ORNL (grade C)",
    catalog_id="diii-d-ebpbf-tungsten-divertor-tiles", material="W", process="EB-PBF (JEOL JAM-5200EBM)", grade="C",
    grade_reason="the pair's size and thickness are stated (S1, S3); S1's photo of the finished tiles shows the plate, "
                 "the rail on the underside and the tunnel through it, scaled here against those dimensions.",
    sources=S, dims=d,
    plausible=["the 1 mm split", "the tunnel's taper", "the small edge chamfer"],
    pins_down=["a flat split tile pair about 136 x 143 mm and 20 mm thick, printed in W by EB-PBF (S1, S3)",
               "each half a plate with a centered rail along its underside and a tunnel through the rail; no holes in "
               "the plasma face (S1 photos)",
               "mounted on copper-alloy pedestals in DIII-D's lower divertor; 74 H-mode discharges in July 2026 (S1)"],
    still_guessed=["how the rail locks to the pedestal", "rail and tunnel sizes to +-4 mm",
                   "the real outline (neighboring DIII-D tiles follow the toroidal curvature)"],
    min_wall=3.5, min_hole=tb, section_axis="y", section_at=0.0,
    method="Two halves side by side with a 1 mm split, each 67.5 x 143 mm: an 11 mm plate with chamfered plasma-facing "
           "edges, and under it a centered 34 mm rail, 9 mm tall, along the full length. A tunnel 22 mm wide under the "
           "plate, narrowing to 14 mm over 5.5 mm, runs through the rail, as the end faces in S1's tile photo show. "
           "The plasma face has no holes: the tiles slide onto their pedestals.",
    print_note="Far larger than FT-1's beds whole. Two full-size pieces: an 11 mm slice across one half, laid flat, "
               "which prints the plate, the rail and the tunnel as a vertical through-hole; and a 40 x 40 x 11 mm corner "
               "of the plate with its chamfered edges (tungsten itself needs a heated EB-PBF bed; FT-1 prints a steel or "
               "aluminum surrogate).",
    section_suggestion="an 11 mm slice across one half, showing the plate, rail and tunnel, full size",
    role="Plasma-facing tungsten armor tile of DIII-D's lower divertor, the first full-size printed W tiles run in a tokamak.",
    view=(0.55, -1.4, 0.75),
)
finish(part, tiles, HERE)
