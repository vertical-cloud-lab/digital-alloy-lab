# pKGFN's knowledge gradient split into gain and drift (written by `kg_drift.py`)

kg = gain + drift for every candidate of the step a published pKGFN (a) run took next. gain is the
mean over the 8 fantasies of how much the inner maximum exceeds the value at the current maximizer
(0 when the maximizer moves in no fantasy); drift is the mean change of the value at the current
maximizer, which carries no information about what to measure. s.e. is the standard error of the
mean over the 8 fantasies.

## The shared starting state (before each run's first step): 9 seeds (0, 1, 2, 3, 4, 12, 13, 14, 15)

| group | cost | candidates | all drift (gain exactly 0) | mean drift | mean gain | median s.e. | a group's best kg is all drift | a group's best kg is under 2 s.e. |
|---|---|---|---|---|---|---|---|---|
| calphad | 1 | 144 | 106 (74%) | -3.59e-06 | 8.36e-06 | 7.2e-06 | 5 of 9 | 7 of 9 |
| powder | 300 | 144 | 70 (49%) | -1.51e-04 | 5.68e-05 | 8.2e-05 | 6 of 9 | 9 of 9 |
| energy | 100 | 144 | 13 (9%) | -8.38e-04 | 1.77e-03 | 1.6e-03 | 0 of 9 | 6 of 9 |
| scan | 100 | 144 | 89 (62%) | -9.18e-05 | 1.29e-05 | 3.7e-04 | 5 of 9 | 8 of 9 |
| thermal | 50 | 144 | 129 (90%) | +2.21e-06 | 8.07e-07 | 2.5e-05 | 8 of 9 | 8 of 9 |

| seed | the code's pick (largest kg per cost) | its kg | of which drift | s.e. | pick with the drift removed (largest gain per cost) | the run's logged choice |
|---|---|---|---|---|---|---|
| 0 | calphad | +4.30e-05 | +1.30e-06 | 1.2e-04 | energy (gain 7.64e-03) | calphad |
| 1 | calphad | +1.36e-04 | +1.12e-05 | 9.0e-05 | calphad (gain 1.25e-04) | calphad |
| 2 | calphad | +7.51e-06 | +7.51e-06 | 1.5e-05 | energy (gain 1.26e-03) | calphad |
| 3 | energy | +4.50e-03 | +6.14e-04 | 1.7e-03 | energy (gain 3.88e-03) | energy |
| 4 | calphad | +8.17e-06 | +8.17e-06 | 7.1e-06 | energy (gain 7.26e-03) | calphad |
| 12 | energy | +1.38e-03 | +6.95e-05 | 1.2e-03 | calphad (gain 2.02e-05) | energy |
| 13 | energy | +4.47e-03 | +3.00e-03 | 2.1e-03 | energy (gain 1.46e-03) | energy |
| 14 | energy | +1.14e-02 | +3.37e-03 | 3.0e-03 | energy (gain 1.19e-02) | energy |
| 15 | energy | +7.24e-04 | -2.20e-03 | 6.1e-03 | energy (gain 3.66e-03) | energy |

The rebuilt pick is the group the run logged at 9 of 9 states. The picked candidate's kg is under 2 standard errors at 6 of 9 and all drift at 2 of 9. With the drift removed the same candidates give another group at 4 of 9 states (by kg per cost: {'calphad': 4, 'energy': 5}; by gain per cost: {'energy': 7, 'calphad': 2}).
