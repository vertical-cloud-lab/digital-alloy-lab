"""Fleet Space Technologies Alpha satellite RF patch antenna: LPBF AlSi10Mg / Al6061-RAM2 on a 3D Systems DMP Flex 350,
55 per build, up to 64 per satellite (2022). Envelope reconstruction for issue 430 (grade D): no dimension or band is
published; the size follows from the batch count and the shape is a plausible one-piece air patch.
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
    Source("S1", "3D Systems and Fleet Space partner to 3D print patch antennas for satellites", "3D Printing Industry",
           "2022-07-22",
           "https://3dprintingindustry.com/news/3d-systems-and-fleet-space-partner-to-3d-print-patch-antennas-for-satellites-212708/",
           "copyrighted, cited only", "alloys, DMP Flex 350, 55 per build, up to 64 per satellite; geometry only possible by AM"),
    Source("S2", "Constellation of world's first fully 3D printed smallsats to be developed and launched by Fleet Space", "SatNews",
           "2021-12-03",
           "https://satnews.com/2021/12/03/constellation-of-worlds-first-fully-3d-printed-smallsats-to-be-developed-launched-by-fleet-space/",
           "copyrighted, cited only", "Alpha program context"),
]
plate, nper = 275.0, 55
pitch = plate / math.ceil(math.sqrt(nper))
d = {
    "plate": Dim(plate, "DMP Flex 350 build plate, 275 x 275 mm (machine spec, est. that S1's batch used the full plate)", "+-0 / plate size", ),
    "pitch": Dim(round(pitch, 1), "derived: 55 parts per plate (S1) on an 8 x 8 grid with spacing", "+-20 %"),
    "ground": Dim(34.0, "est.: ground plate side, pitch minus clearance for supports", "+-6 mm"),
    "ground_t": Dim(1.5, "est.", "+-0.5 mm"),
    "patch": Dim(24.0, "est.: radiating patch side (about half a wavelength near 6 GHz in air; band not published)", "+-8 mm"),
    "patch_t": Dim(1.0, "est.", "+-0.4 mm"),
    "gap": Dim(4.0, "est.: air gap between patch and ground", "+-2 mm"),
    "post": Dim(3.0, "est.: center grounding post", "+-1 mm"),
    "feed_pin": Dim(1.3, "est.: probe feed pin (SMA center-conductor class)", "+-0.3 mm"),
    "feed_hole": Dim(4.1, "est.: clearance hole in the ground for the floating feed pin (SMA dielectric bore class)", "+-0.5 mm"),
    "mount_hole": Dim(2.2, "est.: four M2 clearance holes", "+-0.3 mm"),
}
G, gt, P, pt, h = d["ground"].value, d["ground_t"].value, d["patch"].value, d["patch_t"].value, d["gap"].value
fx = P * 0.28  # feed offset from center (est.: typical 50-ohm inset for an air patch)
ground = cq.Workplane("XY").rect(G, G).extrude(gt)
ground = ground.cut(cq.Workplane("XY").center(fx, 0).circle(d["feed_hole"].value / 2).extrude(gt + 1).translate((0, 0, -0.5)))
ground = ground.cut(cq.Workplane("XY").rect(G - 6, G - 6, forConstruction=True).vertices().circle(d["mount_hole"].value / 2)
                    .extrude(gt + 1).translate((0, 0, -0.5)))
post = cq.Workplane("XY").circle(d["post"].value / 2).extrude(h + 0.02).translate((0, 0, gt - 0.01))
patch = cq.Workplane("XY").rect(P, P).extrude(pt).translate((0, 0, gt + h))
pin = cq.Workplane("XY").center(fx, 0).circle(d["feed_pin"].value / 2).extrude(h + gt + 2.0 + 0.01).translate((0, 0, -2.0))
body = ground.union(post).union(patch).union(pin)

part = Part(
    slug="fleet-space-alpha-printed-patch-antenna",
    name="Fleet Space Alpha satellite RF patch antenna (LPBF AlSi10Mg / Al6061-RAM2, DMP Flex 350, 2022)",
    catalog_id="fleet-space-alpha-printed-patch-antenna",
    material="AlSi10Mg",
    process="LPBF",
    grade="D",
    grade_reason="S1 gives the alloys, machine, batch size and count per satellite but no dimension or band; the size comes "
                 "from fitting 55 parts on the build plate and the shape is a plausible one-piece air patch.",
    sources=S,
    dims=d,
    plausible=["the whole shape: ground plate, center post, air-gap patch and a floating probe pin through a clearance hole",
               "every dimension (sized from 55 per plate)", "operating band (about 6 GHz assumed)"],
    pins_down=["printed in AlSi10Mg or Al6061-RAM2 on a DMP Flex 350, 55 per build, up to 64 per satellite (S1)",
               "a geometry that only AM can make (S1)"],
    still_guessed=["size and band", "feed arrangement", "mounting"],
    min_wall=pt, min_hole=d["feed_pin"].value,
    section_axis="x", section_at=fx, view=(1.0, -1.0, 0.8),
    role="One of up to 64 printed aluminum patch antennas in the communication array of each Fleet Space Alpha smallsat, "
         "the company's planned IoT constellation. 3D Systems developed the print processes for AlSi10Mg and Al6061-RAM2 on "
         "a DMP Flex 350, printing 55 antennas per build, and took the design to small-batch production in three weeks (S1).",
    method="""
1. S1 gives 55 antennas per DMP Flex 350 build (275 mm plate), so each occupies at most about 34 mm square (est.).
2. Drawn as a 34 mm square, 1.5 mm ground plate; a 24 mm square, 1 mm patch 4 mm above it on a 3 mm center post;
   a 1.3 mm feed pin hanging from the patch through a 4.1 mm clearance hole (floating, so it prints in one piece but
   does not short); four M2 mounting holes. All dimensions are estimates.
""",
    section_suggestion="the whole antenna full size (34 x 34 x 8.5 mm) on the T3 plate",
    print_note="""
At about 34 x 34 x 8.5 mm with the feed pin (est.) the antenna fits the T3 plate at full size in AlSi10Mg, one of the two alloys Fleet
uses, so FT-1 can print it as designed. The 24 mm patch overhangs the 3 mm post by 10 mm on every side and needs
supports (or a lattice under the patch); the floating feed pin must keep its clearance to the ground hole.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.01, angtol=0.15)
