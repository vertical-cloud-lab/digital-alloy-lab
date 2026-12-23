"""Mars 2020 Perseverance PIXL (Planetary Instrument for X-ray Lithochemistry): printed titanium two-piece shell,
mounting frame and two support struts (five parts, Carpenter Additive, LPBF). Reconstruction for issue 430 (grade C):
the thin-walled two-piece shell scaled from a JPL photo of the sensor head, using the sensor-head size NASA states
(8.5 x 10.5 x 9 in), with a plausible mounting frame and two struts filling the stated depth. Every number is a Dim
with its source; run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

# mm per px in the 1600 px S3 photo: the shell face (745 px wide) is taken as the 9 in (229 mm) side of NASA's stated
# 8.5 x 10.5 x 9 in sensor head (S4). The face's 745 x 712 px aspect (1.05) matches 9 x 8.5 in (1.06), not the other
# pairs (1.17, 1.24), so 10.5 in is the depth. Cross-check: the old scale from the optical breadboard's 25 mm hole
# grid (70 px) was 0.357 mm/px, 16 % larger, as expected for holes lying farther from the camera than the face.
PX = 9 * 25.4 / 745
S = [
    Source("S1", "NASA's Perseverance Rover Bringing 3D-Printed Metal Parts to Mars", "NASA JPL", "2020-10",
           "https://www.jpl.nasa.gov/news/nasas-perseverance-rover-bringing-3d-printed-metal-parts-to-mars/",
           "Caltech/JPL web text (cited only)",
           "five of the rover's 11 printed parts are in PIXL: a two-piece titanium shell, a mounting frame and two "
           "support struts, designed hollow and extremely thin; printed by Carpenter Additive; 3-4x less mass than "
           "conventional; PIXL is lunchbox-size, in the 40 kg turret on the 2 m arm"),
    Source("S3", "PIXL sensor head with the 3D-printed titanium shell; inset: front half of the shell",
           "NASA/JPL-Caltech", "2020-10",
           "https://d2pn8kiwq2w21t.cloudfront.net/original_images/imagesmars2020202010172-PIXL-3D-print-front-cover-16.jpg",
           "NASA/JPL-Caltech image (cited only)",
           "front face outline, aperture ring, upper boss, flange screws and hexapod legs (outline and features "
           "read in px; scale from S4)"),
    Source("S4", "Mars 2020 Perseverance science instruments: PIXL tech specs", "NASA Science", "2024",
           "https://science.nasa.gov/mission/mars-2020-perseverance/science-instruments/", "US-gov public domain (text)",
           "arm-mounted sensor head approximately 8.5 by 10.5 by 9 inches (21.5 by 27 by 23 cm), nearly 4.3 kg; "
           "body electronics 2.6 kg; about 25 W"),
    Source("S5", "The PIXL instrument on the Mars 2020 Perseverance rover (Allwood et al., LPSC 52 abstract)",
           "arXiv:2103.07001", "2021", "https://arxiv.org/abs/2103.07001", "arXiv preprint (cited only)",
           "the sensor assembly is connected to the arm turret by six actuated struts in three pairs (hexapod)"),
]
d = {
    "face_w": Dim(745 * PX, "S4 (stated 9 in side of the sensor head; assigned to the face width from the S3 photo's "
                            "aspect ratio)", "+-5 %"),
    "face_h": Dim(712 * PX, "S3, front face 712 px tall, scaled from S4 (S4 states 8.5 in = 216 mm for this side)",
                  "+-5 %"),
    "head_depth": Dim(10.5 * 25.4, "S4 (stated 10.5 in sensor-head depth, taken as shell + frame + struts)", "+-5 %"),
    "depth": Dim(140.0, "est.: shell depth within the stated 267 mm head depth; the inset's front half is a shallow "
                        "dish about 0.15 x its width", "+-30 mm"),
    "front_depth": Dim(35.0, "S3 inset, front half about 0.15 x its width deep (est.)", "+-10 mm"),
    "corner_r": Dim(37 * PX * 1.6, "S3, corner radius about 37 px in the 1000 px preview", "+-25 %"),
    "wall": Dim(1.0, "plausible: S1 says 'hollow and extremely thin'; thickness not published", "unknown"),
    "flange_w": Dim(7.0, "S3 inset, a flange lip with screw holes round the split line (est.)", "+-3 mm"),
    "aperture_ring_od": Dim(256 * PX, "S3, ring of lamps round the X-ray aperture, 256 px, scaled from S4", "+-8 %"),
    "aperture_dia": Dim(80 * PX, "S3, central window about 80 px, scaled from S4", "+-15 %"),
    "upper_boss_dia": Dim(120 * PX, "S3, round boss above the aperture, 120 px, scaled from S4", "+-15 %"),
    "frame_t": Dim(6.0, "plausible: mounting-frame ring thickness", "unknown"),
    "strut_dia": Dim(22.0, "plausible, not published", "unknown"),
    "strut_len": Dim(10.5 * 25.4 - 140.0 - 6.0 - 6.0, "derived: stated head depth (S4) minus shell depth, frame and "
                     "the 6 mm aperture ring (est.)", "+-30 mm"),
}
W, H, DP = d["face_w"].value, d["face_h"].value, d["depth"].value
FD, R, T = d["front_depth"].value, d["corner_r"].value, d["wall"].value
FW = d["flange_w"].value

# shell: rounded box (front face in the XZ plane, depth along +Y), hollow with a thin wall, split into two halves by
# a flange lip at y = FD; the lip forms the outline seen in S3, so the body is FW smaller each side; the bottom edge
# is drawn straight (S3 shows a slight convex bow)
Wb, Hb = W - 2 * FW, H - 2 * FW
outer = cq.Workplane("XZ").rect(Wb, Hb).extrude(-DP).edges("|Y").fillet(R)
inner = (cq.Workplane("XZ").workplane(offset=-T).rect(Wb - 2 * T, Hb - 2 * T).extrude(-(DP - 2 * T))
         .edges("|Y").fillet(R - T))
shell = outer.cut(inner)
lip = (cq.Workplane("XZ").workplane(offset=-(FD - 1.5)).rect(W, H).extrude(-3.0)
       .edges("|Y").fillet(R + FW).cut(cq.Workplane("XZ").workplane(offset=-(FD - 2)).rect(Wb - T, Hb - T)
                                       .extrude(-4.0).edges("|Y").fillet(R - T / 2)))  # inner edge inside the wall
shell = shell.union(lip)
zc = -0.18 * H  # aperture center below the face center (S3)
ring = cq.Workplane("XZ").workplane(offset=0).center(0, zc).circle(d["aperture_ring_od"].value / 2).extrude(6.0)
shell = shell.union(ring)
boss = cq.Workplane("XZ").center(0.10 * W, 0.28 * H).circle(d["upper_boss_dia"].value / 2).extrude(5.0)
shell = shell.union(boss)
shell = shell.cut(cq.Workplane("XZ").workplane(offset=10).center(0, zc).circle(d["aperture_dia"].value / 2).extrude(-30))
# flange screw holes round the lip (S3 shows about 30 screws)
pts = []
for i in range(7):
    x = -Wb / 2 + R + (Wb - 2 * R) * i / 6
    pts += [(x, Hb / 2 + FW / 2), (x, -Hb / 2 - FW / 2)]
for i in range(1, 6):
    z = -Hb / 2 + R + (Hb - 2 * R) * i / 6
    pts += [(Wb / 2 + FW / 2, z), (-Wb / 2 - FW / 2, z)]
shell = shell.cut(cq.Workplane("XZ").workplane(offset=-(FD - 3)).pushPoints(pts).circle(1.6).extrude(-6.0))

# mounting frame (plausible): a rectangular ring on the back, and two struts (tubes) behind it
FT = d["frame_t"].value
frame = (cq.Workplane("XZ").workplane(offset=-DP).rect(0.8 * Wb, 0.6 * Hb).extrude(-FT)
         .cut(cq.Workplane("XZ").workplane(offset=-DP + 1).rect(0.8 * Wb - 30, 0.6 * Hb - 30).extrude(-FT - 2)))
shell = shell.union(frame)
sd, sl = d["strut_dia"].value, d["strut_len"].value
for x in (-0.3 * W, 0.3 * W):
    strut = (cq.Workplane("XZ").workplane(offset=-(DP + FT)).center(x, 0).circle(sd / 2).circle(sd / 2 - 1.2)
             .extrude(-sl))
    shell = shell.union(strut)

part = Part(
    slug="perseverance-pixl-titanium-shell-frame-struts",
    name="Perseverance PIXL printed titanium shell (two halves), mounting frame and two struts (JPL, Carpenter Additive)",
    catalog_id="perseverance-pixl-titanium-shell-frame-struts",
    material="Ti-6Al-4V",
    process="LPBF (Carpenter Additive)",
    grade="C",
    grade_reason="stated: the sensor head's size, 8.5 x 10.5 x 9 in (S4). Scaled: the shell's front outline, X-ray "
                 "aperture ring, window and upper boss, read off a JPL photo (S3) with the 9 in side as the face "
                 "width (the photo's aspect ratio picks this pairing; +-5 %). Estimated: the shell's depth and split, "
                 "its wall, and the mounting frame and two struts, which no public picture shows; together they fill "
                 "the stated 10.5 in depth.",
    sources=S,
    dims=d,
    plausible=["shell depth (140 mm) and the split position (35 mm front half)", "a uniform 1.0 mm wall",
               "the mounting frame (rectangular ring) and two tubular struts: S1 names them but no picture shows them",
               "Ti-6Al-4V (S1 says titanium)"],
    pins_down=["the parts: a two-piece hollow, very thin titanium shell, a mounting frame and two support struts "
               "(S1)", "sensor head about 8.5 x 10.5 x 9 in (21.5 x 27 x 23 cm), 4.3 kg (S4)",
               f"front face about {W:.0f} x {H:.0f} mm with a lamp ring round the X-ray aperture and a "
               "round boss above it (S3 scaled from S4, +-5 %)",
               "the sensor assembly hangs from the arm turret on six actuated struts in three pairs (S5); these "
               "hexapod legs are not among the printed parts"],
    still_guessed=["depth, wall and internal ribs of the shell", "frame and strut geometry", "which of NASA's three "
                   "sizes is which (inferred from the photo's aspect ratio)"],
    min_wall=T,
    min_hole=3.2,
    section_axis="x",
    view=(0.8, -1.0, 0.6),
    role="Housing and mounting structure of PIXL, the X-ray fluorescence spectrometer on the turret of Perseverance's "
         "robotic arm, which maps rock chemistry at sub-millimeter scale. JPL designed the shell, frame and struts "
         "hollow and extremely thin for mass; printed in titanium by Carpenter Additive they weigh 3-4x less than "
         "conventional parts; on Mars since February 2021 (S1).",
    method="""
