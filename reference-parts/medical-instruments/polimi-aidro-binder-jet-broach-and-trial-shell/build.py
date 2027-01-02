"""Binder-jet 17-4PH test articles for hip instruments (Politecnico di Milano, printed by Aidro): an acetabular trial shell
(47.57 mm OD, 23.2 mm high, lightened with 5 oval radial holes and a central hole) and a 36 mm section of a femoral broach
(3 mm tooth pitch, 60 deg flanks), from Cocchi et al. 2024 and Candidori et al. 2025. Reconstruction for
digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design challenges in leveraging binder jetting technology to innovate the medical instrument field "
           "(Proc. Design Society, DESIGN 2024)", "Cocchi L, Mariani M, Graziosi S, Vigano R, Lecis N (Politecnico di "
           "Milano)", "2024", "https://doi.org/10.1017/pds.2024.176", "copyrighted, cited only",
           "Fig. 1 dimensioned drawings: trial shell OD 47.57 mm, section height 23.2 mm, 5 radial holes and a central "
           "hole; femoral broach 185.3 mm long, extracted sample 36 mm, tooth pitch 3 mm, 60 deg flank"),
    Source("S3", "Manufacturing of surgical instruments by Binder Jetting 3D printing: a feasibility study "
           "(Prog Addit Manuf)", "Candidori S, Cocchi L, Mariani M, Bestetti M, Vigano R, Graziosi S, Lecis N", "2025",
           "https://doi.org/10.1007/s40964-025-01259-2", "copyrighted, cited only",
           "trial cup: hollow hemisphere about 47.6 mm OD, 3 mm wall, flattened about 23 mm above the base, M6 hole "
           "for the positioning instrument, 5 lateral inspection holes in the lightened design (Fig. 4)"),
]
d = {
    "shell_od": Dim(47.57, "S1 Fig. 1C (stated)", "+-0.1 mm"),
    "shell_h": Dim(23.2, "S1 Fig. 1C section A-A (stated); S3 says about 23 mm", "+-0.2 mm"),
    "shell_wall": Dim(3.0, "S3 text (stated): 3 mm thick", "+-0.1 mm"),
    "m6_hole": Dim(6.0, "S3 text (stated): M6 threaded hole at the flat top, drawn as a 6 mm bore", "+-0.2 mm"),
    "radial_n": Dim(5, "S1 Fig. 1C and S3 (stated): 5 lateral holes", "", unit="count"),
    "radial_w": Dim(8.0, "est.: oval hole width read from the S3 Fig. 4b sketch against the 47.6 mm OD", "+-2 mm"),
    "radial_l": Dim(13.0, "est.: oval hole length (along the meridian), same sketch", "+-3 mm"),
    "radial_z": Dim(11.0, "est.: hole centers midway up the cup wall", "+-3 mm"),
    "broach_len": Dim(36.0, "S1 Fig. 1D (stated): extracted sample 36 mm", "+-0.2 mm"),
    "tooth_pitch": Dim(3.0, "S1 Fig. 1D (stated): tooth pitch 3 mm", "+-0.1 mm"),
    "tooth_flank": Dim(60.0, "S1 Fig. 1D (stated): 60 deg flank angle (included)", "+-2 deg", unit="deg"),
    "broach_w": Dim(16.0, "est.: mid-size femoral broach width (not on the cited sheet; the whole instrument is 185.3 mm "
                          "long)", "+-3 mm"),
    "broach_t": Dim(7.5, "est.: core thickness between the two toothed faces", "+-2 mm"),
}
v = lambda k: float(d[k].value)
R = v("shell_od") / 2
H = v("shell_h")
w = v("shell_wall")
# trial shell: hemisphere shell (outer R, inner R - w) cut flat at H; open at the base
outer = cq.Workplane("XY").sphere(R)
inner = cq.Workplane("XY").sphere(R - w)
dome = outer.cut(inner)
dome = dome.intersect(cq.Workplane("XY").box(2 * R + 2, 2 * R + 2, H, centered=(True, True, False)))
# thicken the flat top into a disk the hole can tap into: M6 boss ring (inside the shell, est.)
top = cq.Workplane("XY").workplane(offset=H - 3.0).circle(math.sqrt(R * R - (H - 3.0) ** 2) - 0.2).extrude(3.0)
dome = dome.union(top.intersect(outer))
dome = dome.cut(cq.Workplane("XY").circle(v("m6_hole") / 2).extrude(H + 1))
# 5 oval radial holes, 72 deg apart
n = int(v("radial_n"))
for i in range(n):
    a = 360.0 / n * i
    hole = (cq.Workplane("YZ").workplane(offset=0).center(0, v("radial_z")).slot2D(v("radial_l"), v("radial_w"), 90)
            .extrude(R + 2))
    dome = dome.cut(hole.rotate((0, 0, 0), (0, 0, 1), a))
dome = dome.translate((0, 0, 0))

# broach section: block along x, teeth on both broad faces (sawtooth ridges across the width, 3 mm pitch)
BL, BW, BT = v("broach_len"), v("broach_w"), v("broach_t")
p = v("tooth_pitch")
tooth_h = p / 2 / math.tan(math.radians(v("tooth_flank") / 2))  # 60 deg included flank on a 3 mm pitch, about 2.6 mm
tooth_h = min(tooth_h, 1.5)  # est.: knife edges are shallower than the full 60 deg depth (a flat land at the root)
top_pts = []  # sawtooth ridges: (x, height above the face)
x = 0.0
while x + p <= BL + 1e-6:
    top_pts += [(x + p - 0.25, tooth_h), (x + p, 0.0)]  # steep rake face, then the clearance flank back down
    x += p
poly = [(0, -BT / 2), (0, BT / 2)] + [(px, BT / 2 + py) for px, py in top_pts] + [(BL, -BT / 2)]
poly += [(px, -BT / 2 - py) for px, py in reversed(top_pts[:-1])]
poly = [q for i, q in enumerate(poly) if i == 0 or q != poly[i - 1]]
broach = cq.Workplane("XZ").polyline(poly).close().extrude(BW / 2, both=True)
# broach lies beside the shell on the plate (lowest tooth tip at z = 0)
broach = broach.translate((R + 8.0, 0, BT / 2 + tooth_h))

shape = dome.union(broach)
assert shape.val().isValid()

part = Part(
    slug="polimi-aidro-binder-jet-broach-and-trial-shell",
    name="Binder-jet 17-4PH hip-instrument test articles: lightened acetabular trial shell and a femoral broach section",
    catalog_id="polimi-aidro-binder-jet-broach-and-trial-shell", material="17-4PH", process="binder jet",
    grade="C",
    grade_reason="The trial shell's outer diameter (47.57), height (23.2), wall (3 mm), M6 hole and count of radial holes "
                 "are stated on S1's Fig. 1 drawing and in S3's text; the broach section's 36 mm length, 3 mm tooth "
                 "pitch and 60 deg flank are stated. Estimated: the oval hole size and height, the broach's cross-"
                 "section (width, core thickness), the tooth depth and the M6 boss. The papers show the shapes only as "
                 "drawings, so this is a drawn reconstruction of two sample types, not a measured instrument.",
    sources=S, dims=d,
    plausible=["oval radial hole size and height", "the thickened ring around the M6 hole", "the broach cross-section "
               "(16 x 7.5 mm core) and a tooth depth of 1.5 mm, with teeth on the two broad faces only"],
    pins_down=["shell: 47.57 mm OD, 23.2 mm high, 3 mm wall, M6 center hole, 5 radial holes (S1, S3)",
               "broach section: 36 mm long, teeth at 3 mm pitch, 60 deg flanks (S1)"],
    still_guessed=["oval hole outline", "the broach's real cross-section and tooth form", "sintering supports (printed "
                   "separately in the study)", "as-sintered distortion: the real shell sintered +0.35 / -0.41 mm off CAD"],
    min_wall=w, min_hole=v("m6_hole"), section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="Test articles for binder-jet surgical instruments: an acetabular trial shell (it holds the acetabular trial "
         "during reaming and fit checks) and a femoral broach (it cuts the femoral canal to the stem shape). The study "
         "used them to learn how 17-4PH sinters, shrinks and sags.",
    method="""
