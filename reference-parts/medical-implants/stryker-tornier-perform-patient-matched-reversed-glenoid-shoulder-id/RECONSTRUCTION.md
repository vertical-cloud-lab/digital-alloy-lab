# Stryker Tornier Perform Patient-Matched Primary Reversed Glenoid (Shoulder iD), typical case: 25 mm baseplate, centered 15 mm post, 5 mm Adaptis augment (3D printed titanium alloy, K211359): reconstruction

The scapular half of a reverse total shoulder planned from the patient's CT: its augmented back fills the worn glenoid without reaming, the post and peripheral screws fix it, and it carries the glenosphere.

Catalog row `stryker-tornier-perform-patient-matched-reversed-glenoid-shoulder-id` in [`../catalog.md`](../catalog.md). Process 3D printed (S3); standard Perform baseplates are DMLS (S4), material Ti-6Al-4V. **Fidelity B**: the diameter (25 mm), post length (15 mm) and augment thickness (5 mm) that set the envelope are stated options (S2, S3); the augment's surface is patient specific and drawn as a typical case

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-tornier-perform-patient-matched-reversed-glenoid-shoulder-id.step`, `stryker-tornier-perform-patient-matched-reversed-glenoid-shoulder-id.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K211359, Tornier Perform Patient-Matched Primary Reversed Glenoid and BLUEPRINT Patient Specific Instrumentation](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K211359.pdf) (US FDA (510(k) summary), 2021-11-12) | US-gov public record | a CT scan is used to create the implant; baseplate with a press-fit post, peripheral screws and a glenosphere; porous structure tests |
| S2 | [Tornier Perform Patient-Matched operative technique](https://www.stryker.com/content/dam/stryker/trauma-and-extremeties/products/shoulder-id/Tornier%20Perform%20Patient-Matched%20Op%20Tech.pdf) (Stryker, 2023) | copyrighted, cited only | patient-matched augmentation uses Adaptis; centered (15, 25, 35 mm) and offset (25, 35 mm) press-fit posts; at least 10 mm of post engagement in the vault |
| S3 | [Shoulder iD brochure](https://stryker.com/content/dam/stryker/trauma-and-extremeties/products/shoulder-id/Shoulder%20iD%20brochure.pdf) (Stryker, 2024) | copyrighted, cited only | the 3D printed implant; 25 and 29 mm diameters; post options; lateralization by augment thickness 5 or 10 mm |
| S4 | [510(k) summary K161742, Aequalis PerFORM Reversed and PerFORM+ Reversed Glenoid](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K161742.pdf) (US FDA (510(k) summary), 2016-11-15) | US-gov public record | standard Perform baseplates are DMLS (the process family) |
| S5 | [510(k) summary K241491, Blueprint Patient-Specific Instrumentation; Shoulder iD Primary Reversed Glenoid](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241491.pdf) (US FDA (510(k) summary), 2024-10-10) | US-gov public record | later clearance under the Shoulder iD name; nothing taken |
| S6 | [Stryker announces first patient case using new Tornier Perform Patient-Matched Primary Reversed Glenoid](https://www.stryker.com/us/en/about/news/2022/stryker-announces-first-patient-case-using--new-tornier-perform-.html) (Stryker, 2022-01) | copyrighted, cited only | first case; nothing taken |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A filleted disc with a taper recess on its lateral face; below it, the disc's outline cut by a sphere solved so its surface is 5 mm deep at the posterior rim and 1 mm at the anterior rim (the augment); a centered post lofted to a blunt nose; four axial screw holes through plate and augment (plain CadQuery). The build checks the rim depths and 1.5 mm of metal between holes, recess and rim.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_d` | 25 mm | S3 (stated: 25 and 29 mm diameters) | exact |
| `plate_t` | 4 mm | est.: baseplate thickness above the augment | +-1.5 |
| `aug_max` | 5 mm | S3 (stated option: augment 5 or 10 mm thick); taken as its depth at the posterior rim | exact |
| `aug_min` | 1 mm | est.: augment depth at the anterior rim (patient specific) | +-1 |
| `aug_R` | 32 mm | est.: radius of the convex back that stands in for the worn glenoid face (patient specific) | +-15 |
| `post_len` | 15 mm | S2, S3 (stated: centered 15 mm post, the shortest option), measured from the plate's underside | exact |
| `post_d` | 8 mm | est.: press-fit post diameter | +-1.5 |
| `nose_len` | 3 mm | est.: blunt conical nose | +-1 |
| `screw_n` | 4 count | est.: four peripheral screw holes (S1 names peripheral screws, not their count) | +-1 |
| `hole_d` | 4.2 mm | est.: peripheral screw clearance hole | +-0.5 |
| `hole_pcd` | 17 mm | est.: pitch circle (1.9 mm of metal to the rim) | +-1.5 |
| `taper_d` | 9.6 mm | est.: taper recess for the glenosphere | +-1 |
| `taper_depth` | 2.5 mm | est. | +-1 |

## What the evidence pins down

- 25 mm diameter (S3)
- centered 15 mm post option (S2, S3)
- 5 mm augment option (S3)
- patient-matched Adaptis augmentation, made from the patient's CT (S1, S2)

## Still guessed

- the augment's surface (patient specific)
- whether the post is integral or a separate press-fit part
- plate thickness, hole count, size and angles
- the glenosphere taper
- **Plausible, not from evidence:** a convex spherical back, 5 mm deep posteriorly and 1 mm anteriorly, for a posteriorly worn glenoid
- **Plausible, not from evidence:** 4 mm plate thickness
- **Plausible, not from evidence:** post integral with the baseplate, 8 mm across with a blunt conical nose
- **Plausible, not from evidence:** four 4.2 mm peripheral holes
- **Plausible, not from evidence:** a taper recess for the glenosphere
- **Plausible, not from evidence:** the Adaptis porous back is drawn solid
- **Plausible, not from evidence:** the alloy is taken as Ti-6Al-4V (the sources say titanium alloy)

## Model and FT-1

- Bounding box 25.0 × 25.0 × 19.0 mm, volume 3.9 cm³ (17.1 g in Ti-6Al-4V by handbook density; 10.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.789x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.579 (up axis z, height 19.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.789 (up axis z, height 19.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.789 (up axis z, height 19.0 mm)
- Fine features: none flagged
- Full-size section that fits: the plate and augment with the post cut off at the augment's deepest point (25 mm across, 9 mm tall) fit D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.78x, on D40 (39.8 mm, 15 mm tall). The baseplate with its augment is the piece worth printing at full size: cut the post just below the augment and print the plate lateral face down, so the patient-matched back is the top surface.

## Regulatory route

- Regulator: FDA 510(k) K211359 (2021-11-12); K241491 (2024-10-10)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plate-and-augment-15mm.stl` ([preview](print/plate-and-augment-15mm.png)) | 25 x 25 x 14.7 | D40 | the baseplate with its patient-matched augment and the first 4.3 mm of the post, at full size |
