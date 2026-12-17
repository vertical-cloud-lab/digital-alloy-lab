"""WAAM aluminum keel fin with integral ribs and beams (KM Yachtbuilders with MX3D), 4 m long, 180 kg. Grade D: S1 gives length and mass
only; drawn as a tapered symmetric (NACA 0012) hollow fin with ribs and two spar webs, the skin thickness fitted to 180 kg. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Review of additive manufacturing in marine and offshore applications (Metals 16:596)", "MDPI Metals", "2026-05",
           "https://doi.org/10.3390/met16060596", "CC BY 4.0", "MX3D WAAM aluminum keel, 4 m, 180 kg, integral ribs and beams in place of welded joints"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/commercial-offshore-class/answer.md", "search summary (this repo)", "table row on the keel"),
    Source("S3", "Airfoil NACA 0012 section (open standard definition)", "NACA", "1933", "https://ntrs.nasa.gov/citations/19930091108",
           "US-gov public domain", "symmetric section thickness distribution, used for the fin section"),
]
d = {
    "span": Dim(4000.0, "S1 text: 4 m long (read as the fin's length along its span)", "stated"),
    "mass": Dim(180.0, "S1 text: 180 kg", "stated", unit="kg"),
    "chord_root": Dim(900.0, "est.: root chord about 0.22 of the span, a usual keel fin", "+-30 %"),
    "chord_tip": Dim(500.0, "est.: tip chord", "+-30 %"),
    "tc": Dim(0.12, "S3: NACA 0012 thickness ratio (assumed section)", "+-0.03", unit="ratio"),
    "skin": Dim(14.0, "est.: skin thickness fitted so the model's mass comes near 180 kg (the aluminum alloy is a guess, 5183 class)", "+-40 %"),
    "rib_t": Dim(10.0, "est.: rib thickness", "+-40 %"),
    "n_rib": Dim(9.0, "est.: ribs along the span", "+-3", unit="count"),
    "web_t": Dim(12.0, "est.: two spar webs at 30 % and 65 % of the chord", "+-40 %"),
}
v = lambda k: float(d[k].value)
span, cr, ct, tc, sk = v("span"), v("chord_root"), v("chord_tip"), v("tc"), v("skin")

def naca(c, inset=0.0, n=24):
    """closed NACA 00xx polygon (x along the chord from the leading edge, y thickness), offset inward by `inset` mm (approximate: scaled)."""
    xs = [0.5 * (1 - math.cos(math.pi * i / n)) for i in range(n + 1)]
    yt = lambda x: 5 * tc * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
    up = [(x * c, yt(x) * c) for x in xs]
    lo = [(x * c, -yt(x) * c) for x in reversed(xs[1:-1])]
    pts = up + lo
    if inset:
        cx, cy = 0.4 * c, 0.0
        sx = max(0.1, (c - 2 * inset) / c)
        sy = max(0.1, (tc * c - 2 * inset) / (tc * c))
        pts = [(cx + (x - cx) * sx, y * sy) for x, y in pts]
    return pts

def fin(inset):
    w1 = cq.Workplane("XY").polyline(naca(cr, inset)).close()
    w2 = w1.workplane(offset=span).polyline([(x * ct / cr + (0.0), y * ct / cr) for x, y in naca(cr, inset)]).close()
    return w2.loft(ruled=True) if False else w2.loft(combine=True, ruled=True)

outer = fin(0.0)
# inner void scaled by absolute inset at root; use fixed inset at both ends (fin skin thickness sk)
def fin_inner():
    w1 = cq.Workplane("XY").workplane(offset=40).polyline(naca(cr * (1 - 40 / span * (1 - ct / cr)), sk)).close()
    c2 = ct
    w2 = cq.Workplane("XY").workplane(offset=span - 60).polyline(naca(c2 * 1.0 + (cr - ct) * 60 / span, sk)).close()
    return cq.Workplane("XY").add(cq.Solid.makeLoft([w1.val() if False else w1.wires().val(), w2.wires().val()], True))
void = fin_inner()
s = outer.cut(void)
# ribs and spar webs: fill slices of the void
n = int(v("n_rib"))
fill = None
for k in range(n):
    z = 40 + (span - 140) * k / (n - 1)
    slab = cq.Workplane("XY").workplane(offset=z).rect(2 * cr, 2 * cr).extrude(v("rib_t"))
    fill = slab if fill is None else fill.union(slab)
ribs = fill.intersect(void)
webs = None
for fx in (0.30, 0.65):
    wb = cq.Workplane("XY").workplane(offset=40).center(fx * cr * 0.9, 0).rect(v("web_t"), cr * 0.2).extrude(span - 100)
    webs = wb if webs is None else webs.union(wb)
webs = webs.intersect(void)
SHAPE = s.union(ribs).union(webs).rotate((0, 0, 0), (0, 1, 0), 90)  # span along X for the render

part = Part(
    slug="mx3d-km-yachtbuilders-waam-aluminum-keel", sources=S, dims=d,
    name="WAAM aluminum keel fin with integral ribs and beams (KM Yachtbuilders, MX3D)",
    catalog_id="mx3d-km-yachtbuilders-waam-aluminum-keel",
    material="Al 5183",
    process="WAAM (wire-arc DED)",
    grade="D",
    grade_reason="S1 gives the length (4 m), the mass (180 kg) and the integral ribs and beams; the fin section, chords and skin are drawn as a typical tapered keel fin.",
    plausible=["tapered symmetric NACA 0012 fin, 900 mm root chord and 500 mm tip", "hollow skin of 14 mm fitted to the 180 kg mass with 9 ribs and 2 spar webs",
               "Al 5183-class alloy (S1: grade not published)"],
    pins_down=["4 m long, 180 kg, WAAM aluminum, integral ribs and beams replacing a welded assembly, KM Yachtbuilders and MX3D (S1)"],
    still_guessed=["chord, taper, thickness", "rib and beam layout", "alloy", "whether a bulb or a mounting flange is part of the printed piece"],
    min_wall=10.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.3, -1.0, 0.6),
    role="The keel fin of a sailing yacht, which carries the righting moment; a printed hollow, ribbed fin avoids many welded joints (S1).",
    method="A ruled loft of two NACA 0012 sections (root chord 900 mm, tip 500 mm) over 4,000 mm, an inner loft cut as a void leaving a skin, "
           "nine ribs and two spar webs left inside. S1 does not give a section; the skin thickness was fitted to 180 kg. The STL is tessellated coarsely (4 m part).",
    section_suggestion="a full-size skin-and-rib coupon (about 45 x 14 x 11 mm, cut at the maximum thickness) fits T3; the whole fin at 0.027x fits T3",
    print_note="At 4 m the fin is far beyond FT-1; print the whole fin at 0.027x on T3 (about 108 mm long) or a coupon of the skin-rib junction to test aluminum deposition.",
    notes="S1 says '4 m long'; whether that is the span or the chord length of a long fin is not stated; span is assumed.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.8, angtol=0.3)
