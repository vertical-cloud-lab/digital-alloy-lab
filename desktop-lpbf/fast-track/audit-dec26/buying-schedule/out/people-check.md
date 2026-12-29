## The hours (expected), from the design's own tables

| work | person-hours | of which |
|---|---:|---|
| S1's shop pieces | 12.5 | CAM 2.4, DM-1 2.6, H2D 5.2, hand 7.5 |
| S2's shop pieces | 20.9 | CAM 5.2, ST-25Y 1.2, VF-4 8.9, hand 5.6 |
| FT-0's shop pieces | 28.6 | CAM 5.8, H2D 2.5, ST-25Y 8.9, VF-4 2.7, hand 11.3 |
| FT-1's shop pieces | 15.8 | CAM 5.0, DM-1 3.5, hand 7.3 |
| FT-1T3's shop pieces | 66.3 | CAM 25.9, DM-1 11.5, Pro 404 1.2, ST-25Y 14.1, hand 13.6 |
| assembly and checks, S1a to first tracks (11 steps) | 101 | low 73, high 158 |
| **to first tracks: shop pieces (S1, S2, FT-0) plus assembly** | **163** | 10.2 working days of four people at 4 h; 20.4 of two |

From Wed Jan 6 to the model's first tracks (Mon Jan 25) there are 13 working days: 208 person-hours of four people at 4 h, 104 of two.

## First tracks with the shop and the assembly drawing on one pool of people

schedule_model.py's base, which does not share people: first tracks Mon Jan 25, coupons Wed Feb 3, bars Wed Feb 10. Each row below is the best of 126 orders of work (shop first or assembly first, with the steps taken as listed, chain first, checks first, and in 60 random orders); the last column gives the two plain greedy orders.

