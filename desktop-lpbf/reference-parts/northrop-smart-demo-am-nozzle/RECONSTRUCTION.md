# Northrop Grumman SMART Demo solid rocket motor: additively manufactured titanium nozzle structure (housing): reconstruction

SMART Demo (Solid Motor Annual Rocket Technology) is Northrop Grumman's internally funded series of solid rocket motor demonstrators, each designed, built and static-fired within about a year at Promontory, Utah. The 2023 motor carried an additively manufactured titanium structure in its nozzle; the 2025 motor an additively manufactured primary nozzle (S1, S2). The nozzle housing carries the pressure and thrust loads of the ablative liner and bolts to the motor's aft closure.

Catalog row `northrop-smart-demo-am-nozzle` in [`../catalog.md`](../catalog.md). Process AM (process not published), material Ti-6Al-4V. **Fidelity D**: the sources say only that a titanium nozzle structure (2023) and a primary nozzle (2025) were made by AM for SMART Demo static tests; the motor size is not published, so this is an envelope of a typical titanium nozzle housing for an assumed 0.5 m-class motor.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`northrop-smart-demo-am-nozzle.step`](northrop-smart-demo-am-nozzle.step), [`northrop-smart-demo-am-nozzle.stl`](northrop-smart-demo-am-nozzle.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Northrop Grumman tests rocket motor with AM nozzle](https://www.metal-am.com/northrop-grumman-tests-rocket-motor-with-am-nozzle/) (Metal AM magazine, 2025-09) | copyrighted, cited only (page refused the runner, 403; read from a search summary) | second SMART Demo static test at Promontory, Utah, with an additively manufactured primary nozzle |
| S2 | [Northrop Grumman tests new solid rocket motor (SMART Demo, 2023-12-07)](https://spacenews.com/?p=213768) (SpaceNews, 2023-12) | copyrighted, cited only (read from a search summary; 429 on fetch) | static fire on 7 December 2023 at Promontory, about half a minute; additively manufactured parts including a titanium structure in the nozzle; internally funded |
| S3 | [Northrop Grumman tests solid rocket motor](https://www.digitalengineering247.com/article/northrop-grumman-tests-solid-rocket-motor) (Digital Engineering 24/7, 2023-12) | copyrighted, cited only (search summary) | nozzle structure components and long-lead tooling made by AM; developed in under a year; lead times cut 75 % across the demo's technologies |
| S4 | [Solid Motor Annual Rocket Technology (SMART) Demonstrator](https://northropgrumman.com/space/smart-demo) (Northrop Grumman, 2025) | copyrighted, cited only | annual design-build-test series; additively manufactured motor components and tooling |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. No size is published. A 530 mm (21 in) tactical-class motor is assumed, with a 110 mm throat, area ratio 12 and
   a conical exit cone (17 deg) for a sea-level static test.
2. The titanium housing is drawn 4 mm thick outside an assumed ablative liner (18 mm at the throat, 7 mm at the
   exit), with an attach flange at the entry and an exit ring. All estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `motor_dia` | 530 mm | est.: a 21 in tactical-class motor; the SMART Demo motor's size is not published | unknown (could be 0.3-1.3 m) |
| `throat_dia` | 110 mm | est.: about 0.2 x the motor diameter | +-40 % |
| `eps` | 12 - | est.: sea-level static-test nozzle | +-5 |
| `entry_dia` | 291.5 mm | est.: 0.55 x motor diameter at the aft-closure joint | +-20 % |
| `conv_half_angle` | 35 deg | est. | +-10 deg |
| `exit_half_angle` | 17 deg | est.: conical exit cone | +-5 deg |
| `liner_throat` | 18 mm | est.: ablative / throat insert thickness at the throat (not part of the print) | +-8 |
| `liner_exit` | 7 mm | est.: liner thickness at the exit | +-4 |
| `shell_t` | 4 mm | est.: titanium housing wall | +-2 |
| `flange_t` | 16 mm | est.: attach flange to the aft closure | +-5 |
| `flange_w` | 30 mm | est. | +-10 |
| `flange_bolts` | 24 count | est. | +-8 |
| `bolt_hole` | 10.5 mm | est.: M10 clearance | +-2 |

## What the evidence pins down

- an additively manufactured titanium structure in the nozzle (S2, 2023) and an additively manufactured primary nozzle (S1, 2025), both on static tests at Promontory, Utah
- 7 December 2023 static fire of about 30 s (S2)

## Still guessed

- every dimension (scale unknown within about a factor of two)
- the AM process
- the liner, throat insert and any flex seal are not drawn
- **Plausible, not from evidence:** the whole size: motor diameter 530 mm, throat 110 mm, area ratio 12 (all assumed)
- **Plausible, not from evidence:** a conical convergent-divergent titanium housing outside an ablative liner (drawn as the void it fills)
- **Plausible, not from evidence:** attach flange with 24 M10 bolts and an exit ring (any stiffening ribs or lattice are not drawn)
- **Plausible, not from evidence:** Ti-6Al-4V: S2 says titanium only

## Model and FT-1

- Bounding box 420.5 × 419.4 × 593.5 mm, volume 2751.2 cm³ (12187.6 g in Ti-6Al-4V by handbook density; 7345.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0359x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0263 (up axis y, height 418.19 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0359 (up axis y, height 418.19 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0296 (up axis x, height 419.36 mm)
- Fine features: smallest wall 0.144 mm at 0.0359 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.377 mm at 0.0359 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall arc of the throat housing (about 170 mm across) on the T3 plate, cut to 100 mm

## Printing it on FT-1

At about 400 mm across and 600 mm long the assumed housing is far beyond FT-1. A full-size 100 mm arc of the
throat housing, 10 mm tall, fits the T3 plate; titanium is not an FT-1 alloy, so 316L or AlSi10Mg stand in for a
geometry check.
