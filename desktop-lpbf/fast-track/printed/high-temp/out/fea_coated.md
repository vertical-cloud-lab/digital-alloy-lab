# CalculiX reruns, issue 445: taped and painted printed parts

Made 2026-12-15 03:55 UTC by [`fea_coated.py`](../fea_coated.py), with [`../../fea_printed.py`](../../fea_printed.py)'s geometry, mesh, light model and boundary conditions. Surface values are estimates ([`../details.md`](../details.md#calculix-reruns) gives them).

## Recoater arm and bracket parked beside the bed (MK-28d/e)

| Material and surface | α 1070 | ε | Arm mean / max (°C), A 0.3, no dwell | Arm mean (°C), A 0.6, +10 K dwell | Bracket max (°C), A 0.3 | Tg (°C) |
|---|---:|---:|---|---:|---:|---:|
| 6061-T6 | 0.15 | 0.90 | 45.1 / 46.6 | 43.9 | 43.0 | – |
| 6061-T6, eps 0.1 | 0.15 | 0.10 | 45.5 / 47.0 | 44.1 | 43.3 | – |
| PPS-CF (FDM) | 0.90 | 0.90 | 99.5 / 132.6 | 76.3 | 121.0 | 100 |
| PPA-CF (FDM) | 0.90 | 0.90 | 99.5 / 132.6 | 76.3 | 121.0 | 85 |
| PPS-CF, Al tape (FDM) | 0.12 | 0.05 | 59.8 / 69.8 | 54.5 | 57.2 | 100 |
| PPS-CF, white coat (FDM) | 0.20 | 0.90 | 59.7 / 70.1 | 53.8 | 59.1 | 100 |
| PPS-CF, fouled coat (FDM) | 0.50 | 0.90 | 77.6 / 95.3 | 63.7 | 87.1 | 100 |
| PPA-CF, Al tape (FDM) | 0.12 | 0.05 | 59.8 / 69.8 | 54.5 | 57.2 | 85 |
| PPA-CF, white coat (FDM) | 0.20 | 0.90 | 59.7 / 70.1 | 53.8 | 59.1 | 85 |
| PPA-CF, fouled coat (FDM) | 0.50 | 0.90 | 77.6 / 95.3 | 63.7 | 87.1 | 85 |
| PC, white coat (FDM) | 0.20 | 0.90 | 59.4 / 70.3 | 53.3 | 60.1 | 145 |
| PPS-GF20 (FDM) † | 0.60 | 0.90 | 83.7 / 108.6 | 66.9 | 98.0 | 95.0 |
| PPS-GF20, Al tape (FDM) † | 0.12 | 0.05 | 59.6 / 70.0 | 54.0 | 57.9 | 95.0 |

† From a separate run (2026-12-15 05:03 UTC, 43,257 nodes); the other rows used 43,362 nodes. Gmsh meshes the same geometry slightly differently from run to run.

## Recoater stiffness at those temperatures

| Material and surface | T (°C) | Blade sag, full (µm) | Rise as the powder runs out (µm) | Creep in 10 h (µm, est.) | Drag z (µm/N) | Lift (µm/N) | f1 (Hz) | Drag z vs 6061 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 6061-T6 | 45 | 33 | 19 | 0 | 1.5 | 10 | 78 | 1x |
| PPS-CF (FDM) | 100 | 506 | 297 | 126 | 29.6 | 162 | 18 | 20x |
| PPS-CF, Al tape (FDM) | 60 | 325 | 190 | 81 | 19.1 | 104 | 23 | 13x |
| PPS-CF, white coat (FDM) | 60 | 325 | 190 | 81 | 19.0 | 104 | 23 | 13x |
| PPA-CF (FDM) | 100 | 467 | 274 | 156 | 27.0 | 149 | 19 | 18x |
| PPA-CF, Al tape (FDM) | 60 | 236 | 138 | 79 | 13.7 | 76 | 27 | 9x |
| PC, white coat (FDM) | 59 | 1,144 | 671 | 202 | 56.8 | 364 | 13 | 38x |
| PPS-GF20 (FDM) † | 84 | 540 | 316 | 135 | 26.2 | 162 | 19 | 17x |
| PPS-GF20, Al tape (FDM) † | 60 | 516 | 302 | 129 | 25.1 | 155 | 19 | 17x |

