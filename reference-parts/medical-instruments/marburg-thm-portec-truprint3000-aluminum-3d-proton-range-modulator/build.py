"""Laser-melted aluminum patient-specific 3D range modulator for a lung target in scanned proton therapy (Simeonov et
al., Biomed Phys Eng Express 2022; TRUMPF TruPrint 3000). Reconstruction for digital-alloy-lab issue 580. The pin
pitch, pin profile, pin-height range, walls and bars follow the paper and its sister 2D modulator; the field size is
scaled from the photo and the pin and pedestal heights stand in for the patient-specific map (grade D). Run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Development, Monte Carlo simulations and experimental evaluation of a 3D range-modulator for a "
           "complex target in scanned proton therapy (Biomed Phys Eng Express 8 (2022) 035006)",
           "Simeonov, Weber, Schuy, Engenhart-Cabillic, Penchev, Flatten, Zink (THM Giessen, Marburg, GSI)", "2022",
           "https://doi.org/10.1088/2057-1976/ac5937", "CC BY 4.0",
           "sec. 2.1: pins sampled from a database of single pins 10-60 mm tall (water equivalent) on a 3 mm base, "
           "one scan spot per pin on a 3 mm raster, extra edge pins, positioning bars, side walls; aluminum 3D RM on a "
           "TRUMPF TruPrint 3000 (fig. 5 photo); 150.68 MeV/u protons; right-lung target; gamma pass about 99 % (2D)"),
    Source("S2", "Development, manufacturing and validation of 2D and 3D range-modulators for scanned particle "
           "therapy (doctoral thesis, Philipps-Universitaet Marburg)", "Y. Simeonov", "2024",
           "https://doi.org/10.17192/z2024.0170", "open access thesis (cited; figures not reproduced)",
           "fig. 13 (= S1 fig. 2): lung target, single 50 mm pin, optimized modulator; fig. 15 (= S1 fig. 5): photo "
           "of the aluminum 3D RM; fig. 7: the improved pin profile shared with the 2D modulators"),
    Source("S3", "Monte Carlo simulations and dose measurements of 2D range-modulators for scanned particle therapy "
           "(Z Med Phys 31 (2021) 203-214)", "Simeonov et al.", "2021", "https://doi.org/10.1016/j.zemedi.2020.06.008",
           "copyrighted (read in S2)", "1 mm base plate and 3 mm side walls of the sister 2D modulators"),
]
PROFILE = [(0.0, 1.228), (0.04, 1.214), (0.08, 1.167), (0.12, 1.102), (0.16, 1.054), (0.20, 1.010), (0.28, 0.928),
           (0.36, 0.849), (0.44, 0.776), (0.52, 0.706), (0.60, 0.636), (0.68, 0.564), (0.76, 0.491), (0.84, 0.407),
           (0.90, 0.332), (0.95, 0.270), (1.00, 0.245)]   # S2 fig. 7(a), heights as a fraction of the pin
d = {
    "pitch": Dim(3.0, "S1 sec. 2.1 (stated): 3 mm pin base, one scan spot per pin on a 3 mm raster", "exact"),
    "pin_wet_min": Dim(10.0, "S1 sec. 2.1 (stated): pin database 10-60 mm (water equivalent)", "stated"),
    "pin_wet_max": Dim(60.0, "S1 sec. 2.1 (stated)", "stated"),
    "rsp_al": Dim(2.10, "est.: water-equivalent ratio of aluminum for 100-150 MeV protons (about 2.1); S1 says only "
                        "that the aluminum pins are much shorter than the polymer ones", "+-0.05", unit="-"),
    "field_n": Dim(27, "S2 fig. 15, counted: about 27 pins across the widest row", "+-2", unit="pins"),
    "field_rows": Dim(25, "S2 fig. 15, counted (foreshortened): about 25 rows", "+-3", unit="pins"),
    "inner": Dim(90.0, "S2 fig. 15, scaled from the 3 mm pitch: about 30 pitches inside the walls", "+-6 mm"),
    "wall": Dim(3.0, "S3 (stated for the sister 2D modulators); est. the same here", "+-1 mm"),
    "floor": Dim(1.0, "S3 (stated for the 2D modulators: 1 mm base plate); est. the same here", "+-0.5 mm"),
    "pin_wet_used": Dim(40.0, "est.: tallest stand-in pin, 40 mm water equivalent (19 mm of aluminum), so the pins "
                              "stay below the walls as in S2 fig. 15", "+-10 mm"),
    "pedestal_max": Dim(4.0, "est.: base material under the pins shapes the distal edge (S1 sec. 2.1); up to about "
                             "8 mm water equivalent here", "+-3 mm"),
    "wall_h": Dim(25.0, "S2 fig. 15, est.: wall height about a quarter of the box width", "+-5 mm"),
    "bar_h": Dim(60.0, "est.: center positioning bar, as on the 2D modulator (60 mm)", "+-15 mm"),
    "side_bar_h": Dim(45.0, "est.: S2 fig. 15, side bars about 0.7 of the center bar", "+-10 mm"),
}
v = lambda k: float(d[k].value)
p, tw, tf = v("pitch"), v("wall"), v("floor")
inner = v("inner")
outer = inner + 2 * tw
nx, ny = int(v("field_n")), int(v("field_rows"))
ax, ay = nx * p / 2, ny * p / 2   # half extents of the target outline


def inside(x, y):
    """Beam's-eye outline of the target plus margin pins: a lobed ellipse (stand-in for the lung PTV)."""
    th = math.atan2(y / ay, x / ax)
    r = math.hypot(x / ax, y / ay)
    return r <= 1.0 - 0.08 * math.cos(2 * th + 0.6) - 0.06 * math.sin(3 * th)


