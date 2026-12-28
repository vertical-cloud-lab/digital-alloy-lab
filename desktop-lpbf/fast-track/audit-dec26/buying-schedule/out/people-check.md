## The hours (expected), from the design's own tables

| work | person-hours | of which |
|---|---:|---|
| S1's shop pieces | 12.5 | CAM 2.4, DM-1 2.6, H2D 5.2, hand 7.5 |
| S2's shop pieces | 20.9 | CAM 5.2, ST-25Y 1.2, VF-4 8.9, hand 5.6 |
| FT-0's shop pieces | 28.6 | CAM 5.8, H2D 2.5, ST-25Y 8.9, VF-4 2.7, hand 11.3 |
| FT-1's shop pieces | 15.8 | CAM 5.0, DM-1 3.5, hand 7.3 |
| FT-1T3's shop pieces | 73.3 | CAM 29.0, DM-1 14.7, Pro 404 1.2, ST-25Y 14.1, hand 14.4 |
| assembly and checks, S1a to first tracks (11 steps) | 101 | low 73, high 158 |
| **to first tracks: shop pieces (S1, S2, FT-0) plus assembly** | **163** | 10.2 working days of four people at 4 h; 20.4 of two |

From Wed Jan 6 to the model's first tracks (Mon Jan 25) there are 13 working days: 208 person-hours of four people at 4 h, 104 of two.

## First tracks with the shop and the assembly drawing on one pool of people

schedule_model.py's base, which does not share people: first tracks Mon Jan 25, coupons Wed Feb 3, bars Wed Feb 10. Each row below is the better of the two orders of work (shop first / assembly first); the two are given in the last column.

| people and hours | S1 pieces usable | S2 | FT-0 | first tracks | vs the base (wd) | first coupons | first bars | bars vs the base | shop first / assembly first |
|---|---|---|---|---|---:|---|---|---:|---|
| four people at 4 h a class day (the repo's plan; hours to confirm) | Wed Jan 13 | Thu Jan 14 | Fri Jan 15 | **Wed Jan 27** | +2 | Fri Feb 5 | Wed Feb 10 | +0 | Wed Jan 27 / Wed Jan 27 |
| three people at 4 h | Wed Jan 13 | Thu Jan 14 | Tue Jan 26 | **Fri Jan 29** | +4 | Tue Feb 9 | Mon Feb 15 | +3 | Mon Feb 1 / Fri Jan 29 |
| two people at 4 h (the two whose hours are confirmed on issue 455) | Thu Jan 14 | Fri Jan 15 | Thu Jan 21 | **Mon Feb 8** | +10 | Wed Feb 17 | Thu Mar 4 | +16 | Mon Feb 8 / Mon Feb 8 |
| four people, the CAM done before Jan 4 | Wed Jan 13 | Thu Jan 14 | Fri Jan 15 | **Wed Jan 27** | +2 | Fri Feb 5 | Wed Feb 10 | +0 | Wed Jan 27 / Wed Jan 27 |
| four people, shop hours at each piece's high estimate | Wed Jan 13 | Thu Jan 14 | Tue Jan 19 | **Thu Jan 28** | +3 | Mon Feb 8 | Thu Feb 11 | +1 | Thu Jan 28 / Thu Jan 28 |
| four people, shop hours at twice the expected (first pieces by new machinists) | Thu Jan 14 | Wed Jan 20 | Wed Jan 27 | **Fri Jan 29** | +4 | Wed Feb 10 | Tue Feb 23 | +9 | Mon Feb 1 / Fri Jan 29 |
| four people, each machine free half the day (3.5 h) | Wed Jan 13 | Thu Jan 14 | Fri Jan 22 | **Wed Jan 27** | +2 | Fri Feb 5 | Wed Feb 10 | +0 | Thu Jan 28 / Wed Jan 27 |
| two people, shop hours at the high estimate | Thu Jan 14 | Tue Jan 19 | Mon Jan 25 | **Wed Feb 10** | +12 | Tue Feb 23 | Fri Mar 26 | +32 | Wed Feb 10 / Wed Feb 10 |
| four people, high assembly hours and high shop hours | Wed Jan 13 | Thu Jan 14 | Thu Jan 28 | **Mon Feb 1** | +5 | Thu Feb 11 | Thu Feb 18 | +6 | Tue Feb 2 / Mon Feb 1 |
| no limit on people (a check of this script against schedule_model.py) | Wed Jan 13 | Thu Jan 14 | Thu Jan 14 | **Fri Jan 22** | -1 | Tue Feb 2 | Fri Feb 5 | -3 | Fri Jan 22 / Fri Jan 22 |

## The same, on the other inputs of section 6

| inputs | people | model without sharing | with one pool | difference (wd) |
|---|---|---|---|---:|
| round 6, the stock and the flat pieces on a card Tue Dec 29 | 4 at 4 h | Fri Jan 22 | Wed Jan 27 | +3 |
| round 6, the stock and the flat pieces on a card Tue Dec 29 | 2 at 4 h | Fri Jan 22 | Thu Feb 4 | +9 |
| high leads (case 2 of the model) | 4 at 4 h | Mon Feb 1 | Wed Feb 3 | +2 |
| high leads (case 2 of the model) | 2 at 4 h | Mon Feb 1 | Thu Feb 18 | +13 |

## Day by day, four people at 4 h, shop first (person-hours used of 16)

| day | used | steps under way |
|---|---:|---|
| Mon Jan 4 | 16.0 | - |
| Tue Jan 5 | 16.0 | - |
| Wed Jan 6 | 16.0 | S1r |
| Thu Jan 7 | 11.3 | - |
| Fri Jan 8 | 0.0 | - |
| Mon Jan 11 | 0.2 | - |
| Tue Jan 12 | 16.0 | - |
| Wed Jan 13 | 16.0 | - |
| Thu Jan 14 | 16.0 | S1a |
| Fri Jan 15 | 16.0 | S1a, S1w, F0g |
| Tue Jan 19 | 16.0 | F0g, S1b |
| Wed Jan 20 | 16.0 | S1c, S2a |
| Thu Jan 21 | 16.0 | S2a |
| Fri Jan 22 | 16.0 | S2b, F0a |
| Mon Jan 25 | 16.0 | F0a |
| Tue Jan 26 | 16.0 | F0b |
| Wed Jan 27 | 16.0 | F0c |

Used 236 of 272 person-hours to first tracks; 14 of 17 days are full.
