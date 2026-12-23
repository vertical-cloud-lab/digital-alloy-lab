"""Bangabandhu-1 'shimplate' (Thales Alenia Space, printed in AlSi7Mg0.6 by LISI Aerospace Additive Manufacturing; in
orbit since 2017). Reconstruction for issue 430, grade D: drawn from the one small published photo (EUCASS 2019 paper,
Fig. 1, about 140 x 120 px): a truss 'table' with a sloped strut frame on top, a middle strut frame, posts and
diagonals down to four teardrop feet with one bolt hole each. No dimension is published; the scale comes from
reading the foot holes as M5 clearance holes.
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
           "Fig. 1 (right): photo of the Bangabandhu shimplate, in orbit since 2017, among Thales Alenia Space "
           "aluminum LBM flight models (AlSi7Mg0.6)"),
]
PX = 0.8  # mm per photo pixel: foot holes about 7 px across read as 5.5 mm M5 clearance (est.)
d = {
    "px": Dim(PX, "S1 Fig. 1 photo: the foot holes (about 7 px) read as M5 clearance, 5.5 mm (est.)", "+-30 %",
              unit="mm/px"),
    "post_x": Dim(96.0, "S1 photo: about 120 px between the outer posts, x 0.8 mm/px", "+-30 %"),
    "post_y": Dim(64.0, "est.: depth, about 2/3 of the length as foreshortened in the photo", "+-40 %"),
    "mid_z": Dim(45.0, "S1 photo: middle frame about 55 px above the feet (est.)", "+-30 %"),
    "top_z": Dim(80.0, "S1 photo: top frame about 100 px above the feet (est.)", "+-30 %"),
    "top_len": Dim(68.0, "S1 photo: top chord about 2/3 of the middle chord; the far end slopes down (est.)", "+-30 %"),
    "post_r": Dim(2.5, "S1 photo: posts about 6 px wide (est.)", "+-1 mm"),
    "strut_r": Dim(1.8, "S1 photo: struts about 4-5 px wide (est.)", "+-0.8 mm"),
    "foot_r": Dim(6.0, "S1 photo: round end of the teardrop feet about 15 px wide (est.)", "+-2 mm"),
    "foot_t": Dim(3.0, "est.", "+-1 mm"),
    "foot_off": Dim(10.0, "S1 photo: hole set out from the post root on a tapering tongue (est.)", "+-4 mm"),
    "hole": Dim(5.5, "est.: M5 clearance (this sets the scale)", "+-1 mm"),
    "boss_r": Dim(5.5, "est.: round interface bosses at the top corners (the photo shows round nodes there)", "+-2 mm"),
    "boss_h": Dim(6.0, "est.", "+-2 mm"),
    "tap": Dim(3.3, "est.: M4 tap drill in each top boss, 5 mm deep", "+-0.5 mm"),
}
V = cq.Vector
X, Y, ZM, ZT, LT = (d["post_x"].value / 2, d["post_y"].value / 2, d["mid_z"].value, d["top_z"].value,
                    d["top_len"].value)
rp, rs, rf, tf, off = d["post_r"].value, d["strut_r"].value, d["foot_r"].value, d["foot_t"].value, d["foot_off"].value
br, bh = d["boss_r"].value, d["boss_h"].value


def strut(p0, p1, ra):
    v = V(*p1) - V(*p0)
    return cq.Solid.makeCylinder(ra, v.Length, V(*p0), v.normalized())


def ball(p, r):
    return cq.Solid.makeSphere(r, V(*p), angleDegrees1=-90, angleDegrees2=90)


def teardrop(c1, r1, c2, r2, t):
    """Flat pad: hull of a circle r1 at c1 and a circle r2 at c2 (XY), from z = 0 to t."""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    L = math.hypot(dx, dy)
    u, n = (dx / L, dy / L), (-dy / L, dx / L)
    sp = (r1 - r2) / L
    cp = math.sqrt(1 - sp * sp)
    m1 = (-sp * u[0] + cp * n[0], -sp * u[1] + cp * n[1])
    m2 = (-sp * u[0] - cp * n[0], -sp * u[1] - cp * n[1])
    pt = lambda c, r, m: (c[0] + r * m[0], c[1] + r * m[1])
    w = (cq.Workplane("XY").moveTo(*pt(c1, r1, m1)).lineTo(*pt(c2, r2, m1))
         .threePointArc((c2[0] + r2 * u[0], c2[1] + r2 * u[1]), pt(c2, r2, m2))
         .lineTo(*pt(c1, r1, m2)).threePointArc((c1[0] - r1 * u[0], c1[1] - r1 * u[1]), pt(c1, r1, m1))
         .close().extrude(t))
    return w.val()


def closest(p1, q1, p2, q2):
    """Closest points of two segments (Ericson); returns distance and the midpoint between them."""
    sub = lambda a_, b_: [a_[i] - b_[i] for i in range(3)]
    dot = lambda a_, b_: sum(a_[i] * b_[i] for i in range(3))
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


solids, holes = [], []
corners = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
Fn, M, T = {}, {}, {}
for sx, sy in corners:
    c2 = (sx * X, sy * Y)
    ux, uy = sx * X / math.hypot(X, Y), sy * Y / math.hypot(X, Y)
    c1 = (c2[0] + off * ux, c2[1] + off * uy)
    solids.append(teardrop(c1, rf, c2, 4.5, tf))
    solids.append(cq.Solid.makeCylinder(4.0, 7.0, V(c2[0], c2[1], 1.0), V(0, 0, 1)))  # post root boss
    holes.append(cq.Solid.makeCylinder(d["hole"].value / 2, tf + 2, V(c1[0], c1[1], -1), V(0, 0, 1)))
    Fn[(sx, sy)] = (c2[0], c2[1], 5.0)
    M[(sx, sy)] = (sx * X, sy * Y, ZM)
    tx = -X if sx < 0 else -X + LT
    T[(sx, sy)] = (tx, sy * Y, ZT - 1.0)
    solids.append(cq.Solid.makeCylinder(br, bh, V(tx, sy * Y, ZT - 3.0), V(0, 0, 1)))  # top interface boss
    holes.append(cq.Solid.makeCylinder(d["tap"].value / 2, 6.0, V(tx, sy * Y, ZT + bh - 3.0 - 5.0), V(0, 0, 1)))
mids = {"y-": (0, -Y, ZM), "y+": (0, Y, ZM), "x-": (-X, 0, ZM), "x+": (X, 0, ZM)}
posts = [(Fn[c], M[c]) for c in corners] + [(M[(-1, sy)], T[(-1, sy)]) for sy in (-1, 1)]
links = [(M[(-1, -1)], M[(1, -1)]), (M[(-1, 1)], M[(1, 1)]), (M[(-1, -1)], M[(-1, 1)]), (M[(1, -1)], M[(1, 1)]),
         (M[(1, -1)], T[(1, -1)]), (M[(1, 1)], T[(1, 1)]),
         (T[(-1, -1)], T[(1, -1)]), (T[(-1, 1)], T[(1, 1)]), (T[(-1, -1)], T[(-1, 1)]), (T[(1, -1)], T[(1, 1)]),
         (T[(-1, -1)], T[(1, 1)]), (T[(-1, 1)], T[(1, -1)])]
for sy, k in ((-1, "y-"), (1, "y+")):
    links += [(Fn[(-1, sy)], mids[k]), (Fn[(1, sy)], mids[k]), (T[(-1, sy)], mids[k]), (T[(1, sy)], mids[k])]
for sx, k in ((-1, "x-"), (1, "x+")):
    links += [(Fn[(sx, -1)], mids[k]), (Fn[(sx, 1)], mids[k]), (T[(sx, -1)], mids[k]), (T[(sx, 1)], mids[k])]
for a_, b_ in posts:
    solids.append(strut(a_, b_, rp))
for a_, b_ in links:
    solids.append(strut(a_, b_, rs))
for p in M.values():
    solids.append(ball(p, rp + 1.0))
for p in mids.values():
    solids.append(ball(p, rs + 1.2))
allnodes = list(Fn.values()) + list(M.values()) + list(T.values()) + list(mids.values())
extra = []
allsegs = posts + links
for i in range(len(allsegs)):
    for j in range(i + 1, len(allsegs)):
        if set(allsegs[i]) & set(allsegs[j]):
            continue
        dist, c = closest(*allsegs[i], *allsegs[j])
        if dist < 2 * rs + 0.5 and min(math.dist(c, q) for q in allnodes + extra) > 1.0:
            extra.append(c)
            solids.append(ball(c, rs + 1.2 + dist / 2))


def fuse_all(sol):
    body_ = sol[0].fuse(*sol[1:])
    if not body_.Solids():  # the one-shot fuse can fail silently here; fall back to pairwise fusing
        body_ = sol[0]
        for s_ in sol[1:]:
            body_ = body_.fuse(s_)
    cleaned = body_.clean()
    return cleaned if cleaned.Solids() else body_


body = fuse_all(solids)
for h in holes:
    body = body.cut(h)
sols = body.Solids()
body = max(sols, key=lambda s_: s_.Volume()) if len(sols) > 1 else sols[0]
print("crossing balls:", len(extra))

part = Part(
    slug="lisi-tas-bangabandhu-1-shimplate",
    name="Bangabandhu-1 shimplate (Thales Alenia Space / LISI Aerospace AM, LPBF AlSi7Mg0.6, 2017): truss shape from "
         "one photo, scale from the foot holes",
    catalog_id="lisi-tas-bangabandhu-1-shimplate",
    material="F357",
    process="LPBF (LISI Aerospace Additive Manufacturing)",
    grade="D",
    grade_reason="only one small photo (S1 Fig. 1) is public; the truss layout follows it, but the scale rests on "
                 "reading the foot holes as M5 clearance (+-30 %) and the depth and top interface are guesses.",
    sources=S,
    dims=d,
    plausible=["overall size (scale from the foot holes)", "depth (foreshortened in the photo)",
               "top interface: four bosses with M4 holes", "a fourth foot and the hidden far-side struts"],
    pins_down=["a strut-truss table: top frame sloping down at one end, middle frame, vertical posts and "
               "diagonals to teardrop feet with one hole each (S1 Fig. 1)",
               "AlSi7Mg0.6, LISI AM for TAS, in orbit on Bangabandhu-1 since 2017 (S1)"],
    still_guessed=["all dimensions (one scale reading)", "what the top frame carries and how it is attached"],
    min_wall=2 * rs, min_hole=d["tap"].value,
    section_axis="y", section_at=0.0, view=(1.3, -1.6, 0.9),
    role="'Shimplate' on Bangabandhu-1 (Thales Alenia Space, launched 2017): a small truss stand that sets a unit at "
         "the right height and angle on a spacecraft panel. Printed in AlSi7Mg0.6 by LISI Aerospace AM (S1).",
    method="""
1. S1's Fig. 1 has one photo of the part (about 140 x 120 px), seen obliquely from above.
2. The foot holes (about 7 px) are read as M5 clearance holes, giving about 0.8 mm per pixel and roughly 96 mm
   between the outer posts; heights are read off the photo at the same scale; depth is a guess.
3. The truss is drawn as struts: posts from teardrop feet to a middle frame, a top frame that runs level for about
   two thirds of the length and then slopes down to the far posts, X bracing on top, and V diagonals in each
   side. Round bosses with M4 holes stand in for the top interface.
""",
    section_suggestion="the whole part scaled to fit, or one foot with its post and diagonals full size (about 30 x 25 "
                       "x 11 mm on the T3 plate)",
    print_note="""
About 125 x 87 x 83 mm, so it does not fit FT-1 full size. Its slender struts (3.6 mm) would be under 0.5 mm at
the scale needed to fit, below what a 76 um spot prints well; a full-size foot-and-post section fits the T3 plate.
AlSi7Mg0.6 is close to FT-1's AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body), HERE, tol=0.03, angtol=0.25)
