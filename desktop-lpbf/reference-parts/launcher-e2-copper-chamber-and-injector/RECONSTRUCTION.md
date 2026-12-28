# Launcher E-2 one-piece CuCrZr thrust chamber (1 m, AMCM M4K) with its coaxial swirl injector: reconstruction

Thrust chamber of Launcher's E-2, a 22,000 lbf LOX/kerosene oxidizer-rich staged-combustion booster engine for the Launcher Light rocket. The chamber is one CuCrZr piece, 1 m tall, cooled by liquid oxygen through printed channels and manifolds; the coaxial swirl injector (printed separately on a Velo3D Sapphire) bolts to its top. Tested at NASA Stennis: October 2020 (third test ended early by restricted cooling channels) and full thrust (10 t, 100 bar) in April 2022 (S1, S2).

Catalog row `launcher-e2-copper-chamber-and-injector` in [`../catalog.md`](../catalog.md). Process LPBF, material CuCrZr. **Fidelity D**: the stated numbers (1 m height, 10 t thrust at 100 bar, MR 2.62, 1/25 in copper wall, LOX cooling, integral channels and manifolds) fix the topology and the throat (from At = F / (Cf Pc), about +-5 %), but no dimensioned figure or scaled photo was reachable (the article's photos refuse the runner), so the contour, channels, manifolds and the injector are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`launcher-e2-copper-chamber-and-injector.step`](launcher-e2-copper-chamber-and-injector.step), [`launcher-e2-copper-chamber-and-injector.stl`](launcher-e2-copper-chamber-and-injector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal Additive Manufacturing and the new Space Race: The inside track with Launcher and AMCM](https://www.metal-am.com/articles/metal-additive-manufacturing-and-the-new-space-race-the-inside-track-with-launcher-and-amcm/) (Metal AM magazine (Vol. 6 No. 4), 2020-12-15) | copyrighted, cited only (read through the lab network 2026-12-13) | one-meter-tall single-piece CuCrZr chamber; AMCM M4K (450 x 450 x 1000 mm); 22,000 lbf LOX/kerosene ORSC; 326 s vacuum Isp target; LOX cooling; 1/25 in copper wall; integral channels and manifolds; October 2020 Stennis tests |
| S2 | [Launcher's 3D printed E-2 liquid rocket engine achieves full thrust](https://www.voxelmatters.com/launchers-3d-printed-e-2-liquid-rocket-engine-achieves-full-thrust/) (VoxelMatters, 2022-04) | copyrighted, cited only | 10 t (22,046 lbf) thrust at 100 bar, mixture ratio 2.62, C* efficiency 90 %, 40 s total, co-axial injector on a Velo3D Sapphire, chamber on an AMCM M4K |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated: thrust 10 t = 98.07 kN at 100 bar, LOX/kerosene MR 2.62 (S2); chamber height 1 m, CuCrZr, LOX-cooled,
   1/25 in copper wall, integral channels and manifolds, built on the AMCM M4K (450 x 450 x 1000 mm) (S1).
2. Throat: At = F / (Cf Pc) with the ideal sea-level Cf for gamma 1.20 and eps 18 times 0.98 gives
   Cf = 1.595, At = 6150 mm^2, Dt = 88.5 mm. The expansion ratio (est.) is the largest that keeps
   the exit and its manifold inside the M4K's 450 mm plate; it gives a 317 s ideal vacuum Isp against the 326 s
   target of S1 (the booster version may carry a larger nozzle).
3. Contour (est.): contraction ratio 3 (Dc = 153 mm), 30 deg cone, throat arcs 1.5 Rt and 0.382 Rt,
   80 % Rao bell (428 mm, exit 375 mm). The cylinder takes the rest of the stated 1 m: 486 mm,
   which gives L* = 1.62 m, long for kerosene (usually 1.0-1.3 m); see the pins-down note.
4. Wall (est. except the hot wall): 1.0 mm hot wall (S1), 2.5 mm channels, 2.0 mm closeout; 120
   channels at a constant share of the pitch (1.3 mm wide at the throat), between a LOX inlet manifold near the
   exit and an outlet manifold below the injector flange.
5. Injector (est.): a separate solid 2 mm above the flange: face plate with 61 coax elements, fuel manifold in the
   plate, LOX dome and inlets.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 98.07 kN | S2: 10 metric tons (22,046 lbf), full thrust at NASA Stennis, April 2022 (stated) | +-2 % |
| `pc` | 100 bar | S2: 100 bar (1,450 psi) combustion pressure (stated) | +-2 % |
| `mixture_ratio` | 2.62 - | S2 (stated) |  |
| `chamber_height` | 1000 mm | S1: 'a one metre tall single-piece copper alloy ... combustion chamber' (stated); the M4K builds 1000 mm tall | +-50 mm |
| `hot_wall` | 1.016 mm | S1: Nikishchenko's '1/25 inch thick copper wall' between the gas and the coolant (stated, read as the E-2's hot wall) | +-0.3 mm |
| `gamma` | 1.2 - | est.: frozen ratio of specific heats for LOX/kerosene at MR 2.6 | +-0.03 |
| `eps` | 18 - | est.: sea-level-capable booster bell; the exit and its manifold must fit the M4K's 450 mm plate (S1); ideal vacuum Isp then 317 s against the 326 s target of S1 | +-5 |
| `cf_eff` | 0.98 - | est.: nozzle efficiency | +-0.01 |
| `contraction` | 3 - | est.: typical for 100 bar kerosene chambers | +-0.5 |
| `conv_angle` | 30 deg | est.: convergent half-angle | +-5 deg |
| `theta_n` | 30 deg | est.: Rao 80 % bell initial angle for eps 18 | +-3 deg |
| `theta_e` | 9.5 deg | est.: Rao 80 % bell exit angle for eps 18 | +-2 deg |
| `chan_h` | 2.5 mm | est.: plausible channel height (LOX coolant), not published | unknown |
| `closeout` | 2 mm | est.: plausible closeout wall, not published | unknown |
| `chan_n` | 120 count | est.: plausible channel count, not published | unknown |
| `chan_frac` | 0.55 - | est.: channel share of the pitch (channel 1.3 mm, rib 1.1 mm at the throat) | unknown |
| `flange_w` | 40 mm | est.: injector flange radial width | +-10 mm |
| `flange_t` | 16 mm | est.: injector flange thickness | +-5 mm |
| `bolts` | 24 count | est.: injector flange bolt count (M10) | +-8 |
| `manifold_r` | 15 mm | est.: coolant manifold tube radius | +-5 mm |
| `inj_elements` | 61 count | est.: coax swirl elements on a hexagonal-ring layout (1+6+12+18+24); not published | unknown |
| `inj_element_d` | 7 mm | est.: element exit diameter | unknown |
| `inj_plate_t` | 22 mm | est.: injector face-plate and fuel-manifold thickness | +-8 mm |
| `inj_dome_h` | 70 mm | est.: LOX dome height | +-20 mm |

## What the evidence pins down

- overall chamber height 1 m (S1) and the M4K's 450 x 450 mm plate, which bounds the exit and its manifold (the model's widest point is about 0.45 m)
- throat diameter 88.5 mm from At = F / (Cf Pc) with F = 98.07 kN, Pc = 100 bar and Cf = 1.595 (sea level, eps 18, gamma 1.20, 0.98 nozzle efficiency)
- the 1 m height then leaves a 486 mm cylinder and L* = 1.62 m, longer than the usual 1.0-1.3 m for LOX/kerosene: the real chamber likely has a lower contraction ratio (about 2.5) or a longer nozzle than drawn
- hot wall 1/25 in (1.0 mm), copper alloy C18150 (CuCrZr), LOX as coolant (S1, S2)

