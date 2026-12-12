# SAASBO + qNEHVI on the T3 bed's gas flow

Made by [`../bo_t3gas.py`](../bo_t3gas.py) from [`runs.jsonl`](runs.jsonl) and [`picks.jsonl`](picks.jsonl); every number here is an OpenFOAM simulation (k-ω SST `simpleFoam`, coarse mesh, about 225,000 cells) unless marked. The cases were run by [`../cfd/run_point.py`](../cfd/run_point.py), which drives the repo's own `gas_cases.py`, `make_case.py`, `gas_run_case.sh` and `gas_post.py` (`desktop-lpbf/fast-track/analysis/configurations/`, `analysis/cfd/`) without writing into them.

**Question.** The three-bar bed's peak shear is 0.106-0.142 Pa against the 0.118 Pa top of the 63 µm lift range. Is there an argon flow and a slot/collector geometry that keeps it under 0.118 Pa (scaled to the fine mesh) while the 3 mm sheet still covers the bars at 2.5 m/s, and at what argon flow?

**Space** (4 variables): lpm 60-100 (drawn 86); slot_h 2.5-5 (drawn 4); col_h 4-8 (drawn 6); screens 2-4 (drawn 3). **Objectives:** coverage up, shear × 1.16 (fine/coarse) down, argon down; fume caught ≥ 80 % as a constraint. Reference point (50.0, -0.118, -100.0).

**Runs:** 12 solved (2 seeds, 2 Sobol, 8 qNEHVI picks), 2 failed.

**Best design that passes** (fine-scaled shear ≤ 0.118 Pa, fume ≥ 80 %), most coverage: `bo06-1`: 90.4 L/min, slot 5 mm, collector 7.92 mm, 4 screens → coverage 85.7 %, shear 0.084 Pa coarse (0.097 Pa scaled), fume 86 %.

**Checked on the fine mesh** (1,571,295 cells): 0.093 Pa over the bars, 91 % of them at 2.5 m/s, 94 % of the fume caught; the plate's edge, outside the bars, 0.129 Pa. So the answer holds: a 5 mm slot, a collector opening of about 8 mm and 4 screens at 90.4 L/min keep the bars under the lift range's top, where the drawn nozzle at 86 L/min doesn't (0.142 Pa on its fine mesh).

**What the cases show:**

- The drawn nozzle at its 86 L/min puts 0.143 Pa on the bars once scaled to the fine mesh (0.123 Pa coarse; the repo's own fine mesh read 0.142 Pa), over the lift range's top. Turning the flow down to 70 L/min brings it under (0.097 Pa) but leaves only 33 % of the bars in the 2.5 m/s sheet.
- A taller slot is the lever. At 5 mm, the same 80-90 L/min leaves the slot slower and thicker, so the sheet 3 mm up keeps its speed while the shear at the powder falls by about a third. The SAAS fits put the flow and the slot height first for coverage and shear, and the collector's opening first for the fume (a 4 mm opening let a third of the fume escape).
- Best that passes: `bo06-1` (90.4 L/min, 5 mm slot, 7.92 mm collector opening, 4 screens): 86 % of the bars at 2.5 m/s, 0.097 Pa scaled, 86 % of the fume (coarse). The change from the drawn nozzle is two dimensions on the MK-27 drawings (and a 1 mm taller screen pack), made before the pieces are ordered.
- On the medium mesh (823,048 cells) `bo06-1` reads 0.070 Pa (0.092 Pa scaled to fine), 89 % of the fume and 67 % of the bars at 2.5 m/s (see the mesh check below).
- On the fine mesh (1,571,295 cells) `bo06-1` reads 0.093 Pa, 94 % of the fume and 91 % of the bars at 2.5 m/s (see the mesh check below).
- The front scores `bo06-1` on its finest re-run (fine).
- The front's `t3_gas = bo` level uses `bo06-1`: the best of the passing cases on the function score's own gas terms (shear 0.15, sheet 0.05, fume 0.05), with the drawn case's fine-mesh fume offset (+9.7 points) so that it is scored like the drawn level (`space.bo_best`).

**What matters (SAAS median lengthscales of the last fit; short = the output depends on it):**

| output | lpm | slot_h | col_h | screens |
|---|---|---|---|---|
| coverage | 1.04 | 2.00 | 5.93 | 3.85 |
| shear | 2.60 | 1.53 | 7.16 | 5.55 |
| fume | 3.19 | 1.75 | 2.46 | 4.07 |

## Mesh check

The BO ran on the coarse mesh and scaled the peak shear by the drawn case's own fine/coarse ratio. Its best case was re-run on the medium mesh (the repo's `medium` level), started from the coarse case's fields:

| case | mesh | cells | coverage (%) | peak shear over the bars (Pa) | p99 shear (Pa) | fume caught (%) | settled |
|---|---|---:|---:|---:|---:|---:|---|
| `bo06-1` | coarse | 231,563 | 85.7 | 0.0836 | 0.0803 | 86.0 | True |
| `bo06-1-medium` | medium | 823,048 | 66.7 | 0.0703 | 0.0657 | 88.6 | True |

