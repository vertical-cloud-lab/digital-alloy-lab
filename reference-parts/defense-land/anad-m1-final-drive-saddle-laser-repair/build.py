"""M1 Abrams final drive "saddle" (a mechanical housing of the final drive), restored at Anniston Army Depot by laser
powder-fed deposition and machined back to drawing dimensions (2019). Reconstruction for issue 575: no drawing,
dimension or captioned photo is published, so the saddle is drawn as a split bearing saddle (the lower half of a
split bearing housing, the usual meaning of "saddle" in a gearbox) with the rebuilt layer on its bearing seat.
Every number is an estimate (grade D). Run with the CadQuery env: python build.py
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
           "process', the saddle, a mechanical housing that is part of the M1 Abrams final drive. Its one photo "
           "(credited U.S. Army, captioned with the headline only) could not be retrieved from the runner"),
    Source("S2", "Variety powers the Final Drive Branch", "Anniston Army Depot (army.mil)", "2019",
           "https://www.army.mil/article/219029/variety_powers_the_final_drive_branch", "US-gov public domain",
           "context: ANAD's Final Drive Branch overhauls final drives for the M1 Abrams and other combat vehicles; no "
           "description of the saddle"),
]
d = {
    "bore_d": Dim(200.0, "est.: a final-drive bearing seat of the 150-250 mm class; no M1 final drive dimension is "
                         "public", "+-30 %"),
    "width": Dim(90.0, "est.: saddle width along the bore, about 0.45 of the bore", "+-30 %"),
    "wall": Dim(35.0, "est.: wall under the bearing seat, typical of a cast steel housing at this size", "+-40 %"),
    "split_h": Dim(150.0, "est.: split line (the seat's center) above the mounting face", "+-30 %"),
    "ear_len": Dim(45.0, "est.: cap-bolt ears beyond the wall, one bolt each side", "+-30 %"),
    "ear_t": Dim(45.0, "est.: ear depth below the split line", "+-30 %"),
    "cap_bolt": Dim(22.0, "est.: clearance for M20 cap bolts", "+-4 mm"),
    "foot_t": Dim(30.0, "est.: mounting foot thickness", "+-30 %"),
    "foot_bolt": Dim(18.0, "est.: clearance for M16 mounting bolts", "+-4 mm"),
    "deposit_t": Dim(2.0, "est.: worn layer machined off and rebuilt by laser deposition, then machined back to the "
                          "bore (a typical laser-cladding build-up of 1-3 mm)", "+-1 mm"),
}
v = lambda k: float(d[k].value)
R, W, wall, H = v("bore_d") / 2, v("width"), v("wall"), v("split_h")
el, et, ft, dep = v("ear_len"), v("ear_t"), v("foot_t"), v("deposit_t")
Ro = R + wall
L = 2 * (Ro + el)
cyl = lambda r, w: cq.Workplane("XZ").center(0, H).circle(r).extrude(w / 2, both=True)
below = cq.Workplane("XY").box(4 * Ro, 4 * W, H, centered=(True, True, False))  # keeps z <= H

# x across the saddle, y along the bore axis, z up from the mounting face; split line at z = H
shell = cyl(Ro, W).intersect(below)
ears = cq.Workplane("XY").workplane(offset=H - et).box(L, W, et, centered=(True, True, False))
foot = cq.Workplane("XY").box(L - 20, W + 50, ft, centered=(True, True, False))
web = cq.Workplane("XY").box(2 * Ro * 0.75, W, H - R * 0.5, centered=(True, True, False))
body = shell.union(ears).union(foot).union(web)
for sx in (-1, 1):  # gussets under the ears, down to the foot
    g = (cq.Workplane("XZ").moveTo(sx * (Ro - 5), ft).lineTo(sx * (L / 2 - 12), ft).lineTo(sx * (L / 2 - 2), H - et)
         .lineTo(sx * (Ro - 5), H - et).close().extrude(W * 0.15, both=True))
    body = body.union(g)
body = body.cut(cyl(R + dep, W + 2))  # base metal: the worn seat machined back before deposition
deposit = cyl(R + dep, W).cut(cyl(R, W + 2)).intersect(below)  # laser-deposited layer, machined to the bore
body = body.union(deposit)
for sx in (-1, 1):
    x = sx * (Ro + el / 2)
    body = body.cut(cq.Workplane("XY").workplane(offset=H - et - 1).center(x, 0).circle(v("cap_bolt") / 2).extrude(et + 2))
    for sy in (-1, 1):
        body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(sx * (L / 2 - 40), sy * (W / 2 + 13))
                        .circle(v("foot_bolt") / 2).extrude(ft + 2))
try:
    body = body.edges("|Y").edges(">Z").chamfer(1.5)
except Exception:
    pass

part = Part(
    slug="anad-m1-final-drive-saddle-laser-repair",
    name="M1 Abrams final drive saddle, restored by laser powder-fed deposition at Anniston Army Depot",
    catalog_id="anad-m1-final-drive-saddle-laser-repair", material="Carbon steel",
    process="Laser powder-fed DED repair (build-up of the worn surface), then machined",
    grade="D",
    grade_reason="no drawing, dimension or usable photo is public: S1 says only that the saddle is a mechanical "
                 "housing of the M1 final drive. It is drawn as a split bearing saddle of plausible size (a 200 mm "
                 "bearing seat with cap-bolt ears and a mounting foot), with a 2 mm laser-deposited layer on the seat. "
                 "Housing and deposit alloys are not published; cast carbon steel is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the whole shape: a split bearing saddle (semicircular seat, two cap-bolt ears, gussets, a bolted "
               "foot)", "the rebuilt region on the bearing seat (the surface a housing most often wears)",
               "every dimension"],
    pins_down=["the part is the saddle, a mechanical housing of the M1 Abrams final drive, and in 2019 the only part "
               "approved for laser additive remanufacturing at ANAD (S1)", "the process: powder fed through a nozzle "
               "and fused by a laser onto the worn part, then specimen testing and final machining (S1)"],
    still_guessed=["what the saddle looks like and which surface is rebuilt", "its size and mass",
                   "housing and powder alloys"],
    min_wall=dep, min_hole=v("foot_bolt"), section_axis="y", view=(1.1, -1.4, 0.9),
    role="A mechanical housing of the M1 Abrams final drive, the gear reduction between the transmission output and "
         "the track sprocket. Worn saddles that 'no longer meet requirements' are rebuilt at Anniston Army Depot by "
         "laser powder-fed deposition and machined back to the drawing instead of being scrapped; in 2019 it was the "
         "only part approved for this repair at the depot (S1).",
    method="""
1. S1 names the part (the saddle, a mechanical housing of the M1 final drive) and the repair: powder fed through a
   nozzle onto the worn part, fused by a laser, then specimen testing and final machining. Nothing on its shape.
2. It is drawn as the lower half of a split bearing housing: a 200 mm semicircular bearing seat in a 35 mm wall,
   one cap-bolt ear each side at the split line, gussets down to a four-bolt mounting foot.
3. The repair: the worn seat is machined back 2 mm, rebuilt by laser deposition and machined to the bore. The
   deposit is a separate half-ring unioned into the solid (the inner 2 mm of the seat).
""",
    section_suggestion="the bearing seat rim with the rebuilt layer: a 108 x 47 x 11 mm slice across the seat and wall, full size on T3",
    print_note="""
At about 410 x 140 x 150 mm the saddle is far beyond FT-1's beds (best whole-part scale about 0.07x). The useful
full-size piece is a slice through the seat: the deposited layer, the wall and the bond line, 11 mm thick, on the
T3 plate. A DED repair is a bead build-up, so an LPBF slice tests the geometry only; the real test of this repair is
a deposit-on-substrate coupon.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.08, angtol=0.2)
