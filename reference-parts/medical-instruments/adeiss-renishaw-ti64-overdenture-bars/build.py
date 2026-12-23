"""SLM Ti-6Al-4V mandibular implant overdenture bar, internal-lattice version (ADEISS workflow on a Renishaw AM 400),
from the workflow report of Kalman 2023. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental
and other devices). The report states the 2 mm implant-screw through-holes, the 0.75 mm drainage holes and a lattice
of circular-section struts inside a hollow bar; the bar's size and the lattice cell are not stated and are estimated
on a mean-size lower arch with four implants. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental as D  # noqa: E402

S = [
    Source("S1", "3D fabrication workflow: solid and lattice-structured titanium alloy dental implant overdenture bars "
           "(Dental Tribune, from Oral Health / CAD/CAM International 14(1), 2023)", "Kalman L", "2023-09-07",
           "https://www.dental-tribune.com/news/3d-fabrication-workflow-solid-and-lattice-structured-titanium-alloy-"
           "dental-implant-overdenture-bars/", "copyrighted, cited only",
           "text: bar for a patient's lower jaw, milled from Ti-6Al-4V; the AM design was thickened for post-processing "
           "and given 2 mm through-holes for the implants; the lattice version has circular-section internal lattice "
           "struts and 0.75 mm drainage holes in the anterior walls; Renishaw AM 400, 30-50 um powder; 18 bars (12 "
           "solid, 6 lattice) in 7 h 6 min; polished to Ra under 1 um. Figs. 2-3 (lattice, front, top and section "
           "views) were not scaled. The number of implants and the bar's size are not stated"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean arch size, via _lib/dental.py)",
           "Nelson SJ", "2015", "https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/"
           "nelson/978-1-4557-2848-1", "copyrighted, cited only", "mean mandibular arch for the bar's curve"),
]
d = {
    "screw_hole": Dim(2.0, "S1 (stated): 2 mm through-holes for the implant screws", "+-0.1 mm"),
    "drain_hole": Dim(0.75, "S1 (stated): 0.75 mm drainage holes in the anterior walls of the lattice bar", "+-0.05 mm"),
    "arch_width": Dim(50.0, "est.: lower arch through the implant sites, narrower than the 56 mm tooth arch (S2)", "+-5 mm"),
    "arch_depth": Dim(30.0, "est.: depth of that arch", "+-4 mm"),
    "arch_exp": Dim(2.6, "est.: arch curve exponent", "+-0.4", unit=""),
    "t_span": Dim(0.78, "est.: bar runs over t = +-0.78 of the arch half-width (an arc of about 50 mm), with a short cantilever "
                        "beyond the distal implants", "+-0.1", unit=""),
    "implant_t": Dim(0.50, "est.: four implants at t = +-0.20 and +-0.50 (an All-on-4-type layout; S1 gives no count)", "+-0.1", unit=""),
    "bar_w": Dim(4.0, "est.: bar width, 'thickened' relative to a 3 mm milled bar (S1)", "+-0.5 mm"),
    "bar_h": Dim(5.0, "est.: bar height", "+-0.7 mm"),
    "wall": Dim(0.9, "est.: outer wall of the hollow lattice bar", "+-0.2 mm"),
    "sleeve_od": Dim(3.4, "est.: tube around each screw hole (2 mm hole plus 0.7 mm wall)", "+-0.3 mm"),
    "strut_d": Dim(0.6, "est.: lattice strut diameter (circular section, S1)", "+-0.1 mm"),
    "cell": Dim(1.6, "est.: lattice cell length along the bar", "+-0.4 mm"),
}
v = lambda k: float(d[k].value)
W, DP, P = v("arch_width"), v("arch_depth"), v("arch_exp")
bw, bh, wl = v("bar_w"), v("bar_h"), v("wall")
n = 61
t_span = v("t_span")
pts = D.arch_points(W, DP, n=n, t0=-t_span, t1=t_span, p=P)
outer = D.sweep_profile_along(pts, [(-bw / 2, 0), (bw / 2, 0), (bw / 2, bh), (-bw / 2, bh)], 0.0)
cav = D.sweep_profile_along(pts[4:-4], [(-bw / 2 + wl, wl), (bw / 2 - wl, wl), (bw / 2 - wl, bh - wl), (-bw / 2 + wl, bh - wl)], 0.0)
body = outer.cut(cav)

imp = [D.arch_point(s * v("implant_t") if k == 0 else s * 0.20, W, DP, P) for k in (0, 1) for s in (-1, 1)]
# lattice: in every cross-section station, two crossing diagonal struts of circular section; skipped near implants
r = v("strut_d") / 2
cw, ch = bw - 2 * wl, bh - 2 * wl
tangent = lambda i: (pts[min(i + 1, n - 1)][0] - pts[max(i - 1, 0)][0], pts[min(i + 1, n - 1)][1] - pts[max(i - 1, 0)][1])
seglen = [0.0]
for i in range(1, n):
    seglen.append(seglen[-1] + math.dist(pts[i - 1], pts[i]))
struts = []
nxt = 0.8
for i in range(1, n - 1):
    if seglen[i] < nxt:
        continue
    nxt = seglen[i] + v("cell")
    x, y = pts[i]
    if min(math.dist((x, y), p) for p in imp) < v("sleeve_od") / 2 + 1.0:
        continue
    tx, ty = tangent(i)
    L = math.hypot(tx, ty)
    nx, ny = ty / L, -tx / L  # right normal
    for sgn in (1, -1):
        a = cq.Vector(x - nx * cw / 2 * sgn, y - ny * cw / 2 * sgn, wl)
        b = cq.Vector(x + nx * cw / 2 * sgn, y + ny * cw / 2 * sgn, bh - wl)
        struts.append(cq.Solid.makeCylinder(r, (b - a).Length, a + (b - a) * (-0.05), (b - a).normalized()).scale(1.0)
                      if False else cq.Solid.makeCylinder(r, (b - a).Length * 1.1, a - (b - a) * 0.05, (b - a).normalized()))
lat = cq.Workplane("XY").add(cq.Compound.makeCompound(struts))
body = body.union(lat)
# tubes around the screw holes
for (x, y) in imp:
    tube = cq.Workplane("XY").center(x, y).circle(v("sleeve_od") / 2).extrude(bh)
    body = body.union(tube)
for (x, y) in imp:
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, y).circle(v("screw_hole") / 2).extrude(bh + 2))
# drainage holes: 0.75 mm through the outer (labial) wall at mid-height, between the implants
outer_hole_t = [-0.74, -0.35, 0.0, 0.35, 0.74]
for t in outer_hole_t:
    i = min(range(n), key=lambda k: abs(-t_span + 2 * t_span * k / (n - 1) - t))
    x, y = pts[i]
    tx, ty = tangent(i)
    L = math.hypot(tx, ty)
    nx, ny = ty / L, -tx / L
    cyl = cq.Solid.makeCylinder(v("drain_hole") / 2, wl + 1.0, cq.Vector(x - nx * (bw / 2 + 0.3) * 1.0, y - ny * (bw / 2 + 0.3), bh / 2),
                                cq.Vector(nx, ny, 0))
    body = body.cut(cq.Workplane("XY").add(cyl))

bb = body.val().BoundingBox()
part = Part(
    slug="adeiss-renishaw-ti64-overdenture-bars",
    name="SLM Ti-6Al-4V mandibular implant overdenture bar, internal-lattice version (ADEISS workflow, Renishaw AM 400)",
    catalog_id="adeiss-renishaw-ti64-overdenture-bars", material="Ti-6Al-4V", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states two dimensions (2 mm implant through-holes, 0.75 mm drainage holes) and the construction "
                 "(hollow bar, circular-section internal lattice, drainage holes in the anterior walls), but not the "
                 "bar's length, section, implant count or lattice cell. Those are estimated on a mean-size lower arch "
                 "with four implants. S1's Figs. 2-3 were not scaled.",
    sources=S, dims=d,
    plausible=["a 50 mm arc, 4.0 x 5.0 mm bar with four implants at t = +-0.2 and +-0.5",
               "a 0.9 mm outer wall and two crossing diagonal struts of 0.6 mm per station every 1.6 mm, standing in for "
               "S1's unspecified lattice (representative, not the real cell)",
               "3.4 mm tubes keep the screw holes separate from the cavity",
               "five 0.75 mm drainage holes spaced along the labial wall"],
    pins_down=["a hollow Ti-6Al-4V implant bar with an internal circular-strut lattice (S1)",
               "2 mm screw through-holes and 0.75 mm drainage holes in the anterior walls (S1)",
               "Renishaw AM 400, 30-50 um powder, 400 W, 70 um spot; 18 bars in 7 h 6 min; polished to Ra under 1 um (S1)"],
    still_guessed=["the bar's length, section and implant count", "the lattice cell and strut size",
                   "the exact position and number of the drainage holes", "build orientation and supports"],
    min_wall=wl, min_hole=v("drain_hole"), section_axis="x", section_at=0.0, view=(0.2, -1.2, 1.1),
    role="A bone-anchored titanium bar screwed onto dental implants to splint them and retain a removable overdenture. "
         "ADEISS printed 18 of them (12 solid, 6 lattice) in one 7 h build to compare AM with milling; the lattice version "
         "saves metal and the drainage holes let loose powder out of the cavity.",
    method="""
1. S1 gives no bar size, so the bar is a 4.0 x 5.0 mm section (thickened for post-processing, as S1 says) swept along a
   50 x 30 mm lower arch over an arc of about 50 mm, with four implant sites.
2. The bar is hollowed to a 0.9 mm wall. In each cross-section every 1.6 mm two 0.6 mm round struts cross the cavity
   diagonally: a representative circular-strut lattice (S1's actual cell is not given).
3. 3.4 mm tubes surround the four 2 mm screw holes, which pass the full height of the bar.
4. The cavity stops 4 stations short of each end, leaving closed end caps.
5. Five 0.75 mm drainage holes go through the labial wall at mid-height so powder can be blown out, as S1 describes.
""",
    section_suggestion="the whole bar at full size (about 43 x 19 x 5 mm), on the T3 plate",
    print_note="""
The bar is about 43 x 19 x 5 mm and lies flat on the T3 plate (the D40 plate is too small). The 0.9 mm walls and 0.6 mm
struts are above FT-1's 0.40 mm line; the 0.75 mm drainage holes are near FT-1's hole limit (0.8 mm) and may not clear
powder, which is S1's own concern. Print it upright with supports under the tube ends, or lying on its side. Ti-6Al-4V
is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.15)
