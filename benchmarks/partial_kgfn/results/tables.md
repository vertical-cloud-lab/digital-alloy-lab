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
