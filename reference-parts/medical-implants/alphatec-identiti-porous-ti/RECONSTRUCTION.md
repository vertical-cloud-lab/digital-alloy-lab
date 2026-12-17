# Alphatec IdentiTi LIF porous Ti spacer 100-10184515-S, 10 x 18 x 45 mm, 15 deg (additive CP Ti): reconstruction

Placed from the side (lateral lumbar interbody fusion) into the disc space, it restores height and holds bone graft while the vertebrae fuse.

Catalog row `alphatec-identiti-porous-ti` in [`../catalog.md`](../catalog.md). Process powder bed fusion (layer-wise additive porous Ti; process not named), material CP Ti. **Fidelity B**: length, width, height and lordosis are one GUDID record's stated sizes (S4, structured fields); the window, corner radius and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `alphatec-identiti-porous-ti.step`, `alphatec-identiti-porous-ti.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [IdentiTi Porous Ti Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K183705.pdf) (US FDA, 2019-03-01) | US-gov public record | material (CP Ti per ASTM F67) and the layer-wise porous build |
| S2 | [GUDID device descriptions, IdentiTi (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22IdentiTi%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | the IdentiTi size list (brand search) |
| S3 | [openFDA 510(k) database record for K183705 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K183705%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S4 | [GUDID record 100-10184515-S: IDENTITi LIF POROUS Ti SPACER, 10 x 18 x 45 mm, 15° (structured sizes: height 10 mm, width 18 mm, length 45 mm, angle 15°)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22100-10184515-S%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | length, width, height and lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle extruded and cut by a wedge across the width; window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 45 mm | S4 GUDID 100-10184515-S (stated length) | exact |
| `W` | 18 mm | S4 GUDID 100-10184515-S (stated width) | exact |
| `H` | 10 mm | S4 GUDID 100-10184515-S (stated height); taken as the tall (anterior) side, est. | exact |
| `lordosis` | 15 deg | S4 GUDID 100-10184515-S (stated angle) | exact |
| `window_l` | 22.5 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 9 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 10 x 18 x 45 mm, 15 deg (S4, GUDID 100-10184515-S)

## Still guessed

- whether 10 mm is the anterior or the posterior height
- window
- corner radius
- porous structure
- **Plausible, not from evidence:** rounded rectangle
- **Plausible, not from evidence:** central window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 45.0 × 18.0 × 10.0 mm, volume 4.1 cm³ (18.5 g in CP Ti by handbook density; 11.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.782 (up axis y, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.454 (up axis y, height 18.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print the whole cage lying on one endplate.

## Regulatory route

- Regulator: FDA 510(k) K183705 (2019-03); K202812 (2020-12); K242364 (2024-10)
