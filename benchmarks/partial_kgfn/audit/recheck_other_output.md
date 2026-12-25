Independent recheck of AUDIT.md findings 8 and 12 and six of its smaller points, recomputed from the raw result files to try to disprove them; written by `audit/recheck_other.py`.

Statistics: final regret floored at 1e-06, log10, paired by seed; percentile bootstrap 95% intervals (10,000 resamples) and two-sided sign-flip p (100,000 flips), both with fixed seeds. Factors are ratios of geometric means.

## A. Finding 8: pKGFN against EIFN at equal cost on Manu

Files: `orc/results/step3/{eifn,pkgfn,pkgfn_rec}/q1/pending*_seed{0..47}.json` and `orc/results/step3_hd8/` (the 20-input Manu, seeds 0-23). pKGFN's score is `pkgfn_rec`'s `regret` (the refined posterior-mean maximizer); EIFN's is `regret_best_observed` or `regret_recommended`.

### A1. Same seeds, starting state and budget

- 48 seeds in every arm. The step-0 record (cost 560, the recommendation of the shared initial fit, f* = 1.2417) is identical in the two families on 48 of 48 seeds, so the design and the initial fit are shared. Settings that differ between the two files: `batches`, `family`, `wilson`.
- EIFN (steps, final cost): {(24, 2240): 48}. pKGFN is scored at the last state with cost <= 2240: cost 2205 to 2240, median 2235, exactly 2240 on 17 of 48 seeds. Its runs end at 2240 to 2280 (31 of 48 past the budget; the state past it is not scored). pKGFN is scored up to 35 short, 2% of the 1,680 spent after the design.
- `pkgfn_rec` reproduces the run's own grid recommendation at 7 of 7 checkpoints on 48 of 48 seeds. Final-node evaluations pKGFN (a) completed after the design, at the scored state: 12 to 18, median 15 (quoted: a median of 15); EIFN completed 24.

### A2. The end of the budget (cost 2240)

pKGFN (a), refined recommendation: geometric mean 3.57e-04 (quoted 3.57e-4); smallest regret 2.47e-05, largest 5.16e-04.

| EIFN arm and score | geometric mean | pKGFN minus EIFN, d | factor | p | pKGFN better | median d | regrets under 1e-6 | quoted in finding 8 |
|---|---|---|---|---|---|---|---|---|
| EIFN (a), default starts, best evaluated point | 2.85e-05 | +1.10 [+0.84, +1.34] | 12.5x | < 0.001 | 8 of 48 | +1.33 | 0 | 2.85e-5; +1.10 [+0.84, +1.34], 12.5x; 8 of 48 |
| EIFN (a), default starts, its recommendation | 3.19e-05 | +1.05 [+0.79, +1.29] | 11.2x | < 0.001 | 8 of 48 | +1.23 | 0 | 3.19e-5; +1.05 [+0.79, +1.29], 11.2x; 8 of 48 |
| EIFN (a), local starts, best evaluated point | 2.97e-05 | +1.08 [+0.73, +1.40] | 12.0x | < 0.001 | 9 of 48 | +1.45 | 1 | 2.97e-5; +1.08 [+0.72, +1.40], 12.0x; 9 of 48 |
| EIFN (a), local starts, its recommendation | 4.12e-05 | +0.94 [+0.61, +1.23] | 8.7x | < 0.001 | 9 of 48 | +1.34 | 0 | not in the audit |

