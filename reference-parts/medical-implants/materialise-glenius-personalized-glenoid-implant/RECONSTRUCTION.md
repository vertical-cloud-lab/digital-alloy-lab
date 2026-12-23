# Materialise Glenius personalized glenoid implant, typical case: 29 mm plate with a 15 mm deep augment and five screws (SLM titanium alloy): reconstruction

The scapular half of a reverse shoulder for a patient with severe glenoid bone loss: its augment fills the defect, screws into the coracoid base and scapular pillar fix it, and it carries the CoCr glenosphere.

Catalog row `materialise-glenius-personalized-glenoid-implant` in [`../catalog.md`](../catalog.md). Process SLM (selective laser melting; S2), material Ti-6Al-4V. **Fidelity D**: the implant is patient specific and no dimensions are published (S1, S2); this is a typical case of its class, with the screw count from the published case

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `materialise-glenius-personalized-glenoid-implant.step`, `materialise-glenius-personalized-glenoid-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Materialise Glenius](https://www.materialise.com/en/medical/shoulder-implants-glenius) (Materialise, 2026) | copyrighted, cited only | Materialise 3D prints the implant (with bone models and guides); patient specific; markets and route |
| S2 | [Case study: complex glenoid bone loss, 3D printing solution](https://www.materialise.com/en/inspiration/cases/complex-glenoid-bone-loss-3d-printing-solution) (Materialise, 2024) | copyrighted, cited only | metal implant made by selective laser melting with porous structures; the case's implant was fixed with five screws |
| S3 | [Materialise and Exactech collaborate to bring personalized implants to more patients](https://www.materialise.com/en/news/press-releases/exactech-collaboration-personalized-implants) (Materialise, 2023) | copyrighted, cited only | distribution with Exactech; nothing geometric |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A filleted disc with a taper boss; below it, a loft from the disc's outline to a smaller ellipse 15 mm deeper and 2 mm posterior, trimmed by a sphere to a convex back (the augment); five screw holes cut as cylinders along their trajectories (plain CadQuery). The build checks 1.5 mm of metal between the holes at the plate and to the boss and rim.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_d` | 29 mm | est.: glenosphere-carrying plate diameter, typical of reverse baseplates (patient specific) | +-4 |
| `plate_t` | 4 mm | est. | +-1.5 |
| `boss_d` | 10 mm | est.: taper boss for the CoCr glenosphere | +-2 |
| `boss_h` | 3.5 mm | est. | +-1 |
| `aug_depth` | 15 mm | est.: depth of the augment that fills a large central defect (patient specific) | +-8 |
| `aug_end_a` | 10 mm | est.: semi-axis (superior-inferior) of the augment where it reaches the remaining vault | +-3 |
| `aug_end_b` | 7 mm | est.: semi-axis (anterior-posterior) there | +-2 |
| `aug_shift` | 2 mm | est.: posterior shift of the augment's deep end (the vault's axis) | +-2 |
| `back_R` | 30 mm | est.: radius of the convex back of the augment | +-10 |
| `screw_n` | 5 count | S2 (stated: five screws in the published case) | exact |
| `hole_d` | 4.8 mm | est.: clearance for 4.5 mm class screws | +-0.6 |
| `hole_r` | 9.5 mm | est.: radius of the four peripheral holes' circle on the plate's lateral face | +-1.5 |
| `screw_tilt` | 12 deg | est.: outward tilt of the peripheral screws from the implant's axis | +-8 |

## What the evidence pins down

- patient-specific SLM titanium implant with porous structures (S1, S2)
- five screws in the published case (S2)

## Still guessed

- every dimension and the augment's shape (patient specific)
- screw positions and trajectories
- the glenosphere interface
- the porous structure (not published)
- **Plausible, not from evidence:** a 29 mm plate with a taper boss for the glenosphere
- **Plausible, not from evidence:** a 15 mm deep augment tapering into the vault, shifted posteriorly, with a convex back
- **Plausible, not from evidence:** a central screw and four peripheral screws tilted 12 deg outward
- **Plausible, not from evidence:** the porous structure is drawn solid
- **Plausible, not from evidence:** the alloy is taken as Ti-6Al-4V (not named)

## Model and FT-1

- Bounding box 29.0 × 29.0 × 22.5 mm, volume 7.1 cm³ (31.4 g in Ti-6Al-4V by handbook density; 18.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.667x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.489 (up axis z, height 22.49 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.667 (up axis z, height 22.49 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.667 (up axis z, height 22.49 mm)
- Fine features: none flagged
- Full-size section that fits: the plate and boss with the top 7 mm of the augment (29 mm across, about 14.5 mm tall) fit D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.66x, on D40 (39.8 mm, 15 mm tall). The plate with the top of the augment is the piece worth printing at full size, lateral face down; the angled screw holes then print as overhanging tunnels, so check them for sag.

## Regulatory route

- Regulator: custom-made / personalized device (EU MDR, Australia)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plate-and-augment-top-15mm.stl` ([preview](print/plate-and-augment-top-15mm.png)) | 29 x 29 x 14.7 | D40 | the plate, its boss and the upper half of the patient-matched augment at full size: the angled screw tunnels |
