"""Non-assembly steerable grasper printed in one piece in Ti6Al4V (TU Delft BITE group), from Lussenburg et al. 2024.
Reconstruction for digital-alloy-lab issue 580 (medical instruments). The cross-section of the mechanism (joint
diameters, rod thickness, total width and height, flexure length, lattice thickness and clearance) is stated in the
paper's text; the plan-view outline (overall length, jaws, finger rings, the meandering middle rod) is scaled from the
paper's Fig. 12b drawing using the stated 15.5 mm width. The instrument is planar: a plan outline extruded 5 mm,
with the lattice flexures drawn as 0.26 mm walls pierced by a 45 deg diamond grid.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.geometry.polygon import orient  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

# Fig. 12b (the adjusted design) was read from the open-access PDF rendered at 200 dpi: the shaft between the two
# outer rods is 63.5 px across, which the text states is 15.5 mm, so 0.244 mm/px. Lengths below are px x 0.244.
S = [
    Source("S1", "3D printer-driven design of a non-assembly titanium surgical instrument using compliant lattice "
           "flexures (Materials & Design 240, 112845)", "Lussenburg K, van Starkenburg R, Sakes A, Breedveld P "
           "(TU Delft)", "2024", "https://doi.org/10.1016/j.matdes.2024.112845", "CC BY 4.0 (cited only; no figure "
           "reproduced)",
           "sec. 4.1: joints 5 mm across, rods 1 mm thick, total width 15.5 mm, instrument 5 mm tall, jaws printed "
           "open at 30 deg, flexure 5 mm long; sec. 4.2: handle joints enlarged to 7.5 mm, meandering middle rod "
           "with lattice flexures to the outer rods, L-1 lattices, about 6 h print; sec. 3.1 and Table 2: printed "
           "lattice wall 0.26 mm, struts 0.20 mm; sec. 3.2: clearance c 0.15 mm; Table 1: DMG Mori Lasertec 30 SLM, "
           "50 um layers. Fig. 11 working principle, Fig. 12 printed prototype and adjusted design (outline scaled)"),
    Source("S2", "Supplementary video 1 of S1 (the printed instrument working)", "Lussenburg K et al., 4TU.ResearchData",
           "2024", "https://doi.org/10.4121/cd5d1e9d-7c34-45ec-b081-94db60b43477", "see repository record (cited only)",
           "motion of the grasper; not used for dimensions"),
]
d = {
    "width": Dim(15.5, "S1 sec. 4.1 (stated): 'total width of 15.5 mm' (outer faces of the outer rods)", "+-0.1 mm"),
    "height": Dim(5.0, "S1 sec. 4.1 (stated): 'The height of the entire instrument is 5 mm'", "+-0.1 mm"),
    "joint_d": Dim(5.0, "S1 sec. 4.1 (stated): grasper-side rolling joints 5 mm across", "+-0.1 mm"),
    "handle_joint_d": Dim(7.5, "S1 sec. 4.2 (stated): handle-side joints enlarged from 5 to 7.5 mm", "+-0.1 mm"),
    "rod_t": Dim(1.0, "S1 sec. 4.1 (stated): rods of 1 mm thickness", "+-0.05 mm"),
    "flex_len": Dim(5.0, "S1 sec. 4.1 (stated): flexure length 3.4 mm computed, increased to 5 mm", "+-0.1 mm"),
    "lattice_t": Dim(0.26, "S1 sec. 3.1, Table 2 (measured): printed lattice wall 0.26 mm for L-1 to L-0.25",
                     "+-0.03 mm"),
    "strut": Dim(0.20, "S1 Table 2 (measured): L-1 strut size 0.20 mm", "+-0.03 mm"),
    "cell": Dim(1.0, "S1 sec. 4.2 (stated): the adjusted design was printed 'again with lattices of L-1' (1 x 1 mm "
                     "cells of crossed 45 deg struts, sec. 2.5.1)", "exact (design)"),
    "clearance": Dim(0.15, "S1 sec. 3.2 (stated): clearance c 0.15 mm between lattice and joint body", "+-0.02 mm"),
    "jaw_open_deg": Dim(30.0, "S1 sec. 4.1 (stated): 'printed in its open position with jaws in a 30 deg angle', taken "
                              "as each jaw 30 deg off the axis (30 deg to close plus 45 deg steering gives the stated "
                              "75 deg largest jaw rotation; Fig. 12b reads 29-33 deg)", "+-3 deg", unit="deg"),
    "jaw_reach": Dim(17.6, "S1 Fig. 12b, scaled: jaw tips 72 px beyond the grasper joint centers", "+-1 mm"),
    "jaw_w_base": Dim(3.8, "S1 Fig. 12b, scaled: jaw 4.4 mm across horizontally 7 mm above the joints (x cos 30)",
                      "+-0.5 mm"),
    "jaw_w_tip": Dim(2.6, "S1 Fig. 12b, scaled: jaw 3.0-3.6 mm across horizontally near the tip", "+-0.5 mm"),
    "jaw_axis_x0": Dim(1.95, "S1 Fig. 12b, scaled: the jaw centerline meets the joint line 1.95 mm off the axis "
                             "(inside the disk, so the closed jaws meet on the axis)", "+-0.4 mm"),
    "serration_pitch": Dim(1.2, "est.: Fig. 12b shows a toothed inner jaw face; pitch not legible at the figure's "
                                "resolution", "+-0.4 mm"),
    "serration_depth": Dim(0.45, "est.: shallow teeth, about a third of the pitch", "+-0.2 mm"),
    "handle_joint_y": Dim(88.6, "S1 Fig. 12b, scaled: handle joint centers 363 px below the grasper joints", "+-3 mm"),
    "handle_w": Dim(20.5, "S1 Fig. 12b, scaled: 84 px across the outer rods at the handle joints", "+-1 mm"),
    "meander": Dim(5.0, "S1 Fig. 12b, scaled: the middle rod's straight runs sit about 5 mm off the axis, 1.2 mm "
                        "from the outer rod on that side", "+-1 mm"),
    "strip_y1": Dim(17.8, "S1 Fig. 12b, scaled: first lattice strip of the linear compliant mechanism 73 px below "
                          "the grasper joints", "+-1 mm"),
    "strip_y2": Dim(34.9, "S1 Fig. 12b, scaled (143 px)", "+-1 mm"),
    "strip_y3": Dim(50.8, "S1 Fig. 12b, scaled (208 px)", "+-1 mm"),
    "strip_y4": Dim(69.5, "S1 Fig. 12b, scaled (285 px)", "+-1 mm"),
    "ring_span": Dim(72.0, "S1 Fig. 12b, scaled: finger rings 297 px across overall", "+-3 mm"),
    "ring_w": Dim(31.7, "S1 Fig. 12b, scaled: each ring 130 px across, its inner side 4.5 mm off the axis",
                  "+-2 mm"),
    "ring_h": Dim(29.3, "S1 Fig. 12b, scaled: rings 120 px tall", "+-2 mm"),
    "ring_top_y": Dim(94.7, "S1 Fig. 12b, scaled: ring tops 388 px below the grasper joints", "+-2 mm"),
    "ring_band": Dim(4.0, "est.: ring band width read from Fig. 12b (about 16 px); not stated", "+-1 mm"),
}
v = lambda k: float(d[k].value)
H, t, c, rod = v("height"), v("lattice_t"), v("clearance"), v("rod_t")
r1, r2, Lf = v("joint_d") / 2, v("handle_joint_d") / 2, v("flex_len")
OV = 0.05  # flexure root overlaps its joint disk by 0.05 mm so the union is a real attachment, not a tangent line
QS = 24  # shapely quarter-circle segments

# x across the instrument, y along it (grasper joint centers at y = 0, jaws toward +y), z up (5 mm extrusion)
x_fi = rod / 2 + c + t / 2            # inner flexure centerline: clearance c from the 1 mm middle rod
x_c1 = x_fi + t / 2 - OV + r1         # grasper joint disk center
x_fo1 = x_c1 + r1 - OV + t / 2        # outer flexure centerline, grasper side
x_c2 = x_fi + t / 2 - OV + r2         # handle joint disk center
x_fo2 = x_c2 + r2 - OV + t / 2
x_rod = v("width") / 2 - rod / 2      # outer rods along the shaft
yh = -v("handle_joint_y")


def strip(x0, y0, x1, y1, w):
    return LineString([(x0, y0), (x1, y1)]).buffer(w / 2, cap_style=2, join_style=2)


def path(pts, w):
    return LineString(pts).buffer(w / 2, quad_segs=8, cap_style=2, join_style=1)


rigid, panels = [], []  # panels: (kind, center, start, end) of each lattice flexure
for s in (-1, 1):
    # grasper side: joint disk, jaw, flexures to the outer rod and to the middle rod
    rigid.append(Point(s * x_c1, 0).buffer(r1, quad_segs=QS))
    a = math.radians(v("jaw_open_deg"))
    ux, uy = s * math.sin(a), math.cos(a)  # jaw axis, opening outward
    L_jaw = (v("jaw_reach") - v("jaw_w_tip") / 2) / uy
    x0 = s * v("jaw_axis_x0")
    wb, wt = v("jaw_w_base"), v("jaw_w_tip")
    # the jaw as a trapezoid with a round tip; perp points away from the axis
    base_c = (x0, 0.0)
    tip_c = (x0 + ux * L_jaw, uy * L_jaw)
    perp = (uy * s, -ux * s)  # unit vector pointing outward-normal of the jaw axis (away from the axis side)
    jaw = Polygon([(base_c[0] - perp[0] * wb / 2, base_c[1] - perp[1] * wb / 2),
                   (base_c[0] + perp[0] * wb / 2, base_c[1] + perp[1] * wb / 2),
                   (tip_c[0] + perp[0] * wt / 2, tip_c[1] + perp[1] * wt / 2),
                   (tip_c[0] - perp[0] * wt / 2, tip_c[1] - perp[1] * wt / 2)])
    jaw = jaw.union(Point(tip_c).buffer(wt / 2, quad_segs=QS))
    # serrations: triangular notches on the inner face over the distal 60 % of the jaw
    p, dep = v("serration_pitch"), v("serration_depth")
    teeth = []
    for k in range(int(0.6 * L_jaw / p)):
        sk = L_jaw - 0.6 - (k + 1) * p
        w_here = wb + (wt - wb) * sk / L_jaw
        e0 = (base_c[0] + ux * sk - perp[0] * w_here / 2, base_c[1] + uy * sk - perp[1] * w_here / 2)
        e1 = (e0[0] + ux * p, e0[1] + uy * p)
        apex = (e0[0] + ux * p / 2 + perp[0] * dep, e0[1] + uy * p / 2 + perp[1] * dep)
        out = (-perp[0] * 0.5, -perp[1] * 0.5)
        teeth.append(Polygon([(e0[0] + out[0], e0[1] + out[1]), e0, apex, e1, (e1[0] + out[0], e1[1] + out[1])]))
    jaw = jaw.difference(unary_union(teeth))
    rigid.append(jaw)
    panels.append(("x", s * x_fi, 0.3, -Lf - 0.2))     # inner flexure, grasper side
    panels.append(("x", s * x_fo1, 0.3, -Lf - 0.2))    # outer flexure, grasper side
    # outer rod: root block at the flexure, jog out to the full width, run to the handle side, jog out again
    rigid.append(path([(s * (x_fo1 + 0.37), -Lf), (s * (x_fo1 + 0.37), -6.6), (s * x_rod, -9.0),
                       (s * x_rod, yh + Lf + 6.0), (s * (v("handle_w") / 2 - rod / 2), yh + Lf + 3.5),
                       (s * (v("handle_w") / 2 - rod / 2), yh + Lf - 0.2)], rod))
    rigid.append(box(s * (x_fo2 - t / 2), yh + Lf - 0.2, s * (v("handle_w") / 2), yh + Lf + 1.0))
    # handle side: joint disk, flexures, neck to the finger ring, ring
    rigid.append(Point(s * x_c2, yh).buffer(r2, quad_segs=QS))
    panels.append(("x", s * x_fi, yh - 0.3, yh + Lf + 0.2))
    panels.append(("x", s * x_fo2, yh - 0.3, yh + Lf + 0.2))
    rx, ry = v("ring_w") / 2, v("ring_h") / 2
    cx_r, cy_r = s * (v("ring_span") / 2 - rx), -(v("ring_top_y") + ry)
    outer = affinity.scale(Point(0, 0).buffer(1.0, quad_segs=QS), rx, ry).buffer(0)
    inner = affinity.scale(Point(0, 0).buffer(1.0, quad_segs=QS), rx - v("ring_band"), ry - v("ring_band"))
    rigid.append(affinity.translate(outer.difference(inner), cx_r, cy_r))
    rigid.append(LineString([(s * (x_c2 + 0.8), yh - 1.5), (s * (x_c2 + 5.0), -(v("ring_top_y") + 5.8))])
                 .buffer(1.6, quad_segs=8))  # neck from the joint disk into the ring band

# middle rod: crossbars carrying the inner flexures at both ends, meandering between them
xm = v("meander")
rigid.append(box(-(x_fi + t / 2), -Lf - 1.2, x_fi + t / 2, -Lf - 0.1))
rigid.append(box(-(x_fi + t / 2), yh + Lf + 0.1, x_fi + t / 2, yh + Lf + 1.2))
ys = [v("strip_y1"), v("strip_y2"), v("strip_y3"), v("strip_y4")]
rigid.append(path([(0, -Lf - 0.5), (0, -10.0), (xm, -14.5), (xm, -(ys[1] + 4.0)), (-xm, -(ys[1] + 11.0)),
                   (-xm, -(ys[3] + 4.0)), (0, -(ys[3] + 8.5)), (0, yh + Lf + 0.6)], rod))
# lattice strips of the linear compliant mechanism: middle rod to the outer rod on the far side
x_in = v("width") / 2 - rod  # inner face of an outer rod
for k, yk in enumerate(ys):
    s = 1 if k < 2 else -1  # where the middle rod runs
    panels.append(("y", -yk, s * (xm - rod / 2 + 0.2), -s * (x_in + 0.2)))

for kind, ctr, a0, a1 in panels:
    if kind == "x":   # wall in the y-z plane, thickness along x
        rigid.append(box(ctr - t / 2, min(a0, a1), ctr + t / 2, max(a0, a1)))
    else:             # wall in the x-z plane, thickness along y
        rigid.append(box(min(a0, a1), ctr - t / 2, max(a0, a1), ctr + t / 2))

plan = unary_union(rigid)
assert plan.geom_type == "Polygon", plan.geom_type  # one connected, non-assembly part
plan = orient(plan.simplify(0.004), 1.0)
wp = cq.Workplane("XY").polyline(list(plan.exterior.coords)[:-1]).close()
for ring in plan.interiors:
    wp = wp.polyline(list(ring.coords)[:-1]).close()
body = wp.extrude(H)

# L-1 lattice: struts on the lines u + z = k and u - z = k (k integer, 1 mm apart along u), 0.20 mm wide; the
# openings are diamonds centered where u and z are both multiples of 0.5 with an odd sum, diagonal 1 - 0.2 sqrt 2
cell, sw = v("cell"), v("strut")
dg = cell - sw * math.sqrt(2)
edge = 0.45  # solid band kept at each end and along the top and bottom of every lattice wall
holes_x, holes_y = {}, {}
for kind, ctr, a0, a1 in panels:
    lo, hi = min(a0, a1) + edge + 0.2, max(a0, a1) - edge - 0.2
    pts = []
    for m in range(int(2 * lo / cell) - 2, int(2 * hi / cell) + 3):
        for n in range(1, int(2 * H / cell)):
            if (m + n) % 2 == 0:
                continue
            u, z = m * cell / 2, n * cell / 2
            if lo + dg / 2 <= u <= hi - dg / 2 and edge + dg / 2 <= z <= H - edge - dg / 2:
                pts.append((u, z))
    (holes_x if kind == "x" else holes_y).setdefault(ctr, []).extend(pts)
cutters = []
for ctr, pts in holes_x.items():
    cutters.append(cq.Workplane("YZ", origin=(ctr, 0, 0)).pushPoints(pts).polygon(4, dg)
                   .extrude(t / 2 + 0.03, both=True))
for ctr, pts in holes_y.items():
    cutters.append(cq.Workplane("XZ", origin=(0, ctr, 0)).pushPoints(pts).polygon(4, dg)
                   .extrude(t / 2 + 0.03, both=True))
tools = cq.Workplane("XY").add([s_ for w in cutters for s_ in w.vals()])
body = body.cut(tools).clean()
n_holes = sum(len(p) for p in holes_x.values()) + sum(len(p) for p in holes_y.values())
print("lattice openings", n_holes, "plan vertices", len(plan.exterior.coords))

part = Part(
    slug="tudelft-bite-non-assembly-titanium-steerable-grasper",
    name="Non-assembly steerable grasper with lattice-flexure rolling joints (TU Delft BITE, Ti6Al4V, printed in "
         "one piece)",
    catalog_id="tudelft-bite-non-assembly-titanium-steerable-grasper", material="Ti-6Al-4V", process="SLM (LPBF)",
    grade="C",
    grade_reason="the mechanism's cross-section is stated in S1's text: 15.5 mm total width, 5 mm height, 5 mm and "
                 "7.5 mm joints, 1 mm rods, 5 mm flexures, 0.26 mm lattice walls with 0.20 mm struts on a 1 mm grid, "
                 "0.15 mm clearance and jaws printed 30 deg open. The plan-view outline is scaled from the S1 Fig. 12b "
                 "drawing using the stated width (0.244 mm/px): the 142 mm overall length, the jaws (17.6 mm reach, "
                 "3.8 to 2.6 mm wide), the handle-joint position, the four lattice strips, the meander of the middle "
                 "rod and the 72 mm finger rings (+-3-5 %). Estimated: serration pitch and depth, the ring band "
                 "width, and how the flexures wrap each joint. Since the length and outline come from a figure, the "
                 "part as a whole is C, with B-level numbers across it.",
    sources=S, dims=d,
    plausible=["the L-1 lattice drawn as 0.26 mm walls pierced by 45 deg diamond openings (0.72 mm diagonal) inside "
               "a 0.45 mm solid border; the printed lattice is a voxel grid of 0.20 mm struts (S1 sec. 2.5.1), so "
               "the pattern is representative, not the print file",
               "each joint drawn as a disk with one straight flexure to the outer rod and one to the middle rod, "
               "tangent to the disk (the working principle of S1 Fig. 11; the exact flexure attachments are not "
               "dimensioned)",
               "serrations as triangular teeth on the inner face of each jaw",
               "each finger ring joined to the joint on its own side by a straight neck; in Fig. 12 one ring's arm "
               "crosses over to the opposite joint"],
    pins_down=["a planar one-piece instrument 15.5 mm wide across the shaft and 5 mm tall, with 5 mm grasper joints, "
               "7.5 mm handle joints, 1 mm rods and 5 mm lattice flexures (S1 sec. 4.1-4.2)",
               "jaws printed open, 30 deg each side (S1 sec. 4.1)",
               "the lattice: 0.26 mm walls with 0.20 mm struts on L-1 1 mm cells, 0.15 mm clearance (S1 sec. 3)",
               "the overall size, about 142 mm long and 72 mm across the rings (S1 Fig. 12b, scaled)"],
    still_guessed=["the exact outline of the jaws, rings and handle linkage (only a figure, no CAD or drawing)",
                   "the true lattice voxel pattern and the attachment pads of each flexure",
                   "the distortion after wire EDM (S1 Fig. 13b shows the grasper and handles warped) is not modeled"],
    min_wall=v("strut"), min_hole=c, section_axis="y", section_at=-v("strip_y1"), view=(0.45, -0.55, 1.0),
    role="A laparoscopic-style grasper that opens, closes and steers its jaws through rigid rods and rolling "
         "joints whose flexures are printed titanium lattices, so the whole mechanism comes off the plate in one "
         "piece with no assembly and no surface finishing. It is a TU Delft research prototype: it closed fully and "
         "steered 20 deg before the grasper-side lattices failed (S1).",
    method="""
