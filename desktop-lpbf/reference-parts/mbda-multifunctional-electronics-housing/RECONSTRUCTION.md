# MBDA multifunctional AM electronics housing (stand-in): reconstruction

Multifunctional printed housing for missile electronics that combines structure, heat removal and shielding; 2025 flight on an MBDA system (S1, via search summary).

Catalog row `mbda-multifunctional-electronics-housing` in [`../catalog.md`](../catalog.md). Process Metal AM (not named), material Not stated; AlSi10Mg stand-in. **Fidelity D**: S1 (not retrieved) reports function and a thermal result only; no geometry is public, so the box is a generic finned housing with an internal passage floor.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`mbda-multifunctional-electronics-housing.step`](mbda-multifunctional-electronics-housing.step), [`mbda-multifunctional-electronics-housing.stl`](mbda-multifunctional-electronics-housing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MBDA achieves missile system flight with complex multifunctional AM part](https://www.metal-am.com/mbda-achieves-missile-system-flight-with-complex-multifunctional-am-part/) (Metal AM magazine, 2025-10) | copyrighted, cited only | page not retrieved (HTTP 403); reported: housing integrates structure, thermal management and shielding, up to 70 % lower internal temperature rise |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No geometry is published. A finned open box with 1.5 mm walls and a floor with four parallel internal passages stands in.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `box_l` | 120 mm | est. | +-50 mm |
| `box_w` | 80 mm | est. | +-30 mm |
| `box_h` | 40 mm | est. | +-15 mm |
| `wall` | 1.5 mm | est.: printed thin wall | unknown |
| `fin_t` | 1 mm | est. | unknown |
| `fin_h` | 8 mm | est. | +-4 mm |
| `nfin` | 9 mm | est. | +-4 |
| `chan` | 4 mm | est.: coolant or heat-pipe passage | unknown |

## What the evidence pins down

- a single printed part merging structure, thermal management and shielding; flew on an MBDA missile system, 2025

## Still guessed

- everything geometric
- **Plausible, not from evidence:** 120 x 80 x 40 mm open box, 1.5 mm walls, nine external fins, four internal parallel passages in a thickened floor
- **Plausible, not from evidence:** all dimensions

## Model and FT-1

- Bounding box 120.0 × 80.0 × 47.5 mm, volume 98.1 cm³ (None g in Not stated; AlSi10Mg stand-in by handbook density; 261.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.256x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.232 (up axis z, height 47.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.256 (up axis z, height 47.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.164 (up axis y, height 80.0 mm)
- Fine features: smallest wall 0.256 mm at 0.256 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 110 x 45 x 11 mm slab of the floor with the passages and four fins at full size on the T3 plate

## Printing it on FT-1

The housing is 120 x 80 x 48 mm; best FT-1 whole-part scale is about 0.4 (walls then below 0.6 mm, fins at 0.4 mm). Print the **floor section with passages** (110 x 45 x 11 mm) at full size on T3: it tests 1 mm fins and 4 mm internal passages.
