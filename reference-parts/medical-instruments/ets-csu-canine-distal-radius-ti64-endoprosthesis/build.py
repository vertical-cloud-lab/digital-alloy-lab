"""Patient-specific distal radial limb-sparing endoprosthesis for dogs (ETS Montreal / Universite de Montreal /
Colorado State University): a contoured plate, a spacer replacing the resected distal radius, an intramedullary stem
and two distal arms to metacarpals III and IV, in one LPBF Ti-6Al-4V piece. Reconstruction for digital-alloy-lab issue
580. Screw sizes, hole counts and a commercial comparator are stated; the custom implant's lengths and sections are not,
so they are estimated (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Endoprotheses canines metalliques et guides de coupe plastiques personnalises: conception, "
           "fabrication et validation (doctoral thesis)", "Timercan A, Ecole de technologie superieure",
           "2020", "https://espace.etsmtl.ca/id/eprint/2182/1/TIMERCAN_Anatolie.pdf",
           "CC BY-NC-ND (thesis notice), cited only",
           "6 x 3.5 mm cortical proximal screws in conical self-locking holes, 12 x 2.7 mm distal screws into "
           "metacarpals III and IV; stem diameter 70 % of the canal; 5 cm resection margin; commercial comparator "
           "290 x 16 mm plate and 122 mm endoprosthesis; EOSINT M280, Ti-6Al-4V; density 4.41 g/cm3"),
    Source("S2", "Limb sparing in mammals using patient-specific endoprostheses and cutting guides (US 10,792,154 B2)",
           "Socovar LP, Universite de Montreal, Colorado State University Research Foundation", "2020",
           "https://patents.google.com/patent/US10792154B2/en", "US patent (public domain drawings)",
           "plate with a proximal portion of 6 mounting apertures and two distal arms of 6 apertures each"),
    Source("S3", "Personalized 3D-printed endoprostheses for limb sparing in dogs: modeling and in vitro testing",
           "Timercan A, Brailovski V, Petit Y, Lussier B, Seguin B, Med Eng Phys", "2019",
           "https://doi.org/10.1016/j.medengphy.2019.07.005", "copyrighted, cited only",
           "design and test of the personalized implant"),
]
d = {
    "plate_w": Dim(16.0, "S1 sec. 3.1 comparator plate width (stated for the commercial plate); custom width "
                   "not stated", "+-30 %"),
    "plate_t": Dim(3.5, "est.: thickness for 3.5 mm conical self-locking screw heads in Ti-6Al-4V", "+-1 mm"),
    "prox_holes": Dim(6, "S1/S2 (stated): 6 proximal holes", "exact", unit="count"),
    "prox_pitch": Dim(11.0, "est.: pitch for 3.5 mm screws (about 3 screw diameters, staggered in the real "
                      "part)", "+-2 mm"),
    "arm_holes": Dim(6, "S2 (stated): 6 apertures in each distal arm", "exact", unit="count"),
    "arm_pitch": Dim(7.0, "est.: pitch for 2.7 mm screws", "+-1.5 mm"),
    "arm_w": Dim(7.5, "est.: arm width for a 2.7 mm screw on a metacarpal", "+-1.5 mm"),
    "arm_gap": Dim(4.0, "est.: gap between the two arms (metacarpals III and IV side by side)", "+-2 mm"),
    "spacer_len": Dim(90.0, "est.: replaces a distal radial resection; S1's comparator spacer is 122 mm, a "
                      "shorter case is drawn", "+-40 %"),
    "spacer_a": Dim(11.0, "est.: half-width (medio-lateral) of the mirrored distal radius", "+-3 mm"),
    "spacer_b": Dim(8.0, "est.: half-depth (cranio-caudal) of the mirrored distal radius", "+-2 mm"),
    "stem_d": Dim(6.0, "S1: 70 % of an assumed 8.5 mm canal (the 70 % rule is stated, the canal is not)",
                  "+-30 %"),
    "stem_len": Dim(50.0, "est.: intramedullary stem length", "+-20 mm"),
    "screw_head_hole": Dim(3.6, "S1 (stated 3.5 mm screws); hole drawn 3.6 mm with a 90 degree countersink",
                           "+-0.2 mm"),
    "arm_hole": Dim(2.8, "S1 (stated 2.7 mm screws); hole 2.8 mm", "+-0.1 mm"),
}
v = lambda k: float(d[k].value)
Pw, Pt, np_, pp = v("plate_w"), v("plate_t"), int(v("prox_holes")), v("prox_pitch")
na, ap, aw, ag = int(v("arm_holes")), v("arm_pitch"), v("arm_w"), v("arm_gap")
SL, sa, sb = v("spacer_len"), v("spacer_a"), v("spacer_b")
# x along the limb (proximal = -x, distal = +x), y medio-lateral, z cranial(+) / caudal; plate on the cranial side
prox_L = np_ * pp + 8
arm_L = na * ap + 6
x0 = -SL / 2 - prox_L          # proximal end of plate
sp0, sp1 = -SL / 2, SL / 2     # spacer extent
zp = sb + Pt / 2 - 1.0          # plate center height (sits on the spacer's cranial surface)
# plate proximal part and its bridge over the spacer
plate = cq.Workplane("XY").box(prox_L + SL, Pw, Pt).translate((x0 + (prox_L + SL) / 2, 0, zp)).edges("|Z").fillet(3.0)
# distal arms, each over its own metacarpal
for sy in (-1, 1):
    yc = sy * (ag / 2 + aw / 2)
    arm = cq.Workplane("XY").box(arm_L, aw, Pt).translate((sp1 + arm_L / 2 - 2, yc, zp)).edges("|Z").fillet(2.5)
    plate = plate.union(arm)
# spacer: elliptic mirrored-radius replica
spacer = cq.Workplane("YZ").ellipse(sa, sb).extrude(SL).translate((sp0, 0, 0))
# intramedullary stem, proximal of the spacer, with its axis along the radius
stem = cq.Workplane("YZ").circle(v("stem_d") / 2).extrude(v("stem_len")).translate((sp0 - v("stem_len") + 1, 0, 0))
# stem sits inside the proximal bone below the plate; plate is on top of it
body = plate.union(spacer).union(stem)
# screw holes: cone-seated 3.6 mm proximal, 2.8 mm distal
for i in range(np_):
    xh = x0 + 4 + pp / 2 + i * pp
    yo = 2.5 * (1 if i % 2 else -1)  # staggered, as S1 does to avoid splitting the radius
    h = cq.Workplane("XY").center(xh, yo).circle(v("screw_head_hole") / 2).extrude(Pt + 2).translate((0, 0, zp - Pt / 2 - 1))
    cone = cq.Solid.makeCone(v("screw_head_hole") / 2, v("screw_head_hole") / 2 + 1.4, 1.4,
                             cq.Vector(xh, yo, zp + Pt / 2 - 1.4), cq.Vector(0, 0, 1))
    body = body.cut(h).cut(cq.Workplane("XY").add(cone))
for sy in (-1, 1):
    yc = sy * (ag / 2 + aw / 2)
    for i in range(na):
        xh = sp1 - 2 + 3 + ap / 2 + i * ap
        body = body.cut(cq.Workplane("XY").center(xh, yc).circle(v("arm_hole") / 2).extrude(Pt + 2).translate((0, 0, zp - Pt / 2 - 1)))
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="ets-csu-canine-distal-radius-ti64-endoprosthesis",
    name="Patient-specific distal radial limb-sparing endoprosthesis (ETS / Universite de Montreal / CSU, "
         "LPBF Ti-6Al-4V; mean-dog drawing)",
    catalog_id="ets-csu-canine-distal-radius-ti64-endoprosthesis", material="Ti-6Al-4V", process="LPBF (EOS M280)",
    grade="D",
    grade_reason="stated: Ti-6Al-4V on an EOSINT M280, 6 proximal 3.5 mm and 12 distal 2.7 mm screws, 6 holes "
                 "proximally and two arms of 6 holes (S1, S2), stem 70 % of the canal, a 16 mm wide commercial "
                 "comparator plate. The custom implant's overall length, thickness, spacer and stem sizes are not "
                 "stated and are estimated, and the real implant is contoured to each dog's CT.",
    sources=S, dims=d,
    plausible=["a straight plate on an elliptic spacer; the real plate is contoured to the dog's radius and carpus",
               "a plain elliptic spacer for the mirrored radius replica",
               "hole stagger and pitch; conical self-locking threads drawn as a plain seat (no thread)"],
    pins_down=["6 + (2 x 6) screw holes, 3.5 mm proximal and 2.7 mm distal screws, plate width 16 mm (comparator), "
               "stem as 70 % of the canal, one LPBF Ti-6Al-4V piece (S1, S2)"],
    still_guessed=["spacer length and section", "plate thickness and length", "stem length", "carpal curvature"],
    min_wall=Pt - 1.4, min_hole=v("arm_hole"), section_axis="y", view=(1, -1.2, 0.9),
    role="After a dog's distal radius is removed for osteosarcoma, this one-piece implant fills the gap with a replica "
         "of the healthy radius, bolts proximally to the remaining radius and distally to metacarpals III and IV, "
         "fusing the wrist (pancarpal arthrodesis). It is printed to each dog's CT and used with a printed cutting "
         "guide (S1, S3).",
    method="""
1. S1 and S2 fix the layout: a plate with 6 proximal apertures and two distal arms with 6 apertures each; 3.5 mm
   screws proximally and 2.7 mm distally; a stem sized to 70 % of the canal.
2. S1's commercial comparator (290 x 16 mm plate) sets the plate width (16 mm); the plate thickness (3.5 mm), the
   90 mm spacer, 6 mm stem and 50 mm stem length are estimated.
3. The spacer is an elliptic bar (22 x 16 mm section) under the plate; the plate ends in two 7.5 mm arms 4 mm apart.
""",
    section_suggestion="the proximal plate with its six holes and the stem, at full size on the T3 plate",
    print_note="""
The whole implant is about 210 mm long and does not fit FT-1; print the proximal 100 mm (plate with six holes and
a 50 mm stem section) on the T3 plate, lying flat. Holes of 3.6 mm and 2.8 mm are above the 0.8 mm line.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.03, angtol=0.1)
