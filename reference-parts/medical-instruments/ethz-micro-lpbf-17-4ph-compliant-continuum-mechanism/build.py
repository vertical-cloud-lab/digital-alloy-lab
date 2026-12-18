"""Micro-LPBF 17-4PH compliant continuum mechanism built from shape-programmable micro-sized building blocks (Danun,
Elmiger, Leuenberger, Niederhauser, Szlauzys, Fasel, Meboldt; Virtual and Physical Prototyping 2023, CC BY 4.0), read in
full. Drawn as the straight L-shaped case study L1 before shape programming: 72 building blocks, each a thin square ring
3.4 mm corner to corner with 80 um beams and square actuation holes in its corners, stacked over 17.3 mm (grade C).
Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufactured continuum mechanisms based on shape-programmable and micro-sized building blocks",
           "Danun AN, Elmiger R, Leuenberger F, Niederhauser L, Szlauzys J, Fasel L, Meboldt M (ETH Zurich), Virtual and Physical "
           "Prototyping 18(1)", "2023", "https://doi.org/10.1080/17452759.2023.2174146", "CC BY 4.0 (cited only; no figure reproduced)",
           "full text read through the lab's browser rig (Table 1's block parameters were not visible): outer contour 3.4 mm, "
           "80 um beam elements, 180 um square holes designed for a 100 um actuation hole and a 50 um wire, 72 building blocks "
           "in L1 (17.3 mm long), IPS 26.8 mm long, TruPrint 1000 with a 30 um spot, 12 um layers and 15 um powder, 17-4 PH "
           "(H900), supports cut off by wire EDM; fig. 3a (one building block), fig. 7 (print orientation), fig. 8 (case "
           "studies with 5 mm scale bars)"),
]
d = {
    "outer": Dim(3.4, "S1 (stated): the mechanisms are sized to an outer contour dimension of 3.4 mm; read as corner to "
                      "corner, since fig. 8's C1 photo shows it 3.3 mm wide against its 5 mm scale bar, seen across the "
                      "bending plane, and S1 says the contour meets the < 4 mm size requirement for MIS", "+-0.1 mm"),
    "corner_r": Dim(0.3, "est.: outer corner radius of the square-like contour, fig. 3a", "+-0.1 mm"),
    "band": Dim(0.18, "S1 fig. 3a, scaled from the contour: the ring is about 1/14 of its width across", "+-0.05 mm"),
    "beam_t": Dim(0.08, "S1 (stated): beam element wall thickness t = 80 um, the ring's thickness along the axis "
                        "(fig. 7)", "+-0.01 mm"),
    "hole": Dim(0.18, "S1 (stated): an actuation hole of 180 um was chosen, in a squared design, so that it prints "
                      "100 um open for a 50 um wire", "design"),
    "pad": Dim(0.5, "est.: the corner pad that carries each hole, fig. 3a", "+-0.1 mm"),
    "n_bb": Dim(72, "S1 (stated): L1 has 72 building blocks", "exact", unit="count"),
    "length": Dim(17.3, "S1 (stated): mechanism length L = 17.3 mm for L1", "+-0.1 mm"),
    "bridge": Dim(0.2, "est.: length along a side of the joints between neighboring rings, drawn at the side midpoints "
                       "and the corners in turn (S1 joins them through notch volumes sized per block in its Table 1, "
                       "which was not read)", "+-0.1 mm"),
}
v = lambda k: float(d[k].value)
D, ro, w, t, hs, pd = v("outer"), v("corner_r"), v("band"), v("beam_t"), v("hole"), v("pad")
n = int(v("n_bb"))
pitch = v("length") / n  # 0.24 mm per building block
a = (D + 2 * ro * (math.sqrt(2) - 1)) / math.sqrt(2)  # across flats of the rounded square, 2.58 mm
ri = max(ro - w, 0.02)
hc = a / 2 - 0.28  # hole center offset from the ring's center, in x and y
# one building block: a rounded-square ring of four beam elements, thickened at the corners into pads with square holes
# (outer rounded plate, minus the inner square except the corner pads, minus the holes)
cpts = [(sx * (a / 2 - pd / 2), sy * (a / 2 - pd / 2)) for sx in (-1, 1) for sy in (-1, 1)]
hpts = [(sx * hc, sy * hc) for sx in (-1, 1) for sy in (-1, 1)]


def layer(h):
    outer = cq.Workplane("XY").placeSketch(cq.Sketch().rect(a, a).vertices().fillet(ro)).extrude(h)
    padsw = cq.Workplane("XY").pushPoints(cpts).rect(pd, pd).extrude(h)
    holes = cq.Workplane("XY").pushPoints(hpts).rect(hs, hs).extrude(h)
    inner = cq.Workplane("XY").rect(a - 2 * w, a - 2 * w).extrude(h)
    return outer, padsw, holes, inner


o_, p_, h_, i_ = layer(t)
ring = o_.cut(i_.cut(p_)).cut(h_)
ring_s = ring.val()
g = pitch - t  # gap between rings
bl = v("bridge")
mid = [cq.Solid.makeBox(bl, w, g, cq.Vector(-bl / 2, a / 2 - w, 0)), cq.Solid.makeBox(bl, w, g, cq.Vector(-bl / 2, -a / 2, 0)),
       cq.Solid.makeBox(w, bl, g, cq.Vector(a / 2 - w, -bl / 2, 0)), cq.Solid.makeBox(w, bl, g, cq.Vector(-a / 2, -bl / 2, 0))]
o_, p_, h_, i_ = layer(g)
corner = o_.intersect(p_).cut(h_).val()  # the four corner pads with their holes, bridging a gap
pieces = []
for i in range(n):
    pieces.append(ring_s.moved(cq.Location(cq.Vector(0, 0, i * pitch))))
    if i < n - 1:
        z = i * pitch + t
        if i % 2 == 0:
            pieces += [m.moved(cq.Location(cq.Vector(0, 0, z))) for m in mid]
        else:
            pieces.append(corner.moved(cq.Location(cq.Vector(0, 0, z))))
shape = cq.Workplane("XY").add(pieces[0].fuse(*pieces[1:]).clean())
assert shape.val().isValid()
# lay the stack along +x (proximal end at x = 0) so the render shows it lengthwise
shape = shape.rotate((0, 0, 0), (0, 1, 0), 90)

part = Part(
    slug="ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism",
    name="Micro-LPBF 17-4PH compliant continuum mechanism (ETH Zurich), straight L1 stack of 72 building blocks",
    catalog_id="ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism", material="17-4PH", process="micro-LPBF",
    grade="C",
    grade_reason="S1, read in full, states the 3.4 mm outer contour, the 80 um beam elements, the 180 um square holes, "
                 "72 building blocks over L1's 17.3 mm, the machine, powder and process, and shows one building block "
                 "(fig. 3a) and the print orientation (fig. 7). The ring's band width and corner pads are scaled from "
                 "fig. 3a; how neighboring rings are joined (S1's notch volumes, sized per block in its Table 1, which was "
                 "not readable) is drawn as alternating bridges, and the stack is drawn straight, before shape programming.",
    sources=S, dims=d,
    plausible=["joints between neighboring rings alternating between the side midpoints and the corners (no notch "
               "volumes, like S1's most flexible case C1)", "0.18 mm ring band, 0.5 mm corner pads and 0.3 mm corner radius",
               "a straight stack (S1's mechanisms bend into their programmed curves only under the wire load)"],
    pins_down=["a square-like contour 3.4 mm across, of rings with four beam elements 80 um thick (S1)",
               "square actuation holes in the four corners, 180 um as designed, for 50 um wires (S1)",
               "72 building blocks over 17.3 mm in L1, so a 0.24 mm pitch (S1)",
               "17-4 PH (H900) on a TruPrint 1000: 30 um spot, 12 um layers, 15 um powder; supports cut off by wire EDM (S1)"],
    still_guessed=["the joints between rings and the notch volumes that program the curve",
                   "the ring band width, corner pads and corner radius", "the end fittings at the proximal constraint"],
    min_wall=t, min_hole=v("hole"), section_axis="y", view=(0.45, -1, 0.5),
    role="A wire-driven steerable tip for minimally invasive instruments (endonasal, neuro, laparoscopic and ocular "
         "surgery, or a catheter): a monolithic stack of thin square rings joined so that each ring's four 80 um beams flex. "
         "A pull on a wire through one corner bends the stack into the curve programmed by the joints' sizes, so a surgeon's "
         "drawn curve becomes a printed mechanism with no assembly.",
    method="""
