# Smith+Nephew REDAPT CONCELOC porous acetabular shell, 56 mm (additive Ti-6Al-4V, K181366): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.

Catalog row `smith-nephew-redapt-conceloc-porous-acetabular-shell-and-augments` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V. **Fidelity B**: the 56 mm outer diameter is stated in the GUDID record of the modeled shell (S4); wall and hole layout are estimates, lattice numbers are marketing values

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `smith-nephew-redapt-conceloc-porous-acetabular-shell-and-augments.step`, `smith-nephew-redapt-conceloc-porous-acetabular-shell-and-augments.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K181366, REDAPT Porous Acetabular Shells](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K181366.pdf) (US FDA (510(k) summary), 2018-09-24) | US-gov public record | Ti-6Al-4V additive shell |
| S2 | [510(k) summary K171073, REDAPT Augments](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171073.pdf) (US FDA (510(k) summary), 2017-11-21) | US-gov public record | augments (not modeled) |
| S3 | [LEGION CONCELOC product page](https://www.smith-nephew.com/en/health-care-professionals/products/orthopaedics/legion-conceloc) (Smith & Nephew, 2025) | copyrighted, cited only | CONCELOC fully randomized structure, pore 228-633 um, porosity about 80 % |
| S4 | [GUDID record 71354233: REDAPT FULLY POROUS SHELL 56MM](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2271354233%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the 56 mm outer diameter of the modeled shell |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell at the 56 mm OD stated in GUDID (S4), 4.5 mm wall (estimate); the wall is porous throughout so the coupon is fully porous.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 56 mm | S4 GUDID 71354233 (stated: REDAPT FULLY POROUS SHELL 56MM) | exact |
| `wall` | 4.5 mm | est.: fully porous wall, thicker than a 1.5 mm layer on a solid shell is not expected | +-1.2 |
| `n_holes` | 8 count | est.: multi-hole shell | +-4 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: apical hole for the introducer, typical of the cup family | +-1.5 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 0 count | est.: none modeled | +-4 |

## What the evidence pins down

- 56 mm OD (S4)
- fully porous Ti-6Al-4V shell (S1)
- pore range and 80 % porosity (S3)

## Still guessed

- wall thickness
- hole layout
- **Plausible, not from evidence:** 4.5 mm fully porous wall, eight holes
- **Plausible, not from evidence:** liner taper band

## Model and FT-1

- Bounding box 56.0 × 56.0 × 27.8 mm, volume 17.0 cm³ (75.5 g in Ti-6Al-4V by handbook density; 45.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.539x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.395 (up axis z, height 27.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.539 (up axis z, height 27.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.371 (up axis z, height 27.84 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.162 mm at 0.539 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.43 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.232 mm at 0.539 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.

## Regulatory route

- Regulator: FDA 510(k) K150790 (2015-11-16); K171073 (2017-11-21); K181366 (2018-09-24)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (S3: fully randomized structure; a periodic Voronoi foam stands in)
- Sourced pore um: 430 (S3 (range 228-633 um, midpoint, est.))
- Sourced porosity pct: 80 (S3 (marketing))
- Modeled: cell 1.5 x 1.5 x 1.5 mm, strut 0.179 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 79.9 %, pore size 429 um (mean local thickness), largest sphere 736 um, mean void intercept 747 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.179 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.429 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 12.6 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
