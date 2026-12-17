"""Dutch Maxillary Expansion Device (D-MED), a laser-melted CoCrW MARPE frame on four palatal mini-screws, from
Kapetanovic et al. 2022. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices).
The paper states the connector rings, the mini-screws and the screw capacity; the frame layout is drawn on a mean
maxillary arch. Run with the CadQuery env: python build.py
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
    Source("S1", "Efficacy of miniscrew-assisted rapid palatal expansion (MARPE) in late adolescents and adults with "
           "the Dutch Maxillary Expansion Device: a prospective clinical cohort study (Clin Oral Investig "
           "26(10):6253-6263)", "Kapetanovic A, Odrosslij BMMJ, Baan F, Berge SJ, Noverraz RRM, Schols JGJH, Xi T",
           "2022", "https://doi.org/10.1007/s00784-022-04577-9", "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods: individualized 3D-designed appliance from an intraoral scan, printed on a Concept Laser SLM "
           "machine in a Co 60.5 / Cr 28 / W 9 % alloy; supported by 4 palatal mini-screws 2.0 mm x 11 or 13 mm; "
           "connector rings ID 2.2, OD 3.6, 1.8 mm tall; Forestadent expansion screw (10 or 12 mm) soldered on, "
           "parallel to the palate at the level of the upper first molars; molar bands and connectors. Figs. 1-2 "
           "(occlusal view of the design, mini-screw positions) were not scaled: no usable scale in the figures"),
    Source("S2", "CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J "
           "Orthod Dentofacial Orthop 154(6):877-882)", "Graf S, Vasudavan S, Wilmes B", "2018",
           "https://doi.org/10.1016/j.ajodo.2018.07.013", "copyrighted, cited only",
           "analog for a laser-melted CoCr frame of the same kind: 1.2 mm wires, a 0.7 mm molar ring, 0.05 mm "
           "bonding space"),
    Source("S3", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)",
           "Nelson SJ", "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean maxillary crown sizes (MAX_TEETH in _lib/dental.py) used to place and size the bands"),
]
d = {
    "wire_dia": Dim(1.5, "est.: frame arm diameter not stated in S1; printed frames of this kind use 1.2-1.5 mm (S2)",
                    "+-0.3 mm"),
    "band_t": Dim(0.6, "est.: between S2's 0.7 mm ring and the 0.5 mm shell of other printed bands", "+-0.15 mm"),
    "bond_gap": Dim(0.05, "est.: usual cement space of the design software, as in S2", "+-0.02 mm"),
    "band_h": Dim(4.0, "est.: occluso-gingival height of a molar/premolar band", "+-1.0 mm"),
    "band_z0": Dim(2.0, "est.: band's occlusal edge 2 mm above the occlusal plane (middle third of the crown)",
                   "+-1.0 mm"),
    "arch_w": Dim(60.0, "est.: mean adult maxillary arch width across tooth centers (S3)", "+-4 mm"),
    "arch_d": Dim(42.0, "est.: mean adult maxillary arch depth (S3)", "+-4 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent (rounder front than a parabola)", "+-0.3", unit="-"),
    "ring_id": Dim(2.2, "S1 text (stated): connector ring internal diameter 2.2 mm", "exact"),
    "ring_od": Dim(3.6, "S1 text (stated): connector ring external diameter 3.6 mm", "exact"),
    "ring_h": Dim(1.8, "S1 text (stated): connector ring height 1.8 mm", "exact"),
    "ring_z0": Dim(12.0, "est.: connector ring base about 1 mm above a palatal mucosa 11 mm above the occlusal plane",
                   "+-2 mm"),
    "ms_dia": Dim(2.0, "S1 text (stated): mini-screw diameter 2.0 mm (not printed; sets the ring bore)", "exact"),
    "ms_x": Dim(5.0, "est.: paramedian, either side of the midpalatal suture", "+-1.5 mm"),
    "ms_dy": Dim(9.0, "est.: the four mini-screws sit 9 mm in front of and behind the expansion screw (S1: four "
                      "screws around a screw at the first-molar level)", "+-3 mm"),
    "screw_capacity": Dim(12.0, "S1 text (stated): expansion screw capacity 10 or 12 mm (12 mm drawn)", "exact"),
    "screw_w": Dim(11.0, "est.: closed body of a 12 mm Forestadent-type screw (bought, drawn as a block)", "+-25 %"),
    "screw_l": Dim(8.0, "est.: screw body front to back", "+-25 %"),
    "screw_t": Dim(3.6, "est.: screw body thickness", "+-25 %"),
    "screw_zc": Dim(13.0, "est.: screw center about 2 mm below the palatal vault at the first molars "
                          "(S1: parallel to the palate)", "+-2 mm"),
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

W, Dp, P = v("arch_w"), v("arch_d"), v("arch_p")
teeth, inward = make_arch(W, Dp, P)
g, bt, wd = v("bond_gap"), v("band_t"), v("wire_dia")
z0, bh = v("band_z0"), v("band_h")
zm = z0 + bh / 2
ys = teeth[(1, "first molar")][1]
zs = v("screw_zc")
ro, ri, hz, zr = v("ring_od") / 2, v("ring_id") / 2, v("ring_h"), v("ring_z0")
body = cq.Workplane("XY").box(v("screw_w"), v("screw_l"), v("screw_t")).translate((0, ys, zs))
for s in (1, -1):
    ends = (s * (v("screw_w") / 2 - 1.0), ys)
    for name in ("first molar", "first premolar"):
        x, y, a, md, bl, _ = teeth[(s, name)]
        body = body.union(ring_on_tooth(x, y, a, md, bl, g, bt, z0, bh))
        pal = inward(x, y, bl / 2 + g + bt + wd / 2 - 0.3)
        body = body.union(wire3d([(ends[0], ends[1] + (1.5 if name == "first premolar" else -1.5), zs),
                                  (pal[0], pal[1], zm)], wd))
    for dy in (v("ms_dy"), -v("ms_dy")):
        xi, yi = s * v("ms_x"), ys + dy
        body = body.union(cq.Workplane("XY").circle(ro).circle(ri).extrude(hz).translate((xi, yi, zr)))
        body = body.union(wire3d([(ends[0], ends[1] + (1.5 if dy > 0 else -1.5), zs),
                                  (xi + s * 0.4, yi - (ro - 0.2) * (1 if dy > 0 else -1), zr + hz / 2)], wd))
shape = one_solid(body)

part = Part(
    slug="dmed-dutch-maxillary-expansion-device-slm-cocr-marpe",
    name="Dutch Maxillary Expansion Device (D-MED): laser-melted CoCrW MARPE frame on four palatal mini-screws "
         "(Kapetanovic et al. 2022)",
    catalog_id="dmed-dutch-maxillary-expansion-device-slm-cocr-marpe", material="CoCr", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states only the four connector-ring dimensions (2.2 / 3.6 / 1.8 mm), the mini-screw size, the "
                 "screw capacity, that bands and connectors are printed in one piece and that the screw sits at the "
                 "first-molar level. The arch, band size, arm diameter (1.5 mm, taken from similar frames), arm "
                 "paths, ring positions and screw body are estimates, so D with stated ring dimensions.",
    sources=S, dims=d,
    plausible=["bands on the first molars and first premolars (S1 says only 'bands and connectors')",
               "arms as straight 1.5 mm round wires from the screw ends to band and ring",
               "the Forestadent screw drawn as a plain 11 x 8 x 3.6 mm block (a bought part, soldered on)",
               "the four mini-screws 5 mm either side of the midline and 9 mm in front of and behind the screw"],
    pins_down=["four 2.2/3.6/1.8 mm connector rings for 2.0 mm mini-screws, an expansion screw at the first-molar "
               "level, printed bands and connectors in CoCrW (S1)"],
    still_guessed=["the patient's arch and palatal vault height", "arm cross-sections and routes", "band outlines",
                   "the screw body's real size"],
    min_wall=v("band_t"), min_hole=v("ring_id"), section_axis="y", section_at=ys, view=(0.9, -1.2, 1.1),
    role="A tooth- and bone-borne rapid palatal expander (MARPE) for late adolescents and adults: four mini-screws "
         "through printed rings hold a frame that carries the turn-screw, so expansion force goes to the palatal "
         "bone and the suture opens with little dental tipping. The whole frame is one laser-melted piece, with "
         "the screw holes doubling as a drill guide.",
    method="""
1. S1 gives the four connector rings (ID 2.2, OD 3.6, 1.8 mm tall) for 2.0 mm mini-screws, the 10 or 12 mm
   expansion screw at the first-molar level, and the printed alloy; it shows the layout only in unscaled figures.
2. Mean maxillary crowns (S3) are placed on a 60 x 42 mm arch; bands (0.6 mm, 0.05 mm gap) go on first molars and
   first premolars.
3. The screw body is a block in the midline at the first-molar level; 1.5 mm wires run from its ends to each
   band's palatal face and to each ring; rings sit paramedian, 9 mm in front of and behind the screw.
""",
    section_suggestion="one side's first-molar band, a connector ring and their arms at full size on the D40 plate",
    print_note="""
The frame is about 64 x 29 mm in plan and 13 mm tall, so it exceeds both the T3 plate's 11 mm height and the D40
plate's 36 mm circle at full size. Print one side's band, ring and arms at full size on the D40 plate, or the whole
frame at about 0.85 scale lying flat on T3. The 1.5 mm arms and 0.6 mm band are well above FT-1's limits; the long
arms need supports. CoCr is the real alloy; 316L or 17-4PH are FT-1 stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
