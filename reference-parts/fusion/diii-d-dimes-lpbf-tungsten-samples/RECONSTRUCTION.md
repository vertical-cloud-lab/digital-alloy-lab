# DIII-D DiMES LPBF tungsten sample (grade D stand-in, DiMES-size cap): reconstruction

Material sample exposed to divertor plasma through DIII-D's DiMES port.

Catalog row `diii-d-dimes-lpbf-tungsten-samples` in [`../catalog.md`](../catalog.md). Process LPBF, material W. **Fidelity D**: the exposure, heat fluxes and density are stated (S1); the sample geometry is not, so this is a DiMES-size placeholder.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `diii-d-dimes-lpbf-tungsten-samples.step` and `diii-d-dimes-lpbf-tungsten-samples.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Performance analysis of additively manufactured tungsten through L-mode and H-mode plasma exposures in DIII-D (PSI conference contribution)](https://plan.events.mpg.de/event/187/contributions/2963/) (DIII-D team and partners, 2026) | copyrighted, cited only | LPBF W ~95 % dense; L-mode 1.1-1.3 MW/m2, H-mode 1.4-1.6 MW/m2 with ELMs 3.5-4.0 MW/m2 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A flat disk of DiMES-head size with a chamfered edge and a boss with a mounting hole behind; the printed tungsten face sits flush with the divertor floor.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 47.8 mm | est.: DiMES head size (about 4.8 cm) | +-2 |
| `thk` | 6 mm | est. | +-3 |
| `boss_d` | 16 mm | est.: mounting boss | +-6 |
| `boss_h` | 6 mm | est. | +-3 |
| `hole_d` | 5 mm | est.: tapped hole, drawn plain | +-2 |
| `edge_ch` | 0.5 mm | est. | +-0.3 |

## What the evidence pins down

- LPBF tungsten, about 95 % of theoretical density (S1)
- exposed in DiMES in L-mode (1.1-1.3 MW/m2) and H-mode (1.4-1.6 MW/m2, ELMs to 3.5-4.0 MW/m2) (S1)

## Still guessed

- the sample's shape and size
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** the mounting boss

## Model and FT-1

- Bounding box 47.8 × 47.8 × 12.0 mm, volume 11.8 cm³ (226.9 g in W by handbook density; 31.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.917x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.917 (up axis z, height 12.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.749 (up axis z, height 12.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.435 (up axis z, height 12.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size half disk, boss trimmed to 11 mm overall

## Printing it on FT-1

About 48 mm across and 12 mm tall with its boss, just over the 47 mm usable width and 11 mm height of FT-1's T3 bed: it fits at 0.92x, or print a full-size half disk with the boss trimmed by 1 mm. Useful only as a fit check until the real sample geometry is known.
