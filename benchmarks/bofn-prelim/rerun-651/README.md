# `bofn-prelim` rerun with optimized acquisition functions (issue 651)

The stored planners in [`../policies.py`](../policies.py) never optimize their acquisition functions: they
score fixed candidate lists. This folder reruns the MS&T benchmark with planners that do
([`policies_opt.py`](policies_opt.py), [`netacq.py`](netacq.py)), and changes nothing else: truth functions,
network, GPs, costs, starting data, seeds, the $100k budget and the scoring are the stored ones. The old
planners and results are untouched in the parent folder. It also checks the numbers the MRS talk took from
`bofn-prelim`, `bofn-clocked` and the byu-vcl twin ([`mrs-audit/`](mrs-audit/README.md)).

## Short answer

**Does the 3.8× hold?** As a number, yes: about 4×. As evidence that partial evaluation beats screening, no:
the baseline was built to fail, and random search beats it too. With every planner's acquisition function properly
optimized and nothing else changed (20 seeds each at `kappa = 1`, except any-alloy pKGFN (1 seed)):

- **pKGFN barely changes.** It ends at 83.9% of the optimum at $100k, against 83.8% with the stored
  search, and it still reaches the stored screen's $100k level (62.7%) at about $21.25k.
- **The baseline moves, and the ratio moves with it.** Against the stored screen the saving is
  4.7× (90% CI 2.5–6.3). The rerun as specified, with the screen's search optimized too, gives
  5.4× (90% CI 3.5–11.7; resampling seeds jointly, 4.2–7.5). That optimized screen ends lower (57.6% against 62.7%; not significant on 20 seeds, p = 0.25),
  most likely because its GP's 0.25 output-scale floor sends an exactly maximized EI into the corners of the box.
  With that one line removed (shown separately, below), the screen ends at 63.2% (p = 0.08 against the
  floored version), and pKGFN's saving is **4.1× (90% CI 2.4–6.1; resampling seeds jointly, 2.7–5.9)**.
- **Against random search it is 2.5×** (1.5–4.4). Random search needs no acquisition
  function, and it beats the stored screen with 1.3× less spend.
- **pKGFN is not the best planner at $100k.** BOFN with powder reuse ends at 89.1% and full-pipeline BOFN
  at 87.7%, against pKGFN's 83.9%. pKGFN's lead is early: 64.0% at $25k, against 58.8% and 55.0%.
- **At `kappa = 1` the screen is capped by construction.** Its own shortlist can't get above 63.5% of the
  optimum, however well it is searched; counting the starting designs every method shares, it can't score above
  66.3% on average. Every planner that can leave the shortlist eventually beats it.

The best single estimate is about **4.1×, with a 90% interval of 2.4–6.1×** (pKGFN against
the best-run screen; 2.7–5.9× resampling seeds jointly). That interval includes 3.8×. It
holds only for this deliberately broken screen.

**At `kappa = 0`, where the screen's physics is right** (a spot check; the full set didn't fit): on seeds 0–7, pKGFN with the optimized search ends at 54.0% of the optimum at $100k, against 86.3% for the stored screen, 65.5% for the optimized screen and 83.1% for the screen without the GP floor. The stored pKGFN had 51.6% on the same seeds. Full-pipeline BOFN with the optimized search ends at 89.4% on seeds 0–11, against 85.1% for the stored screen (8 ahead, 4 behind; the stored BOFN had 79.2%), and the screen's own ceiling there is 87.3%. Random search, never run at `kappa = 0` before, ends at 37.0% over 20 seeds. So when the screen is right, pKGFN still falls behind it with the optimized search (behind the stored screen on 7 of 8 seeds, −32.3 points on average, Wilcoxon p = 0.04), while full-pipeline BOFN is level with it (+4.3 points, ahead on 8 of 12 seeds, Wilcoxon p = 0.38). The optimized screens do worse than the stored one here (63.9% with the GP floor and 75.7% without it, against 85.1% on the same seeds), so the stored screen is the baseline to beat. There is still no equivalence test: "tie" means no significant difference.

**What to say if asked:** "That was a synthetic benchmark in which the CALPHAD screen was built to miss the
crack criterion, which caps screening at about two-thirds of the optimum. With the acquisition functions properly
optimized, partial evaluation still reached the screen's best with about 4× less spend (90% interval
roughly 2.4–6×). But even random search beats that screen, so against random the saving is about
2.5×. When the screen's physics is right, screening is hard to beat: partial evaluation still fell behind it in a spot check with the optimized search, full-pipeline network BO roughly tied it, and random search was far behind."

