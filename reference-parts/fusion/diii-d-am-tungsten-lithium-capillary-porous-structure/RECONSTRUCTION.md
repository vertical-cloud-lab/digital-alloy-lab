# DIII-D printed tungsten capillary porous structure for liquid lithium (grade D stand-in): reconstruction

Porous tungsten surface that holds liquid lithium in place under divertor plasma.

Catalog row `diii-d-am-tungsten-lithium-capillary-porous-structure` in [`../catalog.md`](../catalog.md). Process Metal AM (LPBF assumed), material W. **Fidelity D**: the concept (printed W CPS holding Li at the strike point) is stated (S1); no geometry is published.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `diii-d-am-tungsten-lithium-capillary-porous-structure.step` and `diii-d-am-tungsten-lithium-capillary-porous-structure.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Lithium transport and stability in capillary porous structures exposed to tokamak plasmas (APS DPP 2025, UI04.5)](https://meetings-archive.aps.org/dpp/2025/ui04/5) (DIII-D team and partners, 2025) | copyrighted, cited only (read via search summary) | AM W CPS with Li at the strike point |
| S2 | [Overview of advanced plasma-facing materials testing for Fusion Pilot Plants at DIII-D (Nucl. Mater. Energy)](https://doi.org/10.1016/j.nme.2026.102064) (DIII-D team and partners, 2026) | open access, cited only | programme overview |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A cup with a lithium reservoir under a six-layer woodpile lattice (0.4 mm bars, 0.4 mm pores) that stands for the capillary structure; six posts carry the lattice.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 47.8 mm | est.: DiMES head size | +-2 |
| `cup_h` | 8 mm | est.: cup height | +-3 |
| `rim` | 2 mm | est.: cup rim | +-1 |
| `floor` | 1.5 mm | est.: cup floor | +-0.5 |
| `res_h` | 3 mm | est.: lithium reservoir below the lattice | +-1.5 |
| `bar` | 0.4 mm | est.: lattice bar width | +-0.2 |
| `pore` | 0.4 mm | est.: lattice pore width | +-0.2 |
| `layers` | 6 count | est.: woodpile layers of 0.5 mm (3 mm lattice) | +-2 |

## What the evidence pins down

- printed tungsten porous structure filled with lithium, exposed at DIII-D's divertor strike point (S1)

## Still guessed

- the whole geometry, pore size and lattice type
- **Plausible, not from evidence:** the DiMES-size cup
- **Plausible, not from evidence:** a woodpile lattice of 0.4 mm bars and pores
- **Plausible, not from evidence:** the reservoir and posts

## Model and FT-1

- Bounding box 47.8 × 47.8 × 8.0 mm, volume 6.9 cm³ (132.7 g in W by handbook density; 18.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.984x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.984 (up axis z, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.749 (up axis z, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.435 (up axis z, height 8.0 mm)
- Fine features: smallest wall 0.394 mm at 0.984 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.394 mm at 0.984 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size half disk with the lattice

## Printing it on FT-1

About 48 mm across, just over the 47 mm usable width of FT-1's T3 bed: print a full-size half disk (about 48 x 24 x 8 mm). The 0.4 mm bars and pores are at FT-1's near-limit flags, which makes it a lattice-resolution test.