## Still guessed

- expansion ratio, contraction ratio and contour
- channel count, size and layout; manifold positions
- flange and injector geometry, element count
- the restricted-flow channels of the October 2020 test (S1) are not represented
- **Plausible, not from evidence:** 120 coolant channels, 2.5 mm tall, under the 1/25 in hot wall, running between two torus manifolds (S1 says only 'shaped internal channels and manifolds')
- **Plausible, not from evidence:** the manifold stations (LOX in about 30 mm above the exit, out 34 mm below the face) and two ports each
- **Plausible, not from evidence:** the contour: contraction ratio 3, 30 deg convergence, 80 % Rao bell to eps 18
- **Plausible, not from evidence:** the injector flange (24 x M10) and the injector: a face plate with 61 elements, a fuel manifold inside the plate, a LOX dome with a top inlet and a side fuel inlet

## Model and FT-1

- Bounding box 426.7 × 486.8 × 1146.0 mm, volume 4518.7 cm³ (40171.5 g in CuCrZr by handbook density; 12065.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0304x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0258 (up axis x, height 426.66 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0304 (up axis x, height 426.66 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0177 (up axis x, height 426.66 mm)
- Fine features: smallest wall 0.0309 mm at 0.0304 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0407 mm at 0.0304 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall, 100 mm-long arc of the throat wall (hot wall 1.0 mm, 1.3 mm channels) on the T3 plate

## Printing it on FT-1

At about 0.45 m across and 1.1 m tall with the injector, the chamber is far beyond FT-1 (best whole-part scale about
0.01). Useful prints: a full-size 100 mm arc of the throat wall, 10 mm tall, on the T3 plate, flow-tested for powder
clearance (S1: the first chamber test ended on restricted channel flow); or the injector face plate at 0.15 scale.
CuCrZr is a real target alloy for FT-1's copper work; AlSi10Mg or 316L stand in for geometry checks.
