# DIII-D DiMES LPBF tungsten samples (6 mm top hats, flush and 10-degree angled): reconstruction

Material sample of printed tungsten exposed to divertor plasma through DIII-D's DiMES port.

Catalog row `diii-d-dimes-lpbf-tungsten-samples` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M290), material W. **Fidelity D**: the 6 mm diameter, the top-hat form and the flush and 10-degree angled positions are stated (S2); the head height and the brim are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `diii-d-dimes-lpbf-tungsten-samples.step` and `diii-d-dimes-lpbf-tungsten-samples.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Performance analysis of additively manufactured tungsten through L-mode and H-mode plasma exposures in DIII-D (PSI conference contribution)](https://plan.events.mpg.de/event/187/contributions/2963/) (DIII-D team and partners, 2026) | copyrighted, cited only | LPBF W ~95 % dense; L-mode 1.1-1.3 MW/m2, H-mode 1.4-1.6 MW/m2 with ELMs 3.5-4.0 MW/m2 |
| S2 | [Comparative qualification of advanced plasma-facing materials for fusion pilot plants through public- and private-sector experiments in DIII-D (arXiv 2607.23400v3)](https://arxiv.org/abs/2607.23400) (PPPL, UW-Madison, University of Birmingham, NC State, ORNL, General Atomics and partners, 2026-12-06) | arXiv preprint, cited only | LPBF W on an EOS M290 at 602 J/mm3, 18.7 g/cm3 (~97 %); standard DiMES 6 mm diameter top hat; seven-button holder, flush or 10-degree angled |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Two DiMES top-hat buttons side by side: a flush one and one with its 6 mm face tilted 10 degrees, as both are exposed in DiMES's seven-button holder.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `head_d` | 6 mm | S2: standard DiMES 6 mm diameter top-hat samples | +-0 |
| `angle` | 10 deg | S2: flush or 10-degree angled samples in the seven-button holder | +-0 |
| `head_h` | 2 mm | est.: height of the 6 mm head above the brim | +-1 |
| `brim_d` | 8 mm | est.: top-hat brim that the holder clamps (S2 mentions the top-hat edge, size not given) | +-1.5 |
| `brim_h` | 1 mm | est.: brim thickness | +-0.5 |
| `pitch` | 12 mm | display only: the flush and angled samples drawn side by side | +-0 |

## What the evidence pins down

- LPBF tungsten on an EOS M290, 18.7 g/cm3 (about 97 %) (S2)
- exposed in DiMES in L-mode and H-mode (S1, S2)

## Still guessed

- the head height and the brim
- **Plausible, not from evidence:** the head height
- **Plausible, not from evidence:** the brim diameter and thickness

## Model and FT-1

- Bounding box 20.0 × 8.0 × 3.0 mm, volume 0.2 cm³ (3.8 g in W by handbook density; 0.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.67 (up axis z, height 3.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.79 (up axis z, height 3.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.04 (up axis z, height 3.0 mm)
- Fine features: none flagged
- Full-size section that fits: whole buttons at full size

## Printing it on FT-1

Each button is 8 mm across and 3 mm tall, so whole samples fit either FT-1 bed many times over; at this size they only test small-feature accuracy: the 6 mm diameter, the brim step and the 10-degree face.
