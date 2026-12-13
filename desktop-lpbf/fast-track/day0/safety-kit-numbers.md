# Safety-equipment numbers at 300 W (`safety_kit.py`)

Inputs: IPG YLR-300-AC (parts.csv L1v1), 300 W CW at 1070 nm, M² 1.1, 5 mm collimated beam (1/e²), f = 254 mm; MPE and method as [`lso_numbers.py`](lso_numbers.py) (ANSI Z136.1 via the NIU manual). Beam sizes for EN 207 are the 1/e (63 % power) diameters, 1/e² ÷ √2. The eyewear is Thorlabs LG1 (NoIR YG3 filter, read 2026-12-12): OD 7+ and D LB6 + IRM LB7 at >950–1080 nm, 59 % visible light transmission. Estimates for the LSO; the LSO's evaluation decides.

## A. Optical density (ANSI Z136.1)

| Exposure | OD needed | LG1 | LG1 enough? |
|---|---|---|---|
| direct beam, 300 W | 5.19 (>= 5.2) | 7+ (margin 1.8) | yes |
| specular off bare Al, 0.9 x 300 W | 5.15 (>= 5.2) | 7+ (margin 1.9) | yes |
| 10 % (30 W, the floor) | 4.19 (>= 4.2) | 7+ (margin 2.8) | yes |
| 1 % (3 W) | 3.19 (>= 3.2) | 7+ (margin 3.8) | yes |
| direct beam, 400 W (L1, for comparison) | 5.32 (>= 5.4) | 7+ (margin 1.7) | yes |

## B. EN 207 damage rating for CW light (scale number D LBn: the filter and frame hold 10^(n+1) W/m² for 5 s; Thorlabs quotes 10 s)

| Beam at the eyewear | 1/e diameter | Power density (W/m²) | Needed | LG1 (D LB6) enough? |
|---|---|---|---|---|
| collimated 5 mm beam (scan head off), 300 W | 3.5 mm | 3.06e+07 | D LB7 | NO |
| collimated 5 mm beam at 10 % (30 W) | 3.5 mm | 3.06e+06 | D LB6 | yes |
| collimated 5 mm beam at 1 % (3 W) | 3.5 mm | 3.06e+05 | D LB5 | yes |
| 300 W, 0.1 m past the f-theta's focus | 1.4 mm | 1.97e+08 | D LB8 | NO |
| 300 W, 0.2 m past the f-theta's focus | 2.8 mm | 4.93e+07 | D LB7 | NO |
| 300 W, 0.3 m past the f-theta's focus | 4.2 mm | 2.19e+07 | D LB7 | NO |
| 300 W, 0.5 m past the f-theta's focus | 7.0 mm | 7.89e+06 | D LB6 | yes |
| 300 W, 1.0 m past the f-theta's focus | 13.9 mm | 1.97e+06 | D LB6 | yes |
| 300 W, 2.0 m past the f-theta's focus | 27.8 mm | 4.93e+05 | D LB5 | yes |