| people and hours | S1 pieces usable | S2 | FT-0 | first tracks | vs the base (wd) | first coupons | first bars | bars vs the base | plain greedy: shop first / assembly first |
|---|---|---|---|---|---:|---|---|---:|---|
| four people at 4 h a class day (the repo's plan; hours to confirm) | Wed Jan 13 | Thu Jan 14 | Fri Jan 15 | **Tue Jan 26** | +1 | Thu Feb 4 | Tue Feb 9 | -1 | Wed Jan 27 / Wed Jan 27 |
| three people at 4 h | Wed Jan 13 | Thu Jan 14 | Tue Jan 26 | **Thu Jan 28** | +3 | Wed Feb 10 | Tue Feb 16 | +3 | Mon Feb 1 / Fri Jan 29 |
| two people at 4 h (two of the four have confirmed days in the break, on issue 455; nobody has confirmed hours in the term) | Thu Jan 14 | Fri Jan 15 | Thu Jan 21 | **Fri Feb 5** | +9 | Mon Feb 22 | Thu Mar 4 | +15 | Mon Feb 8 / Mon Feb 8 |
| four people, the CAM done before Jan 4 | Wed Jan 13 | Thu Jan 14 | Fri Jan 15 | **Tue Jan 26** | +1 | Thu Feb 4 | Tue Feb 9 | -1 | Wed Jan 27 / Wed Jan 27 |
| four people, shop hours at each piece's high estimate | Wed Jan 13 | Thu Jan 14 | Tue Jan 19 | **Wed Jan 27** | +2 | Mon Feb 8 | Thu Feb 11 | +1 | Thu Jan 28 / Thu Jan 28 |
| four people, shop hours at twice the expected (first pieces by new machinists) | Thu Jan 14 | Fri Jan 15 | Thu Jan 21 | **Fri Jan 29** | +4 | Wed Feb 10 | Mon Feb 22 | +7 | Mon Feb 1 / Fri Jan 29 |
| four people, each machine free half the day (3.5 h) | Wed Jan 13 | Thu Jan 14 | Fri Jan 22 | **Tue Jan 26** | +1 | Thu Feb 4 | Tue Feb 9 | -1 | Thu Jan 28 / Wed Jan 27 |
| two people, shop hours at the high estimate | Thu Jan 14 | Tue Jan 19 | Mon Jan 25 | **Tue Feb 9** | +11 | Thu Feb 25 | Thu Mar 25 | +30 | Wed Feb 10 / Wed Feb 10 |
| four people, high assembly hours and high shop hours | Wed Jan 13 | Thu Jan 14 | Tue Jan 19 | **Mon Feb 1** | +5 | Thu Feb 11 | Thu Feb 18 | +5 | Tue Feb 2 / Mon Feb 1 |
| no limit on people (a check of this script against schedule_model.py) | Wed Jan 13 | Thu Jan 14 | Thu Jan 14 | **Fri Jan 22** | -1 | Tue Feb 2 | Fri Feb 5 | -3 | Fri Jan 22 / Fri Jan 22 |

## The same, on the other inputs of section 6

| inputs | people | model without sharing | with one pool | difference (wd) |
|---|---|---|---|---:|
| round 6, the stock and the flat pieces on a card Tue Dec 29 | 4 at 4 h | Fri Jan 22 | Tue Jan 26 | +2 |
| round 6, the stock and the flat pieces on a card Tue Dec 29 | 2 at 4 h | Fri Jan 22 | Wed Feb 3 | +8 |
| the stock and the flat pieces on a card Tue Dec 29 (no frame, no board) | 4 at 4 h | Fri Jan 22 | Tue Jan 26 | +2 |
| the stock and the flat pieces on a card Tue Dec 29 (no frame, no board) | 2 at 4 h | Fri Jan 22 | Wed Feb 3 | +8 |
| the frame (80/20, Unistrut) alone on a card Tue Dec 29 | 4 at 4 h | Mon Jan 25 | Tue Jan 26 | +1 |
| the frame (80/20, Unistrut) alone on a card Tue Dec 29 | 2 at 4 h | Mon Jan 25 | Fri Feb 5 | +9 |
| the stock, the flat pieces and the frame (80/20, Unistrut) on a card Tue Dec 29 | 4 at 4 h | Fri Jan 22 | Fri Jan 22 | +0 |
| the stock, the flat pieces and the frame (80/20, Unistrut) on a card Tue Dec 29 | 2 at 4 h | Fri Jan 22 | Wed Feb 3 | +8 |
| the same, and round 6 | 4 at 4 h | Thu Jan 21 | Fri Jan 22 | +1 |
| the same, and round 6 | 2 at 4 h | Thu Jan 21 | Wed Feb 3 | +9 |
| the same, and the bench, the cabinet's parts, the head's supplies and the cord (the basket of schedule_model.py's window table) | 4 at 4 h | Thu Jan 21 | Fri Jan 22 | +1 |
| the same, and the bench, the cabinet's parts, the head's supplies and the cord (the basket of schedule_model.py's window table) | 2 at 4 h | Thu Jan 21 | Wed Feb 3 | +9 |
| high leads (case 2 of the model) | 4 at 4 h | Mon Feb 1 | Tue Feb 2 | +1 |
| high leads (case 2 of the model) | 2 at 4 h | Mon Feb 1 | Thu Feb 18 | +12 |

## The order of work against the first tests of the used parts

The order that reaches first tracks soonest is not the one that tests the used lens and laser soonest. S1c is the scan field with the guide beam (the lens's return window closes about Jan 22); S2b is full power into the dump, where the laser's power is measured (its guarantee ends about Jan 27).

Model without sharing: S1c done Wed Jan 20, S2b done Thu Jan 21, first tracks Mon Jan 25.

| people | order of the assembly steps | when both are ready | S1c done | S2b done | first tracks | first bars |
|---|---|---|---|---|---|---|
| 4 | as listed | shop first | Wed Jan 20 | Fri Jan 22 | Wed Jan 27 | Wed Feb 10 |
| 4 | as listed | assembly first | Wed Jan 20 | Fri Jan 22 | Wed Jan 27 | Wed Feb 10 |
| 4 | the chain to first tracks first | shop first | Fri Jan 22 | Mon Jan 25 | Tue Jan 26 | Tue Feb 9 |
| 4 | the chain to first tracks first | assembly first | Fri Jan 22 | Mon Jan 25 | Tue Jan 26 | Tue Feb 9 |
| 4 | the checks first | shop first | Wed Jan 20 | Fri Jan 22 | Wed Jan 27 | Wed Feb 10 |
| 4 | the checks first | assembly first | Wed Jan 20 | Fri Jan 22 | Wed Jan 27 | Wed Feb 10 |
| 3 | as listed | shop first | Mon Jan 25 | Wed Jan 27 | Mon Feb 1 | Tue Feb 16 |
| 3 | as listed | assembly first | Fri Jan 22 | Tue Jan 26 | Fri Jan 29 | Fri Feb 12 |
| 3 | the chain to first tracks first | shop first | Wed Jan 27 | Thu Jan 28 | Fri Jan 29 | Fri Feb 12 |
| 3 | the chain to first tracks first | assembly first | Fri Jan 22 | Mon Jan 25 | Fri Jan 29 | Fri Feb 12 |
| 3 | the checks first | shop first | Mon Jan 25 | Wed Jan 27 | Mon Feb 1 | Tue Feb 16 |
| 3 | the checks first | assembly first | Thu Jan 21 | Mon Jan 25 | Fri Jan 29 | Fri Feb 12 |
| 2 | as listed | shop first | Thu Jan 28 | Tue Feb 2 | Mon Feb 8 | Wed Mar 3 |
| 2 | as listed | assembly first | Mon Jan 25 | Thu Jan 28 | Mon Feb 8 | Wed Mar 3 |
| 2 | the chain to first tracks first | shop first | Wed Feb 3 | Thu Feb 4 | Fri Feb 5 | Thu Mar 4 |
| 2 | the chain to first tracks first | assembly first | Mon Jan 25 | Thu Jan 28 | Mon Feb 8 | Wed Mar 3 |
| 2 | the checks first | shop first | Thu Jan 28 | Tue Feb 2 | Mon Feb 8 | Wed Mar 3 |
| 2 | the checks first | assembly first | Mon Jan 25 | Thu Jan 28 | Mon Feb 8 | Wed Mar 3 |

## Day by day, four people at 4 h, the best order found (shop first; steps: S1a, S1r, S1w, S1b, S2a, F0a, F0g, F0b, S1c, S2b, F0c) (person-hours used of 16)

| day | used | steps under way |
|---|---:|---|
| Mon Jan 4 | 16.0 | - |
| Tue Jan 5 | 16.0 | - |
| Wed Jan 6 | 16.0 | S1r |
| Thu Jan 7 | 8.2 | - |
| Fri Jan 8 | 0.2 | - |
| Mon Jan 11 | 0.2 | - |
| Tue Jan 12 | 16.0 | - |
| Wed Jan 13 | 16.0 | - |
| Thu Jan 14 | 16.0 | S1a |
| Fri Jan 15 | 16.0 | S1a, S1w, F0g |
| Tue Jan 19 | 16.0 | F0g, S1b |
| Wed Jan 20 | 16.0 | S1c, S2a |
| Thu Jan 21 | 16.0 | S1c, F0a |
| Fri Jan 22 | 16.0 | S1c, F0b |
| Mon Jan 25 | 16.0 | S2b |
| Tue Jan 26 | 16.0 | F0c |

Used 217 of 256 person-hours to first tracks; 13 of 16 days are full.
