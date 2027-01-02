# pKGFN's knowledge gradient split into gain and drift (written by `kg_drift.py`)

kg = gain + drift for every candidate of the step a published pKGFN (a) run took next. gain is the
mean over the 8 fantasies of how much the inner maximum exceeds the value at the current maximizer
(0 when the maximizer moves in no fantasy); drift is the mean change of the value at the current
maximizer, which carries no information about what to measure. s.e. is the standard error of the
mean over the 8 fantasies.

## The shared starting state (before each run's first step): 24 seeds (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23)

| group | cost | candidates | all drift (gain exactly 0) | mean drift | mean gain | median s.e. | a group's best kg is all drift | a group's best kg is under 2 s.e. |
|---|---|---|---|---|---|---|---|---|
| calphad | 1 | 384 | 343 (89%) | -3.98e-06 | 3.83e-06 | 5.4e-06 | 19 of 24 | 18 of 24 |
| powder | 300 | 384 | 237 (62%) | -1.54e-04 | 4.60e-05 | 5.9e-05 | 18 of 24 | 21 of 24 |
| energy | 100 | 384 | 51 (13%) | -4.15e-04 | 2.95e-03 | 1.7e-03 | 0 of 24 | 15 of 24 |
| scan | 100 | 384 | 314 (82%) | -7.92e-05 | 6.64e-06 | 3.2e-04 | 19 of 24 | 21 of 24 |
| thermal | 50 | 384 | 369 (96%) | -7.35e-06 | 3.03e-07 | 2.3e-05 | 23 of 24 | 22 of 24 |

| seed | the code's pick (largest kg per cost) | its kg | of which drift | s.e. | pick with the drift removed (largest gain per cost) | the run's logged choice |
|---|---|---|---|---|---|---|
| 0 | calphad | +4.30e-05 | +1.30e-06 | 1.2e-04 | energy (gain 7.64e-03) | calphad |
| 1 | calphad | +1.36e-04 | +1.12e-05 | 9.0e-05 | calphad (gain 1.25e-04) | calphad |
| 2 | calphad | +7.51e-06 | +7.51e-06 | 1.5e-05 | energy (gain 1.26e-03) | calphad |
| 3 | energy | +4.50e-03 | +6.14e-04 | 1.7e-03 | energy (gain 3.88e-03) | energy |
| 4 | calphad | +8.17e-06 | +8.17e-06 | 7.1e-06 | energy (gain 7.26e-03) | calphad |
| 5 | energy | +6.93e-03 | +5.44e-03 | 3.5e-03 | energy (gain 1.50e-03) | energy |
| 6 | energy | +2.56e-03 | -7.97e-03 | 5.5e-03 | energy (gain 1.05e-02) | energy |
| 7 | energy | +1.25e-02 | -1.02e-02 | 8.1e-03 | energy (gain 2.27e-02) | energy |
| 8 | energy | +3.62e-03 | -8.09e-03 | 8.3e-03 | energy (gain 1.17e-02) | energy |
| 9 | energy | +8.14e-03 | +6.06e-03 | 4.6e-03 | energy (gain 2.17e-03) | energy |
| 10 | energy | +5.66e-03 | +4.98e-03 | 1.7e-03 | energy (gain 8.38e-04) | energy |
| 11 | energy | +9.84e-03 | +8.96e-03 | 2.8e-03 | energy (gain 8.79e-04) | energy |
| 12 | energy | +1.38e-03 | +6.95e-05 | 1.2e-03 | calphad (gain 2.02e-05) | energy |
| 13 | energy | +4.47e-03 | +3.00e-03 | 2.1e-03 | energy (gain 1.46e-03) | energy |
| 14 | energy | +1.14e-02 | +3.37e-03 | 3.0e-03 | energy (gain 1.19e-02) | energy |
| 15 | energy | +7.24e-04 | -2.20e-03 | 6.1e-03 | energy (gain 3.66e-03) | energy |
| 16 | energy | +2.42e-03 | +1.60e-03 | 9.4e-04 | energy (gain 8.98e-04) | energy |
| 17 | energy | +3.47e-02 | +7.18e-04 | 5.4e-03 | energy (gain 3.39e-02) | energy |
| 18 | energy | +3.25e-03 | -2.71e-03 | 3.9e-03 | energy (gain 5.95e-03) | energy |
| 19 | energy | +1.05e-02 | +1.03e-02 | 1.9e-03 | energy (gain 8.69e-04) | energy |
| 20 | calphad | +7.12e-05 | +7.12e-05 | 1.1e-04 | energy (gain 6.23e-03) | calphad |
| 21 | energy | +6.56e-03 | +6.27e-03 | 9.7e-04 | energy (gain 3.54e-04) | energy |
| 22 | energy | +1.05e-02 | -1.17e-02 | 8.6e-03 | energy (gain 2.22e-02) | energy |
| 23 | calphad | +1.04e-05 | +1.04e-05 | 2.6e-06 | energy (gain 2.52e-03) | calphad |

The rebuilt pick is the group the run logged at 24 of 24 states. The picked candidate's kg is under 2 standard errors at 14 of 24 and all drift at 4 of 24. With the drift removed the same candidates give another group at 6 of 24 states (by kg per cost: {'calphad': 6, 'energy': 18}; by gain per cost: {'energy': 22, 'calphad': 2}).
