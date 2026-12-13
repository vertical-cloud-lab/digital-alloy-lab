# NASA MSFC META4 4K lbf LOX/methane regeneratively cooled chamber (LPBF GRCop-84, two sections, bolted joint): reconstruction

Regeneratively cooled LOX/liquid-methane thrust chamber for lander-class in-space engines, MSFC Test Stand 115: liquid methane enters an aft manifold, cools the throat section, crosses over through a split-ring manifold at the mid-section joint into the barrel channels and feeds the injector as gas. META4 #1 (welded joint, PG055) 4 starts, 26 s; META4 #2 (bolted joint, PH135) 17 starts, 141 s with throttling (S1).

Catalog row `nasa-meta4-lox-methane-chamber` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-84. **Fidelity D**: only the injector-end bore (about 6 in) and the thrust class are stated; the throat follows from an assumed 350 psia (MET1's stated value), L* and nozzle are typical values, and the channel layout, manifolds and flanges are plausible, arranged as S1/S2 describe (two sections, bolted mid joint, split-ring crossover, aft inlet manifold, forward flange).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-meta4-lox-methane-chamber.step`](nasa-meta4-lox-methane-chamber.step), [`nasa-meta4-lox-methane-chamber.stl`](nasa-meta4-lox-methane-chamber.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA MSFC, 2018) | US-gov public domain | Table 2 hot-fire record (PG055, PH135, PI051); META4, META4X4 and MET1 design text; Figs. 14-17 |
| S2 | [Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid Rocket Engine Applications (AIAA-2017-4670)](https://ntrs.nasa.gov/citations/20170008950) (NASA MSFC / GRC, 2017) | US-gov public domain | META4 text: injector-end inner diameter close to 6 in, META4x4 4 in; two printed sections; aft inlet manifold with welded closeout; forward open manifold and welded copper flange; Fig. 20 |
| S3 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices (AIAA-2018-4625), Table 1](https://ntrs.nasa.gov/citations/20180006344) (NASA MSFC, 2018) | US-gov public domain | Table 1: MET1 (PH127) Dc 3 in at 350 psia, the scaled-down sibling used here to estimate META4's chamber pressure |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated: injector-end bore close to 6 in and the 4K lbf class (S2, S1).
2. Chamber pressure is not given; 350 psia is assumed from MET1, the scaled-down sibling (S3 Table 1). The throat
   follows from At = F / (Cf Pc) with Cf 1.45.
3. Barrel length is set for L* = 40 in (typical LOX/CH4); 30 deg convergence with Rao throat radii; an 80 % bell
   to area ratio 3.
4. Layout per S1/S2: two printed sections joined by a bolted, sealed joint with a crossover manifold; aft inlet
   manifold; forward manifold and a welded copper injector flange. All sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 4000 lbf | S1/S2: 4K lbf class (stated) | nominal |
| `Dc` | 152.4 mm | S2: 'inner diameter of the META4 chamber at the injector end is close to 6 in' (stated) | +-0.25 in |
| `pc` | 350 psia | est.: the scaled-down MET1 runs at 350 psia (S3 Table 1, stated); META4 assumed the same | +-30 % |
| `cf` | 1.45 - | est.: sea-level test, short bell | +-0.08 |
| `Dt` | 80.46 mm | derived: At = F / (Cf Pc) | +-17 % (from Pc) |
| `Lstar` | 1016 mm | est.: typical LOX/CH4 L* | 35-50 in |
| `eps` | 3 - | est.: short sea-level nozzle on the printed chamber (photos S1 Figs. 14-16) | +-1 |
| `bell_theta_n` | 28 deg | est. |  |
| `bell_theta_e` | 12 deg | est. |  |
| `bell_len_frac` | 0.8 - | est.: 80 % bell |  |
| `conv_half_angle` | 30 deg | est.: typical; the NASA photos show a short, steep convergence | +-5 deg |
| `R1_over_Rt` | 1 - | est.: barrel-to-cone blend radius over throat radius | 0.5-1.5 |
| `R2_over_Rt` | 1.5 - | est.: Rao convention |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `hot_wall` | 1 mm | est. | +-0.3 |
| `chan_h` | 3 mm | est. | unknown |
| `outer_wall` | 3 mm | est. | +-1 |
| `chan_w_barrel` | 2.2 mm | est.: narrows by the radius ratio to about 1.3 mm at the throat | unknown |
| `chan_count` | 96 count | plausible, not published | unknown |
| `manifold_w` | 16 mm | est. | +-5 |
| `manifold_h` | 12 mm | est. | +-4 |
| `fwd_flange_od` | 228.6 mm | est.: welded copper flange with the injector bolt pattern (S2) | +-1 in |
| `fwd_flange_t` | 22.86 mm | est. | +-0.3 in |
| `aft_flange_od` | 199.4 mm | est.: aft inlet-manifold closeout ring, exit OD + 30 mm | +-10 |
| `aft_flange_t` | 12 mm | est. | +-4 |
| `joint_flange_od` | 215.9 mm | est.: bolted/sealed mid-section joint of META4 #2 (S1) | +-1 in |
| `joint_flange_t` | 15.24 mm | est. | +-0.2 in |
| `bolts` | 16 count | est. | +-4 |
| `bolt_hole` | 10.414 mm | est.: 3/8 in bolts |  |
| `L_cyl` | 230.3 mm | derived from the L* above on this contour | follows L* |
| `joint_z` | 142.8 mm | est.: joint between the barrel section and the throat section, where the split-ring manifold crosses the coolant over (S1) | +-20 % |

## What the evidence pins down

- bore 6 in; with 350 psia and Cf 1.45 the throat is 3.17 in (contraction ratio 3.59)
- barrel 230 mm for L* 40 in; overall 408 mm, which is why it was printed in two sections on the Concept Laser M1/M2 (S2)
- coolant (liquid methane) enters an aft manifold, crosses over at the mid-section joint and leaves at the forward end into the injector (S1, S2)

## Still guessed

- chamber pressure, so the throat (+-17 %)
- all lengths (L*)
- channel count and sizes
- **Plausible, not from evidence:** 96 channels (2.2 mm wide at the barrel, about 1.3 mm at the throat, 3 mm tall, 1 mm hot wall)
- **Plausible, not from evidence:** manifold sections and bosses; flange sizes and bolt counts
- **Plausible, not from evidence:** nozzle area ratio 3 and bell shape
- **Plausible, not from evidence:** S2's 'unique coolant channel features' (flow restrictions that kept the two-phase methane stable) are not drawn

## Model and FT-1

- Bounding box 228.8 × 228.9 × 407.9 mm, volume 2127.6 cm³ (18744.2 g in GRCop-84 by handbook density; 5680.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0657x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0482 (up axis x, height 228.38 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0657 (up axis x, height 228.38 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0452 (up axis y, height 228.49 mm)
- Fine features: smallest wall 0.0657 mm at 0.0657 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0782 mm at 0.0657 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall slice of the throat section wall (about 100 mm of arc) on the T3 plate

## Printing it on FT-1

At about 230 mm across and 0.5 m long, META4 is beyond FT-1 whole. A full-size 10 mm slice of the throat wall
(1.3 mm channels under a 1 mm hot wall) fits the T3 plate. GRCop-84 stand-in: 316L or AlSi10Mg.
