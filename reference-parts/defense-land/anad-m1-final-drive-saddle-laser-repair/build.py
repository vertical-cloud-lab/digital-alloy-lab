"""M1 Abrams final drive "saddle" (a mechanical housing of the final drive), restored at Anniston Army Depot by laser
powder-fed deposition and machined back to drawing dimensions (2019). Reconstruction for issue 575 from the article's
one (uncaptioned) photo, which shows a cast housing under the laser DED nozzle, taken here to be the saddle; the
scale is set by an assumed nozzle size, so every dimension is uncertain (grade D). The rebuilt layer is drawn on the
boss bore the nozzle is aimed at. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "ANAD using additive remanufacturing to bring parts back to specifications",
           "Anniston Army Depot / AMC (army.mil)", "2019-09-05",
           "https://www.army.mil/article/226714", "US-gov public domain",
           "the process (worn parts tested against the specification; 'tiny layers of metal powder are fed through a "
           "nozzle onto the part being rebuilt' and bonded with a laser; specimens to the depot Materials Laboratory; "
           "final cuts and measurements in the machine shop) and the part: 'only one part is approved for such a "
           "process', the saddle, a mechanical housing that is part of the M1 Abrams final drive; its one photo "
           "(credited U.S. Army, captioned with the headline only; api.army.mil image 563798) shows an operator at an "
           "enclosed laser DED cell with a cast housing under the nozzle, from which the shape is read"),
    Source("S2", "Variety powers the Final Drive Branch", "Anniston Army Depot (army.mil)", "2019",
           "https://www.army.mil/article/219029/variety_powers_the_final_drive_branch", "US-gov public domain",
           "context: ANAD's Final Drive Branch overhauls final drives for the M1 Abrams and other combat vehicles; no "
           "description of the saddle"),
]
# S1's photo (640 x 640 px as served) shows a depot operator at an enclosed laser DED cell; under the coaxial powder
# nozzle, on the machine table, sits a light-colored cast housing: a cylindrical boss with a stepped rim (the nozzle
# is aimed at its bore), a ledge at its foot, and a wider body below with sloping sides and a lug with a cross hole.
# The camera is nearly level with the part (the rim's ellipse is thin), so heights read almost true. Lengths are
# ratios of the boss diameter, which is scaled from the nozzle (assumed about 50 mm across its body).
d = {
    "boss_od": Dim(200.0, "S1 photo: the boss is about 4.1 nozzle-body widths across, with the nozzle body assumed "
                          "about 50 mm (a typical coaxial powder nozzle); the operator's hand, nearer the camera, "
                          "gives at least 125 mm", "+-30 %", note="sets the scale"),
    "bore_d": Dim(0.84 * 200, "S1, the bore leaves a wall about 0.08 of the boss diameter at the rim", "+-15 %"),
    "boss_h": Dim(0.33 * 200, "S1, boss height above its ledge about 0.33 of its diameter", "+-20 %"),
    "ledge": Dim(6.0, "S1, a narrow ledge ring at the boss's foot (width est.)", "+-50 %"),
    "ledge_h": Dim(8.0, "est.: ledge height", "+-50 %"),
    "body_w_bot": Dim(1.5 * 200, "S1, the body below spans about 1.5 boss diameters at its foot", "+-20 %"),
    "body_w_top": Dim(1.15 * 200, "S1, the body's sloping sides close to about 1.15 boss diameters at the top", "+-20 %"),
    "body_d": Dim(1.0 * 200, "est.: body depth front to back (the side faces are hidden behind the operator's arm)",
                  "+-30 %"),
    "body_h": Dim(0.54 * 200, "S1, the body is about 0.54 of the boss diameter tall", "+-25 %"),
    "lower_bore": Dim(0.70 * 200, "est.: a stepped, smaller bore through the body (bearing shoulder)", "+-25 %"),
    "lug_hole": Dim(0.10 * 200, "S1, the lug's cross hole is about 0.1 of the boss diameter", "+-30 %"),
    "slot_w": Dim(0.085 * 200, "S1, a vertical slot through the boss wall from the rim to the ledge, about 0.085 of "
                               "the boss diameter wide", "+-30 %"),
    "deposit_t": Dim(2.0, "est.: worn bore surface machined back and rebuilt by laser deposition, then machined to "
                          "size (a typical build-up of 1-3 mm); S1's nozzle is aimed at the bore", "+-1 mm"),
}
v = lambda k: float(d[k].value)
Db, Dbore, hb = v("boss_od"), v("bore_d"), v("boss_h")
wb, wt, bd, bh = v("body_w_bot"), v("body_w_top"), v("body_d"), v("body_h")
dep = v("deposit_t")

# z up from the mounting face; body z in [0, bh], ledge and boss above it, bore along z
body = (cq.Workplane("XY").rect(wb, bd).workplane(offset=bh).rect(wt, bd * 0.92).loft(combine=True))
ledge = cq.Workplane("XY").workplane(offset=bh).circle(Db / 2 + v("ledge")).extrude(v("ledge_h"))
boss = cq.Workplane("XY").workplane(offset=bh).circle(Db / 2).extrude(v("ledge_h") + hb)
body = body.union(ledge).union(boss)
H = bh + v("ledge_h") + hb
for sx in (-1, 1):  # lugs with cross holes high on the body's sloping sides
    x = sx * (wt / 2 + (wb - wt) / 2 * 0.25)
    lug = cq.Workplane("XZ").center(x, bh * 0.78).circle(v("lug_hole") * 1.1).extrude(bd * 0.18, both=True)
    body = body.union(lug)
    body = body.cut(cq.Workplane("XZ").center(x, bh * 0.78).circle(v("lug_hole") / 2).extrude(bd, both=True))
# bores: the lower, smaller bore through the body; the boss bore machined back by the deposit thickness
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("lower_bore") / 2).extrude(H + 2))
zb = bh - 0.15 * Db  # the boss bore runs a little into the body, down to a shoulder
body = body.cut(cq.Workplane("XY").workplane(offset=zb).circle(Dbore / 2 + dep).extrude(H - zb + 1))
deposit = (cq.Workplane("XY").workplane(offset=zb).circle(Dbore / 2 + dep).circle(Dbore / 2).extrude(H - zb))
body = body.union(deposit)  # the laser-deposited layer on the bore, machined back to the bore
body = body.cut(cq.Workplane("XY").workplane(offset=bh + v("ledge_h")).center(-Db / 2 * 0.72, -Db / 2 * 0.72)
                .rect(v("slot_w"), Db * 0.3).extrude(hb + 1)
                .rotate((-Db / 2 * 0.72, -Db / 2 * 0.72, 0), (-Db / 2 * 0.72, -Db / 2 * 0.72, 1), 45))
try:
    body = body.faces(">Z").edges().chamfer(1.5)
except Exception:
    pass

part = Part(
    slug="anad-m1-final-drive-saddle-laser-repair",
    name="M1 Abrams final drive saddle, restored by laser powder-fed deposition at Anniston Army Depot",
    catalog_id="anad-m1-final-drive-saddle-laser-repair", material="Carbon steel",
    process="Laser powder-fed DED repair (build-up of the worn surface), then machined",
    grade="D",
    grade_reason="no drawing or dimension is public. S1's one photo (uncaptioned) shows a cast housing under the "
                 "laser DED nozzle: a cylindrical boss with a stepped rim on a wider sloping body with a lug; it is "
                 "taken to be the saddle (in 2019 the only part approved for the process), and drawn from it with the "
                 "scale set by an assumed 50 mm nozzle body (+-30 %). The hidden faces are plausible fill-ins. "
                 "Housing and deposit alloys are not published; cast carbon steel is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the identification of S1's photographed housing as the saddle", "the back and side faces, the "
               "stepped lower bore and the second lug (hidden in S1)", "the rebuilt region as a layer on the boss "
               "bore (S1's nozzle is aimed at it)", "every absolute dimension"],
    pins_down=["the part is the saddle, a mechanical housing of the M1 Abrams final drive, and in 2019 the only part "
               "approved for laser additive remanufacturing at ANAD (S1)", "the process: powder fed through a nozzle "
               "and fused by a laser onto the worn part, then specimen testing and final machining (S1)"],
    still_guessed=["absolute size (scaled from the nozzle)", "which surfaces are rebuilt", "housing and powder "
                   "alloys", "how the saddle sits in the final drive"],
    min_wall=dep, min_hole=v("lug_hole"), section_axis="y", view=(1.0, -1.4, 0.8),
    role="A mechanical housing of the M1 Abrams final drive, the gear reduction between the transmission output and "
         "the track sprocket. Worn saddles that 'no longer meet requirements' are rebuilt at Anniston Army Depot by "
         "laser powder-fed deposition and machined back to the drawing instead of being scrapped; in 2019 it was the "
         "only part approved for this repair at the depot (S1).",
    method="""
