# Orthofix FORZA Ti straight spacer, 9 x 27 mm, 12 mm, 0 deg (3D-printed Ti-6Al-4V): reconstruction

A posterior lumbar interbody spacer that restores disc height and holds bone graft while the vertebrae fuse; pedicle screws carry most of the load.

Catalog row `orthofix-forza-ti-spacer` in [`../catalog.md`](../catalog.md). Process powder bed fusion (3D printing; S1), material Ti-6Al-4V. **Fidelity B**: width, length, height and lordosis are stated in GUDID record 38-2112SP (S4); the nose, window, teeth and inserter hole are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `orthofix-forza-ti-spacer.step`, `orthofix-forza-ti-spacer.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [FORZA Ti Spacer System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K203576.pdf) (US FDA, 2021-03-03) | US-gov public record | 510(k) summary |
| S2 | [GUDID device descriptions, FORZA (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22FORZA%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | family sizes (includes PEEK variants) |
| S3 | [openFDA 510(k) database record for K203576 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K203576%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S4 | [GUDID record 38-2112SP: 9W X 27L X 12H, 0 deg STRAIGHT, STERILE (FORZA Ti)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2238-2112SP%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | width, length, height and lordosis (0 deg) of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded to the stated height (0 deg, so no wedge slope); window, teeth and inserter hole cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 27 mm | S4 GUDID 38-2112SP (stated) | exact |
| `W` | 9 mm | S4 GUDID 38-2112SP (stated) | exact |
| `H` | 12 mm | S4 GUDID 38-2112SP (stated) | exact |
| `lordosis` | 0 deg | S4 GUDID 38-2112SP (stated 0 deg) | exact |
| `nose` | 7 mm | est.: bullet nose length for distraction on insertion | +-2 |
| `tip_w` | 4 mm | est. | +-1 |
| `window_l` | 13.5 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 4.5 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |
| `inserter_d` | 4 mm | est.: threaded inserter hole at the trailing end | +-0.5 |

## What the evidence pins down

- 9 x 27 mm, 12 mm, 0 deg, straight (S4 GUDID 38-2112SP)
- 3D-printed Ti-6Al-4V (S1)

## Still guessed

- nose
- window
- teeth
- gradient pore structure
- **Plausible, not from evidence:** bullet outline
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** porous body drawn solid in the envelope

## Model and FT-1

- Bounding box 27.0 × 9.0 × 12.0 mm, volume 1.8 cm³ (8.1 g in Ti-6Al-4V by handbook density; 4.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.22 (up axis y, height 9.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.25 (up axis z, height 12.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.746 (up axis z, height 12.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Lay it on its side (lying flat it is 12 mm tall, over T3's 11 mm) and print the whole spacer.

## Regulatory route

- Regulator: FDA 510(k) K203576 (2021-03)
