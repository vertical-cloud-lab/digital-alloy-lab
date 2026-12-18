"""TTA RAPID cage, size 9/16 (Rita Leibinger Medical): a laser-melted porous commercially pure titanium cage for
tibial tuberosity advancement in dogs. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental
and other devices). The maker's size table states the width and depth; the maker's width-and-depth diagram (a CAD
drawing of a standard cage, front and side views) gives the rest when scaled from those two stated sizes: the height,
the anatomic side profile, the proximal cap, the wedge taper, the three pairs of slotted ears and the windows in the
medial plate (grade C). The lattice inside is representative.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "TTA RAPID implants (size tables, cage description and the 'Cage width and depth (Standard)' "
           "diagram)", "Rita Leibinger Medical", "read 2026-12-18",
           "https://leibinger.vet/tta-rapid/tta-rapid-implants", "copyrighted, cited only (diagram measured, not "
           "reproduced: https://leibinger.b-cdn.net/wp-content/uploads/Cage-width-and-depth-Standard.jpg)",
           "size table 'width/depth in mm' (standard cage 132-0009-16: 9/16, for 2.4 mm screws); 'a very porous "
           "honeycomb titanium lattice' 'bound on 4 sides by an anatomically shaped, rigid shell of the same "
           "material with one side carrying lugs with screw holes in them'; dodecahedron cage structure; the "
           "width-and-depth diagram: front view (width arrow over the proximal cap; three pairs of ears with slotted "
           "holes; two windows in the medial plate; the body narrowing distally) and side view (depth arrow over the "
           "proximal face; the medial face straight, the lateral face curving in to a narrower distal part)"),
    Source("S2", "TTA RAPID surgery instructions", "Rita Leibinger Medical", "read 2026-12-17",
           "https://leibinger.vet/tta-rapid/surgery-instructions/", "copyrighted, cited only",
           "ears on the caudal (tibia) and cranial (crista tibiae) sides, bent to the bone with a bending iron; 2.4 mm "
           "screws, inserted from the most cranial, most proximal one, then the caudo-proximal one; cage top about "
           "3 mm below the proximal tibia"),
    Source("S3", "TTA Rapid Cage 4.5/9, Titanium (Covetrus listing, print view)", "Covetrus North America (supplied "
           "by Veterinary Instrumentation)", "", "https://northamerica.covetrus.com/Product/printdetails?sku=078859",
           "copyrighted, cited only", "read on 2026-12-18: made by selective laser sintering (retailer wording for the "
           "laser powder-bed process), lattice, cage and screw lugs in one piece, all components titanium. The 9/16 "
           "listing (SKU 078863) returned 'Product Not Found'; 'commercially pure titanium powder' comes only from "
           "search snippets of the listings"),
    Source("S4", "3D printed titanium implants for man's best friend (reprint of a 3D Systems release)",
           "Digital Engineering 24/7", "2015-03-11",
           "https://www.digitalengineering247.com/article/3d-printed-titanium-implants-for-mans-best-friend/engineering-resources",
           "copyrighted, cited only", "volume: 'improved mobility to over 10,000 dogs'"),
    Source("S5", "TTA Rapid Cage 9/19 Titanium [TTAR919] (distributor listing)", "KRUUSE (Sweden)", "read 2026-12-18",
           "https://kruuse.com/sv-se/products/tta-rapid-cage-9-19-titanium-ttar919", "copyrighted, cited only",
           "the maker's product description, read in full: 'selective laser sintering (SLS)' wording, 'the purest "
           "medical grade titanium', a macro-porous anatomically shaped matrix inside a structural outer casing with "
           "integrated screw holes"),
]
# The diagram is a 330 px CAD drawing; its width arrow is 48.5 px and its depth arrow 85.5 px. Their ratio (1.76)
# matches size 9/16 (16 / 9 = 1.78) within 1 %, so the drawing is scaled by the stated depth: 16 / 85.5 mm per px.
PX = 16.0 / 85.5
fig = "S1 diagram, scaled from the stated 16 mm depth ({:.0f} px x 0.187 mm/px)"
d = {
    "width": Dim(9.0, "S1 size table (stated): width 9 mm (the advancement, cranio-caudal) for size 9/16; the "
                      "diagram's width arrow (48.5 px = 9.1 mm at the depth's scale) spans the proximal cap", "exact",
                 note="size 9/16, product 132-0009-16, a mid-range size; Covetrus sells it among others"),
    "depth": Dim(16.0, "S1 size table (stated): depth 16 mm (medio-lateral) across the proximal face", "exact"),
    "height": Dim(round(127.5 * PX, 1), fig.format(127.5) + ": proximal to distal", "+-1.5 mm"),
    "cap_h": Dim(round(15 * PX, 1), fig.format(15) + ": the full-width proximal cap", "+-0.5 mm"),
    "body_w_top": Dim(round(37 * PX, 1), fig.format(37) + ": body width just below the cap", "+-0.5 mm"),
    "body_w_bottom": Dim(round(20 * PX, 1), fig.format(20) + ": body width at the rounded distal end", "+-0.5 mm"),
    "depth_bottom": Dim(round(59 * PX, 1), fig.format(59) + ": distal part of the side profile", "+-0.5 mm"),
    "curve_start": Dim(round(18 * PX, 1), fig.format(18) + ": lateral face leaves the full depth this far below "
                                                          "the top", "+-0.5 mm"),
    "curve_end": Dim(round(84 * PX, 1), fig.format(84) + ": and reaches the distal depth this far below the top",
                     "+-0.7 mm"),
    "shell_t": Dim(1.2, "S1 diagram: the side view's frame bars are 6-8 px (1.1-1.5 mm); 1.2 mm used", "+-0.3 mm"),
    "ear_t": Dim(1.1, "S1 diagram: the medial plate and ears seen edge-on are about 6 px (1.1 mm); thin enough to "
                      "bend with a bending iron (S2)", "+-0.3 mm"),
    "ear_h": Dim(round(23 * PX, 1), fig.format(23) + ": height of each ear", "+-0.4 mm"),
    "ear_z": Dim(0.0, "S1 diagram: ear rows centered 16, 60 and 105 px below the top (3.0, 11.2 and 19.6 mm)",
                 "+-0.5 mm", unit="-"),
    "ear_span": Dim(0.0, "S1 diagram: overall span across each ear pair 107, 100 and 92 px (20.0, 18.7 and 17.2 mm), "
                         "following the body's taper", "+-0.5 mm", unit="-"),
    "slot_l": Dim(round(17.5 * PX, 1), fig.format(17.5) + ": slotted screw hole, long axis (cranio-caudal)",
                  "+-0.4 mm"),
    "slot_w": Dim(2.5, "S1 diagram (about 13 px, 2.4 mm) and the stated 2.4 mm screws (S1, S2): 2.5 mm", "+-0.2 mm"),
    "slot_in": Dim(round(13.5 * PX, 1), fig.format(13.5) + ": slot center in from the ear's tip", "+-0.4 mm"),
    "win1": Dim(0.0, "S1 diagram: upper window in the medial plate, a hexagon 28 x 32 px (5.2 x 6.0 mm) centered "
                     "38 px (7.1 mm) below the top", "+-0.5 mm", unit="-"),
    "win2": Dim(0.0, "S1 diagram: lower window, an elongated hexagon 20 x 30 px (3.7 x 5.6 mm) centered 84 px "
                     "(15.7 mm) below the top", "+-0.5 mm", unit="-"),
    "cell": Dim(1.5, "est.: lattice pitch; representative cubic strut cells stand in for S1's dodecahedron cells",
                "+-0.5 mm"),
    "strut": Dim(0.5, "est.: strut width, leaving 1.0 mm pores, typical of laser-melted ingrowth lattices",
                 "+-0.2 mm"),
}
v = lambda k: float(d[k].value)
W, Dp, H, t = v("width"), v("depth"), v("height"), v("shell_t")
ch, wt, wb = v("cap_h"), v("body_w_top"), v("body_w_bottom")
# x cranio-caudal (open lattice faces at +-x), y medio-lateral (medial face y = 0, ears there; lateral +y),
# z proximo-distal (distal end z = 0, proximal face z = H)

# front outline (x-z): the full-width proximal cap, then the body tapering to a rounded distal end
rb = wb / 2
front_pts = [(-W / 2, H), (W / 2, H), (W / 2, H - ch), (wt / 2, H - ch - 0.8), (wb / 2, rb), (-wb / 2, rb),
             (-wt / 2, H - ch - 0.8), (-W / 2, H - ch)]
front = cq.Workplane("XZ").polyline(front_pts).close().extrude(-(Dp + 2)).translate((0, -1, 0))
front = front.union(cq.Workplane("XZ").center(0, rb).circle(rb).extrude(-(Dp + 2)).translate((0, -1, 0)))

# side outline (y-z): medial face straight; lateral face at full depth near the top, then curving in (S1 diagram)
db, c0, c1 = v("depth_bottom"), v("curve_start"), v("curve_end")
side_pts = [(0, 0), (0, H), (Dp, H), (Dp, H - c0)]
prof = [(14.0, 30), (13.1, 42), (12.3, 54), (11.8, 66), (11.2, 78)]  # (depth mm, px below the top) read off S1
side_pts += [(y, H - px * PX) for y, px in prof]
side_pts += [(db, H - c1), (db, 0)]
side_w = cq.Workplane("YZ").polyline(side_pts).close()
side = side_w.extrude(W + 2, both=True)
body = front.intersect(side)

# shell on four sides (proximal, distal, medial, lateral), open to the bone on the cranial and caudal faces
inner_wire = cq.Wire.makePolygon([cq.Vector(0, y, z) for y, z in side_pts], close=True).offset2D(-t, "intersection")[0]
inner = cq.Workplane("YZ").add(cq.Face.makeFromWires(inner_wire)).wires().toPending().extrude(W + 2, both=True)
core = inner.intersect(front)
shell = body.cut(inner)
p, s = v("cell"), v("strut")
g = p - s


def centers(lo, hi):
    n = int((hi - lo) // p)
    mid = (lo + hi) / 2
    return [mid + (i - (n - 1) / 2) * p for i in range(n)]


xs, ys, zs = centers(-W / 2, W / 2), centers(t, Dp - t), centers(t, H - t)


def cut_all(c, boxes):
    return c.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(boxes)))


lat = cut_all(core, [cq.Solid.makeBox(W + 2, g, g, cq.Vector(-W / 2 - 1, y - g / 2, z - g / 2)) for y in ys for z in zs])
lat = cut_all(lat, [cq.Solid.makeBox(g, Dp + 2, g, cq.Vector(x - g / 2, -1, z - g / 2)) for x in xs for z in zs])
lat = cut_all(lat, [cq.Solid.makeBox(g, g, H + 2, cq.Vector(x - g / 2, y - g / 2, -1)) for x in xs for y in ys])
cage = shell.union(lat)

# windows in the medial plate (hexagons, flat sides up and down)


def hexagon(wx, hz, zc):
    return [(-wx / 2, zc), (-wx / 4, zc + hz / 2), (wx / 4, zc + hz / 2), (wx / 2, zc), (wx / 4, zc - hz / 2),
            (-wx / 4, zc - hz / 2)]


for wx, hz, zc in ((28 * PX, 32 * PX, H - 38 * PX), (20 * PX, 30 * PX, H - 84 * PX)):
    cage = cage.cut(cq.Workplane("XZ").polyline(hexagon(wx, hz, zc)).close().extrude(-(t + 0.05)).translate((0, -0.5, 0))
                    .union(cq.Workplane("XZ").polyline(hexagon(wx, hz, zc)).close().extrude(-(t + 0.6))))

# three pairs of ears in the medial plane, with slotted holes for 2.4 mm screws
et, eh = v("ear_t"), v("ear_h")
for px_z, px_span in ((16, 107), (60, 100), (105, 92)):
    zc, half = H - px_z * PX, px_span * PX / 2
    for sx in (-1, 1):
        x_tip = sx * half
        r = eh / 2
        ear = (cq.Workplane("XZ").center(sx * (half - r) / 2, zc).rect(half - r, eh).extrude(-et)
               .union(cq.Workplane("XZ").center(x_tip - sx * r, zc).circle(r).extrude(-et)))
        xs_ = x_tip - sx * v("slot_in")
        slot = (cq.Workplane("XZ").center(xs_, zc).slot2D(v("slot_l"), v("slot_w")).extrude(-(et + 2))
                .translate((0, -1, 0)))
        cage = cage.union(ear).cut(slot)
sols = sorted(cage.solids().vals(), key=lambda so: so.Volume(), reverse=True)
assert sols[0].Volume() > 0.98 * sum(so.Volume() for so in sols), [round(so.Volume(), 2) for so in sols]
shape = cq.Workplane("XY").add(sols[0])

part = Part(
    slug="rita-leibinger-tta-rapid-cpti-porous-cage",
    name="TTA RAPID cage, size 9/16 (Rita Leibinger Medical; laser-melted porous CP titanium tibial tuberosity "
         "advancement cage)",
    catalog_id="rita-leibinger-tta-rapid-cpti-porous-cage", material="CP-Ti", process="LPBF (retailer: 'SLS')",
    grade="C",
    grade_reason="stated (S1): the 9 mm width and 16 mm depth of size 9/16, the 2.4 mm screws, and a lattice bound "
                 "on four sides by a rigid, anatomically shaped shell with screw ears on one side. Scaled from S1's "
                 "width-and-depth diagram (a CAD drawing whose width and depth arrows are in the 9/16's ratio within "
                 "1 %, so it is scaled by the stated depth): the 23.8 mm height, the proximal cap, the distal taper, "
                 "the lateral face's curve, the three pairs of slotted ears, the two medial windows and the shell "
                 "thickness. The diagram's size is not labeled, and the lattice is representative (the cell size is "
                 "not published), so grade C.",
    sources=S, dims=d,
    plausible=["the lattice: a representative simple-cubic strut lattice (1.5 mm cells, 0.5 mm struts, 1.0 mm "
               "pores) standing in for the maker's dodecahedron cells, whose size is not published",
               "the distal end rounded to a half circle in the front view"],
    pins_down=["size 9/16: 9 mm wide (the advancement) and 16 mm deep, for 2.4 mm screws (S1)",
               "the shape, scaled from S1's diagram: 23.8 mm tall; a 2.8 mm full-width proximal cap; the body "
               "narrowing from 6.9 to 3.7 mm distally (a wedge); the lateral face curving in from 16 to 11 mm deep; "
               "three pairs of ears spanning 20.0, 18.7 and 17.2 mm with slotted screw holes; two windows in the "
               "medial plate", "a porous lattice open on the two bone-contact faces and framed by a solid shell on "
               "the other four, with bendable screw ears on the cranial and caudal sides of the medial face (S1, S2)"],
    still_guessed=["that the unlabeled diagram is drawn at the 9/16's proportions (its width-to-depth ratio is)",
                   "the dodecahedron cell size and strut diameter", "the shell thickness to +-0.3 mm"],
    min_wall=v("strut"), min_hole=v("cell") - v("strut"), section_axis="z", section_at=round(H - 8.0, 2),
    view=(1, -1.2, 0.9),
    role="Holds the tibial tuberosity forward after a tibial tuberosity advancement (TTA) in a dog with a ruptured "
         "cranial cruciate ligament: the porous titanium cage wedges the osteotomy open by its width and lets bone "
         "grow through it, and its ears are screwed to the tuberosity and the tibia. Rita Leibinger's TTA RAPID cages "
         "had been used in over 10,000 dogs by 2015 (S4), the highest-volume printed veterinary implant found.",
    method=f"""
