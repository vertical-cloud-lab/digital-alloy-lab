# Avio M10 full-scale printed thrust chamber (two halves welded at the middle, methane-cooled): reconstruction

Thrust chamber of Avio's M10, the 98 kN LOX/methane expander-cycle engine of the Vega-E upper stage (VUS): methane cools the chamber through printed channels and then drives both turbopumps; the printed TCA was chosen as the M10 baseline over a brazed copper-liner chamber (S2) and fired 19 times for 450 s at NASA MSFC (S1).

Catalog row `avio-m10-lox-methane-tca` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity C**: the scale comes from Avio's layout figure of the whole engine (S2 Fig. 2), scaled from ESA's stated 2.4 m engine height (S4): the printed exit is about 480 mm, the joint ring 570 mm; the outline ratios come from the photo of the full-scale models (S2 Fig. 5). Fig. 2 is a perspective rendering of the 2019 layout and the ratios are read by eye, so sizes are +-15-20 %; the wall, channels and manifolds are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`avio-m10-lox-methane-tca.step`](avio-m10-lox-methane-tca.step), [`avio-m10-lox-methane-tca.stl`](avio-m10-lox-methane-tca.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed thrust chamber passes first tests for Vega evolutions](https://esa.int/Enabling_Support/Space_Transportation/3D-printed_thrust_chamber_passes_first_tests_for_Vega_evolutions) (ESA, 2020-03-03) | copyrighted, cited only | TCA printed in two parts and welded; 19 hot firings, 450 s, NASA MSFC; 10 t class LOX/methane expander; cooling channels inspected |
| S2 | [Development of the liquid oxygen and methane M10 rocket engine for the Vega-E upper stage (EUCASS2019-315)](https://www.eucass.eu/doi/EUCASS2019-0315.pdf) (Avio, 2019) | copyrighted, cited only | Sec. 4: chamber in two parts each with an integrated manifold, welded at the middle on the liner and on the outer shell; sub-scale TCA one part and one material, 20 firings and 370 s (2018); methane-cooled expander closed cycle; Fig. 2 M10 engine layout (rendering of the whole engine with its nozzle extension, scaled here from S4's height); Fig. 5 photo of the full-scale TCA models (proportions read here); Fig. 4 sub-scale |
| S3 | [VEGA Family: M10](https://web.archive.org/web/20260117171344/https://www.avio.com/m-10) (Avio, 2026) | copyrighted, cited only | 98 kN thrust, mixture ratio 3.4, minimum Isp 362 s (via search summary) |
| S4 | [ESA propulsion projects (infographic)](https://www.esa.int/ESA_Multimedia/Images/2021/11/ESA_propulsion_projects) (ESA, 2021-11-29) | ESA Standard Licence: copyrighted, cited only | table row M10: expander cycle, 100 kN (vacuum), mass 250 kg, height 2.4 m, LOx-methane, Vega evolutions |
| S5 | [M10 (rocket engine)](https://en.wikipedia.org/wiki/M10_(rocket_engine)) (Wikipedia, 2026) | CC BY-SA 4.0 (facts only used) | infobox: nozzle ratio 40, length 2.4 m, diameter 1.2 m, dry mass 250 kg, gimbal +-10 deg, 7 restarts (cites Avio, EUCASS and S4); used only as a cross-check |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. ESA states the M10's height, 2.4 m (S4). In Avio's layout figure (S2 Fig. 2, 216 x 449 px as embedded) the engine
   runs from row 4 to the exit plane's center at row 407; the exit ellipse (191 x about 70 px) puts the view about
   21 deg above the exit plane, so the axis is foreshortened by 0.93 and 1 px = 5.54 mm across.
2. The printed nozzle is 89-92 px across just above the joint ring, so its exit is about 484 mm inside
   (7 mm wall, est.); the joint ring is 103 px (570 mm) and the extension exit 191 px
   (1058 mm).
3. With the printed area ratio 7.8 (S2 Fig. 5) the throat is 173 mm. Checks: the extension exit over that
   throat is an area ratio of about 37 (S5: 40), and S3's 27.6 kg/s with c* 1810 m/s
   implies a chamber pressure of only about 21 bar.
4. S2 Fig. 5 (photo of the full-scale models) gives the outline against the throat's outside diameter: chamber
   about 2.1x, exit about 2.8x, cylinder 2.4x and nozzle 2.0x long. Contraction ratio taken as 4, printed area
   ratio 7.8.
5. Wall (est.): 1 mm liner, 3 mm channels, 3 mm shell; 72 channels between a manifold near the
   exit and one below the flange; a weld land at the end of the cylinder where the halves meet.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 98 kN | S3 (stated), vacuum | +-2 % |
| `isp` | 362 s | S3, minimum vacuum Isp (stated) | +0/-0 |
| `engine_height` | 2400 mm | S4 (stated: height 2.4 m) — scale for S2 Fig. 2 | +-50 mm |
| `exit_printed` | 484 mm | S2 Fig. 2, scaled from S4: the printed nozzle is 89-92 px across just above the joint ring (rows 212-214), less twice the 7 mm wall (est.) — gas side at the printed exit, where the nozzle extension takes over | +-15 % |
| `joint_ring` | 570 mm | S2 Fig. 2, scaled: the joint ring between the printed chamber and the extension is 101-103 px across — drawn as the exit manifold's outside | +-15 % |
| `exit_ext` | 1058 mm | S2 Fig. 2, scaled: nozzle-extension exit 191 px (not part of the print; S5 gives 1.2 m) | +-15 % |
| `cstar` | 1810 m/s | est.: LOX/CH4 at MR 3.4 (S3), 98 % of theoretical | +-3 % |
| `contraction` | 4 - | S2 Fig. 5: chamber about 2.1 x the throat outside diameter (read as a contraction ratio near 4, between the photo's 5 and the usual 3) | +-1 |
| `eps_printed` | 7.8 - | S2 Fig. 5: exit about 2.8 x the throat (the flight nozzle extension continues past it) | +-2 |
| `cyl_len_ratio` | 2.4 - | S2 Fig. 5: cylinder about 2.4 x the throat outside diameter | +-0.3 |
| `nozzle_len_ratio` | 2 - | S2 Fig. 5: nozzle about 2.0 x the throat outside diameter | +-0.3 |
| `conv_angle` | 30 deg | S2 Fig. 5 (about 30 deg convergence) | +-8 deg |
| `hot_wall` | 1 mm | est.: liner thickness | unknown |
| `chan_h` | 3 mm | est.: methane channel height | unknown |
| `closeout` | 3 mm | est.: outer shell | unknown |
| `chan_n` | 72 count | est.: channel count | unknown |
| `chan_frac` | 0.5 - | est.: channel share of the pitch | unknown |
| `manifold_r` | 18 mm | S2 Fig. 2, scaled: the exit manifold drawn to the joint ring's outside diameter (S2: each half has an integrated manifold) | +-5 mm |
| `flange_w` | 54 mm | S2 Fig. 5: top flange about 1.3 x the chamber outside diameter (0.15 x the chamber OD wide) | +-10 mm |
| `flange_t` | 18 mm | est. | +-6 mm |
| `bolts` | 24 count | est. | +-6 |
| `throat_dia` | 173 mm | derived: printed exit (S2 Fig. 2 scaled) / sqrt(area ratio 7.8, S2 Fig. 5) | +-18 % |
| `pc` | 21.2 bar | derived check: Pc = mdot c* / At with S3's thrust and Isp; lower than the 60 bar assumed in the first pass | +-35 % |
| `eps_total` | 37 - | derived check: extension exit over the throat; S5 gives a nozzle ratio of 40 | +-35 % |

## What the evidence pins down

- two printed halves, each with an integrated manifold, welded at the middle on liner and shell (S2)
- printed exit about 484 mm and joint ring 570 mm (S2 Fig. 2 scaled from S4's 2.4 m), so a throat of about 173 mm
- outline ratios (chamber, exit, cylinder and nozzle lengths against the throat) from S2 Fig. 5

## Still guessed

- the exact scale (+-15-20 %; the scaled throat implies only about 21 bar, a check worth confirming)
- channel design, manifold positions, flange
- the injector head (S2 Fig. 5 shows two printed heads beside the chambers) is not drawn
- **Plausible, not from evidence:** IN718: S2 says the sub-scale chamber is 'one part and one material' chosen against copper-liner designs, without naming the alloy
- **Plausible, not from evidence:** 72 channels of 3.0 mm, 1 mm liner, 3 mm shell
- **Plausible, not from evidence:** manifold stations and two ports each; flange bolting; the weld land drawn as a ring at the end of the cylinder

## Model and FT-1

- Bounding box 543.5 × 593.8 × 1027.6 mm, volume 7926.8 cm³ (64920.4 g in IN718 by handbook density; 21164.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0276x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0202 (up axis x, height 543.54 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0276 (up axis x, height 543.54 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0183 (up axis y, height 593.79 mm)
- Fine features: smallest wall 0.0276 mm at 0.0276 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.107 mm at 0.0276 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall, 100 mm-long arc of the throat wall with its channels on the T3 plate

## Printing it on FT-1

The chamber (about 0.6 m across the exit manifold, 0.95 m long) is far beyond FT-1. Print a full-size 100 mm arc of the throat wall,
10 mm tall, on the T3 plate to check channel clearing, or the weld-land region of both halves to study the joint.
