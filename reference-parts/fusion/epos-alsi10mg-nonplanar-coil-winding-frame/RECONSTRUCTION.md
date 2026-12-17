# EPOS non-planar ReBCO test coil: SLM AlSi10Mg winding frame (strain-optimized, 10-cm scale): reconstruction

Printed support and winding frame of a non-planar high-temperature-superconductor stellarator coil.

Catalog row `epos-alsi10mg-nonplanar-coil-winding-frame` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: the trench (3.2 x 5 mm), tape and leads, the cold-head plate and the 10-cm scale are stated (S1); the coil path is a plausible saddle curve, not EPOS's SIMSOPT shape.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `epos-alsi10mg-nonplanar-coil-winding-frame.step` and `epos-alsi10mg-nonplanar-coil-winding-frame.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A non-planar ReBCO test coil with 3D-printed aluminum support structure for the EPOS stellarator (arXiv:2505.08488)](https://arxiv.org/abs/2505.08488) (Max Planck Institute for Plasma Physics and partners, 2025) | arXiv non-exclusive license, cited only | trench 3.2 mm wide, 5 mm high; 21 turns of 3 mm tape; 12 mm current leads on radial blocks; flat plate to the cold head; AlSi10Mg SLM by 3D Activation; scan deviation up to ~0.3 mm; 10-cm-scale coil |
| S2 | [Manufacturing tolerances of non-planar coils for an optimized tabletop stellarator (arXiv:2507.22516)](https://arxiv.org/abs/2507.22516) (Max Planck Institute for Plasma Physics and partners, 2025-07-30) | CC BY 4.0 | EPOS coils 20-50 cm across; plasma major radius ~20 cm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A U-section (3.2 x 5 mm trench between 2 mm walls) lofted through 120 sections around a closed saddle curve of 50 mm mean radius with +-8 mm radial and +-12 mm vertical excursions, keeping the trench opening radially outward. A flat plate for the cold head and two blocks for the 12 mm current leads are added.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `r0` | 50 mm | S1: 10-cm-scale coil (mean radius 50 mm, est.) | +-15 |
| `r_mod` | 8 mm | est.: radial wobble of the non-planar path | +-5 |
| `z_mod` | 12 mm | est.: out-of-plane excursion | +-6 |
| `trench_w` | 3.2 mm | S1: trench 3.2 mm wide | +-0 |
| `trench_d` | 5 mm | S1: trench 5 mm high | +-0 |
| `flange` | 2 mm | est.: trench side walls | +-1 |
| `base` | 4 mm | est.: frame below the trench floor | +-2 |
| `plate` | 40 mm | est.: flat plate to the cold head, 40 x 30 x 5 mm | +-15 |
| `lead_w` | 12 mm | S1: 12 mm wide current leads (blocks sized to carry them) | +-0 |

## What the evidence pins down

- AlSi10Mg SLM frame with a 3.2 mm wide, 5 mm deep trench for 3 mm ReBCO tape (S1)
- largest scan deviation about 0.3 mm in the most non-planar region (S1)
- cooled to ~60 K on a cryocooler (S1)

## Still guessed

- the 3D coil path
- the plate and lead-block shapes
- **Plausible, not from evidence:** the saddle-shaped path
- **Plausible, not from evidence:** the frame section outside the trench
- **Plausible, not from evidence:** plate and block positions

## Model and FT-1

- Bounding box 116.0 × 84.0 × 32.6 mm, volume 25.2 cm³ (67.2 g in AlSi10Mg by handbook density; 67.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.337x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.337 (up axis z, height 32.6 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.309 (up axis z, height 32.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.179 (up axis z, height 32.6 mm)
- Fine features: none flagged
- Full-size section that fits: a 50 mm arc of the frame at full size

## Printing it on FT-1

About 120 x 116 x 33 mm, so it fits FT-1 only at about 0.4x; print a full-size arc of the frame (about 50 mm of path, 11 mm tall) to check the trench width and the non-planar wall, the features the paper measured.