1. S1 names the part (the saddle, a mechanical housing of the M1 final drive) and the repair: powder fed through a
   nozzle onto the worn part, fused by a laser, then specimen testing and final machining.
2. S1's only photo shows a depot operator at an enclosed laser DED cell with a cast housing under the nozzle; it is
   taken to be the saddle. Read off it, as ratios of the boss diameter: bore 0.84, boss height 0.33, body 1.5 wide
   at its foot closing to 1.15, body height 0.54, a lug with a cross hole 0.1 across high on the sloping side, a
   vertical slot through the boss wall. The scale comes from the nozzle body (assumed about 50 mm): a 200 mm boss.
3. The repair: the boss bore is machined back 2 mm, rebuilt by laser deposition and machined to size. The deposit
   is a separate ring unioned into the solid (the inner 2 mm of the bore).
""",
    section_suggestion="the boss wall with the rebuilt bore layer: a 108 x 47 x 11 mm slice across the rim, full size on T3",
    print_note="""
At about 300 x 200 x 180 mm the saddle is far beyond FT-1's beds (best whole-part scale about 0.07x). The useful
full-size piece is a slice through the boss wall: the deposited layer, the wall and the bond line, 11 mm thick, on
the T3 plate. A DED repair is a bead build-up, so an LPBF slice tests the geometry only; the real test of this repair is
a deposit-on-substrate coupon.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.08, angtol=0.2)
