"""Steering wheel removal device for the Marine Corps' MTVR and LVSR trucks: the puller plate, metal printed in
batches of 36 by an industry partner for 1st Supply Battalion and Marine Corps Systems Command (2021).
Reconstruction for issue 575 from the DVIDS photos of the green (unsintered) parts being decaked and stacked for
sintering, scaled from the gloved hands in the frame and shrunk by a typical binder-jet sintering shrinkage.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Marines create innovative vehicle maintenance tool using additive manufacturing",
           "US Marine Corps (Marine Corps Systems Command, via DVIDS)", "2021-06-15",
           "https://www.dvidshub.net/news/398995/marines-create-innovative-vehicle-maintenance-tool-using-additive-manufacturing",
           "US-gov public domain",
           "the story (the issued 10-way slide hammer often broke the wheel, 25-day lead time; polymer prototypes, then "
           "metal; 'yields 36 devices per batch' in about a day; green-bin approval under MCO 4700.4) and its photo "
           "'Poppin' steering wheels off like butter' (the MTVR column with the wheel off: splined shaft and shroud)"),
    Source("S2", "Marine logistics team 3D prints a device that stops steering wheels from breaking during maintenance "
           "operations", "The Fabricator (Additive Report)", "2021",
           "https://www.thefabricator.com/additivereport/news/additive/marine-logistics-team-3d-prints-a-device-that-stops-steering-wheels-from-breaking-during-maintenance-operations",
           "copyrighted, cited only", "second account, read from its Internet Archive copy: a reprint of the Marine "
           "Corps news release (S1)"),
    Source("S3", "Marines create innovative vehicle maintenance tool using additive manufacturing [Image 2 of 2] "
           "(DVIDS photo 6693659)", "US Marine Corps (courtesy photo, via DVIDS)", "2021-05-26",
           "https://www.dvidshub.net/image/6693659", "US-gov public domain",
           "caption: Marines 'stacking the green parts to prepare the items debinding and sintering at an additive "
           "manufacturing industry partner in Petaluma, California ... The end result is the final polymer-free metal "
           "steering wheel removal tool'; the photo shows four green puller plates under gloved hands (a disc with a "
           "raised hub, two tubular bosses and a center hole), plus flat bars with a hole at one end and tubes with an "
           "external thread at one end in a tray; the shape and proportions are read from it"),
    Source("S4", "Marines create innovative vehicle maintenance tool using additive manufacturing [Image 1 of 2] "
           "(DVIDS photo 6693658)", "US Marine Corps (courtesy photo, via DVIDS)", "2021-05-26",
           "https://www.dvidshub.net/image/6693658", "US-gov public domain",
           "caption: a Marine 'decaking the green parts from the build unit' before debinding and sintering (so the "
           "process is metal binder jetting); the plate's flat underside shows three through holes in a row"),
    Source("S5", "3D Printing Steers Marines toward Innovation", "ASME", "2021-08-24",
           "https://www.asme.org/Topics-Resources/Content/3D-Printing-Steers-Marines-toward-Innovation",
           "copyrighted, cited only",
           "the alloy and the printer: 'the final tool, printed using 17-4 stainless steel, popped off a steering wheel "
           "on the first try'; an HP Metal Jet at a manufacturing partner; batches of 36 a day, about $65 a tool"),
]
d = {
    "green_d": Dim(100.0, "S3 photo: the green plate spans about 5.4 gloved finger widths (a gloved adult finger is "
                          "about 18-19 mm across), about 100 mm", "+-20 %",
                   note="the green part, before sintering; not modeled directly"),
    "shrink": Dim(0.86, "est.: sintered size over green size for metal binder jetting (typical linear shrinkage "
                        "about 14-18 %)", "+-0.04", unit="ratio"),
    "plate_d": Dim(86.0, "green_d x shrink: the sintered plate about 86 mm across (3.4 in)", "+-22 %"),
    "flange_t": Dim(7.0, "S3, the flange rim reads about 0.08 of the plate diameter once its 45 deg foreshortening "
                         "is corrected", "+-30 %"),
    "hub_d": Dim(62.0, "S3, a raised concentric hub about 0.72 of the plate diameter", "+-15 %"),
    "hub_h": Dim(5.0, "S3, the hub step reads a little lower than the flange rim", "+-40 %"),
    "boss_pitch": Dim(41.0, "S3, the two tubular bosses sit about 0.48 of the plate diameter apart, on either side of "
                            "the center hole", "+-15 %"),
    "boss_od": Dim(17.0, "S3, boss outside diameter about 0.2 of the plate diameter", "+-20 %"),
    "boss_h": Dim(10.0, "S3, the bosses stand about 0.6 of their diameter above the hub", "+-30 %"),
    "bolt_hole": Dim(9.0, "S3, boss bore about 0.105 of the plate diameter: clearance for 5/16 in or M8 bolts into the "
                          "wheel hub (est.)", "+-20 %"),
    "center_hole": Dim(8.0, "S3/S4, the center hole reads a little smaller than the boss bores", "+-25 %"),
}
v = lambda k: float(d[k].value)
D, t, Dh, hh = v("plate_d"), v("flange_t"), v("hub_d"), v("hub_h")
p, bo, bh = v("boss_pitch"), v("boss_od"), v("boss_h")

body = cq.Workplane("XY").circle(D / 2).extrude(t)
body = body.union(cq.Workplane("XY").workplane(offset=t).circle(Dh / 2).extrude(hh))
for sx in (-1, 1):
    body = body.union(cq.Workplane("XY").workplane(offset=t + hh).center(sx * p / 2, 0).circle(bo / 2).extrude(bh))
H = t + hh + bh
for x, dia in ((-p / 2, v("bolt_hole")), (p / 2, v("bolt_hole")), (0.0, v("center_hole"))):
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, 0).circle(dia / 2).extrude(H + 2))
try:
    body = body.faces(">Z").edges().chamfer(0.8)
except Exception:
    pass

part = Part(
    slug="usmc-mtvr-lvsr-steering-wheel-removal-tool-metal-am",
    name="MTVR/LVSR steering wheel removal device (puller plate), metal binder-jet printed for the Marine Corps",
    catalog_id="usmc-mtvr-lvsr-steering-wheel-removal-tool-metal-am", material="17-4PH",
    process="Metal binder jetting on an HP Metal Jet (green part, debind, sinter) at an industry partner (S5)",
    grade="C",
    grade_reason="shape read from DVIDS's photo of four green puller plates under gloved hands (S3), scaled from the "
                 "glove fingers (+-20 %) and shrunk by an assumed 14 % binder-jet sintering shrinkage. The kit's other "
                 "printed pieces seen in the photo (flat bars, threaded tubes, a small collar) are not modeled. The "
                 "alloy is 17-4 stainless steel (S5).",
    sources=S, dims=d,
    plausible=["plain (untapped) bores; the forcing screw or bolts may thread into the plate after sintering",
               "the edge chamfers", "a concentric hub (S3's view is oblique, about 45 deg)"],
    pins_down=["a round puller plate with a raised hub, two tubular bolt bosses and a center hole between them (S3, "
               "S4)", "metal binder jetting: green parts decaked from the build unit, debound and sintered at an "
               "industry partner in Petaluma, California, May 2021 (S3, S4)", "36 devices per batch, about a day per "
               "batch (S1)", "17-4 stainless steel on an HP Metal Jet, about $65 a tool (S5)"],
    still_guessed=["absolute size (glove scale and an assumed shrinkage)", "the bolt size and pitch, which must match "
                   "the wheel hub's threaded holes", "how the threaded tube and flat bars complete the "
                   "puller"],
    min_wall=(v("boss_od") - v("bolt_hole")) / 2, min_hole=v("center_hole"), section_axis="y", view=(1.0, -1.3, 1.0),
    role="Maintenance tool for the steering wheel of the Marine Corps' MTVR and LVSR trucks: mechanics take the wheel "
         "off to reach the column wiring when chasing lighting faults, and the issued 10-way slide hammer often "
         "cracked the column or warped the wheel (25-day lead time for a new wheel). A motor transport chief's "
         "puller, refined in polymer with 1st Supply Battalion and approved as an enterprise-wide green-bin part, is "
         "printed in metal 36 at a time (S1).",
    method="""
