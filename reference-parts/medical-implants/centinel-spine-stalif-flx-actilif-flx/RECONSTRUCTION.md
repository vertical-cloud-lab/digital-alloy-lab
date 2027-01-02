# Centinel Spine STALIF M FLX anterior lumbar integrated cage SMF331312-21, 33 x 21 mm, 13 mm, 12 deg (laser-sintered Ti-6Al-4V): reconstruction

Placed from the front of the abdomen into a lower lumbar disc space (ALIF); screws through its anterior wall fix it to the vertebrae above and below, so no separate anterior plate is needed.

Catalog row `centinel-spine-stalif-flx-actilif-flx` in [`../catalog.md`](../catalog.md). Process LPBF (laser sintered; S1), material Ti-6Al-4V. **Fidelity B**: width, AP depth, height and lordosis are one GUDID record's stated size (S4); the outline, screw holes, window and teeth are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `centinel-spine-stalif-flx-actilif-flx.step`, `centinel-spine-stalif-flx-actilif-flx.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [STALIF C FLX, M FLX, L FLX, Lateral-Oblique FLX, ACTILIF 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K173347.pdf) (US FDA, 2018-05-08) | US-gov public record | the FLX family (C, M, L, Lateral-Oblique FLX and ACTILIF FLX), laser-sintered porous Ti-6Al-4V, integrated fixation |
| S2 | [Centinel Spine FLX platform passes 3,500 implantations](https://www.biospace.com/centinel-spine-s-unique-3d-printed-porous-titanium-flx-platform-experiences-rapid-market-acceptance-through-over-3-500-implantations) (BioSpace / Centinel Spine press release, 2020) | copyrighted, cited only | over 3,500 implantations |
| S3 | [openFDA 510(k) database record for K173347 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K173347%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S4 | [GUDID record SMF331312-21: STALIF M FLX 33 x 13 x 12 Degrees, 21 AP](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22SMF331312-21%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | width, height, lordosis and AP depth of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

D-shaped outline extruded and cut by a lordotic wedge across the AP depth, with a graft window and teeth (medlib.interbody_cage); three 5.5 mm screw bores cut through the anterior wall at 40 deg toward the endplates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 33 mm | S4 GUDID SMF331312-21 (stated 33 mm; the mediolateral width, the first number of every M FLX size) | exact |
| `W` | 21 mm | S4 GUDID SMF331312-21 (stated 21 AP) | exact |
| `H` | 13 mm | S4 GUDID SMF331312-21 (stated 13 mm); taken as the anterior (tall) height, est. | exact |
| `lordosis` | 12 deg | S4 GUDID SMF331312-21 (stated 12 degrees) | exact |
| `window_l` | 15 mm | est.: central graft window behind the screw-bearing anterior wall | +-3 |
| `window_w` | 9 mm | est. | +-2 |
| `window_y` | -1.5 mm | est.: window center, behind the anterior wall that carries the screws | +-1.5 |
| `screw_d` | 5.5 mm | est.: bore for a lumbar integrated screw (screw sizes not read) | +-0.8 |
| `screw_x` | 8.5 mm | est.: the two caudal screws either side of the midline; the cranial one on it | +-2 |
| `screw_tilt` | 40 deg | est.: screw tilt from the horizontal, toward the endplates | +-8 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 33 mm wide, 21 mm AP, 13 mm, 12 deg (S4, GUDID SMF331312-21)
- laser-sintered porous Ti-6Al-4V with integrated fixation (S1)

## Still guessed

- outline
- number, size and angle of the screw holes
- whether 13 mm is the anterior height
- window
- the randomized porous lattice (drawn solid)
- **Plausible, not from evidence:** D-shaped outline (flat posterior edge, convex anterior face)
- **Plausible, not from evidence:** three integrated screw holes through the anterior wall, two caudal and one cranial
- **Plausible, not from evidence:** central graft window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 33.0 × 21.0 × 13.0 mm, volume 3.8 cm³ (16.7 g in Ti-6Al-4V by handbook density; 10.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.846 (up axis z, height 13.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.05 (up axis z, height 13.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.612 (up axis z, height 13.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on D40 (39.8 mm, 15 mm tall). Print the whole cage lying on one endplate.

## Regulatory route

- Regulator: FDA 510(k) K173347 (2018-05-08)
