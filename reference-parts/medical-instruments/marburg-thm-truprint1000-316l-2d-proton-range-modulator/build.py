"""Laser-melted 316L 2D range modulator for scanned proton therapy (Simeonov et al., Z Med Phys 2021; TRUMPF TruPrint
1000). Reconstruction for digital-alloy-lab issue 580. The pin count, pitch, base plate, wall thickness, overall size
and pin-height scaling are stated, and the pin profile is digitized from the published plot (grade B). Run with the
CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Monte Carlo simulations and dose measurements of 2D range-modulators for scanned particle therapy "
           "(Z Med Phys 31 (2021) 203-214)", "Simeonov, Weber, Schuy, Engenhart-Cabillic, Penchev, Durante, Zink "
           "(THM Giessen, GSI, Marburg Ion-Beam Therapy Center)", "2021",
           "https://doi.org/10.1016/j.zemedi.2020.06.008", "copyrighted (read in the thesis S2, which reprints it)",
           "sec. 2.1-2.2: 19 x 19 pins on a 3 x 3 mm pin base, 1 mm base plate, 3 mm side walls, positioning bars; "
           "316L at 7.95 g/cm3 on a TRUMPF TruPrint 1000; steel RM 66 x 69 x 60 mm, about 7 h build; pin heights "
           "scaled by a water-equivalent stopping power of 5.60; fig. 2 pin profile; fig. 4 photo"),
    Source("S2", "Development, manufacturing and validation of 2D and 3D range-modulators for scanned particle "
           "therapy (doctoral thesis, Philipps-Universitaet Marburg)", "Y. Simeonov", "2024",
           "https://doi.org/10.17192/z2024.0170", "open access thesis (cited; figures not reproduced)",
           "fig. 7 (= S1 fig. 2): improved pin profile, height 0-50 mm water equivalent vs half pin base 0-1.5 mm; "
           "fig. 8 (= S1 fig. 4): photo of the steel RM with its wall and three positioning bars"),
]
# improved pin profile from S2 fig. 7(a): (water-equivalent height mm, half-width mm), digitized
PROFILE = [(0.0, 1.228), (2, 1.214), (4, 1.167), (6, 1.102), (8, 1.054), (10, 1.010), (14, 0.928), (18, 0.849),
           (22, 0.776), (26, 0.706), (30, 0.636), (34, 0.564), (38, 0.491), (42, 0.407), (45, 0.332), (47.5, 0.270),
           (50.0, 0.245)]
d = {
    "n_pins": Dim(19, "S1 sec. 2.1 (stated): 19 x 19 pins", "exact", unit="per side"),
    "pitch": Dim(3.0, "S1 sec. 2.1 (stated): pin base increased to 3 mm x 3 mm", "exact (design)"),
    "base_plate": Dim(1.0, "S1 sec. 2.1 (stated): 1 mm thick base plate", "design"),
    "wall": Dim(3.0, "S1 sec. 2.1 (stated): 3 mm thick side walls", "design"),
    "sobp_wet": Dim(50.0, "S1 fig. 2 / S2 fig. 7 (stated): pin optimized for a 5 cm SOBP, 50 mm water-equivalent tall",
                    "design"),
    "rsp": Dim(5.60, "S1 sec. 2.1 (stated): water-equivalent relative stopping power of 316L, 5.60, used to scale the "
                     "pin height", "FLUKA value", unit="-"),
    "pin_h": Dim(8.93, "computed: 50 mm / 5.60", "+-0.1 mm"),
    "base_half": Dim(1.228, "S2 fig. 7(a), digitized: half-width at the pin foot (groove 0.54 mm wide)", "+-0.02 mm"),
    "tip_half": Dim(0.245, "S2 fig. 7(a), digitized: flat tip, half-width 0.245 mm", "+-0.02 mm"),
    "overall_x": Dim(69.0, "S1 sec. 2.2 (stated): steel RM 66 x 69 x 60 mm; 57 mm of pins + 2 x 3 mm walls + 2 x 3 mm "
                           "side bars = 69 mm (our reading of the three numbers)", "stated"),
    "overall_y": Dim(66.0, "S1 sec. 2.2 (stated); 57 + 2 x 3 mm walls + 3 mm back bar = 66 mm (our reading)", "stated"),
    "overall_z": Dim(60.0, "S1 sec. 2.2 (stated): taken as the top of the center positioning bar", "stated"),
    "wall_h": Dim(10.0, "est.: walls just above the pin tips (1 mm plate + 8.93 mm pins) as in S1 fig. 4", "+-1 mm"),
    "bar_t": Dim(3.0, "est.: makes the stated 66 and 69 mm add up (see overall_x, overall_y)", "+-1 mm"),
    "bar_w": Dim(6.0, "est.: S1 fig. 4, bar width about a tenth of the frame width", "+-2 mm"),
    "side_bar_h": Dim(42.0, "est.: S1 fig. 4, side bars about 0.7 of the center bar's height", "+-8 mm"),
    "notch": Dim(2.0, "est.: S1 fig. 4, laser-alignment notch near the top of each side bar and a cross-slot on "
                      "the center bar", "+-1 mm"),
}
v = lambda k: float(d[k].value)
n, p, tb, tw = int(v("n_pins")), v("pitch"), v("base_plate"), v("wall")
scale = v("pin_h") / v("sobp_wet")
field = n * p                                  # 57 mm
outer = field + 2 * tw                         # 63 mm frame


def pin_solid():
    """One pin as a polyhedron: planar trapezoids between the digitized squares (lighter to fuse than a loft)."""
    rings = [[cq.Vector(sx * a, sy * a, tb + h * scale) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
             for h, a in PROFILE]
    faces = [cq.Face.makeFromWires(cq.Wire.makePolygon(rings[0][::-1], close=True))]
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for k in range(4):
            faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon(
                [r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]], close=True)))
    faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon(rings[-1], close=True)))
    return cq.Solid.makeSolid(cq.Shell.makeShell(faces)).fix()


pin = pin_solid()
pins = []
for i in range(n):
    for j in range(n):
        pins.append(pin.moved(cq.Location(cq.Vector(-field / 2 + p * (i + 0.5), -field / 2 + p * (j + 0.5), 0))))
plate = cq.Workplane("XY").box(outer, outer, tb, centered=(True, True, False)).val()
frame = (cq.Workplane("XY").box(outer, outer, v("wall_h") - tb, centered=(True, True, False))
         .cut(cq.Workplane("XY").box(field, field, v("wall_h") + 1, centered=(True, True, False)).translate((0, 0, -0.5)))
         ).translate(cq.Vector(0, 0, tb)).val()   # walls stand on the plate
bt, bw, nt = v("bar_t"), v("bar_w"), v("notch")
bars = []
for sx in (-1, 1):   # side bars on the outside of the two side walls, with a notch near the top
    b = cq.Workplane("XY").box(bt, bw, v("side_bar_h"), centered=(True, True, False)).translate(
        (sx * (outer / 2 + bt / 2), 0, 0))
    b = b.cut(cq.Workplane("XY").box(bt + 1, nt, nt, centered=(True, True, False)).translate(
        (sx * (outer / 2 + bt / 2), 0, v("side_bar_h") - 3 * nt)))
    bars.append(b.val())
cb = cq.Workplane("XY").box(bw, bt, v("overall_z"), centered=(True, True, False)).translate((0, outer / 2 + bt / 2, 0))
cb = cb.cut(cq.Workplane("XY").box(nt, bt + 1, 2 * nt, centered=(True, True, False)).translate(
    (0, outer / 2 + bt / 2, v("overall_z") - 2 * nt)))
bars.append(cb.val())
# every piece only touches its neighbors (no overlap), so OCC's glue mode fuses them cheaply
body = cq.Workplane("XY").add(plate.fuse(frame, *bars, *pins, glue=True))

part = Part(
    slug="marburg-thm-truprint1000-316l-2d-proton-range-modulator",
    name="Laser-melted 316L 2D range modulator for scanned proton therapy, 19 x 19 pyramid pins (THM Giessen / GSI / "
         "Marburg Ion-Beam Therapy Center; TRUMPF TruPrint 1000)",
    catalog_id="marburg-thm-truprint1000-316l-2d-proton-range-modulator", material="316L", process="LPBF",
    grade="B",
    grade_reason="S1 states the pin count (19 x 19), the 3 mm pin base, the 1 mm base plate, the 3 mm walls, the "
                 "overall 66 x 69 x 60 mm and the stopping-power factor that sets the pin height (50 mm / 5.60 = "
                 "8.93 mm). The pin profile is digitized from S1's published plot (S2 fig. 7). Only the bar heights, "
                 "widths and notches are estimated from the photo.",
    sources=S, dims=d,
    plausible=["positioning-bar heights, widths and notches (photo, S1 fig. 4)",
               "wall height just above the pin tips", "pins as polyhedra through 17 digitized squares"],
    pins_down=["a 57 x 57 mm field of 361 pyramid pins on a 3 mm pitch, 8.9 mm tall, on a 1 mm plate (S1)",
               "the pin profile: 2.46 mm square at the foot (0.54 mm grooves), 0.49 mm flat tip (S1 fig. 2)",
               "the 66 x 69 x 60 mm envelope and the 7 h build on a TruPrint 1000 in 316L (S1)"],
    still_guessed=["bar heights and notch shapes", "wall height", "any support or build-plate features"],
    min_wall=0.49, min_hole=0.54, section_axis="x", view=(1, -1.2, 0.9),
    role="A static beam modulator placed in front of a target in a scanned proton beam: each pyramid pin spreads the "
         "single-energy Bragg peak into a 5 cm spread-out Bragg peak (SOBP), so one energy layer covers the target "
         "depth. S1 used it to test the workflow before patient-specific 3D modulators; measured dose agreed with "
         "Monte Carlo to within 4 %, with small distal-edge errors traced to the laser-melting accuracy.",
    method="""
