# BYU recoater bench tests: report

> **SYNTHETIC EXAMPLE.** Every number below comes from `example/make_example.py`'s made-up data. It shows the report's layout and marks. Nothing here was measured.

Written by `analyze.py` from `example/data`. Marks are the README's (draft of Dec 18, 2026).

## T0: the indicator's floor

| stage | run | n | sigma (um) | range (um) | floor used (um) | result |
|---|---|---:|---:|---:|---:|---|
| none | SYN-T0 | 20 | 0.50 | 1.0 | 0.50 | PASS |

Pass: sigma <= 0.5 um, or, for a 1 um indicator, every read on two adjacent digits (SYN-T0: yes). The floor used for T1 is the larger of sigma and the resolution over sqrt(12) (runs.csv resolution_um).

## T1: blade-height repeatability

![T1: each stroke's reading minus its point's mean](t1.png)

### zaber, run SYN-zaber-26 (26/26 mm/s; floor 0.50 um)

| point | n | height | sigma | sigma, floor removed | range | max dev | last 5 - first 5 | master drift | sigma <= 1.5 | all within +-5 | goal +-3 | drift <= 2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| L | 20 | -13.0 | 1.01 | 0.87 | 4.0 | 2.2 | -0.2 | 0.3 | PASS | PASS | met | PASS |
| C | 20 | 16.3 | 0.85 | 0.69 | 3.0 | 1.9 | +0.6 | 1.0 | PASS | PASS | met | PASS |
| R | 20 | -8.4 | 0.55 | 0.23 | 2.0 | 1.1 | +0.4 | 1.0 | PASS | PASS | met | PASS |
| E1 | 20 | 5.1 | 0.69 | 0.47 | 3.0 | 1.5 | +0.6 | 0.7 | PASS | PASS | met | PASS |
| E2 | 20 | 26.7 | 0.66 | 0.42 | 2.0 | 1.3 | +1.0 | 0.0 | PASS | PASS | met | PASS |

