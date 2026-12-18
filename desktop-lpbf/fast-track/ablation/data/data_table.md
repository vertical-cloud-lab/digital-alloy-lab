Everything below is either committed here or bundled from ORC. A file counts as kept once a copy with the same sha256 is off ORC.

**Committed in this repo** (157 files, 4.3 MB). The sha256 of every file is in [`data/repo_files.csv`](data/repo_files.csv).

| Folder | What | Files | Size |
|---|---|---:|---:|
| `(top level)` | README, design, candidates, Slack draft | 4 | 45.4 kB |
| `figures/` | README figures | 3 | 430.3 kB |
| `model/` | system model, cost model, tables, figures | 14 | 104.7 kB |
| `orc/` | job wrapper, provenance, sbatch files, bundler, uploader | 9 | 23.7 kB |
| `results/cost/` | cost and part counts per ablation, the lean set | 3 | 12.1 kB |
| `results/` | effects, metrics, lookups, lean set, tables, recommended changes | 6 | 98.6 kB |
| `results/gas/` | purge factorial, T3 box, mesh check, leak model | 2 | 112.8 kB |
| `results/optics_melt/` | back-reflection factorial, window cone, Eagar–Tsai, laserbeamFoam sections | 11 | 1.5 MB |
| `results/recoat_control/` | DEM layers, hopper, ftctl runs, I/O reads | 25 | 321.7 kB |
| `results/reliability/` | Monte Carlo runs v1 and v2 (with their ORC bundles) | 4 | 70.6 kB |
| `results/screening/` | Morris and Sobol summary, sensitivity runs | 3 | 162.3 kB |
| `results/structure/` | modal cases, spot error, H1 and H2 thermal | 34 | 1.2 MB |
| `sims/gas/` | scripts | 12 | 30.2 kB |
| `sims/optics_melt/` | scripts | 8 | 62.9 kB |
| `sims/recoat_control/` | scripts | 8 | 36.8 kB |
| `sims/structure/` | scripts | 11 | 103.0 kB |

Run logs (`*.log`) are ignored by this repo's `.gitignore`; they are in the ORC bundles below.

**Bundled from ORC:** not yet; see below.

**Jobs still running when this session ended.** Their outputs are only on ORC until a later session bundles them:

| Job | Name | What | State | Folder on ORC |
|---|---|---|---|---|
| 16497984 | `abl558-melt-T25` | laserbeamFoam, 503 reference track on a 25 C plate | running 2:19:27 of 1-12:00:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/melt` |
| 16497985 | `abl558-melt-T100` | laserbeamFoam, 503 reference track on a 100 C plate | running 2:19:27 of 1-12:00:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/melt` |
| 16498053_1 | `abl558-dem-cal` | DEM-Engine with 501 posterior_v1: blade, cord and two-sided layers | running 1:38:36 of 3:30:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/dem` |
| 16498053_2 | `abl558-dem-cal` | DEM-Engine with 501 posterior_v1: blade, cord and two-sided layers | running 1:38:36 of 3:30:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/dem` |
| 16498580_26 | `abl558-gas-t3` | OpenFOAM purge, T3 box | running 2:00:23 of 2:00:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/gas` |
| 16499771_0 | `abl558-dem-cal` | DEM-Engine with 501 posterior_v1: blade, cord and two-sided layers | running 55:29 of 2-00:00:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/dem` |
| 16499772 | `abl558-dem-hop` | DEM-Engine with 501 posterior_v1: hopper with and without vibration | running 55:29 of 2-00:00:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/dem` |
