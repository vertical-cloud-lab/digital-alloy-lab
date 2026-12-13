# Rocket Lab Rutherford (Electron stage 1): printed regeneratively cooled thrust chamber, nozzle and injector head: reconstruction

Rocket Lab's Rutherford is the 25 kN LOX/RP-1 engine of Electron (nine on the first stage, one vacuum version on the second). Its propellant pumps are driven by battery-powered brushless motors instead of a turbine. The regeneratively cooled chamber, injector, both pumps and the main propellant valves are printed (S1, S5); over 360 engines had flown by April 2024 (catalog row).

Catalog row `rocket-lab-rutherford-chamber-injector-pumps-valves` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: thrust and the 0.25 m engine diameter are stated (S1), the chamber pressure only in an unsourced table (S6); the throat and nozzle follow from them, everything else is a typical or plausible shape. No dimensioned figure or openly licensed photo was found.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rocket-lab-rutherford-chamber-injector-pumps-valves.step`](rocket-lab-rutherford-chamber-injector-pumps-valves.step), [`rocket-lab-rutherford-chamber-injector-pumps-valves.stl`](rocket-lab-rutherford-chamber-injector-pumps-valves.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Rutherford (rocket engine)](https://en.wikipedia.org/wiki/Rutherford_(rocket_engine)) (Wikipedia, 2026) | CC BY-SA (text, cited) | 24.9 kN sea level, 25.8 kN vacuum version, Isp 311 / 343 s, diameter 0.25 m, dry mass 35 kg, two 37 kW pump motors at 40,000 rpm; chamber, injector, pumps and main valves printed (DMLS) |
| S5 | [Rocket Engine, Rocket Lab Rutherford (vacuum), object A20220292000](https://airandspace.si.edu/collection-objects/rocket-engine-rocket-lab-rutherford/nasm_A20220292000) (Smithsonian National Air and Space Museum, 2022) | record text cited; images 'usage conditions apply' (not committed) | 60 x 138.4 cm, 29.5 kg; 5,800 lbf, 343 s; printed regeneratively cooled chamber, injector, two pumps and main valves, about 24 h to print; metals listed: nickel, chromium, iron, niobium, titanium, aluminum |
| S6 | [Comparison of orbital rocket engines](https://en.wikipedia.org/wiki/Comparison_of_orbital_rocket_engines) (Wikipedia, 2026) | CC BY-SA (text, cited) | Rutherford chamber pressure listed as 55 bar (unsourced in the table) |
| S7 | [Launch: Payload User's Guide, version 7.0](https://rocketlabusa.com/assets/Electron-Payload-User-Guide-7.0-v6.pdf) (Rocket Lab USA, 2022-11) | copyrighted, cited only | pp. 12-13: nine sea-level Rutherfords at 5,600 lbf and 311 s, one vacuum Rutherford at 5,800 lbf and 343 s; stage 1 and stage 2 engines identical except for a larger expansion-ratio nozzle on stage 2; additively manufactured regeneratively cooled thrust chamber, injector, pumps and main valves; 130 engines flown by July 2020; stage diameter 1.2 m |
| S2 | [Rocket Lab: the small firm that launched the 3D-printed space revolution](https://www.technologyreview.com/2019/06/19/134877/rocket-lab-the-small-firm-that-launched-the-3d-printed-space-revolution/) (MIT Technology Review, 2019-06-19) | copyrighted, cited only | context: printed engine, production rate |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 24.9 kN at sea level and a 0.25 m engine diameter from S1; the diameter is read as the nozzle exit's
   outside, so the gas-side exit is taken as 240 mm. Chamber pressure 5.5 MPa from S6 (an unsourced table).
2. The throat is solved from F = Cf Pc At with Cf the ideal sea-level coefficient (gamma 1.20) at the area ratio the
   exit gives, times 0.95: Dt = 63.2 mm, area ratio 14.4. Cross-check with the Smithsonian's vacuum engine
   (S5, 60 cm across, the same engine but for its nozzle per S7): the same throat gives an area ratio near
   90, which suits its 343 s, but about 33 kN at this pressure against 25.8 kN
   stated, so the vacuum engine probably runs at lower flow (see notes).
3. Contraction ratio 4, L* 1.0 m, 30 deg convergence and an 80 % bell are typical estimates; the barrel length
   follows from L*.
4. Channels, manifolds and the injector head are plausible shapes only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 24900 N | S1: 24.9 kN sea level (first-stage engine) | nominal |
| `pc` | 5.5 MPa | S6: 55 bar in a comparison table (unsourced there) | +-25 % |
| `De` | 240 mm | S1: engine diameter 0.25 m, taken as the nozzle exit's outside, less the wall | +-15 mm |
| `gamma` | 1.2 - | est.: LOX/RP-1 products | +-0.02 |
| `nozzle_eff` | 0.95 - | est.: divergence and friction factor on the ideal sea-level Cf | +-0.02 |
| `Dt` | 63.2 mm | derived: F = Cf Pc At with Cf at the area ratio of the exit above (solved together) | +-12 % (Pc) |
| `eps` | 14.4 - | derived: (De / Dt)^2 | +-25 % |
| `CR` | 4 - | est.: typical contraction ratio for a 60 mm throat; Rocket Lab photos show a slim barrel | 3-5 |
| `Lstar` | 1000 mm | est.: typical LOX/kerosene L* (1.0-1.3 m) | +-200 |
| `conv_half_angle` | 30 deg | est. | +-5 deg |
| `R1_over_Rt` | 1 - | est. |  |
| `R2_over_Rt` | 1.5 - | est.: Rao convention |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `bell_theta_n` | 30 deg | est. | +-5 deg |
| `bell_theta_e` | 10 deg | est. | +-4 deg |
| `bell_len_frac` | 0.8 - | est.: 80 % bell |  |
| `hot_wall` | 0.8 mm | plausible, not published | +-0.3 |
| `chan_h` | 2 mm | plausible, not published | unknown |
| `outer_wall` | 1.2 mm | plausible, not published | +-0.5 |
| `chan_count` | 60 count | plausible, not published | unknown |
| `chan_w_barrel` | 2.4 mm | plausible, not published; about 1.4 mm at the throat | unknown |
| `manifold_w` | 12 mm | est. | +-4 |
| `manifold_h` | 7 mm | est. | +-3 |
| `inj_flange_t` | 10 mm | est. | +-4 |
| `inj_dome_h` | 45 mm | est.: injector head with LOX dome and fuel ring (printed, S1/S5) | +-15 |
| `exit_lip_t` | 4 mm | est. | +-2 |
| `port_od` | 16 mm | est. | +-4 |
| `port_bore` | 8 mm | est. | +-2 |
| `lox_inlet_od` | 32 mm | est.: LOX inlet on top of the injector head | +-8 |
| `L_cyl` | 206.4 mm | derived from L* on this contour | follows L* |

## What the evidence pins down

- thrust 24.9 kN at 5.5 MPa with a 240 mm exit: throat 63.2 mm, area ratio 14.4, sea-level Cf 1.444; the exit then runs at 0.42 atm, near the separation limit, as a first-stage nozzle sized at the 0.25 m envelope would
- the vacuum engine (S5: 60 x 138.4 cm, 29.5 kg) has a 600 mm exit and, per S7, is the same engine apart from the nozzle: with this throat its area ratio is about 90 and it would make about 33 kN at the same pressure, against 25.8 kN stated, so the stated numbers do not all fit one chamber pressure (see notes)
- printed parts: regeneratively cooled chamber, injector, two pumps and main valves (S1, S5, S7)

## Still guessed

- chamber pressure (+-25 %), so the throat (+-12 %)
- barrel length 206 mm and overall length 605 mm
- every wall and channel
- the electric pumps, their motors and the main valves (printed, S1) are not drawn
- **Plausible, not from evidence:** 60 axial channels (2.4 mm wide in the barrel, about 1.4 mm at the throat, 2 mm tall) under a 0.8 mm hot wall over the full length
- **Plausible, not from evidence:** contraction ratio 4 and L* 1.0 m
- **Plausible, not from evidence:** injector head drawn as a domed LOX manifold with a central inlet; element pattern not drawn
- **Plausible, not from evidence:** inlet and outlet manifolds with one port each
- **Plausible, not from evidence:** IN718: inferred from the metals S5 lists (nickel, chromium, iron, niobium, titanium)

## Model and FT-1

- Bounding box 269.6 × 256.6 × 606.1 mm, volume 1263.1 cm³ (10344.5 g in IN718 by handbook density; 3372.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0566x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.043 (up axis y, height 255.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0566 (up axis y, height 255.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0329 (up axis x, height 269.19 mm)
- Fine features: smallest wall 0.0453 mm at 0.0566 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0696 mm at 0.0566 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the throat ring (about 75 mm outside) cut to an 11 mm-tall, 100 mm-long arc of the channel wall, on the T3 plate

## Printing it on FT-1

At about 250 mm across and 600 mm long the chamber is far beyond FT-1. Print a full-size arc of the channel wall
(10 mm tall) on the T3 plate to test 1.4-2.4 mm channels for powder removal, or the whole chamber at about 0.06x on
the D40 plate as a shape model. The real part is a nickel superalloy (IN718 inferred).

## Notes

Rocket Lab's guide (S7) gives 5,600 lbf at 311 s for the stage-1 engine and 5,800 lbf at 343 s for the stage-2 engine, identical but for the nozzle. With a 0.25 m sea-level exit and the Smithsonian's 60 cm vacuum exit, no single chamber pressure reproduces both thrusts (the vacuum engine would be about 30 % stronger); the vacuum engine likely runs at lower flow (its mass flow is about 6 % lower from F / Isp), or 311 s is the stage-1 engine's vacuum Isp, as Wikipedia's talk page suggests. The throat here rests on the sea-level numbers.
