"""A330 fuel scavenge jet pump (Eaton, LPBF AlSi10Mg). Reconstruction for issue 430 (grade D): the outline is traced
from the photo of the printed pump on slide 10 of Eaton's 2024 EASA-FAA workshop deck (S1): a long slender tube with
a beaded open end, a body with a perpendicular male flared fitting, a mounting pad and a small male fitting at the
far end. The scale rests on an assumed fitting size (the large fitting taken as a -12, 1-1/16-12 thread), so the
part stays D; the internal flow path and which port is which are plausible. Every number is a Dim with its source;
run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'Eaton Aerospace Additive Manufacturing, 7th Joint EASA-FAA AM Workshop', 'Eaton', '2024-09-17',
           'https://www.wichita.edu/industry_and_defense/NIAR/Documents/1120-DAH-Eaton-2024-Eaton-Aerospace-FAA-EASA-AM-Workshop-Final.pdf',
           "copyrighted, cited only",
           'slide 10: photo of the printed jet pump (side view, 544 x 200 px as embedded) and CAD views of the '
           'conventional and additive pumps; AlSi10Mg L-PBF, Titchfield UK, 2 jet pumps per shipset, 30 % lighter, '
           '11+ parts to 1, 40 % shorter lead time, EASA certified; outline traced, no image committed'),
]
# S1 slide 10 photo: 1 px = 27.0 mm / 58 px = 0.466 mm, from the large flared fitting's thread taken as a -12
# (1-1/16-12 UNJ, 27.0 mm). The small fitting's thread is 21 px, 9.8 mm, which matches a -3 (3/8-24, 9.5 mm), so the
# pair is self-consistent; a -14/-4 pair would scale everything 12 % larger.
PX = 27.0 / 58.0
PH = "S1 slide 10 photo, scaled from the large fitting (assumed -12)"
d = {
    'px_scale': Dim(round(PX, 3), "S1 slide 10: large fitting thread 58 px taken as 27.0 mm (-12 flare, assumed)",
                    "+-12 % (fitting size assumed)", unit="mm/px"),
    'length': Dim(round(495 * PX), PH + ": 495 px from the beaded end to the small fitting's tip", "+-12 %"),
    'bead_dia': Dim(round(42 * PX, 1), PH + ": beaded open end, 42 px", "+-15 %"),
    'bead_len': Dim(6.0, "est.: bead length (the photo shows a short lip)", "+-3"),
    'tube_od_end': Dim(round(31.5 * PX, 1), PH + ": tube behind the bead, 31.5 px", "+-15 %"),
    'tube_od_mid': Dim(round(26 * PX, 1), PH + ": narrowest tube, 26 px, about a third of the way along", "+-15 %"),
    'body_od': Dim(round(58 * PX, 1), PH + ": body beside the fitting boss, 57-67 px (flats for the data-matrix "
                                           "marks not drawn; kept under the boss diameter)", "+-15 %"),
    'body_x0': Dim(round(270 * PX), PH + ": the tube flares into the body from 240 to 300 px", "+-15 %"),
    'body_x1': Dim(round(410 * PX), PH + ": body to the mounting pad, 410 px", "+-15 %"),
    'pad_len': Dim(round(47 * PX), PH + ": mounting pad 47 px long", "+-15 %"),
    'pad_h': Dim(round(70 * PX, 1), PH + ": mounting pad 70 px tall", "+-15 %"),
    'pad_w': Dim(20.0, "est.: pad thickness (seen face-on in the photo)", "+-6"),
    'pad_hole': Dim(round(12.5 * PX, 1), PH + ": hole in the pad face, 12.5 px", "+-20 %"),
    'small_fit_dia': Dim(round(21 * PX, 1), PH + ": small male fitting thread, 21 px (a -3 is 9.5 mm)", "+-15 %"),
    'small_fit_len': Dim(round(38 * PX, 1), PH + ": small fitting, 38 px long", "+-15 %"),
    'boss_x': Dim(round(303 * PX), PH + ": fitting axis 303 px from the beaded end", "+-12 %"),
    'boss_dia': Dim(round(60 * PX, 1), PH + ": hex boss 60 px across", "+-15 %"),
    'boss_len': Dim(round(30 * PX, 1), PH + ": boss below the body, 30 px", "+-20 %"),
    'fit_dia': Dim(27.0, "assumed: -12 flare fitting, 1-1/16-12 thread (the scale reference)", "+-12 %"),
    'fit_len': Dim(round(50 * PX, 1), PH + ": threaded fitting, 50 px long", "+-15 %"),
    'fit_bore': Dim(18.0, "est.: bore of a -12 (3/4 in) flared tube end", "+-3"),
    'wall': Dim(1.6, "est.: thin AM tube wall", "+-0.5"),
    'throat_dia': Dim(8.8, "est.: mixing throat inside the narrowest tube (wall 1.6 mm)", "+-30 %"),
    'orifice_dia': Dim(2.4, "est.: motive orifice (S1: 'utilizes orifice to accelerate and transport fuel')", "+-40 %"),
    'motive_bore': Dim(5.0, "est.: motive bore through the pad and small fitting", "+-1.5"),
    'chamber_dia': Dim(20.0, "est.: suction chamber in the body", "+-25 %"),
    'gusset_t': Dim(3.0, "S1 photo shows a web from the tube's underside to the boss; thickness est.", "+-1"),
}
v = lambda k: float(d[k].value)
L, W = v("length"), v("wall")
xb0, xb1 = v("body_x0"), v("body_x1")
xp1 = xb1 + v("pad_len")
xbx = v("boss_x")
rb = v("body_od") / 2
# outer envelope revolved about X: bead, tapering tube, flare into the body, body to the pad
outer = [(0, 0), (0, v("bead_dia") / 2), (v("bead_len"), v("bead_dia") / 2), (v("bead_len"), v("tube_od_end") / 2),
         (0.33 * xb0 * 1.6, v("tube_od_mid") / 2), (xb0 - 12, v("tube_od_mid") / 2 + 1.5), (xb0 + 8, rb),
         (xb1 + 1, rb), (xb1 + 1, 0)]
body = cq.Workplane("XY").polyline(outer).close().revolve(360, (0, 0, 0), (1, 0, 0))
pad = cq.Workplane("XY").box(v("pad_len"), v("pad_w"), v("pad_h")).translate((xb1 + v("pad_len") / 2, 0, 0))
fit_s = cq.Workplane("YZ").workplane(offset=xp1 - 0.5).circle(v("small_fit_dia") / 2).extrude(v("small_fit_len") + 0.5)
boss = cq.Workplane("XY").center(xbx, 0).circle(v("boss_dia") / 2).extrude(-(rb + v("boss_len")))
fit_l = (cq.Workplane("XY").workplane(offset=-(rb + v("boss_len") - 0.5)).center(xbx, 0).circle(v("fit_dia") / 2)
         .extrude(-(v("fit_len") + 0.5)))
gus = (cq.Workplane("XZ").polyline([(xb0 - 70, -3.0), (xbx + 5, -3.0), (xbx - 4, -(rb + 0.6 * v("boss_len")))]).close()
       .extrude(v("gusset_t") / 2, both=True))
shape = body.union(pad).union(fit_s).union(boss).union(fit_l).union(gus)
# flow path (plausible): outlet at the beaded end <- diffuser <- mixing throat <- suction chamber fed by the large
# fitting <- motive nozzle fed through the pad and the small fitting
rt, rc = v("throat_dia") / 2, v("chamber_dia") / 2
xt1 = xb0 - 6  # throat end at the body
void = [(-1, 0), (-1, v("tube_od_end") / 2 - W), (0.33 * xb0 * 1.6, rt), (xt1, rt), (xt1 + 6, rc), (xbx + 16, rc),
        (xbx + 16, 0)]
shape = shape.cut(cq.Workplane("XY").polyline(void).close().revolve(360, (-1, 0, 0), (1, 0, 0)))
nozzle = [(xbx - 12, v("orifice_dia") / 2), (xbx - 12, v("orifice_dia") / 2 + 1.4), (xbx + 16.5, rc + 0.5),
          (xbx + 16.5, 2.0)]
shape = shape.union(cq.Workplane("XY").polyline(nozzle).close().revolve(360, (0, 0, 0), (1, 0, 0)))
shape = shape.cut(cq.Workplane("YZ").workplane(offset=xbx + 12).circle(v("motive_bore") / 2).extrude(L))
shape = shape.cut(cq.Workplane("XY").workplane(offset=-(rc - 0.5)).center(xbx, 0).circle(v("fit_bore") / 2)
                  .extrude(-(rb + v("boss_len") + v("fit_len") + 2)))
shape = shape.cut(cq.Workplane("XZ").center(xb1 + v("pad_len") / 2, 0.15 * v("pad_h")).circle(v("pad_hole") / 2)
                  .extrude(v("pad_w"), both=True))
assy = shape

part = Part(
    slug="eaton-a330-fuel-scavenge-jet-pump",
    name='A330 fuel scavenge jet pump (Eaton, printed AlSi10Mg): outline traced from Eaton\'s photo',
    catalog_id="eaton-a330-fuel-scavenge-jet-pump",
    material='AlSi10Mg',
    process='LPBF',
    grade="D",
    grade_reason="the outline (beaded tube, body, perpendicular flared fitting, mounting pad, small end fitting and the "
                 "web under the tube) is traced from Eaton's photo of the printed pump (S1 slide 10), but its scale "
                 "rests on an assumed fitting size (the large fitting taken as a -12, which makes the small one a "
                 "-3, consistent); the flow path inside and which port is which are plausible.",
    sources=S,
    dims=d,
    plausible=["the scale (large fitting assumed -12; a -14/-4 pair would make the part 12 % larger)",
               "the flow path: motive flow through the small fitting to a 2.4 mm orifice, suction through the large "
               "fitting, mixing throat in the narrow tube, outlet at the beaded end",
               "pad thickness and hole position; wall 1.6 mm; the data-matrix flats are not drawn"],
    pins_down=["the part's outline and port layout, from the photo of the printed pump (S1 slide 10)",
               "AlSi10Mg L-PBF, 2 jet pumps per shipset, 11+ parts to 1, 30 % lighter, EASA certified (S1)"],
    still_guessed=["the absolute size (+-12 %)", "the internal passages", "the mounting-pad interface"],
    min_wall=1.6,
    min_hole=v("orifice_dia"),
    section_axis='y',
    section_at=0.0,
    view=(0.4, -1, 0.5),
    role="Scavenge jet pump of the A330 fuel system (two per shipset): a motive-flow orifice entrains residual fuel and "
         "transports it (S1). Eaton's printed AlSi10Mg version replaced an assembly of 11+ parts with one, 30 % "
         "lighter, and is EASA certified (S1).",
    method="""
