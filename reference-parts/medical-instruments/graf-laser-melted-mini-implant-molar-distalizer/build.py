"""Laser-melted, mini-implant-anchored upper molar distalizer (Graf, Vasudavan and Wilmes 2020, J Clin Orthod):
an abutment plate on two paramedian palatal mini-implants with two guide rods running back to the first molars, along
which coil springs push the molars distally. Reconstruction for digital-alloy-lab issue 580 (medical instruments).
Only the JCO abstract could be read. The layout follows the same authors' mini-implant-borne distalizer (the
Beneslider, Wilmes 2019) and their 2018 printed mini-implant appliance; every size is that analog or an estimate, so
this is grade D.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402
import ortho  # noqa: E402

S = [
    Source("S1", "CAD/CAM metallic printing of a skeletally anchored upper molar distalizer (J Clin Orthod 54(3):140-150)",
           "Graf S, Vasudavan S, Wilmes B", "2020-03",
           "https://www.jco-online.com/archive/2020/03/140-cadcam-metallic-printing-of-a-skeletally-anchored-upper-molar-distalizer/",
           "copyrighted, cited only (abstract read; full text is for subscribers)",
           "a skeletally (mini-implant) anchored upper molar distalizer made by laser melting; the editor's note in "
           "the same issue describes it as anchored by miniscrews"),
    Source("S2", "CAD-CAM-fabricated mini-implant insertion guides for the delivery of a distalization appliance in a "
           "single appointment (Am J Orthod Dentofacial Orthop 156(1):148-156)", "Wilmes B, Vasudavan S, Drescher D",
           "2019", "https://doi.org/10.1016/j.ajodo.2018.12.017", "copyrighted, cited only",
           "the same group's mini-implant distalizer (Beneslider): two paramedian mini-implants, 2 x 9 mm (Benefit "
           "system), in the anterior palate; circumferential bands on the upper first molars; guide wires whose "
           "angle can be changed to add intrusion; a 240 g NiTi spring per side; 10 months of distalization"),
    Source("S3", "CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod "
           "Dentofacial Orthop 154(6):877-882)", "Graf S, Vasudavan S, Wilmes B", "2018",
           "https://doi.org/10.1016/j.ajodo.2018.07.013", "copyrighted, cited only",
           "the same group's laser-melted mini-implant appliance: 1.2 mm connecting wires, flat rings on the "
           "mini-implant necks, 2 x 9 mm mini-implants; used as the analog for the printed sizes"),
    Source("S4", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)", "Nelson SJ",
           "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean maxillary crown sizes (MAX_TEETH in _lib/dental.py), used to place the molars and the implant site"),
]
d = {
    "rod_dia": Dim(1.2, "S3 (stated for the same group's printed appliance): 1.2 mm wires", "+-0.3 mm"),
    "mi_dia": Dim(2.0, "S2 (stated): 2 x 9 mm mini-implants", "exact"),
    "mi_spacing": Dim(7.0, "est.: paramedian mini-implants 3.5 mm either side of the midline (S2: paramedian, "
                           "anterior palate)", "+-2 mm"),
    "ring_od": Dim(5.0, "est.: flat ring on each mini-implant neck (S3 names the rings, no size)", "+-1 mm"),
    "ring_id": Dim(2.3, "est.: ring bore for the 2 mm implant's neck/abutment", "+-0.3 mm"),
    "plate_t": Dim(1.2, "est.: abutment plate thickness", "+-0.4 mm"),
    "plate_w": Dim(5.0, "est.: plate width front to back (the rings' diameter)", "+-1 mm"),
    "mi_z": Dim(12.0, "est.: palatal surface 12 mm above the occlusal plane at the implant site (anterior palate, "
                      "first premolar level)", "+-2 mm"),
    "rod_z": Dim(6.5, "est.: guide rods run parallel to the occlusal plane at 6.5 mm, level with the molars' palatal "
                      "sheaths", "+-1.5 mm"),
    "slide_len": Dim(8.0, "est.: rods run 8 mm past the molars' mesial contact for the sliding range (about the "
                          "distalization of a Class II half to full step)", "+-3 mm"),
    "stop_dia": Dim(2.0, "est.: spring stop collar on each rod (the spring sits between it and the molar sheath)",
                    "+-0.5 mm"),
    "stop_len": Dim(1.5, "est.: stop collar length", "+-0.5 mm"),
    "arch_w": Dim(60.0, "est.: mean maxillary arch across the tooth centers (S4 sizes)", "+-4 mm"),
    "arch_d": Dim(42.0, "est.: mean maxillary arch depth", "+-3 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent", "+-0.3", unit="-"),
}
v = lambda k: float(d[k].value)

W, Dp, P = v("arch_w"), v("arch_d"), v("arch_p")
teeth, inward = ortho.make_arch(dental.MAX_TEETH, W, Dp, P)
rd = v("rod_dia")
y_mi = teeth[(1, "first premolar")][1]
z_mi = v("mi_z")
xs = v("mi_spacing") / 2
# abutment plate: two flat rings on the implant necks joined by a bridge, lying on the palate (z just below mi_z)
pt = v("plate_t")
plate = cq.Workplane("XY").box(2 * xs, v("plate_w"), pt).translate((0, y_mi, z_mi - pt / 2))
for s in (1, -1):
    plate = plate.union(cq.Workplane("XY").circle(v("ring_od") / 2).extrude(pt).translate((s * xs, y_mi, z_mi - pt)))
for s in (1, -1):
    plate = plate.cut(cq.Workplane("XY").circle(v("ring_id") / 2).extrude(pt + 2).translate((s * xs, y_mi,
                                                                                               z_mi - pt - 1)))
body = plate
zr = v("rod_z")
for s in (1, -1):
    xm, ym, am, mdm, blm, _ = teeth[(s, "first molar")]
    # rod passes the molar's palatal face: point 1.5 mm palatal of the crown, then runs distally along the arch
    # tangent at the molar (sheath line), parallel to the occlusal plane
    pm = inward(xm, ym, blm / 2 + 1.5 + rd / 2)
    ta = math.radians(am)
    tx, ty = math.cos(ta), math.sin(ta)  # points distally on this side
    front = (pm[0] - tx * (mdm / 2 + v("slide_len")), pm[1] - ty * (mdm / 2 + v("slide_len")), zr)
    back = (pm[0] + tx * (mdm / 2 + 1.0), pm[1] + ty * (mdm / 2 + 1.0), zr)
    start = (s * (xs + v("ring_od") / 2 - 0.4), y_mi - 0.8, z_mi - pt / 2)
    bend = (0.55 * start[0] + 0.45 * front[0], 0.5 * start[1] + 0.5 * front[1] + 2.0, 0.5 * (z_mi - pt / 2) + 0.5 * zr)
    path = ortho.smooth_path([start, bend, front, back], n=5)
    body = body.union(ortho.wire3d(path, rd))
    # spring stop collar where the rod becomes straight (the coil spring runs from it to the molar's sheath)
    c0 = cq.Vector(*front)
    dirv = (cq.Vector(*back) - c0).normalized()
    body = body.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("stop_dia") / 2, v("stop_len"),
                                                                    c0 - dirv * (v("stop_len") / 2), dirv)))
shape = ortho.one_solid(body)

part = Part(
    slug="graf-laser-melted-mini-implant-molar-distalizer",
    name="Laser-melted mini-implant-anchored upper molar distalizer (Graf, Vasudavan and Wilmes 2020)",
    catalog_id="graf-laser-melted-mini-implant-molar-distalizer", material="CoCr (est.)",
    process="LPBF (laser melting)",
    grade="D",
    grade_reason="S1 (JCO 2020) could be read only as an abstract: a laser-melted, mini-implant anchored upper molar "
                 "distalizer, no sizes. The layout follows the same authors' mini-implant distalizer (S2: two "
                 "paramedian 2 x 9 mm palatal mini-implants, guide wires to the first molars, NiTi springs) and their "
                 "2018 printed appliance (S3: 1.2 mm wires, flat rings on the implant necks). Every size is that "
                 "analog or an estimate: D.",
    sources=S, dims=d,
    plausible=["the whole layout is an analog: an abutment plate with two rings on paramedian mini-implants and two "
               "guide rods running back past the first molars (S2's distalizer, printed as in S3)",
               "the rods parallel to the occlusal plane at 6.5 mm with an 8 mm sliding length",
               "spring stop collars on the rods", "the molar sheaths and bands are not drawn (separate parts)",
               "the alloy: the same group printed in Remanium Star CoCr"],
    pins_down=["a printed distalizer anchored on palatal mini-implants rather than teeth (S1)",
               "the anchorage: two paramedian 2 x 9 mm mini-implants in the anterior palate (S2)"],
    still_guessed=["the printed part's real outline, sections and alloy", "where the rods run and how long they are",
                   "whether the molar attachments were printed too"],
    min_wall=pt, min_hole=v("ring_id"), section_axis="x", section_at=0.0, view=(0.45, -1.0, 0.9),
    role="Moves the upper first molars back (to correct a Class II molar relation or gain space) using two mini-"
         "implants in the anterior palate as anchorage, so the front teeth do not move forward in reaction. Coil "
         "springs on the guide rods push the molars' palatal sheaths distally. Printing the frame replaces bent "
         "wire and lab-welded parts and fits the implants planned digitally (S2).",
    method="""
