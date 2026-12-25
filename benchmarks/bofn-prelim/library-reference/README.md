# Library-built reference planners for `bofn-prelim` (issue 655)

The MS&T benchmark's planners rebuilt from Ax, BoTorch and the pKGFN authors' own code
(`frazier-lab/partial_kgfn`). They sit beside the hand-written planners in `../policies.py` (the
stored runs) and `../rerun-651/` (issue 651's rerun with an optimized search). Truth, costs,
starting data, seeds, the $100k budget and the scoring all come from the stored benchmark
(`../bofn_alloy.py`, `../policies.py`, `../analyze.py`), imported unchanged.

## Short answer

Mostly yes. At `kappa = 1`, the main case, the library versions of standard BO, tiered
screening, BOFN with powder reuse and random search land where the hand-written ones do. Where
they differ, the hand-written code has no bug, but its result depends on something that isn't
the method:
- standard BO at `kappa = 0` depends on its fixed candidate list;
- 651's standard BO and tiered screening depend on `TinyGP`'s output-scale floor;
- the stored pKGFN computes a different value of information than the authors' code.

- **Standard BO (Ax defaults): same at `kappa` = 1 and 0.5, lower at 0.**
  - At $100k: 82% of the optimum against the stored 84% at `kappa = 1` (−1.6 points on matched
    seeds, p = 0.78), and 73% against 78% at 0.5 (p = 0.42).
  - At `kappa = 0`: 57% against 71%, worse on 11 of 12 seeds (p = 0.02).
  - The difference is mainly the search, not the model.
    - BoTorch's default GP with log EI, choosing from the stored planner's own candidate list
      (2,048 Sobol points plus perturbations of the 5 best), reaches 79% at `kappa = 0`
      (`check/ei_on_stored_list.py`).
    - Ax maximizes over the whole box. At `kappa = 0` it sends 49 of its 276 new alloys (18%)
      to pure corners, with all 7 settings on a bound; at `kappa = 1`, 12 of 460 (3%).
    - Ax's outcome transforms and noisy EI also differ, so this separates the search from the
      model only approximately.
  - So the stored planner's edge at `kappa = 0` comes from a candidate list that rarely holds
    a corner, not from a better method. Quote Ax's number as what standard BO gives out of the
    box.
- **651's standard BO and tiered screening are low because of the floor, as 651 found.**
  - With the floor, they trail the library versions at `kappa = 1` on matched seeds: by 9.0
    points for standard BO (p = 0.048) and 7.3 for tiered screening (p = 0.05).
  - 651's own runs with the floor removed land where Ax and BoTorch do: 80% against Ax's 82%
    (p = 0.26), and 63% against BoTorch's 65% (p = 0.43).
  - The floor also raises the share of chosen settings on a bound where the optimum has none:
    for tiered screening, 44% with the floor against 31% without and 29% for BoTorch.
- **Tiered screening (BoTorch): same.**
  - 65% at `kappa = 1` against the stored 63% (+2.2, p = 0.14). Both sit at the ceiling of the
    4-alloy shortlist (63.5%, 651's `check/tiered_ceiling.txt`); the best starting experiment
    can sit slightly above it.
  - At 0.5 and 0 it is about 6 points lower (72% against 78%, 79% against 85%). That is not
    significant on 12 seeds.
- **BOFN with powder reuse (BoTorch): same.**
  - 91% at `kappa = 1`, against the stored 90% and 651's 89%. On matched seeds that is +1.1 points against stored (better on 14 of 20, p = 0.18) and +1.9 against 651 (p = 0.93).
  - At `kappa = 0`, on 9 seeds: 92% against the stored 87% (8 seeds), +4.9 points on 8 matched seeds (p = 0.55).
  - At `kappa = 0.5`, on 8 seeds: 95% against the stored 87% (8 seeds), +8.0 points on 8 matched seeds (p = 0.11).
- **pKGFN: different. The authors' code is the published method; the stored version isn't.**
  - From the same starting data, the authors' code atomizes powder and runs CALPHAD where the
    stored code prints.
  - After $30k on seed 0, its best tested alloy is 39% of the optimum (from 33% at the start), against 74% for the stored run and 79% for 651's at the same spend.
  - Steps taken (CALPHAD/atomize/print/test): seed 0 28/6/8/6 in 48 steps ($30.5k); seed 1 20/3/0/0 in 23 steps ($4.7k); seed 2 10/4/1/1 in 16 steps ($8.8k).
  - Neither version has a bug; they compute the value of a step differently. Re-drawing the
    authors' random numbers at the starting state (`check/pkgfn_kg_noise.py`) shows that their
    KG estimate is mostly an offset shared by every candidate. The offset varies by 0.004–0.007
    from draw to draw, while candidates differ by less than 0.0004. Dividing by cost then favors
    the $10 CALPHAD step whenever the offset comes out positive.
  - The stored code computes its expectation by quadrature (exactly zero for CALPHAD), and its
    discretization holds the step's candidates, so it prefers prints. Label the stored pKGFN as
    a hand-written variant.
  - The authors' runs cost about 5 CPU-minutes per step at the reduced search used here, and
    about 2 CPU-hours per step at their own setting. 20 seeds don't fit on this runner; the
    measured costs are below.
- **Random: identical.** The stored code, re-run, reproduces the stored runs.
- **Best tested against recommended.**
  - Ax, tiered and BOFN recommend a design within 1 point of their best tested one, except Ax
    at `kappa = 0` (53% against 57%).
  - 651's pKGFN recommends a better design than it tested (88% against 84%), as 651 found.
  - The authors' pKGFN recommendation, the posterior-mean maximizer, jumps between 0% and 77%
    of the optimum from step to step. It puts all 4 composition settings at 0 on 5 of 48 steps on seed 0, 23 of 23 steps on seed 1, 3 of 16 steps on seed 2.

## Planners

| Planner | Built from | Custom code (one line each) |
|---|---|---|
| Standard BO (`ax_standard_bo.py`) | Ax 1.4.0 `Client` with every default: 7 continuous parameters on [0, 1], one objective, the 5 starting experiments attached as completed trials | Replaying Ax's trials through `bofn_alloy.Lab` on resume, so the lab's inventory matches Ax's experiment |
| Tiered screening (`tiered_lib.py`) | Stage 1 is the stored screen (256 compositions, 4 kept). Stage 2 uses BoTorch: `SingleTaskGP` with its defaults, `fit_gpytorch_mll`, `qLogNoisyExpectedImprovement` (BoTorch's default 512 quasi-MC samples), and `optimize_acqf` with `fixed_features` for each option (20 restarts from 1,024 raw samples) | The option list (reprints of shortlisted lots, new lots of shortlisted alloys), because no built-in knows this lab's inventory. Not built in Ax: Ax counts abandoned trials as pending points, so trying every option and abandoning the rest would bias every later step. |
| BOFN with powder reuse (`bofn_reuse.py`, `network.py`) | BoTorch: one `SingleTaskGP` per node (`Standardize`, `Normalize`), `qLogExpectedImprovement` on the network posterior with a `GenericMCObjective`, `optimize_acqf` for new alloys and `optimize_acqf_mixed` for reprints. 20 restarts from 1,024 raw samples (Ax's defaults); 128 quasi-MC samples of the network per evaluation, fewer than BoTorch's default of 512, to keep a run near 15 minutes | (1) The network model, because BoTorch has no function-network model. (2) Comparing a new alloy with a reprint by log EI minus log cost, because BoTorch's cost-aware tools target multi-fidelity KG, not a choice between kinds of item. |
| pKGFN (`pkgfn_authors.py`) | The authors' acquisition, optimizer, GP network, discretization set and node choice, imported unchanged at commit `501924b` in their pinned environment | The 7 changes listed below |
| Random (`random_stored.py`) | The stored code, re-run and compared with the stored runs | None |

Recommendations, reported next to the best tested alloy:
- Standard BO: Ax's own pick, `get_best_parameterization(use_model_predictions=True)`.
- Tiered screening: the GP's best predicted tested design, which is what Ax's pick does.
- BOFN: the network's best predicted printed design, and its posterior-mean maximizer over the
  whole box.
- pKGFN: the same pair. The authors' recommendation is the posterior-mean maximizer.

## Results

How to read the tables:
- **Columns.** Each cell is the mean over seeds of the best tested alloy so far, as % of the
  optimum, with a 90% bootstrap interval.
- **Sources.**
  - "Stored": the hand-written planners' runs in `../results/`.
  - "651": issue 651's rerun with an optimized search, from `../rerun-651/results-opt/` on the
    651 branch at `a14314c1`. That rerun is still adding seeds, so its seed counts differ.
  - "Library": the runs here.
- **Spend columns.** The spend at which a planner's mean curve first reaches the $100k mean
  level of tiered screening or random search. Each source is measured against its own tiered
  screening and random search, so the reference level differs between sources.
- **Matched seeds.** Differences are library minus hand-written on the same seeds, with the
  share of seeds won and lost and a Wilcoxon signed-rank p-value.
- **Recommended designs.** Shown next to the best tested design for every planner.
  - "Model's best printed design": the best predicted design among those already printed.
  - "Posterior-mean maximizer / tool's own pick": the posterior-mean maximizer over the box
    (BOFN, pKGFN). For Ax, it is `get_best_parameterization`; for tiered screening, the GP's
    best predicted tested design.
- **The authors' pKGFN.** Its runs are unfinished, so it appears only in the per-seed table, at
  the spend each run reached.

### `kappa = 1` (optimum 0.6937; best tested alloy, % of the optimum, mean and 90% interval)

| Planner | Source | n | $25k | $50k | $100k | Spend to reach tiered's $100k level | Spend to reach random's $100k level |
|---|---|---|---|---|---|---|---|
| Standard BO | stored (hand-written) | 20 | 48% (37–60) | 63% (54–71) | 84% (79–88) | $46.5k ($33.8k–$67.5k) | $59.0k ($42.2k–$71.8k) |
| Standard BO | 651 (hand-written, optimized search) | 20 | 44% (33–56) | 59% (49–69) | 73% (63–82) | $42.2k ($25.5k–$80.0k) | $71.8k ($42.2k–> $100k) |
| Standard BO | 651 floor removed (hand-written, optimized search, no floor) | 20 | 53% (42–62) | 65% (56–74) | 80% (70–87) | $42.2k ($21.2k–$67.7k) | $59.0k ($38.0k–$88.5k) |
| Standard BO | library (Ax defaults) | 20 | 48% (37–59) | 65% (55–74) | 82% (75–89) | $46.5k ($29.5k–$67.5k) | $50.8k ($33.8k–$80.0k) |
| pKGFN | stored (hand-written) | 20 | 62% (53–70) | 70% (64–75) | 84% (81–87) | $26.5k ($17.5k–$44.2k) | $36.5k ($18.2k–$77.2k) |
| pKGFN | 651 (hand-written, optimized search) | 20 | 64% (58–70) | 72% (67–77) | 84% (81–87) | $18.5k ($8.5k–$27.8k) | $37.8k ($21.2k–$60.8k) |
| BOFN + powder reuse | stored (hand-written) | 20 | 61% (50–70) | 74% (65–82) | 90% (86–94) | $26.2k ($16.8k–$42.8k) | $38.5k ($20.8k–$59.0k) |
| BOFN + powder reuse | 651 (hand-written, optimized search) | 20 | 59% (47–70) | 76% (67–85) | 89% (82–95) | $25.0k ($12.8k–$41.5k) | $40.0k ($23.5k–$51.5k) |
| BOFN + powder reuse | library (BoTorch) | 20 | 60% (49–70) | 77% (68–85) | 91% (85–96) | $32.0k ($17.0k–$47.2k) | $38.8k ($20.8k–$53.0k) |
| Tiered screening | stored (hand-written) | 20 | 46% (38–54) | 56% (50–62) | 63% (59–66) | $99.5k ($51.0k–> $100k) | > $100k (> $100k–> $100k) |
| Tiered screening | 651 (hand-written, optimized search) | 20 | 42% (32–51) | 49% (41–57) | 58% (51–64) | $99.8k ($38.8k–> $100k) | > $100k (> $100k–> $100k) |
| Tiered screening | 651 floor removed (hand-written, optimized search, no floor) | 20 | 48% (39–56) | 57% (52–63) | 63% (59–67) | $95.8k ($44.2k–> $100k) | > $100k ($94.5k–> $100k) |
| Tiered screening | library (BoTorch) | 20 | 47% (39–54) | 54% (48–61) | 65% (62–68) | $99.2k ($78.2k–> $100k) | > $100k ($90.8k–> $100k) |
| Random | stored (hand-written) | 20 | 52% (43–60) | 61% (54–67) | 68% (65–72) | $76.0k ($29.5k–$92.8k) | $92.8k ($59.0k–> $100k) |
| Random | 651 (hand-written, optimized search) | 20 | 52% (43–61) | 61% (54–67) | 68% (65–72) | $38.0k ($8.5k–$92.8k) | $92.8k ($59.0k–> $100k) |
| Random | library (stored code, re-run) | 20 | 52% (43–61) | 61% (55–67) | 68% (65–72) | $92.8k ($46.5k–> $100k) | $92.8k ($59.0k–> $100k) |

#### `kappa = 1`: best tested design against the final recommended design ($100k, % of the optimum)

| Planner | Source | n | Best tested | Recommended: model's best printed design | Recommended: posterior-mean maximizer / tool's own pick |
|---|---|---|---|---|---|
| Standard BO | stored | 20 | 84% (n=20) | 84% (n=20) | 85% (n=20) |
| Standard BO | 651 | 20 | 73% (n=20) | 73% (n=20) | – |
| Standard BO | 651 floor removed | 20 | 80% (n=20) | 80% (n=20) | – |
| Standard BO | library | 20 | 82% (n=20) | – | 81% (n=20) |
| pKGFN | stored | 20 | 84% (n=20) | 86% (n=20) | 84% (n=20) |
| pKGFN | 651 | 20 | 84% (n=20) | 88% (n=20) | – |
| BOFN + powder reuse | stored | 20 | 90% (n=20) | 90% (n=20) | – |
| BOFN + powder reuse | 651 | 20 | 89% (n=20) | 89% (n=20) | – |
| BOFN + powder reuse | library | 20 | 91% (n=20) | 91% (n=20) | 91% (n=20) |
| Tiered screening | stored | 20 | 63% (n=20) | 63% (n=20) | 44% (n=20) |
| Tiered screening | 651 | 20 | 58% (n=20) | 58% (n=20) | – |
| Tiered screening | 651 floor removed | 20 | 63% (n=20) | 63% (n=20) | – |
| Tiered screening | library | 20 | 65% (n=20) | – | 65% (n=20) |
| Random | stored | 20 | 68% (n=20) | 68% (n=20) | 57% (n=20) |
| Random | 651 | 20 | 68% (n=20) | 68% (n=20) | – |
| Random | library | 20 | 68% (n=20) | 68% (n=20) | 57% (n=20) |

#### `kappa = 1`: library version minus hand-written version, matched seeds (points of the optimum; wins/losses; Wilcoxon p)

| Planner | Against | n | $25k | $50k | $100k |
|---|---|---|---|---|---|
| Standard BO | stored | 20 | -0.6 (35%/55%; p=0.5) | +1.8 (45%/55%; p=0.9) | -1.6 (65%/35%; p=0.78) |
| Standard BO | 651 | 20 | +3.4 (40%/40%; p=0.88) | +5.5 (70%/30%; p=0.2) | +9.0 (75%/25%; p=0.048) |
| Standard BO | 651 floor removed | 20 | -4.7 (40%/50%; p=0.25) | -0.0 (60%/40%; p=0.93) | +2.5 (65%/35%; p=0.26) |
| BOFN + powder reuse | stored | 20 | -0.8 (55%/45%; p=0.7) | +3.1 (75%/25%; p=0.18) | +1.1 (70%/30%; p=0.18) |
| BOFN + powder reuse | 651 | 20 | +1.4 (60%/40%; p=0.84) | +0.7 (65%/35%; p=0.47) | +1.9 (45%/55%; p=0.93) |
| Tiered screening | stored | 20 | +0.8 (30%/20%; p=0.58) | -1.8 (25%/35%; p=0.64) | +2.2 (40%/20%; p=0.14) |
| Tiered screening | 651 | 20 | +5.2 (40%/0%; p=0.012) | +4.7 (40%/20%; p=0.16) | +7.3 (40%/20%; p=0.05) |
| Tiered screening | 651 floor removed | 20 | -1.2 (25%/15%; p=1) | -3.3 (15%/30%; p=0.21) | +1.7 (35%/25%; p=0.43) |

#### `kappa = 1`: pKGFN per seed, best tested alloy (% of the optimum) at $25k / $50k / $100k, and at the spend the authors' run has reached

| Seed | Authors' code: spend so far | Authors' code | Stored (hand-written) | 651 (optimized search) | At that spend: authors' / stored / 651 | Authors' code: recommended (best printed / posterior-mean maximizer) | Authors' code: steps C/A/L/T |
|---|---|---|---|---|---|---|---|
| 0 | $30.5k (stopped) | 39 / – / – | 69 / 75 / 87 | 79 / 79 / 79 | 39 / 74 / 79 | 39 / 50 | 28/6/8/6 |
| 1 | $4.7k (stopped) | – / – / – | 91 / 91 / 91 | 52 / 79 / 79 | 10 / 10 / 10 | 10 / 20 | 20/3/0/0 |
| 2 | $8.8k (stopped) | – / – / – | 77 / 77 / 77 | 72 / 82 / 83 | 66 / 66 / 66 | 66 / 70 | 10/4/1/1 |

### `kappa = 0.5` (optimum 0.5307; best tested alloy, % of the optimum, mean and 90% interval)

| Planner | Source | n | $25k | $50k | $100k | Spend to reach tiered's $100k level | Spend to reach random's $100k level |
|---|---|---|---|---|---|---|---|
| Standard BO | stored (hand-written) | 12 | 41% (30–51) | 51% (42–61) | 78% (72–84) | > $100k ($80.0k–> $100k) | $54.8k ($21.2k–$71.8k) |
| Standard BO | library (Ax defaults) | 12 | 33% (20–45) | 52% (39–65) | 73% (61–84) | $92.8k ($59.0k–> $100k) | $46.5k ($25.5k–$80.0k) |
| pKGFN | stored (hand-written) | 12 | 34% (23–44) | 55% (44–65) | 66% (56–74) | > $100k (> $100k–> $100k) | $50.0k ($25.2k–> $100k) |
| BOFN + powder reuse | stored (hand-written) | 8 | 46% (34–60) | 64% (48–79) | 87% (80–92) | $88.0k ($47.2k–$99.2k) | $33.2k ($11.2k–$75.5k) |
| BOFN + powder reuse | library (BoTorch) | 8 | 47% (36–60) | 79% (72–86) | 95% (92–97) | $41.5k ($38.5k–$50.2k) | $35.8k ($14.0k–$41.2k) |
| Tiered screening | stored (hand-written) | 12 | 43% (34–52) | 60% (53–67) | 78% (75–82) | $99.0k ($80.8k–> $100k) | $37.2k ($18.8k–$64.5k) |
| Tiered screening | library (BoTorch) | 12 | 36% (27–45) | 55% (46–65) | 72% (66–78) | $99.5k ($71.1k–> $100k) | $40.2k ($28.8k–$71.2k) |
| Random | library (stored code, re-run) | 12 | 43% (30–57) | 48% (35–60) | 52% (40–63) | > $100k (> $100k–> $100k) | $97.0k ($8.5k–> $100k) |

#### `kappa = 0.5`: best tested design against the final recommended design ($100k, % of the optimum)

| Planner | Source | n | Best tested | Recommended: model's best printed design | Recommended: posterior-mean maximizer / tool's own pick |
|---|---|---|---|---|---|
| Standard BO | stored | 12 | 78% (n=12) | 78% (n=12) | – |
| Standard BO | library | 12 | 73% (n=12) | – | 72% (n=12) |
| pKGFN | stored | 12 | 66% (n=12) | 67% (n=12) | – |
| BOFN + powder reuse | stored | 8 | 87% (n=8) | 87% (n=8) | – |
| BOFN + powder reuse | library | 8 | 95% (n=8) | 95% (n=8) | 95% (n=8) |
| Tiered screening | stored | 12 | 78% (n=12) | 78% (n=12) | – |
| Tiered screening | library | 12 | 72% (n=12) | – | 72% (n=12) |
| Random | library | 12 | 52% (n=12) | 52% (n=12) | 23% (n=12) |

#### `kappa = 0.5`: library version minus hand-written version, matched seeds (points of the optimum; wins/losses; Wilcoxon p)

| Planner | Against | n | $25k | $50k | $100k |
|---|---|---|---|---|---|
| Standard BO | stored | 12 | -7.9 (50%/50%; p=0.42) | +1.2 (50%/50%; p=0.85) | -5.0 (42%/58%; p=0.42) |
| BOFN + powder reuse | stored | 8 | +0.7 (62%/38%; p=0.95) | +15.6 (62%/38%; p=0.2) | +8.0 (75%/25%; p=0.11) |
| Tiered screening | stored | 12 | -7.1 (8%/67%; p=0.055) | -5.1 (42%/50%; p=0.46) | -6.1 (42%/50%; p=0.52) |

### `kappa = 0` (optimum 0.4848; best tested alloy, % of the optimum, mean and 90% interval)

| Planner | Source | n | $25k | $50k | $100k | Spend to reach tiered's $100k level | Spend to reach random's $100k level |
|---|---|---|---|---|---|---|---|
| Standard BO | stored (hand-written) | 12 | 20% (12–29) | 34% (24–43) | 71% (63–80) | > $100k (> $100k–> $100k) | $50.8k ($29.5k–$71.8k) |
| Standard BO | 651 (hand-written, optimized search) | 4 | 24% (8–44) | 49% (38–58) | 57% (41–73) | > $100k ($50.8k–> $100k) | $38.0k ($17.0k–$50.8k) |
| Standard BO | 651 floor removed (hand-written, optimized search, no floor) | 4 | 25% (12–35) | 50% (31–72) | 74% (59–89) | > $100k ($54.8k–> $100k) | $29.5k ($21.2k–$76.0k) |
| Standard BO | library (Ax defaults) | 12 | 12% (6–18) | 34% (24–44) | 57% (47–67) | > $100k (> $100k–> $100k) | $50.8k ($29.5k–$76.2k) |
| pKGFN | stored (hand-written) | 12 | 26% (16–37) | 36% (23–50) | 57% (46–68) | > $100k (> $100k–> $100k) | $48.5k ($14.2k–$76.2k) |
| pKGFN | 651 (hand-written, optimized search) | 8 | 14% (7–20) | 40% (26–55) | 54% (38–71) | > $100k ($58.5k–> $100k) | $49.8k ($31.5k–> $100k) |
| BOFN + powder reuse | stored (hand-written) | 8 | 47% (35–59) | 69% (56–81) | 87% (73–95) | $88.5k ($62.2k–> $100k) | $11.2k ($9.8k–$44.2k) |
| BOFN + powder reuse | 651 (hand-written, optimized search) | 4 | 47% (25–72) | 61% (45–77) | 90% (79–100) | $63.2k ($20.8k–$89.2k) | $20.8k ($4.2k–$37.2k) |
| BOFN + powder reuse | library (BoTorch) | 9 | 42% (30–54) | 75% (63–86) | 92% (85–98) | $56.5k ($40.5k–$74.5k) | $15.5k ($4.2k–$33.5k) |
| Tiered screening | stored (hand-written) | 12 | 43% (35–52) | 64% (57–71) | 85% (82–88) | $99.2k ($82.8k–> $100k) | $20.2k ($13.5k–$28.8k) |
| Tiered screening | 651 (hand-written, optimized search) | 12 | 35% (27–43) | 50% (41–60) | 64% (53–75) | $97.5k ($45.0k–> $100k) | $28.5k ($20.2k–$45.0k) |
| Tiered screening | 651 floor removed (hand-written, optimized search, no floor) | 12 | 32% (26–38) | 55% (47–62) | 76% (66–84) | $98.8k ($60.8k–> $100k) | $30.2k ($23.2k–$39.5k) |
| Tiered screening | library (BoTorch) | 12 | 34% (27–40) | 63% (54–72) | 79% (70–86) | $99.8k ($52.8k–> $100k) | $27.5k ($19.2k–$38.2k) |
| Random | 651 (hand-written, optimized search) | 20 | 20% (10–29) | 25% (16–35) | 37% (29–45) | > $100k (> $100k–> $100k) | $92.8k ($33.8k–> $100k) |
| Random | library (stored code, re-run) | 12 | 23% (11–37) | 28% (15–41) | 36% (25–46) | > $100k (> $100k–> $100k) | $88.5k ($21.2k–> $100k) |

#### `kappa = 0`: best tested design against the final recommended design ($100k, % of the optimum)

| Planner | Source | n | Best tested | Recommended: model's best printed design | Recommended: posterior-mean maximizer / tool's own pick |
|---|---|---|---|---|---|
| Standard BO | stored | 12 | 71% (n=12) | 71% (n=12) | – |
| Standard BO | 651 | 4 | 57% (n=4) | 57% (n=4) | – |
| Standard BO | 651 floor removed | 4 | 74% (n=4) | 74% (n=4) | – |
| Standard BO | library | 12 | 57% (n=12) | – | 53% (n=12) |
| pKGFN | stored | 12 | 57% (n=12) | 57% (n=12) | – |
| pKGFN | 651 | 8 | 54% (n=8) | 56% (n=8) | – |
| BOFN + powder reuse | stored | 8 | 87% (n=8) | 87% (n=8) | – |
| BOFN + powder reuse | 651 | 4 | 90% (n=4) | 90% (n=4) | – |
| BOFN + powder reuse | library | 9 | 92% (n=9) | 92% (n=9) | 90% (n=9) |
| Tiered screening | stored | 12 | 85% (n=12) | 85% (n=12) | – |
| Tiered screening | 651 | 12 | 64% (n=12) | 64% (n=12) | – |
| Tiered screening | 651 floor removed | 12 | 76% (n=12) | 76% (n=12) | – |
| Tiered screening | library | 12 | 79% (n=12) | – | 78% (n=12) |
| Random | 651 | 20 | 37% (n=20) | 37% (n=20) | – |
| Random | library | 12 | 36% (n=12) | 36% (n=12) | 20% (n=12) |

#### `kappa = 0`: library version minus hand-written version, matched seeds (points of the optimum; wins/losses; Wilcoxon p)

| Planner | Against | n | $25k | $50k | $100k |
|---|---|---|---|---|---|
| Standard BO | stored | 12 | -7.3 (25%/50%; p=0.25) | -0.4 (50%/50%; p=0.91) | -14.3 (8%/92%; p=0.021) |
| Standard BO | 651 | 4 | -13.1 (0%/75%; p=0.25) | -21.1 (25%/75%; p=0.25) | +11.6 (75%/25%; p=0.38) |
| Standard BO | 651 floor removed | 4 | -14.3 (0%/50%; p=0.5) | -22.9 (25%/75%; p=0.25) | -4.9 (50%/50%; p=0.62) |
| BOFN + powder reuse | stored | 8 | -4.8 (50%/50%; p=0.84) | +5.6 (75%/25%; p=0.46) | +4.9 (75%/25%; p=0.55) |
| BOFN + powder reuse | 651 | 4 | +2.2 (75%/25%; p=0.88) | +28.9 (100%/0%; p=0.12) | +6.7 (50%/50%; p=0.62) |
| Tiered screening | stored | 12 | -9.6 (42%/50%; p=0.21) | -0.4 (58%/42%; p=0.85) | -6.6 (42%/58%; p=0.38) |
| Tiered screening | 651 | 12 | -1.0 (25%/58%; p=0.62) | +13.4 (75%/17%; p=0.12) | +14.7 (50%/42%; p=0.17) |
| Tiered screening | 651 floor removed | 12 | +1.2 (25%/33%; p=0.94) | +8.6 (67%/17%; p=0.084) | +2.8 (42%/50%; p=0.9) |

## How often the library planners pick a bound

Each purchase counts the settings the planner chose in it:
- all 7 for a new alloy;
- the atomizer setting, power and speed for a new lot of a shortlisted alloy (tiered screening);
- power and speed for a reprint;
- for the authors' pKGFN, the free part of the chosen node input.

A setting is on a bound if it is within 1e-6 of 0 or 1.

The optimum itself has 3 of its 7 settings on a bound at every `kappa`: Sc at 0, scan speed at
0, and Zr at 1 (at 0 for `kappa = 0`). So a planner that has found it picks a bound on most
purchases. The table splits the bound picks into:
- the optimum's bound: the same setting on the same bound as the optimum;
- another bound: every other setting on a bound.

Sources: `check/bound_coords.py`, `out/bound_coords.md`. 651's rows come from its saved states
on its branch at `a14314c1`, the latest per run, so about the first 20 purchases of each run.

| Planner | `kappa` | purchases | purchases with a setting on a bound | chosen settings on the optimum's bound | chosen settings on another bound | purchases with a setting on another bound | new alloys at a pure corner |
|---|---|---|---|---|---|---|---|
| Standard BO (Ax defaults) | 1 | 460 | 75% | 11% | 16% | 59% | 12 of 460 |
| Tiered screening (BoTorch) | 1 | 502 | 63% | 11% | 29% | 49% | – |
| BOFN + powder reuse (BoTorch) | 1 | 589 | 62% | 18% | 10% | 28% | 0 of 254 |
| Standard BO (651, `TinyGP` with its 0.25 floor) | 1 | 400 | 83% | 12% | 21% | 65% | 16 of 368 |
| Standard BO (651, floor removed) | 1 | 400 | 76% | 10% | 16% | 60% | 2 of 386 |
| Tiered screening (651, with the floor) | 1 | 495 | 81% | 13% | 44% | 69% | – |
| Tiered screening (651, floor removed) | 1 | 455 | 64% | 11% | 31% | 53% | – |
| BOFN + powder reuse (651, with the floor) | 1 | 540 | 63% | 18% | 11% | 32% | 0 of 254 |
| pKGFN (651; builds only, each with the settings chosen for it) | 1 | 734 | 6% | 2% | 1% | 3% | 0 of 62 |
| pKGFN (authors' code, runs so far; every node input) | 1 | 80 | 18% | 5% | 1% | 2% | – |
| Standard BO (Ax defaults) | 0.5 | 276 | 84% | 12% | 28% | 68% | 26 of 276 |
| Tiered screening (BoTorch) | 0.5 | 308 | 66% | 10% | 33% | 53% | – |
| BOFN + powder reuse (BoTorch) | 0.5 | 247 | 52% | 15% | 14% | 38% | 1 of 82 |
| Standard BO (Ax defaults) | 0 | 276 | 88% | 20% | 31% | 78% | 49 of 276 |
| Tiered screening (BoTorch) | 0 | 303 | 75% | 16% | 31% | 57% | – |
| BOFN + powder reuse (BoTorch) | 0 | 275 | 61% | 21% | 11% | 30% | 0 of 97 |
| Standard BO (651, `TinyGP` with its 0.25 floor) | 0 | 80 | 100% | 26% | 41% | 95% | 8 of 66 |
| Standard BO (651, floor removed) | 0 | 80 | 84% | 14% | 17% | 70% | 0 of 76 |
| Tiered screening (651, with the floor) | 0 | 298 | 89% | 17% | 44% | 76% | – |
| Tiered screening (651, floor removed) | 0 | 288 | 68% | 12% | 32% | 58% | – |
| BOFN + powder reuse (651, with the floor) | 0 | 115 | 65% | 25% | 14% | 42% | 0 of 47 |
| pKGFN (651; builds only, each with the settings chosen for it) | 0 | 290 | 10% | 2% | 3% | 6% | 0 of 20 |

- **At `kappa = 1`, Ax and BoTorch pick other bounds no more often than 651 without the floor.**
  The share of chosen settings on another bound is:
  - standard BO: 16% for Ax, against 21% for 651 with the floor and 16% without;
  - tiered screening: 29% for BoTorch, against 44% and 31%;
  - BOFN: 10% for BoTorch, against 11% for 651.
- **At `kappa` 0.5 and 0, Ax goes to the corners.** Its new alloys at a pure corner (all 7
  settings on a bound) are 3% at `kappa = 1`, 9% at 0.5 and 18% at 0.
  - At `kappa = 0` that is more than 651's standard BO, with the floor (8 of 66) or without it
    (0 of 76).
  - Ax tested the all-zero design in 3 of its 12 runs at `kappa = 0`.
  - This is where Ax trails the stored planner (short answer).
- **BoTorch's BOFN never chose a pure corner.** Its bound picks lean toward the optimum's bounds
  (18% against 10% on other bounds).

## pKGFN from the authors' code

- **Source and license:** `frazier-lab/partial_kgfn` at commit `501924b9568f834920e9e5502135107d3be85a02`
  (2025-06-21), MIT License, "Copyright (c) 2024 frazier-lab". MIT allows use and modification
  with the notice kept. Nothing from their repository is copied here: the adapter imports it from
  a checkout, and the two-line patch is in `upstream.patch`.
- **Environment:** their pinned versions (`pKGFN_env.yml`: Python 3.9, BoTorch 0.8.4,
  GPyTorch 1.10, NumPy 1.23.5, SciPy 1.10.1), with torch 2.0.1 (CPU). The full list is in
  `requirements/pkgfn-requirements.txt`.

**Every change** (also listed in the docstring of `pkgfn_authors.py`):

1. **The problem.** The alloy network's DAG, node groups, inputs and costs, written as one
   `SyntheticTestFunction` like the authors' own test problems.
2. **The starting data, budget and scoring of the stored runs.** The authors' `run_one_trial`
   starts from Sobol designs and keeps no physical inventory.
3. **The objective needs X.** It subtracts the known critical-mineral burden of the composition.
   The authors' acquisition and Thompson sampler call the objective without X, so
   `upstream.patch` passes X in those two places.
4. **Which parent outputs may be combined.** With `impose_assump=True` the authors combine every
   observed output of every parent group. Here outputs come bundled in physical items: a
   composition's CALPHAD result, a powder lot, an untested build. `available_parent_outputs`
   replaces their `retrieve_available_evaluations` with that inventory. When a node has no
   available input (no untested build yet), it returns an empty table, so their own "no valid
   input" branch handles it. Their code checks for `None` only after calling `.to()`, so it
   crashes as shipped in that case (first attempt:
   `logs/pkgfn_ref_k1_s0.crash-none-check.proc.log`).
5. **Running the chosen node input through `bofn_alloy.Lab`.** The lab enforces the physical
   rules and the costs.
6. **Memory only: raw samples are scored in chunks of 4.** The authors score all 700 raw
   samples at once. On this network that needs more than 4 GB, and the runner's 16 GB has to
   hold several processes. A candidate's value doesn't depend on the chunk it is scored in.
7. **Search effort, cut and measured.** The authors use 10·d = 70 restarts from 100·d = 700 raw
   samples for every node input and every Thompson-sample maximizer, one restart at a time. The
   runs here use 2 restarts from 16 raw samples for the KG searches and 10 restarts from 100 for
   the Thompson-sample maximizers. The acquisition, discretization set, node choice and
   posterior-mean maximizer are unchanged. `check/bench_pkgfn_search.py` measured both settings
   on the same acquisition, at the starting data of `kappa = 1`, seed 0
   (`out/bench_pkgfn_k1s0.json`):

   | Search | Authors' setting (70 restarts / 700 raw) | 2 restarts / 16 raw |
   |---|---|---|
   | Composition node | 1,022 s, KG 0.002849 | 8.4 s, KG 0.002830 (99.3%) |
   | Atomize node, first composition | 111 s, KG 0.0041341 | 3.4 s, KG 0.0041341 |
   | Print node, first lot | 352 s | not measured: the benchmark was killed by its memory cap |
   | 10 Thompson-sample maximizers plus local points | 221 s | – |

**How it behaves here, and why.** From the same starting data, the two versions start
differently:

| Version | First steps (seed 0) | First steps (seed 1) | All 20 seeds |
|---|---|---|---|
| Authors' code | atomize ×4, then mostly CALPHAD | CALPHAD ×6, atomize, CALPHAD … | (seeds 0–2 only; step counts in the short answer) |
| Stored | print first; 1 test in the first 3 steps, 3 in the first 10 | print ×3, atomize, test … | prints first on 19 of 20 seeds; 37 CALPHAD steps out of 997 |
| 651 | print, test, print, print, test … | print, test, print, test … | prints first on 18 of 20 seeds; 484 CALPHAD steps out of 1,491 |

At that same starting state, the KG values the stored code computes
(`policies.run_pkgfn(..., verbose=True)`) are:
- seed 0: CALPHAD 6e-17, atomize 1.1e-4, print 8.0e-3;
- seed 1: CALPHAD 3e-17, atomize 3e-7, print 1.1e-3.

The authors' code at that state gives (KG, before dividing by cost):
- seed 0: CALPHAD −1.4e-3, atomize +6.1e-3, print −3.3e-4;
- seed 1: CALPHAD +1.4e-2, atomize +9.3e-3, print +6.9e-3.

`check/pkgfn_kg_noise.py` rebuilds the authors' acquisition at that state and re-draws only its
random numbers 20 times (`out/pkgfn_kg_noise_k1_s*.json`):
- **The estimate is mostly a shared offset.** Almost all of it is the same for every candidate:
  the maximum over the 21 discretization points of 64-sample posterior means, minus the current
  value.
  - That offset averages 0.0016 (seed 0) and 0.0073 (seed 1), with a spread of 0.0036 and 0.0065
    from draw to draw.
  - Across 16–17 compositions and every existing lot, the candidate-dependent part is at most
    about 0.0004.
- **Dividing by cost then decides the step.** A positive draw gives the $10 CALPHAD step about
  250 times the per-dollar value of the same draw for a $2,500 print. So the step choice
  follows that shared, mostly positive offset divided by cost, not the value of the candidate.
- **Why the authors' test problems don't show this.** Their cost ratios (1 to 49 at most) are
  much narrower than this network's 1 to 250.
- **Why the stored code differs.** It uses quadrature fantasies, which give an exact zero for
  CALPHAD. Its discretization is 48 anchor points plus every candidate design of the step
  (`policies.py`, line 342). The design a print would test is therefore one of the points whose
  value it can raise. In the authors' set (10 Thompson-sample maximizers, 10 points near the
  posterior-mean maximizer, and the maximizer itself), it usually isn't.

**What it costs.** Measured on this runner, each run on one thread and sharing 2 physical
cores with 3 other runs:

| | Seed 0 | Seed 1 | Seed 2 |
|---|---|---|---|
| Steps, spend | 48 steps, $30.5k (stopped) | 23 steps, $4.7k (stopped) | 16 steps, $8.8k (stopped) |
| Wall time; CPU time | 4 h 16 min; 4.0 CPU-hours | 1 h 58 min | 1 h 33 min; 1.6 CPU-hours |
| Seconds per step | 210–454, mean 320 | 197–930, mean 308 | 273–416, mean 348 |
| Spend per step | $635 | $204 | $550 |
| Peak memory | 3.4 GB | not recorded | 2.8 GB |

Seed 1 was stopped at 12:00 to free memory for BOFN. Peak memory grows with the inventory (seed 0 3.4 GB, seed 2 2.8 GB), so a full run needs about 4–5 GB.

- **Reduced search (as run here).** About 326 s per step on one thread (CPU time is about 90% of it). Reaching $100k takes about
  157 to 489 steps at the spend per step seen so far, so 14–44 CPU-hours per run. It is more if the
  steps keep slowing as the inventory grows.
  - All 60 runs (20 seeds × 3 `kappa` values) need about 850–2,700 CPU-hours.
  - On a cluster with one core and 4 GB per run, that is a day or two.
  - This runner fits two such runs at a time next to anything else.
- **The authors' own search (change 7 undone).** At the starting data, one step costs about
  7,100 CPU-s: Thompson-sample maximizers 221 s, composition node 1,022 s, 37 compositions ×
  111 s for the atomize node, and 5 lots × 352 s for the print node.
  - Each CALPHAD step adds a composition and each atomize step adds a lot, so later steps cost
    more.
  - That is at least 310–970 CPU-hours per run, and at least 19,000–58,000 CPU-hours for 60 runs.
- **For comparison:** the paper reports 100–510 s per pKGFN step on 8 cores for its own
  problems (Appendix F, arXiv 2311.02146v2).

**Reproducing one of the authors' examples (GPs-1).** The authors' `run_one_trial` with their
settings, on their GPs-1 problem: `repro/repro_gps1.py`, with the summary in
`repro/gps1_summary.md` and their result files in `repro/results/`.
- The setup: two nodes drawn from GP priors, costs 1 and 49, a 1-D input.
- The paper (Buathong et al., ICML 2024, Appendix D.7) runs GPs-1 to a budget of 700 over 30
  replications and reports pKGFN as performing comparably to the baselines there.
- Here, for time, the budget is the runner's default of 200, with 3 pKGFN trials and 10 each for
  EIFN and Random. Cells are the mean ± standard error over trials.

| Method | trials | metric | cost 50 | cost 100 | cost 150 | cost 200 | node evaluations (node 1, node 2) | seconds per run |
|---|---|---|---|---|---|---|---|---|
| EIFN | 10 | regret of the recommended design | 0.664 ± 0.148 | 0.577 ± 0.124 | 0.526 ± 0.130 | 0.500 ± 0.195 | 4, 4 | 4 |
| EIFN | 10 | regret of the best observed design | 0.695 ± 0.156 | 0.532 ± 0.144 | 0.517 ± 0.138 | 0.454 ± 0.147 | 4, 4 | 4 |
| Random | 10 | regret of the recommended design | 0.815 ± 0.115 | 0.882 ± 0.142 | 0.755 ± 0.179 | 0.576 ± 0.142 | 4, 4 | 0 |
| Random | 10 | regret of the best observed design | 0.767 ± 0.169 | 0.767 ± 0.169 | 0.671 ± 0.173 | 0.671 ± 0.173 | 4, 4 | 0 |
| pKGFN | 3 | regret of the recommended design | 1.094 ± 0.501 | 0.962 ± 0.149 | 0.600 ± 0.359 | 0.452 ± 0.401 | 53, 3 | 1224 |
| pKGFN | 3 | regret of the best observed design | 1.068 ± 0.518 | 0.747 ± 0.335 | 0.733 ± 0.324 | 0.689 ± 0.364 | 53, 3 | 1224 |

Per trial (0, 1, 2), the regret of the recommended design at cost 200 is:
- pKGFN: 0.000, 1.252, 0.105;
- EIFN: 0.231, 1.814, 0.024;
- Random: 0.180, 0.088, 0.136.

So the code runs as the authors describe and pKGFN lands where the baselines do, as the paper
reports for GPs-1. Two things in their repository don't work as shipped:
- Their GPs-1 runner hard-codes `impose_assump=False`, and in that mode pKGFN needs
  `parent_bounds`, which GPs-1 sets to `None` (TypeError). The reproduction uses
  `impose_assump=True`, the mode the alloy network needs.
- The optimum written in `GPs1.py` (−0.984 at x = 0.459) is the same number as in `GPs2.py`
  and doesn't match the function the pinned versions build: the grid maximum is 1.511 at
  x = −0.880. Regret is measured against the grid maximum. (`GPs2` can't be built as shipped: a
  ragged tensor in its constructor.)

## Ax's choices and the package versions

Every Ax run used the generation strategy `Center+Sobol+MBM:fast`. After the 5 attached
starting experiments, it generated one Sobol trial (all 44 runs), then model-based trials:
- model: `SingleTaskGP` with an RBF kernel and BoTorch's default priors, `GaussianLikelihood`
  with inferred noise (about 0.0065 at the first model-based step), and no BoTorch-level
  transforms;
- Ax adapter transforms: FillMissingParameters, Cast, MapKeyToFloat, RemoveFixed,
  ChoiceToNumericChoice, OneHot, Log, Logit, Derelativize, Winsorize, BilogY, StandardizeY;
- acquisition: `qLogNoisyExpectedImprovement`, optimized with Ax's defaults (20 restarts from
  1,024 raw samples);
- recommendation: `get_best_parameterization(use_model_predictions=True)`.

Each run's JSON records these choices (`ax_choices_first_mbm`, `ax_choices_last`, `ax_nodes`).
Versions: Python 3.14.4, torch 2.16.0+cpu, BoTorch 0.19.0, GPyTorch 1.15.2, linear_operator
0.6.2, Ax 1.4.0, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2. The full list is in
`requirements/libref-requirements.txt`.

## Which planners to keep, and which hand-written code to delete

**Keep, as the reference planners from now on:**
- **Standard BO: `ax_standard_bo.py`** (Ax defaults). It matches the stored planner at
  `kappa = 1` and 0.5. At `kappa = 0` it trails it, because of its box-wide search (see the
  short answer). That is how Ax behaves for anyone who uses its defaults, so it is the fair
  baseline; quote the stored number next to it at `kappa = 0`.
- **Tiered screening: `tiered_lib.py`** (BoTorch). It matches the stored planner at
  `kappa = 1`, where both sit at the shortlist's ceiling. At `kappa = 0` and 0.5 it is about
  6 points lower, which is not significant on 12 seeds.
- **BOFN with powder reuse: `bofn_reuse.py` and `network.py`** (BoTorch). It matches the
  stored planner and 651's at `kappa = 1`.
- **Random: the stored code** (`policies.run("random", …)`). The re-run is identical.
- **pKGFN: the authors' code through `pkgfn_authors.py`.** It is the method as published.
  Finishing its runs needs a cluster (below). Until they exist, label the stored pKGFN numbers
  as a hand-written approximation that behaves differently: it prints existing powders first
  and rarely runs CALPHAD (37 of its 997 steps over 20 seeds).

**Delete once the library planners replace them in the main README:**

| Hand-written code | Lines | Replaced by |
|---|---|---|
| `TinyGP` in `../bofn_alloy.py` | 113–156 | BoTorch `SingleTaskGP` (Ax, tiered) |
| `Network` in `../bofn_alloy.py` (node GPs, network samples, KG) | 253–325 | `network.py` (BOFN), the authors' `GaussianProcessNetwork` (pKGFN) |
| `eps_for`, `network_ei_pool`, `expected_improvement` in `../policies.py` | 67–71, 112–125 | `qLogExpectedImprovement`, `LogExpectedImprovement` |
| The standard BO, tiered and BOFN-with-reuse branches of `run_full_policy` in `../policies.py` | 140–239 | `ax_standard_bo.py`, `tiered_lib.py`, `bofn_reuse.py` |
| `run_pkgfn` in `../policies.py` | 240–410 | `pkgfn_authors.py`, once its runs are done |
| `../rerun-651/policies_opt.py` and `../rerun-651/netacq.py` | all (855) | the library planners |

Keep the benchmark itself: `AlloyTruth`, `Data`, `Lab`, `design_of_build`, `sobol` and
`local_perturb` in `../bofn_alloy.py`; `initial_data`, `calphad_shortlist` and the random branch
in `../policies.py`; and `../analyze.py`. One dependency must move first: `policies.recommend`
and `Recorder` score every stored planner's recommendation with the hand-written `Network`.
Switch them to `network.py` before deleting `Network`.

The stored variants without a library version here can't go until one exists:
- full-pipeline BOFN (`eifn`): `bofn_reuse.py` with the reuse option switched off;
- `tiered_naive`, `pkgfn_free` and `pkgfn_la`.

## How the runs were made

- **Isolation.** Every run is its own process under a hard memory cap
  (`systemd-run --scope -p MemoryMax=… -p MemorySwapMax=0`), so a process that outgrows its cap
  is killed alone and the runner survives. The caps add up to at most about 11.5 GB of the
  runner's 15.6 GB. Every process uses one thread.
  - Measured peaks: Ax 0.57 GB, tiered 0.55 GB, BOFN 0.65 GB, random 0.57 GB. pKGFN reached
    3.4 GB after 48 steps (seed 0) and grows with the inventory. Its cap is 3.5 GB.
    - Seed 0's cap was raised to 4 GB at 12:31 UTC and to 4.5 GB at 13:22.
    - Seed 2's cap was set to 3 GB.
    - The total stayed under 11.7 GB.
  - Mean time per run on this runner, sharing 4 vCPUs: Ax 36 s, tiered 2 min, BOFN 15 min,
    random 19 s.
  - Two capped processes were killed and nothing else was affected: the pKGFN search benchmark
    (10 restarts optimized jointly need about 2.6 GB) and a first GPs-1 pKGFN attempt at a
    1.5 GB cap.
- **Resuming.** Every planner saves its state after every step (`ckpt/`) and its fitted models
  every 5 steps (`model_itNNN.pt`), so it resumes where it stopped. `run_queue.py` runs the
  queue files, and `python common.py <planner> <kappa> <seed>` runs one cell.
- **Logs.** Each cell has a log (`logs/<planner>_k<kappa>_s<seed>.log`) and its
  `/usr/bin/time -v` output (`.proc.log`).

## What didn't fit, and how to finish it

- **pKGFN from the authors' code (priority 1).** Three partial runs at `kappa = 1`: seed 0 to $30.5k (48 steps), seed 1 to $4.7k (23 steps), seed 2 to $8.8k (16 steps).
  All other runs at `kappa = 1`, and every run at 0 and 0.5, are still to do. The cost is above;
  each run resumes from its saved state.
- **BOFN with powder reuse at `kappa` = 0 and 0.5.** All the stored seeds (0–7) are done at both values, and seed 8 at `kappa = 0`. Not run: seeds 9–11 at `kappa = 0` and seeds 8–11 at `kappa = 0.5`. Only the 12-seed planners have those seeds, so they are optional. About 15 minutes per run on
  one thread.
- **Standard BO, tiered screening and random search at `kappa` = 0 and 0.5, seeds 12–19.** The
  stored runs have only seeds 0–11 there, so these add no matched pairs. All three take about
  3 minutes per seed. They are commented out in `queue_c.txt`.
- **No library version yet:** full-pipeline BOFN without reuse (`eifn`), `tiered_naive`,
  `pkgfn_free` and `pkgfn_la`.

**Setup** (from the repository root):

```bash
# library planners (Ax, BoTorch): Python 3.14
uv venv -p 3.14 /tmp/libref-venv
uv pip install --python /tmp/libref-venv/bin/python -r benchmarks/bofn-prelim/library-reference/requirements/libref-requirements.txt \
    --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu
# the authors' pKGFN: their pinned environment and their code at commit 501924b, plus upstream.patch
uv venv -p 3.9 /tmp/pkgfn-venv
uv pip install --python /tmp/pkgfn-venv/bin/python -r benchmarks/bofn-prelim/library-reference/requirements/pkgfn-requirements.txt \
    --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu
git clone https://github.com/frazier-lab/partial_kgfn /tmp/upstream/partial_kgfn
git -C /tmp/upstream/partial_kgfn checkout 501924b9568f834920e9e5502135107d3be85a02
git -C /tmp/upstream/partial_kgfn apply "$PWD/benchmarks/bofn-prelim/library-reference/upstream.patch"
```

**Run or resume one cell** (each resumes from its own `ckpt/` state; one thread per process):

```bash
cd benchmarks/bofn-prelim/library-reference
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
# pKGFN at the search effort used here (change 7); PKGFN_SRC points at the patched checkout
export PKGFN_SRC=/tmp/upstream/partial_kgfn PKGFN_EFFORT=reduced PKGFN_KG_RESTARTS=2 PKGFN_KG_RAW=16 \
       PKGFN_TS_RESTARTS=10 PKGFN_TS_RAW=100 PKGFN_INIT_CHUNK=4
/tmp/pkgfn-venv/bin/python common.py pkgfn_ref 1 0      # resumes seed 0 from ckpt/k1/pkgfn_ref_s0/latest.pt
/tmp/libref-venv/bin/python common.py bofn_reuse_lib 0.5 3
# or a whole queue, each cell under its own memory cap (needs sudo for systemd-run)
/tmp/libref-venv/bin/python run_queue.py queue_p.txt --slots 2 --total-gb 7
```

On a cluster, give each cell one core and about 4 GB (pKGFN) or 1–2 GB (the rest), for
example a job array over the lines of a queue file, with
`common.py $(sed -n "${SLURM_ARRAY_TASK_ID}p" queue_p.txt)`.

## Files

| File | What it is |
|---|---|
| `common.py` | Shared starting data, run records, bound counting and the resumable cell runner |
| `ax_standard_bo.py`, `tiered_lib.py`, `bofn_reuse.py`, `network.py`, `pkgfn_authors.py`, `random_stored.py` | The planners |
| `upstream.patch` | The two-line patch to the authors' code (change 3) |
| `run_queue.py`, `queue*.txt` | Capped process queue and the cells it ran |
| `analysis.py` | Tables (best tested, spend to reach a level, recommendations, paired tests, pKGFN per seed); `out/tables.md` |
| `check/` | pKGFN search benchmark (`bench_pkgfn_search.py`), noise check of the authors' KG estimate (`pkgfn_kg_noise.py`), standard BO on the stored candidate list (`ei_on_stored_list.py`), bound counts for every planner (`bound_coords.py`), rows of unfinished pKGFN runs (`dump_pkgfn_partial.py`) |
| `repro/` | GPs-1 reproduction with the authors' code |
| `requirements/` | Frozen package lists of both environments |
| `results/`, `ckpt/`, `logs/`, `out/` | Run results, saved states and models, logs, check outputs |

These files were first written in run 51750159689, which ran out of memory before pushing
anything. They were recovered from that run's log and finished in run 51759607811.
