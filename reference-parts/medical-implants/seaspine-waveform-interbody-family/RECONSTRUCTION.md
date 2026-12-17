# SeaSpine WaveForm TA curved cage, 36 x 11 mm, 9 mm, 8 deg (AM Ti-6Al-4V ELI): reconstruction

Placed through one side of the spine into the disc space (transforaminal lumbar interbody fusion), it restores height and holds graft while the vertebrae fuse.

Catalog row `seaspine-waveform-interbody-family` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V ELI. **Fidelity D**: only the GUDID string numbers (order uncertain) and a plausible curved shape; no drawing

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `seaspine-waveform-interbody-family.step`, `seaspine-waveform-interbody-family.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [WaveForm A Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210583.pdf) (US FDA, 2021-06-02) | US-gov public record | 510(k) summary |
| S2 | [WaveForm C Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201073.pdf) (US FDA, 2020-09-18) | US-gov public record | 510(k) summary |
| S3 | [WaveForm Lumbar Systems 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201755.pdf) (US FDA, 2020-12-15) | US-gov public record | 510(k) summary |
| S4 | [GUDID device descriptions, WaveForm (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22WaveForm%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | size strings |
| S5 | [openFDA 510(k) database record for K201073 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K201073%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Banana outline extruded and cut by the lordotic wedge; central window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 36 mm | S4 GUDID string (36 mm; which dimension it is, is uncertain) | +-2 |
| `W` | 11 mm | S4 GUDID string (11 mm; order uncertain) | +-2 |
| `H` | 9 mm | S4 GUDID string (9 mm; order uncertain) | +-2 |
| `lordosis` | 8 deg | S4 GUDID string (8 deg) | exact |
| `window_l` | 19.8 mm | est.: central graft window, about 55 % of the length | +-3 |
| `window_w` | 5 mm | est.: about 45 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 36 x 11 x 9 mm and 8 deg as GUDID numbers (S4), order uncertain

## Still guessed

- which number is which
- curvature
- lattice endplates
- window
- **Plausible, not from evidence:** banana curvature
- **Plausible, not from evidence:** graft window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 36.0 × 14.1 × 8.9 mm, volume 1.7 cm³ (7.4 g in Ti-6Al-4V ELI by handbook density; 4.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.24 (up axis z, height 8.87 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.995 (up axis z, height 8.87 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.578 (up axis z, height 8.87 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size (36 mm long): print the whole cage lying down.

## Regulatory route

- Regulator: FDA 510(k) K201073 (2020-09); K201755 (2020-12); K210583 (2021-06)
