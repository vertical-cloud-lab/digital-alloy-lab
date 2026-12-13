# Aerojet Rocketdyne 'Baby Bantam' 5,000 lbf LOX/kerosene engine, printed in three pieces (2014): reconstruction

A small LOX/kerosene thrust chamber that Aerojet Rocketdyne built from three printed pieces (injector and dome, combustion chamber, throat and nozzle) instead of dozens of parts, cutting design and build time from over a year to a couple of months and cost by about 65 %; it was hot-fired in June 2014 (S1). A 30,000 lbf printed Bantam followed under DARPA in 2017 (S2).

Catalog row `aerojet-baby-bantam-am-engine` in [`../catalog.md`](../catalog.md). Process LPBF (est.; sources say additive manufacturing), material IN718. **Fidelity D**: only the thrust, the propellants and the three-piece split are public (S1); the contour is sized from the thrust with an assumed chamber pressure and area ratio, and the cooling and injector are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aerojet-baby-bantam-am-engine.step`](aerojet-baby-bantam-am-engine.step), [`aerojet-baby-bantam-am-engine.stl`](aerojet-baby-bantam-am-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Aerojet Rocketdyne Successfully Tests Fully 3D Printed Rocket Engine](https://3dprintingindustry.com/news/aerojet-rocketdyne-successfully-tests-3d-printed-rocket-engine-28780/) (3D Printing Industry, 2014-06-24) | copyrighted, cited only | 5,000 lbf LOX/kerosene; three printed pieces; hot-fire series; time and cost savings |
| S2 | [Aerojet Rocketdyne increases thrust level of 3-D printed Bantam rocket engine by 500 percent](https://www.spacefoundation.org/2017/05/15/aerojet-rocketdyne-increases-thrust-level-of-3-d-printed-bantam-rocket-engine-by-500-percent/) (Space Foundation (partner news), 2017-05-15) | copyrighted, cited only | 30,000 lbf-class follow-on (context only) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 5,000 lbf (22.2 kN) and the three-piece split are stated (S1).
2. With an assumed 500 psia chamber pressure and Cf 1.55 the throat is about 73 mm; a 140 mm chamber (contraction
   about 3.7), 200 mm cylindrical length and a 70 mm convergent give L* near 1 m; area ratio 8 gives a 206 mm exit.
3. Each piece is a revolved wall (1.5 mm liner, 2.5 mm coolant annulus, 3 mm jacket) with 190 mm bolted flanges.
   The injector is a 30 mm plate with 36 orifices under a hemispherical dome with an axial LOX inlet and a side fuel boss.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 22.24 kN | S1 (stated, 5,000 lbf) | +-2 % |
| `pc` | 3.45 MPa | est.: 500 psia, typical of a pressure-fed or small pump-fed LOX/kerosene engine | +-30 % |
| `cf` | 1.55 - | est.: thrust coefficient at area ratio 8 near sea level | +-5 % |
| `throat_dia` | 72.8 mm | derived: At = F / (Cf x Pc) | +-20 % |
| `chamber_dia` | 140 mm | est.: contraction ratio about 3.7 | +-20 mm |
| `chamber_len` | 200 mm | est.: cylindrical length for L* about 1.0 m with the convergent | +-50 mm |
| `conv_len` | 70 mm | est. | +-20 mm |
| `exit_dia` | 205.8 mm | derived: area ratio 8 (est.) | +-25 % |
| `nozzle_len` | 200 mm | est.: about 80 % bell of a 15 deg cone | +-40 mm |
| `liner` | 1.5 mm | est.: hot-wall thickness | +-0.5 mm |
| `gap` | 2.5 mm | est.: coolant passage height (drawn as a continuous annulus) | +-1 mm |
| `jacket` | 3 mm | est.: structural jacket | +-1 mm |
| `flange_od` | 190 mm | est.: bolted joints between the three pieces | +-20 mm |
| `flange_t` | 14 mm | est. | +-4 mm |
| `orifice` | 2 mm | est.: injector orifices, 36 drawn | +-0.8 mm |

## What the evidence pins down

- 5,000 lbf thrust and LOX/kerosene (S1)
- three printed pieces: injector and dome, chamber, throat and nozzle (S1)

## Still guessed

- every dimension
- the real cooling-channel layout and injector pattern
- how the pieces are joined
- **Plausible, not from evidence:** chamber pressure 500 psia and area ratio 8 (set every diameter)
- **Plausible, not from evidence:** regenerative cooling drawn as a continuous annular gap
- **Plausible, not from evidence:** injector with 36 orifices, a dome with an axial LOX inlet and a side fuel boss
- **Plausible, not from evidence:** bolted flanges between the three pieces
- **Plausible, not from evidence:** IN718: the sources give no alloy

## Model and FT-1

- Bounding box 224.8 × 219.7 × 610.0 mm, volume 2455.1 cm³ (20107.2 g in IN718 by handbook density; 6555.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0568x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0501 (up axis y, height 219.73 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0568 (up axis y, height 219.73 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.033 (up axis y, height 219.73 mm)
- Fine features: smallest wall 0.0852 mm at 0.0568 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.114 mm at 0.0568 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm ring slice of the chamber wall (liner, coolant gap, jacket) on the T3 plate, or the injector plate at 0.2x on the D40 plate

## Printing it on FT-1

The engine (about 0.2 m across and 0.6 m long, est.) does not fit FT-1. A full-size 11 mm segment of the chamber
wall keeps the 1.5 mm liner and 2.5 mm coolant passage at true size; the injector face at 0.2x fits the D40 plate
but its 2 mm orifices would shrink to 0.4 mm, at FT-1's limit.
