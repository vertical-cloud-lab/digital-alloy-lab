"""Mars 2020 Perseverance PIXL (Planetary Instrument for X-ray Lithochemistry): printed titanium two-piece shell,
mounting frame and two support struts (five parts, Carpenter Additive, LPBF). Reconstruction for issue 430: the
thin-walled two-piece shell scaled from a JPL photo of the sensor head on an optical breadboard (25 mm hole grid),
with a plausible mounting frame and two struts. Every number is a Dim with its source; run with the CadQuery env:
python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PX = 25.0 / 70  # mm per px in the 1600 px S3 photo, from the breadboard's 25 mm hole pitch (70 px), +-15 %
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
           "front face outline, aperture ring, upper boss, flange screws and hexapod legs; scale from the optical "
           "breadboard's hole grid (taken as 25 mm) just below the shell"),
]
d = {
    "face_w": Dim(745 * PX, "S3, front face 745 px wide", "+-15 %"),
    "face_h": Dim(712 * PX, "S3, front face 712 px tall", "+-15 %"),
    "depth": Dim(130.0, "est.: 'lunchbox-size' (S1); the inset's front half is a shallow dish about 0.15 x its width",
                 "+-30 mm"),
    "front_depth": Dim(40.0, "S3 inset, front half about 0.15 x its width deep (est.)", "+-10 mm"),
    "corner_r": Dim(37 * PX * 1.6, "S3, corner radius about 37 px in the 1000 px preview", "+-25 %"),
    "wall": Dim(1.0, "plausible: S1 says 'hollow and extremely thin'; thickness not published", "unknown"),
    "flange_w": Dim(8.0, "S3 inset, a flange lip with screw holes round the split line (est.)", "+-3 mm"),
    "aperture_ring_od": Dim(256 * PX, "S3, ring of lamps round the X-ray aperture, 256 px", "+-15 %"),
    "aperture_dia": Dim(80 * PX, "S3, central window about 80 px", "+-20 %"),
    "upper_boss_dia": Dim(120 * PX, "S3, round boss above the aperture, 120 px", "+-20 %"),
    "strut_dia": Dim(25.0, "plausible, not published", "unknown"),
    "strut_len": Dim(120.0, "plausible, not published", "unknown"),
}
W, H, DP = d["face_w"].value, d["face_h"].value, d["depth"].value
FD, R, T = d["front_depth"].value, d["corner_r"].value, d["wall"].value
FW = d["flange_w"].value

# shell: rounded box (front face in the XZ plane, depth along +Y), hollow with a thin wall, split into two halves by
# a flange lip at y = FD; the bottom edge is drawn straight (S3 shows a slight convex bow)
outer = cq.Workplane("XZ").rect(W, H).extrude(-DP).edges("|Y").fillet(R)
inner = (cq.Workplane("XZ").workplane(offset=-T).rect(W - 2 * T, H - 2 * T).extrude(-(DP - 2 * T))
         .edges("|Y").fillet(R - T))
shell = outer.cut(inner)
lip = (cq.Workplane("XZ").workplane(offset=-(FD - 1.5)).rect(W + 2 * FW, H + 2 * FW).extrude(-3.0)
       .edges("|Y").fillet(R + FW).cut(cq.Workplane("XZ").workplane(offset=-(FD - 2)).rect(W - T, H - T)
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
    x = -W / 2 + R + (W - 2 * R) * i / 6
    pts += [(x, H / 2 + FW / 2), (x, -H / 2 - FW / 2)]
for i in range(1, 6):
    z = -H / 2 + R + (H - 2 * R) * i / 6
    pts += [(W / 2 + FW / 2, z), (-W / 2 - FW / 2, z)]
shell = shell.cut(cq.Workplane("XZ").workplane(offset=-(FD - 3)).pushPoints(pts).circle(1.6).extrude(-6.0))

# mounting frame (plausible): a rectangular ring on the back, and two struts (tubes) behind it
frame = (cq.Workplane("XZ").workplane(offset=-DP).rect(0.8 * W, 0.6 * H).extrude(-6.0)
         .cut(cq.Workplane("XZ").workplane(offset=-DP + 1).rect(0.8 * W - 30, 0.6 * H - 30).extrude(-8.0)))
shell = shell.union(frame)
sd, sl = d["strut_dia"].value, d["strut_len"].value
for x in (-0.3 * W, 0.3 * W):
    strut = (cq.Workplane("XZ").workplane(offset=-(DP + 6)).center(x, 0).circle(sd / 2).circle(sd / 2 - 1.2)
             .extrude(-sl))
    shell = shell.union(strut)

part = Part(
    slug="perseverance-pixl-titanium-shell-frame-struts",
    name="Perseverance PIXL printed titanium shell (two halves), mounting frame and two struts (JPL, Carpenter Additive)",
    catalog_id="perseverance-pixl-titanium-shell-frame-struts",
    material="Ti-6Al-4V",
    process="LPBF (Carpenter Additive)",
    grade="D",
    grade_reason="the shell's front outline, aperture ring and bosses are scaled from a JPL photo using the optical "
                 "breadboard's hole grid (+-15 %), but its depth, wall and the frame and struts have no evidence; "
                 "drawn as an envelope with plausible parts.",
    sources=S,
    dims=d,
    plausible=["shell depth (130 mm) and the split position (40 mm front half)", "a uniform 1.0 mm wall",
               "the mounting frame (rectangular ring) and two tubular struts: S1 names them but no picture shows them",
               "Ti-6Al-4V (S1 says titanium)"],
    pins_down=["the parts: a two-piece hollow, very thin titanium shell, a mounting frame and two support struts "
               "(S1)", f"front face about {W:.0f} x {H:.0f} mm with a lamp ring round the X-ray aperture and a "
               "round boss above it (S3, +-15 %)"],
    still_guessed=["depth, wall and internal ribs of the shell", "frame and strut geometry", "the absolute scale "
                   "(hinges on the breadboard's 25 mm pitch and the shell sitting at the same depth as those holes)"],
    min_wall=T,
    min_hole=3.2,
    section_axis="x",
    view=(0.8, -1.0, 0.6),
    role="Housing and mounting structure of PIXL, the X-ray fluorescence spectrometer on the turret of Perseverance's "
         "robotic arm, which maps rock chemistry at sub-millimeter scale. JPL designed the shell, frame and struts "
         "hollow and extremely thin for mass; printed in titanium by Carpenter Additive they weigh 3-4x less than "
         "conventional parts; on Mars since February 2021 (S1).",
    method="""
1. S3 (JPL photo) shows the sensor head face-on on an optical breadboard. The holes just below the shell are
   70 px apart in the 1600 px image; taken as a 25 mm grid this gives 0.357 mm/px (+-15 %, the holes and the
   shell face are not quite at the same depth).
2. Read off S3: face 745 x 712 px, corner radius, the lamp ring (256 px) and window (80 px) of the X-ray aperture,
   and the round boss above it.
3. Depth, wall, split line, frame and struts are estimates or plausible shapes only.
""",
    section_suggestion="a full-size 11 mm-tall corner of the shell (1 mm wall, flange lip with screw holes), about 100 x 45 mm, on the T3 plate",
    print_note="""
The shell is about 270 x 260 x 260 mm with the struts, far beyond FT-1. A full-size corner coupon of the thin
shell wall with its flange lip and screw holes (11 mm tall) fits the T3 plate and tests the feature JPL relied on:
very thin, hollow titanium walls. Titanium is not an FT-1 alloy yet; 316L stands in.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(shell.val()), HERE, tol=0.08, angtol=0.25)
