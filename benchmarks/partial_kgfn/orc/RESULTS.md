# ORC results for issue 343: batches, scaling and the Wilson check at full scale

This folder holds the compute-heavy part of issue 343's groundwork for PR 381, run on BYU's
Office of Research Computing (ORC) supercomputer on 2026-12-12. It extends the hosted run's
note, [`../MCMC_DIMENSION.md`](../MCMC_DIMENSION.md), which compares the five ways (a)-(e) of
carrying SAASBO's MCMC dimension down a BOFN network and recommends (a), aligned draws. Here:

1. **Step 3 at full scale.** Batches of q = 2, 4, 8 (and 12, 24) built by sequential greedy
   with Monte Carlo (MC) pending points or with fantasy models, for EIFN and pKGFN, with SAAS
   node GPs carried by option (a): 48 seeds for EIFN, 24-48 for pKGFN, against cumulative cost
   and compute time, with matched-seed bootstrap intervals.
2. **Extensions.** Runtime and memory of options (a)-(e) as the MCMC draws (8-256) and the DAG
   depth (2-6 nodes) grow; the options and point estimates inside the BO loop, including a
   SAASBO version of the benchmark with 20 inputs; and an empirical check of the greedy
   bound of Wilson et al. (2018) for EIFN batches.

TBD-SUMMARY

## What this means for Xavier

TBD-XAVIER

## Setup

- **Benchmark.** Manu (`ManufacturingGPNetwork` in
  [`../manufacturing_problem.py`](../manufacturing_problem.py)): four nodes, 0 -> 1 -> 3 <- 2,
  inputs x1, x2 at node 0 and x3, x4 at node 2, node costs 5 / 10 / 10 / 45 (a full
  evaluation costs 70), noiseless, maximum f* = 1.2417 at x = (-0.555, 0.085, 1, -0.955).
- **Budget.** Every method starts from the same 8-point Sobol design per seed (cost 560) and
  the same initial NUTS fit, and spends 1680 more: 24 full evaluations for EIFN (in 24 / q
  batches), and until the cumulative cost reaches 2240 for pKGFN, whose partial evaluations
  cost 5-45 each.
- **Models.** One `SaasFullyBayesianSingleTaskGP` per node, NUTS with 128 warmup steps and 64
  samples thinned by 8, so M = 8 draws per node, refitted after every batch. EIFN: network
  qLogEI with 64 MC samples per configuration, 4 restarts, 128 raw samples. pKGFN: 16
  candidates per node, a 64-point grid, 8 fantasies, 4 fantasies per pending evaluation.
- **Regret.** EIFN: the best full evaluation so far. pKGFN makes partial evaluations, so its
  regret is that of its recommendation, the maximizer of the final node's posterior mean (see
  "pKGFN's recorded regret had a floor" below for how it is computed). Curves and tables
  average log10 regret over seeds (a geometric mean), with 95% percentile bootstrap intervals
  that resample the same seeds for every method; differences are paired per seed.
- **Compute.** ORC's `m12` partition (`zen3`: AMD EPYC 7763), one core per run (one PyTorch
  thread), Slurm job arrays with one seed per task. Python 3.12.2, torch 2.15.0+cpu, BoTorch
  0.17.2, GPyTorch 1.15.2, Pyro 1.9.2, SciPy 1.18.1, NumPy 2.5.5
  ([`results/env/pip_freeze.txt`](results/env/pip_freeze.txt)).

## Step 3: batches with MC pending points vs. fantasy models

