"""316L core drill for tissue sampling, printed by One Click Metal for MDE (Villa Carcina, Italy), shown in Metal AM
magazine's January 2026 item. The article (read in its Wayback copy) gives the alloy, the use and the 6-hour build;
its photo shows the shape but has no scale, so every size is estimated (grade D).
Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "One Click Metal showcases surgical tools made with Additive Manufacturing", "Metal AM magazine", "2026-01-06",
           "https://www.metal-am.com/one-click-metal-showcases-surgical-tools-made-with-additive-manufacturing/",
           "copyrighted, cited only",
           "read on 2026-12-18 in the Wayback copy of 2026-01-09 (metal-am.com refuses the runner): a 316L stainless "
           "steel core drill for MDE, additively made in 6 hours; core drills take cylindrical specimens for "
           "histological examination; MDE chose AM for the complex cutting edges and internal geometry; one photo "
           "(no scale): a cup with a solid top and a side wall perforated by staggered rows of rounded holes, on a "
           "central shank"),
]
# S1's photo (580 x 350 px, a side view from about 18 deg above): cup 145 px across and about 108 px tall, a solid top
# band about a quarter of its height, then about 6 staggered rows of rounded holes, about 13 across the front half; a
# central shank about 31 px across and about 190 px long. Scale assumed from the shank (2.35 mm): 13.2 px/mm.
d = {
    "shank_d": Dim(2.35, "est.: the common straight-handpiece shank size, assumed; it sets the photo's scale at 13.2 px/mm",
                   "+-0.7 mm"),
    "shank_len": Dim(14.4, "S1 photo, est. scale: about 190 px", "+-5 mm"),
    "cup_od": Dim(11.0, "S1 photo, est. scale: 145 px", "+-3.5 mm"),
    "cup_h": Dim(8.2, "S1 photo, est. scale: about 108 px", "+-2.5 mm"),
    "wall": Dim(0.6, "est.: cup wall thickness (not visible)", "+-0.2 mm"),
    "top_t": Dim(1.0, "est.: thickness of the cup's closed top", "+-0.4 mm"),
    "band_h": Dim(2.0, "S1 photo, est. scale: solid band at the top of the side wall, about a quarter of its height",
                  "+-0.7 mm"),
    "rim_h": Dim(0.5, "S1 photo, est.: thin solid rim at the open (cutting) end", "+-0.3 mm"),
    "rows": Dim(6, "S1 photo: about 6 staggered rows of holes", "+-1", unit="count"),
    "per_row": Dim(26, "S1 photo: about 13 holes across the front half", "+-3", unit="count"),
    "hole_w": Dim(1.0, "S1 photo, est. scale: hole width around the cup (about 13 px)", "+-0.3 mm"),
    "hole_h": Dim(0.6, "est.: hole height, leaving webs of about 0.35 mm between the rows", "+-0.2 mm"),
}
v = lambda k: float(d[k].value)

R, H, t = v("cup_od") / 2, v("cup_h"), v("wall")
cup = (cq.Workplane("XY").circle(R).extrude(H)
       .cut(cq.Workplane("XY").circle(R - t).extrude(H - v("top_t"))))
rows, n = int(v("rows")), int(v("per_row"))
z0, z1 = v("rim_h"), H - v("band_h")
pitch = (z1 - z0) / rows
tools = []
proto = cq.Workplane("XZ").ellipse(v("hole_w") / 2, v("hole_h") / 2).extrude(1.5, both=True).val()
for i in range(rows):
    z = z0 + pitch * (i + 0.5)
    for k in range(n):
        ang = 360.0 / n * (k + 0.5 * (i % 2))  # alternate rows shifted half a pitch: the staggered pattern in the photo
        tools.append(proto.translate(cq.Vector(0, R - t / 2, z)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang))
cup = cup.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tools)))
shank = cq.Workplane("XY").workplane(offset=H - 0.1).circle(v("shank_d") / 2).extrude(v("shank_len") + 0.1)
shape = cup.union(shank)
assert shape.val().isValid()

part = Part(
    slug="mde-one-click-metal-316l-perforated-core-drill",
    name="316L core drill for tissue sampling with a perforated cup (printed by One Click Metal for MDE)",
    catalog_id="mde-one-click-metal-316l-perforated-core-drill", material="316L", process="LPBF",
    grade="D",
    grade_reason="S1 gives the alloy (316L), the use and the 6-hour build, and its photo shows the shape, but no size or "
                 "scale is published. The shape follows the photo; every size comes from an assumed 2.35 mm shank and "
                 "is an estimate, as are the hole count and the wall.",
    sources=S, dims=d,
    plausible=["every dimension, from the assumed shank", "the cup hollow and open at the bottom, where the core enters",
               "26 holes in each of 6 rows, alternate rows shifted half a pitch", "a 0.6 mm wall",
               "LPBF as the process (One Click Metal makes LPBF machines; S1 does not name the process for this part)"],
    pins_down=["316L stainless steel, additively made in 6 hours for MDE (S1)",
               "a core drill that removes cylindrical tissue specimens for histological examination (S1)",
               "the shape (S1 photo): a cup with a solid top band and a perforated side wall, on a central shank"],
    still_guessed=["all dimensions", "the cutting edge at the open end (not visible)", "whether the holes cut (a rasp-like "
                   "wall) or are windows", "the cup's inside", "the shank's fitting"],
    min_wall=v("wall"), min_hole=v("hole_h"), section_axis="y", view=(1, -1.2, 0.5),
    role="A biopsy instrument: turned into tissue or bone, the cup cuts out a cylindrical core that is then examined "
         "under the microscope. Its perforated wall is the kind of feature MDE said it could not machine.",
    method="""
1. S1's photo was measured in pixels and scaled by an assumed 2.35 mm shank (13.2 px/mm): cup 11.0 mm across and 8.2 mm
   tall, shank 14.4 mm long.
2. The cup is a closed-top tube (0.6 mm wall, 1.0 mm top) open at the bottom. Its side wall keeps a 2.0 mm solid band
   under the top and a 0.5 mm rim at the open end; between them, 6 rows of 26 elliptical holes (1.0 x 0.6 mm), each row
   shifted half a pitch from the last.
3. The shank rises from the center of the top.
""",
    section_suggestion="the whole drill at full size, standing on its cup",
    print_note="""
The drill is about 11 x 11 x 23 mm. Lying on its side it fits the T3 plate and the D40 bed (11 mm tall), but the
perforated wall then has to bridge; standing on its cup it is 22.6 mm tall, over the 15 mm limit. The 0.35 mm webs between rows are
under FT-1's 0.40 mm 'near the limit' line, so this is a test of how fine a perforated wall FT-1 can hold. 316L is
the real alloy.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
