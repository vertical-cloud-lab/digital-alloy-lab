"""MC1 Direct Metal Printed RPE (Motor City Lab Works): laser-sintered CoCr bonded rapid palatal expander with
partial-coverage metal islands on the molars and premolars, from Coleman 2021 (J Clin Orthod). Reconstruction for
digital-alloy-lab issue 580. The article gives no dimensions: grade D on a mean maxillary arch.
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
    Source("S1", "Cementation and removal of 3D-printed expanders (J Clin Orthod 55(9):571-573)", "Coleman G", "2021",
           "https://www.jco-online.com/media/39940/2021_09_571_coleman.pdf", "copyrighted, cited only",
           "text and figs. 1-2 (read, not reproduced): laser-sintered chromium-cobalt expander designed on an intraoral "
           "scan with partial-coverage metal 'islands' on the maxillary molars and premolars, occlusal openings at the "
           "first molars, optional extensions to the lingual cusps of the premolars and second molars, bonded with "
           "cement on the lingual surfaces; the cusp metal opens the bite slightly. No dimensions are stated"),
    Source("S2", "CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J "
           "Orthod Dentofacial Orthop 154(6):877-882)", "Graf S, Vasudavan S, Wilmes B", "2018",
           "https://doi.org/10.1016/j.ajodo.2018.07.013", "copyrighted, cited only",
           "analog: first laser-melted CoCr expander frame; 0.7 mm metal, 0.05 mm bonding space, 1.2 mm wires; the "
           "article cites it as the first direct-printed expander"),
    Source("S3", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)",
           "Nelson SJ", "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean maxillary crown sizes (MAX_TEETH in _lib/dental.py)"),
]
d = {
    "metal_t": Dim(0.7, "est.: printed CoCr shell thickness of the analog appliance in S2 (not stated in S1)",
                   "+-0.3 mm"),
    "bond_gap": Dim(0.05, "est.: usual cement space, as in S2", "+-0.02 mm"),
    "island_h": Dim(4.5, "est.: palatal island covers the lingual crown from the cusp tips down about 4.5 mm "
                         "(partial coverage; S1 figs. 1-2)", "+-1.5 mm"),
    "tooth_clear": Dim(0.3, "est.: islands narrowed so neighboring islands do not touch (printed as separate "
                            "islands, joined by the wire)", "+-0.2 mm"),
    "wire_dia": Dim(1.2, "est.: connecting wire of S2's frame (1.2 mm); S1 shows similar thin connectors", "+-0.3 mm"),
    "arch_w": Dim(60.0, "est.: mean adult maxillary arch width (S3)", "+-4 mm"),
    "arch_d": Dim(42.0, "est.: mean adult maxillary arch depth (S3)", "+-4 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent", "+-0.3", unit="-"),
    "screw_w": Dim(11.0, "est.: closed body of a 10 mm hyrax-type screw (bought, drawn as a block)", "+-25 %"),
    "screw_l": Dim(8.0, "est.: screw body front to back", "+-25 %"),
    "screw_t": Dim(3.6, "est.: screw body thickness", "+-25 %"),
    "screw_zc": Dim(12.0, "est.: screw center about 2 mm below the palatal vault at the first molars", "+-2 mm"),
    "screw_range": Dim(10.0, "est.: typical hyrax screw expansion range (not stated)", "+-30 %"),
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



def island(tooth, cap):
    """Palatal partial-coverage island: half band on the palatal side, and an occlusal half-cap over the cusps."""
    x, y, a, md, bl, _ = tooth
    t, g = v("metal_t"), v("bond_gap")
    mde = md - 2 * (g + t) - 2 * v("tooth_clear")
    h = v("island_h")
    sh = ring_on_tooth(0, 0, 0, mde, bl, g, t, -t, h + t)
    if cap:
        plate = cq.Workplane("XY").ellipse(mde / 2 + g + t, bl / 2 + g + t).extrude(t).translate((0, 0, -t - g))
        sh = sh.union(plate)
        sh = sh.union(cq.Workplane("XY").ellipse(mde / 2 + g + t, bl / 2 + g + t).extrude(h + t).translate((0, 0, -t))
                      .cut(cq.Workplane("XY").ellipse(mde / 2 + g, bl / 2 + g).extrude(h + 2 * t).translate((0, 0, -t))))
    nx, ny = inward(x, y, 1.0)
    nx, ny = nx - x, ny - y
    # keep only the palatal half: intersect with a half-space whose normal points inward at the tooth
    ang_n = math.degrees(math.atan2(ny, nx))
    half = cq.Workplane("XY").box(30, 30, 30, centered=(False, True, True)).rotate((0, 0, 0), (0, 0, 1), ang_n)
    sh = sh.rotate((0, 0, 0), (0, 0, 1), a)
    return sh.intersect(half).translate((x, y, 0))


W, Dp, P = v("arch_w"), v("arch_d"), v("arch_p")
teeth, inward = make_arch(W, Dp, P)
wd = v("wire_dia")
t, g = v("metal_t"), v("bond_gap")
zm = -t + v("island_h") / 2
sc_y = teeth[(1, "first molar")][1] + 1.0
zs = v("screw_zc")
body = cq.Workplane("XY").box(v("screw_w"), v("screw_l"), v("screw_t")).translate((0, sc_y, zs))
spec = [("first premolar", True), ("second premolar", True), ("first molar", False), ("second molar", True)]
for s in (1, -1):
    pts = []
    for name, cap in spec:
        tooth = teeth[(s, name)]
        body = body.union(island(tooth, cap))
        x, y, a, md, bl, _ = tooth
        pts.append(inward(x, y, bl / 2 + g + t - 0.3) + (zm,))
    body = body.union(wire3d(pts, wd))
    for pt, dy in ((pts[0], 1.5), (pts[2], -1.5)):
        body = body.union(wire3d([(s * (v("screw_w") / 2 - 1.0), sc_y + dy, zs), pt], wd))
shape = one_solid(body)

part = Part(
    slug="motor-city-lab-works-mc1-direct-metal-printed-rpe",
    name="MC1 Direct Metal Printed RPE (Motor City Lab Works): laser-sintered CoCr bonded palatal expander with "
         "partial-coverage islands (Coleman 2021)",
    catalog_id="motor-city-lab-works-mc1-direct-metal-printed-rpe", material="CoCr", process="LPBF (laser sintering)",
    grade="D",
    grade_reason="S1 is a clinical technique note: it states the concept (laser-sintered CoCr, partial-coverage "
                 "metal islands on molars and premolars, occlusal openings at the first molars, optional extensions "
                 "to lingual cusps) but no dimension. Metal thickness (0.7 mm, from another printed expander), island "
                 "heights, the arch, the screw and the connectors are all estimates.",
    sources=S, dims=d,
    plausible=["islands as palatal half-bands with an occlusal half-cap on both premolars and the second molars "
               "(the second-molar caps are S1's 'optional extensions')",
               "the first-molar island without a cap (S1: occlusal openings at the first molars)",
               "1.2 mm wires joining the islands along the palate and to the screw",
               "the expansion screw as a plain 11 x 8 x 3.6 mm block"],
    pins_down=["the layout: four islands a side (premolars, first molar with opening, second molar) on a laser-"
               "sintered CoCr frame, bonded to the lingual surfaces, no bands (S1)"],
    still_guessed=["every dimension", "the screw's type and size", "how the islands are linked to the screw "
                   "(S1 describes the frame as resembling a cast Hyrax-type expander)"],
    min_wall=v("metal_t"), min_hole=None, section_axis="y", section_at=teeth[(1, "first molar")][1], view=(0.9, -1.2, 1.1),
    role="A bonded rapid palatal expander for transverse maxillary deficiency: instead of banded molars it has "
         "printed partial-coverage metal islands cemented to the lingual surfaces, with openings over the first molars "
         "so a debanding plier can lift it off. The metal on the cusps opens the bite slightly.",
    method="""
1. S1 gives the concept and no dimensions, so the metal thickness (0.7 mm) is taken from the first printed expander
   (S2), the crowns from mean tooth sizes (S3) on a 60 x 42 mm arch.
2. Each island is a palatal half-shell 4.5 mm tall with a 0.05 mm bonding space and, over the premolars and second
   molars, an occlusal half-cap; the first molar has none (the occlusal opening).
3. A 1.2 mm wire joins the four islands of each side along the palatal face and runs to a screw block.
""",
    section_suggestion="one premolar island with its cap and the first-molar island at full size on the D40 plate",
    print_note="""
The frame is about 60 x 30 x 15 mm, so it fits neither the D40 plate (36 mm) nor T3's 11 mm height at full size; print
it at 0.75 scale lying flat on T3, or one side's four islands at full size on the D40 plate. The 0.7 mm shells are
above FT-1's 0.40 mm line; the cap edges and the long 1.2 mm wires need supports. CoCr is the real alloy; 316L or
17-4PH are FT-1 stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
