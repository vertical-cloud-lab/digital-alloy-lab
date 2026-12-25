# `bofn-prelim` rerun with optimized acquisition functions (issue 651)

The stored planners in [`../policies.py`](../policies.py) never optimize their acquisition functions: they
score fixed candidate lists. This folder reruns the MS&T benchmark with planners that do
([`policies_opt.py`](policies_opt.py), [`netacq.py`](netacq.py)), and changes nothing else: truth functions,
network, GPs, costs, starting data, seeds, the $100k budget and the scoring are the stored ones. The old
planners and results are untouched in the parent folder. It also checks the numbers the MRS talk took from
`bofn-prelim`, `bofn-clocked` and the byu-vcl twin ([`mrs-audit/`](mrs-audit/README.md)).

## Short answer (interim: 13 of 20 pKGFN seeds; final numbers replace these when the runs finish)

**Does the 3.8× hold?** pKGFN's side of it does; the baseline's doesn't. With its acquisition properly optimized,
pKGFN still reaches the stored tiered screen's $100k level (about 62.5% of the optimum) after about $28k, as before
($26.5k). What moves the ratio is the baseline:

- with tiered screening's search optimized too, but its GP left as stored, the screen gets *worse* (its GP's 0.25
  output-scale floor sends an exactly maximized EI into the corners of the box), and the ratio grows to about 5×;
- with that floor removed, the screen gets better, and the ratio falls to about 2.4× (5 seeds so far);
- against random search, which needs no acquisition function, it is about 2.4×.

At `kappa = 1` the screen is also capped by construction: its own shortlist can't get above 63.5% of the optimum.

**What to say if asked:** "That was a synthetic benchmark built so that the CALPHAD screen misses an effect,
which caps screening at about 63% of the optimum. Partial evaluation got there with less than half the money,
about 2–4× less depending on how well the screen's own search is run, and random search also beats that screen.
When the screen's physics is right, screening did as well or better."

## Claims, old and new

⟨CLAIMS TABLE⟩

## Best alloy against spend, old and new

⟨FIGURES⟩

## Is tiered screening a fair baseline at `kappa = 1`?

No. At `kappa = 1` the benchmark is built so that the screen is wrong, and it caps the method below where every
other planner ends up. The stored README says so ("the one place the benchmark is designed to make tiered
screening wrong"). This rerun puts a number on it:

- **Tiered screening can't get above 63.5% of the optimum at `kappa = 1`, whatever its search.** Rebuilding
  each seed's 256-composition screen and maximizing the *true* objective over atomizer setting, power and speed
  for the four shortlisted alloys gives a ceiling of 63.5% on average (57.0–68.5% by seed;
  [`check/tiered_ceiling.py`](check/tiered_ceiling.py), output in
  [`check/tiered_ceiling.txt`](check/tiered_ceiling.txt)). The stored runs end at 62.7%, already at that ceiling.
  The same ceiling is 82.1% at `kappa = 0.5` and 87.3% at `kappa = 0`.
- **So "spend to reach tiered screening's $100k level" means "spend to reach the screen's ceiling".** Any
  planner that can leave the shortlist gets there eventually, including random designs: random search ends at
  68.4% and reaches screening's level at $76.0k (below).
- The screen is a fair stand-in for practice when its physics is right (`kappa = 0`, where its 85% at $100k is
  within a few points of the best stored methods) and a deliberately broken one at `kappa = 1`. A ratio against it at `kappa = 1` shows what happens when
  a screen misses an effect. It is not an estimate of how much faster network BO is than screening in general.

## Part 2: random search, always shown

Checked on the stored `kappa = 1` runs (20 seeds, [`analysis.py`](analysis.py)):

- Random search ends at **68.4%** of the optimum at $100k, against **62.7%** for tiered screening. It is ahead on
  10 seeds, tied on 6 and behind on 4 (+5.7 points, Wilcoxon p = 0.041).
- Random's mean first reaches screening's $100k level (62.7%) at **$76.0k**; screening's own mean gets there at
  **$99.5k**. That is **1.31×** less spend (90% bootstrap CI 1.02–3.37, unpaired as in the stored analysis;
  1.05–3.37 resampling seeds jointly). The issue's count is right.
- Against random rather than screening, stored pKGFN's saving is **2.54×** (1.12–5.08), not 3.8×: it reaches
  random's $100k level (68.4%) at $36.5k, against $92.75k.

Random appears in every table and figure here, and every method's saving is also given against random. Random
search has no acquisition function, so its runs are the stored code's and identical to the stored runs (same
purchases, spend and score; checked seed by seed).

