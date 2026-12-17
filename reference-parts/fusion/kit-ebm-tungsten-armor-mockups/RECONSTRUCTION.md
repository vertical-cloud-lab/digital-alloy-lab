# KIT mock-up II: EBM tungsten flat tiles on a copper hypervapotron heat sink (GLADIS-tested): reconstruction

Small divertor target mock-up testing EBM tungsten armor on a hypervapotron copper heat sink.

Catalog row `kit-ebm-tungsten-armor-mockups` in [`../catalog.md`](../catalog.md). Process EBM (Arcam A2X) + Cu heat sink, material W (EBM) on Cu. **Fidelity B**: tile size and height, slab width, channel and fin dimensions are stated in S1's text; the mock-up length, copper envelope below the channel and castellation gap are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kit-ebm-tungsten-armor-mockups.step` and `kit-ebm-tungsten-armor-mockups.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of novel complex tungsten components via electron beam melting: basic properties and evaluation of the high heat flux behavior (Nucl. Mater. Energy 39, 101683)](https://doi.org/10.1016/j.nme.2024.101683) (KIT, IPP, FZJ, 2024) | CC BY 4.0 (cited only) | mock-up II: hypervapotron channel 22 mm wide, 7 mm tall, fins 3 mm pitch and 4 mm tall; W slab 26 mm wide; flat tiles 26 x 12 mm, 11.5 mm tall; 18 mm surface-to-water distance; Arcam A2X |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Copper block with the stated hypervapotron channel and fins; three W tiles on top at the stated size. The two materials are one solid here (the model's mass is not computed).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tile_w` | 26 mm | S1: flat tiles each 26 mm x 12 mm; W slab 26 mm wide | +-0 |
| `tile_l` | 12 mm | S1: flat tiles each 26 mm x 12 mm | +-0 |
| `tile_h` | 11.5 mm | S1: height 11.5 mm (mock-up II) | +-0 |
| `n_tiles` | 3 count | S1: three flat tiles | +-0 |
| `gap` | 0.5 mm | est.: castellation gap between tiles | +-0.3 |
| `ch_w` | 22 mm | S1: 22 mm wide channel | +-0 |
| `ch_h` | 7 mm | S1: 7 mm height | +-0 |
| `fin_pitch` | 3 mm | S1: fins 3 mm pitch | +-0 |
| `fin_h` | 4 mm | S1: fins 4 mm tall, leaving 3 mm for the bulk flow | +-0 |
| `fin_t` | 1.5 mm | est.: half the pitch | +-0.5 |
| `surf_to_water` | 18 mm | S1: surface-to-water distance about 18 mm for mock-up II (text partly read) | +-1 |
| `cu_bottom` | 4 mm | est.: copper below the channel | +-2 |
| `cu_overhang` | 10 mm | est.: copper body longer than the tile row for the water connections | +-5 |

## What the evidence pins down

- three EBM W flat tiles 26 x 12 x 11.5 mm on a Cu heat sink (S1)
- hypervapotron channel 22 x 7 mm with 4 mm fins at 3 mm pitch (S1)
- tested in GLADIS with 14 bar water at 8 m/s; 12 and 15 MW/m2 (S1)

## Still guessed

- the copper body outside the stated channel
- the water connections
- **Plausible, not from evidence:** the 10 mm copper overhang at each end
- **Plausible, not from evidence:** 0.5 mm gaps between tiles
- **Plausible, not from evidence:** 1.5 mm fin thickness

## Model and FT-1

- Bounding box 57.0 × 26.0 × 29.0 mm, volume 30.4 cm³ (None g in W (EBM) on Cu by handbook density; 81.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.577x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.423 (up axis y, height 26.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.577 (up axis y, height 26.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.349 (up axis y, height 26.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice through the channel and fins, full size

## Printing it on FT-1

The mock-up is about 57 x 26 x 30 mm. FT-1's T3 bed takes a full-size slice 11 mm tall through the hypervapotron (fins and channel) or the tile row; in one alloy it is a fin-and-channel coupon.