- **Not driven by a few seeds.** Median d +1.33 (21x); mean without the 2 largest and 2 smallest +1.15 (14.2x), without 5 and 5 +1.22 (16.4x), without the 5 largest +0.98 (9.5x). Ratio of median regrets 31x (5.14e-04 against 1.65e-05). The 8 seeds where pKGFN is better pull the mean down: d runs from -1.46 to +2.49.
- **The arithmetic mean goes the other way.** Mean regret 4.02e-04 (pKGFN) against 6.64e-04 (EIFN): pKGFN's largest final regret is 5.16e-04, EIFN's is 1.49e-02. Seeds ending above 1e-3: 0 (pKGFN), 2 (EIFN); EIFN ends above pKGFN's corner-point regret (5.14e-4) on 7 seeds.
- **EIFN's `regret_recommended` is not the rule pKGFN is scored by.** It is the best of 1,024 Sobol points and EIFN's own evaluated points by posterior mean (`mcmc_batch.py:345`), with no L-BFGS-B step. At 2240 it is the best evaluated point on 29 of 48 seeds and a worse point on 19; it is never better. A refined recommendation from EIFN's models is not in the files.
- "No regret in this comparison is under the 1e-6 floor" holds for the default-starts rows; the local-starts row has 1 (smallest 7.94e-07; unfloored d differs in the third decimal).

### A3. What the score alone is worth, at the shared starting state (cost 560, the same models)

Refined recommendation 0.226, EIFN's recorded recommendation 0.250, best evaluated point 0.408. Refined minus recorded recommendation -0.04 [-0.16, +0.05]; refined minus best evaluated -0.26 [-0.39, -0.15] (1.8x ahead) with no difference in data.

### A4. By cost, with the same node model on both sides

d = log10 regret (pKGFN, refined) - log10 regret (EIFN, best evaluated point), at pKGFN's last state within the cost. Negative: pKGFN ahead.

**Manu, 4 inputs, (a) on both sides** (48 seeds)

| cost | pKGFN | EIFN | d | factor | p | pKGFN better |
|---|---|---|---|---|---|---|
| 840 | 1.86e-03 | 6.82e-02 | -1.56 [-1.81, -1.32] | 36.6x ahead | < 0.001 | 45 of 48 |
| 1120 | 5.12e-04 | 1.45e-02 | -1.45 [-1.69, -1.21] | 28.4x ahead | < 0.001 | 46 of 48 |
| 1400 | 4.34e-04 | 3.64e-03 | -0.92 [-1.20, -0.65] | 8.4x ahead | < 0.001 | 40 of 48 |
| 1680 | 4.07e-04 | 5.35e-04 | -0.12 [-0.40, +0.16] | 1.3x ahead | 0.41 | 26 of 48 |
| 1960 | 3.64e-04 | 1.04e-04 | +0.54 [+0.27, +0.81] | 3.5x behind | < 0.001 | 14 of 48 |
| 2240 | 3.57e-04 | 2.85e-05 | +1.10 [+0.84, +1.34] | 12.5x behind | < 0.001 | 8 of 48 |
| 2240, EIFN by its recommendation | 3.57e-04 | 3.19e-05 | +1.05 [+0.79, +1.29] | 11.2x behind | < 0.001 | 8 of 48 |

**Manu, 4 inputs, (d) on both sides** (48 seeds)

| cost | pKGFN | EIFN | d | factor | p | pKGFN better |
|---|---|---|---|---|---|---|
| 840 | 2.58e-03 | 6.78e-02 | -1.42 [-1.64, -1.20] | 26.2x ahead | < 0.001 | 45 of 48 |
| 1120 | 6.72e-04 | 1.29e-02 | -1.28 [-1.51, -1.04] | 19.2x ahead | < 0.001 | 46 of 48 |
| 1400 | 4.92e-04 | 2.45e-03 | -0.70 [-0.94, -0.46] | 5.0x ahead | < 0.001 | 41 of 48 |
| 1680 | 4.27e-04 | 3.30e-04 | +0.11 [-0.18, +0.42] | 1.3x behind | 0.47 | 25 of 48 |
| 1960 | 3.94e-04 | 6.26e-05 | +0.80 [+0.50, +1.08] | 6.3x behind | < 0.001 | 14 of 48 |
| 2240 | 3.84e-04 | 2.88e-05 | +1.13 [+0.82, +1.41] | 13.3x behind | < 0.001 | 11 of 48 |
| 2240, EIFN by its recommendation | 3.84e-04 | 3.51e-05 | +1.04 [+0.75, +1.30] | 10.9x behind | < 0.001 | 11 of 48 |

