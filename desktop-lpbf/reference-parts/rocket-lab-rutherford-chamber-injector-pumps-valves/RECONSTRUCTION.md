# Rocket Lab Rutherford (Electron stage 1): printed regeneratively cooled thrust chamber, nozzle and injector head: reconstruction

Rocket Lab's Rutherford is the 25 kN LOX/RP-1 engine of Electron (nine on the first stage, one vacuum version on the second). Its propellant pumps are driven by battery-powered brushless motors instead of a turbine. The regeneratively cooled chamber, injector, both pumps and the main propellant valves are printed (S1, S5); fuel reaches the chamber's exit manifold through a line along the nozzle (S8) and the chamber carries the lug for a TVC actuator. Over 360 engines had flown by April 2024 (catalog row).

Catalog row `rocket-lab-rutherford-chamber-injector-pumps-valves` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity C**: the outer contour (barrel, convergent, throat, bell, exit rim, bands and actuator lug) is scaled from Rocket Lab's side-view photo (S8) using the stated 0.25 m engine diameter (S1) as the exit rim; the scale agrees with the 1.2 m stage in Rocket Lab's first-stage photo (S7 p. 13, exits about 235 mm) and with the Smithsonian's 138.4 cm vacuum engine (S5). Thrust is stated (S1, S7). The wall stack, channels, manifolds and the hidden injector head are plausible, so the gas-side contour is the scaled outer contour less an estimated 4 mm wall.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rocket-lab-rutherford-chamber-injector-pumps-valves.step`](rocket-lab-rutherford-chamber-injector-pumps-valves.step), [`rocket-lab-rutherford-chamber-injector-pumps-valves.stl`](rocket-lab-rutherford-chamber-injector-pumps-valves.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Rutherford (rocket engine)](https://en.wikipedia.org/wiki/Rutherford_(rocket_engine)) (Wikipedia, 2026) | CC BY-SA (text, cited) | 24.9 kN sea level, 25.8 kN vacuum version, Isp 311 / 343 s, diameter 0.25 m, dry mass 35 kg, two 37 kW pump motors at 40,000 rpm; chamber, injector, pumps and main valves printed (DMLS) |
| S5 | [Rocket Engine, Rocket Lab Rutherford (vacuum), object A20220292000](https://airandspace.si.edu/collection-objects/rocket-engine-rocket-lab-rutherford/nasm_A20220292000) (Smithsonian National Air and Space Museum, 2022) | record text cited; images 'usage conditions apply' (not committed) | 60 x 138.4 cm, 29.5 kg; 5,800 lbf, 343 s; printed regeneratively cooled chamber, injector, two pumps and main valves, about 24 h to print; metals listed: nickel, chromium, iron, niobium, titanium, aluminum |
| S6 | [Comparison of orbital rocket engines](https://en.wikipedia.org/wiki/Comparison_of_orbital_rocket_engines) (Wikipedia, 2026) | CC BY-SA (text, cited) | Rutherford chamber pressure listed as 55 bar (unsourced in the table) |
| S7 | [Launch: Payload User's Guide, version 7.0](https://rocketlabusa.com/assets/Electron-Payload-User-Guide-7.0-v6.pdf) (Rocket Lab USA, 2022-11) | copyrighted, cited only | pp. 12-13: nine sea-level Rutherfords at 5,600 lbf and 311 s, one vacuum Rutherford at 5,800 lbf and 343 s; stage 1 and stage 2 engines identical except for a larger expansion-ratio nozzle on stage 2; additively manufactured regeneratively cooled thrust chamber, injector, pumps and main valves; 130 engines flown by July 2020; stage diameter 1.2 m; p. 13 photo of the first stage's aft end with its nine engines |
| S2 | [Rocket Lab: the small firm that launched the 3D-printed space revolution](https://www.technologyreview.com/2019/06/19/134877/rocket-lab-the-small-firm-that-launched-the-3d-printed-space-revolution/) (MIT Technology Review, 2019-06-19) | copyrighted, cited only | context: printed engine, production rate |
| S8 | [Rutherford engine designed for the Electron rocket (photo, rights Rocket Lab)](https://www.sciencelearn.org.nz/images/3165-rutherford-engine) (Science Learning Hub, University of Waikato, 2024-07) | copyrighted, cited only | side view of a sea-level Rutherford on its mount plate, axis turned about 18 deg toward the camera (the exit rim shows as an ellipse 377 px tall and about 120 px wide in the 1840 x 920 original): barrel, convergent, throat, bell with a stiffening band and the flared exit manifold, the fuel line running from the pump area to the exit rim, and the TVC actuator's lug on top of the barrel |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Scale: S8 is a side view of a sea-level Rutherford with its axis turned about 19 deg toward the camera
   (the exit rim shows as an ellipse 377 px tall and about 120 px wide in the 1840 x 920 original). The rim's height
   is taken as S1's 0.25 m engine diameter: 0.663 mm/px. Axial lengths are divided by
   cos(19 deg). Check: in Rocket Lab's first-stage photo (S7 p. 13) the nine exits measure 0.19-0.20 of the
   1.2 m stage, about 235 mm.
2. Scaled from S8: throat OD 78 mm (118 px), barrel OD 143 mm (215 px), injector end of the barrel to throat
   294 mm, throat to the exit plane 238 mm, outer radii 75 and 107 mm at 66 and 150 mm past the throat, a band on
   the bell 84 mm past the throat and a grooved band on the barrel 84 mm ahead of it, and the TVC lug 117 mm ahead
   of the throat reaching 110 mm from the axis.
3. Gas side = outer less a plausible 4 mm wall stack: throat 70 mm, chamber 135 mm, exit
   240 mm. The barrel length (214 mm) is solved so the throat lands 294 mm from the injector face; L*
   comes out at 971 mm. The bell (35 deg in, 6 deg out, 238 mm long) is fitted to the two scaled radii.
4. Cross-checks: the stated 24.9 kN needs about 4.5 MPa at this throat (S6's table says 5.5 MPa); the
   vacuum engine's 138.4 cm (S5) is matched by S8's plate-to-throat length plus an 80 % bell to a 600 mm exit
   (about 131 cm).
5. Channels, manifolds, the injector head and the lug's thickness are plausible shapes only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 24900 N | S1: 24.9 kN sea level (first-stage engine) | nominal |
| `exit_od` | 250 mm | S1: engine diameter 0.25 m, read as the outside of the nozzle exit rim; S7 p. 13 photo: the nine exits are 0.19-0.20 of the 1.2 m stage (about 235 mm) | +-15 |
| `photo_scale` | 0.6631 mm/px | S8: 250 mm over the rim's 377 px | +-6 % |
| `axis_tilt` | 18.6 deg | S8: asin(120 / 377 px) from the exit rim's ellipse; axial lengths divided by its cosine | +-5 deg |
| `throat_od` | 78 mm | S8: 118 px at the narrowest point, scaled | +-8 |
| `barrel_od` | 143 mm | S8: 215 px across the barrel, scaled | +-10 |
| `L_inj_throat` | 294 mm | S8: 420 px from the injector end of the barrel (hidden behind the LOX elbow, x ~ 665 px) to the throat (x ~ 1085 px), axis-corrected and scaled | +-25 |
| `L_throat_exit` | 238 mm | S8: 340 px from the throat to the center of the exit rim's ellipse, axis-corrected and scaled | +-15 |
| `r_out_66` | 75 mm | S8: outer radius 66 mm past the throat (bell check) | +-6 |
| `r_out_150` | 107 mm | S8: outer radius 150 mm past the throat (bell check) | +-8 |
| `band_z` | 84 mm | S8: stiffening band on the bell, 84 mm past the throat | +-8 |
| `barrel_band_z` | 84 mm | S8: grooved band on the barrel, 84 mm ahead of the throat | +-8 |
| `band_w` | 14 mm | S8: about 20 px wide, scaled | +-4 |
| `lug_z` | 117 mm | S8: TVC actuator lug on top of the barrel, 117 mm ahead of the throat | +-10 |
| `lug_r` | 110 mm | S8: top of the lug 166 px above the axis, scaled | +-8 |
| `lug_len` | 21 mm | S8: about 30 px along the axis, scaled | +-5 |
| `lug_t` | 12 mm | est.: clevis plate thickness (edge-on in S8) | +-4 |
| `lug_hole` | 8 mm | est.: actuator pin | +-2 |
| `pc_table` | 5.5 MPa | S6: 55 bar in a comparison table (unsourced there); used only as a cross-check | +-25 % |
| `gamma` | 1.2 - | est.: LOX/RP-1 products | +-0.02 |
| `nozzle_eff` | 0.95 - | est.: divergence and friction factor on the ideal sea-level Cf | +-0.02 |
| `conv_half_angle` | 30 deg | est.; S8 shows a 26-30 deg average over the 66 mm convergent | +-5 deg |
| `R1_over_Rt` | 1 - | est. |  |
| `R2_over_Rt` | 1.5 - | est.: Rao convention |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `bell_theta_n` | 35 deg | fitted to the S8 radii 66 and 150 mm past the throat | +-4 deg |
| `bell_theta_e` | 6 deg | fitted to the S8 radii (the rim then flares out as a manifold) | +-3 deg |
| `hot_wall` | 0.8 mm | plausible, not published | +-0.3 |
| `chan_h` | 2 mm | plausible, not published | unknown |
| `outer_wall` | 1.2 mm | plausible, not published | +-0.5 |
| `chan_count` | 60 count | plausible, not published | unknown |
| `chan_w_barrel` | 2.4 mm | plausible, not published; about 1.4 mm at the throat | unknown |
| `manifold_w` | 12 mm | est. | +-4 |
| `manifold_h` | 7 mm | est. | +-3 |
| `inj_flange_t` | 10 mm | est. | +-4 |
| `inj_dome_h` | 45 mm | est.: injector head with LOX dome (hidden behind the LOX elbow in S8) | +-15 |
| `exit_lip_t` | 6 mm | S8: the rim flares about 5-10 mm; drawn as a 6 mm lip | +-3 |
| `port_od` | 16 mm | est.; S8 shows the fuel line entering the exit rim | +-4 |
| `port_bore` | 8 mm | est. | +-2 |
| `lox_inlet_od` | 32 mm | est.: LOX inlet on top of the injector head | +-8 |
| `Dt` | 70 mm | derived: S8 throat OD less twice the wall stack | +-12 % |
| `Dc` | 135 mm | derived: S8 barrel OD less twice the wall stack | +-10 % |
| `De` | 240 mm | derived: 250 mm rim less the lip | +-15 |
| `L_cyl` | 214.3 mm | derived: barrel length that puts the throat 294 mm from the injector face | +-25 |
| `pc_implied` | 4.54 MPa | derived: F = 0.95 Cf Pc At at the photo's throat and exit | +-25 % |

## What the evidence pins down

- S8 scaled from the 250 mm exit rim: throat OD 78 mm, barrel OD 143 mm, injector end to throat 294 mm, throat to exit 238 mm, bell radii 75 and 107 mm at 66 and 150 mm past the throat (the model gives 76 and 108)
- gas side: throat 70 mm, chamber 135 mm (contraction ratio 3.7), exit 240 mm (area ratio 11.8); L* 971 mm, typical for LOX/kerosene
- the stated 24.9 kN then needs a chamber pressure of about 4.5 MPa (exit at 0.45 atm), against 5.5 MPa in an unsourced table (S6)
- length check: mount plate to throat is about 518 mm in S8; with an 80 % bell to the vacuum engine's 600 mm exit (791 mm) the vacuum engine would be about 131 cm long, against 138.4 cm stated (S5)
- printed parts: regeneratively cooled chamber, injector, two pumps and main valves (S1, S5, S7)

## Still guessed

- the wall stack (so the gas-side throat, +-12 %)
- where exactly the injector face sits behind the LOX elbow (+-25 mm)
- every wall and channel
- the injector element pattern
- the electric pumps, their motors, the TVC actuators and the main valves (printed per S1, visible in S8) are not drawn
- **Plausible, not from evidence:** 60 axial channels (2.4 mm wide in the barrel, about 1.4 mm at the throat, 2 mm tall) under a 0.8 mm hot wall over the full length (a 4 mm wall stack in all)
- **Plausible, not from evidence:** injector head drawn as a domed LOX manifold with a central inlet (hidden behind the LOX elbow in S8); element pattern not drawn
- **Plausible, not from evidence:** forward and exit manifolds; one fuel port on the exit manifold, where S8 shows the fuel line entering the rim
- **Plausible, not from evidence:** the bands are drawn 2 mm proud
- **Plausible, not from evidence:** IN718: inferred from the metals S5 lists (nickel, chromium, iron, niobium, titanium)

## Model and FT-1

- Bounding box 269.5 × 255.6 × 590.5 mm, volume 1359.1 cm³ (11130.8 g in IN718 by handbook density; 3628.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.058x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.043 (up axis y, height 255.61 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.058 (up axis y, height 255.61 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0337 (up axis x, height 269.52 mm)
- Fine features: smallest wall 0.0464 mm at 0.058 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0737 mm at 0.058 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the throat ring (about 80 mm outside) cut to an 11 mm-tall, 100 mm-long arc of the channel wall, on the T3 plate

## Printing it on FT-1

At 250 mm across and about 590 mm long the chamber is far beyond FT-1. Print a full-size arc of the channel wall
(10 mm tall) on the T3 plate to test 1.4-2.4 mm channels for powder removal, or the whole chamber at about 0.06x on
the D40 plate as a shape model. The real part is a nickel superalloy (IN718 inferred).

## Notes

The scale rests on reading S1's 0.25 m 'diameter' as the nozzle exit rim; the pumps and motors in S8 make the engine about 0.55 m tall on its mount, so 0.25 m cannot be the overall envelope. Rocket Lab's first-stage photo (S7 p. 13) gives the exits as 0.19-0.20 of the 1.2 m stage, about 235 mm, and the vacuum engine's stated length (S5) is matched to about 5 % by the same scale, so the scale is good to about 6 %. The guide (S7) gives 5,600 lbf at 311 s for the stage-1 engine and 5,800 lbf at 343 s for the stage-2 engine.