## What changed: the search

Each planner keeps its stored acquisition function. Only the search for its maximizer changes. Every search uses
multi-start L-BFGS-B (SciPy, through exact PyTorch gradients) over the continuous settings, with existing lots,
builds and simulated alloys enumerated, and common random numbers so that all candidates in a step are scored on
the same Monte Carlo draws.

| Planner | Stored search (`policies.py`) | Optimized search (`policies_opt.py`) |
|---|---|---|
| pKGFN | 512 Sobol designs plus local perturbations, ranked by EI; KG computed for at most 16 options per stage; inner max over a fixed anchored design set | One-shot KG (Balandat et al. 2020) for every stage: the candidate's settings and one inner maximizer per fantasy are optimized jointly. CALPHAD: any composition, 10 restarts from 400 raw points. Atomize: every simulated alloy, 2 restarts each (16 raw). Print: every existing lot, 3 restarts each (32 raw). Test: every untested build. The current value (posterior-mean maximum) is optimized with 20 restarts from 1,024 raw points, as in the reference code |
| pKGFN, any alloy | As pKGFN, 10 options per stage, 32 base samples | As pKGFN, plus atomize-any-alloy (10 restarts, 500 raw) and the atomize-and-print lookahead (per simulated alloy, and any alloy with 10 restarts from 700 raw); 32 base samples as stored |
| BOFN + powder reuse | 1,024 Sobol + local designs; 64 Sobol settings per lot | New design: 70 restarts from 700 raw (10·d and 100·d, as in the BOFN reference code); every lot's reprint settings: 20 restarts from 200 raw |
| BOFN, full pipeline | 1,024 Sobol + local designs, then 32 perturbations around each of the best 8 | 70 restarts from 700 raw |
| Standard BO | 2,048 Sobol designs + 64 perturbations around each of the 5 best | log-EI, 70 restarts from 700 raw |
| Tiered screening | 128 Sobol (atomizer, power, speed) per shortlisted alloy; 64 settings per lot | Screen unchanged (256 compositions, top 4). New lot: 30 restarts from 300 raw per alloy; reprint: 20 restarts from 200 raw per lot |
| Tiered, no reuse | 256 Sobol settings per alloy | 30 restarts from 300 raw per alloy |
| Random | none | none (stored code) |

The stored planner's own best candidate is always added as one more starting point for the EI-type planners, so
on the same model the new pick can never score below the old one.

**Departures from the reference code, stated plainly.** The `partial_kgfn` reference optimizes each node with
`optimize_acqf` at 10·d restarts and 100·d raw samples. Here a stage's candidates are many separate items (every
lot, every simulated alloy), so the restarts are per item and smaller: 2 per alloy for atomizing and 3 per lot for
printing, and 10 rather than 70 for CALPHAD. Even so, a pKGFN run takes 25–40 CPU-minutes here, against about 3 for
the stored one. The brute-force checks below measure what the smaller restart counts cost. The inner maximization is one-shot (joint with the outer variables) rather than
nested; the check below compares it with an independent nested L-BFGS-B inner search.

## Proof that the search is better

Five checks. The tables are generated by [`analysis.py`](analysis.py) and repeated in
[`RESULTS-k1.md`](RESULTS-k1.md).

**1. pKGFN on the stored planner's own states.** [`check/replay_old.py`](check/replay_old.py) replays the stored
pKGFN (seeds 0–9; every replay is identical to the stored run) and saves its data at steps 5, 15 and 30. On 15
of those states (seeds 0–4), [`check/check_search.py`](check/check_search.py) holds the model fixed and scores
the stored search's best option per stage and the new search's best option per stage with the same estimator
(common random numbers, 64 base samples, continuous inner maximization). On 6 states it also brute-forces the
stage the new search picks: a grid of 256–441 settings, each scored with the same estimator, and an
independent nested inner maximization per fantasy (the best of 50,000 random designs, then L-BFGS-B from the 10
best).

⟨PKGFN STATE TABLE⟩

So the new search finds better purchases everywhere, but it is not exact: on one state the grid beats it by 12%
and the nested inner search finds 51% more KG, and on a few stages it didn't pick, its best option scores below
the stored search's. Fewer restarts per item than the reference code (above) are the likely cause.

