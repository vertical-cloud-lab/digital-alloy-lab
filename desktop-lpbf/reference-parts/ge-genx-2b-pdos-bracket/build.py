"""GEnx-2B PDOS bracket, CoCr LPBF. D-grade envelope. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"

S = [
    Source("S1", "GE receives FAA approval for 3D printed engine bracket", "3DPrint.com", "2018-11-02",
           "https://3dprint.com/229050/ge-receives-faa-approval-for-3d-printed-engine-bracket/", "copyrighted, cited only",
           "cobalt-chrome bracket replacing a nickel superalloy part; photos (not committed)"),
]
d = {
    "base_l": Dim(110.0, EST, "+-30 mm"), "base_w": Dim(50.0, EST, "+-15 mm"), "base_t": Dim(4.0, EST, "+-1.5 mm"),
    "wall_h": Dim(40.0, EST, "+-15 mm"), "wall_t": Dim(3.0, EST, "+-1 mm"),
    "bolt_dia": Dim(6.5, EST, "+-1 mm"), "pocket": Dim(14.0, EST, "unknown"),
    "lug_dia": Dim(20.0, EST, "unknown"), "lug_hole": Dim(8.0, EST, "unknown"),
}
L, W, T = d["base_l"].value, d["base_w"].value, d["base_t"].value
H, t = d["wall_h"].value, d["wall_t"].value
base = cq.Workplane("XY").rect(L, W).extrude(T).edges("|Z").fillet(6)
base = base.cut(cq.Workplane("XY").pushPoints([(-L / 2 + 10, 0), (L / 2 - 10, 0), (0, W / 2 - 9), (0, -W / 2 + 9)])
                .circle(d["bolt_dia"].value / 2).extrude(T))
wall = cq.Workplane("XY").workplane(offset=T).center(0, -W / 2 + t / 2).rect(L - 20, t).extrude(H)
wall = wall.cut(cq.Workplane("XZ").workplane(offset=W / 2 + 1).pushPoints([(-L / 4, T + H / 2), (L / 4, T + H / 2)])
                .rect(d["pocket"].value * 1.4, d["pocket"].value).extrude(-(t + 2)))
lug = (cq.Workplane("XZ").workplane(offset=W / 2).center(0, T + H).circle(d["lug_dia"].value / 2)
       .extrude(-t))
lug = lug.union(cq.Workplane("XY").workplane(offset=T).center(0, -W / 2 + t / 2).rect(d["lug_dia"].value, t).extrude(H))
lug = lug.cut(cq.Workplane("XZ").workplane(offset=W / 2 + 1).center(0, T + H).circle(d["lug_hole"].value / 2).extrude(-(t + 2)))
shape = base.union(wall).union(lug)
for x in (-L / 2 + 14, L / 2 - 14):
    g = (cq.Workplane("YZ").workplane(offset=x - t / 2).polyline([(-W / 2 + t, T), (-W / 2 + t + 22, T), (-W / 2 + t, T + 26)]).close().extrude(t))
    shape = shape.union(g)
part = Part(
    slug="ge-genx-2b-pdos-bracket", name="GEnx-2B PDOS bracket (envelope reconstruction)",
    catalog_id="ge-genx-2b-pdos-bracket", material="cobalt-chrome", process="LPBF", grade="D",
    grade_reason="the source gives the material (CoCr replacing a nickel superalloy) and the engine only; the shape is a "
                 "plausible ribbed bracket with a base, pocketed wall, gussets and a clevis lug.",
    sources=S, dims=d,
    plausible=["base plate, pocketed upright wall, gussets, lug and all dimensions"],
    pins_down=["cobalt-chrome LPBF bracket for the GEnx-2B (FAA-approved 2018)"],
    still_guessed=["everything geometric"],
    min_wall=t, min_hole=d["lug_hole"].value, section_axis="y", view=(1, -1, 0.8),
    role="Bracket on the GEnx-2B engine (PDOS, as named by the catalog) printed in cobalt-chrome in place of a nickel "
         "superalloy part; FAA approved in 2018 (S1).",
    method="No dimensions or drawings are public. A 110 x 50 mm base with four bolt holes, a 40 mm pocketed upright wall, "
           "two gussets and a clevis lug is drawn as a stand-in for a typical engine bracket (grade D).",
    section_suggestion="the base plate with the lower 8 mm of the wall and gusset at full size on T3",
    print_note="The whole bracket is 110 x 50 mm and 54 mm tall (with the lug): the footprint fits the T3 plate but the height needs about 0.2x (best whole-part scale 0.3x lying on its side on D40). "
               "Print the base with 8 mm of the wall and the gusset roots at full size for 3 mm wall and 6.5 mm hole checks.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