**Manu, 4 inputs, MAP on both sides** (48 seeds)

| cost | pKGFN | EIFN | d | factor | p | pKGFN better |
|---|---|---|---|---|---|---|
| 840 | 3.99e-02 | 3.67e-02 | +0.04 [-0.26, +0.36] | 1.1x behind | 0.82 | 24 of 48 |
| 1120 | 1.35e-02 | 5.11e-03 | +0.42 [+0.08, +0.76] | 2.6x behind | 0.020 | 12 of 48 |
| 1400 | 5.97e-03 | 5.23e-04 | +1.06 [+0.67, +1.44] | 11.4x behind | < 0.001 | 15 of 48 |
| 1680 | 2.08e-03 | 1.48e-04 | +1.15 [+0.79, +1.52] | 14.0x behind | < 0.001 | 10 of 48 |
| 1960 | 8.90e-04 | 5.86e-05 | +1.18 [+0.84, +1.52] | 15.2x behind | < 0.001 | 8 of 48 |
| 2240 | 6.26e-04 | 2.87e-05 | +1.34 [+1.02, +1.63] | 21.8x behind | < 0.001 | 6 of 48 |
| 2240, EIFN by its recommendation | 6.26e-04 | 3.42e-05 | +1.26 [+0.96, +1.55] | 18.3x behind | < 0.001 | 7 of 48 |

**Manu, 20 inputs, (a) on both sides** (24 seeds)

| cost | pKGFN | EIFN | d | factor | p | pKGFN better |
|---|---|---|---|---|---|---|
| 840 | 3.84e-03 | 9.34e-02 | -1.39 [-1.80, -0.95] | 24.3x ahead | < 0.001 | 21 of 24 |
| 1120 | 6.53e-04 | 4.39e-02 | -1.83 [-2.15, -1.47] | 67.2x ahead | < 0.001 | 24 of 24 |
| 1400 | 4.88e-04 | 1.91e-02 | -1.59 [-1.94, -1.22] | 39.1x ahead | < 0.001 | 24 of 24 |
| 1680 | 4.19e-04 | 9.94e-03 | -1.38 [-1.73, -1.01] | 23.7x ahead | < 0.001 | 24 of 24 |
| 1960 | 3.89e-04 | 3.45e-03 | -0.95 [-1.38, -0.56] | 8.9x ahead | < 0.001 | 23 of 24 |
| 2240 | 3.54e-04 | 6.89e-04 | -0.29 [-0.77, +0.17] | 1.9x ahead | 0.26 | 18 of 24 |
| 2240, EIFN by its recommendation | 3.54e-04 | 6.91e-04 | -0.29 [-0.77, +0.17] | 2.0x ahead | 0.26 | 18 of 24 |

**Manu, 20 inputs, (d) on both sides** (24 seeds)

| cost | pKGFN | EIFN | d | factor | p | pKGFN better |
|---|---|---|---|---|---|---|
| 840 | 3.85e-02 | 8.04e-02 | -0.32 [-0.73, +0.06] | 2.1x ahead | 0.14 | 14 of 24 |
| 1120 | 8.39e-04 | 4.44e-02 | -1.72 [-2.05, -1.36] | 52.9x ahead | < 0.001 | 23 of 24 |
| 1400 | 5.32e-04 | 1.57e-02 | -1.47 [-1.82, -1.12] | 29.5x ahead | < 0.001 | 24 of 24 |
| 1680 | 4.85e-04 | 7.01e-03 | -1.16 [-1.57, -0.77] | 14.4x ahead | < 0.001 | 23 of 24 |
| 1960 | 4.57e-04 | 1.70e-03 | -0.57 [-0.99, -0.18] | 3.7x ahead | 0.013 | 20 of 24 |
| 2240 | 4.10e-04 | 6.67e-04 | -0.21 [-0.68, +0.25] | 1.6x ahead | 0.40 | 16 of 24 |
| 2240, EIFN by its recommendation | 4.10e-04 | 6.69e-04 | -0.21 [-0.68, +0.25] | 1.6x ahead | 0.40 | 17 of 24 |

