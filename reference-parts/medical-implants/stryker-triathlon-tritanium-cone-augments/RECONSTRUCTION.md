# Stryker Triathlon Tritanium tibial cone, medium (symmetric, estimated envelope): reconstruction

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

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical frustum shell (medlib.frustum_shell), wide end up (proximal).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `a_top` | 38 mm | est.: typical medium tibial metaphyseal cone (about 76 x 66 mm proximal, 30 mm tall); dimensions not published | +-6 |
| `b_top` | 33 mm | est.: typical medium tibial metaphyseal cone (about 76 x 66 mm proximal, 30 mm tall); dimensions not published | +-6 |
| `a_bot` | 22 mm | est.: typical medium tibial metaphyseal cone (about 76 x 66 mm proximal, 30 mm tall); dimensions not published | +-6 |
| `b_bot` | 19 mm | est.: typical medium tibial metaphyseal cone (about 76 x 66 mm proximal, 30 mm tall); dimensions not published | +-6 |
| `height` | 30 mm | est.: typical medium tibial metaphyseal cone (about 76 x 66 mm proximal, 30 mm tall); dimensions not published | +-6 |
| `wall` | 5 mm | est.: dense wall plus porous layer; typical cone wall | +-1.5 |

## What the evidence pins down

- porous layer 1.212 mm, pore 458 um, porosity 64 % (S3)

## Still guessed

- every envelope dimension
- dense core thickness
- **Plausible, not from evidence:** elliptical frustum
- **Plausible, not from evidence:** 30 mm height
- **Plausible, not from evidence:** 5 mm wall
- **Plausible, not from evidence:** no lobes (the T2B asymmetric version has them)

## Model and FT-1

- Bounding box 76.0 × 66.0 × 30.0 mm, volume 24.2 cm³ (109.4 g in CP Ti by handbook density; 64.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.471x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.471 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.274 (up axis z, height 30.0 mm)
- Fine features: smallest wall 0.188 mm at 0.471 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.188 mm at 0.471 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the wall fits D40 at full size

## Printing it on FT-1

The cone (76 x 66 mm at the top) exceeds FT-1; print at 50 % or the lattice coupon at full size.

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
| `print/half-ring-11mm.stl` ([preview](print/half-ring-11mm.png)) | 55.5 x 24 x 10.8 | T3 | half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
