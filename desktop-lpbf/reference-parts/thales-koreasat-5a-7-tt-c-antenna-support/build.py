"""Koreasat 5A / Koreasat 7 telemetry and command (TT&C) antenna support (Thales Alenia Space, printed by Poly-Shape
on a Concept Laser X line 1000R, AlSi7Mg, 2015). Reconstruction for issue 430: a four-legged bionic lattice tower
carrying two square antenna interface frames at different heights and tilts, sized to the stated envelope
(447 x 204.5 x 391 mm) and checked against the stated mass (1.13 kg).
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
    Source("S1", "Koreasat 5A and 7 telecom satellites to include the largest 3D printed parts ever made in Europe "
           "(press release)", "Thales Alenia Space / Thales Group", "2015-10-12",
           "https://www.thalesgroup.com/en/news-centre/press-releases/koreasat-5a-and-7-telecom-satellites-include-largest-3d-printed-parts",
           "copyrighted, cited only (read through the lab network 2026-12-13)",
           "'some 45cm by 40cm by 21cm', aluminum, two identical parts from one batch on the X line 1000R at "
           "Poly-Shape, bio-design, vibration acceptance passed, 22 % lighter, 30 % cheaper, 1-2 months shorter; a "
           "similar support in orbit on TurkmenAlem since April 2015"),
    Source("S3", "Thales Alenia Space and Poly-Shape produce Europe's largest qualified 3D printed part (Concept "
           "Laser release)", "TCT Magazine", "2016",
           "https://www.tctmagazine.com/thales-alenia-space-poly-shape-largest-3d-print/",
           "copyrighted, cited only (photo kept in the private cache)",
           "447 x 204.5 x 391 mm, 1.13 kg, AlSi7Mg; photo of the two supports standing on a granite table "
           "(topology: four feet, lattice tower, two square interface frames)"),
    Source("S4", "Europe's largest qualified 3D metal printed part for satellites", "optics.org", "2016",
           "https://optics.org/news/europes-largest-qualified-3d-metal-printed-part-for-satellites",
           "copyrighted, cited only", "450 x 205 x 390 mm, 1.13 kg, AlSi7Mg, low porosity in validation"),
]
d = {
    "env_x": Dim(204.5, "S3 (stated 447 x 204.5 x 391 mm; S4 rounds to 205)", "+-1 mm",
                 note="narrow horizontal width"),
    "env_y": Dim(447.0, "S3 (stated); S1 gives about 45 cm", "+-1 mm", note="long horizontal length (est. axis)"),
    "env_z": Dim(391.0, "S3 (stated; read as the build height, x-y-z order)", "+-1 mm",
                 note="the photo shows the part standing on its feet; which stated length is the height is our "
                      "reading"),
    "mass": Dim(1130.0, "S3, S4 (stated 1.13 kg)", "+-1 %", unit="g", note="model volume x 2.67 g/cm3 is checked "
                                                                            "against this"),
    "frame_side": Dim(76.0, "S3 photo: frames about 0.19 x the 391 mm height across their flats", "+-15 mm"),
    "frame_bar": Dim(10.0, "est.: S3 photo, machined frame rim", "+-3 mm"),
    "frame_depth": Dim(14.0, "est.: S3 photo, box-like frame walls", "+-5 mm"),
    "frame_hole": Dim(4.5, "est.: M4 clearance, four per frame (S3 photo shows four corner holes)", "+-1 mm"),
    "upper_frame_z": Dim(360.0, "S3 photo: top frame at the top of the tower", "+-15 mm"),
    "mid_frame_z": Dim(235.0, "S3 photo: second frame about 0.6 x the height up", "+-25 mm"),
    "upper_tilt": Dim(30.0, "S3 photo: top frame face tilted outward", "+-15 deg", unit="deg"),
    "mid_tilt": Dim(50.0, "S3 photo: second frame face tilted further outward", "+-15 deg", unit="deg"),
    "foot_pad": Dim(26.0, "est.: square foot pads", "+-6 mm"),
    "foot_t": Dim(8.0, "est.: foot pad thickness", "+-3 mm"),
    "foot_hole": Dim(5.5, "est.: one M5 clearance per foot", "+-1 mm"),
    "leg_r": Dim(5.8, "est.: main leg radius, sized with the others to the stated 1.13 kg", "+-2 mm"),
    "brace_r": Dim(3.8, "est.: lattice member radius (S3 photo: about 2/3 of the legs)", "+-1.5 mm"),
}
V = cq.Vector
X, Y, Z = d["env_x"].value, d["env_y"].value, d["env_z"].value
fs, fb, fd = d["frame_side"].value, d["frame_bar"].value, d["frame_depth"].value
rl, rb = d["leg_r"].value, d["brace_r"].value
pad, pt = d["foot_pad"].value, d["foot_t"].value


def strut(p0, p1, ra, rb_=None):
    v = V(*p1) - V(*p0)
    if rb_ is None or abs(rb_ - ra) < 1e-6:
        return cq.Solid.makeCylinder(ra, v.Length, V(*p0), v.normalized())
    return cq.Solid.makeCone(ra, rb_, v.Length, V(*p0), v.normalized())


def ball(p, r):
    return cq.Solid.makeSphere(r, V(*p), angleDegrees1=-90, angleDegrees2=90)


def rotx(p, t):
    c, s_ = math.cos(math.radians(t)), math.sin(math.radians(t))
    return (p[0], p[1] * c - p[2] * s_, p[1] * s_ + p[2] * c)


def frame(center, tilt):
    """Square box frame (antenna interface): face normal tilted toward -Y by `tilt` deg; returns solid and the
    four corner nodes on its back face."""
    w = (cq.Workplane("XY").rect(fs, fs).extrude(fd).cut(cq.Workplane("XY").rect(fs - 2 * fb, fs - 2 * fb).extrude(fd))
         .faces(">Z").workplane().rect(fs - fb, fs - fb, forConstruction=True).vertices().hole(d["frame_hole"].value))
    w = w.rotate((0, 0, 0), (1, 0, 0), tilt).translate(center)
    k = fs / 2 - fb / 2
    nodes = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = rotx((sx * k, sy * k, 0.0), tilt)
            nodes[(sx, sy)] = (p[0] + center[0], p[1] + center[1], p[2] + center[2])
    return w.val(), nodes


# frames: both on the -Y side of the tower, the upper one above and inboard of the lower one (S3 photo)
yU, yM = -Y / 2 + 59.0, -Y / 2 + fs / 2 - 3.0
FU, nU = frame((0.0, yU, d["upper_frame_z"].value), d["upper_tilt"].value)
FM, nM = frame((0.0, yM, d["mid_frame_z"].value), d["mid_tilt"].value)
# feet: four pads spanning the envelope's width and the +Y end
xf = X / 2 - pad / 2
yf_front, yf_back = -Y / 2 + 95.0, Y / 2 - pad / 2
feet_xy = [(-xf, yf_front), (xf, yf_front), (-xf, yf_back), (xf, yf_back)]
feet = (cq.Workplane("XY").pushPoints(feet_xy).rect(pad, pad).extrude(pt)
        .faces(">Z").workplane().pushPoints(feet_xy).hole(d["foot_hole"].value))
F = [(x, y, pt) for x, y in feet_xy]
# knee nodes part-way up the back legs, a crown node under the upper frame
K = [(-X / 2 + 22.0, 40.0, 190.0), (X / 2 - 22.0, 40.0, 190.0)]
C = [(-28.0, yU + 45.0, 300.0), (28.0, yU + 45.0, 300.0)]

parts = [feet.val(), FU, FM]
for i, sx in enumerate((-1, 1)):
    fF, fB, k, c = F[i], F[2 + i], K[i], C[i]
    parts += [strut(fB, k, rl), ball(k, rl), strut(k, c, rl, rb + 1), ball(c, rb + 1),       # back leg to crown
              strut(c, nU[(sx, 1)], rb + 1), strut(c, nU[(sx, -1)], rb),                    # crown to upper frame
              strut(fF, nM[(sx, -1)], rl), strut(fF, nM[(sx, 1)], rb),                      # front leg to mid frame
              strut(nM[(sx, 1)], nU[(sx, -1)], rb), strut(nM[(sx, 1)], c, rb),              # mid frame to upper
              strut(fF, k, rb), strut(fB, nM[(sx, 1)], rb),                                 # side-face X bracing
              strut(k, nM[(sx, -1)], rb)]
parts += [strut(K[0], K[1], rb), strut(C[0], C[1], rb), strut(F[0], K[1], rb), strut(F[1], K[0], rb),
          strut(F[2], C[1], rb), strut(F[3], C[0], rb)]

body = parts[0].fuse(*parts[1:]).clean()
sols = body.Solids()
body = max(sols, key=lambda s_: s_.Volume()) if len(sols) > 1 else sols[0]

part = Part(
    slug="thales-koreasat-5a-7-tt-c-antenna-support",
    name="Koreasat 5A / 7 TT&C antenna support (Thales Alenia Space / Poly-Shape, LPBF AlSi7Mg, 2015)",
    catalog_id="thales-koreasat-5a-7-tt-c-antenna-support",
    material="F357",
    process="LPBF (Concept Laser X line 1000R at Poly-Shape)",
    grade="C",
    grade_reason="overall envelope (447 x 204.5 x 391 mm) and mass (1.13 kg) are stated (S3, S4); the topology (four "
                 "feet, lattice tower, two square interface frames at different heights and tilts) is read off the "
                 "one public photo (S3) and scaled to that envelope; members and frame positions are estimates.",
    sources=S,
    dims=d,
    plausible=["every member's path and section: the real part is a freeform 'bio-design' lattice; this model keeps "
               "its load paths and is sized to the stated mass",
               "which stated length is the height (391 mm, read as the build height) and which way the frames face",
               "frame bolt pattern (four M4 per frame) and one M5 per foot"],
    pins_down=["envelope 447 x 204.5 x 391 mm and mass 1.13 kg (S3, S4); AlSi7Mg (S3)",
               "two square, machined antenna interface frames on one part, one at the top and one lower and further "
               "out, on a four-legged lattice (S3 photo)"],
    still_guessed=["frame size (76 mm), depth and tilts", "foot positions and fasteners", "member count and sizes"],
    min_wall=fb, min_hole=d["frame_hole"].value,
    section_axis="x", section_at=0.0, view=(1.2, -1.0, 0.6),
    role="Support structure for the telemetry and command (TT&C) antennas on Thales Alenia Space's Koreasat 5A and "
         "Koreasat 7 geostationary telecom satellites (launched 2017). It stands on the spacecraft panel on four feet "
         "and carries two antenna interface frames at different heights and angles. Topology-optimized ('bio-"
         "design') and printed in AlSi7Mg by Poly-Shape on Europe's largest LPBF machine at the time, it was 22 % "
         "lighter, about 30 % cheaper and 1-2 months quicker than the conventional design and passed vibration "
         "acceptance (S1).",
    method="""
