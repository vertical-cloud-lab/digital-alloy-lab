"""Telkom 3S TMTC (telemetry and telecommand) antenna support (Thales Alenia Space, printed in AlSi7Mg0.6 by LISI
Aerospace Additive Manufacturing; in orbit since February 2017). Reconstruction for issue 430, grade D: drawn from
the one small published photo (EUCASS 2019 paper, Fig. 1): a slanted flat interface frame (a rounded opening for the
antenna at one end, a triangulated frame at the other) on organic legs to three bolted feet. No dimension is
published; the size is an estimate.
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
    Source("S1", "Additive manufacturing of Scalmalloy satellite parts (EUCASS 2019, DOI 10.13009/EUCASS2019-677)",
           "CNES, Thales Alenia Space France, LISI Aerospace Additive Manufacturing", "2019",
           "https://www.eucass.eu/doi/EUCASS2019-0677.pdf", "copyrighted (authors), cited only (photo kept in the "
           "private cache)",
           "Fig. 1: photo of the Telkom 3S TMTC support (in orbit since February 2017) among TAS aluminum LBM "
           "flight parts; AlSi7Mg0.6 is the alloy of these parts (Sec. 2-4)"),
]
PX = 2.4  # mm per px in S1's 153 px photo, from the assumed 280 mm frame length (117 px); +-40 %
d = {
    "frame_len": Dim(280.0, "est.: assumed; a TMTC antenna support of the Koreasat kind is a few hundred mm", "+-40 %",
                     note="sets the scale for everything read off the photo (117 px)"),
    "frame_w": Dim(round(48 * PX), "S1 photo, frame depth about 0.4 x its length (foreshortened, est.)", "+-40 %"),
    "frame_t": Dim(5.0, "est.: flat machined frame", "+-2 mm"),
    "rim": Dim(12.0, "S1 photo, frame rim about 4-5 px", "+-4 mm"),
    "opening": Dim(round(30 * PX), "S1 photo, rounded opening about 30 px long at one end", "+-40 %"),
    "height": Dim(round(62 * PX), "S1 photo, frame to the lowest foot about 62 px", "+-40 %"),
    "slant": Dim(10.0, "S1 photo, the frame rises toward the triangulated end", "+-6 deg", unit="deg"),
    "leg_r": Dim(5.0, "S1 photo, legs about 4 px wide", "+-2 mm"),
    "foot_r": Dim(11.0, "est.: round foot pads", "+-4 mm"),
    "foot_t": Dim(6.0, "est.", "+-2 mm"),
    "hole": Dim(5.5, "est.: M5 clearance in feet and frame", "+-1 mm"),
}
V = cq.Vector
L, W, t, rim = d["frame_len"].value, d["frame_w"].value, d["frame_t"].value, d["rim"].value
H, sl, rl = d["height"].value, d["slant"].value, d["leg_r"].value


def strut(p0, p1, ra, rb_=None):
    v = V(*p1) - V(*p0)
    if rb_ is None or abs(rb_ - ra) < 1e-6:
        return cq.Solid.makeCylinder(ra, v.Length, V(*p0), v.normalized())
    return cq.Solid.makeCone(ra, rb_, v.Length, V(*p0), v.normalized())


def ball(p, r):
    return cq.Solid.makeSphere(r, V(*p), angleDegrees1=-90, angleDegrees2=90)


# flat frame in its own plane: rounded opening at -X, two triangular windows at +X, four M5 holes
op = d["opening"].value
frame = cq.Workplane("XY").rect(L, W).extrude(t)
frame = frame.cut(cq.Workplane("XY").center(-L / 2 + rim + op / 2, 0).ellipse(op / 2, W / 2 - rim).extrude(t))
xa, xb = -L / 2 + 2 * rim + op, L / 2 - rim
xm = (xa + xb) / 2
for tri in ([(xa, -W / 2 + rim), (xm - rim / 2, -W / 2 + rim), (xa + (xm - xa) / 2, W / 2 - rim)],
            [(xm + rim / 2, -W / 2 + rim), (xb, -W / 2 + rim), (xm + (xb - xm) / 2 + rim / 2, W / 2 - rim)],
            [(xa + (xm - xa) / 2 + rim, W / 2 - rim), (xm, -W / 2 + 2 * rim), (xm + (xb - xm) / 2 - rim / 2, W / 2 - rim)]):
    frame = frame.cut(cq.Workplane("XY").polyline(tri).close().extrude(t))
frame = frame.cut(cq.Workplane("XY").pushPoints([(-L / 2 + rim / 2 + 1, 0), (L / 2 - rim / 2 - 1, -W / 2 + rim / 2 + 1),
                                                  (L / 2 - rim / 2 - 1, W / 2 - rim / 2 - 1), (xm, W / 2 - rim / 2)])
                  .circle(d["hole"].value / 2).extrude(t))
frame = frame.translate((0, 0, -t)).rotate((0, 0, 0), (0, 1, 0), -sl).translate((0, 0, H))


def on_frame(x, y):
    """frame-local point 1 mm under the frame -> global (frame rotated by -slant about Y, raised by H)"""
    a, z = math.radians(-sl), -t - 1.0
    return (x * math.cos(a) + z * math.sin(a), y, H - x * math.sin(a) + z * math.cos(a))


# feet: one under the opening end, a large one under the middle, one at the back of the triangulated end
F = [(-L / 2 + 30.0, 0.0, d["foot_t"].value), (0.10 * L, -W * 0.15, d["foot_t"].value),
     (0.38 * L, W * 0.35, d["foot_t"].value)]
feet = (cq.Workplane("XY").pushPoints([(p[0], p[1]) for p in F]).circle(d["foot_r"].value).extrude(d["foot_t"].value)
        .faces(">Z").workplane().pushPoints([(p[0], p[1]) for p in F]).hole(d["hole"].value))
r2 = rim / 2  # nodes on the rim's center line, clear of the window edges
N = {"a": on_frame(-L / 2 + r2, -W / 2 + r2), "b": on_frame(-L / 2 + r2, W / 2 - r2),
     "c": on_frame(xa - r2, -W / 2 + r2), "d": on_frame(xa - r2, W / 2 - r2), "e": on_frame(xm, -W / 2 + r2),
     "f": on_frame(xb + r2 - 14.0, -W / 2 + r2), "g": on_frame(xb + r2 - 14.0, W / 2 - r2), "h": on_frame(xm - 14.0, W / 2 - r2)}
legs = [(0, "a"), (0, "b"), (0, "c"), (1, "c"), (1, "e"), (1, "d"), (1, "f"), (2, "g"), (2, "h"), (2, "e"), (1, "h")]
solids = [frame.val(), feet.val()]
for i, k in legs:
    solids += [strut(F[i], N[k], rl + 1.0, rl - 0.5), ball(N[k], rl)]
body = solids[0].fuse(*solids[1:]).clean()
sols = body.Solids()
body = max(sols, key=lambda s_: s_.Volume()) if len(sols) > 1 else sols[0]

part = Part(
    slug="lisi-tas-telkom-3s-tmtc-support",
    name="Telkom 3S TMTC antenna support (Thales Alenia Space / LISI Aerospace AM, LPBF AlSi7Mg0.6, 2017): shape "
         "from one photo, size estimated",
    catalog_id="lisi-tas-telkom-3s-tmtc-support",
    material="F357",
    process="LPBF (LISI Aerospace Additive Manufacturing)",
    grade="D",
    grade_reason="topology from the single small published photo (S1 Fig. 1, about 150 px wide); no dimension is "
                 "published, so the 280 mm frame length that scales everything is an estimate (+-40 %).",
    sources=S,
    dims=d,
    plausible=["absolute size (280 mm frame length assumed)", "the triangulated windows and hole positions in the "
               "frame", "three feet and the leg layout (the photo hides the back)"],
    pins_down=["a slanted flat interface frame with a rounded opening at one end and a triangulated frame at the "
               "other, on organic legs to small round feet (S1 Fig. 1)", "AlSi7Mg0.6, LISI AM for TAS, in orbit since "
               "February 2017 (S1)"],
    still_guessed=["all dimensions", "what mounts on the frame (a TMTC antenna is implied by the name)"],
    min_wall=t, min_hole=d["hole"].value,
    section_axis="y", section_at=0.0, view=(1.0, -1.4, 0.8),
    role="Support for the telemetry and telecommand (TMTC) antenna of Telkom 3S, an Indonesian geostationary telecom "
         "satellite built by Thales Alenia Space (Spacebus 4000B2, launched February 2017). It is one of the "
         "aluminum laser-beam-melted secondary structures that LISI Aerospace AM printed for TAS (S1).",
    method="""
1. S1's Fig. 1 has a small photo (153 x 113 px) of the support: a flat frame, slanted, with a rounded opening at one
   end and a triangulated frame at the other, on organic legs that gather to small round feet.
2. No dimension is published. The frame length is assumed to be 280 mm (similar TAS antenna supports are a few
   hundred mm), giving 2.4 mm/px; frame depth, opening, height and leg sizes are read off the photo at that scale.
3. Treat the absolute size as unknown (+-40 %); the topology is the useful part.
""",
    section_suggestion="the frame's opening end with one hole and two leg roots (about 100 x 50 x 11 mm, or a 60 x 45 "
                       "mm piece) on the T3 plate",
    print_note="""
At an estimated 0.28 m the support does not fit FT-1. A full-size piece of the flat frame (rim, a hole and two leg
roots) fits the T3 plate in an 11 mm slice. AlSi7Mg0.6 is close to FT-1's AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body), HERE, tol=0.06, angtol=0.25)
