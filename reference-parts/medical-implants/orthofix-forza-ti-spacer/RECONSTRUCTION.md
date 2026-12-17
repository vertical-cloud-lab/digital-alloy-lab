# Orthofix FORZA Ti spacer, 10 x 28 mm, 10 mm (3D-printed Ti-6Al-4V): reconstruction

A posterior lumbar interbody spacer that restores disc height and holds bone graft while the vertebrae fuse; pedicle screws carry most of the load.

Catalog row `orthofix-forza-ti-spacer` in [`../catalog.md`](../catalog.md). Process powder bed fusion (3D printing; S1), material Ti-6Al-4V. **Fidelity D**: only family ranges are stated (S2); the chosen size and the shape are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `orthofix-forza-ti-spacer.step`, `orthofix-forza-ti-spacer.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [FORZA Ti Spacer System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K203576.pdf) (US FDA, 2021-03-03) | US-gov public record | 510(k) summary |
| S2 | [GUDID device descriptions, FORZA (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22FORZA%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | family sizes (includes PEEK variants) |
| S3 | [openFDA 510(k) database record for K203576 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K203576%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded and cut by a wedge; window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 28 mm | S2 GUDID (24 or 28 mm offered; 28 chosen) | exact |
| `W` | 10 mm | S2 GUDID (10 or 12 mm offered; 10 chosen) | exact |
| `H` | 10 mm | S2 GUDID (6.5-12.5 mm range; 10 mm chosen as mid-range) | +-3 |
| `lordosis` | 6 deg | est.: common lordotic option; not stated for this family | +-6 |
| `window_l` | 14 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 5 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 10 and 12 mm widths, 24 and 28 mm lengths, 6.5-12.5 mm heights (S2)

## Still guessed

- lordosis
- nose
- window
- gradient pore structure
- **Plausible, not from evidence:** bullet outline
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** lordosis 6 deg

## Model and FT-1

- Bounding box 28.0 × 10.0 × 9.9 mm, volume 1.4 cm³ (6.2 g in Ti-6Al-4V by handbook density; 3.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.11 (up axis z, height 9.9 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.23 (up axis z, height 9.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.717 (up axis z, height 9.9 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size.

## Regulatory route

- Regulator: FDA 510(k) K203576 (2021-03)