**Manu, 20 inputs, MAP on both sides** (24 seeds)

| cost | pKGFN | EIFN | d | factor | p | pKGFN better |
|---|---|---|---|---|---|---|
| 840 | 2.11e-01 | 1.88e-01 | +0.05 [-0.12, +0.21] | 1.1x behind | 0.57 | 8 of 24 |
| 1120 | 1.45e-01 | 7.72e-02 | +0.27 [+0.04, +0.52] | 1.9x behind | 0.042 | 7 of 24 |
| 1400 | 9.14e-02 | 3.30e-02 | +0.44 [+0.11, +0.79] | 2.8x behind | 0.021 | 8 of 24 |
| 1680 | 4.54e-02 | 1.91e-02 | +0.38 [-0.01, +0.76] | 2.4x behind | 0.075 | 8 of 24 |
| 1960 | 2.14e-02 | 8.93e-03 | +0.38 [-0.02, +0.82] | 2.4x behind | 0.099 | 8 of 24 |
| 2240 | 5.58e-03 | 5.51e-03 | +0.01 [-0.56, +0.59] | 1.0x behind | 0.99 | 13 of 24 |
| 2240, EIFN by its recommendation | 5.58e-03 | 6.83e-03 | -0.09 [-0.63, +0.47] | 1.2x ahead | 0.76 | 13 of 24 |

The two halves of the 4-input seeds at 2240, (a): seeds 0-23 +1.25 [+0.98, +1.49] (17.9x; EIFN 2.11e-05, the 2.11e-05 of the options table), seeds 24-47 +0.94 [+0.49, +1.35] (8.7x; EIFN 3.86e-05).

### A5. Where pKGFN's final recommendations sit (`x` of the 2240 checkpoint)

| node model | x3 on its bound (+1) | x4 on its bound (-1) | regret of those | the others: x4 range | their regret (geometric mean) |
|---|---|---|---|---|---|
| (a) | 48 of 48 | 25 of 48 | 5.14e-04 to 5.16e-04 (median 5.14e-04) | -1.000 to -0.964 | 2.40e-04 |
| (d) | 48 of 48 | 29 of 48 | 5.14e-04 to 5.28e-04 (median 5.14e-04) | -0.999 to -0.976 | 2.45e-04 |
| MAP | 48 of 48 | 38 of 48 | 5.14e-04 to 1.41e-01 (median 5.15e-04) | -0.999 to -0.965 | 2.12e-04 |

### A6. The true function (the one section that imports the problem)

- **Manu is noiseless here.** The largest |true final node - recorded `y_final`| over EIFN (a)'s 1152 evaluations is 2.7e-14, so the best evaluated value is a number the experimenter has. f(optimum.json's x) - f* = +0.0e+00.
- The optimum is at x = (-0.555, 0.085, 1.000, -0.955). The same point with x4 = -1 has regret 5.14e-04 (published: 5.14e-4).
- pKGFN (a)'s recorded regrets are reproduced from its recorded `x` to 1.8e-14.
- **pKGFN's regret is in x4.** Moving only x4 of each final recommendation to the optimum's -0.955 leaves a regret of 1.02e-06 (geometric mean, floored at 1e-6; median 4.9e-08, largest 1.9e-06) against 3.57e-04 as recommended. The optimum with only x4 replaced by the recommended x4 has regret 3.56e-04. EIFN's regret at 2240 is 2.85e-05.
- EIFN (a)'s best evaluated point is one of its 24 chosen points on 48 of 48 seeds; its x4 is -1.000 to -0.942 (median -0.952), on the bound on 5. With only its x4 moved to the optimum's, its regret is 1.33e-05 (median 9.1e-06): in x1, x2 and x3 pKGFN's recommendation is the closer of the two.

## B. Finding 12: EIFN's plug-in incumbent on the LPBF network

