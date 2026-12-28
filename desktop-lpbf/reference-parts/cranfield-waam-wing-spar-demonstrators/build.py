"""Cranfield WAAM titanium wing spar demonstrator (1.2 m, designed by BAE Systems, built in 37 h; not flown).
Reconstruction for issue 430, grade C: the outline (a straight lower flange, a wavy upper flange that tapers toward
one end, six stiffeners, all deposited as walls on a plate that forms the web) is scaled from the face-on photo of
the spar on its substrate plate (S5) using the stated 1.2 m length. Wall standoff and web thickness are estimates.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import DENSITY, Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "WAAMMat", "Cranfield University", "unknown", "https://www.cranfield.ac.uk/case-studies/waammat",
           "copyrighted, cited only", "stated lengths: 1.2 m titanium and over 2.5 m aluminum demonstrators"),
    Source("S2", "Wire + Arc Additive Manufacturing (review)", "Materials Science and Technology 32(7):641-647 "
           "(Cranfield University)", "2016", "https://doi.org/10.1179/1743284715Y.0000000073",
           "CC BY 4.0 (not reached: publisher, CORE and Cranfield's repository refused the runner)",
           "1.2 m, about 20 kg Ti-6Al-4V wing spar (via search summary, unverified)"),
    Source("S4", "Directed energy deposition (DED) process: state of the art", "International Journal of Precision "
           "Engineering and Manufacturing-Green Technology", "2021", "https://doi.org/10.1007/s40684-020-00302-7",
           "copyrighted, cited only", "Ti-6Al-4V wing spar about 1.2 x 0.2 m and about 17 kg (as quoted in the "
           "catalog row; not reread here)"),
    Source("S5", "Research at Cranfield yields large scale 3D printing metal process", "3D Printing Industry",
           "2014-01-02", "https://3dprintingindustry.com/news/research-cranfield-yields-large-scale-3d-printing-metal-process-21754/",
           "copyrighted, cited only",
           "text: 1.2 m titanium spar section designed by BAE Systems engineers, WAAM, built in 37 hours; photo (492 x "
           "277 px) of the spar face-on on its substrate plate, from which the outline is scaled"),
]
PX = 1200.0 / 466.0  # mm per px: the spar spans 466 px in S5's photo (the stated 1.2 m)


def X(px):
    return round((px - 13) * PX, 1)


def Z(py):
    return round((249 - py) * PX, 1)


d = {
    "length": Dim(1200.0, "S1, S5 (stated 1.2 m); 466 px in S5's photo", "+-30 mm",
                  note="sets the photo scale, 2.58 mm/px"),
    "h_left": Dim(Z(186), "S5 photo, 63 px from the lower flange's bottom to the upper flange's top at the left end",
                  "+-10 mm", note="S4 quotes about 0.2 m for the overall size (plate included, est.)"),
    "h_right": Dim(Z(208), "S5 photo, 41 px at the right end (the spar tapers)", "+-10 mm"),
    "flange_w": Dim(round(8 * PX), "S5 photo, flanges about 8 px wide as deposited", "+-40 %"),
    "stiff_w": Dim(15.0, "S5 photo, stiffeners about 6 px wide", "+-40 %"),
    "n_stiff": Dim(6, "S5 photo", "exact", unit="count"),
    "standoff": Dim(45.0, "est.: wall height off the plate, chosen so the mass comes near S4's 17 kg", "+-15 mm"),
    "web_t": Dim(8.0, "est.: the substrate plate kept as the web", "+-4 mm"),
}
v = lambda k: float(d[k].value)  # noqa: E731
# upper flange's top edge, read at points along the photo (px, py) and joined by a Catmull-Rom curve
TOP = [(13, 186), (50, 185), (100, 188), (178, 198), (256, 193), (350, 198), (410, 208), (479, 208)]
TOPMM = [(X(a), Z(b)) for a, b in TOP]
d["top_profile"] = Dim(str(TOPMM), "S5 photo, upper flange top edge at 8 stations (x, z mm)", "+-8 mm", unit="mm")


def catmull(pts, n=12):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)))
    out.append(pts[-1])
    return out


top = catmull(TOPMM)
L, fw, so, wt = v("length"), v("flange_w"), v("standoff"), v("web_t")


def z_top(x):
    for (x0, z0), (x1, z1) in zip(top[:-1], top[1:]):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / max(x1 - x0, 1e-9)
    return top[-1][1]


def plane_poly(pts, y0, y1):
    """Polygon in the spar plane (X, Z), from y0 to y1 along Y (the standoff off the plate)."""
    return cq.Workplane("XZ").workplane(offset=-y0).polyline(pts).close().extrude(-(y1 - y0))


web = plane_poly([(0, 0), (L, 0)] + top[::-1], -wt, 0.5)
lower = plane_poly([(0, 0), (L, 0), (L, fw), (0, fw)], 0, so)
upper = plane_poly(top + [(x, z - fw) for x, z in top[::-1]], 0, so)
body = web.union(lower).union(upper)
for px in (37, 100, 178, 256, 350, 435):  # S5 photo, stiffener positions
    x = X(px)
    zt = z_top(x) - fw + 1
    body = body.union(plane_poly([(x - v("stiff_w") / 2, fw - 1), (x + v("stiff_w") / 2, fw - 1),
                                  (x + v("stiff_w") / 2, zt), (x - v("stiff_w") / 2, zt)], 0, so))
SHAPE = cq.Workplane("XY").add(body.val())
mass_kg = body.val().Volume() * DENSITY["Ti-6Al-4V"] / 1e6
d["model_mass"] = Dim(round(mass_kg, 1), "model volume x 4.43 g/cm3", "+-30 %", unit="kg",
                      note="S4 quotes about 17 kg, S2 (unverified) about 20 kg")

part = Part(
    slug="cranfield-waam-wing-spar-demonstrators", sources=S, dims=d,
    name="Cranfield WAAM titanium wing spar demonstrator (1.2 m, BAE Systems design, 2014)",
    catalog_id="cranfield-waam-wing-spar-demonstrators",
    material="Ti-6Al-4V",
    process="WAAM (wire + arc DED)",
    grade="C",
    grade_reason="the outline (straight lower flange, wavy upper flange tapering from about 160 to 105 mm deep, six "
                 "stiffeners) is scaled from a face-on photo of the spar on its substrate plate (S5) using the stated "
                 "1.2 m length; the wall standoff (45 mm) and the 8 mm web left from the plate are estimates, chosen "
                 "so the mass comes near the quoted 17 kg (S4).",
    plausible=["the web: the substrate plate kept between the flanges, 8 mm thick", "45 mm standoff of the deposited "
               "walls off the plate", "square-ended stiffeners (the photo shows flared T ends)",
               "the over-2.5 m aluminum demonstrator is not drawn"],
    pins_down=["1.2 m length (stated)", "the outline in the plane of the plate: a straight lower flange, an upper "
               "flange that waves and tapers from about 160 mm deep at one end to about 105 mm at the other, and six "
               "stiffeners (S5 photo, +-10 mm)", "built as walls on a plate, in 37 hours, to a BAE Systems design (S5)"],
    still_guessed=["wall standoff and web thickness", "the machined final section", "flange widths (+-40 %)"],
    min_wall=v("web_t"),
    min_hole=None,
    section_axis="x", section_at=600.0,
    view=(0.35, 1.0, 0.45),
    role="A wing-spar section designed by BAE Systems engineers and built in titanium by Cranfield University's "
         "wire + arc additive manufacturing in 37 hours (2014): one of the WAAMMat program's demonstrators of large "
         "structural parts deposited as walls on a plate; a research demonstration, not flown (S1, S5).",
    method="""
