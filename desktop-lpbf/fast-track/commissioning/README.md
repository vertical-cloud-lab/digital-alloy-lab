# FT-1 commissioning pass marks (issue 489)

Work in progress. This folder sets the pass marks that chapter 6 of the every-step video
([`../video/every-step/GAPS.md`](../video/every-step/GAPS.md), chapter 6) shows as gaps, each with its source or
reasoning, and the checks that `ftctl` runs for them (`../control/ftctl/commission.py`).

The checks, in the order the ladder meets them:

1. S1: the field's size and distortion under the guide laser
2. S2: protective-earth bond resistance
3. S2: opening each 75 °C thermostat for the dead test
4. S2: the calorimetric power check (power tolerance, probe agreement at a 0.3-2.9 K rise)
5. S2: the power ladder's setpoint steps and hold times (and the heaters' first staged heat)
6. S2: the laser's step responses
7. S2: the burned grid and its acceptance error
8. S2 and every build: the galvo drift that fails a build
9. FT-0: the trace O2 cell's response time and sample flow
10. FT-0: measuring the cross-flow over the Ø40 plate
11. FT-0: thermocouple calibration and polarity
12. FT-0: proving the 240 °C cutout without overheating the plate
13. FT-0: the cover slide's transmission loss that retires it
14. Rung 1: a numeric acceptance for the bare-plate tracks, and sectioning and measuring them
15. Between rungs 3 and 4: the single-layer pad program and its pass mark
16. FT-1: the milligram balance for the dose calibration
17. Rung 4: the coupons' acceptance test