- **Run verdict: PASS** (every point's sigma, deviation and drift marks, and every point run: L, C, R, E1, E2, 20 strokes each). Height is the target's mean minus the master's (the raw mean where no master was read), in um.
- Straightness (point C against the line through L and R): +26.9 um. Recorded, not a mark.
- Roll check: blade end E2 minus E1, +21.6 um (master-referenced). Recorded.

### byu, run SYN-byu-40 (40/104 mm/s; floor 0.50 um)

| point | n | height | sigma | sigma, floor removed | range | max dev | last 5 - first 5 | master drift | sigma <= 1.5 | all within +-5 | goal +-3 | drift <= 2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| L | 20 | -19.4 | 1.10 | 0.97 | 3.0 | 1.6 | +1.2 | 0.0 | PASS | PASS | met | PASS |
| C | 20 | -16.0 | 1.08 | 0.95 | 5.0 | 3.0 | +0.8 | 0.0 | PASS | PASS | met | PASS |
| R | 20 | -19.0 | 1.24 | 1.13 | 5.0 | 3.2 | +0.4 | 0.3 | PASS | PASS | not met | PASS |
| E1 | 20 | -20.8 | 0.94 | 0.80 | 3.0 | 1.6 | +0.2 | 0.7 | PASS | PASS | met | PASS |
| E2 | 20 | -10.0 | 0.83 | 0.66 | 3.0 | 1.8 | +0.8 | 0.3 | PASS | PASS | met | PASS |

- **Run verdict: PASS** (every point's sigma, deviation and drift marks, and every point run: L, C, R, E1, E2, 20 strokes each). Height is the target's mean minus the master's (the raw mean where no master was read), in um.
- Straightness (point C against the line through L and R): +3.2 um. Recorded, not a mark.
- Roll check: blade end E2 minus E1, +10.8 um (master-referenced). Recorded.

### byu, run SYN-byu-26 (26/26 mm/s; floor 0.50 um)

| point | n | height | sigma | sigma, floor removed | range | max dev | last 5 - first 5 | master drift | sigma <= 1.5 | all within +-5 | goal +-3 | drift <= 2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| L | 20 | -20.1 | 0.69 | 0.47 | 2.0 | 1.1 | +0.4 | 0.0 | PASS | PASS | met | PASS |
| C | 20 | -16.1 | 0.89 | 0.74 | 4.0 | 2.2 | +0.4 | 0.7 | PASS | PASS | met | PASS |
| R | 20 | -18.9 | 0.79 | 0.60 | 3.0 | 1.8 | +0.4 | 0.3 | PASS | PASS | met | PASS |
| E1 | 20 | -21.3 | 0.89 | 0.73 | 3.0 | 1.5 | +0.6 | -0.3 | PASS | PASS | met | PASS |
| E2 | 20 | -9.6 | 0.85 | 0.69 | 3.0 | 1.9 | +0.0 | 0.7 | PASS | PASS | met | PASS |

- **Run verdict: PASS** (every point's sigma, deviation and drift marks, and every point run: L, C, R, E1, E2, 20 strokes each). Height is the target's mean minus the master's (the raw mean where no master was read), in um.
- Straightness (point C against the line through L and R): +3.4 um. Recorded, not a mark.
- Roll check: blade end E2 minus E1, +11.8 um (master-referenced). Recorded.

### byu, run SYN-byu-40-postT2 (40/104 mm/s; floor 0.50 um)

| point | n | height | sigma | sigma, floor removed | range | max dev | last 5 - first 5 | master drift | sigma <= 1.5 | all within +-5 | goal +-3 | drift <= 2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| L | 20 | -18.4 | 1.05 | 0.92 | 3.0 | 1.6 | +1.0 | 0.0 | PASS | PASS | met | PASS |
| C | 20 | -13.8 | 1.14 | 1.02 | 4.0 | 2.4 | +0.4 | 0.3 | PASS | PASS | met | PASS |
| R | 20 | -17.9 | 1.10 | 0.98 | 4.0 | 2.1 | +1.0 | 0.3 | PASS | PASS | met | PASS |
| E1 | 20 | -19.7 | 1.03 | 0.89 | 4.0 | 2.0 | +0.4 | 0.7 | PASS | PASS | met | PASS |
| E2 | 20 | -7.7 | 0.83 | 0.66 | 3.0 | 1.5 | +0.2 | 1.0 | PASS | PASS | met | PASS |

- **Run verdict: PASS** (every point's sigma, deviation and drift marks, and every point run: L, C, R, E1, E2, 20 strokes each). Height is the target's mean minus the master's (the raw mean where no master was read), in um.
- Straightness (point C against the line through L and R): +4.3 um. Recorded, not a mark.
- Roll check: blade end E2 minus E1, +12.0 um (master-referenced). Recorded.

### byu, run SYN-byu-dose (40/104 mm/s; floor 0.50 um)

| point | n | height | sigma | sigma, floor removed | range | max dev | last 5 - first 5 | master drift | sigma <= 1.5 | all within +-5 | goal +-3 | drift <= 2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| C | 20 | -16.4 | 1.00 | 0.86 | 4.0 | 2.4 | +0.0 | 0.0 | PASS | PASS | met | PASS |

- **Run verdict: PASS** (every point's sigma, deviation and drift marks, and every point run: C, 20 strokes each). Height is the target's mean minus the master's (the raw mean where no master was read), in um.

### byu, run SYN-byu-dose-bench (no stage moves; floor 0.50 um)

| point | n | height | sigma | sigma, floor removed | range | max dev | last 5 - first 5 | master drift | sigma <= 1.5 | all within +-5 | goal +-3 | drift <= 2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| C | 20 | -16.0 | 0.95 | 0.81 | 4.0 | 2.2 | -0.2 | -0.3 | PASS | PASS | met | PASS |

- **Run verdict: PASS** (every point's sigma, deviation and drift marks, and every point run: C, 20 strokes each). Height is the target's mean minus the master's (the raw mean where no master was read), in um.

### byu, run SYN-byu-dose-bench-3000 (no stage moves; floor 0.50 um)

| point | n | height | sigma | sigma, floor removed | range | max dev | last 5 - first 5 | master drift | sigma <= 1.5 | all within +-5 | goal +-3 | drift <= 2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| C | 20 | -17.3 | 1.14 | 1.02 | 5.0 | 3.2 | -1.4 | 0.3 | PASS | PASS | not met | PASS |

- **Run verdict: PASS** (every point's sigma, deviation and drift marks, and every point run: C, 20 strokes each). Height is the target's mean minus the master's (the raw mean where no master was read), in um.

## T1b: the arm and the breakaway

| stage | run | stiffness at the blade (um/N) | release along x (N) | tip (N) | vibration move (um) | re-seats: n, max dev, sigma (um) | release 2-20 N | tip >= 2 N | vibration <= 5 um | re-seat <= +-5 um |
|---|---|---:|---|---:|---|---|---|---|---|---|
| zaber | SYN-zaber-t1b | 18.7 | - | - | - | - | not run | not run | not run | not run |
| byu | SYN-byu-t1b | 12.5 | 2.9-3.8 (10 pulls) | 3.1 | -1.0 to +2.0 (5 runs) | 10, 4.3, 2.16 | PASS | PASS | PASS | PASS |

- Stiffness is recorded, not a mark: flagged above 25 um/N. Model: about 12 um/N for the BYU T3 arm and 10 for the Ø40's (out/arm_fe.md, with the seat); 16.8 and 11.0 for the hopper on the Zaber's upright with its carriage rigid (bed-recoater FE). The Zaber runs the stiffness check only.

**Dosing run** (T1 at point C with the vibrator's dose at the left park before each stroke, as in FT-1; the seat opens at every dose (model, out/seat_statics.md), so this measures how it comes back): T1's marks apply.
- SYN-byu-dose, point C: sigma 1.00 um, max dev 2.4 um, drift +0.0 um: PASS
- SYN-byu-dose-bench, point C: sigma 0.95 um, max dev 2.2 um, drift -0.2 um: PASS
- SYN-byu-dose-bench-3000, point C: sigma 1.14 um, max dev 3.2 um, drift -1.4 um: PASS

## T2: endurance in powder (BYU stage)

![T2: home edge and stroke current](t2.png)

| run | strokes | alarms | worst home edge (mm) | current rise | 3000 strokes | no alarm | edge <= 0.1 mm | rise <= 20 % |
|---|---:|---:|---:|---:|---|---|---|---|
| SYN-T2 | 3000 | 0 | 0.013 | +8.1 % | PASS | PASS | PASS | PASS |

**Heights against a baseline** (T1 after T2, and T1b's bench check after 3,000 doses: each point's height against the run named as its baseline in runs.csv):

| run | baseline | point | change (um) | by | <= 5 um |
|---|---|---|---:|---|---|
| SYN-byu-40-postT2 | SYN-byu-40 | L | +0.9 | master | PASS |
| SYN-byu-40-postT2 | SYN-byu-40 | C | +2.2 | master | PASS |
| SYN-byu-40-postT2 | SYN-byu-40 | R | +1.1 | master | PASS |
| SYN-byu-40-postT2 | SYN-byu-40 | E1 | +1.1 | master | PASS |
| SYN-byu-40-postT2 | SYN-byu-40 | E2 | +2.4 | master | PASS |
| SYN-byu-dose-bench-3000 | SYN-byu-dose-bench | C | -1.4 | master | PASS |

## T3: the box with the stage inside

![T3: O2, water and pressure through the purge, idle and hold](t3.png)

| run | stage | to 1000 ppm (min) | to 100 ppm (min) | idle floor (ppm) | floor slope (ppm/min) | water, end of purge (ppmv) | hold O2 (ppm/min) | hold pressure (mbar/min) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | none | 4.14 | 15.97 | 230 | 2.41 | 301 | 1.21 | -0.060 |
| B | byu | 5.39 | 22.40 | 266 | 3.00 | 263 | 1.52 | -0.080 |
| C | zaber | 4.60 | 18.43 | 247 | 2.67 | 287 | 1.26 | -0.070 |

**Run B (byu) against A:**

| mark | value | result |
|---|---|---|
| time to 1000 ppm <= A + 1 min and <= 1.3 x A | 5.39 vs 4.14 min | **FAIL** |
| idle floor <= A + 50 ppm and < 500 ppm | 266 vs 230 ppm | PASS |
| hold O2 rise <= 1.5 x A (A taken as at least 1 ppm/min) | 1.52 vs 1.21 ppm/min | PASS |
| water at 16.0 min (the shorter purge's end) <= A + 0.25 %RH (77 ppmv) | 341 vs 301 ppmv | PASS |

**Run C (zaber) against A:**

| mark | value | result |
|---|---|---|
| time to 1000 ppm <= A + 1 min and <= 1.3 x A | 4.60 vs 4.14 min | PASS |
| idle floor <= A + 50 ppm and < 500 ppm | 247 vs 230 ppm | PASS |
| hold O2 rise <= 1.5 x A (A taken as at least 1 ppm/min) | 1.26 vs 1.21 ppm/min | PASS |
| water at 16.0 min (the shorter purge's end) <= A + 0.25 %RH (77 ppmv) | 321 vs 301 ppmv | PASS |

**Seal check on the bench pot** (proposed mark: the turning seal adds <= 0.02 mbar L/s):

| run | shaft (rpm) | pot (L) | decay (mbar/min) | leak (mbar L/s) | result |
|---|---:|---:|---:|---:|---|
| blank | 0 | 1.00 | -0.052 | 0.0009 | n/a |
| still | 0 | 1.00 | -0.119 | 0.0020 | n/a |
| turning | 620 | 1.00 | -0.447 | 0.0074 | PASS |

![Seal check](seal.png)

## Decision sheet

| test | BYU stage | Zaber X-LSM150A |
|---|---|---|
| T0 indicator floor | PASS | (same indicator) |
| T1 blade height, clean (BYU at 40 and 26 mm/s, the Zaber at 26; every point, 20 strokes) | PASS | PASS |
| T1b arm and breakaway (release, tip, vibration, re-seat) | PASS | stiffness only |
| T1b dosing run: T1's marks at C with a dose before each stroke | PASS | - |
| T2 endurance in powder | PASS | not run (no powder on the Zaber) |
| T1 after T2: every point within T1's marks, heights moved <= 5 um | PASS | - |
| T1b's bench seat: 20 doses within T1's marks before and after 3,000 more, moved <= 5 um | PASS | - |
| T3 purge, idle floor, hold, water (B against A) | **FAIL** | PASS |
| Seal check on the pot (proposed mark) | PASS | - |

**Rule:** return the Zaber only if the BYU stage passes T1, T1b, T2 (with T1 after it) and T3 by Tue Jan 19; open the eBay return by Wed Jan 20 (any return by Fri Jan 22; the window closes about Jan 29: read the date off the order). Otherwise keep the Zaber.

**From these data: the BYU stage has not passed every gate: keep the Zaber.**
