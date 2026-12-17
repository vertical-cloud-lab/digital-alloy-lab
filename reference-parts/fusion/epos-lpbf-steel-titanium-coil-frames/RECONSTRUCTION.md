# EPOS non-planar coil frames: SLM 1.4404 steel and Ti-6Al-4V twins, scanned for manufacturing tolerances: reconstruction

Printed winding frames used to measure how accurately printed steel and titanium hold a non-planar coil path.

Catalog row `epos-lpbf-steel-titanium-coil-frames` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: S1 gives the materials, process and measured deviations but no dimensions; the geometry is the AlSi10Mg test frame's (S2), with a plausible saddle path.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `epos-lpbf-steel-titanium-coil-frames.step` and `epos-lpbf-steel-titanium-coil-frames.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S2 | [A non-planar ReBCO test coil with 3D-printed aluminum support structure for the EPOS stellarator (arXiv:2505.08488)](https://arxiv.org/abs/2505.08488) (Max Planck Institute for Plasma Physics and partners, 2025) | arXiv non-exclusive license, cited only | trench 3.2 mm wide, 5 mm high; 21 turns of 3 mm tape; 12 mm current leads on radial blocks; flat plate to the cold head; AlSi10Mg SLM by 3D Activation; scan deviation up to ~0.3 mm; 10-cm-scale coil |
| S1 | [Manufacturing tolerances of non-planar coils for an optimized tabletop stellarator (arXiv:2507.22516)](https://arxiv.org/abs/2507.22516) (Max Planck Institute for Plasma Physics and partners, 2025-07-30) | CC BY 4.0 | two identical frames SLM-printed in 1.4404 steel and Ti-6Al-4V by 3D Activation, one 7075 frame milled; deviations up to 1 mm (printed) vs 0.5 mm (milled); trench-wall discrepancies 0.2 mm (steel), 0.3 mm (Ti), < 0.05 mm (milled); EPOS coils 20-50 cm across |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A U-section (3.2 x 5 mm trench between 2 mm walls) lofted through 120 sections around a closed saddle curve of 50 mm mean radius with +-8 mm radial and +-12 mm vertical excursions, keeping the trench opening radially outward. A flat plate for the cold head and two blocks for the 12 mm current leads are added.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `r0` | 50 mm | est.: same 10-cm-scale test frame as the AlSi10Mg coil (S2); EPOS coils are 20-50 cm (S1) | +-25 |
| `r_mod` | 8 mm | est.: radial wobble of the non-planar path | +-5 |
| `z_mod` | 12 mm | est.: out-of-plane excursion | +-6 |
| `trench_w` | 3.2 mm | S2: trench 3.2 mm wide on the test-coil frame (assumed the same here) | +-0.5 |
| `trench_d` | 5 mm | S2: trench 5 mm high on the test-coil frame (assumed the same here) | +-1 |
| `flange` | 2 mm | est.: trench side walls | +-1 |
| `base` | 4 mm | est.: frame below the trench floor | +-2 |
| `plate` | 40 mm | est.: flat plate to the cold head, 40 x 30 x 5 mm | +-15 |
| `lead_w` | 12 mm | S2: 12 mm current leads (assumed the same here) | +-0 |

## What the evidence pins down

- two identical frames, SLM 1.4404 steel and Ti-6Al-4V, by 3D Activation (S1)
- printed frames deviate up to 1 mm from CAD (milled 7075: up to 0.5 mm); trench walls 0.2 mm (steel) and 0.3 mm (Ti) (S1)

## Still guessed

- every dimension
- the 3D coil path
- the plate and lead-block shapes
- **Plausible, not from evidence:** the saddle-shaped path
- **Plausible, not from evidence:** the frame section outside the trench
- **Plausible, not from evidence:** plate and block positions

## Model and FT-1

- Bounding box 116.0 × 84.0 × 32.6 mm, volume 25.2 cm³ (200.1 g in 316L by handbook density; 67.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.337x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.337 (up axis z, height 32.6 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.309 (up axis z, height 32.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.179 (up axis z, height 32.6 mm)
- Fine features: none flagged
- Full-size section that fits: a 50 mm arc of the frame at full size

## Printing it on FT-1

About 120 x 116 x 33 mm, so it fits FT-1 only at about 0.4x; print a full-size arc of the frame (about 50 mm of path, 11 mm tall) to check the trench width and the non-planar wall, the features the paper measured.
