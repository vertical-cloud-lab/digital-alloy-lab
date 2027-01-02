"""SLM Ti-6Al-4V maxillary removable partial denture framework (Song and Song 2025, Chosun University; David 1.0
printer). Reconstruction for digital-alloy-lab issue 580. The case report states the printed mass (5.6 g, against
9.5 g for a CoCr twin); the layout (palatal plate, canine cingulum rests and RPA clasps, posterior saddles) is from its
text and Figs. 5-6, and the sizes are estimated on a mean maxilla, with the plate thickness tuned to the 5.6 g.
Run with the CadQuery env: python build.py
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
    Source("S1", "A case report of maxillary removable partial denture restoration using a 3D-printed titanium alloy "
           "framework (J Korean Dent Assoc 63(1):11-17)", "Song DJ, Song JH", "2025",
           "https://doi.org/10.22974/jkda.2025.63.1.002", "CC BY-NC-ND 4.0 (cited only; no figure reproduced)",
           "Text and Figs. 5-6: Ti-6Al-4V framework designed in 3Shape Dental System from a scanned master cast, "
           "printed on a David 1.0 (Merain Co.); palatal plate major connector with cingulum rests and RPA clasps on "
           "both canines; the Ti framework weighs 5.6 g and its CoCr twin from the same file 9.5 g. No dimensions"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean tooth sizes, via _lib/dental.py)",
           "Nelson SJ", "2015", "https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/"
           "nelson/978-1-4557-2848-1", "copyrighted, cited only", "mean maxillary tooth sizes used to place the "
           "canines and the saddle ridges"),
]
d = {
    "mass_g": Dim(5.6, "S1 text (stated): the Ti-6Al-4V framework weighs 5.6 g", "+-0.1 g", unit="g"),
    "thickness": Dim(0.65, "est.: plate thickness tuned so that the whole framework weighs the stated 5.6 g "
                          "(4.43 g/cm3); a usual Ti plate is 0.7-1.0 mm", "+-0.2 mm"),
    "arch_width": Dim(60.0, "est.: mean maxillary arch width (S2)", "+-4 mm"),
    "arch_depth": Dim(42.0, "est.: mean maxillary arch depth", "+-4 mm"),
    "arch_exp": Dim(2.6, "est.: arch curve exponent", "+-0.4", unit=""),
    "border_inset": Dim(5.5, "est.: plate border 5.5 mm lingual to the tooth centers", "+-1.5 mm"),
    "border_z": Dim(6.0, "est.: plate border height above the occlusal plane", "+-1.5 mm"),
    "vault_a": Dim(27.0, "est.: palatal vault half-width", "+-3 mm"),
    "vault_b": Dim(36.0, "est.: palatal vault half-length", "+-4 mm"),
    "vault_c": Dim(14.0, "est.: vault semi-height", "+-3 mm"),
    "vault_zc": Dim(3.0, "est.: vault center height", "+-2 mm"),
    "saddle_w": Dim(8.0, "est.: retention mesh width over each posterior ridge", "+-1.5 mm"),
    "saddle_bar": Dim(1.0, "est.: mesh bar width", "+-0.3 mm"),
    "saddle_t": Dim(1.3, "est.: mesh bar thickness", "+-0.3 mm"),
    "saddle_pitch": Dim(5.0, "est.: mesh rung pitch", "+-1.5 mm"),
    "rest_w": Dim(2.6, "est.: cingulum rest width", "+-0.5 mm"),
    "rest_t": Dim(1.2, "est.: cingulum rest thickness", "+-0.2 mm"),
    "minor_w": Dim(1.6, "est.: minor connector diameter", "+-0.3 mm"),
    "clasp_w0": Dim(1.4, "est.: clasp arm diameter at the shoulder", "+-0.2 mm"),
    "clasp_w1": Dim(0.8, "est.: clasp arm diameter at the tip", "+-0.2 mm"),
}
v = lambda k: float(d[k].value)
W, DP, P, T = v("arch_width"), v("arch_depth"), v("arch_exp"), v("thickness")


def inward(x, y, dist):
    t = 2 * x / W
    e = 1e-4
    xa, ya = D.arch_point(t - e, W, DP, P)
    xb, yb = D.arch_point(t + e, W, DP, P)
    L = math.hypot(xb - xa, yb - ya)
    return x + dist * (yb - ya) / L, y - dist * (xb - xa) / L


a, b, c, zc = v("vault_a"), v("vault_b"), v("vault_c"), v("vault_zc")
yc = DP * 0.45
cx_ = lambda x, y: zc + c * math.sqrt(max(1 - (x / a) ** 2 - ((y - yc) / b) ** 2, 0.0))
shell = D.ellipsoid(a, b, c).translate((0, yc, zc)).cut(D.ellipsoid(a - T, b - T, c - T).translate((0, yc, zc)))
outline = D.arch_points(W, DP, n=41, inset=v("border_inset"), p=P)
plate = shell.intersect(cq.Workplane("XY").polyline(outline).close().extrude(30).translate((0, 0, v("border_z"))))
fw = plate

teeth = {}
for side, name, x, y, ang, md, bl, h, t in D.place_teeth_on_arch(D.MAX_TEETH, W, DP, P):
    teeth[("L" if side > 0 else "R") + " " + name] = (x, y, ang, md, bl, h, t)
# posterior saddles: meshwork over each ridge, from the first premolar's distal edge back to the second molar
t0 = abs(teeth["L second premolar"][6]) - 0.02
pts = D.arch_points(W, DP, n=15, t0=t0, t1=1.0, inset=2.0, p=P)
z0 = v("border_z") - v("saddle_t") + 0.15
saddle = D.mesh_strip(pts, z0, v("saddle_w"), v("saddle_bar"), v("saddle_t"), v("saddle_pitch"))
for i in (2, 7, 12):  # posts from the mesh's inner rail up into the plate border
    qx, qy = D._offset_inward(pts, v("saddle_w") / 2)[i]
    zt = cx_(qx, qy) - T * 0.4
    saddle = saddle.union(cq.Workplane("XY").circle(0.8).extrude(zt - z0 + 0.1).translate((qx, qy, z0)))
fw = fw.union(saddle).union(saddle.mirror("YZ"))
# canine cingulum rests, minor connectors and RPA-style clasp arms
for k in ("R canine", "L canine"):
    x, y, ang, md, bl, h, t = teeth[k]
    rx, ry = inward(x, y, bl / 2 - 0.6)
    rest = (cq.Workplane("XY").box(v("rest_w"), v("rest_w"), v("rest_t")).rotate((0, 0, 0), (0, 0, 1), ang)
            .translate((rx, ry, 4.6)))
    px, py = inward(x, y, v("border_inset") + 0.6)
    zt = cx_(px, py) - T * 0.4
    fw = fw.union(rest).union(D.tapered_arm([(rx, ry), (px, py)], 5.0, v("minor_w"), v("minor_w")))
    fw = fw.union(cq.Workplane("XY").circle(v("minor_w") / 2 + 0.1).extrude(zt - 4.5).translate((px, py, 4.5)))
    ps = 1 if x > 0 else -1
    # clasp arm: from the rest's distal side around the tooth's buccal face, 3 mm above the occlusal-gingival midline
    phi = math.radians(ang)
    base = (rx + ps * 0, ry)
    pts = D.arc_points(x, y, bl / 2 + 0.4, math.degrees(math.atan2(ry - y, rx - x)),
                       math.degrees(math.atan2(ry - y, rx - x)) + ps * -200, 9)
    fw = fw.union(D.tapered_arm(pts, 4.0, v("clasp_w0"), v("clasp_w1")))
shape = cq.Workplane("XY").add(fw.val())

part = Part(
    slug="chosun-david1-slm-ti64-maxillary-rpd-framework",
    name="SLM Ti-6Al-4V maxillary removable partial denture framework (palatal plate, canine rests and clasps, "
         "posterior mesh saddles; David 1.0 printer; case report)",
    catalog_id="chosun-david1-slm-ti64-maxillary-rpd-framework", material="Ti-6Al-4V", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the printed mass (5.6 g) and the layout (palatal plate, cingulum rests and RPA clasps on "
                 "both canines) but no dimensions. Outline, vault, saddle meshes, rests and clasps are estimated on "
                 "a mean maxilla (S2 tooth sizes) and the plate thickness is tuned to the stated mass; D.",
    sources=S, dims=d,
    plausible=["the elliptical vault and the plate outline", "saddle meshwork over the posterior ridges (S1 shows "
               "saddles; pattern est.)", "round clasp arms in place of RPA half-round ones",
               "rests, connectors and arms as simple bars"],
    pins_down=["a Ti-6Al-4V framework of 5.6 g (S1), 41 % lighter than the CoCr twin (9.5 g)",
               "palatal plate with cingulum rests and clasps on both canines (S1)"],
    still_guessed=["every dimension", "the saddle meshwork pattern", "the plate's thickness and outline"],
    min_wall=min(T, v("saddle_bar")), min_hole=None, section_axis="x", section_at=0.0, view=(0.2, -1.2, 1.6),
    role="The metal skeleton of a maxillary partial denture: a palatal plate joins the posterior saddles and the "
         "canine rests and clasps, and acrylic and artificial teeth are added over it. S1 printed it in Ti-6Al-4V.",
    method="""
1. S1 gives the Ti mass (5.6 g, density 4.43 g/cm3, so about 1260 mm3) and the layout, but no dimensions.
2. The palatal plate is an ellipsoidal vault shell on a mean maxilla trimmed to an arch outline (est.), as in the
   other palatal-plate reconstructions; its thickness is tuned so the whole framework weighs 5.6 g.
3. Mesh saddles run over the posterior ridges, cingulum rests and tapered clasp arms sit on the two canines.
""",
    section_suggestion="the plate is about 50 x 38 x 17 mm: print it at about 0.68x on D40, or its anterior half "
                       "at full size",
    print_note="""
The plate is well above FT-1's 0.40 mm wall line; the 0.8 mm clasp tips are near it. At about 17 mm tall it needs
D40 at about 0.68x or a half-height section on T3. Ti-6Al-4V is the real alloy; 316L or 17-4PH are stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.03, angtol=0.15)
