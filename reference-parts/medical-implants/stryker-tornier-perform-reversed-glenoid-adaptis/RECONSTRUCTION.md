# Stryker Tornier Perform Reversed Glenoid, 25 mm standard baseplate with the 15 mm press-fit post (DMLS titanium alloy with Adaptis porous metal, K161742): reconstruction

The scapular half of a reverse total shoulder: the post (or a central screw) and peripheral screws fix it in the glenoid, bone grows into its Adaptis porous back, and it carries the glenosphere.

Catalog row `stryker-tornier-perform-reversed-glenoid-adaptis` in [`../catalog.md`](../catalog.md). Process DMLS (laser powder bed fusion; S1), material Ti-6Al-4V. **Fidelity B**: the baseplate diameter (25 mm) and post length (15 mm), which set the envelope, are stated in the maker's sizing table (S2); thickness, hole pattern, taper and post diameter are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-tornier-perform-reversed-glenoid-adaptis.step`, `stryker-tornier-perform-reversed-glenoid-adaptis.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K161742, Aequalis PerFORM Reversed and Aequalis PerFORM+ Reversed Glenoid](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K161742.pdf) (US FDA (510(k) summary), 2016-11-15) | US-gov public record | the baseplates and the press-fit posts are both additively manufactured (DMLS validations); the post replaces the central screw on the standard baseplate; peripheral screws |
| S2 | [Tornier Perform Reversed Glenoid brochure (AP-015294C)](https://www.stryker.com/content/dam/stryker/trauma-and-extremeties/products/tornier-perform-reversed-glenoid-reversed-augmented-glenoid/resources/Tornier%20Perform%20Reversed%20Glenoid%20Brochure.pdf) (Stryker (Tornier, Inc.), 2023-08-25) | copyrighted, cited only | sizing table: 25 and 29 mm baseplates, 7 and 15 mm press-fit posts, 6.5 and 9.5 mm central screws; bottom loading baseplate; Adaptis 3D-printed titanium alloy porous face |
| S3 | [510(k) summary K183696, Aequalis PerFORM Reversed Glenoid, Aequalis PerFORM+ Reversed Glenoid](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K183696.pdf) (US FDA (510(k) summary), 2019-01-30) | US-gov public record | the 15 mm (long) press-fit post with the augmented baseplates |
| S4 | [510(k) summary K260102, Tornier Perform Reversed Glenoid and Tornier Perform Reversed Augmented Glenoid Shoulder System](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K260102.pdf) (US FDA (510(k) summary), 2026-06-12) | US-gov public record | later clearance; nothing taken |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The baseplate is a filleted disc with a central bore, a conical recess for the glenosphere and four axial screw holes; the post is a cylinder lofted to a blunt conical nose with a spigot that sits in the bore with 0.1 mm clearance. The two are separate solids in one compound (plain CadQuery); the build checks 1.5 mm of metal between holes, recess and rim.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_d` | 25 mm | S2 sizing table (stated: 25 mm baseplate; 29 mm is the other size) | exact |
| `plate_t` | 5 mm | est.: baseplate thickness including the porous face | +-1.5 |
| `post_len` | 15 mm | S2 sizing table and S3 (stated: 15 mm press-fit post, the long one; 7 mm is the short one) | exact |
| `post_d` | 8 mm | est.: press-fit post diameter | +-1.5 |
| `nose_len` | 3.5 mm | est.: blunt conical nose of the post | +-1 |
| `bore_d` | 7 mm | est.: central bore, big enough for S2's 6.5 mm central screw | +-0.5 |
| `spigot_len` | 3 mm | est.: length of the post's spigot inside the baseplate's bore | +-1 |
| `fit_gap` | 0.1 mm | est.: radial clearance drawn between spigot and bore so the two parts stay separate | +-0.05 |
| `taper_d` | 9.6 mm | est.: mouth of the taper recess that takes the glenosphere | +-1 |
| `taper_depth` | 2.5 mm | est. | +-1 |
| `screw_n` | 4 count | est.: four peripheral screw holes (S1, S2 name peripheral screws but not their count) | +-1 |
| `hole_d` | 4.2 mm | est.: peripheral screw clearance hole | +-0.5 |
| `hole_pcd` | 17 mm | est.: pitch circle (1.9 mm of metal to the rim, 1.6 mm to the taper recess) | +-1.5 |

## What the evidence pins down

- 25 mm baseplate and 15 mm press-fit post (S2, S3)
- both are printed, as separate parts (S1)
- a central screw (6.5 or 9.5 mm) can replace the post (S2)

## Still guessed

- plate thickness and hole count, size and angles
- the glenosphere taper
- how the post locks into the baseplate
- the Adaptis porous structure (not published)
- **Plausible, not from evidence:** 5 mm plate thickness
- **Plausible, not from evidence:** four 4.2 mm peripheral holes on a 17 mm circle
- **Plausible, not from evidence:** a 7 mm central bore with a taper recess for the glenosphere
- **Plausible, not from evidence:** an 8 mm post with a blunt conical nose and a spigot into the bore
- **Plausible, not from evidence:** the Adaptis porous face is drawn solid
- **Plausible, not from evidence:** the alloy is taken as Ti-6Al-4V (S2 says titanium alloy)

## Model and FT-1

- Bounding box 25.0 × 25.0 × 20.0 mm, volume 2.7 cm³ (11.9 g in Ti-6Al-4V by handbook density; 7.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.75x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.55 (up axis z, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.75 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.75 (up axis z, height 20.0 mm)
- Fine features: none flagged
- Full-size section that fits: the baseplate alone (25 mm across, 5 mm thick) and the post alone (8 mm across, 18 mm long) each fit FT-1 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.75x, on D40 (39.8 mm, 15 mm tall). Print the two parts apart: the baseplate bone face down, and the post lying on its side.

## Regulatory route

- Regulator: FDA 510(k) K161742 (2016-11-15); K183696 (2019-01-30); K260102 (2026-06-12)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/baseplate.stl` ([preview](print/baseplate.png)) | 25 x 25 x 5 | T3 | the 25 mm baseplate alone at full size, bone face down: its screw holes and the central socket the post loads into |
| `print/post.stl` ([preview](print/post.png)) | 8 x 8 x 15 | D40 | the 15 mm press-fit post alone at full size, lying on its side |
