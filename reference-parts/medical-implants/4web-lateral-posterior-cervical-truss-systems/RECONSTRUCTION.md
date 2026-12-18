# 4WEB lateral truss cage, 18 x 40 mm, 12 mm (est.), 6 deg (AM Ti-6Al-4V): reconstruction

Lateral (and, in smaller sizes, posterior and cervical) truss interbody cage that spans the disc space and carries load while bone grows through the open truss.

Catalog row `4web-lateral-posterior-cervical-truss-systems` in [`../catalog.md`](../catalog.md). Process 4WEB additive manufacturing process (powder bed type not stated), material Ti-6Al-4V. **Fidelity D**: only an 18 x 40 mm lateral footprint is named (secondary press summary); heights, lordosis and the truss layout are typical for the class and not published here.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `4web-lateral-posterior-cervical-truss-systems.step`, `4web-lateral-posterior-cervical-truss-systems.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Posterior Spine Truss System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171351.pdf) (US FDA, 2017-09-08) | US-gov public record | 510(k) summary |
| S2 | [Lateral Spine Truss System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172392.pdf) (US FDA, 2017-11-07) | US-gov public record | lateral truss 510(k) summary: Ti-6Al-4V, 4WEB additive manufacturing |
| S3 | [Cervical Spine Truss System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K173159.pdf) (US FDA, 2018-01-08) | US-gov public record | 510(k) summary |
| S4 | [Bone Mineralization and Spinal Fusion Evaluation of a Truss-based Interbody Fusion Device](https://doi.org/10.1097/brs.0000000000004256) (Kiapour A et al., Spine, 2022) | copyrighted, cited only | strut diameters of the truss study |
| S5 | [openFDA 510(k) database record for K171351 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K171351%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S6 | [GUDID record LSTS-MD1814-50-SP (4WEB Medical lateral truss cage)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22LSTS-MD1814-50-SP%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | confirms sterile metallic interbody cage records; no description or size is given, so no dimension is taken |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Same open-truss construction as the ASTS reconstruction at the 18 x 40 mm footprint.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 40 mm | press summary of a biomechanical comparison (secondary; est.) | +-3 |
| `W` | 18 mm | same (est.) | +-2 |
| `h_ant` | 12 mm | est.: typical lateral cage height | +-3 |
| `lordosis` | 6 deg | est.: typical lordotic lateral cage | +-6 |
| `dome` | 1 mm | est.: slight convexity as on the ASTS (see the ASTS reconstruction) | +-1 |
| `strut_d` | 1.1 mm | est.: 0.75-1.5 mm range of the S4 truss study | +-0.3 |
| `rim_w` | 1.2 mm | est. | +-0.4 |
| `rim_t` | 0.8 mm | est. | +-0.3 |
| `corner_r` | 4 mm | est. | +-1.5 |
| `spacing` | 9 mm | est. | +-2 |

## What the evidence pins down

- 18 x 40 mm footprint is named in a secondary source (est.)
- open-truss construction in Ti-6Al-4V

## Still guessed

- heights
- lordosis
- strut diameter and layout
- footprint (GUDID gives no sizes, S6)
- **Plausible, not from evidence:** whole truss layout (taken from the ASTS reconstruction)
- **Plausible, not from evidence:** height and lordosis
- **Plausible, not from evidence:** endplate rims

## Model and FT-1

- Bounding box 40.0 × 18.0 × 12.3 mm, volume 0.7 cm³ (3.3 g in Ti-6Al-4V by handbook density; 2.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.896x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.896 (up axis z, height 12.28 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.862 (up axis z, height 12.28 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.501 (up axis z, height 12.28 mm)
- Fine features: none flagged
- Full-size section that fits: lower-11mm: the lower 10.9 mm of the cage at full size (40 x 18 x 10.8 mm) on a T3 plate; or a 20 mm half-length (20 x 18 x 12.3 mm) on a D40 plate.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.89x, on T3 (112 x 51 mm, 11 mm tall). Lying flat it is 12.3 mm tall, 1.3 mm over T3's 11 mm build height, and it is wider across than a D40 plate takes. Print the full-size piece lower-11mm (the lower part of the cage, on a T3 plate), or the whole cage at the scale above.

## Regulatory route

- Regulator: FDA 510(k) K171351 (2017-09); K172392 (2017-11); K173159 (2018-01)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-11mm.stl` ([preview](print/lower-11mm.png)) | 40 x 18 x 10.8 | T3 | the lower 10.9 mm of the truss cage at full size |
