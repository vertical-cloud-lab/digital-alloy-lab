# Medicrea IMPIX 3D Print cage, typical size (AM Ti-6Al-4V ELI): reconstruction

Stock cage placed in the disc space to restore height and hold graft; the UNiD variants are matched to a patient's planned alignment.

Catalog row `medicrea-impix-3d-and-unid-ib3d` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V ELI. **Fidelity D**: no size stated; typical envelope of the class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medicrea-impix-3d-and-unid-ib3d.step`, `medicrea-impix-3d-and-unid-ib3d.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [IMPIX 3D Print Cages 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K163595.pdf) (US FDA, 2017-11-13) | US-gov public record | 510(k) summary |
| S2 | [UNiD IB3D ALIF 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K200316.pdf) (US FDA, 2020-10-30) | US-gov public record | 510(k) summary |
| S3 | [openFDA 510(k) database record for K163595 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K163595%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded and cut by the lordotic wedge; window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 26 mm | est.: typical lumbar cage length; none stated (S1) | +-4 |
| `W` | 10 mm | est. | +-2 |
| `H` | 11 mm | est. | +-3 |
| `lordosis` | 6 deg | est. | +-6 |
| `window_l` | 13 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 5 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- material and process only (S1)

## Still guessed

- all dimensions
- patient-matched UNiD variants differ per patient
- **Plausible, not from evidence:** bullet outline
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 26.0 × 10.0 × 10.9 mm, volume 1.5 cm³ (6.6 g in Ti-6Al-4V ELI by handbook density; 4.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis y, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.32 (up axis z, height 10.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.767 (up axis z, height 10.9 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size.

## Regulatory route

- Regulator: FDA 510(k) K163595 (2017-11); K200316 (2020-10)
