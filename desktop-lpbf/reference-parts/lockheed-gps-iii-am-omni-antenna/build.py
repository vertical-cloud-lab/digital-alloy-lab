"""Lockheed Martin GPS III omnidirectional TT&C antenna: one-piece additively manufactured 6061-based aluminum, on GPS III
SV10. Envelope reconstruction for issue 430 (grade D): the shape (teardrop) is described but no dimension is public.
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
    Source("S1", "Omnidirectional GPS antenna 3D printed by Lockheed Martin", "VoxelMatters", "2023-02-07",
           "https://www.voxelmatters.com/omnidirectional-gps-antenna-3d-printed-by-lockheed-martin.md",
           "copyrighted, cited only", "6061-based aluminum alloy, one piece replacing hand-soldered parts, GPS III SV10"),
    Source("S2", "3D-Printed GPS Antenna a Pathfinder for Future Satellites", "Lockheed Martin", "2023",
           "https://www.lockheedmartin.com/en-us/news/features/2023/3d-printed-gps-antenna-a-pathfinder-for-future-satellites.html",
           "copyrighted, cited only", "teardrop-shaped omni antenna; photo (page refused the runner)"),
]
lam = 299.79 / 2.2  # mm, free-space wavelength at an assumed 2.2 GHz S-band TT&C downlink
d = {
    "wavelength": Dim(round(lam, 1), "est.: S-band TT&C (about 2.2 GHz) assumed", "+-15 %"),
    "height": Dim(165.0, "est.: about 1.2 wavelengths overall, a common size for a broadband omni radiator", "+-50 mm"),
    "max_dia": Dim(90.0, "est.: teardrop maximum diameter, about 0.65 wavelength", "+-30 mm"),
    "neck_dia": Dim(28.0, "est.: narrow end of the teardrop where the coaxial feed enters", "+-10 mm"),
    "wall": Dim(2.0, "est.: printed radiator wall", "+-1 mm"),
    "flange_dia": Dim(110.0, "est.: mounting flange", "+-20 mm"),
    "flange_t": Dim(5.0, "est.", "+-2 mm"),
    "coax_bore": Dim(12.0, "est.: TNC/SMA-class coaxial feed bore", "+-4 mm"),
    "bolt_dia": Dim(4.4, "est.: M4 clearance holes, six on a 94 mm circle", "+-1 mm"),
}
R, h, rn = d["max_dia"].value / 2, d["height"].value, d["neck_dia"].value / 2
t, rf, tf = d["wall"].value, d["flange_dia"].value / 2, d["flange_t"].value
z_neck = 30.0
outer = (cq.Workplane("XZ").moveTo(0, 0).lineTo(rf, 0).lineTo(rf, tf).lineTo(rn, tf).lineTo(rn, z_neck)
         .spline([(R * 0.68, 70.0), (R, 112.0), (R * 0.82, 142.0), (0.0, h)], includeCurrent=True).close()
         .revolve(360, (0, 0, 0), (0, 1, 0)))
cav = (cq.Workplane("XZ").moveTo(0, z_neck).lineTo(rn - t, z_neck)
       .spline([(R * 0.68 - t, 70.0), (R - t, 112.0), (R * 0.82 - t, 141.0), (0.0, h - t)], includeCurrent=True).close()
       .revolve(360, (0, 0, 0), (0, 1, 0)))
body = outer.cut(cav)
body = body.cut(cq.Workplane("XY").circle(d["coax_bore"].value / 2).extrude(z_neck + 1.0).translate((0, 0, -0.5)))
pts = [(47.0 * math.cos(math.radians(a)), 47.0 * math.sin(math.radians(a))) for a in range(0, 360, 60)]
body = body.cut(cq.Workplane("XY").pushPoints(pts).circle(d["bolt_dia"].value / 2).extrude(tf + 2).translate((0, 0, -1)))

part = Part(
    slug="lockheed-gps-iii-am-omni-antenna",
    name="Lockheed Martin GPS III omnidirectional TT&C antenna (one-piece additively manufactured 6061-type aluminum, GPS III SV10)",
    catalog_id="lockheed-gps-iii-am-omni-antenna",
    material="6061-RAM2",
    process="LPBF (est.; sources say additive manufacturing)",
    grade="D",
    grade_reason="the sources give the function, the one-piece aluminum construction and a teardrop shape but no dimension; "
                 "the size is an S-band estimate.",
    sources=S,
    dims=d,
    plausible=["every dimension (S-band sizing)", "a hollow teardrop radiator fed by a coaxial bore through the neck",
               "the mounting flange and its bolt pattern", "6061-RAM2: S1 says a 6061-based aluminum alloy"],
    pins_down=["one-piece printed aluminum body replacing a hand-soldered assembly (S1)", "teardrop outline (S2)"],
    still_guessed=["size, wall and internal features (S1 says the part can only be made by AM, so it has internal "
                   "geometry not drawn here)", "the feed and connector"],
    min_wall=t, min_hole=d["bolt_dia"].value,
    section_axis="y", view=(1.0, -1.0, 0.5),
    role="The omnidirectional antenna of the GPS III satellites' telemetry, tracking and command subsystem, which keeps "
         "the satellite in contact with ground control in any attitude (S1). Lockheed Martin printed it in one piece of a "
         "6061-based aluminum alloy instead of hand-soldering several parts, qualified it in thermal and vibration tests, "
         "and integrated the first flight unit on GPS III SV10; GPS IIIF satellites are to use it too (S1).",
    method="""
1. S1 gives the function (TT&C omni), the alloy family and the one-piece construction; S2 describes a teardrop shape.
2. No dimension is public. The radiator is sized for an assumed 2.2 GHz S-band link (wavelength about 136 mm):
   165 mm tall, 90 mm maximum diameter, narrowing to a 28 mm neck over a coaxial feed bore.
3. A 110 mm flange with six M4 holes (est.) carries it; the shell wall is 2 mm (est.).
""",
    section_suggestion="the teardrop at 0.22x (about 24 x 24 x 36 mm) on the D40 plate, or a full-size 11 mm ring slice of the flange and neck",
    print_note="""
The whole antenna (110 x 110 x 165 mm, est.) is far larger than FT-1's beds. A 0.22x model fits the D40 plate
lying on its side; the closed teardrop dome needs internal supports or a drain hole. FT-1 prints AlSi10Mg, not the
6061-type alloy of the flight part, so the print is a shape check.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.05, angtol=0.2)
