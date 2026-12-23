# Relativity Space Aeon 1: printed GRCop-42 regeneratively cooled thrust chamber with injector head: reconstruction

Aeon 1 is Relativity Space's 100 kN LOX/methane gas-generator engine: nine on Terran 1's first stage and a vacuum version on the second. Its thrust chamber is printed in NASA's GRCop-42 copper alloy with integral cooling channels, developed with NASA Marshall under Space Act Agreements and hot-fired at Stennis (S1). Terran 1 flew once, on 22 March 2023; the first stage performed nominally (S6).

Catalog row `relativity-aeon-1-engine` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-42. **Fidelity C**: the outer profile (barrel, zigzag manifold band, convergent, throat and collar, bell, joint flange) is scaled from Relativity's hot-fire photo (S9), whose 139 px exit rim is set to 395 mm from the exit covers in Relativity's straight-on aft-end photo (S8), 105 px on Terran 1's 2.28 m stage (S6). The thrust-difference exit (S7) agrees. The 6 mm wall stack, the channels, the manifolds' insides and the hidden injector head are plausible, so the gas side is the scaled outer profile less an estimate; the scale assumes the test engine in S9 carries the flight nozzle.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`relativity-aeon-1-engine.step`](relativity-aeon-1-engine.step), [`relativity-aeon-1-engine.stl`](relativity-aeon-1-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NASA Spinoff: Relativity Space Aeon 1 (3D-printed rocket engines built with a NASA copper alloy)](https://spinoff.nasa.gov/node/11488) (NASA, 2024-01-29) | US-gov text (images credited to Relativity Space, not reused) | powder bed fusion; GRCop-42 developed with NASA MSFC under Space Act Agreements; hot fire on Stennis E4A; nine Aeon 1 on stage 1 |
| S6 | [Terran 1](https://en.wikipedia.org/wiki/Terran_1) (Wikipedia (citing Relativity and CNBC), 2026) | CC BY-SA (text, cited) | nine Aeon 1, methane/oxygen, gas generator, 100 kN (23,000 lbf) each; AeonVac 126 kN; vehicle diameter 2.28 m (7.5 ft) |
| S5 | [Maturation and hot-fire testing of extreme environment AM alloys for rocket engine applications (as cited in the catalog row)]() (NASA, 2024) | US-gov public domain | GRCop-42 integral-channel chambers flew on Terran 1 (March 2023) |
| S7 | [Relativity Space (section on Aeon 1)](https://en.wikipedia.org/wiki/Aeon_1) (Wikipedia, 2026) | CC BY-SA (text, cited) | Aeon 1: 23,000 lbf (100 kN) sea level and 25,400 lbf (113 kN) vacuum, LNG/LOX, GRCop, fewer than 100 parts; over 500 test firings on NASA Stennis E-3 by February 2022 |
| S8 | [Nine Aeon 1 engines fill out the business end of the first stage of Terran 1 (photo, credit Relativity Space Inc.)](https://spinoff.nasa.gov/sites/default/files/2023-06/Relativity_Space_4_web.jpg) (NASA Spinoff (image credited to Relativity Space), 2023-06) | copyrighted, cited only | straight-on view of the aft end: the nine exit covers are 105 px across on the 588 px heat shield; eight engines on a circle 424 px across and one in the center |
| S9 | [One of Relativity Space's 3D-printed rocket engines undergoes hot fire testing on Stennis Space Center's E4A test stand (photo, credit Relativity Space Inc.)](https://spinoff.nasa.gov/sites/default/files/2023-06/Relativity_Space_3_web.jpg) (NASA Spinoff (image credited to Relativity Space), 2023-06) | copyrighted, cited only | near side view of the firing engine (600 x 691 px): copper barrel, zigzag manifold band, convergent, throat collar, bell, joint flange and exit skirt (exit rim 139 px) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Scale: S8 is a straight-on photo of Terran 1's aft end. The heat shield (588 px) is taken as the 2.28 m stage
   (S6); the nine exit covers measure 105 px, so 407 mm, and the exit rims about 395 mm (cover less an
   estimated 6 mm rim). The sea-level / vacuum thrust gap (S7) gives a 366 mm gas-side exit, which
   agrees.
2. S9 is a near side view of an Aeon 1 firing on E4A. Its exit rim (139 px) is set to 395 mm
   (2.84 mm/px). Scaled: barrel OD 265 mm, zigzag band 74-168 mm ahead of the throat,
   throat OD 170 mm with a 178 mm collar, bell OD 253 mm 97 mm past the throat and 270 mm at the joint flange
   159 mm past it, flange about 390 mm, then a 136 mm skirt to the rim (not drawn); the barrel runs about 471 mm
   from the injector end to the throat.
3. Gas side = outer less a plausible 6 mm wall: throat 158 mm, chamber 253 mm. The barrel length
   (336 mm) puts the throat 471 mm from the injector face; L* comes out at 1090 mm. The bell (38 deg
   in, 4 deg out) is fitted to the two scaled diameters.
4. The stated 100 kN at this throat and the full exit needs about 3.6 MPa.
5. Channels, manifolds, flanges and the injector head are plausible shapes only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 102309 N | S6, S7: 23,000 lbf (100 kN) per engine, sea level | nominal |
| `thrust_vac` | 112985 N | S7: 25,400 lbf (113 kN) in vacuum | +-100 lbf (rounding) |
| `stage_d` | 2280 mm | S6: Terran 1 diameter 2.28 m (7.5 ft), taken as the heat shield's 588 px in S8 | +-3 % |
| `cover_d` | 407 mm | S8: exit covers 105 px of 588 px, scaled from the 2.28 m stage | +-5 % |
| `exit_od` | 395 mm | S8: the cover less an estimated 6 mm rim each side | +-20 |
| `photo_scale` | 2.842 mm/px | S9: 395 mm over the exit rim's 139 px | +-6 % |
| `barrel_od` | 265 mm | S9: 94 px across the barrel, scaled | +-20 |
| `throat_od` | 170 mm | S9: 60 px at the narrowest point beside the collar, scaled | +-15 |
| `collar_od` | 178 mm | S9: 61-64 px across the throat collar, scaled | +-15 |
| `collar_h` | 23 mm | S9: about 8 px tall, scaled | +-6 |
| `bell_od_97` | 253 mm | S9: 89 px across, 34 px (97 mm) past the throat | +-15 |
| `joint_od` | 270 mm | S9: 95 px across the bell just above the joint flange, 159 mm past the throat | +-15 |
| `L_throat_joint` | 159 mm | S9: 56 px from the throat to the joint flange, scaled | +-15 |
| `L_joint_exit` | 136 mm | S9: 48 px from the joint flange to the exit rim (skirt, not drawn) | +-15 |
| `flange_od` | 390 mm | S9: the step at the joint widens to about 137 px | +-20 |
| `flange_t` | 17 mm | S9: about 6 px, scaled | +-6 |
| `L_inj_throat` | 471 mm | S9: 166 px from the top of the barrel (y ~ 100 px, behind the plumbing) to the throat | +-40 |
| `band_top` | 168 mm | S9: top of the zigzag band 59 px ahead of the throat | +-15 |
| `band_bot` | 74 mm | S9: bottom of the zigzag band 26 px ahead of the throat | +-10 |
| `ring_dia` | 1644 mm | S8: the eight outer engines sit on a circle 424 px across | +-5 % |
| `gamma` | 1.18 - | est.: LOX/CH4 products | +-0.02 |
| `nozzle_eff` | 0.96 - | est. | +-0.02 |
| `conv_half_angle` | 30 deg | S9: about 30 deg between the band and the throat (15 px over 26 px) | +-5 deg |
| `R1_over_Rt` | 1 - | est. |  |
| `R2_over_Rt` | 1.5 - | est.: Rao convention |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `bell_theta_n` | 38 deg | fitted to the S9 diameters 97 and 159 mm past the throat | +-5 deg |
| `bell_theta_e` | 4 deg | fitted to the S9 diameters | +-3 deg |
| `hot_wall` | 1 mm | plausible (NASA GRCop-42 chambers use about 0.8-1.0 mm), not published | +-0.3 |
| `chan_h` | 3 mm | plausible, not published | unknown |
| `outer_wall` | 2 mm | plausible, not published | +-0.5 |
| `chan_count` | 120 count | plausible, not published | unknown |
| `chan_w_barrel` | 3 mm | plausible, not published; about 2.0 mm at the throat | unknown |
| `manifold_w` | 16 mm | est. | +-5 |
| `manifold_h` | 9 mm | est. | +-3 |
| `band_h` | 7 mm | est.: the zigzag band drawn as a manifold standing 4 mm proud | +-3 |
| `inj_flange_t` | 14 mm | est. | +-5 |
| `bolts` | 24 count | est. | +-6 |
| `bolt_hole` | 8.4 mm | est.: M8 clearance | +-1 |
| `inj_dome_h` | 70 mm | est.: injector head with LOX dome (hidden behind the plumbing in S9) | +-20 |
| `port_od` | 24 mm | est. | +-6 |
| `port_bore` | 14 mm | est. | +-4 |
| `lox_inlet_od` | 56 mm | est.: LOX inlet on the injector head | +-12 |
| `Dt` | 158 mm | derived: S9 throat OD less twice the plausible 6 mm wall stack | +-12 % |
| `Dc` | 253 mm | derived: S9 barrel OD less twice the wall stack | +-10 % |
| `Dj` | 258 mm | derived: S9 bell OD at the joint less twice the wall stack | +-10 % |
| `L_cyl` | 335.8 mm | derived: barrel length that puts the throat 471 mm from the injector face | +-40 |
| `pc_implied` | 3.59 MPa | derived: F = 0.96 Cf Pc At at the photo's throat and full exit | +-25 % |

## What the evidence pins down

- S8: exit covers 407 mm from the 2.28 m stage, so exit rims about 395 mm; the thrust difference (S7) gives a 366 mm gas-side exit, against 380 mm here
- S9 scaled: barrel OD 265 mm, throat OD 170 mm (collar 178), bell OD 253 mm 97 mm past the throat (model 252), joint 270 mm at 159 mm, joint flange about 390 mm, injector end to throat about 471 mm
- gas side: throat 158 mm, chamber 253 mm (contraction ratio 2.6), L* 1090 mm (typical for LOX/methane), area ratio 2.7 at the joint and 5.8 at the exit
- the stated 100 kN then needs about 3.6 MPa in the chamber (exit at 0.97 atm); no chamber pressure is published
- S8: the eight outer engines sit on a circle about 1.64 m across
- GRCop-42 by powder bed fusion with integral channels, developed with NASA MSFC (S1, S5)

## Still guessed

- the wall stack (so the gas-side throat, +-12 %, and the implied chamber pressure)
- where the injector face sits behind the plumbing (+-40 mm)
- every wall and channel
- whether the S9 test engine has the flight nozzle
- the turbopump, gas generator and valves are not drawn
- **Plausible, not from evidence:** 120 axial channels (3.0 mm wide in the barrel, about 2.0 mm at the throat, 3 mm tall) under a 1.0 mm hot wall (a 6 mm wall stack in all)
- **Plausible, not from evidence:** the zigzag band drawn as a manifold and the throat collar as a solid ring
- **Plausible, not from evidence:** forward and aft manifolds with two ports; 24 M8 holes in the joint flange
- **Plausible, not from evidence:** the domed injector head (hidden in S9; element pattern not drawn)
- **Plausible, not from evidence:** the exit skirt below the joint flange (136 mm to a 395 mm rim in S9) is not drawn

## Model and FT-1

- Bounding box 390.0 × 388.9 × 721.0 mm, volume 5042.1 cm³ (44370.7 g in GRCop-42 by handbook density; 13462.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0386x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0283 (up axis y, height 388.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0386 (up axis y, height 388.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0269 (up axis x, height 390.0 mm)
- Fine features: smallest wall 0.0386 mm at 0.0386 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0733 mm at 0.0386 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 mm arc of the throat region's channel wall, 10 mm tall, on the T3 plate

## Printing it on FT-1

At about 390 mm across the flange and 600 mm long the chamber is far beyond FT-1. A full-size channel-wall arc
(10 mm tall) on the T3 plate tests 2-3 mm channels under a 1 mm wall. GRCop-42 is not an FT-1 alloy yet; CuCrZr
or 316L stand in for geometry checks.

## Notes

The previous grade-D model assumed 6.9 MPa and got a 111 mm throat with L* 1.0 m from an assumed contraction ratio of 3. The photos put the throat's outside at about 170 mm; with a regen wall of a few millimeters the gas-side throat is near 158 mm, the chamber pressure near 3.6 MPa and L* near 1.1 m, a consistent set. A thick structural jacket would shrink the throat and raise the pressure.
