# Stryker Triathlon Tritanium symmetric tibial cone, size C (estimated envelope): reconstruction

A metaphyseal cone fills a bone defect under the tibial or femoral component in revision knee surgery: bone grows into its porous outside and cement holds the baseplate keel inside the central cavity.

Catalog row `stryker-triathlon-tritanium-cone-augments` in [`../catalog.md`](../catalog.md). Process AMagine laser powder bed fusion (Tritanium), material CP Ti. **Fidelity D**: the maker publishes no cone dimensions; only the porous layer is stated, so the envelope is a typical class shape

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-triathlon-tritanium-cone-augments.step`, `stryker-triathlon-tritanium-cone-augments.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K143393, Triathlon Tritanium Cone Augments](https://www.accessdata.fda.gov/cdrh_docs/pdf14/K143393.pdf) (US FDA (510(k) summary), 2015-01-13) | US-gov public record | CP Ti F1800 test |
| S2 | [510(k) summary K190991, Triathlon Tritanium Central Femoral Cone Augment and Femoral Distal Augment](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K190991.pdf) (US FDA (510(k) summary), 2019-08-15) | US-gov public record | femoral cone clearance |
| S3 | [Triathlon Tritanium Cone Augments design rationale brochure (TRITS-PG-6)](https://stryker.com/content/dam/stryker/joint-replacement/training-and-education/2023-jr-fellows-summit/resources/TRITS-PG-6_Rev-1_21969.pdf) (Stryker, 2019) | copyrighted, cited only | pore 458 um, porous thickness 1.212 mm, porosity 64 %, family names |
| S4 | [GUDID record 5549-A-130: Tritanium Tibial Symmetric Cone Augment, Alpha Code: C](https://api.fda.gov/device/udi.json?search=version_or_model_number:%225549-A-130%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the symmetric tibial cone comes in five sizes, A-E (5549-A-110 to -150); size C, the middle one, is modeled; the record lists no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical frustum shell (medlib.frustum_shell), wide end up (proximal).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `top_ML` | 50 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size C (the middle of five, A-E; S4) cone is drawn 50 x 38 mm at the top, tapering to 34 x 26 mm at the bottom over 30 mm; no footprint is published | +-6 |
| `top_AP` | 38 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size C (the middle of five, A-E; S4) cone is drawn 50 x 38 mm at the top, tapering to 34 x 26 mm at the bottom over 30 mm; no footprint is published | +-5 |
| `bot_ML` | 34 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size C (the middle of five, A-E; S4) cone is drawn 50 x 38 mm at the top, tapering to 34 x 26 mm at the bottom over 30 mm; no footprint is published | +-6 |
| `bot_AP` | 26 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size C (the middle of five, A-E; S4) cone is drawn 50 x 38 mm at the top, tapering to 34 x 26 mm at the bottom over 30 mm; no footprint is published | +-5 |
| `height` | 30 mm | est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size C (the middle of five, A-E; S4) cone is drawn 50 x 38 mm at the top, tapering to 34 x 26 mm at the bottom over 30 mm; no footprint is published | +-6 |
| `wall` | 4 mm | est.: a dense inner wall plus the 1.212 mm porous layer (S3); leaves room inside for the tray keel and cement | +-1.5 |

## What the evidence pins down

- porous layer 1.212 mm, pore 458 um, porosity 64 % (S3)
- five symmetric tibial sizes, A-E (S4)

## Still guessed

- every envelope dimension (GUDID gives size letters only)
- dense core thickness
- **Plausible, not from evidence:** elliptical frustum about 50 x 38 mm at the top, inside a tibia under a 70 x 46 mm tray
- **Plausible, not from evidence:** 30 mm height
- **Plausible, not from evidence:** 4 mm wall
- **Plausible, not from evidence:** no lobes (the asymmetric version has them)

## Model and FT-1

- Bounding box 50.0 × 38.0 × 30.0 mm, volume 12.5 cm³ (56.3 g in CP Ti by handbook density; 33.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.5 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.416 (up axis z, height 30.0 mm)
- Fine features: smallest wall 0.2 mm at 0.5 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.2 mm at 0.5 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the wall fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.50x, on D40 (39.8 mm, 15 mm tall). The cone is taller than FT-1's 11-15 mm build height in every orientation; print the half-ring-11mm piece (half of the cone's bottom 11 mm: the porous wall on its dense inner skin) at full size on T3, and the lattice coupon at full size.

## Regulatory route

- Regulator: FDA 510(k) K143393 (2015-01-13); K190991 (2019-08-15)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it (S3))
- Sourced pore um: 458 (S3 stated)
- Sourced porosity pct: 64 (S3 stated)
- Sourced porous layer mm: 1.212 (S3 stated)
- Modeled: cell 1.91 x 1.91 x 1.91 mm, strut 0.33 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 64.0 %, pore size 460 um (mean local thickness), largest sphere 805 um, mean void intercept 774 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 2.2] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.33 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.46 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/half-ring-11mm.stl` ([preview](print/half-ring-11mm.png)) | 39.8 x 15.2 x 10.8 | T3 | half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
