"""CVR(T) main drive sprocket wheel ring, cold-spray printed in aluminum 6061 by the British Army and SPEE3D at the
US Army's Project Convergence 2022 (Fort Irwin). Reconstruction for issue 575 from SPEE3D's photos: the as-sprayed
ring on its build plate, and the parts table. Scale from the standard 6 ft folding table in the table photo,
thickness from the stated 2.7 kg print weight. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "SPEE3D chosen by the British Army for the US Army's Project Convergence exercise", "SPEE3D", "2022-11",
           "https://www.spee3d.com/spee3d-chosen-by-the-british-army-for-the-us-armys-project-convergence-exercise/",
           "copyrighted, cited only (photos kept out of the repo)",
           "caption 'Aluminium 6061 CVRT Main Drive Sprocket Wheel printed using WarpSPEE3D. Print time: 2 hours 12 "
           "minutes. Print weight: 2.7kg/6lbs.'; photo of the as-sprayed ring on its plate (tooth count, bore and "
           "tooth proportions); photo 'A small selection of dozens of armoured vehicle applications manufactured at "
           "Project Convergence' (the ring on a folding table, used for scale); 'designed in minutes', heat treated "
           "in under two hours; often damaged in the field"),
    Source("S2", "Additive manufacturing technology demonstrated at US Army Project Convergence exercise",
           "Defense Advancement", "2022-11",
           "https://www.defenseadvancement.com/news/additive-manufacturing-technology-demonstrated-at-us-army-project-convergence-exercise/",
           "copyrighted, cited only", "second account of the same parts"),
]
d = {
    "teeth": Dim(12, "S1 plate photo, teeth counted around the ring (one or two are hidden by the plate's shading)",
                 "+-1 tooth", unit="teeth"),
    "od_tip": Dim(486.0, "S1 table photo: the ring spans about 270 px of the table's 1000 px front edge; a standard 6 ft "
                         "(1829 mm) folding table (its depth-to-length ratio in the photo fits 30 x 72 in) gives 1.8 "
                         "mm/px", "+-12 %"),
    "root_ratio": Dim(0.84, "S1 plate photo, root circle about 0.84 of the tip circle", "+-0.04", unit="ratio"),
    "bore_ratio": Dim(0.66, "S1 plate photo, bore about 0.66 of the tip circle", "+-0.04", unit="ratio"),
    "tooth_base": Dim(0.55, "S1 plate photo, tooth width at the root about 0.55 of the tooth pitch", "+-0.1", unit="ratio"),
    "tooth_top": Dim(0.30, "S1 plate photo, flat tooth tip about 0.30 of the tooth pitch", "+-0.1", unit="ratio"),
    "thick": Dim(13.0, "from the stated 2.7 kg print weight in Al 6061 (1000 cm3) over the ring's area (about 76,000 mm2 "
                       "at these proportions)", "+-25 %", note="as-sprayed thickness; machining removes some of it"),
    "bolt_n": Dim(12, "est.: plausible hub bolt circle (holes are not visible on the as-sprayed ring in S1)", "",
                  unit="holes"),
    "bolt_d": Dim(13.0, "est.: 1/2 in bolts", "+-3 mm"),
}
v = lambda k: float(d[k].value)
N = int(v("teeth"))
R_tip = v("od_tip") / 2
R_root = R_tip * v("root_ratio")
R_bore = R_tip * v("bore_ratio")
t = v("thick")
pitch_ang = 2 * math.pi / N

# tooth outline in polar form: trapezoids on the root circle, approximated by a polygon around the full ring
pts = []
for i in range(N):
    a0 = i * pitch_ang
    hb = v("tooth_base") * pitch_ang / 2  # half base angle at the root
    ht = v("tooth_top") * pitch_ang / 2 * (R_root / R_tip)  # half top angle at the tip
    # root arc from the previous tooth to this one, sampled
    for k in range(6):
        a = a0 - pitch_ang / 2 + (pitch_ang / 2 - hb) * k / 5
        pts.append((R_root * math.cos(a), R_root * math.sin(a)))
    for a, r in ((a0 - hb, R_root), (a0 - ht, R_tip), (a0 + ht, R_tip), (a0 + hb, R_root)):
        pts.append((r * math.cos(a), r * math.sin(a)))
    for k in range(1, 6):
        a = a0 + hb + (pitch_ang / 2 - hb) * k / 5
        pts.append((R_root * math.cos(a), R_root * math.sin(a)))
# drop duplicates closing the loop
clean = [pts[0]]
for p in pts[1:]:
    if math.dist(p, clean[-1]) > 1e-6:
        clean.append(p)
ring = cq.Workplane("XY").polyline(clean).close().extrude(t)
ring = ring.cut(cq.Workplane("XY").circle(R_bore).extrude(t + 1).translate((0, 0, -0.5)))
bc = (R_bore + R_root) / 2
for i in range(int(v("bolt_n"))):
    a = (i + 0.5) * 2 * math.pi / v("bolt_n")
    ring = ring.cut(cq.Workplane("XY").center(bc * math.cos(a), bc * math.sin(a)).circle(v("bolt_d") / 2)
                    .extrude(t + 1).translate((0, 0, -0.5)))

part = Part(
    slug="spee3d-pc22-cvrt-main-drive-sprocket",
    name="CVR(T) main drive sprocket wheel ring, cold-spray printed in Al 6061 at Project Convergence 2022",
    catalog_id="spee3d-pc22-cvrt-main-drive-sprocket", material="Al 6061",
    process="Cold spray AM (SPEE3D WarpSPEE3D), heat treated",
    grade="C",
    grade_reason="tooth count and proportions read from SPEE3D's photo of the as-sprayed ring (S1); the outside "
                 "diameter is scaled from the standard 6 ft folding table it lies on in S1's parts photo (+-12 %), "
                 "and the thickness follows from the stated 2.7 kg print weight. The hub bolt circle is not visible "
                 "and is drawn as a plausible 12-bolt pattern.",
    sources=S, dims=d,
    plausible=["the 12-hole bolt circle between the bore and the tooth roots", "straight-flanked teeth (the as-sprayed "
               "teeth in S1 are rounded near-net shapes)"],
    pins_down=["a flat toothed ring with a large bore, about 0.49 m across the tips (S1)",
               "aluminum 6061, 2.7 kg as printed in 2 h 12 min, then heat treated (S1)"],
    still_guessed=["the exact tooth form and pitch (they must match the CVR(T) track)", "the bolt pattern and any "
                   "machining after spraying", "the table size used for scale (6 ft assumed)"],
    min_wall=t, min_hole=v("bolt_d"), section_axis="y", view=(0.4, -1.0, 1.2),
    role="Drive sprocket ring of the CVR(T) light tracked vehicle family (Scimitar, Spartan, Sultan): bolted to the "
         "final-drive hub, its teeth engage the track and drive the vehicle. SPEE3D notes it is often damaged in the "
         "field; at Project Convergence 2022 it was designed in minutes, printed in 2 h 12 min and heat treated in "
         "under two hours (S1).",
    method="""
