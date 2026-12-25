# Does the EIFN search find the acquisition's maximum? (written by `search_miss.py`)

EIFN (a) with sample_around_best starts, the arm pKGFN is compared with. Each row is one state of a
published run, rebuilt from its file; the acquisition function is the one the run maximized.
`acq` is the run's 64-sample log EI at a pick, `ref` a 2048-sample reference of it.

| seed | step | rebuilt `best_f` minus the file's | run's seed returns the file's pick (max abs difference) | `acq` reached: run's seed | other seeds | 16 restarts | `ref` at the picks: run's seed | other seeds | 16 restarts | true objective at the picks: run's seed | other seeds | 16 restarts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 8 | +2.2e-16 | 1.1e-01 | -6.76 | -6.76, -6.82, -6.96 | -6.91 | -6.84 | -6.84, -6.89, -7.00 | -6.99 | 0.6994 | 0.7007, 0.7005, 0.7024 | 0.6986 |
| 1 | 12 | +6.7e-16 | 8.7e-06 | -6.95 | -6.95, -6.96, -6.97 | -6.95 | -6.98 | -6.99, -6.98, -6.98 | -6.98 | 0.7180 | 0.7178, 0.7181, 0.7154 | 0.7173 |
| 2 | 16 | -6.7e-16 | 3.7e-02 | -7.09 | -7.09, -7.10, -7.09 | -7.25 | -7.08 | -7.08, -7.08, -7.09 | -7.19 | 0.7043 | 0.7043, 0.7025, 0.7021 | 0.7070 |

Over 3 states, the published search (the run's seed) ends below the best of the 5 searches by 0.00 in log EI on average (median 0.00, largest 0.00); on the reference, by 0.00 (median 0.00, largest 0.00). It is within 0.1 of the best at 3 of 3 states.
The 16-restart search reaches -0.10 more than the published one on average (median -0.15; higher at 0 of 3 states, lower at 2); on the reference -0.09 (median -0.12).
The published search is the worst of the five at 0 of 3 states.