1. The shell is a hemisphere of 47.57 mm OD with a 3 mm wall, cut flat 23.2 mm above the open base (S1 Fig. 1C,
   S3), with an M6 bore at the center and five oval radial holes 72 deg apart at mid-height.
2. The broach section is a 36 mm long bar with sawtooth ridges at 3 mm pitch on its two broad faces (S1 Fig. 1D). The
   60 deg flank fixes the tooth shape; the depth is clipped to 1.5 mm so the ridges stay knife-like (est.).
3. The two are placed side by side on the plate, as the study printed them, shell open side down.
""",
    section_suggestion="the broach section at full size (36 x 16 x 10.5 mm) on the T3 plate; the 47.6 x 23 mm shell needs a "
                       "scaled copy (0.6x, fits D40 at 15 mm tall)",
    print_note="""
The broach section (36 x 16 x 10.5 mm) fits FT-1 at full size on the T3 plate (11 mm tall). The shell is 47.57 mm across
and 23.2 mm tall, wider than T3's 47 mm usable width and taller than any FT-1 stack, so print it at 0.6x (28.5 mm across,
14 mm tall, fits D40) or only a ring slice. At 0.6x its wall is 1.8 mm and the knife edges of the broach are near the
0.40 mm line. The study's own lesson applies: print the shell open side up. 17-4PH is the real material.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
