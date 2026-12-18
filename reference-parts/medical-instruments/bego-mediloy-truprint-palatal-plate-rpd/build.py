"""SLM CoCr maxillary palatal-plate removable partial denture framework (BEGO Mediloy S-Co on a TruPrint 1000), the
framework of Vergos et al. 2025. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other
devices). S1 states the 1.2 mm framework thickness, the 0.5 mm peripheral bevel and three occlusal rests; the palate
shape, outline and rest positions are estimated on a mean-size maxilla. Run with the CadQuery env: python build.py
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
    Source("S1", "Effect of Framework Orientation at a Selective Laser Melting Building Platform on Removable Partial "
           "Denture Fit (Prosthesis 7(6):155)", "Vergos VK, Theocharopoulos AL, Dimitriadis K, Yannikakis SA", "2025",
           "https://doi.org/10.3390/prosthesis7060155", "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods: palatal plate framework 1.2 mm thick (above the usual 1 mm for rigidity on removal from the plate), "
           "peripheral finishing bevel 0.5 mm wide, three occlusal rests, optional three stabilizing bars; BEGO Mediloy "
           "S-Co (10-45 um), TruPrint 1000, 10 um layers, 90 W, 500 mm/s; built flat and at 45 and 60 deg. Figs. 2-3 "
           "are deviation maps (not scaled)"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean tooth sizes, via _lib/dental.py)",
           "Nelson SJ", "2015", "https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/"
           "nelson/978-1-4557-2848-1", "copyrighted, cited only", "mean maxillary tooth widths used to place the "
           "abutment teeth on the arch"),
]
d = {
    "thickness": Dim(1.2, "S1 Methods (stated): framework thickness 1.2 mm", "+-0.05 mm"),
    "bevel": Dim(0.5, "S1 Methods (stated): peripheral finishing bevel 0.5 mm wide", "+-0.1 mm"),
    "arch_width": Dim(60.0, "est.: mean maxillary arch width across the second molars, 55-62 mm (S2 tooth sizes)", "+-4 mm"),
    "arch_depth": Dim(42.0, "est.: mean maxillary arch depth", "+-4 mm"),
    "arch_exp": Dim(2.6, "est.: arch curve exponent, rounder than a parabola", "+-0.4", unit=""),
    "border_inset": Dim(5.5, "est.: plate border 5.5 mm lingual to the tooth centers (at the gingival margin)", "+-1.5 mm"),
    "border_z": Dim(6.0, "est.: plate border at the gingival margin, 6 mm above the occlusal plane (mean crown height 7-8 mm)", "+-1.5 mm"),
    "vault_a": Dim(27.0, "est.: palatal vault half-width (ellipsoid semi-axis)", "+-3 mm"),
    "vault_b": Dim(36.0, "est.: palatal vault half-length (ellipsoid semi-axis)", "+-4 mm"),
    "vault_c": Dim(14.0, "est.: vault semi-height; apex about 17 mm above the occlusal plane, a mean palatal height", "+-3 mm"),
    "vault_zc": Dim(3.0, "est.: ellipsoid center height above the occlusal plane", "+-2 mm"),
    "rest_w": Dim(2.6, "est.: occlusal rest, mesiodistal", "+-0.5 mm"),
    "rest_l": Dim(3.4, "est.: occlusal rest, buccolingual", "+-0.5 mm"),
    "rest_t": Dim(1.1, "est.: occlusal rest thickness", "+-0.2 mm"),
    "minor_w": Dim(1.8, "est.: minor connector diameter", "+-0.3 mm"),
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
cx_ = lambda x, y: zc + c * math.sqrt(max(1 - (x / a) ** 2 - ((y - yc) / b) ** 2, 0.0))
outer = D.ellipsoid(a, b, c).translate((0, yc, zc))
inner = D.ellipsoid(a - T, b - T, c - T).translate((0, yc, zc))
shell = outer.cut(inner)
outline = D.arch_points(W, DP, n=41, inset=v("border_inset"), p=P)
prism = cq.Workplane("XY").polyline(outline).close().extrude(30).translate((0, 0, v("border_z")))
plate = shell.intersect(prism)

teeth = {}
for side, name, x, y, ang, md, bl, h, t in D.place_teeth_on_arch(D.MAX_TEETH, W, DP, P):
    teeth[("L" if side > 0 else "R") + " " + name] = (x, y, ang, md, bl, h)
fw = plate
for key in ("R first premolar", "L first premolar", "L first molar"):  # est.: abutments for the three rests
    x, y, ang, md, bl, h = teeth[key]
    rx, ry = inward(x, y, 1.2)
    rest = (cq.Workplane("XY").box(v("rest_w"), v("rest_l"), v("rest_t")).rotate((0, 0, 0), (0, 0, 1), ang)
            .translate((rx, ry, 0.55)))
    px, py = inward(x, y, v("border_inset") + 0.8)
    ztop = cx_(px, py) - T * 0.4
    arm = D.tapered_arm([(rx, ry), (px, py)], 0.9, v("minor_w"), v("minor_w"))
    post = cq.Workplane("XY").circle(v("minor_w") / 2 + 0.1).extrude(ztop - 0.5).translate((px, py, 0.5))
    for piece in (rest, arm, post):
        fw = fw.union(piece)

part = Part(
    slug="bego-mediloy-truprint-palatal-plate-rpd",
    name="SLM CoCr maxillary palatal-plate removable partial denture framework (BEGO Mediloy S-Co, TruPrint 1000; "
         "build-orientation fit study)",
    catalog_id="bego-mediloy-truprint-palatal-plate-rpd", material="CoCr", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the plate thickness (1.2 mm), the 0.5 mm peripheral bevel and that there are three "
                 "occlusal rests. The outline, vault, rest sites and sizes are not stated and are estimated on a "
                 "mean-size maxilla; S1's Figs. 2-3 are deviation maps and were not scaled. Most of the geometry is "
                 "therefore estimated, so D.",
    sources=S, dims=d,
    plausible=["the ellipsoidal palatal vault and the plate outline 5.5 mm lingual to the tooth centers",
               "the three rest sites (both first premolars and the left first molar)",
               "rests and minor connectors, drawn as simple boxes and round posts",
               "the 0.5 mm peripheral bevel is not cut into the border (it is below the model's scale and S1 gives "
               "no angle)", "no stabilizing bars"],
    pins_down=["a 1.2 mm CoCr palatal plate with three occlusal rests on a maxillary partial denture (S1)",
               "TruPrint 1000, 90 W, 500 mm/s, 10 um layers; built flat, or at 45 and 60 deg (S1)"],
    still_guessed=["plate outline, vault height, rest and minor connector sizes and sites",
                   "the bevel's angle", "the stabilizing bars' positions"],
    min_wall=T, min_hole=None, section_axis="x", section_at=0.0, view=(0.2, -1.2, 1.6),
    role="A rigid palatal major connector that joins the denture's saddles across the palate and rests on the "
         "abutment teeth. S1 printed it flat and tilted, with and without stabilizing bars, and scanned its "
         "intaglio against the master model: median gaps of 136 to 238 um.",
    method="""
1. S1 states the 1.2 mm thickness. The vault is an ellipsoidal shell of that thickness (the outer ellipsoid 27 x 36 x
   14 mm semi-axes, the inner one smaller by 1.2 mm), a mean-size palate (estimated).
2. The shell is trimmed to a prism over the arch outline 5.5 mm inside the tooth centers (the gingival margin), closed
   by a straight posterior border.
3. Three 2.6 x 3.4 x 1.1 mm occlusal rests sit on both first premolars and the left first molar, each joined by a
   1.8 mm minor connector and a post to the plate border.
""",
    section_suggestion="the plate is about 50 x 38 x 17 mm: print it whole on the T3 plate if the build height allows, "
                       "or the anterior half",
    print_note="""
Its thin 1.2 mm shell is well above FT-1's 0.40 mm line. The vault stands 17 mm tall, over T3's 11 mm, so print it
at about 0.68x on D40 or print the lower (anterior) half at full size; dental labs print palatal plates flat, as S1 did, or
tilted 45 deg. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, fw, HERE, tol=0.03, angtol=0.15)
