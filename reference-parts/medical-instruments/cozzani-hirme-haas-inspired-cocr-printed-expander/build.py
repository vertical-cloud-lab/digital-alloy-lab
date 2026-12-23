"""Haas-inspired rapid maxillary expander (HIRME) made completely of laser-melted CoCr, with a metal palatal shield in
place of Haas's acrylic pads (Cozzani et al. 2020, Materials). Two half-shields lie on the palate, arms join them to
support splints on the primary canines and first and second primary molars, and a Forestadent palatal split screw is
laser-welded between the halves. Reconstruction for digital-alloy-lab issue 580 (medical instruments).
S1 states the layout, the screw model, the 1.2 mm buccal tubes and the process but no other size, so this is grade D.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import ortho  # noqa: E402

S = [
    Source("S1", "A new proposal: a digital flow for the construction of a Haas-inspired rapid maxillary expander "
           "(HIRME) (Materials 13(13):2898)", "Cozzani M, Nucci L, Lupini D, Dolatshahizand H, Fazeli D, Barzkar E, "
           "Naeini E, Jamilian A", "2020", "https://doi.org/10.3390/ma13132898", "CC BY 4.0 (cited only; no figure "
           "reproduced)",
           "a sintered metal device (DMLS/SLM) made completely of cobalt-chrome; fig. 2: (a) shield design, (b) "
           "support structures built on the deciduous teeth (second and first deciduous molars and deciduous "
           "canines), (c) arms connecting the shield to the support structures, (d) shield with support surfaces "
           "for the screw, (e) final device; Forestadent palatal split screw type 'S' 169-1323 laser-welded at its "
           "designed site; optional hooks on the deciduous canines and 1.2 mm-diameter buccal tubes on the "
           "deciduous second molars; splints cemented with glass ionomer; finished with cutters and rubber "
           "points and polished; the authors suggest a future shield be less extensive and bulky"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (primary-teeth measurement table)",
           "Nelson SJ", "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean maxillary primary crowns (mesiodistal x labiolingual x crown height, mm): central incisor 6.5 x 5.0 "
           "x 6.0, lateral 5.1 x 4.0 x 5.6, canine 7.0 x 7.0 x 6.5, first molar 7.3 x 8.5 x 5.1, second molar 8.2 "
           "x 10.0 x 5.7"),
]
PRIMARY_MAX = [("central incisor", 6.5, 5.0, 6.0), ("lateral incisor", 5.1, 4.0, 5.6), ("canine", 7.0, 7.0, 6.5),
               ("first molar", 7.3, 8.5, 5.1), ("second molar", 8.2, 10.0, 5.7)]
d = {
    "shield_t": Dim(1.0, "est.: shield thickness (S1 gives none; it calls the first design bulky)", "+-50 %"),
    "shield_gap": Dim(0.3, "est.: shield stands 0.3 mm off the palatal mucosa (Haas-type: it bears on the palate)",
                      "+-0.3 mm"),
    "mid_gap": Dim(3.0, "est.: gap between the half-shields at the midline, opened by the screw", "+-1 mm"),
    "shield_margin": Dim(3.0, "est.: shield edge 3 mm short of the teeth's palatal gingival margin, bridged by arms",
                         "+-1 mm"),
    "arm_dia": Dim(1.5, "est.: arm diameter (S1 gives none)", "+-40 %"),
    "splint_t": Dim(0.8, "est.: support splint wall thickness, palatal and occlusal", "+-0.3 mm"),
    "splint_gap": Dim(0.1, "est.: cement space under the splints (glass ionomer, S1)", "+-0.05 mm"),
    "splint_h": Dim(3.5, "est.: palatal splint height from the occlusal plane", "+-1 mm"),
    "screw_w": Dim(10.0, "est.: screw body width across the midline (Forestadent type S 169-1323; size not stated)",
                   "+-25 %"),
    "screw_l": Dim(7.0, "est.: screw body front to back", "+-25 %"),
    "screw_t": Dim(3.5, "est.: screw body thickness", "+-25 %"),
    "arch_w": Dim(44.0, "est.: primary maxillary arch across the tooth centers (S2 crown sizes; intermolar about "
                        "40-44 mm)", "+-4 mm"),
    "arch_d": Dim(26.0, "est.: primary arch depth", "+-3 mm"),
    "arch_p": Dim(2.4, "est.: arch-form exponent", "+-0.3", unit="-"),
    "gm_z": Dim(6.5, "est.: palatal gingival margin 6.5 mm above the occlusal plane", "+-1 mm"),
    "vault_h": Dim(8.0, "est.: palatal vault 8 mm above the gingival margins at the midline (a child's palate)",
                   "+-2 mm"),
}
v = lambda k: float(d[k].value)

W, Dp, P = v("arch_w"), v("arch_d"), v("arch_p")
teeth, inward = ortho.make_arch(PRIMARY_MAX, W, Dp, P)
sup_names = ("canine", "first molar", "second molar")
# palatal gingival margin, x as a function of y, from the supported teeth (right side, x > 0)
gm = sorted((inward(teeth[(1, n)][0], teeth[(1, n)][1], teeth[(1, n)][4] / 2)[::-1]) for n in sup_names)  # (y, x)
gm_y, gm_x = np.array([g[0] for g in gm]), np.array([g[1] for g in gm])


def x_gm(y):
    return float(np.interp(y, gm_y, gm_x))


def palate_z(x, y):
    xg = x_gm(y)
    return v("gm_z") + v("vault_h") * max(0.0, 1 - (abs(x) / xg) ** 2)


# ---- half-shields: lofted sections in planes y = const ----
y0s, y1s = gm_y.min() - 1.0, gm_y.max() + 0.5
ys = np.linspace(y0s, y1s, 7)
st, sg = v("shield_t"), v("shield_gap")


def section(y, side):
    x_in, x_out = v("mid_gap") / 2, x_gm(y) - v("shield_margin")
    xs = np.linspace(x_in, x_out, 9)
    top = [(side * x, y, palate_z(x, y) - sg) for x in xs]
    bot = [(side * x, y, palate_z(x, y) - sg - st) for x in xs[::-1]]
    pts = top + bot
    return cq.Wire.makePolygon([cq.Vector(*p) for p in pts], close=True)


body = None
for side in (1, -1):
    wires = [section(y, side) for y in ys]
    sh = cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True))
    body = sh if body is None else body.union(sh)

# ---- support splints on c, d, e: palatal pad plus occlusal cover, one piece per side ----
spt, spg = v("splint_t"), v("splint_gap")
for side in (1, -1):
    for n in sup_names:
        x, y, a, md, bl, h = teeth[(side, n)]
        sgn = ortho.inward_sign(x, y, a, inward)
        pad = ortho.pad_on_tooth(x, y, a, md + 0.4, bl, spg, spt, -spt, v("splint_h") + spt, sgn, keep=0.55)
        cover = (cq.Workplane("XY").ellipse(md / 2 + spg + spt + 0.2, bl / 2 + spg + spt).extrude(spt)
                 .rotate((0, 0, 0), (0, 0, 1), a).translate((x, y, -spt)))
        body = body.union(pad).union(cover)
# ---- arms: shield edge to the palatal face of each supported tooth ----
ad = v("arm_dia")
for side in (1, -1):
    for n in sup_names:
        x, y, a, md, bl, h = teeth[(side, n)]
        p_t = inward(x, y, bl / 2 + spg + spt + ad / 2 - 0.4)
        yy = min(max(p_t[1], y0s + 0.8), y1s - 0.8)
        xe = x_gm(yy) - v("shield_margin") + 0.3
        p_s = (side * xe, yy, palate_z(xe, yy) - sg - st / 2)
        mid = (0.5 * (p_s[0] + p_t[0]), 0.5 * (p_s[1] + p_t[1]), 0.5 * (p_s[2] + v("splint_h") * 0.6) + 0.8)
        body = body.union(ortho.wire3d([p_s, mid, (p_t[0], p_t[1], v("splint_h") * 0.6)], ad))
# ---- screw across the midline under the shields ----
ysc = teeth[(1, "first molar")][1]
zsc = palate_z(v("mid_gap") / 2 + 2.0, ysc) - sg - st - v("screw_t") / 2 + 0.6
screw = cq.Workplane("XY").box(v("screw_w"), v("screw_l"), v("screw_t")).translate((0, ysc, zsc))
body = body.union(screw)
shape = ortho.one_solid(body)

part = Part(
    slug="cozzani-hirme-haas-inspired-cocr-printed-expander",
    name="Haas-inspired rapid maxillary expander (HIRME), all laser-melted CoCr with a metal palatal shield "
         "(Cozzani et al. 2020)",
    catalog_id="cozzani-hirme-haas-inspired-cocr-printed-expander", material="CoCr", process="DMLS/SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the layout (a shield, support splints on the primary canines and first and second "
                 "primary molars, arms between them, a Forestadent type S split screw welded to support surfaces on "
                 "the shield), the 1.2 mm buccal tubes, the alloy and the process, and shows the CAD steps in fig. 2 "
                 "without a scale. No other size is given: the shield, splints, arms and screw body are estimated "
                 "on a mean primary arch (S2 crown sizes), so D.",
    sources=S, dims=d,
    plausible=["the palate (a 6.5 mm gingival margin and an 8 mm vault) and the shield following it 0.3 mm off",
               "the shield's outline: two halves 3 mm apart at the midline, from the primary canine to behind the "
               "second primary molar, ending 3 mm short of the teeth", "one 1.5 mm arm per supported tooth",
               "the splints as palatal pads with occlusal covers, 0.8 mm thick",
               "the screw body as a 10 x 7 x 3.5 mm block under the shields",
               "the optional buccal tubes and canine hooks are not drawn"],
    pins_down=["a one-piece printed CoCr Haas-type expander: shield, supports on c, d and e, arms, screw site (S1)",
               "screw: Forestadent palatal split screw type S 169-1323, laser-welded (S1)"],
    still_guessed=["every size of the shield, splints and arms", "the child's arch and palate"],
    min_wall=spt, min_hole=None, section_axis="y", section_at=float(teeth[(1, "first molar")][1]),
    view=(0.45, 1.0, -0.75),
    role="A rapid maxillary expander for a child in the primary or early mixed dentition: turning the split screw "
         "opens the midpalatal suture, and the Haas-type shield spreads part of the force onto the palate as well "
         "as the teeth. S1 replaces Haas's acrylic pads with a printed metal shield so the whole device is one "
         "polished CoCr piece, which is more hygienic.",
    method="""
