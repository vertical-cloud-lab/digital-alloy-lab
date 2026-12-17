"""DIII-D: printed tungsten capillary porous structure (CPS) holding liquid lithium, exposed at the divertor strike point
(S1, S2). No geometry is published: grade D. A DiMES-size cup (est.) whose top 3 mm is a woodpile lattice of 0.4 mm bars
and 0.4 mm pores that wicks lithium from a reservoir below. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Lithium transport and stability in capillary porous structures exposed to tokamak plasmas (APS DPP 2025, "
           "UI04.5)", "DIII-D team and partners", "2025", "https://meetings-archive.aps.org/dpp/2025/ui04/5",
           "copyrighted, cited only (read via search summary)", "AM W CPS with Li at the strike point"),
    Source("S2", "Overview of advanced plasma-facing materials testing for Fusion Pilot Plants at DIII-D (Nucl. Mater. "
           "Energy)", "DIII-D team and partners", "2026", "https://doi.org/10.1016/j.nme.2026.102064",
           "open access, cited only", "programme overview"),
]
d = {
    "dia": Dim(47.8, "est.: DiMES head size", "+-2"),
    "cup_h": Dim(8.0, "est.: cup height", "+-3"),
    "rim": Dim(2.0, "est.: cup rim", "+-1"),
    "floor": Dim(1.5, "est.: cup floor", "+-0.5"),
    "res_h": Dim(3.0, "est.: lithium reservoir below the lattice", "+-1.5"),
    "bar": Dim(0.4, "est.: lattice bar width", "+-0.2"),
    "pore": Dim(0.4, "est.: lattice pore width", "+-0.2"),
    "layers": Dim(6, "est.: woodpile layers of 0.5 mm (3 mm lattice)", "+-2", unit="count"),
}
D, H, rim, fl, rh = (d[k].value for k in ("dia", "cup_h", "rim", "floor", "res_h"))
b, pore, nl = d["bar"].value, d["pore"].value, int(d["layers"].value)
lz = 0.5
inner_r = D / 2 - rim
cup = cq.Workplane("XY").circle(D / 2).extrude(H).cut(cq.Workplane("XY").workplane(offset=fl).circle(inner_r).extrude(H))
# woodpile: alternate layers of parallel bars along x and y above the reservoir
p = b + pore
n = int(2 * inner_r / p) + 2
lat = None
for k in range(nl):
    z0 = fl + rh + k * lz
    sk = cq.Workplane("XY").workplane(offset=z0)
    pts = [((-(n - 1) / 2 + i) * p, 0) for i in range(n)]
    if k % 2 == 0:
        layer = sk.pushPoints(pts).rect(b, 2 * inner_r + 2).extrude(lz)
    else:
        layer = sk.pushPoints([(0, x) for x, _ in pts]).rect(2 * inner_r + 2, b).extrude(lz)
    lat = layer if lat is None else lat.union(layer)
lat = lat.intersect(cq.Workplane("XY").circle(inner_r + 0.2).extrude(H))
# posts that hold the lattice over the reservoir
posts = cq.Workplane("XY").workplane(offset=fl).polarArray(inner_r * 0.6, 0, 360, 6).circle(1.0).extrude(rh)
body = cup.union(lat).union(posts)
part = Part(
    slug="diii-d-am-tungsten-lithium-capillary-porous-structure",
    name="DIII-D printed tungsten capillary porous structure for liquid lithium (grade D stand-in)",
    catalog_id="diii-d-am-tungsten-lithium-capillary-porous-structure", material="W", process="Metal AM (LPBF assumed)",
    grade="D", grade_reason="the concept (printed W CPS holding Li at the strike point) is stated (S1); no geometry is "
                            "published.",
    sources=S, dims=d,
    plausible=["the DiMES-size cup", "a woodpile lattice of 0.4 mm bars and pores", "the reservoir and posts"],
    pins_down=["printed tungsten porous structure filled with lithium, exposed at DIII-D's divertor strike point (S1)"],
    still_guessed=["the whole geometry, pore size and lattice type"],
    min_wall=b, min_hole=pore, section_axis="y", section_at=0.0,
    method="A cup with a lithium reservoir under a six-layer woodpile lattice (0.4 mm bars, 0.4 mm pores) that stands for "
           "the capillary structure; six posts carry the lattice.",
    print_note="About 48 mm across, just over the 47 mm usable width of FT-1's T3 bed: print a full-size half disk "
               "(about 48 x 24 x 8 mm). The 0.4 mm bars and pores are at FT-1's near-limit flags, which makes it a "
               "lattice-resolution test.",
    section_suggestion="a full-size half disk with the lattice",
    role="Porous tungsten surface that holds liquid lithium in place under divertor plasma.",
    view=(1, -1.2, 1.2),
)
finish(part, body, HERE)