1. S3 (DVIDS photo 6693659) shows four green puller plates on a sintering setter under gloved hands: a flat disc,
   a raised concentric hub, two tubular bosses about half the plate diameter apart and a smaller center hole.
   S4 (photo 6693658) shows the flat underside with the three through holes in a row and calls the parts green
   parts decaked from a build unit, so the process is metal binder jetting.
2. The green plate spans about 5.4 gloved finger widths, about 100 mm; with a typical 14 % linear sintering
   shrinkage the finished plate is about 86 mm across. Other features are ratios of the plate diameter.
3. The other pieces in the photo (flat bars with a hole at a rounded end, tubes threaded at one end, a small collar)
   are probably the rest of the puller kit; they are listed, not modeled.
""",
    section_suggestion="a 47 mm wide strip through both bosses, cut at 11 mm (flange and hub), full size on the T3 plate",
    print_note="""
At about 86 x 86 x 22 mm the plate does not fit FT-1 whole at full size (the T3 plate's usable width is 47 mm and
its build height 11 mm). Print a 47 mm wide strip through both boss bores and the center hole, cut at 11 mm, flat
on the T3 plate (it keeps the hole pitch, which is what fits the wheel), or the whole plate at about 0.5x. The
real part is binder-jetted and sintered; an LPBF copy tests the geometry, not the process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
