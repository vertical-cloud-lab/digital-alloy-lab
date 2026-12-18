"""Titanium lattice sport eyewear frame (Rudy Project Performance 40 anniversary frame, LPBF on Sisma systems).
Reconstruction for digital-alloy-lab issue 580. Stated: LPBF titanium, a lattice that cuts weight while keeping rigidity,
limited run of 100. Frame size, shape and lattice are estimated from typical sport eyewear (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Anniversary eyewear blends heritage with advanced manufacturing", "3D Printing Industry", "2026-02-06",
           "https://3dprintingindustry.com/news/anniversary-eyewear-blends-heritage-with-advanced-manufacturing-248762/",
           "copyrighted, cited only",
           "Performance 40 titanium lattice frame, LPBF, Sisma; 100 units; the lattice cuts weight while keeping rigidity; "
           "product photos not scaled"),
]
d = {
    "width": Dim(136.0, "est.: overall front width of a sport frame (typical 130-145 mm)", "+-6 %"),
    "lens_w": Dim(56.0, "est.: lens opening width", "+-5 mm"),
    "lens_h": Dim(38.0, "est.: lens opening height", "+-4 mm"),
    "bridge": Dim(14.0, "est.: nose bridge gap", "+-3 mm"),
    "plate_t": Dim(3.5, "est.: front plate thickness", "+-1 mm"),
    "brow_h": Dim(7.0, "est.: height of the thick brow bar that carries the lattice", "+-2 mm"),
    "brow_t": Dim(6.0, "est.: brow bar thickness (front to back)", "+-1.5 mm"),
    "temple_len": Dim(125.0, "est.: temple length (straight arm printed in one piece)", "+-10 mm"),
    "temple_h": Dim(8.0, "est.: temple height", "+-1.5 mm"),
    "temple_t": Dim(3.6, "est.: temple thickness", "+-0.6 mm"),
    "pore": Dim(2.0, "est.: lattice pore width (real unit cell not published)", "+-0.7 mm"),
    "pitch": Dim(4.2, "est.: lattice pitch", "+-1 mm"),
}
v = lambda k: float(d[k].value)
W, lw, lh, br, pt = v("width"), v("lens_w"), v("lens_h"), v("bridge"), v("plate_t")
bh, bt, pore, pitch = v("brow_h"), v("brow_t"), v("pore"), v("pitch")
H = lh + 2 * 6.0  # plate height: lens + 6 mm below and about 6 mm above before the brow bar
# front in the XY plane (x across, y up), z thickness; temples point to -z
plate = cq.Workplane("XY").box(W, H, pt).edges("|Z").fillet(10.0)
cx = br / 2 + lw / 2
for s_ in (-1, 1):
    plate = plate.cut(cq.Workplane("XY").rect(lw, lh).extrude(pt + 2).translate((s_ * cx, -2.0, -pt / 2 - 1))
                      .edges("|Z").fillet(11.0))
ytop = H / 2
brow = cq.Workplane("XY").box(W, bh, bt).translate((0, ytop - bh / 2, (bt - pt) / 2 * 0)).edges("|Z").fillet(3.0)
# keep the lens openings free of the brow bar
for s_ in (-1, 1):
    brow = brow.cut(cq.Workplane("XY").rect(lw, lh).extrude(bt + 2).translate((s_ * cx, -2.0, -bt / 2 - 1))
                    .edges("|Z").fillet(11.0))
body = plate.union(brow)
# brow lattice: one x channel and a row of through channels, so that the pores meet like a coarse lattice
yb = ytop - bh / 2
cuts = [cq.Solid.makeBox(W - 6, pore, pore, cq.Vector(-(W - 6) / 2, yb - pore / 2, -pore / 2))]
nx = int((W - 14) // pitch)
for i in range(nx + 1):
    x = -(nx * pitch) / 2 + i * pitch
    cuts.append(cq.Solid.makeBox(pore, pore, bt + 2, cq.Vector(x - pore / 2, yb - pore / 2, -bt / 2 - 1)))
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(cuts)))
# temples with a window row and an internal channel
tl, th_, tt = v("temple_len"), v("temple_h"), v("temple_t")
for s_ in (-1, 1):
    xo = s_ * (W / 2 - tt / 2 - 1.0)
    z1 = -pt / 2 + 3
    temple = cq.Workplane("XY").box(tt, th_, tl).translate((xo, yb - 2, z1 - tl / 2))
    tc = [cq.Solid.makeBox(1.4, pore, tl - 30, cq.Vector(xo - 0.7, yb - 2 - pore / 2, z1 - tl + 12))]
    n = int((tl - 30) // pitch)
    for i in range(n):
        tc.append(cq.Solid.makeBox(tt + 2, pore, pore, cq.Vector(xo - tt / 2 - 1, yb - 2 - pore / 2, z1 - 20 - i * pitch)))
    temple = temple.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tc)))
    body = body.union(temple)
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="rudy-project-sisma-titanium-lattice-eyewear",
    name="Titanium lattice sport eyewear frame (Rudy Project Performance 40, LPBF; typical sport-frame size)",
    catalog_id="rudy-project-sisma-titanium-lattice-eyewear", material="titanium (grade not stated; drawn as Ti-6Al-4V)",
    process="LPBF (Sisma system)", grade="D",
    grade_reason="stated: LPBF titanium with a weight-saving lattice (S1). No dimension, lattice cell or machine model "
                 "was given; the size is that of a typical sport frame and the lattice is a coarse stand-in.",
    sources=S, dims=d,
    plausible=["a flat front with a thick brow bar and two rounded-rectangle lens openings",
               "a brow-bar lattice of one internal channel crossed by 2.0 mm through channels at 4.2 mm pitch",
               "straight 125 mm temples with a window row and an internal channel", "all sizes"],
    pins_down=["LPBF titanium, lattice used to cut weight while keeping rigidity, a 100-unit run (S1)"],
    still_guessed=["all sizes", "the lattice unit cell", "the hinge or joint", "the lens shape"],
    min_wall=(bh - pore) / 2, min_hole=pore, section_axis="x", section_at=0.37, view=(1.3, 0.8, 0.5),
    role="A sport frame that holds the lenses in front of the eyes; the printed lattice makes it light while keeping "
         "it stiff (S1).",
    method="""
1. S1 gives only the process, material and lattice idea. A typical sport frame is drawn: 136 mm front, two 56 x 38 mm
   lens openings, a 14 mm bridge gap.
2. A 7 x 6 mm brow bar carries the lattice: one 2.0 mm channel along its length crossed by 2.0 mm through channels at
   4.2 mm pitch.
3. Two 125 mm temples carry a window row and a core channel in the same way.
""",
    section_suggestion="a 40 mm length of the brow bar, at full size",
    print_note="""
The frame is about 136 x 50 mm in front and 127 mm deep, so it does not fit FT-1 whole; print a 40 mm length of the
brow bar at full size, or the front alone at about 0.8x. Walls of 2.0 mm and pores of 2.0 mm are above the 0.40 and
0.8 mm lines.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.03, angtol=0.1)
