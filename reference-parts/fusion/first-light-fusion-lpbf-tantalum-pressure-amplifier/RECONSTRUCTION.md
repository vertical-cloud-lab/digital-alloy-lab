# First Light Fusion LPBF tantalum pressure amplifier (grade D stand-in): reconstruction

Projectile-driven target component that amplifies the impact pressure onto the fusion fuel.

Catalog row `first-light-fusion-lpbf-tantalum-pressure-amplifier` in [`../catalog.md`](../catalog.md). Process LPBF, material Ta. **Fidelity D**: the material, process and role are stated (S1, S2); no geometry is published, so the shape and every dimension are plausible stand-ins.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `first-light-fusion-lpbf-tantalum-pressure-amplifier.step` and `first-light-fusion-lpbf-tantalum-pressure-amplifier.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [First Light Fusion scales up its Pressure Amplifier production with additive manufacturing](https://firstlightfusion.com/media/first-light-fusion-pressure-amplifier-production-additive-manufacturing/) (First Light Fusion, 2025) | copyrighted, cited only | AM tantalum components matched machined ones under shock compression; Croom Medical, TALOS LPBF |
| S2 | [Equation of state measurements of additively manufactured tantalum up to 437 GPa (J. Appl. Phys. 137, 215903)](https://doi.org/10.1063/5.0264514) (First Light Fusion and partners, 2025-06-03) | CC BY-NC-ND 4.0 (cited only) | AM Ta shock data |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A stand-in only: First Light describes the amplifier as a target structure that shapes the shock from a projectile impact to compress the fuel. The cylinder, cone and fuel site here are placeholders at a plausible centimeter scale.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 24 mm | est.: centimeter-scale amplifier body | +-12 |
| `h` | 16 mm | est. | +-8 |
| `cone_d` | 18 mm | est.: mouth of the converging cavity on the impact face | +-8 |
| `fuel_d` | 2 mm | est.: central fuel site | +-1.5 |
| `fuel_z` | 10 mm | est.: depth of the fuel site below the impact face | +-5 |
| `vent_d` | 1 mm | est.: fill / vent hole to the fuel site | +-0.5 |

## What the evidence pins down

- LPBF tantalum, made by Croom Medical's TALOS process (S1)
- printed Ta matched machined Ta under shock compression; EOS data to 437 GPa (S1, S2)

## Still guessed

- the whole geometry
- **Plausible, not from evidence:** the cylindrical body
- **Plausible, not from evidence:** the converging conical cavity
- **Plausible, not from evidence:** the fuel site and vent

## Model and FT-1

- Bounding box 24.0 × 24.0 × 16.0 mm, volume 6.3 cm³ (103.8 g in Ta by handbook density; 16.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.938x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis z, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.938 (up axis z, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.867 (up axis z, height 16.0 mm)
- Fine features: none flagged
- Full-size section that fits: whole part (stand-in)

## Printing it on FT-1

Fits FT-1's D40 bed at full size (in a printable alloy, not tantalum); not useful until real geometry is known.