**2. The continuous inner maximization matters most.** In the new pKGFN runs, each step also records each
stage's best KG with the inner max restricted to the discrete warm-start set, which is what a discrete inner set
(as in the stored code and the reference code) gives:

⟨KG INNER TABLE⟩

**3. KG fallback.** ⟨FALLBACK TEXT⟩

**4. Every EI-type decision in the new runs.** At each step the new runs also score the stored planner's
candidate list on the same model and the same draws, so every decision gives a new-against-old ratio:

⟨ACQ GAIN TABLE⟩

**5. Brute force for the EI-type planners.** On the new runs' saved states ([`check/check_gp_ei.py`](check/check_gp_ei.py)),
log-EI maximized by brute force: a million random designs for standard BO; for tiered screening, dense grids
over every reprint (101 × 101) and new-lot option (41³ plus 200,000 random points), all polished with L-BFGS-B.

⟨GP EI TABLE⟩

⟨GP EI BOUNDS TEXT⟩ For network EI (BOFN), on the
stored planner's states ([`check/check_search.py`](check/check_search.py), 1,000,000 random designs on the same
draws):

⟨EIFN TABLE⟩

## Other problems found in the loop

These are reported here and were not fixed in the main rerun, which keeps everything but the search. Where an
effect can be shown separately, it is.

1. **No pending designs here.** `bofn-prelim` buys one experiment at a time and waits for its result, so the
   stale-pending-design flaw of byu-vcl issue 591 can't occur. Only the weak search applies.
2. **The GP's output-scale floor makes an optimized EI seek the corners of the box.** `TinyGP` standardizes each
   output by `max(std(y), 0.25)` and fixes the kernel's output scale at 1 (`bofn_alloy.py`, line 122). The
   objective's spread across evaluated designs is typically 0.16–0.17 (0.08–0.34 at the saved checkpoints), so
   far from the data the GP's prior standard deviation is about 1.5 times, and up to 3 times, the spread it has
   seen. Maximizing EI exactly then sends standard BO and tiered screening to extreme settings. In the new runs,
   ⟨CORNER STATS⟩. The stored candidate lists (scrambled Sobol points) contained almost no boundary points, which
   hid this. BoTorch's own `Standardize` uses the observed spread with no floor. The main rerun keeps the floor,
   because the issue asks to keep the GPs. The `*_nofloor` runs change only that line, for the single-GP planners,
   to show the effect on its own: ⟨NOFLOOR RESULT⟩. The network planners' node GPs carry the same floor. It binds
   for the three CALPHAD outputs (spread 0.16–0.18) but not for powder quality, density or strength, and those
   planners weren't rerun without it.
3. **Independent Monte Carlo draws per candidate in the stored network-EI search.** `policies.eps_for` draws
   fresh base samples for every candidate row, so with 64 samples each, the stored argmax over about 1,000
   candidates partly picks lucky draws. The new search scores all candidates of a step on the same draws
   (common random numbers), which is part of the search change.
4. **The pKGFN reference code doesn't optimize the inner maximization either.** It maximizes over a discrete set
   of 21 designs (10 Thompson-sample maximizers, 10 local points, the best design). The new search optimizes it
   continuously, jointly with the candidate (one-shot KG), as the issue asks. On the same candidates, the discrete
   inner set gives ⟨KG DISC STATS⟩.
5. **The KG fallback isn't in the published method.** When every option's KG is numerically zero, the stored
   pKGFN buys the best EI-per-dollar experiment instead. It fired on 2 of 340 stored purchases (replays of seeds
   0–6) and ⟨NEW FALLBACK⟩ in the new runs. It can't matter much either way.
6. **Tiered screening's stage 1 ranks alloys by a proxy that under-weights the mineral penalty.** The screen keeps
   the four best by `s − 0.3·burden`; the objective is `(0.25 + 0.75·s)·rho − 0.3·burden`, which penalizes burden
   at least 1.33 times as hard relative to strength. Its stage 2 ranks reprints ($2,700) and new lots ($4,200) by
   plain EI, not EI per dollar. Both are part of the method as specified and stay; neither changes the ceiling
   above much, because the shortlist's problem at `kappa = 1` is the crack criterion, not the penalty weight.
