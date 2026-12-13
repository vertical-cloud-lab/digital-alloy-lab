# NASA MSFC LLAMA 7K lbf LOX/methane channel-cooled nozzle (laser-powder DED NASA HR-1): reconstruction

Regeneratively cooled (methane) nozzle of NASA's LLAMA lander-class test assembly on MSFC Test Stand 115: bolted aft of an L-PBF GRCop-42 chamber with an L-PBF pentad injector and compact augmented spark igniter, with its own methane inlet and an outlet dumped to the burn stack; test series PK058/PK129 above 650 psig, MR 2.65-3.19, in 15 s cycles (S5).

Catalog row `nasa-llama-iron-nickel-lander-nozzle` in [`../catalog.md`](../catalog.md). Process DED-powder, material NASA HR-1. **Fidelity D**: thrust and chamber pressure are stated (S5) and give the throat; the attach and exit area ratios, length, channel count and manifold sizes are plausible; the layout (straight axial channels, constant land and hot wall, welded manifolds at both ends, bolted to the chamber) follows S5.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-llama-iron-nickel-lander-nozzle.step`](nasa-llama-iron-nickel-lander-nozzle.step), [`nasa-llama-iron-nickel-lander-nozzle.stl`](nasa-llama-iron-nickel-lander-nozzle.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S5 | [Process Development and Hot-fire Testing of Additively Manufactured NASA HR-1 for Liquid Rocket Engine Applications (AIAA 2021, NTRS copy)](https://ntrs.nasa.gov/citations/20210018424) (NASA MSFC, 2021) | US-gov public domain | LLAMA section: 7K lbf, 750 psig target, MR 3.0, straight axial variable-width channels with constant land and hot wall, deposited bell-end up in about 11 days, 304L forged manifolds (EB-welded forward, TIG-welded aft), CM/CMP hot wall; LP-DED minimum wall 0.040 in; Figs. 15-18 |
| S2 | [Extreme environment hot-fire of LLAMA GRCop-42 liner (AIAA 2021-3233)](https://doi.org/10.2514/6.2021-3233) (AIAA (NASA MSFC authors), 2021) | copyrighted, cited only | LLAMA TCA context |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Throat from S5's 7K lbf and 750 psig with Cf 1.55 (estimate): 2.74 in.
2. Attach at area ratio 4 and exit at 9 (estimates) with a 200 mm quadratic-Bezier bell.
3. Hot wall 1 mm (S5's LP-DED minimum wall); straight axial channels, manifolds at both ends, bolted forward flange.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 7000 lbf | S5: 7K-lbf lander-class (stated) | nominal |
| `pc` | 764.7 psia | S5: target chamber pressure 750 psig (stated) = 764.7 psia |  |
| `cf` | 1.55 - | est.: sea-level test with this nozzle | +-0.08 |
| `Dt` | 69.65 mm | derived: At = F / (Cf Pc) | +-3 % |
| `eps_attach` | 4 - | est.: bolted joint to the GRCop-42 chamber aft of the throat (S5 Fig. 18) | +-1.5 |
| `eps_exit` | 9 - | est.: sea-level test at 750 psig | +-3 |
| `inlet_angle` | 24 deg | est. | +-5 deg |
| `exit_angle` | 10 deg | est. | +-4 deg |
| `length` | 200 mm | est.: plausible bell length | +-50 |
| `hot_wall` | 1 mm | S5: LP-DED minimum wall 0.040 in (1 mm), constant hot wall (stated as typical) | +-0.3 |
| `chan_h` | 2.5 mm | est. | unknown |
| `outer_wall` | 1.5 mm | est. | +-0.5 |
| `chan_w_inlet` | 1.5 mm | est.: S5 says variable width with constant land | unknown |
| `chan_count` | 120 count | plausible, not published | unknown |
| `manifold_w` | 16 mm | est. | +-5 |
| `manifold_h` | 12 mm | est. | +-4 |
| `flange_od` | 203.2 mm | est.: bolted to the chamber (S5) | +-1 in |
| `flange_t` | 16 mm | est. | +-5 |
| `bolts` | 16 count | est. | +-4 |
| `bolt_hole` | 10.414 mm | est.: 3/8 in bolts |  |

## What the evidence pins down

- throat 2.74 in from 7,000 lbf at 750 psig with Cf 1.55
- straight axial channels, variable width, constant land and hot wall; smooth hot wall finished by CM/CMP (S5)
- deposited bell-end up in about 11 days on a trunnion table, no supports (S5)

## Still guessed

- all nozzle dimensions beyond the throat
- **Plausible, not from evidence:** attach area ratio 4 and exit area ratio 9; a 200 mm bell
- **Plausible, not from evidence:** 120 straight axial channels (1.5 mm wide at the inlet, growing with radius; 2.5 mm deep)
- **Plausible, not from evidence:** manifolds drawn integral (304L forgings EB- and TIG-welded on the real part)
- **Plausible, not from evidence:** flange and bolt pattern

## Model and FT-1

- Bounding box 238.7 × 238.8 × 200.9 mm, volume 724.9 cm³ (5726.5 g in NASA HR-1 by handbook density; 1935.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.075x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.055 (up axis z, height 200.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.075 (up axis z, height 200.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.075 (up axis z, height 200.0 mm)
- Fine features: smallest wall 0.075 mm at 0.075 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.112 mm at 0.075 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall ring sector of the inlet (about 100 mm of arc) on the T3 plate

## Printing it on FT-1

About 250 mm across: beyond FT-1 whole. A full-size 11 mm-tall arc of the inlet wall with its channels fits the T3
plate (a geometry check; the real part is LP-DED). NASA HR-1 is not an FT-1 alloy; use 316L.
