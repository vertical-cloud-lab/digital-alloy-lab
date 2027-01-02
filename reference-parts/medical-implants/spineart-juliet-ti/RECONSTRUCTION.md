# Spineart JULIET Ti PO cage, 24 x 8 mm, 8 mm, 6 deg (SLM Ti-6Al-4V ELI): reconstruction

Placed in the disc space from behind (posterior lumbar interbody fusion), usually in pairs, to restore height and hold graft while the vertebrae fuse.

Catalog row `spineart-juliet-ti` in [`../catalog.md`](../catalog.md). Process SLM (selective laser melting; S2), material Ti-6Al-4V ELI. **Fidelity B**: length, width, height and lordosis are the structured sizes of GUDID record JUN-P6 24 08-S (S5); the nose, window, teeth and inserter hole are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `spineart-juliet-ti.step`, `spineart-juliet-ti.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Juliet Ti 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K153621.pdf) (US FDA, 2016-07-15) | US-gov public record | 510(k) summary |
| S2 | [Juliet Ti PO and OL 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K181203.pdf) (US FDA, 2018-06-28) | US-gov public record | 510(k) summary |
| S3 | [Spineart receives FDA clearance for Ti-LIFE technology 3D titanium interbody devices](https://www.orthospinenews.com/2016/07/24/spineart-receives-clearance-from-the-fda-to-market-its-ti-life-technology-3d-titanium-interbody-devices/) (OrthoSpineNews, 2016-07-24) | copyrighted, cited only | pores 600-700 um, porosity 70-75 percent (from search snippet) |
| S4 | [openFDA 510(k) database record for K153621 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K153621%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S5 | [GUDID record JUN-P6 24 08-S: LUMBAR POSTERIOR Ti CAGE (JULIET Ti PO; Length 24 mm, Width 8 mm, Height 8 mm, Angle 6 deg)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22JUN-P6%2024%2008-S%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | length, width, height and lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline with a lordotic wedge along the length, window, teeth and inserter hole; lattice as a separate coupon.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 24 mm | S5 GUDID JUN-P6 24 08-S (stated Length) | exact |
| `W` | 8 mm | S5 GUDID JUN-P6 24 08-S (stated Width) | exact |
| `H` | 8 mm | S5 GUDID JUN-P6 24 08-S (stated Height); taken as the leading (anterior) height (est.) | exact |
| `lordosis` | 6 deg | S5 GUDID JUN-P6 24 08-S (stated Angle) | exact |
| `nose` | 6 mm | est.: bullet nose length for distraction on insertion | +-2 |
| `tip_w` | 3.5 mm | est. | +-1 |
| `window_l` | 11 mm | est.: central graft window, about 45 % of the length | +-3 |
| `window_w` | 3.6 mm | est.: about 45 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.5 mm | est. | +-0.2 |
| `inserter_d` | 3.5 mm | est.: threaded inserter hole at the trailing end | +-0.5 |

## What the evidence pins down

- 24 x 8 mm, 8 mm, 6 deg (S5 GUDID JUN-P6 24 08-S)
- porosity 72.5 % and pore 650 um (S3, maker)
- SLM (S2)

## Still guessed

- nose, window and teeth
- which end the stated height is measured at
- cell type
- **Plausible, not from evidence:** bullet outline
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** the porous body is drawn solid in the envelope; see the lattice section

## Model and FT-1

- Bounding box 24.0 × 8.0 × 8.0 mm, volume 0.8 cm³ (3.6 g in Ti-6Al-4V ELI by handbook density; 2.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis y, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.44 (up axis z, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.839 (up axis z, height 8.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole cage lying flat, and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K153621 (2016-07); K181203 (2018-06); K173702 (2018-01)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **dodecahedron** (est.: S3 says interconnected porous scaffold; the cell is not named)
- Sourced pore um: 650 (S3 (maker press release))
- Sourced porosity pct: 72.5 (S3 (maker press release))
- Modeled: cell 1.37 x 1.37 x 1.37 mm, strut 0.249 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 73.4 %, pore size 650 um (mean local thickness), largest sphere 842 um, mean void intercept 541 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.249 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.65 mm full size: near FT-1's resolution (< 0.8 mm, est.)
