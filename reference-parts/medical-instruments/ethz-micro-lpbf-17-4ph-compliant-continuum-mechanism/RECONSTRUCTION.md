# Micro-LPBF 17-4PH compliant continuum mechanism (ETH Zurich), representative chain of building blocks: reconstruction

A millimeter-scale continuum mechanism that bends compliantly under a pull on an actuation wire through the 100 um hole; S1 builds such mechanisms from small repeated blocks with micro-LPBF.

Catalog row `ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism` in [`../catalog.md`](../catalog.md). Process micro-LPBF, material 17-4PH. **Fidelity D**: Stated in the abstract: the 80 um compliant beam thickness and the 100 um actuation hole, and that the mechanisms are 17-4 PH from micro-LPBF. The block diameter and height, beam width and length, block count and the beam layout are estimates; the full paper was not read.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism.step`](ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism.step), [`ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism.stl`](ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufactured continuum mechanisms based on shape-programmable and micro-sized building blocks](https://doi.org/10.1080/17452759.2023.2174146) (Danun AN, Elmiger R, Leuenberger F, Niederhauser L, Szlauzys J, Fasel L, Meboldt M (ETH Zurich), Virtual and Physical Prototyping 18(1), 2023) | CC BY 4.0 (cited only; no figure reproduced) | abstract only: mechanisms made by micro-laser powder bed fusion in 17-4 PH, a compliant beam thickness of 80 um and an actuation hole of 100 um |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The abstract gives the beam thickness (80 um) and the actuation hole (100 um), nothing else, so a chain of 1.2 mm discs is drawn.
2. Each pair of discs is joined by two 80 um x 0.4 mm x 0.35 mm beams on opposite sides, alternating by 90 deg so the chain bends in
   both planes; a 100 um tendon hole runs through all discs (est. layout, representative).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `beam_t` | 0.08 mm | S1 abstract (stated): compliant beam thickness 80 um | +-0.01 mm |
| `act_hole_d` | 0.1 mm | S1 abstract (stated): actuation hole 100 um | +-0.01 mm |
| `block_d` | 1.2 mm | est.: the building block is a round disc about a dozen beam-widths across, for an instrument-size continuum robot | +-0.4 mm |
| `block_h` | 0.5 mm | est.: rigid disc height | +-0.15 mm |
| `beam_w` | 0.4 mm | est.: beam width (aspect 5:1 to the 80 um thickness) | +-0.15 mm |
| `beam_len` | 0.35 mm | est.: beam length between discs | +-0.15 mm |
| `n_blocks` | 7 count | est.: blocks shown in the chain (representative, not the paper's count) | +-3 |
| `hole_r` | 0.45 mm | est.: actuation hole radius from the axis (a tendon hole near the rim) | +-0.1 mm |

## What the evidence pins down

- compliant beams 80 um thick and an actuation hole 100 um across in 17-4 PH, by micro-LPBF (S1)

## Still guessed

- building-block size and shape (the 'shape-programmable' geometry)
- number of blocks
- how the mechanism is actuated
- **Plausible, not from evidence:** 7 rigid discs joined by pairs of beams in alternating planes
- **Plausible, not from evidence:** the 1.2 mm disc diameter and 0.5 mm height
- **Plausible, not from evidence:** beam width and length
- **Plausible, not from evidence:** the single 100 um hole at 45 deg

## Model and FT-1

- Bounding box 1.2 × 1.2 × 5.6 mm, volume 0.0 cm³ (0.0 g in 17-4PH by handbook density; 0.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 9.17 (up axis y, height 1.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 6.25 (up axis x, height 1.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 3.63 (up axis x, height 1.2 mm)
- Fine features: smallest wall 0.08 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.1 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole chain at full size (1.2 x 1.2 x 5.6 mm), but only after scaling it 5x for FT-1 to resolve the beams

## Printing it on FT-1

At full size the 80 um beams and the 100 um hole are below FT-1's 0.20 mm wall and 0.4 mm hole resolution (spot 76 um), so FT-1
cannot print this part as designed. A 5x scaled copy (6 x 6 x 28 mm) turns the beams into 0.4 mm walls (near the limit) and the
hole into 0.5 mm, and fits any FT-1 bed; it checks the layout, not the micro-LPBF resolution.
