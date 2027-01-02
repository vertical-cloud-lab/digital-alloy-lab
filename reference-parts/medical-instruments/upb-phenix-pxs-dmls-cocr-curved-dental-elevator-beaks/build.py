"""Beak of a curved dental elevator, laser-sintered in CoCr (Baila et al., Metalurgija 2016), lightened variant
with six 0.2 to 0.5 mm holes. Reconstruction for digital-alloy-lab issue 580. The paper gives the holes, material and a
loaded area but no overall size, so the beak is a typical curved elevator envelope. Grade D.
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
    Source('S1', 'Sintering the beaks of the elevator manufactured by direct metal laser sintering (DMLS) process from Co-Cr alloy',
           'Metalurgija 55(4):663-666 (Băilă DI, Doicin CV, Cotruț CM, Ulmeanu ME, Ghionea IG, Tarbă CI)', '2016',
           'https://hrcak.srce.hr/file/231957', 'open access (Hrcak); license not stated',
           "Fig. 1 beaks photo; Table 1 alloy; Table 2 process stages; FEM and corrosion results; six hole sizes and the 42 mm2 loaded area used for the beak's size"),
]
d = {
    "hole_min": Dim(0.2, "S1 (stated): the lightened beak has 6 holes with diameters from 0.2 to 0.5 mm", "exact"),
    "hole_max": Dim(0.5, "S1 (stated): same sentence", "exact"),
    "blade_w": Dim(4.0, "est.: typical curved elevator blade width (S1 gives no size)", "+-1.5 mm"),
    "blade_len": Dim(10.0, "est.: concave working length; S1's loaded area of 42 mm2 (20 N) is about 6.5 mm square, "
                           "so a blade 4 wide by 10 long covers it", "+-3 mm"),
    "blade_t": Dim(1.0, "est.: curved blade wall thickness", "+-0.4 mm"),
    "blade_r": Dim(3.0, "est.: outer radius of the blade's curve (3 mm gives a 4.2 mm chord on a 90 deg arc)", "+-1 mm"),
    "arc": Dim(90.0, "est.: arc of the concave blade", "+-20 deg", unit="deg"),
    "neck_dia": Dim(3.0, "est.: shank (neck) diameter", "+-0.8 mm"),
    "neck_len": Dim(8.0, "est.: neck length", "+-3 mm"),
    "tail_dia": Dim(4.0, "est.: cylindrical tail diameter (the S1 variant with a cylindrical tail, handle press fit)",
                    "+-1 mm"),
    "tail_len": Dim(10.0, "est.: tail length", "+-4 mm"),
}
v = lambda k: float(d[k].value)

Ro, Ri = v("blade_r"), v("blade_r") - v("blade_t")
L = v("blade_len")
zc = Ro - 0.5                 # axis height of the blade's curve: the shell's bottom sits at z = -0.5
half = math.radians(v("arc") / 2)
# blade: a 60 deg segment of a tube along X, concave side up, with a rounded tip
tube = (cq.Workplane("XY").add(cq.Solid.makeCylinder(Ro, L + 0.4, cq.Vector(-0.4, 0, zc), cq.Vector(1, 0, 0)))
        .cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(Ri, L + 2, cq.Vector(-1, 0, zc), cq.Vector(1, 0, 0)))))
a1, a2 = math.radians(270) - half, math.radians(270) + half
wedge = (cq.Workplane("YZ").polyline([(0, zc), (3 * Ro * math.cos(a1), zc + 3 * Ro * math.sin(a1)),
                                       (3 * Ro * math.cos(a2), zc + 3 * Ro * math.sin(a2))]).close().extrude(L + 2)
         .translate((-1, 0, 0)))
tipcut = cq.Workplane("XY").center(-0.4, 0).ellipse(L + 0.4, v("blade_w") * 0.62).extrude(2 * Ro + 4).translate((0, 0, -Ro - 2))
blade = tube.intersect(wedge).intersect(tipcut)
neck = cq.Workplane("XY").add(cq.Solid.makeCylinder(v("neck_dia") / 2, v("neck_len") + 0.3, cq.Vector(-v("neck_len"), 0, 0), cq.Vector(1, 0, 0)))
tx0 = -v("neck_len") - v("tail_len") + 0.3
tail = cq.Workplane("XY").add(cq.Solid.makeCylinder(v("tail_dia") / 2, v("tail_len"), cq.Vector(tx0, 0, 0), cq.Vector(1, 0, 0)))
body = blade.union(neck).union(tail)
# six lightening holes (0.2 to 0.5 mm), through the blade, in two rows of three
dias = [0.2, 0.25, 0.3, 0.35, 0.4, 0.5]
xs = [2.5, 5.0, 7.5]
k = 0
for yy in (-0.9, 0.9):
    for xx in xs:
        body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(dias[k] / 2, 6.0, cq.Vector(xx, yy, -3.0), cq.Vector(0, 0, 1))))
        k += 1
shape = body
assert len(shape.solids().vals()) == 1, len(shape.solids().vals())

part = Part(
    slug="upb-phenix-pxs-dmls-cocr-curved-dental-elevator-beaks",
    name="Curved dental elevator beak, DMLS CoCr, lightened variant with six 0.2 to 0.5 mm holes (UPB / Phenix)",
    catalog_id="upb-phenix-pxs-dmls-cocr-curved-dental-elevator-beaks", material="CoCr",
    process="DMLS (LPBF)",
    grade="D",
    grade_reason="S1 states: CoCr powder ST2724G on a Phenix PXS/PXM Dental, two curved-elevator beak variants (threaded "
                 "tail and cylindrical tail), and a lightened beak with 6 holes of 0.2 to 0.5 mm; Fig. 1 has no scale "
                 "and overall beak sizes are not published. Every size here (blade 4 x 10 mm, neck, tail, hole "
                 "positions and which hole is which size) is an estimate for a typical curved elevator: D.",
    sources=S, dims=d,
    plausible=["a concave 90 deg tube-segment blade with a rounded tip on a short round neck and a cylindrical tail",
               "the six holes as a 2 x 3 grid of 0.2, 0.25, 0.3, 0.35, 0.4 and 0.5 mm through holes",
               "the cylindrical-tail variant is the one drawn (S1 also has a threaded-tail variant)"],
    pins_down=["CoCr by DMLS with six holes of 0.2 to 0.5 mm in one beak variant (S1)",
               "a loaded beak area of about 42 mm2 under 20 N (S1)"],
    still_guessed=["every outer dimension of the beak", "hole positions and which diameter goes where",
                   "the tail's real form (S1 has both threaded and cylindrical)"],
    min_wall=v("blade_t"), min_hole=v("hole_min"), section_axis="y", section_at=0.9, view=(0.6, -1.0, 0.9),
    role="Working beak of a dental elevator: wedged between tooth and bone to cut the periodontal ligament and loosen "
         "the tooth. The holes lighten the beak and cut powder and build time (S1).",
    method="""
1. S1 gives material, machine, the six 0.2 to 0.5 mm holes and a loaded area (20 N over 42 mm2); no overall size.
2. The blade is a 90 deg segment of a 3 mm radius tube (1 mm wall), 10 mm long, concave side up, with an elliptical tip.
3. A 3 mm round neck (8 mm) and a 4 mm cylindrical tail (10 mm) run back along the same axis.
4. Six holes, 0.2 to 0.5 mm, are cut straight through the blade in two rows of three.
""",
    section_suggestion="the whole beak, about 28 x 5 x 5 mm, at full size on the D25 sleeve",
    print_note="""
The six 0.2 to 0.5 mm through holes are the FT-1 resolution test: at a 76 um spot the 0.2 and 0.25 mm holes are
likely to close, which is the point. Print the beak lying on its side with supports under the blade's curve.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
