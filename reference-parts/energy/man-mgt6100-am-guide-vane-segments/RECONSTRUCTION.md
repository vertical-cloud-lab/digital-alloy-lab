# MAN MGT6100 printed turbine guide vane segment (serial production since 2017): reconstruction

Stator (guide vane) segment of the MGT6100 turbine: it turns and accelerates the hot gas onto the next rotor row. Among the first printed hot-gas-path parts in serial production in an industrial gas turbine (S1).

Catalog row `man-mgt6100-am-guide-vane-segments` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated; LPBF, est.), material Ni-based (alloy not stated). **Fidelity D**: S1 gives the part, the engine and its serial-production status only; S2 gives the engine's power class. The stage, size, vane count, airfoil and platform shape are a plausible first-stage nozzle doublet of a 6-8 MW turbine; cooling, if any, is not modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`man-mgt6100-am-guide-vane-segments.step`](man-mgt6100-am-guide-vane-segments.step), [`man-mgt6100-am-guide-vane-segments.stl`](man-mgt6100-am-guide-vane-segments.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MAN Diesel & Turbo now 3D-prints gas turbine components](https://www.power-eng.com/gas/turbines/man-diesel-turbo-now-3d-prints-gas-turbine-components/) (Power Engineering, 2017-04-19) | copyrighted, cited only | additively manufactured guide vane segments in MGT6100 gas turbines, approved for serial production after about a decade of R&D, with Fraunhofer ILT among the partners; a Center for Additive Manufacturing planned at Oberhausen; no stage, size, alloy or process |
| S2 | [Gas turbines (MGT6000 product page)](https://powerplants.man-es.com/products/gas-turbines) (MAN Energy Solutions, n.d.) | copyrighted, cited only | MGT6000 single-shaft about 6.6-7.8 MWe; two-shaft about 6.9-8.3 MW mechanical (via search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the part (guide vane segments), the engine (MGT6100) and its serial-production approval; S2 gives the 6-8 MW class. No dimension is public.
2. The model is a doublet of a 36-vane row: two cambered airfoils (circular-arc camber line turning 70 degrees, NACA thickness at 20%, 0.7 mm trailing edge) between cylindrical inner and outer platforms, with two outer hooks and an inner rail.
3. Everything is plausible for the class; the airfoils are drawn solid.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `r_hub` | 210 mm | est.: hub radius of the vane row of a 6-8 MW class turbine (S2 gives only the class) | +-40 |
| `span` | 50 mm | est.: vane height | +-15 |
| `n_vanes_row` | 36 count | est. | +-10 |
| `vanes_per_seg` | 2 count | est.: a doublet (S1 says 'segments') | +-1 |
| `chord` | 56 mm | est.: true chord | +-12 |
| `tmax` | 0.2 ratio | est.: max thickness / chord | +-0.05 |
| `turning` | 70 deg | est.: camber (flow turning) of a first-stage nozzle | +-10 |
| `plat_t` | 4 mm | est.: platform thickness | +-1.5 |
| `plat_len` | 62 mm | est.: axial length of the platforms | +-12 |
| `hook_h` | 8 mm | est.: outer hooks and inner rail height | +-3 |
| `hook_w` | 5 mm | est. | +-2 |

## What the evidence pins down

- printed guide vane segments for the MGT6100, approved for serial production in April 2017 (S1)
- the engine's class: about 6.6-8.3 MW (S2)

## Still guessed

- which stage
- every dimension
- the alloy and process
- whether the vanes are cooled
- **Plausible, not from evidence:** two-vane segment of a 36-vane row, 210 mm hub radius, 50 mm span
- **Plausible, not from evidence:** 56 mm chord airfoils with 70 degrees of turning and 20% thickness
- **Plausible, not from evidence:** 4 mm platforms, 62 mm long, with two outer hooks and one inner rail
- **Plausible, not from evidence:** solid airfoils (no cooling drawn)

## Model and FT-1

- Bounding box 62.0 × 94.5 × 76.8 mm, volume 72.3 cm³ (593.2 g in Ni-based (alloy not stated) by handbook density; 193.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.242x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.177 (up axis x, height 62.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.242 (up axis x, height 62.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.187 (up axis x, height 62.0 mm)
- Fine features: smallest wall 0.169 mm at 0.242 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: the full segment at about 0.24x on D40, or a full-size 11 mm slice across the airfoils at midspan (the two airfoil sections with the 0.7 mm trailing edges) on T3

## Printing it on FT-1

The segment is about 62 x 94 x 77 mm, so it doesn't fit FT-1 whole at full size (about 0.24x on D40). A midspan slice 11 mm thick, laid flat on T3,
carries both airfoil sections and their 0.7 mm trailing edges, which is the feature that stresses the process (thin, sharp
edges at the near-limit wall size).
