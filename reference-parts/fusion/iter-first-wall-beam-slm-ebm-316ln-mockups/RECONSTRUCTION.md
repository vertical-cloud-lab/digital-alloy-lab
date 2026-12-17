# ITER first-wall beam corner mock-up, SLM and EBM in 316L(N)-IG (grade D): reconstruction

Backbone of an ITER first-wall panel: carries the fingers and their cooling water.

Catalog row `iter-first-wall-beam-slm-ebm-316ln-mockups` in [`../catalog.md`](../catalog.md). Process LPBF and EB-PBF, material 316L. **Fidelity D**: only the mock-up size (about 20 x 20 x 30 cm) and the beam's role (panel attachment with internal cooling channels) are published in what was read (S2); the shape is a plausible beam corner.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `iter-first-wall-beam-slm-ebm-316ln-mockups.step` and `iter-first-wall-beam-slm-ebm-316ln-mockups.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of ITER first wall panel parts by two approaches: selective laser melting and electron beam melting (Fusion Eng. Des. 116)](https://doi.org/10.1016/j.fusengdes.2017.01.032) (Stockholm University, Mid Sweden University and partners, 2017) | copyrighted, cited only (not read) | the study |
| S2 | [F4E's collaboration for 3D printing develops technology and stimulates industry](https://fusionforenergy.europa.eu/news/f4es-collaboration-for-3d-printing-develops-technology-and-stimulates-industry) (Fusion for Energy, 2018-01-03) | copyrighted, cited only | mock-ups about 20 cm long, 20 cm wide, 30 cm high; EBM corner mock-up photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 200 x 200 x 300 mm box-section beam end with a thick top flange holding two blind manifolds, branch channels rising into four transverse seats where first-wall fingers would sit.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 200 mm | S2: about 20 cm long | +-20 % |
| `wid` | 200 mm | S2: about 20 cm wide | +-20 % |
| `height` | 300 mm | S2: about 30 cm high | +-20 % |
| `wall` | 20 mm | est.: box-section wall | +-8 |
| `man_d` | 30 mm | est.: supply manifold bore along the beam | +-10 |
| `branch_d` | 10 mm | est.: branch channels to the finger seats | +-4 |
| `n_branch` | 4 count | est. | +-2 |
| `seat_w` | 40 mm | est.: finger seats (ribs) on top | +-15 |

## What the evidence pins down

- 316L(N) ITER-grade powder printed by SLM (99.9 % dense) and EBM (99.8 % dense) (S2)
- mock-ups about 20 x 20 x 30 cm (S2)

## Still guessed

- the whole internal layout
- **Plausible, not from evidence:** the box section
- **Plausible, not from evidence:** two manifolds with branches to transverse finger seats
- **Plausible, not from evidence:** all channel sizes

## Model and FT-1

- Bounding box 200.0 × 200.0 × 315.0 mm, volume 5542.7 cm³ (44064.2 g in 316L by handbook density; 14798.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.075x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.055 (up axis x, height 200.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.075 (up axis x, height 200.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0569 (up axis y, height 200.0 mm)
- Fine features: smallest channel/hole 0.75 mm at 0.075 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 50 x 45 x 11 mm slice through one finger seat and its branches, full size

## Printing it on FT-1

Too big for FT-1 (0.17x on T3); a full-size 11 mm slice through a seat and its two branches (about 50 x 45 x 11 mm) tests vertical channel quality in 316L, FT-1's second powder.