## Claims, old and new

| Claim (talk) | Source | Old number | New number | Verdict |
|---|---|---|---|---|
| pKGFN matches tiered screening with **3.8× less spend** (MS&T slide 66, MRS) | `bofn-prelim`, `kappa = 1`, 20 seeds | 3.8× (90% CI 2.0–5.7, as published); pKGFN 84%, screen 63% at $100k | Search-only rerun: 5.4× (90% CI 3.5–11.7). Screen without the GP floor: 4.1× (90% CI 2.4–6.1). Against the stored screen: 4.7× (90% CI 2.5–6.3). pKGFN 84% at $100k | **Holds as a number** (about 4.1–5.4×, depending on the screen; wide intervals). **Misleading as stated:** the screen is capped at about 66% by construction, and random search beats it |
| (same slide's logic) BOFN + powder reuse also about 3.8× | `bofn-prelim`, `kappa = 1` | 3.8× (90% CI 2.2–5.9) | 4.0× (90% CI 2.3–7.8); against the screen without the floor 3.3× (90% CI 2.0–4.5) | **Holds**, with the same caveat |
| Random search beats tiered screening at `kappa = 1` (issue's count: $76k against $99.5k, 1.3×) | stored runs | 1.3× (90% CI 1.0–3.4); random 68% vs screen 63% at $100k | Random is unchanged (no acquisition). Against the optimized screen 2.6× (90% CI 1.1–11.7); against the screen without the floor 1.1× (90% CI 1.0–3.2) | **Holds** (verified: $76.0k against $99.5k) |
| Saving against random (not on the slides; asked for here) | `bofn-prelim`, `kappa = 1` | pKGFN 2.5× (90% CI 1.1–5.1) | pKGFN 2.5× (90% CI 1.5–4.4) | **About 2.5×**, the fairer headline |
| "The two tie when the screen is right" (MRS) | `bofn-prelim`, `kappa = 0`, 12 seeds (8 for BOFN + reuse) | pKGFN 57% vs screen 85% at $100k (behind on 10 of 12, p = 0.003); BOFN + reuse 86.5% vs 86.3% on 8 seeds | Spot check: pKGFN 54% on seeds 0–7, against 86% for the stored screen and 83% for the screen without the floor (stored pKGFN 52%); full-pipeline BOFN 89% on seeds 0–11, against 85% (stored BOFN 79%); random 37% (20 seeds, never run before) | **Wrong for pKGFN** (still behind with the optimized search; 8 seeds). **Holds for full-pipeline BOFN** with the optimized search (level with the stored screen; no equivalence test). Not yet known at 20 seeds |
| About **2.5× sooner**, while spending more, with a clock, noise and failed builds (backup: 2.5–2.9× sooner for 2.2–2.5× the money) | `bofn-clocked` E1, PR 297, 10 seeds | 2.48× sooner, 2.21× the money (`kappa = 0`, T1); 2.53×, 2.21× (T2); 2.94×, 2.47× (`kappa = 1`, T1). All reproduce exactly | Not rerun. A perfect search could move the days ratio only within about 2.4–3.5× | **Holds as a model result, but it measures the lab, not network BO:** at `kappa = 0` tiered screening on the same lab is as fast or faster. Rerun with the new search: **not yet known** |
| Network BO reached the harder aluminum target most often in a simulated year | byu-vcl round 3, PRs 393 and 394, 12 seeds | BOFN 11 of 12, pKGFN 10 of 12, BOFN per dollar 7 of 12, every other arm ≤ 2 | Not rerun (per the issue) | **In doubt against plain BO**, whose only arm carried about 160 stale pending designs (byu-vcl issue 591). Holds against the rule-based and random arms. **Not yet known** |
| Plain screening wins on copper | byu-vcl round 3 | funnel 0.69 vs pKGFN 0.61, BOFN 0.58 | Not rerun | **In doubt**: every BO arm it beat ran the weak search; with 3× the money BOFN and pKGFN draw level (4 seeds). **Not yet known** |
| Aluminum gain 1.8× | byu-vcl round 3b, PR 400 | 1.84× (Kaplan–Meier medians, day 183 vs 337; 95% CI 1.2–∞) | Not rerun. Same planner in both labs: 0.95× (BOFN), 1.05× (pKGFN), 4 seeds | **Fragile, and not the lab's gain**: it compares two planners across two labs. **Not yet known** |

Ratios are the stored definition: the spend at which the baseline's mean curve first reaches its own $100k mean
level, over the spend at which the method's mean curve does. 90% intervals: 2,000 bootstrap resamples,
unpaired as in the stored analysis (paired intervals are in the short answer and [`RESULTS-k1.md`](RESULTS-k1.md)).

## Best alloy against spend, old and new

![Best alloy against spend at kappa = 1: pKGFN and tiered screening, old and new, with random search](rerun651_best_vs_spend_k1_headline.png)

Mean best alloy demonstrated, as a percentage of the optimum, against new spend at `kappa = 1`. Solid lines are
the optimized search (±1 standard error, 20 seeds), and dashed lines the stored list search on the same seeds.
Random search (aqua) is the same in both. The yellow line is tiered screening with the optimized search and
the GP's output-scale floor removed. The dotted line is the most tiered screening can score (66.3% on average:
the better of its own shortlist's best and the shared starting designs).

![All eight methods at kappa = 1, old and new, random in every panel](rerun651_best_vs_spend_k1_all.png)

![Standard BO and tiered screening with and without the GP's output-scale floor](rerun651_nofloor_k1.png)

![kappa = 0 spot check, seeds 0–7](rerun651_best_vs_spend_k0_spotcheck.png)

The `kappa = 0` spot check, on the seeds where new pKGFN finished (0–7): every curve uses only those
seeds. On them full-pipeline BOFN does better than over all 12 of its seeds (92% against 89% at $100k).
Tables: [`RESULTS-k0-spotcheck.md`](RESULTS-k0-spotcheck.md).

## Is tiered screening a fair baseline at `kappa = 1`?

No. At `kappa = 1` the benchmark is built so that the screen is wrong, and it caps the method below where every
other planner ends up. The stored README says so ("the one place the benchmark is designed to make tiered
screening wrong"). This rerun puts a number on it:

- **Tiered screening can't score above about 66% of the optimum at `kappa = 1`, whatever its search.**
  Rebuilding each seed's 256-composition screen and maximizing the *true* objective over atomizer setting, power
  and speed for the four shortlisted alloys gives 63.5% on average (57.0–68.5% by seed;
  [`check/tiered_ceiling.py`](check/tiered_ceiling.py), output in
  [`check/tiered_ceiling.txt`](check/tiered_ceiling.txt)). The score also counts the five starting designs every
  method shares, and on 7 of 20 seeds the best of those already beats the shortlist (seed 11: 83.9% against
  62.7%). Counting them, the most the screen can score averages **66.3%** (57.0–83.9% by seed;
  [`check/tiered_cap.py`](check/tiered_cap.py)). The stored runs end at 62.7%, 3.6 points below that cap, and the
  optimized screen without the GP floor at 63.2%. At `kappa = 0` the cap is the shortlist's 87.3%, since no
  starting design beats it there; at `kappa = 0.5` the shortlist ceiling is 82.1%.
- **So "spend to reach tiered screening's $100k level" is the spend needed to get within a few points of that
  cap.** Any planner that can leave the shortlist gets there eventually, including random designs: random search
  ends at 68.4% and reaches screening's level at $76.0k (below).
- The screen is a fair stand-in for practice when its physics is right (`kappa = 0`, where its 85% at $100k is
  within a few points of the best stored methods; in this session's spot check, full-pipeline BOFN with the optimized search is level with it, and random search is far below it) and a deliberately broken one at `kappa = 1`. A ratio against it at `kappa = 1` shows what happens when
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
- **With the optimized search** (20 seeds), random is unchanged, the screen ends lower (57.6%), and random's saving against it grows to 2.6× (90% CI 1.1–11.7). Against the screen without the GP floor (63.2%) it is 1.1× (90% CI 1.0–3.2): random still gets there first, but only just.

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
printing, and 10 rather than 70 for CALPHAD. Even so, a pKGFN run takes 55–70 minutes of wall time here with four runs sharing two cores (roughly 25–40
CPU-minutes), against about 3 minutes for the stored one. The brute-force checks below measure what the smaller restart counts cost. The inner maximization is one-shot (joint with the outer variables) rather than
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

| Seed, step | Spent | Stored search picks | New search picks | Chosen KG per $1k, stored → new | Per stage, new best / stored best (C, A, L, T) | Brute-force grid / new | Nested inner / one-shot |
|---|---|---|---|---|---|---|---|
| 0, 5 | $7.7k | L | L | 0.0079 → 0.0085 (1.08×) | 2.84, 277, 1.08, 1.00 | 0.994 (441 points) | 1.006 |
| 0, 15 | $23.3k | L | C | 0.0030 → 0.0251 (8.44×) | 259, 28.82, 1.18, 1.00 | 0.877 (256 points) | 1.001 |
| 0, 30 | $53.7k | L | L | 0.0028 → 0.0030 (1.07×) | 68.22, 1.54, 1.07, 2.25 | 0.975 (441 points) | 1.003 |
| 1, 5 | $9.0k | T | L | 0.0024 → 0.0025 (1.06×) | 0.73, 1.24, 1.05, 1.00 | 1.124 (441 points) | 1.509 |
| 1, 15 | $21.5k | L | C | 0.0035 → 0.0080 (2.28×) | 158, 4.6e+07, 1.34, 1.48 | 0.861 (256 points) | 1.000 |
| 1, 30 | $56.7k | L | C | 0.0044 → 0.0524 (11.86×) | 3.41, 13.15, 1.00, 802 | 0.878 (256 points) | 1.000 |
| 2, 5 | $9.0k | L | L | 0.0048 → 0.0052 (1.09×) | 8.88, 2.08, 1.09, 1.00 | — | — |
| 2, 15 | $28.4k | L | T | 0.0016 → 0.0228 (14.38×) | 68.25, 3.68, 4.90, 1.26 | — | — |
| 2, 30 | $61.3k | L | C | 0.0037 → 0.0042 (1.16×) | 17.21, 1.20, 0.77, 116 | — | — |
| 3, 5 | $7.7k | C | T | 0.0007 → 0.0331 (46.24×) | 9.77, 7.0e+07, 2.18, 0.99 | — | — |
| 3, 15 | $23.6k | L | C | 0.0011 → 0.0033 (2.87×) | 374, 226, 2.38, 1.58 | — | — |
| 3, 30 | $54.2k | T | T | 0.0021 → 0.0022 (1.00×) | 4.82, 1.89, 10.23, 1.00 | — | — |
| 4, 5 | $7.7k | L | L | 0.0075 → 0.0121 (1.62×) | 0.60, 3.04, 1.62, 1.00 | — | — |
| 4, 15 | $30.2k | L | T | 0.0011 → 0.0051 (4.76×) | 0.30, 1.18, 2.55, 1.17 | — | — |
| 4, 30 | $56.2k | L | C | 0.0029 → 0.0247 (8.45×) | 1.27, 1.85, 1.21, 0.98 | — | — |

15 states. The new pick's KG per dollar is at least the stored pick's on 15 of 15 (median 2.28×, range 1.00–46.2×). The two searches pick a different stage on 10 of 15. Per stage, the new search's best option beats the stored search's best on 49 of 60 comparisons and falls behind on 6 (lowest 0.30×). Brute force on 6 states: the grid beats the new pick on 1 (by up to 12%); the nested inner search agrees with the one-shot inner solution within 1% on 5 and finds more on 1 (up to 51% more).

So the new search's purchase is at least as good on every state (better on 14 of 15, tied on one), but it is not
exact. On one state the grid beats it by 12% and the nested inner search finds 51% more KG. On 6 of 60 stage
comparisons its best option scores below the stored search's (by 0.5–70%), 5 of them on stages it didn't pick.
Fewer restarts per item than the reference code (above) are the likely cause.

**2. The continuous inner maximization matters.** In the new pKGFN runs, each step also records each
stage's best KG with the inner max restricted to the discrete warm-start set, which is what a discrete inner set
(as in the stored code and the reference code) gives:

| Planner | stage | steps | discrete inner set gives < 1% of the continuous KG | median continuous / discrete, other steps |
|---|---|---|---|---|
| pKGFN (picks the stage) | A | 1153 | 75% | 4.43× |
| pKGFN (picks the stage) | C | 1490 | 85% | 8.92× |
| pKGFN (picks the stage) | L | 1132 | 34% | 3.68× |
| pKGFN (picks the stage) | T | 1275 | 85% | 10.14× |
| pKGFN, any alloy | A | 71 | 92% | 3.75× |
| pKGFN, any alloy | A+L | 61 | 28% | 4.16× |
| pKGFN, any alloy | A+L_any | 61 | 33% | 4.00× |
| pKGFN, any alloy | A_any | 71 | 92% | 8.11× |
| pKGFN, any alloy | C | 83 | 84% | 3.90× |
| pKGFN, any alloy | L | 61 | 48% | 4.24× |
| pKGFN, any alloy | T | 81 | 86% | 23.62× |

**3. KG fallback.** The stored pKGFN fell back to EI per dollar on 4 of 492 purchases (replays of 10 seeds); the new pKGFN on 0 of 1491 (20 seeds), and any-alloy pKGFN on 0 of 83 (1 seed).

**4. Every EI-type decision in the new runs.** At each step the new runs also score the stored planner's
candidate list on the same model and the same draws, so every decision gives a new-against-old ratio:

| Planner | decisions | median new / old-list | 10th–90th percentile | share where new > old-list by >1% |
|---|---|---|---|---|
| BOFN, full pipeline | 441 | 1.62× | 1.19–3.74× | 100% |
| BOFN + powder reuse | 559 | 1.77× | 1.22–3.96× | 100% |
| Standard BO | 460 | 1.39× | 1.03–2.53× | 93% |
| Tiered screening | 529 | 1.37× | 1.03–85.56× | 95% |
| Tiered, no powder reuse | 460 | 1.45× | 1.02–38.75× | 95% |

**5. Brute force for the EI-type planners.** On the new runs' saved states ([`check/check_gp_ei.py`](check/check_gp_ei.py)),
log-EI maximized by brute force: a million random designs for standard BO; for tiered screening, dense grids
over every reprint (101 × 101) and new-lot option (41³ plus 200,000 random points), all polished with L-BFGS-B.

| Planner | states | brute force beats the run's search (log-EI) | largest gap | run's pick has ≥ 2 settings at a bound | brute-force argmax has ≥ 2 at a bound | GP output scale at the 0.25 floor |
|---|---|---|---|---|---|---|
| Standard BO | 20 | 1 | +0.1485 | 20 | 20 | 16 |
| Tiered screening | 23 | 3 | +0.9114 | 13 | 13 | 22 |
| Tiered screening, GP without the 0.25 scale floor | 23 | 5 | +1.0802 | 6 | 5 | 0 |

On 57 of 66 states the brute force finds nothing better than the run's own pick (within 0.1%); on 9 it finds more, up to 2.9× the EI. The brute-force maximizers sit on the bounds as often as the runs' picks do (two or more settings at a bound: standard BO 20 of 20 states, against 20; tiered screening 13 of 23 states, against 13; tiered screening without the floor 5 of 23 states, against 6), so the corner-seeking comes from the GP, not from the search. For network EI (BOFN), on the
stored planner's states ([`check/check_search.py`](check/check_search.py), 1,000,000 random designs on the same
draws):

| Seed, step | Spent | EI, stored list pick | EI, new pick | EI, best of 1,000,000 random designs | new / stored | new / random best | true objective, stored pick → new pick |
|---|---|---|---|---|---|---|---|
| 0, 5 | $16.8k | 0.0417 | 0.0575 | 0.0465 | 1.38× | 1.24× | 0.195 → 0.187 |
| 0, 15 | $58.9k | 0.00445 | 0.0123 | 0.00454 | 2.76× | 2.71× | 0.226 → 0.376 |
| 1, 5 | $16.8k | 0.0765 | 0.0861 | 0.0819 | 1.12× | 1.05× | -0.062 → -0.046 |
| 1, 15 | $58.9k | 0.0284 | 0.033 | 0.00986 | 1.16× | 3.35× | 0.632 → 0.592 |

## Other problems found in the loop

These are reported here and were not fixed in the main rerun, which keeps everything but the search. Where an
effect can be shown separately, it is.

1. **No pending designs here.** `bofn-prelim` buys one experiment at a time and waits for its result, so the
   stale-pending-design flaw of byu-vcl issue 591 can't occur. Only the weak search applies.
2. **The GP's output-scale floor makes an optimized EI seek the corners of the box.** `TinyGP` standardizes each
   output by `max(std(y), 0.25)` and fixes the kernel's output scale at 1 (`bofn_alloy.py`, line 122). The
   objective's spread across evaluated designs has a median of 0.16 at the saved checkpoints (0.075–0.34), so
   far from the data the GP's prior standard deviation is typically about 1.6 times, and up to 3.3 times, the
   spread it has seen. Maximizing EI exactly then sends standard BO and tiered screening to extreme settings. In the new runs,
   61% of tiered screening's chosen process settings sit on a bound (346 of 529 picks have at least two of the three there), and 36% of standard BO's coordinates do; with the floor removed, 45% and 27%. The network planners, whose objective GP is not a single floored GP, put 33% there. The stored candidate lists (scrambled Sobol points) contained almost no boundary points, which
   hid this. BoTorch's own `Standardize` uses the observed spread with no floor. The main rerun keeps the floor,
   because the issue asks to keep the GPs. The `*_nofloor` runs change only that line, for the single-GP planners,
   to show the effect on its own: without the floor, tiered screening ends at 63.2% instead of 57.6% (+5.6 points; ahead on 7 of 20 seeds, behind on 5; Wilcoxon p = 0.084), back to the stored search's 62.7%, and standard BO at 79.7% instead of 73.2% (+6.5 points; 9 ahead, 6 behind; p = 0.28; stored search 83.8%). The network planners' node GPs carry the same floor. It binds
   for the three CALPHAD outputs (spread about 0.18–0.20 at step 10 of the saved runs) but not for powder quality, density or strength, and those
   planners weren't rerun without it.
3. **Independent Monte Carlo draws per candidate in the stored network-EI search.** `policies.eps_for` draws
   fresh base samples for every candidate row, so with 64 samples each, the stored argmax over about 1,000
   candidates partly picks lucky draws. The new search scores all candidates of a step on the same draws
   (common random numbers), which is part of the search change.
4. **The pKGFN reference code doesn't optimize the inner maximization either.** It maximizes over a discrete set
   of 21 designs (10 Thompson-sample maximizers, 10 local points, the best design). The new search optimizes it
   continuously, jointly with the candidate (one-shot KG), as the issue asks. On the same candidates, the discrete
   inner set gives less than 1% of the continuous KG on 85% (CALPHAD), 75% (atomize), 34% (print), 85% (tensile test) of the new pKGFN's steps.
5. **The KG fallback isn't in the published method.** When every option's KG is numerically zero, the stored
   pKGFN buys the best EI-per-dollar experiment instead. It fired on 4 of 492 stored purchases (replays of seeds
   0–9) and on 0 of 1491 purchases (20 seeds) in the new runs. It can't matter much either way.
6. **Tiered screening's stage 1 ranks alloys by a proxy that under-weights the mineral penalty.** The screen keeps
   the four best by `s − 0.3·burden`; the objective is `(0.25 + 0.75·s)·rho − 0.3·burden`, which penalizes burden
   at least 1.33 times as hard relative to strength. Its stage 2 ranks reprints ($2,700) and new lots ($4,200) by
   plain EI, not EI per dollar. Both are part of the method as specified and stay; neither changes the ceiling
   above much, because the shortlist's problem at `kappa = 1` is the crack criterion, not the penalty weight.
7. **The stored intervals ignore pairing.** Every arm runs the same 20 seeds with the same starting data, but
   `analyze.speedup` resamples the arms independently. Resampling seeds jointly changes little here (stored
   pKGFN against tiered: 2.25–5.61× paired, 2.14–5.66× unpaired). Both are reported in the short answer and in
   [`RESULTS-k1.md`](RESULTS-k1.md).
8. **The ratio moves with the target.** Stored pKGFN against tiered is 2.4× at a 55% target, 4.0× at 60%, and
   undefined at 65%, which tiered screening's mean never reaches. With the optimized search, pKGFN against the
   screen without the GP floor is 2.6×, 3.4× and again undefined.
9. **The score counts only tensile-tested builds, and pKGFN's favorite build is often untested.** pKGFN values a
   tensile test by how much it changes the model's recommendation, not by whether it demonstrates a design, so
   nothing in the method makes it test the build its model likes best. At $100k the model's best printed build, tested or not, scores 88.0% of the optimum with the optimized search, against 83.9% for the best tested design; it beats every tested design by more than 5 points on 8 of 20 seeds (stored search: 85.9% against 83.8%, 4 seeds). The optimized pKGFN doesn't test less: it buys 9.6 tensile tests per run against 6.9, and keeps testing to the end of the budget. It also runs 24 CALPHAD simulations against 2, and its untested builds are simply better. The rerun keeps the stored
   score (best tested design), as the issue asks. A final step that tests the recommended build would close most
   of that gap.

## The MRS numbers

The full audit, with code locations, recomputed numbers and what each rerun would need, is in
[`mrs-audit/README.md`](mrs-audit/README.md). Its three scripts recompute every number from the committed runs.

- **`bofn-prelim` (3.8×; "tie when the screen is right"):** the rerun above for `kappa = 1`. The "tie" rests on
  the stored `kappa = 0` runs. There, pKGFN, the method behind the 3.8×, ends at 57% against screening's 85%
  (behind on 10 of 12 seeds, p = 0.003). BOFN + reuse ties on 8 seeds (86.5% against 86.3%) but trails by 8.9
  points (95% CI −23.9 to +4.8) on bofn-paper's 16 seeds; any-alloy pKGFN is ahead on 8 seeds (90.9% against
  86.3%, 6 ahead and 2 behind). No "tie" was ever tested for equivalence, and random wasn't run at `kappa = 0`.
  This session's `kappa = 0` spot check, with the optimized search: pKGFN 54.0% at $100k on seeds 0–7, against 86.3% for the stored screen and 83.1% for the screen without the GP floor (pKGFN ahead on 1 of 8 seeds against the stored screen); full-pipeline BOFN 89.4% on seeds 0–11, against 85.1% for the stored screen (8 ahead, 4 behind); random search 37.0% over 20 seeds. **Still wrong for pKGFN, even with the optimized search (8 seeds, p = 0.04); for full-pipeline BOFN, the optimized search turns a small deficit into a tie.** Screening is hard to beat when its physics is right, and random search is far behind it there.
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
  reached aluminum T2 in 11 of 12 simulated years, pKGFN in 10 and BOFN per dollar in 7, against at most 2 for every
  other arm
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

**Finished in this session** (seeds of the optimized search):

- `kappa = 1`: pKGFN (picks the stage) 20; pKGFN, any alloy 1 (0); BOFN + powder reuse 20; BOFN, full pipeline 20; Standard BO 20; Tiered screening 20; Tiered, no powder reuse 20; Random 20; Tiered screening, GP without the 0.25 scale floor 20; Standard BO, GP without the 0.25 scale floor 20; Tiered, no reuse, GP without the 0.25 scale floor 3 (0–2).
- `kappa = 0`: pKGFN (picks the stage) 8 (0–7); BOFN + powder reuse 4 (0–3); BOFN, full pipeline 12 (0–11); Standard BO 4 (0–3); Tiered screening 12 (0–11); Tiered, no powder reuse 4 (0–3); Random 20; Tiered screening, GP without the 0.25 scale floor 12 (0–11); Standard BO, GP without the 0.25 scale floor 4 (0–3).
- `kappa = 0.5`: nothing.

**Not done:**

- any-alloy pKGFN at `kappa = 1`: 19 of 20 seeds left. One run takes about 80 minutes on one thread of this runner, so the full set would have taken the rest of the session on its own;
- `kappa = 0` and 0.5: everything not listed above. The issue asked for 20 seeds of every method at both;
- the `bofn-clocked` rerun (below);
- the twin, which the issue said not to rerun.

Every runner skips cells whose result file exists, so the commands below resume where this session stopped.
Wall time per run, with one run per thread on this runner (2 physical cores, 4 threads): pKGFN 55–70 minutes,
any-alloy pKGFN about 80, BOFN + reuse about 4, full-pipeline BOFN about 2, tiered screening and standard BO
about 1, random 20 seconds.

```bash
cd benchmarks/bofn-prelim/rerun-651
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BOFN_NO_REC=1
# 1. any-alloy pKGFN at kappa = 1, the seeds not finished here
python run_opt.py --kappas 1.0 --seeds 0-19 --kinds pkgfn_free --workers 4
# 2. kappa = 0 and 0.5, all eight methods, 20 seeds each (the issue's request; only the kappa = 0 spot check ran here)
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

`BOFN_NO_REC=1` skips the paper-protocol recommender (`rec`), which is slow and isn't the scored metric; the
model's best printed build (`rec_printed`) is still recorded. Runs are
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
