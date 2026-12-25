# pKGFN's knowledge gradient split into gain and drift (written by `kg_drift.py`)

kg = gain + drift for every candidate of the step a published pKGFN (a) run took next. gain is the
mean over the 8 fantasies of how much the inner maximum exceeds the value at the current maximizer
(0 when the maximizer moves in no fantasy); drift is the mean change of the value at the current
maximizer, which carries no information about what to measure. s.e. is the standard error of the
mean over the 8 fantasies.

## The shared starting state (before each run's first step): 21 seeds (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20)

| group | cost | candidates | all drift (gain exactly 0) | mean drift | mean gain | median s.e. | a group's best kg is all drift | a group's best kg is under 2 s.e. |
|---|---|---|---|---|---|---|---|---|
| calphad | 1 | 336 | 295 (88%) | -4.38e-06 | 4.38e-06 | 5.6e-06 | 16 of 21 | 17 of 21 |
| powder | 300 | 336 | 189 (56%) | -1.76e-04 | 5.25e-05 | 6.2e-05 | 15 of 21 | 18 of 21 |
| energy | 100 | 336 | 43 (13%) | -2.75e-04 | 2.92e-03 | 1.7e-03 | 0 of 21 | 13 of 21 |
| scan | 100 | 336 | 266 (79%) | -7.49e-05 | 7.59e-06 | 3.7e-04 | 16 of 21 | 18 of 21 |
| thermal | 50 | 336 | 321 (96%) | -4.78e-06 | 3.46e-07 | 2.3e-05 | 20 of 21 | 20 of 21 |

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

The rebuilt pick is the group the run logged at 21 of 21 states. The picked candidate's kg is under 2 standard errors at 13 of 21 and all drift at 3 of 21. With the drift removed the same candidates give another group at 5 of 21 states (by kg per cost: {'calphad': 5, 'energy': 16}; by gain per cost: {'energy': 19, 'calphad': 2}).
