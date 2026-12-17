"""Mounting bracket for a friendly-fire prevention display, cold-spray printed on SPEE3D's Expeditionary
Manufacturing Unit by Tennessee Army National Guard soldiers with the University of Tennessee (DARC) and DEVCOM ARL
(February 2026). Reconstruction for issue 575: the brackets are named in one sentence only, with no photo, display
model or dimension, so one bracket is drawn as a generic gusseted L-bracket with a VESA-style display pattern.
Every number is an estimate (grade D). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "University of Tennessee, Knoxville (DARC), Tennessee Army National Guard & DEVCOM Army Research "
           "Laboratory (case study)", "SPEE3D", "2026", "https://www.spee3d.com/case_study/tennessee-army-national-guard/",
           "copyrighted, cited only",
           "'Multiple survivability-critical components produced on demand, including a MEDEVAC generator cover and "
           "friendly-fire prevention mounting brackets'; the EMU (XSPEE3D printer and SPEE3Dcell post-processing)"),
    Source("S2", "From six weeks to ten hours: SPEE3D is closing the U.S. Army's forward logistics gap",
           "3D Printing Industry", "2026-03-05",
           "https://3dprintingindustry.com/news/from-six-weeks-to-ten-hours-spee3d-is-closing-the-u-s-armys-forward-logistics-gap-249613/",
           "copyrighted, cited only",
           "'mounting brackets for a friendly-fire prevention display, components that would traditionally require "
           "ordering entire assemblies at a high cost'"),
    Source("S3", "Critical components on demand (UT Tickle College of Engineering news)", "University of Tennessee",
           "2026-04", "https://tickle.utk.edu/news/critical-components-on-demand/", "copyrighted, cited only",
           "photos of the demonstration and a table of printed parts (small fittings, blocks, a slotted cover); no "
           "part identifiable as the brackets"),
]
d = {
    "width": Dim(100.0, "est.: bracket width for a vehicle display of the tablet class", "+-35 %"),
    "base_d": Dim(60.0, "est.: base depth on the vehicle mounting surface", "+-35 %"),
    "upright_h": Dim(100.0, "est.: upright height, enough for a 75 mm hole square", "+-35 %"),
    "thick": Dim(6.0, "est.: plate thickness for an as-sprayed and machined aluminum bracket", "+-35 %"),
    "gusset": Dim(45.0, "est.: gusset legs", "+-35 %"),
    "vesa": Dim(75.0, "est.: VESA MIS-D 75 mm hole square, common on vehicle displays", "+-25 mm"),
    "vesa_hole": Dim(5.5, "M5 clearance (VESA 75 uses M4 or M5 screws)", "+-1 mm"),
    "slot_w": Dim(8.5, "est.: M8 clearance slots in the base, for adjustment on the vehicle", "+-2 mm"),
    "slot_l": Dim(20.0, "est.: base slot length", "+-30 %"),
}
v = lambda k: float(d[k].value)
W, B, H, t, g = v("width"), v("base_d"), v("upright_h"), v("thick"), v("gusset")

# base on z = 0 spanning y in [-B, 0]; upright at y in [-t, 0], rising to z = H
base = cq.Workplane("XY").box(W, B, t, centered=(True, False, False)).translate((0, -B, 0))
upright = cq.Workplane("XY").box(W, t, H, centered=(True, False, False)).translate((0, -t, 0))
body = base.union(upright)
for sx in (-1, 1):
    gus = (cq.Workplane("YZ").moveTo(-t, t).lineTo(-t - g, t).lineTo(-t, t + g).close()
           .extrude(t / 2, both=True).translate((sx * (W / 2 - t / 2), 0, 0)))
    body = body.union(gus)
try:
    body = body.edges("|X").edges("<Y").fillet(3.0)
except Exception:
    pass
zc = t + (H - t) / 2 + 3
for sx in (-1, 1):
    for sz in (-1, 1):
        body = body.cut(cq.Workplane("XZ").center(sx * v("vesa") / 2, zc + sz * v("vesa") / 2)
                        .circle(v("vesa_hole") / 2).extrude(-t - 2).translate((0, 1, 0)))
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(sx * W * 0.25, -B / 2 - t / 2)
                    .slot2D(v("slot_l"), v("slot_w"), 90).extrude(t + 2))
body = body.cut(cq.Workplane("XZ").center(0, zc).rect(30, 30).extrude(-t - 2).translate((0, 1, 0)))  # cable pass

part = Part(
    slug="friendly-fire-display-mounting-brackets-spee3d-emu-tnarng-2026",
    name="Friendly-fire prevention display mounting bracket, cold-spray printed on SPEE3D's EMU (Tennessee ARNG, 2026)",
    catalog_id="friendly-fire-display-mounting-brackets-spee3d-emu-tnarng-2026", material="Al 6061",
    process="Cold spray AM (SPEE3D XSPEE3D in the EMU), heat treated and machined (est.)",
    grade="D",
    grade_reason="the brackets are named in one sentence (S1, S2); no photo, display model, count or dimension is "
                 "public, and none of the demonstration photos (S3) shows them. One bracket is drawn as a generic "
                 "gusseted L-bracket with base slots and a VESA 75 display pattern. The alloy is not stated: aluminum "
                 "6061, the EMU's usual feedstock for light brackets, is assumed.",
    sources=S, dims=d,
    plausible=["the whole shape: L-bracket, gussets, base slots, VESA pattern, cable pass", "every dimension",
               "that the display mounts on a flat face (it could be a pole or rail clamp)"],
    pins_down=["mounting brackets for a friendly-fire prevention display, cold-spray printed on the EMU in the "
               "February 2026 Tennessee demonstration instead of ordering a whole assembly (S1, S2)"],
    still_guessed=["the display and vehicle", "shape, size, count and alloy"],
    min_wall=t, min_hole=v("vesa_hole"), section_axis="x", view=(1.2, -1.4, 0.9),
    role="Bracket that holds a friendly-fire prevention display (a combat identification or blue-force display, est.) "
         "on a Tennessee Army National Guard vehicle. Soldiers cold-spray printed the brackets on SPEE3D's "
         "Expeditionary Manufacturing Unit in February 2026, where the usual route is ordering a whole assembly at "
         "high cost (S1, S2).",
    method="""
1. S1 and S2 name the part and nothing more; S3's photos do not show it.
2. Drawn as a generic display bracket: a 100 x 60 mm base with two M8 slots, a 100 mm upright with a VESA 75 hole
   square and a 30 mm cable pass, 6 mm plate, and two 45 mm gussets.
""",
    section_suggestion="the corner with a gusset and one base slot: about 50 x 47 x 11 mm on T3, or the upright plate (6 mm) flat",
    print_note="""
At about 100 x 60 x 100 mm the bracket needs about 0.11x to fit the T3 plate whole (its 11 mm build height), or lay
the upright and base as separate 6 mm plates: each is 100 mm long and fits the T3 plate's length, but the upright
(100 mm tall) does not fit its 47 mm width, so print a 47 mm strip of it. The real part is cold-sprayed; AlSi10Mg
is the LPBF stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