7. **The stored intervals ignore pairing.** Every arm runs the same 20 seeds with the same starting data, but
   `analyze.speedup` resamples the arms independently. Resampling seeds jointly changes little here (stored
   pKGFN against tiered: 2.25–5.61× paired, 2.14–5.66× unpaired). Both are reported below.
8. **The ratio moves with the target.** Stored pKGFN against tiered is 2.4× at a 55% target, 4.0× at 60%, and
   undefined at 65%, which tiered screening's mean never reaches.

## The MRS numbers

The full audit, with code locations, recomputed numbers and what each rerun would need, is in
[`mrs-audit/README.md`](mrs-audit/README.md). Its three scripts recompute every number from the committed runs.

- **`bofn-prelim` (3.8×; "tie when the screen is right"):** the rerun above for `kappa = 1`. The "tie" rests on
  the stored `kappa = 0` runs, which this session didn't rerun. There, pKGFN, the method behind the 3.8×, ends at
  57% against screening's 85% (behind on 10 of 12 seeds, p = 0.003). BOFN + reuse ties on 8 seeds, but trails by
  8.9 points (95% CI −23.9 to +4.8) on bofn-paper's 16 seeds, and no "tie" was ever tested for equivalence.
  Random wasn't run at `kappa = 0`. **Wrong for pKGFN; overstated for BOFN.** The data say screening is as good
  or better when its physics is right.
- **`bofn-clocked` (2.5× sooner, 2.5–2.9× sooner for 2.2–2.5× the money):** every published number reproduces from
  the 140 stored E1 runs (`mrs-audit/clocked_check.py`): 2.48× sooner for 2.21× the money (`kappa = 0`, T1), 2.53×
  and 2.21× (`kappa = 0`, T2), 2.94× and 2.47× (`kappa = 1`, T1). It has the same weak search, but no stuck pending
  designs: its policies read the lab's in-flight list at every decision. One small leak remains: a build whose only
  first bar breaks can hold a work-in-progress slot. **A better search can barely move this ratio.** The
  conventional lab's median comes from its first round, which uses no acquisition function, and BOFN is already
  5–9 days above the 31-day floor that the 30-day immersion test sets, so even a perfect search tops out at
  2.9–3.5×. But **it measures the lab, not network BO.** At `kappa = 0`, tiered screening on the same automated lab
  reaches T1 about 4 days sooner than BOFN and T2 about as fast; at `kappa = 1` the lab gives 2.01× and the
  algorithm 1.46× (to T1). The preregistration also
  expected the automated lab to spend *less*; it spent 2.2–2.5× more, and the README doesn't flag that miss.
  **Holds as a model result; misleading if credited to network BO.** Not rerun: it needs a torch port of its numpy
  GP first (no gradients today), and an estimated 8–40 CPU-hours.
- **Twin, round 3 (byu-vcl PRs 393 and 394), "network BO reached the harder aluminum target most often":** BOFN
  reached aluminum T2 in 11 of 12 simulated years and pKGFN in 10, against at most 2 for every other arm
  (`mrs-audit/twin_check.py` reproduces this). That **holds against the rule-based and random arms. It's in doubt
  against plain BO**: the only GP-BO arm has both flaws of byu-vcl issue 591. In a median seed it carried about 160
  stale pending aluminum designs by day 365 against 28 real results, and it was also denied the atomize-yield fix
  the network arms got. The network arms' own searches are weak too (atomizer settings from 64 random tries,
  print settings from 128 perturbations, KG for the top 4 per stage).
- **Twin, "plain screening wins on copper":** funnel 0.69 against pKGFN 0.61, BOFN per dollar 0.60, BOFN 0.58. It's
  **in doubt**: every BO arm it beat ran the weak search, the lead is 0.08–0.11, the "plain" funnel's ranking is a
  physics proxy (in random order it scores 0.44), and with 3× the money BOFN and pKGFN draw level (4 seeds).
- **Twin, round 3b (byu-vcl PR 400), "aluminum gain 1.8×":** the arithmetic is right (Kaplan–Meier medians, day 183
  against 337; 1.84×, 95% CI 1.2–∞). But the conventional median is the 6th of only 6 events among 12 seeds, so
  one fewer success would make it unbounded. And it compares two different planners across two labs. The same
  planner in both labs gives 0.95× (BOFN) and 1.05× (pKGFN), on 4 seeds. **Holds as computed and is fragile;
  wrong if read as the automated lab's gain.**
