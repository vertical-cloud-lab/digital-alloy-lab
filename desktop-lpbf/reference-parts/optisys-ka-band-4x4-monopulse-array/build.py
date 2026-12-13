"""Optisys Ka-band 4x4 monopulse tracking array: one-piece printed aluminum (Concept Laser) replacing a 100-part
assembly, palm-sized, 2017. Redrawn for issue 430 from Optisys's photo of the printed array held in a hand (S1; the
hand sets the scale) and from Optisys's own patent on the integrated tracking array (S4, FIG. 12: 16 square radiating
elements, 4-to-1 combiners, a monopulse comparator, a structural lattice). The internal waveguide network is
plausible. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

# Photo scale at the array's top face (S1 photo, 1600 x 900 px), est.: the fingers beyond the array are 17-19 mm
# wide over 100-110 px and the knuckle breadth (about 85 mm) spans about 420 px at the palm; the top face is closer to
# the camera, so 0.16 mm/px (+-15 %). Camera elevation about 38 deg (the 4 x 4 face images with a 0.62 aspect).
PX = 0.16
COS_E = 0.79
S = [
    Source("S1", "The Incredible Shrinking Antenna", "3DPrint.com", "2017-06-21",
           "https://3dprint.com/178724/3d-printed-antenna-one-component/", "copyrighted, cited only",
           "Ka-band 4x4 monopulse array for aircraft; 100 parts to 1; Concept Laser; aluminum; palm-sized; 95 % lighter; "
           "photo 'Optisys-Monopulse-DFAM' of the printed array in a hand (proportions read in pixels; the hand sets "
           "the scale)"),
    Source("S2", "3D metal AM allows 100-to-1 parts reduction for satellite maker OptiSys", "Laser Focus World", "2017",
           "https://laserfocusworld.com/lasers-sources/article/16569481/3d-metal-am-allows-100to1-parts-reduction-for-satellite-maker-optisys",
           "copyrighted, cited only", "100-to-1 part reduction"),
    Source("S4", "Integrated tracking antenna array, US 11,482,793 B2 (priority 2017-12-20, granted 2022-10-25)",
           "Optisys Inc (USPTO)", "2022-10-25", "https://patents.google.com/patent/US11482793B2/en",
           "US patent (public domain drawings)",
           "FIG. 12 (sheet 20): integrated tracking array 1200 with 16 square radiating elements 1205a-p in a 4 x 4 "
           "array, combiners 1210a-d, monopulse comparator 1215, structural lattice 1220, heat sink 1225, all one "
           "printed piece: the same layout as the photographed part; FIG. 15 a single square element; no dimensions"),
    Source("S5", "Additive Manufacturing Yields Optimized Antennas", "Microwaves & RF", "n.d. (about 2017)",
           "https://www.mwrf.com/technologies/components/article/21848750/additive-manufacturing-yields-optimized-antennas",
           "copyrighted, cited only", "'The Ka-band monopulse tracking array produced as a one-piece component (Fig. 6) "
           "was characterized at frequencies to 30 GHz': the element pitch is checked against that wavelength (10 mm)"),
    Source("S6", "WR-28 rectangular waveguide (26.5-40 GHz): inner 7.112 x 3.556 mm", "industry standard (EIA WR-28)",
           "n/a", "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)", "standard dimensions (cited only)",
           "the internal feed channels (assumed Ka-band guide)"),
]
d = {
    "pitch": Dim(round(77 * PX, 1), "S1 photo: the 4 x 4 face spans 435 px corner to corner (diagonal), 77 px per "
                 "element, scaled from the hand; 1.23 wavelengths at 30 GHz (S5)", "+-15 %"),
    "tube_gap": Dim(0.6, "S1 photo: 3-4 px dark slots between neighboring tubes, along their full length", "+-0.3"),
    "tube_wall": Dim(0.8, "S1 photo: 4-5 px bright rims at the tube mouths", "+-0.3"),
    "tube_h": Dim(round(140 / COS_E * PX, 1), "S1 photo: the front tube's edge is 140 px long above the body "
                  "(divided by cos 38 deg)", "+-20 %"),
    "comb_h": Dim(11.0, "S1 photo and S4 FIG. 12: combiner layer under the tubes (est. from the body's 155 px "
                  "total, split between combiner and comparator)", "+-4"),
    "comp_h": Dim(11.0, "S1 photo and S4 FIG. 12: comparator layer with the lattice and the port flanges (est.)", "+-4"),
    "comp_w": Dim(40.0, "S1 photo: the lower body is set in from the element face, with lattice under the overhang "
                  "(est.)", "+-5"),
    "wg_a": Dim(7.112, "S6 WR-28 broad wall (Ka band from S1; guide size assumed)", "assumed"),
    "wg_b": Dim(3.556, "S6 WR-28 narrow wall (assumed)", "assumed"),
    "strut": Dim(0.9, "S1 photo: lattice struts about 5-6 px thick", "+-0.3"),
    "flange_hole": Dim(2.2, "est.: the oval two-hole port flanges' holes (M2 clearance)", "+-0.4"),
}
v = {k: float(x.value) for k, x in d.items()}
p, g, t, TH = v["pitch"], v["tube_gap"], v["tube_wall"], v["tube_h"]
a, b = v["wg_a"], v["wg_b"]
CH, KH, KW = v["comb_h"], v["comp_h"], v["comp_w"]
so = p - g  # tube outside
si = so - 2 * t  # tube bore
W = 4 * p - g  # element face width
cs = [(-1.5 * p + i * p, -1.5 * p + j * p) for i in range(4) for j in range(4)]

# 16 separate square tubes standing on the combiner block (the slots between them run their full length)
tubes = cq.Workplane("XY").pushPoints(cs).rect(so, so).extrude(TH)
body = cq.Workplane("XY").box(W, W, CH, centered=(True, True, False)).translate((0, 0, -CH))
comp = cq.Workplane("XY").box(KW, KW, KH, centered=(True, True, False)).translate((0, 0, -CH - KH))
solid = tubes.union(body).union(comp)

# comparator bends on the +X face (S1 photo: rectangular U-bends with windows), drawn as two closed bumps
for yb in (-9.0, 9.0):
    bump = cq.Workplane("XY").box(6.0, a + 2.0, KH).translate((KW / 2 + 3.0 - 0.5, yb, -CH - KH / 2))
    bump = bump.cut(cq.Workplane("XY").box(3.0, 2.0, 5.0).translate((KW / 2 + 5.5, yb, -CH - KH / 2)))
    solid = solid.union(bump)

# two oval two-hole port flanges on the -Y face (S1 photo lower left; S4 FIG. 12's oval flanges)
zf = -CH - KH + 3.5
for xf in (-p, p):
    fl = (cq.Workplane("XZ").center(xf, zf).slot2D(20.0, 9.0).extrude(2.0).translate((0, -KW / 2, 0)))
    fl = fl.cut(cq.Workplane("XZ").pushPoints([(xf - 7.0, zf), (xf + 7.0, zf)]).circle(v["flange_hole"] / 2)
                .extrude(4.0).translate((0, -KW / 2 + 1.0, 0)))
    solid = solid.union(fl)

# structural lattice (S4 1220; S1 photo) under the element face's overhang on the -X and +Y sides: a diamond grid of
# 0.9 mm struts on a bottom rail tied to the comparator block (a representative patch)
rs = v["strut"] / 2
z_lo, z_hi = -CH - KH + 0.5, -CH + 0.3
off = (W / 2 + KW / 2) / 2  # midway across the overhang
span = KW / 2 - 2.0
lat = None
for side in ("-X", "+Y"):
    rail = (cq.Workplane("XY").box(off - KW / 2 + 1.0 + 0.5, 2 * span, 1.0, centered=(False, True, False))
            .translate((KW / 2 - 0.5, 0, z_lo - 0.5)))
    struts = []
    hgt = z_hi - z_lo
    for k in range(-6, 7):
        y0 = k * 6.0
        for sgn in (-1, 1):
            y1 = y0 + sgn * hgt
            if -span <= y0 <= span and -span <= y1 <= span:
                dvec = cq.Vector(0, y1 - y0, hgt)
                L = dvec.Length
                struts.append(cq.Solid.makeCylinder(rs, L, cq.Vector(off, y0, z_lo), dvec.normalized()))
    patch = rail
    for s_ in struts:
        patch = patch.union(cq.Workplane().add(s_))
    if side == "-X":
        patch = patch.rotate((0, 0, 0), (0, 0, 1), 180)
    else:
        patch = patch.rotate((0, 0, 0), (0, 0, 1), 90)
    lat = patch if lat is None else lat.union(patch)
solid = solid.union(lat)

# internal network (plausible): each tube's bore steps into a WR-28 slot; H-plane tees join each 2 x 2 sub-array;
# each sub-array drops into the comparator layer, where two channels run to the two port flanges
cuts = [cq.Workplane("XY").pushPoints(cs).rect(si, si).extrude(TH + 1.0)]
cuts.append(cq.Workplane("XY").pushPoints(cs).rect(a, b).extrude(2.1).translate((0, 0, -2.0)))
z1 = -2.0 - b
for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy = sx * p, sy * p
        for dy in (-p / 2, p / 2):
            cuts.append(cq.Workplane("XY").rect(p + a, b).extrude(b + 0.01).translate((cx, cy + dy, z1)))
        cuts.append(cq.Workplane("XY").rect(b, p + b).extrude(b + 0.01).translate((cx, cy, z1 - b + 0.01)))
        z_d0, z_d1 = -CH - 2.0, z1 - b + 0.5  # drop from the sub-array's tee into the comparator layer
        cuts.append(cq.Workplane("XY").rect(a, b).extrude(z_d1 - z_d0).translate((cx, cy, z_d0)))
z2 = -CH - KH + 3.5 - b / 2
for sx in (-1, 1):
    cuts.append(cq.Workplane("XY").box(a, p + b / 2 + KW / 2 + 2.5, b, centered=(True, False, False))
                .translate((sx * p, -KW / 2 - 2.5, z2)))
    cuts.append(cq.Workplane("XY").rect(a, b).extrude(abs(z2 - (-CH - 2.0))).translate((sx * p, p, z2)))
    cuts.append(cq.Workplane("XY").rect(a, b).extrude(abs(z2 - (-CH - 2.0))).translate((sx * p, -p, z2)))
tool = cuts[0]
for c in cuts[1:]:
    tool = tool.union(c)
solid = solid.cut(tool)

part = Part(
    slug="optisys-ka-band-4x4-monopulse-array",
    name="Optisys Ka-band 4x4 monopulse tracking array (one-piece LPBF aluminum, replaces 100 parts, 2017)",
    catalog_id="optisys-ka-band-4x4-monopulse-array",
    material="AlSi10Mg",
    process="LPBF",
    grade="C",
    grade_reason="the shape and proportions come from Optisys's photo of the printed array in a hand (S1) and from "
                 "Optisys's own patent drawing of the same layout (S4 FIG. 12); the scale comes from the hand (0.16 "
                 "mm/px, +-15 %), and the 12.3 mm element pitch it gives is consistent with a Ka-band array "
                 "characterized to 30 GHz (S5). No dimension is stated; the internal waveguide network is plausible.",
    sources=S,
    dims=d,
    plausible=["the internal network: WR-28 slots, H-plane tees per 2 x 2 sub-array and two channels to the port "
               "flanges stand in for the real combiners and monopulse comparator (S4 FIGs. 5-9 show other "
               "versions)", "the comparator bends drawn as closed bumps with windows",
               "the lattice: a representative diamond patch on two sides (the photo shows it under the overhangs)",
               "the port flanges' size and holes; AlSi10Mg (the sources say aluminum)"],
    pins_down=["16 separate square tubes, 4 x 4, with full-length slots between them, standing on a combiner layer; "
               "a narrower comparator layer below with a lattice under the overhang, waveguide bends with windows and "
               "oval two-hole port flanges (S1 photo, S4 FIG. 12)",
               "proportions: tube length about 2.3 pitches, overall height about 4 pitches (S1 photo, +-10 %)",
               "Ka band, monopulse, one aluminum piece replacing 100 parts, Concept Laser, palm-sized (S1, S2)"],
    still_guessed=["the absolute scale (the hand, +-15 %)", "the elements' internal features (S4 FIG. 15 shows a "
                   "square element with an internal transition; not drawn)", "the real combiner and comparator "
                   "routing", "the heat sink or mounting base under the lattice (S4 1225; hidden in the photo)"],
    min_wall=t, min_hole=g,
    section_axis="y", section_at=p / 2 + 0.01, view=(1.0, -1.0, 0.9),
    images=[("ref-us11482793-fig12.png", "S4", "US patent drawing (public domain)",
             "FIG. 12 of US 11,482,793 B2: integrated tracking array 1200 with 16 square elements, combiners, "
             "comparator and structural lattice")],
    role="A small directional tracking antenna for aircraft: 16 Ka-band square waveguide elements whose signals a "
         "built-in network of combiners and a monopulse comparator combines into sum and difference beams for "
         "pointing. Optisys printed it as one aluminum piece on a Concept Laser machine in place of a 100-part "
         "assembly, 95 % lighter, with lead time cut to about two months, and vibration-tested it (S1).",
    method="""
