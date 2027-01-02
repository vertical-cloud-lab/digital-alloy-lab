# ORC results for issue 343: batches, scaling and the Wilson check at full scale

> **Note (2027-01-02, CALPHAD's role).** The LPBF benchmark treats CALPHAD as the network's first step,
> a $1 noisy experiment with its own GPs, as `bofn_expanded_demo.py` does. That isn't how the lab
> means to use it. CALPHAD is a calculation, so its outputs are meant to be contextual features:
> known for any composition, and given to the later nodes along with the composition. "Screened with
> CALPHAD" and "stopped at CALPHAD" describe this benchmark's setup, not the planned workflow. The
> results stay as they are, and whether the setup affected their conclusions hasn't been tested yet.
> The next benchmark uses CALPHAD as features
> ([decision](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/464#issuecomment-8305768121)).

> **Update (2027-01-02, PR 468's fixes).** The runs here used the code before three small fixes:
> EIFN's refined recommendation now also starts from the last one, as pKGFN's does; the `reuse`
> and `choice` arms' incumbent uses each observed point's measured D50 and apparent density, as
> their search does; and pKGFN stops when the step it chose costs more than what is left, where it
> used to pass the budget by up to one group's cost. The stored results stay as they are, and
> `7cdb8e8e` is the last commit that reproduces them all. [`fix_check/`](fix_check/) shows what
> each fix changes on saved states. The regret tables below never counted the step past the budget,
> so the third fix changes none of them. The spend table ("Where pKGFN spends its budget") does
> count it: each run that passed the budget would lose its last step, at most 0.65 of an evaluation
> per run in any group (single tracks, in (d)).

> **Update (2026-12-27, PR 468's reuse arms).** Every EIFN evaluation here makes a new
> composition and powder, which this problem doesn't reward, so PR 468 ran EIFN that prints on
> powders it already has, on the 48 seeds and at equal spend. **About half of pKGFN's lead is
> left.** Over 12 to 24 full evaluations, pKGFN (a)'s regret is 1.35 times lower than that of an
> EIFN that prints only on the seed's 16 design powders (refined, -0.13 [-0.26, -0.01], p = 0.04),
> against 1.73 times lower than the stored EIFN's. That is 55% of the lead in log regret (42% by
> C's rule, where the interval reaches 0). All of it is at the end of the budget: reuse-only EIFN
> is level with pKGFN (a) at 12 and 16, then stops improving, and is 1.7 and 1.55 times behind at
> 20 and 24. So partial evaluations still pay off beyond reusing powder, but narrowly.
> An EIFN that chooses between reusing a powder and making a new one, by expected improvement
> per dollar, made a new powder in 71 of its 1,565 evaluations and came out level with reuse
> only; pKGFN (a) is 1.36 times lower than it (-0.13 [-0.27, -0.003], p = 0.06).
> The unmodified stored arm repeats its stored seeds bit for bit on ORC
> ([PR 468's reuse arms](#pr-468s-reuse-arms-2026-12-27-eifn-that-prints-on-powders-it-already-has)).

> **Update (2026-12-26, corrected from the
> [audit at `645d0ad`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md)).** The audit
> found no number miscomputed but several readings that don't hold, and those sentences are fixed
> in place. The MAP GP baseline has BoTorch's pre-0.12 priors: with current priors SAAS leads it by
> 2.5 times on the LPBF network, not 4.9, and by little or nothing at the end of the 20-input
> Manu's budget. pKGFN's lead over EIFN holds from about 12 full evaluations on; at 24 it is 1.5
> times against EIFN with `sample_around_best` and 1.3 times against C's runs, the baseline the
> request named. It comes from more melt-pool measurements at equal cost, and EIFN pays for a new
> powder at every evaluation, which this problem doesn't reward; an EIFN arm that reuses powder is
> being set up. The 99% of screens that stop at CALPHAD is the right choice here, since
> composition and powder barely affect the outcome, so the one-step-rule explanation and the call
> for a multi-step rule are gone. Also corrected: the knowledge gradient by group (off the single
> tracks, mostly a drift), the probe (it couldn't have shown a change under about 2 times), items
> C (an oracle score) and E (the regret floor at q = 2), the compute ratios (wall-clock, with (a)
> on 2 threads), and pKGFN against EIFN on Manu, now given by cost.

> **Update (2026-12-25, PR 468's check of the two gaps).** Random search, missing until now, barely
> improves on the design's own recommendation: at 24 full evaluations pKGFN (a)'s regret is 5.0
> times lower than random search's (lower on 40 of 48 seeds; 6.0 times and 47 of 48 by C's rule),
> and EIFN's 3.3 times. A full candidate search for pKGFN (every eligible parent, inputs refined
> with L-BFGS-B), at 9 states rebuilt from the stored runs, changed the chosen parent or inputs at
> 8 and the chosen group at 3 (2 of them also out of sample), and never brought atomization within
> 2 times of the chosen group out of sample. So **the 99% of screened compositions that stop at
> CALPHAD holds in substance** (97 to 99% by a rough extrapolation; on this problem it is the right
> choice, per the update above), and **pKGFN's lead over EIFN
> stands as measured but can't be settled for a stronger search** without whole runs on many
> seeds. By the rule fixed before the later states came in, the choices didn't change materially
> (the group criterion only narrowly: an extra late state also changed the group both ways),
> so no 48-seed rerun is proposed ([PR 468's check](#pr-468s-check-2026-12-25-pkgfns-candidate-search-and-random-search)).
> The check also found why late pKGFN steps took so much memory: GPyTorch's fast predictive
> variance copied each node's cached factor to the whole batch of inputs.

> **Update (2026-12-25, two gaps in issue 464's comparison, written down before checking
> them).** pKGFN scored at most 16 candidates per evaluation group and took the best, with no
> gradient step, while EIFN searched with BoTorch's `optimize_acqf`; for atomization, the 16 cover
> at most 12 of the screened compositions at a step. And there is no random-search arm. Both
> touch pKGFN's lead over EIFN and the 99% of screened compositions that stop at CALPHAD, and
> PR 468 checked them the same day (the update above; caveats 6 and 7 in
> [Issue 464 caveats](#issue-464-caveats)).

> **Update (2026-12-23, issue 464's answer on all 48 seeds).** The 23 (a) seeds resumed from
> their died logs (16576486) all finished on Dec 20. Each repeated its whole log exactly as
> logged (261 to 381 steps, 7,665 in all), then carried on to the full budget
> ([The reruns](#the-reruns-2026-12-17-to-12-20)). So every arm now has all 48 seeds at 24 full
> evaluations ((d) 47: one seed stopped at its 9 h cap at 23.7). pKGFN (a)'s lead over EIFN
> (`sample_around_best`) is largest at 16, 1.9 times lower regret under both scores (refined
> p < 0.001, C's rule p = 0.001), and **at 24 it is still 1.5 times lower** (refined -0.19
> [-0.34, -0.05], p = 0.015, better on 31 of 48 seeds; 1.6 times by C's rule, p = 0.007). EIFN
> closes about a third of the lead at 16 by 24 (a per-seed change of +0.09 [-0.03, +0.21] in
> log10 regret, p = 0.15), not the 60% that the 25 seeds finished before suggested. Against C's
> EIFN runs, (a) is 1.9 times lower at 20 (p = 0.003) and 1.3 times at 24 (interval reaching 0).
> 99% of the compositions (a) screened stopped at CALPHAD (6044 of 6100). It atomized 56 new
> compositions in 34 of the 48 runs, the median after 16.7 full evaluations, and 3 of them reached
> a tensile test ([Issue 464](#issue-464-2026-12-16-pkgfn-on-the-labs-lpbf-network)).

> **Update (2026-12-20, issue 464's reruns and the knowledge-gradient probe).** The 23 (a) runs
> that died at ORC's home file quota on Dec 17 died again at about 00:43 UTC on Dec 18, both
> reruns at once (from the start, 16494002, and resumed from the died logs, 16494800), along with
> the knowledge-gradient probe, when ORC's `/nobackup` folder reached its own 2,000,000-file
> quota. Before that, the run from the start repeated the died logs exactly for 2,215 steps (83
> to 114 per seed, all 23 seeds), so a run is a deterministic function of its seed and resuming
> one from its log gives the run that died. The 23 seeds are resumed again from ORC's home
> (16576486, from 06:52 UTC on Dec 20), with `step3 --quota-safe`, which waits out a full quota
> instead of dying ([The reruns](#the-reruns-2026-12-17-to-12-20)). By 11:45 UTC they had
> repeated 6,497 logged steps, every one as logged (seeds 5 and 36 their whole logs), and they
> should end between about 13:15 UTC on Dec 20 and 10:00 on Dec 21. Until they finish, the
> budget of 24 covers the 25 seeds that finished, and the numbers below stand. The probe (32
> fantasies, or 1025 inner points, instead of 8 and 257) changed pKGFN's choices from about the
> second step on, and with 32 fantasies its mix of groups, but showed no change in its regret over
> the 0.7 to 3.5 full evaluations it reached (it couldn't have shown one under about 2 times), and
> no arm atomized a powder. A 48-seed array of it isn't worth its cost
> ([The probe](#a-higher-fidelity-knowledge-gradient-the-probe-2026-12-17)).

> **Update (2026-12-17, issue 464's full budget).** The long arrays took pKGFN to the full budget
> of 24 full evaluations ([The full budget](#the-full-budget-2026-12-17)). pKGFN (a)'s lead over
> EIFN holds and is largest at 16 full evaluations: 1.9 times lower regret, both for the refined
> recommendation (p < 0.001) and by C's rule (p = 0.001). Over the last 8, EIFN closes part of
> the gap: at 24, pKGFN (a) is 1.4 times lower on the 25 seeds whose runs finished (refined,
> interval reaching 0), and pKGFN (d) is 1.2 times lower (refined) and 1.6 times by C's rule
> (p = 0.02). Over the whole run 99% of the compositions pKGFN screened still stopped at CALPHAD,
> and the 1% it atomized came mostly after 16 full evaluations. 23 of the 48 (a) runs died at
> about 20 h, after 16.5 to 24 full evaluations, when ORC's home reached its file quota. They
> count up to their last step, and reruns will finish them (16576486 since Dec 20).

> **Update (2026-12-16, issue 464).** A fourth ORC session built pKGFN for the lab's LPBF network
> (evaluation groups, lineages, the shared atomization cost, the window inside the inner maximum)
> and ran it against EIFN at equal cost, 48 seeds
> ([Issue 464](#issue-464-2026-12-16-pkgfn-on-the-labs-lpbf-network)). On the refined
> recommendation, partial evaluations pay off early: after 2 full evaluations' worth of cost,
> pKGFN (a)'s has 1.7 times lower regret than EIFN's (p = 0.006); by C's rule EIFN is ahead early,
> and with each arm on the rule that suits it they are level over the first 6, so the lead is
> established from about 12 on. pKGFN (d), which got further within the time cap, leads both EIFN
> arms at 16 (1.6 to 1.9 times). Not through staged screening, which this problem can't test
> (composition and powder barely affect the outcome): pKGFN (a) screened 2385 compositions at $1
> and atomized none of them, spending three quarters of its budget on single tracks of the design
> powders, and a 10 times cheaper atomization changed neither that nor the regret. Two arrays
> started at 07:55 and 08:55 UTC carry (d) and (a) to the full budget (16443546 and 16444610).

> **Update (2026-12-15, the third ORC session).** A third session took the open questions of
> [`../MCMC_DIMENSION.md`](../MCMC_DIMENSION.md), each against the criterion its question stated
> ([Third session](#third-session-2026-12-15-the-open-questions)). (A) The q = 8 lead of exact
> fantasy models was not confirmed on 48 new seeds with the test fixed in advance (+0.16 [-0.09,
> +0.41]). (B) Past q = 8 it grows: 2.0 and 2.5 times lower final regret at q = 12 and 24, both
> intervals excluding 0; at q = 12, MC pending points catch up with 4 times the MC samples, at 3.3
> times the fantasy models' compute. (C) On the lab's LPBF network (10 noisy SAAS nodes, synthetic
> functions from `bofn_expanded_demo.py`), (a) ended 1.6 times lower than (d) and 4.9 times lower
> than a MAP GP with BoTorch's pre-0.12 priors at q = 1, on the true value of the best evaluated
> point (2.5 times against current priors), and at q = 2, 4 and 8 MC pending points ended level
> with fantasy models at 0.35-0.5 times their compute. (D) With 32 and 64 NUTS draws, (a) and (d)
> stay level on Manu (three of four cells leaning toward (a), none significantly). (E) BoTorch's
> `sample_around_best` did as well as the local starts or better at every q from 1 to 24. This revises two points of
> [What this means for Xavier](#what-this-means-for-xavier): (d) is a fallback only where (a)'s
> acquisition limits a run, and exact fantasy models are the choice for EIFN batches of 12 or more.

> **Update (2026-12-13, the second ORC session).** [`../MCMC_DIMENSION.md`](../MCMC_DIMENSION.md) is
> the single summary of issue 343 and links here for detail. The EIFN fantasy method compared in
> the first run's tables conditions noise-free fantasies with each node's fitted noise. That is
> fixed (`mcmc_network.condition_noiseless`, which works around a GPyTorch cache bug), and a second
> ORC session reran the fixed method for all 48 seeds at q = 2, 4 and 8, paired with the runs here:
> see [EIFN fantasy models conditioned exactly](#eifn-fantasy-models-conditioned-exactly-second-session-48-seeds).
> They end level with MC pending points at q = 2 and 4 and 2.1x lower at q = 8, a lead that does not
> survive Holm's correction for the session's nine comparisons (adjusted p = 0.13; added on
> 2026-12-15 by the hosted run on PR 381). The same session
> committed this run's logs and Slurm output, which `.gitignore` had kept off the branch, and
> prepared the campaign's data for Zenodo ([`zenodo/`](zenodo/)), now published at the concept DOI
> [10.5281/zenodo.25142878](https://doi.org/10.5281/zenodo.25142878), which resolves to the latest
> version ([Zenodo](#zenodo)).

This folder holds the compute-heavy part of issue 343's groundwork for PR 381, run on BYU's
Office of Research Computing (ORC) supercomputer on 2026-12-12. It extends the hosted run's
note, [`../MCMC_DIMENSION.md`](../MCMC_DIMENSION.md), which compares the five ways (a)-(e) of
carrying SAASBO's MCMC dimension down a BOFN network and recommends (a), aligned draws. Here:

1. **Step 3 at full scale.** Batches of q = 2, 4, 8 (and 12, 24) built by sequential greedy
   with Monte Carlo (MC) pending points or with fantasy models, for EIFN and pKGFN, with SAAS
   node GPs carried by option (a): 48 seeds at q = 1-8 and 24 at q = 12, 24, against cumulative
   cost and compute time, with matched-seed bootstrap intervals.
2. **Why EIFN's MC pending points fell behind, and a fix.** The runs' states rebuilt exactly and
   the same batches scored by one objective; the acquisitions' gradients and optimizer moves;
   and step 3 rerun with local starting points for the acquisition optimizer, for both methods.
3. **Extensions.** Runtime and memory of options (a)-(e) as the MCMC draws (8-256) and the DAG
   depth (2-6 nodes) grow; the options and point estimates inside the BO loop, including a
   SAASBO version of the benchmark with 20 inputs; and an empirical check of the greedy
   bound of Wilson et al. (2018) for EIFN batches.

**In short.**

- **Carrying the MCMC dimension.** Option (a) is affordable: its time and memory grow linearly in
  the number of draws M and only mildly with depth. One network qLogEI pass at M = 8 takes under
  1.3 s and 1.2 GB at any depth up to K = 6 nodes (63 s and 28 GB at M = 256, K = 6). Option (e)
  runs out of memory beyond K = 3 at M = 8. In the BO loop, (b) and (c) end worse than (a), while (d), a single GP
  per node with the median of the same NUTS draws, ends level with (a) on both problems and for
  both EIFN and pKGFN. On a 20-input version of the benchmark, a MAP GP with BoTorch's pre-0.12
  priors ended 8x (EIFN) and 16x (pKGFN) higher than SAAS. With BoTorch's current default priors
  little of that is left at the end of the budget: level for pKGFN, and 4.2x for EIFN with an
  interval that touches 1, level once its acquisition search is widened (SAAS wasn't rerun with
  the wider search).
- **EIFN batches: the acquisition optimizer's starting points decided MC pending points vs.
  fantasy models.** With BoTorch's default starts (128 Sobol raw samples, 4 restarts), fantasy
  models pulled ahead late in the runs and ended 6x lower at q = 4 and 4x lower at q = 8.
  Rebuilt states show why: late in a run the MC-pending batch has a third to a half of the
  fantasy batch's qEI; its gradients do not vanish, and 8x the MC samples does not help, but
  starting each greedy step near the best observed points and the points already picked does.
  Given those starts in the BO loop, both methods improve and end level (paired log10 regret
  -0.12, -0.06 and -0.01 at q = 2, 4, 8, every interval spanning 0), with MC pending points using
  0.6-0.8x the compute.
- **Fantasy models conditioned exactly (the second session, 2026-12-13)** end level with MC pending
  points at q = 2 and 4 and 2.1x lower at q = 8 (paired log10 +0.33 [+0.08, +0.59], 48 seeds), at
  1.3-1.9x their compute. Corrected for the session's nine comparisons (Holm), the q = 8 lead is not
  significant (p = 0.13).
- **pKGFN batches: MC pending points are as good as or better than fantasy models** (1.3x lower
  final regret at q = 4) at 0.5-0.8x the compute, and get within 1e-3 of the optimum in half the
  compute at q = 4 and 8.
- **Greedy selection is not what limits the batches** (Wilson et al. 2018). Exact greedy found
  the best batch in 71 of 72 cases. Where greedy fell below the 1 - 1/e bound in the loop, its
  first step (a q = 1 search) had missed a better point: the same kind of miss that the local
  starts fix.

## What this means for Xavier

**Carry the MCMC dimension with (a), aligned draws.** It is exact for the model, it costs time
and memory linear in M at any depth, and at M = 8 a network qLogEI pass costs about a second. On
these problems, though, averaging over the draws was not where the regret came from: (d), one
GP per node from the median of the same draws, did as well in the loop, although on fixed models
it understates the output's spread ([`../MCMC_DIMENSION.md`](../MCMC_DIMENSION.md)). The fit
mattered more, though by less than first reported. A MAP GP with BoTorch's pre-0.12 priors ended
8-16x higher once there were irrelevant inputs, but with current priors it ends level with SAAS
for pKGFN at the end of the budget and 4.2x higher for EIFN (an interval that touches 1; level
with a wider acquisition search, which SAAS wasn't rerun with). On the lab's LPBF network the
fully Bayesian SAAS fit stays 2.5x ahead of a MAP GP with current priors. So (a) is the right
default, and (d) is a cheap fallback where M or the depth makes (a) too slow.

**For batches, use MC pending points** (`X_pending` with sequential greedy), as PR 381 proposes.
They need no conditioning and no `fantasize()`, which SAAS models lack. For pKGFN they are
already the better choice, and for EIFN they tie fantasy models at 0.6-0.8x the compute once the
optimizer gets good starting points. **So give it those starting points**: keep BoTorch's
default starts for the first point of each batch, and for each later greedy step add raw samples
near the best observed points and the points already picked (here 16 Gaussian perturbations of
each, sd 0.05 on [-1, 1]^4). With the default starts alone, late-run EIFN batches miss the region
where the best next points lie, MC pending points more often than fantasy models. Local starts
for every point, as in the q = 1 runs, left 3 of 48 runs stuck in a poor region, so keep the
global search for the first point. With these starts, batches of 2 and 4 cost EIFN little against
sequential evaluation at the same number of evaluations; q = 8, which is 3 batches in this budget,
costs 1.2 decades.

**Fantasy models, conditioned exactly, may pay off for larger EIFN batches.** The fantasy method in
the first run's tables conditions noise-free fantasies with each node's fitted noise (PR 381,
7f28d956). Conditioned exactly (the second session, below), it ends level with MC pending points
at q = 2 and 4 and 2.1x lower at q = 8, at 1.3-1.9x their compute. The q = 8 lead does not
survive Holm's correction for the session's nine comparisons (adjusted p = 0.13, below). So MC
pending points with local starts remain the simple default, and exactly conditioned fantasy models
may be worth their extra compute for EIFN batches of about 8, pending new seeds.

These are results for one four-node problem (and its 20-input variant) with M = 8 draws per
node.

For why these results came out as they did and what would settle the questions they leave open, see
[Discussion](../MCMC_DIMENSION.md#discussion) and [Open questions](../MCMC_DIMENSION.md#open-questions) in `MCMC_DIMENSION.md`.

## Setup

- **Benchmark.** Manu (`ManufacturingGPNetwork` in
  [`../batch/manufacturing_problem.py`](../batch/manufacturing_problem.py)): four nodes, 0 -> 1 -> 3 <- 2,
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
  0.17.2, GPyTorch 1.15.2, Pyro 1.9.2, SciPy 1.18.1, NumPy 2.5.5. The environment lock is
  [`results/env/`](results/env/) (`pip_freeze.txt`, `module_list.txt`). The repo's `.gitignore`
  rule `env/` first kept it off this branch; the integration run exempted the folder on
  2026-12-12, and the second ORC session fetched both files on 2026-12-13, with sha256 matching
  `MANIFEST.csv`.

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
| 2 | +0.10 [-0.11, +0.30] | **+0.44 [+0.22, +0.67]** | +0.08 [-0.20, +0.38] | 24 of 48 | 0.87 | +0.17 [-0.10, +0.44] |
| 4 | +0.04 [-0.11, +0.19] | **+0.34 [+0.07, +0.60]** | **+0.80 [+0.50, +1.09]** | 11 of 48 | 0.76 | +0.57 [+0.21, +0.91] |
| 8 | +0.02 [-0.09, +0.14] | **+0.30 [+0.10, +0.52]** | **+0.58 [+0.34, +0.82]** | 12 of 48 | 0.88 | +0.40 [+0.10, +0.68] |

- **With BoTorch's default starts, the two methods tie for the first half of the budget, then
  fantasy models pull ahead.** At the full budget, fantasy models end 6x lower at q = 4 and 4x
  lower at q = 8, at 1.1-1.3x the compute. At q = 2 the gap is significant at cost 1750, and
  the two methods end level. Local starts for the optimizer remove the gap (below).
- **The qLogEI fix did not close the gap.** On the fixed code, pending ends further behind at
  q = 4 and 8 than on the first runs, within the intervals.
- **Batches cost regret at equal evaluations.** Against sequential q = 1, corrected pending ends
  +0.50, +1.45, +2.04, +2.18 and +3.48 log10 higher at q = 2, 4, 8, 12 and 24 (24 seeds), and
  fantasy +0.42, +0.85, +1.46, +1.96 and +3.41 ([`figures/orc_step3_by_q.png`](figures/orc_step3_by_q.png)).
  This is expected for EI with no parallel evaluation to gain from: a batch of q costs q full
  evaluations, and with 24 evaluations q = 24 is one batch. With local starts, q = 2 and 4 cost
  little (below).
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
| 2 | after 16 evaluations | 0.60 [0.36, 0.91] | 0.77 [0.60, 0.99] | 1.16 [0.93, 1.51] | 10 of 48 |
| 4 | before batch 1 | 1.04 [1.00, 1.08] | 1.03 [1.00, 1.07] | 1.05 [1.01, 1.09] | 25 of 48 |
| 4 | after 16 evaluations | 0.35 [0.24, 0.48] | 0.35 [0.24, 0.50] | 0.63 [0.45, 0.82] | 3 of 48 |
| 8 | before batch 1 | 0.98 [0.97, 1.00] | 0.97 [0.96, 0.99] | 0.99 [0.97, 1.01] | 10 of 48 |
| 8 | after 16 evaluations | 0.48 [0.36, 0.61] | 0.44 [0.33, 0.56] | 0.79 [0.72, 0.88] | 2 of 48 |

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

**What goes wrong late: the starting points, not the gradients or the MC noise.**
[`grad_check.py`](grad_check.py) takes the same late state (48 seeds per q). The two methods
share the batch's first point x1, and the check follows the search for the second point: the
gradients of both acquisitions at 128 Sobol points, and where L-BFGS-B goes from the best 4 of
them. It then builds two more corrected pending batches and scores them like the others:

| q | raw points with gradient below 1e-3: pending, fantasy | median L-BFGS-B move: pending, fantasy | second point: seeds where pending's pair qEI is at least fantasy's | batch qEI / fantasy batch: corrected pending | 512 MC samples | local starts | acquisition s per batch: 512 MC samples, local starts |
|---|---|---|---|---|---|---|---|
| 2 | 2%, 0% | 0.40, 0.69 | 8 of 48 | 0.77 [0.60, 0.99] | 0.68 [0.49, 0.90] | **1.63 [1.28, 2.14]** | 83, 4 |
| 4 | 2%, 0% | 0.43, 1.00 | 8 of 48 | 0.35 [0.24, 0.50] | 0.30 [0.19, 0.47] | **1.12 [1.03, 1.25]** | 277, 19 |
| 8 | 3%, 0% | 0.40, 1.02 | 7 of 48 | 0.44 [0.33, 0.56] | 0.44 [0.33, 0.55] | **0.98 [0.90, 1.10]** | 800, 58 |

(Local starts: the raw samples add 16 Gaussian perturbations, sd 0.05, of each of the 4 best
observed points and of each point already picked; the run's 64 MC samples and 4 restarts. The
step 3 runs' default pending batches took 7.6, 27.8 and 94.7 s.)

- **The gradients do not vanish.** At most 3% of the random points have a gradient below 1e-3
  for the pending acquisition (none for fantasy), so qLogEI's max over the batch does not
  flatten the surface where a pending point dominates. But from the same starts, L-BFGS-B moves
  the pending candidate about half as far as the fantasy one (0.40-0.43 against 0.69-1.02, with
  inputs in [-1, 1]^4), and pending's second point is the worse one in 40 or 41 of 48 seeds.
- **Monte Carlo noise is not the cause.** 512 MC samples instead of 64 leave the batch where it
  was (0.30-0.68 of the fantasy batch's qEI), at 10 times the time.
- **The starting points are.** Starting near the best observed points and the points already
  picked brings the pending batch level with the fantasy batch or above it (0.98-1.63x), and
  its search is faster than the default's. This suggests that late in a run the qEI-best next
  points lie near the incumbent or the batch so far, where 128 Sobol points rarely land, and that
  the fantasy acquisition reaches them from far away more often than the pending one does.

**In the BO loop: the same starts for both methods.** The step 3 runs were repeated with local
starts (`step3.py --local-starts`, 48 seeds): every greedy step after the first adds the same
local raw samples as above, for MC pending points and fantasy models alike, and the first point
of each batch is found as before. The q = 1 reference has no later step, so its local-start runs
(`--local-first`) search their one point per batch around the 4 best observed points.

![Local starts in the BO loop](figures/orc_step3_local.png)

| q | method | final regret, geometric mean [95% CI] | log10 vs. fantasy models (default starts) at cost 1750 | at 2240 | compute, s | acquisition s per batch |
|---|---|---|---|---|---|---|
| 1 | sequential | 2.85e-05 [1.69e-05, 5.09e-05] | | | 1106 | 1.9 |
| 1 | sequential, local starts | 2.97e-05 [1.41e-05, 6.59e-05] | | | 989 | 1.5 |
| 2 | MC pending points | 8.84e-05 [4.60e-05, 1.75e-04] | **+0.44 [+0.22, +0.67]** | +0.08 [-0.20, +0.38] | 630 | 7.6 |
| 2 | fantasy models | 7.28e-05 [4.10e-05, 1.32e-04] | | | 809 | 19.1 |
| 2 | MC pending points, local starts | 1.82e-05 [1.09e-05, 3.44e-05] | **-0.43 [-0.71, -0.16]** | **-0.60 [-0.90, -0.30]** | 515 | 4.4 |
| 2 | fantasy models, local starts | 2.43e-05 [1.32e-05, 4.78e-05] | **-0.41 [-0.67, -0.13]** | **-0.48 [-0.74, -0.21]** | 660 | 17.1 |
| 4 | MC pending points | 7.28e-04 [3.83e-04, 1.34e-03] | **+0.34 [+0.07, +0.60]** | **+0.80 [+0.50, +1.09]** | 446 | 27.8 |
| 4 | fantasy models | 1.15e-04 [6.45e-05, 2.05e-04] | | | 669 | 59.2 |
| 4 | MC pending points, local starts | 4.82e-05 [2.78e-05, 8.84e-05] | **-0.29 [-0.51, -0.07]** | **-0.38 [-0.66, -0.09]** | 344 | 17.3 |
| 4 | fantasy models, local starts | 5.58e-05 [2.67e-05, 1.28e-04] | **-0.51 [-0.72, -0.29]** | -0.32 [-0.62, +0.01] | 550 | 53.2 |
| 8 | MC pending points | 3.45e-03 [2.23e-03, 5.34e-03] | **+0.30 [+0.10, +0.52]** | **+0.58 [+0.34, +0.82]** | 418 | 94.7 |
| 8 | fantasy models | 9.05e-04 [5.35e-04, 1.59e-03] | | | 526 | 124.3 |
| 8 | MC pending points, local starts | 4.90e-04 [2.74e-04, 9.18e-04] | **-0.23 [-0.43, -0.04]** | -0.27 [-0.54, +0.01] | 300 | 59.9 |
| 8 | fantasy models, local starts | 5.04e-04 [2.74e-04, 1.00e-03] | -0.08 [-0.30, +0.15] | -0.25 [-0.51, +0.02] | 524 | 135.5 |

Paired log10 regret, both with local starts, MC pending points minus fantasy models (negative:
pending is better):

| q | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where pending is better | compute, pending / fantasy |
|---|---|---|---|---|---|
| 2 | +0.06 [-0.17, +0.31] | -0.03 [-0.35, +0.27] | -0.12 [-0.44, +0.20] | 23 of 48 | 0.78 |
| 4 | -0.09 [-0.26, +0.09] | +0.22 [-0.04, +0.46] | -0.06 [-0.41, +0.29] | 26 of 48 | 0.62 |
| 8 | +0.11 [-0.02, +0.24] | -0.15 [-0.37, +0.07] | -0.01 [-0.29, +0.26] | 25 of 48 | 0.57 |

- **With the same starts, the two batch methods end level at every q,** and MC pending points use
  0.57-0.78x the compute. The gap with the default starts came from the optimizer, not from what
  the two methods compute.
- **Local starts help both methods, MC pending points most.** Final regret falls 5x, 15x and 7x
  for pending (q = 2, 4, 8) and 3x, 2x and 1.8x for fantasy. Pending's acquisition also gets
  faster (4.4, 17.3 and 59.9 s per batch against 7.6, 27.8 and 94.7 s); fantasy's takes about as
  long as before (17-136 s against 19-124 s).
- **With local starts, small batches cost EIFN little.** Against q = 1 with local starts, pending
  ends -0.21 [-0.56, +0.16] log10 at q = 2 and +0.21 [-0.09, +0.53] at q = 4, at half and a third
  of the compute; against the default q = 1 the differences are about the same (-0.19 and
  +0.23). q = 8, which is 3 batches in this budget, ends +1.22 [+0.86, +1.57]
  ([`results/tables.md`](results/tables.md)).
- **Local starts for the first point need care.** At q = 1 they help in 30 of 48 seeds and are
  ahead by about half a decade at cost 1750, but in 3 seeds the run never leaves a poor region
  (final regret 0.13-0.17, against at most 3e-5 with the default starts on those seeds), so the
  final geometric means are level. The batch runs keep BoTorch's default search for each batch's
  first point.

### EIFN fantasy models conditioned exactly (second session, 48 seeds)

The second ORC session (2026-12-13, PR 381) ran [`fixed_fantasy.sh`](fixed_fantasy.sh) at
d145a879: EIFN fantasy models conditioned exactly (`fantasize_network` through
`condition_noiseless`), with local starts, at q = 2, 4 and 8 for seeds 0-47 (job 16340055). Every
run starts from the same design and initial NUTS fit as the first run's runs of its seed, on the
same partition, with a byte-identical environment lock, so it pairs with the first run's MC-pending
and fitted-noise fantasy runs with local starts (`results/step3/eifn/q*/{pending,fantasy}_local_*`).
Two controls reran those two arms at d145a879 for seeds 0-7 (jobs 16340056 and 16340057): all
48 control runs picked exactly the recorded points in every batch, so the differences below come
from the conditioning alone. The tables are in
[`../results/fixed_fantasy_tables.md`](../results/fixed_fantasy_tables.md) (from
[`../extras/mcmc_fixed_fantasy.py`](../extras/mcmc_fixed_fantasy.py)) and the data in
[`results_fixed_fantasy/`](results_fixed_fantasy/).

![EIFN regret with the exact fantasy conditioning, q = 2, 4 and 8, 48 seeds](../figures/mcmc_fixed_fantasy.png)

| q | MC pending points | fantasy, fitted noise | fantasy, exact | paired log10, pending minus exact | exact minus fitted noise | batches with two points within 0.05: pending, fitted noise, exact | compute, pending / exact |
|---|---|---|---|---|---|---|---|
| 2 | 1.82e-05 | 2.43e-05 | 3.10e-05 | -0.23 [-0.59, +0.12] | +0.11 [-0.10, +0.33] | 25, 111 and 41 of 576 | 0.76 |
| 4 | 4.82e-05 | 5.58e-05 | 2.96e-05 | +0.21 [-0.06, +0.51] | -0.28 [-0.55, +0.03] | 41, 153 and 55 of 288 | 0.59 |
| 8 | 4.90e-04 | 5.04e-04 | 2.30e-04 | **+0.33 [+0.08, +0.59]** | **-0.34 [-0.62, -0.07]** | 49, 77 and 32 of 144 | 0.53 |

(Final regret, geometric mean over 48 seeds; paired log10 regret at the budget with 95% bootstrap
intervals, so a positive "pending minus exact" favors the exact fantasy method; bold intervals
exclude 0. Compute: the time to spend the budget, one core per run.)

- **At q = 8, exactly conditioned fantasy models end ahead:** 2.1x lower final regret than MC
  pending points, lower in 29 of 48 seeds, with a median per-seed difference of +0.22 and 5 runs
  above 1e-3 against 12. They also end 2.2x lower than the fitted-noise version. They are ahead
  after the first batch too (+0.22 [+0.10, +0.35] at cost 1260), and level after the second
  (+0.07 [-0.12, +0.25] at 1750).
- **At q = 4 the 15-seed lead doesn't hold.** The hosted rerun had exact fantasy models 3.4x lower
  (+0.53 [+0.16, +0.90], seeds 0-14). Here the exact runs give +0.47 [+0.02, +0.92] on those same
  seeds, so the hosted result was not a machine effect, but +0.09 [-0.23, +0.44] on the 33 new
  seeds, and +0.21 [-0.06, +0.51] (1.6x) over all 48.
- **At q = 2 the three end level**; MC pending points have the lowest geometric mean (1.7x below the
  exact method), with an interval that spans 0.
- **The fix spreads the batches out.** Batches with two points within 0.05 fall from 111 to 41 of
  576 at q = 2, from 153 to 55 of 288 at q = 4 and from 77 to 32 of 144 at q = 8 (MC pending
  points: 25, 41 and 49).
- **Compute.** The exact method takes 1.3, 1.7 and 1.9x the compute of MC pending points to spend
  the budget (acquisition 17.7, 57.3 and 147.6 s per batch against 4.4, 17.3 and 59.9 s; NUTS
  refits about 40 s per batch for both), and about what the fitted-noise version took (1.03-1.07x).
- **Across machines,** ORC's exact runs and the hosted rerun of seeds 0-14 pick identical points
  through cost 1260 in every seed (the first different batch ends at cost 1400-1680), then drift
  apart as two methods do: +0.10 [-0.05, +0.25] (q = 2) and +0.06 [-0.20, +0.33] (q = 4) log10
  at the budget.
- **Corrected for the nine comparisons, none survives** (hosted analysis, PR 381, 5fa0d632). The
  session made nine paired comparisons (three pairs at three q).
  [`../extras/mcmc_holm.py`](../extras/mcmc_holm.py) gives each a two-sided sign-flip permutation p-value for the
  mean paired difference and adjusts the nine with Holm's method
  ([`../results/holm_tables.md`](../results/holm_tables.md)):

  | q | pending minus exact | exact minus fitted noise | pending minus fitted noise |
  |---|---|---|---|
  | 2 | -0.23 [-0.59, +0.12]; p 0.21, Holm 1 | +0.11 [-0.10, +0.33]; p 0.38, Holm 1 | -0.12 [-0.44, +0.20]; p 0.46, Holm 1 |
  | 4 | +0.21 [-0.06, +0.51]; p 0.14, Holm 0.84 | -0.28 [-0.55, +0.03]; p 0.071, Holm 0.50 | -0.06 [-0.41, +0.29]; p 0.71, Holm 1 |
  | 8 | +0.33 [+0.08, +0.59]; p 0.015, Holm 0.13 | -0.34 [-0.62, -0.07]; p 0.021, Holm 0.17 | -0.01 [-0.29, +0.26]; p 0.93, Holm 1 |

  The q = 8 lead's 99.44% (Bonferroni) interval is [-0.01, +0.70], and the paired t-test and the
  Wilcoxon signed-rank test agree. It would pass only if q = 8's three comparisons had been the
  whole question (Holm p 0.044).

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
from the best 8 grid points. All 600 rescored runs (528 on Manu, 72 on the 20-input Manu)
reproduce their recorded grid recommendation at 7 of 7 checkpoints. The pKGFN regrets below are
these refined recommendations.

| q | method | final regret, geometric mean [95% CI] | compute to spend the budget, s | share of seeds within 1e-3 of f* at cost 1120 | median compute to get within 1e-3, s |
|---|---|---|---|---|---|
| 1 | sequential | 3.57e-04 [2.96e-04, 4.17e-04] | 2318 | 0.94 | 430 |
| 2 | MC pending points | 2.58e-04 [1.92e-04, 3.37e-04] | 1845 | 0.92 | 430 |
| 2 | fantasy models | 3.00e-04 [2.25e-04, 3.87e-04] | 2362 | 0.98 | 560 |
| 4 | MC pending points | 2.59e-04 [1.91e-04, 3.39e-04] | 1369 | 0.88 | 323 |
| 4 | fantasy models | 3.41e-04 [2.80e-04, 4.04e-04] | 2166 | 0.69 | 650 |
| 8 | MC pending points | 4.14e-04 [3.41e-04, 4.85e-04] | 979 | 0.67 | 262 |
| 8 | fantasy models | 4.43e-04 [3.82e-04, 4.97e-04] | 1956 | 0.56 | 573 |

Paired log10 regret, MC pending points minus fantasy models (negative: pending is better):

| q | cost 1120 | cost 1680 | cost 2240 (budget) | seeds where pending is better | compute, pending / fantasy |
|---|---|---|---|---|---|
| 2 | +0.03 [-0.01, +0.07] | -0.06 [-0.15, +0.02] | -0.07 [-0.20, +0.06] | 28 of 48 | 0.78 |
| 4 | **-0.13 [-0.22, -0.05]** | +0.03 [-0.13, +0.22] | **-0.12 [-0.24, -0.02]** | 30 of 48 | 0.63 |
| 8 | -0.14 [-0.32, +0.03] | -0.03 [-0.10, +0.04] | -0.03 [-0.08, +0.02] | 32 of 48 | 0.50 |

- **For pKGFN, MC pending points are as good as or better than fantasy models, at half to
  four fifths of the compute.** They are better at q = 4 at cost 1120 and at the budget, and
  never significantly worse. On the compute axis they reach a given regret about twice as fast
  at q = 4 and 8.
- **Batches cost pKGFN little up to q = 12.** Against sequential, pending ends -0.20 to +0.03
  log10 at q = 2-12 (none significant) and +0.31 [+0.09, +0.53] at q = 24, and it uses 0.2-0.8x
  the compute (24 seeds, [`results/tables.md`](results/tables.md)). Fantasy models reach f* within
  1e-3 by cost 2240 in 92% of seeds at q = 12 and 54% at q = 24, against 100% and 71% for pending.
- **Below about 5e-4, pKGFN's regret mostly says whether a run found the optimum's basin.** The
  optimum has x4 = -0.955. In 130 of 311 rescored runs (seeds 0-23), the posterior mean put x4
  on the bound (-1), and that corner point has regret 5.14e-4; this is the median final regret
  of most rows. The share of seeds within 1e-3, and when they got there, separates the methods
  better than the final regret does.
- **Against EIFN at equal cost, pKGFN is far ahead for the first half of the budget and behind
  at its end** (q = 1, (a) on both sides, the same 48 seeds and starting points; EIFN scored by its
  best evaluated point, which a lab could act on in this noiseless problem). pKGFN's regret is 37x
  lower at cost 840, 28x at 1120 and 8x at 1400, level at 1680, then 3.5x higher at 1960 and 12x
  at 2240 (+1.10 [+0.84, +1.34], better on 8 of 48 seeds). All 48 of its final recommendations
  sit on the plateau above, with x3 on its bound and x4 between -1 and -0.964, so it finds three
  of the four inputs at under half of EIFN's cost and doesn't resolve the fourth. Whether its 16
  candidates and 64-point grid or its fewer final-node evaluations (a median of 15 against
  EIFN's 24) hold it there wasn't tested. (d) on both sides crosses at the same place; on the
  20-input Manu pKGFN (a) is ahead at every cost and 1.9x lower at 2240, an interval including 0
  ([audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md), finding 8).
- **Where the evaluations went.** Every method spends about half its evaluations at node 0
  (cost 5), a quarter at node 2 (10), and a tenth each at nodes 1 (10) and 3 (45). Larger
  batches shift evaluations toward the expensive final node (0.22-0.26 of them at q = 24).

## Extensions

### The options inside the BO loop, and SAASBO with 20 inputs

[`../MCMC_DIMENSION.md`](../MCMC_DIMENSION.md) compares the options on fixed models. Here each
one drives a whole run at q = 1 (same designs and initial fits), alongside two point-estimate
variants of the node GPs: (d), the element-wise median of the same NUTS draws, and a MAP GP
with the same Matern-5/2 ARD kernel, no NUTS at all, and BoTorch's pre-0.12 priors (Gamma(3, 6) on
the lengthscales, Gamma(2, 0.15) on the outputscale, Gamma(1.1, 0.05) on the noise;
`fit_map_node` in [`step3.py`](step3.py)). Options (b) and (c) only change how an
acquisition propagates samples, so they were run for EIFN; pKGFN's fantasies need
configurations.

![End-to-end BO at q = 1](figures/orc_bo_options_saasbo.png)

| q = 1, Manu (4 inputs) | EIFN (24 seeds): final regret | log10 vs. (a) at cost 1260 | log10 vs. (a) at 2240 | compute, s | pKGFN (48 seeds): final regret | log10 vs. (a) at cost 1120 | log10 vs. (a) at 2240 | compute, s |
|---|---|---|---|---|---|---|---|---|
| (a) SAAS draws, aligned | 2.11e-05 | | | 1288 | 3.57e-04 | | | 2318 |
| (b) one draw per MC sample | 6.14e-05 | +0.10 [-0.19, +0.36] | **+0.46 [+0.15, +0.81]** | 884 | | | | |
| (c) moment-matched | 4.20e-05 | +0.02 [-0.22, +0.26] | **+0.30 [+0.05, +0.55]** | 900 | | | | |
| (d) median point estimate | 2.08e-05 | **-0.27 [-0.57, -0.01]** | -0.00 [-0.31, +0.30] | 1150 | 3.84e-04 | **+0.12 [+0.03, +0.23]** | +0.03 [-0.04, +0.12] | 2032 |
| MAP GP, pre-0.12 priors | 2.30e-05 | -0.50 [-0.95, +0.02] | +0.04 [-0.37, +0.47] | 59 | 6.26e-04 | **+1.42 [+1.13, +1.69]** | **+0.24 [+0.07, +0.44]** | 56 |

- **(b) and (c) are worse than (a) late in the run.** (b) here uses the same 64 MC samples
  as (a), one configuration each, so its acquisition sees 8 times fewer network samples; the
  hosted note's "matches (a) at equal cost" would give (b) 512. (c) hands each child a
  Gaussian instead of the mixture.
- **(d) ends level with (a) for both families.** It is ahead of (a) for EIFN at cost 1260 and
  behind it for pKGFN at cost 1120, both by about a quarter of a decade or less.
- **A MAP GP does as well as (a) for EIFN on Manu, with 1/20 of the compute (no NUTS), but not
  for pKGFN**, which ends 1.7x higher with it and is 26x higher at cost 1120. These runs do not
  say why, and they weren't rerun with BoTorch's current default priors.

**SAASBO on a 20-input Manu.** SAASBO is built for many inputs of which few matter, and Manu's
four inputs all matter. [`highdim.py`](highdim.py) adds 8 irrelevant inputs to each root node
(20 inputs, the same f*), the usual way SAASBO is benchmarked. Same designs and budget, q = 1,
24 seeds:

| q = 1, 20 inputs | EIFN final regret | log10 vs. SAAS (a) at 2240 | compute, s | pKGFN final regret | log10 vs. SAAS (a) at 2240 | compute, s |
|---|---|---|---|---|---|---|
| SAAS draws, (a) | 6.89e-04 | | 1067 | 3.54e-04 | | 3175 |
| (d) median point estimate | 6.67e-04 | -0.01 [-0.47, +0.46] | 1034 | 4.10e-04 | +0.06 [-0.07, +0.19] | 2644 |
| MAP GP, pre-0.12 priors | 5.51e-03 | **+0.90 [+0.28, +1.54]** | 50 | 5.58e-03 | **+1.20 [+0.82, +1.59]** | 61 |

- **With irrelevant inputs, a MAP GP with BoTorch's pre-0.12 priors ends 8x higher than SAAS
  for EIFN and 16x higher for pKGFN** (pKGFN: 220x higher at cost 1120, +2.35 [+2.18, +2.51]).
  BoTorch replaced those priors in 0.12 because they do badly as inputs are added, so this is
  SAAS against an outdated prior. With the installed default (a lengthscale prior scaled with the
  dimension; the audit's reruns, 24 seeds), pKGFN's MAP arm ends level with SAAS at 2240 (1.2x,
  +0.07 [-0.04, +0.19]), though SAAS is far ahead before that (23x at cost 840, 9x at 1120, 1.7x
  at 1400), and EIFN's ends 4.2x higher (+0.62 [+0.01, +1.24], p = 0.07). These EIFN runs
  searched the acquisition with the setting chosen for Manu's 4 inputs (4 restarts from 128 raw
  samples). With 16 restarts from 512, the default-prior MAP arm ends level with SAAS (1.2x lower,
  -0.09 [-0.75, +0.57]), while the pre-0.12 arm stays 7.6x behind (+0.88 [+0.19, +1.56]). SAAS
  wasn't rerun with the wider search, so a lead for SAAS over a MAP GP with current priors at the
  end of this budget isn't shown ([audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md), findings 4
  and 9).
- **Averaging over the MCMC draws does not matter here: (d), one GP per node with the median of
  the same NUTS draws, matches (a) on both problems and for both families.** On these problems
  carrying the MCMC dimension down the DAG didn't change the final regret, and against a MAP GP
  with current priors the SAAS fit changed it by little at the end of the budget (above).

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

## Third session (2026-12-15): the open questions

The third ORC session took the open questions that `../MCMC_DIMENSION.md` listed on 2026-12-14,
in the order Sterling gave them: A, confirm the q = 8 lead of exact fantasy models on new seeds
with the test fixed in advance; B, the same two arms past q = 8; C, a network like the lab's,
with synthetic functions and noisy nodes; D, (a) against (d) with more NUTS draws; and E,
BoTorch's `sample_around_best` at 48 seeds. Time allowed four extensions: `sample_around_best`
at q = 1 and at q = 12 and 24, MC pending points with 4 times the MC samples at q = 12 and 24 (a
control for B), and 48 seeds instead of 24 at `M = 64` (D). Every job ran from a snapshot of PR
381's head (`c690d05`; C from `c0747d5`, which adds the LPBF problem) on ORC's `zen3` nodes (AMD
EPYC 7763), one core per run. The driver is [`followup.sh`](followup.sh), the analysis
[`followup_analyze.py`](followup_analyze.py), the tables
[`results_followup/tables.md`](results_followup/tables.md), and the data
[`results_followup/`](results_followup/) (fetched by [`fetch_followup.sh`](fetch_followup.sh)).
The statistics are those of the earlier sessions: paired per-seed differences of log10 regret at
the budget, 95% percentile bootstrap intervals over seeds (2,000 resamples), and two-sided
sign-flip p-values (10^6 sign vectors, `mcmc_holm.sign_flip_p`). Each item's criterion is the one
its open question stated.

| item | the open question and its criterion | result (paired log10 regret, 95% interval) | against the criterion |
|---|---|---|---|
| A | Does exact fantasy models' q = 8 lead hold on new seeds? Confirmed if the interval excludes 0 on the positive side (test fixed in advance) | +0.16 [-0.09, +0.41], p = 0.23, seeds 48-95 | not confirmed |
| B | Do fantasy models keep gaining past q = 8? A lead whose interval excludes 0 at both q = 12 and 24 | +0.29 [+0.08, +0.49] at q = 12, +0.39 [+0.23, +0.57] at q = 24 | met |
| C | Do the results hold on a deeper network with noisy nodes? The same signs as on Manu | q = 1, true value of the best evaluated point: (a) - (d) -0.20 [-0.32, -0.09], (a) - MAP with pre-0.12 priors -0.69 [-0.82, -0.56]; q = 2, 4, 8: MC pending - fantasy +0.05 [-0.07, +0.18], -0.17 [-0.33, -0.03], -0.00 [-0.13, +0.14] | mostly: SAAS ahead of MAP (2.5x against current priors) and MC pending points as on Manu; (a) now ahead of (d) on that oracle score |
| D | Does (d) still tie (a) with more NUTS draws? (a) ahead with an interval excluding 0 would retire (d) | -0.20, -0.22 (Manu, `M` = 32, 64); -0.16, +0.02 (20-input Manu); no interval excludes 0 | not met |
| E | Can `sample_around_best` replace the local starts? Intervals spanning 0 at every q | -0.31 [-0.62, -0.06], -0.27 [-0.54, +0.01], +0.01 [-0.23, +0.26] at q = 2, 4, 8 | missed at q = 2 with the 1e-6 regret floor, met without it (one run decides); nowhere worse, so it can replace them |

![Paired differences of the third session's comparisons](figures/followup_paired.png)

### A. The q = 8 lead on new seeds: not confirmed

The test was fixed in the issue comment before any result came in: EIFN at q = 8, local starts in
both arms, seeds 48-95 with fresh initial NUTS fits (`M = 8`); per seed, d = log10 regret (MC
pending points) - log10 regret (exact fantasy models) of the best observed point at cost 2240,
floored at 1e-6; a 95% percentile bootstrap interval of the mean and a two-sided sign-flip p-value;
one comparison, no adjustment; confirmed if the interval excludes 0 on the positive side.

| seeds | mean d [95% interval] | p | median d | fantasy better / pending better | final regret, pending / fantasy (geometric mean) | compute, pending / fantasy (median s) |
|---|---|---|---|---|---|---|
| 48-95 (the test) | +0.16 [-0.09, +0.41] | 0.23 | +0.03 | 25 / 23 | 4.6e-4 / 3.2e-4 | 352 / 522 |
| 0-47 (second session) | +0.33 [+0.08, +0.59] | 0.015 | | 29 / 19 | 4.9e-4 / 2.3e-4 | 295 / 549 |
| all 96 (descriptive) | +0.24 [+0.06, +0.42] | 0.010 | | 54 / 42 | | |

**Not confirmed.** On new seeds the exact fantasy models end 1.4x lower in geometric mean, not
2.1x, and the interval spans 0; half the seeds go each way (median +0.03). Pooled with the
second session's seeds the lead is 1.7x and its interval excludes 0, but that pool includes the
seeds that prompted the test, so it is descriptive only. A lead at q = 8 smaller than the second
session suggested, at 1.5x the compute, is what the data support; B shows it growing with q.

### B. Past q = 8: fantasy models lead at q = 12 and 24

The same two arms at q = 12 and 24 on seeds 0-47 (the first session's initial fits), with the same
budget, so two batches at q = 12 and a single batch of 24 at q = 24.

| q | mean d [95% interval] | p (Holm over the two) | fantasy better / pending better (ties) | final regret, pending / fantasy | compute, pending / fantasy (median s) |
|---|---|---|---|---|---|
| 2 (second session) | -0.23 [-0.59, +0.12] | 0.21 | 21 / 27 | 1.8e-5 / 3.1e-5 | 498 / 659 |
| 4 (second session) | +0.21 [-0.06, +0.51] | 0.14 | 28 / 20 | 4.8e-5 / 3.0e-5 | 340 / 555 |
| 8 (second session) | +0.33 [+0.08, +0.59] | 0.015 | 29 / 19 | 4.9e-4 / 2.3e-4 | 295 / 549 |
| 12 | +0.29 [+0.08, +0.49] | 0.009 (0.009) | 27 / 21 | 2.6e-3 / 1.3e-3 | 463 / 668 |
| 24 | +0.39 [+0.23, +0.57] | < 0.001 (< 0.001) | 37 / 10 (1) | 7.0e-2 / 2.8e-2 | 881 / 807 |

**The criterion is met:** the lead's interval excludes 0 at both q = 12 and 24 (2.0x and 2.5x
lower final regret), and survives Holm's adjustment over the two. Across q the mean difference
rises from -0.23 at q = 2 to +0.39 at q = 24, so the larger the batch, the more the fantasy
models' exact conditioning on the earlier points of the batch is worth. At q = 24 the MC pending
points' joint qLogEI over 23 pending points becomes the dearer acquisition (1.09x the fantasy
models' compute, against 0.5-0.8x at q = 2-12).

**Control: four times the MC samples.** The MC pending points again, with 256 MC samples per
configuration instead of 64 (`pending_local_mc256`), seeds 0-47; d = log10 regret (256 samples) -
log10 regret (other), negative favoring the 256-sample runs:

| q | against 64 samples | against exact fantasy models | compute, 256 samples / 64 samples / fantasy (median s) |
|---|---|---|---|
| 12 | -0.38 [-0.58, -0.18], p < 0.001 | -0.09 [-0.28, +0.11], p = 0.37 | 2193 / 463 / 668 |
| 24 | -0.05 [-0.21, +0.11], p = 0.59 | +0.34 [+0.17, +0.52], p < 0.001 | 3790 / 881 / 807 |

At q = 12 the extra samples close the gap: the MC pending points end 2.4 times lower than with 64
samples and level with the fantasy models, so the deficit there was the sample-average error of
a joint qLogEI over 12 points, which the fantasy models avoid by scoring one point at a time on
conditioned networks. They get there at 0.3 times the compute. At q = 24 the extra samples change
nothing and the fantasy models stay 2.2 times ahead, at 0.2 times the compute.

### C. The lab's LPBF network, with synthetic node functions and noisy nodes

**The network.** [`../lpbf_problem.py`](../lpbf_problem.py) builds the expanded LPBF DAG of
[`../../bofn_expanded_demo.py`](../../bofn_expanded_demo.py) (v2, after Edison review 98edd2c3),
the newest definition of the lab's network in the repo, from that file's own node functions.
Its nine nodes become 10 single-output SAAS GPs, each multi-output node a list of single-output
GPs with the same inputs and the same `M = 8`:

| file's node | inputs (active; parents) | GP nodes here | noise sd (3% of the output range) |
|---|---|---|---|
| 0 CALPHAD screening | composition (3) | 0 phase fraction, 1 solidification range | 0.0300, 0.0210 |
| 1a powder PSD | atomization (2); phase fraction, solidification range | 2 D50 | 0.0087 |
| 1b powder flowability | atomization (2); phase fraction | none (feeds nothing in v2) | |
| 1c powder density | atomization (2); phase fraction | 3 apparent density | 0.0130 |
| 2a energy delivery | power, speed, spot size; D50, apparent density | 4 melt-pool width, 5 depth | 0.0227, 0.0245 |
| 2b scan strategy | hatch, rotation, contour; width, depth | 6 layer quality | 0.0165 |
| 2c thermal management | preheat, dwell; layer quality, depth | 7 residual stress | 0.0070 |
| 2d integration | depth, layer quality, residual stress | 8 part density | 0.0100 |
| 3 characterization | part density | 9 yield strength (elongation feeds nothing) | 0.0051 |

- **Inputs:** the file's decision vector, 13 entries in `[0, 1]` (composition 3, atomization 2,
  and 8 LPBF parameters). The file's docstring says d = 14 "plus 1 passthrough", but its vector
  and functions take 13, and no 14th is defined.
- **Depth and branching:** seven levels from the inputs to yield strength; phase fraction feeds
  both powder nodes, melt-pool depth feeds scan, thermal management and integration, and layer
  quality feeds thermal management and integration.
- **Noise:** measurement noise at every node, sd 3% of that node's output range over 2^14 Sobol
  points (table). True values propagate unchanged; each node's observation is its true value plus
  noise, so a child's training inputs are its parents' noisy observations. The noise of an
  evaluation is a fixed function of the point, so every method sees the same initial data.
- **Objective: yield strength inside the file's process window.** With plain yield strength,
  which the file's visualization labels its objective, every node function is a monotone sigmoid
  in the LPBF parameters, and the maximum sits at a corner of the box. In a smoke test the first
  EI step reached it: regret 7.7e-3 after the 16 initial points, 3.4e-5 after one more
  evaluation, under the 5.1e-3 noise on yield strength, so no two methods could be told apart.
  That corner keyholes (melt-pool depth / width 1.0), and the file defines the LPBF process
  window that rules it out: keyholing (depth / width at most 0.8), balling (pi w / l at least 1,
  with l = 2w + 0.3) and lack of fusion ((h / w)^2 + (l_t / d)^2 at most 1, with l_t = 0.3), which
  `bofn_expanded_visualize.py` draws over its power-speed map. So the objective is yield strength
  minus the total violation of the three constraints (an exact L1 penalty, weight 1): yield
  strength inside the window (2.2% of the box), lower outside. Its maximum, 0.7282, is on the
  keyholing boundary at an interior power and composition. The optimizer applies the window to
  the network's samples of the width and depth nodes and the hatch input (`orc/lpbf.py`), since
  the constraints are known functions of modeled outputs. A 12-seed control keeps plain yield
  strength.
- **Runs:** 16 initial Sobol evaluations (for 13 inputs) and 24 more, 48 seeds, every method of a
  seed from the same initial NUTS fit. The EI incumbent is the best plug-in posterior mean of the
  objective at the observed points (the largest noisy observation is biased upward). Regret is
  measured on the noiseless network: the best evaluated point (`regret_best_observed`, the metric
  of the Manu analyses) and the posterior-mean recommendation over a fixed 1024-point Sobol set
  and the evaluated points (`regret_recommended`). Fantasy models are conditioned with the fitted
  noise, the right model for noisy observations, from noise-free fantasies (which understates the
  fantasies' spread by about 1-2% here).

**q = 1: (a) ahead of (d), and SAAS ahead of a MAP GP.** The MAP GP has BoTorch's pre-0.12
priors (Extensions). d = log10 regret (first) - log10 regret (second) at 40 evaluations; negative
favors the first. Holm's adjustment is over (a) - (d)
and (a) - MAP, per metric.

| comparison | best evaluated point: mean d [95% interval] | p (Holm) | first better / second better | recommendation: mean d [95% interval] | p (Holm) |
|---|---|---|---|---|---|
| (a) - (d) | -0.20 [-0.32, -0.09] | 0.002 (0.002) | 33 / 15 | -0.25 [-0.46, -0.06] | 0.018 (0.018) |
| (a) - MAP GP | -0.69 [-0.82, -0.56] | < 0.001 (< 0.001) | 44 / 4 | -0.58 [-0.79, -0.39] | < 0.001 (< 0.001) |
| (d) - MAP GP | -0.50 [-0.61, -0.37] | < 0.001 | 42 / 6 | -0.33 [-0.48, -0.18] | < 0.001 |

Final regret (geometric mean over the 48 seeds): best evaluated point 2.0e-3 for (a), 3.1e-3 for
(d) and 9.8e-3 for the MAP GP; recommendation 4.7e-3, 8.3e-3 and 1.8e-2. Median compute after the
initial fit: (a) 1,844 s of NUTS and 538 s of acquisition, (d) 1,883 s and 125 s, the MAP GP 13 s
and 143 s. Of the 40 evaluated points, a median of 4 lie inside the window for (a), 3 for (d)
and 1 for the MAP GP (the initial 16 hold 0.35 on average).

Unlike Manu, where (a) and (d) ended level at `M = 8`, here (a) ends 1.6 times lower on the true
value of the best evaluated point, an oracle score a lab doesn't have, and holds that over the last
third of the run (1.5 times averaged over steps 17 to 24, -0.18 [-0.29, -0.08]). On the model's
recommendation it ends 1.8 times lower, but that is the largest of the last five steps (1.2 to 1.8
times); averaged over the last third it is 1.4 times, -0.15 [-0.31, +0.01] (p = 0.08). And (d)
saves only 15% of a run's compute, since NUTS dominates. The network is deeper (seven levels from
the inputs to yield strength, against three on Manu) and noisy, so the spread between the draws,
which (d) drops, has more nodes to compound through; on Manu's fixed models (d) already made the
final output 11-13% too narrow. The MAP GP has BoTorch's pre-0.12 priors, which BoTorch replaced
in 0.12 because they do badly as inputs are added. With the installed default priors (the audit's
reruns, 48 seeds), a MAP GP ends 2.5 times above (a) on the best evaluated point (+0.40 [+0.27,
+0.53], (a) better on 40 of 48 seeds) and 2.7 times on the recommendation (+0.44 [+0.25, +0.62]),
so the old priors account for 0.29 of the 0.69; (d), a point estimate from the same NUTS draws,
still ends 1.6 times below it. A wider acquisition search (16 restarts from 512 raw samples) isn't
shown to change that MAP arm's final regret (1.2 times lower, -0.09 [-0.26, +0.08], 20 seeds).
On the recommendation the pre-0.12 MAP GP stays 2.9 to 4.0 times behind (a) at each of the last
five steps ([audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md), findings 4, 9 and 10).

The evaluated point with the largest noisy observation is a poor choice on this network: its true
regret is 1.2e-2 for (a) (geometric mean), 6 times the best evaluated point's and 2.6 times the
recommendation's, because noise in the width and depth nodes makes points just outside the window
look inside it. A lab campaign should report the model's recommendation, not the best
measurement.

**q = 2, 4 and 8: MC pending points level with fantasy models, at 0.35-0.5 times their
compute.** Both with local starts; the fantasy models conditioned with each node's fitted noise.
d = log10 regret (MC pending points) - log10 regret (fantasy models) at 40 evaluations; positive
favors the fantasy models; Holm's adjustment over the three q, per metric.

| q | best evaluated point: mean d [95% interval] | p (Holm) | fantasy better / pending better (ties) | recommendation: mean d [95% interval] | p (Holm) | final regret (best evaluated), pending / fantasy | compute, pending / fantasy (median s) |
|---|---|---|---|---|---|---|---|
| 2 | +0.05 [-0.07, +0.18] | 0.43 (0.85) | 22 / 24 (2) | -0.03 [-0.17, +0.12] | 0.72 (1) | 2.3e-3 / 2.1e-3 | 2808 / 5693 |
| 4 | -0.17 [-0.33, -0.03] | 0.028 (0.084) | 18 / 28 (2) | -0.18 [-0.35, -0.04] | 0.030 (0.089) | 2.0e-3 / 2.9e-3 | 2519 / 6645 |
| 8 | -0.00 [-0.13, +0.14] | 0.96 (0.96) | 23 / 24 (1) | -0.01 [-0.19, +0.16] | 0.94 (1) | 2.9e-3 / 2.9e-3 | 2655 / 7308 |

On Manu, exact fantasy models were level with MC pending points at q = 2 and 4 and ahead at
q = 8 (a lead A did not confirm). Here no q favors the fantasy models, and q = 4 leans the other
way, though not after Holm's adjustment. They cost 2.0-2.8 times the compute: on this network
every fantasy conditions all 10 nodes of every configuration. Batching itself costs little here:
(a) at q = 1 ended at 2.0e-3 (best evaluated point), against 2.0e-3 to 2.9e-3 for the batches.

**Control: plain yield strength** ((a) at q = 1, 12 seeds, the same settings without the window):
median regret 7.4e-3 after the 16 initial points, 1.1e-4 after one EI evaluation (8 of 12 seeds
below 2e-4) and 2.3e-5 at the end, all below the 5.1e-3 noise on yield strength. The first EI
step finds the corner, as the smoke test did, so without the window the network could not tell
methods apart.

![The LPBF network: regret against evaluations](figures/followup_lpbf.png)

### D. (a) against (d) with more NUTS draws

EIFN at q = 1 with BoTorch's default starts, as the first session's `M = 8` runs, with longer
chains: warmup 256 and 256 samples (`M = 32`) or 512 (`M = 64`), thinning 8 (the `M = 8` runs:
warmup 128, 64 samples). Every seed and `M` has its own initial NUTS fit, shared by both arms.
d = log10 regret (a) - log10 regret (d) at cost 2240; negative favors (a), the aligned draws,
over (d), one GP per node from the median of the same draws.

| problem | M | seeds | mean d [95% interval] | p (Holm over the four new cells) | (a) better / (d) better | final regret, (a) / (d) (geometric mean) | compute, (a) / (d) (median s) |
|---|---|---|---|---|---|---|---|
| Manu | 8 (first session) | 48 | -0.00 [-0.34, +0.31] | 0.98 | 21 / 27 | 2.9e-5 / 2.9e-5 | 921 / 887 |
| Manu | 32 | 48 | -0.20 [-0.51, +0.09] | 0.21 (0.62) | 28 / 20 | 3.1e-5 / 4.8e-5 | 1645 / 1510 |
| Manu | 64 | 48 | -0.22 [-0.46, +0.03] | 0.075 (0.30) | 31 / 17 | 3.5e-5 / 5.9e-5 | 2308 / 2068 |
| 20-input Manu | 8 (first session) | 24 | +0.01 [-0.46, +0.47] | 0.96 | 10 / 14 | 6.9e-4 / 6.7e-4 | 1035 / 995 |
| 20-input Manu | 32 | 48 | -0.16 [-0.57, +0.23] | 0.44 (0.87) | 28 / 20 | 6.0e-4 / 8.6e-4 | 2394 / 2231 |
| 20-input Manu | 64 | 48 | +0.02 [-0.37, +0.43] | 0.91 (0.91) | 25 / 23 | 5.3e-4 / 5.0e-4 | 3250 / 2826 |

**Against the criterion** ((a) ahead with an interval excluding 0 would retire (d) as the
fallback): not met in any cell. Three of the four new cells lean toward (a), by up to 1.7 times
in geometric mean, and at `M = 64` on Manu the first 24 seeds alone gave -0.41 [-0.67, -0.13]
(p = 0.008), which seeds 24-47, added because time allowed, brought back to -0.22 [-0.46, +0.03].
So D does not retire (d); the case against it is C, on a deeper, noisy network.

With more draws the chains dominate the compute: at `M = 32` on Manu a run spends a median 1,500 s
in NUTS, against 141 s in (a)'s acquisitions and 13 s in (d)'s, so (d) saves 7-13% of a run across
the four cells (15% on the LPBF network).

### E. `sample_around_best` at 48 seeds: level with the local starts or better

MC pending points with BoTorch's `sample_around_best` at every greedy step (σ = 0.025, the
setting the hosted check recommended, through `NetworkQLogEI`'s `X_baseline`), on seeds 0-47 and
the first session's initial fits, paired with that session's runs with local starts
(`greedy_batch_local_starts`) and with BoTorch's default starts. Eight local-start runs per q,
rerun at this session's commit, reproduced the first session's regret histories exactly and its
points to 1e-6, so the pairing across sessions holds. d = log10 regret (`sample_around_best`) -
log10 regret (other) at cost 2240; negative favors `sample_around_best`.

| q | vs. local starts | p (Holm over q = 2, 4, 8) | sab better / local better | vs. default starts | p | final regret: sab / local / default | compute, sab / local (median s) |
|---|---|---|---|---|---|---|---|
| 2 | -0.31 [-0.62, -0.06] | 0.024 (0.073) | 30 / 18 | -1.09 [-1.44, -0.75] | < 0.001 | 8.8e-6 / 1.8e-5 / 1.1e-4 | 590 / 498 |
| 4 | -0.27 [-0.54, +0.01] | 0.064 (0.13) | 28 / 20 | -1.21 [-1.47, -0.95] | < 0.001 | 2.6e-5 / 4.8e-5 / 4.2e-4 | 449 / 340 |
| 8 | +0.01 [-0.23, +0.26] | 0.92 (0.92) | 21 / 27 | -0.65 [-0.96, -0.33] | < 0.001 | 5.1e-4 / 4.9e-4 / 2.3e-3 | 457 / 295 |

The q = 2 interval excludes 0 only with the 1e-6 floor the analysis puts on regrets before
taking logs (`analyze.py`), and the floor's effect is one run: seed 15 of the local starts went
from 2.6e-6 to 2.7e-8 at its last batch. With the regrets as recorded, q = 2 is -0.27 [-0.59,
+0.04] (p = 0.09). A rank test (Wilcoxon) gives p = 0.03 with the floor and 0.05 without it, and
without seed 45, where the local-starts run stayed at 0.17, the floored result is -0.22 [-0.44,
-0.01] (p = 0.050). The default-start column pairs `sample_around_best` with the first session's
`pending` runs, from before the qLogEI fix; against the default-start runs on the fixed code
(`_logmax`), the like-for-like arm, it is -1.00, -1.44 and -0.83 at q = 2, 4 and 8 (10, 28 and 7
times), the same conclusion.

**Against the criterion** (intervals spanning 0 at every q would let it replace the helper): missed
at q = 2 with the floor, where `sample_around_best` looks better, and met without it. No interval
excludes 0 against it either way, so it can replace `greedy_batch_local_starts`, at 1.2 to 1.5
times its compute.

**Extensions.** At q = 1, where the local starts are BoTorch's default starts (they only change
the later greedy steps), `sample_around_best` ended 2.1 times lower than the default starts:
-0.33 [-0.59, -0.07], p = 0.017, 48 seeds (the hosted check had -0.60 [-1.19, -0.09] on 10). At
q = 12 and 24, beside B's arms on the same seeds and fits, it ended level with the local starts
(-0.09 [-0.32, +0.12] and -0.09 [-0.24, +0.06]) and, like them, behind the exact fantasy models
at q = 24 (+0.30 [+0.15, +0.47], p < 0.001; at q = 12, +0.20 [-0.04, +0.44]). Two different
ways of starting the optimizer end at the same place there, behind the fantasy models, so at
large q the gap is not about where the optimizer starts.

## Issue 464 (2026-12-16): pKGFN on the lab's LPBF network

[Issue 464](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/464) asked whether
partial evaluations pay off on the lab's network, where the cheapest experiment ($1 CALPHAD)
sits upstream of everything, as `bofn_expanded_demo.py`'s staged screening assumes. The test:
pKGFN against EIFN at equal cost (the demo file's per-node costs), 48 seeds, every arm of a seed
from C's 16-point design and initial NUTS fit (`results_followup/c_lpbf/init/`), with regret on
the noiseless network. The method is [`../pkgfn_lpbf.py`](../pkgfn_lpbf.py) (its docstring has
the details), the driver [`pkgfn_lpbf.sh`](pkgfn_lpbf.sh), the analysis
[`pkgfn_analyze.py`](pkgfn_analyze.py), the tables
[`results_pkgfn/tables.md`](results_pkgfn/tables.md), and the data
[`results_pkgfn/`](results_pkgfn/) (fetched by [`fetch_pkgfn.sh`](fetch_pkgfn.sh)). Every job ran
from a snapshot of `dca04b5` on `zen3` nodes.

**pKGFN for the LPBF network.** Manu's pKGFN at q = 1 (option (a), aligned draws; mixture
fantasies, 8 of them; the largest knowledge gradient per unit cost over groups and candidates),
with the four pieces issue 464 listed:

| group (experiment) | nodes observed | new inputs | cost |
|---|---|---|---|
| calphad (CALPHAD screening) | phase fraction, solidification range | composition (3) | 1 |
| powder (atomization; PSD, flowability, density) | D50, apparent density | atomization (2) | 200 + 50 + 30 + 20 = 300 |
| energy (single tracks) | melt-pool width, depth | power, speed, spot size | 100 |
| scan (multi-track pads) | layer quality | hatch, rotation, contour | 100 |
| thermal (thermal monitoring) | residual stress | preheat, dwell | 50 |
| density (density cube) | part density | none | 200 |
| mech (tensile test) | yield strength | none | 300 |

1. **Evaluation groups.** One evaluation observes all of a group's nodes; they are fantasized
   jointly (one configuration per fantasy) and refitted together.
2. **Lineages.** Every evaluation is a record on material an earlier record made: a powder is
   atomized from one composition, single tracks are printed from one powder, and so on. A
   downstream candidate is a parent record plus the group's new inputs, and its GP inputs are the
   outputs observed along that one lineage. C's 16 initial points are 16 complete lineages.
3. **The shared atomization cost.** The powder group atomizes once and makes all three powder
   measurements, so a full pass costs 1051, which is what C's EIFN charged per evaluation; C's
   runs are a valid baseline as they are, with one asymmetry. Every EIFN evaluation, in C's runs
   and in the `sample_around_best` arm, makes a new composition and powder ($301 of the 1051),
   while pKGFN prints most of its single tracks on powders it already has. On this problem a new
   powder buys almost nothing (below, "What the lead is made of"), so part of pKGFN's lead may be
   not remaking the powder. Against an EIFN that prints only on the design powders, about half of
   the lead is left, all of it at the end of the budget
   ([PR 468's reuse arms](#pr-468s-reuse-arms-2026-12-27-eifn-that-prints-on-powders-it-already-has)).
4. **The window inside the inner maximum.** The inner value is the configuration-averaged window
   objective, with the violation in expectation over the width and depth posterior (16 fixed
   normal draws). With the plug-in window, every single track's knowledge gradient came out
   negative on seed 0 (at most -6e-4): at the window's edge, where the optimum lies, the objective
   is concave in the width and depth means. In expectation they were positive (up to 1.0e-2).

The inner maximum runs over 128 Sobol points, 128 points from BoTorch's
`sample_points_around_best` (σ = 0.025, with every record's completion as `X_baseline`) and the
recommendation. Each group gets 16 candidates, half Sobol and half the recommendation's inputs
(as they are and perturbed with σ = 0.025) on the best-scoring parent records. After each step
the group's nodes are refitted with C's NUTS settings. Regret is the recommendation's, scored two
ways: by C's rule (the best plug-in objective over a fixed 1024-point Sobol set and the completely
evaluated points) and refined with L-BFGS-B from there (`refine_recommendation_obj`, now
`saas_network.refine_recommendation`). The refined
recommendation is the fairer score for pKGFN, which completes few new points, but not a neutral
one: before 16 full evaluations EIFN's refined regret is 12 to 23% above its own C's-rule regret,
so early comparisons are read with each arm on the rule that suits it (item 1).

**Checks.** 18 new tests ([`../test_pkgfn_lpbf.py`](../test_pkgfn_lpbf.py)), among them that the
group knowledge gradient equals Manu's node by node. On ORC, Manu's pKGFN on the refactored code
reproduced the first session's q = 1 runs exactly for seeds 0-2: 10 steps each, the same node,
input, knowledge gradient, cost and regret at every step, at `ea77685` (job 16439451) and at
`dca04b5` (job 16439781).

**Arms**, all at q = 1, 48 seeds, from C's initial fits:

| arm | job | cost of a full pass | wall-time cap |
|---|---|---|---|
| pKGFN (a), the file's costs | 16439777 (seeds 20 and 42: 16440242) | 1051 | 3 h 10 min |
| pKGFN (d) (the median draw, C = 1) | 16439778 | 1051 | 3 h 10 min |
| pKGFN (a), atomization 20 instead of 200 | 16439779 | 871 | 3 h 10 min |
| EIFN, `sample_around_best` (σ = 0.025), refined recommendation recorded | 16439780 | 1051 | none (24 evaluations) |
| EIFN, C's runs (default local starts) | the third session's C ([`results_followup/c_lpbf/`](results_followup/c_lpbf/)) | 1051 | none |
| pKGFN (a), the file's costs, continued | 16444610 (23 seeds resumed as 16576486) | 1051 | 48 h: 25 of 48 finished; the 23 that died at the file quota finished when resumed |
| pKGFN (d), continued | 16443546 | 1051 | 9 h: 47 of 48 finished, 1 stopped at 23.7 |

A pKGFN step costs one group (1 for CALPHAD, 100 for single tracks); EIFN spends one full pass
per evaluation, so the budget, 24 full passes after the design, is 25,224 for pKGFN. That is
hundreds of steps, each a NUTS refit of the group's nodes and a knowledge gradient over seven
groups, so the 3 h 10 min arrays measured the first part of the budget and the two long arrays
carried the same runs to the end. They repeat the 3 h 10 min runs step for step: for each arm,
all 48 seeds log the same group, cost and both regrets at every step both made. (A first count
said 47 of 48: the analysis had read a logged regret of 0.0000 as its floor, 5e-5, before
comparing, which printed as 0.0001. It now compares the logged figures.) The tables below use the
long arms for (a) and (d).

**Regret against cost.** Geometric-mean regret (×10⁻³) over the 48 seeds after the 16-point design,
at budgets counted in full evaluations of each run's own cost model (1051; 871 for the
atomization-20 arm). A count in parentheses is how many runs reached that budget, when not all did;
a blank means fewer than half did. All tables, with intervals, are in
[`results_pkgfn/tables.md`](results_pkgfn/tables.md).

![Regret against cost on the LPBF network: pKGFN (a), (d) and (a) at atomization 20 against EIFN](figures/pkgfn_lpbf_regret.png)

| arm, refined recommendation | 0 | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|---|
| pKGFN (a) | 23.8 | 7.7 | 8.2 | 7.5 | 5.5 | 4.7 | 3.6 | 3.5 |
| pKGFN (d) | 33.3 | 13.9 | 9.1 | 6.9 | 5.8 | 5.4 | 5.5 | 4.5 (47) |
| pKGFN (a), atomization 20 (3 h 10 min) | 23.8 | 8.1 | 8.2 (47) |  |  |  |  |  |
| EIFN, `sample_around_best` | 23.8 | 13.2 | 12.3 | 9.9 | 8.6 | 8.9 | 6.6 | 5.4 |

| arm, recommendation by C's rule | 0 | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|---|
| pKGFN (a) | 24.8 | 15.3 | 15.2 | 7.8 | 4.7 | 3.9 | 3.7 | 3.5 |
| pKGFN (d) | 33.2 | 17.9 | 15.9 | 11.0 | 6.2 | 4.3 | 4.5 | 3.7 (47) |
| pKGFN (a), atomization 20 (3 h 10 min) | 24.8 | 15.8 | 16.2 (47) |  |  |  |  |  |
| EIFN, `sample_around_best` | 24.8 | 10.8 | 10.8 | 8.8 | 8.4 | 7.5 | 5.4 | 5.5 |
| EIFN, C's runs | 24.8 | 9.5 | 8.7 | 6.0 | 5.8 | 6.2 | 6.8 | 4.7 |

Every (a) run now reaches 24, as every EIFN run does, since the 23 resumed runs finished
([The reruns](#the-reruns-2026-12-17-to-12-20)); so does every (d) run but seed 1, which its
9 h cap stopped at 23.7. The resumed runs' regrets come from their results files at full precision; the
logs they were read from before gave four decimals, which moves two (a) cells at 2 by 0.1 (C's
rule 15.4 to 15.3; refined 7.72 to 7.73). `tables.md` counts the seeds per arm at each budget.

Paired differences in log10 regret (negative favors the first arm), [95% interval], p, and the
seeds each arm did better on, on all 48 seeds (47 where marked):

| first - second | score | at 2 | at 4 | at 8 | at 12 | at 16 | at 20 | at 24 |
|---|---|---|---|---|---|---|---|---|
| pKGFN (a) - EIFN `sab` | refined | **-0.23 [-0.41, -0.08]**, p = 0.006, 29/19 | -0.18 [-0.35, -0.02], p = 0.044 | -0.12 [-0.29, +0.05] | -0.19 [-0.32, -0.07], p = 0.004 | **-0.28 [-0.43, -0.13]**, p < 0.001, 31/17 | **-0.26 [-0.45, -0.08]**, p = 0.008, 30/18 | **-0.19 [-0.34, -0.05]**, p = 0.015, 31/17 |
| pKGFN (a) - EIFN `sab` | C's rule | +0.15 [+0.04, +0.26], p = 0.010, 14/33 | +0.15 [+0.04, +0.25] | -0.06 [-0.21, +0.09] | -0.25 [-0.42, -0.08], p = 0.004 | **-0.28 [-0.44, -0.12]**, p = 0.001, 33/15 | -0.17 [-0.33, -0.01], p = 0.05, 33/15 | **-0.20 [-0.34, -0.06]**, p = 0.007, 32/16 |
| pKGFN (a) - EIFN, C's runs | C's rule | +0.21 [+0.09, +0.32], p = 0.001 | +0.24 [+0.12, +0.37] | +0.11 [-0.07, +0.29] | -0.09 [-0.26, +0.06] | -0.19 [-0.36, -0.04], p = 0.02 | **-0.27 [-0.42, -0.09]**, p = 0.003, 34/14 | -0.12 [-0.30, +0.06], p = 0.21, 26/22 |
| pKGFN (d) - EIFN `sab` | refined | +0.02 [-0.13, +0.17] | -0.13 [-0.28, +0.02] | -0.16 [-0.37, +0.04] | -0.17 [-0.37, -0.01], p = 0.05 | **-0.22 [-0.37, -0.07]**, p = 0.008, 29/19 | -0.07 [-0.23, +0.07], p = 0.35 | -0.09 [-0.24, +0.06] (47), p = 0.23 |
| pKGFN (d) - EIFN `sab` | C's rule | +0.22 [+0.10, +0.33] | +0.17 [+0.06, +0.28] | +0.09 [-0.05, +0.23] | -0.13 [-0.31, +0.05] | **-0.24 [-0.44, -0.06]**, p = 0.02 | -0.08 [-0.25, +0.09], p = 0.37 | **-0.20 [-0.35, -0.04]** (47), p = 0.015, 31/16 |
| pKGFN (d) - EIFN, C's runs | C's rule | +0.28 [+0.17, +0.38] | +0.26 [+0.13, +0.39] | +0.26 [+0.11, +0.41] | +0.03 [-0.13, +0.19] | -0.16 [-0.33, +0.01], p = 0.08 | -0.18 [-0.33, -0.00], p = 0.045 | -0.11 [-0.30, +0.09] (47) |
| pKGFN (a) - pKGFN (d) | refined | -0.26 [-0.42, -0.08], p = 0.006 | -0.04 [-0.19, +0.10] | +0.04 [-0.14, +0.23] | -0.02 [-0.16, +0.14] | -0.06 [-0.23, +0.10] | -0.18 [-0.37, -0.01], p = 0.04, 29/19 | -0.10 [-0.28, +0.08] (47), p = 0.26 |
| atomization 20 - the file's costs, (a) | refined | +0.02 [-0.09, +0.12], p = 0.68 | -0.03 [-0.12, +0.06] (45) | | | | | |

How much of the lead at 16 is left at 24, on the same seeds (the per-seed change in d from 16 to
24, positive when EIFN gains; the regret ratio is EIFN's geometric-mean regret over pKGFN's):

| first - second | score | seeds | d at 16 | d at 24 | change, 16 to 24 | share of the lead gone | regret ratio at 16, 24 |
|---|---|---|---|---|---|---|---|
| pKGFN (a) - EIFN `sab` | refined | 48 | -0.28 | -0.19 | +0.09 [-0.03, +0.21], p = 0.15 | 32% | 1.90, 1.54 |
| pKGFN (a) - EIFN `sab` | C's rule | 48 | -0.28 | -0.20 | +0.08 [-0.02, +0.20], p = 0.14 | 30% | 1.91, 1.57 |
| pKGFN (a) - EIFN, C's runs | C's rule | 48 | -0.19 | -0.12 | +0.07 [-0.09, +0.24], p = 0.38 | 37% | 1.57, 1.33 |
| pKGFN (d) - EIFN `sab` | refined | 47 | -0.22 | -0.09 | +0.12 [+0.00, +0.25], p = 0.07 | 57% | 1.64, 1.24 |
| pKGFN (d) - EIFN `sab` | C's rule | 47 | -0.28 | -0.20 | +0.08 [-0.04, +0.22], p = 0.26 | 28% | 1.89, 1.58 |

1. **The lead holds from about 12 full evaluations to the full budget and is largest at 16;
   EIFN closes about a third of it by 24.** pKGFN (a)'s refined recommendation is ahead of EIFN with
   `sample_around_best` at every budget: 1.7 times lower regret at 2 (p = 0.006), 1.5 at 4
   (p = 0.044), 1.3 at 8 (interval reaching 0), 1.6 at 12 (p = 0.004), 1.9 at 16 (-0.28 [-0.43,
   -0.13], p < 0.001, better on 31 of 48 seeds), 1.8 at 20 (p = 0.008) and **1.5 at 24** (-0.19
   [-0.34, -0.05], p = 0.015, better on 31 of 48). C's rule recommends only from a fixed 1024-point
   Sobol set and the *completely* evaluated points. By that rule pKGFN trails at 2 and 4, since it
   completes almost no points early (a median of 0 new tensile tests in the first 3 h 10 min). It
   leads from 12 on: 1.9 times at 16 (p = 0.001) and 1.6 times at 24 (-0.20 [-0.34, -0.06],
   p = 0.007, better on 32 of 48). Against C's EIFN runs, the baseline issue 464's ORC request
   named, it is 1.6 times lower at 16 (p = 0.02), 1.9 at 20 (p = 0.003) and 1.3 at 24 (-0.12
   [-0.31, +0.06], p = 0.21, better on 26 of 48); against the two EIFN arms pooled, 1.4 times at 24
   (-0.16 [-0.29, -0.03], p = 0.020). So "at every budget" holds on the refined score only. C's
   rule can't credit pKGFN early (no point of its grid scores below 1.06e-2, and no pKGFN run gets
   under that before it completes a lineage), but the refined score favors pKGFN early too, since
   it is the worse of the two for EIFN. With each arm on the rule that suits it (pKGFN refined,
   EIFN pooled by C's rule), pKGFN (a) is level over budgets 1 to 6 (-0.06 [-0.15, +0.03]), so the
   early lead isn't established. From about 12 on it leads by either rule against either arm:
   -0.24 [-0.37, -0.11] over budgets 12 to 24, refined against `sample_around_best`, and -0.21
   [-0.32, -0.10] by C's rule against both arms pooled. At 24 alone the per-seed ratios are
   heavy-tailed (the median ratio is 1.25 times), and without its two most favorable seeds the
   refined lead is -0.13 (p = 0.055); at 16 it survives that. Over the last 8 full evaluations
   EIFN gains more: its
   refined regret falls from 8.9 to 5.4 ×10⁻³ while pKGFN (a)'s goes from 4.7 to 3.5. On the same
   48 seeds the refined lead goes from 1.9 times at 16 to 1.5 at 24: EIFN closes 32% of it (30% by
   C's rule). The per-seed change, +0.09 [-0.03, +0.21] (p = 0.15), has an interval reaching 0, so
   the 48 seeds don't show that EIFN closes the gap at all, only that it closes at most about
   three quarters of it. The 25 seeds that had finished before (2.4 times at 16 to 1.4 times at 24)
   overstated the closing: they were the easier seeds, on which EIFN's regret at 24 was 4.6 ×10⁻³
   against 6.5 on the other 23.
2. **pKGFN (d) runs level with (a) through 16, then falls a little behind.** (d)'s median draw
   makes a worse initial recommendation (33 against 24 ×10⁻³), it trails (a) at 2 (-0.26 in (a)'s
   favor, p = 0.006), as (d) trailed (a) for EIFN in C, and it is level with (a) from 4 to 16
   (-0.06 to +0.04). Over the last third (a) leans ahead: 1.5 times at 20 (-0.18 [-0.37, -0.01],
   p = 0.04) and 1.3 at 24 (-0.10 [-0.28, +0.08], 47 seeds, p = 0.26). Against EIFN, (d) leads at
   16 on both scores (1.7 times; p = 0.008 refined, p = 0.02 by C's rule). At 24, on 47 seeds, its
   refined lead is 1.2 times with an interval reaching 0 (-0.09 [-0.24, +0.06]), 57% of its lead
   at 16 gone; by C's rule it is 1.6 times (-0.20 [-0.35, -0.04], p = 0.015). Against C's EIFN
   runs, by C's rule, (d) is 1.4 times lower at 16 (p = 0.08) and 1.3 times at 24 (interval
   reaching 0). Its steps take a quarter of (a)'s wall-clock time (an eighth in core-seconds, since
   (a) ran on 2 threads; below), so it is the cheaper way to about the same regret through 16;
   past that (a) is the safer choice: at 24 it is ahead of EIFN with `sample_around_best` under
   both scores, and 1.3 times ahead of C's runs with an interval reaching 0.
3. **The shared atomization cost does not drive it.** At $20 instead of $200 a composition, pKGFN
   (a) atomizes more in its first 3 h 10 min (26 powders over the 48 runs instead of 1) and ends
   level with the file's costs (+0.02 [-0.09, +0.12] at 2; -0.03 at 4). Those budgets count each
   arm's own full passes (871 against 1051), so at 2 and 4 the atomization-20 arm had spent 17%
   less; the conclusion doesn't depend on it.
4. **Partial evaluations pay off most in the middle of the budget.** pKGFN's regret falls
   fastest early, while it spends on single tracks and pads, and flattens after about 20 full
   evaluations: (a)'s refined regret is 4.7, 3.6 and 3.5 ×10⁻³ at 16, 20 and 24, while EIFN keeps
   improving to the end, one complete lineage at a time (8.9, 6.6 and 5.4). So the gain is largest
   for a campaign that stops at about two thirds of this budget, and at the full budget it is 1.3
   to 1.5 times, depending on the EIFN arm.

**Where pKGFN spends its budget, and how often it stops at CALPHAD.** Share of each run's spend
and evaluations per run, over the whole run (means over the 48 runs, every one to the full
budget) and, for (a), over its first 3 h 10 min.
[`results_pkgfn/tables.md`](results_pkgfn/tables.md) has medians, the continuation counts and
the atomization-20 arm.

![Where pKGFN spends its budget, by evaluation group](figures/pkgfn_lpbf_spend.png)

| group | (a), whole run: spend | evaluations | (d), whole run: spend | evaluations | (a), first 3 h 10 min: spend | evaluations |
|---|---|---|---|---|---|---|
| calphad | 0.5% | 127.1 | 0.3% | 87.4 | 0.8% | 49.7 |
| powder | 1.6% | 1.4 | 1.1% | 0.9 | 0.1% | 0.0 |
| energy (single tracks) | 61.8% | 156.3 | 68.8% | 173.9 | 76.7% | 51.8 |
| scan | 13.9% | 35.3 | 12.1% | 30.6 | 12.7% | 8.8 |
| thermal | 2.2% | 11.4 | 1.7% | 8.7 | 1.8% | 2.4 |
| density | 8.3% | 10.6 | 6.5% | 8.2 | 5.1% | 1.8 |
| mech (tensile) | 11.6% | 9.8 | 9.4% | 7.9 | 2.9% | 0.8 |

The money moves downstream as the run goes on. (a)'s share of spend in each third of the budget
(mean over the 48 runs; `tables.md` has (d) and the evaluations per run):

| (a), full evaluations | calphad | powder | energy | scan | thermal | density | mech | atomizations (runs) | tensile tests |
|---|---|---|---|---|---|---|---|---|---|
| 0 to 8 | 0.7% | 0.2% | 74.1% | 12.8% | 1.9% | 6.2% | 4.0% | 3 (3) | 53 |
| 8 to 16 | 0.4% | 1.9% | 57.2% | 14.3% | 2.2% | 8.8% | 15.1% | 26 (18) | 203 |
| 16 to 24 | 0.4% | 2.6% | 54.3% | 14.7% | 2.5% | 10.0% | 15.5% | 36 (25) | 212 |

pKGFN screens a composition at about every third step and almost never follows it up. Over the
whole run, **99% of the screened compositions stopped at CALPHAD**: 6044 of the 6100 (a) screened
in its 48 runs, and 4158 of 4197 for (d). The few it atomized came late. (a) atomized 56 new
compositions in 34 of its 48 runs (at most 3 in a run): 3 in the first third of the budget, 22 in
the second and 31 in the last, the median after 16.7 full evaluations (the earliest after 4.1).
Of those 56, 11 went no further than the powder, 26 reached single tracks, 11 pads, 2 thermal
monitoring, 3 a density cube and 3 a tensile test: three complete lineages from a new
composition in 48 runs. (d) atomized 39 new compositions in 25 of its 48 runs (6, 7 and 26 by
third, the median after 18.0), and 7 of them reached a tensile test. In the first 3 h 10 min,
every one of the 2385 compositions (a) screened stopped at CALPHAD (its one new powder was of a
design composition); with atomization at $20, 1748 of the 1754 whose fate is known did. Most of
the money goes to single tracks on the 16 design powders (62% over the whole run, 74% in its
first third), then pads. After the first third about a quarter of the spend goes to density
cubes and tensile tests, against a tenth before, which complete lineages. So partial evaluation
pays off here through the process side of the network (energy and scan, which decide the window),
not through staged screening of compositions, and on this problem that is the right choice.
Composition and powder barely affect the outcome: with the process re-tuned, the best of a seed's
16 design powders is within 0.4e-3 of the optimum (median 0.12e-3; any design powder within
1.6e-3), against final regrets of 3.5e-3 for pKGFN (a) and 5.4e-3 for EIFN, and the recommended
powder accounts for 8% of either arm's final regret (0.43 of 5.58e-3 and 0.62 of 7.86e-3, in
arithmetic means). A rule with perfect foresight would also leave screened compositions at
CALPHAD, so this problem can't test the staged screening that `bofn_expanded_demo.py` assumes;
that needs a network on which the best starting powder leaves more regret than the methods reach
([audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md), finding 1).

**What the lead is made of.** The melt-pool measurements those single tracks buy. pKGFN measures
width and depth for $100 on a powder it has, where EIFN pays $1,051 for a full pass with a new
powder. At 24, (a) had 172 such measurements to EIFN's 40 (4.3 times), and its recommendations
scatter about half as widely around the keyholing limit, where the optimum sits (standard deviation
of the true constraint value 0.0053 against 0.0114). The lead is all in window violation: -2.65e-3
of violation in a -2.28e-3 difference in mean regret, with a little yield given up (+0.37e-3). 86%
of pKGFN's single tracks are at or near its current recommendation, on a median of 15 powders a
run. At equal numbers of melt-pool measurements (4 to 16 each) the two methods are level, so the
lead is the count that equal cost buys, not a better use of each measurement (the audit's finding
2). Part of it may be the powder (its finding 7). Priced as prints on a powder already made ($750),
the committed runs put pKGFN (a)'s refined lead over spends of 9.3 to 17.1 full evaluations at 1.4
times (-0.15 [-0.26, -0.03], p = 0.019) instead of 1.7 (-0.23 [-0.34, -0.12]), and (d)'s at 1.2
times with an interval reaching 0. In a rerun on a MAP model with current priors (21 seeds), an
EIFN that printed only on the design powders, charged $750, was level per evaluation with one that
atomized every time, and at equal spend ended 1.4 times lower on the model's recommendation (-0.15
[-0.41, +0.12]) and 1.6 times on the best evaluated point (-0.20 [-0.36, -0.04], p = 0.03).
Printing on a powder already made is itself a partial evaluation, so "partial evaluations beat full
ones" still stands. PR 468 then tested whether the lead needs pKGFN's knowledge gradient and
lineages or only that shortcut, which EIFN can take too. Against an EIFN that prints only on the
design powders, on the same 48 seeds, about half of the lead is left over 12 to 24 full
evaluations (1.35 times, p = 0.04), all of it at 20 and 24
([PR 468's reuse arms](#pr-468s-reuse-arms-2026-12-27-eifn-that-prints-on-powders-it-already-has)). Both methods also recommend on the violating side of the keyholing limit:
the refined recommendation maximizes a plug-in objective, which picks the place where the modeled
limit is most optimistic. Taking the window in expectation over the width and depth posterior, as
pKGFN's knowledge gradient already does, lowered both arms' regret about 1.4 times on 37 refit
seeds (1.44 times for pKGFN (a), 1.33 for EIFN) and left the lead where it was (-0.21 under the
plug-in rule, -0.25 under the expected one).

The knowledge gradient pKGFN logged by group is below. The table gives medians over the steps that
computed it for every group, per unit cost, over the whole run: all 48 (a) runs' steps but the
7,665 the resumed runs repeated from their logs (which computed only the logged group's), so 8369
steps of the 25 runs that finished first and the last 849 of the other 23 (9218 in all); 48 (d)
runs, 15,251 steps. [`results_pkgfn/tables.md`](results_pkgfn/tables.md) has the rest and the 3 h
10 min runs:

| group | (a): KG per unit cost | positive | chosen | (d): KG per unit cost | chosen |
|---|---|---|---|---|---|
| calphad | 1.4e-07 | 100% | 34% | 7.0e-08 | 28% |
| powder | 6.5e-09 | 87% | 0% | 1.1e-09 | 0% |
| energy | 2.4e-07 | 99% | 44% | 2.8e-07 | 55% |
| scan | 7.4e-08 | 99% | 11% | 3.4e-08 | 10% |
| thermal | 3.1e-08 | 97% | 4% | 4.1e-09 | 3% |
| density | -7.9e-09 | 44% | 4% | -6.6e-11 | 3% |
| mech | -1.2e-09 | 49% | 3% | 2.9e-09 | 2% |

Per unit cost, CALPHAD's logged median (1.4e-07 over the whole run, 9e-07 in the first 3 h 10 min,
at $1) is within a factor of 2 of single tracks and 21 times atomization's (70 times early; 24
times early at $20). That is what the rule acted on, not what a screen is worth. A logged knowledge
gradient is a gain (how much the best inner point beats the current recommendation under a fantasy,
never negative) plus a drift (how much the fantasies move the current recommendation's own value),
and the drift isn't information: the equal weights of the 8 configurations and the plug-in means
through the network give it a fixed sign per candidate. For single tracks the gain is most of the
value. For every other group the drift is: at the starting states of 24 runs the gain is exactly 0
for 89% of the CALPHAD candidates, 82% of the pads, 96% of the thermal candidates and 62% of the
powders (13% of the single tracks), and at 5 of 7 later states rebuilt exactly, the step the run
bought had a gain of exactly 0 in all or all but one of its redrawn fantasies. By gain per dollar
the best powder is level with or above the best CALPHAD screen at all 7 of those states, and a rule
on gain alone would most often have bought a single track at 6 of them and an atomization at the
seventh. Part of the zero gain is the inner set: its 257 discrete points can't register a screen of
a composition that none of the good points is near
([audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md),
finding 3). So the table describes the rule's choices, not the value of each kind of measurement;
the screens cost under 1% of the budget. The density and tensile groups have candidates only when
an unfinished lineage waits for them (14-49% of steps), and their knowledge gradient is often
negative: with mixture fantasies and a discrete inner set the estimate is noisy around 0 for a
group that adds no inputs.

**Compute and memory.** A pKGFN step is a group refit (NUTS) plus the knowledge gradient over
seven groups: a median of 69 s for (a) and 39 s for (d) (whose acquisition is 4 times cheaper),
against 128 s per EIFN evaluation. Per full evaluation's worth of budget, pKGFN (a) used about 10
times EIFN's wall-clock compute (1246 s against 128 s; (a) ran on 2 threads and EIFN on 1, so
about 20 times in core-seconds) and (d), on 1 thread, about 4 times (492 s). The (a) processes grew
by about 80 MB a step until the 10 GB Slurm limit killed them: 32 of 48 (a) runs and 25 of 48 at
atomization 20, at 10.0-10.1 GiB, and 7 of 48 (d) runs at their 6 GB. The live tensors stay at
about 34 MB. Part of the growth is glibc's allocator fragmenting: with
`MALLOC_MMAP_THRESHOLD_=65536 MALLOC_TRIM_THRESHOLD_=0` a run stayed flat at about 0.5 GB on a
runner without changing its numbers (six steps), and on ORC its resident memory between steps
stays at 1.5-2.2 GB. But each step's peak still grows by about 100 MB on ORC (steps 27-35 of the
second long try). A probe on a runner ([`memprobe_pkgfn.py`](memprobe_pkgfn.py): seed 1, 12
steps, the peak of each phase reset before it) puts the growth in the knowledge-gradient step:
its peak rose from 1.06 to 1.61 GB (480 to 840 MB above the memory it started from), while the
NUTS refit added nothing and the refinement a steady 0.33 GB. That step conditions 8 candidates
x 8 fantasies x 8 draws at once and propagates them over the 257 inner points, so its working
set likely grows with the groups' training sets. With `--chunk 2` (2 candidates at a time) the
step's peak was 0.65-0.79 GB over the first 8 steps instead of 1.05-1.47 GB, with the same
choices and regrets at every step and 7% more acquisition time, so the (a) long array runs with
it. On ORC its peaks were 0.96-1.26 GB at steps 22-27, against 2.06-2.88 GB at step 27 with
chunk 8 (16442796). The killed
runs' logs carry every step's group, cost and both regrets, so the analysis reads them from
there; option (a)'s step 0 is EIFN's, identical on all 39 runs with a results file.

Over the full budget, a pKGFN (a) step took a median of 186 s (48 runs, 292 to 437 steps). The
knowledge gradient's cost grows with the groups' training sets: a median of 29 s over a run's
first 20 steps and 310 s over its last 20, with NUTS at 38 s by then. The 25 (a) runs that
finished first took 13.0 to 19.7 h (median 17.5 h). Run from the start, the other 23 would have
taken about 20 to 30 h: their acquisitions and refits add up to 18.5 to 27.4 h (the history's
`wall`, which counts a repeated step at its logged times), and the bookkeeping adds 6 to 10%.
That is a median of about 2700 s of wall-clock compute per full evaluation's worth of budget, 21
times EIFN's 128 s (43 times in core-seconds, since (a) ran on 2 threads and EIFN on 1). (d), on 1
thread, took 2.8 to 8.6 h (median 4.7 h), 630 s per full evaluation, 5 times EIFN's.
With `--chunk 2` and the allocator settings, the 25 (a) runs peaked at 9.7 to 16.0 GiB (median
13.1) by their own count, and at 8.9 to 20.4 GiB by Slurm's with the died runs included, under
their 32 GB. The 23 resumed runs peaked at 11.7 to 24.1 GiB (median 16.3) of their 96 GB. (d)
peaked at 4.0 to 10.6 GiB of its 16 GB.

### The full budget (2026-12-17)

**What ran.** (d) 16443546 (9 h cap, 16 GB) finished all 48 seeds by 16:57 UTC on Dec 16, after
2 h 47 min to 9 h 01 min; seed 1 stopped at the 9 h cap at 23.7 full evaluations. (a) 16444610
(`--chunk 2`, the allocator settings, 32 GB, 48 h cap) started at 08:55 UTC on Dec 16. Its first
25 seeds finished in 13.0 to 19.7 h. The other 23 failed together between 04:48 and 04:59 UTC on
Dec 17, after 19 h 53 min to 20 h 04 min.

**Why 23 failed: ORC's home file quota.** ORC's home reached its 2,000,000-file quota on Dec 17,
and from then on it refused every write, even to an existing file. At 22:28 UTC it still had 0
files free, and rewriting a log failed with `Disk quota exceeded`. The 23 logs last wrote between
04:37 and 04:44 UTC, at the end of a step, and stop there without an error line. Their Slurm
outputs, `/usr/bin/time` reports and provenance records were never written. sacct gives
`FAILED`, exit code 1, and peaks of 8.9 to 20.4 GiB of 32 GB, so memory did not stop them. They
had reached 16.5 to 24.0 full evaluations (median 21.5). Until their reruns finished, the
analysis read them from their logs up to their last step, like the runs killed for memory, so
all 48 seeds counted at 16, 43 at 20 and the 25 that finished at 24. Since Dec 20 the resumed
runs (16576486, [below](#the-reruns-2026-12-17-to-12-20)) take their place, and all 48 count
at every budget.
[`results_pkgfn/died_16444610.json`](results_pkgfn/died_16444610.json) records each of these
tasks from sacct (UTC start and end, state, exit code, peak memory), with its log's size and
sha256 and its last step and cost. It was written on the runner, since ORC refused the writes.
For 11 of these seeds, `pk_lpbf/provenance/step3_pkgfn_a_long_seed{S}.json` is the record of an
earlier try (16440246, killed for memory), whose log the later tries overwrote.

**Fetching without writing on ORC.** `fetch_pkgfn.sh` used to pack and unpack on ORC to check
every file (`pack.tgz`, `.packx`, `sums.txt`), which a full home refuses. Now a Python filter on
ORC hashes every member of the tar stream and passes the stream on gzipped, and the runner checks
each file it unpacks against those hashes: 1376 files from the first session's folder, every
sha256 matched. Hashing the stream also keeps the check exact for logs that running tasks are
still writing. `unscrub_logs.py` couldn't rewrite the 3 logs with a scrubbed number on ORC, so it
ran on the runner's copy, and `MANIFEST.csv` gives ORC's sha256 for those 6 files (3 logs, 3
provenance records) next to the repo's.

### The reruns (2026-12-17 to 12-20)

**Two reruns, and both died at `/nobackup`'s quota.** A run writes its records (the inputs it
chose) only when it ends, so the died runs' choices went with them; their logs keep each step's
group, knowledge gradient per unit cost, cost and regrets. On Dec 17 the 23 seeds ran again
twice, in a folder under `/nobackup`, since home still refused writes:

- **From the start**, 16494002: the same snapshot (`dca04b5`) and settings, 64 GB and a 58 h cap,
  from 22:36 UTC.
- **Resumed from the died logs**, 16494800 (tag `_long3`, at `f7dbcc5b`, 64 GB and the long
  array's 48 h cap), from 23:20 UTC. Each run repeats its died log's steps, then carries on
  (`pkgfn_lpbf.py`'s `replay_log`, in [`pkgfn_replay.py`](pkgfn_replay.py) since 2027-01-02;
  `step3 --replay-log`). Every step is a deterministic function
  of the seed and the steps before it, and the replay is the only change since `dca04b5` to the
  code the runs use. A repeated step computes the knowledge gradient of the logged group only
  (the groups before it still draw their candidates, which keeps the generator in step). It must
  give the logged group and cost, the logged knowledge gradient per unit cost to within 1% and
  both regrets to within 1.5e-4, or the run stops. A check job (16494676) cut seed 0's log to 5
  steps (and a sixth line cut short, as a dying process leaves one) and ran 8 steps. All 8, the 5
  repeated and the 3 searched after them, matched seed 0's finished run in every field of the
  history (group, parent, inputs, knowledge gradient, cost, both regrets, the refined
  recommendation), and so did all 120 records.

Both died, with the knowledge-gradient probe, between 00:44 and 01:04 UTC on Dec 18. `/nobackup`
is a VAST folder with its own 2,000,000-file quota, separate from home's, and it reached it at
about 00:43. Nearly all of its files are in two folders that are not this thread's: another
thread's run folder and another repo's folder. As on Dec 17, every task died at its next log line
with no error (the traceback could not be written either), its Slurm output stayed empty, and
sacct gives `FAILED` with exit code 1. By then 16494002 had redone 83 to 114 steps per seed, and
16494800 had repeated 104 to 130 of the 261 to 381 logged steps.
[`results_pkgfn/followup/died_dec18.json`](results_pkgfn/followup/died_dec18.json) records all 66
tasks from sacct (UTC start and end, state, exit code, peak memory), with each log's size,
sha256, steps, repeated steps and last step and cost. On Dec 20 at 06:45 UTC `/nobackup` still
had 2,000,000 of 2,000,000 files in use, and home had about 136,000 free.

**Resuming gives the run that died.** All 2,215 steps that 16494002 made from the start match the
died logs in every field a log line records (group, knowledge gradient per unit cost, cost, both
regrets), on all 23 seeds, and so do all 2,686 steps 16494800 repeated (`summary.json`'s
`reruns_match_died_logs`). With the long arrays, which repeat the 3 h 10 min runs over 5,533 steps
of (a) and 12,573 of (d) (`long_matches_short`), and the replay check's 3 steps searched after a
replay, this says a run is a deterministic function of its seed and settings on these nodes. A
resumed run that finishes is the run that died, carried on. A run from the start to the end would
check the same thing over the later steps as well, at about 20 to 30 h a seed; nothing so far
suggests the code is less deterministic there, so 16494002 is not run again.

**Resumed again, from home: 16576486.** `pkgfn_lpbf.sh resume-a-long` at `25092723` (tag
`_long4`, 96 GB, 48 h cap) resumes the 23 seeds from copies of the died logs (the same sha256 as
`results_pkgfn/pk_lpbf/logs/pkgfn/`), in a folder in home. It uses the settings of 16444610 (2
threads on zen3 nodes, chunk 2, the allocator settings) and adds `step3 --quota-safe`. A VAST
folder at its quota refuses even an append to an open log. With the flag, the run's output goes
through `QuotaSafeStream`, which keeps the bytes a write refuses (EDQUOT or ENOSPC) and sends them
ahead of the next write, and the result file is tried again every 10 minutes. Nothing the run
computes changes: two tests check it, and a smoke run on the runner repeated seed 0's first 2
logged steps exactly and searched a third that matches its log. All 23 tasks started at 06:52 UTC
on Dec 20, and **all 23 finished** (`COMPLETED`, exit code 0) between 12:47 and 23:58 UTC that
day, after 5.9 to 17.1 h. Each repeated its whole died log, 261 to 381 steps a seed and 7,665 in
all, every step exactly as logged, then carried on to the full budget: 849 new steps, for 292 to
437 steps a run (`summary.json`'s `reruns_match_died_logs`: `resumed_home` compares the results
files with the died logs, `resumed_home_logs` the logs). No log has `differs from its log`.
Peak memory was 11.7 to 24.0 GiB of the 96 GB by Slurm's count. The seeds ended well before the
estimate made from their logs at 11:45 (13:15 UTC on Dec 20 to 06:30-10:00 on Dec 21): seed 2,
expected last, ended at 21:52, and seed 1 last of all, at 23:58. A resumed run's 48 h cap counts
from the resume, and none came near it. The analysis puts each resumed run's result in place of
its seed's died log. A repeated step keeps the logged times (`acq_seconds_log`,
`fit_seconds_log`), and the history's `wall` adds them up, so it reads as the run that died,
carried on.

The runs came in on Dec 23 (119 files, every sha256 matched; [Data](#issue-464-follow-ups-2026-12-17-to-12-20)):

```bash
RUN_REMOTE=dal_hpc/runs/468-50334269302 DEST=benchmarks/partial_kgfn/orc/results_pkgfn/resume \
  bash benchmarks/partial_kgfn/orc/fetch_pkgfn.sh
python -m benchmarks.partial_kgfn.orc.pkgfn_analyze
```

### A higher-fidelity knowledge gradient: the probe (2026-12-17)

Issue 464's runs use 8 mixture fantasies and 257 points in the inner maximum (128 Sobol, 128
local, the recommendation). The probe ([`pkgfn_probe.py`](pkgfn_probe.py), tables in
[`results_pkgfn/followup/probe_tables.md`](results_pkgfn/followup/probe_tables.md)) reran pKGFN
(a) on a few seeds from the same state as the full-budget runs, at `dca04b5`, with chunk 8 (the
same choices as chunk 2, with more memory) and a 3 h cap:

| arm | job | seeds | memory requested |
|---|---|---|---|
| f32: 32 fantasies, 257 inner points | 16494110 | 0, 3, 6, 7, 8, 9, 13, 18 | 96 GB |
| i1025: 8 fantasies, 1025 inner points | 16494111 | the same | 96 GB |
| f32_i1025: 32 fantasies, 1025 inner points | 16494112 | 0, 3, 6, 7 | 192 GB |

Every task died after 2 h 6 min to 2 h 23 min at `/nobackup`'s file quota, so the probe is read
from its logs: 36 to 54 steps for f32 and i1025 (1.5 to 3.5 full evaluations), 14 to 19 for
f32_i1025 (0.7 to 1.05). A probe run and its base run agree until the first step where they
choose differently, so at step 1 their knowledge gradients are computed on the same models and
candidates, and past the first difference only their regrets compare.

| arm | step 1: same choice (same group) | first differing step, median | refined regret, probe minus base, at 0.5 / 1 / 1.5 / 2 | C's rule, the same | acquisition time | peak memory |
|---|---|---|---|---|---|---|
| f32 | 5 of 8 (6) | 2 | −0.28 / +0.08 / +0.29 / −0.14 (4 seeds) | −0.18 / +0.03 / +0.01 / +0.14 (4) | 3.6 times | 11.7–19.4 GiB |
| i1025 | 4 of 8 (7) | 2 | −0.13 / −0.19 / +0.01 / −0.01 | −0.02 / +0.09 / −0.00 / +0.09 | 3.5 times | 10.8–16.3 GiB |
| f32_i1025 | 3 of 4 (4) | 2 | −0.04 at 0.5 (1 seed reached 1) | +0.02 at 0.5 | 10.6 times | 19.4–22.9 GiB |

(Mean paired log10 regret differences, negative favoring the probe; full evaluations after the
design. Acquisition time is the probe's over the base run's over the steps both made, at 2
threads. Peak memory is sacct's, after 2 h.)

- **Choices.** More fantasies or inner points change which of the top candidates wins from about
  the second step, but seldom the group: at 8 fantasies and 257 inner points, the ranking among
  the best few candidates of a group is within the knowledge gradient's Monte Carlo error.
- **Regret.** Neither arm is shown to lower it. The mean differences change sign from one budget
  to the next, the seeds split about evenly (f32 refined at 1: 4 better, 4 worse), and the
  per-seed differences spread widely (standard deviation 0.3 to 0.8 refined, 0.16 to 0.32 by C's
  rule). With 4 to 8 seeds over at most 2 full evaluations, that spread leaves intervals of about
  ±0.3 to 0.6 on the mean difference, so the probe couldn't have shown a change under about 2
  times.
- **Groups.** With 32 fantasies the mix moved toward CALPHAD: f32 chose 159 CALPHAD and 177
  single-track steps where the base runs chose 110 and 167 over the same cost; i1025 chose 134 and
  187 (143 and 202). Neither the probe nor the base runs chose the powder group over this budget,
  so pKGFN's not atomizing early is not a matter of the knowledge gradient's Monte Carlo error.
- **Threads.** On f32's seed 0 (16495553 and 16495554, 6 steps), 8 threads cut the acquisition
  from 89–97 s to 42–45 s a step (2.2 times), and 16 threads to 38–41 s (2.4 times). Peak memory
  was 4.4 GB after 6 steps with either.

**What a 48-seed array would need (not submitted).** The base (a) runs took 13.0 to 19.7 h for
the 25 seeds that finished first, and the other 23 would have taken about 20 to 30 h from the
start ([Compute and memory](#issue-464-2026-12-16-pkgfn-on-the-labs-lpbf-network)). Late steps are mostly
acquisition: base seed 0's last 50 steps took a median 301 s of acquisition and 30 s of NUTS
refits. With 8 threads, f32's or i1025's acquisition would be about 1.6 times the base run's
(3.6 / 2.2), so the runs would take about 1.6 times as long, roughly 20 to 50 h. That is inside
m12's 3-day limit, with a 72 h cap. f32's peak grew by about 0.29 GiB a step at chunk 8 (seed 0:
4.4 GB after 6 steps, 15.9 GiB after 46), which extrapolates to 85 to 130 GiB at the base runs'
292 to 437 steps; chunk 2 cuts the knowledge-gradient step's peak 3.5 times with the same choices.
So each task would need 8 CPUs, chunk 2 and 128 GB (or chunk 8 and 256 GB) and a 72 h cap: 384
cores and 6 to 12 TB of memory for one to two days, 8,000 to 19,000 core-hours. Size it first
with 2 seeds to 100 steps (sacct's MaxRSS and elapsed).

**Recommendation: don't run it.** Over the budget the probe reached, more fidelity changed the
choices and, with 32 fantasies, the group mix, and showed no change in regret, though it couldn't
have shown one under about 2 times. So keeping 8 fantasies and 257 inner points is a cost
decision, not a finding that more wouldn't help. With the per-seed spread seen here, 48 seeds would
resolve a mean difference of about 0.1 to 0.2 in log10 regret (two standard errors), so the
array could only rule out an effect a little smaller than pKGFN's lead over EIFN at 16 (−0.22 to
−0.28), and nothing here points to one. Nor would it say why pKGFN rarely pays for an
atomization: on this problem that is the right choice (composition and powder barely matter), and
what picks the composition-side steps is the knowledge gradient's drift, a bias that more
fantasies don't remove. Ranking candidates by the gain alone, then rerunning a few seeds, is the
cheaper next check ([audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md), finding 3).

### PR 468's check (2026-12-25): pKGFN's candidate search, and random search

Caveats 6 and 7 below named two gaps in this comparison before anything was checked: pKGFN scored
at most 16 candidates per group with no gradient step, against EIFN's `optimize_acqf`, and no arm
sampled at random. PR 468 checked both on Dec 25, in two sessions on a GitHub Actions runner (4
cores, 15 GB) with ORC's package versions (the first session was cut off at 12:49 UTC; the second
finished its list). The node functions are the synthetic ones above, as in every run here. Tables:
[`results_search/tables.md`](results_search/tables.md) (`summary.json` has every number).

**In short.**

- **Random search: both methods earn their keep.** 24 random full evaluations barely improve the
  design's own recommendation (refined regret 0.024 to 0.018). At 24, pKGFN (a)'s regret is 5.0 times
  lower than random search's (lower on 40 of 48 seeds; 6.0 times and 47 of 48 by C's rule), and
  EIFN's 3.3 times lower (3.9 by C's rule).
  Random single steps (16 seeds) do no better than random whole passes, so pKGFN's gain
  comes from which steps it buys, not from buying cheap ones: mostly single tracks at or near its
  current recommendation (see "What the lead is made of" above).
- **pKGFN's lead over EIFN can't be settled with these runs.** As measured with the 16-candidate
  search it stands (1.9 times at 16; at 24, 1.5 times against EIFN with `sample_around_best` and
  1.3 times against C's runs). A full search changes pKGFN's choices: the
  chosen parent or inputs at 8 of 9 saved states, the chosen group at 3 in sample, and at 2 both
  in sample and out of sample. Whether that raises or lowers the lead would take whole runs on many
  seeds; two whole runs to about 1.5 full evaluations can't show it.
- **The 99% holds in substance.** A full search raises atomization's best value about 3 times, but
  the chosen group's value rises too. Re-scored out of sample, atomization stayed 11 to 71 times
  below the chosen group wherever its value was positive, and never came within 2 times. A rough
  extrapolation to the stored runs gives 1.4 to 3.2 times as many atomizations, with 97 to 99% of
  screened compositions still stopping at CALPHAD. The whole runs with the full search atomized
  nothing, like the stored runs over the same steps. These are values of the logged knowledge
  gradient, which off the single tracks is mostly a drift (above), so they show what the rule
  would choose, not what an atomization is worth; on this problem stopping at CALPHAD is the
  right choice either way.
- **By the rule fixed before the middle and late states came in, the choices are not materially
  changed** (2 of 9 states with the group changed both ways, 3 needed; 0 with atomization within
  2 times, 2 needed). So no 48-seed rerun is proposed. The group criterion is close, though: one of
  two extra late states, outside the rule, also changed the group both ways.

**Random search, 48 seeds** ([`random_lpbf.py`](random_lpbf.py)). Two arms start from C's
16-point design and initial NUTS fit for each seed, with the stored runs' costs and budget; their
random draws are seeded 464000 + seed. *Whole passes* buys 24 full evaluations at uniformly random
points, scored by EIFN's rule. *Single steps* buys one step at a time, as pKGFN does: a group drawn
uniformly among those that can run, an eligible parent record, new inputs drawn uniformly, and
pKGFN's lineage rules, costs and scoring. Neither needs a model to choose, so the SAAS models are
fitted, with the stored arms' NUTS seeds, only at the budgets read (0, 2, 4, 8, 12, 16, 20 and 24
full evaluations). Geometric-mean regret over seeds:

| arm | 0 | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|---|
| Random, whole passes, refined | 0.024 | 0.023 | 0.019 | 0.021 | 0.020 | 0.022 | 0.019 | 0.018 |
| pKGFN (a), refined |  | 0.0077 | 0.0082 | 0.0075 | 0.0055 | 0.0047 | 0.0036 | 0.0035 |
| pKGFN (d), refined |  | 0.014 | 0.0091 | 0.0069 | 0.0058 | 0.0054 | 0.0055 | 0.0046 (47) |
| EIFN, `sample_around_best`, refined |  | 0.013 | 0.012 | 0.0099 | 0.0086 | 0.0089 | 0.0066 | 0.0054 |
| Random, whole passes, C's rule | 0.025 | 0.023 | 0.023 | 0.022 | 0.022 | 0.025 | 0.023 | 0.021 |
| pKGFN (a), C's rule |  | 0.015 | 0.015 | 0.0077 | 0.0047 | 0.0039 | 0.0037 | 0.0035 |
| EIFN, C's runs, C's rule |  | 0.0095 | 0.0087 | 0.0060 | 0.0058 | 0.0062 | 0.0068 | 0.0047 |

Column 0 is the design's own recommendation (random's checkpoint 0; the stored runs start from the
same one). Random whole passes barely move it: 24 random full evaluations lower the refined regret
from 0.024 to 0.018. **Every stored arm beats random search at every budget, under both scores**
(sign-flip p ≤ 0.03 at every budget, p < 0.001 from 8 on). At 24, paired log10 regret against
random, refined: pKGFN (a) −0.70 [−0.88, −0.52] (5.0 times lower; lower on 40 of 48 seeds), (d)
−0.60 [−0.81, −0.39] (38 of 47), EIFN −0.52 [−0.70, −0.34] (37 of 48). By C's rule: (a) −0.78
[−0.92, −0.65] (47 of 48), (d) −0.77, EIFN −0.59 and C's EIFN runs −0.66. pKGFN (a) gains most
over random from 12 on (−0.56 to −0.72 refined); early, by C's rule, it gains less than EIFN (−0.17
against −0.33 at 2).

**Random single steps, 16 of 48 seeds** (seeds 0 to 15, run on cores the other jobs left free).
They ask whether buying cheap single steps at all helps, without choosing them well. They don't: at
24, random single steps' refined regret is 0.029 (geometric mean over the 16 seeds) against random
whole passes' 0.018 (48 seeds); on the same seeds single steps are lower on 7 of 16 (paired log10
+0.19 [−0.11, 0.47]). By C's rule it is 0.020 against 0.021, lower on 7 of 16. pKGFN (a) is lower
than random single steps on 15 of the 16 seeds at 24, refined, and on all 16 by C's rule (−0.94 and
−0.78 log10). So pKGFN's lead over whole passes comes from which steps it buys, not from buying
cheap ones.

**The same states** ([`pkgfn_search.py`](pkgfn_search.py) `same-state`). For seeds 0, 3 and 6,
the state after each run's last step within 1, 12 and 22 full evaluations was rebuilt from the
run's records, with each node's NUTS fit redone from the run's own seed. At every one of these
states the 16-candidate search reproduces the logged next step to about 10 significant digits. That
needs 2 threads, as the stored runs had on ORC: with 1 thread the refits take another
floating-point path (at seed 3's step 17, CALPHAD's best value came out 13 times lower than
logged). At each state, every group was searched four ways, which separates the two causes:

- **16**: the 16 candidates as logged;
- **16+grad**: the best of those 16 refined with gradients (L-BFGS-B through BoTorch's
  `gen_candidates_scipy`), which changes only the inputs;
- **all parents**: every eligible parent scored at its starting inputs, no gradient step, which
  changes only which parents are considered;
- **full**: both.

Each search maximizes over the step's one set of 8 fantasies, so its best value is biased up. Each
search's best candidate per group was therefore re-scored under 8 fresh sets (new fantasy normals,
window draws and inner points: 64 fantasies in all), and the choices are read both ways. The
settings are cheaper than a thorough search: 10 L-BFGS-B iterations, 1 Sobol start per parent (32
for CALPHAD), and the gradient step from the best 4 starts at 0:21, 3:17, 6:24 and 0:170, and from
the best 2 at the other five (and the two extra states below), which also score one candidate at a
time with the memory-light posterior (below).

**What the full search changed** (per state; every group's values in
[`results_search/tables.md`](results_search/tables.md)). The chosen group's best knowledge gradient
per dollar divided by atomization's best shows how far atomization was from being chosen ("≤ 0":
atomization's value was not positive). Compositions count CALPHAD records, the design's 16
included.

| state (seed:step) | full evaluations | compositions screened | chosen in sample: 16 → full | chosen out of sample: 16 → full | chosen ÷ atomization in sample, 16 / full | out of sample, 16 / full |
|---|---|---|---|---|---|---|
| 0:21 | 1 | 27 | single tracks (same) | single tracks (same) | 63 / 21 | ≤ 0 / 59 |
| 0:170 | 12 | 69 | pads (same) | tensile → CALPHAD | ≤ 0 / 152 | ≤ 0 / ≤ 0 |
| 0:275 | 22 | 91 | pads → single tracks | thermal → single tracks | ≤ 0 / 30 | ≤ 0 / 22 |
| 3:17 | 1 | 23 | single tracks → CALPHAD | single tracks → CALPHAD | 98 / 36 | 53 / 16 |
| 3:174 | 12 | 71 | density (same) | density (same) | 102 / 23 | 64 / 19 |
| 3:308 | 22 | 125 | single tracks (same) | single tracks → thermal | 7 / 7 | ≤ 0 / ≤ 0 |
| 6:24 | 1 | 30 | single tracks → CALPHAD | single tracks (same) | 294 / 146 | ≤ 0 / 71 |
| 6:193 | 12 | 94 | single tracks (same) | single tracks (same) | 189 / 205 | ≤ 0 / ≤ 0 |
| 6:315 | 22 | 125 | single tracks (same) | single tracks (same) | 11 / 11 | 9 / 11 |
| 7:292 (extra) | 22 | 111 | single tracks (same) | single tracks → pads | 4 / 5 | ≤ 0 / ≤ 0 |
| 8:279 (extra) | 22 | 102 | tensile → CALPHAD | tensile → single tracks | 13 / 11 | 9 / 12 |

- **The chosen group** changed in sample at 3 of the 9 states (single tracks to CALPHAD at 3:17
  and 6:24, pads to single tracks at 0:275), and at 2 of them (3:17 and 0:275) out of sample as
  well. At 6:24 the in-sample change to CALPHAD didn't hold out of sample. Out of sample alone it
  changed at 2 more (0:170 and 3:308), between groups whose re-scored values lie within a standard
  error or two of each other. **The chosen parent or inputs** changed at 8 of the 9.
- **The two causes.** In sample, gradient-refined inputs alone (16+grad) raised a group's best value
  by a median 1.25 to 2.45 times (CALPHAD 2.45, atomization 1.85, single tracks 1.47, pads 1.30,
  thermal 1.25), and more parents alone (all parents) by 1.00 to 2.31 (thermal 2.31, atomization
  1.74, CALPHAD 1.19, pads 1.08, single tracks 1.00); both together (full) by 1.45 to 3.10
  (atomization 3.10, CALPHAD 2.79, thermal 2.67). So refined inputs matter most where a group's
  inputs are continuous and few parents are eligible (CALPHAD, single tracks), and more parents
  where many are (thermal); atomization gains from both. The group changes came from the gradient
  step: 16+grad changed the group at 2 states, all parents at none, and the full search at 3.
- **In-sample bias.** Each search's best value is its maximum over one set of 8 fantasies. Re-scored
  under fresh fantasies, a search's best kept a median of only 0.13 to 0.33 of its in-sample value
  (the 16 candidates 0.13, all parents 0.17, 16+grad and full 0.33). So much of a step's margin is
  Monte Carlo noise, more so late in a run. At 0:170 the step's choice, pads at 0.62 ×1e-6 per
  dollar in sample, came out at −0.50 ± 0.14 under fresh fantasies. At 3:308 no group's re-scored
  value was above 0.04. Out of sample, the full search's best still beat the 16 candidates' by a
  median 1.3 to 3.5 times per group.
- **Atomization.** The full search raised atomization's best value a median 3.1 times in sample
  (1.3 to 6.6), and 1.2 to 4.7 times out of sample at the 3 states where both values were positive.
  But the chosen group's value rose too. Under the full search, the chosen group stayed 7 to 205
  times above atomization in sample, and 11 to 71 times out of sample at the 6 states where
  atomization's value was positive. It never came within 2 times.

**The decision rule.** Fixed at 13:25 UTC, before the middle and late states came in, and posted
in the PR thread: the choices count as materially changed if the full search changes the chosen
group in sample and out of sample at 3 or more of the 9 states, or brings atomization within 2
times of the chosen group out of sample at 2 or more. A changed parent or input alone doesn't
count. Result: the group changed both ways at
**2** of the 9 states, and atomization came within 2 times at **0**. **Not met**, so the
choices are not materially changed, and no 48-seed rerun is proposed.

**Two extra late states** (seeds 7 and 8, run after the 9 when time allowed; outside the rule, and
marked "(extra)" in the table). At 8:279 the full search changed the group both ways: in sample
from tensile to CALPHAD (0.135 to 0.160 ×1e-6 per dollar), though CALPHAD's candidate re-scored at
−0.02 ± 0.14; and out of sample from tensile (0.056 ± 0.018) to single tracks (0.126 ± 0.058), a
candidate that scored only 0.018 in sample, so a step would not have taken it. At 7:292 it changed
the group out of sample only (single tracks to pads). Atomization stayed 9 to 13 times below the
chosen group at 8:279 both ways. At 7:292 it came within 4 to 5 times in sample, the closest at any
state here, but its value out of sample was below zero. Had the rule counted these two states, the
group criterion would have stood at 3 of 11, the count it required of 9, so that criterion is
close; the atomization criterion would still have stood at 0.

**The cheaper settings.** Two checks of the settings above were started after the 9 states, and one
finished. **Atomization alone at 3:308 with more effort** (2 Sobol starts per parent, 391 starts in
all; 20 iterations; the gradient step from the best 8 parents and the best 4 of the 16 candidates)
found the same best value: 0.0484 ×1e-6 per dollar in sample against 0.0477 with the settings
above, and −0.022 against −0.023 under the same fresh fantasies. So at the late state where
atomization was closest in sample, the cheaper settings didn't understate it. **The whole full
search at 0:21 with more effort** (4 Sobol starts per parent, 128 for CALPHAD with the gradient
step from its best 8; every parent refined; 20 iterations) didn't finish. After 72 minutes it was
still on single tracks, the third of five groups, and it was stopped at 17:55 UTC so that the
session's last jobs could finish. So the cheaper settings are checked for one group at one state
only. (A first try of both checks, with 4 starts per parent and 16 parents for atomization, was
lost at 16:40 UTC, when the harness stopped the session's scheduler at its 2-hour limit and killed
the jobs it had started.)

**How far atomization was from being chosen in the stored runs.** Over the 48 stored (a) runs,
16,883 steps, atomization was chosen at 65. At the 7,961 other steps where its best knowledge
gradient per dollar was positive, the chosen group's value was a median 57 times atomization's
(10th percentile 6.9 times). It was within 2 times at 1.3% of those steps, within 3 times at
2.8% and within 5 times at 6.6%. The gap narrows over a run: a median of 105 times over the first
8 full evaluations, 49 over the next 8 and 36 over the last (within 2 times: 0.6%, 1.0% and
2.2%). Read with how much the full search narrows the gap, these give a rough idea of how many
more steps would atomize.

**What that means for the 99%.** In the stored runs the gap was smallest late in a run, where the
full search narrowed it least. In sample, the full search divided the chosen group's lead over
atomization by 2.0 to 3.0 at the three states at 1 full evaluation, by 4.3 and 0.9 at 12, and by
0.9 and 1.0 at 22 (at 0:170 and 0:275 atomization's 16-candidate value wasn't positive).
Narrowing each stored step's gap by the factor from its third of the budget (2.7 in the first,
0.9 to 4.3 in the second, 1 in the last) would make atomization win at 28 to 143 more of the
16,883 steps (63 with 2.6 in the second third), against the 65 where it won. That is between about
1.4 and 3.2 times as many atomizations, with 97 to 99% of the screened compositions still stopping
at CALPHAD. This is an extrapolation from 7 states, and in-sample values overstate both sides, so
read it as an order of magnitude: a full search would not turn pKGFN into a staged screener, and
on this problem, where composition and powder barely matter, there would be nothing to gain if it
did.

**Whole runs with the full search, 2 seeds** (`pkgfn_search.py run`, the first session). Seeds 0
and 1 ran 30 steps each from the stored runs' design, fits and seeds, choosing every step by the
full search (with the cheaper settings), and reached 1.49 and 1.06 full evaluations. They chose
much the same groups as the stored runs over the same budget (CALPHAD, single tracks, pads and
thermal: 14, 14, 1 and 1 steps against 13, 15, 0 and 1 for seed 0; 19, 9, 2 and 0 against 19,
11, 0 and 0 for seed 1), screened 14 and 19
compositions against 13 and 19, and atomized none, like the stored runs. At 5 and 3 of their 30
steps the 16 candidates would have chosen another group. Their regret was higher than the stored
runs' at 7 of the 9 budgets compared under both scores (refined: lower at the other 2; C's rule:
equal at the other 2).
That is two seeds over the first 1 to 1.5 full evaluations, and these runs used 1 thread, so their
NUTS refits also differ from the stored runs' after the first one (see below): they show the
choices staying alike, not a difference in regret. The full search took 9 times the 16-candidate
search's acquisition time per step (303 and 284 s against 35 and 33 s).

**Memory: why late states grew to many gigabytes.** Rebuilt late states (about 300 steps, 160
records on the busiest node) ran out of memory on the runner: two at once took it down to 0.4 GB
free within 2 seconds, and one scoring a single candidate at a time reached 8.4 GB before the
kernel killed it. PyTorch's profiler traced it to the posterior: `pkgfn_lpbf.propagate_mean_var`
passes each node's model inputs shaped *inner points × chunk × fantasies × draws × 1 × d*, and
under GPyTorch's fast
predictive variance the product with the node's cached root (n × k) is broadcast and copied to the
whole batch: 257 × 1 × 8 × 8 copies of a 157 × 157 matrix, 3.2 GB per call, which autograd then
keeps for the backward pass. `pkgfn_search.py` now computes values without gradients one inner point
at a time, in pieces of 32 (`PKGFN_PIECE`), and values with gradients in the lazy batch layout with
eager kernels off (`PKGFN_LIGHT=1`, the default). At seed 0's step 21 the 16 candidates' values are
bitwise identical, gradients agree to 6e-13, and the best value matches the log. At seed 3's step
308 the peak is 4.1 GB at chunk 2, and about 3 GB at chunk 1, and the best value matches the log
to 9 digits. `pkgfn_lpbf.py` is unchanged, so the stored runs' code path is the one they ran.
The same copying likely explains why ORC's long (a) runs peaked at 10 to 24 GiB late in a run; a
rerun with this layout would need far less memory per task.

**What changes in the docs and the videos.** Nothing measured before changes: the stored runs,
the lead over EIFN as measured (1.9 times at 16; at 24, 1.5 against `sample_around_best` and 1.3
against C's runs), and the 99% (6044 of 6100). What changes is how they are qualified:

- this file: the 2026-12-25 update at the top and caveats 6 and 7 below, which called the two gaps
  untested (now checked, with what the check found);
- [`../MCMC_DIMENSION.md`](../MCMC_DIMENSION.md): recommendation 9's closing sentence ("Two gaps
  qualify this recommendation until they are checked"), the caveat on the candidate search, and the
  open question on it, which this answers in part;
- PR 468's description, which gains this check.

This check found no statement in the two videos (both read `../video/narration.json`)
contradicted, but it came before the audit at `645d0ad`, which does contradict some: `s2_result`
(the 4.9 times is against BoTorch's pre-0.12 priors, 2.5 times with current ones), `s4_lead24`
(1.5 times against one EIFN arm, 1.3 against the other), `s5_why` and `s6_open` (the one-step
explanation, and a rule that looks further ahead as the open question), and `s6_draws` (it's the
fully Bayesian SAAS fit that leads, on the LPBF network). Those wait for a recut after the
powder-reuse run. Four lines are also worth this check's qualifier then: `s4_lead16` and
`s4_lead24`, in both videos (the lead is pKGFN's with its 16-candidate search; a stronger search
changes its choices, with an untested effect on regret), and in the long video `s5_all` (the 99%:
a full search would raise the atomized share from about 1% to 1 to 3%) and `s6_open` (a stronger
candidate search is a third open question). Random search would make a useful reference line in
`s4_watch`: it stays near the design's regret, 3 to 6 times above both methods at 24.

### PR 468's reuse arms (2026-12-27): EIFN that prints on powders it already has

Every EIFN evaluation in this comparison makes a new composition and powder, $301 of its
$1,051, while pKGFN prints most of its single tracks on powders it already has, and on this
problem a new powder buys almost nothing (caveat 8 below; the audit's finding 7). PR 468's ORC
session of Dec 27 ran two EIFN arms that print on powders already made, on the same 48 seeds,
to see how much of pKGFN's lead is left (arrays 16761247 and 16761248). Tables:
[`results_reuse/tables.md`](results_reuse/tables.md) (`summary.json` has every number).

**In short.**

- **About half of pKGFN's lead is left, and all of it is at the end of the budget.** Over 12 to
  24 full evaluations (the band fixed beforehand), pKGFN (a)'s refined regret is 1.35 times lower
  than that of an EIFN that prints only on the seed's 16 design powders. Against the stored EIFN,
  which makes a new powder at every evaluation, it was 1.73 times lower. In log10 regret that is
  -0.13 [-0.26, -0.01] (p = 0.04, lower on 28 of 48 seeds) against -0.24, so 55% of the lead is
  left. By C's rule it is 1.25 times (-0.10 [-0.22, +0.03], p = 0.13), 42% of the lead on that
  score. The lead that is left sits at the end of the budget. At 12 and 16 full evaluations,
  reuse-only EIFN is level with pKGFN (a) (1.05 and 1.2 times, intervals spanning 0). At 20 and 24,
  pKGFN (a) is 1.7 and 1.55 times lower (p = 0.01 and 0.02), as much as against the stored arm.
- **So partial evaluations still pay off beyond reusing powder, but narrowly.** By the reading
  fixed beforehand (interval below 0), pKGFN's lead survives powder reuse. The interval only just
  excludes 0 on the main score and reaches 0 by C's rule, and the last third of the budget
  carries it. pKGFN (d) is level with reuse-only EIFN throughout (1.10 times over 12 to 24,
  interval spanning 0).
- **Reusing powder helps EIFN in the middle of the budget, not at the end.** Against the stored
  arm, reuse only is 1.28 times lower over 12 to 24 (-0.11 [-0.21, -0.02], p = 0.03; 1.36 times by
  C's rule, p = 0.005). It is 1.5 times lower at 12 and 16 and level at 20 and 24. Its
  geometric-mean regret barely moves after 12 full evaluations (5.8e-3 to 5.5e-3), while pKGFN
  (a)'s keeps falling (5.5e-3 to 3.5e-3) and the stored arm catches up (8.6e-3 to 5.4e-3). On a
  MAP model the audit found 1.4 to 1.6 times at equal spend, both over the second half of the
  budget and at its end (21 seeds). Here the mean over the band is about that size, but it comes
  from 12 and 16: at 24 the two EIFN arms are level. The lead left over pKGFN (a), 1.35 times, is
  about what the audit's repricing of the committed runs predicted (1.40 times, over spends of 9
  to 17 full evaluations).
- **Letting EIFN choose between reuse and a new powder comes out the same as reuse only.** The
  choice arm, which makes a new powder only when that has the higher expected improvement per
  dollar, made one in 71 of its 1,565 evaluations (a median of 1 a run, 0 to 4). Over 12 to 24
  it is level with reuse only (-0.00 [-0.08, +0.07]), and on the 7 seeds where it made no new
  powder it repeated reuse only exactly. pKGFN (a)'s refined regret is 1.36 times lower than the
  choice arm's (-0.13 [-0.27, -0.003], lower on 25 of 48 seeds), so 56% of the lead is left
  against it, but the sign-flip test gives p = 0.06; by C's rule it is 1.35 times (p = 0.06).
  Here too the lead is at the end: 1.55 times at 20 (p = 0.04) and 1.4 times at 24 (interval
  spanning 0). pKGFN (d) is level with it (1.10 times).
- Reuse-only EIFN is far below random search: 3.6 times lower over 12 to 24 (4.8 times by C's
  rule, lower on all 48 seeds). A reuse-only seed took 1.8 hours on one core, twice the stored
  arm's time, and a choice seed 2.1 hours (at most 3.1). Most of that was the search over the
  powders already made, and memory peaked at 3.4 GB.

![pKGFN against EIFN that reuses powder, at equal spend](figures/reuse_eifn_regret.png)

*Log10 regret, mean over seeds, against the spend after the design in full evaluations of
$1,051. A reuse evaluation costs $750, so 24 full evaluations buy 33 of them. Shaded: 95%
bootstrap intervals for pKGFN (a), EIFN reuse only and EIFN with `sample_around_best`.*

**Each seed's mean over 12 to 24 full evaluations** (log10 regret, first minus second; negative
favors the first; 48 seeds unless noted):

| first - second | refined | C's rule |
|---|---|---|
| **pKGFN (a) - EIFN reuse only** (the main comparison) | **-0.13 [-0.26, -0.01], p 0.04, 28/20 (1.35x)** | -0.10 [-0.22, +0.03], p 0.13, 29/19 (1.25x) |
| pKGFN (a) - EIFN `sample_around_best` (stored, new powder every time) | -0.24 [-0.37, -0.11], p < 0.001, 31/17 (1.73x) | -0.23 [-0.37, -0.10], p 0.001, 32/16 (1.70x) |
| pKGFN (d) - EIFN reuse only | -0.04 [-0.15, +0.07], p 0.50, 24/24 (1.10x) | -0.03 [-0.14, +0.09], p 0.66, 26/22 (1.06x) |
| EIFN reuse only - EIFN `sample_around_best` | -0.11 [-0.21, -0.02], p 0.03, 28/20 (1.28x) | -0.13 [-0.23, -0.05], p 0.005, 30/18 (1.36x) |
| EIFN reuse only - EIFN, C's runs |  | -0.09 [-0.19, +0.02], p 0.11, 29/19 (1.22x) |
| EIFN reuse only - random, whole passes | -0.55 [-0.67, -0.42], p < 0.001, 42/6 (3.6x) | -0.68 [-0.76, -0.60], p < 0.001, 48/0 (4.8x) |
| pKGFN (a) - EIFN reuse or new | -0.13 [-0.27, -0.00], p 0.06, 25/23 (1.36x) | -0.13 [-0.26, +0.00], p 0.06, 25/23 (1.35x) |
| pKGFN (d) - EIFN reuse or new | -0.04 [-0.17, +0.08], p 0.52, 23/25 (1.10x) | -0.06 [-0.19, +0.07], p 0.38, 28/20 (1.14x) |
| EIFN reuse or new - EIFN `sample_around_best` | -0.11 [-0.22, +0.01], p 0.08, 29/19 (1.28x) | -0.10 [-0.21, +0.00], p 0.06, 30/18 (1.26x) |
| EIFN reuse only - EIFN reuse or new | -0.00 [-0.08, +0.07], p 0.95, 19/22, 7 tied (1.01x) | -0.03 [-0.10, +0.03], p 0.32, 21/20, 7 tied (1.08x) |
| EIFN reuse or new - EIFN, C's runs |  | -0.06 [-0.15, +0.05], p 0.28, 27/21 (1.14x) |

**At each budget** (the same differences; [`results_reuse/tables.md`](results_reuse/tables.md)
has every pair):

| refined | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| pKGFN (a) - EIFN reuse only | -0.20 [-0.39, -0.03] | -0.11 [-0.25, +0.03] | -0.02 [-0.18, +0.13] | -0.02 [-0.15, +0.10] | -0.09 [-0.26, +0.05] | -0.24 [-0.43, -0.07] | -0.19 [-0.36, -0.03] |
| pKGFN (a) - EIFN `sample_around_best` | -0.23 [-0.41, -0.08] | -0.18 [-0.35, -0.02] | -0.12 [-0.29, +0.05] | -0.19 [-0.32, -0.07] | -0.28 [-0.43, -0.13] | -0.26 [-0.45, -0.08] | -0.19 [-0.34, -0.05] |
| EIFN reuse only - EIFN `sample_around_best` | -0.04 [-0.18, +0.11] | -0.07 [-0.20, +0.07] | -0.10 [-0.24, +0.05] | -0.17 [-0.30, -0.05] | -0.19 [-0.31, -0.07] | -0.02 [-0.17, +0.14] | +0.00 [-0.13, +0.13] |
| pKGFN (a) - EIFN reuse or new | -0.20 [-0.39, -0.03] | -0.07 [-0.22, +0.08] | -0.05 [-0.23, +0.13] | -0.06 [-0.22, +0.11] | -0.12 [-0.27, +0.03] | -0.19 [-0.38, -0.02] | -0.15 [-0.31, +0.03] |
| **C's rule** | | | | | | | |
| pKGFN (a) - EIFN reuse only | +0.20 [+0.10, +0.30] | +0.25 [+0.15, +0.34] | +0.09 [-0.05, +0.23] | -0.10 [-0.26, +0.06] | -0.08 [-0.24, +0.07] | -0.13 [-0.28, +0.02] | -0.13 [-0.26, +0.01] |
| pKGFN (a) - EIFN `sample_around_best` | +0.15 [+0.04, +0.26] | +0.15 [+0.04, +0.25] | -0.06 [-0.21, +0.09] | -0.25 [-0.42, -0.08] | -0.28 [-0.44, -0.12] | -0.17 [-0.33, -0.01] | -0.20 [-0.34, -0.06] |
| EIFN reuse only - EIFN `sample_around_best` | -0.05 [-0.17, +0.08] | -0.10 [-0.23, +0.02] | -0.15 [-0.27, -0.03] | -0.15 [-0.28, -0.03] | -0.20 [-0.31, -0.08] | -0.04 [-0.18, +0.10] | -0.07 [-0.20, +0.06] |
| pKGFN (a) - EIFN reuse or new | +0.20 [+0.10, +0.30] | +0.31 [+0.21, +0.40] | +0.03 [-0.11, +0.15] | -0.15 [-0.34, +0.04] | -0.12 [-0.27, +0.03] | -0.11 [-0.27, +0.05] | -0.14 [-0.28, -0.00] |

Early on, the picture is as for the stored arm. pKGFN (a) leads at 2 full evaluations on the
refined recommendation, and by C's rule EIFN leads over the first 4, a rule whose grid can't
credit pKGFN that early.

**Geometric-mean regret** (x 1e-3):

*Refined recommendation*

| arm | 0 | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|---|
| pKGFN (a) | 23.8 | 7.7 | 8.2 | 7.5 | 5.5 | 4.7 | 3.6 | 3.5 |
| pKGFN (d) | 33.3 | 13.9 | 9.1 | 6.9 | 5.8 | 5.4 | 5.5 | 4.6 (47) |
| EIFN, sample_around_best | 23.8 | 13.2 | 12.3 | 9.9 | 8.6 | 8.9 | 6.6 | 5.4 |
| Random, whole passes | 23.9 | 22.9 | 19.5 | 21.5 | 20.3 | 22.3 | 19.2 | 17.8 |
| EIFN, reuse only | 23.8 | 12.2 | 10.5 | 7.8 | 5.8 | 5.7 | 6.3 | 5.5 |
| EIFN, reuse or new | 23.8 | 12.2 | 9.7 | 8.5 | 6.3 | 6.1 | 5.6 | 4.9 |

*C's rule*

| arm | 0 | 2 | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|---|
| pKGFN (a) | 24.8 | 15.3 | 15.2 | 7.7 | 4.7 | 3.9 | 3.7 | 3.5 |
| pKGFN (d) | 33.2 | 17.9 | 15.9 | 11.0 | 6.2 | 4.3 | 4.5 | 3.7 (47) |
| EIFN, sample_around_best | 24.8 | 10.8 | 10.8 | 8.8 | 8.4 | 7.5 | 5.4 | 5.5 |
| EIFN, C's runs | 24.8 | 9.5 | 8.7 | 6.0 | 5.8 | 6.2 | 6.8 | 4.7 |
| Random, whole passes | 24.8 | 22.8 | 22.7 | 22.3 | 22.3 | 24.8 | 22.7 | 21.3 |
| EIFN, reuse only | 24.8 | 9.6 | 8.5 | 6.3 | 5.9 | 4.8 | 4.9 | 4.7 |
| EIFN, reuse or new | 24.8 | 9.6 | 7.5 | 7.3 | 6.7 | 5.2 | 4.7 | 4.9 |

**How reuse only uses the powders.** A run printed on a median of 6 of its 16 design powders
(2 to 13), and its most used powder took a median 59% of its evaluations (24% to 94%), so
reuse-only EIFN settles on a few powders. pKGFN spread its single tracks over a median of 15
powders a run, though 86% of the tracks were at or near its current recommendation. By 24 full
evaluations reuse-only EIFN has 49 melt-pool measurements (16 from the design and 33 of its own),
against 40 for the stored arm and 172 for pKGFN (a).

**How reuse or new uses them.** A new powder costs $301 more than a reuse, so it is made only
when its best candidate's expected improvement is more than 1.4 times (1,051 / 750) that of the
best candidate on a powder already made. That happened in 71 of 1,565 evaluations (4.5%): a
median of 1 a run (0 to 4), and fewer as the budget went on (6%, 4% and 3% of the evaluations in
its three thirds). Seven runs made none, 22 made one, and the 19 that made two or more had money
for 32 evaluations, not 33. A run printed on a median of 7 powders (2 to 14), and its most used
powder took a median 46% of its evaluations (21% to 91%).

**Compute.** A reuse-only seed took a median 1.8 hours (6416 s, at most 2.0 h) on one core,
against the stored arm's 1.0 h: 121 s of acquisition per evaluation (median, up to 509 s late in a
run, when the search over 16 powders has the most data) and 50 s of refits (six nodes), against
37 s and 77 s (ten nodes). Peak memory was 3.2 GB (at most 3.3 GB), against 2.6 GB. A
reuse-or-new seed took a median 2.1 hours (7430 s, at most 3.1 h): 143 s of acquisition per
evaluation (up to 625 s), since it searches for a new powder as well as over the powders already
made, and 51 s of refits. Its memory peaked at 3.2 GB (at most 3.4 GB).

**The arms** ([`reuse_eifn.py`](reuse_eifn.py) at the time; since PR 468's refactor the loop is
[`../eifn_lpbf.py`](../eifn_lpbf.py), with `reuse_eifn.py` as its command line, and the 7 tests are in
[`../test_eifn_lpbf.py`](../test_eifn_lpbf.py)). Both start from the SAAS arm pKGFN is compared
with, EIFN with `sample_around_best` (16439780), and keep everything of it but which powder an
evaluation prints on and what it is charged: seeds 0 to 47, C's 16-point design and initial NUTS
fits, the noise, the incumbent, network qLogEI with 64 MC samples, the NUTS settings and seeds
(10^5 seed + 100 b + node after evaluation b), both recommendation scores recorded after every
evaluation, and the budget of 24 full evaluations ($25,224) after the design.

- **Reuse only** (the main arm) prints every evaluation on one of the seed's 16 design powders and
  pays $750: the full pass without CALPHAD ($1) and the powder group ($300: atomization, size
  distribution, flowability, density). The budget buys 33 evaluations ($24,750).
- **Reuse or new** (`choice`) either prints on any powder made so far, the design's or its own,
  for $750, or makes a new composition and powder for $1,051, whichever has the higher expected
  improvement per dollar (log EI minus log cost). With less than $1,051 left it can only reuse.

A new powder is searched as the stored arm searches (`mcmc_batch.eifn_batch`, `optimize_acqf` over
all 13 inputs). A powder already made is searched over every eligible powder: the candidate is the
powder plus the 8 process inputs, valued by the qLogEI of the six nodes downstream of the powder,
whose melt-pool GPs take the powder's *measured* D50 and apparent density as inputs, as pKGFN's
lineages do. Each powder gets 32 Sobol and 16 `sample_points_around_best` raw points, and one
batched L-BFGS-B run of `optimize_acqf` starts from the best raw point of every powder and the 4
best overall, each start with its powder held fixed. An evaluation on a powder already made
observes the six downstream nodes with the problem's noise. The powder's CALPHAD and powder
readings are not drawn or charged again: its record keeps the readings from when it was made, and
only the six downstream nodes get a training row and are refitted (tested, with the costs, the
budget and resuming). Every evaluation appends a line with the refitted nodes' NUTS draws and raw
parameters to a steps file, so a seed that stops resumes exactly (tested); none needed to.

The analysis was fixed and committed before the arrays were submitted (`64536410`,
[`reuse_analyze.py`](reuse_analyze.py)). The main comparison is pKGFN (a) minus reuse only on the
refined recommendation, each seed's mean difference in log10 regret over budgets 12, 13, ..., 24,
then the mean over seeds. It is read against the same mean for pKGFN (a) minus EIFN with
`sample_around_best`, -0.24 [-0.37, -0.11]: the share of that lead left against reuse only.
Budgets are full-evaluation equivalents of $1,051 past the design, so a reuse evaluation is 0.71
of one, and every comparison is at equal spend.

**The stored arm, repeated.** On ORC the unmodified stored arm (`step3.py` from this session's
code snapshot, job 16761818) repeated stored seeds 0 and 1 bit for bit over 6 evaluations, in
every recorded field except timings. Through the new loop (`reuse_eifn.py --arm new`, pilot
16761195) it repeated them for 3 evaluations, on ORC and on a runner alike. Then the refined
recommendation recorded after the third evaluation differed (seed 0: regret 0.0069 against
0.0018; seed 1: 0.0128 against 0.0097), with everything else in that record the same. The cause
is the memory layout of the node data, not the method. After each evaluation the stored loop
rebuilds every node's data from the full tables, so a node's outputs are a strided view of the
10-column table. The new loop appends rows, so they are a contiguous copy (the reuse arms need
this, since a reuse adds rows to six nodes only). The values are equal to the bit, but the fit
rounds the two layouts differently, and NUTS turns a last-bit change into different draws. At
the third refit this changed nodes 4 and 5 (melt-pool width and depth) for seed 0, node 9 (yield
strength) for seed 1, and no other node. With the stored layout the new loop repeats both seeds
bit for bit over 6 evaluations ([`reuse_repro_check.py`](reuse_repro_check.py), on a runner;
[`results_reuse/repro_check/`](results_reuse/repro_check/)). So the reuse arms differ from the
stored arm by rounding, as another MCMC seed would, and not in what they do.

**Pilot.** Two seeds of each arm for 3 or 4 evaluations (16761195 to 16761197) took 5 to 7.5
minutes a task on one core, at most 1.2 GB. A reuse evaluation took 24 to 29 s of acquisition and
43 to 52 s of refitting (six nodes), a choice evaluation 34 to 49 s and 38 to 43 s (it searches both
ways), and a new powder 7 to 14 s and 63 to 76 s (ten nodes). So both arrays went in at once, 1 core
and 16 GB a task with an 8 h cap, with nothing held back for a second round. The pilot's few
evaluations underestimated a seed's time: the search over reused powders slows as the data grow
(about 45 s at the first evaluation, about 2 minutes by the 15th, up to 8.5 minutes late in a
run), so a reuse-only seed took 1.8 hours, not the hour the pilot suggested, and a choice seed
2.1 hours (at most 3.1). Every task finished well inside its 8 h cap, and none needed resuming:
Slurm's accounting has all 104 tasks completed with exit code 0
([`results_reuse/slurm/sacct.txt`](results_reuse/slurm/sacct.txt)).

**Caveats.** (1) The node functions are synthetic, as in every run here. On this problem the
powder barely matters, so printing only on the design powders costs EIFN nothing; where
composition matters, reuse only couldn't find a better powder, and the choice between reuse and a
new powder would carry the test. (2) The search over powders already made is new code, and in two
ways it is not the stored arm's search. It values a candidate through the six downstream nodes
with the powder's measured readings (a new powder has none, so the stored arm's 13-input network
draws them from their GPs). And it starts L-BFGS-B from 20 points over 8 inputs (16 powders,
plus the 4 best overall), where the stored arm makes 4 restarts over 13. So part of reuse only's
gain over the stored arm at 12 and 16 may be the search rather than the price. (3) These runs don't show why
reuse-only EIFN stops improving after about 12 full evaluations. (4) The arms differ from the
stored arm by rounding in the node data's layout, as another MCMC seed would (above). (5) One run
per seed and arm, 48 seeds, and the main comparison's interval only just excludes 0.

### Issue 464 caveats

**Caveats.** (1) 23 of the 48 (a) runs at the full budget are runs resumed from the logs of
runs that died at a file quota. Each repeated its whole log exactly before searching on, and a
run is a deterministic function of its seed and settings on these nodes (2,215 steps run again
from the start matched the died logs, and the replay check matched a finished run in every
field), so each is the run that died, carried on. (2) (d) against EIFN with (a)
changes two things at once; in C, EIFN with (d) ended 1.6 times behind EIFN with (a), so the
method's own effect is if anything larger. (3) The network's node functions are the demo file's
synthetic ones, and its costs are the file's. On them composition and powder barely affect the
outcome, so this problem can't test staged screening; whether real CALPHAD results and powders
matter more is the question for the lab's data. (4) Runs read from logs, now only those
of the 3 h 10 min arrays killed for memory, have regrets to four decimals (5 of the 17,054 values
they give read 0.0000 and count as 5e-5). (5) The candidate sets
are discrete (16 per group, half local; caveat 6 gives what a full search changes), and pKGFN is
the port's: mixture fantasies, plug-in means through the network for the inner value, one step at
a time (q = 1). With equal configuration weights these give each candidate's knowledge gradient a
drift that, off the single tracks, is most of the logged value (above). pKGFN's refined
recommendation is also warm-started from its previous one and EIFN's isn't; at single late states
that moved the refined regret by up to 0.2 in log10, and C's rule, which has no refinement, gives
the same lead. The NUTS draws depend on the thread count, so a rebuilt (a) state needs the runs'
2 threads.

(6) **The two methods were not searched equally hard** (written down on 2026-12-25 before any
check, and checked the same day: [PR 468's check](#pr-468s-check-2026-12-25-pkgfns-candidate-search-and-random-search)). EIFN picks each point with BoTorch's
`optimize_acqf` over all 13 inputs: 128 Sobol raw samples plus 128 `sample_around_best`
perturbations, then L-BFGS-B from 4 restarts (up to 100 iterations). pKGFN (`pkgfn_step`) scores
at most 16 candidates per group (`group_candidates`) and takes the argmax, with no gradient step.
In a group with new inputs, 8 candidates are Sobol inputs on random parent records and 8 are the
recommendation's inputs, as they are and perturbed (σ = 0.025), on the 4 best-scoring parents.
For atomization that is at most 12 of the screened compositions at a step (the 4 best-scoring
plus 8 random ones), so once 100 or more are screened, most aren't considered at any one step.
The density and tensile groups, which add no inputs, score only the 16 best-scoring eligible
records. Two results rest on this search: **pKGFN's lead over EIFN**, which a stronger search
could raise or lower (a better maximizer of the knowledge gradient isn't always a better choice
for regret), and **the 99% of screened compositions that stop at CALPHAD**, since an atomization
whose knowledge gradient per dollar is highest on a composition outside the 12 is never seen.
**What the check found:** a full search (every eligible parent, inputs refined with L-BFGS-B)
changes pKGFN's choices, the parent or inputs at 8 of 9 saved states and the group at 3 (2 of
them also out of sample), but leaves atomization 11 to 71 times below the chosen group out of
sample. So the 99% holds in substance (97 to 99% by a rough extrapolation), and on this problem it
is the right choice; these are values of the logged knowledge gradient, mostly drift off the
single tracks, so they show what the rule would choose. Its effect on the lead over EIFN is
untested: that needs whole runs with the full search on many seeds, and by the rule
fixed beforehand the choices didn't change enough to propose them, though narrowly for the group
(an extra late state, outside the rule, also changed it both ways). (7) **Random search** (no arm
until PR 468's check): 24 random full evaluations barely improve the design's recommendation, and
every arm here ends 3 to 6 times below random search at 24, under both scores. (8) **EIFN pays
for a new composition and powder at every evaluation**, $301 of each 1051, which buys almost
nothing on this problem, while pKGFN prints on powders it has; part of pKGFN's lead was that
("What the lead is made of", above). Against an EIFN that prints only on the design powders (PR
468, 48 seeds), about half of the lead is left over 12 to 24 full evaluations, all of it at 20
and 24 ([PR 468's reuse arms](#pr-468s-reuse-arms-2026-12-27-eifn-that-prints-on-powders-it-already-has)). EIFN's own acquisition search (4 restarts whatever the dimension) was steady at every
state the audit checked on the `sample_around_best` arm, which ends no lower than C's runs; no
SAAS arm was rerun with a wider one. (9) **Both methods recommend on the violating side of the
keyholing limit** with the plug-in rule. Taking the window in expectation lowered both arms'
regret about 1.4 times and left the lead where it was, on 37 refit seeds; rescoring all 48 stored
runs both ways is still to do ([audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md), findings 2, 7 and 9).

## Caveats

- **One benchmark in the first two sessions.** Manu has 4 nodes, 4 inputs (20 in the SAASBO
  variant), noiseless node functions drawn from GPs, and M = 8 NUTS draws per node. The batch
  results are for this problem and these settings; the scaling cells are the only part that goes
  deeper or to more draws. The third session added more draws (D) and the lab's LPBF network (C),
  with the caveats listed [below](#third-session-caveats).
- **The EIFN fantasy method in the first run's tables** conditions noise-free fantasies with
  each node's fitted noise (PR 381, 7f28d956). The exactly conditioned method ran in the second
  session (above); its q = 8 lead does not survive Holm's correction for the nine paired
  comparisons there (adjusted p = 0.13) and was not confirmed on new seeds in the third (A), and
  the q = 4 lead seen at 15 seeds shrank at 48. Past q = 8 the lead is established (B).
- **The local starts are one untuned heuristic:** 16 Gaussian perturbations (sd 0.05) of each of
  the 4 best observed points and of each point picked so far, added to 128 Sobol raw samples, with
  the best 4 as restarts. BoTorch's `sample_around_best` initializer option, at the same width
  (σ = 0.025 of the box), matched or beat them at 48 seeds in the third session (E). The same-state checks are at one late state per seed (after 16
  evaluations).
- **The first EIFN MC-pending runs used the old qLogEI** (max over q in output units), and so did
  their two controls (tau_max 1e-4; 512 MC samples, seeds 0-23). The corrected runs replace them
  in every headline number; the in-loop Wilson record also comes from the corrected runs.
- **pKGFN's regret is rescored after the run,** at 7 costs, from models rebuilt exactly. Below
  about 5e-4 it mostly records whether a run found the optimum's basin (see above).
- **Compute times** are CPU seconds of one core (AMD EPYC 7763), with 1 to 9 runs sharing a node.
  They compare methods within a job well, and across jobs approximately. Function evaluations
  cost nothing here, so batches show no wall-clock gain from parallel evaluation; their compute
  advantage comes from refitting NUTS once per batch.
- **Intervals** are 95% percentile bootstraps over seeds, one comparison at a time. The second
  session's nine comparisons are corrected for their number (Holm, above), and the third
  session's within each item.
- **The Wilson checks** are on each seed's initial fit (before batch 1) and, in the loop, against
  a joint optimization from 4 random starts and the greedy batch, which is a lower bound on the
  best batch.
- **Housekeeping on ORC.** Before rerunning the failed batch-check array (16316543), I deleted its
  logs in `out/batch_check/logs/`, and the rerun's provenance records replaced its own. Its Slurm
  output files are kept in [`results/slurm/`](results/slurm/). CLAUDE.md asks to check before
  deleting files on ORC, and I did not. Nothing else was deleted, apart from this run's own
  temporary files (upload tarballs and helper scripts).

### Third session caveats

- **The LPBF network is the demo file's synthetic functions,** smooth sigmoids chosen to look
  plausible, not fits to lab data. The noise (independent Gaussian, 3% of each node's output
  range, fixed per evaluated point) and the objective (yield strength inside the file's process
  window, as an exact L1 penalty of weight 1) are this session's choices; the window was needed
  because plain yield strength is solved by the first EI step (see C). The file's docstring counts
  14 inputs, "plus 1 passthrough", which its code doesn't define; its decision vector has 13. Its
  three dead-end outputs (crack susceptibility, flowability, elongation) feed nothing and are not
  modeled.
- **On the noisy network, fantasies are drawn noise-free and conditioned with each node's fitted
  noise.** That is the right conditioning for noisy observations (and sidesteps the GPyTorch cache
  bug, which needs a noise level other than the fitted one); drawing the fantasies from the latent
  posterior instead of the predictive one understates their spread by about 1-2% here. The EI
  incumbent is the best plug-in posterior mean at the observed points, not the largest noisy
  observation, which is biased upward.
- **Two regret metrics on the noisy network.** `regret_best_observed`, the metric of every Manu
  table, scores the evaluated point that is truly best, which a lab could not identify from noisy
  data; `regret_recommended` scores the point the model would recommend (the best plug-in mean over
  a fixed 1024-point Sobol set and the evaluated points), which it could.
- **Several arms shared a task:** C's q = 1 arms ran side by side on 3 cores and its batch arms on
  6, D's two arms on 2, each run on its own core, so compute times compare within a task, and
  across tasks approximately.
- **Each `M` in D has its own initial NUTS fits,** so the cells at different `M` are not paired
  with each other; only (a) against (d) within a cell is. At `M = 64` the first 24 seeds ran with
  the other cells and seeds 24-47 were added later in the session (same settings and snapshot).
- **E pairs across sessions:** its `sample_around_best` runs ran in this session, its local-start
  and default-start runs in the first. Eight local-start runs per q, rerun here, reproduced the
  first session's histories exactly.
- **At q = 24 the whole budget is one batch,** so B's q = 24 comparison is of batches built from
  the initial fit alone; at q = 12 there are two.
- **Holm's adjustment is applied within each item** (B over its two q, D over its `M > 8` cells, E
  over its three q, C over its comparisons), not across the session. A has one comparison, fixed in
  advance; its pooled 96-seed figure includes the seeds that prompted the test and is descriptive.
- **pKGFN was not run on the LPBF network.** The port's pKGFN (`mcmc_batch.pkgfn_batch`) is
  written for Manu: one output per node, candidate inputs built from Manu's parents, and node
  costs from Manu. The lab's network needs evaluation groups that return two outputs from one
  experiment (CALPHAD; single tracks give width and depth), candidates for seven downstream nodes
  built only from parent outputs actually observed together (one powder, one build), the
  atomization cost shared by the three powder measurements, and the window inside the knowledge
  gradient's inner maximum. That is a new implementation, not a setting (see the open questions;
  started in [issue 464](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/464)).
  Issue 464's session built it and ran it
  ([below](#issue-464-2026-12-16-pkgfn-on-the-labs-lpbf-network)).

## Files and reproduction

Scripts (all in this folder, run from the repo root):

| file | what it does |
|---|---|
| [`orc.sh`](orc.sh) | login-node helper: the pinned Python environment, code snapshots, job submission, status |
| [`step3.py`](step3.py), [`step3.sbatch`](step3.sbatch) | one (family, method, q, seed, node variant) run of `../batch/mcmc_batch.py`, and the controls (`--tau-max`, `--local-starts`, `--local-first`); one seed per array task, every run on its own core |
| [`highdim.py`](highdim.py) | the 20-input Manu (8 irrelevant inputs per root node) |
| [`pkgfn_rec.py`](pkgfn_rec.py), [`pkgfn_rec.sbatch`](pkgfn_rec.sbatch) | rebuilds pKGFN runs and rescores their recommendations every 280 of cost |
| [`floor_check.py`](floor_check.py) | the regret floor of the 1024-point recommendation grid |
| [`batch_check.py`](batch_check.py), [`batch_check.sbatch`](batch_check.sbatch) | same-state batches: first runs' pending, corrected pending, fantasy, 4x restarts |
| [`grad_check.py`](grad_check.py), [`grad_check.sbatch`](grad_check.sbatch) | gradients and L-BFGS-B moves of both acquisitions late in a run; pending with 512 MC samples and with local starts |
| [`scaling.py`](scaling.py), [`scaling.sbatch`](scaling.sbatch) | runtime and memory of options (a)-(e) for M = 8-256 and K = 2-6 |
| [`wilson.py`](wilson.py), [`wilson.sbatch`](wilson.sbatch) | greedy vs. best batch, exact (discrete) and with BoTorch's optimizer (continuous) |
| [`provenance.py`](provenance.py), [`init_provenance.py`](init_provenance.py) | a `PROVENANCE.json` per job (`results/*/provenance/`), and post hoc from `sacct` for the three initial-fit jobs |
| [`fetch.sh`](fetch.sh) | brings `out/` back from ORC, checks every sha256, runs the scrub gate, writes `results/MANIFEST.csv` |
| [`fixed_fantasy.sh`](fixed_fantasy.sh) | the second session's job: EIFN fantasy models conditioned exactly, 48 seeds, q = 2, 4, 8, and the two reproduction controls (`REPRO_SEEDS`) |
| [`fetch_fixed_fantasy.sh`](fetch_fixed_fantasy.sh) | the same as `fetch.sh` for the second session, into `results_fixed_fantasy/` |
| [`zenodo/`](zenodo/) | the campaign's Zenodo bundles: `BUNDLES`, `MANIFEST.csv`, `REVIEW.json`, `.zenodo.json` (see "Data") |
| [`analyze.py`](analyze.py) | every table ([`results/tables.md`](results/tables.md)) and figure ([`figures/`](figures/)) |
| [`data_table.py`](data_table.py) | the data tables below, from each session's `MANIFEST.csv` |

To reproduce on ORC (the job comments in each `.sbatch` give the settings used):

```bash
RUN=~/dal_hpc/runs/<folder> bash orc.sh setup                     # venv with the pinned versions; writes env/pip_freeze.txt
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
| 16317415, 16317521 | gradient check: smoke on seed 0; then 48 seeds with the 512-sample and local-start batches, where 44 of 48 tasks ran out of memory at 16 GB (their finished results are kept, with provenance written afterwards from `sacct`) | 6066c24c, 6434351d |
| 16318093, 16318094, 16318126 | gradient check: the 46 (q, seed) runs missing from 16317521, one core and 24-48 GB each | 00868554 |
| 16318225, 16318226 | EIFN MC pending points with local starts: smoke test (seed 0, short budget), then q = 2, 4, 8 | d45e5cea |
| 16318672, 16318673 | EIFN fantasy models with local starts (q = 2, 4, 8), and q = 1 with local starts | c8a7c4a8 |
| 16340055 | second session (2026-12-13): EIFN fantasy models conditioned exactly, local starts, q = 2, 4, 8, seeds 0-47 (`results_fixed_fantasy/`) | d145a879 |
| 16340056, 16340057 | second session: reproduction controls, seeds 0-7: MC pending points, and fantasy models with the fitted noise (`--fantasy-noise fitted`), local starts, q = 2, 4, 8 | d145a879 |

Third session (2026-12-15):

| file | what it does |
|---|---|
| [`../lpbf_problem.py`](../lpbf_problem.py), [`../test_lpbf_problem.py`](../test_lpbf_problem.py) | the lab's LPBF network (`bofn_expanded_demo.py`, v2) as a noisy BOFN problem, its process-window objective and its optimum; and its tests |
| [`lpbf.py`](lpbf.py) | installs the LPBF problem in `mcmc_batch` (`step3.py --problem lpbf`): the window inside the acquisitions, the plug-in incumbent and recommendation, and the regret on the noiseless network |
| [`followup.sh`](followup.sh) | the session's driver on the login node: stages the inputs, submits A-E and the extensions, writes the initial-fit jobs' provenance |
| [`fetch_followup.sh`](fetch_followup.sh) | brings `out/` and `env/` back into [`results_followup/`](results_followup/), checks every sha256, scrubs and gates, writes `MANIFEST.csv` |
| [`followup_analyze.py`](followup_analyze.py) | the tables ([`results_followup/tables.md`](results_followup/tables.md), `summary.json`) and the two figures |

```bash
# on ORC, in the session folder, after orc.sh setup and orc.sh code for both snapshots
RUN=$PWD bash followup.sh stage c690d05fdd454a7111d229791008c39356c76af5
RUN=$PWD bash followup.sh submit-abde c690d05fdd454a7111d229791008c39356c76af5   # also submit-e1, -e2, -b2, -d64b
RUN=$PWD bash followup.sh submit-c c0747d50c6ef6431494e679405df97712f773acc   # C, from the snapshot with the LPBF problem
RUN=$PWD bash followup.sh init-provenance c690d05fdd454a7111d229791008c39356c76af5
# on a machine with `ssh orc`, from the repo root
RUN_REMOTE=dal_hpc/runs/343-49462606388 bash benchmarks/partial_kgfn/orc/fetch_followup.sh
python -m benchmarks.partial_kgfn.orc.followup_analyze
python -m pytest benchmarks/partial_kgfn/test_lpbf_problem.py
```

Slurm jobs of the third session (2026-12-15), all on `m12` (`zen3`), no QOS; the run jobs write a
`PROVENANCE.json` per task, and `followup.sh init-provenance` wrote one per initial-fit job from
`sacct`:

| job | what | code |
|---|---|---|
| 16423106-16423109 | A: initial designs and NUTS fits, seeds 48-95 | c690d05f |
| 16423110 | A: EIFN q = 8, MC pending points and exact fantasy models, local starts, seeds 48-95 | c690d05f |
| 16423111 | B: the same two arms at q = 12 and 24, seeds 0-47 | c690d05f |
| 16423128, 16423129 | E: `sample_around_best` (σ = 0.025) at q = 2, 4, 8, seeds 0-47; its control, local starts rerun, seeds 0-7 | c690d05f |
| 16423130-33, 16423135-38, 16423140, 16423161, 16423163-64, 16425609-10, 16425612-13 | D: initial fits at `M = 32` and 64, Manu and the 20-input Manu | c690d05f |
| 16423134, 16423139, 16423162, 16423165, 16425611, 16425614 | D: (a) and (d) at q = 1 (`M = 64`: seeds 0-23, then 24-47) | c690d05f |
| 16424326-29, 16424333 | C: initial fits on the LPBF network, with the window (48 seeds) and without (12) | c0747d50 |
| 16424331, 16424332, 16424334 | C: (a), (d) and MAP at q = 1; MC pending points and fantasy models at q = 2, 4, 8; the control without the window | c0747d50 |
| 16424684, 16424946 | E extensions: q = 1; q = 12 and 24 | c690d05f |
| 16425169 | B control: MC pending points with 256 MC samples, q = 12 and 24 | c690d05f |

Every job ran from a snapshot of `benchmarks/` at a pushed commit of this branch
(`git archive`, unpacked on ORC with the commit in a `COMMIT` file), so later commits never
changed a queued job. The environment lock (`env/pip_freeze.txt`, `env/module_list.txt`) is in
[`results/env/`](results/env/) (the third session's, identical, in
[`results_followup/env/`](results_followup/env/)); see "Compute" above.

Issue 464 (2026-12-16):

| file | what it does |
|---|---|
| [`../pkgfn_lpbf.py`](../pkgfn_lpbf.py), [`../test_pkgfn_lpbf.py`](../test_pkgfn_lpbf.py) | pKGFN for the LPBF network (evaluation groups, lineages, the shared atomization cost, the window inside the inner maximum, resuming from a log) and its 22 tests, which include `step3 --quota-safe`'s |
| [`pkgfn_lpbf.sh`](pkgfn_lpbf.sh) | the session's driver on the login node: stages C's initial fits, submits the Manu reproduction, the arrays, the resubmitted tasks and the long arrays, and (`resume-a-long`, PR 468) the died (a) seeds resumed from their logs |
| [`unscrub_logs.py`](unscrub_logs.py) | run on ORC by the fetch: puts back numbers that a job's log scrub took for the user id, from the run's JSON (or, for a run killed before its JSON, from the log's own sequence of costs), and updates the provenance records |
| [`memprobe_pkgfn.py`](memprobe_pkgfn.py) | the peak memory of each pKGFN phase over a few steps (the knowledge-gradient step's grows; `--chunk` bounds it) |
| [`fetch_pkgfn.sh`](fetch_pkgfn.sh) | brings `out/` and `env/` back into [`results_pkgfn/`](results_pkgfn/), checks every sha256, scrubs and gates, gzips pKGFN's results, writes `MANIFEST.csv` |
| [`pkgfn_analyze.py`](pkgfn_analyze.py) | the tables ([`results_pkgfn/tables.md`](results_pkgfn/tables.md), `summary.json`) and the two figures; checks every rerun's log against the died logs |
| [`pkgfn_probe.py`](pkgfn_probe.py) | the knowledge-gradient probe against the base runs ([`results_pkgfn/followup/probe_tables.md`](results_pkgfn/followup/probe_tables.md), `probe_summary.json`) |

It also changed `../batch/mcmc_batch.py` (`group_kg_values`, which `kg_values` now calls),
`../batch/mcmc_network.py` (an objective and marginal means in `grid_value`, the fantasies' log
density), [`lpbf.py`](lpbf.py) (`refine_recommendation_obj`, now `saas_network.refine_recommendation`,
EIFN's refined recommendation,
pKGFN installed for `--problem lpbf`), `step3.py` (the new options; the follow-ups added
`--replay-log` and `--quota-safe`) and `step3.sbatch` (`THREADS`).

```bash
# on ORC, in the session folder, after orc.sh setup and orc.sh code for the snapshot
SHA=dca04b537bda2ab18a2e69cbd4cad8cce2594fdc
RUN=$PWD bash pkgfn_lpbf.sh stage $SHA
RUN=$PWD bash pkgfn_lpbf.sh submit-manu $SHA                  # and at ea77685
RUN=$PWD bash pkgfn_lpbf.sh submit-main $SHA
RUN=$PWD SEEDS=20,42 bash pkgfn_lpbf.sh resubmit-a $SHA       # after scancel of the two slow tasks
RUN=$PWD bash pkgfn_lpbf.sh submit-long $SHA                  # 16444610, the fifth try
RUN=$PWD bash pkgfn_lpbf.sh submit-d-long $SHA                # 16443546
# on a machine with `ssh orc`, from the repo root
RUN_REMOTE=dal_hpc/runs/464-49681651292 bash benchmarks/partial_kgfn/orc/fetch_pkgfn.sh
python -m benchmarks.partial_kgfn.orc.pkgfn_analyze
python -m pytest benchmarks/partial_kgfn/test_pkgfn_lpbf.py
# the follow-ups (PR 468): on ORC, the died (a) seeds resumed from home (RUN/replay/ holds copies
# of their died logs), 16576486
SEEDS=1,2,4,5,11,12,14,15,16,17,21,25,28,33,35,36,37,38,39,40,42,44,45 RUN=$PWD \
  bash pkgfn_lpbf.sh resume-a-long 25092723ff49f68680fdd0662d99d123b044db8b
# from the repo root: the follow-up folders, and the probe's tables
RUN_REMOTE='/nobackup/autodelete/usr/$USER/dal_hpc/runs/468-50122072171' \
  DEST=benchmarks/partial_kgfn/orc/results_pkgfn/followup bash benchmarks/partial_kgfn/orc/fetch_pkgfn.sh
RUN_REMOTE=dal_hpc/runs/468-50334269302 DEST=benchmarks/partial_kgfn/orc/results_pkgfn/resume \
  bash benchmarks/partial_kgfn/orc/fetch_pkgfn.sh
python -m benchmarks.partial_kgfn.orc.pkgfn_probe
```

Slurm jobs of issue 464's session (2026-12-16), all on `m12` (`zen3`), no QOS, from a snapshot of
`dca04b5` unless noted, each task with its `PROVENANCE.json`:

| job | what |
|---|---|
| 16439451 | Manu pKGFN at q = 1, seeds 0-2, 10 steps, at `ea77685`: the refactor against the first session's runs |
| 16439781 | the same at `dca04b5` |
| 16439777 | pKGFN (a), the file's costs, seeds 0-47, 3 h 10 min cap; tasks 20 and 42 cancelled after 15 minutes (they ran about 20 times slower than the rest) |
| 16440242 | pKGFN (a), seeds 20 and 42, resubmitted |
| 16439778 | pKGFN (d), seeds 0-47, 3 h 10 min cap |
| 16439779 | pKGFN (a), atomization 20, seeds 0-47, 3 h 10 min cap |
| 16439780 | EIFN, `sample_around_best` (σ = 0.025), refined recommendation recorded, seeds 0-47 |
| 16440246 | pKGFN (a), the file's costs, seeds 0-47, 13 h cap, 10 GB: 16 runs killed for memory, the rest cancelled at 07:12 UTC (about 2 h 40 min in) |
| 16442796 | the same, with `MALLOC_MMAP_THRESHOLD_=65536 MALLOC_TRIM_THRESHOLD_=0` and 16 GB: cancelled at 07:55 UTC near step 40, its peaks on course for 16 GB near step 160 |
| 16443545 | the same, with 64 GB and a 22 h cap: cancelled at 08:16 UTC for the next |
| 16443986 | the same, with `--chunk 2`, 32 GB and a 24 h cap: cancelled at 08:55 UTC for the next (about half its seeds would have reached the cap short of the budget) |
| 16444610 | the same, with `--chunk 2`, 32 GB and a 48 h cap (`submit-long`): 25 seeds finished; 23 died at home's file quota on 2026-12-17 |
| 16443546 | pKGFN (d), the file's costs, seeds 0-47, with the allocator settings, 16 GB and a 9 h cap (`submit-d-long`): all 48 finished |

The follow-ups (PR 468), from a folder under `/nobackup` on 2026-12-17 and from home on 12-20:

| job | what |
|---|---|
| 16494002 | the 23 died (a) seeds from the start, at `dca04b5`, 64 GB, 58 h cap: died at `/nobackup`'s file quota after 83 to 114 steps |
| 16494110, 16494111, 16494112 | the knowledge-gradient probe (f32, i1025, f32_i1025), at `dca04b5`, 96, 96 and 192 GB, 3 h cap: died at the same quota after about 2 h |
| 16494676 | the replay check: seed 0's log cut to 5 steps, 8 steps, at `f7dbcc5b`: every field and record matched seed 0's finished run |
| 16494800 | the 23 seeds resumed from their logs, at `f7dbcc5b`, 64 GB, 48 h cap: died at the same quota after repeating 104 to 130 steps |
| 16495553, 16495554 | the f32 probe's seed 0 for 6 steps at 8 and 16 threads |
| 16576486 | the 23 seeds resumed from their logs again, from home with `--quota-safe` (`resume-a-long`), at `25092723`, 96 GB, 48 h cap: from 06:52 UTC on 2026-12-20, all 23 finished between 12:47 and 23:58 UTC that day |

The environment lock is in [`results_pkgfn/env/`](results_pkgfn/env/): the first run's pins and
modules, except `tqdm` 4.70.2 instead of 4.70.1.

PR 468's check (2026-12-25), run on a GitHub Actions runner (4 cores, 15 GB) with ORC's package
versions ([`results_pkgfn/env/`](results_pkgfn/env/)), not on ORC:

| file | what it does |
|---|---|
| [`random_lpbf.py`](random_lpbf.py) | the two random-search arms (whole passes; single steps), from the stored design and fits, scored at 2 to 24 full evaluations |
| [`pkgfn_search.py`](pkgfn_search.py), [`test_pkgfn_search.py`](test_pkgfn_search.py) | pKGFN's full candidate search (every eligible parent, gradient-refined inputs), states rebuilt from the stored runs (`same-state`) and whole runs (`run`), and its 13 tests; the memory-light posterior (`PKGFN_LIGHT`, `PKGFN_PIECE`) |
| [`search_analyze.py`](search_analyze.py) | the tables ([`results_search/tables.md`](results_search/tables.md), `summary.json`) |

```bash
# from the repo root, with ORC's package versions
for s in $(seq 0 47); do
  OMP_NUM_THREADS=1 python -m benchmarks.partial_kgfn.orc.random_lpbf --arm full --seed $s \
    --out benchmarks/partial_kgfn/orc/results_random            # and --arm steps
done
# a same state: 2 threads for the refits, as on ORC, so the rebuilt state matches the log
OMP_NUM_THREADS=2 SEARCH_THREADS=1 KG_CHUNK=1 python -m benchmarks.partial_kgfn.orc.pkgfn_search \
  same-state --seed 3 --steps 308 --out benchmarks/partial_kgfn/orc/results_search --maxiter 10 \
  --n-raw 1 --n-raw-calphad 32 --calphad-starts 2 --refine-top 2 --s16-grad-top 2 --fresh 8
# a whole run with the full search (the first session: 1 thread, stopped after 30 steps)
OMP_NUM_THREADS=1 python -m benchmarks.partial_kgfn.orc.pkgfn_search run --seed 0 --maxiter 10 \
  --n-raw 1 --n-raw-calphad 32 --calphad-starts 3 --refine-top 3 --parts s16 all full \
  --max-seconds <s>
python -m benchmarks.partial_kgfn.orc.search_analyze
python -m pytest benchmarks/partial_kgfn/orc/test_pkgfn_search.py
```

PR 468's reuse arms (2026-12-27), on ORC (`~/dal_hpc/runs/468-51898553838`), from the code
snapshot at `32633244` and the venv of issue 464's session (the same pins, plus `py-spy`;
[`results_reuse/env/`](results_reuse/env/)):

| file | what it does |
|---|---|
| [`reuse_eifn.py`](reuse_eifn.py), [`../eifn_lpbf.py`](../eifn_lpbf.py), [`../test_eifn_lpbf.py`](../test_eifn_lpbf.py) | the reuse arms (`reuse`, `choice`) and the stored arm through the same loop (`new`), resumable from their steps files, and their 7 tests (the loop has been in `eifn_lpbf.py` since PR 468's refactor; `reuse_eifn.py` is its command line) |
| [`reuse_eifn.sbatch`](reuse_eifn.sbatch), [`reuse_eifn.sh`](reuse_eifn.sh) | one seed per array task (1 core, 16 GB, `zen3`); the pilot and the 48-seed arrays |
| [`reuse_analyze.py`](reuse_analyze.py) | the analysis, fixed before the arrays ran: [`results_reuse/tables.md`](results_reuse/tables.md), `summary.json` and [`figures/reuse_eifn_regret.png`](figures/reuse_eifn_regret.png) |
| [`reuse_repro_check.py`](reuse_repro_check.py) | why `--arm new` repeats the stored arm only up to rounding: every node's third refit with the node data strided and contiguous, and the loop with the stored layout, record by record |
| [`fetch_reuse.sh`](fetch_reuse.sh) | brings the session's files from ORC over the open connection, checks every sha256, scrubs, and writes `results_reuse/MANIFEST.csv` |

| job | what it ran |
|---|---|
| 16761195 | pilot: the stored arm through `reuse_eifn.py` (`--arm new`), seeds 0 and 1, 3 evaluations |
| 16761196, 16761197 | pilot: reuse only and reuse or new, seeds 0 and 1, 4 evaluations |
| 16761247 | reuse only, seeds 0 to 47, 1 core, 16 GB, 8 h cap |
| 16761248 | reuse or new, seeds 0 to 47, the same |
| 16761818 | the unmodified stored arm (`step3.py`), seeds 0 and 1, 6 evaluations, 8 GB |

```bash
# on ORC, in the session's folder, with the snapshot unpacked by orc.sh code
RUN=~/dal_hpc/runs/<thread>-<run id> bash code/<sha12>/benchmarks/partial_kgfn/orc/reuse_eifn.sh pilot <sha>
RUN=~/dal_hpc/runs/<thread>-<run id> bash code/<sha12>/benchmarks/partial_kgfn/orc/reuse_eifn.sh submit <sha> reuse   # and choice
# on a runner, from the repo root
RUN_REMOTE=dal_hpc/runs/468-51898553838 bash benchmarks/partial_kgfn/orc/fetch_reuse.sh
python -m benchmarks.partial_kgfn.orc.reuse_analyze
OMP_NUM_THREADS=1 python -m benchmarks.partial_kgfn.orc.reuse_repro_check --seed 1 --evals 6 --out <file>
python -m pytest benchmarks/partial_kgfn/test_eifn_lpbf.py
```

## Data

Every file this run wrote under `out/` and `env/` in its ORC folder has a copy with a matching
sha256 on this branch, under [`results/`](results/). 3244 of them came late: the repo's
`.gitignore` rules `env/`, `*.log` and `*.out` kept the environment lock, the 2436 per-run logs
and the 806 Slurm output files out of this run's commits, although `MANIFEST.csv` listed them as
committed. The second ORC session (2026-12-13) fetched them from this run's ORC folder, checked
every sha256 against `MANIFEST.csv` (3244 of 3244 matched), exempted these folders from those
rules, and committed them. Two Slurm output files named a compute node in a cancellation
message; the copies here say `(node)` instead, and their `MANIFEST.csv` rows give both sums.
[`results/MANIFEST.csv`](results/MANIFEST.csv)
lists each file's ORC path, size, sha256 and repo path; [`fetch.sh`](fetch.sh) checked every sum
after the transfer, and checked that no file names the ORC user. Per folder
([`data_table.py`](data_table.py); the digest is the sha256 of the folder's sorted
`sha256  path` lines):

| folder on ORC (`~/dal_hpc/runs/343-48943363625/`) | files | size | sha256 digest (first 16 hex) | copies |
|---|---|---|---|---|
| `env` | 2 | 0.00 MB | `ae1f03fdaaf36de1` | ORC; repo (this branch, since 2026-12-13) |
| `out` | 1 | 0.00 MB | `b76bfd0dfc9a55d0` | ORC; repo (this branch) |
| `out/batch_check` | 336 | 0.91 MB | `caa6308f051d652b` | ORC; repo (this branch) |
| `out/grad_check` | 7 | 0.04 MB | `5cb948f71ab1c95e` | ORC; repo (this branch) |
| `out/grad_check2` | 382 | 2.21 MB | `97b022861e110e95` | ORC; repo (this branch) |
| `out/scaling` | 18 | 0.06 MB | `c59a5fe5cef63def` | ORC; repo (this branch) |
| `out/slurm` | 806 | 0.04 MB | `ee4f0a5399821b91` | ORC; repo (this branch; 2 files with a node name scrubbed, both sums in `MANIFEST.csv`) |
| `out/smoke` | 24 | 0.05 MB | `7f862b8058923e32` | ORC; repo (this branch) |
| `out/smoke2` | 7 | 0.01 MB | `20feb63012f1da30` | ORC; repo (this branch) |
| `out/smoke_local` | 7 | 0.01 MB | `19f839f7a6c23a7c` | ORC; repo (this branch) |
| `out/step3` | 1 | 0.00 MB | `3c0e46e0bb1cf5e0` | ORC; repo (this branch) |
| `out/step3/eifn` | 1248 | 6.85 MB | `0c7cbfc00b8b0d71` | ORC; repo (this branch) |
| `out/step3/init` | 84 | 0.16 MB | `47fe30aee522e506` | ORC; repo (this branch) |
| `out/step3/logs` | 1776 | 6.28 MB | `48f27035bf20b378` | ORC; repo (this branch) |
| `out/step3/pkgfn` | 528 | 15.28 MB | `9485de926da90eae` | ORC; repo (this branch) |
| `out/step3/pkgfn_rec` | 577 | 1.78 MB | `3c937261c9daa06d` | ORC; repo (this branch) |
| `out/step3/provenance` | 483 | 1.75 MB | `4b271f69644776fd` | ORC; repo (this branch) |
| `out/step3_hd8` | 1 | 0.00 MB | `4d71ce0d58ba78a2` | ORC; repo (this branch) |
| `out/step3_hd8/eifn` | 72 | 1.01 MB | `fe9f048358004dd8` | ORC; repo (this branch) |
| `out/step3_hd8/init` | 48 | 0.14 MB | `91ce183332988a5b` | ORC; repo (this branch) |
| `out/step3_hd8/logs` | 144 | 1.44 MB | `ffc76deef4afa28c` | ORC; repo (this branch) |
| `out/step3_hd8/pkgfn` | 72 | 5.46 MB | `d195915ff8123f58` | ORC; repo (this branch) |
| `out/step3_hd8/pkgfn_rec` | 119 | 0.40 MB | `e77a0fcc861f9df7` | ORC; repo (this branch) |
| `out/step3_hd8/provenance` | 96 | 0.25 MB | `0416af080c60456c` | ORC; repo (this branch) |
| `out/wilson` | 96 | 0.26 MB | `4f393ed4481501c9` | ORC; repo (this branch) |
| `out/wilson_logmax` | 72 | 0.21 MB | `2febf08ef234d920` | ORC; repo (this branch) |
| `out/wilson_smoke` | 4 | 0.01 MB | `a7f553159c379aa5` | ORC; repo (this branch) |
| **total** | 7011 | 44.6 MB | `MANIFEST.csv` sha256 `292644bfe18c257a` (1.71 MB) | none only on ORC |

Only on ORC, and not needed to reuse the results:

| what | size | why there is no copy |
|---|---|---|
| `venv/` | 1.2 GB | the Python environment; `orc.sh setup` rebuilds it with the pinned versions |
| `code/` | 296 MB, 15 snapshots | `git archive` of `benchmarks/` at pushed commits of this branch (the jobs table's `code` column) |
| `floor_check.py` | under 1 kB | the copy run on the login node; [`floor_check.py`](floor_check.py) here is the same file with its recorded output added as a docstring |
| `pack.tgz`, `sums.txt` | 11 MB, 0.8 MB | the last transfer's tarball and checksums |

### Second session (2026-12-13)

Every file the second session wrote under `out/` and `env/` in its ORC folder has a copy with a
matching sha256 on this branch: under [`results_fixed_fantasy/`](results_fixed_fantasy/), or, for
the 48 initial fits and `optimum.json` the jobs read, the committed files they were copied from
(`MANIFEST.csv` checks them against those). [`fetch_fixed_fantasy.sh`](fetch_fixed_fantasy.sh)
checked every sum after the transfer, and that no file names the ORC user or is dropped by
`.gitignore`. Per folder ([`data_table.py`](data_table.py) `results_fixed_fantasy`):

| folder on ORC (`~/dal_hpc/runs/381-49055217243/`) | files | size | sha256 digest (first 16 hex) | copies |
|---|---|---|---|---|
| `env` | 4 | 0.00 MB | `e8c7efd374961092` | ORC; repo (this branch) |
| `out` | 1 | 0.00 MB | `f9cf949324860c2d` | ORC; repo (this branch) |
| `out/slurm` | 64 | 0.00 MB | `dcf247caa827911a` | ORC; repo (this branch) |
| `out/step3` | 1 | 0.00 MB | `3c0e46e0bb1cf5e0` | ORC; repo (this branch) |
| `out/step3/eifn` | 192 | 0.84 MB | `91b466df36bafb9a` | ORC; repo (this branch) |
| `out/step3/init` | 48 | 0.16 MB | `ebeacd6e7b396e43` | ORC; repo (this branch) |
| `out/step3/logs` | 192 | 0.34 MB | `6d700d1f9b1ad6a5` | ORC; repo (this branch) |
| `out/step3/provenance` | 64 | 0.20 MB | `f5d547602bcbe158` | ORC; repo (this branch) |
| **total** | 566 | 1.5 MB | `MANIFEST.csv` sha256 `6d42f234739d35ba` (0.15 MB) | 0 files only on ORC |

Only on ORC, and not needed to reuse the results: `venv/` (1.2 GB, built from the first run's
lock, `env/req_from_first_run.txt`), the code snapshot `code/d145a8798b60/` and its tarball
(`git archive` of d145a879), `x/` (the same archive, unpacked to run `fixed_fantasy.sh`),
`pack.tgz` and `sums.txt` (the transfer), and `run1_missing.txt` and `run1_missing.tgz` (the
transfer of the first run's 3242 logs and Slurm output files).

### Third session (2026-12-15)

Every file the third session wrote under `out/` and `env/` in its ORC folder has a copy with a
matching sha256 on this branch: under [`results_followup/`](results_followup/), or, for the
initial fits that B and E read from the earlier sessions and the `optimum.json` files the jobs
read, the committed files they were copied from (`MANIFEST.csv` checks them against those). Of
the 4998 files, 4895 are under `results_followup/`, which adds `MANIFEST.csv`, `summary.json`
and `tables.md` (4898 files in all). The other 103 are copies of 49 files committed earlier:
B and E each read the initial fits of seeds 0-11 (`../results/mcmc_batch/init/`) and 12-47
(`results/step3/init/`), and seven jobs read `../results/mcmc_batch/optimum.json`. [`fetch_followup.sh`](fetch_followup.sh)
checked every sum after the transfer, scrubbed the logs of tasks still running when it ran (each
job scrubs its own at the end), and checked that no file names the ORC user or is dropped by
`.gitignore`. Per folder ([`data_table.py`](data_table.py) `results_followup`):

| folder on ORC (`~/dal_hpc/runs/343-49462606388/`) | files | size | sha256 digest (first 16 hex) | copies |
|---|---|---|---|---|
| `env` | 2 | 0.00 MB | `ae1f03fdaaf36de1` | ORC; repo (this branch) |
| `out` | 1 | 0.00 MB | `732612159193c5e5` | ORC; repo (this branch) |
| `out/a_q8` | 341 | 0.93 MB | `17531a7caac88ec5` | ORC; repo (this branch) |
| `out/b_qlarge` | 961 | 3.21 MB | `e7598df610aea3ac` | ORC; repo (this branch) |
| `out/c_lpbf` | 1061 | 7.23 MB | `e8ac2d384014ecbe` | ORC; repo (this branch) |
| `out/c_lpbf_nowin` | 62 | 0.39 MB | `655e329597b839d4` | ORC; repo (this branch) |
| `out/d_m32` | 341 | 1.83 MB | `5a85da5b743476ab` | ORC; repo (this branch) |
| `out/d_m32_hd8` | 341 | 2.74 MB | `cd88b1561b69d043` | ORC; repo (this branch) |
| `out/d_m64` | 341 | 2.42 MB | `41e753cce8c6f5bd` | ORC; repo (this branch) |
| `out/d_m64_hd8` | 341 | 3.80 MB | `0b00207e351b921c` | ORC; repo (this branch) |
| `out/e_sab` | 585 | 2.05 MB | `a4459135505f24e0` | ORC; repo (this branch) |
| `out/slurm` | 621 | 0.02 MB | `ee6c68ad4e4baafd` | ORC; repo (this branch) |
| **total** | 4998 | 24.6 MB | `MANIFEST.csv` sha256 `799c61c670a4d9ac` (1.28 MB) | 0 files only on ORC |

Only on ORC, and not needed to reuse the results: `venv/` (1.2 GB, built from the first run's
lock; its `pip freeze` is identical), the code snapshots `code/c690d05fdd45/` and
`code/c0747d50c6ef/` and their tarballs `code.tar` and `code2.tar` (`git archive` of c690d05 and
c0747d50), `x/` (`code.tar` unpacked on the login node), `followup.sh` (the committed driver),
and `pack.tgz` and `sums.txt` (the last transfer).

### Issue 464 session (2026-12-16)

Every file issue 464's session wrote under `out/` and `env/` in its ORC folder by 07:31 UTC has a
copy with a matching sha256 on this branch: under [`results_pkgfn/`](results_pkgfn/), or, for the
initial fits and `optimum.json` files the jobs read, the committed files they were copied from (C's
`results_followup/c_lpbf/`, and the hosted `../results/mcmc_batch/` for the Manu check;
`MANIFEST.csv` checks them against those). Of the 995 files, 893 are under `results_pkgfn/`, which
adds `MANIFEST.csv`, `summary.json` and `tables.md` (896 files in all), and 102 are copies of
committed files. [`fetch_pkgfn.sh`](fetch_pkgfn.sh) checked every sum after the transfer, and that
no file names the ORC user, home or user ID or is dropped by `.gitignore`. Two kinds of file
differ in form, not content: the 80 pKGFN results are gzipped (`gzip -n`, about 5 times smaller;
`MANIFEST.csv` gives the decompressed file's sha256), and 34 Slurm output files of cancelled tasks
say `(node)` where Slurm named a compute node (`MANIFEST.csv` gives both sums). The 48 logs of the
second long try (`pending_q1_saas_long_seed*.log`, 16442796) are copies of running logs, which
the fifth try (16444610) overwrites; its follow-up fetch
replaces them. Per folder ([`data_table.py`](data_table.py) `results_pkgfn`):

| folder on ORC (`~/dal_hpc/runs/464-49681651292/`) | files | size | sha256 digest (first 16 hex) | copies |
|---|---|---|---|---|
| `env` | 2 | 0.00 MB | `7e570a4d1be04375` | ORC; repo (this branch) |
| `out` | 1 | 0.00 MB | `c9a2f9156da40723` | ORC; repo (this branch) |
| `out/manu_repro` | 22 | 0.06 MB | `ca2c530834c363b4` | ORC; repo (this branch) |
| `out/pk_lpbf` | 625 | 10.59 MB | `2ba65643a0628856` | ORC; repo (this branch; the 80 pKGFN results gzipped) |
| `out/pk_smoke` | 49 | 0.54 MB | `ab62734111b7c0ce` | ORC; repo (this branch) |
| `out/slurm` | 296 | 0.02 MB | `0f7acc6fde4701a9` | ORC; repo (this branch; 34 with a node name scrubbed, both sums in `MANIFEST.csv`) |
| **total** | 995 | 11.2 MB | `MANIFEST.csv` sha256 `0bcf882e164ae9d3` (0.26 MB) | 0 files only on ORC (as of 07:31 UTC) |

Only on ORC, and not needed to reuse the results: `venv/` (1.2 GB, built from the first run's
lock), the code snapshots `code/7c842812330e/`, `code/ea77685eeb37/` and `code/dca04b537bda/`
(242 MB; `git archive` of this branch's base and of the two commits the jobs ran), `spy20.txt` (a
`py-spy` dump of one slow task), `pkgfn_lpbf.sh` (a copy of the committed driver, which submitted
the long arrays), `pack.tgz` and `sums.txt` (the last transfer), and what the long arrays
(16442796 until 07:55 UTC, 16443545 until 08:16, 16443986 until 08:55, then 16444610 and
16443546) write after 07:31
UTC.

### Issue 464 follow-ups (2026-12-17 to 12-20)

The follow-up folder under `/nobackup` (`/nobackup/autodelete/usr/<user>/dal_hpc/runs/468-50122072171/`)
holds the reruns of Dec 17, the replay check, the probe and the thread check. Every job in it has
ended (all died at the file quota but the checks), and every file under its `out/` and `env/` has
a copy with a matching sha256 on this branch, under
[`results_pkgfn/followup/`](results_pkgfn/followup/), or, for the initial fits and `optimum.json`
the jobs read, the committed files they were copied from. `fetch_pkgfn.sh` streamed it on Dec 20
without writing on ORC (the folder refuses writes): 242 files, every sha256 matched, no file names
the ORC user, home or user ID, none dropped by `.gitignore`. Added on the runner:
`died_dec18.json` (sacct's record of the 66 tasks that died), `probe_tables.md` and
`probe_summary.json` (`pkgfn_probe.py`). Per folder ([`data_table.py`](data_table.py)
`results_pkgfn/followup`):

| folder on ORC (`/nobackup/.../468-50122072171/`) | files | size | sha256 digest (first 16 hex) | copies |
|---|---|---|---|---|
| `env` | 2 | 0.00 MB | `7e570a4d1be04375` | ORC; repo (this branch) |
| `out` | 1 | 0.00 MB | `ff06286bec0a1377` | ORC; repo (this branch) |
| `out/pk_lpbf` | 95 | 1.19 MB | `67fc1fc2cca225f6` | ORC; repo (this branch) |
| `out/pk_probe` | 69 | 0.64 MB | `8b2353df34409524` | ORC; repo (this branch) |
| `out/replay_test` | 2 | 0.05 MB | `39cdce490fcdc496` | ORC; repo (this branch) |
| `out/slurm` | 69 | 0.00 MB | `7eac3c11ce54e5c7` | ORC; repo (this branch; all 69 are empty: the died tasks never reached their last line, and the three checks wrote only to their own logs) |
| `out/thread_test` | 4 | 0.10 MB | `1a3d606d25ad878f` | ORC; repo (this branch) |
| **total** | 242 | 2.0 MB | `MANIFEST.csv` sha256 `6fcf6e6712ebb27f` (0.07 MB) | 0 files only on ORC |

Only on ORC there, and not needed to reuse the results: `venv` (a link to the first session's),
the code snapshots `code/dca04b537bda/` and `code/f7dbcc5b9e9f/`, and `replay/` and
`replay_test/` (copies of the committed died logs).

The Dec 20 session's folder is in home, `~/dal_hpc/runs/468-50334269302/`: 16576486's runs, a
code-only snapshot of `25092723` (`benchmarks/` without its data folders, 72 files), and copies of
committed files (the 23 died logs in `replay/`, their initial fits and `optimum.json`, the
environment lock; all checked against the repo's sha256 on Dec 20). All 23 runs ended on Dec 20,
and on Dec 23 `fetch_pkgfn.sh` brought the folder's `out/` and `env/` into
[`results_pkgfn/resume/`](results_pkgfn/resume/): 119 files, every sha256 matched, none naming the
ORC user, home or user ID, none dropped by `.gitignore`. Every file has a copy with a matching
sha256 on this branch: the 23 results gzipped (`gzip -n`; `MANIFEST.csv` gives the decompressed
file's sha256), and the initial fits and `optimum.json` as the committed files they were copied
from. Per folder ([`data_table.py`](data_table.py) `results_pkgfn/resume`):

| folder on ORC (`~/dal_hpc/runs/468-50334269302/`) | files | size | sha256 digest (first 16 hex) | copies |
|---|---|---|---|---|
| `env` | 2 | 0.00 MB | `7e570a4d1be04375` | ORC; repo (this branch) |
| `out` | 1 | 0.00 MB | `4644522f75bdb228` | ORC; repo (this branch) |
| `out/pk_lpbf` | 93 | 3.89 MB | `ad2a489bb923f3fc` | ORC; repo (this branch; the 23 results gzipped, the 23 initial fits and `optimum.json` as the committed files they were copied from) |
| `out/slurm` | 23 | 0.00 MB | `fc2b1498a9496c3d` | ORC; repo (this branch) |
| **total** | 119 | 3.9 MB | `MANIFEST.csv` sha256 `33b75895d1bb9232` (0.03 MB) | 0 files only on ORC |

Only on ORC there, and not needed to reuse the results: the code snapshot and the copies of
committed files above. The Dec 23 session wrote nothing on ORC: it read `sacct`, ran the fetch's
`unscrub_logs.py` (no log had a scrubbed number, so it changed nothing) and streamed the files.

### PR 468's check (2026-12-25)

Run on a GitHub Actions runner, not on ORC, so nothing of it is on ORC. Every result is on this
branch:

- [`results_random/random/q1/`](results_random/random/q1/): `full_seed<s>.json`, random whole
  passes for seeds 0 to 47, and `steps_seed<s>.json`, random single steps, lowest seeds first. Each
  has the regret history at 0, 2, 4, 8, 12, 16, 20 and 24 full evaluations (both scores, the
  recommendation and its inputs), the settings, threads, time and peak memory.
- [`results_search/same_state/`](results_search/same_state/): `seed<s>_step<t>.json`, one per
  rebuilt state: per group and search the best candidate (parent, inputs, knowledge gradient per
  dollar, candidates scored, time), its fresh re-scorings, the logged next step and the check
  against it, the settings, threads and peak memory.
- `results_search/checks/<check>/same_state/`: the cheaper-settings checks, in the same format.
- [`results_search/runs/`](results_search/runs/): the two whole runs with the full search
  (`full_search_seed0.json`, `full_search_seed1.json`; the first session).
- [`results_search/tables.md`](results_search/tables.md), `summary.json`: written by
  `search_analyze.py` from the above and the stored runs.

### PR 468's reuse arms (2026-12-27)

Every file the session wrote in its ORC folder under `out/reuse`, `out/repro_stored`, `out/slurm`
(its own Slurm output), `out/jobs.txt` and `env/` has a copy with a matching sha256 on this branch,
under [`results_reuse/`](results_reuse/), listed with ORC's sha256 in
[`results_reuse/MANIFEST.csv`](results_reuse/MANIFEST.csv) (521 files). The results and
steps files are gzipped (`gzip -n`), and the manifest gives the decompressed file's sha256. Left out:
`out/repro_stored`'s copies of C's initial fits and `optimum.json`, which are
`results_followup/c_lpbf/`'s files.

- `reuse/q1/{reuse,choice}_seed<s>.json.gz`: each seed's result, with the history in the stored
  arm's format (both recommendation scores after every evaluation), the evaluations, the powders
  and their readings, time and peak memory. `.steps.jsonl.gz`: every evaluation with the refitted
  nodes' NUTS draws and raw parameters, the checkpoints a resumed run reads.
  `{new,reuse,choice}_pilot_seed{0,1}`: the pilot.
- `logs/`: a log per seed (with `/usr/bin/time -v`); `provenance/`: a record per task (the
  commit, inputs and outputs with sha256, the command and exit code); `slurm/`: the Slurm output,
  `jobs.txt` and `sacct.txt` (state, elapsed and CPU time, peak memory per task, written on the
  runner from Slurm's accounting over the open connection; times in ORC's local time, UTC-7; no
  node names).
- `repro_stored/`: the unmodified stored arm's rerun (16761818), in `step3.py`'s layout.
- `repro_check/`: the runner check of the node data's layout (`reuse_repro_check.py`).
- `env/`: the environment lock. `tables.md`, `summary.json`: written by `reuse_analyze.py`.

Nothing of the session is only on ORC.

### Zenodo

[`zenodo/`](zenodo/) is the input of `.github/workflows/orc-data.yml` (`path:
benchmarks/partial_kgfn/orc/zenodo`, `mode: publish`). `BUNDLES` lists eight tars, each one
folder of this branch packed by `scripts/orc_bundle.sh`: `results/` (this run, 6998 files),
`results_fixed_fantasy/` (the second session, 518 files), the hosted runs'
`../results/mcmc_batch/` (419 files, with the hosted `sample_around_best` check since
2026-12-15), `results_followup/` (the third session, 4898 files, added 2026-12-15),
`results_pkgfn/` (issue 464's session and its follow-ups, added 2026-12-16 as
`issue464-orc-pkgfn-lpbf.tar` with 896 files, 1476 on 2026-12-20 and 1522 on 2026-12-23), and,
added 2026-12-27, `results_random/` (64 files) and `results_search/` (16 files) from PR 468's
check and `results_reuse/` (PR 468's reuse arms, 531 files).
`MANIFEST.csv` gives each tar's sha256 (built twice, from a clean worktree and from a working
tree, with identical bytes); `REVIEW.json` is the check against byu-vcl
`transcripts-archive/REVIEW.md`, tied to that `MANIFEST.csv`; `.zenodo.json` gives the
description, the creators and links to issue 343 and PR 381. The lab's redaction gate (byu-vcl's
patterns and gitleaks 8.30.1) passed on these exact tars in a local run. The tars themselves are
not committed: the workflow rebuilds them at the commit it is given and checks them against
`MANIFEST.csv`.

Published in the lab's Zenodo community at the concept DOI
[10.5281/zenodo.25142878](https://doi.org/10.5281/zenodo.25142878), which resolves to the latest
version; cite that one. The redaction gate passed in every run that published it.

- **Version 1**, [10.5281/zenodo.25142879](https://doi.org/10.5281/zenodo.25142879), published
  2026-12-13 by `orc-data.yml`
  [run 49066786754](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/49066786754)
  at `e06ae55`: the first two sessions' bundles and the hosted bundle before its
  `sample_around_best` check.
- **Version 2**, [10.5281/zenodo.25260917](https://doi.org/10.5281/zenodo.25260917), published
  2026-12-16 by `orc-data.yml`
  [run 49680499225](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/49680499225)
  at `761ff39`: adds the third session's bundle, `issue343-orc-run3-followup.tar`
  (`results_followup/`), and replaces the hosted bundle with the one that includes the
  `sample_around_best` check. The first two bundles are unchanged (same bytes), and the record's
  `MANIFEST.csv` matches [`zenodo/MANIFEST.csv`](zenodo/MANIFEST.csv).
- **Version 3**, [10.5281/zenodo.25545201](https://doi.org/10.5281/zenodo.25545201), published
  2026-12-22 by `orc-data.yml` at `ac8fd715`: adds issue 464's bundle,
  `issue464-orc-pkgfn-lpbf.tar` (`results_pkgfn/`, 1476 files): the session's 3 h 10 min arrays,
  the full-budget arrays ((d) on all 48 seeds, (a) on 25, the 23 others read from their logs),
  the follow-ups' reruns, replay and thread checks, probe and sacct records, and the logs of the
  23 resumed (a) runs (16576486) as they were at 11:45 UTC on Dec 20, while those runs were still
  going. The other four bundles are unchanged (same bytes). The record's `MANIFEST.csv` and
  issue 464's tar have the same checksums as a rebuild at `ac8fd715` (checked 2026-12-23).
- **Version 4**, [10.5281/zenodo.25556696](https://doi.org/10.5281/zenodo.25556696), published
  2026-12-23 by `orc-data.yml`
  [run 51275386356](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/51275386356)
  at `1cfce491`: `issue464-orc-pkgfn-lpbf.tar` rebuilt with 1522 files. It adds the 23 resumed (a) runs to the full budget, with their results,
  provenance records, final logs and Slurm output (`results_pkgfn/resume/`), and the 48-seed
  analysis (`tables.md`, `summary.json`). The other four bundles are unchanged (same bytes). The
  lab's redaction gate (byu-vcl's patterns and gitleaks 8.30.1) passed on these exact tars in a
  local run.
- **Version 5** (prepared 2026-12-27 for `orc-data.yml` to publish, at the commit named in PR
  468's description): adds three bundles,
  `pr468-random-search.tar` (`results_random/`, 64 files: random search, whole passes on 48 seeds
  and single steps on 16), `pr468-pkgfn-search-check.tar` (`results_search/`, 16 files: pKGFN's
  full candidate search at the rebuilt states, the two whole runs and the tables), both from PR
  468's check of Dec 25, and `pr468-reuse-eifn.tar` (`results_reuse/`, 531 files: the
  reuse arms on 48 seeds with every steps file, the pilot, the stored arm's rerun on ORC, the
  layout check, the logs, provenance and Slurm records and the tables). The other five bundles
  are unchanged: rebuilt on 2026-12-27, they have version 4's sha256s. The new three are the same
  bytes from a clean worktree and from a working tree, and the lab's redaction gate (byu-vcl's
  patterns and gitleaks 8.30.1) passed on all eight tars in a local run (14,966 files). A scan
  of the new three's 611 files, gzipped ones decompressed, found no ORC username, group, user ID,
  home path or login host, no e-mail or IP addresses and no compute-node names.
