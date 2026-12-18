# Low-noise underwater-vehicle propeller in CuNi30 with a porous honeycomb interior (VELO3D, LPBF): reconstruction

Propeller of an underwater vehicle; the honeycomb interior damps vibration from the hub and shaft, for low acoustic signature (S1).

Catalog row `velo3d-cuni30-low-noise-uuv-propeller` in [`../catalog.md`](../catalog.md). Process LPBF (VELO3D), CuNi30, material CuNi 70/30 (C71500). **Fidelity D**: S1 states the alloy (CuNi30), the process and the honeycomb interior but no size or blade count; a 250 mm five-blade skewed propeller is drawn with a honeycomb-filled hub (the source does not say where the honeycomb is).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `velo3d-cuni30-low-noise-uuv-propeller.step` and `velo3d-cuni30-low-noise-uuv-propeller.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing in the maritime sector (review)](https://doi.org/10.3390/met16060596) (Metals 16:596 (MDPI), 2026-05) | CC BY 4.0 | VELO3D CuNi30 low-noise propeller with a porous honeycomb interior that damps hub and shaft vibration; no dimensions |
| S2 | [Edison literature summary, propulsors, pumps and valves](../edison/propulsors-pumps-valves/answer.md) (Edison Scientific (this repo; edison/propulsors-pumps-valves/answer.md), 2026-12-17) | search summary (this repo) | table row 4 on the propeller |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

propeller() from the shared library (250 mm, five skewed blades, P/D 1.2, EAR 0.55) on a bored hub; an annulus of the hub (13 to 24 mm radius, 50 mm long) is cut away except for hexagonal cell walls (5 mm cells, 0.8 mm walls), so the honeycomb is closed inside the hub.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 250 mm | est.: a small underwater vehicle propeller (S1 gives no size) | +-50 % |
| `blades` | 5 count | est.: five blades, a common low-noise count | +-2 |
| `hub_d` | 60 mm | est.: 0.24 D | +-20 % |
| `hub_len` | 70 mm | est.: hub length | +-20 % |
| `bore` | 20 mm | est.: shaft bore | +-8 mm |
| `pitch_ratio` | 1.2 mm | est.: P/D of a vehicle propeller | +-0.2 |
| `bar` | 0.55 mm | est.: expanded area ratio | +-0.15 |
| `skew` | 25 deg | est.: skewed blade for low noise | +-10 |
| `r_ann_out` | 24 mm | est.: honeycomb annulus outer radius, inside the hub wall | +-3 mm |
| `r_ann_in` | 13 mm | est.: honeycomb annulus inner radius, 3 mm outside the bore | +-2 mm |
| `cell` | 5 mm | est.: honeycomb cell flat to flat (S1 says only 'porous honeycomb') | +-2 mm |
| `cell_wall` | 0.8 mm | est.: honeycomb wall, near the LPBF minimum | +-0.3 mm |

## What the evidence pins down

- a propeller of an underwater vehicle with a porous honeycomb interior to damp vibration and noise from the hub and shaft (S1)
- CuNi30 by VELO3D powder bed fusion (S1)

## Still guessed

- every dimension
- where the honeycomb sits
- cell type and size
- **Plausible, not from evidence:** diameter, blade count, pitch, skew
- **Plausible, not from evidence:** the honeycomb in the hub's annulus (S1: 'interior'; could extend into the blades)
- **Plausible, not from evidence:** 5 mm cells with 0.8 mm walls

## Model and FT-1

- Bounding box 70.0 × 254.0 × 256.5 mm, volume 185.8 cm³ (1661.0 g in CuNi 70/30 (C71500) by handbook density; 496.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.157x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis x, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.132 (up axis x, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0765 (up axis x, height 70.0 mm)
- Fine features: smallest wall 0.126 mm at 0.157 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.628 mm at 0.157 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the hub with its honeycomb (60 mm across, 70 mm long): a full-size 11 mm axial slice of the honeycomb annulus fits T3; the whole propeller at 0.16x fits T3

## Printing it on FT-1

The propeller is 250 mm across; at about 0.16x it fits T3 whole, too small for the honeycomb. A full-size 11 mm-thick slice through the hub's honeycomb annulus (about 60 x 70 mm) fits T3 and tests 0.8 mm walls in a copper alloy (a reflective powder for a fiber laser).

## Notes

The honeycomb cells are closed inside the hub, so powder removal needs openings that the model does not draw.
