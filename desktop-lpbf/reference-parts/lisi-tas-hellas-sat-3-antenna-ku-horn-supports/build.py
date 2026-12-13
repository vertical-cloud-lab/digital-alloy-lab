"""Hellas Sat 3 / Inmarsat S EAN antenna and Ku-horn support (Thales Alenia Space, printed in AlSi7Mg0.6 by LISI
Aerospace Additive Manufacturing; in orbit since June 2017). Reconstruction for issue 430, grade D: drawn from the one
small published photo (EUCASS 2019 paper, Fig. 1) of the support installed on the satellite: a cantilevered truss
from four feet on the spacecraft wall to two stacked horn interface rings. No dimension is published; sizes are
estimates.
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
           "Fig. 1: photo of the Hellas Sat 3 / Inmarsat S EAN antenna support and Ku horn support installed (two "
           "covered horns on a truss to the spacecraft wall), in orbit since June 2017; AlSi7Mg0.6"),
    Source("S2", "'Addictive' manufacturing (Thales Alenia Space feature)", "Thales Alenia Space", "2018-01-15",
           "https://www.thalesaleniaspace.com/en/news/addictive-manufacturing", "copyrighted, cited only",
           "Koreasat 5A and 7 carried the largest printed parts made in Europe at the time; 'the record was broken by "
           "the RF (radio-frequency) horn and antenna bracket for the Hellas Sat 3/Inmarsat S EAN satellite launched in "
           "June 2017'"),
]
d = {
    "horn_pitch": Dim(200.0, "est.: S1 photo, the two covered horns stacked about one cover diameter apart; overall size "
                             "set so the support is larger than the 447 mm Koreasat support whose size record it broke "
                             "(S2)", "+-40 %"),
    "ring_od": Dim(120.0, "est.: horn interface ring", "+-30 %"),
    "ring_id": Dim(92.0, "est.", "+-30 %"),
    "ring_t": Dim(9.0, "est.", "+-3 mm"),
    "ring_holes": Dim(8, "est.: eight M4 holes per ring", "unknown", unit="count"),
    "reach": Dim(450.0, "est.: S1 photo, the truss runs about 2.2 horn pitches from the horns to the wall", "+-40 %"),
    "base_w": Dim(260.0, "est.: foot spacing across on the wall", "+-40 %"),
    "base_h": Dim(420.0, "est.: foot spacing along the wall; with the feet the support is about 470 mm tall, larger "
                         "than the 447 x 204.5 x 391 mm Koreasat support (S2: the Hellas Sat 3 part broke its record)",
                  "+-40 %"),
    "foot_w": Dim(24.0, "est.: foot pads", "+-8 mm"),
    "foot_l": Dim(50.0, "est.: foot pads with two bolts each", "+-10 mm"),
    "foot_t": Dim(7.0, "est.", "+-3 mm"),
    "foot_pitch": Dim(32.0, "est.: bolt pitch in each foot", "+-8 mm"),
    "hole": Dim(5.5, "est.: M5 clearance in the feet", "+-1 mm"),
    "ring_hole": Dim(4.5, "est.: M4 clearance in the rings", "+-1 mm"),
    "strut_r": Dim(4.5, "S1 photo: struts slender relative to the horns (est.)", "+-2 mm"),
}
V = cq.Vector
P, ro, ri, rt = d["horn_pitch"].value, d["ring_od"].value, d["ring_id"].value, d["ring_t"].value
R, bw, bh, ft, rs = d["reach"].value, d["base_w"].value, d["base_h"].value, d["foot_t"].value, d["strut_r"].value
rb = rs + 1.5  # node balls


def strut(p0, p1, ra):
    v = V(*p1) - V(*p0)
    return cq.Solid.makeCylinder(ra, v.Length, V(*p0), v.normalized())


def ball(p, r):
    return cq.Solid.makeSphere(r, V(*p), angleDegrees1=-90, angleDegrees2=90)


def closest(p1, q1, p2, q2):
    """Closest points of two segments (Ericson); returns distance and the midpoint between them."""
    sub = lambda u, w: [u[i] - w[i] for i in range(3)]
    dot = lambda u, w: sum(u[i] * w[i] for i in range(3))
    d1, d2, r = sub(q1, p1), sub(q2, p2), sub(p1, p2)
    a, e, f, c, bb = dot(d1, d1), dot(d2, d2), dot(d2, r), dot(d1, r), dot(d1, d2)
    den = a * e - bb * bb
    s_ = min(max((bb * f - c * e) / den, 0.0), 1.0) if den > 1e-9 else 0.0
    t_ = (bb * s_ + f) / e
    if t_ < 0:
        t_, s_ = 0.0, min(max(-c / a, 0.0), 1.0)
    elif t_ > 1:
        t_, s_ = 1.0, min(max((bb - c) / a, 0.0), 1.0)
    c1 = [p1[i] + d1[i] * s_ for i in range(3)]
    c2 = [p2[i] + d2[i] * t_ for i in range(3)]
    return math.dist(c1, c2), tuple((c1[i] + c2[i]) / 2 for i in range(3))


solids = []
nodes = {}
rn = ro / 2 + 2.0  # strut nodes just outside the ring, clear of the bolt circle
for k, zc in (("up", P / 2), ("lo", -P / 2)):
    # horn ring in the YZ plane, front face at X = 0 facing the horn (-X); bolt holes between the strut nodes
    ring = (cq.Workplane("YZ").circle(ro / 2).circle(ri / 2).extrude(rt)
            .faces(">X").workplane().polarArray((ro + ri) / 4, 22.5, 360, int(d["ring_holes"].value))
            .hole(d["ring_hole"].value))
    solids.append(ring.translate((0, 0, zc)).val())
    nodes[k] = [(rt - 0.5, rn * math.cos(math.radians(t)), zc + rn * math.sin(math.radians(t)))
                for t in (0, 90, 180, 270)]
# feet on the spacecraft wall (plane X = R); bolt holes are cut after the fuse
F = [(R, sy * bw / 2, sz * bh / 2) for sy in (-1, 1) for sz in (-1, 1)]
for p in F:
    solids.append(cq.Workplane("YZ").rect(d["foot_w"].value, d["foot_l"].value).extrude(ft)
                  .translate((R - ft, p[1], p[2])).val())
Fn = [(R - ft - 2.0, p[1], p[2]) for p in F]
up, lo = nodes["up"], nodes["lo"]
mid = [tuple((up[0][i] + Fn[1][i]) / 2 for i in range(3)), tuple((lo[0][i] + Fn[2][i]) / 2 for i in range(3))]
links = [(up[1], Fn[3]), (up[3], Fn[1]), (up[2], Fn[3]), (up[0], Fn[1]), (up[0], Fn[3]),
         (lo[1], Fn[2]), (lo[3], Fn[0]), (lo[0], Fn[0]), (lo[0], Fn[2]), (lo[2], Fn[2]),
         (up[3], lo[1]), (up[2], Fn[0]), (lo[2], Fn[1]),
         (mid[0], mid[1]), (mid[0], Fn[2]), (mid[1], Fn[1])]
for a_, b_ in links:
    solids.append(strut(a_, b_, rs))
allnodes = up + lo + Fn + mid
for p in allnodes:
    solids.append(ball(p, rb))
# a ball wherever two struts cross or touch away from a node (avoids tangent cylinder contacts)
extra = []
for i in range(len(links)):
    for j in range(i + 1, len(links)):
        if set(links[i]) & set(links[j]):
            continue
        dist, c = closest(*links[i], *links[j])
        if dist < 2 * rs + 0.5 and min(math.dist(c, q) for q in allnodes + extra) > 1.0:
            extra.append(c)
            solids.append(ball(c, rb + dist / 2))
body = solids[0].fuse(*solids[1:]).clean()
cuts = [cq.Solid.makeCylinder(d["hole"].value / 2, ft + 2, V(R - ft - 1, p[1], p[2] + sz * d["foot_pitch"].value / 2),
                              V(1, 0, 0)) for p in F for sz in (-1, 1)]
body = body.cut(*cuts).clean()
sols = body.Solids()
body = max(sols, key=lambda s_: s_.Volume()) if len(sols) > 1 else sols[0]
print("crossing balls:", len(extra))

part = Part(
    slug="lisi-tas-hellas-sat-3-antenna-ku-horn-supports",
    name="Hellas Sat 3 / Inmarsat S EAN antenna and Ku-horn support (Thales Alenia Space / LISI Aerospace AM, LPBF "
         "AlSi7Mg0.6, 2017): shape from one photo, size estimated",
    catalog_id="lisi-tas-hellas-sat-3-antenna-ku-horn-supports",
    material="F357",
    process="LPBF (LISI Aerospace Additive Manufacturing)",
    grade="D",
    grade_reason="only a small photo of the installed support (S1 Fig. 1) is public: a cantilevered truss carrying "
                 "two covered horns; every size is an estimate (+-40 %), scaled only so the part is larger than the "
                 "Koreasat support whose size record it broke (S2).",
    sources=S,
    dims=d,
    plausible=["all sizes", "two identical horn rings (the photo shows two covered horns, one above the other)",
               "four feet on the wall and the strut pattern (harness hides most of the truss)"],
    pins_down=["a lattice support holding two horns away from the spacecraft wall (S1 Fig. 1)",
               "AlSi7Mg0.6, LISI AM for TAS, in orbit since June 2017 (S1); a size record for printed satellite parts "
               "at launch (S2)"],
    still_guessed=["everything dimensional", "horn sizes and flange patterns"],
    min_wall=rt, min_hole=d["ring_hole"].value,
    section_axis="y", section_at=0.0, view=(-1.0, -1.4, 0.7),
    role="Support that holds the Ku-band horns and an antenna off the side of Hellas Sat 3 / Inmarsat S EAN, a "
         "dual-payload geostationary satellite built by Thales Alenia Space (launched June 2017). Printed in "
         "AlSi7Mg0.6 by LISI Aerospace AM, it was among the largest printed satellite parts at its launch (S1, S2).",
    method="""
1. S1's Fig. 1 has a small photo (174 x 157 px) of the support installed: two horns under white covers, one above
   the other, carried by a lattice of slender struts that runs back to the spacecraft wall among harnesses.
2. No dimension is published. Thales says this bracket broke the size record held by the Koreasat 5A/7 TT&C
   support (447 x 204.5 x 391 mm), so the overall size is set a little above it: 200 mm horn pitch, 450 mm reach
   (about 2.2 pitches, as in the photo) and about 470 mm tall over the feet. Ring, foot and strut sizes are
   estimates; the mass is not published.
3. The truss is drawn as struts from four nodes on each horn ring to four two-bolt feet on the wall, with cross
   members and a ball wherever struts cross.
""",
    section_suggestion="one horn interface ring with its strut roots (about 140 x 140 x 16 mm; at 0.33x on the T3 "
                       "plate, or a 60 deg ring sector full size)",
    print_note="""
At an estimated 0.45 m reach the support does not fit FT-1. A full-size ring sector with two holes and a strut root
fits the T3 plate. AlSi7Mg0.6 is close to FT-1's AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body), HERE, tol=0.08, angtol=0.3)
