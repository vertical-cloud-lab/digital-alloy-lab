# Osseus Aries-TC curved TLIF cage, 10 x 30 mm, 10 mm, 7 deg (3D-printed Ti-6Al-4V): reconstruction

Placed through one side of the spine into the disc space (transforaminal lumbar interbody fusion) to restore height and hold graft while the vertebrae fuse.

Catalog row `osseus-aries-lumbar-interbodies` in [`../catalog.md`](../catalog.md). Process powder bed fusion (3D printed; process not named), material Ti-6Al-4V. **Fidelity B**: width, length, height and lordosis are stated in GUDID record 1200-1203 (S3); the curvature, windows and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `osseus-aries-lumbar-interbodies.step`, `osseus-aries-lumbar-interbodies.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Aries Lumbar Interbodies 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K181347.pdf) (US FDA, 2018-08-15) | US-gov public record | 510(k) summary |
| S2 | [openFDA 510(k) database record for K181347 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K181347%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S3 | [GUDID record 1200-1203: 10x30x10, 7 Deg, Sterile, TLIF Interbody, Aries-TC](https://api.fda.gov/device/udi.json?search=version_or_model_number:%221200-1203%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | width, length, height and lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Banana outline extruded and cut by a wedge sloping across the width (convex side taller); two graft windows along the arc midline and teeth stepping along the length.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 30 mm | S3 GUDID 1200-1203 (stated; overall length along the chord) | exact |
| `W` | 10 mm | S3 GUDID 1200-1203 (stated) | exact |
| `H` | 10 mm | S3 GUDID 1200-1203 (stated); taken as the anterior (convex-side, tallest) height (est.) | exact |
| `lordosis` | 7 deg | S3 GUDID 1200-1203 (stated) | exact |
| `radius_k` | 0.75 mm | est.: arc radius of the cage midline as a fraction of the length (typical TLIF banana) | +-0.2 |
| `win_l` | 7.5 mm | est.: two graft windows either side of a central strut | +-2 |
| `win_w` | 4.5 mm | est.: about 45 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 10 x 30 mm, 10 mm, 7 deg (S3 GUDID 1200-1203)
- 3D-printed Ti-6Al-4V (S1)

## Still guessed

- that TC is curved, and its arc radius
- windows
- which side the stated height is measured on
- inserter attachment (left out)
- **Plausible, not from evidence:** banana curvature (TC read as curved)
- **Plausible, not from evidence:** two graft windows
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** porous body drawn solid in the envelope

## Model and FT-1

- Bounding box 30.0 × 12.3 × 10.0 mm, volume 1.9 cm³ (8.4 g in Ti-6Al-4V by handbook density; 5.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.19 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.694 (up axis z, height 10.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole cage lying flat.

## Regulatory route

- Regulator: FDA 510(k) K181347 (2018-08)
