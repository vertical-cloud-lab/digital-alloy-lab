# Schlumberger (SLB) printed sensor-array housing (about 30% of the forged mass): reconstruction

Structural housing that carries an array of sensors inside a downhole tool. Printing let SLB build a closed, ribbed shape at about 30% of a forged part's mass (S1).

Catalog row `schlumberger-sensor-array-housing` in [`../catalog.md`](../catalog.md). Process Metal AM (type not stated; LPBF, est.), material Steel (grade not stated). **Fidelity D**: S1 gives the function and the mass ratio (30% of forged), with no dimension or picture. The envelope, shell, ribs, windows and caps are plausible, sized so the model is about 30% of its solid envelope.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`schlumberger-sensor-array-housing.step`](schlumberger-sensor-array-housing.step), [`schlumberger-sensor-array-housing.stl`](schlumberger-sensor-array-housing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D Printing in the Oil Field Kicks Into Production Mode](https://jpt.spe.org/3d-printing-oil-field-kicks-production-mode) (Journal of Petroleum Technology (SPE), 2016-07-31) | copyrighted, cited only | Schlumberger housing for internal sensor arrays: 30% of the mass it would have had if forged, and forging 'is not possible' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the function and the mass ratio only.
2. The model is a 70 x 140 mm, 3.5 mm thin shell with four internal ribs around a central wiring tube, end caps with lightening holes and two rows of sensor windows. Its mass is about 30% of its solid envelope (`mass_ratio_model` in the dimension table), standing in for S1's 30% of forged.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 70 mm | est.: housing inside a downhole tool | +-25 |
| `length` | 140 mm | est. | +-50 |
| `shell_t` | 3.5 mm | est.: chosen with the ribs and caps so the mass is about 30% of the solid envelope (S1's ratio) | +-1.5 |
| `cap_t` | 5 mm | est. | +-2 |
| `tube_od` | 26 mm | est.: central wiring tube | +-6 |
| `tube_id` | 20 mm | est. | +-6 |
| `n_ribs` | 4 count | est. | +-2 |
| `rib_t` | 2.5 mm | est. | +-1 |
| `n_windows` | 6 count | est.: sensor windows per row (two rows) | +-3 |
| `win_w` | 12 mm | est. | +-4 |
| `win_h` | 8 mm | est. | +-3 |
| `cap_holes` | 6 count | est.: lightening holes per end cap | +-3 |
| `cap_hole_d` | 8 mm | est. | +-3 |
| `mass_ratio_model` | 0.33 ratio | computed: model volume / solid envelope volume (S1: about 0.30 of forged) |  |

## What the evidence pins down

- a printed housing for internal sensor arrays at about 30% of the forged mass, in a design that cannot be forged (S1)

## Still guessed

- every dimension
- the internal layout
- the alloy
- what tool it is in
- **Plausible, not from evidence:** 70 mm x 140 mm cylindrical housing, 3.5 mm shell
- **Plausible, not from evidence:** four 2.5 mm internal ribs around a 26 mm wiring tube
- **Plausible, not from evidence:** two rows of six 12 x 8 mm sensor windows
- **Plausible, not from evidence:** 5 mm end caps with six 8 mm lightening holes each

## Model and FT-1

- Bounding box 140.0 × 70.0 × 70.0 mm, volume 175.6 cm³ (1378.3 g in Steel (grade not stated) by handbook density; 468.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.214x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis y, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.214 (up axis y, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.133 (up axis y, height 70.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm ring cut across the housing at a window row (70 mm across) on T3; or a 0.2x scale model on D40

## Printing it on FT-1

The housing is 70 x 140 mm. A full-size 11 mm ring sliced across a window row fits T3 and shows the 3.5 mm shell, the 2.5 mm ribs and
the central tube; a 0.2x model fits D40 whole. The point is the closed, ribbed interior: on a full part the powder must come
out through the windows and cap holes.