1. S1 sec. 4.1-4.2 fixes the cross-section: three 1 mm rods (two outer, one meandering middle rod), 5 mm joints at
   the grasper and 7.5 mm joints at the handle, 15.5 mm total width, 5 mm height, 5 mm flexures, jaws printed 30 deg
   open. The lattice walls are 0.26 mm with 0.20 mm struts on S1's L-1 grid (1 mm cells), with a 0.15 mm clearance.
2. The plan outline comes from S1 Fig. 12b (the adjusted design), rendered from the open-access PDF at 200 dpi and
   measured row by row: the 63.5 px shaft is the stated 15.5 mm (0.244 mm/px). Jaw reach and width, handle-joint
   position (88.6 mm), the four lattice strips (17.8, 34.9, 50.8 and 69.5 mm below the grasper joints), the 5 mm
   meander and the finger rings (72 x 29 mm) are scaled from it.
3. The rigid bodies are one shapely plan (disks, jaws with notched serrations, rods as buffered polylines, rings),
   with every flexure as a 0.26 mm wall touching its disk at the tangent (0.05 mm overlap) and kept 0.15 mm clear of
   the middle rod. The plan is extruded 5 mm, then each flexure wall is pierced by diamond openings of the L-1 grid.
4. The half section is cut on the mid-plane of the first lattice strip, so its diamond grid shows in orange.
""",
    section_suggestion="the grasper head at full size: both 5 mm joints with their lattice flexures, the open jaws "
                       "and the first 25 mm of the three rods, about 24 x 43 x 5 mm, flat on the T3 plate",
    print_note="""
The whole instrument (about 142 x 72 x 5 mm) does not fit FT-1's T3 plate (108 x 47 mm usable); at the 0.65x that
would fit, the 0.26 mm lattices and 0.15 mm clearances would vanish. Print a full-size section instead: the grasper
head (both 5 mm joints, the flexures and the open jaws, plus about 25 mm of rods, 24 x 43 x 5 mm) lying flat on the T3 plate, as S1
printed it, so the lattice walls stand perpendicular to the plate and the 45 deg struts need no supports. This is a
hard test: the 0.20 mm struts sit at FT-1's resolution limit and the 0.15 mm joint clearance is below it, so expect
the flexures to fuse to the middle rod unless the clearance is opened to about 0.3 mm. S1's printer has a 73 um spot,
close to FT-1's 76 um. Ti6Al4V is the real alloy; 316L or 17-4PH can show whether the lattice and gaps survive.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.15)
