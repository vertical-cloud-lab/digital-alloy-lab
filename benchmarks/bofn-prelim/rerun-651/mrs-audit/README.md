# Audit of the MRS talk's simulated claims (issue 651)

| Claim (issue 651's wording) | Where it comes from (code + runs) | Search used | Pending-design bug applies? | Other problems found | Verdict | What a rerun needs |
|---|---|---|---|---|---|---|
| **1.** "About 2.5× sooner, while spending more, once a clock, noise and failed builds are added" (backup slide: 2.5–2.9× sooner for 2.2–2.5× the money) | `benchmarks/bofn-clocked`, experiment E1, [PR 297](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/297) (results commit `6e618ccc`). 140 campaigns: 10 seeds × 7 arms × `kappa` 0 and 1. Headline: BOFN on the automated lab against the conventional lab buying outside powder lots, ratio of median days (and dollars) to T1/T2. | Its own numpy port, not bofn-prelim's code, with the same kind of search. BOFN: 96 Sobol + 32 local laser settings for each of the 4 oldest ready lots, powders from 512 Sobol + 128 local designs. pKGFN computes KG only for 4 powders and 6 settings that EI picked first. The conventional lab's later rounds pick by EI from shortlist × 128 Sobol. | **No.** Policies read the lab's state at each decision, and failed lots and builds leave `lab.inflight`. One small leak: a build whose only first bar breaks can hold a work-in-progress slot forever. | It compares labs, not algorithms. At `kappa = 0`, tiered screening on the same automated lab beats BOFN (algorithm factor 0.90×). The conventional median comes from its first round, which uses no acquisition function, and BOFN sits 5–9 days above the 31-day floor, so the modeled durations pin the days ratio to about 2.4–3.5×. The money ratio comes from the work-in-progress rule and marginal-only costs. The preregistration expected the automated lab to spend *less*, and that failure isn't flagged as one. | **Holds** as a model result. It reproduces exactly, and the search can barely move it. **Misleading** if it is credited to network BO. | Not needed for this claim. To redo it anyway: replace the search in BOFN, pKGFN, GP-BO, tiered and the conventional rounds (§1.7), keep everything else, run E1 only (seeds 0–9, `kappa` 0 and 1), and label the change. About 48 CPU-minutes now; an estimated 8–40 CPU-hours with an optimized search. |
| **2a.** "Network BO reached the harder aluminum target most often in a simulated year" | byu-vcl [PR 394](https://github.com/vertical-cloud-lab/byu-vcl/pull/394), twin round 3, main benchmark (`out/twin3/runs/main.jsonl`, 12 seeds, stocked automated lab, 1 year). Aluminum T2 (0.64) reached by BOFN 11/12, pKGFN 10/12, BOFN per dollar 7/12. Every other arm reached it on at most 2/12. | BOFN/pKGFN (`Net3`): new designs come only from the CALPHAD-simulated pool. Atomizer settings are the best of 64 random tries, print settings the best of 128 perturbations, and pKGFN computes KG for only the top 4 per stage. GP-BO takes the best 3 of 384 listed designs by EI per dollar. | **Yes, for GP-BO** (`GPBO3.inflight_x`). In a median seed, 204 of 236 aluminum designs never got a final result, and about 160 of them were stale by day 365 but still sat in its kriging believer. **No** for BOFN/pKGFN (they use the engine's `v["pending"]`) or for the model-free arms. | GP-BO is the only plain-BO arm, and it was also denied the atomize-yield fix that BOFN/pKGFN got. It learns nothing from failures and falls back to the cheapest candidate when EI is flat. The headline network arms are time-aware while GP-BO is per dollar. BOFN/pKGFN's settings were tuned on seed 0, which is among the 12. Round 3 has no SAASBO arm. | **Holds** against the model-free arms (heuristic, funnel, Sobol, random). **In doubt** as evidence that the network beats plain BO. | A fixed GP-BO (engine pending list, learning from failures) and an optimized search for GP-BO, BOFN and pKGFN, 12 seeds, on round 3's engine under round 3b's pin (§2.6). |
| **2b.** "Plain screening wins on copper" | Same runs. Copper's final best: funnel 0.69 ± 0.02, against pKGFN 0.61, BOFN per dollar 0.60, BOFN 0.58, heuristic 0.57, GP-BO 0.54, random 0.52, Sobol 0.47. Paired, the funnel leads BOFN and pKGFN by 0.08–0.11. | The funnel uses no acquisition: it screens 256 designs, then makes the best 24 by a physics proxy. Every arm it beat that uses a model has the weak search above. | GP-BO yes (in a median seed, 11 of 22 copper designs never finished, about 10 of them stale by day 365). Others no. | "Plain" undersells it: the proxy ranking carries the lead (the screen with a random order scores 0.44). Copper is money-bound, and with 3× the money BOFN and pKGFN draw level (+0.03 and +0.01, 4 seeds). pKGFN computes KG for 4 candidates per stage (DAL uses 16). | **In doubt.** The winner's own result is unaffected, but every BO arm it beat ran the weak search, and the margin is small. | As 2a, plus 24 seeds for the BO arms on copper (the baselines have 24) and the 3×-money arms at 12 seeds instead of 4. |
| **2c.** "Aluminum gain 1.8×" | byu-vcl [PR 400](https://github.com/vertical-cloud-lab/byu-vcl/pull/400), round 3b. The automated lab's pKGFN or BOFN (ordering metal as it goes, `twin3b/runs/v_lean.jsonl`, 12 seeds) against the conventional lab's heuristic (lean, 3 years, `twin3/runs/conventional.jsonl`, 12 seeds), aluminum T2. Kaplan-Meier medians, day 183 against 337: 1.84× (95% CI 1.2–∞). | Automated side: the weak search of 2a. Conventional side: a model-free heuristic. | **No.** BOFN/pKGFN use the engine's list, and the heuristic keeps none. | It is a planner gain measured across two labs: the same planner in both labs gives 0.95× (BOFN) and 1.05× (pKGFN), on 4 seeds. The conventional median is the 6th of 6 event days among 12 seeds, so with one fewer seed reaching the target it would be unbounded. Seed-0 tuning as in 2a. | **Holds as computed**, but statistically fragile. **Wrong** if it is read as the automated lab's gain. | Optimized BOFN/pKGFN in both labs (`v_lean`, and `c_lean_net` at 12 seeds instead of 4). The heuristic needs no rerun. |
| **3a.** "3.8× less spend than tiered screening" | `benchmarks/bofn-prelim` ([PR 206](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/206)), `kappa = 1`, 20 seeds. `analyze.speedup`: screening's $100k mean (62.7%) is reached at $99.5k by screening and at $26.5k by pKGFN, so 3.75× (90% CI 2.0–5.7). BOFN + reuse: 3.79× (2.2–5.9). | pKGFN: 512 Sobol + local designs per step, then at most 16–20 options per stage. BOFN + reuse: 1,024 Sobol + local designs, and 64 Sobol settings per lot. Tiered: 128 Sobol (a, P, v) per shortlisted alloy and 64 settings per lot. | **No**: the loop is sequential, with no pending designs. | Random search beats screening at `kappa = 1`: it reaches screening's level at $76k (1.31×) and ends at 68% against 63%. Against random the saving is 2.4–2.5×, and against standard BO it is 1.0–1.2× (bofn-paper). The ratio moves with the target (2.4–4.1×). The bootstrap is unpaired. Screening's stage 2 ranks options by plain EI, not EI per dollar. | **Holds as computed** for the stored planners, pending the main rerun. **Misleading** without the random and standard-BO comparisons. | The main rerun (issue 651, part 1). Report the ratio against random and standard BO too, with matched-seed intervals and its target dependence. |
| **3b.** "The two tie when the screen is right" | bofn-prelim README line 33 and its `kappa = 0` tables (12 seeds; 8 for BOFN + reuse and any-alloy pKGFN). [bofn-paper](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0719d0b05c6954d76779e4b309af6e80efc599c2/benchmarks/bofn-paper/paper-stats/SUMMARY.md) has 16 seeds. | Same as 3a. | **No.** | pKGFN, the method behind the 3.8×, loses at `kappa = 0`: 57% against 85% at $100k, behind on 10 of 12 seeds (p = 0.003). BOFN + reuse ties on 8 seeds (86.5% against 86.3%), but on 16 seeds it trails by 8.9 points (95% CI −23.9 to +4.8), and no policy's mean reaches screening's $100k level. There is no equivalence test, and random wasn't run at `kappa = 0`. | **Wrong for pKGFN. In doubt** (overstated) for the BOFN policies. The data say screening is as good or better. | 20 seeds for every method at `kappa = 0` and 0.5, random included, with matched-seed intervals, and an equivalence margin if "tie" is to be claimed. |

Everything here was read from stored run files and code on 2026-12-25. Nothing was simulated or rerun. The three
scripts beside this file recompute every number quoted below from the committed runs (see "Files"). Line numbers
refer to the commits named in each section.

**Short version.** The clocked 2.5× holds, because the modeled lab sets it, not the planners. But it measures the
lab, not network BO. The twin's aluminum ranking holds against the rule-based arms. Its comparison with plain GP-BO,
and "screening wins on copper", rest on BO arms with a weak search, and GP-BO also carried about 160 stale pending
designs per seed by the end of the year. The 1.8× is a planner difference between two labs, and the same planner in
both labs shows no gain. The 3.8× reproduces, but against a baseline that random search also beats. "Tie" is not what
the `kappa = 0` data show for pKGFN, and for the other policies it holds only on 8–12 seeds without an equivalence
test.

## Where the claims appear

- **The MRS deck is not in any repo we could search** (digital-alloy-lab, byu-vcl, `sgbaird/mrs-2026`). The claim
  wording above is issue 651's table. Issue 651 says slide 66 at MS&T made the 3.8× claim and an MRS slide repeated
  it.
- **The talk's public page** (https://sgbaird.github.io/mrs-2026/, repo `sgbaird/mrs-2026`) embeds a 44-minute
  recording ([YouTube `eUNQRj4TdqA`](https://www.youtube.com/watch?v=eUNQRj4TdqA)) with 15 chapters. Its
  `PROVENANCE.md` says the recording is a re-recorded, shorter version of the talk. We did not watch it to match
  slides to claims.
- **The same numbers on the project page** (`docs/index.html` on `main` at `b93639f9`):
  - line 538 and lines 1051, 1054, 1097 and 1305: the clocked 2.5–2.9× for 2.2–2.5× the money (PR 297);
  - line 768: "3.8×, 95% interval 2.4 to 5.9" for BOFN with powder reuse. This is bofn-paper's matched-seed interval
    (`benchmarks/bofn-paper/paper-stats/SUMMARY.md` at `0719d0b`), not bofn-prelim's 90% interval (2.2–5.9), so the
    label is right;
  - lines 1039–1045 now report twin round 5 ([byu-vcl PR 405](https://github.com/vertical-cloud-lab/byu-vcl/pull/405),
    16 seeds), not rounds 3 and 3b. Round 5 uses the same planners and was not audited here.
- **Earlier write-ups of the same numbers:** issue 283's comments
  [7175749704](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/283#issuecomment-7175749704) (the
  3.8×, already noting that it moves with the target and that pKGFN falls behind at `kappa = 0`) and
  [7183681548](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/283#issuecomment-7183681548) (PR 297's
  2.5–2.9×).
- Unrelated number, same digits: round 3's "copper 3.8× sooner" (the funnel in both labs) is a different result from
  bofn-prelim's 3.8×.

## 1. "About 2.5× sooner, while spending more" (bofn-clocked, PR 297)

Line numbers refer to PR 297's head, [`ba9ce10e`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/ba9ce10ea50f967d9730585b8b35bfb27c1de5e8/benchmarks/bofn-clocked)
(branch `claude/retry-issue-283-20261126-0539`). That commit only added comment warnings to the code. The PR is open,
based on `claude/onr-yip-fy27`.

### 1.1 Where it comes from

- **Preregistration:** `PREREGISTRATION.md`, committed in
  [`0117fada`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/0117fada6389f16d53c98589b0fad26c8fa4cc7a)
  (2026-11-26 06:01 UTC), before the policies (`4ce19cdc`, 06:31) and the smoke-test fixes (`8cfe6cc3`, 06:56).
  E1's setup is at lines 31–56: `kappa` 1 and 0, 10 seeds, conventional baselines deciding in rounds of 4 with tiered
  screening, and the automated lab running tiered, GP-BO, BOFN, pKGFN and random. The budget is $250k, with horizons
  of 1 year (automated) and 4 years (conventional). T1 = 60% and T2 = 80% of the optimum.
- **Runs:** `results/e1/*.json`, committed in
  [`6e618ccc`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/6e618cccb506d7fc08e628e24bcf63da39ffca59)
  (08:03) and unchanged since. The headline is in `README.md` lines 23–28.
- **Does it reuse bofn-prelim's policies?** No. `policies.py` imports only the benchmark's own `model` and `truth`
  (lines 40–41). It is a numpy port with its own, similar search. Only the E4 diagnosis
  (`pkgfn_diagnosis/diagnose.py`) runs bofn-prelim's `policies.run_pkgfn`, and E1 doesn't use it.

### 1.2 How each acquisition is searched

| Planner | What it scores | Where |
|---|---|---|
| GP-BO | Laser settings: 128 Sobol (P, v) for each of the 3 oldest ready lots, keeping 6 by EI with a distance rule. Powders: a pool of 512 Sobol designs + 4 × 32 local moves around the best tested coupons, keeping 2 with an exclusion distance. | `policies.py:331-345`, `pick_pv` 354–361, `diverse` 363–374, `pool` 376–387 |
| Tiered (automated lab) | Shortlist × 128 Sobol (a, P, v), scored by GP-BO's constrained EI | `Tiered.pool` 409–412 |
| BOFN | Laser settings: 96 Sobol + 32 local moves around the densest coupon, for each of the 4 oldest ready lots. Powders: GP-BO's pool, keeping 2 by EI. Network EI from 32 draws, in normal form. | `BOFN.make` 511–527, `local_pv` 560–565 |
| pKGFN | KG only for the 4 powders and 6 settings per lot that EI picked first. Inner max over 32 anchors (the pool's top posterior means) plus the candidates, with 16 draws and 8 fantasies. If every KG is flat, EI per cost decides, which happened on 64% (`kappa = 1`) and 71% (`kappa = 0`) of model decisions. | `PKGFN` 568–646, fallback 533–539 |
| Conventional (`conv_lots`, `conv_atomizer`) | First round: the top 4 of the screen's ranking at fixed settings (a = 0.5, P = 0.35, v = 0.1), printed with a 6-point DOE, so no acquisition at all. Later rounds: EI over the tiered pool, keeping 4 diverse designs; reprint settings from 128 Sobol. | `plan_round` 836–859, `round_pv` 823–834 |

The README says as much in its caveats ("discrete candidate pools, a batch limit", line 377), and the 2026-12-24
warning sits at the top of the README and `policies.py`.

### 1.3 Pending designs

- **No stuck-pending bug.** No policy keeps a private list of pending designs. Each decision reads the lab:
  - `pending_comps` (lines 108–115): lots in flight or made but unprinted;
  - `ready_lots` (117–120);
  - `unlearned` (177–188): what counts against the work-in-progress limit.

  When a lot or build comes back failed, `Lab.apply` removes it from `lab.inflight` and zeroes its uses or bars
  (`lab.py:379-399`), so it stops counting as pending.
- **A labeling difference.** The preregistration lists "GP-BO (kriging believer)" (line 40). The code keeps new
  designs away from designs in flight instead, and pending designs are never added as pseudo-observations. `MODEL.md`
  (lines 99–100) and `policies.py` (line 21) call this "kriging believer by exclusion", but the preregistration's
  "Changes after registration" doesn't list it.
- **A small work-in-progress leak (new finding, not counted).**
  - The first-bar rule asks for one bar on the densest coupon of each finished build, and on the second densest only
    if its density is at least 0.5. Both requests need `bars_left == 3` (`policies.py:157-164`).
  - A bar request lowers `bars_left` when it is made (`lab.py:349`), and an invalid bar (3%, `truth.py:47`) returns
    nothing (`lab.py:409-411`).
  - If the densest coupon's only bar is invalid and the second coupon is below 0.5, no rule ever asks for another
    bar. The build then counts as "unlearned" forever (`unlearned`, lines 184–187) and holds one of the 4
    work-in-progress build slots for the rest of the campaign.
  - It affects every automated policy alike, never enters a model, and should be rare (about 3% of builds times the
    chance that the second coupon is below 0.5). The result files keep only counts, so it can't be counted without
    rerunning.

### 1.4 Recomputed from the stored runs (`clocked_check.py`)

All 140 E1 files were read at `ba9ce10e`, and every published number reproduces. Days are medians over 10 seeds, with
seeds that never got there counted as never. Money is the median over the seeds that got there, as published.

| `kappa`, target | Conventional, outside lots | BOFN, automated lab | Sooner | Money | pKGFN instead of BOFN | Lab part: conventional ÷ tiered on the automated lab | Algorithm part: tiered ÷ BOFN, same lab |
|---|---|---|---|---|---|---|---|
| 1, T1 | 107.4 d (8/10), $50.6k | 36.5 d (10/10), $124.8k | **2.94×** | **2.47×** | 2.81×, 2.60× | 2.01× | 1.46× |
| 1, T2 | never (0/10 in 4 years) | 41.8 d, $133.3k | ≥ 10× (lower bound) | — | — | tiered never got there | — |
| 0, T1 | 89.9 d (10/10), $48.7k | 36.2 d, $107.5k | **2.48×** | **2.21×** | 2.33×, 2.18× | 2.77× | **0.90×** |
| 0, T2 | 100.4 d (9/10), $49.4k | 39.8 d, $108.8k | **2.53×** | **2.21×** | 2.50×, 2.19× | 2.40× | 1.05× |

- **Counting every conventional seed** (a seed that never got there counts its whole spend, a lower bound), the
  money ratios become 2.41× (`kappa = 1`, T1) and 2.15× (`kappa = 0`, T2).
- **Paired per-seed day ratios** have medians of 2.79 (`kappa = 1`, T1), 2.55 and 2.63 (`kappa = 0`, T1 and T2).
- **Stored wall time** for all of E1 is 48 CPU-minutes. A BOFN campaign took 35–46 s on average (up to 127 s), and a
  pKGFN campaign 85–108 s (up to 189 s).

### 1.5 Why a better search can barely move the days ratio

- **The conventional median comes from its first round, which has no acquisition function.**
  - At `kappa = 0`, all 10 conventional seeds reached T1 between day 86.4 and 107.4, a week apart, which is the
    Monday cadence, at $39–52k. That is the timing and cost of the first round: outside lots (median lead 42 days),
    a partner print, EDM bars and a 30-day immersion.
  - At `kappa = 1`, 6 of 10 seeds got there in that window, 2 more at day 191 and 317, and 2 never. Making the later
    rounds faster would leave the median at 107 days, because a later round can't finish before the first one does.
- **BOFN is already near the floor.** A claim needs a passed 30-day immersion, so nothing can be claimed before
  day 31. BOFN's median is 5–9 days above it. Even at the floor, the ratio could be at most 3.46× (`kappa = 1`, T1),
  2.90× (`kappa = 0`, T1) or 3.24× (`kappa = 0`, T2).
- **The money ratio is set by the batch rule, not by the search.** Every automated policy keeps about 3 powders and
  4 builds in flight and keeps spending during the immersion. README lines 150–155 say this, along with the fact that
  money is marginal (no capital, no people, line 373).

So the 2.5–2.9× is a property of the modeled durations and batch rule. A better search would most likely leave it
between about 2.4× and 3.5×.

### 1.6 Other problems

- **It measures the lab, not network BO.**
  - At `kappa = 0`, tiered screening on the same automated lab reached T1 4 ± 1 days sooner than BOFN (README line 46;
    algorithm factor 0.90×). The "2.5×" (the `kappa = 0` numbers) is all lab.
  - At `kappa = 1`, the lab gives 2.01× and the algorithm 1.46× to T1. The algorithm's real contribution is reaching
    T2 at all, which tiered screening can't, because its shortlist excludes the region.
  - The README says this ("The lab, not the algorithm, buys most of the days", line 36). A slide that puts "2.5×"
    next to network BO doesn't.
- **A preregistered expectation failed without being flagged.** The preregistration expected "the automated lab
  spends *less* than `conv_lots` to T1" (lines 54–55). It spent 2.2–2.5× more. The README reports the numbers, but
  unlike E2b and E3a (README lines 196 and 221), it doesn't say the expectation wasn't met.
- **The conventional lab is modeled, not measured.** Its lead time was chosen to match the Genesis draft's 8–32-week
  cycle (README line 370). The ratio's denominator is that assumption.
- **The search is also weak on the conventional side** (its later rounds and reprint settings), and on tiered
  screening in the automated lab. A rerun has to fix both sides.
- **Seeds and statistics are as preregistered:** 10 seeds and ratios of medians. 15 pKGFN campaigns from a first
  sweep with pre-fix code were discarded (preregistration "Changes after registration", item 3); nothing indicates
  they were used.

### 1.7 What a rerun with an optimized acquisition would need

Issue 651 asks for this "if it fits after part 1". For the MRS claim alone it isn't needed (§1.5), but it would show
whether BOFN's lead over tiered screening (`kappa = 1`) and pKGFN's flat KG change.

- **Planners:** BOFN and tiered (automated lab) for the headline and the lab/algorithm split, and the conventional
  baseline's EI rounds. pKGFN and GP-BO for the backup comparisons. Random needs no rerun. Keep the old planners and
  add new ones beside them under new names (for example `bofn_opt`).
- **Functions to replace** (same file and lines as §1.2):
  - `GPBO.make` (settings and powders), `GPBO.pool`, and the greedy batch rules `pick_pv` and `diverse`;
  - `Tiered.pool`;
  - `BOFN.make`'s settings (96 Sobol + `local_pv`) and its 4-oldest-lots cap;
  - `PKGFN.anchors`, `kg`'s discrete inner max, `build_score` and `powder_choice` (KG for only the EI-preselected
    4 + 6);
  - `Conv.round_pv` and `Conv.plan_round`.
- **Hurdle:** the GP in `model.py` is plain numpy, with no gradients. The options are a torch port of `model.py`
  that first reproduces old campaigns exactly (as the main rerun did for bofn-prelim), or multi-start L-BFGS-B with
  finite differences on the numpy acquisition.
- **Batches:** each build prints 6 settings, and each decision can start 2 powders. A greedy batch that conditions
  each pick on the earlier ones (or a q-batch acquisition) replaces the distance rules.
- **Keep unchanged:** `truth.py`, `lab.py`, model hyperparameter handling, finishing rules, work-in-progress limits,
  costs, durations, seeds 0–9, `kappa` 1 and 0, $250k, the horizons, T1/T2, the claim rule, and `analyze.py`'s
  statistics. Only E1 is needed for the claim.
- **Departures to label** (new items under the preregistration's "Changes after registration"):
  1. the search itself, for every model-based planner, conventional included;
  2. any change to batch selection;
  3. a continuous inner max for pKGFN, which also replaces part of the E4 fix's estimator;
  4. a real kriging believer for GP-BO, if one is added, since the stored code uses exclusion;
  5. the work-in-progress leak fix, if made, with its effect shown separately, as issue 651 asks for any other bug.
- **Compute:** the model-based E1 arms took 47.6 CPU-minutes (BOFN 13.5, at about 0.27 s a decision; pKGFN 32.2, at
  about 0.64 s a decision; about 2 for everything else). If an optimized search costs 10–50× more per decision, that becomes
  about 8–40 CPU-hours, or 2–10 hours on this runner's 4 cores. Time one campaign per planner first (seed 0,
  `kappa = 1`).

## 2. The twin: "Network BO reached the harder aluminum target most often in a simulated year; plain screening wins on copper; aluminum gain 1.8×" (byu-vcl PRs 393, 394, 400)

Line numbers refer to byu-vcl commit
[`c80b1f2`](https://github.com/vertical-cloud-lab/byu-vcl/tree/c80b1f23b1e76e8018ce91479a1271fbcfce75e8/vertical-lab),
PR 400's write-up commit. Round 3's runs and planner code are the same there as at PR 394's write-up commit,
`b8cde0e`. All three PRs are open, and each now carries the 2026-12-24 weak-search warning. None of the warnings
mentions the stale pending designs, which were found on 2026-12-25.

### 2.1 Where each number comes from

| Number | Experiment | Runs | Write-up |
|---|---|---|---|
| Network BO reaches aluminum's halfway target (T2 = 0.64) most often | round 3 `main`: stocked automated lab, 1 year, 12 seeds, 8 arms (`twin/bench3.py:31-33`, 48) | `out/twin3/runs/main.jsonl` | `notes/twin_round3.md` §3.1, aluminum table (lines 157–166) |
| The funnel ("plain screening") wins on copper | the same runs; the funnel's 24-seed check is `main_more` | `main.jsonl`, `main_more.jsonl` | `twin_round3.md` lines 168–189 |
| Aluminum 1.8× | round 3b like-with-like: automated lab ordering metal as it goes (`v_lean`) against the conventional lab's heuristic (lean, 3 years) | `out/twin3b/runs/v_lean.jsonl`, `out/twin3/runs/conventional.jsonl` | `notes/twin_round3b.md` lines 29–33, 265–266, 284–286 |

Round 2 (PR 393) is background: its GP-BO and SAASBO had no kriging believer (`policies2.py:377-437`), so the
stale-pending bug started in round 3. Round 3 has no SAASBO arm.

### 2.2 How each acquisition is searched

| Planner | Search | Where |
|---|---|---|
| GP-BO (`GPBO3`) | Fits one GP to finished results, adds every pending design at its predicted value (the kriging believer), then takes 3 picks by EI per dollar from `pool(v)`: 192 Sobol designs + 192 perturbations of the best six. EI is clamped at 1e-12, so when EI is flat the cheapest candidate wins (issue 591). | `policies3.py:179-201`, `policies2.py:275-287` |
| BOFN (`bofn3`, `bofn3_usd`) and pKGFN (`pkgfn3`) | New designs only from compositions that already have an open-CALPHAD result. That pool is topped up by `pool(v, 48, 48)[:64]` when fewer than 48 are free (or fewer than 24 are eligible). Atomizer settings are the best of 64 random tries by μ + 0.5σ, print settings the best of 2 + 126 perturbations by P(sound). pKGFN computes KG only for the top `K_KG = 4` per stage by EI per cost (DAL: 16), with 6 fantasies and 24 draws; the module docstring still says 8 and 32. | `net3.py:350-358`, 74–75, 83, 452–460; `policies2.py:499-511`, 758–771 |
| Heuristic, funnel (tiered), Sobol, random | No acquisition function. The funnel screens 256 designs with open CALPHAD, then makes the best 24 by a physics proxy, then the next 24. | `twin_round3.md` line 49 |

### 2.3 The stale pending designs

- **GP-BO keeps them for good.** `GPBO3.admitted` adds every new design to `inflight_x` (`policies3.py:136-138`). The
  design leaves only when a final result for the same recipe comes back (160–164), and the believer adds all the
  rest as pseudo-observations at their predicted value (183–185).
- **BOFN and pKGFN are not affected.** They read the engine's list `v["pending"]` (`net3.py:318-324`). The engine
  adds an action when it is submitted and removes it when its result comes back or it is stopped (`campaign.py:165`,
  483, 531, 563). Their `self.started` set is never cleared, but it is used only to keep new designs 0.03 away from
  designs already tried, never as a pseudo-observation.
- **How much it mattered in round 3's main benchmark** (`twin_check.py`, from each run's counters: lots started
  minus final results is the never-finished count; subtracting everything still in flight at day 365 leaves the
  designs that were stale by then. Lots and designs aren't exactly one to one, so these are approximate):

  | GP-BO, per seed | Lots started | Final results | Never finished | Still in flight at day 365 | Stale by day 365 |
  |---|---|---|---|---|---|
  | Aluminum | 186–248 (median 236) | 7–151 (median 28) | 35–240 (median 204, 88%) | median 44 | 34–214 (median 162) |
  | Copper | 18–23 (median 22) | 8–13 (median 10) | 5–15 (median 11, 51%) | median 1 | 0–15 (median 10) |

  Issue 591's count from seed 0's event logs (GP-BO, round 3, five-year run: 433 started, 306 never cleared) agrees.
- **What it means.** By the end of a year, a median seed's GP-BO model held about 160 aluminum designs that were no
  longer in flight, at made-up values, against 28 real results. It also didn't learn from failures (`observed`
  returns finished results only, `policies2.py:203-222`).

### 2.4 Recomputed from the committed runs (`twin_check.py`)

Round 3 main benchmark, 12 seeds (it reproduces round 3's tables):

| Planner | Al T2 reached | Al T2 median day (Kaplan-Meier) | Al best | Cu best | Wall time per run |
|---|---|---|---|---|---|
| BOFN, time-aware | 11/12 | 96 | 0.73 ± 0.02 | 0.58 ± 0.04 | 584 s |
| pKGFN, time-aware | 10/12 | 83 | 0.71 ± 0.03 | 0.61 ± 0.03 | 669 s |
| BOFN, per dollar | 7/12 | 119 | 0.66 ± 0.03 | 0.60 ± 0.03 | 636 s |
| Funnel (tiered) | 1/12 | > 365 | 0.30 ± 0.08 | **0.69 ± 0.02** | 9 s |
| Heuristic | 1/12 | > 365 | 0.55 ± 0.03 | 0.57 ± 0.03 | 10 s |
| GP-BO | 1/12 | > 365 | 0.37 ± 0.07 | 0.54 ± 0.06 | 22 s |
| Sobol | 2/12 | > 365 | 0.34 ± 0.07 | 0.47 ± 0.06 | 7 s |
| Random | 2/12 | > 365 | 0.25 ± 0.08 | 0.52 ± 0.03 | 8 s |

The 1.8×, aluminum T2, with both labs ordering metal as they go:

- **Conventional heuristic:** 6 of 12 seeds got there in 3 years, on days 190, 235, 253, 271, 311 and 337. The
  Kaplan-Meier median is the 6th of those, day 337. With one fewer seed reaching it, fewer than half would, and the
  median would be unbounded.
- **Automated pKGFN:** 11 of 12, median day 183, so 1.84×. It got there first on 9 of 12 seeds.
- **Automated BOFN:** 11 of 12, day 183, so 1.84×. It got there first on 10 of 12.
- **The same planner in both labs, both lean** (seeds 0–3, the only ones the conventional lab ran with BO): pKGFN 192
  against 183 (1.05×), BOFN 184 against 195 (0.95×).

### 2.5 Verdicts and other problems

- **2a, network BO most often: holds against the model-free arms, in doubt against plain BO.**
  - Only the model-based arms are handicapped by the search, so BOFN and pKGFN's 10–11 of 12 against the heuristic,
    funnel, Sobol and random (at most 2 of 12) is robust to it.
  - The comparison with plain BO is not fair, in four ways:
    1. GP-BO carried the stale designs above.
    2. It never got the fix BOFN and pKGFN needed to stop proposing powders that won't atomize (`twin_round3.md`
       lines 123–128: 87 of 98 aluminum lots in one test year had no usable powder; "the baselines needed none",
       line 142).
    3. It is per dollar, while the headline network arms are time-aware. BOFN per dollar (7 of 12) against GP-BO
       (1 of 12) is the like-for-like pair.
    4. BOFN and pKGFN's own settings were set in test years on seed 0 (line 392), and seed 0 is among the 12.
  - GP-BO's aluminum best fell from 0.46 in round 2 to 0.37 in round 3 (line 208). The bug fits that, though the
    funnel and heuristic fell a little too.
- **2b, "plain screening wins on copper": in doubt.**
  - The funnel's own 0.69 is unaffected, since it has no acquisition. Its paired lead over BOFN and pKGFN is
    0.08–0.11, and every BO arm it beat ran the weak search. GP-BO also had stale designs (51% of copper lots).
  - Copper is limited by money: with 3× the money, BOFN and pKGFN draw level (`twin_round3.md` lines 243–260,
    4 seeds).
  - "Plain" is also the wrong word. The funnel's lead comes mostly from its physics-proxy ranking: the screen with a
    random order scores 0.44 (lines 267–271).
- **2c, aluminum 1.8×: holds as computed, statistically fragile, and not a lab gain.**
  - It compares the automated lab's best planner with the conventional lab's rule of thumb. With the same planner in
    both labs, the gain is 0.95–1.05× on 4 seeds. Round 3b says so itself ("BOFN and pKGFN no faster on aluminium's
    halfway target", `twin_round3b.md` lines 299–301).
  - The interval runs from 1.2 to unbounded, and the median sits on the edge described in §2.4.
  - The search can only have handicapped the automated side, so a fixed search would more likely raise the 1.8× than
    lower it, but that is untested.
  - One design point favors the conventional lab: its day-0 money is 3× the automated lab's (lines 47–48).
- **Seeds.** 12 for the main benchmark (24 for the copper baselines), and 4 for every BO-in-the-conventional-lab and
  3×-money row. Round 3b reruns 338 of 348 round-3 rows identically under its pin (`twin/repro.py`), so the stored
  numbers are reproducible.

### 2.6 What a rerun would need (not run here)

- **Search:** issue 591's optimized search (`twin/opt/acqopt.py`: a constrained-domain GA plus a BoTorch
  `optimize_acqf` polish; new planners `gpbo_ga` and `saasbo_ga`) is being built on round 6's engine. For these
  claims it has to run on round 3's engine, under round 3b's pin, or the claims have to be restated from a new round
  without comparing to round 3's numbers.
- **GP-BO:** a new planner beside the old one that reads `v["pending"]`, clears a design by design id when its last
  attempt ends, and learns from failures, or at least gets the atomize-yield weighting BOFN and pKGFN got. Add a test
  that fails if a design with no work left is still pending (issue 591,
  [comment 8058629108](https://github.com/vertical-cloud-lab/byu-vcl/issues/591#issuecomment-8058629108)).
- **BOFN and pKGFN:** optimize new designs over the whole constrained space (paying for open CALPHAD on demand, as
  the funnel does) instead of only the simulated pool. Optimize atomizer and print settings. Raise `K_KG` to 16 and
  the fantasies and draws to 8 and 32, or show they don't matter.
- **Arms and seeds:**
  - `main`: GP-BO, BOFN, BOFN per dollar and pKGFN, 12 seeds (24 for copper);
  - `v_lean`: BOFN and pKGFN, 12 seeds;
  - `c_lean_net`: BOFN and pKGFN in the conventional lab, 12 seeds rather than 4, to split lab from planner;
  - `cu_money`: the BO arms at 12 seeds.

  The heuristic, funnel, Sobol and random don't change, but every table and figure should still show them, random
  included (issue 591,
  [comment 8058001056](https://github.com/vertical-cloud-lab/byu-vcl/issues/591#issuecomment-8058001056)).
- **Compute:** with the old search, the BO arms cost about 14 CPU-hours as run (main 6.4, `v_lean` 4.0, `c_lean_net`
  3.7 on 4 seeds), or about 21–28 with 12 conventional-lab seeds and 24 copper seeds. An optimized search will cost
  more per decision. Issue 591's fixed-model study should measure how much before anything is planned, and at that
  scale the work belongs on ORC.

## 3. "3.8× less spend than tiered screening; the two tie when the screen is right" (bofn-prelim)

Line numbers refer to PR 206's head, `0d5f63c5`. The files are identical on this branch.

### 3.1 Where it comes from

- **The 3.8×** is `analyze.speedup` (`analyze.py:111-128`).
  - The target is tiered screening's mean best-validated score at $100k: 62.7% at `kappa = 1`.
  - The ratio is the spend at which screening's own mean curve first reaches that target ($99.5k) over the spend at
    which the policy's mean curve does (pKGFN $26.5k, BOFN + reuse $26.25k).
  - The interval comes from 2,000 bootstrap draws that resample each arm's seeds independently, 5th to 95th
    percentile.
  - The README table is at lines 15–24.
- **The "tie"** is README line 33 ("Tiered screening keeps up with full-pipeline BOFN ... 85% against 79% ... So the
  ≥3× doesn't apply there"), the figure caption at line 60, and issue 283's "about level".

### 3.2 Search and pending designs

- **Pending designs:** none. Every policy runs one experiment at a time and sees its result before choosing the next
  (`policies.py:140-232`, 240–410).
- **Search** (the main rerun replaces it):
  - pKGFN scores 512 Sobol + local designs per step and then compares at most `N_CAND = 16` options per stage (lines
    263–343).
  - BOFN + reuse scores 1,024 Sobol + local designs, plus 64 Sobol settings per lot (162–169).
  - Full-pipeline BOFN: 1,024 Sobol + local + 8 × 32 local moves (225–230).
  - Standard BO: 2,048 Sobol + 5 × 64 local moves (218).
  - Tiered: 128 Sobol (a, P, v) per shortlisted alloy and 64 settings per matching lot (189–199).

### 3.3 Recomputed from the stored runs (`prelim_check.py`, through bofn-prelim's own `analyze.py`)

| `kappa = 1`, 20 seeds | Spend ratio against tiered screening (90% CI) |
|---|---|
| pKGFN | **3.75×** (2.0–5.7) |
| BOFN + powder reuse | **3.79×** (2.2–5.9) |
| Full-pipeline BOFN | 2.62× (2.1–3.9) |
| Standard BO | 2.14× (1.5–2.9) |
| pKGFN, any alloy | 1.88× (1.3–3.6) |
| **Random search** | **1.31× (1.0–3.4)**; it reaches screening's level at $76.0k and ends at 68.4% |

- **Against random search** (random's own $100k level, 68.4%), the ratio is 2.54× (1.1–5.1) for pKGFN and 2.41×
  (1.6–4.5) for BOFN + reuse.
- **Against standard BO**, bofn-paper's matched-seed analysis (same planners, same 20 seeds) gives 1.0× [0, 1.1] for
  pKGFN and 1.2× [0, 1.9] for BOFN + reuse, 95% intervals.
- **The target moves it** (pKGFN / BOFN + reuse):

  | Target | Ratio |
  |---|---|
  | screening's level at $50k | 2.71× / 2.41× |
  | at $75k | 4.07× / 3.58× |
  | at $90k | 3.82× / 3.42× |
  | at $100k | 3.75× / 3.79× |
  | within 0.5 point of screening's final level (reached at $92.75k) | 3.53× / 3.53× |
  | fixed 55%, 60%, 62.5% | 2.41×, 3.95×, 3.58× / 2.63×, 4.00×, 3.62× |

| `kappa = 0`, best at $100k against tiered screening, matched seeds | n | Policy vs screening | Wins/losses | Wilcoxon p | Spend ratio |
|---|---|---|---|---|---|
| pKGFN | 12 | 57.0% vs 85.1% | 2/10 | 0.003 | never reaches screening's level |
| Full-pipeline BOFN | 12 | 79.2% vs 85.1% | 8/4 | 0.73 | never |
| Standard BO | 12 | 71.2% vs 85.1% | 4/8 | 0.02 | never |
| BOFN + powder reuse | 8 | 86.5% vs 86.3% | 7/1 | 0.20 | 1.12× (0.0–1.7) |
| pKGFN, any alloy | 8 | 90.9% vs 86.3% | 6/2 | 0.15 | 1.00× (1.0–2.0) |

bofn-paper (`0719d0b`, 16 matched seeds at `kappa = 0`): screening 85% [83, 88] has the best mean at $100k. Against
screening, BOFN + reuse is −8.9 points [−23.9, +4.8], full-pipeline BOFN −11.3 [−25.1, +1.2], any-alloy pKGFN −4.6
[−16.2, +5.3] and pKGFN −26.4 [−38.4, −15.1]. No policy's mean reaches screening's $100k level ("not reached").

### 3.4 Problems

- **The baseline is one the benchmark was built to defeat.**
  - At `kappa = 1` the screen's shortlist excludes the optimum by construction (README lines 14 and 251), and random
    search beats it (1.31×; README line 14 says 68% against 63%).
  - "3.8× less spend than tiered screening" is true, but next to random it's 2.4–2.5×, and next to standard BO the
    partial-evaluation saving is 1.0–1.2× with intervals that include 1.
- **Target dependence.** Screening's mean creeps up until the last grid step, so its own crossing is $99.5k, about
  the whole budget. The ratio is then "budget over the policy's crossing", and other reasonable targets give
  2.4–4.1×. The README flags this (line 16).
- **The interval ignores pairing.** `speedup` resamples each arm separately although the seeds are matched. That is
  conservative, and bofn-paper's matched-seed interval (90% 2.5–5.6) is a little narrower.
- **A small asymmetry.** In stage 2, the default `tiered` ranks a reprint ($2,700) and a new powder ($4,200) by plain
  EI, while BOFN + reuse uses EI per dollar (`policies.py:201` against 172). The cost-aware variant `tiered_pu` exists
  in the code but was never run.
- **"Tie" doesn't match the data.**
  - The method named with the 3.8× (pKGFN) falls far behind at `kappa = 0`. Issue 283 had already noted this before
    the talk ("pKGFN as implemented falls well behind screening (57% vs 85%)").
  - For the BOFN policies, "tie" means "no significant difference" on 8–12 seeds. On bofn-paper's 16 seeds every
    point estimate favors screening, and none of them reaches its $100k level.
  - There is no equivalence test, and random search wasn't run at `kappa = 0` or 0.5.

## What can be said now, before any rerun

- **Clocked benchmark:** "In a simulated lab, the automated lab reached the targets 2.5–2.9× sooner than a modeled
  conventional lab, for 2.2–2.5× the money. Most of that comes from the lab's schedule, not the planner: with an
  accurate screen, plain tiered screening in the automated lab was as fast."
- **Twin:** "BOFN and pKGFN reached aluminum's halfway target in 10–11 of 12 simulated years, against at most 2 for
  rule-based and random arms. On copper a physics-ranked funnel did best. Both comparisons with other optimizers are
  provisional (weak acquisition search, and a GP-BO bug). The 1.8× is the planner, not the lab."
- **bofn-prelim:** "When the screen misses a real effect, partial evaluation matched tiered screening's $100k result
  with about a quarter of the money (3.8×). Random search also beat screening there. When the screen is right,
  screening was as good or better." The 3.8× itself waits on the main rerun.

## Files

All three scripts are read-only, take no options beyond those shown, and print their results.

| File | Reads | Runtime |
|---|---|---|
| [`clocked_check.py`](clocked_check.py) | The 140 E1 result files of bofn-clocked, from git objects at PR 297's head (`git fetch origin claude/retry-issue-283-20261126-0539` first). Needs numpy only. | about 1 s |
| [`twin_check.py`](twin_check.py) | byu-vcl's round 3 and 3b run files and `twin2/oracle.json` at `c80b1f2`, downloaded from raw.githubusercontent.com (public) into `/tmp/mrs-audit-cache`, or `--dir <byu-vcl checkout>`. About 7 MB. Needs numpy. | a few seconds |
| [`prelim_check.py`](prelim_check.py) | bofn-prelim's stored runs (`results/k{1,0.5,0}/*.json`) through its own `analyze.py`. Needs torch, numpy, scipy. | about 10 s |

```bash
git fetch origin claude/retry-issue-283-20261126-0539
/tmp/bofn-venv/bin/python benchmarks/bofn-prelim/rerun-651/mrs-audit/clocked_check.py
/tmp/bofn-venv/bin/python benchmarks/bofn-prelim/rerun-651/mrs-audit/twin_check.py
/tmp/bofn-venv/bin/python benchmarks/bofn-prelim/rerun-651/mrs-audit/prelim_check.py
```
