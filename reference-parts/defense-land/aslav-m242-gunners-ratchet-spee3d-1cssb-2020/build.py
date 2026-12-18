"""Gunner's ratchet: the flat multitool (a ratchet head at one end, an open-end jaw at the other) that Australian
crews use to service the M242 25 mm gun on the Australian Light Armoured Vehicle. 1CSSB designed a replacement and
cold-spray printed it on a SPEE3D WarpSPEE3D in under an hour during the 2020 Mount Bundey field trial, then
finished it on a CNC machine. A maintenance tool, so the weapons rule allows a model. Reconstruction for issue 575
from SPEE3D's photo of the printed ratchet held upright in a hand (S1), scaled from the fingers.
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
    Source("S1", "Australian Army proves metal 3D printing can strengthen sovereign capability", "SPEE3D",
           "2020-09-04",
           "https://www.spee3d.com/australian-army-proves-metal-3d-printing-can-strengthen-sovereign-capability/",
           "copyrighted, cited only (photos kept out of the repo)",
           "'In one of the case studies during the trial, the team printed a Gunner's ratchet. This specialised "
           "multitool is currently used by Defence in the service of the M242 Australian Light Armoured Vehicle "
           "Machine Gun'; 'The 1CSSB design was 3D printed in under an hour'; photo (800 x 1067 px) of the printed "
           "ratchet held upright in a bare hand, read for the outline and scaled from the fingers; a second photo "
           "shows it being finished on a CNC machine"),
    Source("S2", "Australian Army push engineering boundaries in their latest metal 3D printing field trial",
           "Australian Department of Defence", "2020-08-18",
           "https://www.defence.gov.au/news-events/releases/2020-08-18/australian-army-push-engineering-boundaries-their-latest-metal-3d-printing-field-trial",
           "copyrighted, cited only", "trial context, read from its Internet Archive copy (the page refuses the "
                                      "runner): 1CSSB's second WarpSPEE3D deployment, 17 to 28 August 2020, with a field "
                                      "machine shop for post-print machining and heat treatment; it does not name the "
                                      "ratchet"),
]

# Scale. In S1 the three gripping fingertips stack at about 62-65 px pitch; a curled adult finger is about 18-20 mm
# wide, so about 0.31 mm/px (the nail widths, foreshortened, would give more, about 0.45 mm/px; the 19 mm-class
# socket in the ratchet head agrees with about 0.32). 0.33 mm/px is taken (+-15 %). The wrench spans about 835 px.
MM_PX = 0.33
d = {
    "length": Dim(round(835 * MM_PX, 1), "S1, about 835 px from the jaw tips to the top of the head at 0.33 mm/px "
                                         "(finger pitch about 62-65 px for an 18-20 mm finger)", "+-15 %",
                  note="sets the scale of the rest"),
    "head_d": Dim(round(155 * MM_PX, 1), "S1, the rounded ratchet head about 155 px across", "+-15 %"),
    "shank_w_grip": Dim(round(85 * MM_PX, 1), "S1, the shank about 85 px wide at the grip", "+-15 %"),
    "shank_w_neck": Dim(round(120 * MM_PX, 1), "S1, about 120 px where the head narrows into the shank", "+-15 %"),
    "jaw_head_w": Dim(round(235 * MM_PX, 1), "S1, the jaw end about 235 px across at its widest", "+-15 %"),
    "jaw_opening": Dim(round(80 * MM_PX, 1), "S1, the open-end jaw about 80 px wide at the tips", "+-20 %",
                       note="the fastener it fits is not published"),
    "jaw_depth": Dim(round(85 * MM_PX, 1), "S1, about 85 px from the tips to the bottom of the jaw", "+-20 %"),
    "jaw_angle": Dim(15.0, "est.: the usual 15 deg open-end offset; S1 shows the jaw turned slightly off the shank "
                           "axis", "+-10 deg", unit="deg"),
    "hole_d": Dim(round(25 * MM_PX, 1), "S1, two small holes with brass-colored rims about 25 px across", "+-25 %"),
    "hole_pitch": Dim(round(160 * MM_PX, 1), "S1, the two holes about 160 px apart, either side of the jaw",
                      "+-15 %"),
    "hole_y": Dim(round(105 * MM_PX, 1), "S1, the holes about 105 px above the jaw tips", "+-20 %"),
    "insert_l": Dim(round(125 * MM_PX, 1), "S1, the black oval ratchet insert about 125 px long", "+-15 %"),
    "insert_w": Dim(round(85 * MM_PX, 1), "S1, the insert about 85 px wide", "+-15 %"),
    "insert_depth": Dim(3.0, "est.: a shallow seat for the insert's plate", "+-2 mm"),
    "drive_bore": Dim(18.0, "est.: a through bore for the ratchet mechanism under the 19 mm-class socket (S1)",
                      "+-5 mm"),
    "thickness": Dim(10.0, "est.: a flat wrench of this length; S1's view is face-on, so the thickness is hidden "
                           "(the visible edge band suggests about 8-14 mm)", "+-40 %"),
    "edge_chamfer": Dim(1.5, "S1, a darker band along the edges read as a machined edge break", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, t = v("length"), v("thickness")
Rh = v("head_d") / 2
yc_head = L - Rh
hw_grip, hw_neck, hw_jaw = v("shank_w_grip") / 2, v("shank_w_neck") / 2, v("jaw_head_w") / 2

# Outline in the XY plane, jaw tips at y = 0, head top at y = L. Right half as a spline, mirrored.
ang = math.radians(-30)
right = [
    (Rh * math.cos(math.radians(45)), yc_head + Rh * math.sin(math.radians(45))),
    (Rh, yc_head),
    (Rh * math.cos(ang), yc_head + Rh * math.sin(ang)),
    (hw_neck * 0.85, L - 0.20 * L),
    (hw_grip * 1.05, 0.62 * L),
    (hw_grip, 0.45 * L),
    (hw_grip * 1.12, 0.29 * L),
    (hw_jaw * 0.62, 0.215 * L),
    (hw_jaw * 0.92, 0.165 * L),
    (hw_jaw, 0.11 * L),
    (hw_jaw * 0.93, 0.045 * L),
    (hw_jaw * 0.78, 0.0),
]
left = [(-x, y) for x, y in reversed(right)]
outline = (cq.Workplane("XY").moveTo(0, L).spline(right, includeCurrent=True).lineTo(*left[0])
           .spline(left[1:] + [(0, L)], includeCurrent=True).close())
body = outline.extrude(t)

# open-end jaw: a slot with a round bottom, turned by the jaw angle about the jaw head's center
w, dep = v("jaw_opening"), v("jaw_depth")
slot = (cq.Workplane("XY").workplane(offset=-1).center(0, (dep - w / 2) / 2 - 20)
        .rect(w, dep - w / 2 + 40).extrude(t + 2)
        .union(cq.Workplane("XY").workplane(offset=-1).center(0, dep - w / 2).circle(w / 2).extrude(t + 2)))
slot = slot.rotate((0, 0.11 * L, 0), (0, 0.11 * L, 1), v("jaw_angle"))
body = body.cut(slot)
for sx in (-1, 1):
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(sx * v("hole_pitch") / 2, v("hole_y"))
                    .circle(v("hole_d") / 2).extrude(t + 2))
# ratchet head: an oval seat for the insert plate and a through bore for the drive mechanism
yi = L - 0.11 * L
seat = (cq.Workplane("XY").workplane(offset=t - v("insert_depth")).center(0, yi)
        .slot2D(v("insert_l"), v("insert_w"), angle=90).extrude(v("insert_depth") + 1))
body = body.cut(seat)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(0, L - 0.065 * L).circle(v("drive_bore") / 2)
                .extrude(t + 2))
for sel in (">Z or <Z", "<Z", ">Z"):  # keep the edge break only where OCC gives a valid solid
    try:
        trial = body.faces(sel).edges().chamfer(v("edge_chamfer"))
        if trial.val().isValid():
            body = trial
            break
    except Exception:
        pass

part = Part(
    slug="aslav-m242-gunners-ratchet-spee3d-1cssb-2020",
    name="Gunner's ratchet (M242 gun service multitool, ASLAV), cold-spray printed by the Australian Army's 1CSSB, "
         "Mount Bundey 2020",
    catalog_id="aslav-m242-gunners-ratchet-spee3d-1cssb-2020",
    material="Not stated (dark gray as-sprayed metal)",
    process="Cold spray AM (SPEE3D WarpSPEE3D), finished on CNC",
    grade="C",
    grade_reason="outline read from SPEE3D's face-on photo of the printed ratchet held in a hand (S1), scaled from the "
                 "gripping fingers (about 0.33 mm/px, +-15 %). The thickness, the jaw angle and the bores under the "
                 "ratchet insert are not visible and are estimates; the alloy is not published.",
    sources=S, dims=d,
    plausible=["the 10 mm thickness", "the 15 deg jaw offset", "the insert seat depth and the drive bore",
               "a plain edge chamfer in place of the darker edge band"],
    pins_down=["a flat wrench about 3 hand-breadths long: a rounded head carrying a commercial ratchet insert "
               "(black oval plate and 12-point socket), a tapering shank, and a widened jaw end with an open-end jaw "
               "flanked by two small holes (S1)", "printed in under an hour and finished on CNC (S1)",
               "designed by 1CSSB to replace the in-service tool, which is costly and slow to source (S1)"],
    still_guessed=["the alloy (dark gray as sprayed: stainless steel or aluminum)", "the thickness",
                   "the fastener the jaw fits", "what the brass-rimmed holes hold (pins, inserts or lightening holes)"],
    min_wall=8.0, min_hole=v("hole_d"), section_axis="x", view=(0.9, -0.5, 1.4),
    role="Hand tool for servicing the M242 25 mm chain gun on the Australian Light Armoured Vehicle: a ratchet "
         "socket at one end and an open-end jaw at the other. It takes part in no firing function. 1CSSB designed a "
         "replacement, printed it on the WarpSPEE3D in under an hour and finished it on CNC during the 2020 Mount "
         "Bundey trial, which showed it could be replaced on demand in the field (S1).",
    method=f"""
