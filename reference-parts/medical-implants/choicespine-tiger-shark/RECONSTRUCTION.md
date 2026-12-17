# ChoiceSpine TiGer Shark cage, typical size (EBM Ti-6Al-4V ELI): reconstruction

Placed through one side into the disc space (TLIF) to restore height and hold graft while the vertebrae fuse.

Catalog row `choicespine-tiger-shark` in [`../catalog.md`](../catalog.md). Process EBM (S1), material Ti-6Al-4V ELI. **Fidelity D**: no size stated; typical envelope

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `choicespine-tiger-shark.step`, `choicespine-tiger-shark.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [TiGer Shark System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172816.pdf) (US FDA, 2018-01-26) | US-gov public record | 510(k) summary |
| S2 | [openFDA 510(k) database record for K172816 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K172816%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Banana outline extruded and cut by the lordotic wedge; window and teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 32 mm | est. | +-4 |
| `W` | 10 mm | est. | +-2 |
| `H` | 11 mm | est. | +-3 |
| `lordosis` | 6 deg | est. | +-6 |
| `window_l` | 16 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 4 mm | est.: about 40 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- EBM Ti-6Al-4V ELI (S1)

## Still guessed

- all dimensions
- whether it is curved or straight
- **Plausible, not from evidence:** curved outline
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 32.0 × 12.7 × 10.9 mm, volume 2.1 cm³ (9.5 g in Ti-6Al-4V ELI by handbook density; 5.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.01 (up axis z, height 10.9 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.12 (up axis z, height 10.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.65 (up axis z, height 10.9 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size.

## Regulatory route

- Regulator: FDA 510(k) K172816 (2018-01)
