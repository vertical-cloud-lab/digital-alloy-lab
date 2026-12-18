# ADNOC Gas printed air compressor impeller, Das Island (with Immensa, 2024): reconstruction

Impeller of a utility air compressor on ADNOC Gas's Das Island processing site: replaced by a printed one from a digital spares warehouse rather than a long-lead OEM spare (S1).

Catalog row `adnoc-gas-das-island-air-compressor-impellers` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated), material Steel (grade not stated). **Fidelity D**: S1 names the part, the site, the partner and the program, with no dimensions, photo of the impeller, alloy or process. The model is a plausible semi-open plant-air compressor impeller.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`adnoc-gas-das-island-air-compressor-impellers.step`](adnoc-gas-das-island-air-compressor-impellers.step), [`adnoc-gas-das-island-air-compressor-impellers.stl`](adnoc-gas-das-island-air-compressor-impellers.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ADNOC Gas 3D prints critical replacement parts on demand](https://www.voxelmatters.com/adnoc-gas-3d-prints-critical-replacement-parts-on-demand/) (VoxelMatters, 2024-10) | copyrighted, cited only | air compressor impellers at Das Island replaced by printed ones; made with Immensa; more than 3,500 items scanned into a digital warehouse; savings of about 50% (catalog row; the page did not load for this reconstruction) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names the part and the program; no geometry is public.
2. The model uses this folder's semi-open compressor generator (`_lib/impeller.py`): a revolved hub with a curved gas path, nine backward-swept full blades and nine splitters trimmed to a shroud contour, and a bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 260 mm | est.: first-stage impeller of an integrally geared plant air compressor (S1 gives no size) | +-80 |
| `height` | 95 mm | est. | +-25 |
| `eye_dia` | 150 mm | est. | +-30 |
| `bore` | 50 mm | est. | +-12 |
| `n_blades` | 9 count | est.: full blades, with as many splitters | +-3 |
| `blade_t` | 2.5 mm | est. | +-1 |
| `wrap` | 55 deg | est.: blade wrap angle | +-15 |

## What the evidence pins down

- printed air compressor impellers installed at Das Island in place of conventionally made ones (S1)
- made with Immensa in a program that scanned more than 3,500 items into a digital warehouse (S1)

## Still guessed

- every dimension
- open or shrouded
- the blade count and shape
- the alloy and process
- **Plausible, not from evidence:** 260 mm semi-open impeller, 95 mm tall, 150 mm eye
- **Plausible, not from evidence:** nine backward-swept 2.5 mm full blades and nine splitters, 55 degrees of wrap
- **Plausible, not from evidence:** 50 mm bore

## Model and FT-1

- Bounding box 260.0 × 259.9 × 95.0 mm, volume 2037.7 cm³ (15996.3 g in Steel (grade not stated) by handbook density; 5440.8 g in AlSi10Mg), valid solid: False.
- **FT-1:** does not fit full size; best is 0.138x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.116 (up axis z, height 95.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.138 (up axis z, height 95.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.08 (up axis z, height 95.0 mm)
- Fine features: smallest wall 0.344 mm at 0.138 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm slab through the hub and two blades on T3; or a 0.14x scale model on D40

## Printing it on FT-1

The impeller is about 260 mm across and 95 mm tall: a 0.14x model on D40, or a full-size slab through the hub and blades on T3.
The thin (2.5 mm) blades leaning out from the hub are the printing test; a rotating part like this also needs balancing and
overspeed testing that FT-1 coupons can't stand in for.