Files: `orc/results_followup/c_lpbf/eifn/q1/{pending,pending_point,pending_map}_seed{0..47}.json`. `best_f` in the record of step b is the incumbent that step used, so it is compared with the best true evaluated value before the step (f* minus the previous record's `regret_best_observed`). f* = 0.72820.

### B1. The table's two rows from the files

| | (a) | (d) | MAP | quoted |
|---|---|---|---|---|
| `best_f` minus the best true evaluated value, all 1,152 steps | +0.0006 | +0.0037 | +0.0100 | +0.0006, +0.0037, +0.0100 |
| share of steps with `best_f` above f* | 18% | 21% | 22% | 18%, 21%, 22% |
| final regret, geometric mean | 0.0020 | 0.0031 | 0.0098 | 0.0020, 0.0031, 0.0098 |
| the first row with a bootstrap interval over seeds (per-seed means) | +0.0006 [-0.0004, +0.0017] | +0.0037 [+0.0022, +0.0054] | +0.0100 [+0.0069, +0.0134] | not in the audit |
| share of steps with `best_f` above the best true evaluated value | 55% | 73% | 79% | not in the audit |
| sd of `best_f` minus the best true evaluated value over steps | 0.0084 | 0.0095 | 0.0158 | not in the audit |

### B2. Is the best true evaluated value the right yardstick? The best noisy observation, for comparison

Each record has `best_noisy_observation`, the largest objective of the noisy node observations so far: the incumbent of plain EI on observed values. Same steps, same yardstick:

| | (a) | (d) | MAP |
|---|---|---|---|
| best noisy observation minus the best true evaluated value | +0.0049 | +0.0071 | +0.0104 |
| share of steps with the best noisy observation above f* | 53% | 54% | 23% |
| `best_f` minus the best noisy observation | -0.0043 | -0.0034 | -0.0004 |
| correlation of `best_f` with the best noisy observation over steps | +0.88 | +0.87 | +0.90 |
| sd of a new point's noisy objective minus its true objective | 0.065 | 0.058 | 0.161 |

Step 1 uses the shared starting data in every arm (the best true evaluated value before it is the same in the three arms on 48 of 48 seeds): (d)'s `best_f` minus (a)'s is +0.0010 [-0.0003, +0.0022] over the 48 seeds (+0.0015 on seeds 0-23; quoted "0.0015 to 0.003"), and MAP's minus (a)'s is +0.0103. Step-1 `best_f` minus the best true evaluated value, seeds 0-23 against seeds 24-47: (a) +0.0086 against -0.0067; (d) +0.0100 against -0.0061; MAP +0.0215 against +0.0009 (the finding's first table row uses 24 starting states; for (a) the difference between the halves is +0.0152 [+0.0011, +0.0302], permutation p = 0.051).

### B3. The split that "tried to disprove that it matters"

d = log10 final regret (a) - log10 final regret (other arm), best evaluated point, split by whether the other arm's `best_f` was above f* at any step.

| other arm | all 48 | never above | above at least once | above minus never | permutation p | smallest difference the split would detect (80% power) | the other arm's own final regret: never, above |
|---|---|---|---|---|---|---|---|
| (d) | -0.20 [-0.32, -0.09] | -0.26 [-0.41, -0.11] (n = 18) | -0.16 [-0.33, -0.01] (n = 30) | +0.10 [-0.12, +0.32] | 0.43 | 0.31 | 0.0036, 0.0029 |
| quoted | | -0.26 [-0.41, -0.11] on 18 against -0.16 [-0.32, -0.01] on 30 | | | | | |
| MAP | -0.69 [-0.82, -0.57] | -0.59 [-0.77, -0.41] (n = 26) | -0.82 [-0.98, -0.64] (n = 22) | -0.23 [-0.47, +0.03] | 0.088 | 0.36 | 0.0083, 0.0119 |
| quoted | | -0.59 against -0.82 | | | | | |

Correlation with d over the 48 seeds [bootstrap 95% interval], for five per-seed measures of the other arm's incumbent:

| other arm | share of steps above f* (the audit's) | mean `best_f` minus best true value, all steps | the same, minus (a)'s | the same, steps 1-8 | step 1 only (shared data) | d predicted at zero mean inflation (least squares) |
|---|---|---|---|---|---|---|
| (d) | +0.03 [-0.23, +0.29] | -0.33 [-0.55, -0.03] | -0.51 [-0.71, -0.25] | -0.15 [-0.41, +0.23] | +0.09 [-0.23, +0.44] | -0.11 (all seeds: -0.20) |
| MAP | -0.23 [-0.44, +0.01] | -0.43 [-0.62, -0.23] | -0.53 [-0.70, -0.35] | -0.33 [-0.53, -0.11] | -0.12 [-0.36, +0.17] | -0.53 (all seeds: -0.69) |

Quoted correlations with the share of steps above f*: +0.03 for (d), -0.23 for MAP.

Picks that beat the best true evaluated value (steps 2-24), by whether `best_f` was above f* at that step, within bands of the regret before the step (the audit gives the pooled rates and calls them confounded with closeness):

| arm | pooled: above f*, not above | regret before under 0.004 | 0.004 to 0.008 | 0.008 and over |
|---|---|---|---|---|
| (a) | 1.4% (n = 208), 10.6% (n = 896) | 1 of 132, 21 of 471 | 2 of 33, 30 of 241 | 0 of 43, 44 of 184 |
| (d) | 2.1% (n = 237), 9.0% (n = 867) | 1 of 140, 8 of 288 | 0 of 43, 19 of 307 | 4 of 54, 51 of 272 |
| MAP | 0.0% (n = 256), 9.2% (n = 848) | 0 of 4, 1 of 46 | 0 of 75, 2 of 83 | 0 of 177, 75 of 719 |

## C. Smaller points

### C1. Fragile rows in issue 343

- **20-input Manu, EIFN, MAP minus (a)** (24 seeds): +0.90 [+0.27, +1.56], 8.0x, p = 0.013; largest difference +5.11 with the 1e-6 floor and +5.18 without it (seed 5: (a) ends at 8.44e-07, under the floor); MAP worse on 16 of 24; median +1.00; without the three largest differences +0.56, p = 0.078. Quoted: +0.90 [+0.28, +1.54], one seed at +5.18, 16 of 24, p = 0.08.
- **20-input Manu, pKGFN, MAP minus (a)** (24 seeds): +1.20 [+0.82, +1.58], 15.8x; MAP worse on 23 of 24; median +0.95. Quoted: "16 times", 23 of 24.
- **Item B, q = 12, MC pending points minus fantasy models** (48 seeds): +0.29 [+0.08, +0.50], 2.0x, p = 0.009; fantasy better on 27 of 48; median +0.08; without the three largest differences +0.19, p = 0.056. Quoted: +0.29, 27 of 48, median +0.08, p = 0.057 without three seeds.
- **Item B, q = 24, MC pending points minus fantasy models** (48 seeds): +0.39 [+0.23, +0.57], 2.5x, p < 0.001; fantasy better on 37 of 48; median +0.21; without the three largest differences +0.29, p < 0.001. Quoted: solid.
- **Manu, pKGFN, q = 4, MC pending points minus fantasy models** (48 seeds): -0.12 [-0.24, -0.01], p = 0.040; median -0.001; pending better on 30, fantasy on 18, 21 seeds within 0.01. Quoted: -0.12, median 0.00.

### C2. Item D's "level with (a)": (a) minus (d) on Manu with more draws

- M = 32 (48 seeds): -0.20 [-0.49, +0.09], p = 0.21; (a) better on 28, (d) on 20.
- M = 64 (48 seeds): -0.22 [-0.45, +0.02], p = 0.074; (a) better on 31, (d) on 17.
- The two averaged per seed: -0.21 [-0.40, -0.02], p = 0.034; correlation of the two differences across seeds -0.02.
- Quoted: -0.20 (p = 0.21), -0.22 (p = 0.075), -0.21 (p = 0.035).

### C3. Item E's "default starts" arm: `sample_around_best` minus default starts

| q | against the first session's `pending` (as published) | against `pending_logmax` (like for like) | `pending_logmax` minus `pending` |
|---|---|---|---|
| 2 | -1.09 [-1.44, -0.75], 12.2x | -1.00 [-1.35, -0.64], 10.0x | -0.09 [-0.43, +0.25] |
| 4 | -1.21 [-1.47, -0.94], 16.2x | -1.44 [-1.72, -1.15], 27.8x | +0.23 [-0.08, +0.55] |
| 8 | -0.65 [-0.94, -0.35], 4.4x | -0.83 [-1.08, -0.59], 6.8x | +0.19 [-0.02, +0.40] |

Quoted: published -1.09, -1.21, -0.65 (4.5x to 16x); like for like -1.00, -1.44, -0.83 (7x to 28x).

### C4. The atomization-20 arm's budget axis (arithmetic only; its regrets were not recomputed)

- 23 `pending_atom20` files record `full_cost` {871.0: 23} and `budget` {34840.0: 23} (40 passes of 871); the base arm's files record 1051 and 42040. At equal numbers of own full passes the atomization-20 arm has spent 17.1% less after the design (quoted 17%).

### C5. Budget reading on Manu

Cost of the state `pkgfn_rec` scores at the 2240 checkpoint, every pKGFN arm:

| folder | q | arm | runs | smallest | median | largest | exactly 2240 |
|---|---|---|---|---|---|---|---|
| step3 | 1 | pending | 48 | 2205 | 2235 | 2240 | 17 |
| step3 | 1 | pending_map | 48 | 2200 | 2235 | 2240 | 18 |
| step3 | 1 | pending_point | 48 | 2200 | 2235 | 2240 | 19 |
| step3 | 2 | fantasy | 48 | 2155 | 2230 | 2240 | 10 |
| step3 | 2 | pending | 48 | 2155 | 2230 | 2240 | 9 |
| step3 | 4 | fantasy | 48 | 2100 | 2220 | 2240 | 4 |
| step3 | 4 | pending | 48 | 2125 | 2215 | 2240 | 4 |
| step3 | 8 | fantasy | 48 | 2035 | 2195 | 2240 | 5 |
| step3 | 8 | pending | 48 | 2010 | 2165 | 2240 | 1 |
| step3 | 12 | fantasy | 24 | 1985 | 2178 | 2235 | 0 |
| step3 | 12 | pending | 24 | 2015 | 2188 | 2240 | 1 |
| step3 | 24 | fantasy | 24 | 1545 | 1978 | 2230 | 0 |
| step3 | 24 | pending | 24 | 1750 | 2092 | 2240 | 2 |
| step3_hd8 | 1 | pending | 24 | 2200 | 2235 | 2240 | 9 |
| step3_hd8 | 1 | pending_map | 24 | 2200 | 2235 | 2240 | 10 |
| step3_hd8 | 1 | pending_point | 24 | 2200 | 2240 | 2240 | 13 |

Over the 600 scored pKGFN runs the smallest scored cost is 2010 for q up to 8 (quoted: between 2010 and 2240) and 1545 for q = 12 and 24, whose batches are large against what is left of the budget. EIFN: 1320 of 1320 run files in the two folders end at exactly 2240.

### C6. pKGFN's loop on the LPBF network starts a step whenever any budget is left

- pKGFN (a), 48 h cap: 25 `pending_long` files and 23 resumed `pending_long4` files, 0 seeds in both, 48 seeds in all; none is marked truncated (0). Final cost minus the budget (42040): 1 to 272, median 71 (the two middle values are 69 and 73); past the budget on 48 of 48. Quoted: 1 to 272, median 73.
- pKGFN (d), 9 h cap (48 files, 1 truncated): -277 to 277, median 56; past the budget on 45, exactly on it on 2.

