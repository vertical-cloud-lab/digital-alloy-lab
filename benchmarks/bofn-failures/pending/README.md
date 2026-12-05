# Abandoned runs as pending points: the Dec 4 question

Issue [#274](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/274). At a Dec 4 meeting, Sterling and a
student went through [the student's reading of Ax's trial statuses](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/274#issuecomment-7423510333).
They leaned toward this rule for a stage that fails because of its inputs: put the run on a list of abandoned runs for
that stage, and always add the list to BoTorch's pending points (`X_pending`) with no data, instead of writing down a
made-up penalty. Two questions came with it:

- Does a pending point leave a **"soft bubble"** that also keeps the search away from nearby points, or does it only
  block the exact point? How far does the bubble reach?
- Does the lean fit the [Nov 26 benchmarks](../README.md), which found that a **failure model** matters more than the
  status a failed run gets?

This folder answers both. It also says what I would build into the lab's BOFN code, including the meeting's point 4:
when a run crosses a threshold, the robot's routine has to change.

**Everything here is synthetic.** It uses the same networks, failure layer, seeds and failure draws as the Nov 26
benchmark ([`../README.md`](../README.md)).

## Bottom line

- **There is a soft bubble, and it reaches about one length scale.** In BoTorch's qEI and qLogEI, a candidate half a
  length scale from a pending point keeps 9 % to 36 % of its value, depending on how good the pending point looked.
  The effect is half gone at about 0.8 ℓ and 90 % gone by about 1.8 ℓ, with each input measured in its own length
  scale, so the bubble is an ellipsoid. Inside the aluminum campaigns, a candidate within 0.75 ℓ of a pending run
  keeps almost none of its value and one 1.5 ℓ away keeps all of it (medians).
- **Checked against the Nov 26 benchmark, its finding stands: a failure model matters more than the status.** Run
  the way BoTorch runs pending points (sampled jointly with each candidate, not with Nov 26's kriging believer), the
  per-stage lists cut input-caused failures by a third or more and all but end exact repeats. The campaigns still end
  12 points of the optimum behind node-level viability (90 % CI 6 to 19, Holm p = 0.003) and 13 behind imputing the
  worst value measured, pooled over the four cells. Nov 26 did understate pending points: sampled jointly, its
  `partial` arm gains 18 points. That is not enough to change the ranking. The meeting's case against a made-up
  penalty does hold when 30 % of labels are wrong: there the lists beat imputing far below the worst by 10 points.
- **Why: a failure region is wider than a bubble, and the list only grows.** A cracking alloy cracks at every laser
  setting, but at half strength one pending print reaches only about 0.13 of the laser power and scan speed ranges.
  So the next failure lands just outside the earlier bubbles (1.1 ℓ from the nearest earlier failure, median, on
  aluminum at κ = 1), and two thirds of the print failures are a reprint of a powder lot that has already failed. An abandoned run never returns
  data, so it stays pending for good. With 15 or more runs on a list, a pending run sets the bar in 85 % of Monte
  Carlo samples, and the list changes the chosen design in 7 of 10 scored iterations.
- **On top of a viability model, the lists make no difference this benchmark can resolve.** A constrained
  acquisition gates each pending run by its sampled viability. The model already says these runs fail, so once it
  had switched on, the lists changed no decision (78 scored iterations in two aluminum cells). Keeping the lists for
  good (+0.7 points, pooled) or only until the model switches on (−0.7) moves the result less than rerunning
  viability alone on other random numbers does in single cells (by 3.8 to 8.1 points in the aluminum cells).
- **A correction to Nov 26:** rerun on other random numbers, node-level viability lands level with the other failure
  models in the edge cell, so that cell doesn't separate them after all ([below](#a-correction-to-nov-26)).
- **What I would build:** keep the per-stage lists as proposed, but make each one the 0-labels of a viability node
  for its stage instead of keeping its runs pending for good. Use `X_pending` for runs in flight. Have the workflow
  write each stage's status (point 4). Fix the GP network's fresh draws first.
  [Details below](#what-i-would-implement-in-the-bofn-code).

## The soft bubble

### In BoTorch

BoTorch's Monte Carlo acquisition functions (qEI, qLogEI, qNEI and qLogNEI, Ax's default) add `X_pending` to every
candidate batch. They sample the pending points' outcomes **jointly** with the candidate's, and credit the candidate
only with improvement beyond both the incumbent and the pending points' sampled values. Nothing is written down for
the pending point, neither its acquisition value nor anything else. Its outcome is redrawn from the model, sample by
sample. Two effects follow:

1. **A local bubble.** A candidate close to a pending point moves with it, sample by sample, so it can rarely beat it.
   On top of the point the candidate's value is exactly zero, and it recovers as the posterior correlation between the
   two falls off. The correlation depends on the distance measured in **length scales**, so the bubble is an ellipse
   (an ellipsoid in more inputs) with one axis per input, proportional to that input's length scale.
2. **A raised bar everywhere.** A candidate far from the pending point is uncorrelated with it, but it still has to beat
   the pending point's sampled value. A pending point that looked good raises the bar for every candidate.

[`bubble.py`](bubble.py) measures both in BoTorch 0.18.1. It uses one GP with a fixed length scale ℓ, a pending point,
and a candidate at distance r. The data sit far away, so the posterior near the pending point is the prior. The
pending point "looked" z standard deviations better than the incumbent. BoTorch's qEI and qLogEI agree with the
bivariate-normal formula to within 0.003.

![The soft bubble](../figures/pending_bubble.png)

*Left: a candidate's value with the pending point, as a share of its value without, against its distance in length
scales. Lines are the formula; o is BoTorch's qEI and x is qLogEI. Dotted lines mark the far-field level. Middle: the
kriging believer that the Nov 26 benchmark used to emulate pending points, against BoTorch. Right: the bubble with
two inputs whose length scales differ (ARD) is an ellipse.*

| Pending point looked (z) | value at 0.5 ℓ | at 1 ℓ | at 2 ℓ | far field | half of the far field at | 90 % of it at |
|---|---|---|---|---|---|---|
| 1 sd worse than the incumbent (−1) | 36 % | 64 % | 87 % | 91 % | 0.65 ℓ | 1.6 ℓ |
| as good as the incumbent (0) | 24 % | 44 % | 66 % | 71 % | 0.76 ℓ | 1.8 ℓ |
| 1 sd better (+1) | 15 % | 28 % | 42 % | 45 % | 0.78 ℓ | 1.85 ℓ |
| 2 sd better (+2) | 9 % | 17 % | 26 % | 28 % | 0.76 ℓ | 1.8 ℓ |

*RBF kernel, BoTorch's default since 0.12. With a Matérn-5/2 kernel the half-way radius is 0.54–0.65 ℓ and the 90 %
radius 1.5–1.8 ℓ.*

**So yes, there is a soft bubble, and it reaches about one length scale.** Within half a length scale a candidate
keeps 9–36 % of its value, depending on how good the pending point looked, and by two length scales the bubble has
mostly faded. The far-field level is a separate effect: it applies to every candidate, near or far.

**The kriging believer understated the bubble.** The Nov 26 benchmark added each pending point's missing outputs at
the posterior mean and kept the incumbent. That leaves 92 % of the value on top of a pending point that looked 1 sd
better than the incumbent (z = +1), and 99.6 % at z = +2. In other words, almost no bubble, because the believer's
mean still beats the incumbent. It also has no far-field effect. This is why the benchmark below reruns the lean with
joint sampling.

### In the lab's networks

In a function network, an abandoned run's completed stages are in their nodes' training data, so its uncertainty
starts at the stage that failed. A pending point is a design in BoTorch, but in practice it acts on the failing node:
the bubble lives in that node's input space (for the aluminum print: laser power P, scan speed v, CALPHAD's freezing
range f and nucleant g, and powder quality q), scaled by that node's length scales.

Fitted length scales of the failing node (the aluminum print and the copper Mines DED session), median over the new
runs, with every input on a scale of about 0 to 1 ([`tables_pending.md`](tables_pending.md)):

| Node | iteration | power P | scan speed v | alloy and powder inputs |
|---|---|---|---|---|
| aluminum print (`rho`), κ = 1 | 10 | 0.34 | 0.76 | 0.73 to 0.79 (f, g, q) |
| | 20 | 0.17 | 0.17 | 0.49 to 0.91 |
| | 30 | 0.16 | 0.17 | 0.45 to 0.87 |
| aluminum print, κ = 0 | 30 | 0.26 | 0.26 | 0.39 to 1.06 |
| copper Mines DED (`rho_m`), hand-written truth | 30 | 0.18 | 0.22 | 0.99 to 1.75 (f, g, h, q, ρ_u) |
| copper Mines DED, physics truth | 30 | 0.15 | 0.17 | 0.92 to 1.78 |

Within 20 iterations, the length scales of power and speed shrink to about a sixth of their ranges. Those of the
alloy and powder inputs stay at half their range or more. So a pending print is at half strength within about 0.13 of
the power and speed ranges around it (0.78 × 0.17). Along the alloy's inputs its bubble reaches several times further.
When the search reprints a powder lot that has already failed, only P and v change, and there the bubble is small.

**Inside the campaigns.** [`bubble_network.py`](bubble_network.py) replays eight aluminum campaigns (κ = 1) of
`pend_node` (the lists alone) and eight of `viab_node_pend` (the lists on top of node-level viability), the same runs
as in `results/`. Every fifth iteration, it scores the whole candidate pool twice from the same Monte Carlo samples,
once with the pending runs and once without. It records each candidate's distance to the nearest pending run in the
print node's length scales.

![The bubble inside the aluminum campaigns](../figures/pending_bubble_network.png)

*Left: a candidate's value with the pending list, as a share of its value without, against its distance to the
nearest pending run (median and interquartile range over 29,064 candidate scores in 54 scored iterations of
`pend_node`, and 17,503 in 51 of `viab_node_pend`). The dashed and dotted lines are BoTorch's bubble at half strength
and 90 % faded, from above. Right: by the number of runs on the list, how often the list changed the chosen design
(bars), and for `pend_node` the share of Monte Carlo samples in which a pending run set the bar (line).*

| Distance to the nearest pending run | candidates | value kept with the list (`pend_node`), median | interquartile range |
|---|---|---|---|
| under 0.25 ℓ | 959 | 0 % | 0 to 1 % |
| 0.25 to 0.5 ℓ | 3,324 | 0 % | 0 to 4 % |
| 0.5 to 0.75 ℓ | 4,002 | 0 % | 0 to 18 % |
| 0.75 to 1 ℓ | 3,636 | 8 % | 0 to 69 % |
| 1 to 1.5 ℓ | 5,205 | 66 % | 4 to 100 % |
| 1.5 to 2 ℓ | 3,746 | 100 % | 42 to 100 % |
| 2 to 3 ℓ | 4,455 | 100 % | 67 to 100 % |
| 3 ℓ or more | 3,737 | 100 % | 92 to 100 % |

- **The bubble in the campaigns is harder than the textbook one, and about as wide.** Inside 0.75 ℓ a candidate
  keeps almost nothing (BoTorch's single pending point leaves 15 % at 0.5 ℓ when it looked 1 sd better), and by 1.5
  to 2 ℓ the value is back. It is harder because the runs on a list cluster, and each was chosen because the model
  rated it highly. The model still does, because a pending run doesn't retrain the GP.
- **The far field shows up as pile-up.** Far from every pending run, the median candidate keeps its value, but 24 %
  of candidates 3 ℓ or more away lose more than a tenth of it, and 10 % lose more than half. The effect grows with
  the list. With up to 4 runs on it, a pending run sets the bar in 27 % of samples and the list changes the chosen
  design in 35 % of scored iterations. With 15 or more runs, it does so in 85 % and 70 %. Over all scored iterations,
  the list changed the choice in 24 of 54.
- **With a viability model on, the lists are inert.** In `viab_node_pend` the lists changed the choice in 3 of the 9
  scored iterations before the print's viability model switched on (fewer than 3 zeros), and in none of the 42 after.
  The model's mean gate on a pending run was at most 0.007. The model already says the run fails, so a constrained
  acquisition credits it with no improvement. Six campaigns of the edge cell, where the cracking boundary touches the
  optimum, give the same result: 2 of 3 scored iterations changed before the model switched on, none of 36 after,
  and the mean gate was at most 0.05 ([`bubble_network_edge.json`](bubble_network_edge.json)).

## The lean in the benchmark

Five arms were added, each on the Nov 26 seeds and failure draws. Every other arm is a Nov 26 run, reused unchanged.

| Arm | Pending runs (sampled jointly with each candidate) | Failure model |
|---|---|---|
| `pend_node`: the Dec 4 lean | each stage's abandoned list, for good; the stages a run completed are fit | none |
| `viab_node_pend` | the same lists | node-level viability (Nov 26's `viab_node`) |
| `viab_node_pend3` | the same lists, only until the stage's viability model switches on (3 zeros) | node-level viability |
| `partial_joint` | every blocked run, for its missing nodes (Nov 26's `partial`, Ax ≥ 1.2.4) | none |
| `viab_node_mc` | none | node-level viability, on other Monte Carlo base samples (a control) |

Transient faults are handled as in Nov 26's `keep` and `viab_node`: their data are kept, and nothing is pending.

![Best alloy after $100k, every arm, six cells](../figures/pending_results.png)

*Best alloy demonstrated after $100k, % of each cell's optimum, mean ± 1 SE over seeds. Filled, with bold labels:
the arms added for this question. Open: the Nov 26 runs. The dotted line is `viab_node`'s mean. Every number is in
[`tables_pending.md`](tables_pending.md).*

<!-- celltable:start -->
| Arm | Al κ=1 | Al κ=0 | Cu, hand-written | Cu, physics | Al κ=1, edge | Al κ=1, mislabelled |
|---|---|---|---|---|---|---|
| no failures (reference) | 90 ± 2 | 77 ± 7 | 75 ± 7 | 82 ± 6 | 90 ± 2 | 90 ± 2 |
| `keep`: partial data, nothing pending | 61 ± 8 | 22 ± 5 | 65 ± 7 | 74 ± 10 | 52 ± 8 | 61 ± 8 |
| `partial`: Ax ≥ 1.2.4, kriging believer | 65 ± 9 | 36 ± 8 | 49 ± 10 | 59 ± 12 | 51 ± 9 | 65 ± 9 |
| **`partial_joint`** | 80 ± 5 | 55 ± 8 | 62 ± 8 | 87 ± 2 | 61 ± 6 |  |
| **`pend_node`: the Dec 4 lean** | 76 ± 6 | 55 ± 8 | 53 ± 9 | 79 ± 8 | 60 ± 6 | 81 ± 4 |
| `impute`: the worst value measured | 86 ± 4 | 80 ± 6 | 61 ± 9 | 90 ± 1 | 76 ± 5 | 82 ± 4 |
| `impute_extreme`: far below the worst | 82 ± 3 |  | 72 ± 4 |  |  | 71 ± 5 |
| `viab_node`: node-level viability | 90 ± 2 | 66 ± 7 | 72 ± 6 | 83 ± 8 | 86 ± 3 | 87 ± 3 |
| **`viab_node_mc`: other random numbers** | 86 ± 3 | 70 ± 8 |  |  | 78 ± 4 |  |
| **`viab_node_pend`** | 82 ± 6 | 76 ± 7 | 71 ± 7 | 88 ± 3 | 77 ± 5 | 84 ± 3 |
| **`viab_node_pend3`** | 86 ± 2 | 64 ± 9 | 72 ± 4 | 88 ± 2 | 81 ± 6 |  |

*Best alloy after $100k, % of the optimum, mean ± SE. Seeds per cell: 20, 16, 16, 12, 16, 20 (`impute_extreme` on the hand-written copper truth: 12). Blank: not run. Arms that don't read labels (`keep`, `partial`, no failures) run identically with and without mislabels.*
<!-- celltable:end -->

Paired over seeds and pooled over the four main cells (points of the optimum; Wilcoxon signed-rank test, Holm
correction over the eight comparisons; 90 % bootstrap CI):

<!-- pooltable:start -->
| Comparison (a − b) | pairs | mean, points | 90 % CI | a wins / loses | Holm p |
|---|---|---|---|---|---|
| `pend_node` − `keep`: what the lists add, with no failure model | 64 | +11.1 | +3.4 to +18.8 | 37 / 25 | 0.212 |
| `pend_node` − `viab_node`: the lists instead of a failure model | 64 | -12.3 | -18.7 to -6.0 | 17 / 46 | 0.003 |
| `pend_node` − `impute`: the lists instead of worst-value imputation | 64 | -13.1 | -19.2 to -6.5 | 18 / 45 | 0.003 |
| `pend_node` − `impute_extreme`: the lists instead of a made-up penalty far below the worst | 32 | -9.2 | -17.2 to -1.2 | 12 / 20 | 0.460 |
| `viab_node_pend` − `viab_node`: the lists on top of node-level viability | 64 | +0.7 | -4.3 to +5.8 | 29 / 34 | 0.821 |
| `partial_joint` − `partial`: joint X_pending vs the Nov 26 believer (Ax ≥ 1.2.4) | 64 | +18.1 | +10.6 to +26.5 | 38 / 25 | 0.029 |
| `viab_node_pend3` − `viab_node`: the lists only until the viability model switches on | 64 | -0.7 | -5.9 to +4.2 | 23 / 36 | 0.460 |
| `viab_node_mc` − `viab_node`: control: the same strategy on other random numbers | 36 | -0.4 | -6.0 to +5.5 | 12 / 24 | 0.460 |
<!-- pooltable:end -->

1. **The lists do part of what the meeting hoped.** Against `keep`, which fits the same partial data with nothing
   pending, they cut input-caused failures by 29 % to 48 % in the four main cells (from 24.0 to 15.5 per campaign on
   aluminum, κ = 1), and repeats by 52 % to 97 % (from 9.2 to 0.7 there). Pooled, they gain 11 points
   (90 % CI +3 to +19, Holm p = 0.21). On aluminum at κ = 0, where most high-solute alloys crack, they gain 33. On
   the hand-written copper truth they lose 12.
2. **A failure model does better, and so does a made-up penalty.** The lists end 12 points behind node-level
   viability (17 wins, 46 losses, Holm p = 0.003) and 13 behind imputing the worst value measured (Holm p = 0.003).
   Nov 26 also imputed far below the worst value in two of the main cells, the kind of penalty the meeting wanted to
   avoid ("put it at 1,000"). There that penalty beats the lists by 9 points (12 wins, 20 losses). The lists come closest to
   viability on copper's physics truth (−3).
3. **Nov 26's kriging believer understated pending points.** Sampled jointly, `partial` gains 18 points (Holm p =
   0.029) and ends in the same range as `pend_node`. Both keep blocked runs pending, and both still trail the failure
   models.
4. **On top of viability, the lists make no difference this benchmark can resolve.** Pooled, keeping them for good
   moves the result by +0.7 points (90 % CI −4.3 to +5.8), and keeping them only until the viability model switches
   on moves it by −0.7. Rerunning `viab_node` itself on other Monte Carlo base samples moves it by −3.8 points on
   aluminum at κ = 1 (5 wins, 15 losses), by +3.8 at κ = 0 and by −8.1 in the edge cell (5 wins, 11 losses). The
   lists' −9.5 in the edge cell (3 wins, 13 losses, Holm p = 0.02) is the size of that drift. The diagnostic above
   shows where the differences come from. Once the model is on, the lists' bar changes no decision, but before it
   switches on it does (in 5 of 12 scored iterations, both cells). Sampling candidates jointly with pending runs also
   draws different Monte Carlo values than `viab_node` does. Either way, one different early choice sends a campaign
   down a different path.
5. **The side cells agree.** With the cracking boundary at the optimum (edge), the lists alone end 27 points behind
   viability (2 wins, 14 losses). With 30 % of failure labels wrong, the lists hold
   up better than a penalty does. They end 6.5 points behind viability (9 wins, 11 losses, not resolved), level with
   worst-value imputation (−1.5), and 9.8 points ahead of imputing far below the worst (15 wins, 5 losses), which
   Nov 26 found loses 16 points to mislabels. That is the meeting's case against a made-up penalty, and here it
   holds.

### A correction to Nov 26

Nov 26's point 9 says node-level viability pulls ahead when the failure boundary touches the
optimum: 86 % in the edge cell, against 76.5 % to 78.5 % for imputation and Ax's viability on x. On other Monte Carlo
base samples, `viab_node` ends at 78 % there, level with them (+1.4 points against imputation, 6 wins and 9 losses).
The 9.6-point gap (13 wins, 3 losses, p = 0.058 before correction, as Nov 26 noted) is the size of the drift that
random numbers alone produce, so the edge cell doesn't separate the failure models. Nov 26's main finding is not
affected: pooled, every failure model beats every way of recording the status by 23 to 28 points, far more than
that drift.

### Why the lists trail: tiling and pile-up

For each print failure after a campaign's first, [`analyze_pending.py`](analyze_pending.py) takes the distance to the
nearest earlier print failure in the print node's input space, in the length scales fitted when that run was chosen.
`keep` and `viab_node` were re-run with a failure log for this, on every seed of this cell and the edge cell, and
all 72 reruns reproduce the Nov 26 runs exactly.

![Where the next print failure lands](../figures/pending_spacing.png)

*Aluminum, κ = 1. Left: cumulative share of print failures by distance to the nearest earlier one. The dashed and
dotted lines are BoTorch's bubble at half strength (0.78 ℓ) and 90 % faded (1.85 ℓ). Right: print failures per
campaign after the first, split by that distance.*

<!-- spacetable:start -->
| Al, κ = 1 | campaigns | print failures per campaign, after the first | median distance to an earlier one | within 0.1 ℓ | within 0.78 ℓ | reprint of a lot that already failed |
|---|---|---|---|---|---|---|
| `keep` | 20 | 15.3 | 0.15 ℓ | 41 % | 76 % | 84 % |
| `pend_node` | 20 | 11.3 | 1.10 ℓ | 3 % | 38 % | 66 % |
| `partial_joint` | 20 | 10.8 | 1.04 ℓ | 2 % | 37 % | 60 % |
| `viab_node_pend` | 20 | 6.3 | 0.92 ℓ | 1 % | 43 % | 54 % |
| `viab_node` | 20 | 5.6 | 1.22 ℓ | 5 % | 38 % | 46 % |
<!-- spacetable:end -->

- **With nothing pending, the search repeats itself.** 41 % of `keep`'s print failures land within 0.1 ℓ of an
  earlier one: the same lot printed again at nearly the same settings.
- **With the lists, failures tile.** Repeats all but stop (3 %), but the next failure lands just past the earlier
  bubbles: 1.1 ℓ from the nearest one at the median, and 62 % land beyond the half-strength radius. Two thirds of them
  reprint a powder lot that has already failed at the print, at other laser settings. A cracking lot cracks at every
  setting, and at half strength a bubble reaches about 0.13 of the power and speed ranges, so it takes many failed
  prints to rule out one lot. On the edge and hand-written copper cells, the lists' failures land closer still
  (median 0.66 ℓ and 0.42 ℓ; [`tables_pending.md`](tables_pending.md)).
- **A viability model generalizes instead.** `viab_node`'s print failures land about as far apart (1.2 ℓ), but there
  are half as many (5.6 per campaign after the first, against 11.3), and fewer of them reprint a failed lot (46 %
  against 66 %). A pending point discounts candidates near itself. A viability model predicts failure at designs it
  has not tried.
- **And the list only grows** (the pile-up above): with 15 or more runs on it, a pending run sets the bar in 85 % of
  Monte Carlo samples, wherever the candidate is.

## What I would implement in the BOFN code

The lab's BOFN code is the GP network in [`benchmarks/partial_kgfn/`](../../partial_kgfn/). It takes per-node
`train_X[k]` and `train_Y[k]` and a `DAG` of parent lists. The EIFN code being built for #265 uses the same
structure. [`ledger.py`](ledger.py) is a sketch of the pieces below, tested in
[`tests/test_ledger.py`](../tests/test_ledger.py). It has no dependencies beyond torch.

1. **Make a per-stage ledger the source of truth.** Keep one row per stage attempt: the run, the node, the node's
   inputs as executed (design variables and measured parent outputs), the status, the output, the reason, lot IDs
   and cost. Rebuild the training sets, the lists and `X_pending` from it every iteration. Ax's trial status can't
   hold this, because a function network fails at a stage, not as a whole trial.
2. **Let the workflow write each status when a stage ends.** This is point 4 of the meeting.

   | What happened | Status | What it does |
   |---|---|---|
   | measured, even if poor (powder too coarse to print well, a weak bar) | `OK` | the real value is training data; no made-up value |
   | a fault unrelated to the inputs (generator trip, plate on its second use, bar broke outside the gauge) | `TRANSIENT` | the robot's routine retries it (go back, redo the data collection); it is never a label or a pending point |
   | the same inputs fail again on the retry | `INPUT` | `retry_or_abandon` relabels it: "fails every time", Ax's `ABANDONED` |
   | these inputs make the stage fail (won't atomize, won't spread, crashes the recoater) | `INPUT` | the run goes on that stage's abandoned list (the Dec 4 list) |
   | started, result not back yet | `IN_FLIGHT` | pending: this is what `X_pending` is for |

   A run that crosses a threshold is caught by the robot's routine, which then retries the stage, redoes the
   measurement or starts another experiment. The status records what the routine concluded. Every step of that
   routine is its own row.
3. **Train each node on every measured row, whatever happened downstream** (`Ledger.training_data()`). A run that
   crashed at the print still trains the CALPHAD and powder nodes: "gather all the data up to the stop".
4. **Use each stage's abandoned list as the 0-labels of a viability node for that stage.** The viability node gets the
   same parents and design inputs as the node it guards (`viability_dag`). Its 1-labels are the stage's measured rows,
   and transient faults are left out. Once the stage has 3 zeros, EIFN multiplies each Monte Carlo sample's
   improvement by sigmoid((v − 0.8)/η), the trigger and bound of Ax's `AddExecutionViability`. This is `viab_node`,
   one of the two best arms in both benchmarks. Imputing the worst value measured does as well pooled, and the edge
   cell no longer separates them (below). What favors the viability node is design, not score: it keeps made-up
   values out of the objective's model, and it gives the workflow a P(viable) per stage to act on. The list stays
   exactly what the meeting proposed; it just feeds a model instead of `X_pending`.
5. **Use `X_pending` for runs in flight, not for abandoned runs** (`Ledger.pending_designs()`). An in-flight run will
   produce data, and it leaves the pending set when its data come back. An abandoned run never will, so it stays
   pending for good, which is what Ax does with `ABANDONED` trials, and the lists pile up (above). If you want the
   protection against exact repeats before a stage's viability model switches on,
   `pending_designs(abandoned_until_labels=3)` keeps abandoned runs pending only until then. In the benchmark
   (`viab_node_pend3`) that made no difference (−0.7 points pooled, 90 % CI −5.9 to +4.2), so it is optional.

In the GP network code itself:

- `GaussianProcessNetwork(train_X, train_Y, dag, active_input_indices)` takes `Ledger.training_data()` as it is, plus
  the viability nodes' data on the DAG from `viability_dag`.
- EIFN's acquisition takes the in-flight runs through BoTorch's `set_X_pending`. Pending points are then sampled
  jointly with the candidates at every node, as in `joint_node_samples` here.
- First, fix the non-root nodes' fresh draws in `MultivariateNormalNetwork.rsample_from_base_samples`
  (`gp_network.py` L299, found on Nov 20). With fresh draws, neither the candidates nor the pending points use fixed
  base samples, so every EIFN value, the bubble included, changes from one call to the next.
  [`../survey/verify/botorch_modern_gp_network.py`](../survey/verify/botorch_modern_gp_network.py) has a root and
  child base-sample pattern that works on BoTorch 0.18.1.

**If Ax is the ledger** ([`../survey/ax.md`](../survey/ax.md), checked on Ax 1.3.1):

- Ax never treats a `FAILED` arm as pending. It is "as if it had never happened", and the arm can be suggested again.
  Only `ABANDONED` arms are pending, and they stay pending for good.
- Below 100 trials, an `ABANDONED` arm with any objective or constraint data attached is neither fit nor pending,
  because `X_pending` is the intersection over those metrics. So in Ax an abandoned run can't keep its upstream data
  in the fit and also stay pending, unless `fit_abandoned=True` and the stage metrics are only tracking metrics.
- Ax's maintainers advise against extreme dummy values and suggest a metric plus an outcome constraint for a failed
  stage ([#1392](https://github.com/meta/Ax/issues/1392#issuecomment-1403841061)). That is the viability node above.
  The BOFN model has to run outside Ax anyway.

## The Dec 4 reading, checked

Against Ax's code and the Nov 26 survey ([`../survey/ax.md`](../survey/ax.md)), the
[Dec 4 reading](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/274#issuecomment-7423510333) is mostly
right:

- **Right:** an abandoned trial with no data attached is excluded from the fit and kept as a pending point for good,
  and candidates near it gain little. Pending points don't retrain the GP.
- **Not quite:** a `FAILED` trial is not added as a pending point. Ax treats it "as if it had never happened": not
  fit, not pending, and since Ax 0.4.1 not even blocked as a duplicate, so the same arm can be suggested again. That
  is why it can be retried.
- **Not quite:** the pending point is not given its acquisition value as an outcome. BoTorch draws its outcome from
  the model, jointly with each candidate's, and the candidate only gets credit for beating that draw. The effect is
  close to what the reading describes, a moving extra incumbent. Near the point it is the bubble. Far away it is the
  raised bar, which grows as the list grows.
- **The catch:** because the GP is not retrained, its mean near the abandoned run stays as high as it was when the
  run was chosen. The search is still drawn to the region, and lands just outside the bubble.

## Caveats

- **Synthetic.** These are the same simulators and assumed failure regions as the Nov 26 benchmark. In these truths a
  failure is a bad alloy or a bad setting, so the failure regions are wide: a cracking alloy cracks at every laser
  setting. That is the case where a bubble the size of the objective's length scale is too small. If the lab's real
  failures turn out to be small and isolated (one bad composition, one bad lot), pending points would do relatively
  better.
- **Joint pending is exact within a node.** Across nodes, each Monte Carlo sample carries its own parent values, as in
  the vendored sampler and the GP network in `partial_kgfn`. The pending points share the candidates' base samples
  per sample but use their own draws. It is checked in `tests/test_failures.py`: with nothing pending it reproduces the
  vendored sampler exactly, a candidate on top of a pending run moves with it, and the sampled correlation between a
  candidate and a pending run matches the GP posterior's (0.917 against 0.917).
- **One acquisition.** This is network EI per dollar with lot reuse, Nov 26's policy, with 64 Monte Carlo samples.
  Not qLogNEI and not pKGFN. The bubble analysis covers qEI and qLogEI. With pending runs, a candidate's value is
  its gain over them, E[(I_c − max_p I_p)+], divided by its cost. That is BoTorch's qEI with `X_pending` minus the
  pending runs' own expected improvement, which is the same for every candidate. Dividing BoTorch's value itself by
  cost would also pay a cheap candidate for the pending runs' improvement.
- **Seeds and drift.** 12 to 20 seeds per cell, matched to the Nov 26 runs, which are reused unchanged. Re-running
  `keep` and `viab_node` with the edited `policy.py` reproduces them run for run (`tables_pending.md`, last section).
  Matched seeds don't make two arms' campaigns comparable step by step for long: once one decision differs, the rest
  differ too. The `viab_node_mc` control measures this. The same strategy on other Monte Carlo base samples ends 3.8
  to 8.1 points away in single aluminum cells, with lopsided win counts (5 of 20 and 5 of 16), and −0.4 points pooled
  (90 % CI −6.0 to +5.5). Single-cell differences of that size, here or in the Nov 26 tables, are not resolved.

## Reproduce

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu && pip install botorch scipy matplotlib pytest
cd benchmarks/bofn-failures
python -m pytest tests/ -q                            # includes the joint sampler and the ledger
python pending/bubble.py                              # the bubble in BoTorch (a few seconds)
python run_sweep.py --plan pending/plan.txt           # pend_node, viab_node_pend, partial_joint: about 70 min on 4 cores
python run_sweep.py --plan pending/plan2.txt          # viab_node_mc and viab_node_pend3: about 10 min
python run_sweep.py --plan pending/rerun_plan.txt --out pending/rerun   # keep and viab_node with the failure log
python pending/bubble_network.py --seeds 0-7          # the bubble inside the aluminum campaigns
python pending/bubble_network.py --scenario edge --strategies viab_node_pend --seeds 0-5
python pending/analyze_pending.py                     # tables_pending.md, summary_pending.json, figures
```

Versions: Python 3.14.4, torch 2.15.0 (CPU), BoTorch 0.18.1, GPyTorch 1.15.2, as on Nov 26.
