"""Huisman / RAMLAB hollow four-prong WAAM crane hook, SWL 325 t (consortium announced 2018 with DNV GL, BV and ABS).
Grade C: over 1 x 1 m and almost 1,000 kg are stated; the hub, the four prongs and their hollow kidney-shaped section
follow RAMLAB's render and prong-section photo in S1, scaled to the stated envelope. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Huisman and RAMLAB Initiate Consortium To Produce World's Heaviest 3D Printed Steel Crane Hook", "JPT / SPE", "2018-06-10",
           "https://jpt.spe.org/huisman-and-ramlab-initiate-consortium-produce-worlds-heaviest-3d-printed-steel-crane-hook",
           "copyrighted, cited only",
           "render 'ogf-2018-ramlab-hero' (four-prong hollow hook in Autodesk PowerMill, source RAMLAB): hub and prong layout; photo "
           "'ogf-2018june-ramlab-xsect-prong': a printed hollow prong section (kidney-shaped shell); over 1 x 1 m"),
    Source("S2", "Class societies join 3D printed hook development", "Offshore magazine", "2018-06-12",
           "https://www.offshore-mag.com/business-briefs/article/16803212/class-societies-join-3d-printed-hook-development",
           "copyrighted, cited only", "SWL 325 t; over 1 x 1 m; almost 1,000 kg; DNV GL, Bureau Veritas, ABS"),
    Source("S3", "Maritime applications of additive manufacturing (review)", "Lampros & Zervaki, Metals (MDPI)", "2026",
           "https://doi.org/10.3390/met16020192", "CC BY 4.0", "via Edison's geometry query: four prongs, about 1 m span, about 1 t, hollow shell with internal voids"),
    Source("S4", "Possible applications of additive manufacturing technologies in shipbuilding: a review", "Ziółkowski & Dyl, Machines (MDPI)", "2020",
           "https://doi.org/10.3390/machines8040084", "CC BY 4.0", "via Edison's geometry query: in-process photo of a hollow prong section on a build plate"),
]
RHO = 7.85e-6
d = {
    "span": Dim(1050.0, "S1/S2 (stated: over 1 x 1 m outer dimensions), read as the prong-to-prong span", "+-5 %"),
    "height": Dim(1000.0, "S1/S2 (stated: over 1 x 1 m)", "+-10 %"),
    "mass": Dim(1000.0, "S2 (stated: almost 1,000 kg)", "+-10 %", unit="kg", note="check value: compare part.yaml's mass"),
    "collar_w": Dim(380.0, "S1 render: octagonal collar about 175 px of the 450 px span", "+-40 mm"),
    "collar_h": Dim(120.0, "S1 render", "+-40 mm"),
    "collar_bore": Dim(250.0, "S1 render: bore about two thirds of the collar", "+-40 mm"),
    "column_top": Dim(250.0, "S1 render: column under the collar about 0.65 of its width", "+-40 mm"),
    "column_bot": Dim(150.0, "S1 render: column tapers toward the bottom stub", "+-40 mm"),
    "stub_d": Dim(80.0, "S1 render: small round stub under the column", "+-20 mm"),
    "prong_base": Dim(300.0, "S1 render: prongs about 0.29 of the span thick at their base", "+-50 mm"),
    "prong_tip": Dim(140.0, "S1 render: tips about half the base", "+-40 mm"),
    "wall": Dim(0.17, "S1 section photo: shell wall about 95 px of a 520 px section on each side", "+-0.04", unit="x section"),
}
v = lambda k: float(d[k].value)
R, H = v("span") / 2, v("height")


def octagon(w):
    return w / math.cos(math.pi / 8)


z_col_top = H * 0.78
hub = (cq.Workplane("XY").workplane(offset=H * 0.06).polygon(8, octagon(v("column_bot")))
       .workplane(offset=z_col_top - v("collar_h") - H * 0.06).polygon(8, octagon(v("column_top"))).loft())
collar = (cq.Workplane("XY").workplane(offset=z_col_top - v("collar_h")).polygon(8, octagon(v("collar_w"))).extrude(v("collar_h"))
          .edges(">Z or <Z").chamfer(12.0))
stub = cq.Workplane("XY").circle(v("stub_d") / 2).extrude(H * 0.06 + 5)
hub = hub.union(collar).union(stub)
# the bore stops 1 mm above the collar's underside: the column's top octagon is 250 mm across its flats, the same as the
# bore, so a bore cut down into the column was tangent to the eight flats and left non-manifold edges in the STL
hub = hub.cut(cq.Workplane("XY").workplane(offset=z_col_top - v("collar_h") + 1).circle(v("collar_bore") / 2).extrude(v("collar_h")))

# one prong in the XZ plane (radial +X): spline centerline from inside the column, out through the seat, up to the tip
ctrl = [(0.10 * R, 0.30 * H), (0.42 * R, 0.24 * H), (0.74 * R, 0.36 * H), (0.88 * R, 0.58 * H), (0.82 * R, 0.82 * H), (0.70 * R, H - 0.07 * H)]
spine = cq.Edge.makeSpline([cq.Vector(x, 0, z) for x, z in ctrl])


def sections(scale, u0, u1, n=12):
    wires = []
    for k in range(n):
        u = u0 + (u1 - u0) * k / (n - 1)
        p = spine.positionAt(u)
        t = spine.tangentAt(u).normalized()
        radial = cq.Vector(-t.z, 0, t.x)
        f = max(0.0, (u - 0.25) / 0.75)
        a = (v("prong_base") + (v("prong_tip") - v("prong_base")) * f) / 2 * scale
        b = a * (0.92 - 0.12 * f)
        wires.append(cq.Wire.makeEllipse(a, b, p, t, radial))
    return wires


outer = cq.Solid.makeLoft(sections(1.0, 0.0, 1.0), False)
inner = cq.Solid.makeLoft(sections(1.0 - 2 * v("wall"), 0.12, 0.93), False)
prong = cq.Workplane("XY").add(outer).cut(cq.Workplane("XY").add(inner))
if not prong.solids().vals():
    prong = cq.Workplane("XY").add(outer)
parts = [hub.val()]
for i in range(4):
    parts.append(prong.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 45.0 + 90.0 * i))
s = cq.Workplane("XY").add(parts[0])
ok = True
for p_ in parts[1:]:
    try:
        nxt = s.union(cq.Workplane("XY").add(p_))
        if not nxt.solids().vals() or not nxt.val().isValid():
            ok = False
            break
        s = nxt
    except Exception:
        ok = False
        break
SHAPE = s if ok else cq.Workplane("XY").add(cq.Compound.makeCompound(parts))
FUSED = ok

part = Part(
    slug="huisman-ramlab-325t-hollow-waam-crane-hook", sources=S, dims=d,
    name="Huisman / RAMLAB hollow four-prong WAAM crane hook, SWL 325 t (2018 consortium with DNV GL, BV and ABS)",
    catalog_id="huisman-ramlab-325t-hollow-waam-crane-hook",
    material="HSLA steel",
    process="WAAM (wire-arc DED) at RAMLAB, voestalpine Böhler Welding wire, Autodesk PowerMill toolpaths",
    grade="C",
    grade_reason="span, height and mass stated (over 1 x 1 m, almost 1,000 kg; S1, S2); hub and prong layout and the "
                 "hollow section scaled from RAMLAB's render and section photo (S1).",
    plausible=["prongs as hollow elliptical lofts along a spline (the real section is kidney-shaped)",
               "sealed internal voids (no vent holes drawn)", "octagonal hub column and collar sizes"],
    pins_down=["four prongs around a central hub with a collar on top, tips rising above the collar (S1 render)",
               "hollow prongs: a printed shell with a void, wall about 17 % of the section each side (S1 section photo)",
               "SWL 325 t, over 1 x 1 m, almost 1,000 kg, DNV GL, BV and ABS in the consortium (S2)"],
    still_guessed=["prong centerline, section size and taper", "hub dimensions and shank connection",
                   "whether the hook was completed and certified (no report found)"],
    min_wall=25.0, min_hole=80.0,
    section_axis="y", section_at=0.0, view=(1.0, -0.7, 0.6),
    role="Four-prong (quad) offshore crane hook for heavy lifts; designed hollow so WAAM saves material and time. "
         "Announced in 2018 by a Huisman / RAMLAB consortium; completion not confirmed in the sources found.",
    method="RAMLAB's render in S1 (524 x 433 px) shows a hub (octagonal collar with a bore on a tapering column and a "
           "small stub below) and four prongs at 90 deg that leave the column low, bulge outward and rise to tips above "
           "the collar. With the stated span of over 1 m set to 1,050 mm across the prongs (450 px), the collar is about "
           "380 mm across and the prongs about 300 mm thick at the base, tapering to about 140 mm. The section photo shows "
           "a kidney-shaped shell whose wall is about 17 % of the section width on each side. Each prong is lofted from "
           "12 ellipses along a spline and hollowed by a smaller loft that stops short of both ends (a sealed void); the "
           "four prongs are fused to the hub (or kept as a compound if OCC's fuse fails; see notes).",
    section_suggestion="a full-size 11 mm slab of one hollow prong section (about 300 x 280 mm) exceeds T3; print the whole hook at 0.04x, or a 0.15x prong section slab",
    notes=("Fused into one solid." if FUSED else "OCC could not fuse the lofted prongs to the hub; the model is a compound of "
           "five overlapping solids, so its volume (and mass in part.yaml) counts the overlaps twice.")
          + " Edison's geometry query (reference-parts/maritime/edison/part-geometry-details) adds the two MDPI reviews (S3, S4).",
    print_note="At full size a 1 t WAAM part. On FT-1 print the whole hook at about 0.04x on D40 or T3 (about 42 mm across), "
               "where the hollow prongs close up, or a 0.15x slab through one prong (about 45 x 42 mm, 11 mm tall) that keeps "
               "the shell and void visible.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.2)
