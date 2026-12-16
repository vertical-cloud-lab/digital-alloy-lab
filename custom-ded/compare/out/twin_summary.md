# twin.py output

400 simulated years a scenario, seed 469, 250 working days. Medians with P10-P90 in brackets unless a column says mean (runs, lots, kg, people-hours a year are means). Calendar rows count the first 250 working days (about a year) from the order, with each machine starting on its sampled first-part date. Dollars exclude the machines, spares and labor. Every input is in `twin.py` with its source or the label estimate.

| Scenario | DED available | LPBF available | Atomizer runs a week | Good lots a week | Runs a year, Cu / Al | Compositions screened a year | of them on the DED | of them on the LPBF | Working days to 40 compositions | Powder fed or used, kg | Atomizer charge, kg | Consumables, argon and powder, $ a composition | of which argon, $ | People-hours a year | People-hours a composition |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A. Cu DED alone | 54% (43%-65%) |  | 0.7 | 0.40 | 33 / 0 | 539 (428-602) | 539 (428-602) |  | 23 (20-30) | 32.6 | 33.0 | 53 (44-66) | 21 (15-30) | 1822 | 3.5 (3.2-3.8) |
| B. Al LPBF alone |  | 59% (49%-71%) | 2.1 | 0.79 | 0 / 107 | 33 (17-50) |  | 33 (17-50) | 210; reached in 29% of years | 2.8 | 32.0 | 769 (526-1340) | 372 (244-660) | 937 | 28.4 (20.7-48.5) |
| C. Both, sharing the atomizer (DED interlocked with it) | 54% (43%-65%) | 59% (49%-71%) | 2.4 | 1.02 | 30 / 88 | 556 (408-648) | 528 (386-619) | 26 (13-45) | 19 (16-32) | 33.8 | 56.4 | 88 (72-111) | 38 (27-55) | 2575 | 4.7 (4.3-5.3) |
| C2. Both, DED on its own circuit (new 208 V or 45 kVA) | 54% (43%-65%) | 59% (49%-71%) | 2.4 | 1.03 | 32 / 86 | 580 (450-659) | 551 (419-630) | 26 (13-44) | 19 (15-27) | 35.5 | 57.6 | 86 (71-105) | 37 (26-52) | 2636 | 4.6 (4.3-5.2) |
| A+. Cu DED alone, with the reliability changes | 83% (76%-89%) |  | 0.7 | 0.44 | 37 / 0 | 585 (524-629) | 585 (524-629) |  | 22 (19-27) | 36.3 | 36.6 | 52 (43-64) | 21 (15-30) | 1965 | 3.4 (3.2-3.7) |
| B+. Al LPBF alone, with the reliability changes |  | 85% (77%-90%) | 2.4 | 0.89 | 0 / 118 | 38 (19-58) |  | 38 (19-58) | 203; reached in 46% of years | 3.2 | 35.5 | 752 (506-1298) | 360 (234-635) | 994 | 26.6 (18.9-45.3) |
| Ai. Cu DED alone, interlocked with the atomizer | 54% (43%-65%) |  | 0.7 | 0.40 | 33 / 0 | 538 (419-602) | 538 (419-602) |  | 23 (20-31) | 32.6 | 32.9 | 53 (44-65) | 21 (15-30) | 1818 | 3.5 (3.2-3.8) |
| Bb. Al LPBF alone, fed blended bought powder (sensitivity, no atomizer) |  | 59% (49%-71%) | 0.0 | 0.00 | 0 / 0 | 158 (120-194) |  | 158 (120-194) | 63 (44-88) | 4.5 | 0.0 | 154 (124-195) | 105 (75-145) | 1062 | 6.8 (6.4-7.3) |
| Bh. Al LPBF alone, Al runs at the high-yield case (sensitivity) |  | 59% (49%-71%) | 2.1 | 0.77 | 0 / 104 | 38 (21-53) |  | 38 (21-53) | 205; reached in 46% of years | 5.5 | 31.1 | 676 (478-1106) | 338 (216-556) | 945 | 24.8 (18.5-39.9) |
| Af. Cu DED alone, half the characterization hours (sensitivity) | 54% (43%-65%) |  | 0.9 | 0.55 | 45 / 0 | 790 (588-938) | 790 (588-938) |  | 16 (13-25) | 47.0 | 45.5 | 50 (42-62) | 20 (14-29) | 1667 | 2.2 (1.9-2.5) |
| C40. Both, with 40 h a week of people (no third person; sensitivity) | 54% (43%-65%) | 59% (49%-71%) | 2.2 | 0.91 | 19 / 91 | 319 (261-374) | 290 (237-352) | 26 (12-40) | 38 (28-49) | 21.0 | 46.6 | 123 (96-153) | 52 (36-76) | 1892 | 6.0 (5.2-6.8) |
| C5. Both, atomizer at up to 5 runs a week (sensitivity) | 54% (43%-65%) | 59% (49%-71%) | 3.5 | 1.41 | 24 / 149 | 447 (338-541) | 399 (289-506) | 46 (24-68) | 27 (18-36) | 28.4 | 69.3 | 129 (100-174) | 57 (39-87) | 2694 | 6.1 (5.2-7.2) |
| Calendar: Cu DED alone, from the order | 56% (37%-69%) |  | 0.3 | 0.17 | 14 / 0 | 183 (78-275) | 183 (78-275) |  | 184 (147-229) | 11.8 | 14.2 | 70 (53-95) | 24 (17-36) | 643 | 3.6 (3.3-4.2) |
| Calendar: Al LPBF alone, from the order |  | 60% (47%-71%) | 1.7 | 0.65 | 0 / 87 | 27 (14-40) |  | 27 (14-40) | 228; reached in 10% of years | 2.2 | 26.0 | 781 (530-1389) | 382 (240-680) | 764 | 28.4 (20.9-48.7) |
| Calendar: both, LPBF first then DED | 56% (31%-73%) | 60% (47%-71%) | 1.8 | 0.70 | 7 / 82 | 114 (29-208) | 87 (0-183) | 25 (12-38) | 211; reached in 82% of years | 8.2 | 31.5 | 243 (143-755) | 108 (60-332) | 1056 | 9.4 (6.4-25.4) |
| Calendar: both, DED first then LPBF | 56% (37%-69%) | 62% (39%-78%) | 0.6 | 0.30 | 12 / 19 | 184 (81-294) | 179 (78-285) | 5 (0-13) | 184 (147-229) | 12.1 | 18.1 | 91 (71-124) | 33 (22-50) | 806 | 4.3 (3.7-5.1) |

