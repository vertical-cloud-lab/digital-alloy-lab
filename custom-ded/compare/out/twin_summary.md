# twin.py output

400 simulated years a scenario, seed 469, 250 working days. Medians with P10-P90 in brackets unless a column says mean (runs, lots, kg, people-hours a year are means). Calendar rows count the first 250 working days (about a year) from the order, with each machine starting on its sampled first-part date. Dollars exclude the machines, spares and labor. Every input is in `twin.py` with its source or the label estimate.

| Scenario | DED available | LPBF available | Atomizer runs a week | Good lots a week | Runs a year, Cu / Al | Compositions screened a year | of them on the DED | of them on the LPBF | Working days to 40 compositions | Powder fed or used, kg | Atomizer charge, kg | Consumables, argon and powder, $ a composition | of which argon, $ | People-hours a year | People-hours a composition |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A. Cu DED alone | 54% (43%-65%) |  | 0.6 | 0.39 | 32 / 0 | 506 (417-550) | 506 (417-550) |  | 25 (21-31) | 31.2 | 31.9 | 72 (61-87) | 29 (21-42) | 1880 | 3.8 (3.6-4.1) |
| B. Al LPBF alone |  | 59% (49%-71%) | 2.1 | 0.79 | 0 / 107 | 33 (17-50) |  | 33 (17-50) | 210; reached in 29% of years | 2.8 | 32.0 | 769 (526-1340) | 372 (244-660) | 937 | 28.4 (20.7-48.5) |
| C. Both, sharing the atomizer (DED interlocked with it) | 54% (43%-65%) | 59% (49%-71%) | 2.4 | 1.03 | 32 / 86 | 567 (464-622) | 538 (439-598) | 24 (12-42) | 20 (16-29) | 35.3 | 57.7 | 102 (85-123) | 44 (32-62) | 2736 | 4.9 (4.6-5.4) |
| C2. Both, DED on its own circuit (new 208 V or 45 kVA) | 54% (43%-65%) | 59% (49%-71%) | 2.4 | 1.03 | 32 / 86 | 570 (472-620) | 540 (446-598) | 25 (12-42) | 20 (16-28) | 35.4 | 57.8 | 101 (85-122) | 44 (31-62) | 2744 | 4.9 (4.6-5.4) |
| A+. Cu DED alone, with the reliability changes | 83% (76%-89%) |  | 0.7 | 0.40 | 33 / 0 | 513 (469-547) | 513 (469-547) |  | 24 (22-29) | 32.6 | 33.3 | 79 (68-95) | 33 (24-47) | 1978 | 3.9 (3.6-4.2) |
| B+. Al LPBF alone, with the reliability changes |  | 85% (77%-90%) | 2.4 | 0.89 | 0 / 118 | 38 (19-58) |  | 38 (19-58) | 203; reached in 46% of years | 3.2 | 35.5 | 752 (506-1298) | 360 (234-635) | 994 | 26.6 (18.9-45.3) |
| Ai. Cu DED alone, interlocked with the atomizer | 54% (43%-65%) |  | 0.6 | 0.39 | 32 / 0 | 506 (417-550) | 506 (417-550) |  | 25 (21-31) | 31.2 | 31.9 | 72 (61-87) | 29 (21-42) | 1880 | 3.8 (3.6-4.1) |
| Bb. Al LPBF alone, fed blended bought powder (sensitivity, no atomizer) |  | 59% (49%-71%) | 0.0 | 0.00 | 0 / 0 | 158 (120-194) |  | 158 (120-194) | 63 (44-88) | 4.5 | 0.0 | 154 (124-195) | 105 (75-145) | 1062 | 6.8 (6.4-7.3) |
| Bh. Al LPBF alone, Al runs at the high-yield case (sensitivity) |  | 59% (49%-71%) | 2.1 | 0.77 | 0 / 104 | 38 (21-53) |  | 38 (21-53) | 205; reached in 46% of years | 5.5 | 31.1 | 676 (478-1106) | 338 (216-556) | 945 | 24.8 (18.5-39.9) |
| Af. Cu DED alone, half the characterization hours (sensitivity) | 54% (43%-65%) |  | 0.9 | 0.56 | 46 / 0 | 788 (605-915) | 788 (605-915) |  | 17 (14-25) | 47.2 | 45.8 | 57 (48-71) | 23 (16-33) | 1769 | 2.3 (2.1-2.6) |
| C40. Both, with 40 h a week of people (no third person; sensitivity) | 54% (43%-65%) | 59% (49%-71%) | 2.2 | 0.90 | 19 / 91 | 293 (253-343) | 267 (225-323) | 25 (11-38) | 41 (30-52) | 20.3 | 46.1 | 151 (119-188) | 66 (46-94) | 1931 | 6.6 (5.7-7.5) |
| C5. Both, atomizer at up to 5 runs a week (sensitivity) | 54% (43%-65%) | 59% (49%-71%) | 3.4 | 1.40 | 26 / 146 | 447 (370-534) | 402 (329-489) | 42 (22-62) | 29 (19-36) | 29.8 | 69.3 | 148 (115-189) | 66 (45-97) | 2832 | 6.4 (5.4-7.4) |
| Calendar: Cu DED alone, from the order | 56% (37%-69%) |  | 0.3 | 0.17 | 14 / 0 | 170 (79-255) | 170 (79-255) |  | 186 (148-230) | 11.6 | 14.0 | 91 (71-125) | 33 (23-49) | 661 | 4.0 (3.7-4.6) |
| Calendar: Al LPBF alone, from the order |  | 60% (47%-71%) | 1.7 | 0.65 | 0 / 87 | 27 (14-40) |  | 27 (14-40) | 228; reached in 10% of years | 2.2 | 26.0 | 781 (530-1389) | 382 (240-680) | 764 | 28.4 (20.9-48.7) |
| Calendar: both, LPBF first then DED | 56% (31%-73%) | 60% (47%-71%) | 1.8 | 0.70 | 7 / 82 | 116 (29-204) | 91 (0-179) | 25 (12-38) | 211; reached in 82% of years | 8.8 | 31.9 | 255 (161-754) | 115 (64-333) | 1078 | 9.5 (6.8-25.4) |
| Calendar: both, DED first then LPBF | 56% (37%-69%) | 62% (39%-78%) | 0.6 | 0.30 | 13 / 19 | 179 (79-281) | 175 (79-274) | 4 (0-13) | 186 (148-230) | 12.4 | 18.3 | 112 (88-147) | 41 (29-64) | 840 | 4.7 (4.1-5.4) |

