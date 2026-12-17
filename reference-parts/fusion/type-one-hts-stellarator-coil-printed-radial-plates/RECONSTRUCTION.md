# Type One Energy printed stainless radial plate for a non-planar HTS stellarator coil (grade D stand-in): reconstruction

Structural plate that holds and positions the superconducting tape of a stellarator coil.

Catalog row `type-one-hts-stellarator-coil-printed-radial-plates` in [`../catalog.md`](../catalog.md). Process Metal AM (LPBF assumed), material 316L. **Fidelity D**: the role, material class and process are stated in conference abstracts (S1, S2); no geometry is published, so this is a placeholder of plausible size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `type-one-hts-stellarator-coil-printed-radial-plates.step` and `type-one-hts-stellarator-coil-printed-radial-plates.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Stellarator magnets using high temperature superconductors and advanced manufacturing (APS DPP 2022, JM09.10)](https://meetings-archive.aps.org/dpp/2022/jm09/10/) (Type One Energy and partners, 2022) | copyrighted, cited only (read via search summary) | printed non-planar stainless radial plates for a demonstration HTS coil |
| S2 | [High temperature superconductor and 3D additive manufacturing for non-planar stellarator coils (APS DPP 2020, CO08.10)](https://meetings-archive.aps.org/dpp/2020/co08/10/) (Type One Energy and partners, 2020) | copyrighted, cited only (read via search summary) | approach |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A flat racetrack plate with concentric grooves for the HTS stack, as in no-insulation radial-plate coils. The real plates follow a non-planar coil path; that shape is not published and is not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 240 mm | est.: racetrack length | +-100 |
| `wid` | 140 mm | est.: racetrack width | +-60 |
| `thk` | 12 mm | est.: plate thickness | +-6 |
| `bore_len` | 150 mm | est.: inner opening length | +-60 |
| `bore_wid` | 50 mm | est.: inner opening width | +-30 |
| `n_groove` | 4 count | est.: grooves (turns) for the HTS stack | +-2 |
| `groove_w` | 4.5 mm | est.: groove width for a 4 mm tape stack | +-1.5 |
| `groove_d` | 6 mm | est.: groove depth | +-2 |

## What the evidence pins down

- printed stainless-steel radial plates carrying the HTS winding of a non-planar demonstration coil (S1)

## Still guessed

- the whole geometry, including the non-planar shape, which is not modeled
- **Plausible, not from evidence:** the racetrack outline
- **Plausible, not from evidence:** four concentric grooves
- **Plausible, not from evidence:** every dimension

## Model and FT-1

- Bounding box 240.0 × 140.0 × 12.0 mm, volume 215.3 cm³ (1711.9 g in 316L by handbook density; 574.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.336x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.336 (up axis z, height 12.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.149 (up axis z, height 12.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0867 (up axis z, height 12.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 40 x 40 x 11 mm corner with three grooves, full size

## Printing it on FT-1

240 x 140 x 12 mm, far larger than FT-1. A full-size 40 x 40 x 11 mm corner with three grooves tests groove width and the land between grooves.
