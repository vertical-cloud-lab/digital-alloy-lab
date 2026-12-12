### Options (a)-(d) against (e), the outer product of 8^4 = 4096 configurations

Mean over 64 test points, 4 repeats (base-sample seeds and random re-pairings) and 3 initial designs per n_init. Distribution columns use ~8192 samples per point (large-N bias check); EI columns use 128 base samples (a typical acquisition budget) at 256 candidates.

| n_init | option | W1 / sd | KS | sd ratio | 5% quantile err / sd | 95% quantile err / sd | EI mean rel. err (EI > 1% of max) | EI Spearman | argmax regret | same argmax |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 | noise floor (8192 i.i.d. draws from (e)) | 0.014 | 0.009 | | | | | | | |
| 8 | (a) aligned draws | 0.023 | 0.013 | 1.001 | 0.033 | 0.045 | 0.071 | 0.946 | 0.0000 | 1.00 |
| 8 | (b) one draw per MC sample | 0.010 | 0.007 | 1.001 | 0.014 | 0.016 | 0.179 | 0.858 | 0.0000 | 1.00 |
| 8 | (b) at the cost of (a) (1024 base samples) | same as (b) | | | | | 0.064 | 0.952 | 0.0000 | 1.00 |
| 8 | (c) moment-matched mixture | 0.058 | 0.030 | 1.005 | 0.059 | 0.065 | 0.132 | 0.817 | 0.0000 | 1.00 |
| 8 | (d) median point estimate | 0.172 | 0.074 | 0.869 | 0.192 | 0.317 | 0.325 | 0.750 | 0.0190 | 0.67 |
| 16 | noise floor (8192 i.i.d. draws from (e)) | 0.014 | 0.009 | | | | | | | |
| 16 | (a) aligned draws | 0.015 | 0.009 | 1.000 | 0.020 | 0.027 | 0.023 | 0.715 | 0.0000 | 1.00 |
| 16 | (b) one draw per MC sample | 0.010 | 0.007 | 1.001 | 0.010 | 0.020 | 0.072 | 0.585 | 0.0000 | 1.00 |
| 16 | (b) at the cost of (a) (1024 base samples) | same as (b) | | | | | 0.023 | 0.732 | 0.0000 | 1.00 |
| 16 | (c) moment-matched mixture | 0.060 | 0.032 | 0.990 | 0.065 | 0.087 | 0.056 | 0.584 | 0.0000 | 1.00 |
| 16 | (d) median point estimate | 0.220 | 0.098 | 0.890 | 0.216 | 0.370 | 0.288 | 0.568 | 0.0000 | 1.00 |

Autograd, determinism and `optimize_acqf` (LogEI, q = 1, 4 restarts, 64 raw samples), mean over the 6 fits. `EI_e(x*) / best` is the outer-product EI at each option's optimizer, divided by the best value any option found on that fit.

| option | configurations | max \|grad - finite diff\| / scale | deterministic | optimize_acqf seconds | EI_e(x*) / best |
|---|---|---|---|---|---|
| (a) aligned draws | 8 | 3.9e-07 | True | 0.7 | 0.9997 |
| (b) one draw per MC sample | 128 | 2.7e-07 | True | 0.3 | 0.9639 |
| (c) moment-matched mixture | 1 | 3.6e-08 | True | 0.5 | 1.0000 |
| (d) median point estimate | 1 | 7.3e-08 | True | 0.3 | 0.9902 |
| (e) full outer product | 4096 | 2.8e-08 | True | 7.4 | 0.9575 |

### Runtime and memory (synthetic draws, chain DAG, 32 candidates, 128 base samples)