DED pads a full machine-day at the sampled catchment: 32 (24-39); the lab-fit model gives 32 at 50 %.
LPBF compositions dropped after 3 runs short of 15 g (B, mean a year): 16.1.

Where the people-hours go (mean): A: atomizer 10%, printing 13%, characterization 70%, repairs 6%; B: atomizer 68%, printing 12%, characterization 9%, repairs 11%; C: atomizer 26%, printing 12%, characterization 54%, repairs 8%.

## Compact table (as in the README)

| Scenario | Compositions a year | on the DED | on the LPBF | Good atomizer lots a week | Powder used, kg | $ a composition | of which argon | People-hours a composition |
|---|---|---|---|---|---|---|---|---|
| A. Cu DED alone | 506 (417-550) | 506 |  | 0.39 | 31.2 | 72 (61-87) | 29 | 3.8 (3.6-4.1) |
| B. Al LPBF alone | 33 (17-50) |  | 33 (17-50) | 0.79 | 2.8 | 769 (526-1,340) | 372 | 28.4 (20.7-48.5) |
| C. Both, sharing the atomizer, DED interlocked with it | 567 (464-622) | 538 | 24 (12-42) | 1.03 | 35.3 | 102 (85-123) | 44 | 4.9 (4.6-5.4) |
| C2. Both, DED on its own circuit | 570 (472-620) | 540 | 25 (12-42) | 1.03 | 35.4 | 101 (85-122) | 44 | 4.9 (4.6-5.4) |
| A+. Cu DED with PR 294's reliability changes | 513 (469-547) | 513 |  | 0.40 | 32.6 | 79 (68-95) | 33 | 3.9 (3.6-4.2) |
| B+. Al LPBF with the reliability changes | 38 (19-58) |  | 38 (19-58) | 0.89 | 3.2 | 752 (506-1,298) | 360 | 26.6 (18.9-45.3) |
| Bb. LPBF on blended bought powder (sensitivity) | 158 (120-194) |  | 158 (120-194) | 0.00 | 4.5 | 154 (124-195) | 105 | 6.8 (6.4-7.3) |
| Bh. LPBF, every Al run at the high-yield case (sensitivity) | 38 (21-53) |  | 38 (21-53) | 0.77 | 5.5 | 676 (478-1,106) | 338 | 24.8 (18.5-39.9) |
| Af. Cu DED alone, half the characterization hours (sensitivity) | 788 (605-915) | 788 |  | 0.56 | 47.2 | 57 (48-71) | 23 | 2.3 (2.1-2.6) |
| C40. Both, 40 h a week of people (sensitivity) | 293 (253-343) | 267 | 25 (11-38) | 0.90 | 20.3 | 151 (119-188) | 66 | 6.6 (5.7-7.5) |
| C5. Both, atomizer up to 5 runs a week (sensitivity) | 447 (370-534) | 402 | 42 (22-62) | 1.40 | 29.8 | 148 (115-189) | 66 | 6.4 (5.4-7.4) |
| First year from the order: DED alone | 170 (79-255) | 170 |  | 0.17 | 11.6 | 91 (71-125) | 33 | 4.0 (3.7-4.6) |
| First year from the order: LPBF alone | 27 (14-40) |  | 27 (14-40) | 0.65 | 2.2 | 781 (530-1,389) | 382 | 28.4 (20.9-48.7) |
| First year from the order: LPBF, then DED | 116 (29-204) | 91 | 25 (12-38) | 0.70 | 8.8 | 255 (161-754) | 115 | 9.5 (6.8-25.4) |
| First year from the order: DED, then LPBF | 179 (79-281) | 175 | 4 (0-13) | 0.30 | 12.4 | 112 (88-147) | 41 | 4.7 (4.1-5.4) |
