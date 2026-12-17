"""Mooring bollard printed in steel by wire arc additive manufacturing (WAAM) at RAMLAB for the Port of Rotterdam
Authority: the first six of a series of eleven or twelve were installed on the new Sleepboothaven quay at Heijplaat on
9 July 2021, after external tests judged them at least equal to cast steel ones. Grade D: the press photo shows the
square base plate with four corner holes and a round column at an oblique angle, with gloved hands as the only scale,
and the head is hidden under a protective wrap, so the size and the head are estimates and the proportions come from
the photo. The first design copies the cast bollard's shape. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "World premiere: first series of 3D-printed bollards in Rotterdam harbour (Port of Rotterdam Authority release)",
           "Hellenic Shipping News", "2021-07-11",
           "https://www.hellenicshippingnews.com/world-premiere-first-series-of-3d-printed-bollards-in-rotterdam-harbour/",
           "copyrighted, cited only",
           "the series, WAAM ('robotic welding of layers deposited on top of each other'), external tests at least equal "
           "to cast steel, the quay; no dimensions"),
    Source("S2", "First 3D-printed bollards installed at Rotterdam as technology trial", "The Maritime Executive", "2021-07-12",
           "https://maritime-executive.com/article/first-3d-printed-bollards-installed-at-rotterdam-as-technology-trial",
           "copyrighted, cited only (photo: Port of Rotterdam Authority)",
           "the press photo (643 x 361 px) of a bollard being set on the quay by two workers: the square black base plate "
           "with four corner holes, the round column with a fillet at its foot, the head under a white protective wrap; "
           "first six of a series of twelve"),
    Source("S3", "Rotterdam port installs 3D printed bollards", "3DPrinting.com", "2021-07-12",
           "https://3dprinting.com/metal/rotterdam-port-installs-bollards/", "copyrighted, cited only",
           "the same project and photo; gives the series as eleven"),
]
# Photo readings (S2, 643 x 361 px; a 3x crop of the bollard region was read): the column is about 91 px across;
# the gloved hand resting on its head (an adult work glove, about 95 mm across the knuckles) is about 47 px across,
# about 2.0 mm/px at the column's depth. The camera looks down at about 18 degrees (the column's top and foot
# ellipses are about 0.31 as tall as they are wide), so vertical lengths are nearly true.
d = {
    "col_d": Dim(185.0, "S2 photo: column about 91 px across at about 2.0 mm/px (glove as scale)", "+-40 mm"),
    "col_h": Dim(170.0, "S2 photo: about 75 px of column show between the plate and the wrapped head, and the wrap hides "
                        "its top", "+-40 mm"),
    "plate": Dim(450.0, "S2 photo: the plate's right-hand edge, the least foreshortened, is about 2.3 column diameters "
                        "long, about 2.4 allowing for its angle", "+-80 mm"),
    "plate_t": Dim(30.0, "S2 photo: the plate's side face is about 10-15 px tall at the near corner", "+-10 mm"),
    "hole_d": Dim(50.0, "S2 photo: the corner holes are about a quarter of the column's width across (long axis of the "
                        "right-hand hole's ellipse); fits anchor bolts of about M42 (est.)", "+-15 mm"),
    "hole_in": Dim(60.0, "S2 photo: hole centers a little more than a hole diameter in from both edges", "+-20 mm"),
    "head_d": Dim(280.0, "S2 photo: the white wrap over the head is about 1.5 column diameters across; the head inside "
                         "it is assumed to fill it", "+-50 mm"),
    "head_h": Dim(70.0, "est.: mushroom head of a small quay bollard, about 0.4 of the column diameter thick; the wrap "
                        "is about 25-35 px thick at its front edge", "+-25 mm"),
    "head_r": Dim(20.0, "est.: rounded head edge, so mooring lines are not cut", "+-10 mm"),
    "dome": Dim(10.0, "est.: shallow crown on the head (sheds water)", "+-10 mm"),
    "foot_r": Dim(15.0, "S2 photo: a fillet ring at the column foot, about 6-8 px tall", "+-5 mm"),
    "neck_r": Dim(12.0, "est.: radius under the head, where the line bears", "+-6 mm"),
    "wall": Dim(20.0, "est.: hollow column, as cast bollards are (filled with concrete on site) and as WAAM builds "
                      "walls; not visible", "+-10 mm"),
}
v = lambda k: float(d[k].value)
Rc, Hc, Rh, hh, re_, rf, rn = v("col_d") / 2, v("col_h"), v("head_d") / 2, v("head_h"), v("head_r"), v("foot_r"), v("neck_r")
ri = Rc - v("wall")
z_cav = Hc + 10.0  # cavity top, inside the head
c45 = 0.70710678
prof = (
    cq.Workplane("XZ")
    .moveTo(ri, 0)
    .lineTo(Rc + rf, 0)
    .threePointArc((Rc + rf - rf * c45, rf - rf * c45), (Rc, rf))          # concave fillet at the foot
    .lineTo(Rc, Hc - rn)
    .threePointArc((Rc + rn - rn * c45, Hc - rn + rn * c45), (Rc + rn, Hc))  # concave radius under the head
    .lineTo(Rh - re_, Hc)
    .threePointArc((Rh - re_ + re_ * c45, Hc + re_ - re_ * c45), (Rh, Hc + re_))  # rounded lower head edge
    .lineTo(Rh, Hc + hh - re_)
    .threePointArc((Rh - re_ + re_ * c45, Hc + hh - re_ + re_ * c45), (Rh - re_, Hc + hh))  # rounded upper edge
    .threePointArc(((Rh - re_) * 0.5, Hc + hh + 0.75 * v("dome")), (0, Hc + hh + v("dome")))  # crown
    .lineTo(0, z_cav)
    .lineTo(ri, z_cav)
    .close()
)
post = prof.revolve(360, (0, 0, 0), (0, 1, 0))
P, tp, e = v("plate"), v("plate_t"), v("hole_in")
plate = cq.Workplane("XY").box(P, P, tp).translate((0, 0, -tp / 2))
plate = plate.faces(">Z").workplane().pushPoints(
    [(sx * (P / 2 - e), sy * (P / 2 - e)) for sx in (-1, 1) for sy in (-1, 1)]).hole(v("hole_d"))
plate = plate.cut(cq.Workplane("XY").circle(ri).extrude(tp + 2).translate((0, 0, -tp - 1)))  # opening into the column
body = plate.union(post)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="port-of-rotterdam-ramlab-waam-steel-mooring-bollards", sources=S, dims=d,
    name="Mooring bollard, WAAM steel, Port of Rotterdam (RAMLAB, first six installed July 2021)",
    catalog_id="port-of-rotterdam-ramlab-waam-steel-mooring-bollards",
    material="Low-carbon steel",
    process="Wire arc additive manufacturing (WAAM): robotic welding of layers deposited on top of each other (S1)",
    grade="D",
    grade_reason="the press photo (S2) shows the base plate, its four corner holes and the column at an oblique angle, "
                 "with gloved hands as the only scale (no stated dimension), and the head is hidden under a protective "
                 "wrap; so the size and the head are estimates for a small quay bollard, and only the proportions come "
                 "from the photo.",
    plausible=["a mushroom head 280 mm across and 70 mm thick (hidden under the wrap in S2)",
               "a hollow column with a 20 mm wall, open through the plate for concrete fill (not visible)",
               "low-carbon steel (S1 says only 'steel'; WAAM steel wire of the ER70S-6 class is typical, est.)"],
    pins_down=["a square base plate with four corner bolt holes, a round column with a fillet at its foot, and a head "
               "wider than the column (S2 photo)", "WAAM steel, installed on a working quay, tested against cast steel "
               "(S1)"],
    still_guessed=["absolute size (from the glove width)", "head shape", "whether the plate is printed or a cut plate the "
                   "column is printed onto", "the wall and the inside", "steel grade and load rating"],
    min_wall=20.0, min_hole=50.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.1, 0.75),
    role="A quay bollard: the steel post on the quay edge that vessels' mooring lines are made fast to. It carries the "
         "line pull, sideways and upward, into the quay through its base plate and anchor bolts. These moor vessels "
         "for a marine contractor at the new Sleepboothaven quay (S1).",
    method="S2's photo was read in a 3x crop. The gloved hand on the head (about 95 mm across the knuckles, about 47 px) "
           "gives about 2.0 mm/px at the column, so the column is about 185 mm across; the plate, holes and column "
           "height are scaled from it as ratios. The camera looks down only about 18 degrees, so heights are nearly "
           "true. The head is hidden under a white protective wrap about 1.5 column diameters across, so it is modeled "
           "as the mushroom head of a typical small quay bollard. The column is hollow and open through the plate, as "
           "a cast bollard's is for concrete fill (est.).",
    section_suggestion="a vertical slab through the head, the column wall and the plate at about 0.25x (108 x 47 mm on "
                       "T3, 11 mm thick), to show the wall and the fillets",
    print_note="About 450 x 450 x 250 mm: far larger than FT-1's beds, and a WAAM part with a few-millimeter bead. FT-1 "
               "could only show a scaled section, or test the alloy (a mild steel or a weathering steel) on coupons.",
    notes="No dimension, mass, steel grade or load rating is published. The bollard shape is a copy of the cast one, to "
          "be redesigned for AM later (S1 notes). The sources disagree on the series size: twelve (S1, S2) or eleven "
          "(S3). Port equipment, in scope as ship-handling equipment. Photo credit: Port of Rotterdam Authority.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
