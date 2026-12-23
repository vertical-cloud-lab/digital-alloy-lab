# JPL ADAMSS single-piece 11.1 L ammonia tank (LPBF AlSi10Mg, FY21): reconstruction

Propellant tank and primary structure in one for JPL's Cupid's Arrow SmallSat reference mission: 11.1 L of ammonia at 380 psi in a toroidal tank whose conical central bore carries the spacecraft loads, printed as one AlSi10Mg piece (FY21), cutting the FY20 two-piece design's 9.3 kg to 6.5 kg with fittings and passing proof (570 psi), cyclic, 30 g pressurized vibration, sine-burst and burst (above 1500 psi) tests (S1).

Catalog row `jpl-adamss-single-piece-ammonia-tank` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity C**: the shape is the section in JPL's poster (S1 Fig. 1), whose wall thicknesses and port size are stated (B); the absolute size is derived from the stated 11.1 L cavity and checked against the 11 mm port, so about +-5 %. The FY21 topology-optimized ribs (S1 Figs. 3, 5) are not drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`jpl-adamss-single-piece-ammonia-tank.step`](jpl-adamss-single-piece-ammonia-tank.step), [`jpl-adamss-single-piece-ammonia-tank.stl`](jpl-adamss-single-piece-ammonia-tank.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Design and Manufacturing of SmallSat Structures (ADAMSS), FY21 R&TD poster R19039](https://www.jpl.nasa.gov/site/research/media/posters/2021/R19039p.pdf) (NASA JPL, 2021) | Caltech/JPL, 'Copyright 2021. All rights reserved.' (cited only) | text: 11.1 L ammonia tank at 380 psi, single piece in AlSi10Mg by LPBF, 9.3 kg (FY20 two-piece) to 6.5 kg with fittings, proof 570 psi, cyclic 380 psi, 30 g x/y vibration pressurized, burst above 1500 psi; Fig. 1: section of the 1-piece design with stated walls (6.5 mm sidewall, 3 mm minimum top knuckle, 13 mm maximum bottom knuckle) and 2x 11 mm port holes for 1/4-18 NPT; Figs. 2-3, 5: topology-optimized ribs; Fig. 6: test photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The lobe contour is read off S1 Fig. 1 (the single-piece design's section, 687 px poster image) as 24 points,
   with the axis midway between the two lobes.
2. Walls from the Fig. 1 callouts: 6.5 mm sidewall, 3 mm at the top knuckle; the bottom knuckle's thickening
   (stated 13 mm maximum) falls out of offsetting the sharp tip.
3. The drawing scale is solved so the offset cavity holds the stated 11.1 L (Pappus' theorem on the inner
   contour): 1.40 mm per poster pixel. The 11 mm ports, about 7 px in Fig. 1, agree within the reading error.
4. Two 11 mm port holes with small bosses are put on the top knuckle, 180 deg apart.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cavity_volume` | 11.1 L | S1 text (stated 11.1 liter) — sets the drawing scale: the Fig. 1 contour is scaled until its 6.5 mm-offset cavity holds 11.1 L | +-0.05 L |
| `sidewall` | 6.5 mm | S1 Fig. 1 callout (stated 6.5 mm sidewall thickness) | +-0.1 mm |
| `top_knuckle` | 3 mm | S1 Fig. 1 callout (stated 3 mm minimum top knuckle wall) | +-0.1 mm |
| `bottom_knuckle_max` | 13 mm | S1 Fig. 1 callout (stated 13 mm maximum bottom knuckle wall); here it follows from offsetting the sharp tip | +-3 mm |
| `port_hole` | 11 mm | S1 Fig. 1 callout (stated 2x 11 mm port holes, tapped 1/4-18 NPT afterwards) | +-0.1 mm |
| `port_count` | 2 count | S1 Fig. 1 (stated 2x) | exact |
| `port_boss` | 22 mm | S1 Fig. 1, small bosses round the ports (est. size) | +-5 mm |
| `drawing_scale` | 1.399 mm/px | derived: scale at which the S1 Fig. 1 contour, offset by the stated walls, holds 11.1 L — cross-check: the 11 mm port reads about 7 px in Fig. 1, i.e. 1.4-1.6 mm/px | +-5 % |

## What the evidence pins down

- topology: a toroidal tank with a teardrop section, big end up, whose inner wall forms a conical central bore through which loads are driven (S1 text and Fig. 1)
- walls: 6.5 mm sidewall, 3 mm top knuckle, about 13 mm at the bottom knuckle; 2 x 11 mm ports (S1 Fig. 1)
- size: about 456 mm across and 199 mm tall, so the cavity holds the stated 11.1 L

## Still guessed

- the internal and external ribs of the final FY21 design (S1 Figs. 3, 5): not drawn
- the exact contour (read from a 687 px poster figure, +-1 px = +-1.4 mm)
- **Plausible, not from evidence:** the port bosses' size and the ports' positions round the top (Fig. 1 shows two, on opposite sides)
- **Plausible, not from evidence:** a Catmull-Rom curve through 24 points read off Fig. 1 for the lobe contour (cavity about 11.1-11.3 L)

## Model and FT-1

- Bounding box 456.5 × 456.7 × 201.3 mm, volume 2899.3 cm³ (7741.1 g in AlSi10Mg by handbook density; 7741.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0746x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0547 (up axis z, height 201.04 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0746 (up axis z, height 201.04 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0456 (up axis z, height 201.04 mm)
- Fine features: smallest wall 0.224 mm at 0.0746 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm-tall, 100 mm-long chord slice of the 6.5 mm sidewall with the 3 mm top knuckle and an 11 mm port boss, on the T3 plate

## Printing it on FT-1

At about 456 x 456 x 199 mm the tank is far beyond FT-1 (best whole-part scale 0.075). Print a
full-size coupon instead: an 11 mm-tall slice of the top knuckle with one 11 mm port boss and the 6.5 mm wall, on
the T3 plate, in AlSi10Mg, which is the tank's own alloy. That checks the thin 3 mm knuckle over the cavity (a
downward-facing curved overhang) and the port boss.