1. Slide 10 of S1 shows the printed pump side-on (544 x 200 px as embedded). Its outline was read at 2x with pixel
   ticks: beaded end 42 px, tube 31.5 px tapering to 26 px, a body about 60 px across, a pad 47 x 70 px with a hole,
   a small male fitting 21 px across, and a perpendicular male flared fitting 58 px across on a 60 px hex boss.
2. Scale: the large fitting is taken as a -12 flare (1-1/16-12 thread, 27.0 mm), so 1 px = 0.466 mm and the part is
   about 231 mm long; the small fitting then reads 9.8 mm, close to a -3 (9.5 mm), so the pair is consistent. The
   size is still an assumption (grade D).
3. Inside, a plausible jet-pump path: motive bore through the pad and small fitting to a 2.4 mm orifice in a suction
   chamber fed by the large fitting, an 8.8 mm mixing throat along the narrow tube and a diffuser to the beaded end.
""",
    section_suggestion="the body with the motive nozzle and the fitting boss, split along the axis, as a 10 mm-tall "
                       "slice about 60 x 30 mm on the T3 plate",
    print_note="""
At about 231 mm long the pump does not fit FT-1 whole (about 0.45x on T3 lying down). A full-size 10 mm slice through
the body, nozzle and boss fits the T3 plate; AlSi10Mg is an FT-1 alloy.
""",
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