def pin(hgt, base_z):
    """One pin as a polyhedron through the profile's squares, standing on base_z (touching, for a glue union)."""
    rings = [[cq.Vector(sx * a, sy * a, base_z + f * hgt) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
             for f, a in PROFILE]
    faces = [cq.Face.makeFromWires(cq.Wire.makePolygon(rings[0][::-1], close=True))]
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for k in range(4):
            faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon(
                [r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]], close=True)))
    faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon(rings[-1], close=True)))
    return cq.Solid.makeSolid(cq.Shell.makeShell(faces)).fix()


shapes = []
cells = []
for i in range(-nx // 2, nx // 2 + 1):
    for j in range(-ny // 2, ny // 2 + 1):
        x, y = i * p, j * p
        if not inside(x, y):
            continue
        rr = min(1.0, math.hypot(x / ax, y / ay))
        wet = v("pin_wet_min") + (v("pin_wet_used") - v("pin_wet_min")) * (1 - rr ** 2)  # thicker target mid-field
        ped = round(v("pedestal_max") * max(0.0, 0.5 + 0.5 * math.sin(0.9 * x / ax - 0.7 * y / ay)) ** 1.5 / 0.5) * 0.5
        cells.append((x, y, wet / v("rsp_al"), ped))
for x, y, h, ped in cells:
    if ped > 0:
        shapes.append(cq.Solid.makeBox(p, p, ped, pnt=cq.Vector(x - p / 2, y - p / 2, tf)))
    shapes.append(pin(h, tf + ped).moved(cq.Location(cq.Vector(x, y, 0))))
top = max(tf + ped + h for x, y, h, ped in cells)
plate = cq.Workplane("XY").box(outer, outer, tf, centered=(True, True, False)).val()
wall_h = max(v("wall_h"), round(top + 0.5, 1))
frame = (cq.Workplane("XY").box(outer, outer, wall_h - tf, centered=(True, True, False))
         .cut(cq.Workplane("XY").box(inner, inner, wall_h + 1, centered=(True, True, False)).translate((0, 0, -0.5)))
         ).translate(cq.Vector(0, 0, tf)).val()   # walls stand on the plate
bars = []
for sx in (-1, 1):
    b = cq.Workplane("XY").box(3.0, 6.0, v("side_bar_h"), centered=(True, True, False)).translate(
        (sx * (outer / 2 + 1.5), 0, 0))
    b = b.cut(cq.Workplane("XY").box(4.0, 2.0, 2.0, centered=(True, True, False)).translate(
        (sx * (outer / 2 + 1.5), 0, v("side_bar_h") - 6.0)))
    bars.append(b.val())
cb = cq.Workplane("XY").box(6.0, 3.0, v("bar_h"), centered=(True, True, False)).translate((0, outer / 2 + 1.5, 0))
bars.append(cb.val())
# every piece only touches its neighbors (no overlap), so OCC's glue mode fuses them cheaply
body = cq.Workplane("XY").add(plate.fuse(frame, *bars, *shapes, glue=True))
N_PINS = len(cells)

part = Part(
    slug="marburg-thm-portec-truprint3000-aluminum-3d-proton-range-modulator",
    name="Laser-melted aluminum patient-specific 3D range modulator for a lung target, about %d pins on a 3 mm pitch "
         "(THM Giessen / Marburg Ion-Beam Therapy Center; TRUMPF TruPrint 3000)" % N_PINS,
    catalog_id="marburg-thm-portec-truprint3000-aluminum-3d-proton-range-modulator", material="AlSi10Mg",
    process="LPBF", grade="D",
    grade_reason="S1 states the 3 mm pin pitch, the 10-60 mm (water equivalent) pin database, one scan spot per pin, "
                 "edge pins, walls and positioning bars, and shows the part in a photo, but gives no overall size or "
                 "pin-height map (the target is a patient's lung tumor). The field size is counted from the photo "
                 "on the 3 mm pitch, and the pin and pedestal heights are a smooth stand-in, so the shape is "
                 "plausible, not measured.",
    sources=S, dims=d,
    plausible=["a lobed-ellipse target outline about 27 x 25 pins", "pin heights from 10 mm (edge) to 40 mm (center) "
               "water equivalent, scaled by 2.1 for aluminum", "stepped pedestals up to 4 mm under the pins",
               "walls 25 mm tall (photo)",
               "walls, floor and bars as on the sister 2D modulator"],
    pins_down=["3 mm pin pitch and the improved pin profile (S1, S2)", "aluminum on a TRUMPF TruPrint 3000 (S1)",
               "positioning bars and side walls (S1 fig. 5)"],
    still_guessed=["the patient-specific pin and pedestal heights", "overall size (+-6 mm)", "wall and bar heights"],
    min_wall=0.49, min_hole=0.54, section_axis="x", view=(1, -1.2, 1.0),
    role="A patient-specific 3D range modulator: each pin spreads one scan spot's Bragg peak over the target's local "
         "thickness and the pedestal under it sets the distal depth, so a single proton energy layer can cover a "
         "whole lung tumor in a fraction of a second (for FLASH-rate treatment). The aluminum version tested "
         "laser melting against the resin original; measured dose passed gamma tests at about 99 % (2D).",
    method="""
1. S1 gives the pin pitch (3 mm, one scan spot per pin), the pin database (10-60 mm water equivalent) and the walls
   and bars; the improved pin profile is the 2D modulators' (S2 fig. 7), scaled to each pin's height.
2. The field size is counted in S1 fig. 5 / S2 fig. 15 on the 3 mm pitch: about 27 pins across, 25 rows, inside a
   walled box about 90 mm square.
3. The target outline is drawn as a lobed ellipse, pin heights fall from 40 mm water equivalent in the middle to 10
   mm at the edge (divided by 2.1 for aluminum: 19 to 4.8 mm), and stepped pedestals up to 4 mm stand in for the
   distal shaping; the walls are about 25 mm tall, as in the photo.
""",
    section_suggestion="none fixed (patient-specific); print the sister 2D modulator's pin field",
    print_note="""
At 102 x 99 mm with 25 mm walls the modulator does not fit FT-1, and its tallest stand-in pins (about 24 mm with their
pedestals) are over the D40 plate's 15 mm. The pins and heights are a patient's, so there is no fixed piece to print:
print the sister 2D modulator's pin field instead (same pins, known heights, in 316L).
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.03, angtol=0.25)
