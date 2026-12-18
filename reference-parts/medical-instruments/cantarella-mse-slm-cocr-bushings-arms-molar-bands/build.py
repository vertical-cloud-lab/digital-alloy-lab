"""Digitally planned CoCr maxillary skeletal expander (MSE) with printed miniscrew bushings, arms and molar bands, from
Cantarella, Karanxha, Zanata, Moschik, Torres, Savio, Del Fabbro and Moon 2021 (Med Devices 14:299-311). The paper
states the miniscrew size (1.8 mm, 11 or 13 mm long) and shows the printed components (fig. 4, 6, 15); bushing, arm and
band sizes are estimated. Reconstruction for digital-alloy-lab issue 580 (medical instruments).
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

S3 = Source("S3", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)",
            "Nelson SJ", "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
            "mean crown sizes (MAX_TEETH, MAND_TEETH in _lib/dental.py) used to place and size the rings")
S5 = Source("S5", "CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod "
            "Dentofacial Orthop 154(6):877-882)", "Graf S, Vasudavan S, Wilmes B", "2018",
            "https://doi.org/10.1016/j.ajodo.2018.07.013", "copyrighted, cited only",
            "same group and process: 1.2 mm connecting wires, 0.7 mm molar ring, 0.05 mm bonding space, 2 x 9 mm "
            "mini-implants, flat rings on the implant necks; used as the analog for sizes this paper does not state")

S = [
    Source("S1", "Digital planning and manufacturing of maxillary skeletal expander for patients with thin palatal bone "
           "(Med Devices Evid Res 14:299-311)", "Cantarella D, Karanxha L, Zanata P, Moschik C, Torres A, Savio G, "
           "Del Fabbro M, Moon W", "2021-10-07", "https://doi.org/10.2147/MDER.S331127", "CC BY-NC 3.0 (cited only; "
           "no figure reproduced)",
           "Text as summarized in the catalog row: miniscrews 1.8 mm diameter, 11 mm (MSE) or 13 mm (extra) long; "
           "palatal bone under 2 mm at the insertion sites in case 1; Mediloy S-Co (Bego) on a Mysint 100 (Sisma) "
           "LPBF machine; fig. 4 bushing and miniscrew design, fig. 6 CAD components (MSE body, bushing, pin, arms, "
           "molar band), figs. 14-15 anterior bushing and finished appliance. The full text was not available to "
           "this run, so bushing, arm and band sizes are estimates from the catalog's notes and a comparable ring "
           "for 2.0 mm miniscrews"),
    Source("S2", "Efficacy of miniscrew-assisted rapid palatal expansion (MARPE) in late adolescents and adults with "
           "the Dutch Maxillary Expansion Device (Clin Oral Investig 26:6253-6263)",
           "Kapetanovic A, Odrosslij BMMJ, Baan F, Berge SJ, Noverraz RRM, Schols JGJH, Xi T", "2022",
           "https://doi.org/10.1007/s00784-022-04577-9", "CC BY 4.0 (cited only; no figure reproduced)",
           "analog only: printed CoCr connector ring for 2.0 mm miniscrews, ID 2.2 mm, OD 3.6 mm, 1.8 mm tall"),
    S3,
]
d = {
    "screw_dia": Dim(1.8, "S1 text (stated): miniscrews 1.8 mm in diameter", "exact"),
    "screw_len": Dim(11.0, "S1 text (stated): 11 mm miniscrews (13 mm for the extra ones); not part of the appliance",
                     "exact"),
    "bushing_od": Dim(3.6, "est.: same role as the D-MED connector ring (S2, OD 3.6 mm); not stated in S1", "+-30 %"),
    "bushing_id": Dim(2.0, "est.: clears a 1.8 mm miniscrew by 0.1 mm a side", "+-10 %"),
    "bushing_h": Dim(3.0, "est.: bushing seat height above the body wing (S1 fig. 4 shows a short cylinder)", "+-1 mm"),
    "arm_dia": Dim(1.5, "est.: printed round arm, as in the other printed expanders (S1 gives none)", "+-40 %"),
    "ring_t": Dim(0.6, "est.: printed molar band 0.5-0.7 mm", "+-0.2 mm"),
    "bond_gap": Dim(0.05, "est.: usual printed bonding gap of the group's other appliances (not stated)", "+-0.03 mm"),
    "ring_h": Dim(4.0, "est.: molar band height", "+-1 mm"),
    "ring_z0": Dim(1.5, "est.: band starts 1.5 mm below the crown tip", "+-1 mm"),
    "arch_w": Dim(56.0, "est.: adult maxillary arch width (mean 60 mm, S3, scaled 0.93)", "+-4 mm"),
    "arch_d": Dim(39.0, "est.: adult arch depth (42 mm scaled 0.93)", "+-3 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent", "+-0.3", unit="-"),
    "body_w": Dim(11.0, "est.: closed MSE screw body, transverse (bought screw, drawn as a block)", "+-25 %"),
    "body_l": Dim(7.0, "est.: screw body front to back", "+-25 %"),
    "body_t": Dim(3.5, "est.: screw body thickness", "+-25 %"),
    "body_y": Dim(12.0, "est.: body at the second premolar to first molar level of the posterior palate", "+-3 mm"),
    "body_zc": Dim(13.0, "est.: body sits on the thin (under 2 mm) palatal vault about 15 mm above the occlusal plane",
                   "+-2 mm"),
    "wing_x": Dim(7.5, "est.: miniscrew axes about 7.5 mm either side of the suture, two per side (4 miniscrews)",
                  "+-1.5 mm"),
    "wing_dy": Dim(4.5, "est.: the two miniscrews of a side about 9 mm apart front to back", "+-1.5 mm"),
    "wing_t": Dim(1.5, "est.: wing plate thickness", "+-0.5 mm"),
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
    """Elliptical ring around a crown of md x bl (md axis along the arch tangent ang), gap inside, t thick."""
    outer = cq.Workplane("XY").ellipse(md / 2 + gap + t, bl / 2 + gap + t).extrude(h)
    inner = cq.Workplane("XY").workplane(offset=-0.1).ellipse(md / 2 + gap, bl / 2 + gap).extrude(h + 0.2)
    return outer.cut(inner).rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, z0))


def make_arch(tooth_list, W, Dp, P):
    teeth = {(s, n): (x, y, a, md, bl, h) for s, n, x, y, a, md, bl, h, t in
             dental.place_teeth_on_arch(tooth_list, W, Dp, P)}

    def inward(x, y, dist):
        """Point dist mm toward the inside (palatal or lingual side) of the arch from (x, y)."""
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

W, Dp, P = v("arch_w"), v("arch_d"), v("arch_p")
teeth, inward = make_arch(dental.MAX_TEETH, W, Dp, P)
g, rt, wd = v("bond_gap"), v("ring_t"), v("arm_dia")
z0, rh = v("ring_z0"), v("ring_h")
zm = z0 + rh / 2
ys, zs = v("body_y"), v("body_zc")
bo, bi, bh = v("bushing_od") / 2, v("bushing_id") / 2, v("bushing_h")
body = cq.Workplane("XY").box(v("body_w"), v("body_l"), v("body_t")).translate((0, ys, zs))
for s in (1, -1):
    wx = s * v("wing_x")
    for sy in (1, -1):
        by = ys + sy * v("wing_dy")
        # wing plate from the body to the bushing, then the bushing (vertical, axis along the miniscrew)
        x0 = s * (v("body_w") / 2 - 1.0)
        plate = cq.Workplane("XY").box(abs(wx - x0) + bo, 2 * bo, v("wing_t")).translate(((wx + x0) / 2 + s * bo / 2 * 0, by,
                                                                                         zs - v("body_t") / 2 + v("wing_t") / 2))
        bush = (cq.Workplane("XY").circle(bo).circle(bi).extrude(bh).translate((wx, by, zs - v("body_t") / 2)))
        solid_bush = cq.Workplane("XY").circle(bo).extrude(bh).translate((wx, by, zs - v("body_t") / 2))
        plate = plate.cut(cq.Workplane("XY").circle(bi).extrude(10).translate((wx, by, zs - 3)))
        body = body.union(plate).union(bush)
    # arm from the rear wing, down the palatal slope, to the first molar band
    x, y, a, md, bl, _ = teeth[(s, "first molar")]
    ring = ring_on_tooth(x, y, a, md, bl, g, rt, z0, rh)
    body = body.union(ring)
    pal = inward(x, y, bl / 2 + g + rt + wd / 2 - 0.4)
    st = (wx, ys - v("wing_dy") - bo + 0.2, zs - v("body_t") / 2 + v("wing_t") / 2)
    mid = (0.5 * st[0] + 0.5 * pal[0], 0.5 * st[1] + 0.5 * pal[1], zm + 0.6 * (st[2] - zm))
    body = body.union(wire3d([st, mid, (pal[0], pal[1], zm)], wd))
shape = one_solid(body)

part = Part(
    slug="cantarella-mse-slm-cocr-bushings-arms-molar-bands",
    name="Digitally planned CoCr maxillary skeletal expander with printed bushings, arms and molar bands "
         "(Cantarella et al. 2021; Mediloy S-Co, Mysint 100)",
    catalog_id="cantarella-mse-slm-cocr-bushings-arms-molar-bands", material="CoCr", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the 1.8 mm miniscrew diameter and the 11 and 13 mm lengths and shows the components in "
                 "figures (fig. 4, 6, 15) without a scale. The full text was not read by this run, so the bushing, wing, "
                 "arm and band sizes are estimates from a comparable printed ring and the group's other expanders, and "
                 "the layout is a plausible MSE arrangement (four bushings flanking the screw body, arms to the first "
                 "molar bands). Most numbers are estimates, so D.",
    sources=S, dims=d,
    plausible=["the screw body as a plain 11 x 7 x 3.5 mm block (a bought MSE screw)",
               "four wing plates and 3.6/2.0 mm bushings flanking the body (positions estimated)",
               "1.5 mm arms from the rear wings to the first molar bands; elliptical 0.6 mm bands",
               "the anterior bushing of S1's figs. 14-15 (a later variant) is not drawn"],
    pins_down=["four miniscrew bushings for 1.8 mm screws, arms and molar bands printed in CoCr and joined to an MSE "
               "screw body (S1)"],
    still_guessed=["bushing, wing, arm and band dimensions", "the body's size and position in the palate",
                   "the patient's arch (scaled mean arch)"],
    min_wall=(v("bushing_od") - v("bushing_id")) / 2, min_hole=v("bushing_id"), section_axis="x",
    section_at=v("wing_x"), view=(0.3, -0.5, 1.6),
    role="A skeletal rapid palatal expander for patients whose palatal bone is thin (under 2 mm in case 1): the "
         "body's four bushings guide 1.8 mm miniscrews into the palate and the arms and molar bands add tooth "
         "support. Printing the bushings with the arms lets the miniscrew angle and depth be planned digitally.",
    method="""
1. S1 gives the miniscrew size (1.8 mm, 11 or 13 mm) and the component list: body, bushings, pins, arms, molar bands.
2. A mean adult arch (S3, 56 x 39 mm) places the first molar bands (0.6 mm wall, 4 mm tall).
3. A plain screw body sits between the premolars and molars on the palatal vault; four wing plates carry 3.6/2.0 mm
   bushings (size from the D-MED printed ring, S2) at about 7.5 mm either side of the suture.
4. 1.5 mm arms run from the rear wings down the palatal slope to the bands.
""",
    section_suggestion="one wing with its bushing and the body end (about 12 x 10 x 7 mm), at full size",
    print_note="""
The appliance is about 56 mm wide, so it does not fit the D40 plate at full size and is taller than T3's 11 mm; print
one bushing wing and a part of the body at full size on the D40 plate, or the whole at about 0.7 scale flat on T3. The
0.8 mm bushing wall and 2.0 mm bore are above FT-1's limits, but a 2.0 mm bore will close up a bit as printed: ream it.
316L or 17-4PH stand in for CoCr.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
