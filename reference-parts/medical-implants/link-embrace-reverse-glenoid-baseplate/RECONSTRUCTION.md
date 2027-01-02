# LINK Embrace reverse glenoid baseplate, 25 mm standard (3D-printed Ti6Al4V, K231445): reconstruction

Fixed to the prepared glenoid with a central post and peripheral screws, it carries the glenosphere of a reverse shoulder replacement; bone grows onto its back face.

Catalog row `link-embrace-reverse-glenoid-baseplate` in [`../catalog.md`](../catalog.md). Process 3D printing (method not stated), material Ti-6Al-4V. **Fidelity C**: the 25 mm diameter is stated (S1); thickness, post, taper and screw holes are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `link-embrace-reverse-glenoid-baseplate.step`, `link-embrace-reverse-glenoid-baseplate.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [LINK Embrace Shoulder System - Reverse Configuration 510(k) summary (K231445)](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K231445.pdf) (US FDA, 2023-11-16) | US-gov public record | 25 mm diameter; neutral, wedged and lateralized variants; 4.5 mm peripheral screws |
| S2 | [FDA GUDID device record 645-081/25, LINK Embrace Shoulder System Line Extension glenoid baseplate (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22645-081/25%22) (US FDA / NLM, 2026-12) | US-gov public record | Ti6Al4V, 3D-printed, uncemented, standard reverse baseplate |
| S3 | [openFDA 510(k) database record for K231445 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K231445%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 25 mm disc with a taper recess and four peripheral screw holes, fused to a central post with a blunt nose and a small through bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_d` | 25 mm | S1 (stated: 25 mm reverse glenoid baseplates) | exact |
| `plate_t` | 5 mm | est.: baseplate thickness | +-1.5 |
| `post_len` | 12 mm | est.: central press-fit post | +-4 |
| `post_d` | 8 mm | est. | +-1.5 |
| `nose_len` | 3 mm | est.: blunt nose of the post | +-1 |
| `bore_d` | 4 mm | est.: central bore | +-1 |
| `taper_d` | 9.6 mm | est.: mouth of the taper recess that takes the glenosphere | +-1 |
| `taper_depth` | 2.5 mm | est. | +-1 |
| `screw_n` | 4 count | est.: four peripheral holes for the 4.5 mm screws (S1 names the screws, not their count) | +-1 |
| `hole_d` | 4.8 mm | est.: clearance for S1's 4.5 mm screws | +-0.3 |
| `hole_pcd` | 17 mm | est.: pitch circle | +-1.5 |

## What the evidence pins down

- 25 mm diameter (S1)
- Ti6Al4V, 3D-printed (S2)

## Still guessed

- thickness
- post size and length
- screw hole pattern
- taper
- porous face
- **Plausible, not from evidence:** 5 mm plate
- **Plausible, not from evidence:** a 12 mm central post with a blunt nose
- **Plausible, not from evidence:** four 4.8 mm peripheral holes on a 17 mm circle
- **Plausible, not from evidence:** a taper recess for the glenosphere
- **Plausible, not from evidence:** the bone face is drawn solid

## Model and FT-1

- Bounding box 25.0 × 25.0 × 16.4 mm, volume 2.3 cm³ (10.0 g in Ti-6Al-4V by handbook density; 6.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.915x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.671 (up axis z, height 16.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.915 (up axis z, height 16.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.832 (up axis z, height 16.4 mm)
- Fine features: none flagged
- Full-size section that fits: the plate and the first 9.7 mm of the post, 14.8 mm tall, fit D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.91x, on D40 (39.8 mm, 15 mm tall). Print the full-size piece in `print/` on D40, plate down: the whole plate and the first 9.7 mm of the post.

## Regulatory route

- Regulator: FDA 510(k) K231445 (2023-11)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plate-and-post-15mm.stl` ([preview](print/plate-and-post-15mm.png)) | 25 x 25 x 14.7 | D40 | the whole 25 mm plate and the first 9.7 mm of the central post at full size, plate down: the screw holes, taper recess and post |