1. S1's photo shows the tool face-on, held upright in a bare hand. Its outline is read at about a dozen heights
   (head about 155 px across, neck about 120 px, grip about 85 px, jaw end about 235 px, total about 835 px), and
   drawn as a spline mirrored about the shank axis.
2. Scale: the three gripping fingertips stack at about 62-65 px, and a curled adult finger is about 18-20 mm wide,
   so about 0.31 mm/px; the 19 mm-class socket agrees. 0.33 mm/px is taken (+-15 %), for a tool {d['length'].value} mm
   long. Nail widths would read larger (about 0.45 mm/px), but they are foreshortened.
3. The jaw (about 26 mm across the tips, 28 mm deep) is turned 15 deg, the usual open-end offset. The two holes,
   the oval insert seat and a through bore for the ratchet mechanism are placed from the photo; the commercial
   insert and socket are not modeled.
""",
    section_suggestion="the jaw end, about 78 x 47 x 10 mm, flat on the T3 plate",
    print_note=f"""
At about {d['length'].value} x {d['jaw_head_w'].value} x {t:.0f} mm the tool doesn't fit FT-1's beds whole, but it
is flat and only {t:.0f} mm thick, so full-size pieces lie flat on the T3 plate: the jaw end with the open-end jaw
and both holes (about 78 x 47 x 10 mm), and the ratchet head with its insert seat and drive bore (about 51 x 46 x
10 mm). The real tool is cold-sprayed and CNC finished in an unstated alloy; an LPBF copy in 316L or AlSi10Mg tests
the outline, the jaw and the hole positions.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
