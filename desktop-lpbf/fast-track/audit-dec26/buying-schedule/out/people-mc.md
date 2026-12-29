## The sampled schedule with the shop and the assembly on one pool of people (people_mc.py)

2000 draws, the same seed and the same sampling as schedule_mc.py's study A (the board passes). The shop's hours in each draw are the expected hours times a factor between 0.71 and 1.44 (the pieces' own low and high estimates, weighted by hours). Each row is the best of six orders of work (shop first or assembly first; the steps as listed, chain first, checks first).

| actions | people at 4 h a class day | first tracks: middle | 10th to 90th | first bars: middle | 10th to 90th | first tracks later than the model without sharing, mean (wd) |
|---|---|---|---|---|---|---:|
| nothing changes before Jan 4 | not shared (schedule_mc.py) | Tue Feb 16 | Fri Feb 12 to Thu Feb 18 | Wed Mar 3 | Mon Mar 1 to Fri Mar 5 | |
| nothing changes before Jan 4 | 4 | Tue Feb 16 | Fri Feb 12 to Thu Feb 18 | Wed Mar 3 | Mon Mar 1 to Mon Mar 8 | +0.1 |
| nothing changes before Jan 4 | 3 | Tue Feb 16 | Fri Feb 12 to Fri Feb 19 | Wed Mar 3 | Mon Mar 1 to Tue Mar 9 | +0.6 |
| nothing changes before Jan 4 | 2 | Fri Feb 19 | Wed Feb 17 to Thu Feb 25 | Mon Mar 8 | Wed Mar 3 to Mon Mar 15 | +3.0 |
| all five actions | not shared (schedule_mc.py) | Fri Jan 29 | Mon Jan 25 to Mon Feb 8 | Tue Feb 16 | Tue Feb 9 to Wed Feb 24 | |
| all five actions | 4 | Mon Feb 1 | Tue Jan 26 to Tue Feb 9 | Wed Feb 17 | Tue Feb 9 to Thu Feb 25 | +0.7 |
| all five actions | 3 | Tue Feb 2 | Wed Jan 27 to Wed Feb 10 | Fri Feb 19 | Fri Feb 12 to Fri Feb 26 | +2.0 |
| all five actions | 2 | Mon Feb 8 | Thu Feb 4 to Wed Feb 17 | Tue Mar 9 | Tue Mar 2 to Thu Mar 18 | +6.7 |

### The first tests of the used lens and laser with people shared (all five sampled actions taken)

Share of draws in which the scan field is checked in the frame by Jan 22 (the lens's window) and the laser's power is measured by Jan 27 (its guarantee), and the middle date of first tracks.

| people at 4 h | order of work | lens checked by Jan 22 | laser's power measured by Jan 27 | first tracks, middle |
|---|---|---:|---:|---|
| not shared (schedule_mc.py) | - | 42% | 48% | Fri Jan 29 |
| 4 | the order with the earliest first tracks | 34% | 41% | Mon Feb 1 |
| 4 | the checks on the used parts first | 42% | 45% | Mon Feb 1 |
| 3 | the order with the earliest first tracks | 17% | 35% | Tue Feb 2 |
| 3 | the checks on the used parts first | 35% | 39% | Tue Feb 2 |
| 2 | the order with the earliest first tracks | 3% | 1% | Mon Feb 8 |
| 2 | the checks on the used parts first | 22% | 11% | Tue Feb 9 |

### What this week's card orders are worth with people shared

The other four sampled actions taken. Working days of first tracks saved against no stock, flat pieces or frame on a card (mean; share of draws in which first tracks moves earlier).

| people at 4 h | shop stock, flat pieces and frame on a card Dec 29 | those plus the bench, the cabinet's parts and the laser's cord |
|---|---|---|
| 4 | 0.2; 13% | 0.2; 15% |
| 3 | 0.4; 29% | 0.5; 30% |
| 2 | 0.8; 52% | 0.8; 53% |