- **LG1's D LB6 covers the collimated beam up to 98 W**, and the full 300 W once the beam is **0.44 m** or more past the f-theta's focus.
- So LG1 is rated for the diverging beam past the lens at a working distance, for diffuse and specular light, and for the collimated beam up to 98 W.
- It is not rated for the collimated beam at full power. None of the 1 µm eyewear read on 2026-12-12 is rated above D LB6 at 1070 nm (NoIR YG3, which is Thorlabs LG1 and Newport N-YG3-34; Laservision P1M02; MSE LSADY-3A, OD 8+; issue 386's reads). The rule that follows (2026-12-13, [`safety-equipment.md`](safety-equipment.md) §2): **with the box open or the beam tube off, the guide laser only.** Every step above it runs in the closed, interlocked box. This replaces #412's "30 W at most" with the path open: `ftctl`'s floor on the 400 W L1 is 40 W, and nothing in the plan needs power with the box open.

## C. What a barrier sees (300 W)

| Beam at the barrier | 1/e² diameter | Average (W/cm²) | Peak (W/cm²) |
|---|---|---:|---:|
| direct 300 W beam, 0.5 m past the focus | 10 mm | 394 | 789 |
| direct 300 W beam, 1.0 m past the focus | 20 mm | 99 | 197 |
| direct 300 W beam, 1.5 m past the focus | 30 mm | 44 | 88 |
| direct 300 W beam, 2.0 m past the focus | 39 mm | 25 | 49 |
| direct 300 W beam, 3.0 m past the focus | 59 mm | 11 | 22 |
| direct 300 W beam, 5.0 m past the focus | 98 mm | 4 | 8 |
| collimated 5 mm beam (scan head off), any distance in the room | 5 mm | 1,528 | 3,056 |
| collimated beam at 10 % (30 W) | 5 mm | 153 | 306 |

| Diffuse reflection off powder or a matte plate (ρ 0.5), normal viewing | 300 W | vs MPE 5 mW/cm² |
|---|---:|---|
| at 0.5 m | 19.10 mW/cm² | above the MPE |
| at 1.0 m | 4.77 mW/cm² | below the MPE |
| at 2.0 m | 1.19 mW/cm² | below the MPE |
| at 3.0 m | 0.53 mW/cm² | below the MPE |

- A window, film or panel that should leave Class 1 behind it with the full beam on it needs OD ≥ 5.2 at 1070 nm **and** must survive the beam: the OD alone says nothing about burn-through.
- **(a) Curtain at the strip doors, 2–5 m from the machine:** 4–25 W/cm² average (8–49 peak) from the direct beam past the lens; 1,528 W/cm² average from the collimated beam, which no curtain holds for long. Diffuse light is below the MPE there.
- **(b) Portable barrier at the bench, 0.5–1.5 m away:** 44–394 W/cm² average (88–789 peak). The barrier must be rated for this at our beam size, not only at a 1 mm test spot.
- **(c) Film on the clear strips:** sees only diffuse light in normal work (below the MPE beyond about 1 m). Clear PVC passes 1070 nm light, so a film that blocks it absorbs the whole beam, at the irradiances in (a), and none of the films read has a damage rating. So (c) is not a Class 4 barrier.

## D. Those beams against the barriers' ratings

EN 12254 holds a screen to its rating for 100 s with a 1 mm (1/e) beam. A wider beam is harder on a screen than its irradiance says, so the irradiance over the 1/e area is multiplied by F(d) = d^1.2233 (d in mm, 1–15 mm; Gappenach et al. 2015, [doi:10.1515/aot-2015-0043](https://doi.org/10.1515/aot-2015-0043)), then compared with the rating. F(d) was fitted on eyewear plastics; using it for fabrics and panels is our estimate, and the makers' test reports at our beam sizes decide.

| Beam at the barrier | 1/e diameter | W/cm² over the 1/e area | × F(d): 1 mm equivalent | D AB6 panels, curtain | LSI curtain | Phillips Rigid |
|---|---:|---:|---:|---|---|---|
| 300 W, f-theta beam at the service ring, back panel (0.86 m) | 12.0 mm | 267 | 5,555 | **exceeds** | **exceeds** | holds |
| 300 W, f-theta beam at the service ring, right and front panels (1.63 m) | 22.7 mm | 74 | 2,038 | holds | holds | holds |
| 300 W, f-theta beam at the service ring, left panel (2.14 m) | 29.8 mm | 43 | 1,182 | holds | holds | holds |
| 300 W, f-theta beam at the strip doors (option a) (2.63 m) | 36.6 mm | 29 | 783 | holds | holds | holds |
| 300 W, collimated beam (scan head off), any distance | 3.5 mm | 3,056 | 14,323 | **exceeds** | **exceeds** | holds |
| 30 W, f-theta beam at the service ring, back panel (0.86 m) | 12.0 mm | 27 | 555 | holds | holds | holds |
| 30 W, f-theta beam at the service ring, right and front panels (1.63 m) | 22.7 mm | 7 | 204 | holds | holds | holds |
| 30 W, f-theta beam at the service ring, left panel (2.14 m) | 29.8 mm | 4 | 118 | holds | holds | holds |
| 30 W, f-theta beam at the strip doors (option a) (2.63 m) | 36.6 mm | 3 | 78 | holds | holds | holds |
| 30 W, collimated beam (scan head off), any distance | 3.5 mm | 306 | 1,432 | holds | holds | holds |

Ratings as 1 mm equivalents: Laservision BFS and Newport PLSP panels, Thorlabs LPCP curtain (EN 12254 D AB6): 2,500 W/cm²; Laser Safety Industries 2,250 W/cm² curtain: 2,250 W/cm²; Phillips LaserEdge Rigid (30 kW/cm² at 3 mm for 100 s): 115,023 W/cm².

- **At 30 W (the YLR-300's 10 % floor) every barrier read holds every case**, and at 40 W (the L1's floor, 1,910 W/cm² for the collimated beam) too. At 300 W only the rigid Phillips panels hold the collimated beam, and the D AB6 panels and curtains hold the f-theta beam only from 1.5 m past the focus.
- Since 2026-12-13 the kit has no barrier: **with the box open or the beam tube off, the guide laser only; every step above it runs with the machine closed and interlocked** (Class 1), as the calorimetric power check (parts.csv L9) does. The panels and curtain here are the LSO's fallbacks (S9a, S9b; [`safety-equipment.md`](safety-equipment.md) §4), sized for a step the LSO approves at the 40 W floor.