Medium/coarse peak shear: 0.842; the drawn case's was 0.893 (0.109/0.122), and its fine/coarse 1.16. At the drawn case's fine/medium step (0.142/0.109 = 1.30) this case would read about 0.092 Pa on the fine mesh, against the 0.118 Pa top of the lift range.

The other numbers moved more. The share of the bars at 2.5 m/s fell from 85.7 % to 66.7 % (mean speed 3 mm up 2.78 to 2.56 m/s), where the drawn case's rose with each refinement (90.5, 95.9, 100 %), so that share is the least settled output. Fume caught went from 86.0 % to 88.6 % (the drawn case: 86.1, 89.6, 95.8 %). The plate's own peak shear, outside the bars, went from 0.098 to 0.116 Pa, close to 0.118 Pa: a fine mesh may put a strip of the plate's edge over it.

The front scores `bo06-1` with the medium values: peak shear 0.070 Pa, 0.092 Pa scaled to fine, 66.7 % of the bars at 2.5 m/s (not scaled), and 88.6 % fume caught plus the drawn case's fine-minus-medium step (6.25 points), 94.9 %. The pick among the cases stays on the coarse mesh, since only this one was re-run.
| `bo06-1` | coarse | 231,563 | 85.7 | 0.0836 | 0.0803 | 86.0 | True |
| `bo06-1-fine` | fine | 1,571,295 | 90.7 | 0.0926 | 0.0828 | 94.4 | True |

On the fine mesh `bo06-1` peaks at 0.093 Pa over the bars (medium 0.070 Pa, scaled to 0.092; fine/medium 1.32, against the drawn case's 1.30). It puts 90.7 % of the bars at 2.5 m/s (medium 66.7 %, coarse 85.7 %), and catches 94.4 % of the fume (medium 88.6 %). The front scores it on the fine values, with the shear as the range over the two finest meshes. So the share at 2.5 m/s went down and back up with refinement: it is the least settled output, as the gas-cfd run found for every 3D study.

Outside the bars, the plate's own peak is 0.129 Pa on the fine mesh, over 0.118 Pa; the drawn nozzle's is 0.172 Pa on its fine mesh (configurations results.json). So with either nozzle a strip at the plate's edge, beside the bars, can lift powder. Like the drawn level's, this case's score is over the bars.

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
| bo05-0 | qNEHVI | 85.8 | 5.0 | 7.5 | 3.0 | 70.4 | 0.0753 | 0.0876 | 0.0 | 84.9 | 2111 | True | True |
| bo05-1 | qNEHVI | 89.4 | 5.0 | 6.95 | 2.0 | 77.8 | 0.0808 | 0.094 | 0.0 | 82.4 | 2252 | True | True |
| bo06-0 | qNEHVI | 82.7 | 5.0 | 7.05 | 3.0 | 56.5 | 0.0707 | 0.0823 | 0.0 | 83.2 | 1963 | True | True |
| bo06-1 | qNEHVI | 90.4 | 5.0 | 7.92 | 4.0 | 85.7 | 0.0836 | 0.0973 | 0.0 | 86.0 | 2372 | True | True |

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
| 5 | qNEHVI | {'lpm': 85.8, 'slot_h': 5.0, 'col_h': 7.5, 'screens': 3} | 69.5 ± 12 | 0.0947 ± 0.018 | 5.084 |
| 5 | qNEHVI | {'lpm': 89.4, 'slot_h': 5.0, 'col_h': 6.95, 'screens': 2} | 74.2 ± 16 | 0.0959 ± 0.021 | 1.802 |
| 6 | qNEHVI | {'lpm': 82.7, 'slot_h': 5.0, 'col_h': 7.05, 'screens': 3} | 60.1 ± 6.4 | 0.0812 ± 0.0066 | 2.016 |
| 6 | qNEHVI | {'lpm': 90.4, 'slot_h': 5.0, 'col_h': 7.92, 'screens': 4} | 83.7 ± 14 | 0.106 ± 0.017 | 1.346 |

## Limits

- Coarse mesh only. The shear is scaled by today's CAD's fine/coarse ratio at 86 L/min (1.16); that ratio was not measured at the other geometries. The medium mesh read lower (0.109 Pa) and the fine higher (0.142 Pa), so the mesh study itself has not settled.
- The two seeds ran 800 iterations from rest; the picks ran 500 from the drawn 86 L/min case's fields (mapFields), averaged over the last 200. `settled` is the repo's own monitor check (`gas_post.run_converged`).
- The 0.118 Pa lift threshold is one published correlation for 63 µm powder (the configurations README).
- A geometry change here (slot or collector opening height, gap) means re-machining the MK-27 nozzle or collector body: a few BYU shop hours, not costed in this file.
