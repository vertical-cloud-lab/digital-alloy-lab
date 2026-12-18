"""3D-printed metallic flexible joint for a snake-like surgical robot (Hu, Zhang, Li, Yang; IEEE RA-L 2019). The accepted PDF
was not available: the abstract says design variations were tested and one survived 100,000 full loading cycles. The joint is
drawn as a notched-tube flexure with a central lumen and four tendon holes, all sizes estimated.
Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design and fabrication of a 3D printed metallic flexible joint for snake-like surgical robot",
           "Hu Y, Zhang L, Li W, Yang G-Z, IEEE Robotics and Automation Letters 4(2):1557-1563", "2019",
           "https://doi.org/10.1109/LRA.2019.2896475", "copyrighted, cited only",
           "abstract page only: a metal powder-bed printed flexible joint for a multisection flexible endoscope, design variations "
           "compared, an example surviving 100,000 full loading cycles"),
]
d = {
    "od": Dim(8.0, "est.: snake-robot section for a flexible endoscope, 6-10 mm", "+-2 mm"),
    "lumen_d": Dim(3.5, "est.: central working channel", "+-1 mm"),
    "length": Dim(30.0, "est.: one flexible joint, about 4 diameters", "+-8 mm"),
    "n_notches": Dim(8.0, "est.: notch pairs along the joint", "+-3", unit="count"),
    "notch_w": Dim(1.6, "est.: notch width (axial)", "+-0.4 mm"),
    "notch_depth": Dim(5.0, "est.: notch depth from the outside, leaves a 3 mm backbone", "+-1 mm"),
    "tendon_d": Dim(0.8, "est.: tendon hole diameter", "+-0.2 mm"),
    "tendon_r": Dim(3.1, "est.: tendon hole radius from the axis (0.9 mm from the outside)", "+-0.3 mm"),
    "end_ring": Dim(3.0, "est.: solid end rings for the mounting", "+-1 mm"),
}
v = lambda k: float(d[k].value)
R, L, n, nw, nd = v("od") / 2, v("length"), int(v("n_notches")), v("notch_w"), v("notch_depth")
er = v("end_ring")
shape = cq.Workplane("XY").circle(R).extrude(L).cut(cq.Workplane("XY").circle(v("lumen_d") / 2).extrude(L))
pitch = (L - 2 * er) / n
for i in range(n):
    z = er + i * pitch + (pitch - nw) / 2
    ang = 0 if i % 2 == 0 else 90  # alternate planes so the joint bends in both
    sgn = 1 if (i // 2) % 2 == 0 else -1  # and alternate sides
    cutter = cq.Workplane("XY").box(2 * R + 2, nd, nw, centered=(True, False, False)).translate((0, R - nd, z))
    cutter = cutter.mirror("XZ") if sgn < 0 else cutter
    shape = shape.cut(cutter.rotate((0, 0, 0), (0, 0, 1), ang))
# four tendon holes through the full length
th = cq.Workplane("XY").pushPoints([(v("tendon_r"), 0), (-v("tendon_r"), 0), (0, v("tendon_r")), (0, -v("tendon_r"))]) \
    .circle(v("tendon_d") / 2).extrude(L)
shape = shape.cut(th)
assert shape.val().isValid()

part = Part(
    slug="imperial-hamlyn-printed-metal-snake-robot-joint",
    name="Notched-tube flexible joint for a snake-like surgical robot, printed in metal (Imperial College)",
    catalog_id="imperial-hamlyn-printed-metal-snake-robot-joint", material="316L", process="LPBF",
    grade="D",
    grade_reason="Only the abstract page was read (metal powder-bed printed flexible joint, variations tested, one survived 100,000 "
                 "cycles). The joint's actual cut pattern, sizes and alloy were not available; the notched tube with lumen and "
                 "tendon holes is a typical flexible-joint form with every size estimated.",
    sources=S, dims=d,
    plausible=["notched-tube form (the paper's joint may use another compliant pattern)", "all dimensions", "316L", "tendon holes"],
    pins_down=["a metal powder-bed printed flexure joint for a snake-like multisection endoscope that survives 100,000 loading cycles (S1)"],
    still_guessed=["cut pattern", "dimensions", "alloy", "tendon routing"],
    min_wall=0.9, min_hole=v("tendon_d"), section_axis="y", view=(1, -1.1, 0.7),
    role="The bending element of a section of a snake-like surgical robot: a compliant tube that bends under tendon pull and "
         "carries a central working channel.",
    method="""
1. S1's abstract page says only that the metal flexible joint was printed and cycled, so a notched tube is drawn (est.): 8 mm OD,
   3.5 mm lumen, 30 mm long, eight 1.6 mm notches 5 mm deep alternating in two planes and sides (single-sided, leaving a 3 mm backbone, so each notch opens into the lumen).
2. Four 0.8 mm tendon holes at 3.1 mm radius run the full length.
""",
    section_suggestion="the whole joint at full size (8 x 8 x 30 mm), standing on the D25 sleeve or lying on T3",
    print_note="""
The joint is 8 mm across and 30 mm long: it fits D25 and D40 as a tilted or 15 mm tall section, or lies flat on T3. The 0.8 mm
tendon holes are at FT-1's hole line, and the 1.6 mm notches are well above it, so this is a fair test of fine flexure
geometry. Print upright (notches become overhang bridges of 8 mm; supports inside the lumen) or tilted.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
