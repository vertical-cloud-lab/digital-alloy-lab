"""Digitally designed and manufactured printed tooth-borne expander (DDMPTBE), BEGO Wirobond C+ CoCr on a TRUMPF
Truprint 1000, from Georgieva, Emiliyanov, Krasteva and Krasteva 2026 (Applied Sciences 16(21):10980). The paper
states the round 1.5 mm arms, the 0.08 mm offset of rings and abutments and the quarter-turn 0.2 mm screw; the ring
sizes, screw body and arm paths are estimated. Reconstruction for digital-alloy-lab issue 580 (medical instruments).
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
    Source("S1", "Comparison of the Inclination Changes of the Upper First Molars Following Treatment with Two Types of Hyrax "
           "Tooth-Borne Expanders: 3D-Printed and Laboratory-Fabricated (Appl Sci 16(21):10980)",
           "Georgieva M, Emiliyanov E, Krasteva A, Krasteva S", "2026-11-05", "https://doi.org/10.3390/app162110980",
           "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods (full text read): both expanders share round 1.5 mm arms; offset of 0.08 mm for the rings and "
           "abutments; screw with a quarter-turn activation of 0.20 mm; anchorage on the first premolars and first "
           "molars (primary molars in younger patients); Wirobond C+ on a Truprint 1000; screw position planned "
           "in Exocad on the merged scan and CBCT; support elements removed after printing"),
    S3,
]
d = {
    "arm_dia": Dim(1.5, "S1 Methods (stated): round arms 1.5 mm in diameter", "+-0.05 mm"),
    "bond_gap": Dim(0.08, "S1 Methods (stated): 0.08 mm offset applied for the rings and abutments", "exact"),
    "ring_t": Dim(0.7, "est.: printed molar rings in comparable designs are 0.5-0.7 mm (S1 gives no thickness)",
                  "+-0.2 mm"),
    "ring_h": Dim(4.0, "est.: typical molar band height (not stated)", "+-1.0 mm"),
    "ring_z0": Dim(1.5, "est.: ring starts 1.5 mm below the crown tip", "+-1.0 mm"),
    "arch_w": Dim(56.0, "est.: mean adult maxillary arch width at the molars (60 mm, S3 sizes) scaled by 0.93 for "
                        "the mixed adolescent sample (not stated)", "+-4 mm"),
    "arch_d": Dim(39.0, "est.: mean arch depth (42 mm) scaled by 0.93", "+-3 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent", "+-0.3", unit="-"),
    "screw_stroke": Dim(13.0, "S1 Methods (stated): a 9-13 mm Leone screw for the conventional type; the printed "
                              "type uses a screw of the same family with 0.20 mm per quarter turn", "+-2 mm"),
    "screw_w": Dim(12.0, "est.: closed body of a 12-13 mm Leone-type hyrax screw, transverse (bought part)", "+-25 %"),
    "screw_l": Dim(8.0, "est.: screw body front to back", "+-25 %"),
    "screw_t": Dim(3.6, "est.: screw body thickness", "+-25 %"),
    "screw_y": Dim(14.0, "est.: screw centered between the premolar and molar rings in the mid palate", "+-3 mm"),
    "screw_zc": Dim(12.5, "est.: screw center about 2 mm below a palatal vault about 15 mm above the occlusal plane",
                    "+-2 mm"),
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
ys, zs = v("screw_y"), v("screw_zc")
body = None
for s in (1, -1):
    pals = {}
    for nm, sy in (("first molar", -1), ("first premolar", 1)):
        x, y, a, md, bl, _ = teeth[(s, nm)]
        ring = ring_on_tooth(x, y, a, md, bl, g, rt, z0, rh)
        body = ring if body is None else body.union(ring)
        pals[nm] = inward(x, y, bl / 2 + g + rt + wd / 2 - 0.4)
        # arm from the screw corner (back for the molar, front for the premolar) down the palatal slope to the ring
        sc = (s * (v("screw_w") / 2 - 1.2), ys + sy * (v("screw_l") / 2 - 0.8), zs)
        pal = pals[nm]
        mid = (0.5 * sc[0] + 0.5 * pal[0], 0.5 * sc[1] + 0.5 * pal[1], zm + 0.65 * (zs - zm))
        body = body.union(wire3d([sc, mid, (pal[0], pal[1], zm)], wd))
screw = cq.Workplane("XY").box(v("screw_w"), v("screw_l"), v("screw_t")).translate((0, ys, zs))
body = body.union(screw)
shape = one_solid(body)

part = Part(
    slug="georgieva-ddmptbe-printed-cocr-hyrax-expander",
    name="3D-printed CoCr tooth-borne hyrax expander (DDMPTBE; Georgieva et al. 2026; Wirobond C+, Truprint 1000)",
    catalog_id="georgieva-ddmptbe-printed-cocr-hyrax-expander", material="CoCrMo", process="LPBF (laser sintering per S1)",
    grade="D",
    grade_reason="S1 states the round 1.5 mm arm diameter, the 0.08 mm offset of rings and abutments, the screw "
                 "activation and the anchorage teeth (first premolars and first molars), and shows the design only "
                 "in photographs (fig. 2) with no scale. The ring thickness and height, the screw body and the arm "
                 "paths are estimated, as is the arch, so D.",
    sources=S, dims=d,
    plausible=["rings on both first premolars and both first molars, 0.7 mm thick, 4 mm tall (S1 does not give them)",
               "the screw body as a plain 12 x 8 x 3.6 mm block (a bought screw, welded or printed around)",
               "one 1.5 mm arm from each screw corner to the palatal face of the nearest ring, bent down the palatal slope"],
    pins_down=["round 1.5 mm arms and a 0.08 mm ring offset, four anchorage rings (premolars and molars) and a central "
               "screw (S1)"],
    still_guessed=["ring wall and height", "the screw's size and height in the palate", "arm routes and any extra "
                   "connecting bars", "the patient's arch (a scaled mean arch is used)"],
    min_wall=rt, min_hole=wd, section_axis="y", section_at=teeth[(1, "first molar")][1] + 1.0, view=(0.3, -0.5, 1.6),
    role="A tooth-borne rapid maxillary expander: a screw in the mid palate pushes two halves apart, each half anchored "
         "by rings on a first premolar and a first molar through 1.5 mm arms. The printed version takes screw position "
         "from the scan and CBCT and avoids the soldering and band fitting of the conventional hyrax.",
    method="""
1. S1 states round 1.5 mm arms, a 0.08 mm ring and abutment offset, and the anchorage teeth (first premolars and
   molars).
2. Mean crowns (S3) on a 56 x 39 mm arch place four elliptical rings of 0.7 mm wall and 4 mm height.
3. A plain screw block sits in the mid palate; each of its four corners is joined to the nearest ring by a 1.5 mm
   arm that follows the palatal slope.
""",
    section_suggestion="one molar ring with its arm (about 14 x 14 x 8 mm), at full size",
    print_note="""
The frame is wider than FT-1's D40 plate and too tall for T3 at full size; print one molar ring and arm at full size
on the D40 plate, or the frame at about 0.7 scale flat on T3. The 0.7 mm ring wall and 1.5 mm arms are well above
FT-1's limits; the arms are overhangs and need supports. CoCr is the real alloy; 316L or 17-4PH stand in.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