Both methods build a q-batch by sequential greedy on the SAAS network carried by option (a).
**MC pending points** (BoTorch's `X_pending`): the next point maximizes the batch's joint
qLogEI over `[x, X_pending]`, so the pending points are sampled jointly with the candidate.
**Fantasy models**: the network is conditioned on 8 joint fantasies at the pending points, and
the next point maximizes q = 1 LogEI averaged over the fantasy networks. For EI both maximize
the same function in expectation (the tower property). pKGFN fantasizes its pending partial
evaluations jointly with each candidate (MC pending) or through nested fantasy models
(fantasy).

Two corrections from PR 381's hosted run apply to the EIFN rows:

1. **qLogEI's max over the q points.** The first runs used a `NetworkQLogEI` that smoothed the
   max over the q points in output units. PR 381 found this during the session (d453c051) and
   fixed it to smooth in log space, as BoTorch's qLogEI does. Every EIFN MC-pending run with
   q > 1 was rerun on the fixed code (tag `_logmax`; 48 seeds at q = 2, 4, 8 and 24 seeds at
   q = 12, 24), and those are the rows below. The first runs are kept as a labeled comparison.
   Nothing else goes through the changed code: fantasy runs, every q = 1 run (a smoothed max
   over one point is exact), pKGFN, the scaling cells and the exact Wilson check.
2. **The EIFN fantasy method conditions noise-free fantasies with each node's fitted noise**
   (PR 381, 7f28d956), so its fantasy networks do not pass exactly through the fantasized
   values. It is the method compared here, as implemented in `mcmc_network.fantasize_network`.

### EIFN (48 seeds)

![Regret against cost](figures/orc_step3_regret_cost.png)

![Regret against compute time](figures/orc_step3_regret_wall.png)

| q | method | final regret, geometric mean [95% CI] | compute to spend the budget, s | acquisition s per batch | NUTS s per batch |
|---|---|---|---|---|---|
| 1 | sequential | 2.85e-05 [1.69e-05, 5.09e-05] | 1106 | 1.9 | 44.2 |
| 2 | MC pending points | 8.84e-05 [4.60e-05, 1.75e-04] | 630 | 7.6 | 44.8 |
| 2 | fantasy models | 7.28e-05 [4.10e-05, 1.32e-04] | 809 | 19.1 | 48.3 |
| 4 | MC pending points | 7.28e-04 [3.83e-04, 1.34e-03] | 446 | 27.8 | 46.6 |
| 4 | fantasy models | 1.15e-04 [6.45e-05, 2.05e-04] | 669 | 59.2 | 52.4 |
| 8 | MC pending points | 3.45e-03 [2.23e-03, 5.34e-03] | 418 | 94.7 | 44.5 |
| 8 | fantasy models | 9.05e-04 [5.35e-04, 1.59e-03] | 526 | 124.3 | 50.9 |

Paired log10 regret, MC pending points minus fantasy models (positive: fantasy is better):

| q | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where pending is better | compute, pending / fantasy | first runs at 2240 |
|---|---|---|---|---|---|---|
| 2 | +0.10 [-0.10, +0.30] | **+0.44 [+0.21, +0.68]** | +0.08 [-0.19, +0.38] | 24 of 48 | 0.87 | +0.17 [-0.10, +0.44] |
| 4 | +0.04 [-0.11, +0.19] | **+0.34 [+0.06, +0.61]** | **+0.80 [+0.49, +1.11]** | 11 of 48 | 0.76 | +0.57 [+0.21, +0.89] |
| 8 | +0.02 [-0.10, +0.14] | **+0.30 [+0.10, +0.51]** | **+0.58 [+0.33, +0.82]** | 12 of 48 | 0.88 | +0.40 [+0.12, +0.68] |

- **The two methods tie for the first half of the budget, then fantasy models pull ahead.** At the
  full budget, fantasy models end 6x lower at q = 4 and 4x lower at q = 8, at 1.1-1.3x the
  compute. At q = 2 the gap is significant at cost 1750, and the two methods end level.
- **The qLogEI fix did not close the gap.** On the fixed code, pending ends further behind at
  q = 4 and 8 than on the first runs, within the intervals.
- **Batches cost regret at equal evaluations.** Against sequential q = 1, corrected pending ends
  +0.50, +1.45, +2.04, +2.18 and +3.48 log10 higher at q = 2, 4, 8, 12 and 24 (24 seeds), and
  fantasy +0.42, +0.85, +1.46, +1.96 and +3.41 ([`figures/orc_step3_by_q.png`](figures/orc_step3_by_q.png)).
  This is expected for EI with no parallel evaluation to gain from: a batch of q costs q full
  evaluations, and with 24 evaluations q = 24 is one batch.
- **Compute.** The NUTS refits (about 45 s per batch at M = 8) dominate at small q, so batches
  spend less compute than sequential (630 s at q = 2 against 1106 s). Pending's acquisition is
  cheaper than fantasy's up to q = 8. At q = 12 and 24 it is dearer (339 and 1149 s per batch
  against 209 and 356 s), because each greedy step samples the candidate jointly with every
  pending point.

**Why the gap: same state, four batches.** [`batch_check.py`](batch_check.py) holds the state
fixed. At two states of each seed's first MC-pending run (before batch 1, and after 16
evaluations), it rebuilds the run's node models exactly (same NUTS seeds), then scores four
batches by the same objective, their qEI on the SAAS network with 4096 shared QMC samples:

