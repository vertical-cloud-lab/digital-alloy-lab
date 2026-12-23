"""Laser-melted CoCr hybrid hyrax (two palatal mini-implants plus the first molars), from Graf, Vasudavan and Wilmes
2018 (AJO-DO). Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices).
The paper states the wire diameter, the molar ring thickness, the bonding space, the implant size, the screw and the
build envelope; the layout on the palate is drawn on a mean maxillary arch scaled to that envelope.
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
    Source("S1", "CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod "
           "Dentofacial Orthop 154(6):877-882)", "Graf S, Vasudavan S, Wilmes B", "2018",
           "https://doi.org/10.1016/j.ajodo.2018.07.013", "copyrighted, cited only",
           "Methods (read through the pocketdentistry.com mirror): 2 PSM mini-implants 2 mm x 9 mm in the anterior "
           "hard palate; neck connections 'a round flat ring with the same height and diameter as the neck of the "
           "implant'; connecting wires 1.2 mm between bonding site, implant head and screw; molar bands replaced by a "
           "circumferential ring 0.7 mm thick, 0.05 mm bonding space, extended palatally with an arm to the second "
           "premolar and the second molar; Forestadent screw, 12 mm, 0.9 mm/turn, welded in; Remanium Star CoCr on a "
           "Concept Laser unit (9 x 9 x 8 cm, 110 W, 25 um layers); 'a build volume of 6 x 3 x 2 cm' per appliance. "
           "Fig. 3A as built with support sticks, 3B before and after polishing"),
    Source("S2", "Efficacy of miniscrew-assisted rapid palatal expansion (MARPE) in late adolescents and adults with "
           "the Dutch Maxillary Expansion Device (Clin Oral Investig 26:6253-6263)",
           "Kapetanovic A, Odrosslij BMMJ, Baan F, Berge SJ, Noverraz RRM, Schols JGJH, Xi T", "2022",
           "https://doi.org/10.1007/s00784-022-04577-9", "CC BY 4.0 (cited only; no figure reproduced)",
           "analog only: the printed CoCr connector ring of another appliance for 2.0 mm PSM miniscrews, "
           "ID 2.2 mm, OD 3.6 mm, 1.8 mm tall, used as the estimate for the implant-neck rings"),
    Source("S3", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)",
           "Nelson SJ", "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean maxillary crown sizes (MAX_TEETH in _lib/dental.py) used to place and size the rings"),
]
d = {
    "wire_dia": Dim(1.2, "S1 Methods (stated): connecting wires 1.2 mm", "+-0.05 mm"),
    "ring_t": Dim(0.7, "S1 Methods (stated): circumferential molar ring 0.7 mm thick", "+-0.05 mm"),
    "bond_gap": Dim(0.05, "S1 Methods (stated): ring 0.05 mm (bonding space) from the tooth", "+-0.01 mm"),
    "ring_h": Dim(3.5, "est.: occluso-gingival height of the molar ring, like a narrow molar band (not stated)",
                  "+-1.0 mm"),
    "ring_z0": Dim(2.0, "est.: ring's occlusal edge 2 mm above the occlusal plane, in the middle third of the crown",
                   "+-1.0 mm"),
    "arch_w": Dim(54.0, "est.: mean adult maxillary arch (60 mm across the tooth centers, S3 sizes) scaled by 0.9 so "
                        "the molar rings span the stated 60 mm of S1's 6 x 3 x 2 cm envelope", "+-3 mm"),
    "arch_d": Dim(38.0, "est.: mean adult arch depth (42 mm) scaled by 0.9 with the width", "+-3 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent (rounder front than a parabola)", "+-0.3", unit="-"),
    "implant_dia": Dim(2.0, "S1 Methods (stated): mini-implants 2 mm diameter", "exact"),
    "implant_len": Dim(9.0, "S1 Methods (stated): mini-implants 9 mm long (not part of the printed appliance)", "exact"),
    "implant_x": Dim(4.0, "est.: paramedian, one implant each side of the suture (a hyrax must split them), "
                          "about 4 mm from the midline", "+-1.5 mm"),
    "implant_y": Dim(27.0, "est.: anterior palate at the canine to first premolar level (the 'T-zone'), set so the "
                           "appliance is about 30 mm long as S1's envelope states", "+-3 mm"),
    "neck_ring_id": Dim(2.2, "est.: S1 says the ring matches the implant neck; ID taken from S2's printed ring for "
                             "2.0 mm PSM miniscrews", "+-0.3 mm"),
    "neck_ring_od": Dim(3.6, "est.: from S2's printed ring (OD 3.6 mm)", "+-0.5 mm"),
    "neck_ring_h": Dim(1.8, "est.: from S2's printed ring (1.8 mm tall); S1: 'same height ... as the neck'",
                       "+-0.5 mm"),
    "neck_ring_z0": Dim(13.0, "est.: implant necks about 1-2 mm above the anterior palatal mucosa, which is about "
                              "11-12 mm above the occlusal plane at the canine to premolar level", "+-2 mm"),
    "screw_stroke": Dim(12.0, "S1 Methods (stated): Forestadent screw, 12 mm expansion, 0.9 mm per turn", "exact"),
    "screw_w": Dim(11.0, "est.: closed body of a 12 mm hyrax-type screw, transverse (bought part, drawn as a block)",
                   "+-25 %"),
    "screw_l": Dim(8.0, "est.: screw body front to back", "+-25 %"),
    "screw_t": Dim(3.6, "est.: screw body thickness", "+-25 %"),
    "screw_y": Dim(17.0, "est.: screw centered in the midpalate between the implants and the first molars",
                   "+-3 mm"),
    "screw_zc": Dim(13.5, "est.: screw center about 2 mm below a palatal vault about 17 mm above the occlusal plane "
                          "at the molars", "+-2 mm"),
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
    """Elliptical ring around a crown of md x bl (its md axis along the arch tangent ang), gap inside, t thick."""
    outer = cq.Workplane("XY").ellipse(md / 2 + gap + t, bl / 2 + gap + t).extrude(h)
    inner = cq.Workplane("XY").workplane(offset=-0.1).ellipse(md / 2 + gap, bl / 2 + gap).extrude(h + 0.2)
    return outer.cut(inner).rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, z0))


W, Dp, P = v("arch_w"), v("arch_d"), v("arch_p")
teeth = {(s, n): (x, y, a, md, bl, h) for s, n, x, y, a, md, bl, h, t in dental.place_teeth_on_arch(dental.MAX_TEETH, W, Dp, P)}


def inward(x, y, dist):
    """Point dist mm toward the inside (palatal side) of the arch from (x, y)."""
    t = 2 * x / W
    e = 1e-4
    xa, ya = dental.arch_point(t - e, W, Dp, P)
    xb, yb = dental.arch_point(t + e, W, Dp, P)
    L = math.hypot(xb - xa, yb - ya)
    nx, ny = (yb - ya) / L, -(xb - xa) / L
    return x + dist * nx, y + dist * ny


g, rt, wd = v("bond_gap"), v("ring_t"), v("wire_dia")
z0, rh = v("ring_z0"), v("ring_h")
zm = z0 + rh / 2
body = None
for s in (1, -1):
    x, y, a, md, bl, _ = teeth[(s, "first molar")]
    ring = ring_on_tooth(x, y, a, md, bl, g, rt, z0, rh)
    body = ring if body is None else body.union(ring)
    # palatal extension arms along the second premolar and the second molar (bonding sites)
    ta = math.radians(a)
    tx, ty = math.cos(ta), math.sin(ta)  # tangent, pointing distally along this side of the arch
    u = md * 0.30  # the arms leave the ring 0.3 x md mesial and distal of the crown center
    off = (bl / 2 + g + rt) * math.sqrt(1 - (u / (md / 2 + g + rt)) ** 2) + wd / 2 - 0.3  # half buried in the ring
    pm, pd = inward(x - tx * u, y - ty * u, off), inward(x + tx * u, y + ty * u, off)
    x5, y5, _, md5, bl5, _ = teeth[(s, "second premolar")]
    x7, y7, _, md7, bl7, _ = teeth[(s, "second molar")]
    e5 = inward(x5, y5, bl5 / 2 + g + wd / 2)
    e7 = inward(x7, y7, bl7 / 2 + g + wd / 2)
    body = body.union(wire3d([(pm[0], pm[1], zm), (e5[0], e5[1], zm)], wd))
    body = body.union(wire3d([(pd[0], pd[1], zm), (e7[0], e7[1], zm)], wd))
    # back arm: screw to the palatal face of the molar ring, following the palatal slope
    ys, zs = v("screw_y"), v("screw_zc")
    sc_back = (s * (v("screw_w") / 2 - 1.0), ys - v("screw_l") / 2 + 0.6, zs)
    pal = inward(x, y, bl / 2 + g + rt + wd / 2 - 0.3)
    mid = (0.55 * sc_back[0] + 0.45 * pal[0], 0.5 * sc_back[1] + 0.5 * pal[1] - 1.0, zm + 0.62 * (zs - zm))
    body = body.union(wire3d([sc_back, mid, (pal[0], pal[1], zm)], wd))
    # front arm: screw to the implant-neck ring
    xi, yi = s * v("implant_x"), v("implant_y")
    ro, ri, hz, zi = v("neck_ring_od") / 2, v("neck_ring_id") / 2, v("neck_ring_h"), v("neck_ring_z0")
    nr = (cq.Workplane("XY").circle(ro).circle(ri).extrude(hz).translate((xi, yi, zi)))
    body = body.union(nr)
    sc_front = (s * (v("screw_w") / 2 - 1.0), ys + v("screw_l") / 2 - 0.6, zs)
    body = body.union(wire3d([sc_front, (xi + s * 0.6, yi - ro + 0.2, zi + hz / 2)], wd))
screw = cq.Workplane("XY").box(v("screw_w"), v("screw_l"), v("screw_t")).translate((0, v("screw_y"), v("screw_zc")))
body = body.union(screw)
sols = body.solids().vals()
assert len(sols) == 1, f"{len(sols)} separate solids"
shape = cq.Workplane("XY").add(sols[0])

part = Part(
    slug="graf-vasudavan-wilmes-cocr-hybrid-hyrax-mini-implant",
    name="Laser-melted CoCr hybrid hyrax on two palatal mini-implants and the first molars (Graf, Vasudavan and "
         "Wilmes 2018; Remanium Star, Concept Laser)",
    catalog_id="graf-vasudavan-wilmes-cocr-hybrid-hyrax-mini-implant", material="CoCr", process="LPBF (laser melting)",
    grade="D",
    grade_reason="the elements' sizes are stated in S1 (1.2 mm wires, a 0.7 mm circumferential molar ring 0.05 mm off "
                 "the tooth, 2 x 9 mm mini-implants, a 12 mm screw) and so is the 6 x 3 x 2 cm envelope per appliance, "
                 "but not the layout: the ring positions come from mean tooth sizes on an arch scaled to the stated "
                 "60 mm width, and the implant and screw positions, the screw body, the ring height, the neck-ring "
                 "size (taken from another printed appliance, S2) and the arms' paths are estimated. Most numbers are "
                 "estimates, so D, with stated cross-sections. Fig. 3B (a low-resolution close-up) was viewed but "
                 "has no scale.",
    sources=S, dims=d,
    plausible=["the screw body as a plain 11 x 8 x 3.6 mm block (a bought Forestadent part, welded in; drawn only "
               "to join the halves and show its size)",
               "the paths of the four 1.2 mm arms (screw to rings, screw to implant necks)",
               "the implant-neck rings as plain 2.2/3.6 mm rings, 1.8 mm tall",
               "the molar ring as an elliptical band of mean molar size, 3.5 mm tall"],
    pins_down=["1.2 mm round wires, a 0.7 mm molar ring 0.05 mm off the tooth, palatal extension arms to the second "
               "premolar and second molar, two neck rings for 2 mm mini-implants in the anterior palate and a "
               "welded-in 12 mm screw (S1)",
               "the size class: about 60 x 30 mm in plan (S1's 6 x 3 x 2 cm build volume per appliance)"],
    still_guessed=["the patient's arch (mean tooth sizes on a 54 x 38 mm arch) and the palatal vault height",
                   "where exactly the mini-implants sit and how far the neck rings stand above the mucosa",
                   "the screw body's size and height above the occlusal plane",
                   "whether the envelope's 2 cm height includes the support sticks; the model is 13.3 mm tall",
                   "the real ring and arm outlines: S1 fig. 3B shows them following the tooth and palate contours "
                   "with irregular, organic edges, where the model uses plain ellipses and straight wires"],
    min_wall=v("ring_t"), min_hole=v("neck_ring_id"), section_axis="y",
    section_at=teeth[(1, "first molar")][1] + 1.0, view=(0.9, -1.2, 1.1),
    role="A tooth- and bone-borne rapid palatal expander: turning the welded-in screw pushes the two halves apart, "
         "one half anchored on a paramedian palatal mini-implant and a first molar each side, so the force goes to "
         "the bone as well as the teeth. S1 printed the whole frame (rings, arms, implant connections) in one "
         "laser-melting job from an intraoral scan with scan bodies on the implants, with no impression or model.",
    method="""