1. S1's size table gives each cage as width/depth in mm; size 9/16 is 9 mm wide (cranio-caudal, the advancement) and
   16 mm deep (medio-lateral).
2. S1's width-and-depth diagram is a CAD drawing of a standard cage in front and side views. Its width arrow is
   48.5 px and its depth arrow 85.5 px, a ratio of 1.76 against the 9/16's 1.78, so the drawing is scaled by the
   stated depth at 0.187 mm/px; the width arrow then reads 9.1 mm against the stated 9.0.
3. Read off the drawing at that scale: height {H:.1f} mm; a full-width proximal cap {ch:.1f} mm tall; the body
   below it narrowing from {wt:.1f} to {wb:.1f} mm, with a rounded distal end; in the side view the medial face is
   straight and the lateral face leaves the full 16 mm depth {c0:.1f} mm below the top and curves in to
   {db:.1f} mm at {c1:.1f} mm below it; ears in three rows 3.0, 11.2 and 19.6 mm below the top, spanning 20.0, 18.7
   and 17.2 mm, each {eh:.1f} mm tall and {et:.1f} mm thick with a {v("slot_l"):.1f} x {v("slot_w"):.1f} mm slot; a
   hexagonal window 5.2 x 6.0 mm and a narrower one 3.7 x 5.6 mm in the medial plate.
4. The shell is {t:.1f} mm on the proximal, distal, medial and lateral faces (the side view's frame), leaving the
   cranial and caudal faces open to the bone. The lattice inside is a representative simple-cubic strut lattice
   (1.5 mm pitch, 0.5 mm struts).
""",
    section_suggestion="the proximal 14 mm (cap, two rows of ears, the upper window and the lattice), 20 x 16 x 14 mm, "
                       "standing on the D40 plate at full size; or the whole cage at 0.9 scale",
    print_note="""
The 9/16 cage is about 20 mm across its ears, 16 mm deep and 24 mm tall, too tall for FT-1's 15 mm builds in any
orientation at full size (lying on its medial face it is 16 mm tall). The proximal 14 mm stands on the D40 plate at
full size with the cap, the first two rows of ears, the upper window and the lattice; the whole cage prints at 0.9
scale. The 0.5 mm struts and 1.0 mm pores are a direct test of FT-1's lattice resolution (struts above the 0.40 mm
'near' line; pores just above the 0.8 mm line, so depowdering matters). CP titanium is the real material; 316L
stands in.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