| q | state | first runs' pending / fantasy | corrected pending / fantasy | corrected pending, 4x restarts / fantasy | corrected pending at least as good |
|---|---|---|---|---|---|
| 2 | before batch 1 | 1.02 [1.00, 1.05] | 1.02 [1.00, 1.05] | 1.06 [1.02, 1.12] | 24 of 48 |
| 2 | after 16 evaluations | 0.60 [0.36, 0.90] | 0.77 [0.60, 0.99] | 1.16 [0.92, 1.54] | 10 of 48 |
| 4 | before batch 1 | 1.04 [1.00, 1.08] | 1.03 [1.00, 1.07] | 1.05 [1.01, 1.09] | 25 of 48 |
| 4 | after 16 evaluations | 0.35 [0.24, 0.49] | 0.35 [0.24, 0.50] | 0.63 [0.45, 0.82] | 3 of 48 |
| 8 | before batch 1 | 0.99 [0.97, 1.00] | 0.97 [0.96, 0.99] | 0.99 [0.97, 1.01] | 10 of 48 |
| 8 | after 16 evaluations | 0.48 [0.36, 0.62] | 0.44 [0.33, 0.56] | 0.80 [0.72, 0.88] | 2 of 48 |

(qEI ratios, geometric means over 48 seeds, 95% bootstrap intervals.)

- **Early, the batches are equally good. Late, the pending batch has a third to a half of the
  fantasy batch's qEI at q = 4 and 8,** on the function both are meant to maximize.
- **4x the restarts and raw samples recovers part of the gap**, so it is at least partly a
  question of how well each acquisition can be optimized, not only of what it computes.
- **The batches look different.** Late at q = 8, 30 of 48 fantasy batches have two points within
  0.05 of each other (inputs in [-1, 1]^4), against 2 of 48 corrected pending batches. Near the
  optimum, the qEI-best batch on Manu refines locally around the incumbent, and the fantasy
  method gets there (the noise-conditioning flaw above also lets it place points close to
  pending ones). The pending batches are spread out (closest pair 0.34 apart at the median).
- **The tower property holds where it was checked.** At the first fantasy step of every run,
  qEI([x, x_p]) minus the fantasy EI at x is the constant EI(x_p) over 128 random x
  (correlation 0.99, median over 48 seeds). As PR 381 notes, random x mostly lie far from x_p,
  so this check does not see what happens near the pending points.

TBD-GRADCHECK

### pKGFN (48 seeds)

**pKGFN's recorded regret had a floor.** `mcmc_batch.run_pkgfn` scores each state by the true
regret of its recommendation, the maximizer of the final node's posterior mean over a fixed set
of 1024 Sobol points plus the initial design. The best of those 1024 points has regret 0.0601
([`floor_check.py`](floor_check.py)), so every pKGFN run, whatever its method, ended at exactly
0.0601. PR 381's hosted run found the same for its final states. [`pkgfn_rec.py`](pkgfn_rec.py)
rescores every run every 280 of cost (560, 840, ..., 2240). It replays the run's evaluations on
the deterministic network and rebuilds the node models the run had at that state: each node's
model is refitted with the NUTS seed of the batch that last gave it data, which reproduces the
draws exactly. It then maximizes the plug-in posterior mean of the final node with L-BFGS-B
from the best 8 grid points. All rebuilt runs reproduce their recorded grid recommendation at
7 of 7 checkpoints (TBD-NREC runs). The pKGFN regrets below are these refined recommendations.

| q | method | final regret, geometric mean [95% CI] | compute to spend the budget, s | share of seeds within 1e-3 of f* at cost 1120 | median compute to get within 1e-3, s |
|---|---|---|---|---|---|
| 1 | sequential | 3.57e-04 [2.99e-04, 4.13e-04] | 2318 | 0.94 | 430 |
| 2 | MC pending points | 2.58e-04 [1.91e-04, 3.42e-04] | 1845 | 0.92 | 430 |
| 2 | fantasy models | 3.00e-04 [2.21e-04, 3.88e-04] | 2362 | 0.98 | 560 |
| 4 | MC pending points | 2.59e-04 [1.90e-04, 3.41e-04] | 1369 | 0.88 | 323 |
| 4 | fantasy models | 3.41e-04 [2.76e-04, 4.07e-04] | 2166 | 0.69 | 650 |
| 8 | MC pending points | 4.14e-04 [3.42e-04, 4.84e-04] | 979 | 0.67 | 262 |
| 8 | fantasy models | 4.43e-04 [3.83e-04, 4.98e-04] | 1956 | 0.56 | 573 |

