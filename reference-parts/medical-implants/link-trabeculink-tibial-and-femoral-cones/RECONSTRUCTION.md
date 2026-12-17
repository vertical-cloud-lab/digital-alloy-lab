# LINK TrabecuLink tibial cone (estimated envelope): reconstruction

Fills a bone defect in revision knee surgery: bone grows into the trabecular outside while cement holds the tray stem inside.

Catalog row `link-trabeculink-tibial-and-femoral-cones` in [`../catalog.md`](../catalog.md). Process EBM (electron beam melting), material Ti-6Al-4V. **Fidelity D**: no dimensions are published; the shape is a class estimate (S3 page was seen only as a search summary)

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `link-trabeculink-tibial-and-femoral-cones.step`, `link-trabeculink-tibial-and-femoral-cones.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K200113, LINK TrabecuLink Tibial Cones](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K200113.pdf) (US FDA (510(k) summary), 2020-03-18) | US-gov public record | EBM Ti6Al4V, solid interior, trabecular exterior |
| S2 | [510(k) summary K201364, LINK TrabecuLink Femoral Cones](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201364.pdf) (US FDA (510(k) summary), 2020-07-17) | US-gov public record | femoral cones |
| S3 | [TrabecuLink Augments product page (TrabecuLink structure data)](https://link-ortho.com/products/hip/trabeculink-augments) (LINK Waldemar Link GmbH, 2024) | copyrighted, cited only | porosity 70 %, pore 610-820 um, depth 1-2 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical frustum shell (medlib.frustum_shell), wide end up.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `a_top` | 36 mm | est.: typical medium tibial cone; no size published | +-6 |
| `b_top` | 31 mm | est.: typical medium tibial cone; no size published | +-6 |
| `a_bot` | 21 mm | est.: typical medium tibial cone; no size published | +-6 |
| `b_bot` | 18 mm | est.: typical medium tibial cone; no size published | +-6 |
| `height` | 30 mm | est.: typical medium tibial cone; no size published | +-6 |
| `wall` | 5 mm | est.: dense wall plus porous layer; typical cone wall | +-1.5 |

## What the evidence pins down

- porosity 70 %, pore 610-820 um, depth 1 mm (S3)

## Still guessed

- envelope
- cell type
- **Plausible, not from evidence:** elliptical frustum
- **Plausible, not from evidence:** femoral cones share the same construction

## Model and FT-1

- Bounding box 72.0 × 62.0 × 30.0 mm, volume 22.8 cm³ (101.0 g in Ti-6Al-4V by handbook density; 60.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.497x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.497 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.289 (up axis z, height 30.0 mm)
- Fine features: smallest wall 0.199 mm at 0.497 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.298 mm at 0.497 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the wall fits D40 at full size

## Printing it on FT-1

The cone (72 x 62 mm) exceeds FT-1; print at 50 %.

## Regulatory route

- Regulator: FDA 510(k) K200113 (2020-03-18); K201364 (2020-07-17)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **diamond** (est.: TrabecuLink is a regular open trabecular structure; a diamond lattice stands in (cell not published))
- Sourced pore um: 715 (S3 stated range 610-820 um (midpoint))
- Sourced porosity pct: 70 (S3 stated)
- Sourced porous layer mm: 1.0 (S3 stated (augments 1 mm; a cone flyer lists 2 mm))
- Modeled: cell 1.39 x 1.39 x 1.39 mm, strut 0.383 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 69.1 %, pore size 715 um (mean local thickness), largest sphere 749 um, mean void intercept 906 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 2.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.383 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.715 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/half-ring-11mm.stl` ([preview](print/half-ring-11mm.png)) | 52.8 x 22.7 x 10.8 | T3 | half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces |
