"""University of Maryland IN718 manifold-microchannel gas-to-gas heat exchanger core (DMLS by Proto Labs), 66 x 74 x
27 mm, 211 g. Reconstruction for issue 578 (grade B): Zhang's dissertation (S1) tabulates the overall size and mass, the
two manifold-microchannel layers, the fin, channel, base and manifold-wall sizes, the channel counts and the flow
lengths, and says the hot-side fins lean at 45 degrees and the manifold channels taper. The microchannel height, the
manifold channel widths and the order of the layers are not in its text and are estimates, set so the model weighs
what the table says. The four welded headers are not modeled. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design and performance characterization of an additively-manufactured heat exchanger for high "
           "temperature applications (PhD dissertation, X. Zhang)", "University of Maryland (DRUM 1903/21697)", "2018",
           "https://drum.lib.umd.edu/items/bf38c64e-2241-46e9-b544-028830f329e3", "copyrighted, cited only",
           "Table 6-3 (p. 83): subscale core 66.0 x 27.0 x 74.0 mm, 211 g; per side fin thickness 0.180 / 0.165 mm, "
           "channel width 0.390 / 0.340 mm, base 0.250 mm, 72 / 138 microchannels, manifold wall 0.500 mm (hot / cold); "
           "Tables 5-4 and 9-6: hot flow length 59 mm, cold 70 mm, no-flow 26-27 mm, 2 manifold-microchannel layers, "
           "cross flow, 2.0 kW; hot fins inclined 45 degrees, tapered manifold channels (sec. 6.2, 6.5); built by Proto "
           "Labs in IN718 in 36 h, leak-free at 110 psig (sec. 6.6); four printed headers welded on, 1 in tube outlets "
           "(ch. 8); tested at 600 C. Full text read through the Internet Archive's copy of DRUM's extracted text"),
    Source("S2", "An additively manufactured metallic manifold-microchannel heat exchanger for high temperature "
           "applications", "Applied Thermal Engineering 143, 899-908 (Zhang, Tiwari, Shooshtari, Ohadi)", "2018", "",
           "copyrighted, cited only", "journal version of S1's design and tests (not read)"),
    Source("S3", "Experimental characterization of an additively manufactured Inconel 718 heat exchanger for "
           "high-temperature applications", "Energies 16, 4156 (University of Maryland)", "2023",
           "https://doi.org/10.3390/en16104156", "CC BY 4.0", "the larger successor unit; confirms the inclined fins"),
    Source("S4", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)",
           "nitrogen at 600 C and air at 38 C, 25 % more heat-transfer density than an optimized plate-fin exchanger at "
           "equal COP"),
]
d = {
    "core_x": Dim(66.0, "S1 Table 6-3 (L)", "+-0.2"),
    "core_y": Dim(74.0, "S1 Table 6-3 (H)", "+-0.2"),
    "core_z": Dim(27.0, "S1 Table 6-3 (W; the no-flow direction, 26-27 mm in Tables 5-4 and 9-6)", "+-0.2"),
    "mass": Dim(211.0, "S1 Table 6-3 (as built +1 %, Table 6-4)", "+-2", unit="g"),
    "hot_len": Dim(59.0, "S1 Tables 5-4, 9-6 (hot flow length: the span of the 72 hot channels)", "+-1"),
    "cold_len": Dim(70.0, "S1 Tables 5-4, 9-6 (cold flow length: the span of the 138 cold channels)", "+-1"),
    "n_layer": Dim(2, "S1 Tables 5-4, 9-6 (manifold-microchannel layers)", "0", unit="count"),
    "hot_fin": Dim(0.180, "S1 Table 6-3 (as built 12-13 % thicker)", "+-0.02"),
    "hot_chn": Dim(0.390, "S1 Table 6-3 (as built 3.5-4 % narrower)", "+-0.02"),
    "hot_n": Dim(72, "S1 Table 6-3", "0", unit="count"),
    "hot_tilt": Dim(45.0, "S1 sec. 6.2 and 6.5 (hot-side fins inclined at 45 degrees; cold-side fins vertical)", "0", unit="deg"),
    "cold_fin": Dim(0.165, "S1 Table 6-3", "+-0.02"),
    "cold_chn": Dim(0.340, "S1 Table 6-3", "+-0.02"),
    "cold_n": Dim(138, "S1 Table 6-3", "0", unit="count"),
    "base": Dim(0.250, "S1 Table 6-3 (microchannel base per side, so a 0.5 mm separating sheet, sec. 6.7)", "+-0.02"),
    "mnd_wall": Dim(0.500, "S1 Table 6-3 (manifold wall, both sides)", "+-0.05"),
    "chn_h": Dim(1.0, "est.: microchannel height (in S1's Fig. 6-10, not in its text)", "+-0.5"),
    "mnd_pitch": Dim(10.0, "est.: nominal width of one inlet and one outlet manifold channel with their walls, adjusted "
                           "to fill each side (the widths are in S1's Fig. 6-10, not its text)", "+-3"),
    "mnd_taper": Dim(0.6, "est.: across the channel field an inlet channel narrows to 0.6 of its entry width while its "
                          "outlet neighbor widens to match; S1 says only that the manifold channels taper", "+-0.2", unit="-"),
    "skin": Dim(0.5, "est.: outer walls, as thin as the stated 0.5 mm manifold walls; thicker skins and a solid frame put "
                     "the model far above the stated 211 g", "+-0.3"),
    "hot_mnd_h": Dim(6.0, "est.: hot manifold height (one per layer, on the outside); the cold manifold takes the rest", "+-1.5"),
}
X, Y, Z = d["core_x"].value, d["core_y"].value, d["core_z"].value
HL, CL = d["hot_len"].value, d["cold_len"].value
x_a, x_b = (X - HL) / 2, (X + HL) / 2  # heat-transfer region in x
y_a, y_b = (Y - CL) / 2, (Y + CL) / 2  # and in y
ch, sk, hm, wall, base = d["chn_h"].value, d["skin"].value, d["hot_mnd_h"].value, d["mnd_wall"].value, d["base"].value
ct = math.tan(math.radians(d["hot_tilt"].value))
# stack along z (bottom to top), layer 1 then layer 2 mirrored about the shared cold manifold:
# skin | hot manifold | hot channels | sheet | cold channels | cold manifold (shared) | cold channels | sheet | hot channels | hot manifold | skin
z_hm1 = sk
z_hc1 = z_hm1 + hm
z_cc1 = z_hc1 + ch + 2 * base
z_cm = z_cc1 + ch
z_cc2 = Z - sk - hm - ch - 2 * base - ch
cm_h = z_cc2 - z_cm
z_hc2 = z_cc2 + ch + 2 * base
z_hm2 = z_hc2 + ch
E = 0.05  # manifold channels reach this far into the channel layer so the two cuts don't share a face


def hot_channels(z0, up):
    """72 hot microchannels along y, fins leaning 45 degrees: parallelogram sections in xz, extruded y_a..y_b."""
    w = d["hot_chn"].value / math.cos(math.radians(d["hot_tilt"].value))
    p = (d["hot_chn"].value + d["hot_fin"].value) / math.cos(math.radians(d["hot_tilt"].value))
    n = int(d["hot_n"].value)
    x0 = (X - (n * p + ch * ct)) / 2
    sols = []
    for i in range(n):
        xa = x0 + i * p
        pts = [(xa, z0), (xa + w, z0), (xa + w + ch * ct, z0 + ch), (xa + ch * ct, z0 + ch)] if up else \
              [(xa + ch * ct, z0), (xa + w + ch * ct, z0), (xa + w, z0 + ch), (xa, z0 + ch)]
        sols.append(cq.Workplane("XZ").polyline(pts).close().extrude(-(y_b - y_a)).translate((0, y_a, 0)).val())
    return cq.Compound.makeCompound(sols)


def cold_channels(z0):
    """138 cold microchannels along x, vertical fins, spanning x_a..x_b."""
    p = d["cold_chn"].value + d["cold_fin"].value
    n = int(d["cold_n"].value)
    y0 = (Y - n * p) / 2 + d["cold_fin"].value / 2
    return cq.Compound.makeCompound([cq.Solid.makeBox(x_b - x_a, d["cold_chn"].value, ch, cq.Vector(x_a, y0 + i * p, z0))
                                     for i in range(n)])


def manifolds(along, z0, h):
    """Tapered inlet/outlet manifold channels with 0.5 mm walls. along='x': hot side (channels run along x across the
    y extent of the channel field, inlets open at x=0, outlets at x=X); along='y': cold side."""
    span = (Y if along == "x" else X) - 2 * sk  # the channels fill the side out to the skin walls
    run0, run1, L = (x_a, x_b, X) if along == "x" else (y_a, y_b, Y)
    npair = max(1, round((span + wall) / d["mnd_pitch"].value))
    P = (span + wall) / npair
    s0 = sk
    wsum = P - 2 * wall
    w1 = wsum / (1 + d["mnd_taper"].value)
    w2 = wsum - w1
    sols = []
    for k in range(npair):
        c = s0 + k * P
        # inlet: open at the face at 0, width w1 up to run0, tapering to w2 at run1, closed by a skin-thick end wall;
        # outlet: the mirror, closed near 0 and open at the face at L
        inlet = [(0.0, c), (L - sk, c), (L - sk, c + w2), (run1, c + w2), (run0, c + w1), (0.0, c + w1)]
        o0 = c + w1 + wall  # outlet's lower edge up to run0
        o1 = c + w2 + wall  # from run1 on
        outlet = [(sk, o0), (run0, o0), (run1, o1), (L, o1), (L, c + P - wall), (sk, c + P - wall)]
        for poly in (inlet, outlet):
            pts = poly if along == "x" else [(v, u) for u, v in poly]
            sols.append(cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(h).val())
    return cq.Compound.makeCompound(sols)


core = cq.Workplane("XY").box(X, Y, Z, centered=False)
for tool in (hot_channels(z_hc1, True), hot_channels(z_hc2, False), cold_channels(z_cc1), cold_channels(z_cc2),
             manifolds("x", z_hm1, hm + E), manifolds("x", z_hm2 - E, hm + E), manifolds("y", z_cm - E, cm_h + 2 * E)):
    core = core.cut(cq.Workplane().add(tool))

part = Part(
    slug="umd-in718-manifold-microchannel-hx",
    name="UMD IN718 manifold-microchannel gas-to-gas heat exchanger core (DMLS), 66 x 74 x 27 mm, 211 g",
    catalog_id="umd-in718-manifold-microchannel-hx",
    material="IN718",
    process="LPBF (DMLS, Proto Labs)",
    grade="B",
    grade_reason="S1's tables state the core's size and mass, the two manifold-microchannel layers, the fin, channel, "
                 "base and manifold-wall sizes, the channel counts and the flow lengths, and its text gives the 45 "
                 "degree hot fins and the tapered manifolds. The microchannel height, the manifold channel widths and "
                 "pitch and the order of the layers are in a figure not seen and are estimates; the skins and manifold "
                 "heights are set so the model weighs the stated 211 g.",
    sources=S,
    dims=d,
    plausible=["1.0 mm tall microchannels on both sides",
               "manifold channels in inlet / outlet pairs about 10 mm wide, tapering 0.6:1, the inlets open on one face "
               "and the outlets on the opposite face",
               "the two layers mirrored about one shared cold manifold, with the hot manifolds on the outside",
               "0.5 mm outer walls; no headers (S1's four printed headers are welded on afterwards)"],
    pins_down=["66.0 x 74.0 x 27.0 mm, 211 g, IN718 by DMLS (S1 Table 6-3)",
               "two manifold-microchannel layers in cross flow; 72 hot channels 0.39 mm wide with 0.18 mm fins leaning 45 "
               "degrees over 59 mm, 138 cold channels 0.34 mm wide with 0.165 mm fins over 70 mm (S1)",
               "0.25 mm bases (a 0.5 mm sheet between the sides) and 0.5 mm manifold walls; tapered manifold channels (S1)",
               "leak-free at 110 psig; tested with nitrogen at 600 C against air at 38 C (S1, S4)"],
    still_guessed=["microchannel height", "manifold channel widths, pitch and taper", "the order of the layers through "
                   "the 27 mm", "the header interface"],
    min_wall=d["cold_fin"].value,
    min_hole=d["cold_chn"].value,
    section_axis="y",
    section_at=37.0,
    view=(1.0, -1.1, 0.8),
    role="Compact gas-to-gas recuperator core for high-temperature heat recovery: nitrogen at 600 C heats air through a "
         "0.5 mm IN718 sheet with 0.17-0.18 mm fins, printed as one piece with its manifolds (S1).",
    method="""
