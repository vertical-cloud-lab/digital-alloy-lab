# Captiva Spine TirboLOX-L lumbar cage, 9.5 x 28 mm, 14 mm, 6 deg (3D-printed Ti-6Al-4V ELI): reconstruction

Placed in the disc space from behind (PLIF), usually in pairs, it restores disc height and holds bone graft while the vertebrae fuse.

Catalog row `captiva-spine-tirbolox` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; 3D printing, process not named), material Ti-6Al-4V ELI. **Fidelity C**: width, length and height are the GUDID string (S3); lordosis is one of the offered options; nose, windows and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `captiva-spine-tirbolox.step`, `captiva-spine-tirbolox.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [TirboLOX-L Lumbar IBFD 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K180990.pdf) (US FDA, 2018-08-13) | US-gov public record | 510(k) summary |
| S2 | [TirboLOX-C Cervical IBFD 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K181229.pdf) (US FDA, 2018-09-19) | US-gov public record | 510(k) summary |
| S3 | [GUDID device descriptions, TirboLOX (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22TirboLOX%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | sizes (company search) |
| S4 | [openFDA 510(k) database record for K180990 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K180990%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded and cut by the lordotic wedge; window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 28 mm | S3 GUDID (stated) | exact |
| `W` | 9.5 mm | S3 GUDID (stated) | exact |
| `H` | 14 mm | S3 GUDID (stated height); taken as the tall end, est. | +-1 |
| `lordosis` | 6 deg | S1 (3, 6 and 15 deg offered; 6 deg chosen as a typical option) | est. |
| `window_l` | 14 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 4.8 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 9.5 x 28 x 14 mm (S3)
- lordosis offered in 3, 6 and 15 deg (S1)

## Still guessed

- nose
- windows
- which lordosis the 14 mm GUDID size has
- **Plausible, not from evidence:** bullet nose
- **Plausible, not from evidence:** central window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole

## Model and FT-1

- Bounding box 28.0 × 9.5 × 13.9 mm, volume 2.1 cm³ (9.1 g in Ti-6Al-4V ELI by handbook density; 5.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.16 (up axis y, height 9.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.17 (up axis y, height 9.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.719 (up axis z, height 13.9 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size (28 x 9.5 x 14 mm). Print the whole cage.

## Regulatory route

- Regulator: FDA 510(k) K180990 (2018-08); K181229 (2018-09)
