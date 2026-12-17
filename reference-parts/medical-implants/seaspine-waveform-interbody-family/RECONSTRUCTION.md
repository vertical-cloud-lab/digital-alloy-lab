# SeaSpine WaveForm TA curved cage, 11 x 36 mm, 9 mm, 8 deg (AM Ti-6Al-4V ELI): reconstruction

Placed through one side of the spine into the disc space (transforaminal lumbar interbody fusion), it restores height and holds graft while the vertebrae fuse.

Catalog row `seaspine-waveform-interbody-family` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V ELI. **Fidelity B**: width, length, height and lordosis are stated in GUDID record WT1-136098 (S6); the curvature, windows and teeth are plausible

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
| S6 | [GUDID record WT1-136098: Interbody, 11mm x 36mm x 9mm, 8 Deg, 3D (WaveForm TA)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22WT1-136098%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | width, length, height and lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Banana outline extruded and cut by a wedge sloping across the width (convex side taller); two graft windows along the arc midline and teeth stepping along the length.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 36 mm | S6 GUDID WT1-136098 (stated; overall length along the chord) | exact |
| `W` | 11 mm | S6 GUDID WT1-136098 (stated) | exact |
| `H` | 9 mm | S6 GUDID WT1-136098 (stated); taken as the anterior (convex-side, tallest) height (est.) | exact |
| `lordosis` | 8 deg | S6 GUDID WT1-136098 (stated) | exact |
| `radius_k` | 0.75 mm | est.: arc radius of the cage midline as a fraction of the length (typical TLIF banana) | +-0.2 |
| `win_l` | 9 mm | est.: two graft windows either side of a central strut | +-3 |
| `win_w` | 5 mm | est.: about 45 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 11 x 36 mm, 9 mm, 8 deg (S6 GUDID WT1-136098)
- AM Ti-6Al-4V ELI (S1-S3)

## Still guessed

- arc radius
- windows
- which side the stated height is measured on
- lattice endplates
- **Plausible, not from evidence:** banana curvature
- **Plausible, not from evidence:** two graft windows
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** porous body drawn solid in the envelope

## Model and FT-1

- Bounding box 36.0 × 14.1 × 9.0 mm, volume 2.2 cm³ (9.6 g in Ti-6Al-4V ELI by handbook density; 5.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.22 (up axis z, height 9.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.995 (up axis z, height 9.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.578 (up axis z, height 9.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print the whole cage lying flat.

## Regulatory route

- Regulator: FDA 510(k) K201073 (2020-09); K201755 (2020-12); K210583 (2021-06)
