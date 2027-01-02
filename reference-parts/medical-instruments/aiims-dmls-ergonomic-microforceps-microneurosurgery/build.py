"""Ergonomically modified microneurosurgery bayonet microforceps made by DMLS (Singh and Suri, AIIMS New Delhi, World
Neurosurgery 2020). Only the abstract was read (modified grip, 47.5 percent less applied force), so this is a typical
bayonet microforceps drawn from estimates, with a widened finger-grip pad as the ergonomic change.
Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Three-Dimensional Printed Ergonomically Improved Microforceps for Microneurosurgery",
           "Singh R, Suri A (AIIMS New Delhi), World Neurosurgery 141:e271-e277", "2020-09",
           "https://doi.org/10.1016/j.wneu.2020.05.105", "copyrighted, cited only",
           "abstract only: computer models of existing and modified microforceps, fabricated by direct metal laser sintering; the "
           "ergonomic modification cut the applied force by 47.5 percent"),
]
d = {
    "length": Dim(190.0, "est.: standard bayonet microforceps for microneurosurgery are about 190 mm", "+-20 mm"),
    "arm_t": Dim(1.2, "est.: spring arm thickness (typical flat-spring forceps)", "+-0.4 mm"),
    "arm_w_base": Dim(7.0, "est.: arm width at the proximal bridge", "+-2 mm"),
    "arm_w_grip": Dim(10.0, "est.: widened finger-grip pad of the ergonomic modification (S1 gives no numbers)", "+-3 mm"),
    "arm_w_tip": Dim(1.0, "est.: tip width before the 0.5 mm jaw pad", "+-0.3 mm"),
    "tip_gap": Dim(0.4, "est.: open gap between closed tips (spring-open arms)", "+-0.2 mm"),
    "open_spread": Dim(8.0, "est.: arm separation at the grip end, resting", "+-3 mm"),
    "bayonet_len": Dim(30.0, "est.: bayonet offset section near the tip", "+-10 mm"),
    "bayonet_off": Dim(4.0, "est.: lateral bayonet offset in z", "+-2 mm"),
}
v = lambda k: float(d[k].value)
L, t, g = v("length"), v("arm_t"), v("tip_gap") / 2
wb, wg, wt, sp = v("arm_w_base"), v("arm_w_grip"), v("arm_w_tip"), v("open_spread") / 2


def arm(sign):
    # plan view (x along the length, y across): inner edge from the bridge (x=0) to the tip (x=L), width tapering
    # proximal bridge 0..10, spring section to grip 10..95 (arm spreads), grip pad 95..150, taper to tip 150..190
    ys = sign * 1.0
    inner = [(0, ys), (10, ys), (95, sign * sp), (150, sign * (sp - 2.0)), (L - 30, sign * (g + 2.0)), (L, sign * g)]
    outer = [(L, sign * (g + wt)), (L - 30, sign * (g + 2.0 + 3.0)), (150, sign * (sp - 2.0 + wg)), (95, sign * (sp + wg)),
             (10, sign * (1.0 + wb)), (0, sign * (1.0 + wb))]
    pts = inner + outer
    a = cq.Workplane("XY").polyline(pts).close().extrude(t)
    return a


shape = arm(1).union(arm(-1))
# proximal bridge joining the two arms
shape = shape.union(cq.Workplane("XY").box(8.0, 2 * (1.0 + wb) , t, centered=(False, True, False)))
# bayonet: the distal 30 mm is offset in z by lofting is fragile, so it is a stepped ramp
off, bl = v("bayonet_off"), v("bayonet_len")
tip_zone = shape.intersect(cq.Workplane("XY").box(bl, 60, 10, centered=(False, True, True)).translate((L - bl, 0, 0)))
rest = shape.cut(cq.Workplane("XY").box(bl, 60, 10, centered=(False, True, True)).translate((L - bl, 0, 0)))
tip_zone = tip_zone.translate((0, 0, off))
ramp = (cq.Workplane("XZ").polyline([(L - bl - 6, 0), (L - bl, 0), (L - bl, off + t), (L - bl - 6, t)]).close()
        .extrude(wt + 4, both=True))
shape = rest.union(tip_zone).union(ramp.intersect(cq.Workplane("XY").box(10, 12, 12, centered=(False, True, False))
                                                  .translate((L - bl - 6, 0, 0))))
assert shape.val().isValid()

part = Part(
    slug="aiims-dmls-ergonomic-microforceps-microneurosurgery",
    name="DMLS ergonomically modified bayonet microforceps for microneurosurgery (AIIMS New Delhi)",
    catalog_id="aiims-dmls-ergonomic-microforceps-microneurosurgery", material="316L", process="DMLS (LPBF)",
    grade="D",
    grade_reason="Only the abstract was read: it says the modified and original forceps were CAD-modeled and printed by DMLS and the "
                 "ergonomic change cut the applied force by 47.5 percent. No dimension, alloy or drawing was available, so "
                 "the shape is a typical 190 mm bayonet microforceps with a widened grip pad, all estimated.",
    sources=S, dims=d,
    plausible=["the 190 mm length", "arm thickness and widths", "the widened grip pad as the ergonomic change", "bayonet offset",
               "316L as the alloy (the abstract does not name it)"],
    pins_down=["a DMLS microneurosurgery forceps with an ergonomic redesign that needs 47.5 percent less applied force (S1)"],
    still_guessed=["every dimension", "alloy", "what the ergonomic modification changes (grip width, spring rate, arm length)"],
    min_wall=t, min_hole=None, section_axis="z", section_at=0.6, view=(1, -1.1, 0.9),
    role="A spring-arm tweezer-type instrument for holding tissue under the operating microscope; the study printed a version "
         "with a reshaped grip that cut the finger force needed to close it.",
    method="""
1. S1's abstract gives no dimensions, so a standard bayonet microforceps is drawn: two flat spring arms 1.2 mm thick joined at
   a bridge, spreading to 8 mm at rest, a wider grip pad (the ergonomic modification), and tapered tips 0.4 mm apart.
2. The distal 30 mm is offset 4 mm out of the arm plane (bayonet) by a stepped ramp.
""",
    section_suggestion="the distal 100 mm: grip pad, taper and tips (about 100 x 15 x 6 mm), or the whole at 0.55x on T3",
    print_note="""
At 190 mm the forceps is longer than the T3 plate (108 mm usable). Print its distal 100 mm (tip, taper and grip pad) full
size on T3, or the whole at 0.55x; at 0.55x the 1.2 mm arms are 0.66 mm, above FT-1's 0.40 mm line, and the 1 mm tips 0.55 mm.
Lay it flat (11 mm tall is enough) with a few supports under the bayonet.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
