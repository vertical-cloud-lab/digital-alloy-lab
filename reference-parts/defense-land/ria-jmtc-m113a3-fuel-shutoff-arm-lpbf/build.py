"""M113A3 fuel shut-off arm, reverse engineered from the failure-prone cast-aluminum original (3D scan, CAD) and printed
by laser powder bed fusion at Rock Island Arsenal JMTC during a July 2025 training trial with Army Ordnance 914A
warrant officers. Reconstruction for issue 575: no photo, drawing or dimension of the arm is public, so it is drawn
as a generic clamp-hub control lever of plausible size. Every number is an estimate (grade D).
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Transforming Advanced Manufacturing Within the Ordnance Corps", "US Army Ordnance School (army.mil)",
           "2026-01-29", "https://www.army.mil/article/290034", "US-gov public domain",
           "'a fuel shut-off arm for the M113A3 armored personnel carrier that causes frequent failures. They were "
           "able to take the original arm made of cast aluminum, conduct a 3D scan, transfer it to the CAD software, "
           "and manufacture the part using a laser powder bed fusion 3D printer'; the warrant officers made 'multiple "
           "parts that exceeded original equipment manufacturer specifications'; photos show training at Fort Lee "
           "only"),
]
d = {
    "arm_len": Dim(75.0, "est.: shaft to cable-pin centers for a hand-cable shut-off lever on a diesel governor",
                   "+-35 %"),
    "hub_od": Dim(28.0, "est.: hub boss on the shut-off shaft", "+-30 %"),
    "hub_h": Dim(16.0, "est.: hub height along the shaft", "+-30 %"),
    "shaft_d": Dim(12.7, "est.: 1/2 in shaft bore (the M113A3's 6V53T engine is inch-dimensioned)", "+-30 %"),
    "slit": Dim(1.5, "est.: clamp slit through the hub, closed by a pinch bolt", "+-0.5 mm"),
    "pinch_d": Dim(6.6, "est.: clearance for a 1/4 in pinch bolt across the slit", "+-1 mm"),
    "arm_t": Dim(8.0, "est.: arm thickness, cast-lever proportions", "+-30 %"),
    "arm_w_root": Dim(18.0, "est.: arm width at the hub", "+-30 %"),
    "arm_w_tip": Dim(12.0, "est.: arm width at the tip boss", "+-30 %"),
    "tip_od": Dim(16.0, "est.: tip boss for the cable clevis pin", "+-30 %"),
    "pin_d": Dim(6.5, "est.: 1/4 in clevis-pin hole", "+-1 mm"),
    "spring_arm": Dim(34.0, "est.: a short second arm for the return spring, about 110 deg from the main arm", "+-40 %"),
    "spring_hole": Dim(4.5, "est.: spring hook hole", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, ho, hh, t = v("arm_len"), v("hub_od"), v("hub_h"), v("arm_t")


def arm(length, w0, w1, ang_deg, boss_d):
    a = math.radians(ang_deg)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    p = [(nx * w0 / 2, ny * w0 / 2), (length * ux + nx * w1 / 2, length * uy + ny * w1 / 2),
         (length * ux - nx * w1 / 2, length * uy - ny * w1 / 2), (-nx * w0 / 2, -ny * w0 / 2)]
    s = cq.Workplane("XY").polyline(p).close().extrude(t)
    return s.union(cq.Workplane("XY").center(length * ux, length * uy).circle(boss_d / 2).extrude(t))


# shut-off shaft along z through the origin; main arm along +x, spring arm at 110 deg
body = cq.Workplane("XY").circle(ho / 2).extrude(hh)
body = body.union(arm(L, v("arm_w_root"), v("arm_w_tip"), 0.0, v("tip_od")))
body = body.union(arm(v("spring_arm"), v("arm_w_root") * 0.75, 9.0, 110.0, 12.0))
body = body.cut(cq.Workplane("XY").circle(v("shaft_d") / 2).extrude(hh + 2).translate((0, 0, -1)))
body = body.cut(cq.Workplane("XY").center(L, 0).circle(v("pin_d") / 2).extrude(t + 2).translate((0, 0, -1)))
a2 = math.radians(110.0)
body = body.cut(cq.Workplane("XY").center(v("spring_arm") * math.cos(a2), v("spring_arm") * math.sin(a2))
                .circle(v("spring_hole") / 2).extrude(t + 2).translate((0, 0, -1)))
# clamp: a slit from the bore out through the hub on the -x side, closed by a pinch bolt along y
body = body.cut(cq.Workplane("XY").center(-ho / 4 - 1, 0).rect(ho / 2 + 2, v("slit")).extrude(hh + 2).translate((0, 0, -1)))
ear = cq.Workplane("XY").center(-ho / 2 - 3, 0).rect(10, 18).extrude(hh)
body = body.union(ear).cut(cq.Workplane("XY").center(-ho / 2 - 4, 0).rect(16, v("slit")).extrude(hh + 2)
                           .translate((0, 0, -1)))
body = body.cut(cq.Workplane("XZ").center(-ho / 2 - 3, hh / 2).circle(v("pinch_d") / 2).extrude(15, both=True))
try:
    body = body.faces(">Z").edges().fillet(0.8)
except Exception:
    pass

part = Part(
    slug="ria-jmtc-m113a3-fuel-shutoff-arm-lpbf",
    name="M113A3 fuel shut-off arm, reverse engineered from the cast-aluminum original and printed by LPBF at RIA-JMTC",
    catalog_id="ria-jmtc-m113a3-fuel-shutoff-arm-lpbf", material="AlSi10Mg",
    process="LPBF, from a 3D scan of the cast original",
    grade="D",
    grade_reason="no photo, drawing or dimension of the arm is public (S1's photos show training only). It is drawn "
                 "as a generic clamp-hub control lever: a split hub with a pinch bolt on the shut-off shaft, a main "
                 "arm to a cable-pin boss and a short return-spring arm. The printed alloy is not stated; AlSi10Mg, "
                 "the like-for-like LPBF replacement for cast aluminum, is assumed (a steel such as 17-4PH is as "
                 "likely, given the original's failures).",
    sources=S, dims=d,
    plausible=["the whole shape (clamp hub, main arm, spring arm)", "inch-sized shaft and pin holes",
               "every dimension"],
    pins_down=["an arm in the M113A3's fuel shut-off linkage whose cast-aluminum original 'causes frequent failures' "
               "(S1)", "the workflow: 3D scan of the original, CAD, LPBF print, by five 914A warrant officers at "
               "RIA-JMTC in July 2025 (S1)"],
    still_guessed=["the geometry and size", "the printed alloy", "whether it is cable- or rod-operated"],
    min_wall=(v("tip_od") - v("pin_d")) / 2, min_hole=v("slit"), section_axis="y",
    view=(1.0, -1.3, 1.0),
    role="Lever in the fuel shut-off linkage of the M113A3 armored personnel carrier's diesel engine, the control that "
         "stops the engine. The cast-aluminum original fails often; Army Ordnance warrant officers scanned one, "
         "rebuilt it in CAD and printed it by laser powder bed fusion at Rock Island Arsenal in July 2025 (S1).",
    method="""
1. S1 gives the part, the cast-aluminum original, its frequent failures and the scan-CAD-LPBF workflow; no
   geometry.
2. Drawn as a generic clamp-hub lever: a 28 mm hub, 16 mm tall, on a 1/2 in shaft with a 1.5 mm clamp slit and a
   1/4 in pinch bolt; a main arm 75 mm to a 16 mm boss with a 1/4 in clevis-pin hole, tapering 18 to 12 mm wide and
   8 mm thick; a 34 mm return-spring arm at 110 deg.
""",
    section_suggestion="the whole arm fits FT-1 at reduced scale; full size, the hub with the clamp and the arm root (about 50 x 30 x 11 mm) on T3",
    print_note="""
At about 105 x 56 x 16 mm the arm needs about 0.69x to fit the T3 plate whole (its 11 mm build height limits it).
At full size it fits the T3 plate's footprint lying flat if the hub is cut to 11 mm; the 1.5 mm clamp slit is the
fine feature. LPBF AlSi10Mg is FT-1's own alloy, so this one can be printed in the assumed material.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
