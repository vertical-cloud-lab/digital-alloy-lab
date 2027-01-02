# CALPHAD-features problem: tables (`calphad_analysis.py`)

Regrets x 1e-3, on the noiseless network. Starting-set floors: median [10th, 90th percentile] over 48 seeds.

| error level | amplitude | optimum | its composition | CALPHAD's choice: regret | random composition: median [10th, 90th] | random compositions below CALPHAD's choice | best starting powder: baseline | balanced | discovery |
|---|---|---|---|---|---|---|---|---|---|
| none | 0.0 | 0.7965 | 0.574, 0.237, 0.189 | 0.00 | 62.35 [39.92, 78.11] | 0.0% | 2.97 [1.23, 2.97] | 2.75 [1.17, 6.38] | 3.73 [2.00, 7.21] |
| small | 0.15 | 0.8202 | 0.561, 0.227, 0.212 | 1.45 | 94.37 [46.51, 109.28] | 0.1% | 4.54 [1.19, 8.56] | 3.60 [1.50, 8.16] | 4.19 [2.51, 7.92] |
| medium | 0.35 | 0.8569 | 0.545, 0.209, 0.246 | 8.59 | 133.61 [53.01, 169.81] | 1.3% | 8.11 [2.78, 18.33] | 7.60 [3.33, 15.18] | 6.25 [1.68, 13.92] |
| large | 0.5 | 0.9058 | 0.001, 0.547, 0.452 | 35.11 | 179.68 [70.37, 232.32] | 3.7% | 32.69 [23.70, 45.14] | 24.69 [6.62, 32.63] | 21.10 [6.06, 31.89] |

**Which kind of starting powder is the best of a seed's 16** (baseline plan, seeds):

| error level | oem_bought | oem_inhouse | literature | ai | explore |
|---|---|---|---|---|---|
| none | 27 | 3 | 8 | 10 | 0 |
| small | 8 | 1 | 17 | 22 | 0 |
| medium | 5 | 0 | 10 | 33 | 0 |
| large | 3 | 0 | 10 | 35 | 0 |

**Grouped Sobol indices, total effect [95% bootstrap interval]** (first-order in parentheses):

| error level | box: composition | box: atomization | box: process | powders: composition | powders: atomization |
|---|---|---|---|---|---|
| none | 0.036 [0.029, 0.043] (0.007) | 0.074 [0.062, 0.087] (0.014) | 0.994 [0.923, 1.065] (0.903) | 0.941 [0.882, 1.002] (0.931) | 0.058 [0.056, 0.061] (0.053) |
| small | 0.027 [0.022, 0.033] (0.005) | 0.076 [0.064, 0.090] (0.016) | 0.993 [0.925, 1.065] (0.902) | 0.971 [0.923, 1.023] (0.967) | 0.031 [0.029, 0.032] (0.028) |
| medium | 0.022 [0.018, 0.025] (0.004) | 0.083 [0.069, 0.099] (0.018) | 0.991 [0.920, 1.066] (0.893) | 0.990 [0.949, 1.037] (0.991) | 0.010 [0.010, 0.011] (0.009) |
| large | 0.021 [0.019, 0.024] (0.003) | 0.089 [0.074, 0.106] (0.019) | 0.989 [0.916, 1.066] (0.881) | 0.999 [0.955, 1.042] (1.000) | 0.005 [0.005, 0.005] (0.005) |
