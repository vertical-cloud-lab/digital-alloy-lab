"""ESA / Airbus printed aluminum waveguide filter (monolithic, replaces a two-half machined and bolted filter),
LPBF aluminum (issue 430). The outline (overall length, bar section, end flanges) is scaled from ESA's photo of the
printed filter beside a UK 2-pound coin (28.40 mm), on the S1 article page; the band is not published, so the
interior is a plausible iris-coupled filter in the standard guide (WR-51) that fits inside the measured bar.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Metal 3D printed waveguides proven for telecom satellites", "ESA", "2017-08-21",
           "https://www.esa.int/articles/metal-3d-printed-waveguides-proven-for-telecom-satellites",
           "copyrighted, cited only",
           "monolithic aluminum filter printed by Airbus (UK) on a 3D Systems machine in Belgium; mass cut by 50 %; "
           "three aluminum variants passed vibration, vacuum and temperature tests; the best was silver plated"),
    Source("S2", "WR-51 and WR-75 rectangular waveguides, standard inner sizes (EIA)", "industry standard", "n/a",
           "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)", "standard dimensions (cited only)",
           "WR-51 inner 12.954 x 6.477 mm, the standard guide that fits inside the measured bar"),
    Source("S3", "3D-printed filter (photo on the S1 page: the printed filter beside a UK 2-pound coin)", "ESA", "2017-08",
           "https://media.esa.int/legacy/web/images/esa_multimedia/images/2017/08/3d-printed_filter/17117406-2-eng-GB/203201/"
           "image-thumb__203201__fit_large/3D-printed_filter~-~media--92aa2fb2--query.7ebd7726.webp",
           "copyrighted, cited only (copy in the private cache)",
           "straight square-section bar with a rectangular bolt flange at each end and an embossed part number; the "
           "coin gives the scale"),
    Source("S4", "UK 2-pound coin specification (bimetallic, 28.40 mm diameter)", "The Royal Mint", "n/a",
           "https://www.royalmint.com/discover/uk-coins/coin-design-and-specifications/two-pound-coin/",
           "cited only", "coin diameter 28.40 mm, the scale reference in S3"),
]
# S3 photo (675 x 506 px): coin 119 px across (horizontal, true diameter) -> 4.19 px/mm at the coin's depth;
# coin ellipse 104/119 px -> camera about 29 deg from straight down
d = {
    "coin": Dim(28.40, "S4 (UK 2-pound coin diameter; round, bimetallic, 'TWO POUNDS' on the ring in S3)", "exact"),
    "length": Dim(130.0, "S3 photo scaled from the coin: flange face to flange face 543 px after tilt correction", "+-13"),
    "bar_w": Dim(17.0, "S3 photo scaled from the coin: top face of the bar near the coin's depth, 70-74 px", "+-3"),
    "bar_h": Dim(17.0, "S3 photo scaled from the coin: side face 35 px at about 29 deg view (projection 0.485)", "+-4"),
    "flange": Dim(27.0, "S3 photo: flange about 1.6x the bar in the same view, drawn square", "+-4"),
    "flange_thk": Dim(7.0, "S3 photo: flange top face about 31 px along the axis", "+-2"),
    "wr_a": Dim(12.954, "S2: WR-51 inner width; the real filter's band is not stated (WR-51 is the largest standard guide "
                        "that fits the measured bar with walls of 2 mm)", "assumed"),
    "wr_b": Dim(6.477, "S2: WR-51 inner height", "assumed"),
    "f0": Dim(19.0, "assumed center frequency for WR-51 (Ka-band downlink range)", "assumed", unit="GHz"),
    "n_cav": Dim(8, "plausible: fills the scaled body length with half-wave cavities", "unknown", unit="count"),
    "iris_thk": Dim(1.5, "plausible", "+-0.5"),
    "hole_d": Dim(2.5, "plausible tapped holes (eight seen around the far flange in S3, approximate)", "+-0.5"),
}
L, bw, bh = d["length"].value, d["bar_w"].value, d["bar_h"].value
fs, ft = d["flange"].value, d["flange_thk"].value
a, b = d["wr_a"].value, d["wr_b"].value
t, n = d["iris_thk"].value, int(d["n_cav"].value)
fc = 299.792458 / (2 * a)  # GHz, TE10 cutoff
lam0 = 299.792458 / d["f0"].value
lam_g = lam0 / math.sqrt(1 - (fc / d["f0"].value) ** 2)
Lc = lam_g / 2  # half-guide-wavelength cavity
body = L - 2 * ft
Le = (body - n * Lc - (n + 1) * t) / 2 + ft  # input/output guide length measured from each flange face
wins = [7.0, 5.0, 4.4, 4.2, 4.1, 4.2, 4.4, 5.0, 7.0]  # plausible Chebyshev-like iris windows (n + 1 of them)


# axis along X: width along Y, height along Z
def bx(x0, x1, wy, hz):
    return cq.Workplane("XY").box(x1 - x0, wy, hz, centered=(False, True, True)).translate((x0, 0, 0))


outer = bx(0, L, bw, bh)
for xs in (0, L - ft):
    outer = outer.union(bx(xs, xs + ft, fs, fs))
    pts = [(fs / 2 - 3.5, s * 5.5) for s in (-1, 1)] + [(-(fs / 2 - 3.5), s * 5.5) for s in (-1, 1)] + \
          [(s * 5.5, fs / 2 - 3.5) for s in (-1, 1)] + [(s * 5.5, -(fs / 2 - 3.5)) for s in (-1, 1)]
    outer = outer.cut(cq.Workplane("YZ").workplane(offset=xs - 0.1).pushPoints(pts)
                      .circle(d["hole_d"].value / 2).extrude(ft + 0.2))
void = bx(-1, Le, a, b).union(bx(L - Le, L + 1, a, b))
x = Le
for i in range(n + 1):
    void = void.union(bx(x - 0.01, x + t + 0.01, wins[i], b))
    x += t
    if i < n:
        void = void.union(bx(x, x + Lc, a, b))
        x += Lc
solid = outer.cut(void)

part = Part(
    slug="airbus-esa-printed-aluminum-waveguide-filter",
    name="Airbus / ESA monolithic printed aluminum waveguide filter (outline scaled from ESA's photo; interior plausible)",
    catalog_id="airbus-esa-printed-aluminum-waveguide-filter",
    material="AlSi10Mg", process="LPBF", grade="C",
    grade_reason="the outline is scaled from ESA's photo of the printed filter beside a UK 2-pound coin (28.40 mm, S3, "
                 "S4): length 130 mm (+-10 %), bar about 17 x 17 mm and flanges about 27 mm square and 7 mm thick "
                 "(+-15-25 %, perspective); the band, guide size, cavity count and iris windows are not published and "
                 "are drawn as a plausible WR-51 iris-coupled filter that fits inside the measured bar.",
    sources=S, dims=d,
    plausible=["the interior: guide (WR-51), center frequency, eight half-wave cavities, iris windows and thickness",
               "flange hole count, size and positions; the embossed part number on the bar is not drawn"],
    pins_down=["one straight monolithic aluminum bar with an integral bolt flange at each end, no tuning screws or "
               "bosses on the outside (S3 photo); about 130 mm long, 17 mm square (scaled from the coin, S3, S4)",
               "printed by Airbus (UK) on a 3D Systems machine in Belgium; half the mass of the two-part machined "
               "filter; the best variant was silver plated (S1)"],
    still_guessed=["band and guide size, filter order and irises, wall thickness, flange pattern"],
    min_wall=t, min_hole=d["hole_d"].value, section_axis="z", view=(0.6, -1.4, 0.9),
    role="Passive RF waveguide filter in a telecom satellite's payload: one printed piece replaces two machined halves "
         "plus screws and has half the mass (S1). It bolts into the waveguide run by its end flanges; interior walls "
         "are silver plated after printing.",
    method=f"""
