"""Siemens SGT-A05 aeroderivative gas turbine premixer, first AM combustion part certified for the engine (2018).
Reconstruction for issue 578 (grade D): the press release and a photo (S1 Fig. 7, no scale) are all that is public.
Drawn as a tangential-slot swirl premixer with a fuel plenum and a pilot centerbody. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Improving efficiency of micro gas turbine systems by integration of combustor and recuperator by "
           "additive manufacturing", "Int. J. Adv. Manuf. Technol. (springer)", "2023",
           "https://doi.org/10.1007/s00170-023-11396-z", "copyrighted, cited only",
           "Fig. 7 photo of the SGT-A05 AM premixer (catalog row; photo has no scale and was not scaled)"),
    Source("S2", "Siemens achieves breakthrough with 3D printed combustion component for SGT-A05 (press release)",
           "Siemens, mirrored by POWER magazine", "2018-08-08",
           "https://www.powermag.com/press-releases/siemens-achieves-breakthrough-with-3d-printed-combustion-component-for-sgt-a05/",
           "copyrighted, cited only", "first AM combustion part certified for the SGT-A05 (catalog row)"),
    Source("S3", "Edison literature search: industrial and power-generation gas turbines", "this repository, "
           "edison/gas-turbines-power/answer.md", "2026-12-17", "edison/gas-turbines-power/answer.md",
           "search summary (ours)", "summary"),
]
d = {
    "od": Dim(72.0, "est.: premixer of a 5 MW class aeroderivative can/annular DLE combustor", "+-35 %"),
    "length": Dim(115.0, "est.", "+-35 %"),
    "bore": Dim(36.0, "plausible: mixing-tube bore", "+-12"),
    "tube_wall": Dim(2.0, "plausible", "+-0.8"),
    "slots": Dim(12, "plausible: tangential air slots", "+-4", unit="count"),
    "slot_w": Dim(4.0, "plausible", "+-1.5"),
    "swirler_h": Dim(20.0, "plausible", "+-6"),
    "fuel_hole": Dim(1.0, "plausible: fuel holes into the slots", "unknown"),
    "centerbody": Dim(14.0, "plausible: pilot centerbody OD", "+-5"),
    "pilot_bore": Dim(4.0, "plausible", "unknown"),
}
OD, L = d["od"].value, d["length"].value
R, rb = OD / 2, d["bore"].value / 2
tw, N = d["tube_wall"].value, int(d["slots"].value)
sw, sh = d["slot_w"].value, d["swirler_h"].value
fh, cb = d["fuel_hole"].value, d["centerbody"].value / 2
z0, z1 = 8.0, 8.0 + sh          # swirler ring zone
zp1 = z1 + 10.0                 # plenum top


def ring(r1, r2, a, b):
    return cq.Workplane("XY").workplane(offset=a).circle(r2).circle(r1).extrude(b - a)


body = cq.Workplane("XY").circle(R).extrude(z0)                       # back plate
body = body.union(ring(rb, R, z0, z1))                                # swirler ring
body = body.union(ring(rb + 8.0 - 8.0, rb + tw, z1 - 0.5, L))         # mixing tube
body = body.union(ring(rb + tw - 0.5, R, z1 - 0.5, zp1))               # fuel plenum body
body = body.union(cq.Workplane("XY").circle(cb).extrude(L - 20.0))     # centerbody
tools = []
tools.append(cq.Workplane("XY").workplane(offset=-1).circle(d["pilot_bore"].value / 2).extrude(L - 22.0).val())
for k in range(8):                                                    # pilot radial holes at the nose
    c = cq.Solid.makeCylinder(0.8 / 2, cb + 1.0, cq.Vector(0, 0, L - 28.0), cq.Vector(1, 0, 0))
    tools.append(c.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 45.0 * k + 22.5))
# tangential slots: from the outside, offset so the slot is tangent to a circle of radius rs
rs = cb + 2.0
for k in range(N):
    a = 360.0 * k / N + 15.0
    sl = cq.Solid.makeBox(R + 4.0, sw, sh, cq.Vector(0, rs - sw / 2 + 0.0, z0))
    tools.append(sl.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a))
# plenum: annular gallery with a feed port; fuel holes down from it into each slot
tools.append(ring(rb + tw + 1.5, R - 3.0, z1 + 1.0, zp1 - 2.0).val())
for k in range(N):
    a = math.radians(360.0 * k / N + 15.0)
    # point on the slot centerline at radius r_m
    rm = (rb + R) / 2 + 2.0
    # slot centerline y = rs; x = sqrt(rm^2 - rs^2) in the slot frame
    x = math.sqrt(rm * rm - rs * rs)
    px, py = x * math.cos(a) - rs * math.sin(a), x * math.sin(a) + rs * math.cos(a)
    tools.append(cq.Solid.makeCylinder(fh / 2, 6.0, cq.Vector(px, py, z1 - 3.0)))
tools.append(cq.Solid.makeCylinder(4.0, 16.0, cq.Vector(R + 8.0, 0, z1 + 4.0), cq.Vector(-1, 0, 0)))
body = body.union(cq.Workplane().add(cq.Solid.makeCylinder(7.0, 12.0, cq.Vector(R - 4.0, 0, z1 + 4.0), cq.Vector(1, 0, 0))))
for t in tools:
    body = body.cut(cq.Workplane().add(t))

part = Part(
    slug="siemens-sgt-a05-am-premixer",
    name="Siemens SGT-A05 aeroderivative gas turbine premixer, made by AM",
    catalog_id="siemens-sgt-a05-am-premixer",
    material="Ni-based (alloy not stated)",
    process="LPBF",
    grade="D",
    grade_reason="Siemens states only that the premixer is the first AM combustion part certified for the SGT-A05 "
                 "(S2) and a photo without scale exists (S1); no dimension is public.",
    sources=S,
    dims=d,
    plausible=["72 mm OD, 115 mm long", "12 tangential slots of 4 mm, 20 mm tall, fed by 1 mm holes from an annular "
               "plenum", "pilot centerbody with a 4 mm bore and 8 nose holes", "alloy (not named in the sources)"],
    pins_down=["premixer of the SGT-A05 dry-low-emission combustor, made by metal AM (S1, S2)",
               "first AM combustion component certified for the SGT-A05 (S2)"],
    still_guessed=["all dimensions", "internal layout", "alloy"],
    min_wall=tw, min_hole=0.8, section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.5),
    role="Premixer of the dry-low-emission combustor of Siemens' SGT-A05 (aeroderivative, power generation and "
         "mechanical drive): fuel is injected into swirling air in a short mixing tube ahead of the flame. Siemens "
         "made the premixer by AM and called it the first AM combustion part certified for the engine (S2).",
    method="""
1. S2 and S1 give only the function and the AM process, plus a photo without scale; no dimension is public.
2. A swirl premixer is drawn at a plausible 72 mm x 115 mm: 12 tangential slots, an annular fuel plenum with
   1 mm holes into the slots, a mixing tube and a pilot centerbody.
""",
    section_suggestion="an 11 mm slice through the slots (z 8-19, 72 mm OD) at full size on the T3 plate",
    print_note="""
At 72 x 115 mm it does not fit as one piece; the full-size 11 mm slice through the swirler slots fits the T3 plate.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.25)