1. S1 builds each mechanism from building blocks, each a square-like ring of four beam elements that stand at 45 deg
   to the build plate when printed on its side (fig. 3a, fig. 7), with a square actuation hole in each corner. It
   states the 3.4 mm outer contour, the 80 um beams, the 180 um hole design and 72 blocks over L1's 17.3 mm.
2. The 3.4 mm is drawn corner to corner (fig. 8's 5 mm scale bar gives 3.3 mm across the bending plane), so the
   rounded square is 2.58 mm across its flats. Each ring is 80 um thick along the axis on a 0.24 mm pitch, its band
   0.18 mm wide (fig. 3a), with 0.5 mm corner pads around 0.18 mm square holes.
3. Neighboring rings are joined at their side midpoints and at their corners in turn (est.), so every beam spans
   between joints and bends; S1 instead sizes notch volumes between the beams to program each block's stiffness.
""",
    section_suggestion="24 blocks (5.6 mm of the stack) at 3x scale: 7.7 mm across the flats, 16.8 mm long, 0.24 mm beams and 0.54 mm holes, lying on its side on D40 or T3",
    print_note="""
At full size the 80 um beams and 0.18 mm holes are below FT-1's limits (S1 needed a 30 um spot and 12 um layers), so the
whole mechanism is a resolution target rather than a part FT-1 can make. The print piece is 24 building blocks at 3x
scale (7.7 mm across the flats and 10.2 mm corner to corner, 16.8 mm long), lying on its side in S1's diamond orientation so the beams stand at 45 deg and need
no supports inside: its 0.24 mm beams are near FT-1's wall line and its 0.54 mm holes near the hole line. 17-4PH is the
real alloy.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.002, angtol=0.1)
