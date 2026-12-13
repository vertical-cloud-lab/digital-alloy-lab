"""SWISSto12 single-piece waveguide assembly with an integral heat pipe (US 12,294,161 B2): several waveguides,
links and a heat pipe printed as one piece for a satellite payload bay. The patent gives no dimensions; this is a
plausible WR-42 three-guide arrangement with a grooved heat pipe. Issue 430.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Arrangement of a waveguide assembly and its manufacturing process, US 12,294,161 B2", "SWISSto12 SA (USPTO)",
           "2025-05-06", "https://patents.google.com/patent/US12294161B2/en", "US patent (public domain drawings)",
           "waveguide assembly + fixation interfaces + links + a heat pipe that heats or cools the waveguides, formed as a "
           "single piece by 3D printing; Figs. 4a-4c show several waveguides and a heat pipe; no dimensions stated"),
    Source("S2", "WR-42 rectangular waveguide, standard inner size 10.668 x 4.318 mm", "industry standard", "n/a",
           "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)", "standard dimensions (cited only)", "assumed guide"),
]
d = {
    "wr_a": Dim(10.668, "WR-42 inner width (standard, assumed; the patent names no band)", "assumed"),
    "wr_b": Dim(4.318, "WR-42 inner height", "assumed"),
    "wall": Dim(1.0, "plausible", "+-0.4"),
    "length": Dim(110.0, "plausible run length", "+-40"),
    "n_guides": Dim(3, "S1 Figs. 4a-4c show several waveguides (count here plausible)", "+-1", unit="count"),
    "guide_pitch": Dim(17.0, "plausible", "+-4"),
    "hp_outer_w": Dim(14.0, "plausible heat pipe width", "+-4"),
    "hp_outer_h": Dim(9.0, "plausible heat pipe height", "+-3"),
    "hp_wall": Dim(0.8, "plausible", "+-0.3"),
    "groove": Dim(0.5, "S1: grooves or fins on the inner surface return the fluid by capillary action; size plausible", "+-0.2"),
    "link_dia": Dim(2.5, "plausible rod links tying guides to the pipe", "+-1"),
    "foot": Dim(14.0, "plausible fixation interface pads", "+-4"),
}
a, b, w, L = (d[k].value for k in ("wr_a", "wr_b", "wall", "length"))
n = int(d["n_guides"].value)
p = d["guide_pitch"].value
hw, hh, hwall, gr = d["hp_outer_w"].value, d["hp_outer_h"].value, d["hp_wall"].value, d["groove"].value
ld = d["link_dia"].value

def bx(x0, x1, y, wy, z, hz):  # box along X
    return cq.Workplane("XY").box(x1 - x0, wy, hz, centered=(False, True, False)).translate((x0, y, z))

gy = [(i - (n - 1) / 2) * p for i in range(n)]
hp_y = -((n - 1) / 2 * p) - p - 4  # heat pipe beside the guides
z_g = 0.0
solid = None
for y in gy:
    s = bx(0, L, y, a + 2 * w, z_g, b + 2 * w)
    solid = s if solid is None else solid.union(s)
solid = solid.union(bx(0, L, hp_y, hw, 0, hh))
# links: square rods between the heat pipe and the first guide, and between neighboring guides (the patent's "links")
ys = [hp_y] + gy
for x in (L * 0.2, L * 0.5, L * 0.8):
    for y0, y1 in zip(ys[:-1], ys[1:]):
        ya = y0 + (hw / 2 if y0 == hp_y else (a + 2 * w) / 2) - 0.5
        yb = y1 - (a + 2 * w) / 2 + 0.5
        solid = solid.union(cq.Workplane("XY").box(ld, yb - ya, ld, centered=(True, False, True)).translate((x, ya, (b + 2 * w) / 2)))
# fixation pads at both ends of the heat pipe's side
ft = d["foot"].value
for x in (6.0, L - 6.0):
    pad = cq.Workplane("XY").box(ft, ft, 3.0).translate((x, hp_y - hw / 2 - ft / 2 + 4, 1.5))
    pad = pad.cut(cq.Workplane("XY").center(x, hp_y - hw / 2 - ft / 2 + 4).circle(2.1).extrude(4))
    solid = solid.union(pad)
# waveguide channels (through) and the heat pipe's vapor chamber with axial wick grooves (closed at both ends)
for y in gy:
    solid = solid.cut(bx(-1, L + 1, y, a, w, b))
vap = bx(2.0, L - 2.0, hp_y, hw - 2 * hwall, hwall, hh - 2 * hwall)
solid = solid.cut(vap)
for k in range(5):
    gyk = hp_y + (k - 2) * (hw - 2 * hwall) / 5.0
    solid = solid.cut(bx(2.0, L - 2.0, gyk, gr, hwall - gr, gr))
# fill port (a small bore at one end of the pipe)
solid = solid.cut(cq.Workplane("YZ").workplane(offset=-1).center(hp_y, hh / 2).circle(0.8).extrude(4))

part = Part(
    slug="swissto12-single-piece-waveguide-heat-pipe",
    name="SWISSto12 monolithic waveguide assembly with integral heat pipe (US 12,294,161 B2, plausible WR-42 x 3)",
    catalog_id="swissto12-single-piece-waveguide-heat-pipe",
    material="aluminum (assumed; patent allows polymer or ceramic cores with metal layers)", process="LPBF", grade="D",
    grade_reason="The patent (S1) names the elements (waveguides, links, fixation interfaces, a grooved heat pipe) but "
                 "states no dimensions or band; this is a plausible arrangement in the sense of its Figs. 4a-4c.",
    sources=S, dims=d,
    plausible=["guide count and size (WR-42 x 3), spacing, wall, run length", "heat pipe size, groove pattern and the "
               "fill port; link positions, pad size", "the material (the patent lists polymer or ceramic plus metal)"],
    pins_down=["elements and topology from the patent abstract: waveguides + links + fixation interfaces + a heat pipe, one piece"],
    still_guessed=["every dimension, the band, the working fluid, wick geometry (the patent mentions grooves or fins)"],
    min_wall=hwall, min_hole=gr, section_axis="z", section_at=1.5, view=(0.6, -1.3, 0.9),
    role="Satellite payload structure that keeps RF waveguides straight and at temperature: a heat pipe built into "
         "the same printed piece spreads heat from or to the waveguides, with links replacing brackets.",
    method="""
1. Topology only from S1's abstract and figure list (Figs. 1-4c: waveguide assembly, links, fixation interfaces, heat pipe).
2. Three straight WR-42 guides, a rectangular grooved heat pipe beside them, square links across the gaps, two fixation pads.
3. Sizes chosen to be typical; all labeled plausible. The heat pipe's grooves are 0.5 mm.
""",
    section_suggestion="the heat pipe plus the two nearest guides, cut to 100 mm long (about 100 x 47 x 9 mm), full size on the T3 plate",
    print_note="""
The assembly is about 112 x 78 x 9 mm. It is only 9 mm tall (fits the 11 mm builds), but 78 mm wide: the T3 plate's
usable area is about 108 x 47 mm. Print the heat pipe plus the two nearest guides, cut to 100 mm, at full size
(guide height 4.3 mm, 1 mm walls, 0.5 mm wick grooves); the whole assembly fits at 0.6 scale (walls 0.6 mm).
Tests: a closed internal vapor chamber with 0.5 mm grooves (powder removal through a 0.8 mm fill port is the hard
part, near FT-1's limit) and bridging of the flat 10.7 mm guide roofs (teardrop or chamfer them).""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
