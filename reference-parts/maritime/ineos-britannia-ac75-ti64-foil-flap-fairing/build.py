"""Foil flap fairing printed in Ti-6Al-4V ELI by Renishaw (RenAM 500Q) for INEOS Britannia (37th America's Cup, 2024).
Grade D: Renishaw says the fairings cover the gap between the hydrofoil's wing and its flap, must be strong and hold tight
tolerances, and were built on tapered T-shaped supports (0.3 mm at the part) to stop distortion, but gives no size, so this
is a typical thin curved fairing strip with mounting tabs. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Renishaw brings AM expertise to INEOS Britannia America's Cup team", "Renishaw", "2024",
           "https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395", "copyrighted, cited only",
           "flap fairings cover any gap between the hydrofoil wing and flap; they must be strong and meet tight geometrical tolerances; "
           "T-shaped supports, tapering to 0.3 mm where they touch the part, stiffened them against distortion and snap off; "
           "RenAM 500Q, Ti6Al4V ELI-406; the 7,800 kg yacht flies on hydrofoils whose flaps rotate and extend"),
]
d = {
    "length": Dim(300.0, "est.: one fairing segment along the flap hinge", "+-100 mm"),
    "radius": Dim(25.0, "est.: radius of the flap's nose the fairing wraps", "+-10 mm"),
    "sweep": Dim(150.0, "est.: arc the fairing covers", "+-30", unit="deg"),
    "t": Dim(1.5, "est.: thin, since the support tips were 0.3 mm and the part needed stiffening against distortion", "+-0.5 mm"),
    "n_tabs": Dim(4, "est.: mounting tabs along one edge", "+-2", unit="count"),
    "tab_hole": Dim(4.3, "est.: M4 clearance", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)
Lf, R, sw, t = v("length"), v("radius"), math.radians(v("sweep")), v("t")
a0 = -sw / 2
pts_o = [(R * math.cos(a0 + sw * i / 20), R * math.sin(a0 + sw * i / 20)) for i in range(21)]
pts_i = [((R - t) * math.cos(a0 + sw * i / 20), (R - t) * math.sin(a0 + sw * i / 20)) for i in reversed(range(21))]
prof = cq.Workplane("XY").polyline(pts_o + pts_i).close()
strip = prof.extrude(Lf)
# flat mounting flange along one edge, with tabs
ex, ey = R * math.cos(a0), R * math.sin(a0)
# the flange (3 mm thick below the strip's end) rises 0.5 mm above the strip's outer corner and runs 0.3 mm past it,
# so the two solids overlap; when they only touched along that corner line, the STL had a non-manifold edge there
flange = cq.Workplane("XY").box(12.3, t * 2 + 0.5, Lf, centered=False).translate((ex - 12.0, ey - 2 * t, 0))
body = strip.union(flange)
nt = int(d["n_tabs"].value)
for i in range(nt):
    z = Lf * (i + 0.5) / nt
    body = body.cut(cq.Solid.makeCylinder(v("tab_hole") / 2, 4 * t + 2, cq.Vector(ex - 6.0, ey - 2 * t - 1, z), cq.Vector(0, 1, 0)))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="ineos-britannia-ac75-ti64-foil-flap-fairing", sources=S, dims=d,
    name="Foil flap fairing, INEOS Britannia (AC75): Ti-6Al-4V ELI by LPBF (typical thin curved fairing strip, size est.)",
    catalog_id="ineos-britannia-ac75-ti64-foil-flap-fairing",
    material="Ti-6Al-4V",
    process="LPBF (Renishaw RenAM 500Q), Ti6Al4V ELI-406, on tapered T-shaped supports (0.3 mm at the part) (S1)",
    grade="D",
    grade_reason="S1 says what the fairings do and how they were supported but gives no dimension or photo; the form is a typical thin "
                 "fairing strip wrapping the flap's nose.",
    plausible=["a 300 mm strip of a 25 mm radius arc over 150 degrees, 1.5 mm thick", "a flat mounting flange with four holes along one edge"],
    pins_down=["flap fairings that cover the gap between the hydrofoil's wing and flap, strong and to tight tolerances, printed in "
               "Ti6Al4V ELI on tapered T-shaped supports (S1)"],
    still_guessed=["every dimension and the form", "how many fairings there are"],
    min_wall=1.5, min_hole=4.3,
    section_axis="z", section_at=150.0, view=(1.0, -1.0, 0.7),
    role="Fairing over the gap between a hydrofoil's main wing and its flap, which rotates to change lift; it keeps the flow smooth "
         "across the hinge (S1).",
    method="Only the purpose is published. A thin strip wraps an assumed 25 mm flap nose over 150 degrees, with a flat flange and four "
           "holes for fixing it to the wing.",
    section_suggestion="none cut: a guessed shape (grade D); a short length of the arc (31 x 51 mm) is just wider than T3's 47 mm, so it would fit at 0.9x and test the 1.5 mm skin at about 1.4 mm",
    print_note="31 x 51 x 300 mm: the whole part fits FT-1 only at 0.36x on T3. A guessed shape (grade D), so no print piece is cut until better geometry turns up.",
    notes="Hydrofoils carry the whole 7,800 kg yacht at up to 50 knots (S1), so the fairing sees fast seawater flow; S1 does not say "
          "how many fairings there are or which boat they sailed on.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
