# Servogear differential-pressure tool for the propulsion system (Wilhelmsen printed spare): reconstruction

A tool used to measure or apply a differential pressure on the controllable-pitch propulsion system (Servogear), printed as an on-demand spare (S1).

Catalog row `wilhelmsen-servogear-differential-pressure-tool` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: only the envelope is stated (S1: 28 x 50 x 52 mm, AlSi, LPBF); the block form, ports and passages are plausible (the slide's photo was not scaled), so grade D under the aerospace rules (a stated envelope and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `wilhelmsen-servogear-differential-pressure-tool.step` and `wilhelmsen-servogear-differential-pressure-tool.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)](https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf) (Wilhelmsen / SINTEF, 2023) | copyrighted, cited only | slide 8: Servogear tool for differential pressure on the propulsion system, LPBF, AlSi aluminum, 28 x 50 x 52 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

`block_with_ports()` from `_lib/marine_shapes.py` at the stated 28 x 50 x 52 mm with four ports and two cross passages. The slide gives the size only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `x` | 28 mm | S1 slide 8 (stated): 28 x 50 x 52 mm; the order of the three numbers is assumed | stated |
| `y` | 50 mm | S1 slide 8 (stated) | stated |
| `z` | 52 mm | S1 slide 8 (stated) | stated |
| `port_d` | 8 mm | est.: 1/4 in BSP port drilled for a pressure line (the tool measures the pressure difference between two points) | +-30 % |
| `port_depth` | 24 mm | est.: port depth | +-30 % |
| `bore` | 6 mm | est.: connecting passage | +-30 % |
| `mount_d` | 5.5 mm | est.: M5 mounting holes through the block | +-20 % |

## What the evidence pins down

- 28 x 50 x 52 mm, LPBF, AlSi aluminum alloy, tool for differential pressure on a Servogear propulsion system (S1)

## Still guessed

- everything inside the envelope
- port count and sizes
- **Plausible, not from evidence:** a filleted block with four 1/4 in ports, connecting passages and two mounting holes
- **Plausible, not from evidence:** port positions and the axis assignment of 28, 50 and 52 mm
- **Plausible, not from evidence:** AlSi10Mg as the alloy (S1: an AlSi alloy)

## Model and FT-1

- Bounding box 28.0 × 50.0 × 52.0 mm, volume 66.6 cm³ (177.7 g in AlSi10Mg by handbook density; 177.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.496x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.393 (up axis x, height 28.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.496 (up axis x, height 28.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.3 (up axis y, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice through the ports (28 x 50 mm) fits T3; the whole tool at 0.29x fits D40

## Printing it on FT-1

The tool is 52 mm tall in the printed orientation, too tall for D40 (15 mm) and T3 (11 mm). Print a full-size 11 mm slice through the ports on T3 (28 x 50 mm fits), or the whole tool at 0.29x on D40 (limited by the 52 mm height against 15 mm).

## Notes

The assignment of 28, 50 and 52 to axes is assumed.
