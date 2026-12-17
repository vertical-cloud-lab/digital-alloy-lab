# Smith+Nephew LEGION CONCELOC porous tibial baseplate (estimated envelope, 4 fins and 2 lugs): reconstruction

The cementless tibial tray of a total knee: fins, lugs and a porous underside anchor it in the tibia; it holds the polyethylene insert.

Catalog row `smith-nephew-legion-conceloc-porous-tibia-baseplate-and-patella` in [`../catalog.md`](../catalog.md). Process 3D printed (powder bed fusion; machine not named), material Ti-6Al-4V. **Fidelity D**: only fin and lug counts are stated (S1); the footprint and fin sizes are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `smith-nephew-legion-conceloc-porous-tibia-baseplate-and-patella.step`, `smith-nephew-legion-conceloc-porous-tibia-baseplate-and-patella.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K211221, Porous Patella and Porous Tibia Baseplate](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K211221.pdf) (US FDA (510(k) summary), 2021-10-01) | US-gov public record | patella 26-41 mm, three pegs; baseplate with 4 fins and 2 lugs |
| S2 | [LEGION CONCELOC product page](https://www.smith-nephew.com/en/health-care-professionals/products/orthopaedics/legion-conceloc) (Smith & Nephew, 2025) | copyrighted, cited only | porosity 80 %, pore 228-633 um |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Kidney outline plate, tapered central stem with a wing plate and two lug pegs (medlib.tibial_baseplate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 72 mm | est.: typical mid-size tibial tray; no size published for this product | +-5 |
| `AP` | 47 mm | est.: typical mid-size tibial tray; no size published for this product | +-5 |
| `t_plate` | 3 mm | est.: tray plate thickness; trays are 2-4 mm at the plate | +-1 |
| `rim_h` | 3 mm | est.: insert locking rim height | +-1 |
| `keel_d` | 14 mm | est.: keel root diameter; typical for a stemmed tray | +-3 |
| `keel_len` | 30 mm | est.: keel length below the plate | +-5 |
| `wing_span` | 34 mm | est.: keel wing (fin) span | +-6 |
| `peg_d` | 8 mm | est.: peg root diameter | +-1.5 |
| `peg_len` | 12 mm | est.: peg length | +-4 |

## What the evidence pins down

- 4 fins and 2 lugs (S1)
- porosity 80 %, pore 228-633 um (S2)

## Still guessed

- every envelope dimension
- fin positions
- **Plausible, not from evidence:** central stem as a cone
- **Plausible, not from evidence:** two lugs as pegs
- **Plausible, not from evidence:** fin shape: one wing plate stands in for four fins

## Model and FT-1

- Bounding box 72.0 × 46.5 × 36.0 mm, volume 13.0 cm³ (57.8 g in Ti-6Al-4V by handbook density; 34.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.417x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.306 (up axis z, height 36.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.417 (up axis z, height 36.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.289 (up axis z, height 36.0 mm)
- Fine features: smallest wall 0.167 mm at 0.417 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.23 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.0958 mm at 0.417 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window around the stem root fits D40 at full size

## Printing it on FT-1

Does not fit FT-1 at full size; print the lattice coupon at full size and the tray at 50 %.

## Regulatory route

- Regulator: FDA 510(k) K211221 (2021-10-01)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (CONCELOC is fully randomized (stochastic) (S2); a Voronoi foam stands in)
- Sourced pore um: 430 (S2 stated range 228-633 um (midpoint))
- Sourced porosity pct: 80 (S2 stated)
- Modeled: cell 1.5 x 1.5 x 1.5 mm, strut 0.179 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 79.9 %, pore size 429 um (mean local thickness), largest sphere 736 um, mean void intercept 747 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.179 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.429 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 72 x 46.5 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
