"""SLM CoCr band-and-loop space maintainer (maxillary first permanent molar abutment, missing second primary molar),
from Song et al. 2026 (J Korean Acad Pediatr Dent). Reconstruction for digital-alloy-lab issue 580.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "Comparison of Mechanical Performance Between Conventional Stainless Steel and 3D-Printed "
           "Cobalt-Chromium Band and Loop Space Maintainers (J Korean Acad Pediatr Dent 53(2):217-232)",
           "Song J, Jih M, Park S, Lee N", "2026", "https://doi.org/10.5933/jkapd.2026.53.2.217",
           "CC BY-NC 4.0 (cited only; no figure reproduced)",
           "Methods: designed on an intraoral scan of a pediatric typodont with a missing maxillary second primary "
           "molar, band on the first permanent molar, band thickness 0.5 mm, loop length 7 mm (fracture test) or 10 mm "
           "(bond test), cement space 0.06 mm, loop thickness 1.0 mm (F2) or 1.5 mm (F3); auxiliary wire-like "
           "structures on the buccal and lingual band surfaces; SLM Co-Cr (Co 61.5, Cr 28.1, Mo 5.3, W 5.0, Si 1.0 "
           "wt%) on a Shining 3D EP-M150. Band height and loop width not stated"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)",
           "Nelson SJ", "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean maxillary first molar crown (10.0 x 11.0 mm) used for the band outline"),
]
d = {
    "band_t": Dim(0.5, "S1 Methods (stated): band thickness 0.5 mm", "+-0.02 mm"),
    "bond_gap": Dim(0.06, "S1 Methods (stated): cement space 0.06 mm", "exact"),
    "loop_len": Dim(7.0, "S1 Methods (stated): loop length 7 mm (fracture-test design; 10 mm in the bond test)",
                    "+-0.5 mm", note="taken as the length from the band's mesial surface to the loop's end"),
    "loop_d": Dim(1.0, "S1 Methods (stated): loop thickness 1.0 mm (F2; the F3 group is 1.5 mm), drawn as a round "
                       "wire since the cross-section shape is not stated", "+-0.05 mm"),
    "loop_w": Dim(7.0, "est.: loop spans most of the adjacent tooth's buccolingual width (not stated)", "+-1.5 mm"),
    "band_h": Dim(4.0, "est.: usual molar band height (not stated)", "+-1.0 mm"),
    "md": Dim(10.0, "S2 (mean maxillary first molar mesiodistal width)", "+-1 mm"),
    "bl": Dim(11.0, "S2 (mean maxillary first molar buccolingual width)", "+-1 mm"),
}
v = lambda k: float(d[k].value)


def wire3d(pts, dia):
    """Round wire of diameter dia through 3D points: cylinders with a full ball at every joint and both ends."""
    r = dia / 2
    out = None
    for i in range(len(pts) - 1):
        a, b = cq.Vector(*pts[i]), cq.Vector(*pts[i + 1])
        seg = cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (b - a).Length, a, (b - a).normalized()))
        out = seg if out is None else out.union(seg)
    for p in pts:
        out = out.union(cq.Workplane("XY").add(cq.Solid.makeSphere(r, cq.Vector(*p), angleDegrees1=-90,
                                                                   angleDegrees2=90)))
    return out


def ring_on_tooth(x, y, ang, md, bl, gap, t, z0, h):
    """Elliptical band around a crown of md x bl (md axis along the arch tangent ang), gap inside, t thick."""
    outer = cq.Workplane("XY").ellipse(md / 2 + gap + t, bl / 2 + gap + t).extrude(h)
    inner = cq.Workplane("XY").workplane(offset=-0.1).ellipse(md / 2 + gap, bl / 2 + gap).extrude(h + 0.2)
    return outer.cut(inner).rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, z0))


def make_arch(W, Dp, P):
    teeth = {(s, n): (x, y, a, md, bl, h) for s, n, x, y, a, md, bl, h, t in
             dental.place_teeth_on_arch(dental.MAX_TEETH, W, Dp, P)}

    def inward(x, y, dist):
        t = 2 * x / W
        e = 1e-4
        xa, ya = dental.arch_point(t - e, W, Dp, P)
        xb, yb = dental.arch_point(t + e, W, Dp, P)
        L = math.hypot(xb - xa, yb - ya)
        nx, ny = (yb - ya) / L, -(xb - xa) / L
        return x + dist * nx, y + dist * ny
    return teeth, inward


def one_solid(body):
    sols = body.solids().vals()
    assert len(sols) == 1, f"{len(sols)} separate solids"
    return cq.Workplane("XY").add(sols[0])

g, bt, wd = v("bond_gap"), v("band_t"), v("loop_d")
md, bl, bh = v("md"), v("bl"), v("band_h")
band = ring_on_tooth(0, 0, 0, md, bl, g, bt, 0, bh)
zm = bh / 2
a_, b_ = md / 2 + g + bt, bl / 2 + g + bt
y0 = v("loop_w") / 2
x0 = -a_ * math.sqrt(1 - (y0 / b_) ** 2)  # wire starts on the band wall's outer surface, mesial side
x1 = -a_ * math.sqrt(1 - (y0 / b_) ** 2) - v("loop_len")
body = band
for s in (1, -1):
    body = body.union(wire3d([(x0, s * y0, zm), (x1, s * y0, zm)], wd))
body = body.union(wire3d([(x1, y0, zm), (x1, -y0, zm)], wd))
shape = one_solid(body)

part = Part(
    slug="chosun-slm-cocr-band-and-loop-space-maintainer",
    name="SLM CoCr band-and-loop space maintainer on a maxillary first permanent molar (Song et al. 2026)",
    catalog_id="chosun-slm-cocr-band-and-loop-space-maintainer", material="CoCr", process="SLM (LPBF)",
    grade="B",
    grade_reason="the band thickness (0.5 mm), cement space (0.06 mm), loop length (7 mm) and loop thickness (1.0 mm) "
                 "are stated in S1's Methods, as is the abutment (maxillary first permanent molar). Estimated: the "
                 "molar's size (mean crown, S2), the band height, the loop width and its cross-section shape. "
                 "Single-molar model on a standard crown, not the typodont scan.",
    sources=S, dims=d,
    plausible=["the loop as a rectangular closed U of round 1.0 mm wire 7 mm wide",
               "an elliptical band 4 mm tall (the real band follows the scanned crown)",
               "wires attached at the band's mesial buccal and lingual corners"],
    pins_down=["a 0.5 mm CoCr band with 0.06 mm cement space and a 1.0 mm loop projecting 7 mm from the band (S1)",
               "the 1.5 mm and 10 mm loop variants are the other stated designs (not drawn)"],
    still_guessed=["band height and the buccal/lingual outline", "loop width and shape", "how the wires blend "
                   "into the band (S1 mentions auxiliary wire-like structures on the band surfaces)"],
    min_wall=min(bt, wd), min_hole=None, section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.9),
    role="A fixed space maintainer for children: the band is cemented on the first permanent molar and the loop "
         "holds the gap of a lost second primary molar so the permanent tooth can erupt into place. S1 tested the "
         "printed CoCr version against a soldered stainless-steel one for fracture and bond strength.",
    method="""
1. S1 states the CAD settings: 0.5 mm band, 0.06 mm cement space, 7 mm loop, 1.0 mm loop thickness.
2. The band is an elliptical shell around a mean maxillary first molar (10 x 11 mm, S2), 4 mm tall (estimated).
3. The loop is two 1.0 mm round wires leaving the band's mesial buccal and lingual corners 7 mm apart, running
   7 mm mesially and closed by a cross wire.
""",
    section_suggestion="the whole appliance at full size",
    print_note="""
The appliance is about 18 x 12 x 4 mm, so it prints whole at full size on any FT-1 plate, including the D25 sleeve,
band axis vertical (the loop is then a flat overhang that needs a few supports; or print it lying on its side).
The 0.5 mm band is above FT-1's 0.40 mm near-limit line and the 1.0 mm wire is well above it. CoCr is the real
alloy; 316L or 17-4PH are FT-1 stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
