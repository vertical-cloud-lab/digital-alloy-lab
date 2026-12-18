# Maxx Freedom tibial metaphyseal cone, smallest size (25 x 29 x 30 mm stepped ellipse, printed Ti-6Al-4V ELI): reconstruction

A tibial metaphyseal cone for revision knee surgery: it is pressed into the prepared proximal tibia to fill a bone void, bone grows onto its scaffold faces, and the stemmed Freedom baseplate is cemented into its bore with the keel fins passing through the slots.

Catalog row `maxx-freedom-metaphyseal-cones` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), no machining afterwards, material Ti-6Al-4V ELI. **Fidelity B**: the ML and AP widths and the 30 mm length are stated (S1), as are the stepped design, the 12 mm slots and the 1 mm scaffold; the step heights, bore, slot depth and pockets are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `maxx-freedom-metaphyseal-cones.step`, `maxx-freedom-metaphyseal-cones.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K252777, Freedom Knee Metaphyseal Cone Implants](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K252777.pdf) (US FDA (510(k) summary), 2025-10-31) | US-gov public record | elliptical stepped cone, ML 25-60 mm, AP 29-36 mm, 30 mm long, large internal bore with cement pockets, 12 mm wide relief slots for the baseplate fins/keel, 1 mm scaffold on the AP and ML faces, Ti-6Al-4V ELI F3001, no machining |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Three elliptical tiers stacked into a stepped cone, minus a lofted elliptical bore; two 12 mm slots through the medial and lateral walls from the top, and four shallow cement pockets in the bore, in plain CadQuery. The slots remove the ML ends of the top step, so the bounding box is 23 mm wide although the top ellipse is 25 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 25 mm | S1 (stated: smallest ML of the 25-60 mm range); the top (widest) step | +-0.5 |
| `AP` | 29 mm | S1 (stated: smallest AP of the 29-36 mm range), paired with the 25 mm ML as the smallest size (est.: AP grows with ML) | +-0.5 |
| `height` | 30 mm | S1 (stated: all cones 30 mm long) | +-0.5 |
| `n_steps` | 3 count | est.: S1 states a stepped design, not the step count | +-1 |
| `step_in` | 1 mm | est.: each step sets the outside in by 1 mm per side | +-0.5 |
| `bore_top_ML` | 19 mm | est.: bore at the top, leaving a 3 mm wall (S1: a large internal bore for the stemmed baseplate and stem) | +-2 |
| `bore_top_AP` | 23 mm | est.: as above | +-2 |
| `bore_bot_ML` | 15 mm | est.: bore at the bottom, still wider than a 12-14 mm stem extension | +-2 |
| `bore_bot_AP` | 19 mm | est.: as above | +-2 |
| `slot_w` | 12 mm | S1 (stated: 12 mm wide relief slots for the baseplate fins/keel) | +-0.5 |
| `slot_depth` | 12 mm | est.: slot depth from the top | +-4 |
| `scaffold` | 1 mm | S1 (stated: 1 mm scaffold on the AP and ML faces; recorded only, drawn solid) | +-0.2 |
| `pocket` | 0.8 mm | est.: depth of the cement pockets in the bore (S1 states the pockets, not their size); 6 x 7 mm each, two on each AP wall | +-0.4 |

## What the evidence pins down

- 25 mm ML x 29 mm AP x 30 mm long (S1, the range minima)
- stepped elliptical shape (S1)
- 12 mm wide relief slots (S1)
- 1 mm scaffold on the AP and ML faces (S1)

## Still guessed

- the pairing of the two minima as one size
- step count and heights
- bore size
- slot depth
- pocket size and number
- the scaffold's pore size and porosity
- **Plausible, not from evidence:** three 10 mm steps, each 1 mm per side smaller toward the bottom
- **Plausible, not from evidence:** elliptical bore tapering from 19 x 23 to 15 x 19 mm
- **Plausible, not from evidence:** 12 mm deep slots
- **Plausible, not from evidence:** two cement pockets on each AP wall
- **Plausible, not from evidence:** the 1 mm scaffold is drawn solid

## Model and FT-1

- Bounding box 23.0 × 29.0 × 30.0 mm, volume 5.1 cm³ (22.7 g in Ti-6Al-4V ELI by handbook density; 13.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.652x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.478 (up axis x, height 23.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.652 (up axis x, height 23.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.517 (up axis y, height 29.0 mm)
- Fine features: none flagged
- Full-size section that fits: the bottom 15 mm of the cone (about 23 x 27 x 15 mm: the lowest step and half the next) fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.65x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: the cone cut through its middle, laid on the cut face, so the steps, a slot and the pockets show in one piece.

## Regulatory route

- Regulator: FDA 510(k) K252777 (2025-10-31)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/ring-slice-11mm.stl` ([preview](print/ring-slice-11mm.png)) | 23 x 27 x 10.8 | D40 | the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