1. S1's plate photo shows the as-sprayed ring: 12 rounded trapezoidal teeth (+-1), a root circle about 0.84 and a
   bore about 0.66 of the tip circle.
2. S1's parts photo shows the same ring on a folding table; taking the table as a standard 6 ft (1829 mm) model
   (its foreshortened depth-to-length ratio fits a 30 x 72 in top) gives a tip diameter of about 486 mm.
3. The stated print weight, 2.7 kg in Al 6061 (1000 cm3), over the ring's area at those proportions (about 76,000
   mm2) gives a thickness of about 13 mm.
4. A 12-bolt circle midway between the bore and the roots is drawn as a plausible hub attachment.
""",
    section_suggestion="a 60 deg sector with two teeth, cut to 11 mm thick: about 108 x 47 x 11 mm on the T3 plate (or two teeth on the D40 plate at 0.6x)",
    print_note="""
At about 486 mm across the ring is far larger than FT-1's beds; a whole copy fits the T3 plate only at about 0.1x.
The useful full-size piece is a sector with one or two teeth (tooth flanks, the root radius and the bore edge),
trimmed to the T3 plate's 11 mm build height. The real part is Al 6061 cold spray; AlSi10Mg on FT-1 is the closest
LPBF stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(ring.val()), HERE, tol=0.1, angtol=0.2)
