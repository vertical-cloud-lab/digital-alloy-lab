"""Mooring bollard printed in steel by wire arc additive manufacturing (WAAM) at RAMLAB for the Port of Rotterdam
Authority: the first six of a series of eleven or twelve were installed on the new Sleepboothaven quay at Heijplaat on
9 July 2021, after external tests judged them at least equal to cast steel ones. Grade C: the press photo shows the square base plate with four corner holes and a round column with the head under a
protective wrap; its scale (about 4.0 mm/px) is taken from three things in the picture that agree to about 15 %: the
yellow lifting sling (a 3 t flat sling is 90 mm wide), the length of the work glove on the right hand and the length of
a hard hat. The head is hidden under the wrap, so its shape is an estimate. The first design copies the cast bollard's
shape. Issue 574. Run with the CadQuery env: python build.py"""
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
           "first six of a series of twelve; scale from the yellow 90 mm sling, a work glove and a hard hat in the picture"),
    Source("S3", "Rotterdam port installs 3D printed bollards", "3DPrinting.com", "2021-07-12",
           "https://3dprinting.com/metal/rotterdam-port-installs-bollards/", "copyrighted, cited only",
           "the same project and photo; gives the series as eleven"),
]
# Photo readings (S2, 643 x 361 px, read in a 4x crop). Scale about 4.0 mm/px (+-20 %) at the column, from: the yellow
# flat lifting sling (20 px wide; EN 1492-1 colors yellow = 3 t, 90 mm wide, so 4.5 mm/px), the gray work glove on the
# right hand (about 57 px from wrist to fingertips, a glove about 230 mm long, so 4.0 mm/px) and the hard hat of the
# right worker (about 61 px long, a hard hat about 270 mm long, so 4.4 mm/px; foreshortened). The first run took the
# glove as 47 px across the knuckles at 95 mm (2.0 mm/px); the three references above disagree with that by a factor of 2.
# The camera looks down at about 18 degrees (the column's top and foot ellipses are about 0.31 as tall as they are
# wide), so vertical lengths are nearly true.
d = {
    "col_d": Dim(360.0, "S2 photo: column about 91 px across at about 4.0 mm/px (sling, glove and hard hat as scale)", "+-70 mm"),
    "col_h": Dim(300.0, "S2 photo: about 75 px of column show between the plate and the wrapped head at 4.0 mm/px; the wrap "
                        "hides its top", "+-60 mm"),
    "plate": Dim(850.0, "S2 photo: the plate's front edge is about 213 px (2.4 column diameters), 4.0 mm/px", "+-150 mm"),
    "plate_t": Dim(40.0, "S2 photo: the plate's side face is about 10 px tall at the near corner, 4.0 mm/px", "+-12 mm"),
    "hole_d": Dim(120.0, "S2 photo: the right-hand corner hole's long axis is about 30 px at 4.0 mm/px (a third of the "
                         "column's width); a very large hole, so it may be a sleeve or pocket rather than a bolt hole", "+-30 mm"),
    "hole_in": Dim(140.0, "S2 photo: hole centers a little more than a hole diameter in from both edges", "+-35 mm"),
    "head_d": Dim(540.0, "S2 photo: the white wrap over the head is about 1.5 column diameters across (about 142 px); "
                         "the head inside it is assumed to fill it", "+-90 mm"),
    "head_h": Dim(100.0, "est.: mushroom head of a quay bollard; the wrap is about 30 px (120 mm) thick at its front edge "
                         "and includes padding", "+-35 mm"),
    "head_r": Dim(30.0, "est.: rounded head edge, so mooring lines are not cut", "+-12 mm"),
    "dome": Dim(15.0, "est.: shallow crown on the head (sheds water)", "+-12 mm"),
    "foot_r": Dim(28.0, "S2 photo: a fillet ring at the column foot, about 7 px tall at 4.0 mm/px", "+-10 mm"),
    "neck_r": Dim(20.0, "est.: radius under the head, where the line bears", "+-8 mm"),
    "wall": Dim(30.0, "est.: hollow column, as cast bollards are (filled with concrete on site) and as WAAM builds "
                      "walls; not visible", "+-12 mm"),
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
    grade="C",
    grade_reason="the column, plate, holes and foot fillet are scaled from the press photo (S2) at about 4.0 mm/px, a scale "
                 "taken from the 90 mm yellow lifting sling, a work glove and a hard hat that agree to about 15 % (+-20 % "
                 "overall); the head is hidden under a protective wrap, so its shape and thickness, and the wall, are estimates.",
    plausible=["a mushroom head about 540 mm across and 100 mm thick (hidden under the wrap in S2)",
               "a hollow column with a 30 mm wall, open through the plate for concrete fill (not visible)",
               "low-carbon steel (S1 says only 'steel'; WAAM steel wire of the ER70S-6 class is typical, est.)"],
    pins_down=["a square base plate with four corner bolt holes, a round column with a fillet at its foot, and a head "
               "wider than the column (S2 photo)", "WAAM steel, installed on a working quay, tested against cast steel "
               "(S1)"],
    still_guessed=["absolute size to +-20 % (sling, glove and hard hat as scale)", "head shape", "whether the plate is printed or a cut plate the "
                   "column is printed onto", "the wall and the inside", "steel grade and load rating"],
    min_wall=30.0, min_hole=120.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.1, 0.75),
    role="A quay bollard: the steel post on the quay edge that vessels' mooring lines are made fast to. It carries the "
         "line pull, sideways and upward, into the quay through its base plate and anchor bolts. These moor vessels "
         "for a marine contractor at the new Sleepboothaven quay (S1).",
    method="S2's photo was read in a 4x crop. Scale: the yellow flat sling (20 px, a 3 t sling is 90 mm: 4.5 mm/px), the gray work "
           "glove on the right hand (57 px, about 230 mm long: 4.0 mm/px) and the right worker's hard hat (61 px, about 270 mm: "
           "4.4 mm/px) give about 4.0 mm/px at the column, so the column is about 360 mm across; the plate (2.4 column "
           "diameters, about 850 mm), the holes (about 120 mm) and the column height (about 300 mm) are scaled from it. An earlier "
           "version read the glove as 47 px across at 95 mm (2.0 mm/px), which the sling and hard hat contradict. The camera "
           "looks down only about 18 degrees, so heights are nearly true. The head is hidden under a white protective wrap about "
           "1.5 column diameters across, so it is modeled as the mushroom head of a typical quay bollard. The column is hollow "
           "and open through the plate, as a cast bollard's is for concrete fill (est.).",
    section_suggestion="a vertical slab through the head, the column wall and the plate at about 0.12x (108 x 47 mm on "
                       "T3, 11 mm thick), to show the wall and the fillets",
    print_note="About 850 x 850 x 400 mm: far larger than FT-1's beds, and a WAAM part with a few-millimeter bead. FT-1 "
               "could only show a scaled section, or test the alloy (a mild steel or a weathering steel) on coupons.",
    notes="No dimension, mass, steel grade or load rating is published. The bollard shape is a copy of the cast one, to "
          "be redesigned for AM later (S1 notes). The sources disagree on the series size: twelve (S1, S2) or eleven "
          "(S3). Port equipment, in scope as ship-handling equipment. Photo credit: Port of Rotterdam Authority.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
