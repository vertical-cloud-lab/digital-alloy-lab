# Stryker Tritanium PL posterior lumbar cage, 9 x 28 mm, 10 mm, 6 deg (AM Ti-6Al-4V): reconstruction

Placed in the disc space from behind (posterior lumbar interbody fusion), usually in pairs, it restores disc height and lordosis and holds bone graft while the two vertebrae fuse; pedicle screws and rods carry most of the load.

Catalog row `stryker-tritanium-pl-cage` in [`../catalog.md`](../catalog.md). Process LPBF (Stryker's laser rapid manufacturing), material Ti-6Al-4V. **Fidelity B**: footprint, height and lordosis are the stated catalog values (S6); windows, nose, teeth and the inserter hole are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-tritanium-pl-cage.step`, `stryker-tritanium-pl-cage.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Tritanium PL Cage 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K152304.pdf) (US FDA, 2015-11-19) | US-gov public record | 510(k) summary |
| S2 | [Tritanium PL Cage 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K162262.pdf) (US FDA, 2016-11-09) | US-gov public record | 510(k) summary |
| S3 | [Tritanium PL Cage 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K160955.pdf) (US FDA, 2016-07-21) | US-gov public record | 510(k) summary |
| S4 | [Advanced Material in Additive Manufacturing Produces Better Spinal Implant](https://mmsonline.com/articles/advanced-material-for-additive-manufacturing-produces-better-spinal-implant) (Modern Machine Shop, 2018) | copyrighted, cited only | porosity, pore range, expulsion force, windows, teeth |
| S5 | [Tritanium TL Curved Posterior Lumbar Cage sell sheet (material table)](https://www.stryker.com/content/dam/stryker/spine/products/tritaniumtl/resources/Tritanium%20TL%20Sell%20Sheet.pdf) (Stryker, 2018) | copyrighted, cited only | porosity and pore table for Tritanium material |
| S6 | [FDA GUDID device records, brand Tritanium PL (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Tritanium%20PL%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | length/width/height/angle values |
| S7 | [Tritanium PL Cage 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K181014.pdf) (US FDA, 2018-07-18) | US-gov public record | 510(k) summary |
| S8 | [Tritanium PL Sell Sheet (subsidence)](https://www.stryker.com/content/dam/stryker/spine/products/tritaniumpl/resources/Tritanium%20PL%20Sell%20Sheet.pdf) (Stryker, 2021) | copyrighted, cited only | subsidence per ASTM F2267 at 500 N |
| S9 | [openFDA 510(k) database record for K152304 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K152304%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded and cut by the lordotic wedge; windows and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 28 mm | S6 GUDID (stated; 23, 28 and 32 mm offered) | exact |
| `W` | 9 mm | S6 GUDID (stated; 9 or 11 mm) | exact |
| `H` | 10 mm | S6 GUDID (stated; 6-16 mm); taken as the leading (anterior) height (est.) | exact |
| `lordosis` | 6 deg | S6 GUDID (stated; 0, 6 or 12 deg) | exact |
| `nose` | 7 mm | est.: bullet nose length for distraction on insertion | +-2 |
| `tip_w` | 3.5 mm | est. | +-1 |
| `window_l` | 13 mm | est.: central graft window | +-3 |
| `window_w` | 4.5 mm | est. | +-1 |
| `side_window_l` | 9 mm | est.: lateral window | +-3 |
| `side_window_h` | 4 mm | est. | +-1 |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |
| `inserter_d` | 4 mm | est.: threaded inserter hole at the trailing end | +-0.5 |

## What the evidence pins down

- 28 x 9 mm footprint, 10 mm height, 6 deg lordosis (S6)
- pore 400-500 um and 55-65 % porosity (S5)

## Still guessed

- window sizes and the split between solid and porous regions
- **Plausible, not from evidence:** bullet nose
- **Plausible, not from evidence:** graft and side windows
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** the porous body is drawn solid in the envelope; see the lattice section

## Model and FT-1

- Bounding box 28.0 × 9.0 × 10.0 mm, volume 1.1 cm³ (5.1 g in Ti-6Al-4V by handbook density; 3.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.22 (up axis y, height 9.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.24 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.722 (up axis z, height 10.0 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole cage lying flat, and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K152304 (2015-11); K160955 (2016-07); K162262 (2016-11); K181014 (2018-07)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (Tritanium is a randomized (stochastic) structure (S5); a periodic Voronoi foam stands in for it)
- Sourced pore um: 450 (S5 sell sheet: 400-500 um (midpoint))
- Sourced porosity pct: 60 (S5 sell sheet: 55-65 % (midpoint))
- Modeled: cell 2.01 x 2.01 x 2.01 mm, strut 0.373 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 60.0 %, pore size 451 um (mean local thickness), largest sphere 827 um, mean void intercept 771 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.373 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.451 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/whole-part.stl` ([preview](print/whole-part.png)) | 28 x 9 x 10 | D40 | the whole cage at full size, lying on its side: windows, teeth and the inserter thread boss |
