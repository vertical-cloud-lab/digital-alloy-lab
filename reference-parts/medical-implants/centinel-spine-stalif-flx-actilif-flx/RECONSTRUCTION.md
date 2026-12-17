# Centinel Spine STALIF L FLX ALIF cage, typical size (laser-sintered Ti-6Al-4V): reconstruction

Placed from the front of the abdomen into the disc space (ALIF), with integrated screws that fix it to the adjacent vertebrae without a separate plate.

Catalog row `centinel-spine-stalif-flx-actilif-flx` in [`../catalog.md`](../catalog.md). Process LPBF (laser sintered; S1), material Ti-6Al-4V. **Fidelity D**: no dimension stated; a typical ALIF envelope

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `centinel-spine-stalif-flx-actilif-flx.step`, `centinel-spine-stalif-flx-actilif-flx.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [STALIF C FLX, M FLX, L FLX, Lateral-Oblique FLX, ACTILIF 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K173347.pdf) (US FDA, 2018-05-08) | US-gov public record | 510(k) summary |
| S2 | [Centinel Spine FLX platform passes 3,500 implantations](https://www.biospace.com/centinel-spine-s-unique-3d-printed-porous-titanium-flx-platform-experiences-rapid-market-acceptance-through-over-3-500-implantations) (BioSpace / Centinel Spine press release, 2020) | copyrighted, cited only | over 3,500 implantations |
| S3 | [openFDA 510(k) database record for K173347 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K173347%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

D-shape outline extruded, wedge across the depth, with a graft window and teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 32 mm | est.: typical ALIF width; none stated (S1) | +-6 |
| `W` | 25 mm | est.: typical ALIF depth; none stated (S1) | +-4 |
| `H` | 14 mm | est.: typical ALIF height; none stated (S1) | +-4 |
| `lordosis` | 10 deg | est.: typical lordosis; none stated (S1) | +-6 |
| `window_l` | 16 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 12.5 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- family type, material and process only (S1)

## Still guessed

- all dimensions
- the integrated plate and screws are omitted
- **Plausible, not from evidence:** d-shape outline
- **Plausible, not from evidence:** central graft window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 32.0 × 25.0 × 13.8 mm, volume 5.0 cm³ (22.2 g in Ti-6Al-4V by handbook density; 13.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.795 (up axis z, height 13.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.02 (up axis z, height 13.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.6 (up axis y, height 25.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 on a T3 plate at reduced scale if needed; envelope only.

## Regulatory route

- Regulator: FDA 510(k) K173347 (2018-05-08)
