"""SLM A357 (Al-7Si-0.6Mg) solid target holder for an IBA Cyclone 18/18 cyclotron at Sir Charles Gairdner Hospital, Perth
(64Cu production; Chan, Cryer and Price, Instruments 3 (2019) 12, CC BY). Reconstruction for digital-alloy-lab issue 580.
The paper's section drawing (Fig. 1) is scaled at 10.6 px/mm from two stated sizes it shows: the 10 mm collimator bore
(108 px) and the 15 mm Au target foil (157 px). Fig. 4b, a photo with a 5 mm scale bar, shows the fin row at the end of
the water channel. Grade C.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PX = 10.6  # Fig. 1 px per mm (full-size figure image, 2565 x 1514 px)
S = [
    Source("S1", "Enhancement and Validation of a 3D-Printed Solid Target Holder at a Cyclotron Facility in Perth, Australia "
           "(Instruments 3 (2019) 12)", "Chan S, Cryer D, Price RI (Sir Charles Gairdner Hospital; University of Western "
           "Australia)", "2019-02", "https://doi.org/10.3390/instruments3010012", "CC BY 4.0",
           "read in full on the publisher's open page: the earlier holder was SLM-printed in A357 on a ReaLizer and annealed "
           "500 C / 4 h; Fig. 1 is a section of the A357 target assembly, with the 10 mm graphite collimator, the 15 mm Au "
           "target foil (sec. 2), the 8 mm ID water lines, two ceramic bearings and a lead ballast; Fig. 4b photographs the "
           "A357 holder's water cavity with a 5 mm scale bar; the O-ring grooves, the thermocouple hole and the target seat "
           "were machined after printing"),
]
d = {
    "scale": Dim(PX, "S1 Fig. 1 (scaled): the 10 mm collimator bore spans 108 px and the 15 mm Au foil 157 px (10.8 and "
                     "10.5 px/mm); their mean is used", "+-2 %", unit="px/mm"),
    "foil_d": Dim(15.0, "S1 sec. 2 (stated): Au foil 125 um thick, 15 mm across, with a 7 mm Ni layer", "exact"),
    "len_total": Dim(83.3, "S1 Fig. 1 (scaled): rear end to the front rim, 883 px", "+-2 %"),
    "shaft_d": Dim(27.0, "S1 Fig. 1 (scaled): rear shaft between the two ceramic bearings, 285 px (its top edge is drawn "
                         "1.1 mm nearer the axis than its bottom edge; modeled round)", "+-0.6 mm"),
    "shaft_len": Dim(45.6, "S1 Fig. 1 (scaled): rear end (x 567 px) to the flange (x 1050 px)", "+-1 mm"),
    "flange_d": Dim(53.0, "S1 Fig. 1 (scaled): flange 559 px tall", "+-1 mm"),
    "flange_t": Dim(2.1, "S1 Fig. 1 (scaled): flange 22 px thick", "+-0.3 mm"),
    "head_d": Dim(33.6, "S1 Fig. 1 (scaled): head between the shuttle's walls, 356 px", "+-0.7 mm"),
    "head_len": Dim(33.2, "S1 Fig. 1 (scaled): flange to the target seat, 352 px", "+-0.7 mm"),
    "pocket_d": Dim(16.6, "S1 Fig. 1 (scaled): rim bore around the foil, 176 px; holds the 15 mm foil and the Nb cover",
                    "+-0.4 mm"),
    "rim_h": Dim(2.45, "S1 Fig. 1 (scaled): front rim 26 px proud of the target seat", "+-0.3 mm"),
    "cav1_d": Dim(26.4, "S1 Fig. 1 (scaled): rear step of the coaxial cavity in the head, 280 px", "+-0.6 mm"),
    "cav1_len": Dim(8.4, "S1 Fig. 1 (scaled): 89 px", "+-0.3 mm"),
    "cav2_d": Dim(16.0, "S1 Fig. 1 (scaled): front step of the coaxial cavity, 170 px", "+-0.4 mm"),
    "cav2_len": Dim(17.6, "S1 Fig. 1 (scaled): 187 px; it stops 7.0 mm behind the target seat", "+-0.4 mm"),
    "ch_d": Dim(11.5, "S1 Fig. 1 (scaled): the 45 deg water channel's walls are 172 px apart along the axis (11.5 mm "
                      "square to it); Fig. 4b's round view down the channel reads about 12.6 mm on its 5 mm scale bar",
                "+-0.8 mm"),
    "ch_angle": Dim(45.0, "S1 Fig. 1 (scaled): both channel walls run at 43-46 deg to the beam axis, matching the 45 deg "
                          "water fittings", "+-2 deg", unit="deg"),
    "ch_end_r": Dim(10.0, "S1 Fig. 1 (scaled): each channel ends on a flat 106 px from the axis, just outside the target "
                          "pocket, and its front wall reaches the target seat plane", "+-0.3 mm"),
    "ch_axis_x": Dim(-8.58, "S1 Fig. 1 (scaled): where the channel axis meets the 10 mm flat, measured from the target seat",
                     "+-0.5 mm"),
    "groove_w": Dim(2.6, "S1 Fig. 1 (scaled): two O-ring grooves on the head, 25-30 px wide, one each side of the water "
                         "port (S1: O-ring grooves machined after printing)", "+-0.3 mm"),
    "groove_dp": Dim(1.65, "S1 Fig. 1 (scaled): 17.5 px deep", "+-0.2 mm"),
    "tc_d": Dim(1.6, "S1 sec. 2 (stated): type-K thermocouple 1.5 mm across, on the axis, touching the target; bore drawn "
                     "about 17 px inside its outlines", "+-0.2 mm"),
    "tc_sleeve_d": Dim(6.4, "S1 Fig. 1 (scaled): thermocouple sleeve bore at the rear, 68 px", "+-0.3 mm"),
    "tc_sleeve_len": Dim(28.2, "S1 Fig. 1 (scaled): 299 px from the rear end", "+-0.5 mm"),
    "ballast_len": Dim(13.1, "S1 Fig. 1 (scaled): flat pocket for the lead ballast under the shaft, 139 px long", "+-0.5 mm"),
    "ballast_dp": Dim(3.1, "S1 Fig. 1 (scaled): pocket floor 33 px above the shaft's underside", "+-0.4 mm"),
    "fin_n": Dim(11, "S1 Fig. 4b (counted): a row of 11 thin fins seen at the end of the A357 holder's water channel",
                 "+-1", unit="-"),
    "fin_t": Dim(0.3, "S1 Fig. 4b (scaled on its 5 mm bar): fins about 0.3 mm thick", "+-0.1 mm"),
    "fin_pitch": Dim(0.85, "S1 Fig. 4b (scaled on its 5 mm bar): about 0.85 mm apart", "+-0.1 mm"),
    "fin_slot": Dim("3.0 deep, 1.5 behind the seat", "guessed: the fins are placed in a slot behind the target that joins "
                                                      "the two channel ends, so water crosses the back of the target; the "
                                                      "section plane cuts the middle fin, which is why Fig. 1 shows that "
                                                      "region solid; 3 mm deep so every passage meets both channels",
                     "placement guessed"),
}
v = lambda k: float(d[k].value)

# Beam axis along +X; target seat at x = 0; rear end at x = -(shaft + flange + head).
x_head0 = -v("head_len")
x_fl0 = x_head0 - v("flange_t")
x_rear = x_fl0 - v("shaft_len")
R_head, R_sh, R_fl = v("head_d") / 2, v("shaft_d") / 2, v("flange_d") / 2


def cyl_x(r, x0, x1):
    return cq.Workplane("YZ", origin=(x0, 0, 0)).circle(r).extrude(x1 - x0)


shaft = cyl_x(R_sh, x_rear, x_fl0 + 0.01).edges("<X").fillet(1.5)
flange = cyl_x(R_fl, x_fl0, x_head0 + 0.01).edges("<X or >X").chamfer(0.4)
head = cyl_x(R_head, x_head0, v("rim_h")).faces(">X").edges().chamfer(0.4)
body = shaft.union(flange).union(head)

# front pocket (target seat at x = 0) and the coaxial stepped cavity in the head
body = body.cut(cyl_x(v("pocket_d") / 2, 0.0, v("rim_h") + 1))
# (the cavity starts at the flange face, so the 2.1 mm flange is its rear wall)
c1 = x_head0 + v("cav1_len")
body = body.cut(cyl_x(v("cav1_d") / 2, x_head0, c1))
body = body.cut(cyl_x(v("cav2_d") / 2, c1 - 0.01, c1 + v("cav2_len")))
# O-ring grooves on the head, one each side of the water ports
gw, gd = v("groove_w"), v("groove_dp")
for gx in (x_head0 + 2.6 + gw / 2, -1.5):
    ring = cyl_x(R_head + 1, gx - gw / 2, gx + gw / 2).cut(cyl_x(R_head - gd, gx - gw / 2 - 1, gx + gw / 2 + 1))
    body = body.cut(ring)

# two 45 deg water channels (top +Y and bottom -Y), each ending on a flat 10 mm from the axis
rc, a = v("ch_d") / 2, math.radians(v("ch_angle"))
L = 40.0
chans = []
for sgn in (1, -1):
    # axis through (x = ch_axis_x, y = sgn*10) heading out and back: direction (-cos a, sgn*sin a, 0)
    p0 = cq.Vector(v("ch_axis_x"), sgn * v("ch_end_r"), 0)
    dirn = cq.Vector(-math.cos(a), sgn * math.sin(a), 0)
    start = p0 - dirn * 12.0
    c = cq.Solid.makeCylinder(rc, L, start, dirn)
    keep = cq.Solid.makeBox(60, 30, 30, cq.Vector(-50, (v("ch_end_r") if sgn > 0 else -v("ch_end_r") - 30), -15))
    chans.append(c.intersect(keep))
for c in chans:
    body = body.cut(cq.Workplane("XY").add(c))

# fin slot behind the target joining the two channel ends; 11 fins (plates in the XY plane) split it into 12 passages
n, ft, fp = int(v("fin_n")), v("fin_t"), v("fin_pitch")
gap = fp - ft
wz = n * ft + (n + 1) * gap
sx0, sx1 = -4.5, -1.5
slot = cq.Workplane("XY").box(sx1 - sx0, 2 * v("ch_end_r") + 1.0, wz, centered=(False, True, True)).translate((sx0, 0, 0))
fins = []
for i in range(n):
    z = -wz / 2 + gap + ft / 2 + i * fp
    fins.append(cq.Workplane("XY").box(sx1 - sx0 + 0.2, 2 * v("ch_end_r") + 1.4, ft, centered=(False, True, True))
                .translate((sx0 - 0.1, 0, z)).val())
slot = slot.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(fins)))
body = body.cut(slot)

# thermocouple: sleeve bore from the rear, then the 1.6 mm bore along the axis to the target seat
body = body.cut(cyl_x(v("tc_sleeve_d") / 2, x_rear - 1, x_rear + v("tc_sleeve_len")))
body = body.cut(cyl_x(v("tc_d") / 2, x_rear + v("tc_sleeve_len") - 0.5, 0.5))
# lead-ballast pocket under the shaft (-Y), 13.1 mm long, floor 3.1 mm above the underside, with a 2.6 mm pin hole
bx0 = x_rear + (694 - 567) / PX
pocket = cq.Workplane("XY").box(v("ballast_len"), 8.0, 40.0, centered=(False, False, True)) \
    .translate((bx0, -R_sh + v("ballast_dp") - 8.0, 0))
body = body.cut(pocket)
pin = cq.Workplane("XZ", origin=(0, -R_sh + v("ballast_dp") - 0.1, 0)).center(bx0 + v("ballast_len") / 2, 0) \
    .circle(1.3).extrude(-5.4)  # opens from the pocket floor, 5.3 mm up
body = body.cut(pin)

solid = body.val()
assert solid.isValid(), "invalid solid"
assert len(body.solids().vals()) == 1, len(body.solids().vals())
shape = body

part = Part(
    slug="scgh-perth-a357-slm-cyclotron-solid-target-holder",
    name="SLM A357 aluminum solid target holder for an IBA Cyclone 18/18 cyclotron (Sir Charles Gairdner Hospital, Perth; "
         "64Cu production)",
    catalog_id="scgh-perth-a357-slm-cyclotron-solid-target-holder", material="A357 cast aluminum alloy (Al-7Si-0.6Mg)",
    process="SLM on a ReaLizer, annealed 500 C for 4 h and furnace cooled; O-ring grooves, thermocouple hole and target "
            "seat machined", grade="C",
    grade_reason="Every size is scaled from S1's section drawing (Fig. 1), set at 10.6 px/mm by two sizes S1 states and the "
                 "drawing shows (the 10 mm collimator bore and the 15 mm Au foil, which agree within 3 %). The fins come "
                 "from Fig. 4b's photo and its 5 mm scale bar. Their slot behind the target, and the holder being one piece "
                 "from the rear shaft to the head, are inferred (S1's Fig. 2 draws its sterling silver successor as one "
                 "piece).",
    sources=S, dims=d,
    plausible=["one piece from the rear shaft to the head, as S1 draws the SS925 successor (Fig. 1 shades the head and the "
               "shaft differently)", "fin slot 3 mm deep, 1.5 mm behind the target seat, joining the two channel ends",
               "round shaft (the drawing's top and bottom edges differ by 1.1 mm)", "0.4 mm chamfers, 1.5 mm rear fillet"],
    pins_down=["10 mm collimator and 15 mm Au foil, which set the drawing scale (S1)",
               "A357 by SLM on a ReaLizer, annealed 500 C / 4 h (S1 sec. 2)",
               "type-K thermocouple 1.5 mm on the axis, touching the target (S1)",
               "a row of thin fins at the end of the water channel (S1 Fig. 4b)",
               "O-ring grooves, thermocouple hole and target seat machined after printing (S1)"],
    still_guessed=["the fin slot's depth and exact place, and the fins' length", "how the coaxial cavity joins the water "
                   "path (Fig. 1 shows it apart from the two channels; modeled closed except for the thermocouple bore)",
                   "the ballast pin hole", "everything out of the section plane (the part is modeled as turned about the "
                   "beam axis except the channels, slot and ballast pocket)"],
    min_wall=0.3, min_hole=0.55, section_axis="z", section_at=0.0, view=(1.0, -1.3, 0.8),
    role="Holds the electroplated target (64Ni on a 15 mm Au foil) at the end of a pneumatic shuttle on an IBA Cyclone "
         "18/18 cyclotron, with the beam degraded from 18 to 11.5 MeV, so that a hospital can make the PET radionuclide "
         "64Cu. Water reaches the back of the target through two 45 deg channels; a thermocouple on the axis touches the "
         "target; the body floats in two ceramic bearings with a lead ballast that turns the water ports level. S1 replaced "
         "it with a sterling silver copy for 2.2 times the thermal conductivity.",
    method="""
