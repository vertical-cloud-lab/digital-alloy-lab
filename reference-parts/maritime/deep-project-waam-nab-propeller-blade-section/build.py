"""WAAM nickel aluminum bronze propeller blade section from the UK D.E.E.P. (Digitally Enabled Efficient Propeller)
feasibility project (Enki Marine, Stone Marine Propulsion, DEEP Manufacturing, TWI, Newcastle University; April 2026),
as printed: a tapered airfoil-section shell with two cells. Grade D: no dimension is published; the shape (two-cell
hollow section, chord growing with height) is read from DEEP Manufacturing's photo, and the size is scaled from the
welding torch's gas nozzle, a weak reference. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "D.E.E.P. project completes WAAM 3D printed marine propeller blade section", "3D Printing Industry", "2026-04-29",
           "https://3dprintingindustry.com/news/d-e-e-p-project-completes-waam-3d-printed-marine-propeller-blade-section-advancing-digitally-enabled-propulsion-systems-251088/",
           "copyrighted, cited only",
           "NAB blade section by WAAM in a seven-month Innovate UK feasibility project; photo 1 (DEEP Manufacturing): the as-printed "
           "section on the robot cell's table, open top showing two cells; photo 2: close-up of the layered and machined surfaces"),
]
d = {
    "H": Dim(430.0, "est.: S1 photo 1, about 305 px tall at about 1.4 mm/px, scaled from the torch's gas nozzle (about 15 px, taken "
                    "as 22 mm); the nozzle is not at the part's depth", "+-35 %"),
    "c_top": Dim(575.0, "S1 photo 1: top section about 410 px wide", "+-35 %"),
    "c_bot": Dim(420.0, "S1 photo 1: bottom about 300 px wide (the chord grows with height)", "+-35 %"),
    "t_c": Dim(0.16, "est.: thickness-to-chord ratio of an inner-radius propeller blade section (the top is seen nearly edge-on)", "+-0.04", unit=""),
    "wall": Dim(11.0, "S1 photo 1: the walls at the open top about 8 px thick", "+-5 mm"),
    "web_x": Dim(0.45, "S1 photo 1: one internal web near mid-chord divides the section into two cells", "+-0.1", unit="of chord"),
}
v = lambda k: float(d[k].value)


def airfoil(c, t, z, n=18, x_ref=0.4):
    """Closed periodic spline of a NACA 4-digit-type symmetric section of chord c and thickness t at height z, centered on x_ref c."""
    xs = [0.5 * (1 - math.cos(math.pi * i / n)) for i in range(n + 1)]
    yt = lambda x: 5 * (t / c) * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
    up = [((x - x_ref) * c, yt(x) * c) for x in reversed(xs)]   # TE -> LE on the back
    lo = [((x - x_ref) * c, -yt(x) * c) for x in xs[1:-1]]      # LE -> TE on the face, endpoints left out
    pts = [cq.Vector(px, py, z) for px, py in up + lo]
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(pts, periodic=True)])


H, w, tc = v("H"), v("wall"), v("t_c")
cb, ct = v("c_bot"), v("c_top")
outer = cq.Solid.makeLoft([airfoil(cb, tc * cb, 0.0), airfoil(ct, tc * ct, H)], True)
# inner cavity: the same section scaled in (3 walls kept at the narrow ends, 1 wall on the sides), open at both ends
ci = lambda c: c - 6 * w
ti = lambda c: tc * c - 2 * w
inner = cq.Solid.makeLoft([airfoil(ci(cb), ti(cb), -1.0, x_ref=0.4), airfoil(ci(ct), ti(ct), H + 1.0, x_ref=0.4)], True)
web_x = (v("web_x") - 0.4)
web = cq.Workplane("XY").add(cq.Solid.makeLoft([
    cq.Wire.makePolygon([cq.Vector(web_x * cb - w / 2, -cb, -2.0), cq.Vector(web_x * cb + w / 2, -cb, -2.0), cq.Vector(web_x * cb + w / 2, cb, -2.0), cq.Vector(web_x * cb - w / 2, cb, -2.0)], close=True),
    cq.Wire.makePolygon([cq.Vector(web_x * ct - w / 2, -ct, H + 2.0), cq.Vector(web_x * ct + w / 2, -ct, H + 2.0), cq.Vector(web_x * ct + w / 2, ct, H + 2.0), cq.Vector(web_x * ct - w / 2, ct, H + 2.0)], close=True)], True))
# the web splits the cavity into two cells; cutting the cells out of the outer loft (rather than adding the web to the
# shell) keeps the solid clean: the earlier union gave a solid whose OCC volume was below the shell's alone
cells = cq.Workplane("XY").add(inner).cut(web)
SHAPE = cq.Workplane("XY").add(outer).cut(cells)

part = Part(
    slug="deep-project-waam-nab-propeller-blade-section", sources=S, dims=d,
    name="WAAM nickel aluminum bronze propeller blade section, as printed (UK D.E.E.P. project: Enki Marine, Stone Marine Propulsion, DEEP Manufacturing)",
    catalog_id="deep-project-waam-nab-propeller-blade-section",
    material="NAB (C95800)",
    process="WAAM (wire-arc DED), as printed; partly machined in S1's close-up",
    grade="D",
    grade_reason="no dimension is published; the shape is read from S1's photo and the size is scaled from the welding torch's gas "
                 "nozzle, which is not at the part's depth.",
    plausible=["NACA-type symmetric sections (a propeller section is cambered)", "straight, untwisted taper between two sections",
               "size from the torch nozzle (scales every length)"],
    pins_down=["an upright, hollow airfoil-section shell with one internal web (two cells), chord growing with height, printed in NAB "
               "by WAAM (S1 photo 1)", "seven-month Innovate UK feasibility project, completed April 2026; next a full-size propeller (S1)"],
    still_guessed=["size", "section shape, camber and twist", "wall thickness"],
    min_wall=11.0, min_hole=None,
    section_axis="z", section_at=215.0, view=(0.8, -1.0, 0.9),
    role="Demonstrator: a section of a propeller blade printed in NAB by WAAM to show the process for next-generation propellers with "
         "lower emissions and radiated noise (S1).",
    method="Outer and inner lofts between two NACA-type sections (chord 420 mm at the bottom, 575 mm at the top, 16 % thick); the inner "
           "loft keeps one wall on the sides and three at the narrow ends, and a web near mid-chord splits the cavity into two cells, as "
           "the open top in S1's photo shows. The photo has no known size: the torch's gas nozzle (about 15 px, taken as 22 mm) gives "
           "about 1.4 mm/px, so the section is about 430 mm tall and 575 mm across at the top. The nozzle hangs behind the part, so this "
           "scale may be off by a third.",
    section_suggestion="a full-size 108 x 47 x 11 mm slab through the trailing-edge wall and the web fits T3",
    print_note="At about 0.58 x 0.43 m the section fits FT-1 only at about 0.1x. A full-size T3 slab across the 11 mm wall and the web "
               "compares LPBF NAB with the WAAM walls, including the wall-to-web junction.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