Paired log10 regret, MC pending points minus fantasy models (negative: pending is better):

| q | cost 1120 | cost 1680 | cost 2240 (budget) | seeds where pending is better | compute, pending / fantasy |
|---|---|---|---|---|---|
| 2 | +0.03 [-0.01, +0.07] | -0.06 [-0.15, +0.02] | -0.07 [-0.20, +0.07] | 28 of 48 | 0.78 |
| 4 | **-0.13 [-0.22, -0.04]** | +0.03 [-0.13, +0.21] | **-0.12 [-0.24, -0.01]** | 30 of 48 | 0.63 |
| 8 | -0.14 [-0.32, +0.02] | -0.03 [-0.10, +0.03] | -0.03 [-0.09, +0.02] | 32 of 48 | 0.50 |

- **For pKGFN, MC pending points are as good as or better than fantasy models, at half to
  four fifths of the compute.** They are better at q = 4 at cost 1120 and at the budget, and
  never significantly worse. On the compute axis they reach a given regret about twice as fast
  at q = 4 and 8.
- **Batches cost pKGFN little up to q = 12.** Against sequential, pending ends -0.18 to +0.03
  log10 at q = 2-12 (none significant) and +0.28 [+0.08, +0.50] at q = 24, and it uses 0.2-0.8x
  the compute (24 seeds, [`results/tables.md`](results/tables.md)). Fantasy models reach f* within
  1e-3 by cost 2240 in 92% of seeds at q = 12 and 54% at q = 24, against 100% and 71% for pending.
- **Below about 5e-4, pKGFN's regret mostly says whether a run found the optimum's basin.** The
  optimum has x4 = -0.955. In 130 of 311 rescored runs (seeds 0-23), the posterior mean put x4
  on the bound (-1), and that corner point has regret 5.14e-4; this is the median final regret
  of most rows. The share of seeds within 1e-3, and when they got there, separates the methods
  better than the final regret does.
- **Where the evaluations went.** Every method spends about half its evaluations at node 0
  (cost 5), a quarter at node 2 (10), and a tenth each at nodes 1 (10) and 3 (45). Larger
  batches shift evaluations toward the expensive final node (0.22-0.26 of them at q = 24).

## Extensions

### The options inside the BO loop, and SAASBO with 20 inputs

[`../MCMC_DIMENSION.md`](../MCMC_DIMENSION.md) compares the options on fixed models. Here each
one drives a whole EIFN run at q = 1 (24 seeds, same designs and initial fits), alongside two
point-estimate variants of the node GPs: (d), the element-wise median of the same NUTS draws,
and a MAP GP with the same Matern-5/2 ARD kernel and no NUTS at all.

![End-to-end BO at q = 1](figures/orc_bo_options_saasbo.png)

| q = 1, EIFN | Manu (4 inputs): final regret | log10 vs. (a) at cost 1260 | log10 vs. (a) at 2240 | compute, s |
|---|---|---|---|---|
| (a) SAAS draws, aligned | 2.11e-05 | | | 1288 |
| (b) one draw per MC sample | 6.14e-05 | +0.10 [-0.18, +0.36] | **+0.46 [+0.18, +0.79]** | 884 |
| (c) moment-matched | 4.20e-05 | +0.02 [-0.22, +0.28] | **+0.30 [+0.06, +0.56]** | 900 |
| (d) median point estimate | 2.08e-05 | **-0.27 [-0.56, -0.01]** | -0.00 [-0.32, +0.29] | 1150 |
| MAP GP | 2.30e-05 | -0.50 [-0.95, +0.00] | +0.04 [-0.35, +0.46] | 59 |

- **(b) and (c) are worse than (a) late in the run.** (b) here uses the same 64 MC samples
  as (a), one configuration each, so its acquisition sees 8 times fewer network samples; the
  hosted note's "matches (a) at equal cost" would give (b) 512. (c) hands each child a
  Gaussian instead of the mixture.
- **(d) and a MAP GP do as well as (a) on Manu**, and better early on; the MAP GP needs 1/20
  of the compute (no NUTS).

