# GE Research binder-jet 316L sCO2 recuperator core (trifurcating flow cells, 1-2 mm channels): reconstruction

Recuperator core of a supercritical-CO2 power cycle at about 590 C: the trifurcating cells keep the flow mixing in small channels, and the core is made by binder jetting (a cheap route for large cores) and sintering instead of LPBF (S1).

Catalog row `ge-research-binder-jet-sco2-recuperator` in [`../catalog.md`](../catalog.md). Process Binder jetting (cured, depowdered, sintered), material 316L. **Fidelity D**: S1 (CC BY) states the channel size (1-2 mm), the trifurcating-cell concept (split and merge every 1-3 diameters), the alloy, the sintered density and the service conditions, but no core size or drawing was read. The four-layer crossflow core and the cell geometry are estimates built around those stated features.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-research-binder-jet-sco2-recuperator.step`](ge-research-binder-jet-sco2-recuperator.step), [`ge-research-binder-jet-sco2-recuperator.stl`](ge-research-binder-jet-sco2-recuperator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Binder jet additive manufacturing process and material characterization for high temperature recuperators](https://doi.org/10.3390/met13030617) (Metals 13(3):617, 2023) | CC BY 4.0 | 316L binder-jet recuperator core, 98-98.7% dense after sintering; curved trifurcating flow cells that split and merge every 1-3 channel diameters; 1-2 mm channels; about 590 C cyclic, above 90 bar; creep design point about 588 C and 68 MPa wall stress; cured, depowdered and sintered; read through the Edison literature answer |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives 1-2 mm channels, cells that split and merge every 1-3 channel diameters, 316L at 98-98.7% density.
2. Each lane is a chain of 4.5 mm cells: a trunk node, a straight branch and two side branches (two segments each, offset
   2.0 mm), all 1.5 mm in diameter.
3. Four lanes of hot channels run along x in layers 1 and 3 and five lanes of cold channels along y in layers 2 and 4.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chan_dia` | 1.5 mm | S1 (stated 1-2 mm channels; mid-range drawn) | +-0.5 |
| `cell_len` | 4.5 mm | S1 (cells split and merge every 1-3 channel diameters; 3 diameters drawn) | +-1.5 |
| `branch_off` | 2 mm | plausible: lateral offset of the two side branches | +-0.6 |
| `lane_pitch` | 6.2 mm | est. | +-1 |
| `layers` | 4 count | est.: two hot (along x) and two cold (along y) layers in a small crossflow core | +-2 |
| `layer_pitch` | 3.4 mm | est. | +-0.8 |
| `density` | 98.35 % | S1 (stated 98-98.7% of full density) | +-0.4 |

## What the evidence pins down

- trifurcating flow cells that split and merge every 1-3 channel diameters, 1-2 mm channels (S1)
- 316L, 98-98.7% dense after sintering (S1)
- about 590 C cyclic service above 90 bar; creep design point about 588 C and 68 MPa (S1)
- binder jet, then cure, depowder and sinter (S1)

## Still guessed

- core size and layer count
- cell geometry and lane layout
- headers and ports
- sinter shrinkage compensation
- **Plausible, not from evidence:** a 32 x 25 x 15 mm crossflow core of two hot and two cold layers
- **Plausible, not from evidence:** 1.5 mm channels in lanes of 4.5 mm cells, each with a straight branch and two curved side branches 2.0 mm off axis
- **Plausible, not from evidence:** no headers, ports or shell

## Model and FT-1

- Bounding box 32.0 × 25.8 × 15.2 mm, volume 10.1 cm³ (80.0 g in 316L by handbook density; 26.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.871x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.724 (up axis z, height 15.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.871 (up axis z, height 15.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.581 (up axis y, height 25.8 mm)
- Fine features: none flagged
- Full-size section that fits: the whole core is about 32 x 25 x 15 mm: print a 15 mm tall version on D40 at 0.8 scale, or a full-size 32 x 25 x 11 mm slice (three layers) on T3

## Printing it on FT-1

At 32 x 25 x 15 mm the core fits T3 in plan but not in height (11 mm); print a three-layer slice at full size, or the
whole core on D40 (diagonal 40.6 mm: too large, so at 0.88x). 1.5 mm channels clear FT-1's powder-clearing threshold but
the 0.9 mm lane walls and the trifurcations are worth testing in 316L (an FT-1 alloy). This part is a binder-jet design:
LPBF is a stand-in.