1. S1 gives the layout and the screw but no sizes. The primary teeth are S2's mean crowns on a 44 x 26 mm arch.
2. The palate is drawn from the teeth's palatal gingival margins (6.5 mm above the occlusal plane) rising 8 mm to the
   midline. Each half-shield is a 1.0 mm plate lofted through seven sections that follow it 0.3 mm off, from 1.5 mm
   beside the midline to 3 mm short of the teeth, from the canine to behind the second primary molar.
3. Each supported tooth (c, d, e) carries a splint: a 0.8 mm palatal pad 3.5 mm tall and an occlusal cover, over a
   0.1 mm cement space. A 1.5 mm arm joins each pad to the shield's edge.
4. The screw is a 10 x 7 x 3.5 mm block across the midline gap at the first primary molars, just under the shields.
""",
    section_suggestion="one half (shield, three splints and arms) at full size, about 22 x 25 x 15 mm, on the D40 plate",
    print_note="""
The device is about 45 mm across, 26 mm front to back and 15 mm tall, so it does not fit an FT-1 bed at full size;
one half fits the D40 plate (35.8 mm circle, 15 mm tall) standing on its splints. The 1.0 mm shield and 0.8 mm splints
are above FT-1's thresholds. The shield is a broad, thin, curved plate, a good warping test, and needs supports
under it. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