| M | K | (a) aligned draws | (b) one draw per MC sample | (c) moment-matched mixture | (d) median point estimate | (e) full outer product |
|---|---|---|---|---|---|---|
| 4 | 1 | 0.005 s, 7 MB | 0.009 s, 29 MB | 0.004 s, 5 MB | 0.004 s, 4 MB | 0.007 s, 8 MB |
| 4 | 2 | 0.059 s, 110 MB | 0.024 s, 68 MB | 0.058 s, 103 MB | 0.014 s, 20 MB | 0.188 s, 419 MB |
| 4 | 3 | 0.101 s, 215 MB | 0.036 s, 103 MB | 0.100 s, 215 MB | 0.023 s, 33 MB | 2.866 s, 2878 MB |
| 4 | 4 | 0.146 s, 313 MB | 0.047 s, 143 MB | 0.136 s, 310 MB | 0.033 s, 44 MB | out of memory (256 configs) |
| 4 | 6 | 0.232 s, 537 MB | 0.065 s, 210 MB | 0.224 s, 518 MB | 0.047 s, 70 MB | out of memory (4096 configs) |
| 4 | 8 | 0.322 s, 772 MB | 0.082 s, 267 MB | 0.304 s, 693 MB | 0.069 s, 97 MB | not run (65536 configs) |
| 8 | 1 | 0.009 s, 11 MB | 0.009 s, 30 MB | 0.005 s, 5 MB | 0.004 s, 4 MB | 0.009 s, 12 MB |
| 8 | 2 | 0.103 s, 217 MB | 0.023 s, 70 MB | 0.142 s, 200 MB | 0.013 s, 18 MB | 1.434 s, 1498 MB |
| 8 | 3 | 0.189 s, 423 MB | 0.036 s, 99 MB | 0.169 s, 403 MB | 0.022 s, 31 MB | out of memory (512 configs) |
| 8 | 4 | 0.269 s, 644 MB | 0.041 s, 129 MB | 0.241 s, 583 MB | 0.034 s, 47 MB | out of memory (4096 configs) |
| 8 | 6 | 0.446 s, 1070 MB | 0.068 s, 221 MB | 0.395 s, 998 MB | 0.048 s, 71 MB | not run (262144 configs) |
| 8 | 8 | 0.658 s, 1471 MB | 0.088 s, 287 MB | 0.548 s, 1413 MB | 0.064 s, 98 MB | not run (16777216 configs) |
| 16 | 1 | 0.012 s, 18 MB | 0.010 s, 31 MB | 0.005 s, 7 MB | 0.004 s, 4 MB | 0.013 s, 19 MB |
| 16 | 2 | 0.199 s, 436 MB | 0.023 s, 68 MB | 0.189 s, 410 MB | 0.013 s, 19 MB | out of memory (256 configs) |
| 16 | 3 | 0.359 s, 896 MB | 0.036 s, 98 MB | 0.321 s, 825 MB | 0.022 s, 31 MB | out of memory (4096 configs) |
| 16 | 4 | 0.539 s, 1250 MB | 0.048 s, 143 MB | 0.459 s, 1185 MB | 0.031 s, 45 MB | not run (65536 configs) |
| 16 | 6 | 0.886 s, 2051 MB | 0.064 s, 212 MB | 0.749 s, 1985 MB | 0.046 s, 70 MB | not run (16777216 configs) |
| 16 | 8 | 1.231 s, 2976 MB | 0.083 s, 274 MB | 1.026 s, 2745 MB | 0.063 s, 98 MB | not run (4294967296 configs) |
| 32 | 1 | 0.023 s, 33 MB | 0.009 s, 34 MB | 0.005 s, 10 MB | 0.004 s, 4 MB | 0.021 s, 37 MB |
| 32 | 2 | 0.462 s, 824 MB | 0.020 s, 60 MB | 0.407 s, 786 MB | 0.013 s, 18 MB | out of memory (1024 configs) |
| 32 | 3 | 0.899 s, 1650 MB | 0.036 s, 99 MB | 0.723 s, 1552 MB | 0.022 s, 32 MB | not run (32768 configs) |
| 32 | 4 | 1.176 s, 2588 MB | 0.041 s, 143 MB | 0.966 s, 2352 MB | 0.032 s, 48 MB | not run (1048576 configs) |
| 32 | 6 | 1.815 s, 4066 MB | 0.063 s, 205 MB | 1.535 s, 4012 MB | 0.049 s, 72 MB | not run (1073741824 configs) |
| 32 | 8 | out of memory | 0.084 s, 273 MB | 2.106 s, 5412 MB | 0.062 s, 96 MB | not run (1099511627776 configs) |
| 64 | 1 | 0.034 s, 64 MB | 0.009 s, 30 MB | 0.006 s, 16 MB | 0.005 s, 4 MB | 0.035 s, 70 MB |
| 64 | 2 | 1.420 s, 1490 MB | 0.020 s, 57 MB | 1.140 s, 1378 MB | 0.015 s, 19 MB | out of memory (4096 configs) |
| 64 | 3 | 2.822 s, 2874 MB | 0.037 s, 99 MB | 2.246 s, 2648 MB | 0.024 s, 33 MB | not run (262144 configs) |
| 64 | 4 | 4.279 s, 4264 MB | 0.045 s, 141 MB | 3.380 s, 3911 MB | 0.032 s, 45 MB | not run (16777216 configs) |
| 64 | 6 | out of memory | 0.068 s, 207 MB | out of memory | 0.049 s, 73 MB | not run (68719476736 configs) |
| 64 | 8 | out of memory | 0.089 s, 284 MB | out of memory | 0.063 s, 100 MB | not run (281474976710656 configs) |