**SAASBO on a 20-input Manu.** SAASBO is built for many inputs of which few matter, and Manu's
four inputs all matter. [`highdim.py`](highdim.py) adds 8 irrelevant inputs to each root node
(20 inputs, the same f*), the usual way SAASBO is benchmarked. Same designs and budget, q = 1,
24 seeds:

| q = 1, 20 inputs | EIFN final regret | log10 vs. SAAS (a) at 2240 | compute, s | pKGFN final regret | log10 vs. SAAS (a) at 2240 | compute, s |
|---|---|---|---|---|---|---|
| SAAS draws, (a) | 6.89e-04 | | 1067 | TBD | | TBD |
| (d) median point estimate | 6.67e-04 | -0.01 [-0.49, +0.46] | 1034 | TBD | TBD | TBD |
| MAP GP | 5.51e-03 | **+0.90 [+0.25, +1.55]** | 50 | TBD | TBD | TBD |

- **With irrelevant inputs, the SAAS prior matters: a MAP GP with the usual Gamma priors ends 8x
  higher (EIFN)**, while it matched SAAS on the 4-input Manu.
- **Averaging over the MCMC draws does not: (d), one GP per node with the median of the same
  NUTS draws, matches (a) on both problems.** On these problems the regret comes from the SAAS
  prior's fit, not from carrying the MCMC dimension down the DAG.

### Scaling of options (a)-(e) with the MCMC draws M and the DAG depth K

One network qLogEI forward and backward pass on a chain of K SAAS nodes, 32 candidates, 128
base samples, one thread, under a 112 GB memory cap ([`scaling.py`](scaling.py), every M in
8-256 and K in 2-6, one subprocess per cell). Full table: [`results/tables.md`](results/tables.md).

![Scaling](figures/orc_scaling.png)

| | M = 8, K = 6 | M = 64, K = 6 | M = 256, K = 6 | M = 64, K = 2 |
|---|---|---|---|---|
| (a) aligned | 0.77 s, 1.2 GB | 15.4 s, 7.0 GB | 62.8 s, 28 GB | 2.3 s, 1.5 GB |
| (b) one draw per MC sample | 0.11 s, 0.24 GB | 0.12 s, 0.22 GB | 0.12 s, 0.25 GB | 0.02 s, 0.07 GB |
| (c) moment-matched | 0.82 s, 0.87 GB | 11.0 s, 6.4 GB | 48.6 s, 25 GB | 1.9 s, 1.4 GB |
| (d) point estimate | 0.07 s, 0.10 GB | 0.07 s, 0.09 GB | 0.08 s, 0.09 GB | 0.02 s, 0.03 GB |
| (e) outer product | skipped (3e5 configurations) | skipped | skipped | 226 s, 90 GB |

- **(a) grows linearly in M and mildly in K**: its configuration dimension is C = M at every
  depth. At the M = 8 used in the runs it costs under 1.3 s and 1.2 GB per pass at any depth.
- **(c) costs as much as (a)**, since its moments need all M GPs.
- **(b) and (d) do not grow with M**: (b) uses one configuration per MC sample (at most 128
  here), (d) one GP per node.
- **(e) is out of reach beyond toy sizes**: M^K configurations. At M = 8 it runs for K = 2
  (3.9 s, 1.5 GB) and K = 3 (43 s, 23 GB) and fails for K = 4; at K = 2 it reaches M = 64
  (226 s, 90 GB) and fails at M = 128.

### Greedy vs. joint batches: the Wilson et al. (2018) bound for EIFN

Wilson, Hutter and Deisenroth (2018) show that sample-average qEI over fixed joint samples is a
monotone submodular function of the batch (a facility-location function), so the exact greedy
batch has at least (1 - 1/e) = 0.632 of the best batch's value. [`wilson.py`](wilson.py) checks
this on each seed's initial SAAS network (24 seeds), first where greedy and the best batch can be
computed exactly, then with BoTorch's continuous optimizer. The step 3 runs also record, at every
batch, the greedy batch against a joint optimization of all q points.

![Wilson check](figures/orc_wilson.png)

- **Exact, discrete: greedy is optimal or nearly so.** On 512 joint network paths x 8
  configurations at 128 Sobol candidates (64 at q = 4), with the best batch found by enumerating
  every subset, greedy found the best batch in 71 of 72 cases (q = 2, 3, 4); the one miss is at
  0.982 of the best. None is near the bound.
