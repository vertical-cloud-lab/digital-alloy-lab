# ORNL-CFS wire-arc AM 316LMn near-net-shape magnet support-leg section (U shape): reconstruction

Near-net-shape printed support structure for a tokamak magnet, machined to final size.

Catalog row `ornl-cfs-waam-magnet-support-leg` in [`../catalog.md`](../catalog.md). Process WAAM, material 316LMn. **Fidelity D**: the U shape, 5 mm overbuild and ~600 lb (60 %) saving are stated (S1); no dimensions are published, so the size is chosen to match the implied ~400 lb print.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ornl-cfs-waam-magnet-support-leg.step` and `ornl-cfs-waam-magnet-support-leg.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Advanced manufacturing workflows for tokamak internal components (ORNL/TM-2023/3200, CRADA final report)](https://info.ornl.gov/sites/publications/Files/Pub205707.pdf) (Oak Ridge National Laboratory with Commonwealth Fusion Systems, 2023) | US government report, cited only | sec. 2: U-shaped support-leg section, small features removed, 5 mm overbuild; ~600 lb (~60 %) material saved; fig. 1-3 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A plain U-channel sized so the printed part is about 400 lb, i.e. 1000 lb of conventional stock less the stated ~600 lb saving. S1 fig. 1 shows the defeatured section; its features are not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 550 mm | est.: outer width of the U | +-150 |
| `leg_h` | 450 mm | est.: height of the U legs | +-150 |
| `wall` | 40 mm | est.: wall of the U (machined part about 30 mm plus 5 mm overbuild a side) | +-15 |
| `depth` | 400 mm | est.: extrusion depth; chosen so the printed U is about 400 lb (1000 lb stock less the ~600 lb saved) | +-150 |
| `overbuild` | 5 mm | S1: 5 mm overbuild for machining | +-0 |
| `saved_lb` | 600 lb | S1: about 600 lb (about 60 %) of material saved | +-0 |

## What the evidence pins down

- U-shaped near-net section printed in 316LMn by WAAM with 5 mm overbuild, then machined (S1)
- about 600 lb (about 60 %) less material than machining from stock (S1)

## Still guessed

- everything about the size and the features removed for printing
- **Plausible, not from evidence:** all dimensions
- **Plausible, not from evidence:** uniform wall
- **Plausible, not from evidence:** flat ends

## Model and FT-1

- Bounding box 550.0 × 400.0 × 450.0 mm, volume 21898.0 cm³ (174089.3 g in 316LMn by handbook density; 58467.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0375x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0275 (up axis y, height 400.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0375 (up axis y, height 400.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0306 (up axis z, height 450.0 mm)
- Fine features: none flagged
- Full-size section that fits: none (a WAAM-scale part)

## Printing it on FT-1

Far larger than FT-1 (0.08x would fit). Not useful to print scaled; the WAAM-to-machined workflow is the point, and FT-1 has no WAAM analog.
