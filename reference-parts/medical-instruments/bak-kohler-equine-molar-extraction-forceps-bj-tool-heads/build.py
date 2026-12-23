"""Grasping tool head #1 of BAK Kohler Medical's equine molar extraction forceps (binder-jet 17-4PH, then milled at the
connection). Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). The case
study's photo of the forceps on a centimeter ruler (p. 5) scales the head's side profile; its close-up of head #1
(p. 7) gives the tooth count and the shape of the connection stub (grade C). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Hybrid Manufacturing of Surgical Instruments: BAK Kohler Medical combines metal binder jetting and "
           "CNC machining (case study DM_CST_BAK_240712)", "Desktop Metal, Inc.", "2024-07",
           "https://desktopmetal.com/uploads/240712_DM_CST_BAK-Kohler-Medical.pdf", "copyrighted, cited only",
           "p. 5: the 38 cm forceps lying on a centimeter ruler (scales the jaws); p. 6: the interchangeable heads in and "
           "out of the handles; p. 7: close-ups of grasping tool head #1 (pyramid-toothed face circled blue, connection "
           "geometry circled red), the full set of heads, and heads held in a palm; 17-4PH; heads printed on the Shop "
           "System, connection milled afterwards"),
]
# S1 p. 5: the photo of the forceps on the ruler, zoomed on the jaws, has 77 px per centimeter mark (7.7 px/mm; the
# page image itself is about 2 px/mm, so each reading is good to about +-0.5 mm)
d = {
    "jaw_len": Dim(22.9, "S1 p. 5 ruler photo, scaled: 176 px from the handle's front end to the tip", "+-1 mm"),
    "jaw_depth": Dim(12.1, "S1 p. 5 ruler photo, scaled: 93 px from the outer edge (flush with the handle) to the "
                           "toothed face", "+-0.7 mm"),
    "tooth_len": Dim(14.3, "S1 p. 5 ruler photo, scaled: the toothed face is 110 px long, ending at the tip", "+-0.7 mm"),
    "relief": Dim(3.7, "S1 p. 5 ruler photo, scaled: behind the teeth the inner face steps back 28 px", "+-0.7 mm"),
    "tip_r": Dim(6.0, "S1 p. 5 ruler photo, scaled: the outer front corner is rounded over about 46 px", "+-1.5 mm"),
    "n_ridges": Dim(13, "S1 p. 7 close-up of head #1: 13 to 14 transverse rows of teeth", "+-1", unit="count"),
    "tooth_pitch": Dim(1.1, "14.3 mm toothed face / 13 rows", "+-0.1 mm"),
    "tooth_depth": Dim(0.55, "est.: 90 deg V-grooves at the 1.1 mm pitch", "+-0.2 mm"),
    "col_pitch": Dim(1.6, "est.: about five pyramids along each row in the close-up (p. 7)", "+-0.4 mm"),
    "width": Dim(8.0, "S1 p. 7 close-up, scaled from the 14.3 mm toothed face: each row of teeth is about 0.54 of its "
                      "length (perspective not corrected)", "+-2 mm"),
    "block_len": Dim(8.1, "est.: the block behind the visible jaw, inside the handle's pocket, so the head is about "
                          "31 mm long (close-up proportions; the palm photo suggests about 3 cm)", "+-3 mm"),
    "stub_out": Dim(9.0, "S1 p. 7 close-up proportions, scaled from the toothed face: the obround connection stub "
                         "stands out sideways about 1.1 widths (est.)", "+-3 mm"),
    "stub_long": Dim(8.0, "S1 p. 7 close-up proportions: obround stub section about 8 x 6 mm (est.)", "+-2 mm"),
    "stub_short": Dim(6.0, "S1 p. 7 close-up proportions (est.)", "+-2 mm"),
    "forceps_length": Dim(380.0, "S1 p. 5 caption (stated): forceps 38 cm long (context only, not drawn)", "+-5 mm"),
}
v = lambda k: float(d[k].value)
Lj, T, tl, rel, rt = v("jaw_len"), v("jaw_depth"), v("tooth_len"), v("relief"), v("tip_r")
W, L = v("width"), v("jaw_len") + v("block_len")
p, h, q = v("tooth_pitch"), v("tooth_depth"), v("col_pitch")
zb = T - rel  # inner face behind the teeth, and the block in the pocket
# side profile in XZ (x from the tip back, z from the outer face to the toothed face), extruded across the width (y)
c45 = rt * (1 - math.cos(math.radians(45)))
body = (cq.Workplane("XZ").moveTo(rt, 0).lineTo(L, 0).lineTo(L, zb).lineTo(tl + 1.9, zb).lineTo(tl, T)
        .lineTo(0, T).lineTo(0, rt).threePointArc((c45, c45), (rt, 0)).close().extrude(-W))
# obround connection stub out of the block's side (+y), flush with the outer face
sx0 = Lj + v("block_len") / 2
stub = (cq.Workplane("XZ").workplane(offset=-W).center(sx0, v("stub_short") / 2)
        .slot2D(v("stub_long"), v("stub_short")).extrude(-v("stub_out")))
body = body.union(stub)
# pyramid teeth: transverse V-grooves (one per row) crossed with shallower lengthwise ones over the toothed face
n = int(round(v("n_ridges")))
gx = [cq.Workplane("XZ").workplane(offset=1).polyline([(x0 - p / 2, T + 0.01), (x0, T - h), (x0 + p / 2, T + 0.01)])
      .close().extrude(-(W + 2)).val() for x0 in (tl - (i + 1) * p for i in range(n))]
m = int(W // q)
gy = [cq.Workplane("YZ").polyline([(y0 - q / 2, T + 0.01), (y0, T - 0.8 * h), (y0 + q / 2, T + 0.01)]).close()
      .extrude(tl).val() for y0 in ((W - (m - 1) * q) / 2 + j * q for j in range(m))]
for grp in (gx, gy):  # one set at a time: the crossed grooves overlap, so one compound would be self-overlapping
    body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(grp)))
shape = body
assert shape.val().isValid()

part = Part(
    slug="bak-kohler-equine-molar-extraction-forceps-bj-tool-heads",
    name="Equine molar extraction forceps, grasping tool head #1 (BAK Kohler Medical; binder-jet 17-4PH insert)",
    catalog_id="bak-kohler-equine-molar-extraction-forceps-bj-tool-heads", material="17-4PH", process="binder jet",
    grade="C",
    grade_reason="The case study states the 38 cm forceps length, 17-4PH and the printed-then-milled process. Its photo "
                 "of the forceps on a centimeter ruler (p. 5) scales the head's side profile: 22.9 mm of jaw beyond the "
                 "handle, 12.1 mm from the outer edge to the toothed face, a 14.3 mm toothed face; its close-up of head "
                 "#1 (p. 7) gives about 13 rows of teeth and the obround stub. The width, the block inside the handle "
                 "and the stub's size are estimated from the close-up's proportions.",
    sources=S, dims=d,
    plausible=["8 mm width (close-up proportions)", "a 31 mm overall length, with 8 mm of block inside the handle's pocket",
               "an 8 x 6 mm obround stub standing out 9 mm sideways, flush with the outer face",
               "90 deg transverse V-grooves with shallower lengthwise ones (about five pyramids per row)"],
    pins_down=["a toothed jaw 22.9 mm long beyond the handle, 12.1 mm deep, with a 14.3 mm toothed face ending at a "
               "rounded tip and a 3.7 mm step behind the teeth (S1 p. 5, scaled from the ruler)",
               "about 13 rows of pyramid teeth on a 1.1 mm pitch (S1 p. 7)",
               "an obround connection stub at right angles to the jaw (S1 p. 7)",
               "17-4PH by binder jetting, with the connection milled after sintering (S1)"],
    still_guessed=["the width and the block inside the handle", "the stub's size and its milled fit",
                   "the exact tooth form", "the handle (not drawn; only its length, 38 cm, is stated)",
                   "the other three grasping heads and the cutting-pliers head"],
    min_wall=h, min_hole=None, section_axis="y", section_at=4.0, view=(0.9, -1.2, 0.9),
    role="One interchangeable jaw insert of a 38 cm equine molar extraction forceps. A pair grips a horse's molar so the "
         "veterinarian can lever it from its socket; the pyramid teeth bite the tooth and the stub locks the insert in "
         "the handle's pocket. Binder jetting prints the toothed shape that took up to 70 % machining from bar.",
    method="""
