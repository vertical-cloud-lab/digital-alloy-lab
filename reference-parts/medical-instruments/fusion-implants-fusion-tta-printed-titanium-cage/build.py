"""Fusion TTA (Fusion Implants, Liverpool): 3D-printed titanium tibial tuberosity advancement cage for dogs.
Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). The maker publishes no
dimensions, so this is a grade D model: a typical TTA cage (9 mm advancement, 20 mm long) in the class's usual form,
a porous wedge in a solid frame with two screw lugs. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Fusion Implants: leading the way in biomedical solutions (Made Smarter case study)", "Made Smarter (UK)",
           "2019", "https://www.madesmarter.uk/media/hk2mxfut/fusion-implants-case-study.pdf", "copyrighted, cited only",
           "the implant is 3D printed in titanium by laser powder bed fusion; over 4,000 operations. No dimensions"),
    Source("S2", "TTA cage size ranges of other makers (Leibinger TTA RAPID surgery instructions; True Surgical and "
           "Eickemeyer listings)", "Rita Leibinger Medical; True Surgical; Eickemeyer", "read 2026-12-17",
           "https://leibinger.vet/tta-rapid/tta-rapid-surgery-instructions/", "copyrighted, cited only",
           "TTA cages are sold 2-18 mm wide (advancement) and about 13-22 mm long, so 9 x 20 mm is a mid-range size"),
]
d = {
    "width": Dim(9.0, "est.: mid-range TTA advancement (S2: classes sell 2-18 mm); Fusion's sizes not published", "+-50 %"),
    "length": Dim(20.0, "est.: mid-range cage length in the 13-22 mm range of S2", "+-25 %"),
    "height": Dim(11.0, "est.: proximo-distal height of a TTA cage, about its width plus a little", "+-30 %"),
    "taper_deg": Dim(8.0, "est.: TTA cages are wedges so the cranial face follows the tibial crest", "+-6 deg", unit="deg"),
    "frame_t": Dim(0.9, "est.: solid frame thickness", "+-0.3 mm"),
    "cell": Dim(1.6, "est.: representative lattice pitch (printed ingrowth lattices run 1-2 mm)", "+-0.5 mm"),
    "strut": Dim(0.6, "est.: strut width", "+-0.2 mm"),
    "lug_t": Dim(1.2, "est.: screw lug thickness", "+-0.4 mm"),
    "lug_reach": Dim(6.0, "est.: lug projection past the cage face", "+-2 mm"),
    "lug_w": Dim(5.0, "est.: lug width", "+-1.5 mm"),
    "screw_hole": Dim(2.5, "est.: 2.4 mm cortex screw clearance, as in the class (S2)", "+-0.2 mm"),
}
v = lambda k: float(d[k].value)
import math  # noqa: E402

W, L, H, t, p, s = v("width"), v("length"), v("height"), v("frame_t"), v("cell"), v("strut")
g = p - s
# x = advancement (width), y = length across the osteotomy, z = proximo-distal. Wedge: the cranial face (x = +W/2)
# leans by taper_deg about y.
outer = cq.Workplane("XY").box(W, L, H).edges("|Y and >X and >Z").chamfer(1.0).translate((0, L / 2, 0))
frame = outer.cut(cq.Workplane("XY").box(W + 4, L - 2 * t, H - 2 * t).translate((0, L / 2, 0)))
core = cq.Workplane("XY").box(W - 0.2, L - 2 * t + 0.1, H - 2 * t + 0.1).translate((0, L / 2, 0))


def centers(n):
    return [(i - (n - 1) / 2) * p for i in range(n)]


xs = centers(int((W - 0.2) // p))
ys = [L / 2 + y for y in centers(int((L - 2 * t) // p))]
zs = centers(int((H - 2 * t) // p))


def cut_all(c, boxes):
    return c.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(boxes)))


lat = cut_all(core, [cq.Solid.makeBox(W + 2, g, g, cq.Vector(-W / 2 - 1, y - g / 2, z - g / 2)) for y in ys for z in zs])
lat = cut_all(lat, [cq.Solid.makeBox(g, L, g, cq.Vector(x - g / 2, -1, z - g / 2)) for x in xs for z in zs])
lat = cut_all(lat, [cq.Solid.makeBox(g, g, H, cq.Vector(x - g / 2, y - g / 2, -H / 2)) for x in xs for y in ys])
# frame with open caudal/cranial faces (the lattice meets bone); cut open windows through the frame's x faces
win = cq.Workplane("XY").box(W + 4, L - 2 * t - 2, H - 2 * t - 2).translate((0, L / 2, 0))
frame = frame.cut(win)
body = frame.union(lat)
lr, lw, lt = v("lug_reach"), v("lug_w"), v("lug_t")
for sz in (-1, 1):
    zc = sz * (H / 2 - lw / 2)
    tab = (cq.Workplane("XZ").center(-(W / 2 + lr / 2 - 0.5), zc).rect(lr + 1.0, lw).extrude(lt)
           .edges("|Y").fillet(1.0))
    tab = tab.cut(cq.Workplane("XZ").center(-(W / 2 + lr - lw / 2), zc).circle(v("screw_hole") / 2)
                  .extrude(lt + 1).translate((0, 0.5, 0)))
    body = body.union(tab)
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="fusion-implants-fusion-tta-printed-titanium-cage",
    name="Fusion TTA (Fusion Implants; 3D-printed titanium tibial tuberosity advancement cage), typical mid-range size",
    catalog_id="fusion-implants-fusion-tta-printed-titanium-cage", material="Ti-6Al-4V", process="LPBF",
    grade="D",
    grade_reason="the maker publishes no dimensions (S1 states only titanium and laser powder bed fusion). The 9 x 20 mm "
                 "envelope is a mid-range size from other makers' size ranges (S2); the 11 mm height, taper, frame, lattice "
                 "and lugs are all estimated. The titanium alloy grade is also not stated (Ti-6Al-4V assumed).",
    sources=S, dims=d,
    plausible=["a representative simple-cubic lattice (1.6 mm pitch, 0.6 mm struts) in a solid frame open on both bone faces",
               "two lugs on one side with 2.5 mm holes; the real Fusion screw layout is not published",
               "an 8 deg wedge chamfer on the cranial-proximal edge"],
    pins_down=["a porous titanium TTA cage made by LPBF, class sizes 2-18 mm wide (S1, S2)"],
    still_guessed=["every dimension", "the lattice type", "how it is fixed (lugs here)", "the titanium alloy grade"],
    min_wall=s, min_hole=g, section_axis="z", view=(1, -1.2, 0.9),
    role="Holds the tibial tuberosity forward after a tibial tuberosity advancement (TTA) osteotomy in a dog with a "
         "cranial cruciate ligament deficiency, and lets bone grow through its porous body. Fusion Implants printed it "
         "in titanium and reports over 4,000 operations by 2019 (S1).",
    method="""
1. S1 gives the process and material but no dimensions, so the envelope is a mid-range size of the cage class (S2):
   9 mm wide, 20 mm long, 11 mm high.
2. A 0.9 mm solid frame surrounds a representative cubic strut lattice (three orthogonal channel arrays cut from a
   core); the two bone faces (cranial and caudal) are open.
3. Two 1.2 mm screw lugs with 2.5 mm holes stand on one side; an 8 deg edge chamfer stands in for the wedge taper.
""",
    section_suggestion="the whole cage at full size, about 15 x 20 x 11 mm with its lugs",
    print_note="""
Fits FT-1 whole at full size on any bed. Stand it on its distal face so the lugs are vertical. 0.6 mm struts and
1.0 mm pores test lattice resolution (struts above the 0.40 mm line; depowdering matters for the pores).
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
