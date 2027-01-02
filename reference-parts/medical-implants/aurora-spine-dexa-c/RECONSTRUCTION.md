# Aurora Spine DEXA-C cervical cage 116-14167-07-MD, 14 x 16 mm, 7 mm, 7 deg (3D-printed Ti): reconstruction

Placed from the front of the neck into the disc space (ACDF) to restore height and hold graft.

Catalog row `aurora-spine-dexa-c` in [`../catalog.md`](../catalog.md). Process powder bed fusion (3D printed; process not named), material Ti-6Al-4V. **Fidelity B**: footprint, height and lordosis are one GUDID record's stated size (S3); which of 14 and 16 mm is the depth, the window and the teeth are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aurora-spine-dexa-c.step`, `aurora-spine-dexa-c.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [DEXA-C Cervical Interbody 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210521.pdf) (US FDA, 2021-08-02) | US-gov public record | 3D-printed porous Ti per ASTM F3001, three density options |
| S2 | [openFDA 510(k) database record for K210521 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K210521%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S3 | [GUDID record 116-14167-07-MD: DEXA-C Cervical Interbody System, Mid Density 14mm x 16mm x 7° x 7mm](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22116-14167-07-MD%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | footprint, height and lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle extruded and cut by a wedge; window and teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 16 mm | S3 GUDID 116-14167-07-MD (stated 14 x 16 mm); 16 taken as the mediolateral width (est. order) | exact |
| `W` | 14 mm | S3 GUDID 116-14167-07-MD (stated); 14 taken as the AP depth (est. order) | exact |
| `H` | 7 mm | S3 GUDID 116-14167-07-MD (stated 7 mm); taken as the anterior (tall) height, est. | exact |
| `lordosis` | 7 deg | S3 GUDID 116-14167-07-MD (stated 7 deg) | exact |
| `window_l` | 8.8 mm | est.: central graft window, about 55 % of the width | +-3 |
| `window_w` | 7 mm | est.: about 50 % of the depth | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 14 x 16 mm, 7 mm, 7 deg (S3, GUDID 116-14167-07-MD)
- porous, three density options (S1; low, mid and high in S3's list)

## Still guessed

- which of 14 and 16 mm is the AP depth
- whether 7 mm is the anterior height
- window
- teeth
- titanium alloy grade (S1 says Ti per ASTM F3001, taken as Ti-6Al-4V)
- **Plausible, not from evidence:** rounded rectangle
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 16.0 × 14.0 × 7.0 mm, volume 0.9 cm³ (3.9 g in Ti-6Al-4V by handbook density; 2.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.57 (up axis z, height 7.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.86 (up axis z, height 7.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.08 (up axis z, height 7.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall) and D25 (24.8 mm, 15 mm tall). Print the whole cage lying on one endplate.

## Regulatory route

- Regulator: FDA 510(k) K210521 (2021-08)
