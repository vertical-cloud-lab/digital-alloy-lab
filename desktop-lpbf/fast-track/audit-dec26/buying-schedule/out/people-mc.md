## The sampled schedule with the shop and the assembly on one pool of people (people_mc.py)

2000 draws, the same seed and the same sampling as schedule_mc.py's study A (the board passes). The shop's hours in each draw are the expected hours times a factor between 0.71 and 1.44 (the pieces' own low and high estimates, weighted by hours). Each row is the better of the two orders of work.

| actions | people at 4 h a class day | first tracks: middle | 10th to 90th | first bars: middle | 10th to 90th | first tracks later than the model without sharing, mean (wd) |
|---|---|---|---|---|---|---:|
| nothing changes before Jan 4 | not shared (schedule_mc.py) | Tue Feb 16 | Fri Feb 12 to Thu Feb 18 | Wed Mar 3 | Mon Mar 1 to Fri Mar 5 | |
| nothing changes before Jan 4 | 4 | Tue Feb 16 | Fri Feb 12 to Fri Feb 19 | Wed Mar 3 | Mon Mar 1 to Mon Mar 8 | +0.3 |
| nothing changes before Jan 4 | 3 | Tue Feb 16 | Fri Feb 12 to Mon Feb 22 | Wed Mar 3 | Mon Mar 1 to Tue Mar 9 | +0.7 |
| nothing changes before Jan 4 | 2 | Fri Feb 19 | Wed Feb 17 to Fri Feb 26 | Mon Mar 8 | Wed Mar 3 to Mon Mar 15 | +3.3 |
| all five actions | not shared (schedule_mc.py) | Fri Jan 29 | Mon Jan 25 to Mon Feb 8 | Tue Feb 16 | Tue Feb 9 to Wed Feb 24 | |
| all five actions | 4 | Mon Feb 1 | Tue Jan 26 to Tue Feb 9 | Wed Feb 17 | Wed Feb 10 to Thu Feb 25 | +1.4 |
| all five actions | 3 | Tue Feb 2 | Thu Jan 28 to Thu Feb 11 | Fri Feb 19 | Tue Feb 16 to Mon Mar 1 | +2.5 |
| all five actions | 2 | Tue Feb 9 | Thu Feb 4 to Wed Feb 17 | Tue Mar 9 | Tue Mar 2 to Thu Mar 18 | +7.0 |

### What this week's card orders are worth with people shared

The other four sampled actions taken. Working days of first tracks saved against no stock, flat pieces or frame on a card (mean; share of draws in which first tracks moves earlier).

| people at 4 h | shop stock, flat pieces and frame on a card Dec 29 | those plus the bench, the cabinet's parts and the laser's cord |
|---|---|---|
| 4 | 0.2; 14% | 0.3; 16% |
| 3 | 0.4; 26% | 0.5; 29% |
| 2 | 0.8; 54% | 0.9; 54% |
