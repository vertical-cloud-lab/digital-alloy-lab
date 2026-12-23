# Exactech Equinoxe Stemless humeral component, size 1 caged anchor, 17 mm long (AM Ti-6Al-4V, K173388): reconstruction

The humeral half of a stemless anatomic total shoulder: impacted into the metaphysis of the cut humerus, held by bone growing into its porous regions and cage, it carries the CoCr humeral head on its taper.

Catalog row `exactech-equinoxe-stemless-humeral-component` in [`../catalog.md`](../catalog.md). Process additive manufacturing (S1; process not named), material Ti-6Al-4V. **Fidelity D**: only the length (17 mm, the shortest) is stated (S1); the collar diameter and the shape are typical of caged stemless anchors

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `exactech-equinoxe-stemless-humeral-component.step`, `exactech-equinoxe-stemless-humeral-component.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K173388, Exactech Equinoxe Stemless Shoulder](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K173388.pdf) (US FDA (510(k) summary), 2018-03-09) | US-gov public record | additively manufactured Ti-6Al-4V with porous regions; Caged and Non-Caged types, three sizes each, lengths 17 to 24 mm; CoCr heads 38 to 53 mm |
| S2 | [510(k) summary K192097, Exactech Equinoxe Stemless Humeral Components](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K192097.pdf) (US FDA (510(k) summary), 2020-04-29) | US-gov public record | the same anchors in the later clearance, with porous structure characterization |
| S3 | [GUDID records for Equinoxe (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:"Equinoxe") (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID: stemless punches and drills in sizes 1-3 and head trials 38-53 mm (no anchor dimensions) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A chamfered collar disc; a central cylinder with a chamfered tip, hollow below a solid hub, with two staggered rows of round-ended windows (the cage); four quadrilateral fins in radial planes from the collar's rim to the cage; a 3 deg female taper bored into the hub (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 17 mm | S1 (stated: lengths between 17 and 24 mm); the shortest, taken as size 1, measured from the collar's top to the tip | exact |
| `collar_d` | 30 mm | est.: collar diameter, inside the smallest (38 mm) head (S1) | +-4 |
| `collar_t` | 2.5 mm | est. | +-1 |
| `cage_d` | 13 mm | est.: central cage outer diameter | +-3 |
| `cage_wall` | 1.6 mm | est.: cage wall | +-0.5 |
| `cage_window_w` | 3 mm | est.: cage window width | +-1 |
| `fin_n` | 4 count | est.: four fins | +-2 |
| `fin_t` | 2 mm | est.: fin thickness | +-0.6 |
| `hub_len` | 7 mm | est.: solid hub under the collar holding the female taper | +-2 |
| `taper_d` | 9 mm | est.: female taper mouth for the head's male taper | +-1.5 |
| `taper_depth` | 7 mm | est. | +-2 |

## What the evidence pins down

- additively manufactured Ti-6Al-4V with porous regions (S1)
- caged and non-caged types, three sizes each, 17 to 24 mm long (S1)
- CoCr heads 38 to 53 mm (S1)

## Still guessed

- collar diameter, fin count and shape
- the cage's size and windows
- the taper's size
- where the porous regions are (not published)
- **Plausible, not from evidence:** a 30 mm collar
- **Plausible, not from evidence:** a 13 mm hollow central cage with two staggered rows of windows
- **Plausible, not from evidence:** four tapered fins from the collar's rim to the cage
- **Plausible, not from evidence:** a hub with a 3 deg female taper for the head
- **Plausible, not from evidence:** porous regions drawn solid

## Model and FT-1

- Bounding box 30.0 × 30.0 × 17.0 mm, volume 3.0 cm³ (13.5 g in Ti-6Al-4V by handbook density; 8.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.883x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.648 (up axis z, height 16.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.883 (up axis z, height 16.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.693 (up axis z, height 16.98 mm)
- Fine features: none flagged
- Full-size section that fits: the collar with the top 12 mm of the anchor (30 mm across) fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.88x, on D40 (39.8 mm, 15 mm tall). At full size, cut it 12 mm below the collar's top and print that piece collar down, cage and fins up: the fins then grow as sloping walls and the cage's windows as short arches.

## Regulatory route

- Regulator: FDA 510(k) K173388 (2018-03-09); K192097 (2020-04-29)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/collar-cage-and-fins-15mm.stl` ([preview](print/collar-cage-and-fins-15mm.png)) | 30 x 30 x 14.7 | D40 | the implant at full size without the last 2.3 mm of its tip, collar down: the cage's windows and the four fins |