- **What a twin rerun would need** (not run, per the issue): a fixed GP-BO (the engine's pending list, learning
  from failures, the same atomize-yield fix), an optimized search for GP-BO, BOFN and pKGFN, 12 seeds on round 3's
  engine under round 3b's pin; 24 seeds for the BO arms on copper and the 3×-money arms at 12 seeds; and for the
  1.8×, optimized BOFN and pKGFN in both labs at 12 seeds. Details: [`mrs-audit/README.md`](mrs-audit/README.md),
  §2.6.

## What's left, and how to run it

⟨STATUS OF WHAT FINISHED⟩

Every runner skips cells whose result file exists, so the commands below resume where this session stopped.
Times are for one run alone on one core of this runner (an Intel Xeon with 2 physical cores and 4 threads; one
run per thread is about 1.7 times slower than alone).

```bash
cd benchmarks/bofn-prelim/rerun-651
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BOFN_NO_REC=1
# 1. any-alloy pKGFN at kappa = 1, the seeds not finished here
python run_opt.py --kappas 1.0 --seeds 0-19 --kinds pkgfn_free --workers 4
# 2. kappa = 0 and 0.5, all eight methods, 20 seeds each (the issue's request; none run here)
python run_opt.py --kappas 0.0 0.5 --seeds 0-19 --kinds tiered random eifn_reuse eifn ei tiered_naive --workers 4
python run_opt.py --kappas 0.0 0.5 --seeds 0-19 --kinds pkgfn pkgfn_free --workers 4
# 3. tables and figures
python analysis.py 1.0 0.5 0.0 > RESULTS.md && python plot_opt.py 1.0 0.5 0.0
```

- **`bofn-clocked` rerun:** not started. It needs its numpy GP ported to torch (or finite-difference gradients),
  the search replaced in BOFN, pKGFN, GP-BO, tiered screening and the conventional lab's rounds, and E1 only
  (seeds 0–9, `kappa` 0 and 1), with each change labeled under the preregistration's "Changes after
  registration" ([`mrs-audit/README.md`](mrs-audit/README.md), §1.7). For the MRS claim itself it is unlikely to
  matter (§1.5 there).
- **Twin:** not rerun, per the issue; see "The MRS numbers" above for what a rerun needs.

## Reproducing

```bash
python -m venv /tmp/bofn-venv && /tmp/bofn-venv/bin/pip install -r rerun-651/repro/pip-freeze.txt
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 BOFN_NO_REC=1   # one thread per run
cd benchmarks/bofn-prelim/rerun-651
python run_opt.py --kappas 1.0 --seeds 0-19 --kinds pkgfn eifn_reuse eifn ei tiered tiered_naive random --workers 4
python run_opt.py --kappas 1.0 --seeds 0-19 --kinds pkgfn_free --workers 4
python analysis.py 1.0 > RESULTS-k1.md && python plot_opt.py 1.0
```

`BOFN_NO_REC=1` skips the recommended-design metric (`rec_printed`), which isn't the scored metric. Runs are
deterministic given the seed. Several runners can share one queue: `python run_queue.py --queue queue.txt --log
logs/queue_cells.log` (claims in `ckpt/claims/`).

## Files

| Path | What it is |
|---|---|
| [`policies_opt.py`](policies_opt.py), [`netacq.py`](netacq.py) | The optimized planners and the acquisition machinery (network EI, one-shot KG with Gauss–Hermite fantasies, batched L-BFGS-B) |
| [`run_opt.py`](run_opt.py), [`run_queue.py`](run_queue.py), [`queue.txt`](queue.txt) | Runners |
| `results-opt/k<kappa>/<kind>_s<seed>.json` | One run each: every purchase, spend and score, and every iteration's acquisition values, chosen point, alternatives and timings |
| `ckpt/k<kappa>/<kind>_s<seed>/itNNN.pt` | Data and fitted GP hyperparameters every 5 iterations |
| [`analysis.py`](analysis.py), [`plot_opt.py`](plot_opt.py) | Tables and figures |
| [`repro/`](repro/) | Bit-for-bit reproduction of stored runs with the current library versions |
| [`check/`](check/) | Replays of the stored planners with saved mid-campaign states, the search-quality checks, and the tiered-screening ceiling |
| [`mrs-audit/`](mrs-audit/README.md) | The MRS claims audit |
