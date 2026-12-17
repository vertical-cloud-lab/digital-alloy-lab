# Precision Spine ShurFit 3D titanium cage, typical size (AM Ti-6Al-4V ELI): reconstruction

Placed in the disc space to restore height and hold graft while the vertebrae fuse.

Catalog row `precision-spine-shurfit-3d-titanium` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; type not stated), material Ti-6Al-4V ELI. **Fidelity D**: no size stated; typical envelope

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `precision-spine-shurfit-3d-titanium.step`, `precision-spine-shurfit-3d-titanium.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ShurFit Lumbar Interbody 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K212075.pdf) (US FDA, 2021-12-08) | US-gov public record | 510(k) summary |
| S2 | [openFDA 510(k) database record for K212075 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K212075%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded and cut by the lordotic wedge; window and teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 28 mm | est. | +-4 |
| `W` | 10 mm | est. | +-2 |
| `H` | 11 mm | est. | +-3 |
| `lordosis` | 6 deg | est. | +-6 |
| `window_l` | 14 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 5 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- material only (S1)

## Still guessed

- all dimensions
- **Plausible, not from evidence:** bullet outline
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 28.0 × 10.0 × 10.9 mm, volume 1.6 cm³ (7.1 g in Ti-6Al-4V ELI by handbook density; 4.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis y, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.23 (up axis z, height 10.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.717 (up axis z, height 10.9 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size.

## Regulatory route

- Regulator: FDA 510(k) K212075 (2021-12)
