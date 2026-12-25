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

Replicate 0 gives the run's logged group and value at 1 of 1 states.
Over all states, by kg per cost (the code's rule): two redraws of the fantasies pick the same group 43% of the time and the same candidate 43%; a redraw picks the pooled choice's group 50% and its candidate 50% of the time.
By gain per cost: the same group 57%, the same candidate 25%; the pooled choice's group 75%, its candidate 50%.

## How large the noise and the drift are, by group

For each candidate: the mean of kg over the R replicates, its standard deviation across replicates
(the spread of the 8-fantasy estimate the run uses), and the same for gain. 'Offset' asks whether the
pooled drift is a fixed offset: t = pooled drift / its standard error over replicates; with pure noise
about 5% of candidates would have |t| > 2.

| state | group | candidates | median of mean kg | median sd of kg across replicates | candidates with sd above |mean kg| | median of mean gain | median sd of gain | candidates with gain 0 in every replicate | median of pooled drift | candidates with |t| > 2 for the drift | pooled drift as a share of pooled |kg|, median |
|---|---|---|---|---|---|---|---|---|---|---|---|
| start (1 states) | calphad | 16 | -2.9e-07 | 4.9e-06 | 6 (38%) | 0.0e+00 | 0.0e+00 | 10 | -2.9e-07 | 10 (62%) | 1.00 |
| start (1 states) | powder | 16 | -3.9e-04 | 1.3e-04 | 4 (25%) | 8.7e-05 | 8.2e-05 | 7 | -4.8e-04 | 13 (81%) | 1.15 |
| start (1 states) | energy | 16 | +8.8e-04 | 1.7e-03 | 11 (69%) | 1.9e-03 | 1.4e-03 | 1 | -9.5e-04 | 8 (50%) | 1.17 |
| start (1 states) | scan | 16 | -2.0e-05 | 1.1e-04 | 12 (75%) | 0.0e+00 | 0.0e+00 | 12 | -2.1e-05 | 7 (44%) | 1.00 |
| start (1 states) | thermal | 16 | +1.4e-05 | 1.6e-05 | 9 (56%) | 0.0e+00 | 0.0e+00 | 16 | +1.4e-05 | 10 (62%) | 1.00 |

## The picked candidate

For the candidate the run's own fantasies pick (replicate 0): its kg in that replicate, the mean and
standard deviation of its kg over all replicates, and the mean gain and mean drift.

| seed | state | group | cost | kg, the run's fantasies | mean kg over replicates | sd across replicates | mean gain | mean drift | replicates in which its kg is negative |
|---|---|---|---|---|---|---|---|---|---|
| 0 | step0 | calphad | 1 | +4.30e-05 | +3.24e-05 | 2.8e-05 | 2.37e-05 | +8.80e-06 | 1 of 8 |
