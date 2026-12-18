# UMD IN718 manifold-microchannel gas-to-gas heat exchanger core (DMLS), 67 x 74 x 27 mm: reconstruction

Compact gas-to-gas recuperator core for high-temperature heat recovery: nitrogen at 600 C heats air from 38 C through thin IN718 walls (S1).

Catalog row `umd-in718-manifold-microchannel-hx` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS), material IN718. **Fidelity D**: The core size (67 x 74 x 27 mm), the alloy and process, and the test fluids (nitrogen at 600 C, air at 38 C) are stated through the Edison answer; the layer count, channel dimensions and manifold layout are plausible, none of them read from a drawing.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`umd-in718-manifold-microchannel-hx.step`](umd-in718-manifold-microchannel-hx.step), [`umd-in718-manifold-microchannel-hx.stl`](umd-in718-manifold-microchannel-hx.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | core 67 x 74 x 27 mm, IN718 DMLS, nitrogen at 600 C and air at 38 C, 25% more heat-transfer density than an optimized plate-fin exchanger at equal COP (from the thesis it cites) |
| S2 | [Additively manufactured high pressure high temperature heat exchangers for solar thermal applications (thesis, reviews the UMD exchanger)]() (Carnegie Mellon University (as cited by the Edison answer), 2024) | copyrighted, cited only | review that cites the Zhang et al. manifold-microchannel exchanger |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the 67 x 74 x 27 mm core in IN718 by DMLS; the internal layout is not available here.
2. Ten layers at a 2.4 mm pitch alternate hot (channels along x, fed by two vertical manifold slots) and cold
   (channels along y, open at the y faces); channels are 0.6 x 1.2 mm on a 1.2 mm pitch.
3. The block is cut with one compound of boxes per layer type; the walls between layers are 1.2 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `core_x` | 67 mm | S1 (stated core size) | +-1 |
| `core_y` | 74 mm | S1 (stated core size) | +-1 |
| `core_z` | 27 mm | S1 (stated core size) | +-1 |
| `layers` | 10 count | est.: 5 hot + 5 cold layers at a 2.4 mm pitch fill the stated height | +-4 |
| `layer_pitch` | 2.4 mm | est. | +-0.6 |
| `chan_h` | 1.2 mm | plausible | +-0.5 |
| `chan_w` | 0.6 mm | plausible: microchannels | +-0.3 |
| `chan_pitch` | 1.2 mm | plausible (0.6 mm rib) | +-0.3 |
| `manifold_w` | 4 mm | plausible | +-1.5 |
| `band` | 10 mm | est.: header margin where the manifold sits | +-3 |

## What the evidence pins down

- core about 67 x 74 x 27 mm (S1)
- IN718 by DMLS (S1)
- 600 C nitrogen hot inlet and 38 C air cold inlet (S1)
- 25% more heat-transfer density than an optimized plate-fin exchanger at equal COP (S1)

## Still guessed

- layer count, channel size, pitch
- manifold shape and ports
- flow arrangement (crossflow here)
- **Plausible, not from evidence:** 10 layers (5 hot, 5 cold) at a 2.4 mm pitch
- **Plausible, not from evidence:** 0.6 x 1.2 mm channels on a 1.2 mm pitch, 40-45 per layer
- **Plausible, not from evidence:** hot flow along x between two vertical manifold slots, cold flow along y through the side faces
- **Plausible, not from evidence:** no headers or flanges outside the core

## Model and FT-1

- Bounding box 67.0 × 74.0 × 27.0 mm, volume 109.5 cm³ (897.2 g in IN718 by handbook density; 292.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.407x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.407 (up axis z, height 27.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.359 (up axis z, height 27.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.224 (up axis x, height 67.0 mm)
- Fine features: smallest wall 0.244 mm at 0.407 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.244 mm at 0.407 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 47 x 27 x 11 mm slab through the channel field, full size on T3 (laid on its 27 mm side it is too tall; print the 11 mm layer-stack slice)

## Printing it on FT-1

The core (67 x 74 x 27 mm) does not fit T3's 47 mm width or 11 mm height. Cut a full-size 40 x 40 x 11 mm slice through four
layers. 0.6 mm channels and 0.6 mm ribs are near FT-1's wall limit and below its powder-clearing threshold: a good IN718
resolution and powder-removal test; print with the channels horizontal rotated 45 deg or with a 1.2 mm roof as drawn.
