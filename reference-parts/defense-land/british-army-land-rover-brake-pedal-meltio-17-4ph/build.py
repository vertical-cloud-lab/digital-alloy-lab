"""Land Rover brake pedal for the British Army, printed by wire-laser DED (Meltio) in 17-4PH at the European Defence
Agency's AM Village: the main body printed upright, supports cut off, then the protrusions that hook the pedal into
the pedal box added. Reconstruction for issue 575 from Meltio's photo of two as-printed pedal bodies standing on the
build plate (the cranked, flat arm profile), with an assumed length since nothing of reliable scale is in focus
beside them (grade D). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Point of need manufacturing: Metal Additive Manufacturing in Defense", "Meltio", "2026-05",
           "https://meltio3d.com/point-of-need-manufacturing-metal-additive-manufacturing-in-defense/",
           "copyrighted, cited only (photo kept out of the repo)",
           "'Spare part delocalization: Land Rover brake pedal': 'a complete Land Rover pedal for the UK Army'; "
           "'printing the complete main body, cutting the supports, and subsequently adding the specific protrusions "
           "required to hook the pedal'; 17-4PH 'for its fatigue resistance and high Ultimate Tensile Strength' and "
           "corrosion resistance against mud; 'Print time: 16h 17s in SS 17-4PH'; the photo placed with it "
           "(AM_village_2) shows two as-printed pedal bodies standing upright on the build plate of a Meltio printer, "
           "from which the profile is read (the catalog's meltio3d.com/?p=92136 redirects here)"),
]
# S1 photo AM_village_2 (2560 x 2560 px, read at 1000 px): two flat arms, each about 9.5-10 times as long as its
# mid-width, with a crank about a third of the way from the plate end and a curved, wider end at the top. The
# hex bolts and studs in the frame are at a different depth from the arms, so they are not used for scale.
d = {
    "length": Dim(280.0, "est.: pivot to pad of a Land Rover Defender-type hanging brake pedal; S1's arms are "
                         "about 10 mid-widths long", "+-25 %", note="sets the scale"),
    "arm_w": Dim(26.0, "S1, the arm's mid-width is about 0.095 of its length", "+-20 % on the ratio"),
    "arm_w_end": Dim(34.0, "S1, the curved upper end is about 1.3 times the mid-width", "+-20 %"),
    "arm_t": Dim(10.0, "est.: flat-bar thickness of a pedal arm (edge not visible in S1)", "+-30 %"),
    "crank_at": Dim(85.0, "S1, the crank starts about 0.3 of the length from the pivot end", "+-20 %"),
    "crank_off": Dim(22.0, "S1, the crank offsets the arm by about 0.85 of its width", "+-30 %"),
    "pivot_od": Dim(26.0, "est.: pivot boss (one of the protrusions added after printing, S1)", "+-25 %"),
    "pivot_bore": Dim(14.0, "est.: bushing bore for the pedal shaft", "+-25 %"),
    "pivot_len": Dim(34.0, "est.: pivot boss length across the arm", "+-25 %"),
    "rod_hole": Dim(10.0, "est.: pushrod clevis-pin hole in a lug behind the arm (the other added protrusion)",
                    "+-25 %"),
    "pad_w": Dim(70.0, "est.: pedal pad width", "+-20 %"),
    "pad_h": Dim(50.0, "est.: pedal pad height", "+-20 %"),
    "pad_t": Dim(6.0, "est.: pad plate thickness", "+-30 %"),
}
v = lambda k: float(d[k].value)
t, w, we = v("arm_t"), v("arm_w"), v("arm_w_end")
ca, co, Ltot = v("crank_at"), v("crank_off"), v("length")

# side profile in x-z (x forward toward the driver's foot, z up), pivot at the origin, thickness along y
P = [(0.0, 0.0), (0.0, -ca), (co, -ca - 30.0), (co, -Ltot + 85.0), (co + 18.0, -Ltot + 35.0), (co + 40.0, -Ltot + 12.0)]
W = [w, w, w, (w + we) / 2, we]


def seg(p0, p1, width):
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dz)
    b = cq.Workplane("XY").box(ln, t, width).rotate((0, 0, 0), (0, 1, 0), math.degrees(math.atan2(-dz, dx)))
    return b.translate(((p0[0] + p1[0]) / 2, 0, (p0[1] + p1[1]) / 2))


body = seg(P[0], P[1], W[0])
for i in range(1, len(P) - 1):
    body = body.union(seg(P[i], P[i + 1], W[i]))
    jw = min(W[i - 1], W[i])
    body = body.union(cq.Workplane("XZ").center(P[i][0], P[i][1]).circle(jw / 2).extrude(t / 2, both=True))
# pad, square to the last segment, at the lower end
dx, dz = P[-1][0] - P[-2][0], P[-1][1] - P[-2][1]
ln = math.hypot(dx, dz)
ux, uz = dx / ln, dz / ln
pad = (cq.Workplane("XY").box(v("pad_t"), v("pad_w"), v("pad_h"))
       .rotate((0, 0, 0), (0, 1, 0), math.degrees(math.atan2(-uz, ux)))
       .translate((P[-1][0] + ux * v("pad_t") / 2, 0, P[-1][1] + uz * v("pad_t") / 2)))
body = body.union(pad)
# protrusions added after printing: the pivot boss and the pushrod lug
body = body.union(cq.Workplane("XZ").circle(v("pivot_od") / 2).extrude(v("pivot_len") / 2, both=True))
lug = cq.Workplane("XY").box(26.0, 8.0, 22.0).translate((-w / 2 - 9.0, 0, -45.0))
body = body.union(lug)
body = body.cut(cq.Workplane("XZ").circle(v("pivot_bore") / 2).extrude(v("pivot_len"), both=True))
body = body.cut(cq.Workplane("XZ").center(-w / 2 - 14.0, -45.0).circle(v("rod_hole") / 2).extrude(10.0, both=True))
body = body.rotate((0, 0, 0), (0, 1, 0), 90)  # lay the pedal down (length along -x) for the render

part = Part(
    slug="british-army-land-rover-brake-pedal-meltio-17-4ph",
    name="Land Rover brake pedal for the British Army, wire-laser DED printed in 17-4PH at the EDA AM Village",
    catalog_id="british-army-land-rover-brake-pedal-meltio-17-4ph", material="17-4PH",
    process="Wire-laser DED (Meltio): body printed upright, supports cut, hooking protrusions added",
    grade="D",
    grade_reason="the arm's cranked, flat profile is read from S1's photo of two as-printed pedal bodies on the "
                 "build plate, but nothing of reliable scale is beside them (the frame's bolts are at another depth), "
                 "so the 280 mm length is assumed from the class of vehicle; the pad and the added protrusions (pivot "
                 "boss, pushrod lug) are not shown and are drawn as plausible. The alloy is stated (S1).",
    sources=S, dims=d,
    plausible=["the pad, pivot boss and pushrod lug (S1 shows the printed main body only)", "arm thickness",
               "all absolute sizes"],
    pins_down=["a flat pedal arm with a crank about a third of the way along and a wider curved end, printed upright "
               "two at a time (S1 photo)", "17-4PH by wire-laser DED, 16 h print, supports cut and hooking "
               "protrusions added afterwards (S1)"],
    still_guessed=["absolute size", "which end is the pivot (the crank is drawn near it)", "the hooking features"],
    min_wall=v("pad_t"), min_hole=v("rod_hole"), section_axis="y", view=(0.9, -1.3, 1.0),
    role="Brake pedal of a British Army Land Rover (Defender-family) light vehicle: the hanging lever, pivoted in the "
         "pedal box, that pushes the master cylinder's rod. Meltio printed a complete one in 17-4PH at the EDA AM "
         "Village as a spare made where it is needed rather than shipped (S1).",
    method="""
1. S1's photo shows two as-printed pedal bodies standing on the build plate: flat arms about ten mid-widths long,
   with a crank about a third of the way along and a wider curved end.
2. The arm is drawn as straight flat-bar segments (26 mm wide, widening to 34 mm, 10 mm thick) with a 22 mm crank,
   280 mm from pivot to pad (assumed).
3. The pad (70 x 50 x 6 mm) and the protrusions added after printing (a 26 mm pivot boss with a 14 mm bushing bore,
   a pushrod lug with a 10 mm pin hole) are plausible additions, not evidence.
""",
    section_suggestion="the pivot end with the boss, the pushrod lug and the crank: about 108 x 47 x 10 mm flat on T3",
    print_note="""
At about 300 x 70 x 120 mm the pedal needs about 0.16x to fit FT-1 whole. Lying flat, the arm is 10 mm thick, so a
full-size length of arm, with the crank or the pivot boss trimmed to 11 mm, fits the T3 plate. The real part was
deposited upright as beads of 17-4PH wire; an LPBF copy tests the shape, not the bead structure.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
