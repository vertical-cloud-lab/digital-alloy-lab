"""Novel bone reduction clamp for hand fractures, designed in CAD and printed in metal (Fuller, Butz, Vevang, Makhlouf, J Hand Surg
Am 2014; the metal SLM class is from Lussenburg et al. 2024). Abstract only was read: shape and sizes are those of a
scissor-type pointed reduction clamp scaled for hand bones, all estimated.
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
    Source("S1", "Application of 3-dimensional printing in hand surgery for production of a novel bone reduction clamp",
           "Fuller SM, Butz DR, Vevang CB, Makhlouf MV, J Hand Surg Am 39:1840-1845", "2014",
           "https://doi.org/10.1016/j.jhsa.2014.06.009", "copyrighted, cited only",
           "abstract only: a novel clamp designed in CAD, prototyped, and a final prototype printed from the CAD file was used "
           "in the operating room"),
    Source("S2", "3D printer-driven design of a non-assembly titanium surgical instrument using compliant lattice flexures",
           "Lussenburg K et al., Materials & Design 240:112845", "2024", "https://doi.org/10.1016/j.matdes.2024.112845",
           "CC BY 4.0", "introduction lists the clamp [11] among SLM surgical-instrument applications (metal)"),
]
d = {
    "overall_len": Dim(120.0, "est.: hand-surgery pointed reduction clamps are 100-140 mm", "+-20 mm"),
    "pivot_to_tip": Dim(35.0, "est.: jaw length from the pivot to the point", "+-10 mm"),
    "pivot_to_ring": Dim(52.0, "est.: handle length from the pivot to the ring center", "+-15 mm"),
    "arm_w": Dim(5.0, "est.: arm bar width", "+-1.5 mm"),
    "arm_t": Dim(3.0, "est.: arm thickness (one layer of the crossing pair)", "+-1 mm"),
    "ring_od": Dim(16.0, "est.: finger ring outer diameter", "+-4 mm"),
    "ring_id": Dim(11.0, "est.: finger ring inner diameter", "+-3 mm"),
    "half_angle": Dim(14.0, "est.: half angle between the arms at the pivot, handles open", "+-5 deg", unit="deg"),
    "prong_len": Dim(10.0, "est.: inward-bent pointed prong at each jaw tip", "+-3 mm"),
    "pivot_pin_d": Dim(3.0, "est.: pivot pin diameter", "+-0.5 mm"),
    "tip_d": Dim(1.0, "est.: prong tip width", "+-0.4 mm"),
}
v = lambda k: float(d[k].value)
at, aw = v("arm_t"), v("arm_w")
ha = math.radians(v("half_angle"))


def bar(p0, p1, w, z0, h):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    return (cq.Workplane("XY").workplane(offset=z0).center(L / 2, 0).slot2D(L + w, w, 0).extrude(h)
            .rotate((0, 0, 0), (0, 0, 1), ang).translate((x0, y0, 0)))


def arm(sign, z0):
    # handle end at -x, jaw end at +x; the arm crosses the pivot at the origin; handle at +sign*y, jaw at -sign*y
    hx, hy = -v("pivot_to_ring") * math.cos(ha), sign * v("pivot_to_ring") * math.sin(ha)
    jx, jy = v("pivot_to_tip") * math.cos(ha), -sign * v("pivot_to_tip") * math.sin(ha)
    a = bar((hx, hy), (0, 0), aw, z0, at).union(bar((0, 0), (jx, jy), aw, z0, at))
    ring_c = (hx - (v("ring_od") / 2 - aw / 2) * math.cos(ha), hy + sign * (v("ring_od") / 2 - aw / 2) * math.sin(ha))
    rg = (cq.Workplane("XY").workplane(offset=z0).center(*ring_c).circle(v("ring_od") / 2).circle(v("ring_id") / 2).extrude(at))
    # inward pointed prong: bends toward the other arm (to -sign*y ... toward the axis), tapering to the tip
    px, py = jx + v("prong_len") * 0.3, jy + sign * v("prong_len")
    prong = (cq.Workplane("XY").workplane(offset=z0).polyline([(jx - aw / 2, jy), (jx + aw / 2, jy), (px + v("tip_d") / 2, py),
                                                              (px - v("tip_d") / 2, py)]).close().extrude(at))
    return a.union(rg).union(prong)


shape = arm(1, 0.0).union(arm(-1, at))
# pivot pin through both arms, and a pin-sized collar
pin = cq.Workplane("XY").circle(v("pivot_pin_d") / 2 + 1.0).extrude(2 * at)
shape = shape.union(pin)
assert shape.val().isValid()

part = Part(
    slug="uchicago-uic-hand-fracture-bone-reduction-clamp",
    name="Metal-printed novel bone reduction clamp for hand fractures (University of Illinois at Chicago)",
    catalog_id="uchicago-uic-hand-fracture-bone-reduction-clamp", material="316L", process="SLM (LPBF)",
    grade="D",
    grade_reason="Only the abstract and a citing sentence were read: a CAD-designed clamp, final prototype printed from the CAD "
                 "file and used in the operating room, metal SLM per S2. No dimension, alloy or drawing was available, so a "
                 "scissor-type pointed reduction clamp is drawn with estimated sizes.",
    sources=S, dims=d,
    plausible=["scissor geometry and every dimension", "pointed inward prongs on each jaw", "316L as the alloy",
               "the two arms drawn in two layers with a plain pivot collar (a real clamp has a box-lock or a pin)"],
    pins_down=["a metal clamp printed straight from CAD for use on hand-fracture reduction (S1, S2)"],
    still_guessed=["all dimensions and the jaw form (S1's full text has step-by-step CAD figures)", "alloy", "locking mechanism"],
    min_wall=at, min_hole=v("ring_id") , section_axis="z", section_at=at / 2, view=(0, 0, 1),
    role="A hand-held clamp that holds two bone fragments in position while a plate or screw is placed; the point of the study "
         "was that a surgeon can design and print one for a specific case.",
    method="""
1. S1's abstract gives no geometry, so the clamp is a standard pointed reduction clamp scaled down for hand bones (est.).
2. Two straight arms cross at a pivot (14 deg half angle), each 52 mm to a finger ring and 35 mm to an inward-turned
   pointed prong; one arm sits in the lower layer, the other in the upper.
""",
    section_suggestion="the whole clamp at full size (about 100 x 45 x 6 mm) on the T3 plate",
    print_note="""
The clamp is roughly 100 mm long and 6 mm tall as two 3 mm layers, so it lies flat on the T3 plate (108 mm usable). It is
too long for D40 and D25. In this model the pivot collar joins the two arms; to print a working clamp, print the arms apart. The 3 mm
thickness and the 1 mm prong tips are above FT-1's 0.40 mm line.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
