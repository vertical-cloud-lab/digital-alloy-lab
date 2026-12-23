# GE GT13E2 first-stage stator heat shield (AMP upgrade), LPBF nickel superalloy: reconstruction

Heat shield on the first-stage stator ring of the GE GT13E2 (E-class) gas turbine, protecting the casing where gas temperature exceeds 1,200 C. Vattenfall's Berlin Mitte plant fitted printed shields in the AMP upgrade (up to 21 MW, 2.1 % efficiency, 48,000 h service interval); 40 shields make a row (S1).

Catalog row `ge-gt13e2-amp-first-stage-stator-heat-shield` in [`../catalog.md`](../catalog.md). Process LPBF, material Ni-based (alloy not stated). **Fidelity D**: GE's report states only the 40 shields per row, the 1,200 C duty and the plant results (S1); no dimension is public. Radius, size and cooling layout are typical for an E-class first stage.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-gt13e2-amp-first-stage-stator-heat-shield.step`](ge-gt13e2-amp-first-stage-stator-heat-shield.step), [`ge-gt13e2-amp-first-stage-stator-heat-shield.stl`](ge-gt13e2-amp-first-stage-stator-heat-shield.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hot off the press: 3D printing pushed turbine to new highs](https://www.ge.com/news/reports/hot-off-press-3d-printing-pushed-turbine-new-highs) (GE, 2018-06-19) | copyrighted, cited only | first-stage stator heat shield of the GT13E2 for the AMP upgrade at Vattenfall Berlin Mitte; casings above 1,200 C; 40 shields per row, up to 20 printed at once; printed trial parts ran three years; up to 21 MW, 2.1 % efficiency, 48,000 h service interval (catalog row; page not re-read) |
| S2 | [Edison literature search: industrial and power-generation gas turbines](../edison/gas-turbines-power/answer.md) (this repository, edison/gas-turbines-power/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the function, count (40 per row, 20 per build), process and plant results; no dimensions.
2. A 9 deg (360/40) ring segment at 640 mm radius, 95 mm axial, with a 4 mm hot-face plate and a 14 mm cooled box
   (1.6 mm walls, a cross rib, a cover plate with feed holes, 0.8 mm effusion holes) and two cold-side hooks.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `per_row` | 40 count | S1 (stated): 40 shields per row | stated |
| `r_in` | 640 mm | est.: gas-path radius of a ~180 MW E-class (GT13E2) first stage | +-20 % |
| `axial` | 95 mm | est.: shield axial length | +-30 % |
| `plate` | 4 mm | plausible: hot-face plate thickness | +-1.5 |
| `depth` | 14 mm | plausible: shield radial depth incl. back cavity | +-5 |
| `rib` | 1.6 mm | plausible: rib / side wall thickness | +-0.6 |
| `hole` | 0.8 mm | plausible: impingement and effusion holes | unknown |

## What the evidence pins down

- first-stage stator heat shield, laser powder bed AM, nickel superalloy (S1)
- 40 shields per row; up to 20 printed in one build (S1)
- casing temperature above 1,200 C (S1)
- in service at Vattenfall Berlin Mitte, June 2018; up to 21 MW, 2.1 % efficiency, 48,000 h interval (S1)

## Still guessed

- all dimensions
- the cooling design
- attachment features
- alloy
- **Plausible, not from evidence:** 640 mm gas-path radius, 95 mm axial length, 9 deg arc (about 100 mm)
- **Plausible, not from evidence:** 4 mm hot-face plate on a 14 mm deep cooled box with a cross rib and two hooks
- **Plausible, not from evidence:** 0.8 mm impingement and effusion holes
- **Plausible, not from evidence:** all cooling details
- **Plausible, not from evidence:** alloy (S1 says nickel superalloy only)

## Model and FT-1

- Bounding box 26.8 × 103.3 × 95.0 mm, volume 67.5 cm³ (553.4 g in Ni-based (alloy not stated) by handbook density; 180.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.411x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.411 (up axis x, height 26.79 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.255 (up axis x, height 26.79 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.158 (up axis z, height 95.0 mm)
- Fine features: smallest channel/hole 0.328 mm at 0.411 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: half of the shield cut across at mid-axial (about 100 mm arc x 14 mm deep), a 11 mm-tall slab on the T3 plate with the cavity and effusion holes

## Printing it on FT-1

The shield (about 100 x 95 x 28 mm) is just beyond the T3 plate in one direction; print an 11 mm axial slab at full
size. The 0.8 mm holes are at FT-1's limit; the 1.6 mm walls are fine.
