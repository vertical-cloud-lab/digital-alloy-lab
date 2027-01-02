# Does the EIFN search find the acquisition's maximum? (written by `search_miss.py`)

EIFN (a) with sample_around_best starts, the arm pKGFN is compared with. Each row is one state of a
published run, rebuilt from its file; the acquisition function is the one the run maximized.
`acq` is the run's 64-sample log EI at a pick, `ref` a 2048-sample reference of it.

| seed | step | rebuilt `best_f` minus the file's | run's seed returns the file's pick (max abs difference) | `acq` reached: run's seed | other seeds | 16 restarts | `ref` at the picks: run's seed | other seeds | 16 restarts | true objective at the picks: run's seed | other seeds | 16 restarts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 8 | +2.2e-16 | 1.1e-01 | -6.76 | -6.76, -6.82, -6.96 | -6.91 | -6.84 | -6.84, -6.89, -7.00 | -6.99 | 0.6994 | 0.7007, 0.7005, 0.7024 | 0.6986 |
| 1 | 12 | +6.7e-16 | 8.7e-06 | -6.95 | -6.95, -6.96, -6.97 | -6.95 | -6.98 | -6.99, -6.98, -6.98 | -6.98 | 0.7180 | 0.7178, 0.7181, 0.7154 | 0.7173 |
| 2 | 16 | -6.7e-16 | 3.7e-02 | -7.09 | -7.09, -7.10, -7.09 | -7.25 | -7.08 | -7.08, -7.08, -7.09 | -7.19 | 0.7043 | 0.7043, 0.7025, 0.7021 | 0.7070 |
| 3 | 20 | -8.8e-05 | 5.6e-02 | -7.69 | -7.69, -7.69, -7.69 | -7.70 | -7.79 | -7.80, -7.80, -7.80 | -7.80 | 0.6865 | 0.6862, 0.6855, 0.6863 | 0.6853 |
| 4 | 6 | -6.7e-16 | 3.9e-05 | -5.49 | -5.49, -5.49, -5.49 | -5.49 | -5.53 | -5.53, -5.52, -5.52 | -5.53 | 0.6529 | 0.6530, 0.6564, 0.6563 | 0.6528 |
| 5 | 24 | -1.9e-15 | 4.2e-03 | -7.97 | -7.97, -7.97, -7.98 | -8.00 | -8.20 | -8.20, -8.20, -8.22 | -8.09 | 0.6997 | 0.6999, 0.6996, 0.6997 | 0.7063 |

Over 6 states, the published search (the run's seed) ends below the best of the 5 searches by 0.00 in log EI on average (median 0.00, largest 0.00); on the reference, by 0.02 (median 0.00, largest 0.11). It is within 0.1 of the best at 6 of 6 states.
The 16-restart search reaches -0.05 more than the published one on average (median -0.01; higher at 0 of 6 states, lower at 3); on the reference -0.03 (median -0.00).
The published search is the worst of the five at 0 of 6 states.

## The same acquisition searched from default raw samples, and with more iterations

The five searches above take half of their raw samples around the best observed points, so their agreement
shows that the search is steady, not that it reaches the maximum. For the states below the same acquisition
is also searched the way C's runs search it (Sobol raw samples only, 4 seeds), and once with the
published settings and 400 L-BFGS-B iterations instead of 100.

| seed | step | rebuilt `best_f` minus the file's | `acq` reached: the published search | default raw samples, by seed | 400 iterations | `ref`: the published search | default raw samples | 400 iterations | true objective: published | default raw samples | 400 iterations |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 6 | -6.7e-16 | -5.49 | -5.52, -5.49, -5.49, -5.51 | -5.49 | -5.53 | -5.55, -5.52, -5.53, -5.54 | -5.53 | 0.6529 | 0.6701, 0.6568, 0.6528, 0.6560 | 0.6529 |
| 5 | 24 | -1.9e-15 | -7.97 | -7.21, -7.25, -7.21, -7.19 | -7.97 | -8.20 | -7.39, -7.38, -7.39, -7.41 | -8.20 | 0.6997 | 0.6366, 0.6118, 0.6372, 0.6397 | 0.6997 |
| 6 | 10 | -3.3e-16 | -6.72 | -6.75, -6.82, -7.04, -6.87 | - | -6.71 | -6.69, -6.80, -7.05, -6.85 | - | 0.7107 | 0.6993, 0.6691, 0.6604, 0.7091 | - |
| 7 | 14 | -4.4e-16 | -7.09 | -7.10, -7.23, -7.16, -8.10 | - | -7.24 | -7.38, -7.41, -7.33, -8.10 | - | 0.7068 | 0.6282, 0.6182, 0.7052, 0.6660 | - |
| 8 | 18 | +5.4e-05 | -6.84 | -8.95, -7.03, -7.05, -11.13 | - | -6.93 | -9.22, -7.17, -7.15, -11.25 | - | 0.7155 | 0.6749, 0.7153, 0.7147, 0.6905 | - |
| 9 | 22 | -3.5e-05 | -6.83 | -7.15, -6.94, -9.75, -6.84 | - | -6.86 | -7.33, -7.06, -10.54, -6.86 | - | 0.4945 | 0.5869, 0.6916, 0.5203, 0.4944 | - |
| 10 | 12 | -1.4e-15 | -6.19 | -8.08, -6.25, -6.24, -6.24 | - | -6.19 | -7.72, -6.25, -6.23, -6.23 | - | 0.7159 | 0.6657, 0.7131, 0.7062, 0.7053 | - |

At 1 of 7 states a search from default raw samples reaches more than 0.1 above the published pick (1 of 7 on the 2048-sample reference at that pick). The best of the 4 default-start searches minus the published search: +0.07 in log EI on average (range -0.19 to +0.78); on the reference +0.06 (-0.24 to +0.79). The default-start searches differ among themselves by 1.46 in log EI on average (largest 4.09). 400 iterations reach +0.00 more than 100 on average (largest gain +0.00; 2 states).
