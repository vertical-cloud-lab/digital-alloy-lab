# Baker Hughes NovaLT12/16 four-channel premix burner printed in one piece (hydrogen and ammonia blends): reconstruction

Premix burner of the Baker Hughes NovaLT12 and NovaLT16 gas turbines, run on hydrogen and ammonia blends in single-cup rig tests (S1, S2). Air passes an axial swirler where main fuel (line 1) is injected; a secondary injection (line 2) near the tip stabilizes the flame. The AM burner replaces an assembly of parts and was modal-tested to validate its dynamics (S3).

Catalog row `baker-hughes-novalt-am-h2-premix-burner` in [`../catalog.md`](../catalog.md). Process metal AM (process not named), material Ni-based (alloy not stated). **Fidelity D**: S3 (read in full) and the S1 abstract give the burner's function and channels but no dimension; the flange, premix tube, lance and swirler are drawn at a plausible size for a single-cup rig burner.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`baker-hughes-novalt-am-h2-premix-burner.step`](baker-hughes-novalt-am-h2-premix-burner.step), [`baker-hughes-novalt-am-h2-premix-burner.stl`](baker-hughes-novalt-am-h2-premix-burner.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hydrogen combustion for an industrial gas turbine burner: OH* chemiluminescence preliminary measurements](https://doi.org/10.11159/icmfht24.159) (Baker Hughes and Univ. of Florence, 9th World Congress on Momentum, Heat and Mass Transfer, 2024) | copyrighted, cited only | four-channel burner: a premixer channel for main fuel (line 1) and a secondary injection near the tip (line 2); combustion air 390 C, 3.6-4 % pressure drop (catalog row; not read for this reconstruction) |
| S2 | [Ammonia blends for gas-turbines: preliminary test and CFD-CRN modelling](https://doi.org/10.1016/j.proci.2024.105494) (Proceedings of the Combustion Institute 40:105494, 2024) | copyrighted, cited only | same burner with ammonia blends (catalog row) |
| S3 | [Experimental validation and dynamic analysis of additive manufacturing burner for gas turbine applications](https://doi.org/10.3390/machines13121111) (Machines 13(12):1111, 2025) | CC BY 4.0 | read in full: no physical dimension, hole size or mass is stated; the burner is an assembly of 13 components with seals and connectors, of which the FE model keeps four; flange face bolted to the combustor vessel; three structural steels and one nickel superalloy; metal-powder AM (process not named) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3 (CC BY) was read in full for dimensions: it gives none, only the part structure (13 components, a flange face),
   so the geometry is a plausible axisymmetric burner built from the S1 channel description.
2. Flange 170 mm, premix tube 84 mm OD, 210 mm long; central lance with a 10 mm line-2 bore and eight 1 mm tip holes;
   a main-fuel gallery feeding 1.2 mm holes in 12 swirler vanes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 170 mm | est.: flange of a single-cup rig burner (S3 Figs. 1-2 show a flange; no scale) | +-30 % |
| `flange_t` | 14 mm | est. | +-5 |
| `body_od` | 84 mm | est. | +-25 % |
| `length` | 210 mm | est.: premix length plus lance | +-25 % |
| `wall` | 3 mm | plausible | +-1 |
| `lance_od` | 26 mm | plausible | +-8 |
| `lance_bore` | 10 mm | plausible: secondary (line 2) fuel channel | unknown |
| `main_gallery_w` | 6 mm | plausible: annular gallery for main fuel (line 1) | unknown |
| `vanes` | 12 count | plausible: axial swirler | +-4 |
| `vane_angle` | 40 deg | plausible | +-10 |
| `inj_hole` | 1.2 mm | plausible: main-fuel holes in the swirler vanes | unknown |
| `tip_hole` | 1 mm | plausible: line-2 holes near the tip | unknown |

## What the evidence pins down

- four-channel burner, main fuel premix channel (line 1) and secondary injection near the tip (line 2) (S1)
- printed as one piece in place of a multi-part assembly; 13 components including seals and connectors (S3)
- flange face bolted to the combustor vessel (S3)
- H2 to 100 % and NH3 blends; 390 C air, 3.6-4 % pressure drop (S1, S2)

## Still guessed

- all dimensions
- the other two channels
- swirler vane count and angle
- alloy and process
- **Plausible, not from evidence:** 170 mm flange, 84 mm tube, 210 mm length
- **Plausible, not from evidence:** central 10 mm line-2 bore with 8 tip holes of 1 mm
- **Plausible, not from evidence:** annular main-fuel (line 1) gallery with 1.2 mm holes in 12 swirler vanes
- **Plausible, not from evidence:** the other two channels of the four (S1 names two) are not drawn
- **Plausible, not from evidence:** Ni-based alloy: S3 says one nickel superalloy and three steels in the assembly

## Model and FT-1

- Bounding box 169.8 × 169.9 × 210.0 mm, volume 704.1 cm³ (5773.4 g in Ni-based (alloy not stated) by handbook density; 1879.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0883x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0648 (up axis x, height 169.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0883 (up axis x, height 169.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0831 (up axis y, height 169.92 mm)
- Fine features: smallest wall 0.132 mm at 0.0883 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0883 mm at 0.0883 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm slice through the swirler vane roots (z 69-80) at full size on the T3 plate would be 108 mm of the 84 mm tube: the whole ring fits

## Printing it on FT-1

At 170 mm across and 210 mm long the burner does not fit FT-1. An 11 mm slice through the swirler (84 mm tube, vanes
and 1.2 mm injection holes) fits the T3 plate at full size.
