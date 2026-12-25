# Does pKGFN's step survive redrawing its 8 fantasies? (written by `kg_replicates.py`)

Each row is one state of a published pKGFN (a) run, with its models, recommendation, inner set,
candidates and window draws as the run had them. The acquisition step is repeated R times with only
the fantasy normals redrawn; replicate 0 uses the run's own and must give the run's logged step.
kg is the value the code computes, gain = kg - drift, and the rule is the largest value per cost over
all groups and candidates. 'Pooled' is the mean over all R replicates (8 R fantasies). Leaving the
replicate itself out of the pool would be cleaner, but between two near-tied candidates it makes every
replicate disagree with its own complement, so the pool includes it.

States after step 0 need the run's NUTS refits. NUTS draws depend on the thread count, and the
published (a) runs used 2 threads, so these states are rebuilt with 2 (`PKGFN_REBUILD_THREADS=2`);
'rebuilt best value per group' compares replicate 0 with the run's log for every group the log holds.

## Which step is taken

| seed | state | the run's logged group | replicate 0 reproduces it | largest relative difference between a group's rebuilt and logged best value | groups picked by kg per cost over R replicates | pairs of replicates with the same group / same candidate | a replicate's pick is the pooled pick: group / candidate | groups picked by gain per cost | pairs with the same group / candidate | pick is the pooled pick: group / candidate |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | step0 | calphad | yes | not stored | calphad 4, energy 4 | 12 / 12 of 28 | 4 / 4 of 8 | energy 6, calphad 2 | 16 / 7 of 28 | 6 / 4 of 8 |
| 1 | step0 | calphad | yes | not stored | calphad 8 | 28 / 13 of 28 | 8 / 5 of 8 | calphad 8 | 28 / 28 of 28 | 8 / 8 of 8 |
| 2 | step0 | calphad | yes | not stored | energy 6, calphad 2 | 16 / 7 of 28 | 6 / 3 of 8 | energy 8 | 28 / 9 of 28 | 8 / 4 of 8 |
| 3 | step0 | energy | yes | not stored | energy 8 | 28 / 13 of 28 | 8 / 5 of 8 | energy 8 | 28 / 28 of 28 | 8 / 8 of 8 |
| 0 | step60 | scan | yes | 5e-09 (6 groups) | scan 4, calphad 2 | 7 / 7 of 15 | 4 / 4 of 6 | energy 4, powder 2 | 7 / 6 of 15 | 4 / 4 of 6 |
| 0 | step180 | scan | yes | 5e-07 (7 groups) | scan 2, calphad 1, density 1 | 1 / 1 of 6 | 2 / 2 of 4 | energy 2, scan 1, powder 1 | 1 / 1 of 6 | 1 / 1 of 4 |
| 3 | step60 | calphad | yes | 2e-10 (5 groups) | calphad 6 | 15 / 15 of 15 | 6 / 6 of 6 | energy 6 | 15 / 3 of 15 | 6 / 1 of 6 |
| 3 | step180 | mech | yes | 8e-08 (6 groups) | mech 2, calphad 1, energy 1 | 1 / 0 of 6 | 0 / 0 of 4 | energy 2, calphad 1, powder 1 | 1 / 0 of 6 | 2 / 1 of 4 |
| 6 | step60 | calphad | yes | 2e-09 (5 groups) | calphad 4, energy 2 | 7 / 3 of 15 | 4 / 2 of 6 | powder 5, energy 1 | 10 / 0 of 15 | 5 / 1 of 6 |
| 7 | step120 | energy | yes | 3e-09 (5 groups) | energy 4 | 6 / 3 of 6 | 4 / 3 of 4 | energy 4 | 6 / 3 of 6 | 4 / 3 of 4 |
| 0 | budget | mech | yes | 2e-07 (6 groups) | energy 2, mech 1 | 1 / 1 of 3 | 2 / 2 of 3 | energy 3 | 3 / 3 of 3 | 3 / 3 of 3 |

Replicate 0 gives the run's logged group and value at 11 of 11 states.

