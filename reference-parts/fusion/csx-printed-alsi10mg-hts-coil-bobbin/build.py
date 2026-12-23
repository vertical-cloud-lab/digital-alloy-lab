"""Columbia Stellarator eXperiment (CSX): printed AlSi10Mg bobbin of the non-planar no-insulation HTS prototype coil P2.

CSX's prototype and planned magnets are 3D-printed AlSi10Mg bobbins with ReBCO tape wound under tension into channels
and solder potted (S1). P2, the non-planar high-strain prototype, was printed in four sections joined by dovetails and
spring pins, wound with 42 turns as a double pancake (two channels), tested in liquid nitrogen and then in a 20 K
cold-head test stand up to 110 A (4.5 mT at about 0.2 m), and quenched at 120 A (S1).
Grade D: the channel cross-section (two 5 mm channels 10 mm deep with a 3 mm separator) is labeled in S1 fig. 4, but
the coil's size and non-planar path are not published, so the loop here is an estimated saddle-shaped ellipse sized
from S1 fig. 1 and the measured field.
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
    Source("S1", "Experimental Results from Early Non-Planar NI-HTS Magnet Prototypes for the Columbia Stellarator "
           "eXperiment (CSX) (arXiv:2510.07042)", "Columbia University, Pomona College", "2025-10",
           "https://arxiv.org/abs/2510.07042", "arXiv preprint, cited only",
           "sec. II: 3D-printed AlSi10Mg bobbins with HTS wound in channels and solder potted; P1 planar elliptical, "
           "printed in two sections (dovetails, welded), 22 turns; P2 non-planar high-strain, printed in four sections "
           "(dovetails, spring pins), two channels, 42 of 100 planned turns; P3 two double pancakes, channels 25 mm deep, "
           "5 mm wide, 2 mm separators, bolted with indium; fig. 1 P2 in the test stand; fig. 4 P2 and P3 section ends "
           "(P2 labels 10 mm, 5 mm, 3 mm); sec. III-IV: 77 K tests, 20 K test stand (Sumitomo cold head, 800 A "
           "feedthroughs), P2 to 110 A, 4.5 mT at about 0.2 m, 1.67 uOhm, quench at 120 A"),
]
d = {
    "ch_w": Dim(5.0, "S1 fig. 4 (P2 section end): channel width 5 mm (4 mm HTS tape, S1 sec. III)", "+-0.5"),
    "ch_d": Dim(10.0, "S1 fig. 4 (P2 section end): channel depth 10 mm", "+-1"),
    "sep": Dim(3.0, "S1 fig. 4 (P2 section end): 3 mm between the two channels", "+-0.5"),
    "side": Dim(2.0, "est.: outer flange beside each channel", "+-1"),
    "base": Dim(5.0, "est.: bobbin web under the channels", "+-2"),
    "loop_a": Dim(175.0, "est.: half-length of the loop (S1 fig. 1: the coil spans most of the test-stand vessel; the "
                         "measured 4.5 mT at 110 A x 42 turns at about 0.2 m fits a loop of about 0.17 m radius)",
                  "+-50"),
    "loop_b": Dim(105.0, "est.: half-width of the loop (S1 fig. 2 and fig. 4 show an elongated, bean-like loop)", "+-40"),
    "loop_h": Dim(35.0, "est.: out-of-plane excursion of the non-planar loop (saddle, two waves per turn)", "+-20"),
    "n_sec": Dim(4.0, "S1 sec. II: P2 printed in four sections", "+-0", unit="count"),
}
v = {k: x.value for k, x in d.items()}
a, b, hz = v["loop_a"], v["loop_b"], v["loop_h"]
W = 2 * v["side"] + 2 * v["ch_w"] + v["sep"]   # axial width of the bobbin (along the coil axis)
D = v["base"] + v["ch_d"]                        # radial depth (channels open outward)


def path(t):
    # bean-like saddle loop: ellipse with a dent on one side and two vertical waves per turn
    r = 1.0 - 0.18 * math.cos(t) ** 3 * (1 if math.cos(t) > 0 else 0)
    return (a * math.cos(t), b * math.sin(t) * r, hz * math.sin(2 * t))


def frame(t, dt=1e-4):
    p = cq.Vector(*path(t))
    tan = (cq.Vector(*path(t + dt)) - cq.Vector(*path(t - dt))).normalized()
    up = cq.Vector(0, 0, 1)
    up = (up - tan * up.dot(tan)).normalized()          # coil-axis direction, kept as close to z as the path allows
    out = tan.cross(up).normalized()                     # outward (away from the loop's center) for a CCW path
    return p, out, up


def profile(t):
    """Closed polygon of the bobbin section in the plane normal to the path: web plus two outward-opening channels."""
    p, out, up = frame(t)
    # (radial, axial) coordinates; radial 0 = inner face, D = outer face where the channels open
    s, c, w = v["side"], v["ch_w"], v["sep"]
    pts2 = [(0, -W / 2), (0, W / 2), (D, W / 2), (D, W / 2 - s), (v["base"], W / 2 - s), (v["base"], W / 2 - s - c),
            (D, W / 2 - s - c), (D, -W / 2 + s + c), (v["base"], -W / 2 + s + c), (v["base"], -W / 2 + s),
            (D, -W / 2 + s), (D, -W / 2)]
    pts3 = [p + out * (r - D / 2) + up * z for r, z in pts2]
    return cq.Wire.makePolygon(pts3, close=True)


N = 120
secs = [profile(2 * math.pi * i / N) for i in range(N)]
body = cq.Solid.makeLoft(secs + [secs[0]], ruled=True)
shape = cq.Workplane("XY").add(body)

part = Part(
    slug="csx-printed-alsi10mg-hts-coil-bobbin",
    name="Columbia Stellarator eXperiment (CSX) prototype P2: printed AlSi10Mg bobbin of a non-planar no-insulation "
         "HTS coil (four sections, double-pancake channels; tested at 77 K and 20 K)",
    catalog_id="csx-printed-alsi10mg-hts-coil-bobbin", material="AlSi10Mg", process="LPBF", grade="D",
    grade_reason="the channel section (two 5 mm channels, 10 mm deep, 3 mm apart) is labeled in S1 fig. 4; the coil's "
                 "size and its non-planar path are not published and are estimated.",
    sources=S, dims=d,
    plausible=["the loop: a bean-shaped saddle about 350 x 210 mm with +-35 mm out of plane", "web and flange "
               "thicknesses", "one continuous bobbin (the real one is four sections with dovetails and spring pins)"],
    pins_down=["AlSi10Mg printed bobbin, HTS wound into its channels under tension and solder potted (S1)",
               "P2: four printed sections, two channels (double pancake), 42 turns; 77 K and 20 K tests to 110 A; "
               "quench at 120 A (S1)", "P2 section labels 10 mm, 5 mm and 3 mm (S1 fig. 4)"],
    still_guessed=["coil size and winding path", "where the four sections join"],
    min_wall=min(v["side"], v["sep"]), min_hole=v["ch_w"], section_axis="y", section_at=0.0,
    method="A closed, non-planar loop (an ellipse 350 x 210 mm with a dent on one side and two +-35 mm vertical waves "
           "per turn, all est.) swept with the bobbin section: a 5 mm web and two outward-opening 5 x 10 mm channels "
           "separated by 3 mm, with 2 mm outer flanges. The section stays square to the path, with its axis as close "
           "to vertical as the path allows (ruled loft through 120 sections).",
    print_note="Does not fit FT-1 whole (about 365 mm across). A 20 mm arc is cut (print/), 15 x 17 mm in section with "
               "both channels; laid on its inner face it is 15.2 mm tall, just over the D40 plate's 15 mm build, so it "
               "prints at 0.99x (or full size on a taller build). It tests the 3 mm separator and the 10 mm deep, 5 mm "
               "wide channels, in AlSi10Mg as the original.",
    section_suggestion="a 20 mm arc of the bobbin with both channels (17 x 15 mm section)",
    role="Coil frame for a university stellarator's non-planar HTS magnets: the printed bobbin holds the tape's path "
         "and takes heat from the coil.",
    view=(1, -1.2, 0.9),
)
finish(part, shape, HERE)
