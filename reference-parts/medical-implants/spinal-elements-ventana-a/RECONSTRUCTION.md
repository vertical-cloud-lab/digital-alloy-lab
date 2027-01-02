# Spinal Elements Ventana A stand-alone ALIF cage, 37 x 29 mm, 16 mm, 12 deg, three screw holes (AM Ti-6Al-4V ELI): reconstruction

Placed from the front (anterior lumbar interbody fusion) into the disc space, with three screws through the cage into the adjacent vertebrae so it can stand alone without posterior screws.

Catalog row `spinal-elements-ventana-a` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V ELI. **Fidelity D**: no implant size is stated anywhere read; the envelope is a Ventana A trial's (S3, an instrument record) and the shape and screw holes are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `spinal-elements-ventana-a.step`, `spinal-elements-ventana-a.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Ventana A ALIF 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253559.pdf) (US FDA, 2026-02-25) | US-gov public record | 510(k) summary |
| S2 | [openFDA 510(k) database record for K253559 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K253559%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S3 | [GUDID record 14329-010: 37mm X 29mm 16mm, 12 deg, Interbody Trial/Rasp (Ventana A; an instrument, not an implant)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2214329-010%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the envelope of the matching trial, taken as an estimate of the implant's |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

D-shape outline extruded with a wedge across the depth; window and teeth cut from it, then three screw holes with head counterbores cut from the anterior face with plain CadQuery.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 37 mm | est.: width (side to side) of Ventana A trial 14329-010 (S3); not an implant record | +-4 |
| `W` | 29 mm | est.: depth (front to back) of trial 14329-010 (S3) | +-2 |
| `H` | 16 mm | est.: height of trial 14329-010 (S3), taken as the anterior (tallest) height | +-2 |
| `lordosis` | 12 deg | est.: angle of trial 14329-010 (S3); S1 allows three screws at 20 deg or less | +-6 |
| `window_l` | 20.4 mm | est.: central graft window, about 55 % of the width | +-3 |
| `window_w` | 14.5 mm | est.: about 50 % of the depth | +-2 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |
| `screw_hole_d` | 6 mm | est.: clearance for a 5.5 mm bone screw, typical of stand-alone ALIF screws (5.0-6.0 mm) | +-0.5 |
| `screw_head_d` | 8.5 mm | est.: counterbore for the screw head | +-1 |
| `screw_head_depth` | 3 mm | est.: counterbore depth into the anterior face | +-1 |
| `screw_tilt` | 40 deg | est.: screw angle up or down from the endplate plane (typical 35-45 deg) | +-8 |
| `screw_converge` | 10 deg | est.: lateral screws angled toward the midline | +-8 |
| `screw_x` | 8.5 mm | est.: lateral screw entry, side to side from the midline | +-2 |
| `screw_z` | 2.5 mm | est.: entry height above or below mid-height, so the three heads clear each other | +-1 |

## What the evidence pins down

- three integrated screws at 20 deg of lordosis or less (S1)
- trial envelope 37 x 29 mm, 16 mm, 12 deg (S3, instrument)

## Still guessed

- implant size (trial envelope used)
- screw positions, angles and diameters
- which vertebra gets two screws
- screw locking feature (left out)
- inserter attachment
- **Plausible, not from evidence:** d-shape outline
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** three screw holes: two lateral going up, one central going down, with head counterbores

## Model and FT-1

- Bounding box 37.0 × 29.0 × 16.0 mm, volume 6.1 cm³ (26.9 g in Ti-6Al-4V ELI by handbook density; 16.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.877x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis z, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.877 (up axis z, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.517 (up axis y, height 29.0 mm)
- Fine features: none flagged
- Full-size section that fits: A full-size slice of the lower part (posterior wall, window, teeth and the lateral screw entries) fits T3.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.87x, on D40 (39.8 mm, 15 mm tall). Lying flat it is taller than T3 allows, and its footprint is wider across than D40 takes. Print a full-size lower slice on T3 (piece lower-half-11mm, recut for this size): it keeps the posterior wall, the window, the teeth and the lower ends of the lateral screw holes.

## Regulatory route

- Regulator: FDA 510(k) K253559 (2026-02)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-half-11mm.stl` ([preview](print/lower-half-11mm.png)) | 37 x 29 x 10.8 | T3 | the lower 10.9 mm of the cage at full size: the endplate, teeth and graft window |