1. S1's Fig. 1 is a section of the A357 target assembly. It is scaled at 10.6 px/mm from two sizes S1 states: the 10 mm
   collimator bore (108 px) and the 15 mm Au foil (157 px); the two ceramic bearings then read 55.7 x 12.3 mm, close to a
   standard 6006 bearing (30 x 55 x 13 mm).
2. The holder is traced as a 27 mm shaft that runs in the bearings (thermocouple sleeve bore from the rear, a flat pocket
   for the lead ballast underneath), a 53 mm flange, and a 33.6 mm head that ends in a 2.45 mm rim around a 16.6 mm
   pocket for the foil and the Nb cover. Inside the head is a stepped coaxial cavity (26.4 then 16 mm) that stops 7 mm
   behind the target seat.
3. Two 11.5 mm channels run at 45 deg from water ports on the head's surface, between two O-ring grooves, to flats 10 mm
   from the axis just behind the seat. Fig. 4b shows a row of 11 fins at the end of a channel (about 0.3 mm thick at 0.85
   mm on its 5 mm scale bar); they are placed in a 3 mm slot, 1.5 mm behind the target, that joins the two channel ends, the
   middle fin lying in Fig. 1's section plane.
4. A 1.6 mm bore for the 1.5 mm thermocouple runs along the axis from the sleeve bore to the target seat.
""",
    section_suggestion="the head's front 11 mm (rim, target pocket, fin slot and the ends of both channels), 33.6 mm round, "
                       "standing on its rear face on D40",
    print_note="""
The whole holder is 83 x 53 x 53 mm, too big for any FT-1 bed. The front 11 mm of the head is 33.6 mm round and fits D40
standing up: it holds the target pocket, the 3 mm fin slot behind it with eleven 0.3 mm fins and 0.55 mm passages, and
the ends of both 45 deg channels, the features S1 found hard to clear and finish in SLM A357 (Fig. 4b). Aluminum is one
of FT-1's alloys, so the piece is the same alloy family as the original.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
