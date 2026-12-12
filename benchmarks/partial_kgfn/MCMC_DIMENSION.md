# Carrying SAASBO's MCMC dimension through a BOFN network (issue 343)

Xavier's question: sampling a `SaasFullyBayesianSingleTaskGP` posterior gives
`n x b x M x q x 1` samples, with one GP per MCMC draw of the hyperparameters. In BOFN, how should
the `M` dimension be carried down the DAG, keeping gradients and fixed base samples, without a new
`M` dimension at every node? And is SAASBO's built-in mixture mean and variance the right tool?

The BoTorch internals behind this note, with line citations at `v0.17.2`, are in
[`BOTORCH_MCMC_INTERNALS.md`](BOTORCH_MCMC_INTERNALS.md). The code is
[`mcmc_network.py`](mcmc_network.py) (the options, fantasy networks, acquisition functions),
[`mcmc_compare.py`](mcmc_compare.py) (step 2), [`mcmc_batch.py`](mcmc_batch.py) (step 3) and
[`mcmc_plots.py`](mcmc_plots.py) (figures and [`results/tables.md`](results/tables.md)).

## Recommendation

1. **Carry one configuration dimension, not one MCMC dimension per node.** A configuration is one
   hyperparameter draw per node. Use **(a) aligned draws**: configuration `i` uses draw `i` at every
   node (zip, not outer product), so there are `C = M` configurations however deep the DAG is.
   Evaluate each child with the plain batched GP posterior, so that configuration `i` of the child
   sees the samples produced by configuration `i` of its parents (`FullyBayesianNetwork(...,
   mode="aligned")`). Average the *utility* over MC samples and configurations at the very end,
   exactly as BoTorch does for a single SAAS model. This is unbiased (each node's chain is fitted
   independently, so draw `i` of every node is a draw from the joint posterior), costs `M` times a
   single-GP network, and keeps fixed base samples, determinism and exact gradients.
2. **(b) One draw per MC sample is equally unbiased and its cost does not grow with `M`.** For
   EI-type acquisitions it is a fine choice when `M` is large; at equal cost it matches (a). Keep
   (a)'s explicit configuration dimension for knowledge-gradient methods such as pKGFN, whose inner
   value is the maximum of the *mixture* posterior mean: the average over configurations has to
   happen inside that maximum.
3. **Do not use SAASBO's mixture mean and variance at each node (c), or a point estimate (d), to
   pass information down the DAG.** (c) matches each node's mean and variance but hands the child a
   Gaussian instead of the mixture, so skewed outputs come out with the wrong tails; it also costs as
   much as (a), because the moments need all `M` GPs. (d) understates the final output's spread by
   11-13% and ranks candidates differently.
4. **(e) The full outer product is exact for the given draws but costs `M^K`.** Use it only to check
   the others on small DAGs, as here.
5. **Batches: use Monte Carlo pending points (`X_pending` with sequential greedy), not fantasy
   models.** For EI both target the same function in expectation (the tower property), but a fantasy
   model only does if it is conditioned exactly on each fantasy, which ours was not (see the
   correction below); MC pending points need no conditioning and no `fantasize()`, which SAAS
   models lack. On EIFN regret, 12 seeds did not separate the two: our flawed fantasy method ended
   ahead on most seeds, within 2 SE. For pKGFN, fantasize the pending evaluations jointly with
   each candidate, as `qKnowledgeGradient` does with `X_pending`: that gives the same knowledge
   gradient as nested fantasy models and was 4 to 16 times faster; over ten pKGFN batches it reached
   the same regret in 28% less wall-clock time.
6. **Draw every node's QMC normals from one Sobol sequence.** Separate samplers per node, as
   `GaussianProcessNetwork.fantasize(X, samplers)` takes them, correlate the nodes' draws (see the
   caveats).

## Why the dimension multiplies, and how one configuration dimension avoids it

