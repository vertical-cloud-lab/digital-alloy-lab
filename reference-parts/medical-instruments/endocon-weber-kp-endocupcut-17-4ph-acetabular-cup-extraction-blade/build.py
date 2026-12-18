"""endoCupcut acetabular cup extraction blade insert (Endocon, printed by Weber-KP in 17-4PH). Reconstruction for
digital-alloy-lab issue 580 (medical instruments). The trade press gives the alloy, the printer and the 44 to 72 mm
size range; the maker's catalog shows each insert's form (a block carrying a hook-shaped, doubly curved blade) but no
dimensions, so the blade's section, wrap and block are estimates. Grade D.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'endoCupcut 3D printed blades (3DPrint.com article; title from URL)',
           '3DPrint.com', '2018-09-19',
           'https://3dprint.com/225348/endocupcut-3d-printed-blades/', 'copyrighted',
           'material, machine, service bureau, blade size range, blades per build, hardness, load, cost, lead-time and rejection-rate figures; size range 44-72 mm used for the blade diameter'),
    Source('S2', 'additive cutting edge joint replacement surgery (GE Additive blog; title as shown in search results)',
           'GE Additive blog', '',
           'https://www.ge.com/additive/blog/additive-cutting-edge-joint-replacement-surgery', 'copyrighted',
           'search snippet only (page returned 404 when fetched)'),
    Source('S3', 'Additively manufactured cutting blades enable improved medical implant extraction',
           'Metal AM magazine', '2018-09-18',
           'https://www.metal-am.com/additively-manufactured-cutting-blades-enable-improved-medical-implant-extraction/', 'copyrighted',
           'read on 2026-12-18 in the Wayback copy of 2025-07-18: 17-4 PH blades on a Concept Laser Mlab Cusing 100R, up to fifteen blades of 44-72 mm'),
    Source('S4', 'endoCupcut - Acetabular cup cutter (product page) and endocon Product Catalog EN, pp. 18-20',
           'endocon GmbH', 'read 2026-12-18', 'https://www.endocon.de/endocupcut.html', 'copyrighted, cited only',
           'blade inserts by cup diameter 42 to 72 mm, short and long (art. nos.), ball heads 22 to 36 mm steel and 38 to '
           '60 mm; images of every insert (a block with a pin hole and a hook-shaped, doubly curved blade) and a photo '
           'of the tool with a blade over a 38 mm ball head; the text says the double curvature lets the blade cut along '
           'the cup profile'),
]
d = {
    "cup_od": Dim(54.0, "S4 (maker's catalog): blade inserts are sold by cup diameter, 42 to 72 mm in 2 mm steps, each "
                        "short (pre-cutting) and long; S1 states 44 to 72 mm. The long 54 mm insert (art. 780942) is built",
                  "exact (size label)"),
    "blade_t": Dim(1.5, "est.: thin curved blade, thick enough to take the 1.8 kN load S1 reports (S1 gives no "
                        "thickness)", "+-0.7 mm"),
    "blade_w": Dim(8.0, "est. from S4's photo of the tool with a 38 mm ball head: the blade is about a fifth of the "
                        "ball's width", "+-3 mm"),
    "arc_start": Dim(75.0, "est.: the blade leaves the riser just on the tool side of the cup's rim plane", "+-10 deg",
                     unit="deg"),
    "arc_end": Dim(165.0, "est. from S4's catalog images: the long blade wraps most of the way from the rim to the "
                          "pole (the short pre-cutting blades stop sooner)", "+-15 deg", unit="deg"),
    "block": Dim("18 x 8 x 8", "est.: the insert's block that slides into the tool head, with a cross-pin hole (S4 "
                               "images show the block and the hole on every insert)", "+-4 mm"),
    "pin_hole": Dim(3.0, "est.: cross-pin hole in the block", "+-1 mm"),
}
v = lambda k: float(d[k].value)
# frame: x along the tool axis (the cup's pole toward -x), the cup and ball center at the origin, z outward in the
# blade's plane, y across the blade. The blade's inner face rides on the cup's outer surface (radius = size / 2).
R_i = v("cup_od") / 2
R_o = R_i + v("blade_t")
W = v("blade_w")
a0, a1 = math.radians(v("arc_start")), math.radians(v("arc_end"))
shell = cq.Workplane("XY").add(cq.Solid.makeSphere(R_o, angleDegrees1=-90, angleDegrees2=90)).cut(
    cq.Workplane("XY").add(cq.Solid.makeSphere(R_i, angleDegrees1=-90, angleDegrees2=90)))
slab = cq.Workplane("XY").box(2 * R_o + 4, W, 2 * R_o + 4)
fan_pts = [(0.0, 0.0)] + [(45 * math.cos(a), 45 * math.sin(a)) for a in [a0 + (a1 - a0) * i / 4 for i in range(5)]]
fan = cq.Workplane("XZ").polyline(fan_pts).close().extrude(W, both=True)
blade = shell.intersect(slab).intersect(fan)
# riser from the blade's rim end down to the block, thickening toward the block (est.)
bx0, bx1, bz0, bz1 = 12.0, 30.0, 5.0, 13.0
p1 = (R_i * math.cos(a0), R_i * math.sin(a0))
p2 = (R_o * math.cos(a0), R_o * math.sin(a0))
riser = (cq.Workplane("XZ").polyline([p1, p2, (bx0 + 4.0, bz1), (bx0, bz1 - 2.0)]).close()
         .extrude(W / 2, both=True))
block = cq.Workplane("XY").box(bx1 - bx0, W, bz1 - bz0, centered=False).translate((bx0, -W / 2, bz0))
block = block.edges("|Y").fillet(0.8)
body = blade.union(riser).union(block)
body = body.cut(cq.Workplane("XZ").center(0.5 * (bx0 + bx1) + 2.0, 0.5 * (bz0 + bz1)).circle(v("pin_hole") / 2)
                .extrude(W, both=True))
shape = body
assert len(shape.solids().vals()) == 1, len(shape.solids().vals())
assert shape.val().isValid()

part = Part(
    slug="endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade",
    name="endoCupcut 17-4PH acetabular cup extraction blade insert (Endocon / Weber-KP), 54 mm long blade",
    catalog_id="endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade", material="17-4PH",
    process="LPBF (DMLM)",
    grade="D",
    grade_reason="S1 states the blades are 17-4PH, printed on a Concept Laser Mlab, and sized 44 to 72 mm to match the "
                 "cup diameter. The maker's catalog (S4) shows the form of every insert, a block with a pin hole carrying "
                 "a hook-shaped blade curved in two directions, and fixes the blade's curvature by the size label, but "
                 "it gives no other dimension and its images are too small to scale. Thickness, width, wrap and block "
                 "are estimates: D.",
    sources=S, dims=d,
    plausible=["a 1.5 mm thick, 8 mm wide blade on the 27 mm radius of a 54 mm cup, wrapping from the rim to near "
               "the pole", "an 18 x 8 x 8 mm block with a 3 mm cross-pin hole and a riser that thickens toward it"],
    pins_down=["blade sizes 42 to 72 mm following the cup diameter, short and long (S4; S1 states 44 to 72)",
               "the form: block, riser and a doubly curved blade riding on the cup's outer surface (S4 images)",
               "17-4PH by LPBF (S1, S2)"],
    still_guessed=["the blade's thickness, width and wrap angle", "the block and the pin",
                   "the cutting-edge form and any serration"],
    min_wall=v("blade_t"), min_hole=v("pin_hole"), section_axis="y", section_at=0.0, view=(0.3, -1.0, 0.5),
    role="Interchangeable cutting blade of a revision-hip instrument. A ball head on the tool sits in the cup's liner to "
         "center it; the blade rides on the cup's outer surface, and turning the tool cuts the bone-implant interface "
         "all round so the surgeon can lift a well-fixed cementless cup out (S1, S4).",
    method="""
1. S4 sells the inserts by cup diameter (42 to 72 mm, short and long) and shows each one: a block with a pin hole and
   a blade that rises from the block and curves over the cup. One size, the long 54 mm insert, is built.
2. The blade is a 1.5 x 8 mm strip of a spherical shell on the cup's 27 mm outer radius (double curvature, as S4
   describes), from 75 deg to 165 deg off the tool axis, made by intersecting a shell, a slab and a fan (est.).
3. A riser thickening from 1.5 mm to about 4.5 mm joins it to an 18 x 8 x 8 mm block with a 3 mm cross-pin hole (est.).
""",
    section_suggestion="the whole insert, about 57.5 x 8 x 23.5 mm, lying on its side on the T3 plate",
    print_note="""
The long 54 mm insert is about 57.5 x 8 x 23.5 mm, so it prints lying on its side on the T3 plate (8 mm tall); the
blade is then a flat-lying curved strip with no overhang. The 1.5 mm blade is well above FT-1's wall limit and the
3 mm pin hole is easy. 17-4PH is the original's alloy and one of FT-1's steels, so the test is how far the curved
strip springs after removal from the plate.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