1. S5's photo shows the spar face-on on its substrate plate. Its length, 466 px, is the stated 1.2 m (S1, S5), so
   2.58 mm/px.
2. Read off the photo: a straight lower flange; an upper flange whose top edge sits 63 px (162 mm) above the lower
   flange's bottom at one end, waves, and falls to 41 px (106 mm) at the other end; flanges about 8 px (21 mm)
   wide; six stiffeners about 6 px (15 mm) wide.
3. The walls are drawn 45 mm proud of an 8 mm web left from the plate, both estimates; the model then weighs about
   the 17 kg quoted in S4.
""",
    section_suggestion="a full-size 11 mm-tall slice of the spar's cross section at one stiffener (web, both flanges, "
                       "about 165 x 53 mm) cut to 104 mm, or one flange with the web, on the T3 plate",
    print_note="""
At 1.2 m the spar is 11x the T3 plate's length. Print a full-size slice through a flange and the web (21 mm wall on
an 8 mm web, 11 mm tall) on the T3 plate, or the whole outline at 0.09x lying flat (walls under 2 mm). WAAM walls
are machined after deposition, so an LPBF print only stands in for the geometry.
""",
)
if __name__ == "__main__":
    print(f"model mass {mass_kg:.1f} kg in Ti-6Al-4V")
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
