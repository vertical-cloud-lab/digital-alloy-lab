# Globus HEDRON C cervical spacer, 14 x 16 mm, 7 mm, 7 deg (AM Ti-6Al-4V ELI): reconstruction

Small spacer placed from the front of the neck between two cervical vertebrae to restore disc height and hold graft until fusion; IC adds an integrated plate and L is the lateral lumbar version.

Catalog row `globus-hedron-c-ic-l-cervical-lateral` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V ELI. **Fidelity B**: 14 x 16 mm, 7 mm and 7 deg are the stated size-table values (S1); which side is the AP depth is an assumption.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`globus-hedron-c-ic-l-cervical-lateral.step`](globus-hedron-c-ic-l-cervical-lateral.step), [`globus-hedron-c-ic-l-cervical-lateral.stl`](globus-hedron-c-ic-l-cervical-lateral.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [HEDRON product page (size table)](https://globusmedical.com/hedron) (Globus Medical, 2024) | copyrighted, cited only | size table (HEDRON C 14 x 16 mm, 5-12 mm, 7 deg), porosity, pores |
| S2 | [HEDRON Lumbar Spacers 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191391.pdf) (US FDA, 2019-09-18) | US-gov public record | 510(k) summary |
| S3 | [HEDRON Cervical Spacers 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191243.pdf) (US FDA, 2019-09-17) | US-gov public record | cervical 510(k) summary |
| S4 | [HEDRON Cervical/Lumbar Spacers, SABLE 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222270.pdf) (US FDA, 2022-10-21) | US-gov public record | 510(k) summary |
| S5 | [HEDRON IA GUDID record (26x34, 17 mm, 20 degrees)](https://accessgudid.nlm.nih.gov/devices/00193982191665) (US FDA / NLM, 2025) | US-gov public record | depth 26, width 34, height 17, angle 20 |
| S6 | [openFDA 510(k) database record for K191391 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K191391%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle, lordotic wedge, central window, teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 16 mm | S1 size table (stated length) | exact |
| `W` | 14 mm | S1 size table (stated width); taken as the AP depth (est.) | exact |
| `H` | 7 mm | S1 size table (stated 5-12 mm); taken as the anterior height (est.) | exact |
| `lordosis` | 7 deg | S1 size table (stated) | exact |
| `corner_r` | 3 mm | est. | +-1 |
| `win_l` | 8 mm | est. | +-2 |
| `win_w` | 6 mm | est. | +-1.5 |
| `tooth_pitch` | 1 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 14 x 16 mm, 7 mm, 7 deg (S1)
- 70 % porosity, 300 um pores (S1)

## Still guessed

- which side is AP
- window size
- **Plausible, not from evidence:** rounded-rectangle outline
- **Plausible, not from evidence:** central window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** porous scaffold drawn solid in the envelope

## Model and FT-1

- Bounding box 16.0 × 14.0 × 6.9 mm, volume 1.0 cm³ (4.3 g in Ti-6Al-4V ELI by handbook density; 2.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.6 (up axis z, height 6.89 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.9 (up axis z, height 6.89 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.11 (up axis z, height 6.89 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: Full part fits FT-1; print whole.

## Printing it on FT-1

Fits FT-1 at full size; print the whole cage and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K191391 (2019-09); K191243 (2019-09); K222270 (2022-10)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (the cell type is not published; a periodic Voronoi foam is used as a stand-in (est.; a diamond cell was too heavy to build))
- Sourced pore um: 300 (S1 Globus HEDRON page: pores under and over 300 um (design threshold))
- Sourced porosity pct: 70 (S1 Globus HEDRON page: 70 % porosity)
- Modeled: cell 1.17 x 1.17 x 1.17 mm, strut 0.178 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.1 %, pore size 301 um (mean local thickness), largest sphere 530 um, mean void intercept 511 um
- FT-1 coupon [`print/lattice-coupon.stl`](print/lattice-coupon.stl) (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.178 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.301 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)
