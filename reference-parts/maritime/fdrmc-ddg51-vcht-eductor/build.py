"""Eductor (jet pump) for the vacuum collection, holding and transfer (VCHT) sewage system of USS Arleigh Burke (DDG 51),
stainless steel laser-wire DED by a contractor for FDRMC, 2025. Grade C: the outline (base flange, neck, spherical
suction chamber, long diffuser, lip) is scaled from the Navy's photo of the part being printed, with the base flange
taken as an NPS 3 Class 150 flange; the bore is that of an eductor of this size. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import ASME_B16_5_CL150  # noqa: E402

S = [
    Source("S1", "Low-Risk AM Process Improving Readiness Generation", "NAVSEA via navy.mil", "2025-06-12",
           "https://www.navy.mil/Press-Office/News-Stories/display-news/Article/4215492/low-risk-am-process-improving-readiness-generation/",
           "US-gov public domain",
           "two eductors for DDG 51's VCHT system, stainless-steel wire, scanned, printed, machined and welded; cast bronze "
           "originals take almost a year; photo 250512-N-EV669-1000 (the eductor being printed upright by a robot-held "
           "laser-wire head, 1012 x 1491 px) used for the outline"),
]
# Scale (S1 photo, downscaled to 611 x 900 px): the base flange is about 104 px across; taken as an ASME B16.5 Class
# 150 NPS 3 flange (190.5 mm OD), so 1.83 mm/px; its edge (about 13 px, 24 mm) agrees with that flange's 23.9 mm.
# The photo is near side-on; +-15 % on scaled lengths. The top lip is where the laser is working, so the finished
# part may be a little longer than drawn.
FL = ASME_B16_5_CL150[3.0]
MMPX = FL[0] / 104
d = {
    "flange": Dim(FL[0], "standard: ASME B16.5 Class 150 NPS 3 (OD 190.5, 23.9 thick, 8 x 19.1 on 152.4); S1 photo base flange 104 px", "assumed"),
    "neck_od": Dim(56.0, "S1 photo: neck about 30 px across", "+-10 mm"),
    "sphere_d": Dim(140.0, "S1 photo: suction chamber 75-80 px across", "+-20 mm"),
    "sphere_z": Dim(201.0, "S1 photo: chamber center about 110 px above the plate", "+-25 mm"),
    "tube_od0": Dim(73.0, "S1 photo: diffuser about 40 px across just above the chamber", "+-12 mm"),
    "tube_od1": Dim(84.0, "S1 photo: about 46 px across below the lip", "+-12 mm"),
    "lip_od": Dim(135.0, "S1 photo: top lip about 74 px across", "+-20 mm"),
    "lip_t": Dim(27.0, "S1 photo: about 15 px", "+-8 mm"),
    "height": Dim(662.0, "S1 photo: 362 px from the plate to the top of the lip (still being printed)", "+-90 mm"),
    "motive_bore": Dim(40.0, "est.: bore of the motive inlet, nozzle insert not drawn", "+-10 mm"),
    "throat_d": Dim(40.0, "est.: mixing throat at the bottom of the diffuser", "+-10 mm"),
    "diffuser_exit": Dim(68.0, "est.: about a 3 in discharge bore", "+-10 mm"),
    "wall": Dim(8.0, "est.: laser-wire DED wall after machining", "+-3 mm"),
}
v = lambda k: float(d[k].value)
t_fl, H = FL[1], v("height")
zc, Rs = v("sphere_z"), v("sphere_d") / 2
z_tube0 = zc + Rs * 0.8
z_lip = H - v("lip_t")
body = cq.Workplane("XY").circle(FL[0] / 2).extrude(t_fl)
body = body.union(cq.Workplane("XY").workplane(offset=t_fl - 1).circle(v("neck_od") / 2).extrude(zc - t_fl + 1))
body = body.union(cq.Workplane("XY").sphere(Rs).translate((0, 0, zc)))
tube = (cq.Workplane("XY").workplane(offset=zc).circle(v("tube_od0") / 2)
        .workplane(offset=z_lip - zc + 1).circle(v("tube_od1") / 2).loft())
body = body.union(tube).union(cq.Workplane("XY").workplane(offset=z_lip).circle(v("lip_od") / 2).extrude(v("lip_t")))
# inside: motive bore up the neck, the chamber, the throat and a straight-walled conical diffuser to the lip
inner = cq.Workplane("XY").workplane(offset=-1).circle(v("motive_bore") / 2).extrude(zc + 1)
inner = inner.union(cq.Workplane("XY").sphere(Rs - v("wall")).translate((0, 0, zc)))
inner = inner.union(cq.Workplane("XY").workplane(offset=zc).circle(v("throat_d") / 2)
                    .workplane(offset=H - zc + 1).circle(v("diffuser_exit") / 2).loft())
body = body.cut(inner)
import math  # noqa: E402
pts = [(FL[2] / 2 * math.cos(2 * math.pi * (i + 0.5) / FL[3]), FL[2] / 2 * math.sin(2 * math.pi * (i + 0.5) / FL[3])) for i in range(FL[3])]
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(FL[4] / 2).extrude(t_fl + 2))
# laid along +X for the render (the part was printed upright, base flange down)
SHAPE = cq.Workplane("XY").add(body.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90))

part = Part(
    slug="fdrmc-ddg51-vcht-eductor", sources=S, dims=d,
    name="VCHT sewage-system eductor (jet pump), USS Arleigh Burke (DDG 51): stainless steel laser-wire DED for FDRMC",
    catalog_id="fdrmc-ddg51-vcht-eductor",
    material="316L",
    process="Laser-wire DED (robot-held coaxial head), machined, welded in",
    grade="C",
    grade_reason="outline scaled from the Navy's photo of the part being printed (S1), with the base flange taken as an NPS 3 "
                 "Class 150 flange (its edge thickness agrees); the internal bore and walls are those of an eductor this size.",
    plausible=["motive bore, 8 mm chamber wall, 40 mm throat and a conical diffuser to a 68 mm exit",
               "NPS 3 Class 150 bolt pattern on the base flange", "316L (S1: corrosion-resistant stainless-steel wire)"],
    pins_down=["base flange, short neck, spherical suction chamber, long slightly tapered diffuser and a top lip, printed "
               "upright (S1 photo)", "two made in stainless wire to replace leaking cast-bronze eductors, scanned, printed, "
               "machined, welded and installed in about two months (S1)"],
    still_guessed=["absolute size (+-15 %; the scale is an assumed flange size)", "the suction branch (not visible in the photo; "
                   "it may be on the far side or welded on afterwards) and the motive nozzle insert", "final length above the lip"],
    min_wall=8.0, min_hole=19.1,
    section_axis="y", section_at=0.0, view=(0.4, -1.0, 0.5),
    images=[("ref-printing.jpg", "S1", "US-gov public domain (US Navy photo 250512-N-EV669-1000, cropped)",
             "the eductor being printed upright by a robot-held laser-wire head")],
    role="Jet pump that makes the vacuum for the vacuum collection, holding and transfer (sewage) system of an Arleigh "
         "Burke-class destroyer; the 37th AM part installed under the Navy's low-risk AM process (S1).",
    method="Scaled from the Navy's photo (S1), downscaled to 611 x 900 px: the base flange is about 104 px across, taken as an "
           "NPS 3 Class 150 flange (190.5 mm), so 1.83 mm/px; its 13 px edge (24 mm) matches the standard's 23.9 mm. The neck "
           "is about 30 px across, the suction chamber 75-80 px with its center 110 px above the plate, the diffuser 40 px "
           "across at the bottom and 46 px at the top, and the lip 74 px across and 15 px thick, 362 px above the plate. The "
           "body is a solid of revolution; inside are a motive bore, the chamber, a 40 mm throat and a conical diffuser.",
    section_suggestion="an 11 mm slab through the axis of the chamber and throat, trimmed to 108 x 47 mm, fits T3 at full size; the whole eductor is 0.06x",
    print_note="About 190 x 190 x 662 mm: far beyond FT-1. Print the whole body at about 0.06x on D40, or a full-size "
               "108 x 47 x 11 mm slab through the chamber wall and throat, which tests the stainless walls that replaced "
               "leaking cast bronze.",
    notes="The photo shows the part mid-build, so the lip may not be the finished end. Only the printed body is drawn.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
