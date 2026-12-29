## The sampled schedule with the shop and the assembly on one pool of people (people_mc.py)

2000 draws, the same seed and the same sampling as schedule_mc.py's study A (the board passes). The shop's hours in each draw are the expected hours times a factor between 0.71 and 1.44 (the pieces' own low and high estimates, weighted by hours). Each row is the better of the two orders of work.

| actions | people at 4 h a class day | first tracks: middle | 10th to 90th | first bars: middle | 10th to 90th | first tracks later than the model without sharing, mean (wd) |
|---|---|---|---|---|---|---:|
| nothing changes before Jan 4 | not shared (schedule_mc.py) | Mon Feb 15 | Fri Feb 12 to Wed Feb 17 | Tue Mar 2 | Fri Feb 26 to Thu Mar 4 | |
| nothing changes before Jan 4 | 4 | Mon Feb 15 | Fri Feb 12 to Thu Feb 18 | Tue Mar 2 | Fri Feb 26 to Fri Mar 5 | +0.3 |
| nothing changes before Jan 4 | 3 | Mon Feb 15 | Fri Feb 12 to Fri Feb 19 | Tue Mar 2 | Fri Feb 26 to Mon Mar 8 | +0.7 |
| nothing changes before Jan 4 | 2 | Thu Feb 18 | Tue Feb 16 to Thu Feb 25 | Mon Mar 8 | Wed Mar 3 to Mon Mar 15 | +3.3 |
| all five actions | not shared (schedule_mc.py) | Fri Jan 29 | Mon Jan 25 to Mon Feb 8 | Mon Feb 15 | Tue Feb 9 to Tue Feb 23 | |
| all five actions | 4 | Mon Feb 1 | Tue Jan 26 to Tue Feb 9 | Tue Feb 16 | Wed Feb 10 to Wed Feb 24 | +1.4 |
| all five actions | 3 | Tue Feb 2 | Thu Jan 28 to Thu Feb 11 | Fri Feb 19 | Mon Feb 15 to Fri Feb 26 | +2.5 |
| all five actions | 2 | Tue Feb 9 | Thu Feb 4 to Tue Feb 16 | Tue Mar 9 | Tue Mar 2 to Fri Mar 19 | +7.0 |
