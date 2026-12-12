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

TBD-STEP3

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

TBD-SAASBO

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

TBD-WILSON

## Caveats

TBD-CAVEATS

## Files and reproduction

TBD-FILES

## Data

TBD-DATA