1. S1 states the elements: 1.2 mm wires joining bonding sites, implant heads and screw; a circumferential ring
   0.7 mm thick, 0.05 mm off the first molar, in place of a band, extended palatally by an arm to the second premolar
   and the second molar; flat rings on the necks of two 2 x 9 mm mini-implants in the anterior palate; a Forestadent
   12 mm screw welded in; a build volume of 6 x 3 x 2 cm per appliance.
2. The teeth are mean maxillary crowns (S3) placed on a p = 2.6 arch. The adult 60 x 42 mm arch is scaled by 0.9
   (54 x 38 mm) so the two molar rings span the stated 60 mm.
3. The implants are placed paramedian (+-4 mm) in the anterior palate so the frame is about 30 mm long, as stated.
   The neck rings use the size of another printed ring for 2.0 mm PSM miniscrews (S2: 2.2/3.6 mm, 1.8 mm tall).
4. The screw body is a plain block in the midpalate (est. size, about 2 mm below the vault). Arms run from its four
   corners to the molar rings' palatal faces (down the palatal slope) and to the neck rings, as 1.2 mm wires.
""",
    section_suggestion="one molar ring with its two palatal arms and the arm's root (about 14 x 18 x 5 mm), or the "
                       "neck ring and front arm, at full size on the D40 plate",
    print_note="""
The whole frame is about 61 x 31 mm in plan and 13 mm tall, so it does not fit FT-1 at full size (the T3 plate is
only 11 mm tall and the D40 plate 36 mm across). Print one side's molar ring with its two palatal extension arms and
the start of the back arm at full size (about 14 x 18 x 5 mm, ring axis vertical) on the D40 plate, or the frame at
about 0.8 scale on T3 (lying flat, 11 mm tall) for a shape check. The 0.7 mm ring wall and 1.2 mm wires are well above FT-1's limits; the
wires are long thin overhangs and need supports: S1 fig. 3A shows four frames on one plate in a forest of support sticks. CoCr is the real alloy; 316L or 17-4PH
are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
