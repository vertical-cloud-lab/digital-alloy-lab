"""LPBF CoCrW endodontic post (remanium star CL on a Concept Laser Mlab cusing R) from the fracture-behavior study of
Sokolowski et al. 2024. Reconstruction for digital-alloy-lab issue 580. The study's posts are CAD copies of a
commercial fiber post (X-Post, size 4); the maker's directions for use give that size's head and tip diameters, and
the study's photos of the tested posts give the length and the taper, scaled from the head: grade C.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Zirconium Oxide as a Novel Material for Post-Endodontically Treated Teeth: Comparative Fracture "
           "Behavior of 3D-Printed Cobalt-Chromium, Milled Zirconium Oxide, and Quartz Fiber Posts "
           "(Materials 17(22):5611)", "Sokolowski A, Warchomicka FG, Seebacher L, Remschmidt B, Rieder M, "
           "Kqiku-Biblekaj L, Sokolowski A", "2024", "https://doi.org/10.3390/ma17225611",
           "CC BY 4.0 (text read through PMC11595948; fig. 2 measured from the publisher's image file, not "
           "reproduced)",
           "Methods: ten quartz fiber posts of ISO size four in green (X-Post, Dentsply Sirona) were reconstructed in "
           "Fusion 360 and the CoCr and zirconia posts made to identical post geometries; remanium star CL CoCrW "
           "powder, Concept Laser Mlab cusing R, 56 W, 500 mm/s, 30 um layers, sandblasted; posts project 5 mm "
           "from a custom metal fixture and are loaded at 45 deg to the post axis; n = 10; the CoCr posts bent "
           "instead of fracturing. Fig. 2: the three kinds of post after the test (a: CoCr, bent 5 mm from its "
           "head; b: fiber, with the green size band; c: zirconia, broken in two)"),
    Source("S2", "Directions for use: X-Post / Radix Fiber Post (END-IFU-X-POST-RADIX-FIBER-POST-V01, 2021-01)",
           "Dentsply Sirona", "2021", "https://www.med-dent24.com/Anleitungen/X_POST_Glasfaserstifte_20220210_INT.pdf",
           "maker's instructions, cited only",
           "post size table: Nr. 4 has a 1.0 mm tip and a 1.83 mm head (Nr. 1 to 6: tips 0.8 to 1.3 mm, heads 1.35 "
           "to 2.22 mm); 60 % glass fiber, 40 % epoxy; the post is shortened to length outside the mouth"),
]
# S1 fig. 2c (the milled zirconia post, opaque, in two pieces) measured in its own pixels: the head piece is a
# cylinder 99 px across, the size-4 head of S2 (1.83 mm), so 54 px/mm; the far end then measures 53 px, 0.98 mm,
# against S2's 1.0 mm tip. Fig. 2b (the fiber post) gives the same length from its head (10.2 head diameters).
PX = 54.1
d = {
    "head_dia": Dim(1.83, "S2 size table (stated): X-Post Nr. 4 head diameter, the size S1 copied", "exact (design)"),
    "tip_dia": Dim(1.0, "S2 size table (stated): Nr. 4 tip diameter; S1 fig. 2c reads 0.98 mm at the scale above",
                   "exact (design)"),
    "post_len": Dim(18.7, "S1 fig. 2c, scaled from the head: 375 px head piece plus 635 px tip piece (the break "
                          "fitted together); fig. 2b's fiber post reads the same, 10.2 x 1.83 mm", "+-0.8 mm"),
    "cyl_len": Dim(7.0, "S1 fig. 2c, scaled: the head piece is parallel-sided for its whole 6.9 mm and the tip "
                        "piece starts at full width", "+-0.6 mm"),
    "knee_z": Dim(11.0, "S1 fig. 2c, scaled: the taper steepens 11 mm from the head end (89 px wide there)",
                  "+-0.8 mm"),
    "knee_dia": Dim(1.65, "S1 fig. 2c, scaled: 89 px across at the knee", "+-0.08 mm"),
    "proj": Dim(5.0, "S1 Methods (stated): the post projects 5 mm from the fixture (head end; fig. 2a shows the CoCr "
                     "post bent there)", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
L, rh, rt = v("post_len"), v("head_dia") / 2, v("tip_dia") / 2
zc, zk, rk = v("cyl_len"), v("knee_z"), v("knee_dia") / 2
ch = 0.1  # edge breaks at both ends
# revolved profile in the x-z plane: z = 0 at the head end, the tip at z = -L (head up, as it stands in the fixture)
prof = [(0, 0), (rh - ch, 0), (rh, -ch), (rh, -zc), (rk, -zk), (rt, -(L - ch)), (rt - ch, -L), (0, -L)]
shape = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
shape = cq.Workplane("XY").add(shape.val()).rotate((0, 0, 0), (0, 1, 0), 90)  # laid along +x for the render

part = Part(
    slug="dentaurum-remanium-slm-endodontic-post",
    name="LPBF CoCrW endodontic post (remanium star CL, Concept Laser Mlab cusing R; a CAD copy of an X-Post size 4, "
         "in-vitro fracture study)",
    catalog_id="dentaurum-remanium-slm-endodontic-post", material="CoCr", process="LPBF",
    grade="C",
    grade_reason="S1 states that its printed posts copy a commercial fiber post (X-Post, ISO size four, green), and the "
                 "maker's size table (S2) gives that size's head (1.83 mm) and tip (1.0 mm). The length (18.7 mm) and "
                 "the taper are scaled from S1's fig. 2c against the head; the tip then reads 0.98 mm, and fig. 2b's "
                 "fiber post gives the same length. Photos scaled from a stated dimension: grade C.",
    sources=S, dims=d,
    plausible=["round in section, with no serrations or flats (the photos show none)",
               "the 0.1 mm edge breaks at both ends"],
    pins_down=["the head and tip diameters, 1.83 and 1.0 mm (S2, for the size S1 copied)",
               "the 18.7 mm length, the 7 mm parallel head and the two-stage taper (S1 fig. 2c, scaled)",
               "the 5 mm projection from the fixture and the 45 deg load (S1)",
               "powder, machine and layer thickness (S1)"],
    still_guessed=["the exact knee of the taper (+-0.8 mm)", "the build orientation (not stated)"],
    min_wall=v("tip_dia"), min_hole=None, section_axis="y", section_at=0.0, view=(0.5, -1.0, 0.45),
    role="A printed CoCrW post for an endodontically treated tooth: the shaft is cemented in the root canal and "
         "the head carries the core and crown. S1 copied a size-4 fiber post in CoCr and zirconia, stood each "
         "5 mm out of a fixture and loaded it at 45 deg; the CoCr posts bent instead of breaking.",
    method="""
1. S1 says its CoCr and zirconia posts copy an X-Post of ISO size four (green) in CAD. The maker's directions for
   use (S2) give that size: a 1.83 mm head and a 1.0 mm tip.
2. S1's fig. 2c shows the opaque zirconia post broken in two. Its head piece is a cylinder 99 px across, which sets
   the scale at 54 px/mm; the far end then measures 0.98 mm, against the 1.0 mm stated. The two pieces add to
   18.7 mm, and fig. 2b's fiber post reads the same length.
3. The profile from the photo: parallel at 1.83 mm for 7 mm from the head, tapering gently to 1.65 mm at 11 mm,
   then more steeply to the 1.0 mm tip, with both ends square (0.1 mm edge breaks).
""",
    section_suggestion="the whole post at full size, 1.83 x 1.83 x 18.7 mm",
    print_note="""
At 1.83 mm across and 18.7 mm long the whole post fits every FT-1 bed at full size lying down (with supports under
it); standing up it is taller than the beds' 15 mm. The 1.0 mm tip is well above the 0.40 mm wall line.
CoCr is the real alloy; 316L or 17-4PH are FT-1 stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
