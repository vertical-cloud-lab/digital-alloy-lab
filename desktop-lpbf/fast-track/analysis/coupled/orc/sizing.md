# ORC campaign size (written by size_jobs.py)

Cost model: 8e-06 core-s per cell-iteration (runner-measured, scaled for ORC); 8 cores a job.

| Group | Jobs | CPU-hours | Disk (GB, binary + compressed fields, every write kept) |
|---|---:|---:|---:|
| A_mesh | 6 | 21.8 | 4.8 |
| B_sweep | 36 | 93.2 | 22.7 |
| B_provo | 2 | 5.2 | 1.3 |
| C_hold | 3 | 11.6 | 1.9 |
| D_precice | 6 | 20.2 | 3.8 |
| E_box | 3 | 15.5 | 3.8 |
| **Total** | **56** | **168** (with 25 % for reruns: 210) | **38** |

Each job's wall-time limit is twice its estimate on 8 cores, at least 1 h. Memory: 4 / 8 / 16 GB for medium / fine / xfine.