DED pads a full machine-day at the sampled catchment: 32 (24-39); the lab-fit model gives 32 at 50 %.
LPBF compositions dropped after 3 runs short of 15 g (B, mean a year): 16.1.

Where the people-hours go (mean): A: atomizer 11%, printing 6%, characterization 77%, repairs 6%; B: atomizer 68%, printing 12%, characterization 9%, repairs 11%; C: atomizer 28%, printing 8%, characterization 56%, repairs 9%.

## Compact table (as in the README)

| Scenario | Compositions a year | on the DED | on the LPBF | Good atomizer lots a week | Powder used, kg | $ a composition | of which argon | People-hours a composition |
|---|---|---|---|---|---|---|---|---|
| A. Cu DED alone | 539 (428-602) | 539 |  | 0.40 | 32.6 | 53 (44-66) | 21 | 3.5 (3.2-3.8) |
| B. Al LPBF alone | 33 (17-50) |  | 33 (17-50) | 0.79 | 2.8 | 769 (526-1,340) | 372 | 28.4 (20.7-48.5) |
| C. Both, sharing the atomizer, DED interlocked with it | 556 (408-648) | 528 | 26 (13-45) | 1.02 | 33.8 | 88 (72-111) | 38 | 4.7 (4.3-5.3) |
| C2. Both, DED on its own circuit | 580 (450-659) | 551 | 26 (13-44) | 1.03 | 35.5 | 86 (71-105) | 37 | 4.6 (4.3-5.2) |
| A+. Cu DED with PR 294's reliability changes | 585 (524-629) | 585 |  | 0.44 | 36.3 | 52 (43-64) | 21 | 3.4 (3.2-3.7) |
| B+. Al LPBF with the reliability changes | 38 (19-58) |  | 38 (19-58) | 0.89 | 3.2 | 752 (506-1,298) | 360 | 26.6 (18.9-45.3) |
| Bb. LPBF on blended bought powder (sensitivity) | 158 (120-194) |  | 158 (120-194) | 0.00 | 4.5 | 154 (124-195) | 105 | 6.8 (6.4-7.3) |
| Bh. LPBF, every Al run at the high-yield case (sensitivity) | 38 (21-53) |  | 38 (21-53) | 0.77 | 5.5 | 676 (478-1,106) | 338 | 24.8 (18.5-39.9) |
| Af. Cu DED alone, half the characterization hours (sensitivity) | 790 (588-938) | 790 |  | 0.55 | 47.0 | 50 (42-62) | 20 | 2.2 (1.9-2.5) |
| C40. Both, 40 h a week of people (sensitivity) | 319 (261-374) | 290 | 26 (12-40) | 0.91 | 21.0 | 123 (96-153) | 52 | 6.0 (5.2-6.8) |
| C5. Both, atomizer up to 5 runs a week (sensitivity) | 447 (338-541) | 399 | 46 (24-68) | 1.41 | 28.4 | 129 (100-174) | 57 | 6.1 (5.2-7.2) |
| First year from the order: DED alone | 183 (78-275) | 183 |  | 0.17 | 11.8 | 70 (53-95) | 24 | 3.6 (3.3-4.2) |
| First year from the order: LPBF alone | 27 (14-40) |  | 27 (14-40) | 0.65 | 2.2 | 781 (530-1,389) | 382 | 28.4 (20.9-48.7) |
| First year from the order: LPBF, then DED | 114 (29-208) | 87 | 25 (12-38) | 0.70 | 8.2 | 243 (143-755) | 108 | 9.4 (6.4-25.4) |
| First year from the order: DED, then LPBF | 184 (81-294) | 179 | 5 (0-13) | 0.30 | 12.1 | 91 (71-124) | 33 | 4.3 (3.7-5.1) |
