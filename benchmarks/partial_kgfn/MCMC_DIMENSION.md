# Carrying SAASBO's MCMC dimension through a BOFN network (issue 343)

> **Note (2027-01-02, CALPHAD's role).** The LPBF benchmark treats CALPHAD as the network's first step,
> a $1 noisy experiment with its own GPs, as `bofn_expanded_demo.py` does. That isn't how the lab
> means to use it. CALPHAD is a calculation, so its outputs are meant to be contextual features:
> known for any composition, and given to the later nodes along with the composition. "Screened with
> CALPHAD" and "stopped at CALPHAD" describe this benchmark's setup, not the planned workflow. The
> results stay as they are, and whether the setup affected their conclusions hasn't been tested yet.
> The next benchmark uses CALPHAD as features
> ([decision](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/464#issuecomment-8305768121)).

> **Code moved 2027-01-02 (PR 468's refactor).** Option (a), the one EIFN and pKGFN use, is now
> [`saas_network.py`](saas_network.py), with EIFN in [`eifn_lpbf.py`](eifn_lpbf.py) and pKGFN in
> [`pkgfn_lpbf.py`](pkgfn_lpbf.py); [`READING_GUIDE.md`](READING_GUIDE.md) says how to read them. They
> give the same numbers as before. The other options and the batch runs are in [`batch/`](batch/), and
> the probes and plots this page cites are in [`extras/`](extras/).

> **Updated 2026-12-27 (PR 468's reuse arms).** An EIFN that prints only on the seed's 16 design
> powders, at $750 an evaluation instead of $1,051, ran on the 48 seeds. About half of pKGFN's
> lead over EIFN is left: over 12 to 24 full evaluations pKGFN (a)'s regret is 1.35 times lower
> than that arm's on the refined recommendation (p = 0.04), against 1.7 times lower than the
> stored EIFN's. All of what is left is at 20 and 24 full evaluations (recommendation 9). An
> EIFN that may also make a new powder, when that has the higher expected improvement per
> dollar, made one in 71 of its 1,565 evaluations and did no better: pKGFN (a) is 1.36 times
> lower than it (p = 0.06).

> **Corrected 2026-12-26 from the
> [audit at `645d0ad`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md).**
> It found no number miscomputed but several readings that don't hold, and those sentences are
> fixed where they stand. The MAP GP baseline has BoTorch's pre-0.12 priors; with current priors
> SAAS leads it by 2.5 times on the LPBF network, not 4.9, and by little or nothing at the end of
> the 20-input Manu's budget (recommendation 3, C, Discussion). pKGFN's lead over EIFN holds from
> about 12 full evaluations on, is 1.3 to 1.5 times at 24 depending on the EIFN arm, and comes
> from more melt-pool measurements at equal cost; EIFN pays for a new powder at every evaluation,
> and a run testing that is being set up (recommendation 9). The 99% of screens that stop at
> CALPHAD is the right choice on a problem where composition and powder barely matter, not a
> sign of a one-step rule. Also narrowed: the knowledge gradient by group, the fantasy probe,
> item C (an oracle score) and item E at q = 2 (the regret floor); and Manu's pKGFN against EIFN
> is now given by cost.

Xavier's question: sampling a `SaasFullyBayesianSingleTaskGP` posterior gives
`n x b x M x q x 1` samples, with one GP per MCMC draw of the hyperparameters. In BOFN, how should
the `M` dimension be carried down the DAG, keeping gradients and fixed base samples, without a new
`M` dimension at every node? And is SAASBO's built-in mixture mean and variance the right tool?

This note is the single summary of PR 381's answer. It combines the hosted runs (the five options
on fixed models, the knowledge-gradient check, the fantasy-conditioning fix, a first rerun and a
check of BoTorch's `sample_around_best`) with three sessions on BYU's ORC supercomputer: batches
at 48 seeds, the options inside the BO loop, scaling and the greedy bound (2026-12-12); the exactly
conditioned fantasy models at 48 seeds (2026-12-13); and the open questions those left
(2026-12-15): the q = 8 lead on new seeds, larger batches, a network like the lab's with noisy
nodes, more NUTS draws, and `sample_around_best` at 48 seeds
([below](#the-open-questions-on-orc-third-session-2026-12-15)). A fourth session (2026-12-16,
[issue 464](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/464)) built pKGFN for
the lab's LPBF network and ran it against EIFN at equal cost, a follow-up (2026-12-17) brought
in the runs over the full budget, a third (2026-12-20) tested a higher-fidelity knowledge
gradient, and a fourth (2026-12-23) brought in the last 23 (a) seeds for the answer on all 48
([recommendation 9](#recommendation), [open questions](#open-questions)).
[`orc/RESULTS.md`](orc/RESULTS.md)
has the ORC runs in full: every table, the diagnostics, the Slurm jobs and the data. The BoTorch internals
behind this note, with line citations at `v0.17.2`, are in
[`BOTORCH_MCMC_INTERNALS.md`](BOTORCH_MCMC_INTERNALS.md).

The code: [`batch/mcmc_network.py`](batch/mcmc_network.py) (the options, fantasy networks, acquisition
functions, local starts), [`batch/mcmc_compare.py`](batch/mcmc_compare.py) (step 2),
[`batch/mcmc_batch.py`](batch/mcmc_batch.py) (step 3 and its checks), [`extras/mcmc_plots.py`](extras/mcmc_plots.py) and
[`extras/mcmc_fixed_fantasy.py`](extras/mcmc_fixed_fantasy.py) (the exact-fantasy tables and figure),
[`extras/mcmc_holm.py`](extras/mcmc_holm.py) (their correction for multiple comparisons),
[`extras/mcmc_sab.py`](extras/mcmc_sab.py) and [`extras/mcmc_sab_state.py`](extras/mcmc_sab_state.py) (BoTorch's
`sample_around_best` against the local starts), [`lpbf_problem.py`](lpbf_problem.py) (the lab's
LPBF network as a noisy test problem, from `bofn_expanded_demo.py`),
[`pkgfn_lpbf.py`](pkgfn_lpbf.py) (pKGFN for that network: evaluation groups, lineages, the shared
atomization cost; issue 464), and [`orc/`](orc/) (the ORC jobs and their analysis).

## Recommendation

1. **Carry one configuration dimension: (a), aligned draws.** A configuration is one
   hyperparameter draw per node, and configuration `i` uses draw `i` at every node (zip, not outer
   product), so there are `C = M` configurations however deep the DAG is
   (`FullyBayesianNetwork(models, dag, active_input_indices, mode="aligned")`). Each child is
   evaluated with the plain batched GP posterior, so configuration `i` of the child sees the
   samples produced by configuration `i` of its parents. Average the *utility* over MC samples and
   configurations at the very end, as BoTorch does for a single SAAS model (`NetworkQLogEI`). This
   is unbiased, keeps fixed base samples and exact gradients, and costs time and memory linear in
   `M` at any depth: one network qLogEI pass takes 0.77 s and 1.2 GB at `M = 8` with 6 nodes, and
   63 s and 28 GB at `M = 256`.
2. **(d), one GP per node from the median of the same NUTS draws, is a fallback only where (a)'s
   acquisition is what limits a run.** On fixed models it understates the final output's spread
   by 11-13% and ranks candidates differently. Inside the BO loop on Manu it ended level with (a)
   for EIFN and pKGFN at `M = 8`, and for EIFN with 32 and 64 draws too, though each of those
   cells leaned toward (a) (by up to 1.7 times, no interval excluding 0). On the lab's LPBF
   network, deeper and noisy, it ended 1.6 times higher than (a) on the true value of the best
   evaluated point, an oracle score a lab doesn't have (interval excluding 0, steady over the last
   third of the run). On the model's recommendation, the score a lab can act on, it was 1.2 to
   1.8 times higher over the last five steps and 1.4 times over the last third, an interval
   reaching 0 ([C](#c-the-lpbf-network-a-ahead-of-d-and-saas-ahead-of-a-map-gp)). And it saves
   little: NUTS dominates a run, so (d)'s cheaper acquisitions cut 7-15% of its compute. pKGFN on
   the LPBF network is a case where (a)'s acquisition does limit the run. There, (a)'s knowledge
   gradient made each step about 4 times as long as (d)'s in wall-clock time (186 s against 49 s;
   (a) ran on 2 threads and (d) on 1, so about 8 times in core-seconds), and (d) ran level with
   (a) from 4 to 16 full evaluations, then fell a little behind (1.5 times at 20, p = 0.04; 1.3 at
   24, interval reaching 0) (issue 464).
3. **Keep the fully Bayesian SAAS fit on the LPBF network.** The MAP GP it was compared with
   has BoTorch's pre-0.12 priors (a Gamma(3, 6) lengthscale prior; `fit_map_node` in
   `orc/step3.py`), which BoTorch replaced in 0.12 because they do badly as inputs are added.
   With the installed default (a lengthscale prior scaled with the input dimension), a MAP GP
   ended 2.5 times higher than SAAS (a) on the LPBF network, not 4.9 (EIFN, 48 seeds, the best
   evaluated point; 2.7 times on the model's recommendation), and the median model (d), a point
   estimate from the same NUTS draws, still ended 1.6 times below it. On the 20-input Manu
   little is left of the 8 times (EIFN) and 16 times (pKGFN). With current priors, pKGFN's MAP
   arm ends level with SAAS at the end of the budget (1.2 times, an interval including 1),
   though SAAS gets there sooner (23 times ahead at cost 840). EIFN's ends 4.2 times higher, an
   interval that touches 1, and level with SAAS (1.2 times lower) once its acquisition search is
   also widened from 4 restarts and 128 raw samples to 16 and 512. It takes both changes: with
   the pre-0.12 priors the wider search still ends 7.6 times behind. SAAS wasn't rerun with the
   wider search, and on the LPBF network that search isn't shown to help the MAP arm (1.2 times
   lower, interval including 0, 20 seeds). Whether the rest of the LPBF gap is the SAAS prior or
   NUTS is open: 0.29 of the published 0.69 in log10 was the outdated prior, and these runs can't
   split the remaining 0.40 between the two
   ([the audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md),
   findings 4 and 9).
4. **Don't pass moments down the DAG.** (c), SAASBO's mixture mean and variance at each node,
   hands each child a Gaussian instead of the mixture, so skewed outputs get the wrong tails, and
   it costs as much as (a). It ended 2 times higher than (a) in the loop. (b), one draw per MC
   sample, is unbiased and flat in `M`, but needs about `M` times the MC samples to match (a):
   with the same 64 it ended 2.9 times higher. (e), the outer product, costs `M^K`; use it only to
   check the others on small DAGs.
5. **Batches: MC pending points (`X_pending` with sequential greedy), with local starts for the
   later greedy steps, are the simple default.** `greedy_batch_local_starts` keeps BoTorch's
   default search for a batch's first point and adds, at every later step, raw samples near the
   best observed points and the points already picked. With those starts, MC pending points tie
   ORC's fantasy models (conditioned with the fitted noise) for EIFN at 0.6-0.8 times the
   compute, and match or beat them for pKGFN at 0.5-0.8 times. Against exactly conditioned
   fantasy models (recommendation 6) they also tie for EIFN at q = 2 and 4. On the lab's LPBF
   network, with noisy nodes, they matched fantasy models (conditioned with the fitted noise) at
   q = 2, 4 and 8, at 0.35 to 0.5 times their compute
   ([C](#c-the-lpbf-network-a-ahead-of-d-and-saas-ahead-of-a-map-gp)). With BoTorch's
   default starts alone, late EIFN batches missed the best region and MC pending points ended 6
   times higher than fantasy models at q = 4. MC pending points need no conditioning and no
   `fantasize()`, which SAAS models lack. BoTorch's own `sample_around_best`, given the observed
   points as `X_baseline` and σ = 0.025, can replace the helper: at 48 seeds on ORC it was never
   worse than the local starts, at 1.2 to 1.5 times their compute
   ([E](#e-sample_around_best-at-48-seeds-level-with-the-local-starts-or-better)). It ended level
   at q = 4 and 8 and about 2 times lower at q = 2, but whether that difference's interval
   excludes 0 depends on the 1e-6 regret floor and one run.
6. **Condition fantasy models exactly, with `condition_noiseless`.** In GPyTorch 1.15.2,
   `condition_on_observations(X, Y, noise=...)` on a GP with an inferred-noise likelihood (every
   SAAS GP) uses `noise` for the conditioned covariance but each draw's fitted noise for the mean,
   so the model does not pass through the values it was conditioned on (see below).
   `fantasize_network` now conditions exactly. Conditioned exactly, EIFN fantasy models end level
   with MC pending points at q = 2 and 4 and ahead from q = 8 on, by more the larger the batch:
   2.0 times lower final regret at q = 12 and 2.5 times at q = 24, both intervals excluding 0
   ([B](#b-past-q--8-fantasy-models-lead-at-q--12-and-24), on Manu). At q = 8 the lead is smaller than the
   second session's 2.1 times: on 48 new seeds, with the test fixed in advance, it was 1.4 times
   and its interval spanned 0 (p = 0.23; [A](#a-the-q--8-lead-on-new-seeds-not-confirmed)). So use
   exactly conditioned fantasy models for EIFN batches of 12 or more, where they cost 0.9 to 1.4
   times as much as MC pending points; at q = 2 and 4, MC pending points do about as well for
   less. At q = 8 either will do: the fantasy models may keep a smaller lead than first seen (1.7
   times over all 96 seeds, descriptive only), and MC pending points take 0.67 times their
   compute. (A first rerun of 15 seeds had them 3.4 times lower at q = 4; at 48 seeds that shrank to
   1.6 times, with an interval spanning no difference.)
7. **Draw every node's QMC normals from one Sobol sequence** (`draw_base_samples`). Separate
   samplers per node, as `GaussianProcessNetwork.fantasize(X, samplers)` takes them, correlate the
   nodes' draws (see the caveats).
8. **Greedy batches are fine.** Exact greedy found the best batch in 71 of 72 cases (Wilson et al.
   2018). Where greedy fell short in the loop, its first step had missed a better point: an
   optimizer miss, which better starts address, not a limit of greedy selection.
9. **On the lab's network, partial evaluations beat full ones at equal cost from about 12 full
   evaluations on, most at about two thirds of the budget, by measuring the melt pool more
   often. Against an EIFN that prints on powders it already has, about half of that lead is left,
   all of it at the end of the budget** (issue 464 and PR 468, 48 seeds,
   [`orc/RESULTS.md`](orc/RESULTS.md#issue-464-2026-12-16-pkgfn-on-the-labs-lpbf-network)).
   pKGFN ([`pkgfn_lpbf.py`](pkgfn_lpbf.py)) led EIFN from about 12 full evaluations to the end,
   against either EIFN arm and by either recommendation score. Before that it led only on the
   refined recommendation: by C's rule EIFN was ahead over the first 5 full evaluations, though
   that rule's grid can't credit pKGFN so early, and with each arm on the rule that suits it the
   two were level over the first 6. The lead was largest at 16 of the 24 full evaluations: 1.9
   times lower regret for (a) than EIFN with `sample_around_best`, with p < 0.001 for the refined
   recommendation and p = 0.001 by C's rule (1.6 times against C's EIFN runs, p = 0.02), and 1.7
   times for (d). At 24, on all 48 seeds, (a) was 1.5 times lower than EIFN with
   `sample_around_best` (refined, p = 0.015, better on 31 of 48 seeds; 1.6 times by C's rule,
   p = 0.007) and 1.3 times lower than C's EIFN runs, the baseline issue 464's request named (C's
   rule, the only score those runs have; p = 0.21, better on 26 of 48). EIFN with
   `sample_around_best` closed about a third of the lead at 16, with an interval from none of it
   to three quarters. (d) was 1.2 times lower than that arm refined (interval reaching 0) and 1.6
   times by C's rule (p = 0.015), and 1.3 times lower than C's runs (interval reaching 0). (d) is
   the cheaper choice: it matches (a) from 4 to 16 full evaluations at a quarter of the wall-clock
   compute (about an eighth in core-seconds, since (a) ran on 2 threads), 5 times EIFN's compute
   per unit of budget against (a)'s 21 times (43 times in core-seconds). For a campaign that runs
   to the full budget, (a) is the safer one: over the last third it leans ahead of (d) (1.5 times
   at 20, p = 0.04; 1.3 at 24, interval reaching 0).

   The lead comes from single tracks on the design powders. pKGFN buys a width and depth
   measurement for $100 on a powder it already has, where EIFN pays $1,051 for a full pass on a
   new composition and powder. At 24, (a) had 172 melt-pool measurements to EIFN's 40, and its
   recommendations scattered about half as widely around the keyholing limit, where the optimum
   sits. Measurement for measurement it was no better (level at 4 to 16 measurements each), so
   the lead is the count that equal cost buys. About half of it was the powder: $301 of each EIFN
   evaluation pays for a new composition and powder, which buys almost nothing on this problem.
   PR 468 ran EIFN that prints only on the seed's 16 design powders, at $750 an evaluation, on
   the 48 seeds ([`orc/RESULTS.md`](orc/RESULTS.md#pr-468s-reuse-arms-2026-12-27-eifn-that-prints-on-powders-it-already-has)). Over 12 to 24 full evaluations,
   pKGFN (a)'s regret is 1.35 times lower than that arm's (refined, p = 0.04, better on 28 of 48
   seeds; 1.25 times by C's rule, interval reaching 0), against 1.7 times lower than the EIFN
   that makes a new powder at every evaluation, so 55% of the lead in log regret is left. All of
   it is at the end of the budget. Reuse-only EIFN is level with pKGFN (a) at 12 and 16 full
   evaluations (1.5 times lower than the stored EIFN there), then stops improving, and at 20 and 24
   pKGFN (a) is 1.7 and 1.55 times lower. So partial evaluations still pay off beyond reusing
   powder, but narrowly, and (d) only matches reuse-only EIFN. An EIFN that may also make a new
   powder, when that has the higher expected improvement per dollar, made one in 71 of its 1,565
   evaluations, came out level with reuse only, and is 1.36 times behind pKGFN (a) over 12 to 24
   (refined, p = 0.06; 1.35 times by C's rule, p = 0.06).

   99% of the compositions pKGFN screens stop at CALPHAD (6044 of 6100 for (a); it atomized 56,
   mostly after 8 full evaluations, and 3 reached a tensile test), and on this problem that is
   the right choice: composition and powder barely affect the outcome. With the process re-tuned,
   the best of a seed's 16 design powders is within 0.4e-3 of the optimum (any design powder
   within 1.6e-3), against final regrets of 3.5e-3 for pKGFN (a) and 5.4e-3 for EIFN, and the
   recommended powder accounts for 8% of either arm's final regret. So this problem can't test
   staged screening; that needs one where composition matters. The knowledge gradient pKGFN
   logged per group doesn't explain its choices either. For single tracks, 62% of its spend, it is
   mostly real gain, but for every other group it is mostly a drift in the value of the current
   recommendation, which is not information (at 5 of 7 later states rebuilt exactly, the step the
   run bought changed the recommendation in none of its fantasies). Its 8 fantasies and 257 inner
   points are kept for cost: a probe with 32 fantasies or 1025 inner points took 3.5 times the
   acquisition time and changed the choices (32 fantasies chose 159 CALPHAD steps where the base
   runs chose 110), and with 4 to 8 seeds over at most 2 full evaluations it could not have shown
   a change in regret under about 2 times.

   **PR 468 checked the two gaps written down beforehand** (2026-12-25,
   [`orc/RESULTS.md`](orc/RESULTS.md#pr-468s-check-2026-12-25-pkgfns-candidate-search-and-random-search);
   see the caveats). Random search barely improves on the design's recommendation, and both
   methods end 3 to 6 times below it at 24. Random single steps do no better than random whole
   passes, so what matters is which steps pKGFN buys: 86% of its single tracks are at or near
   its current recommendation. A full candidate search for pKGFN (every eligible parent,
   gradient-refined inputs) changes its choices but left atomization 11 to 71 times below the
   chosen group out of sample, so most screened compositions would still stop at CALPHAD (an
   estimate of 97 to 99%), as they should here. Its effect on the lead over EIFN is untested.

## Using it

```python
from benchmarks.partial_kgfn.batch.mcmc_network import (
    FullyBayesianNetwork, NetworkQLogEI, fit_saas_node, greedy_batch_local_starts)

# one SAAS GP per node, all with the same number of draws (num_samples // thinning = 8)
models = [fit_saas_node(train_X[k], train_Y[k], warmup_steps=128, num_samples=64, thinning=8)
          for k in range(n_nodes)]
net = FullyBayesianNetwork(models, dag, active_input_indices, mode="aligned")   # C = M configurations
best_f = Y[:, -1].max()

def acq_for(X_pending):                    # qLogEI of [x, X_pending]: MC pending points
    acq = NetworkQLogEI(net, best_f=best_f, n_mc=64)                            # fixed base samples
    if X_pending is not None:
        acq.set_X_pending(X_pending)
    return acq

X_best = X[Y[:, -1].topk(4).indices]       # later steps also start near these and the picked points
X_next = greedy_batch_local_starts(acq_for, bounds, q=4, X_best=X_best, seed=0)
```

For fantasy models instead (the better choice for EIFN batches of 12 or more; see
[B](#b-past-q--8-fantasy-models-lead-at-q--12-and-24)), only `acq_for` changes:

```python
import torch
from benchmarks.partial_kgfn.batch.mcmc_network import FantasyNetworkLogEI, fantasize_network

def acq_for(X_pending):                    # q = 1 LogEI averaged over exactly conditioned fantasy networks
    if X_pending is None:
        return NetworkQLogEI(net, best_f=best_f, n_mc=64)
    fm, s = fantasize_network(models, dag, active_input_indices, X_pending, num_fantasies=8)
    incumbent = torch.maximum(torch.as_tensor(best_f), s[..., -1].max(dim=-1).values)
    return FantasyNetworkLogEI(fm, dag, active_input_indices, best_f=incumbent, n_mc=64)
```

`greedy_batch_local_starts` finds the first point with `optimize_acqf` (4 restarts, 128 raw
samples) and each later point with L-BFGS-B from the best 4 of 128 Sobol points plus 16 Gaussian
perturbations (sd 2.5% of each input's range) of every point in `X_best` and every point picked so
far. `optimize_acqf(acq, bounds, q=4, num_restarts=4, raw_samples=128, sequential=True)` builds the
same kind of batch with the default starts only. For a fantasy network (e.g. a knowledge-gradient
method), `fantasize_network` conditions every node of every configuration on joint fantasies
(exactly, through `condition_noiseless`), `mixture_fantasy_condition` conditions all
configurations of a node on one fantasized value, and `grid_value` returns the maximum of the
mixture posterior mean. `mcmc_batch.py` (`eifn_batch`, `pkgfn_batch`) shows both batch methods in
a full loop.

BoTorch's own version of the local starts is its `sample_around_best` initializer option, which
did as well as or better than `greedy_batch_local_starts` at every q from 1 to 24 on 48 seeds
([E](#e-sample_around_best-at-48-seeds-level-with-the-local-starts-or-better)). It needs the
observed points, which it can't find in the network, so pass them as `X_baseline`:

```python
from botorch.optim import optimize_acqf

acq = NetworkQLogEI(net, best_f=best_f, n_mc=64, X_baseline=X)      # X: the observed design points
X_next, _ = optimize_acqf(acq, bounds, q=4, num_restarts=4, raw_samples=128, sequential=True,
                          options={"sample_around_best": True, "sample_around_best_sigma": 0.025})
```

Without `X_baseline` the option silently does nothing, because BoTorch drops its own "Failed to
extract X_baseline" warning ([step 3](#botorchs-sample_around_best-instead-of-the-local-starts-github-runner)).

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

## Step 2: the five options against the outer product, on fixed models

Setup: a four-node network with the structure, input bounds and node costs of the Manu problem
of Buathong et al. (2024) (`ManufacturingGPNetwork`: nodes `0 -> 1 -> 3 <- 2`, inputs
`x1, x2 -> node 0`, `x3, x4 -> node 2`), the synthetic BOFN benchmark already in this repo. Its
node functions are this repo's own (each a sample path of a GP conditioned on 5 random points),
not the paper's, so its numbers can't be set next to theirs. Each node is a
`SaasFullyBayesianSingleTaskGP` fitted with NUTS (256 warmup, 128 samples, thinning 16: `M = 8`
draws per node, ~12 s per node), from `n_init = 8` or `16` Sobol points, three designs each. The
lengthscale draws are spread out (90th / 10th percentile ratio median 2.2, up to 19), so the
hyperparameter uncertainty is real. Option (e) enumerates all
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

### Scaling with the draws `M` and the depth `K` (ORC)

One network qLogEI forward and backward pass on a chain of `K` SAAS nodes, 32 candidates, 128 base
samples, one thread, every `M` in 8-256 and `K` in 2-6
([`orc/RESULTS.md`](orc/RESULTS.md#scaling-of-options-a-e-with-the-mcmc-draws-m-and-the-dag-depth-k)):

![Runtime and memory of one network qLogEI pass against M and K](orc/figures/orc_scaling.png)

| | M = 8, K = 6 | M = 64, K = 6 | M = 256, K = 6 | M = 64, K = 2 |
|---|---|---|---|---|
| (a) aligned | 0.77 s, 1.2 GB | 15.4 s, 7.0 GB | 62.8 s, 28 GB | 2.3 s, 1.5 GB |
| (b) one draw per MC sample | 0.11 s, 0.24 GB | 0.12 s, 0.22 GB | 0.12 s, 0.25 GB | 0.02 s, 0.07 GB |
| (c) moment-matched | 0.82 s, 0.87 GB | 11.0 s, 6.4 GB | 48.6 s, 25 GB | 1.9 s, 1.4 GB |
| (d) point estimate | 0.07 s, 0.10 GB | 0.07 s, 0.09 GB | 0.08 s, 0.09 GB | 0.02 s, 0.03 GB |
| (e) outer product | skipped (3e5 configurations) | skipped | skipped | 226 s, 90 GB |

(a) and (c) grow linearly in `M` and mildly in `K`, since every node evaluates all `M` GPs; (b)
and (d) do not grow with `M`; (e) grows as `M^K` and fails at `K = 4` for `M = 8` and at
`M = 128` for `K = 2`. The hosted measurement under a 6 GB cap
([`figures/mcmc_scaling.png`](figures/mcmc_scaling.png)) also covers `K = 8` at `M = 8`: 0.66 s
and 1.5 GB for (a). With more draws than that, thin the chains (`subset_draws`) or use (d).

## Step 3: batches, MC pending points vs. fantasy models (ORC, 48 seeds)

Setup ([`orc/RESULTS.md`](orc/RESULTS.md#setup)). Maximize Manu's final node over `[-1, 1]^4`
(`f* = 1.2417`). Every method of a seed starts from the same 8-point Sobol design (cost 560) and
the same initial NUTS fit (128 warmup, 64 samples, thinning 8: `M = 8`), refits after every batch,
and spends 1680 more: 24 full evaluations for EIFN (in `24 / q` batches), and partial evaluations
(node costs 5, 10, 10, 45) up to cost 2240 for pKGFN. The draws are carried by (a). Regret is
averaged in log10 over seeds (a geometric mean), with 95% percentile bootstrap intervals that
resample the same seeds for every method; differences are paired per seed. ORC ran each run on
one core.

- **EIFN**: network qLogEI of the final node, 64 MC samples per configuration, 4 restarts from
  128 raw samples. *MC pending points*: the next point maximizes the joint qLogEI of
  `[x, X_pending]`. *Fantasy models*: the network is conditioned on 8 joint fantasies at the
  pending points (in every configuration), and the next point maximizes q = 1 LogEI averaged over
  the fantasy networks, each with its own incumbent.
- **pKGFN**: each pick is the node and input with the largest knowledge gradient per unit cost
  among 16 candidates per node, with a 64-point grid for the inner maximum and 8 mixture
  fantasies. *MC pending points*: the pending evaluations are fantasized jointly with each
  candidate, as `qKnowledgeGradient` does with `X_pending`. *Fantasy models*: 4 fantasies of the
  pending evaluations, and the candidate's fantasies drawn on each (nested).

For EI both batch methods maximize the same function in expectation (the tower property:
`qEI([x, x_p]) = E[EI of the fantasy network at x] + EI(x_p)`), provided each fantasy network
passes through its fantasy.

### EIFN: the optimizer's starting points decided it

![EIFN regret against cost, default and local starts](orc/figures/orc_step3_local.png)

| q | MC pending points, default starts | fantasy models, default starts | paired log10 at 2240 | MC pending points, local starts | fantasy models, local starts | paired log10 at 2240 | compute, pending / fantasy (local) |
|---|---|---|---|---|---|---|---|
| 1 (sequential) | 2.85e-05 | | | | | | |
| 2 | 8.84e-05 | 7.28e-05 | +0.08 [-0.20, +0.38] | 1.82e-05 | 2.43e-05 | -0.12 [-0.44, +0.20] | 0.78 |
| 4 | 7.28e-04 | 1.15e-04 | **+0.80 [+0.50, +1.09]** | 4.82e-05 | 5.58e-05 | -0.06 [-0.41, +0.29] | 0.62 |
| 8 | 3.45e-03 | 9.05e-04 | **+0.58 [+0.34, +0.82]** | 4.90e-04 | 5.04e-04 | -0.01 [-0.29, +0.26] | 0.57 |

(Final regret, geometric mean over 48 seeds; paired log10 regret is MC pending points minus fantasy
models, so positive means fantasy models are better; bold intervals exclude 0. Both fantasy
columns are the fitted-noise conditioning; the exact conditioning is below.)

- **With BoTorch's default starts** (128 Sobol raw samples, 4 restarts), the two methods tie for
  the first half of the budget, then fantasy models pull ahead: 6 times lower final regret at
  q = 4 and 4 times at q = 8.
- **The cause is the starting points, not the acquisition.** On rebuilt run states
  ([`orc/batch_check.py`](orc/batch_check.py), [`orc/grad_check.py`](orc/grad_check.py)), early
  batches of the two methods have the same qEI, but after 16 evaluations the MC-pending batch has
  0.35 (q = 4) and 0.44 (q = 8) of the fantasy batch's qEI on the same SAAS network. Its gradients
  don't vanish (at most 3% of raw points below 1e-3), and 8 times the MC samples doesn't help
  (0.30-0.68), but starting the later greedy steps near the best observed and already-picked points
  does (0.98-1.63). Late in a run the qEI-best next points lie near the incumbent or the batch so
  far, where 128 Sobol points rarely land.
- **With local starts for both methods, they end level at every q**, MC pending points at 0.57-0.78
  times the compute. Local starts cut the final regret 5, 15 and 7 times for MC pending points and
  3, 2 and 1.8 times for fantasy models (q = 2, 4, 8).
- **Keep the global search for the first point.** Local starts for every point (q = 1) left 3 of
  48 runs stuck in a poor region.
- **Small batches cost EIFN little.** With local starts, q = 2 and 4 end -0.21 [-0.56, +0.16] and
  +0.21 [-0.09, +0.53] log10 against sequential q = 1 with local starts, at half and a third of
  its compute (one NUTS refit per batch). q = 8, 3 batches in this budget, ends +1.22
  [+0.86, +1.57].

### BoTorch's `sample_around_best` instead of the local starts (GitHub runner)

BoTorch's initializer has an option much like the local starts. With `sample_around_best`, each
optimization adds `raw_samples` (here 128) truncated-normal perturbations of the best observed
points to its Sobol raw samples, with sd σ in units of the box width. The best points are the best
5% by the model's posterior mean, at least one, so here a single point until there are 30
([`initializers.py`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/optim/initializers.py#L1157-L1260)).
Until now the option did nothing for the network. BoTorch looks for `X_baseline` on the
acquisition function, then for the model's `train_inputs`, and finds neither. Its warning never
reaches the caller, because `gen_batch_initial_conditions` keeps only `BadInitialCandidatesWarning`
([L362-L454](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/optim/initializers.py#L362-L454)).
`NetworkQLogEI(..., X_baseline=X)` now stores the observed points, and
`FullyBayesianNetwork.posterior` gives their mixture posterior mean
([462ea23](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/462ea23c), with a test
that the raw samples include points near the best observed).

A GitHub runner ran the EIFN MC-pending arm with the option in place of the local starts. That is
BoTorch's sequential greedy with the option at every step, each batch's first point included, and
4 restarts from 128 raw samples. It used σ = 1e-3 (BoTorch's default) and σ = 0.025 (the local
starts' sd) at q = 2, 4 and 8 on seeds 0-11, from the same designs and initial NUTS fits as ORC's
runs ([`extras/mcmc_sab_hosted.sh`](extras/mcmc_sab_hosted.sh) and [`extras/mcmc_sab.py`](extras/mcmc_sab.py); every table is
in [`results/sab_tables.md`](results/sab_tables.md)). Each run pairs with ORC's local-start and
default-start runs of its seed.

![EIFN regret with sample_around_best against the local and default starts, q = 2, 4 and 8, 12 seeds](figures/mcmc_sample_around_best.png)

| q | local starts | σ = 1e-3 | σ = 0.025 | σ = 0.025 minus local starts | σ = 1e-3 minus local starts | σ = 0.025 minus σ = 1e-3 | σ = 0.025 minus default starts |
|---|---|---|---|---|---|---|---|
| 2 | 1.51e-05 | 2.07e-05 | 6.49e-06 | -0.37 [-0.80, +0.00]; p 0.10 | +0.14 [-0.26, +0.53] | **-0.50 [-0.98, -0.06]** | **-1.05 [-1.59, -0.49]** |
| 4 | 3.47e-05 | 4.39e-05 | 1.19e-05 | **-0.46 [-0.85, -0.10]**; p 0.04 | +0.10 [-0.31, +0.54] | **-0.57 [-0.98, -0.06]** | **-1.55 [-2.22, -0.89]** |
| 8 | 2.37e-04 | 3.57e-04 | 4.48e-04 | +0.28 [-0.11, +0.69]; p 0.23 | +0.18 [-0.51, +0.90] | +0.10 [-0.56, +0.76] | **-0.82 [-1.34, -0.32]** |

(Final regret, geometric mean over 12 seeds; paired log10 regret at the budget with 95% bootstrap
intervals and two-sided sign-flip p-values; bold intervals exclude 0. The default starts end at
7.28e-05, 4.18e-04 and 2.99e-03.)

- **At σ = 0.025 it ends level with the local starts:** 2.3 and 2.9 times lower at q = 2 and 4
  (lower in 8 of 12 seeds at each), 1.9 times higher at q = 8 (5 of 12). Corrected with Holm for
  the six comparisons against the local starts, none survives (p 0.50, 0.23 and 0.90).
- **BoTorch's default σ = 1e-3 is too narrow.** It is level with the local starts at every q
  (+0.10 to +0.18), but behind σ = 0.025 at q = 2 and 4 (p 0.06 and 0.05) and level at q = 8. Its
  perturbations, 0.1% of the range, start the search almost on the best observed point.
- **Both are far ahead of the default starts** at every q (Holm p 0.01-0.04), as the local starts
  are on these seeds (-0.68, -1.08 and -1.10).
- **Within a batch it finds about what the local starts find.** At one late state per seed (after
  16 evaluations), all four start methods built the next batch on one machine
  ([`extras/mcmc_sab_state.py`](extras/mcmc_sab_state.py), 18 seeds). σ = 0.025's batches have 1.06
  [1.00, 1.14], 0.88 [0.83, 0.93] and 0.96 [0.92, 1.02] times the local starts' qEI at q = 2, 4
  and 8, and σ = 1e-3's have 0.94, 0.93 and 0.96. The default starts' have 0.43, 0.31 and 0.28.
  These late states are the runner's own: the refit drifts across machines, so the run's own batch
  scores a median 15% away from ORC's record there, while at the initial fits the scores agree to
  3e-4.
- **At q = 1 it did well too** (σ = 0.025, seeds 0-9, added after the planned check; raw
  p-values). Every point is then a batch's first, so the option shapes every search, as the local
  starts did when run at every point, which left 3 of 48 runs stuck (10 seeds can't rule out a rare
  stuck run). It ended at 8.35e-06, against
  2.49e-05 for those local starts and 3.31e-05 for the default starts: -0.47 [-1.01, +0.01]
  (p 0.13, lower in 8 of 10 seeds) and -0.60 [-1.19, -0.09] (p 0.06, 7 of 10). Its 128 Sobol raw
  samples stay beside the perturbations.
- **Machines.** The `sample_around_best` runs ran on the GitHub runner and the others on ORC. Runs
  of one method on the two machines drift apart within a few batches (floating-point differences in
  the optimizer and the NUTS refits), so the pairing is by seed and initial fit, as between any two
  methods. The hosted reruns of the exact fantasy method ended level with ORC's
  ([below](#fantasy-models-conditioned-exactly-orc-48-seeds)), and the same-state check has all
  four start methods on one machine.
- **So it is worth 48 seeds on ORC, at σ = 0.025** (`--sample-around-best --sab-sigma 0.025`, the
  rest as in the local-starts arm: three runs per seed, about 17 core-hours). On 12 seeds it matches
  the local starts within the noise, using a library option in place of a helper. Only many seeds
  on one machine can say whether the q = 8 deficit is real. If it is, a likely cause is that the
  option perturbs only the best observed point, while the local starts also perturb the points
  already picked, which count for more as the batch grows.

### Fantasy models conditioned exactly (ORC, 48 seeds)

The fantasy-model columns above condition noise-free fantasies with each node's fitted noise (see
[the GPyTorch bug](#conditioning-on-noise-free-fantasies-a-gpytorch-cache-bug) below). With the
fix, a second ORC session (2026-12-13) reran the EIFN comparison with local starts at q = 2, 4
and 8 for all 48 seeds ([`orc/fixed_fantasy.sh`](orc/fixed_fantasy.sh), job 16340055). It goes
through the same code path (`orc/step3.py run --local-starts`), settings, NUTS seeds, partition
and environment lock, from the same designs and initial NUTS fits; only the conditioning differs.
Each run pairs with the first session's MC-pending and fitted-noise fantasy runs of the same seed.
Two controls reran those two arms at the new commit for seeds 0-7, and all 48 control runs picked
exactly the recorded points in every batch, so the differences come from the conditioning alone
([`extras/mcmc_fixed_fantasy.py`](extras/mcmc_fixed_fantasy.py); every table is in
[`results/fixed_fantasy_tables.md`](results/fixed_fantasy_tables.md), the session in
[`orc/RESULTS.md`](orc/RESULTS.md#eifn-fantasy-models-conditioned-exactly-second-session-48-seeds)).

![EIFN regret with the exact fantasy conditioning, q = 2, 4 and 8, 48 seeds](figures/mcmc_fixed_fantasy.png)

| q | MC pending points | fantasy, fitted noise | fantasy, exact | paired log10, pending minus exact | exact minus fitted noise | batches with two points within 0.05: pending, fitted noise, exact | compute, pending / exact |
|---|---|---|---|---|---|---|---|
| 2 | 1.82e-05 | 2.43e-05 | 3.10e-05 | -0.23 [-0.59, +0.12] | +0.11 [-0.10, +0.33] | 25, 111 and 41 of 576 | 0.76 |
| 4 | 4.82e-05 | 5.58e-05 | 2.96e-05 | +0.21 [-0.06, +0.51] | -0.28 [-0.55, +0.03] | 41, 153 and 55 of 288 | 0.59 |
| 8 | 4.90e-04 | 5.04e-04 | 2.30e-04 | **+0.33 [+0.08, +0.59]** | **-0.34 [-0.62, -0.07]** | 49, 77 and 32 of 144 | 0.53 |

(Final regret, geometric mean over 48 seeds; paired log10 regret at the budget with 95%
bootstrap intervals, so a positive "pending minus exact" favors the exact fantasy method; bold
intervals exclude 0. Compute: the time to spend the budget, one core per run.)

- **At q = 8, exactly conditioned fantasy models end ahead:** 2.1 times lower final regret than
  MC pending points (lower in 29 of 48 seeds; median per-seed difference +0.22; 5 runs above 1e-3
  against 12) and 2.2 times lower than with the fitted noise. Of its 3 batches, they are ahead
  after the first (+0.22 [+0.10, +0.35] at cost 1260) and level after the second (+0.07
  [-0.12, +0.25] at 1750).
- **At q = 4 the first rerun's lead doesn't hold.** A rerun of seeds 0-14 on a GitHub runner had
  exact fantasy models 3.4 times lower (+0.53 [+0.16, +0.90]). On ORC the same seeds give +0.47
  [+0.02, +0.92], so that was not a machine effect, but the 33 new seeds give +0.09 [-0.23, +0.44],
  and all 48 give +0.21 [-0.06, +0.51] (1.6 times).
- **At q = 2 the three end level**; MC pending points have the lowest geometric mean, with an
  interval that spans 0.
- **The fix spreads the batches out, as the tower check predicts.** Batches with two points within
  0.05 of each other fall from 111 to 41 of 576 at q = 2, from 153 to 55 of 288 at q = 4 and from
  77 to 32 of 144 at q = 8 (MC pending points: 25, 41 and 49).
- **Compute.** The exact method takes 1.3, 1.7 and 1.9 times as long as MC pending points to
  spend the budget: its acquisition takes 17.7, 57.3 and 147.6 s per batch against 4.4, 17.3 and
  59.9 s, and the NUTS refits about 40 s per batch for both. It takes about as long as the
  fitted-noise version (1.03-1.07 times).
- **Machines.** ORC's exact runs and the GitHub runner's rerun of seeds 0-14 pick identical points
  through cost 1260 in every seed, then drift apart as any two methods do from their first
  different pick: +0.10 [-0.05, +0.25] (q = 2) and +0.06 [-0.20, +0.33] (q = 4) log10 at the
  budget.

#### Correcting for the nine comparisons

The session made nine paired comparisons: three pairs of methods at each of three q. With nine,
one interval excluding 0 by chance is not unlikely. [`extras/mcmc_holm.py`](extras/mcmc_holm.py) gives each a
two-sided sign-flip permutation p-value for the mean paired difference (the statistic the intervals
are for) and adjusts the nine with Holm's step-down method
([`results/holm_tables.md`](results/holm_tables.md)):

| q | pending minus exact | exact minus fitted noise | pending minus fitted noise |
|---|---|---|---|
| 2 | -0.23 [-0.59, +0.12]; p 0.21, Holm 1 | +0.11 [-0.10, +0.33]; p 0.38, Holm 1 | -0.12 [-0.44, +0.20]; p 0.46, Holm 1 |
| 4 | +0.21 [-0.06, +0.51]; p 0.14, Holm 0.84 | -0.28 [-0.55, +0.03]; p 0.071, Holm 0.50 | -0.06 [-0.41, +0.29]; p 0.71, Holm 1 |
| 8 | +0.33 [+0.08, +0.59]; p 0.015, Holm 0.13 | -0.34 [-0.62, -0.07]; p 0.021, Holm 0.17 | -0.01 [-0.29, +0.26]; p 0.93, Holm 1 |

**None survives, so the q = 8 lead is not established.** Its Holm-adjusted p is 0.13, and its
99.44% interval (1 - 0.05/9, the Bonferroni level) is [-0.01, +0.70]. The paired t-test and the
Wilcoxon signed-rank test agree (Holm 0.13 and 0.26). It would pass only if q = 8's three
comparisons had been the whole question (Holm p 0.044), and they were not chosen in advance. The
third session tested it alone on 48 new seeds, with the test fixed in advance, and did not confirm
it ([A](#a-the-q--8-lead-on-new-seeds-not-confirmed)).

### pKGFN: MC pending points as good or better, at half the compute

pKGFN's regret is that of its recommendation, the maximizer of the final node's posterior mean.
The runs recorded it over a fixed 1024-point set whose best point has regret 0.0601, so every run
ended at that floor; [`orc/pkgfn_rec.py`](orc/pkgfn_rec.py) rebuilt each run's models exactly at 7
costs and refined the recommendation with L-BFGS-B. These are those regrets.

![pKGFN and EIFN regret against cost and q](orc/figures/orc_step3_regret_cost.png)

| q | MC pending points | fantasy models | paired log10 at 2240 | compute, pending / fantasy | median compute to within 1e-3 of f*, s (pending, fantasy) |
|---|---|---|---|---|---|
| 1 (sequential) | 3.57e-04 | | | | 430 |
| 2 | 2.58e-04 | 3.00e-04 | -0.07 [-0.20, +0.06] | 0.78 | 430, 560 |
| 4 | 2.59e-04 | 3.41e-04 | **-0.12 [-0.24, -0.02]** | 0.63 | 323, 650 |
| 8 | 4.14e-04 | 4.43e-04 | -0.03 [-0.08, +0.02] | 0.50 | 262, 573 |

(Final regret, geometric mean over 48 seeds; negative paired differences favor MC pending points.)
Below about 5e-4, pKGFN's regret mostly says whether a run found the optimum's basin: a corner
point with `x4 = -1` has regret 5.14e-4. Batches cost pKGFN little up to q = 12 (24 seeds;
[`orc/RESULTS.md`](orc/RESULTS.md#pkgfn-48-seeds)).

**Against EIFN at equal cost** (q = 1, (a) on both sides, the same 48 seeds and starting points;
EIFN scored by its best evaluated point, which a lab could act on in this noiseless problem),
pKGFN is far ahead for the first half of the budget and behind at its end: 37 times lower regret at
cost 840, 28 times at 1120 and 8 times at 1400, level at 1680, then 3.5 times higher at 1960 and
12 times at 2240 (+1.10 [+0.84, +1.34], better on 8 of 48 seeds; by arithmetic mean, which a few
high EIFN runs dominate, pKGFN still ends lower). It stalls on the plateau above: all 48 final
recommendations have `x3` on its bound and `x4` between -1 and -0.964, where the optimum has
-0.955, so pKGFN finds three of the four inputs at under half of EIFN's cost and doesn't resolve
the fourth within the budget. Whether that is its 16 candidates and 64-point inner grid or its
fewer final-node evaluations (a median of 15 against EIFN's 24) wasn't tested. With (d) on both
sides the two cross at the same place; on the 20-input Manu pKGFN (a) is ahead at every cost
and still 1.9 times lower at 2240, an interval including 0 ([the audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md),
finding 8).

**Joint and nested fantasies give the same knowledge gradient, and joint is far cheaper** (hosted,
[`batch/mcmc_batch.py kg-check`](batch/mcmc_batch.py)). On each seed's initial fit, with the best node-0
evaluation pending, the knowledge gradient of every node-0 and node-2 candidate was computed both
ways. At 64 fantasies per candidate the two estimates correlate at 0.98 (median of 12 seeds) and
pick the same candidate in 10 of 12 seeds; at the runs' 8 and 4 fantasies, 0.87 and 11 of 12. The
joint estimate took 5 s per seed against 81 s at 64 fantasies.

![Knowledge gradient from joint fantasies against nested fantasy models](figures/mcmc_kg_check.png)

### Greedy against the best batch (Wilson et al. 2018)

Sample-average qEI over fixed joint samples is monotone submodular in the batch, so the exact
greedy batch has at least `1 - 1/e = 0.632` of the best batch's qEI
([`orc/wilson.py`](orc/wilson.py), 24 seeds):

- **Exact, discrete**: greedy found the best batch in 71 of 72 cases (q = 2, 3, 4); the one miss
  is at 0.982.
- **Continuous, BoTorch's optimizer, before batch 1**: greedy is within 3% of the best batch
  found (median) and never below the bound (0 of 216), and it beats joint optimization of all q
  points at the same restarts in 15 to 23 of 24 seeds.
- **In the BO loop**, greedy fell below `1 - 1/e` of a joint batch in 115 of 576 batches at
  q = 2, 43 of 288 at q = 4 and 7 of 144 at q = 8 (default starts), mostly where qEI was small. In
  108 of the 115 (27 of 43 at q = 4) the joint batch's qEI exceeds q times the EI of greedy's
  first point, so greedy's first step, a q = 1 search, missed a better point.

![Greedy batch against the best batch](orc/figures/orc_wilson.png)

## The options inside the BO loop, and SAASBO with 20 inputs (ORC)

Step 2 compares the options on fixed models. On ORC each one drove whole runs at q = 1 (same designs
and initial fits as step 3), next to two point-estimate node GPs: (d), the element-wise median of
the same NUTS draws, and a MAP GP with the same Matern-5/2 ARD kernel, no NUTS and BoTorch's
pre-0.12 priors (Gamma(3, 6) on the lengthscales; `fit_map_node` in `orc/step3.py`). Options (b) and
(c) change only how an acquisition propagates samples, so they were run for EIFN; pKGFN's fantasies
need configurations. Final regret (geometric mean) and paired log10 regret against (a) at cost
2240:

| node GPs | EIFN, Manu (24 seeds) | pKGFN, Manu (48 seeds) | EIFN, 20 inputs (24 seeds) | pKGFN, 20 inputs (24 seeds) |
|---|---|---|---|---|
| (a) SAAS draws, aligned | 2.11e-05 | 3.57e-04 | 6.89e-04 | 3.54e-04 |
| (b) one draw per MC sample | 6.14e-05, **+0.46 [+0.15, +0.81]** | | | |
| (c) moment-matched | 4.20e-05, **+0.30 [+0.05, +0.55]** | | | |
| (d) median point estimate | 2.08e-05, -0.00 [-0.31, +0.30] | 3.84e-04, +0.03 [-0.04, +0.12] | 6.67e-04, -0.01 [-0.47, +0.46] | 4.10e-04, +0.06 [-0.07, +0.19] |
| MAP GP, pre-0.12 priors | 2.30e-05, +0.04 [-0.37, +0.47] | 6.26e-04, **+0.24 [+0.07, +0.44]** | 5.51e-03, **+0.90 [+0.28, +1.54]** | 5.58e-03, **+1.20 [+0.82, +1.59]** |

![End-to-end BO at q = 1 with each option and point estimate](orc/figures/orc_bo_options_saasbo.png)

- (b) used the same 64 MC samples as (a), one configuration each, so its acquisition saw 8 times
  fewer network samples than (a)'s; step 2's "(b) matches (a) at equal cost" would give it 512.
- (d) ended level with (a) everywhere. Midway it was 0.27 decades ahead for EIFN (cost 1260) and
  0.12 behind for pKGFN (cost 1120) on Manu. It still runs NUTS, so it saves only acquisition
  time: 0.83-0.97 times (a)'s compute.
- The 20-input Manu adds 8 irrelevant inputs to each root node ([`orc/highdim.py`](orc/highdim.py)),
  the usual SAASBO setting. There, the MAP GP with the pre-0.12 priors is 8 and 16 times worse,
  while (d) still matches (a). Those priors do badly as inputs are added, which is why BoTorch
  replaced them in 0.12. With the installed default (a lengthscale prior scaled with the
  dimension), pKGFN's MAP arm ends level with SAAS at 2240 (1.2 times, +0.07 [-0.04, +0.19]),
  after trailing it 23 times at cost 840, and EIFN's ends 4.2 times higher (+0.62 [+0.01, +1.24]).
  Every arm here searched EIFN's acquisition with the setting chosen for Manu's 4 inputs (4
  restarts from 128 raw samples). With 16 restarts from 512, EIFN's MAP arm with the default
  priors ends level with SAAS (1.2 times lower, -0.09 [-0.75, +0.57]), while the one with the
  pre-0.12 priors stays 7.6 times behind. SAAS wasn't rerun with the wider search
  ([the audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md), findings 4 and 9).

## The open questions on ORC (third session, 2026-12-15)

A third ORC session took the open questions that this note listed on 2026-12-14, in the order
Sterling gave them, each against the criterion its question stated. The tables, figures and data
are in [`orc/RESULTS.md`](orc/RESULTS.md#third-session-2026-12-15-the-open-questions); the
statistics are as before (paired log10 regret at the budget, 95% bootstrap intervals over seeds,
sign-flip p-values).

![Paired differences of the third session's comparisons](orc/figures/followup_paired.png)

### A. The q = 8 lead on new seeds: not confirmed

The test, fixed in the issue before any result came in: exact fantasy models against MC pending
points, both with local starts, EIFN at q = 8, on seeds 48-95 with fresh initial NUTS fits; one
comparison, confirmed if the 95% interval of the paired log10 difference excludes 0 on the
positive side. Result: +0.16 [-0.09, +0.41], p = 0.23, the fantasy models better on 25 of 48
seeds. On new seeds they end 1.4 times lower in geometric mean, not 2.1 times, and the interval
spans 0. Pooled with the second session's seeds (which prompted the test, so descriptive only),
+0.24 [+0.06, +0.42].

### B. Past q = 8: fantasy models lead at q = 12 and 24

The same two arms at q = 12 and 24, seeds 0-47: +0.29 [+0.08, +0.49] (p = 0.009) and +0.39
[+0.23, +0.57] (p < 0.001), 2.0 and 2.5 times lower final regret for the fantasy models, both
significant after Holm's adjustment over the two. The criterion (a lead whose interval excludes 0
at both) is met. With q = 2, 4 and 8 from the second session, the paired difference rises with q
(-0.23, +0.21, +0.33, +0.29, +0.39), as Wilson et al. (2018) found for the incremental form of qEI
against the joint one as the batch grows. The fantasy models' compute is 1.4 times the MC pending
points' at q = 12 and 0.9 times at q = 24, where the joint qLogEI over 23 pending points becomes
the dearer acquisition. A control with 4 times the MC samples (256 per configuration) closes
the gap at q = 12 (level with the fantasy models, -0.09 [-0.28, +0.11]) at 3.3 times their
compute, but not at q = 24 (+0.34 [+0.17, +0.52]), so the fantasy models are the efficient choice
for large batches either way.

### C. The LPBF network: (a) ahead of (d), and SAAS ahead of a MAP GP

[`lpbf_problem.py`](lpbf_problem.py) builds the expanded LPBF network of
[`../bofn_expanded_demo.py`](../bofn_expanded_demo.py), the newest definition of the lab's network in
the repo, from that file's own synthetic node functions: CALPHAD screening, three powder nodes,
energy delivery, scan strategy, thermal management, integration and characterization, with 13
inputs and branching. Its multi-output nodes become lists of single-output SAAS GPs with equal
`M`, 10 in all, seven levels deep, and every node's observations carry Gaussian noise of 3% of its
output range. Plain yield strength, the file's objective, was no test (the first EI step reached
its corner optimum, below the noise), so the objective is yield strength inside the file's own
process window (keyholing, balling and lack of fusion; 2.2% of the box). 16 initial evaluations
and 24 more, 48 seeds.

At q = 1, (a) ended 1.6 times lower than (d), -0.20 [-0.32, -0.09] (p = 0.002), and 4.9 times
lower than a MAP GP with BoTorch's pre-0.12 priors, -0.69 [-0.82, -0.56] (p < 0.001), on the true
value of the best evaluated point, an oracle score a lab doesn't have. On that score both gaps
hold over the last third of the run (1.5 and 4.7 times, averaged over steps 17 to 24). The
model's recommendation, the score to report on this network (below), has the same signs at 24
(-0.25 [-0.46, -0.06] and -0.58 [-0.79, -0.39]), but on it (a) over (d) is the end of a noisy
curve: 1.2 to 1.8 times over steps 20 to 24, and 1.4 times averaged over the last third, -0.15
[-0.31, +0.01] (p = 0.08). The MAP GP stays 2.9 to 4.0 times behind (a) at each of those steps.
With the installed default priors instead (a lengthscale prior scaled with the input dimension),
a MAP GP ends 2.5 times above (a) on the best evaluated point (+0.40 [+0.27, +0.53], (a) better on
40 of 48 seeds) and 2.7 times on the recommendation, and (d) ends 1.6 times below it
([the audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md), findings 4 and 10). On Manu (a) and (d) had
ended level; on this deeper, noisy network they don't, at least on the oracle score (one reading:
the spread between draws that (d) drops compounds through more nodes; see the open questions).

In batches, MC pending points ended level with fantasy models (conditioned with the fitted noise)
or ahead of them: +0.05 [-0.07, +0.18], -0.17 [-0.33, -0.03] and -0.00 [-0.13, +0.14] at q = 2, 4
and 8 (positive favors the fantasy models; q = 4's interval favors MC pending points, though not
after Holm's adjustment, p = 0.084), at 0.35 to 0.5 times their compute. Manu's q = 8 lead for the
fantasy models does not appear. The best noisy observation is a poor pick on this network (for
(a), 2.6 times the regret of the model's recommendation and 6 times that of the truly best
evaluated point): noise in the melt-pool nodes makes points just outside the window look inside
it, so report the model's recommendation.

### D. More NUTS draws: (a) and (d) still level on Manu

(a) against (d) at q = 1 with `M = 32` (warmup 256, 256 samples, thinning 8) and `M = 64` (512
samples), each cell with its own initial fits:

| problem | `M = 8` (first session) | `M = 32` | `M = 64` |
|---|---|---|---|
| Manu | -0.00 [-0.34, +0.31] | -0.20 [-0.51, +0.09] | -0.22 [-0.46, +0.03] |
| 20-input Manu | +0.01 [-0.46, +0.47] (24 seeds) | -0.16 [-0.57, +0.23] | +0.02 [-0.37, +0.43] |

(d = log10 regret (a) - log10 regret (d) at cost 2240, negative favoring (a); 48 seeds unless
noted; Holm-adjusted p over the four new cells 0.30 or more.)

No interval excludes 0, so the criterion ((a) ahead with an interval excluding 0 would retire
(d) as the fallback) is not met. Three of the four new cells lean toward (a), and at `M = 64` on
Manu the first 24 seeds alone gave -0.41 [-0.67, -0.13] before the second 24 brought it back to
-0.22. With more draws NUTS dominates a run (1,500 s of a 1,650 s run at `M = 32` on Manu), so
(d) saves 7-13% of the compute.

### E. `sample_around_best` at 48 seeds: level with the local starts or better

MC pending points with `sample_around_best` (σ = 0.025) against the first session's runs with
local starts, seeds 0-47: -0.31 [-0.62, -0.06] at q = 2 (p = 0.024), -0.27 [-0.54, +0.01] at
q = 4 (p = 0.064) and +0.01 [-0.23, +0.26] at q = 8 (p = 0.92); after Holm's adjustment over the
three, p = 0.073, 0.13 and 0.92. The q = 2 interval excludes 0 only with the 1e-6 floor the
analysis puts on regrets before taking logs, and the floor's effect is one run (seed 15 of the
local starts, which went from 2.6e-6 to 2.7e-8 at its last batch): with the regrets as recorded
it is -0.27 [-0.59, +0.04] (p = 0.09). A rank test (Wilcoxon) gives p = 0.03 with the floor and
0.05 without, and without seed 45, where the local-starts run stayed at a regret of 0.17, the
floored result is -0.22 [-0.44, -0.01] (p = 0.050). Against BoTorch's default starts it ends 4.5
to 16 times lower at every q (7 to 28 times against the like-for-like default-start runs, those on
the fixed qLogEI, tag `_logmax`). Eight local-start runs per q, rerun at this session's commit,
reproduced the first session's regret histories exactly, so the pairing across sessions holds.
The criterion as written (intervals spanning 0 at every q) is missed at q = 2 with the floor and
met without it. Either way `sample_around_best` is nowhere worse, so it can replace
`greedy_batch_local_starts`, at 1.2 to 1.5 times its compute.

Extensions, 48 seeds each: at q = 1, where the local starts are the default starts, it ended
2.1 times lower than them (-0.33 [-0.59, -0.07], p = 0.017); at q = 12 and 24 it ended level with
the local starts (-0.09 [-0.32, +0.12] and -0.09 [-0.24, +0.06]) and, like them, behind exact
fantasy models at q = 24.

## Conditioning on noise-free fantasies: a GPyTorch cache bug

PR 381's first fantasy-model method conditioned each node on noise-free fantasies with the node's
fitted noise, so its fantasy networks missed the fantasized values. Passing `noise` close to 0 to
`condition_on_observations` collapsed the variance at the fantasized point but left the mean where
it was, most visibly at the root nodes. The cause is in GPyTorch 1.15.2, the latest release:

- `DefaultPredictionStrategy.get_fantasy_strategy` computes the updated mean cache with the given
  `noise`, but stores it under the key `("mean_cache", ())`
  ([`exact_prediction_strategies.py:260`](https://github.com/cornellius-gp/gpytorch/blob/v1.15.2/gpytorch/models/exact_prediction_strategies.py#L260)).
  Predictions read `_mean_cache(nan_policy)`, keyed `("mean_cache", ("ignore",))`
  ([`:272-277`](https://github.com/cornellius-gp/gpytorch/blob/v1.15.2/gpytorch/models/exact_prediction_strategies.py#L272-L277)),
  so the stored cache is never read.
- The mean cache is then recomputed from the fantasy model's likelihood, a copy of the
  homoskedastic `GaussianLikelihood`
  ([`likelihood.py:57-58`](https://github.com/cornellius-gp/gpytorch/blob/v1.15.2/gpytorch/likelihoods/likelihood.py#L57-L58)),
  which applies the fitted noise at every point. The covariance cache, keyed without arguments, is
  read, and it uses the given `noise`.
- So with an inferred-noise likelihood (every SAAS GP, and `SingleTaskGP` without `train_Yvar`),
  `condition_on_observations(X, Y, noise=small)` returns the fitted-noise mean with the
  small-noise covariance. The miss is largest where the fitted noise is largest: here the root
  nodes, with noise draws of 0.06-0.31 in standardized units on seed 0, where the mean missed the
  fantasy by up to 0.17. Fixed-noise models (`FixedNoiseGaussianLikelihood`) are unaffected, and
  BoTorch's `fantasize()` draws noisy observations and, for inferred-noise models, conditions on
  them with the fitted noise, which is consistent. pKGFN's fantasies here are built the same way
  (`mixture_fantasy_condition`), so the bug doesn't touch them. The cache-key mismatch is GPyTorch issue
  [2669](https://github.com/cornellius-gp/gpytorch/issues/2669) (open, reported as a wasted
  computation; open fix in PR [2771](https://github.com/cornellius-gp/gpytorch/pull/2771)); the
  wrong mean under `noise` is a consequence not noted there.

It shows on a plain `SingleTaskGP` (BoTorch 0.17.2, GPyTorch 1.15.2):

```python
torch.manual_seed(0)
X = torch.rand(10, 2, dtype=torch.double)
Y = torch.sin(6 * X.sum(-1, keepdim=True))
x, y = torch.tensor([[0.5, 0.5]], dtype=torch.double), torch.tensor([[2.0]], dtype=torch.double)
gp = SingleTaskGP(X, Y)                      # inferred noise, here set to 0.2
gp.likelihood.noise = 0.2
gp.eval(); gp.posterior(x)                   # build the prediction caches
post = gp.condition_on_observations(x, y, noise=torch.full_like(y, 1e-8)).posterior(x)
# mean 0.3812, sd 6.6e-05: confidently away from 2.0. With SingleTaskGP(X, Y, train_Yvar=...): 2.0000
```

**The fix** ([`mcmc_network.condition_noiseless`](batch/mcmc_network.py)): condition with `noise` 1e-6,
then give the conditioned model a `FixedNoiseGaussianLikelihood` with one noise per point (the
fitted noise for the training data, 1e-6 for the fantasies) and rebuild its caches, so the mean
and covariance agree. `fantasize_network` uses it by default (`noise=None` restores the old
conditioning). Tests in [`batch/test_mcmc_network.py`](batch/test_mcmc_network.py): the conditioned mean
matches the exact GP formula to 1e-8, every node of a fantasy network passes through its fantasy
(the largest miss on seed 0 fell from 0.17 to 5e-5), and next to a pending point the fantasy EI
now differs from the joint qEI by `EI(x_p)`.

**With the fix, the tower property holds next to the pending point too**
([`batch/mcmc_batch.py tower-check`](batch/mcmc_batch.py), 4 seeds; table in
[`results/fixed_fantasy_tables.md`](results/fixed_fantasy_tables.md)). On each seed's initial fit,
`x_p` is the first point of the runs' first batch. For `x` at distances 0 to 0.4 from `x_p` (5
random directions each) and at 40 Sobol points, the check compares `qEI([x, x_p])` (8192 QMC
samples) minus the fantasy networks' EI at `x` (256 fantasies x 256 samples) with `EI(x_p)`. With
the fix they agree to within 0.08% of `EI(x_p)` everywhere. With the fitted-noise conditioning they
agree at the Sobol points (within 0.23%), which is why the earlier check at random points saw
nothing, but at `x_p` itself the fantasy networks still expect an improvement of 7-14% of `EI(x_p)`,
where an exactly conditioned fantasy network expects none. That spurious improvement shrinks with
distance (3% of `EI(x_p)` is left at 0.4), and it is what drew the old method's points toward
pending ones.

![Tower property next to the pending point, before and after the fix](figures/mcmc_tower_check.png)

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
  and use `NetworkQLogEI` with `greedy_batch_local_starts`, as above.
- For a cheap deterministic prediction that keeps the draws apart, use
  `propagate_mean(models, dag, active_input_indices, X, batch_ndim=1)`: configuration `c` of each
  child gets configuration `c`'s parent means, and the final node is averaged over configurations
  only at the end (`.mean(dim=-2)` of the `C x G x K` result).
- A node with several outputs, built as a list of single-output SAAS GPs (as in the expanded DAG),
  needs nothing special: each output has its own chain, so configuration `c` uses draw `c` of every
  output.

## Discussion

**The fit mattered more than how the draws are carried, because they act at different levels,
though by less than first measured.** The prior and the inference shape each node GP's fit to
little data. The MAP GP compared here has BoTorch's pre-0.12 priors, one Gamma(3, 6) lengthscale
prior for every input, which BoTorch replaced in 0.12 because it does badly as inputs are added.
On the 20-input Manu, with 8 irrelevant inputs per root node, that GP ended 8 (EIFN) and 16
(pKGFN) times higher than SAAS; with the installed default priors pKGFN's MAP arm ends level at the
end of the budget, and EIFN's 4.2 times higher, and level once its acquisition search is widened
(SAAS wasn't rerun with that search). On the LPBF network the fully Bayesian SAAS fit stays 2.5
times ahead of a MAP GP with current priors (recommendation 3). (a) and (d) share the prior and the
NUTS draws; they differ only in whether the draws' spread reaches the acquisition. Dropping it made
the output 11-13% too narrow on fixed models and moved EI's maximizer in 1 of 3 fits, but in a loop
that refits after every batch and evaluates its picks, it washed out by the budget on Manu, with 8,
32 or 64 draws. On the LPBF network, seven noisy levels deep, it did not, at least on the oracle
score: (a) ended 1.6 times lower (third session, C). How the draws are carried mattered less: (b)
and (c), better than (d) on every fixed-model measure, ended 2.9 and 2 times higher than (a). So get
the fit right first (SAAS with NUTS on the LPBF network; whether its lead there is the prior or
NUTS is open), then carry the draws with (a): it is exact and cheap at `M = 8`, while (d) still runs
NUTS and saves only acquisition time (7-15% of a run in the third session).

**The optimizer's starting points, not the batch method, made the first ORC session's EIFN gap.**
Both target the same function in expectation (the tower property), so a lasting gap points to the
optimizer. BoTorch picks its L-BFGS-B starts among 128 Sobol raw samples (BoTorch paper, appendix
F.1), so it can only start where one landed, and late in a run the best next points lie near the
incumbent and the points already picked, where few land. From the same starts L-BFGS-B moved the
pending candidate about half as far as the fantasy one, so its start mattered more: 8 times the MC
samples didn't help, local starts did, most for MC pending points (5-15 times lower final regret,
against 1.8-3). BoTorch's `sample_around_best` does the same once it can find the observed points.
Exact conditioning fixes something else: fitted-noise fantasy networks expected a
spurious improvement at each pending point (7-14% of `EI(x_p)`), drawing later picks toward it. MC
pending points tied that version at every q, so the fix changed the picture, and its effect grows
with q (exact minus fitted noise: +0.11, -0.28 and -0.34 at q = 2, 4 and 8) as more of each batch is
placed on fantasy networks: one point of two at q = 2, seven of eight at q = 8, each batch a third
of the budget. The q = 4 and 8 effects are close; only q = 8's interval excludes 0, and not after
correcting for the nine comparisons. The third session put the q = 8 effect at +0.16 on new seeds
(A) and found it growing past q = 8: +0.29 at q = 12 and +0.39 at q = 24 (B), the larger the batch,
the more of it rests on the conditioning.

**Against BoTorch, Wilson et al. and appendix F.2.** (a) is BoTorch's reduction for one SAAS model
carried through the network: the draw index becomes a configuration shared by every node, and the
utility is averaged over configurations and MC samples at the end, with equal weights, which are
exact for EIFN's per-configuration fantasies but not for pKGFN's mixture fantasies (see the
caveats). With no `fantasize()` for SAAS, BoTorch's batch route is MC pending points; fantasy models
needed custom per-draw conditioning (`fantasize_network`), which hit a GPyTorch cache bug. Wilson et
al. (2018) show that sample-average qEI is submodular, so greedy gets at least `1 - 1/e` of the best
batch on a finite candidate set; here it found the best in 71 of 72 cases, and its loop shortfalls
came from the continuous inner search, outside the bound. Their incremental form of qEI, one-point
EIs summed over fantasy states, is the tower property, and they found it gaining on the joint form
(MC pending points here) as `q x d` grows; here exact fantasy models pull ahead from q = 8 on,
significantly at q = 12 and 24 (third session, B).
Appendix F.2 of the BoTorch paper, which Max Balandat pointed to in meta/Ax issue 778 as BoTorch's
usual alternative to fantasy models, builds batches by sequential greedy with MC pending points,
calls per-outcome fantasy models costly, and says greedy may beat joint optimization since each step
is a smaller, simpler problem. The runs agree on cost (MC pending points took 0.5-0.8 times the
compute) and on greedy against joint (better in 15 to 23 of 24 seeds), with two qualifications: late
in a run a step is smaller but not simpler, as its optimum sits where the default starts rarely
land, and for EIFN batches of 12 or more the fantasy models pay off (at q = 24 they are also the
cheaper of the two).

## Caveats

- **pKGFN on the LPBF network searched less hard than EIFN** (written down on 2026-12-25 before any
  check, and checked in PR 468 the same day: [`orc/RESULTS.md`](orc/RESULTS.md#pr-468s-check-2026-12-25-pkgfns-candidate-search-and-random-search)). EIFN picks
  each point with BoTorch's `optimize_acqf` over all 13 inputs (128 Sobol raw samples plus 128
  `sample_around_best` perturbations, then L-BFGS-B from 4 restarts). pKGFN
  ([`pkgfn_lpbf.py`](pkgfn_lpbf.py), `pkgfn_step`) scores at most 16 candidates per evaluation
  group (`group_candidates`: 8 Sobol inputs on random parent records, 8 near the recommendation on
  the 4 best-scoring parents) and takes the argmax, with no gradient step. At 9 states rebuilt from
  the stored runs (seeds 0, 3 and 6 at 1, 12 and 22 full evaluations), a full search
  ([`pkgfn_search.py`](orc/pkgfn_search.py): every eligible parent, inputs refined with L-BFGS-B)
  raised a group's best knowledge gradient per dollar a median 1.5 to 3.1 times in sample. It changed
  the chosen parent or inputs at 8 states and the chosen group at 3, 2 of them also out of sample.
  It never brought atomization within 2 times of the chosen group out of sample. These are values
  of the logged knowledge gradient, which off the single tracks is mostly a drift (recommendation
  9), so they show what the rule would choose, not what an atomization is worth. So the 99% holds
  in substance, and on this problem it is the right choice (recommendation 9), but whether the
  lead over EIFN depends on the search is untested; that would need whole runs with the full
  search on many seeds. By a rule fixed before the later states came in,
  the choices didn't change enough to propose them, though narrowly for the chosen group: one of two
  extra late states, outside the rule, also changed it both ways. The same check ran the
  random-search arm that was missing (recommendation 9).
- **EIFN's acquisition search was set for Manu's 4 inputs** (4 restarts from 128 raw samples)
  and kept for the 20-input Manu and the LPBF network's 13 inputs. On the 20-input Manu, 16
  restarts from 512 lowered the final regret of the MAP arm with current priors 5 times, enough to
  bring it level with SAAS; on the LPBF network the MAP arm showed no gain from it (20 seeds), and
  the `sample_around_best` arm issue 464 compares with was steady at every state checked. No SAAS
  arm was rerun with the wider search ([the audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md),
  finding 9).
- **Both arms of issue 464 recommend on the violating side of the keyholing limit.** The refined
  recommendation maximizes a plug-in objective (posterior means through the network, then the
  window), which picks the place where the modeled limit is most optimistic. Taking the window in
  expectation over the width and depth posterior, as pKGFN's knowledge gradient already does,
  lowered both arms' regret about 1.4 times on 37 refit seeds and left pKGFN's lead where it was
  (finding 2 of the audit).
- **Two benchmarks, most results on one.** Manu has 4 nodes with one or two inputs each (20
  inputs in the SAASBO variant), noiseless node functions, and `M = 8` NUTS draws per node, kept
  small (128 to 256 warmup steps; D adds 32 and 64). The third session added the lab's LPBF
  network (10 noisy nodes, 13 inputs, seven levels deep), where only EIFN ran: (a), (d) and a MAP
  GP at q = 1, and MC pending points against fantasy models at q = 2, 4 and 8; issue 464's session
  added pKGFN there, (a) and (d) at q = 1, to the full budget of 24 full evaluations.
  The scaling cells, the Wilson check and items A, B, D and E are on Manu only. The bias of (c) and (d) on
  fixed models depends on how non-Gaussian the outputs are and how spread the hyperparameter draws
  are; both grow with fewer data (compare `n_init = 8` and `16` in step 2).
- **The LPBF network's node functions are synthetic** (the smooth sigmoids of
  `bofn_expanded_demo.py`, not fits to lab data), and its noise (3% of each node's output range)
  and objective (yield strength inside the file's process window, an exact penalty) are the third
  session's choices. Plain yield strength was no test: the first EI step solved it. Its fantasies
  are noise-free draws conditioned with each node's fitted noise, the right model for noisy
  observations. Its regret is reported both for the truly best evaluated point (an oracle a lab
  does not have) and for the model's recommendation.
- **The local starts are one untuned heuristic** (16 perturbations, sd 2.5% of the range, of the 4
  best observed and the picked points; the best 4 of them and 128 Sobol points as restarts).
  BoTorch's `sample_around_best` at σ = 0.025 matched or beat them at 48 seeds on ORC, paired
  across sessions after a control reproduced the local-start runs exactly
  ([E](#e-sample_around_best-at-48-seeds-level-with-the-local-starts-or-better)).
- **The first ORC session's fantasy-model runs used the fitted-noise conditioning;** the exact
  conditioning is the second session (above). Its q = 8 lead does not survive Holm's correction
  for the nine paired comparisons there (adjusted p = 0.13), was not confirmed on new seeds (A),
  and the q = 4 lead seen at 15 seeds shrank at 48. Past q = 8 the lead is established (B), on
  Manu.
- **Draw every node's QMC normals from one Sobol sequence.** Index-paired draws from separately
  seeded scrambled Sobol sequences are strongly correlated: the first coordinates of two sequences
  with random seeds have |corr| of about 0.65 (median of 200 seed pairs) at 8, 64 and 256 points
  alike, against 0.17, 0.013 and 0.004 for two coordinates of one sequence; two default
  `SobolQMCNormalSampler`s give 0.63
  ([`results/mcmc_batch/sobol_pairing.json`](results/mcmc_batch/sobol_pairing.json)). The first
  pKGFN batch code here used one sampler per node, and its joint and nested knowledge gradients
  disagreed on some seeds even at 64 fantasies (correlation -0.5 on seed 0) until all nodes'
  normals came from one sequence (0.98).
- **Aligned pairing needs equal `M` at every node** (`configuration_indices` raises otherwise). Fit
  every node with the same `num_samples` and `thinning`, or subsample the larger chains. With few
  draws the pairing itself adds variance: at `n_init = 8`, (a) sits slightly above the noise floor
  (W1/sd 0.023 vs. 0.014).
- **Draws are weighted equally** and fantasies do not reweight them (BoTorch does the same). For
  the knowledge gradient this means the mixture posterior mean is not a martingale under the
  fantasy distribution, so a knowledge gradient can come out negative; some do in the KG check,
  for both estimators. Weighting configuration `c` by the likelihood of the fantasy under `c`
  would remove that bias; it is not done here. On the LPBF network, this and the plug-in means
  through the network give each candidate's knowledge gradient a drift with a fixed sign (the
  change in the current recommendation's value under the fantasies), and for every group but the
  single tracks the drift is most of the value. Ranking by the gain alone (how much a fantasy
  improves on the current recommendation, which is never negative) would remove it; that isn't
  done either ([the audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md), finding 3).
- **pKGFN here is a simplified port**: discrete candidates (16 per node), a 64-point grid for the
  inner maximum, plug-in means through the network for the inner value, and mixture fantasies
  (BoTorch has no reference implementation, because SAAS models cannot fantasize). In its
  fantasy-model method the 4 pending fantasies use configurations 0 to 3 only, and candidate sets
  and fantasy normals repeat across batches; neither changes a result within a batch. It is
  written for Manu's network; [`pkgfn_lpbf.py`](pkgfn_lpbf.py) (issue 464) reuses its knowledge
  gradient for the LPBF network, with evaluation groups, lineages and 16 candidates per group.
- **Compute times** are one core per run on ORC (AMD EPYC 7763) and 2 threads on a GitHub runner
  for the hosted runs; compare them within a machine. Issue 464's pKGFN (a) runs used 2 threads,
  and its (d) and EIFN runs 1, so their wall-clock ratios understate (a)'s compute about 2 times.
  NUTS draws depend on the thread count, so a rerun or rebuilt state must use the run's. In the third session two to six runs shared
  a Slurm task, each on its own core, so its times compare best within a task. Function evaluations cost nothing here, so
  batches gain compute only from refitting NUTS once per batch.
- **Intervals** are 95% percentile bootstraps over seeds, one comparison at a time. The second
  session's nine comparisons are corrected for their number
  ([Holm](#correcting-for-the-nine-comparisons)); the third session's within each item (B over
  its two q, C over its comparisons, D over its `M > 8` cells, E over its three q), and A's single
  comparison was fixed in advance.
- **Superseded hosted runs.** The first step 3 runs on the GitHub runner (12 seeds, q = 3,
  BoTorch's default starts, the old qLogEI and fantasy conditioning) are kept in
  [`results/mcmc_batch/`](results/mcmc_batch/) with their figures (`figures/mcmc_batch_regret.png`,
  `figures/mcmc_wilson_ratio.png`); ORC's 48-seed runs replace their numbers.
- **Bugs found along the way and fixed in this PR**: the issue 104 extra dimension (`rsample()`'s
  default sample shape in `partial_kgfn.py`); the double input transform in
  `GaussianProcessNetwork.condition_on_observations`; `NetworkQLogEI` smoothing the batch maximum in
  output units, where BoTorch's qLogEI smooths it in log space (it rewarded matching a pending
  point; `test_duplicating_a_pending_point_adds_nothing`); and the fantasy conditioning above. The
  base-sample path of `MultivariateNormalNetwork` (raises at the root, ignores base samples below
  it) is not fixed, since `mcmc_network.propagate` replaces it.

## Open questions

Answered by the third ORC session (2026-12-15; [above](#the-open-questions-on-orc-third-session-2026-12-15)):

- **Does the q = 8 lead of exact fantasy models hold on new seeds?** Not as large as it first
  looked: +0.16 [-0.09, +0.41] on seeds 48-95 with the test fixed in advance, so not confirmed.
- **Do fantasy models keep gaining past q = 8?** Yes: 2.0 and 2.5 times lower final regret at
  q = 12 and 24, both intervals excluding 0, which makes them the EIFN choice for large batches.
- **Do the results hold on a deeper network with noisy nodes?** Mostly. On the lab's LPBF
  network (10 noisy nodes, synthetic functions) the fully Bayesian SAAS fit beat a MAP GP (4.9
  times against BoTorch's pre-0.12 priors, 2.5 times against the current default) and MC pending
  points matched fantasy models at q = 2, 4 and 8 for less compute, as on Manu; (a) beat (d) on
  the oracle score, where on Manu they had tied, so the network's depth and noise strengthen
  recommendation 1.
  Batches past 8 and pKGFN were not run there.
- **Does (d) still tie (a) with more NUTS draws?** No interval excludes 0 at `M = 32` or 64 on either Manu variant
  (48 seeds each), so D alone does not retire (d). But (a) ended ahead on the LPBF network (C),
  and (d) saves only 7-15% of a run's compute, so it is now a fallback only where (a)'s
  acquisition limits a run.
- **Can `sample_around_best` replace `greedy_batch_local_starts`?** Yes: at 48 seeds it is better
  at q = 1, level at q = 4 to 24, and better or level at q = 2 depending on the 1e-6 regret floor,
  at 1.2 to 1.5 times the compute.

Answered by issue 464's ORC sessions (2026-12-16, 2026-12-17, 2026-12-20 and 2026-12-23;
[`orc/RESULTS.md`](orc/RESULTS.md#issue-464-2026-12-16-pkgfn-on-the-labs-lpbf-network)):

- **Do partial evaluations pay off on the lab's network?** Yes, from about 12 full evaluations
  on, most at about two thirds of the budget, by measuring the melt pool more often; part of the
  lead may be the powder EIFN buys at every evaluation. pKGFN for the LPBF network
  ([`pkgfn_lpbf.py`](pkgfn_lpbf.py): evaluation groups that return several outputs, downstream
  candidates built only from jointly observed parent outputs, the atomization cost shared by the
  three powder measurements, the window in expectation inside the inner maximum) ran against
  EIFN at equal cost from C's design and fits, 48 seeds, to the full budget of 24 full
  evaluations. pKGFN (a)'s refined recommendation had 1.7 times lower regret than EIFN's after 2
  full evaluations' worth of cost (p = 0.006), and its lead was largest at 16: 1.9 times (-0.28
  [-0.43, -0.13], p < 0.001), and 1.9 times by C's rule (p = 0.001). By C's rule, which
  recommends only from Sobol points and completed points, EIFN led over the first 5, since pKGFN
  completes almost nothing early. That rule's grid can't credit pKGFN so early (no point of it
  scores below 1.06e-2), and with each arm on the rule that suits it the two were level over the
  first 6, so the early lead is not established; from about 12 on pKGFN leads by either rule,
  against either EIFN arm. Over the last 8 full evaluations EIFN closed about a third of the gap,
  on all 48 seeds: at 24, (a) was 1.5 times lower than EIFN with `sample_around_best` (-0.19
  [-0.34, -0.05], p = 0.015; by C's rule 1.6 times, -0.20 [-0.34, -0.06], p = 0.007) and 1.3 times
  lower than C's EIFN runs, the baseline issue 464's request named (C's rule, -0.12 [-0.31,
  +0.06], p = 0.21), and the per-seed change from 16, +0.09 [-0.03, +0.21], has an interval
  reaching 0. (d) was 1.2 times lower refined (-0.09 [-0.24, +0.06]) and 1.6 times by C's rule
  (-0.20 [-0.35, -0.04], p = 0.015), on 47 seeds. (d) ran level with (a) from 4 to 16 at a quarter
  of the wall-clock compute (an eighth in core-seconds) and fell a little behind it over the last
  third. Over the whole run, 99% of the compositions pKGFN screened stopped at CALPHAD. The 1% it
  atomized (56 of 6100 for (a), in 34 of its 48 runs; 39 of 4197 for (d)) came mostly after 8 full
  evaluations (the median after 16.7 and 18.0), and 3 and 7 of them reached a tensile test. That
  is the right choice on this problem: composition and powder barely affect the outcome (the best
  of a seed's design powders is within 0.4e-3 of the optimum, and the powder accounts for 8% of
  either arm's final regret), so it can't test staged screening. The lead comes from 4.3 times the
  melt-pool measurements at equal cost (recommendation 9). A 10 times cheaper atomization ($20)
  gave more powders early (26 instead of 1) and the same regret, so the shared cost does not
  drive it.
- **How far does a pKGFN step's peak memory grow?** With `--chunk 2` and the allocator settings,
  the 25 full-budget (a) runs that finished first peaked at 9.7 to 16.0 GiB (8.9 to 20.4 GiB by
  Slurm's count, with the died runs), and the 23 resumed runs at 11.7 to 24.1 GiB, so 32 GB was
  enough; (d) peaked at 4.0 to 10.6 GiB. PR 468 found the main cause: with the knowledge
  gradient's batched inputs, GPyTorch's fast predictive variance copies each node's cached factor
  to the whole batch (257 × 8 × 8 copies of a 157 × 157 matrix late in a run, 3.2 GB per call),
  and autograd keeps the copy. Its same-state checks compute values one inner point at a time and
  gradients in GPyTorch's lazy layout, which gives the same values and peaks at about 3 GB there
  ([`orc/pkgfn_search.py`](orc/pkgfn_search.py); `pkgfn_lpbf.py` is unchanged).
- **Does a higher-fidelity knowledge gradient change pKGFN's choices or regret?** Its choices,
  yes; its regret, no. A probe reran pKGFN (a) from the same state as the full-budget runs with
  32 fantasies (8 seeds), 1025 inner points (8 seeds) or both (4 seeds), instead of 8 and 257
  ([`orc/RESULTS.md`](orc/RESULTS.md#a-higher-fidelity-knowledge-gradient-the-probe-2026-12-17)).
  Its tasks died after about 2 h at ORC's `/nobackup` file quota, so it covers 0.7 to 3.5 full
  evaluations. More fidelity changed which near-tied candidate won from about the second step.
  Neither arm atomized a powder, but the mix of steps moved: with 32 fantasies it chose 159
  CALPHAD steps where the base runs chose 110 over the same cost. The refined regret's mean paired difference changed sign from one budget to
  the next (32 fantasies: +0.08, +0.29 and -0.14 at 1, 1.5 and 2 full evaluations; 1025 inner
  points: -0.19, +0.01 and -0.01), and the seeds split about evenly. The acquisition took 3.5
  times as long (10.6 times with both). With 4 to 8 seeds over at most 2 full evaluations, the
  probe couldn't have shown a change in regret under about 2 times, so keeping 8 fantasies and
  257 inner points is a cost decision, not a finding that more wouldn't help. A 48-seed array
  would need 8 threads, chunk 2 and 128 GB per task for 20 to 50 h (8,000 to 19,000 core-hours)
  and would resolve effects of about 0.1 to 0.2 in log10 regret. It isn't proposed: pKGFN rarely
  atomizing is the right choice on this problem, and the drift in the knowledge gradient
  (caveats) is the more direct thing to fix.
- **Is a pKGFN run resumed from its log the run that died?** Yes. A run is a deterministic
  function of its seed and settings on ORC's zen3 nodes. The 23 died (a) seeds, run again from
  the start, repeated their died logs exactly for all 2,215 steps they made (83 to 114 each)
  before they too died at the `/nobackup` quota, and a resumed run checks every repeated step
  against its log. 16576486 resumed all 23 from their logs: each repeated its whole log exactly
  (7,665 steps in all), then finished the budget.
- **Does the lead hold over the last 8 full evaluations on all 48 (a) seeds?** Yes: over budgets
  12 to 24 against either EIFN arm, and at 24 by 1.5 times against EIFN with `sample_around_best`
  and 1.3 times against C's EIFN runs, an interval reaching 0 (above). Until 16576486 finished the 23 seeds that died at ORC's file quotas, the comparison at
  24 covered the 25 that had finished, the easier seeds for every arm, which put the lead at 1.4
  times and EIFN's closing at about 60%; on all 48 it is about a third.
- **Does pKGFN's result depend on its candidate search, and how does random search do?** (PR 468,
  2026-12-25, [`orc/RESULTS.md`](orc/RESULTS.md#pr-468s-check-2026-12-25-pkgfns-candidate-search-and-random-search)). Random search barely improves on the design's own
  recommendation (refined regret 0.024 to 0.018 over 24 full evaluations); pKGFN (a) ends 5.0
  times below it (6.0 by C's rule, lower on 47 of 48 seeds) and EIFN 3.3 times. A full candidate
  search changes pKGFN's choices at most saved states but leaves atomization far from being chosen
  (caveats), so the 99% of screened compositions that stop at CALPHAD is not an artifact of the 16
  candidates; a rough extrapolation puts it at 97 to 99% with the full search. On this problem
  that is the right choice.

Still open:

- **Would a full candidate search change pKGFN's lead over EIFN?** Its choices change (above),
  but nothing here measures the effect on regret: that needs whole runs with the full search
  ([`orc/pkgfn_search.py`](orc/pkgfn_search.py) `run`) on many seeds. PR 468 didn't propose them,
  since by the rule it fixed beforehand the choices didn't change materially (the group criterion
  narrowly), and a step of the full search costs about 9 times the 16 candidates' acquisition time
  early in a run.
- **Does pKGFN's lead survive an EIFN that reuses powder?** Answered by PR 468 on the 48 seeds
  (recommendation 9, [`orc/RESULTS.md`](orc/RESULTS.md#pr-468s-reuse-arms-2026-12-27-eifn-that-prints-on-powders-it-already-has)): about half of it does, all of it in
  the last third of the budget, where EIFN that prints only on the design powders stops improving
  while pKGFN keeps going. An EIFN that may also make new powders rarely does, and does no better.
  Why the reuse arms stall there is open.
- **Staged screening on a problem where composition matters, and real CALPHAD data.** On this
  network the best design powder is already within 0.4e-3 of the optimum, so screening has nothing
  to win. Testing it needs a network on which the regret left with the best starting powder is
  larger than what the methods reach, then the same two arms; and whether real CALPHAD results are
  worth more per dollar than the demo file's synthetic ones.
- **A recommendation rule with a margin on the window.** Both arms recommend on the violating side
  of the keyholing limit; taking the window in expectation lowered both arms' regret about 1.4
  times on 37 refit seeds and left pKGFN's lead where it was (caveats). Rescoring every stored run
  both ways would settle it for the 48 seeds.
- **Why does pKGFN on Manu stall one input short of the optimum?** It is far ahead of EIFN for the
  first half of the budget and 12 times behind at its end (Step 3). Running Manu's pKGFN with the
  LPBF version's inner set (local candidates and the recommendation) on the 48 seeds would tell
  whether its 16 candidates and 64-point grid are the cause.
- **Does SAAS keep a lead on the 20-input Manu when both arms search more widely?** With a wider
  acquisition search a MAP GP with current priors ends level with SAAS as published, but no SAAS
  arm was rerun with the same search.
- **Why does (a) pull ahead of (d) on the LPBF network but not on Manu at `M = 8`?** Depth and
  noise both differ. Settled by step 2's fixed-model comparison on the LPBF network (how much
  narrower (d)'s final output is than (a)'s, against 11-13% on Manu), and by (a) against (d) at
  q = 1 on the same network without noise: a gap that persists without noise would point to
  depth. Cost: hosted for step 2; ORC, 48 seeds, for the noiseless runs.
- **Why do MC pending points stay behind at q = 24 with 4 times the samples?** At q = 12 the
  256-sample runs caught up with the fantasy models; at q = 24 they did not. Settled by the
  first session's same-state check at q = 24 (the qEI of both methods' first batch under one
  model, with 64, 256 and 1024 samples). Low priority: the fantasy models are the cheaper choice
  there anyway.

## Reproducing

Everything hosted reruns from the repo root; ORC's jobs, their settings and the data are in
[`orc/RESULTS.md`](orc/RESULTS.md#files-and-reproduction).

```bash
# step 2, the knowledge-gradient and Sobol checks, and their figures
python -m benchmarks.partial_kgfn.batch.mcmc_compare fit && python -m benchmarks.partial_kgfn.batch.mcmc_compare compare
python -m benchmarks.partial_kgfn.batch.mcmc_compare scaling --draws 4 8 16 32 64 --nodes 1 2 3 4 6 8 --max-outer 4096
python -m benchmarks.partial_kgfn.batch.mcmc_batch kg-check && python -m benchmarks.partial_kgfn.batch.mcmc_batch sobol-check
python -m benchmarks.partial_kgfn.extras.mcmc_plots
# the fantasy conditioning: tower check and timing on the initial fits
python -m benchmarks.partial_kgfn.batch.mcmc_batch tower-check --seeds 0 1 2 3
python -m benchmarks.partial_kgfn.batch.mcmc_batch fantasy-timing --seeds 0 1 2 3
# the hosted rerun (seeds 0-14, q = 2 and 4) reads the committed initial fits and optimum from its output folder
R=benchmarks/partial_kgfn/results/mcmc_batch/fixed_fantasy
mkdir -p $R/init && cp benchmarks/partial_kgfn/results/mcmc_batch/init/seed*.json benchmarks/partial_kgfn/orc/results/step3/init/seed*.json $R/init/
cp benchmarks/partial_kgfn/orc/results/step3/optimum.json $R/
python -m benchmarks.partial_kgfn.orc.step3 run --out $R --family eifn --method fantasy --q 2 --seed 0 \
    --local-starts --no-wilson --tag _local          # each q in 2 4 and seed
python -m benchmarks.partial_kgfn.extras.mcmc_fixed_fantasy
python -m benchmarks.partial_kgfn.extras.mcmc_holm          # Holm's adjustment of the nine comparisons
# sample_around_best: runs paired with ORC's (QS="1" for q = 1), the same-state check, the analysis
ARM="--sample-around-best --sab-sigma 0.025" TAG=_sab_s025 SEEDS="0 1 2" bash benchmarks/partial_kgfn/extras/mcmc_sab_hosted.sh
MODE=state SEEDS="0 1 2" bash benchmarks/partial_kgfn/extras/mcmc_sab_hosted.sh
python -m benchmarks.partial_kgfn.extras.mcmc_sab
# the third ORC session: the LPBF network's tests and optimum, and the analysis of the fetched runs
python -m pytest benchmarks/partial_kgfn/test_lpbf_problem.py
python -c "from benchmarks.partial_kgfn.lpbf_problem import lpbf_optimum; print(lpbf_optimum()['f'])"   # 0.7282
python -m benchmarks.partial_kgfn.orc.followup_analyze
python -m pytest benchmarks/partial_kgfn/batch/test_mcmc_network.py benchmarks/partial_kgfn/port/test_gp_network_fixes.py
# issue 464: pKGFN on the LPBF network, its tests, and the analysis of the fetched runs
python -m pytest benchmarks/partial_kgfn/test_pkgfn_lpbf.py
python -m benchmarks.partial_kgfn.orc.pkgfn_analyze
```

`--fantasy-noise fitted` reproduces the old conditioning. On ORC,
[`orc/fixed_fantasy.sh`](orc/fixed_fantasy.sh) runs the exact method for all 48 seeds at q = 2, 4
and 8 (with `REPRO_SEEDS=0-7`, also the two controls; its header has the commands), and
[`orc/fetch_fixed_fantasy.sh`](orc/fetch_fixed_fantasy.sh) brings the results back into
[`orc/results_fixed_fantasy/`](orc/results_fixed_fantasy/) with every file's sha256.
`mcmc_fixed_fantasy.py` then reads both sessions and the hosted rerun. The third session's
arrays are submitted by [`orc/followup.sh`](orc/followup.sh) (its header has the commands) and
brought back into [`orc/results_followup/`](orc/results_followup/) by
[`orc/fetch_followup.sh`](orc/fetch_followup.sh). The data of all three ORC sessions and the
hosted batch runs are bundled for Zenodo by [`orc/zenodo/`](orc/zenodo/) and published at
[10.5281/zenodo.25142878](https://doi.org/10.5281/zenodo.25142878), the concept DOI, which
resolves to the latest version. Version 2 (2026-12-16) added the third session's bundle
([`orc/RESULTS.md`](orc/RESULTS.md#zenodo)).

## References

- Balandat et al. (2020), BoTorch, NeurIPS, [arXiv:1910.06403](https://arxiv.org/abs/1910.06403), Appendices F.1 and F.2.
- Max Balandat on sequential greedy and MC pending points, [meta/Ax issue 778](https://github.com/meta/Ax/issues/778#issuecomment-1013954552).
- Wilson, Hutter and Deisenroth (2018), Maximizing acquisition functions for Bayesian optimization, NeurIPS, [arXiv:1805.10196](https://arxiv.org/abs/1805.10196).
- Eriksson and Jankowiak (2021), High-dimensional Bayesian optimization with sparse axis-aligned subspaces (SAASBO), UAI, [arXiv:2103.00349](https://arxiv.org/abs/2103.00349).
- Astudillo and Frazier (2021), Bayesian optimization of function networks, NeurIPS, [arXiv:2112.15311](https://arxiv.org/abs/2112.15311).
- Buathong et al. (2024), Bayesian optimization of function networks with partial evaluations, ICML, [arXiv:2311.02146](https://arxiv.org/abs/2311.02146).
- GPyTorch issue [2669](https://github.com/cornellius-gp/gpytorch/issues/2669), "`mean_cache` not attached with correct `args` in `get_fantasy_model`", and PR [2771](https://github.com/cornellius-gp/gpytorch/pull/2771).