| states | rule | two redraws pick the same group | the same candidate | a redraw picks the pooled choice's group | its candidate |
|---|---|---|---|---|---|
| start (4) | kg per cost (the code's) | 75% | 40% | 81% | 53% |
| start (4) | gain per cost | 89% | 64% | 94% | 75% |
| mid-run (6) | kg per cost (the code's) | 59% | 46% | 67% | 57% |
| mid-run (6) | gain per cost | 63% | 21% | 73% | 37% |
| budget (1) | kg per cost (the code's) | 33% | 33% | 67% | 67% |
| budget (1) | gain per cost | 100% | 100% | 100% | 100% |
| all (11) | kg per cost (the code's) | 69% | 42% | 74% | 55% |
| all (11) | gain per cost | 80% | 49% | 85% | 58% |

## How large the noise and the drift are, by group

For each candidate: the mean of kg over the R replicates, its standard deviation across replicates
(the spread of the 8-fantasy estimate the run uses), and the same for gain. 'Offset' asks whether the
pooled drift is a fixed offset: t = pooled drift / its standard error over replicates; with pure noise
about 5% of candidates would have |t| > 2.

| state | group | candidates | median of mean kg | median sd of kg across replicates | candidates with sd above |mean kg| | median of mean gain | median sd of gain | candidates with gain 0 in every replicate | median of pooled drift | candidates with |t| > 2 for the drift | pooled drift as a share of pooled |kg|, median |
|---|---|---|---|---|---|---|---|---|---|---|---|
| start (4 states) | calphad | 64 | -3.7e-08 | 1.8e-06 | 22 (34%) | 0.0e+00 | 0.0e+00 | 42 | -3.9e-07 | 37 (58%) | 1.00 |
| start (4 states) | powder | 64 | -5.3e-05 | 3.4e-05 | 17 (27%) | 3.9e-06 | 5.6e-06 | 14 | -5.4e-05 | 56 (88%) | 1.03 |
| start (4 states) | energy | 64 | +8.0e-04 | 6.4e-04 | 33 (52%) | 5.8e-04 | 3.2e-04 | 1 | -2.6e-04 | 27 (42%) | 0.63 |
| start (4 states) | scan | 64 | -1.1e-04 | 1.3e-04 | 27 (42%) | 5.8e-06 | 2.6e-06 | 22 | -1.2e-04 | 53 (83%) | 1.02 |
| start (4 states) | thermal | 64 | +4.0e-08 | 1.3e-06 | 23 (36%) | 0.0e+00 | 0.0e+00 | 62 | +4.0e-08 | 51 (80%) | 1.00 |
| mid-run (6 states) | calphad | 96 | -8.6e-10 | 3.9e-08 | 41 (43%) | 0.0e+00 | 0.0e+00 | 93 | -1.3e-09 | 56 (58%) | 1.00 |
| mid-run (6 states) | powder | 96 | -2.5e-05 | 1.5e-05 | 26 (27%) | 7.7e-06 | 1.2e-05 | 32 | -6.8e-05 | 81 (84%) | 1.07 |
| mid-run (6 states) | energy | 96 | -5.5e-07 | 9.9e-06 | 35 (36%) | 2.2e-06 | 2.6e-06 | 37 | -6.7e-06 | 43 (45%) | 1.00 |
| mid-run (6 states) | scan | 96 | +2.6e-06 | 9.2e-06 | 41 (43%) | 0.0e+00 | 0.0e+00 | 81 | +2.6e-06 | 55 (57%) | 1.00 |
| mid-run (6 states) | thermal | 87 | -7.7e-07 | 2.0e-06 | 40 (46%) | 0.0e+00 | 0.0e+00 | 87 | -7.7e-07 | 51 (59%) | 1.00 |
| mid-run (6 states) | density | 1 | +7.8e-07 | 4.6e-05 | 1 (100%) | 0.0e+00 | 0.0e+00 | 1 | +7.8e-07 | 0 (0%) | 1.00 |
| mid-run (6 states) | mech | 10 | +2.4e-06 | 6.2e-05 | 10 (100%) | 0.0e+00 | 0.0e+00 | 10 | +2.4e-06 | 0 (0%) | 1.00 |
| budget (1 states) | calphad | 16 | -2.2e-09 | 1.6e-08 | 14 (88%) | 0.0e+00 | 0.0e+00 | 16 | -2.2e-09 | 2 (12%) | 1.00 |
| budget (1 states) | powder | 16 | -1.4e-06 | 4.9e-06 | 12 (75%) | 1.5e-05 | 3.9e-06 | 0 | -1.6e-05 | 16 (100%) | 7.86 |
| budget (1 states) | energy | 16 | +2.0e-06 | 9.5e-07 | 5 (31%) | 5.1e-06 | 1.9e-06 | 0 | -3.0e-06 | 14 (88%) | 1.33 |
| budget (1 states) | scan | 16 | -4.9e-08 | 2.3e-06 | 8 (50%) | 3.6e-08 | 6.3e-08 | 7 | -9.0e-07 | 6 (38%) | 1.00 |
| budget (1 states) | thermal | 14 | +1.3e-07 | 1.0e-06 | 14 (100%) | 0.0e+00 | 0.0e+00 | 13 | +1.3e-07 | 0 (0%) | 1.00 |
| budget (1 states) | mech | 1 | -1.5e-05 | 5.6e-05 | 1 (100%) | 0.0e+00 | 0.0e+00 | 1 | -1.5e-05 | 0 (0%) | 1.00 |

## The picked candidate

For the candidate the run's own fantasies pick (replicate 0): its kg in that replicate, the mean and
standard deviation of its kg over all replicates, the mean gain and mean drift, in how many replicates
its gain is exactly 0 (the measurement moves the inner maximizer in none of the 8 fantasies), and
whether it is also the pick by gain per cost in replicate 0.

| seed | state | group | cost | kg, the run's fantasies | mean kg over replicates | sd across replicates | mean gain | mean drift | replicates in which its kg is negative | replicates in which its gain is 0 | also the pick by gain |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | step0 | calphad | 1 | +4.30e-05 | +3.24e-05 | 2.8e-05 | 2.37e-05 | +8.80e-06 | 1 of 8 | 3 of 8 | no |
| 1 | step0 | calphad | 1 | +1.36e-04 | +1.28e-04 | 3.9e-05 | 1.53e-04 | -2.58e-05 | 0 of 8 | 0 of 8 | yes |
| 2 | step0 | calphad | 1 | +7.51e-06 | +6.50e-06 | 7.2e-06 | 0.00e+00 | +6.50e-06 | 1 of 8 | 8 of 8 | no |
| 3 | step0 | energy | 100 | +4.50e-03 | +3.55e-03 | 6.6e-04 | 3.77e-03 | -2.21e-04 | 0 of 8 | 0 of 8 | yes |
| 0 | step60 | scan | 100 | +1.32e-04 | +9.82e-05 | 5.5e-05 | 1.22e-06 | +9.70e-05 | 0 of 6 | 5 of 6 | no |
| 0 | step180 | scan | 100 | +4.03e-05 | +2.41e-05 | 1.1e-05 | 6.25e-06 | +1.78e-05 | 0 of 4 | 0 of 4 | no |
| 3 | step60 | calphad | 1 | +5.81e-06 | +7.23e-06 | 7.4e-07 | 0.00e+00 | +7.23e-06 | 0 of 6 | 6 of 6 | no |
| 3 | step180 | mech | 300 | +4.66e-05 | +3.34e-06 | 5.2e-05 | 0.00e+00 | +3.34e-06 | 2 of 4 | 4 of 4 | no |
| 6 | step60 | calphad | 1 | +1.03e-06 | +1.44e-06 | 8.0e-07 | 0.00e+00 | +1.44e-06 | 0 of 6 | 6 of 6 | no |
| 7 | step120 | energy | 100 | +1.15e-04 | +1.26e-04 | 2.6e-05 | 1.34e-04 | -7.91e-06 | 0 of 4 | 0 of 4 | no |
| 0 | budget | mech | 300 | +2.56e-05 | -1.53e-05 | 5.6e-05 | 0.00e+00 | -1.53e-05 | 1 of 3 | 3 of 3 | no |

With the run's own fantasies, the step taken is also the pick by gain per cost at 2 of 11 states, and its gain is exactly 0 at 6.

## One line per state

The step the run took (the pick of its own fantasies), how much of its value is gain over all R x 8 fantasies,
t = mean drift / its standard error over the R replicates, and what the two rules pick over the R replicates.

| seed | state | spend | the run's step (cost) | its kg, the run's fantasies | mean kg | mean gain | fantasies' share of kg that is gain | replicates with gain exactly 0 | t of the drift | picks by kg per cost | picks by gain per cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | step0 | 16816 | calphad (1) | +4.30e-05 | +3.24e-05 | 2.37e-05 | 73% | 3 of 8 | +0.6 | calphad 4, energy 4 | energy 6, calphad 2 |
| 1 | step0 | 16816 | calphad (1) | +1.36e-04 | +1.28e-04 | 1.53e-04 | 120% | 0 of 8 | -1.1 | calphad 8 | calphad 8 |
| 2 | step0 | 16816 | calphad (1) | +7.51e-06 | +6.50e-06 | 0.00e+00 | 0% | 8 of 8 | +2.6 | energy 6, calphad 2 | energy 8 |
| 3 | step0 | 16816 | energy (100) | +4.50e-03 | +3.55e-03 | 3.77e-03 | 106% | 0 of 8 | -1.0 | energy 8 | energy 8 |
| 0 | step60 | 20589 | scan (100) | +1.32e-04 | +9.82e-05 | 1.22e-06 | 1% | 5 of 6 | +4.1 | scan 4, calphad 2 | energy 4, powder 2 |
| 0 | step180 | 30271 | scan (100) | +4.03e-05 | +2.41e-05 | 6.25e-06 | 26% | 0 of 4 | +5.5 | scan 2, calphad 1, density 1 | energy 2, scan 1, powder 1 |
| 3 | step60 | 20143 | calphad (1) | +5.81e-06 | +7.23e-06 | 0.00e+00 | 0% | 6 of 6 | +23.9 | calphad 6 | energy 6 |
| 3 | step180 | 29824 | mech (300) | +4.66e-05 | +3.34e-06 | 0.00e+00 | 0% | 4 of 4 | +0.1 | mech 2, calphad 1, energy 1 | energy 2, calphad 1, powder 1 |
| 6 | step60 | 19648 | calphad (1) | +1.03e-06 | +1.44e-06 | 0.00e+00 | 0% | 6 of 6 | +4.4 | calphad 4, energy 2 | powder 5, energy 1 |
| 7 | step120 | 24366 | energy (100) | +1.15e-04 | +1.26e-04 | 1.34e-04 | 106% | 0 of 4 | -2.3 | energy 4 | energy 4 |
| 0 | budget | 41894 | mech (300) | +2.56e-05 | -1.53e-05 | 0.00e+00 | -0% | 3 of 3 | -0.5 | energy 2, mech 1 | energy 3 |

After step 0: at 5 of 7 states the step the run took has a gain of exactly 0 in all replicates or all but one, and at 6 of 7 the group picked most often by gain per cost is another group.

## Each group's best candidate per unit cost, pooled over the replicates

For each group: the largest pooled kg per cost over its candidates, then the largest pooled gain per cost
(x 1e-6; '-' when the group has no candidate). The last two columns give the group with the largest
value in the row under each rule.

| seed | state | calphad: kg, gain | powder: kg, gain | energy: kg, gain | scan: kg, gain | thermal: kg, gain | density: kg, gain | mech: kg, gain | largest kg per cost | largest gain per cost |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | step0 | +32.448, 23.652 | -0.026, 0.598 | +33.109, 56.824 | +0.225, 0.005 | +0.565, 0.000 | - | - | energy | energy |
| 1 | step0 | +127.954, 153.334 | +0.128, 0.377 | +22.551, 73.012 | +1.167, 0.994 | +0.013, 0.027 | - | - | calphad | calphad |
| 2 | step0 | +6.496, 0.000 | +0.012, 0.036 | +17.355, 6.978 | +0.530, 0.311 | +0.219, 0.000 | - | - | energy | energy |
| 3 | step0 | +0.575, 0.000 | +0.158, 0.278 | +35.499, 37.707 | +0.591, 1.050 | +0.053, 0.000 | - | - | energy | energy |
| 0 | step60 | +0.801, 0.466 | +0.022, 0.469 | +0.588, 1.285 | +0.982, 0.076 | +0.027, 0.000 | - | +0.043, 0.000 | scan | energy |
| 0 | step180 | +0.101, 0.000 | -0.002, 0.115 | +0.042, 0.081 | +0.241, 0.063 | +0.008, 0.000 | +0.004, 0.000 | +0.004, 0.000 | scan | powder |
| 3 | step60 | +7.225, 0.000 | +0.051, 0.189 | +2.872, 2.037 | +0.277, 0.000 | +0.014, 0.000 | - | - | calphad | energy |
| 3 | step180 | +0.014, 0.000 | +0.005, 0.028 | +0.063, 0.062 | +0.081, 0.000 | +0.060, 0.000 | - | +0.015, 0.000 | scan | energy |
| 6 | step60 | +1.438, 0.000 | +0.073, 0.219 | +0.759, 0.111 | +0.132, 0.000 | +0.203, 0.000 | - | - | calphad | powder |
| 7 | step120 | +0.595, 0.000 | +0.001, 0.175 | +1.258, 1.360 | +0.088, 0.045 | +0.092, 0.000 | - | - | energy | energy |
| 0 | budget | +0.028, 0.000 | +0.003, 0.069 | +0.098, 0.242 | +0.051, 0.117 | +0.006, 0.002 | - | -0.051, 0.000 | energy | energy |

## The same data, other NUTS draws

States rebuilt with 1-thread NUTS refits: the run's data and seeds, but not the run's draws, so replicate 0
is not expected to give the logged step. They show what the step depends on besides the fantasies.

| seed | state | the run's logged group | replicate 0 reproduces it | largest relative difference between a group's rebuilt and logged best value | groups picked by kg per cost over R replicates | pairs of replicates with the same group / same candidate | a replicate's pick is the pooled pick: group / candidate | groups picked by gain per cost | pairs with the same group / candidate | pick is the pooled pick: group / candidate |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | step60 | scan | NO | not stored | calphad 6 | 15 / 4 of 15 | 6 / 3 of 6 | calphad 6 | 15 / 15 of 15 | 6 / 6 of 6 |
