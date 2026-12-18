"""Laser-melted Remanium Star CoCr hyrax rapid palatal expander (Graf, Cornelis, Hauber Gameiro and Cattaneo 2017,
AJO-DO, and Graf 2017, APOS Trends Orthod). Reconstruction for digital-alloy-lab issue 580 (medical instruments).
The papers state the screw, the 0.05 mm bonding gap and that the clasps run palatally from the molars to the
deciduous canines; wire and ring sizes come from the same group's 2018 appliance. Everything else is estimated.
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
    Source("S1", "Computer-aided design and manufacture of hyrax devices: Can we really go digital? (Am J Orthod Dentofacial "
           "Orthop 152(6):870-874)", "Graf S, Cornelis MA, Hauber Gameiro G, Cattaneo PM", "2017",
           "https://doi.org/10.1016/j.ajodo.2017.06.016", "copyrighted, cited only",
           "Methods read through the pocketdentistry.com mirror: Remanium Star powder, direct laser melting, a 12 mm "
           "self-locking Forestadent screw (0.9 mm per turn) placed digitally, bonding gap 0.05 mm, electro polished; "
           "clasps run palatally from the molars to the deciduous canines; 9 mm expansion in three patients"),
    Source("S2", "Direct printed metal devices - the next level of computer-aided design and computer-aided manufacturing "
           "applications in the orthodontic care (APOS Trends Orthod 7(6):253-259)", "Graf S", "2017",
           "https://doi.org/10.4103/apos.apos_115_17", "CC BY-NC-SA 3.0 (cited only; no figure reproduced)",
           "Fig. 4 hyrax on the build plate, fig. 5 polished, fig. 6 design, fig. 7 laser-welding sites for the screw; "
           "Remanium Star CL (Co 60.5, Cr 28, W 9, Si 1.5 wt%); Forestadent Snaplock Expander, 12 mm"),
    S3, S5,
]
d = {
    "wire_dia": Dim(1.2, "S5 Methods (stated for the same group's printed appliance): connecting wires 1.2 mm; S1/S2 "
                         "give no wire size", "+-0.3 mm"),
    "ring_t": Dim(0.7, "S5 Methods (stated for the same group's printed appliance): circumferential ring 0.7 mm thick",
                  "+-0.2 mm"),
    "bond_gap": Dim(0.05, "S1 Methods (stated): bonding gap designed to be 0.05 mm", "exact"),
    "ring_h": Dim(3.5, "est.: occluso-gingival height of a molar ring, like a narrow band (not stated)", "+-1.0 mm"),
    "ring_z0": Dim(2.0, "est.: ring's occlusal edge 2 mm below the crown tip, in the middle third of the crown",
                   "+-1.0 mm"),
    "arch_w": Dim(52.0, "est.: mean maxillary arch (60 mm across the tooth centers, S3 sizes) scaled by 0.87 for the "
                        "young patients (mixed dentition) of S1; sets the molar-to-molar span", "+-4 mm"),
    "arch_d": Dim(36.5, "est.: mean arch depth (42 mm) scaled by 0.87 with the width", "+-3 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent (rounder front than a parabola)", "+-0.3", unit="-"),
    "screw_stroke": Dim(12.0, "S1 Methods (stated): 12 mm self-locking screw, 0.9 mm per full turn", "exact"),
    "screw_w": Dim(11.0, "est.: closed body of a 12 mm hyrax-type screw, transverse (bought part, drawn as a block)",
                   "+-25 %"),
    "screw_l": Dim(8.0, "est.: screw body front to back", "+-25 %"),
    "screw_t": Dim(3.6, "est.: screw body thickness", "+-25 %"),
    "screw_y": Dim(17.0, "est.: screw centered in the mid palate between canines and first molars", "+-3 mm"),
    "screw_zc": Dim(13.0, "est.: screw center about 2 mm below a palatal vault about 15 mm above the occlusal plane "
                          "at the first molars", "+-2 mm"),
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
g, rt, wd = v("bond_gap"), v("ring_t"), v("wire_dia")
z0, rh = v("ring_z0"), v("ring_h")
zm = z0 + rh / 2
ys, zs = v("screw_y"), v("screw_zc")
body = None
for s in (1, -1):
    x, y, a, md, bl, _ = teeth[(s, "first molar")]
    ring = ring_on_tooth(x, y, a, md, bl, g, rt, z0, rh)
    body = ring if body is None else body.union(ring)
    ta = math.radians(a)
    tx, ty = math.cos(ta), math.sin(ta)  # tangent pointing distally on this side
    u = md * 0.30
    off = (bl / 2 + g + rt) * math.sqrt(1 - (u / (md / 2 + g + rt)) ** 2) + wd / 2 - 0.3
    pm = inward(x - tx * u, y - ty * u, off)
    # clasp: palatal wire from the molar ring mesially along the premolars to the (deciduous) canine, bonded
    # on its palatal surface; the canine and premolars are the mean permanent sizes, standing in for the child's
    path = [(pm[0], pm[1], zm)]
    for nm in ("first premolar", "canine"):
        xt, yt, _, mdt, blt, _ = teeth[(s, nm)]
        e = inward(xt, yt, blt / 2 + g + wd / 2)
        path.append((e[0], e[1], zm))
    body = body.union(wire3d(path, wd))
    # back arm: screw (back corner) to the palatal face of the molar ring
    sc_back = (s * (v("screw_w") / 2 - 1.0), ys - v("screw_l") / 2 + 0.6, zs)
    pal = inward(x, y, bl / 2 + g + rt + wd / 2 - 0.3)
    mid = (0.55 * sc_back[0] + 0.45 * pal[0], 0.5 * sc_back[1] + 0.5 * pal[1] - 1.0, zm + 0.62 * (zs - zm))
    body = body.union(wire3d([sc_back, mid, (pal[0], pal[1], zm)], wd))
    # front arm: screw (front corner) to the clasp at the first premolar
    xp, yp, _, mdp, blp, _ = teeth[(s, "first premolar")]
    pp = inward(xp, yp, blp / 2 + g + wd / 2)
    sc_front = (s * (v("screw_w") / 2 - 1.0), ys + v("screw_l") / 2 - 0.6, zs)
    midf = (0.5 * sc_front[0] + 0.5 * pp[0], 0.5 * sc_front[1] + 0.5 * pp[1], zm + 0.62 * (zs - zm))
    body = body.union(wire3d([sc_front, midf, (pp[0], pp[1], zm)], wd))
screw = cq.Workplane("XY").box(v("screw_w"), v("screw_l"), v("screw_t")).translate((0, ys, zs))
body = body.union(screw)
shape = one_solid(body)

part = Part(
    slug="smile-graf-remanium-star-cocr-hyrax-rpe",
    name="Laser-melted Remanium Star CoCr hyrax rapid palatal expander (Graf et al. 2017)",
    catalog_id="smile-graf-remanium-star-cocr-hyrax-rpe", material="CoCr", process="LPBF (laser melting)",
    grade="D",
    grade_reason="S1 and S2 state the screw (12 mm, 0.9 mm per turn), the 0.05 mm bonding gap, the alloy and that the "
                 "clasps run palatally from the molars to the deciduous canines, and show the design (S1 fig. 1, S2 "
                 "fig. 6) without a scale or a size table. The wire diameter and ring thickness are taken from the "
                 "same group's 2018 printed appliance (S5); the arch, the ring height, the screw body size and "
                 "height and the arm paths are estimated. Most numbers are estimates, so D.",
    sources=S, dims=d,
    plausible=["the screw body as a plain 11 x 8 x 3.6 mm block (a bought Forestadent part, laser-welded in)",
               "the paths of the four screw arms (down the palatal slope to the molar ring and the clasp)",
               "the molar ring as an elliptical band of mean molar size, 3.5 mm tall, 0.7 mm thick",
               "the clasps run to the permanent canine position of a mean arch; the real patients had deciduous canines"],
    pins_down=["a 12 mm screw welded between two halves, each half a molar ring plus a palatal clasp to the canine "
               "region, 0.05 mm bonding gap (S1)",
               "round or near-round wire arms in laser-melted CoCr; the size class is a standard hyrax (about 60 mm "
               "wide and 24 mm long in plan)"],
    still_guessed=["the child's arch and palatal vault height", "the wire and ring cross-sections (taken from S5)",
                   "the screw body's size and position", "the real clasp outlines, which follow the tooth contours"],
    min_wall=rt, min_hole=wd, section_axis="y", section_at=teeth[(1, "first molar")][1] + 1.0, view=(0.3, -0.5, 1.6),
    role="A tooth-borne rapid palatal expander (hyrax type): the screw is turned (0.9 mm per full turn) to push the two "
         "halves apart and widen the palate. The frame, rings and clasps are printed in one laser-melting job from an "
         "intraoral scan, replacing soldered wire and fitted bands, and the screw is laser-welded in.",
    method="""
1. S1 and S2 give the alloy, the 12 mm screw, the 0.05 mm bonding gap and the layout: molar rings, palatal clasps to
   the canines, screw in the mid palate, four arms.
2. Teeth are mean maxillary crowns (S3) on a p = 2.6 arch scaled by 0.87 (52 x 36.5 mm) for the young patients.
3. Wire (1.2 mm) and ring (0.7 mm) sizes are taken from the same group's 2018 appliance (S5).
4. The screw body is a plain block in the mid palate; its arms run down the palatal slope to the molar rings and to
   the clasps at the first premolars.
""",
    section_suggestion="one molar ring with its clasp wire and the back arm (about 14 x 20 x 5 mm), at full size",
    print_note="""
The frame is about 60 x 24 mm in plan and 13 mm tall, so it does not fit FT-1's D40 plate at full size (36 mm across)
and is taller than T3's 11 mm. Print one half (a molar ring, its clasp and back arm) at full size on the D40 plate, or
the frame at about 0.7 scale lying flat on T3. The 0.7 mm ring wall and 1.2 mm wires are above FT-1's limits; wires
are long overhangs and need supports (S2 fig. 4 shows the appliance on its build plate). CoCr is the real alloy;
316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
