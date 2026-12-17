"""Grasping tool head #1 of BAK Kohler Medical's equine molar extraction forceps (binder-jet 17-4PH, then milled at the
connection). Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). Only the
38 cm forceps length is stated; the head is scaled from the case study's photos and drawn as an L-shaped insert with a
pyramid-toothed grip face and a rectangular connection stub. Run with the CadQuery env: python build.py
"""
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
           "photos of the raw printed tool heads (pyramid-toothed grip circled blue, connection geometry circled red, "
           "p. 7), a head held in a hand (p. 7), the head in its handle pocket (p. 6); 38 cm forceps; 17-4PH; heads "
           "printed on the Shop System, connection milled afterwards"),
]
d = {
    "arm_len": Dim(32.0, "S1 p. 7 photos, scaled from a head held in a palm (heads are about 3 cm); est.", "+-30 %",
                   note="no scale bar in the photos"),
    "arm_w": Dim(14.0, "est.: head about as wide as the forceps handle's pocket (a 38 cm forceps has ~15 mm jaws), "
                       "from the photo's aspect ratio (arm about 2.3 times as long as wide)", "+-30 %"),
    "arm_t": Dim(7.0, "est.: photo aspect ratio, arm about half as thick as wide", "+-30 %"),
    "stub_len": Dim(11.0, "est.: connection stub projection, photo ratio to the arm length", "+-30 %"),
    "stub_x": Dim(10.0, "est.: stub length along the arm", "+-30 %"),
    "tooth_pitch": Dim(2.0, "est.: about 6 teeth across the pad in the photos (p. 7)", "+-0.6 mm"),
    "tooth_depth": Dim(0.9, "est.: 90 deg pyramid teeth, depth half the pitch less a flat", "+-0.3 mm"),
    "pad_len": Dim(13.0, "est.: toothed length, about 40 % of the arm (blue circle, p. 7)", "+-4 mm"),
    "forceps_length": Dim(380.0, "S1 p. 5 caption (stated): forceps 38 cm long (context only, not drawn)", "+-5 mm"),
}
v = lambda k: float(d[k].value)
L, Wd, T = v("arm_len"), v("arm_w"), v("arm_t")
sl, sx = v("stub_len"), v("stub_x")
p, h, pl = v("tooth_pitch"), v("tooth_depth"), v("pad_len")
# x along the arm (toothed end at x = 0), y across, z up (grip face at z = T)
arm = cq.Workplane("XY").box(L, Wd, T, centered=False)
stub = cq.Workplane("XY").box(sx, Wd, sl, centered=False).translate((L - sx, 0, -sl))
body = arm.union(stub)
# a chamfered tip, as the circled end in the photos
body = body.edges("|Y and <X and >Z").chamfer(1.5)
# pyramid teeth: crossed V-grooves (triangular prisms) cut in the top face over the pad
grooves = []
n = int(pl // p)
for i in range(n + 1):
    x0 = 2.0 + i * p
    tri = [(x0 - p / 2, T + 0.01), (x0, T - h), (x0 + p / 2, T + 0.01)]
    grooves.append(cq.Workplane("XZ").polyline(tri).close().extrude(-Wd).val())
m = int(Wd // p)
for j in range(m + 1):
    y0 = j * p + (Wd - m * p) / 2
    tri = [(y0 - p / 2, T + 0.01), (y0, T - h), (y0 + p / 2, T + 0.01)]
    g = cq.Workplane("YZ").polyline(tri).close().extrude(2.0 + pl + p / 2).val()
    grooves.append(g)
gx, gy = grooves[:n + 1], grooves[n + 1:]
for grp in (gx, gy):  # one set at a time: the crossed grooves overlap, so one compound would be self-overlapping
    body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(grp)))
# lay the head on its side (y up) as it would be printed flat: 32 x 18 x 14 mm
shape = cq.Workplane("XY").add(body.rotate((0, 0, 0), (1, 0, 0), 90).val())
shape = shape.translate((0, 0, Wd))

part = Part(
    slug="bak-kohler-equine-molar-extraction-forceps-bj-tool-heads",
    name="Equine molar extraction forceps, grasping tool head #1 (BAK Kohler Medical; binder-jet 17-4PH insert)",
    catalog_id="bak-kohler-equine-molar-extraction-forceps-bj-tool-heads", material="17-4PH", process="binder jet",
    grade="D",
    grade_reason="the case study states only the 38 cm forceps length, 17-4PH, and the printed-then-milled process; "
                 "the head's shape comes from unscaled photos (an L-shaped insert, a pyramid-toothed grip pad, a "
                 "rectangular connection stub), and its size is estimated against a hand in one photo. Every head "
                 "dimension is an estimate.",
    sources=S, dims=d,
    plausible=["head 32 x 14 mm x 7 mm arm with an 11 mm stub (photo proportions, not scaled)",
               "square pyramid teeth, 2 mm pitch, 0.9 mm deep, over 13 mm of the arm",
               "a plain rectangular stub; the real connection geometry is milled to a tight fit in the handle pocket "
               "and is not shown",
               "the tip chamfer"],
    pins_down=["an L-shaped insert with a pyramid-toothed grip and a rectangular connection stub (S1 photos)",
               "17-4PH by binder jetting, with the connection milled after sintering (S1)"],
    still_guessed=["all head dimensions", "the exact tooth form", "the connection fit and its milled tolerances",
                   "the handle (not drawn; only its length, 38 cm, is stated)", "the other three grasping heads and the "
                   "cutting-pliers head"],
    min_wall=h, min_hole=None, section_axis="z", view=(1, -1.1, 0.9),
    role="One interchangeable jaw insert of a 38 cm equine molar extraction forceps. A pair grips a horse's molar so the "
         "veterinarian can lever it from its socket; the pyramid teeth bite the tooth and the stub locks the insert in "
         "the handle's pocket. Binder jetting prints the toothed shape that took up to 70 % machining from bar.",
    method="""
1. S1 states the forceps length (38 cm) but no head dimensions. The photos (p. 7) show an L-shaped insert: a long arm
   with a pyramid-toothed end, and a rectangular stub for the handle pocket.
2. Size: the head held in a palm (p. 7) is about 3 cm, so the arm is drawn 32 mm long, 14 mm wide, 7 mm thick, with an
   11 mm stub.
3. Pyramid teeth: crossed 2 mm pitch V-grooves 0.9 mm deep over 13 mm of the arm's top face; the tip is chamfered.
""",
    section_suggestion="the toothed arm end, cut at 22 mm from the tip, with the stub left off, on the D40 plate (the whole head is 0.993x on D40)",
    print_note="""
The head fits FT-1 whole at full size. Print it lying on its side (32 x 18 x 14 mm as modeled), toothed face sideways, so it is just inside the D40 plate (0.993x by the 3D diagonal; a 22 mm cut of the arm fits at full size) and
needs only light supports under the teeth. The 0.9 mm deep teeth with a 2 mm pitch are above FT-1's feature limits. 17-4PH
is the real alloy (FT-1 can print it by LPBF, which will not match binder jetting's surface).
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