† From a separate run (2026-12-15 05:03 UTC, 47,357 nodes); the other rows used 47,286 nodes. Gmsh meshes the same geometry slightly differently from run to run.

## T3 slot nozzle body on the block (MK-27a on MK-27b), A 0.3

| Body and surface | Condition | α 1070 | ε | Mean (°C) | Lowest 2 mm (°C) | Exit face max (°C) | Body max (°C) | HDT 0.45 MPa (°C) | Tg (°C) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 6061-T6, eps 0.1 | bounding | 0.15 | 0.10 | 82.0 | 82.3 | 83.4 | 83.5 | – | – |
| PPS-CF (FDM) | bounding | 0.90 | 0.90 | 88.7 | 107.1 | 222.1 | 222.1 | 264 | 100 |
| PPS-CF, Al tape (FDM) | bounding | 0.12 | 0.05 | 68.7 | 103.4 | 140.3 | 146.5 | 264 | 100 |
| PPS-CF, white coat (FDM) | bounding | 0.20 | 0.90 | 72.8 | 103.3 | 150.1 | 150.1 | 264 | 100 |
| PPS-CF, fouled coat (FDM) | bounding | 0.50 | 0.90 | 79.9 | 105.0 | 158.3 | 158.3 | 264 | 100 |
| 6061-T6, eps 0.1 | calibrated | 0.15 | 0.10 | 52.0 | 52.4 | 53.8 | 54.0 | – | – |
| PPS-CF (FDM) | calibrated | 0.90 | 0.90 | 61.0 | 75.3 | 186.7 | 186.7 | 264 | 100 |
| PPS-CF, Al tape (FDM) | calibrated | 0.12 | 0.05 | 49.2 | 74.0 | 129.2 | 134.8 | 264 | 100 |
| PPS-CF, white coat (FDM) | calibrated | 0.20 | 0.90 | 50.8 | 73.6 | 129.6 | 132.7 | 264 | 100 |
| PPS-CF, fouled coat (FDM) | calibrated | 0.50 | 0.90 | 55.3 | 74.4 | 134.8 | 135.6 | 264 | 100 |
| PPS-GF20 (FDM) † | bounding | 0.60 | 0.90 | 80.1 | 105.0 | 191.1 | 191.1 | 236.3 | 95.0 |
| PPS-GF20, Al tape (FDM) † | bounding | 0.12 | 0.05 | 66.8 | 103.5 | 145.3 | 152.5 | 236.3 | 95.0 |
| PPS-GF20 (FDM) † | calibrated | 0.60 | 0.90 | 56.4 | 74.5 | 159.3 | 159.3 | 236.3 | 95.0 |
| PPS-GF20, Al tape (FDM) † | calibrated | 0.12 | 0.05 | 48.6 | 74.2 | 135.8 | 142.7 | 236.3 | 95.0 |

† From a separate run (2026-12-15 05:03 UTC, 87,198 nodes); the other rows used 87,155 nodes. Gmsh meshes the same geometry slightly differently from run to run.

## Issue 260's scatter case as it runs on the current CAD

[`../../fea_printed.py`](../../fea_printed.py) unchanged: since PR 418 the arm's end face sits 0.79 mm from the hopper face, so the 70 °C joint is empty. Run 2026-12-15 06:20 UTC (`fea_coated.py asis`).

| Material | A | Arm mean / max (°C) | Bracket max (°C) |
|---|---:|---|---:|
| 6061-T6 | 0.3 | 40.9 / 41.2 | 40.5 |
| 6061-T6 | 0.6 | 39.4 / 39.5 | 39.2 |
| PPS-CF (FDM) | 0.3 | 110.8 / 140.6 | 121.1 |
| PPS-CF (FDM) | 0.6 | 79.4 / 93.0 | 83.7 |