1. Layout from Optisys's photo of the printed array in a hand (S1) and Optisys's patent FIG. 12 (S4), which shows the
   same arrangement: 16 square tubes, combiners under them, a comparator with waveguide bends, a structural lattice,
   oval port flanges.
2. Scale from the hand: fingers 17-19 mm wide over 100-110 px and the knuckle breadth (about 85 mm) over about 420 px,
   corrected for the array's top being nearer the camera: 0.16 mm/px (+-15 %). The 4 x 4 face spans 435 px corner to
   corner, so the pitch is 77 px = 12.3 mm, 1.23 wavelengths at 30 GHz, the frequency the array was characterized to
   (S5): a sensible pitch for a mechanically pointed tracking array.
3. From the photo at that scale (camera elevation about 38 deg from the face's 0.62 aspect): tubes 28 mm long with
   0.8 mm walls and 0.6 mm slots between them; a 49 mm square combiner layer 11 mm deep; a 40 mm comparator layer
   11 mm deep with the lattice under the overhang, two waveguide bends on one side and two oval port flanges.
4. Inside (plausible): each tube steps into a WR-28 slot (S6), H-plane tees join each 2 x 2 sub-array, and two
   channels run from the sub-arrays to the port flanges.
""",
    section_suggestion="the element face as an 11 mm slice of the tubes (49 x 49 x 11 mm) on the T3 plate",
    print_note="""
The array is about 49 x 49 x 50 mm (plus the flanges and bends): the 4 x 4 element face fits the T3 plate's 47 mm
usable depth only just (turned diagonally it does not help), so print an 11 mm slice of the tubes at full size, or the
whole array at about 0.2 scale. The slice tests FT-1 on 0.8 mm walls with 0.6 mm slots between neighbors (near the
resolution) and on square 10 mm mouths. The lattice's 0.9 mm struts are at FT-1's limit; the internal WR-28 channels
(3.56 mm) need a drain path for powder.
""",
)

if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.02, angtol=0.2)
