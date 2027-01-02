"""EPOS tabletop stellarator (IPP / Max Planck): LPBF AlSi10Mg winding frame of a strain-optimized non-planar ReBCO test
coil, 10-cm scale. Trench 3.2 mm wide and 5 mm deep for a stack of 3 mm ReBCO tape (21 turns), a flat plate for the
cryocooler cold head and radial blocks for the 12 mm current leads (S1). S1's fig. 1 photographs the frame; S2's fig. 2
photographs a printed steel frame of the same design (the same teardrop loop, tab, blocks and four-hole plate) above a
10 cm scale bar, and its fig. 3 shows the steel and titanium frames' scans. The loop's outline, the plate and its holes
and the blocks are traced from S2's photo at 6.5 px/mm: grade C. The out-of-plane lift and the band's twist are
estimated. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "A non-planar ReBCO test coil with 3D-printed aluminum support structure for the EPOS stellarator "
           "(arXiv:2505.08488)", "Max Planck Institute for Plasma Physics and partners", "2025",
           "https://arxiv.org/abs/2505.08488", "arXiv non-exclusive license, cited only",
           "trench 3.2 mm wide, 5 mm high; 21 turns of 3 mm tape; 12 mm current leads on radial blocks; flat plate to the "
           "cold head; AlSi10Mg SLM by 3D Activation; scan deviation up to ~0.3 mm; 10-cm-scale coil; fig. 1 photo of "
           "the printed frame (same teardrop loop, tab, blocks and plate as S2's steel frame)"),
    Source("S2", "Manufacturing tolerances of non-planar coils for an optimized tabletop stellarator (arXiv:2507.22516)",
           "Max Planck Institute for Plasma Physics and partners", "2025-07-30", "https://arxiv.org/abs/2507.22516",
           "CC BY 4.0, cited only", "fig. 2 (left): the printed steel frame of the same design, wound, above a 10 cm "
           "scale bar (outline, plate, holes and blocks traced here); fig. 3: scans of the steel and titanium frames; "
           "EPOS coils 20-50 cm across"),
]
d = {
    "scale": Dim(6.5, "S2 fig. 2: the 10 cm bar spans 650 px between its end ticks", "+-0.1", unit="px/mm"),
    "outline": Dim(101.0, "S2 fig. 2: band centerline traced at 5 degree steps and fitted with 8 harmonics "
                   "(about 101 x 117 mm; 54 points, rms 0.9 mm)", "+-5"),
    "trench_w": Dim(3.2, "S1: trench 3.2 mm wide", "+-0"),
    "trench_d": Dim(5.0, "S1: trench 5 mm high", "+-0"),
    "wall": Dim(2.0, "est.: trench side walls (the band shows about 6-7 mm across in S2's photo)", "+-0.5"),
    "floor": Dim(1.5, "est.: band below the trench floor (band about 6 mm thick in S2's photo, end-on)", "+-0.5"),
    "lift": Dim(10.0, "est.: out-of-plane lift of the loop where the band twists (S1's test-stand photo shows a clearly "
                "non-planar loop; no side view to scale)", "+-6"),
    "twist": Dim(80.0, "est.: peak twist of the band, degrees, on the upper flank where S1's fig. 1 and S2's fig. 2 show "
                 "the trench turned to face the camera", "+-20", unit="deg"),
    "plate_w": Dim(41.0, "S2 fig. 2: cold-head plate 268 px wide", "+-3"),
    "plate_h": Dim(28.0, "S2 fig. 2: plate about 180 px tall above the band (its lower edge sits on the band)", "+-3"),
    "plate_t": Dim(5.0, "est.: plate thickness", "+-2"),
    "hole_pitch_x": Dim(23.4, "S2 fig. 2: four holes 152 px apart across", "+-1.5"),
    "hole_pitch_y": Dim(11.2, "S2 fig. 2: and 73 px apart down", "+-1.5"),
    "hole_d": Dim(4.6, "S2 fig. 2: holes about 30 px across", "+-0.8"),
    "lead_w": Dim(12.0, "S1: 12 mm wide current leads (blocks sized to carry them)", "+-0"),
}
SC = d["scale"].value
tw, td = d["trench_w"].value, d["trench_d"].value
WALL, FLOOR = d["wall"].value, d["floor"].value
WB = tw + 2 * WALL  # band width along the coil axis
TB = td + FLOOR  # band thickness, radial
LIFT, TWIST = d["lift"].value, math.radians(d["twist"].value)

# Band centerline in the plane of S2's photo: r(theta) in mm about the loop's center, 8-harmonic fit to 54 points
# traced on the band (x to the right, y up; the tip of the teardrop is at the top).
C = [52.121, -0.975, -5.606, -3.598, -3.929, 1.707, -3.974, -0.065, 1.406, -0.493, 1.817, -0.084, -0.635, 0.23,
     -0.671, 0.027, 0.471]
TH_TW = math.radians(125.0)  # where the band twists and lifts (upper left in S2's photo)


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def r_of(th):
    v = C[0]
    for k in range(1, 9):
        v += C[2 * k - 1] * math.cos(k * th) + C[2 * k] * math.sin(k * th)
    return v


def path_pt(th):
    r = r_of(th)
    z = LIFT * math.exp(-(wrap(th - TH_TW) / math.radians(45)) ** 2)
    return cq.Vector(r * math.cos(th), r * math.sin(th), z)


def tangent(th, e=1e-5):
    return (path_pt(th + e) - path_pt(th - e)).normalized()


def frame_at(th):
    """Origin, trench-opening direction n and band-width direction b at theta."""
    p, t = path_pt(th), tangent(th)
    eo = cq.Vector(t.y, -t.x, 0).normalized()  # in-plane outward normal (the loop runs counterclockwise)
    phi = TWIST * math.exp(-(wrap(th - TH_TW) / math.radians(25)) ** 2)
    n = eo * math.cos(phi) + cq.Vector(0, 0, 1) * math.sin(phi)
    n = (n - t * n.dot(t)).normalized()
    b = t.cross(n)
    return p, n, b


# U-section about the band's center: u along n (out), v along b; the trench opens outward
prof = [(-TB / 2, -WB / 2), (TB / 2, -WB / 2), (TB / 2, -tw / 2), (TB / 2 - td, -tw / 2), (TB / 2 - td, tw / 2),
        (TB / 2, tw / 2), (TB / 2, WB / 2), (-TB / 2, WB / 2)]


def section(th):
    p, n, b = frame_at(th)
    return cq.Wire.makePolygon([p + n * u + b * v for u, v in prof], close=True)


N = 144  # ruled loft through N sections; two half lofts fused, so a cut across theta = 0 stays one solid
_h = N // 2
frame = (cq.Workplane().add(cq.Solid.makeLoft([section(2 * math.pi * i / N) for i in range(_h + 1)], ruled=True))
         .union(cq.Workplane().add(cq.Solid.makeLoft([section(2 * math.pi * i / N) for i in range(_h, N)] + [section(0)],
                                                     ruled=True))))

# cold-head plate: in the loop's plane on the camera side of S2's photo, its lower edge lapping the band's face; four holes
pw, ph, pt = d["plate_w"].value, d["plate_h"].value, d["plate_t"].value
px0, py_top = -0.6, -25.4
py_bot = -58.0  # laps the band's back face down to near its outer face (band centerline about -57 mm here)
plate = (cq.Workplane("XY").box(pw, py_top - py_bot, pt)
         .translate((px0, (py_top + py_bot) / 2, WB / 2 + pt / 2 - 0.2)))
hx, hy = d["hole_pitch_x"].value, d["hole_pitch_y"].value
holes = (cq.Workplane("XY").pushPoints([(px0 + sx * hx / 2, -39.9 + sy * hy / 2) for sx in (-1, 1) for sy in (-1, 1)])
         .circle(d["hole_d"].value / 2).extrude(40).translate((0, 0, -20)))
plate = plate.cut(holes)
frame = frame.union(plate)


def block(th, inward, depth, along, thick):
    """A block on the band at theta: inward from the inner face (overlapping the floor by 0.6 mm), or else on the band's
    back face, reaching from its inner face to past its outer face, clear of the trench mouth (for the current leads)."""
    p, n, b = frame_at(th)
    t = n.cross(b)
    if inward:
        c = p - n * (TB / 2 + depth / 2 - 0.6)
    else:
        c = p + n * (depth / 2 - TB / 2) - b * (WB / 2 + thick / 2 - 0.2)
    rect = ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))
    w1, w2 = (cq.Wire.makePolygon([c + t * (s * along / 2) + n * (su * depth) + b * (sv * thick) for su, sv in rect],
                                  close=True) for s in (-1, 1))
    return cq.Workplane().add(cq.Solid.makeLoft([w1, w2], ruled=True))


lw = d["lead_w"].value
# tab with a hole on the right flank (S2 fig. 2), reaching 12 mm inward
tab = block(0.0, True, 12.0, 8.0, 3.0)
tab = tab.cut(cq.Workplane("XY").circle(1.6).extrude(30).translate((r_of(0.0) - TB / 2 - 8.0, 0, -15)))
frame = frame.union(tab)
# blocks for the 12 mm current leads: one inward on the left flank, one inward low on the right, one on the back face
# reaching outward at the lower left (S2 fig. 2; S1 fig. 1 shows the same, mirrored)
frame = frame.union(block(math.radians(200), True, 13.0, 14.0, 10.0))
frame = frame.union(block(math.radians(322), True, 9.0, lw, 8.0))
frame = frame.union(block(math.radians(240), False, TB + 9.0, lw, 6.0))

part = Part(
    slug="epos-alsi10mg-nonplanar-coil-winding-frame",
    name="EPOS non-planar ReBCO test coil: SLM AlSi10Mg winding frame (strain-optimized, 10-cm scale)",
    catalog_id="epos-alsi10mg-nonplanar-coil-winding-frame", material="AlSi10Mg", process="LPBF", grade="C",
    grade_reason="the loop's outline, the cold-head plate and its holes and the blocks are traced from S2's photo of a "
                 "printed frame of the same design above a 10 cm scale bar; the trench (3.2 x 5 mm) and leads are stated "
                 "(S1); the out-of-plane lift, the band's twist and its walls are estimated.",
    sources=S, dims=d,
    plausible=["the out-of-plane lift (10 mm) and the band's twist (up to 80 degrees) on the upper flank",
               "the band's walls and floor outside the stated trench", "block depths and the plate's thickness"],
    pins_down=["a teardrop loop about 101 x 117 mm on its band centerline, about 107 x 124 mm over the band (128 mm "
               "with the lower lead block), traced from S2's "
               "photo against its 10 cm bar",
               "AlSi10Mg SLM frame with a 3.2 mm wide, 5 mm deep trench for 3 mm ReBCO tape (S1)",
               "a 41 x 28 mm cold-head plate with four holes on a 23.4 x 11.2 mm pitch, a tab with a hole and three lead "
               "blocks (S2 fig. 2)",
               "largest scan deviation about 0.3 mm in the most non-planar region (S1)", "cooled to ~60 K on a cryocooler (S1)"],
    still_guessed=["the 3D path out of the photo's plane (no side view to scale)", "the band's twist and wall sizes",
                   "the blocks' depth"],
    min_wall=WALL, min_hole=tw, section_axis="x", section_at=0.0,
    method="The band's centerline was traced on S2's fig. 2 photo of the printed steel frame of the same design at 5 degree "
           "steps (6.5 px/mm from the 10 cm bar) and fitted with an 8-harmonic r(theta), about 101 x 117 mm. A U-section "
           "(3.2 x 5 mm trench between 2 mm walls, 1.5 mm floor) is lofted through 144 sections, trench opening outward; "
           "on the upper flank the band twists up to 80 degrees and the loop lifts 10 mm (both est.). The 41 x 28 mm plate "
           "(four holes), the tab and three lead blocks are placed from the same photo.",
    print_note="About 107 x 128 x 19 mm, so it fits FT-1 only at about 0.4x; print the twisting arc of the upper flank at "
               "full size (about 39 x 40 mm, 11 mm tall) to check the trench through the twist, the region S1's scan found "
               "the largest deviation in.",
    section_suggestion="the twisting arc of the upper flank at full size",
    role="Printed support and winding frame of a non-planar high-temperature-superconductor stellarator coil.",
    view=(0.45, -0.75, 1.5),
)
finish(part, frame, HERE)
