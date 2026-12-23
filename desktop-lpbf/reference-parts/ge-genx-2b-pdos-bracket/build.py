"""GEnx-2B power door opening system (PDOS) bracket, cobalt-chrome LPBF on Concept Laser M2 Cusing machines (FAA
approved 2018). Grade D: the shape now follows GE's product photo of the printed bracket (S1: a tapered arm ending in
a slotted clevis, with a lightening window, a round hub boss, a square rear bar, a thin triangular fin and a stepped
base flange), but no dimension is public and the photo has no scale object, so every size is an estimate, bounded
only by S1's four brackets interlocked on one M2 build plate. Reconstruction for issue 430; run with the CadQuery env.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PH = "est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method)"

S = [
    Source("S1", "GE receives FAA approval for 3D printed engine bracket", "3DPrint.com", "2018-11-02",
           "https://3dprint.com/229050/ge-receives-faa-approval-for-3d-printed-engine-bracket/", "copyrighted, cited only",
           "GE's product photo of the printed bracket (the shape: arm, clevis, window, hub boss, rear bar, fin, "
           "stepped base); cobalt-chrome replacing a nickel superalloy; about 10 % lighter; four brackets printed per "
           "build, held by an interlocking design on one plate of a Concept Laser M2 Cusing at GE's Auburn plant"),
]
d = {
    "overall_len": Dim(209.0, "est.: S1 puts four brackets, interlocked, on one M2 Cusing plate (about 250 mm square "
                              "by the maker's published build envelope), so each is well under 250 mm long; about 210 mm "
                              "is drawn (clevis tip to base flange), not a measurement", "+-50 mm"),
    "arm_len": Dim(110.0, PH + ": hub center to clevis center, about 0.55 of the overall length", "+-30 %"),
    "arm_w_root": Dim(34.0, PH, "+-30 %"), "arm_w_tip": Dim(22.0, PH, "+-30 %"),
    "arm_h_root": Dim(40.0, PH + ": top face 1.2 x the root width above the base", "+-30 %"),
    "clevis_r": Dim(13.0, PH + ": rounded end, a little wider than the arm tip", "+-30 %"),
    "clevis_gap": Dim(5.0, PH + ": the horizontal slot between the two ears", "+-2 mm"),
    "pin_hole": Dim(8.0, "est.: clevis pin bore (hidden in S1's photo)", "+-3 mm"),
    "window_len": Dim(55.0, PH + ": the long window through the arm", "+-30 %"),
    "window_h": Dim(8.0, PH, "+-3 mm"),
    "hub_dia": Dim(38.0, PH + ": the round boss on top of the hub", "+-30 %"),
    "bar_sq": Dim(18.0, PH + ": the square rear bar", "+-30 %"),
    "bar_len": Dim(75.0, PH + ": rear bar from the hub center", "+-30 %"),
    "fin_t": Dim(3.5, PH + ": the thin triangular fin behind the hub", "+-1.5 mm"),
    "fin_rise": Dim(28.0, PH + ": fin apex above the hub top", "+-40 %"),
    "base_t": Dim(8.0, PH + ": the stepped base flange", "+-3 mm"),
    "bolt": Dim(6.6, "est.: clearance for 1/4 in or M6 fasteners (not visible in S1's photo)", "+-1 mm"),
}
v = {k: float(x.value) for k, x in d.items()}
Lr, Lb = v["arm_len"], v["bar_len"]
x_tip = -Lr - v["clevis_r"]
H = v["arm_h_root"] + v["base_t"]               # arm top at the hub
Ht = H - 8.0                                    # arm top at the clevis (slight downward slope in the photo)
zc0 = 16.0                                      # clevis bottom (est.)


def prism_xz(pts, y0, y1):
    """Polygon in the XZ plane (x, z) extruded from y0 to y1."""
    w = cq.Workplane("XZ", origin=(0, y1, 0)).polyline(pts).close().extrude(y1 - y0)
    return w


# arm: side profile (XZ) intersected with the tapered plan (XY), with a rounded clevis end
side = prism_xz([(12.0, 0.0), (12.0, H), (-Lr, Ht), (x_tip, Ht), (x_tip, zc0), (-Lr + 25.0, zc0), (-25.0, 0.0)],
                -40.0, 40.0)
plan = (cq.Workplane("XY").polyline([(12.0, -v["arm_w_root"] / 2), (12.0, v["arm_w_root"] / 2),
                                      (-Lr, v["arm_w_tip"] / 2), (-Lr, -v["arm_w_tip"] / 2)]).close().extrude(H + 2)
        .union(cq.Workplane("XY").center(-Lr, 0).circle(v["clevis_r"]).extrude(H + 2)))
arm = side.intersect(plan)
# lightening window through the arm (along Y) and the clevis slot and pin
zw = 0.5 * (zc0 + Ht) + 2.0
win = (cq.Workplane("XZ", origin=(0, 40.0, 0)).center(-Lr + 30.0 + v["window_len"] / 2, zw)
       .slot2D(v["window_len"], v["window_h"]).extrude(80.0))
arm = arm.cut(win)
zs = 0.5 * (zc0 + Ht)
arm = arm.cut(cq.Workplane("XY").box((-Lr + 8.0) - (x_tip - 2.0), 60.0, v["clevis_gap"], centered=(False, True, True))
              .translate((x_tip - 2.0, 0, zs)))
arm = arm.cut(cq.Workplane("XY").center(-Lr, 0).circle(v["pin_hole"] / 2).extrude(H + 4).translate((0, 0, -1)))

# hub boss, rear bar, fin
hub = cq.Workplane("XY").circle(v["hub_dia"] / 2).extrude(H + 4.0)
bar = cq.Workplane("XY").box(Lb, v["bar_sq"], v["bar_sq"], centered=(False, True, False)).translate((0, 6.0, H - v["bar_sq"]))
fin = prism_xz([(-14.0, H - 6.0), (42.0, H - 6.0), (26.0, H + v["fin_rise"])], 15.0 - v["fin_t"], 15.0)

# stepped base flange (lower right in the photo) with three bolt holes
bt = v["base_t"]
base = cq.Workplane("XY").polyline([(-22.0, 14.0), (-22.0, -30.0), (10.0, -46.0), (68.0, -46.0), (86.0, -28.0),
                                    (86.0, 14.0)]).close().extrude(bt)
step = cq.Workplane("XY").polyline([(-14.0, 12.0), (-14.0, -22.0), (12.0, -34.0), (52.0, -34.0), (64.0, -22.0),
                                    (64.0, 12.0)]).close().extrude(bt + 6.0)
base = base.union(step)
web = cq.Workplane("XY").box(Lb - 6.0, 10.0, H - v["bar_sq"] - bt + 1.0, centered=(False, True, False)) \
    .translate((6.0, 6.0, bt - 0.5))

shape = arm.union(hub).union(bar).union(fin).union(base).union(web)
# the short slot through the hub web seen in the photo, and the bolt holes
shape = shape.cut(cq.Workplane("XZ", origin=(0, 40.0, 0)).center(30.0, bt + 10.0).slot2D(22.0, 5.0).extrude(80.0)
                  .intersect(cq.Workplane("XY").box(60.0, 30.0, 40.0).translate((30.0, 6.0, 15.0))))
shape = shape.cut(cq.Workplane("XY").pushPoints([(74.0, -18.0), (40.0, -38.0), (-16.0, -27.0)])
                  .circle(v["bolt"] / 2).extrude(bt + 8.0).translate((0, 0, -1)))

part = Part(
    slug="ge-genx-2b-pdos-bracket", name="GEnx-2B PDOS bracket, CoCr LPBF (shape from GE's photo, size estimated)",
    catalog_id="ge-genx-2b-pdos-bracket", material="cobalt-chrome", process="LPBF", grade="D",
    grade_reason="the topology follows GE's photo of the printed bracket (S1), but no dimension is stated and the photo "
                 "has no scale object; the overall length (about 210 mm) is only bounded by S1's four interlocked "
                 "brackets per M2 Cusing plate, and every other size is a proportion read from the photo.",
    sources=S, dims=d,
    plausible=["all absolute sizes (one assumed overall length scales the photo's proportions)",
               "the hidden faces: the far side of the arm, the clevis pin bore, the underside of the base and the bolt "
               "holes", "wall thicknesses inside the hub (drawn solid)"],
    pins_down=["the topology from GE's photo (S1): a tapered arm with a long lightening window ending in a rounded "
               "clevis with a horizontal slot, a round boss on the hub, a square rear bar, a thin triangular fin and "
               "a stepped base flange", "four brackets per build on a Concept Laser M2 Cusing, so each is well under "
               "250 mm long (S1)", "cobalt-chrome, replacing a nickel superalloy part, about 10 % lighter (S1)"],
    still_guessed=["every dimension (scale and proportions within about 30 %)", "bolt pattern and pin size",
                   "the mounting faces and which actuator the clevis carries"],
    min_wall=v["fin_t"], min_hole=v["clevis_gap"], section_axis="y", section_at=0.0, view=(-1.0, -1.3, 0.9),
    role="Bracket on the GEnx-2B (747-8) nacelle's power door opening system (PDOS), which opens the engine's cowl "
         "doors for maintenance; the clevis carries the actuator end. GE printed it in cobalt-chrome on Concept Laser "
         "M2 Cusing machines at Auburn, four per build (one set per four-engine 747-8), replacing a bracket machined "
         "from a nickel superalloy block with about 50 % scrap; FAA approved in 2018 (S1).",
    method="1. Topology from GE's product photo in S1 (a three-quarter view on a dark background): tapered arm with "
           "a long window, slotted clevis end, round hub boss, square rear bar, thin fin and a stepped base flange. "
           "2. Proportions read from the photo relative to the overall length (about +-30 %, the view is "
           "foreshortened). 3. Scale: none in the photo. S1 says four brackets, interlocked, share one M2 Cusing "
           "plate (about 250 mm square by the maker's build envelope), so the overall length is drawn as about 210 mm, "
           "under that bound. 4. Hidden features (pin bore, bolt holes, far side) are plausible.",
    section_suggestion="the clevis end with 60 mm of the windowed arm at full size on the T3 plate (lying on its side)",
    print_note="About 209 x 65 x 76 mm as drawn: too large for every FT-1 bed at full size; the whole bracket fits at "
               "about 0.17x on D40. Better: print the clevis end and the windowed arm root at full "
               "size lying on its side on T3 (the 5 mm clevis slot and the 3.5 mm fin are the features to check).",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
