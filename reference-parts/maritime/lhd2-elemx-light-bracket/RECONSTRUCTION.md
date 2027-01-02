# Light bracket, USS Essex (LHD 2): 4008 aluminum on an ElemX (typical right-angle fixture bracket, size est.): reconstruction

Mounting bracket for a light fixture (est.).

Catalog row `lhd2-elemx-light-bracket` in [`../catalog.md`](../catalog.md). Process ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1, S2), material AlSi10Mg. **Fidelity D**: S1 names the part only (a 'light bracket'); no photo, size or fixture is given.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `lhd2-elemx-light-bracket.step` and `lhd2-elemx-light-bracket.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Navy ship gets large metal printer (Stars and Stripes)](https://www.stripes.com/theaters/asia_pacific/2022-07-22/navy-3d-printer-elemx-rimpac-6729038.html) (Stars and Stripes, 2022-07-22) | copyrighted, cited only | USS Essex printed 4008 aluminum parts aboard on an ADDiTEC ElemX; lists the parts; no part photo |
| S2 | [Navy ship gets large metal printer (Popular Science)](https://www.popsci.com/technology/navy-ship-gets-large-metal-printer/) (Popular Science, 2022-07-22) | copyrighted, cited only | the Navy spokesperson names the printed parts; no part photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the name is published. A right-angle bracket stands in: a foot with two holes, an upright with a four-hole fixture pattern and two gussets.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `foot_l` | 80 mm | est. | +-20 mm |
| `foot_w` | 50 mm | est. | +-12 mm |
| `arm_h` | 60 mm | est. | +-15 mm |
| `t` | 5 mm | est. | +-1.5 mm |
| `hole` | 6.6 mm | est.: M6 clearance | +-0.5 mm |
| `pattern` | 36 mm | est.: 36 mm square fixture pattern | +-8 mm |
| `gusset` | 30 mm | est. | +-8 mm |

## What the evidence pins down

- a light bracket was printed in aluminum aboard USS Essex (S1)

## Still guessed

- every dimension and form
- **Plausible, not from evidence:** a right-angle bracket with two gussets, a 36 mm fixture bolt pattern and two foot holes
- **Plausible, not from evidence:** 5 mm thickness
- **Plausible, not from evidence:** AlSi10Mg as the closest density key for 4008 aluminum

## Model and FT-1

- Bounding box 80.0 × 50.0 × 60.0 mm, volume 43.0 cm³ (114.9 g in AlSi10Mg by handbook density; 114.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.3x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis y, height 50.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.3 (up axis y, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.225 (up axis z, height 60.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole bracket (80 x 50 x 60 mm) is too tall for FT-1; a full-size 11 mm slab of the foot and upright's lower part, 80 x 50 mm, fits T3

## Printing it on FT-1

80 x 50 x 60 mm: too tall (T3: 11 mm). print at 0.3x on D40 or a full-size 11 mm slab of the foot, gussets and base of the upright.

## Notes

A placeholder; no photo found.
