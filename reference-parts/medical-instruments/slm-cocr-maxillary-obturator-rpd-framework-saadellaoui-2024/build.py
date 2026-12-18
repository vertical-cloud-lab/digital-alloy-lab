"""SLM CoCr maxillary obturator removable partial denture framework, the clinical case of Saadellaoui et al. 2024.
Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). S1 states the layout in
words (palatal plate, clasps, occlusal and cingulum rests, coronal bars, a mesh saddle over the edentulous sector and the
palatal defect, and a metal tutor to the velar obturator), the remaining teeth (11 and 21-27) and one acrylic dimension;
no framework dimension is given, so everything is drawn at typical sizes on a mean-size maxilla.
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
    Source("S1", "Combination of CAD/CAM technologies and conventional processing in the fabrication of a maxillary "
           "obturator prosthesis: a clinical report (J Med Life 17(3):375-380)",
           "Saadellaoui I, Bekri S, Labidi A, ben Yaala M, Mabrouk Y, Mansour L", "2024",
           "https://doi.org/10.25122/jml-2024-0017", "CC BY 4.0 (cited only; no figure reproduced)",
           "Text: Aramany class II defect with a divided velum; eight maxillary teeth remain, 11 and 21-27; framework "
           "designed in Exocad and printed in CoCr by SLM: a palatal plate, clasps, increased occlusal and cingulum rests "
           "and coronal bars, a mesh saddle over the edentulous sector and the palatal defect, and a metal tutor joining "
           "the plate to the velar obturator; the velar bulb extends about 8 mm superiorly (acrylic). Figs. 3, 5, 6C "
           "show the layout but were not scaled"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean tooth sizes, via _lib/dental.py)",
           "Nelson SJ", "2015", "https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/"
           "nelson/978-1-4557-2848-1", "copyrighted, cited only", "mean maxillary tooth sizes and arch"),
]
d = {
    "velar_ext": Dim(8.0, "S1 Discussion (stated, 'around 8 mm'): superior extension of the velar bulb; used for the frame's rise behind the plate", "+-2 mm"),
    "thickness": Dim(1.2, "est.: plate thickness, as the 1.2 mm of the SLM palatal-plate RPD study (Vergos 2025); S1 gives none", "+-0.2 mm"),
    "arch_width": Dim(60.0, "est.: mean maxillary arch width (S2)", "+-4 mm"),
    "arch_depth": Dim(42.0, "est.: mean maxillary arch depth (S2)", "+-4 mm"),
    "arch_exp": Dim(2.6, "est.: arch curve exponent", "+-0.4", unit=""),
    "border_inset": Dim(5.5, "est.: plate border lingual to the tooth centers", "+-1.5 mm"),
    "border_z": Dim(6.0, "est.: plate border at the gingival margin, 6 mm above the occlusal plane", "+-1.5 mm"),
    "vault_a": Dim(27.0, "est.: palatal vault half-width (flat palate per S1, so a shallow vault)", "+-3 mm"),
    "vault_b": Dim(36.0, "est.: palatal vault half-length", "+-4 mm"),
    "vault_c": Dim(9.0, "est.: vault semi-height, lower than a mean palate because S1 notes a flat palate", "+-3 mm"),
    "vault_zc": Dim(7.0, "est.: ellipsoid center height above the occlusal plane (apex 16 mm)", "+-2 mm"),
    "plate_from_t": Dim(-0.45, "est.: the plate starts at the right premolar region (t = -0.45); right of that is the defect", "+-0.1", unit=""),
    "rest_w": Dim(2.6, "est.: occlusal rest, mesiodistal", "+-0.5 mm"),
    "rest_l": Dim(3.4, "est.: occlusal rest, buccolingual", "+-0.5 mm"),
    "rest_t": Dim(1.1, "est.: rest thickness", "+-0.2 mm"),
    "minor_w": Dim(1.8, "est.: minor connector diameter", "+-0.3 mm"),
    "clasp_w0": Dim(1.4, "est.: clasp arm diameter at the shoulder", "+-0.2 mm"),
    "clasp_w1": Dim(0.8, "est.: clasp arm diameter at the tip", "+-0.2 mm"),
    "mesh_w": Dim(12.0, "est.: retention mesh width over the edentulous ridge and defect margin", "+-2 mm"),
    "mesh_bar": Dim(1.5, "est.: mesh strut width", "+-0.3 mm"),
    "mesh_t": Dim(0.9, "est.: mesh strut thickness", "+-0.2 mm"),
    "mesh_pitch": Dim(4.0, "est.: mesh rung spacing", "+-0.5 mm"),
    "tutor_d": Dim(2.5, "est.: metal tutor rod diameter", "+-0.5 mm"),
    "tutor_len": Dim(20.0, "est.: tutor length behind the plate, to the soft-palate region", "+-5 mm"),
    "ring_r": Dim(7.0, "est.: radius of the wire loop that carries the velar obturator", "+-2 mm"),
    "ring_d": Dim(1.8, "est.: loop wire diameter", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
W, DP, P = v("arch_width"), v("arch_depth"), v("arch_exp")
T = v("thickness")


def inward(x, y, dist):
    t = 2 * x / W
    e = 1e-4
    xa, ya = D.arch_point(t - e, W, DP, P)
    xb, yb = D.arch_point(t + e, W, DP, P)
    L = math.hypot(xb - xa, yb - ya)
    return x + dist * (yb - ya) / L, y - dist * (xb - xa) / L


a, b, c, zc = v("vault_a"), v("vault_b"), v("vault_c"), v("vault_zc")
yc = DP * 0.45
shell_z = lambda x, y: zc + c * math.sqrt(max(1 - (x / a) ** 2 - ((y - yc) / b) ** 2, 0.0))
shell = D.ellipsoid(a, b, c).translate((0, yc, zc)).cut(D.ellipsoid(a - T, b - T, c - T).translate((0, yc, zc)))
outline = D.arch_points(W, DP, n=41, t0=v("plate_from_t"), t1=1.0, inset=v("border_inset"), p=P)
poly = list(outline) + [(-12.0, outline[-1][1] - 3.0), (-12.0, outline[0][1] - 2.0)]
prism = cq.Workplane("XY").polyline(poly).close().extrude(30).translate((0, 0, v("border_z")))
fw = shell.intersect(prism)

teeth = {}
for side, name, x, y, ang, md, bl, h, t in D.place_teeth_on_arch(D.MAX_TEETH, W, DP, P):
    teeth[("L" if side > 0 else "R") + " " + name] = (x, y, ang, md, bl, h, t)
# abutments (est.): rests on 23, 24, 26, 27 with circumferential clasps on 23 and 27
for key, clasp in (("L canine", True), ("L first premolar", False), ("L first molar", False), ("L second molar", True)):
    x, y, ang, md, bl, h, t = teeth[key]
    tx, ty = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    rx, ry = inward(x, y, 1.2)
    rest = (cq.Workplane("XY").box(v("rest_w"), v("rest_l"), v("rest_t")).rotate((0, 0, 0), (0, 0, 1), ang)
            .translate((rx, ry, 0.55)))
    px, py = inward(x, y, v("border_inset") + 0.8)
    ztop = shell_z(px, py) - T * 0.4
    arm = D.tapered_arm([(rx, ry), (px, py)], 0.9, v("minor_w"), v("minor_w"))
    post = cq.Workplane("XY").circle(v("minor_w") / 2 + 0.1).extrude(ztop - 0.5).translate((px, py, 0.5))
    pieces = [rest, arm, post]
    if clasp:
        bx, by = inward(x, y, -(bl / 2 + 0.45))
        r = max(md, bl) / 2 + 0.35
        a_b = math.degrees(math.atan2(by - y, bx - x))
        a_d = math.degrees(math.atan2(ty, tx))
        span = ((a_b - a_d + 180) % 360) - 180
        z_arm = 0.58 * h
        pa = D.arc_points(x, y, r, a_d, a_d + 2 * span * 0.95, 11)
        pieces.append(D.tapered_arm(pa, z_arm, v("clasp_w0"), v("clasp_w1")))
        pieces.append(D.tapered_arm([(rx, ry), pa[0]], 0.9, v("clasp_w0"), v("clasp_w0")))
        pieces.append(cq.Workplane("XY").circle(v("clasp_w0") / 2).extrude(z_arm - 0.6).translate((pa[0][0], pa[0][1], 0.6)))
    for p_ in pieces:
        fw = fw.union(p_)

# mesh saddle over the right (defect side) ridge, overlapping the plate corner
mp = D.arch_points(W, DP, n=14, t0=-0.99, t1=v("plate_from_t") + 0.12, inset=2.0, p=P)
mesh = D.mesh_strip(mp, v("border_z") - 0.4, v("mesh_w"), v("mesh_bar"), v("mesh_t"), v("mesh_pitch"))
fw = fw.union(mesh)
ex, ey = inward(*mp[-2], 6.0)  # a post from the mesh's inner rail up into the plate
fw = fw.union(cq.Workplane("XY").circle(1.0).extrude(shell_z(ex, ey) - T * 0.4 - 5.2).translate((ex, ey, 5.2)))

# metal tutor: a rod rising and running behind the plate, ending in a wire loop that carries the velar obturator
x0 = 2.0
y0 = 7.0
z0 = shell_z(x0, y0) - T / 2
L_, rise = v("tutor_len"), v("velar_ext")
p0 = cq.Vector(x0, y0, z0)
p1 = cq.Vector(x0, y0 - L_, z0 + rise)
dv = p1 - p0
rod = cq.Workplane("XY").add(cq.Solid.makeCylinder(v("tutor_d") / 2, dv.Length + 2.0, p0 - dv.normalized() * 1.0, dv.normalized()))
fw = fw.union(rod)
ring_pts = D.arc_points(x0, p1.y - v("ring_r"), v("ring_r"), 90, 90 + 360, 25)
fw = fw.union(D.tapered_arm(ring_pts, p1.z, v("ring_d"), v("ring_d")))

part = Part(
    slug="slm-cocr-maxillary-obturator-rpd-framework-saadellaoui-2024",
    name="SLM CoCr maxillary obturator removable partial denture framework (clinical case, Aramany class II defect)",
    catalog_id="slm-cocr-maxillary-obturator-rpd-framework-saadellaoui-2024", material="CoCr", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 describes the framework in words (palatal plate, clasps, rests, coronal bars, a mesh saddle and a "
                 "metal tutor to the velar obturator) and names the remaining teeth, but states no framework "
                 "dimension; the only number, the 8 mm velar bulb extension, is acrylic. Plate, rests, clasps, mesh and "
                 "tutor are drawn at typical sizes on a mean-size maxilla with the left teeth 23-27 as abutments: D. "
                 "Patient-specific anatomy is not reproduced.",
    sources=S, dims=d,
    plausible=["the plate on the left and mid palate, and the open right half where the defect is",
               "the abutments (rests on 23, 24, 26, 27, clasps on 23 and 27)",
               "the straight tutor rod and the circular wire loop standing in for the velar obturator's frame",
               "the mesh saddle over the right ridge",
               "coronal bars and cingulum rests are not drawn"],
    pins_down=["a CoCr SLM framework with a palatal plate, rests, clasps, a mesh saddle and a tutor to the velar "
               "obturator (S1)", "eight remaining maxillary teeth, 11 and 21-27 (S1)"],
    still_guessed=["every framework dimension", "the real plate outline, clasp types and rest sites",
                   "build orientation and supports (not stated)"],
    min_wall=0.8, min_hole=None, section_axis="x", section_at=8.0, view=(0.2, -1.4, 1.2),
    role="The metal skeleton of a maxillary obturator: it rests on the remaining teeth and carries acrylic that closes an "
         "opening between mouth and nose after palate cancer surgery. S1 designed it in Exocad and printed it in CoCr "
         "by SLM as part of a mostly digital workflow; the patient was satisfied at follow-up.",
    method="""
1. S1 gives the layout in words and photos only. Teeth 11 and 21-27 remain, and the right side of the maxilla is the
   defect, so the model has a plate on the left and midline, and a mesh saddle on the right ridge.
2. The plate is a 1.2 mm ellipsoidal vault shell (a shallow one: S1 says the palate is flat) trimmed to an outline 5.5
   mm inside the tooth centers from the right premolars around to the left molars.
3. Rests on 23, 24, 26 and 27 take 1.8 mm minor connectors to the plate; 23 and 27 also carry a tapered circumferential
   clasp arm.
4. The right saddle is a 12 mm wide strut mesh overlapping the plate's corner.
5. The metal tutor is a 2.5 mm rod rising 8 mm (S1's bulb extension) over 20 mm behind the plate, ending in a 7 mm radius
   wire loop that stands for the frame of the velar obturator.
""",
    section_suggestion="the plate with its left rests and clasps at full size, or the whole frame at about 0.5x",
    print_note="""
The frame is large (see the extents in the header) and taller than the T3 plate allows at full size, so print it at
about 0.5x or print the left half. Thin features (0.8 mm clasp tips, 0.9 mm mesh) are above FT-1's 0.40 mm line. CoCr is
the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, fw, HERE, tol=0.03, angtol=0.15)
