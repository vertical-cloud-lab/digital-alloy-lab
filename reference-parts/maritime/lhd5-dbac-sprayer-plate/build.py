"""Sprayer plate for a de-ballast air compressor (DBAC) of USS Bataan (LHD 5), stainless steel, printed aboard on the
ship's Phillips Additive Hybrid (Meltio laser wire DED on a Haas mill) and machined in the same setup, 2023. Grade C:
the outline (two horns, two round notches, a short center tongue) is read from the CAD model on the sailor's laptop
in APL's photo, and the size and the triangular boss with four holes from APL's photo of the replica held in two
hands. The oil passages are plausible. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "NAVSEA Improves Readiness of USS Bataan with New 3D Printing Capability", "NAVSEA via navy.mil", "2023-08-15",
           "https://www.navy.mil/Press-Office/News-Stories/display-news/Article/3494213/navsea-improves-readiness-of-uss-bataan-with-new-3d-printing-capability/",
           "US-gov public domain", "the part (DBAC sprayer plate), the hybrid printer, CAD made by measuring a working plate from another DBAC"),
    Source("S2", "Navy 3D Prints Critical Part With APL-Installed Manufacturing System", "Johns Hopkins APL", "2023-11-13",
           "https://www.jhuapl.edu/news/news-releases/231113-navy-3d-prints-critical-part-with-apl-installed-manufacturing-system",
           "copyrighted, cited only",
           "stainless steel; sprays lube and cooling oil on the helical gears and their bearings; drilled holes; photo "
           "20231113-Sprayer-Plate-Software (CAD model on screen, a printed plate in hand) for the outline; photo "
           "20231113-Sprayer-Plate-Team (replica held in two hands) for the size, the boss and its holes"),
    Source("S3", "Edison literature summary, part geometry details (part 14), citing Stavropoulos et al., J. Manuf. Mater. Process. 10 (2026) 428",
           "Edison Scientific literature agent (issue 574; edison/part-geometry-details/answer.md)", "2026-12",
           "https://doi.org/10.3390/jmmp10100428", "copyrighted, cited only",
           "Bataan's hybrid system prints 316L stainless wire; no dimensions of the plate are published"),
]
# Scale (S2 team photo, 1440 px wide; the part crop enlarged 3x): fingers holding the plate are 45-55 px wide, taken as
# 18 mm, so about 0.36 mm/px; the plate spans about 455 px, so about 155 mm wide (+-25 mm). Proportions of the outline
# from the CAD model on screen (S2 software photo): horn 55, notch 80, tongue 50, notch 75, horn 50 px across.
d = {
    "width": Dim(155.0, "S2 team photo: about 455 px at about 0.36 mm/px (finger widths as the scale)", "+-25 mm"),
    "height": Dim(75.0, "S2 photos: horns about 0.45-0.5 of the width long (CAD view and hand photo)", "+-15 mm"),
    "thick": Dim(12.0, "S2 team photo: plate edge about 33 px", "+-4 mm"),
    "horn_w": Dim(27.0, "S2 CAD view: horn about 55 of 310 px across", "+-6 mm"),
    "notch_r": Dim(19.5, "S2 CAD view: round notches about 78 of 310 px across", "+-5 mm"),
    "bar": Dim(25.0, "S2 photos: solid bar above the notches about a third of the height", "+-6 mm"),
    "tongue_short": Dim(15.0, "S2 CAD view: the center tongue stops short of the horn tips", "+-6 mm"),
    "chamfer": Dim(8.0, "S2 photos: outer corners of the horn tips cut at an angle", "+-4 mm"),
    "boss_base": Dim(58.0, "S2 team photo: triangular boss about 175 px across its top", "+-10 mm"),
    "boss_h": Dim(45.0, "S2 team photo: boss tapers to a blunt point down the tongue", "+-10 mm"),
    "boss_t": Dim(16.0, "S2 team photo: boss face about 50 px tall above the plate", "+-5 mm"),
    "bolt_hole": Dim(8.5, "est.: M8 clearance; S2 shows four holes in the boss, three counterbored", "+-2 mm"),
    "cbore_d": Dim(13.5, "est.: M8 socket-head counterbore", "+-2 mm"),
    "oil_in": Dim(8.0, "est.: oil supply hole at the center of the boss", "+-2 mm"),
    "gallery": Dim(5.0, "plausible: gallery drilled along the bar from one end and plugged (S2: 'several holes that we had to drill')", "+-2 mm"),
    "horn_drill": Dim(4.0, "plausible: passage drilled down each horn from its tip and plugged", "+-1.5 mm"),
    "jet": Dim(2.0, "plausible: spray jets aimed from the horns at the gear mesh", "+-1 mm"),
}
v = lambda k: float(d[k].value)
W, H, T = v("width"), v("height"), v("thick")
hw, r, bar = v("horn_w"), v("notch_r"), v("bar")
xn = W / 2 - hw - r  # notch centers at +-xn
yc = bar + r  # notch semicircle centers
plate = cq.Workplane("XY").center(0, H / 2).rect(W, H).extrude(T)
for sx in (-1, 1):
    slot = (cq.Workplane("XY").workplane(offset=-1).center(sx * xn, (yc + H + 1) / 2).rect(2 * r, H + 1 - yc).extrude(T + 2)
            .union(cq.Workplane("XY").workplane(offset=-1).center(sx * xn, yc).circle(r).extrude(T + 2)))
    plate = plate.cut(slot)
    c = v("chamfer")
    tri = (cq.Workplane("XY").workplane(offset=-1)
           .polyline([(sx * W / 2 + sx * 1, H - c - 1), (sx * W / 2 + sx * 1, H + 1), (sx * (W / 2 - c - 1), H + 1)]).close().extrude(T + 2))
    plate = plate.cut(tri)
tongue_end = H - v("tongue_short")
plate = plate.cut(cq.Workplane("XY").workplane(offset=-1).center(0, (tongue_end + H + 1) / 2).rect(2 * (xn - r) + 0.01, H + 1 - tongue_end).extrude(T + 2))
# triangular boss on the face, point down the tongue, corners cut
b, bh = v("boss_base") / 2, v("boss_h")
boss = (cq.Workplane("XY").workplane(offset=T)
        .polyline([(-b + 6, 0), (b - 6, 0), (b, 5), (5, bh), (-5, bh), (-b, 5)]).close().extrude(v("boss_t")))
body = plate.union(boss)
Ttot = T + v("boss_t")
bolts = [(-16.0, 9.0), (16.0, 9.0), (0.0, 32.0)]
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(bolts).circle(v("bolt_hole") / 2).extrude(Ttot + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=Ttot - 6).pushPoints(bolts).circle(v("cbore_d") / 2).extrude(7))
body = body.cut(cq.Workplane("XY").workplane(offset=T / 2).center(0, 19.0).circle(v("oil_in") / 2).extrude(Ttot))
# plausible oil passages: gallery along the bar at mid-thickness, down each horn and the tongue, jets at the notches
zg = T / 2
body = body.cut(cq.Workplane("YZ").workplane(offset=-W / 2 - 1).center(19.0, zg).circle(v("gallery") / 2).extrude(W + 2))
xh = W / 2 - hw / 2
for sx in (-1, 1):
    body = body.cut(cq.Workplane("XZ").workplane(offset=-H - 1).center(sx * xh, zg).circle(v("horn_drill") / 2).extrude(H - 19.0 + 1))
    for yj in (H - 22.0, H - 10.0):
        body = body.cut(cq.Workplane("YZ").workplane(offset=sx * (W / 2 - hw / 2) if sx < 0 else W / 2 - hw - 1)
                        .center(yj, zg).circle(v("jet") / 2).extrude(hw / 2 + 1))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="lhd5-dbac-sprayer-plate", sources=S, dims=d,
    name="Sprayer plate for a de-ballast air compressor, USS Bataan (LHD 5): stainless steel, laser wire DED and machined aboard",
    catalog_id="lhd5-dbac-sprayer-plate",
    material="316L",
    process="Laser wire DED (Meltio head on a Haas TM-1, Phillips Additive Hybrid), machined and drilled in the same machine",
    grade="C",
    grade_reason="outline from the CAD model on screen and size from the replica held in two hands, both in APL's photos (S2), "
                 "scaled from finger widths (+-15-20 %); the oil passages and jets are plausible, not evidenced.",
    plausible=["oil gallery along the bar, passages down the horns, 2 mm spray jets (S2 only says holes were drilled)",
               "M8 counterbored bolt holes and a central oil inlet in the boss", "316L (S2: stainless steel; S3: the printer runs 316L wire)"],
    pins_down=["a thick plate with two horns, two round notches and a short center tongue (CAD on screen, S2)",
               "a raised triangular boss at the center with four holes, three of them counterbored (S2 team photo)",
               "stainless steel, printed and machined aboard in under five days; sprays lube and cooling oil on helical gears (S1, S2)"],
    still_guessed=["absolute size (+-25 mm on the width)", "every internal passage and jet", "plate thickness"],
    min_wall=1.5, min_hole=2.0,
    section_axis="z", section_at=6.0, view=(0.5, -1.0, 1.2),
    role="Oil sprayer plate inside de-ballast air compressor No. 4 of an amphibious assault ship's ballast system; it sprays "
         "lube and cooling oil onto the helical gears and their bearings (S2).",
    method="APL's software photo (S2) shows the CAD model on the laptop: a plate with a horn at each end, two round notches "
           "and a center tongue that stops short of the horns; across the front edge the features read about 55, 80, 50, 75 "
           "and 50 px. APL's team photo (S2) shows the replica in two hands: the plate spans about 455 px (3x crop), and the "
           "fingers holding it are 45-55 px wide, taken as 18 mm, so 0.36 mm/px and about 155 mm across. A raised triangular "
           "boss, point down the tongue, carries four holes in a diamond (three counterbored). The horn tips have their outer "
           "corners cut. The oil passages are drawn as a sprayer of this kind would be drilled: a gallery along the bar fed "
           "from the boss's center hole, passages down the horns, and 2 mm jets toward the notches (the gear mesh).",
    section_suggestion="the whole plate is 155 x 75 x 28 mm; an 11 mm-thick slice through the plate (gallery and jets) of one horn and half the bar, about 75 x 45 mm, fits T3",
    print_note="155 x 75 x 28 mm: too wide and too tall for T3 at full size. The whole plate fits at about 0.39x on T3 "
               "(the 28 mm height limits it), or print a full-size 11 mm slice of one horn and half the bar (about 75 x 45 mm) with its 5 mm gallery and "
               "2 mm jets, which tests whether LPBF can replace the drilling the sailors found hard in stainless (S2).",
    notes="The sources name the plate and its job but publish no drawing; its mounting inside the DBAC is not described.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