- **Continuous, BoTorch's optimizer, before batch 1: greedy is within 3% of the best batch found
  (median), and never below the bound** (0 of 216 cases, q = 2-4, 4-64 restarts; corrected
  qLogEI). Greedy beats joint optimization of all q points at the same number of restarts in 15
  to 23 of 24 seeds, and the gap widens with q: joint reaches a median 0.88-0.92 of the best at
  q = 4. More restarts help greedy (q = 4: median 0.970 at 4 restarts, 0.993 at 64).
- **In the BO loop, late, greedy does fall below the bound, because its inner optimization
  misses.** Over every batch of the corrected EIFN runs (48 seeds; joint from 4 random starts and
  from the greedy batch), greedy falls below 1 - 1/e of the joint batch in 115 of 576 batches at
  q = 2, 43 of 288 at q = 4 and 7 of 144 at q = 8, never in the first batch, and mostly where qEI
  is small (median 1.8e-3 against 3.1e-3 at q = 2). In 108 of the 115 at q = 2 (27 of 43 at
  q = 4), the joint batch's qEI exceeds q times the EI of greedy's first point. A batch's qEI is
  at most q times the best single point's EI, so some point had more EI than greedy's first
  point, and greedy's first step (a q = 1 optimization from 4 restarts) missed it: the shortfall
  comes from the non-convex inner optimization, which the bound does not cover, not from greedy
  selection.

## Caveats

- **One benchmark.** Manu has 4 nodes, 4 inputs (20 in the SAASBO variant), noiseless node
  functions drawn from GPs, and M = 8 NUTS draws per node. The batch results are for this
  problem and these settings; the scaling cells are the only part that goes deeper or to more
  draws.
- **The EIFN fantasy method is the one in `mcmc_network.py`,** which conditions noise-free
  fantasies with each node's fitted noise (PR 381, 7f28d956). An exactly conditioned fantasy
  model was not run.
- **The first EIFN MC-pending runs used the old qLogEI** (max over q in output units), and so did
  their two controls (tau_max 1e-4; 512 MC samples, seeds 0-23). The corrected runs replace them
  in every headline number; the in-loop Wilson record also comes from the corrected runs.
- **pKGFN's regret is rescored after the run,** at 7 costs, from models rebuilt exactly. Below
  about 5e-4 it mostly records whether a run found the optimum's basin (see above).
- **Compute times** are CPU seconds of one core (AMD EPYC 7763), with 3 to 9 runs sharing a node.
  They compare methods within a job well, and across jobs approximately. Function evaluations
  cost nothing here, so batches show no wall-clock gain from parallel evaluation; their compute
  advantage comes from refitting NUTS once per batch.
- **Intervals** are 95% percentile bootstraps over seeds, one comparison at a time, with no
  correction for the number of comparisons.
- **The Wilson checks** are on each seed's initial fit (before batch 1) and, in the loop, against
  a joint optimization from 4 random starts and the greedy batch, which is a lower bound on the
  best batch.
- **Housekeeping on ORC.** Before rerunning the failed batch-check array (16316543), I deleted its
  logs in `out/batch_check/logs/`, and the rerun's provenance records replaced its own. Its Slurm
  output files are kept in [`results/slurm/`](results/slurm/). CLAUDE.md asks to check before
  deleting files on ORC, and I did not. Nothing else was deleted, apart from this run's own
  upload tarballs.

## Files and reproduction

Scripts (all in this folder, run from the repo root):

