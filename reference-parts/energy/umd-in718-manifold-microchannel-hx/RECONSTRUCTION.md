# UMD IN718 manifold-microchannel gas-to-gas heat exchanger core (DMLS), 66 x 74 x 27 mm, 211 g: reconstruction

Compact gas-to-gas recuperator core for high-temperature heat recovery: nitrogen at 600 C heats air through a 0.5 mm IN718 sheet with 0.17-0.18 mm fins, printed as one piece with its manifolds (S1).

Catalog row `umd-in718-manifold-microchannel-hx` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS, Proto Labs), material IN718. **Fidelity B**: S1's tables state the core's size and mass, the two manifold-microchannel layers, the fin, channel, base and manifold-wall sizes, the channel counts and the flow lengths, and its text gives the 45 degree hot fins and the tapered manifolds. The microchannel height, the manifold channel widths and pitch and the order of the layers are in a figure not seen and are estimates; the skins and manifold heights are set so the model weighs the stated 211 g.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`umd-in718-manifold-microchannel-hx.step`](umd-in718-manifold-microchannel-hx.step), [`umd-in718-manifold-microchannel-hx.stl`](umd-in718-manifold-microchannel-hx.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design and performance characterization of an additively-manufactured heat exchanger for high temperature applications (PhD dissertation, X. Zhang)](https://drum.lib.umd.edu/items/bf38c64e-2241-46e9-b544-028830f329e3) (University of Maryland (DRUM 1903/21697), 2018) | copyrighted, cited only | Table 6-3 (p. 83): subscale core 66.0 x 27.0 x 74.0 mm, 211 g; per side fin thickness 0.180 / 0.165 mm, channel width 0.390 / 0.340 mm, base 0.250 mm, 72 / 138 microchannels, manifold wall 0.500 mm (hot / cold); Tables 5-4 and 9-6: hot flow length 59 mm, cold 70 mm, no-flow 26-27 mm, 2 manifold-microchannel layers, cross flow, 2.0 kW; hot fins inclined 45 degrees, tapered manifold channels (sec. 6.2, 6.5); built by Proto Labs in IN718 in 36 h, leak-free at 110 psig (sec. 6.6); four printed headers welded on, 1 in tube outlets (ch. 8); tested at 600 C. Full text read through the Internet Archive's copy of DRUM's extracted text |
| S2 | [An additively manufactured metallic manifold-microchannel heat exchanger for high temperature applications]() (Applied Thermal Engineering 143, 899-908 (Zhang, Tiwari, Shooshtari, Ohadi), 2018) | copyrighted, cited only | journal version of S1's design and tests (not read) |
| S3 | [Experimental characterization of an additively manufactured Inconel 718 heat exchanger for high-temperature applications](https://doi.org/10.3390/en16104156) (Energies 16, 4156 (University of Maryland), 2023) | CC BY 4.0 | the larger successor unit; confirms the inclined fins |
| S4 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](../edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | nitrogen at 600 C and air at 38 C, 25 % more heat-transfer density than an optimized plate-fin exchanger at equal COP |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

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

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `core_x` | 66 mm | S1 Table 6-3 (L) | +-0.2 |
| `core_y` | 74 mm | S1 Table 6-3 (H) | +-0.2 |
| `core_z` | 27 mm | S1 Table 6-3 (W; the no-flow direction, 26-27 mm in Tables 5-4 and 9-6) | +-0.2 |
| `mass` | 211 g | S1 Table 6-3 (as built +1 %, Table 6-4) | +-2 |
| `hot_len` | 59 mm | S1 Tables 5-4, 9-6 (hot flow length: the span of the 72 hot channels) | +-1 |
| `cold_len` | 70 mm | S1 Tables 5-4, 9-6 (cold flow length: the span of the 138 cold channels) | +-1 |
| `n_layer` | 2 count | S1 Tables 5-4, 9-6 (manifold-microchannel layers) | 0 |
| `hot_fin` | 0.18 mm | S1 Table 6-3 (as built 12-13 % thicker) | +-0.02 |
| `hot_chn` | 0.39 mm | S1 Table 6-3 (as built 3.5-4 % narrower) | +-0.02 |
| `hot_n` | 72 count | S1 Table 6-3 | 0 |
| `hot_tilt` | 45 deg | S1 sec. 6.2 and 6.5 (hot-side fins inclined at 45 degrees; cold-side fins vertical) | 0 |
| `cold_fin` | 0.165 mm | S1 Table 6-3 | +-0.02 |
| `cold_chn` | 0.34 mm | S1 Table 6-3 | +-0.02 |
| `cold_n` | 138 count | S1 Table 6-3 | 0 |
| `base` | 0.25 mm | S1 Table 6-3 (microchannel base per side, so a 0.5 mm separating sheet, sec. 6.7) | +-0.02 |
| `mnd_wall` | 0.5 mm | S1 Table 6-3 (manifold wall, both sides) | +-0.05 |
| `chn_h` | 1 mm | est.: microchannel height (in S1's Fig. 6-10, not in its text) | +-0.5 |
| `mnd_pitch` | 10 mm | est.: nominal width of one inlet and one outlet manifold channel with their walls, adjusted to fill each side (the widths are in S1's Fig. 6-10, not its text) | +-3 |
| `mnd_taper` | 0.6 - | est.: across the channel field an inlet channel narrows to 0.6 of its entry width while its outlet neighbor widens to match; S1 says only that the manifold channels taper | +-0.2 |
| `skin` | 0.5 mm | est.: outer walls, as thin as the stated 0.5 mm manifold walls; thicker skins and a solid frame put the model far above the stated 211 g | +-0.3 |
| `hot_mnd_h` | 6 mm | est.: hot manifold height (one per layer, on the outside); the cold manifold takes the rest | +-1.5 |
| `model_mass` | 240 g | computed: the model in IN718 at 8.19 g/cm3 (S1 states 211 g); the excess sits in the estimated manifolds and frame | - |

## What the evidence pins down

- 66.0 x 74.0 x 27.0 mm, 211 g, IN718 by DMLS (S1 Table 6-3)
- two manifold-microchannel layers in cross flow; 72 hot channels 0.39 mm wide with 0.18 mm fins leaning 45 degrees over 59 mm, 138 cold channels 0.34 mm wide with 0.165 mm fins over 70 mm (S1)
- 0.25 mm bases (a 0.5 mm sheet between the sides) and 0.5 mm manifold walls; tapered manifold channels (S1)
- leak-free at 110 psig; tested with nitrogen at 600 C against air at 38 C (S1, S4)

## Still guessed

- microchannel height
- manifold channel widths, pitch and taper
- the order of the layers through the 27 mm
- the header interface
- **Plausible, not from evidence:** 1.0 mm tall microchannels on both sides
- **Plausible, not from evidence:** manifold channels in inlet / outlet pairs about 10 mm wide, tapering 0.6:1, the inlets open on one face and the outlets on the opposite face
- **Plausible, not from evidence:** the two layers mirrored about one shared cold manifold, with the hot manifolds on the outside
- **Plausible, not from evidence:** 0.5 mm outer walls; no headers (S1's four printed headers are welded on afterwards)

## Model and FT-1

- Bounding box 66.0 × 74.0 × 27.0 mm, volume 29.3 cm³ (239.7 g in IN718 by handbook density; 78.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.407x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.407 (up axis z, height 27.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.361 (up axis z, height 27.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.227 (up axis x, height 66.0 mm)
- Fine features: smallest wall 0.165 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest wall 0.0672 mm at 0.407 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.34 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.139 mm at 0.407 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 66 x 47 x 10.5 mm slab from the bottom skin through a hot manifold, both channel layers' first sheet and into the cold manifold, full size on T3

## Printing it on FT-1

The core (66 x 74 x 27 mm) is too wide and tall for FT-1. A full-size slab from the bottom skin up through the hot
manifold, the 45 degree hot fins, the 0.5 mm sheet and the cold fins (66 x 47 x 10.5 mm) fits T3. The 0.165-0.18 mm fins
are below what FT-1's LPBF is expected to hold, so the piece is a resolution and powder-removal limit test: it shows
whether such fins and 0.34 mm channels print and clear.