1. Scale from ESA's photo on the S1 page (S3): the coin is a round bimetallic UK 2-pound coin (28.40 mm, S4), 119 px
   across, so 4.19 px/mm at its depth; its ellipse (104/119 px) puts the camera about 29 deg from straight down.
2. Flange face to flange face: 543 px after correcting the image-vertical component for the tilt, so {L:.0f} mm
   (+-10 %; the coin sits near the filter's mid-depth). Bar: top face 70-74 px wide and side face 35 px tall near
   the coin's depth, so about {bw:.0f} x {bh:.0f} mm. Flanges about 1.6x the bar ({fs:.0f} mm square) and {ft:.0f} mm thick.
3. Interior (plausible): WR-51 ({a} x {b} mm), the largest standard guide that fits the bar with 2 mm walls; at an
   assumed {d['f0'].value:.0f} GHz, cutoff {fc:.2f} GHz and guide wavelength {lam_g:.1f} mm give {Lc:.2f} mm half-wave
   cavities; {n} of them with {t} mm irises fill the body, with {Le:.1f} mm input and output guides.
4. Eight tapped holes per flange (about eight are seen around the far flange in S3).
""",
    section_suggestion="the middle four cavities (about 50 mm long), cut at the guide's mid-height, as a 5 mm slab on the T3 plate",
    print_note=f"""
The filter is about {L:.0f} mm long with {fs:.0f} mm square flanges: too long for FT-1's beds at full size. A full-size
slab through the guide's mid-plane (5 mm thick, about 50 mm of the middle cavities) fits the T3 plate (112 x 51 mm,
11 mm builds) and shows the {t} mm iris walls and 4-7 mm windows at 1:1; it checks iris resolution, not RF
performance. As-printed aluminum is rough (about 5-10 um Ra); flight filters are silver plated or smoothed.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