1. S1 states 19 x 19 pins on a 3 x 3 mm base, a 1 mm base plate, 3 mm side walls, positioning bars, 316L on a
   TruPrint 1000, and an overall 66 x 69 x 60 mm. The three numbers add up if the pins fill 57 x 57 mm inside the
   walls (63 mm frame), two 3 mm side bars sit on the outside of opposite walls (69 mm) and one 3 mm bar on the back
   wall (66 mm), reaching 60 mm high.
2. The improved pin profile (half-width vs water-equivalent height, 0-50 mm) is digitized from S1 fig. 2 / S2 fig. 7
   at 17 heights and scaled in height by S1's stopping-power factor 5.60: 8.93 mm tall, 2.46 mm square at the foot,
   0.49 mm square at the flat tip.
3. Each pin is a polyhedron through those squares; 361 copies are fused with the plate, the walls and the bars.
""",
    section_suggestion="a 34 mm disk of the pin field with its 1 mm plate on the D40 plate (10 mm tall)",
    print_note="""
The whole modulator (69 x 66 x 60 mm) is too big for FT-1, but the part that matters is the pin field: 1 mm plate plus
8.9 mm pins, 10 mm tall. A 34 mm disk of it fits the D40 plate (11 x 11 pins), and a 45 mm wide strip with one wall
fits the T3 plate under its 11 mm height. The pins are a clean resolution test in FT-1's second powder: 0.49 mm tips,
0.54 mm grooves at the foot, and a 50-step dose response that shows any profile error in a proton beam.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.2)
