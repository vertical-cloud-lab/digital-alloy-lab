# Camber SPIRA-C Open Matrix cervical cage, 15 x 18 mm, 9 mm, 7 deg (AM Ti-6Al-4V): reconstruction

Placed from the front of the neck into the disc space (ACDF) to restore height and hold graft.

Catalog row `camber-spira-open-matrix-family` in [`../catalog.md`](../catalog.md). Process powder bed fusion (additive manufacturing; process not named), material Ti-6Al-4V. **Fidelity C**: footprint, height and lordosis are the GUDID string (S2), order inferred; the spiral-arch frame is an envelope with a window

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`camber-spira-open-matrix-family.step`](camber-spira-open-matrix-family.step), [`camber-spira-open-matrix-family.stl`](camber-spira-open-matrix-family.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SPIRA Anterior Lumbar Spacers 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K234077.pdf) (US FDA, 2024-07-12) | US-gov public record | 510(k) summary |
| S2 | [GUDID device descriptions, SPIRA (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22SPIRA%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | sizes |
| S3 | [SPIRA technologies (porosity and surface claims)](https://camberspine.squarespace.com/technologies) (Camber Spine, 2017) | copyrighted, cited only | up to about 80 percent porosity; roughened surface pore about 500 um |
| S4 | [openFDA 510(k) database record for K234077 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K234077%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle extruded and cut by a wedge; a window and teeth. The lattice section is a separate coupon.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 18 mm | S2 GUDID string (stated 15 x 18; which is width and which depth is inferred) | +-1 |
| `W` | 15 mm | S2 GUDID string (stated) | +-1 |
| `H` | 9 mm | S2 GUDID string (stated height); taken as the tall (anterior) side, est. | +-1 |
| `lordosis` | 7 deg | S2 GUDID string (stated) | exact |
| `window_l` | 9 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 7.5 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 15 x 18 x 9 mm, 7 deg (S2)
- pore about 500 um and 80 % porosity are maker claims (S3)

## Still guessed

- the spiral-arch structure
- window
- whether 80 % applies to the whole body
- **Plausible, not from evidence:** rounded rectangle
- **Plausible, not from evidence:** one large graft window in place of the spiral-arch openings
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 18.0 × 15.0 × 8.9 mm, volume 1.5 cm³ (6.5 g in Ti-6Al-4V by handbook density; 3.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.24 (up axis z, height 8.89 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.69 (up axis z, height 8.89 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1 (up axis y, height 15.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size; print the whole cage and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K234077 (2024-07); K172446 (2017-11)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **diamond** (est.: the spiral open matrix with arched supports is not a standard cell; a diamond cell stands in for it)
- Sourced pore um: 500 (S3 (maker claim))
- Sourced porosity pct: 80 (S3 (maker claim))
- Modeled: cell 0.872 x 0.872 x 0.872 mm, strut 0.181 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 79.8 %, pore size 500 um (mean local thickness), largest sphere 518 um, mean void intercept 661 um
- FT-1 coupon [`print/lattice-coupon.stl`](print/lattice-coupon.stl) (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.181 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.)