1. Envelope and mass are stated: 447 x 204.5 x 391 mm and 1.13 kg (S3; S4 rounds to 450 x 205 x 390 mm; S1 gives
   about 45 x 40 x 21 cm). The 391 mm is read as the height (Concept Laser lists x-y-z).
2. The photo in S3 shows two identical supports standing on their feet: a lattice tower with four feet and two square,
   machined frames with corner holes, one at the top and one lower and further out, both tilted outward.
3. Frame size (about 0.19 x the height across the flats, 76 mm) and heights (top, about 0.6 x up) are read off that
   photo at the 391 mm height; tilts are estimates.
4. Members follow the photo's load paths (two back legs with knees to a crown under the top frame, front legs to the
   lower frame, X bracing on the sides) and their radii were set so the volume x 2.67 g/cm3 lands near 1.13 kg.
""",
    section_suggestion="one square interface frame with its strut roots (about 80 x 80 x 11 mm slice; the 76 mm "
                       "frame fits the T3 plate's 108 x 47 mm area only at 0.6x, or full size as a quarter-frame "
                       "corner with its bolt boss)",
    print_note="""
The part is 0.45 m long, so FT-1 can only take a slice. A full-size corner of an interface frame (bolt boss, rim and
two strut roots, about 45 x 40 x 11 mm) fits the T3 plate; the whole frame fits at about 0.6x. AlSi7Mg is close to
FT-1's AlSi10Mg. The lattice's 45-60 deg members build without supports when the part stands as photographed.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body), HERE, tol=0.1, angtol=0.3)