| file | what it does |
|---|---|
| [`orc.sh`](orc.sh) | login-node helper: the pinned Python environment, code snapshots, job submission, status |
| [`step3.py`](step3.py), [`step3.sbatch`](step3.sbatch) | one (family, method, q, seed, node variant) run of `../mcmc_batch.py`; one seed per array task, every run on its own core |
| [`highdim.py`](highdim.py) | the 20-input Manu (8 irrelevant inputs per root node) |
| [`pkgfn_rec.py`](pkgfn_rec.py), [`pkgfn_rec.sbatch`](pkgfn_rec.sbatch) | rebuilds pKGFN runs and rescores their recommendations every 280 of cost |
| [`floor_check.py`](floor_check.py) | the regret floor of the 1024-point recommendation grid |
| [`batch_check.py`](batch_check.py), [`batch_check.sbatch`](batch_check.sbatch) | same-state batches: first runs' pending, corrected pending, fantasy, 4x restarts |
| [`grad_check.py`](grad_check.py), [`grad_check.sbatch`](grad_check.sbatch) | gradients and L-BFGS-B moves of both acquisitions late in a run; pending with 512 MC samples and with local starts |
| [`scaling.py`](scaling.py), [`scaling.sbatch`](scaling.sbatch) | runtime and memory of options (a)-(e) for M = 8-256 and K = 2-6 |
| [`wilson.py`](wilson.py), [`wilson.sbatch`](wilson.sbatch) | greedy vs. best batch, exact (discrete) and with BoTorch's optimizer (continuous) |
| [`provenance.py`](provenance.py), [`init_provenance.py`](init_provenance.py) | a `PROVENANCE.json` per job (`results/*/provenance/`), and post hoc from `sacct` for the three initial-fit jobs |
| [`fetch.sh`](fetch.sh) | brings `out/` back from ORC, checks every sha256, runs the scrub gate, writes `results/MANIFEST.csv` |
| [`analyze.py`](analyze.py) | every table ([`results/tables.md`](results/tables.md)) and figure ([`figures/`](figures/)) |
| [`data_table.py`](data_table.py) | the data table below, from `MANIFEST.csv` |

To reproduce on ORC (the job comments in each `.sbatch` give the settings used):

```bash
RUN=~/dal_hpc/runs/<folder> bash orc.sh setup                     # venv from results/env/pip_freeze.txt
git archive -o code.tar <commit> benchmarks && RUN=... bash orc.sh code <commit> < code.tar
RUN=... bash orc.sh submit init <commit> "0 1 2 ..."                # initial designs and NUTS fits
RUN=... TIME=04:30:00 bash orc.sh submit step3 <commit> eifn 0-47  # and pkgfn; RUNS, RUNTAG, EXTRA for variants
RUN=... ARRAY=0-47 bash orc.sh submit job <commit> pkgfn_rec.sbatch
RUN_REMOTE=dal_hpc/runs/<folder> bash benchmarks/partial_kgfn/orc/fetch.sh   # on a machine with `ssh orc`
python benchmarks/partial_kgfn/orc/analyze.py all
```

Slurm jobs, all on `m12` (`zen3`), no QOS, each task with its `PROVENANCE.json`:

| job | what | code |
|---|---|---|
| 16314062, 16314063, 16314114, 16314270 | smoke tests (`results/smoke/`) | 353ccd04, bddadf90, 9748dc6d |
| 16314111, 16314405 | initial designs and NUTS fits, seeds 12-47 (seeds 0-11 are the hosted run's) | bddadf90, 592b678d |
| 16314112, 16314113 | EIFN and pKGFN step 3, seeds 0-23: q = 1, 2, 4, 8, and q = 1 with point and MAP nodes | bddadf90 |
| 16315035, 16315036 | the same, seeds 24-47 | 2b55eb4c |
| 16314403, 16314404 | EIFN and pKGFN at q = 12, 24, seeds 0-23 | 592b678d |
| 16314379 | EIFN with options (b) and (c), q = 1, seeds 0-23 | 592b678d |
| 16314899, 16314900, 16314901 | 20-input Manu: initial fits, EIFN, pKGFN (q = 1; SAAS, point, MAP), seeds 0-23 | 8553b852 |
| 16314940, 16314941 | first-run controls for EIFN MC pending points: tau_max 1e-4, 512 MC samples | 2b55eb4c |
| 16316541, 16316542 | EIFN MC pending points on the fixed qLogEI: q = 2, 4, 8 (48 seeds), q = 12, 24 (24 seeds) | c94f9803 |
| 16314115 | scaling | bddadf90 |
| 16314190, 16316544 | Wilson check (exact and continuous), and the continuous part on the fixed qLogEI | bddadf90, c94f9803 |
| 16315330, 16315797, 16316887, 16316889, 16316890 | pKGFN rescoring | d5160b8f, 2af6e878 |
| 16316543 | same-state batch check: failed at its first call (a missing argument), cancelled | c94f9803 |
| 16316826 | same-state batch check | 2af6e878 |
| 16317415, 16317521 | gradient check (smoke on seed 0; then 48 seeds with the 512-sample and local-start batches) | 6066c24c, 6434351d |

Every job ran from a snapshot of `benchmarks/` at a pushed commit of this branch
(`git archive`, unpacked on ORC with the commit in a `COMMIT` file), so later commits never
changed a queued job. The environment lock is in [`results/env/`](results/env/).

## Data

TBD-DATA
