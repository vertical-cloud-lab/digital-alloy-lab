# DePuy Synthes INHANCE (Ignite) stemless humeral implant 5200-00-036, Medium 36 mm (AM Ti-6Al-4V, K203108): reconstruction

The humeral half of a stemless anatomic total shoulder: impacted into the metaphysis of the cut humerus, held by bone growing into its porous body, it carries the CoCr humeral head through a taper adapter.

Catalog row `depuy-synthes-inhance-ignite-stemless-humeral-implant` in [`../catalog.md`](../catalog.md). Process additive manufacturing (S1; process not named), material Ti-6Al-4V. **Fidelity B**: the modeled size's diameter, the main envelope of a stemless humeral implant, is stated in its GUDID record (S3, 5200-00-036: 36 mm); the depth and the shape are those of a typical open-cage stemless anchor

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `depuy-synthes-inhance-ignite-stemless-humeral-implant.step`, `depuy-synthes-inhance-ignite-stemless-humeral-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K203108, Ignite Stemless Anatomic Shoulder System](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K203108.pdf) (US FDA (510(k) summary), 2021-07-16) | US-gov public record | additively manufactured Ti-6Al-4V stemless humeral implant with a porous structure (tests per ASTM F1854, F1044, F1147); wrought Ti-6Al-4V offset taper adapter and CoCr heads 38-57 mm; predicate Zimmer Sidus |
| S2 | [GUDID records for INHANCE (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:"INHANCE") (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID 5200-00-028: INHANCE stemless X-Small, diameter 28 mm, cementless (sizes 28 to 44 mm) |
| S3 | [GUDID record 5200-00-036: INHANCE SHOULDER SYSTEM STEMLESS MEDIUM DIAMETER 36mm CEMENTLESS](https://api.fda.gov/device/udi.json?search=version_or_model_number:%225200-00-036%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | diameter (36 mm) of the modeled Medium stemless implant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A chamfered collar disc; under it a hollow conical crown (medlib.frustum_shell, semi-axes) with eight round-ended windows, and a central hub with a 3 deg female taper bored from the collar's top (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `collar_d` | 36 mm | S3 GUDID 5200-00-036 (stated: MEDIUM DIAMETER 36mm), taken as the collar's diameter | exact |
| `collar_t` | 2.5 mm | est.: collar thickness | +-1 |
| `depth` | 14 mm | est.: depth of the anchor below the collar (typical stemless anchor; not scaled with the collar, since the metaphysis sets it) | +-4 |
| `crown_top_d` | 29.5 mm | est.: outer diameter of the porous crown under the collar (about 0.82 of the collar) | +-3 |
| `crown_bot_d` | 22 mm | est.: outer diameter at the crown's tip (about 0.61 of the collar) | +-3 |
| `crown_wall` | 2.8 mm | est.: crown wall thickness | +-0.8 |
| `window_n` | 8 count | est.: windows around the crown that let bone through | +-4 |
| `window_w` | 4.4 mm | est.: window width (scaled with the crown) | +-1 |
| `hub_d` | 13 mm | est.: central hub outer diameter | +-2 |
| `hub_len` | 9 mm | est.: hub length below the collar | +-3 |
| `taper_d` | 9 mm | est.: mouth of the female taper for the offset taper adapter (S1) | +-1.5 |
| `taper_depth` | 8 mm | est. | +-2 |

## What the evidence pins down

- additively manufactured Ti-6Al-4V stemless implant with a porous structure (S1)
- 36 mm Medium diameter (S3 GUDID 5200-00-036); sizes 28 to 44 mm (S2)
- head fixed through a separate offset taper adapter (S1)

## Still guessed

- the anchor's depth and its body shape (crown, fins or cage)
- the crown's and windows' sizes (scaled from the X-Small estimate)
- the taper's size
- the porous structure (not published)
- **Plausible, not from evidence:** a 2.5 mm collar
- **Plausible, not from evidence:** a hollow porous crown 29.5 to 22 mm across and 14 mm deep with eight windows
- **Plausible, not from evidence:** a central hub with a 3 deg female taper for the adapter
- **Plausible, not from evidence:** the porous structure is drawn solid

## Model and FT-1

- Bounding box 36.0 × 36.0 × 16.5 mm, volume 5.3 cm³ (23.5 g in Ti-6Al-4V by handbook density; 14.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.909x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.667 (up axis z, height 16.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.909 (up axis z, height 16.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.578 (up axis z, height 16.5 mm)
- Fine features: none flagged
- Full-size section that fits: the collar with the crown trimmed 2 mm short at its tip (36 mm across, 14.5 mm tall) fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.90x, on D40 (39.8 mm, 15 mm tall). At full size, trim the last 2 mm of the crown's tip and print it collar down, crown up: the crown and hub then grow straight up and the windows print as short arches.

## Regulatory route

- Regulator: FDA 510(k) K203108 (2021-07-16)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/collar-and-crown-15mm.stl` ([preview](print/collar-and-crown-15mm.png)) | 35.7 x 35.7 x 14.7 | D40 | the implant at full size inside a 35.7 mm circle (the outer 0.15 mm of the 36 mm collar trimmed) and without the last 1.8 mm of the crown's tip, collar down: the windowed crown and the taper hub |
