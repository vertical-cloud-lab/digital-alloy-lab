# Five WAAM 316L spent-fuel canister test vessels (machined, capped and helium leak tested): reconstruction

Test whether a wire-arc printed 316L shell, machined to wall thicknesses from 3.2 to 15.9 mm, is leak-tight like a welded canister shell; WAAM avoids the long vertical and circumferential welds whose residual stresses drive chloride-induced stress corrosion cracking in welded canisters [S1]

Catalog row `ornl-waam-316l-snf-canister-leak-test-vessels` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), material 316L. **Fidelity B**: Every dimension of the vessels is stated in the text of S1: 305 mm tall after machining, 102 mm OD, walls of 3.2, 6.4, 9.5, 12.7 and 15.9 mm, a 12.7 mm welded top cap and a 9.5 mm pressurizing pipe. Only the bottom closure and the pipe stub length are assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-waam-316l-snf-canister-leak-test-vessels.step`](ornl-waam-316l-snf-canister-leak-test-vessels.step), [`ornl-waam-316l-snf-canister-leak-test-vessels.stl`](ornl-waam-316l-snf-canister-leak-test-vessels.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [316L Stainless Steel Wire Arc Additive Manufacturing and Characterization for Potential SNF Canister Production](https://www.osti.gov/biblio/1906628) (Oak Ridge National Laboratory (DOE-sponsored conference paper, OSTI 1906628), 2022-11) | DOE-funded manuscript hosted by OSTI; cited only | text: vessel, cap, pipe and wall dimensions, leak-test pressures and criterion; Fig. 1 wall specimen layout |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The five vessels are drawn side by side along x, in order of wall thickness, as machined: plain cylinders 102 mm OD and 305 mm tall with a closed bottom (assumed), each with a 12.7 mm top cap welded on and a 9.5 mm pressurizing pipe through it (S1). The cap weld is not drawn. The as-printed vessels were slightly taller and thicker before machining.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `vessel_height` | 305 mm | S1 (machined to 305 mm, 12 in, stated) — vessel height | +-0.5 |
| `vessel_outer_diameter` | 102 mm | S1 (4 in, stated) — vessel outer diameter | +-0.5 |
| `wall_thicknesses` | 3.2 mm | S1 (3.2, 6.4, 9.5, 12.7, 15.9 mm, stated) — wall thicknesses | +-0.1 |
| `top_cap_thickness` | 12.7 mm | S1 (0.5 in, stated) — top cap thickness | +-0.2 |
| `pressurizing_pipe_diameter` | 9.5 mm | S1 (0.375 in, stated) — pressurizing pipe diameter | +-0.2 |
| `walls_2` | 6.4 mm | S1 (0.25 in, stated) — second vessel wall | +-0.1 |
| `walls_3` | 9.5 mm | S1 (0.375 in, stated) — third vessel wall | +-0.1 |
| `walls_4` | 12.7 mm | S1 (0.5 in, stated) — fourth vessel wall | +-0.1 |
| `walls_5` | 15.9 mm | S1 (0.625 in, stated) — fifth vessel wall | +-0.1 |
| `bottom_t` | 12.7 mm | est.: closed bottom, taken equal to the 12.7 mm top cap (the paper does not describe the bottom closure) — bottom closure thickness | +-6 |
| `pipe_len` | 40 mm | est.: pressurizing pipe stub above the cap (length not stated) — pipe stub height | +-20 |
| `pipe_wall` | 1.2 mm | est.: 3/8 in stainless tubing, typical wall — pipe wall | +-0.5 |
| `gap` | 25 mm | modeling choice: spacing between the five vessels set side by side — spacing between vessels | n/a |

## What the evidence pins down

- height, OD and the five machined wall thicknesses (S1 text)
- cap thickness and pipe diameter (S1 text)

## Still guessed

- bottom closure
- pipe stub length and wall
- the as-printed (unmachined) surfaces, which were slightly taller and thicker
- **Plausible, not from evidence:** closed bottom, 12.7 mm thick (the paper does not say how the bottom was closed)
- **Plausible, not from evidence:** pipe stub 40 mm above the cap with a 1.2 mm wall

## Model and FT-1

- Bounding box 609.9 × 102.0 × 357.7 mm, volume 4999.5 cm³ (39746.0 g in 316L by handbook density; 13348.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.108x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.108 (up axis y, height 101.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0521 (up axis y, height 101.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0341 (up axis z, height 357.7 mm)
- Fine features: smallest wall 0.129 mm at 0.108 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.766 mm at 0.108 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size ring cut from the 3.2 mm wall vessel, 102 mm OD, 11 mm tall: does not fit T3 (51 mm wide); a 90 degree arc segment of it does

## Printing it on FT-1

Too large for FT-1, and WAAM rather than powder bed. A quarter-ring segment of the 3.2 mm wall at full size fits T3 and compares a laser powder-bed wall with the machined WAAM wall.
