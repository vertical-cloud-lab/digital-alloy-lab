"""Valve (rocker) cover for the Bundeswehr's multipurpose diesel generators: the worn cast original came back from a
deployment abroad, and WIWeB in Erding scanned it, redesigned it for AM and printed it by laser powder bed fusion in
AlSi10Mg (37 h print, 2 h stress relief, 1 h support grinding). Reconstruction for issue 575 from the photos and CAD
views in the WIWeB and Universitaet der Bundeswehr paper (S1) and the CAD views in 3DPrint.com's report (S2). No
dimension or scale object is published, so the size is an estimate.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Anwendung agiler Entwicklungsprinzipien fuer die Herstellung von Ersatzteilen mit additiven "
                 "Fertigungsverfahren (Metalam 2018)", "WIWeB, Erding, and Institut fuer Technische "
                 "Produktentwicklung, Universitaet der Bundeswehr Muenchen", "2018",
           "https://www.unibw.de/itpe/forschung/additive-fertigung/metalam_2018_01.pdf/@@download/file/Metalam_2018_01.pdf",
           "copyrighted, cited only (figures kept out of the repo)",
           "Abbildung 4 (gasket side of the worn original: rim, two windows, waisted center rib, round boss, thread "
           "inserts); Abbildung 8 (scan-to-CAD views and the five made parts side by side: original, first metal "
           "prototype, two half-scale plastic prototypes, final metal part); page 14 photos (inside and top views of "
           "the original and the printed cover). The text: a valve cover for multipurpose diesel generators, "
           "requested by soldiers on a deployment abroad, AlSi10Mg by SLM"),
    Source("S2", "German Armed Forces 3D Print Obsolete Part", "3DPrint.com", "2018-10-17",
           "https://3dprint.com/227587/german-armed-forces-3d-print-obsolete-part/", "copyrighted, cited only",
           "CAD views of the redesigned cover, including a side view showing its wedge profile; 37 h print, 2 h heat "
           "treatment, 1 h grinding off supports"),
]

d = {
    "width": Dim(190.0, "est.: no scale object or dimension is published. A two-window rocker cover for a small "
                        "multi-cylinder diesel (est.); the 37 h print time (S2) also suits a part of this size in "
                        "AlSi10Mg", "+-30 %", note="sets the scale of the rest"),
    "length": Dim(170.0, "S1 Abbildung 4 and page 14, the outline about 0.9 as long as it is wide", "+-30 %"),
    "corner_r": Dim(22.0, "S1, generously rounded corners in plan", "+-40 %"),
    "front_h": Dim(20.0, "S2 side view, the low end of the wedge about 0.1 of the width", "+-40 %"),
    "back_h": Dim(80.0, "S2 side view and S1 Abbildung 8, the wedge rises to about 0.42 of the width at the back",
                  "+-30 %"),
    "wall": Dim(4.5, "est.: cast-like walls, kept in the AM redesign (S1 page 14 shows similar wall thicknesses)",
                "+-1.5 mm"),
    "rim": Dim(14.0, "S1 Abbildung 4, the frame around the windows about 0.07 of the width", "+-30 %"),
    "window_l": Dim(98.0, "S1, the two windows cover about the front 0.6 of the length", "+-20 %"),
    "rib_w": Dim(16.0, "S1, the center rib at its narrowest", "+-30 %"),
    "boss_od": Dim(34.0, "S1 page 14, the round tube on the rib about 0.18 of the width across", "+-25 %"),
    "boss_id": Dim(22.0, "S1 page 14, its bore about 0.12 of the width", "+-25 %"),
    "bolt_hole": Dim(8.5, "est.: M8 clearance for the cover's hold-down bolts", "+-2 mm"),
    "bolt_boss": Dim(18.0, "S1 page 14, round bosses at the corners", "+-30 %"),
    "lip": Dim(4.0, "S1 Abbildung 4, a gasket lip standing out from the wall at the base", "+-50 %"),
    "lip_t": Dim(4.0, "est.: lip thickness", "+-50 %"),
}
v = lambda k: float(d[k].value)
W, L, R, t = v("width"), v("length"), v("corner_r"), v("wall")
h0, h1 = v("front_h"), v("back_h")
slope = (h1 - h0) / L  # top surface z = h0 + slope * (y + L/2)


def wedge_cut(offset):
    """A big block removing everything above the inclined top plane, lowered by `offset`."""
    big = cq.Workplane("XY").box(4 * W, 4 * L, 4 * h1).translate((0, 0, 2 * h1))
    ang = __import__("math").degrees(__import__("math").atan(slope))
    return big.rotate((0, 0, 0), (1, 0, 0), ang).translate((0, 0, h0 + slope * (L / 2) - offset))


outer = cq.Workplane("XY").rect(W, L).extrude(h1 + 5).edges("|Z").fillet(R).cut(wedge_cut(0))
inner = (cq.Workplane("XY").workplane(offset=-1).rect(W - 2 * t, L - 2 * t).extrude(h1 + 6).edges("|Z")
         .fillet(R - t).cut(wedge_cut(t)))
body = outer.cut(inner)
lip = (cq.Workplane("XY").rect(W + 2 * v("lip"), L + 2 * v("lip")).extrude(v("lip_t")).edges("|Z")
       .fillet(R + v("lip")).cut(cq.Workplane("XY").workplane(offset=-1).rect(W - 1, L - 1).extrude(v("lip_t") + 2)
                                 .edges("|Z").fillet(R)))
body = body.union(lip)

# windows through the inclined top over the front part, either side of the center rib
rim, rib, wl = v("rim"), v("rib_w"), v("window_l")
win_w = (W - 2 * rim - rib) / 2
y0 = -L / 2 + rim
for sx in (-1, 1):
    xc = sx * (rib / 2 + win_w / 2)
    win = (cq.Workplane("XY").center(xc, y0 + wl / 2).rect(win_w, wl).extrude(2 * h1).edges("|Z").fillet(10.0))
    body = body.cut(win)

# the round tube on the rib, from the gasket plane up to the top surface, with its bore
yb = y0 + 0.55 * wl
ztop_b = h0 + slope * (yb + L / 2)
tube = cq.Workplane("XY").center(0, yb).circle(v("boss_od") / 2).extrude(ztop_b + 5).cut(wedge_cut(0))
rib_bar = (cq.Workplane("XY").center(0, y0 + wl / 2).rect(rib, wl + 2).extrude(h1 + 5).cut(wedge_cut(0))
           .cut(cq.Workplane("XY").workplane(offset=-1).rect(rib + 2, wl + 4).extrude(1 + 0.5 * h0)
                .translate((0, y0 + wl / 2, 0))))
body = body.union(tube).union(rib_bar)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(0, yb).circle(v("boss_id") / 2).extrude(h1 + 10))

# corner bolt bosses, drilled through from the top surface to the gasket plane
bx, by = W / 2 - 0.55 * R, L / 2 - 0.55 * R
for sx in (-1, 1):
    for sy in (-1, 1):
        boss = (cq.Workplane("XY").center(sx * bx, sy * by).circle(v("bolt_boss") / 2).extrude(h1 + 5)
                .cut(wedge_cut(0)))
        body = body.union(boss)
        body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(sx * bx, sy * by)
                        .circle(v("bolt_hole") / 2).extrude(h1 + 10))

part = Part(
    slug="bundeswehr-wiweb-diesel-generator-valve-cover-slm-alsi10mg",
    name="Valve cover for the Bundeswehr's multipurpose diesel generators, reverse engineered and printed by LPBF in "
         "AlSi10Mg at WIWeB (2018)",
    catalog_id="bundeswehr-wiweb-diesel-generator-valve-cover-slm-alsi10mg", material="AlSi10Mg",
    process="LPBF (SLM), stress relieved, supports ground off",
    grade="D",
    grade_reason="the shape is read from the paper's photos of the original and the printed cover and from CAD views "
                 "(S1, S2), but no dimension, drawing or scale object is published, so the 190 mm width is an "
                 "estimate (+-30 %) and every other length is a ratio of it.",
    sources=S, dims=d,
    plausible=["the overall size", "a straight wedge from front to back (S2's side view shows the profile, not its "
               "numbers)", "uniform 4.5 mm walls", "four corner bolt bosses in place of the original's exact bolt "
               "pattern", "the inside of the hood (no ribs or baffles drawn)"],
    pins_down=["a cast cover with rounded corners, low at the front and rising to a hood at the back (S1, S2)",
               "two windows through the front part, separated by a center rib that carries a round tube (S1)",
               "printed in AlSi10Mg by LPBF in 37 h, stress relieved for 2 h, supports ground off in 1 h (S2)",
               "made as a functional spare after two half-scale plastic prototypes and two metal prints (S1)"],
    still_guessed=["every absolute size", "the bolt pattern and thread inserts", "what closes the windows (a "
                   "separate lid, est.)", "the generator and engine type"],
    min_wall=t, min_hole=v("bolt_hole"), section_axis="x", view=(1.1, -1.3, 1.0),
    role="Cover over the valve train of the diesel engine in a Bundeswehr multipurpose generator. The worn cast "
         "original was obsolete and not stocked; soldiers on a deployment abroad asked for a replacement, and WIWeB "
         "scanned it, redesigned it for AM and printed it in AlSi10Mg, since metal printing on deployment was not yet "
         "possible (S1, S2).",
    method="""
1. S1's gasket-side photo (Abbildung 4) and its inside and top views (page 14) give the plan: a rounded rectangle
   about 0.9 as long as wide, a frame about 0.07 of the width around two windows, and a center rib carrying a round
   tube. The windows run through the front part; the back part is a closed hood.
2. S2's CAD side view gives the profile: a wedge, low at the front and rising to the back. It is drawn as a plane
   from 0.1 to 0.42 of the width.
3. With no scale in any photo, the width is set at 190 mm (+-30 %), a two-window rocker cover for a small diesel
   (est.). The model is about 0.8 kg in AlSi10Mg; the 37 h print time is consistent with a part of this size.
""",
    section_suggestion="a corner of the cover with its bolt boss, the wall and the lip, about 47 x 47 x 11 mm cut at the gasket plane, on the T3 plate",
    print_note="""
At about 198 x 178 x 80 mm the cover is far larger than FT-1's beds, and its estimated size makes scaled copies of
little use. A full-size piece is the gasket-side corner: the wall, the lip and a corner bolt boss with its hole,
cut 11 mm up from the gasket plane (about 47 x 47 x 11 mm, T3). The real part is AlSi10Mg, FT-1's first powder, so
the piece tests the alloy, the wall and the boss as WIWeB printed them.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