Out of memory: the cell's own process was killed at its memory cap (6G). Not run: (e) cells with more than 4096 configurations.

### Batches (q = 3), MC pending points vs. fantasy models

| family | method | seeds | final cost | final regret (mean +- SE) | regret at the common final cost | acquisition s per batch | NUTS fit s per batch | wall-clock s after the initial fit |
|---|---|---|---|---|---|---|---|---|
| EIFN | MC pending points | 12 | 1400 | 0.0125 +- 0.0038 | 0.0125 | 7.3 | 33.5 | 163 |
| EIFN | fantasy models | 12 | 1400 | 0.0086 +- 0.0026 | 0.0086 | 7.8 | 32.5 | 161 |
| EIFN | MC pending points, fixed qLogEI | 12 | 1400 | 0.0268 +- 0.0132 | 0.0268 | 6.5 | 33.2 | 159 |
| pKGFN | MC pending points | 12 | 845 | 0.0782 +- 0.0074 | 0.1109 | 2.0 | 14.4 | 163 |
| pKGFN | fantasy models | 12 | 872 | 0.0873 +- 0.0078 | 0.1128 | 7.6 | 15.0 | 225 |

Paired differences per seed at the common final cost:

- EIFN: mean -0.0040, SE 0.0037, fantasy better in 10 of 12 seeds, tied in 0
- EIFN, rerun with the qLogEI fix minus the recorded MC pending runs: mean +0.0142, SE 0.0114, rerun better in 4 of 12 seeds, tied in 0
- pKGFN: mean +0.0019, SE 0.0163, fantasy better in 2 of 12 seeds, tied in 7

Wilson et al. check (EIFN, q = 3, 48 batches): greedy / best joint qEI median 0.988, min 0.166, max 1.423; below 1 - 1/e = 0.632 in 5 batches; greedy beat the joint optimizer from random starts in 39 of 48 batches.
In 3 of the 5 batches below 1 - 1/e, qEI(best joint batch) > q * EI(first greedy point); since qEI(batch) <= sum of the points' EI, the joint batch has a point with higher EI than the first greedy pick, so the greedy step's optimizer missed the maximizer.

Tower-property check (EIFN, first fantasy step, 12 seeds, 128 random x): corr(joint qEI, fantasy EI) median 0.990; mean(joint - fantasy) / EI(x_p) median 1.000; sd(joint - fantasy) / sd(joint) median 0.161.

### pKGFN final recommendation, refined with L-BFGS-B

| method | seeds | final cost | regret, 1024-point grid (as recorded) | regret, refined | rebuilt models reproduce the recorded regret |
|---|---|---|---|---|---|
| MC pending points | 12 | 845 | 0.0782 +- 0.0074 | 0.0041 +- 0.0014 | 12 of 12 |
| fantasy models | 12 | 872 | 0.0873 +- 0.0078 | 0.0089 +- 0.0036 | 12 of 12 |

Paired difference of the refined regret (fantasy minus pending), 12 seeds: mean +0.0048, SE 0.0036, fantasy better in 6, pending better in 6.

### pKGFN: joint fantasies (MC pending) vs. nested fantasy models

Knowledge gradient of every node-0 and node-2 candidate on each seed's initial fit, with the best node-0 evaluation pending (12 seeds).

| fantasies (candidate, pending) | corr (median) | mean \|diff\| / mean \|KG\| (median) | same argmax | seconds per seed, MC pending | seconds per seed, fantasy models |
|---|---|---|---|---|---|
| 8, 4 | 0.865 | 0.470 | 11 of 12 | 0.5 | 2.3 |
| 64, 16 | 0.981 | 0.210 | 10 of 12 | 5.0 | 81.2 |