1. S1's photo of the forceps on a centimeter ruler (p. 5), zoomed on the jaws, has 77 px per centimeter mark. Each
   head shows 22.9 mm of jaw beyond the handle's front end, 12.1 mm deep from the outer edge (flush with the handle)
   to the toothed face; the toothed face is 14.3 mm long and ends at the tip, the face behind it steps back 3.7 mm,
   and the outer front corner is rounded over about 6 mm.
2. S1's close-up of head #1 (p. 7) shows about 13 transverse rows of pyramid teeth (so a 1.1 mm pitch), a block at
   the back, and an obround connection stub at right angles to the jaw. The width (8 mm), the 8 mm block and the
   8 x 6 x 9 mm stub are scaled from the close-up's proportions against the 14.3 mm toothed face.
3. The teeth are crossed V-grooves: transverse, 90 deg and 0.55 mm deep, and lengthwise on a 1.6 mm pitch, a little
   shallower.
""",
    section_suggestion="the whole head (31 x 17 x 12.1 mm) on D40, teeth up",
    print_note="""
The head fits FT-1 whole at full size on the D40 plate (31 x 17 mm across, 12.1 mm tall), standing on its outer face with
the teeth up, so the pyramids need no supports. The 1.1 mm pyramid pitch with 0.55 mm deep grooves is above FT-1's
feature limits. 17-4PH is the real alloy (FT-1 can print it by LPBF, which will not match binder jetting's surface).
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