1. S1's Table 6-3 gives the 66.0 x 74.0 x 27.0 mm core and its 211 g, the fins and channels on each side (hot 0.180 /
   0.390 mm, 72 channels; cold 0.165 / 0.340 mm, 138 channels), the 0.25 mm bases and the 0.5 mm manifold walls.
   Its Tables 5-4 and 9-6 give two layers, 59 mm and 70 mm flow lengths and the 26-27 mm no-flow length.
2. The 72 hot channels, with fins leaning 45 degrees, span 59 mm (72 x 0.57 / cos 45 = 58 mm) and run along y; the
   138 cold channels span 70 mm (138 x 0.505 = 69.7 mm) and run along x, so the two sides cross.
3. Each side's manifold layer has tapered inlet and outlet channels in pairs, crossing its microchannels and filling
   the side out to 0.5 mm walls; inlets open on one face and outlets on the opposite one, where S1's headers are
   welded. The microchannels are 1.0 mm tall and the manifold pairs about 10 mm wide (estimates); the hot manifolds are
   6 mm tall on the outside and one cold manifold between the two layers feeds both. The model's mass (dimension
   table) stays above the stated 211 g, so the real internals are lighter than these estimates.
""",
    section_suggestion="a 66 x 47 x 10.5 mm slab from the bottom skin through a hot manifold, both channel layers' first "
                       "sheet and into the cold manifold, full size on T3",
    print_note="""
The core (66 x 74 x 27 mm) is too wide and tall for FT-1. A full-size slab from the bottom skin up through the hot
manifold, the 45 degree hot fins, the 0.5 mm sheet and the cold fins (66 x 47 x 10.5 mm) fits T3. The 0.165-0.18 mm fins
are below what FT-1's LPBF is expected to hold, so the piece is a resolution and powder-removal limit test: it shows
whether such fins and 0.34 mm channels print and clear.
""",
)
d["model_mass"] = Dim(round(core.val().Volume() * 8.19e-3), "computed: the model in IN718 at 8.19 g/cm3 (S1 states "
                      "211 g); the excess sits in the estimated manifolds and frame", "-", unit="g")

if __name__ == "__main__":
    v = core.val()
    print(f"model {v.Volume() / 1000:.1f} cm3 = {v.Volume() * 8.19e-3:.0f} g in IN718 (S1: 211 g); cold manifold "
          f"{cm_h:.2f} mm tall", file=sys.stderr)
    finish(part, cq.Workplane("XY").add(v), HERE, tol=0.02, angtol=0.2)
