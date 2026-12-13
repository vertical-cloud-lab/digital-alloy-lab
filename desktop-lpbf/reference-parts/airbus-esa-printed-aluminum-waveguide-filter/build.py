"""ESA / Airbus printed aluminum waveguide filter (monolithic, replaces a two-half machined and bolted filter),
LPBF AlSi10Mg (issue 430). Band and size are NOT published: drawn as a plausible Ku-band (WR-75) five-cavity
iris-coupled filter. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Metal 3D printed waveguides proven for telecom satellites", "ESA", "2017-08-21",
           "https://www.esa.int/Our_Activities/Space_Engineering_Technology/Metal_3D-printed_waveguides_proven_for_telecom_satellites",
           "copyrighted, cited only (photo not used)",
           "monolithic aluminum filter printed by Airbus (UK) on a 3D Systems machine in Belgium; mass cut by 50 %; "
           "three aluminum variants passed vibration, vacuum and temperature tests; the best was silver plated"),
    Source("S2", "WR-75 rectangular waveguide, standard inner size 19.05 x 9.525 mm (EIA)", "industry standard", "n/a",
           "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)", "standard dimensions (cited only)",
           "inner cross-section assumed for a Ku-band filter"),
]
d = {
    "wr_a": Dim(19.05, "WR-75 inner width (standard); band of the real filter not stated (assumed Ku)", "assumed"),
    "wr_b": Dim(9.525, "WR-75 inner height (standard)", "assumed"),
    "n_cav": Dim(5, "plausible order of a channel filter", "unknown", unit="count"),
    "cav_len": Dim(16.5, "half a guide wavelength at 12 GHz in WR-75 (derived: lambda_g = 33.1 mm)", "+-1.5"),
    "iris_thk": Dim(2.0, "plausible", "+-0.5"),
    "iris_w": Dim(0.0, "windows 9.0 / 6.5 / 5.8 / 5.8 / 6.5 / 9.0 mm, a typical Chebyshev pattern (plausible)", "unknown", unit="-"),
    "end_guide": Dim(10.0, "plausible", "+-3"),
    "wall": Dim(1.2, "plausible printed wall; real wall not published", "+-0.4"),
    "flange": Dim(38.0, "assumed square flange for WR-75 (UBR120-like), 4 bolt holes", "assumed"),
    "flange_thk": Dim(4.0, "assumed", "+-1"),
}
a, b = d["wr_a"].value, d["wr_b"].value
Lc, t, Le, w = d["cav_len"].value, d["iris_thk"].value, d["end_guide"].value, d["wall"].value
wins = [9.0, 6.5, 5.8, 5.8, 6.5, 9.0]
n = int(d["n_cav"].value)
total = 2 * Le + n * Lc + (n + 1) * t
fs, ft = d["flange"].value, d["flange_thk"].value
# axis along X: width a along Y, height b along Z
def bx(x0, x1, wy, hz):
    return cq.Workplane("XY").box(x1 - x0, wy, hz, centered=(False, True, True)).translate((x0, 0, 0))

void = bx(-ft - 1, Le, a, b).union(bx(total - Le, total + ft + 1, a, b))
x = Le
for i in range(n + 1):
    void = void.union(bx(x - 0.01, x + t + 0.01, wins[i], b))
    x += t
    if i < n:
        void = void.union(bx(x, x + Lc, a, b))
        x += Lc
outer = bx(-ft, total + ft, a + 2 * w, b + 2 * w)
for xs, sgn in ((-ft, 1), (total, 1)):
    f = bx(xs, xs + ft, fs, fs)
    outer = outer.union(f)
    # four bolt holes through the flange
    outer = outer.cut(cq.Workplane("YZ").workplane(offset=xs - 0.1)
                      .pushPoints([(14, 14), (-14, 14), (14, -14), (-14, -14)]).circle(2.2).extrude(ft + 0.2))
solid = outer.cut(void)
# tuning-screw bosses on top of each cavity (typical, plausible)
x = Le + t
for i in range(n):
    boss = cq.Workplane("XY").workplane(offset=b / 2).center(x + Lc / 2, 0).circle(4.0).extrude(w + 3.0)
    solid = solid.union(boss)
    solid = solid.cut(cq.Workplane("XY").workplane(offset=b / 2 - 0.1).center(x + Lc / 2, 0).circle(1.6).extrude(w + 3.2))
    x += Lc + t

part = Part(
    slug="airbus-esa-printed-aluminum-waveguide-filter",
    name="Airbus / ESA monolithic printed aluminum waveguide filter (plausible Ku-band WR-75, five cavities)",
    catalog_id="airbus-esa-printed-aluminum-waveguide-filter",
    material="AlSi10Mg", process="LPBF", grade="D",
    grade_reason="S1 gives no band, size or photo-scalable dimension; this is a plausible WR-75 iris-coupled filter "
                 "of the type described (one piece, no fasteners).",
    sources=S, dims=d,
    plausible=["the band (Ku), the guide (WR-75), five cavities, iris windows, tuning bosses, flange size",
               "everything except: aluminum, one monolithic piece, no fasteners, about half the mass of the machined version"],
    pins_down=["the part is one piece in aluminum, printed by laser powder-bed fusion (S1)",
               f"in WR-75 at 12 GHz a half-guide-wavelength cavity is {Lc} mm (cutoff 7.87 GHz, lambda_g = 33.1 mm)"],
    still_guessed=["band, guide size, order, iris pattern, wall thickness, flange and mount", "the silver plating (not modeled)"],
    min_wall=w, min_hole=3.2, section_axis="z", view=(0.6, -1.4, 0.9),
    role="Passive RF filter in a telecom satellite's payload: one printed piece replaces two machined halves plus "
         "screws and has half the mass. Interior walls are silver plated after printing.",
    method=f"""
1. The ESA page names no band and gives no size, so the inner cross-section is assumed WR-75 (19.05 x 9.525 mm), the
   usual Ku-band guide; flanges assumed 38 mm square with four bolt holes.
2. Five rectangular cavities of {Lc} mm (half a guide wavelength at 12 GHz) separated by 2 mm iris walls whose windows
   narrow toward the middle (9.0, 6.5, 5.8, 5.8, 6.5, 9.0 mm), and 10 mm input and output guides.
3. 1.2 mm outer wall, a tuning-screw boss on each cavity, bolt flanges at both ends.
""",
    section_suggestion="the middle three cavities (about 50 mm long), cut along the guide's mid-height, as a 5 mm slab on the T3 plate",
    print_note=f"""
Whole filter is about {total + 2 * ft:.0f} mm long, {fs:.0f} mm across the flanges and {fs:.0f} mm tall: it fits the T3 plate
(112 x 51 mm) lying along its length but not the 11 mm height, so print it in a rotated orientation only at about
0.3 scale (build height 11 mm: flange stack 38 mm becomes 11 mm). At 0.3 scale the WR-75 guide becomes 5.7 x 2.9 mm,
which would be an RF filter for about 40 GHz (frequency scales as 1/size), and irises 0.6 mm: at FT-1's limit.
Full-size option: a slab through the guide's mid-plane (a half-filter) 5 mm thick shows the iris geometry at 1:1 and
fits the T3 plate; it checks the iris wall resolution but is not an RF part. Aluminum as printed has about 5-10 um
Ra; real filters are silver plated or smoothed.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
