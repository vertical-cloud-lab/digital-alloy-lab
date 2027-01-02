"""3.5 mm DCP ulnar shortening osteotomy (USO) system, main jig and one cutting block, 316 stainless steel PBF
(Taipei Veterans General Hospital / ITRI), from Chen et al. 2024. Reconstruction for digital-alloy-lab issue 580.
The jig plate (76 x 15.2 x 3.5 mm, two 2 mm pin holes 15 mm from each end) and the cutting block (15.2 wide, 17.6 long,
two 1.2 mm saw slots on a 0.6 mm septum, 60 deg osteotomy slope) are dimensioned in Fig. 2A (the initial concept); the K-wire
towers and block seat of the 5th version (Fig. 4) are drawn from the render. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Development of a 3D-printed instrument for ulnar shortening osteotomy with a 3.5 mm dynamic "
           "compression plate (3D Printing in Medicine 10:18)", "Chen et al. (Taipei Veterans General Hospital, ITRI)",
           "2024", "https://doi.org/10.1186/s41205-024-00224-7", "copyrighted, cited only (check the journal page; no "
           "figure reproduced)",
           "Fig. 1 planning parameters, Fig. 2A dimensioned concept (jig 76 x 15.2 x 3.5 mm; slot block 15.2 x 17.6 mm, "
           "two 1.2 mm slots, 0.6 mm septum), Fig. 4 CAD of the 5th version, Fig. 6 printed set"),
]
d = {
    "jig_len": Dim(76.0, "S1 Fig. 2A (stated): 76 mm, equal to a 6-hole 3.5 mm DCP", "+-0.5 mm"),
    "jig_w": Dim(15.2, "S1 Fig. 2A (stated): 15.2 mm", "+-0.2 mm"),
    "jig_t": Dim(3.5, "S1 Fig. 2A (stated): 3.5 mm", "+-0.1 mm"),
    "pin_dia": Dim(2.0, "S1 Fig. 2A (stated): 2 mm pin holes, 15 mm from each end", "+-0.1 mm"),
    "pin_off": Dim(15.0, "S1 Fig. 2A (stated): pin holes 15 mm from each end", "+-0.5 mm"),
    "drill_dia": Dim(2.5, "S1 Fig. 1 (stated): 2.5 mm drill hole through the plate-hole guides", "+-0.05 mm"),
    "hole_pitch": Dim(12.0, "S1 text (stated): small DCP hole center distance 12 mm", "+-0.1 mm"),
    "block_w": Dim(15.2, "S1 Fig. 2A (stated)", "+-0.2 mm"),
    "block_l": Dim(17.6, "S1 Fig. 2A (stated)", "+-0.2 mm"),
    "slot_w": Dim(1.2, "S1 Fig. 2A (stated): slots for the 1.2 mm saw blade (drawn 1.2 mm)", "+-0.05 mm"),
    "septum": Dim(0.6, "S1 Fig. 2A (stated): 0.6 mm septum between the slots", "+-0.05 mm"),
    "slope_deg": Dim(60.0, "S1 Fig. 1 (stated): osteotomy slope 60 deg", "+-1 deg", unit="deg"),
    "block_h": Dim(10.5, "est.: height of the block seen against the jig in the Fig. 4 render", "+-3 mm"),
    "wire_dia": Dim(1.6, "S1 text (stated): 1.6 mm K-wires", "+-0.05 mm"),
    "tower_h": Dim(7.0, "est.: K-wire tower height from the Fig. 4 render (jig thickness 3.5 mm for scale)", "+-3 mm"),
    "tower_od": Dim(4.5, "est.: wall around the 1.6 mm wire bore, from the render", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, W, T = v("jig_len"), v("jig_w"), v("jig_t")

# main jig: a plate along x with a central pocket (block seat), 2 mm pin holes, 2.5 mm drill guides at the DCP pitch
jig = cq.Workplane("XY").box(L, W, T, centered=(True, True, False))
seat = cq.Workplane("XY").box(v("block_l") + 0.2, W - 4.0, T + 1, centered=(True, True, False))
jig = jig.cut(seat.translate((0, 0, 1.0)))  # a 2.5 mm deep pocket (est.)
for sx in (-1, 1):
    jig = jig.cut(cq.Workplane("XY").center(sx * (L / 2 - v("pin_off")), 0).circle(v("pin_dia") / 2).extrude(T))
# drill-guide holes on both sides of the central block (holes 1-2 and 5-6 of the plate pitch)
for k in (-2.5, -1.5, 1.5, 2.5):
    jig = jig.cut(cq.Workplane("XY").center(k * v("hole_pitch") * (1 if abs(k) > 2 else 1.0), 0)
                  .circle(v("drill_dia") / 2).extrude(T))
# K-wire towers at the four outer corners of the seat (5th version adds K-wire towers), with 1.6 mm bores
for sx in (-1, 1):
    for sy in (-1, 1):
        tw = (cq.Workplane("XY").workplane(offset=T).center(sx * (v("block_l") / 2 + 4.0), sy * (W / 2 - 2.5))
              .circle(v("tower_od") / 2).extrude(v("tower_h")))
        jig = jig.union(tw)
        jig = jig.cut(cq.Workplane("XY").center(sx * (v("block_l") / 2 + 4.0), sy * (W / 2 - 2.5))
                      .circle(v("wire_dia") / 2).extrude(T + v("tower_h")))

# cutting block: 17.6 long (x), 15.2 wide (y), slots through the block at 60 deg to the plate
bl, bw, bh = v("block_l"), v("block_w"), v("block_h")
block = cq.Workplane("XY").box(bl, bw, bh, centered=(True, True, False))
slope = math.radians(v("slope_deg"))
pitch = v("slot_w") + v("septum")
for k in (-0.5, 0.5):
    slot = (cq.Workplane("XY").box(v("slot_w"), bw + 10, bh * 3, centered=True)
            .rotate((0, 0, 0), (0, 1, 0), 90 - v("slope_deg"))
            .translate((k * pitch, 0, bh / 2)))
    block = block.cut(slot)
block = block.translate((0, W + 6.0, 0))  # sits beside the jig on the build plate, as in the printed set (Fig. 6)

shape = jig.union(block)
assert shape.val().isValid()

part = Part(
    slug="tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks",
    name="3.5 mm DCP ulnar shortening osteotomy instrument set: main jig with K-wire towers and one cutting block "
         "(316 stainless steel, PBF)",
    catalog_id="tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks", material="316L", process="PBF (LPBF)",
    grade="C",
    grade_reason="The jig plate, pin holes, slot width, septum, block footprint, 60 deg slope, drill hole size, DCP hole "
                 "pitch and K-wire size are stated in S1 (Fig. 2A concept drawing and text), but the part in the "
                 "paper is the 5th version, whose own dimensions are not printed. The K-wire towers, the block seat, "
                 "the block height and where the drill guides sit are scaled or estimated from the Fig. 4 render. "
                 "Not patient specific. The material is stated as 316 stainless steel; 316L is used for the density.",
    sources=S, dims=d,
    plausible=["the central block seat pocket (2.5 mm deep) and the four K-wire towers",
               "the positions of the four 2.5 mm drill-guide holes (set by the 12 mm plate pitch)",
               "block height 10.5 mm", "the block drawn beside the jig, not seated (as printed, Fig. 6)",
               "the saw slots drawn as straight slots, no entry chamfer"],
    pins_down=["main jig is 76 x 15.2 x 3.5 mm (a 6-hole DCP length); the block is 15.2 wide x 17.6 long (S1 Fig. 2A)",
               "two 1.2 mm saw slots 0.6 mm apart on a 60 deg slope (S1)", "1.6 mm K-wires, 2.5 mm drill (S1)"],
    still_guessed=["tower and seat geometry of the 5th version", "the second block's slot offsets", "locking screw, "
                   "K-wire guide and fixator (not modeled)", "build orientation and supports (Fig. 5 shows parts on the plate)"],
    min_wall=v("septum"), min_hole=v("wire_dia"), section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="A reusable guide for ulnar shortening: the main jig is pinned to the ulna with K-wires, the cutting block "
         "guides two parallel oblique saw cuts 3 mm apart, and the same jig pre-drills the holes for a 6-hole 3.5 mm "
         "compression plate.",
    method="""
1. The jig plate is 76 x 15.2 x 3.5 mm with two 2 mm pin holes 15 mm from each end (S1 Fig. 2A).
2. The 2.5 mm drill guides sit at the 12 mm DCP hole pitch on both sides of the block seat; the seat is a 2.5 mm
   pocket sized for the 17.6 mm block.
3. The K-wire towers (1.6 mm bores) at the corners of the seat are drawn from the Fig. 4 render.
4. The cutting block (15.2 x 17.6 mm) takes two 1.2 mm slots with a 0.6 mm septum, tilted 60 deg from the plate, and is
   drawn beside the jig as in the printed set.
""",
    section_suggestion="the cutting block at full size (17.6 x 15.2 x 10.5 mm), or the whole jig plate lengthwise on the T3 plate",
    print_note="""
The jig plate is 76 mm long, so it lies on the T3 plate (108 x 47 mm) at full size; with the block beside it the set is
76 x 37 x 10.5 mm and fits whole. The 0.6 mm septum is above FT-1's 0.40 mm 'near the limit' line, and the 1.2 mm
slots and 1.6 mm bores are well above its hole limits. Print the plate flat with the towers up; the block with its
slots standing along z needs no supports. 316L is the real alloy family and FT-1's stand-in.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
