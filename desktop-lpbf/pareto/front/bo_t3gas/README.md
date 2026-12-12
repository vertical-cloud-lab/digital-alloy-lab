# SAASBO + qNEHVI on the T3 bed's gas flow

Made by [`../bo_t3gas.py`](../bo_t3gas.py) from [`runs.jsonl`](runs.jsonl) and [`picks.jsonl`](picks.jsonl); every number here is an OpenFOAM simulation (k-ω SST `simpleFoam`, coarse mesh, about 225,000 cells) unless marked. The cases were run by [`../cfd/run_point.py`](../cfd/run_point.py), which drives the repo's own `gas_cases.py`, `make_case.py`, `gas_run_case.sh` and `gas_post.py` (`desktop-lpbf/fast-track/analysis/configurations/`, `analysis/cfd/`) without writing into them.

**Question.** The three-bar bed's peak shear is 0.106-0.142 Pa against the 0.118 Pa top of the 63 µm lift range. Is there an argon flow and a slot/collector geometry that keeps it under 0.118 Pa (scaled to the fine mesh) while the 3 mm sheet still covers the bars at 2.5 m/s, and at what argon flow?

**Space** (4 variables): lpm 60-100 (drawn 86); slot_h 2.5-5 (drawn 4); col_h 4-8 (drawn 6); screens 2-4 (drawn 3). **Objectives:** coverage up, shear × 1.16 (fine/coarse) down, argon down; fume caught ≥ 80 % as a constraint. Reference point (50.0, -0.118, -100.0).

**Runs:** 4 solved (2 seeds, 2 Sobol, 0 qNEHVI picks), 2 failed.

**Best design that passes** (fine-scaled shear ≤ 0.118 Pa, fume ≥ 80 %), most coverage: `t3-coarse-q70`: 70 L/min, slot 4 mm, collector 6 mm, 3 screens → coverage 32.8 %, shear 0.083 Pa coarse (0.097 Pa scaled), fume 86 %.

## Every case

| case | how | lpm | slot_h | col_h | screens | coverage_pct | shear_coarse_Pa | shear_fine_est_Pa | share_over_0p118_pct | fume_caught_pct | nozzle_Pa | settled | pareto |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t3-coarse-q70 | seed | 70.0 | 4.0 | 6.0 | 3.0 | 32.8 | 0.0831 | 0.0967 | 0.0 | 85.7 | 1462 | True | True |
| t3-coarse-q86 | seed | 86.0 | 4.0 | 6.0 | 3.0 | 90.5 | 0.1233 | 0.1435 | 0.52 | 86.2 | 2181 | True | False |
| bo02-0 | sobol | 90.9 | 3.02 | 7.99 | 3.0 | 100.0 | 0.2087 | 0.2429 | 47.8 | 96.2 | 2496 | True | False |
| bo02-1 | sobol | 69.0 | 3.78 | 5.37 | 2.0 | 29.9 | 0.0886 | 0.1031 | 0.0 | 83.1 | 1399 | True | True |

Failed: `bo01-0` (rc 1: list index out of range; {"state": "FT-1", "gas_L": 24.751, "enclosure_L": 27.449, "n_solids": 7} {'lid': 2076, 'w); `bo01-1` (rc 1: list index out of range; {"state": "FT-1", "gas_L": 24.75, "enclosure_L": 27.449, "n_solids": 7} {'lid': 2076, 'wi)

## Picks

| iter | how | pick | predicted coverage | predicted shear (scaled) | acq. value |
|---|---|---|---|---|---|
| 1 | sobol | {'lpm': 90.9, 'slot_h': 3.02, 'col_h': 7.99, 'gap': 7.17, 'screens': 2} |  |  |  |
| 1 | sobol | {'lpm': 69.7, 'slot_h': 4.65, 'col_h': 4.73, 'gap': 5.85, 'screens': 4} |  |  |  |
| 2 | sobol | {'lpm': 90.9, 'slot_h': 3.02, 'col_h': 7.99, 'screens': 3} |  |  |  |
| 2 | sobol | {'lpm': 69.0, 'slot_h': 3.78, 'col_h': 5.37, 'screens': 2} |  |  |  |

## Limits

- Coarse mesh only. The shear is scaled by today's CAD's fine/coarse ratio at 86 L/min (1.16); that ratio was not measured at the other geometries. The medium mesh read lower (0.109 Pa) and the fine higher (0.142 Pa), so the mesh study itself has not settled.
- The two seeds ran 800 iterations from rest; the picks ran 500 from the drawn 86 L/min case's fields (mapFields), averaged over the last 200. `settled` is the repo's own monitor check (`gas_post.run_converged`).
- The 0.118 Pa lift threshold is one published correlation for 63 µm powder (the configurations README).
- A geometry change here (slot or collector opening height, gap) means re-machining the MK-27 nozzle or collector body: a few BYU shop hours, not costed in this file.