1. S1 gives only that the distalizer is laser melted and anchored by mini-implants. The layout is taken from the same
   authors' distalizer (S2) and printed appliance (S3).
2. Teeth are mean maxillary crowns (S4) on a 60 x 42 mm arch with exponent 2.6. The two 2 mm mini-implants sit 3.5 mm
   either side of the midline at the first premolars' level, with the palate 12 mm above the occlusal plane.
3. The abutment plate is a 1.2 mm bridge joining two 5 mm flat rings (2.3 mm bores) on the implant necks.
4. A 1.2 mm guide rod (S3's wire) runs from each ring down and back to the first molar's palatal side and then
   straight back, parallel to the occlusal plane at 6.5 mm, for 8 mm of travel past the molar; a 2 mm collar marks
   the spring stop.
""",
    section_suggestion="the abutment plate with the first 10 mm of each rod (about 15 x 12 x 6 mm), at full size on "
                       "the D25 sleeve",
    print_note="""
The frame is about 45 x 30 mm in plan and 7 mm tall, so it fits FT-1's T3 plate lying flat at full size. The rods are
long, thin overhangs (1.2 mm), so they need supports, and the 2.3 mm ring bores must stay round for the implant
heads. The abutment plate with its two rings is also a good small test of hole accuracy on the D25 sleeve. The
real alloy is likely CoCr (the same group's devices); 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
