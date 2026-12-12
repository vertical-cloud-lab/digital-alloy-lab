# SAASBO + qNEHVI on the T3 bed's gas flow

Made by [`../bo_t3gas.py`](../bo_t3gas.py) from [`runs.jsonl`](runs.jsonl) and [`picks.jsonl`](picks.jsonl); every number here is an OpenFOAM simulation (k-ω SST `simpleFoam`, coarse mesh, about 225,000 cells) unless marked. The cases were run by [`../cfd/run_point.py`](../cfd/run_point.py), which drives the repo's own `gas_cases.py`, `make_case.py`, `gas_run_case.sh` and `gas_post.py` (`desktop-lpbf/fast-track/analysis/configurations/`, `analysis/cfd/`) without writing into them.

**Question.** The three-bar bed's peak shear is 0.106-0.142 Pa against the 0.118 Pa top of the 63 µm lift range. Is there an argon flow and a slot/collector geometry that keeps it under 0.118 Pa (scaled to the fine mesh) while the 3 mm sheet still covers the bars at 2.5 m/s, and at what argon flow?

**Space** (4 variables): lpm 60-100 (drawn 86); slot_h 2.5-5 (drawn 4); col_h 4-8 (drawn 6); screens 2-4 (drawn 3). **Objectives:** coverage up, shear × 1.16 (fine/coarse) down, argon down; fume caught ≥ 80 % as a constraint. Reference point (50.0, -0.118, -100.0).

**Runs:** 8 solved (2 seeds, 2 Sobol, 4 qNEHVI picks), 2 failed.

**Best design that passes** (fine-scaled shear ≤ 0.118 Pa, fume ≥ 80 %), most coverage: `bo04-0`: 80.6 L/min, slot 5 mm, collector 8 mm, 2 screens → coverage 42.0 %, shear 0.069 Pa coarse (0.080 Pa scaled), fume 86 %.

**What matters (SAAS median lengthscales of the last fit; short = the output depends on it):**

| output | lpm | slot_h | col_h | screens |
|---|---|---|---|---|
| coverage | 1.02 | 2.29 | 3.94 | 3.41 |
| shear | 1.66 | 1.96 | 3.46 | 3.68 |
| fume | 2.88 | 4.37 | 2.10 | 3.07 |

## Every case

| case | how | lpm | slot_h | col_h | screens | coverage_pct | shear_coarse_Pa | shear_fine_est_Pa | share_over_0p118_pct | fume_caught_pct | nozzle_Pa | settled | pareto |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t3-coarse-q70 | seed | 70.0 | 4.0 | 6.0 | 3.0 | 32.8 | 0.0831 | 0.0967 | 0.0 | 85.7 | 1462 | True | True |
| t3-coarse-q86 | seed | 86.0 | 4.0 | 6.0 | 3.0 | 90.5 | 0.1233 | 0.1435 | 0.52 | 86.2 | 2181 | True | False |
| bo02-0 | sobol | 90.9 | 3.02 | 7.99 | 3.0 | 100.0 | 0.2087 | 0.2429 | 47.8 | 96.2 | 2496 | True | False |
| bo02-1 | sobol | 69.0 | 3.78 | 5.37 | 2.0 | 29.9 | 0.0886 | 0.1031 | 0.0 | 83.1 | 1399 | True | True |
| bo03-0 | qNEHVI | 82.2 | 5.0 | 4.11 | 4.0 | 58.5 | 0.0712 | 0.0829 | 0.0 | 63.2 | 1938 | True | False |
| bo03-1 | qNEHVI | 60.0 | 5.0 | 8.0 | 4.0 | 0.0 | 0.0442 | 0.0515 | 0.0 | 84.8 | 1073 | True | True |
| bo04-0 | qNEHVI | 80.6 | 5.0 | 8.0 | 2.0 | 42.0 | 0.0686 | 0.0798 | 0.0 | 85.6 | 1842 | True | True |
| bo04-1 | qNEHVI | 60.0 | 2.5 | 4.0 | 4.0 | 7.0 | 0.1604 | 0.1867 | 19.48 | 86.0 | 1142 | True | False |

Failed: `bo01-0` (rc 1: list index out of range; {"state": "FT-1", "gas_L": 24.751, "enclosure_L": 27.449, "n_solids": 7} {'lid': 2076, 'w); `bo01-1` (rc 1: list index out of range; {"state": "FT-1", "gas_L": 24.75, "enclosure_L": 27.449, "n_solids": 7} {'lid': 2076, 'wi)

## Picks

| iter | how | pick | predicted coverage | predicted shear (scaled) | acq. value |
|---|---|---|---|---|---|
| 1 | sobol | {'lpm': 90.9, 'slot_h': 3.02, 'col_h': 7.99, 'gap': 7.17, 'screens': 2} |  |  |  |
| 1 | sobol | {'lpm': 69.7, 'slot_h': 4.65, 'col_h': 4.73, 'gap': 5.85, 'screens': 4} |  |  |  |
| 2 | sobol | {'lpm': 90.9, 'slot_h': 3.02, 'col_h': 7.99, 'screens': 3} |  |  |  |
| 2 | sobol | {'lpm': 69.0, 'slot_h': 3.78, 'col_h': 5.37, 'screens': 2} |  |  |  |
| 3 | qNEHVI | {'lpm': 82.2, 'slot_h': 5.0, 'col_h': 4.11, 'screens': 4} | 75.4 ± 30 | 0.0863 ± 0.068 | 10.99 |
| 3 | qNEHVI | {'lpm': 60.0, 'slot_h': 5.0, 'col_h': 8.0, 'screens': 4} | 16.4 ± 39 | 0.111 ± 0.077 | 10.32 |
| 4 | qNEHVI | {'lpm': 80.6, 'slot_h': 5.0, 'col_h': 8.0, 'screens': 2} | 66.2 ± 37 | 0.109 ± 0.079 | 14.58 |
| 4 | qNEHVI | {'lpm': 60.0, 'slot_h': 2.5, 'col_h': 4.0, 'screens': 4} | 16.3 ± 52 | 0.128 ± 0.1 | 8.711 |

## Limits

- Coarse mesh only. The shear is scaled by today's CAD's fine/coarse ratio at 86 L/min (1.16); that ratio was not measured at the other geometries. The medium mesh read lower (0.109 Pa) and the fine higher (0.142 Pa), so the mesh study itself has not settled.
- The two seeds ran 800 iterations from rest; the picks ran 500 from the drawn 86 L/min case's fields (mapFields), averaged over the last 200. `settled` is the repo's own monitor check (`gas_post.run_converged`).
- The 0.118 Pa lift threshold is one published correlation for 63 µm powder (the configurations README).
- A geometry change here (slot or collector opening height, gap) means re-machining the MK-27 nozzle or collector body: a few BYU shop hours, not costed in this file.