1. S4 (NASA) states the arm-mounted sensor head is approximately 8.5 x 10.5 x 9 in (21.5 x 27 x 23 cm).
2. S3 (JPL photo) shows the shell face-on: 745 x 712 px in the 1600 px image (aspect 1.05). Of the stated pairs
   only 9 x 8.5 in (1.06) matches, so the face is taken as 9 in wide, giving 0.307 mm/px; the face height then
   comes out 218 mm against the stated 8.5 in (216 mm). The old scale from the optical breadboard's 25 mm hole
   grid (0.357 mm/px) was 16 % larger, as expected for holes lying farther from the camera.
3. Read off S3: corner radius, the lamp ring (256 px) and window (80 px) of the X-ray aperture, and the round boss
   above it.
4. The stated 10.5 in (267 mm) depth is filled by an estimated 140 mm shell, a 6 mm frame ring and two tubular
   struts (est.); wall, split line, frame and struts are plausible shapes only.
""",
    section_suggestion="a full-size 11 mm-tall corner of the shell (1 mm wall, flange lip with screw holes), about 100 x 45 mm, on the T3 plate",
    print_note="""
The shell is about 229 x 267 x 219 mm with the struts, far beyond FT-1. A full-size corner coupon of the thin
shell wall with its flange lip and screw holes (11 mm tall) fits the T3 plate and tests the feature JPL relied on:
very thin, hollow titanium walls. Titanium is not an FT-1 alloy yet; 316L stands in.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(shell.val()), HERE, tol=0.08, angtol=0.25)