`SaasFullyBayesianSingleTaskGP.posterior` calls `X.unsqueeze(MCMC_DIM)` with `MCMC_DIM = -3`
([`fully_bayesian.py:1009`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/fully_bayesian.py#L1009)).
A child node's input already carries its parent's draw dimension, so the unsqueeze adds another one
in front of `q`, and it broadcasts against the child's own draws:

```
plain BoTorch, one SAAS GP per node (GaussianProcessNetwork)       aligned configurations (option a)
---------------------------------------------------------------    ---------------------------------
node 0 (root)  X: b x q x d0          -> n x b x M x q             n x b x C x q
node 1         [x1, y0]: n x b x M x q x d1
               unsqueeze(-3)          -> n x b x M x 1 x q x d1    child model re-indexed: batch C
               vs. node 1's M draws   -> n x b x M x M x q         -> n x b x C x q   (config c sees c)
node 3         [y1, y2]               -> n x b x M x M x M x M x q -> n x b x C x q
acquisition    mean over n and every M dimension (M^4 terms)       mean over n and C (C = M terms)
```

Any set of configurations whose per-node draws are that node's draws, paired without looking at the
draws' values, estimates the same fully Bayesian expectation as the outer product, because the
hyperparameter posterior factorizes over nodes (each node's likelihood involves only its own
hyperparameters, for full and partial evaluations alike). Aligned pairing uses `C = M`
configurations; averaging it over all re-pairings gives the outer product exactly
(`test_aligned_averaged_over_cyclic_pairings_equals_outer`).

How BoTorch reduces the draw dimension for one SAAS model: `SampleReducingMCAcquisitionFunction`
adds dimension `-1` to the sample reduction when `is_ensemble(model)`
([`monte_carlo.py:257-262`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/acquisition/monte_carlo.py#L257-L262)),
after the `q` reduction, so it averages **utilities** over MC samples and draws. Averaging samples
over draws first gives different values (probe section B). `NetworkQLogEI` does the same over MC
samples and configurations.

## Step 2: the five options against the outer product

Setup: the four-node Manu network of Buathong et al. (2024) (`ManufacturingGPNetwork`: nodes
`0 -> 1 -> 3 <- 2`, inputs `x1, x2 -> node 0`, `x3, x4 -> node 2`), the synthetic BOFN benchmark
already in this repo. Each node is a `SaasFullyBayesianSingleTaskGP` fitted with NUTS (256 warmup,
128 samples, thinning 16: `M = 8` draws per node, ~12 s per node), from `n_init = 8` or `16` Sobol
points, three designs each. The lengthscale draws are spread out (90th / 10th percentile ratio median
2.2, up to 19), so the hyperparameter uncertainty is real. Option (e) enumerates all
`8^4 = 4096` configurations; its reference sample uses independent normals per configuration, 131k
draws per test point. Each option is scored at 64 test points with ~8192 samples per point (the bias
check, four repeats with new base samples and, for (a), random re-pairings of the draws), and by its
EI at 256 candidates with 128 base samples (a typical acquisition budget).

![W1 distance of each option's final-output distribution to the outer product](figures/mcmc_distribution_error.png)

| option | configurations | W1 / sd (n_init 8, 16) | sd ratio (n_init 8) | 95% quantile error / sd (n_init 8) | EI relative error at 128 base samples (n_init 8, 16) | EI argmax same as (e) (n_init 8) |
|---|---|---|---|---|---|---|
| noise floor: 8192 i.i.d. draws from (e) | | 0.014, 0.014 | | | | |
| (a) aligned draws | 8 | 0.023, 0.015 | 1.001 | 0.045 | 0.071, 0.023 | 3 of 3 fits |
| (b) one draw per MC sample | 128 | 0.010, 0.010 | 1.001 | 0.016 | 0.179, 0.072 | 3 of 3 |
| (b) at the cost of (a): 1024 base samples | 1024 | same as (b) | | | 0.064, 0.023 | 3 of 3 |
| (c) moment-matched mixture | 1 | 0.058, 0.060 | 1.005 | 0.065 | 0.132, 0.056 | 3 of 3 |
| (d) median point estimate | 1 | 0.172, 0.220 | 0.869 | 0.317 | 0.325, 0.288 | 2 of 3 |

W1 / sd is the Wasserstein-1 distance between an option's final-output samples and the outer
product's, divided by the outer product's standard deviation, averaged over 64 test points, four
repeats and three designs. "sd ratio" is the option's standard deviation over the outer product's.
The EI error is the mean relative error at candidates whose EI is above 1% of the largest. All
columns, including KS distances and the other quantiles, are in [`results/tables.md`](results/tables.md).

![Quantile errors of the final output at the three test points where the point estimate is worst](figures/mcmc_quantile_errors.png)

The quantile errors show how (c) and (d) fail. (c) is right in the middle of the distribution but
wrong in the tails, most where the output is skewed. (d) is shifted and too narrow everywhere.

![EI of each option against the outer product at 256 candidates](figures/mcmc_ei_agreement.png)

All options keep gradients: the autograd gradient of LogEI matches central finite differences to
`4e-7` relative, and with fixed base samples the acquisition value at `X` is bit-for-bit the same
after evaluating other points (an L-BFGS-B run in between). `optimize_acqf` finds the same optimum
with (a) and (c) as the best any option found; (b) at 128 base samples and the point estimate land
a few percent lower; (e) needed 6-12 s per optimization against 0.2-1.8 s for the others, and had to
drop to 4 base samples per configuration to fit, which cost it accuracy.

![Runtime and memory of one network qLogEI evaluation against nodes and draws](figures/mcmc_scaling.png)

Runtime and memory of one forward and backward pass of the network qLogEI (32 candidates, 128 base
samples), on chain DAGs of synthetic SAAS draws, each cell in its own process with a 6 GB cap (full
table in [`results/tables.md`](results/tables.md)):

| draws `M`, nodes `K` | (a) aligned | (b) per MC sample | (c) moment-matched | (d) point estimate | (e) outer product |
|---|---|---|---|---|---|
| 8, 2 | 0.10 s, 0.2 GB | 0.02 s, 0.07 GB | 0.14 s, 0.2 GB | 0.01 s, 0.02 GB | 1.4 s, 1.5 GB (64 configurations) |
| 8, 4 | 0.27 s, 0.6 GB | 0.04 s, 0.13 GB | 0.24 s, 0.6 GB | 0.03 s, 0.05 GB | out of memory (4096) |
| 8, 8 | 0.66 s, 1.5 GB | 0.09 s, 0.29 GB | 0.55 s, 1.4 GB | 0.06 s, 0.10 GB | not run |
| 16, 4 | 0.54 s, 1.3 GB | 0.05 s, 0.14 GB | 0.46 s, 1.2 GB | 0.03 s, 0.05 GB | not run |
| 64, 4 | 4.3 s, 4.3 GB | 0.05 s, 0.14 GB | 3.4 s, 3.9 GB | 0.03 s, 0.05 GB | not run |

(a) and (c) grow linearly in both `M` and `K`, since every node evaluates all `M` GPs, and reached
the 6 GB cap at the largest sizes: (a) at `M = 32, K = 8` and `M = 64, K >= 6`, (c) at
`M = 64, K >= 6`. (b) and (d) do not grow with `M`. (e) grows as `M^K`: 64 configurations took 1.4
to 2.9 s and 1.5 to 2.9 GB, every cell with 256 or more ran out of memory, and cells past 4096 were
not run. In practice (a) is cheap up to about 16 draws for a handful of nodes; with more draws, thin
the chains (`subset_draws`) or switch to (b).

## Step 3: batches (q > 1), MC pending points vs. fantasy models

Setup. The same Manu network, now optimized: maximize the final node over `x` in `[-1, 1]^4`
(`f* = 1.2417`, from a dense scan plus L-BFGS-B, in
[`results/mcmc_batch/optimum.json`](results/mcmc_batch/optimum.json)). Each seed starts from 8 Sobol
full evaluations. Every method of a seed shares that design and its initial NUTS fit (128 warmup, 64
samples, thinning 8: `M = 8` draws per node), and the nodes are refitted with NUTS after every batch.
Batches have `q = 3`, and the MCMC dimension is carried with (a), aligned draws.

- **EIFN**: qLogEI of the final node, 64 QMC base samples (shared by the configurations), 4 restarts
  from 128 raw samples. *MC pending points*: `optimize_acqf(sequential=True)` with `NetworkQLogEI`,
  BoTorch's `X_pending`. *Fantasy models*: after each pick, the whole network is conditioned on 8 joint
  fantasies at the points picked so far (in every configuration, so 64 fantasy networks), and the
  next point maximizes the q = 1 LogEI averaged over them, each with its own incumbent. Four batches,
  12 full evaluations (cost 840 on top of the initial 560).
- **pKGFN**: each pick is the node and input with the largest knowledge gradient per unit cost (node
  costs 5, 10, 10, 45) among 16 candidates per node: Sobol points for the root nodes, and for the
  others, parent outputs already observed but not yet evaluated at that node. The inner value is the
  maximum of the mixture posterior mean over a 64-point grid, with 8 mixture fantasies per candidate.
  *MC pending points*: the pending evaluations are fantasized jointly with the candidate, which is
  what `qKnowledgeGradient` does with `X_pending`. *Fantasy models*: the pending evaluations get 4
  joint fantasies (4 fantasy networks), and the candidate's 8 fantasies are drawn on each of them
  (nested). Ten batches, 30 node evaluations.

EIFN is scored by the simple regret of the best observed final output. pKGFN is scored at its
recommended point, since a partial evaluation yields no final output: the maximizer, over 1024 fixed
Sobol points and the initial design, of the network's plug-in posterior mean averaged over
configurations. Wall-clock time counts the NUTS refits and the acquisition, on 2 threads, after the
shared initial fit. Each curve stops at the end of that method's shortest run, in cost or in time,
so every point on it averages all 12 seeds; the table gives each run's own final values, which is
why pKGFN's final regret in the table sits below the ends of its curves.

![Simple regret against cumulative cost and wall-clock time, EIFN and pKGFN, MC pending points vs. fantasy models](figures/mcmc_batch_regret.png)

| family | method | final cost | final regret (mean ± SE, 12 seeds) | acquisition s per batch | NUTS refit s per batch | wall-clock s after the initial fit |
|---|---|---|---|---|---|---|
| EIFN | MC pending points | 1400 | 0.0125 ± 0.0038 | 7.3 | 33.5 | 163 |
| EIFN | fantasy models | 1400 | 0.0086 ± 0.0026 | 7.8 | 32.5 | 161 |
| EIFN | MC pending points, fixed qLogEI (rerun) | 1400 | 0.0268 ± 0.0132 | 6.5 | 33.2 | 159 |
| pKGFN | MC pending points | 845 | 0.0782 ± 0.0074 (refined: 0.0041 ± 0.0014) | 2.0 | 14.4 | 163 |
| pKGFN | fantasy models | 872 | 0.0873 ± 0.0078 (refined: 0.0089 ± 0.0036) | 7.6 | 15.0 | 225 |

**Correction, found by an independent review after the runs.** Two flaws affect the EIFN rows
above. (1) The fantasy-model method draws its fantasies without observation noise but conditions
each node on them with the node's fitted noise (`fantasize_network` passes no `noise`), which is
large at the root nodes (largest draw per seed 0.24 to 0.71 in standardized units at node 0). So
its fantasy networks do not pass through the fantasized values, and a point next to a pending one
keeps a spurious improvement: 5 of its 96 second and third picks landed within 0.05 of an earlier
pick in the same batch (seed 7 evaluated the same corner twice in batch 1), against none for MC
pending points (closest 0.078). Passing `noise` close to 0 pinned the variance at the conditioned
point in a check at node 0, but not the mean (still 0.32 off); that is not resolved here, so the
fantasy-model rows compare MC pending points against a flawed fantasy method. (2) `NetworkQLogEI`
smoothed the maximum over the batch in output units, before taking logs, where BoTorch's qLogEI
smooths it in log space. That adds up to `tau_max * log(q)` (0.011 at q = 3) to the improvement
when the batch's values are close, so it rewards matching a pending point: at batch 1 of seeds 0,
3 and 7, duplicating the pending point gained 0.004 to 0.007 of qEI, against true gains of 0.006 to
0.012 for the second picks the runs made. The smoothing is now done in log space
(`test_duplicating_a_pending_point_adds_nothing`). Rerun with the fix from the same 12 initial fits
([`results/mcmc_batch/logspace_qlogei/`](results/mcmc_batch/logspace_qlogei/), without the Wilson
check; the third row of the table and the green curves), MC pending points ended at
0.0268 ± 0.0132 (median 0.0128; seed 5 stalled at 0.176), against 0.0125 ± 0.0038 (median 0.0080)
as recorded: worse on 8 of 12 seeds, paired difference +0.014 (SE 0.011), and still no
near-duplicate picks (closest 0.13). So the fix did not help here. The runs diverge after the first
batch, and 12 seeds do not separate these versions. The fantasy-model rows were not rerun.

**EIFN: no difference that holds up.** After four batches the regret is 0.0125 ± 0.0038 with MC
pending points and 0.0086 ± 0.0026 with fantasy models (mean ± SE over 12 seeds). Fantasy models
were ahead after the last batch in 10 of 12 seeds, but MC pending points were ahead after the first
(0.154 vs. 0.181, in 8 of the 11 seeds that differ). The paired differences change sign and stay
within 2 SE at every batch. Against the rerun with the fixed qLogEI, fantasy models were ahead in 9
of 12 seeds (paired difference -0.018, SE 0.014). Both cost the same: 7.3 and 7.8 s of acquisition per batch, while the
NUTS refits take 33 s per batch.

**The tower property holds numerically, away from the pending point.** At the first fantasy step
of every seed, the joint qEI of `[x, x_p]` minus the fantasy-model EI at `x` is the same for 128
random `x` and equals `EI(x_p)`: mean difference over `EI(x_p)` is 1.000 (median of 12 seeds), and
the two correlate at 0.990. The difference varies by 0.16 of the joint value's spread, which is
Monte Carlo error from the 8 fantasies. So for EI both methods maximize the same function, the
fantasy version being the noisier estimate of it, wherever the conditioning flaw above does not
matter: random `x` mostly lie far from `x_p`, so this check cannot see it.

![qEI of the greedy batch over the best jointly optimized batch](figures/mcmc_wilson_ratio.png)

**Greedy against joint optimization (Wilson et al. 2018).** For every MC-pending EIFN batch, the
same qLogEI was also optimized jointly over all three points, from random starts and from the greedy
batch, and all batches were scored with 1024 fresh base samples. The greedy batch reached a median of
0.988 of the best joint batch and beat the joint optimizer from random starts in 39 of 48 batches. It
fell below `1 - 1/e` in 5 of 48. In 3 of those 5, the best joint batch's qEI exceeds 3 times the
greedy first point's EI, and since a batch's qEI is at most the sum of its points' EI, the joint
batch holds a point with higher EI than the first greedy pick: the greedy step's optimizer (4
restarts) missed the maximizer. The bound assumes each greedy step is solved exactly, so more
restarts per step is the first thing to try, before joint optimization.

**pKGFN: joint and nested fantasies give the same knowledge gradient, and joint is far cheaper.**
On each seed's initial fit, with the best node-0 evaluation pending, the knowledge gradient of every
node-0 and node-2 candidate was computed both ways
([`mcmc_batch.py kg-check`](mcmc_batch.py)). At 64 fantasies per candidate (16 per pending
evaluation) the two estimates correlate at 0.98 (median of 12 seeds) and pick the same candidate in
10 of 12 seeds; at the run's 8 and 4 fantasies, 0.87 and 11 of 12. The joint estimate took 5 s per
seed against 81 s at 64 fantasies, and 0.5 s against 2.3 s at 8.

![Knowledge gradient from joint fantasies against nested fantasy models](figures/mcmc_kg_check.png)

**pKGFN: the same regret, and 28% less wall-clock with joint fantasies.** Over ten batches (30
node evaluations, final cost 845 and 872 on average, most of them at the cheapest node: 232 and 215
of 360 picks at node 0), the recommended point's regret falls from 0.280 to 0.078 ± 0.007 with MC
pending points and 0.087 ± 0.008 with fantasy models. The paired differences change sign from batch
to batch and stay within 1.5 SE, and the regret averaged over the ten batches is 0.136 for both.
Because the recommendation comes from that fixed set, the recorded regret moves in steps and cannot
go below 0.060, the regret of the set's best point (no initial point is within 0.129). So
`pkgfn-final` rebuilt each run's
final node models from its recorded evaluations with the run's own NUTS seeds (which reproduces the
recorded recommendation in all 24 runs) and refined the recommendation with L-BFGS-B: the final
regret is then 0.0041 ± 0.0014 with MC pending points and 0.0089 ± 0.0036 with fantasy models,
each method better on 6 of 12 seeds. Joint fantasies took 2.0 s of acquisition per batch against
7.6 s for nested fantasy models, so the runs took 163 s against 225 s after the initial fit; the
NUTS refits (14 to 15 s per batch) are the same for both.

## Using it

```python
from botorch.optim import optimize_acqf
from benchmarks.partial_kgfn.mcmc_network import FullyBayesianNetwork, NetworkQLogEI, fit_saas_node

# one SAAS GP per node, all with the same number of draws (num_samples // thinning)
models = [fit_saas_node(train_X[k], train_Y[k], warmup_steps=256, num_samples=128, thinning=16)
          for k in range(n_nodes)]
net = FullyBayesianNetwork(models, dag, active_input_indices, mode="aligned")   # C = M configurations
acq = NetworkQLogEI(net, best_f=Y[:, -1].max(), n_mc=64)                       # fixed base samples
X_next, _ = optimize_acqf(acq, bounds, q=3, num_restarts=4, raw_samples=128, sequential=True)
```

`sequential=True` is BoTorch's sequential greedy batch: after each pick it sets `X_pending`, which
`NetworkQLogEI` samples jointly with the next candidate. For a fantasy network (e.g. a
knowledge-gradient method), `fantasize_network` conditions every node of every configuration on
joint fantasies, `mixture_fantasy_condition` conditions all configurations of a node on one
fantasized value, and `grid_value` returns the maximum of the mixture posterior mean. Draw the
fantasy normals of all nodes from one Sobol sequence (`draw_base_samples`, or `fantasy_normals` in
`mcmc_batch.py`).

## What changes in the fully Bayesian BOFN scripts

`composite_forward_fully_bayesian` in
[`bofn_fully_bayesian_test.py:37-67`](../bofn_fully_bayesian_test.py#L37-L67) and `predict_bayesian`
in [`bofn_expanded_bayesian_test.py:32-37`](../bofn_expanded_bayesian_test.py#L32-L37) average each
node's posterior *mean* over the draws (`.mean.mean(dim=0)`) and pass that number to the children.
That is none of (a) to (e): nothing is sampled, so it drops both the GP's predictive spread and the
spread between draws below the root, and a mean pushed through a nonlinear child is biased
(`E[g(Y)]` is not `g(E[Y])`). It is fine for a quick point prediction, not for an acquisition
function.

- For acquisition, build `FullyBayesianNetwork(models, dag, active_input_indices, mode="aligned")`
  and use `NetworkQLogEI`, as above.
- For a cheap deterministic prediction that keeps the draws apart, use
  `propagate_mean(models, dag, active_input_indices, X, batch_ndim=1)`: configuration `c` of each
  child gets configuration `c`'s parent means, and the final node is averaged over configurations
  only at the end (`.mean(dim=-2)` of the `C x G x K` result).
- A node with several outputs, built as a list of single-output SAAS GPs (as in the expanded DAG),
  needs nothing special: each output has its own chain, so configuration `c` uses draw `c` of every
  output.

## Caveats

- **Draw every node's QMC normals from one Sobol sequence.** Index-paired draws from separately
  seeded scrambled Sobol sequences are strongly correlated: the first coordinates of two sequences
  with random seeds have |corr| of about 0.65 (median of 200 seed pairs) at 8, 64 and 256 points
  alike, against 0.17, 0.013 and 0.004 for two coordinates of one sequence; two default
  `SobolQMCNormalSampler`s give 0.63
  ([`results/mcmc_batch/sobol_pairing.json`](results/mcmc_batch/sobol_pairing.json)). So fantasizing
  several nodes jointly with one sampler per node, which `GaussianProcessNetwork.fantasize(X,
  samplers, ...)` invites, correlates their fantasies. The first version of the pKGFN batch code here
  did exactly that: its joint and nested knowledge gradients disagreed on some seeds even at 64
  fantasies (correlation -0.5 on seed 0) and agreed once all nodes' normals came from one sequence
  (0.98). `draw_base_samples` and `fantasy_normals` draw one sequence over all nodes and points.
- **One benchmark, small nodes.** Manu has four nodes with one or two inputs each, and `M = 8`
  draws. The bias of (c) and (d) depends on how non-Gaussian the outputs are and how spread the
  hyperparameter draws are; both grow with fewer data (compare `n_init = 8` and `16`).
- **Aligned pairing needs equal `M` at every node** (`configuration_indices` raises otherwise). Fit
  every node with the same `num_samples` and `thinning`, or subsample the larger chains.
- **With few draws the pairing itself adds variance.** At `n_init = 8`, (a) sits slightly above the
  noise floor (W1/sd 0.023 vs. 0.014): eight configurations are a small sample of 4096. More draws,
  or (b), reduce it.
- **Draws are weighted equally** and fantasies do not reweight them (BoTorch does the same). An
  observation that should shift the hyperparameter posterior only does so at the next NUTS fit. For
  the knowledge gradient this matters: without reweighting, the mixture posterior mean is not a
  martingale under the fantasy distribution, so a knowledge gradient can come out negative: some do
  in the KG check, for both estimators and at 64 fantasies too. Weighting configuration `c` by the
  likelihood of the fantasy under `c` would remove that bias; it is not done here.
- **NUTS was kept small** (128 to 256 warmup steps) to keep the runner alive; the conclusions are
  about how the draws are combined, not about the quality of the chains.
- **pKGFN here is a simplified port**: discrete candidates (16 per node), a 64-point grid for the
  inner maximum, plug-in means through the network for the inner value, and mixture fantasies for
  the knowledge gradient of a fully Bayesian model (BoTorch has no reference implementation, because
  SAAS models cannot fantasize). Its recorded recommendation comes from a fixed set of 1024 points,
  which floors the recorded regret at 0.060; `pkgfn_final.jsonl` has the refined recommendations.
- **Bugs found along the way and fixed in this PR**: the issue 104 extra dimension (`rsample()`'s
  default sample shape in `partial_kgfn.py`), the double input transform in
  `GaussianProcessNetwork.condition_on_observations`, the base-sample path of
  `MultivariateNormalNetwork` (raises at the root, ignores base samples below it; not fixed, since
  `mcmc_network.propagate` replaces it), and `NetworkQLogEI`'s smoothing of the batch maximum in
  output units (fixed after the step 3 runs; see the correction in step 3).
- **Open after review**: `fantasize_network` conditions noise-free fantasies with the fitted noise,
  and with `noise` near 0 the conditioned mean still missed the fantasy at a root node (step 3).
  In the pKGFN fantasy-model method, the 4 pending fantasies use configurations 0 to 3 only
  (`arange(Fp) % C`), and candidate sets and fantasy normals repeat across batches (node 0's
  candidates in batch `b + 1` are node 2's in batch `b`); neither changes a result within a batch.

## References

- Balandat et al. (2020), BoTorch, NeurIPS, [arXiv:1910.06403](https://arxiv.org/abs/1910.06403), Appendix F.2.
- Max Balandat on sequential greedy and MC pending points, [meta/Ax issue 778](https://github.com/meta/Ax/issues/778#issuecomment-1013954552).
- Wilson, Hutter and Deisenroth (2018), Maximizing acquisition functions for Bayesian optimization, NeurIPS, [arXiv:1805.10196](https://arxiv.org/abs/1805.10196).
- Eriksson and Jankowiak (2021), High-dimensional Bayesian optimization with sparse axis-aligned subspaces (SAASBO), UAI, [arXiv:2103.00349](https://arxiv.org/abs/2103.00349).
- Astudillo and Frazier (2021), Bayesian optimization of function networks, NeurIPS, [arXiv:2112.15311](https://arxiv.org/abs/2112.15311).
- Buathong et al. (2024), Bayesian optimization of function networks with partial evaluations, ICML, [arXiv:2311.02146](https://arxiv.org/abs/2311.02146).
