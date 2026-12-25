# Does pKGFN's step survive redrawing its 8 fantasies? (written by `kg_replicates.py`)

Each row is one state of a published pKGFN (a) run, with its models, recommendation, inner set,
candidates and window draws as the run had them. The acquisition step is repeated R times with only
the fantasy normals redrawn; replicate 0 uses the run's own and must give the run's logged step.
kg is the value the code computes, gain = kg - drift, and the rule is the largest value per cost over
all groups and candidates. 'Pooled' is the mean over all R replicates (8 R fantasies). Leaving the
replicate itself out of the pool would be cleaner, but between two near-tied candidates it makes every
replicate disagree with its own complement, so the pool includes it.

## Which step is taken

| seed | state | the run's logged group | replicate 0 reproduces it | groups picked by kg per cost over R replicates | pairs of replicates with the same group / same candidate | a replicate's pick is the pooled pick: group / candidate | groups picked by gain per cost | pairs with the same group / candidate | pick is the pooled pick: group / candidate |
|---|---|---|---|---|---|---|---|---|---|
| 0 | step0 | calphad | yes | calphad 4, energy 4 | 12 / 12 of 28 | 4 / 4 of 8 | energy 6, calphad 2 | 16 / 7 of 28 | 6 / 4 of 8 |
| 1 | step0 | calphad | yes | calphad 8 | 28 / 13 of 28 | 8 / 5 of 8 | calphad 8 | 28 / 28 of 28 | 8 / 8 of 8 |
| 2 | step0 | calphad | yes | energy 6, calphad 2 | 16 / 7 of 28 | 6 / 3 of 8 | energy 8 | 28 / 9 of 28 | 8 / 4 of 8 |

Replicate 0 gives the run's logged group and value at 3 of 3 states.
Over all states, by kg per cost (the code's rule): two redraws of the fantasies pick the same group 67% of the time and the same candidate 38%; a redraw picks the pooled choice's group 75% and its candidate 50% of the time.
By gain per cost: the same group 86%, the same candidate 52%; the pooled choice's group 92%, its candidate 67%.

## How large the noise and the drift are, by group

For each candidate: the mean of kg over the R replicates, its standard deviation across replicates
(the spread of the 8-fantasy estimate the run uses), and the same for gain. 'Offset' asks whether the
pooled drift is a fixed offset: t = pooled drift / its standard error over replicates; with pure noise
about 5% of candidates would have |t| > 2.

| state | group | candidates | median of mean kg | median sd of kg across replicates | candidates with sd above |mean kg| | median of mean gain | median sd of gain | candidates with gain 0 in every replicate | median of pooled drift | candidates with |t| > 2 for the drift | pooled drift as a share of pooled |kg|, median |
|---|---|---|---|---|---|---|---|---|---|---|---|
| start (3 states) | calphad | 48 | +1.9e-07 | 3.7e-06 | 17 (35%) | 0.0e+00 | 0.0e+00 | 26 | -1.2e-07 | 25 (52%) | 1.00 |
| start (3 states) | powder | 48 | -1.8e-04 | 4.2e-05 | 17 (35%) | 6.9e-06 | 1.1e-05 | 11 | -1.9e-04 | 41 (85%) | 1.03 |
| start (3 states) | energy | 48 | +7.3e-04 | 6.9e-04 | 29 (60%) | 5.2e-04 | 3.0e-04 | 1 | -2.8e-04 | 25 (52%) | 1.06 |
| start (3 states) | scan | 48 | -1.2e-04 | 1.4e-04 | 16 (33%) | 5.5e-07 | 1.4e-06 | 18 | -1.2e-04 | 37 (77%) | 1.01 |
| start (3 states) | thermal | 48 | +6.0e-07 | 9.2e-07 | 17 (35%) | 0.0e+00 | 0.0e+00 | 46 | +6.0e-07 | 37 (77%) | 1.00 |

## The picked candidate

For the candidate the run's own fantasies pick (replicate 0): its kg in that replicate, the mean and
standard deviation of its kg over all replicates, and the mean gain and mean drift.

| seed | state | group | cost | kg, the run's fantasies | mean kg over replicates | sd across replicates | mean gain | mean drift | replicates in which its kg is negative |
|---|---|---|---|---|---|---|---|---|---|
| 0 | step0 | calphad | 1 | +4.30e-05 | +3.24e-05 | 2.8e-05 | 2.37e-05 | +8.80e-06 | 1 of 8 |
| 1 | step0 | calphad | 1 | +1.36e-04 | +1.28e-04 | 3.9e-05 | 1.53e-04 | -2.58e-05 | 0 of 8 |
| 2 | step0 | calphad | 1 | +7.51e-06 | +6.50e-06 | 7.2e-06 | 0.00e+00 | +6.50e-06 | 1 of 8 |
