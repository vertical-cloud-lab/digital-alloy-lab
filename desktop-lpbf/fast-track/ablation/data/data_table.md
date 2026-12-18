Everything below is either committed here or bundled from ORC. A file counts as kept once a copy with the same sha256 is off ORC.

**Committed in this repo** (188 files, 5.3 MB). The sha256 of every file but this README is in [`data/repo_files.csv`](data/repo_files.csv). [`orc-data/`](orc-data/) holds `MANIFEST.csv`, `REVIEW.json` and `BUNDLES` for `orc-data.yml`, which publishes the `results`, `sims`, `model`, `orc`, `figures` and `data` folders on Zenodo once Sterling dispatches it.

| Folder | What | Files | Size |
|---|---|---:|---:|
| `(top level)` | README, design, candidates, Slack draft | 3 | 14.1 kB |
| `figures/` | README figures | 3 | 430.2 kB |
| `model/` | system model, cost model, tables, figures | 14 | 105.3 kB |
| `orc/` | job wrapper, provenance, sbatch files, bundler, uploader | 9 | 24.5 kB |
| `results/cost/` | cost and part counts per ablation, the lean set | 3 | 12.1 kB |
| `results/` | effects, metrics, lookups, lean set, tables, recommended changes | 6 | 98.6 kB |
| `results/gas/` | purge factorial, T3 box, mesh check, leak model | 6 | 327.8 kB |
| `results/optics_melt/` | back-reflection factorial, window cone, Eagar–Tsai, laserbeamFoam sections | 11 | 1.5 MB |
| `results/recoat_control/` | DEM layers, hopper, ftctl runs, I/O reads | 31 | 403.4 kB |
| `results/reliability/` | Monte Carlo runs v1 and v2 (with their ORC bundles) | 4 | 70.6 kB |
| `results/screening/` | Morris and Sobol summary, sensitivity runs | 23 | 851.9 kB |
| `results/structure/` | modal cases, spot error, H1 and H2 thermal | 34 | 1.2 MB |
| `sims/gas/` | scripts | 12 | 30.2 kB |
| `sims/optics_melt/` | scripts | 8 | 63.8 kB |
| `sims/recoat_control/` | scripts | 10 | 37.4 kB |
| `sims/structure/` | scripts | 11 | 103.0 kB |

Run logs (`*.log`) are ignored by this repo's `.gitignore`; they are in the ORC bundles below.

**Bundled from ORC** (21 bundles, 8.8 GB): scrubbed per-job `tar --zstd` bundles, each also kept on ORC under `~/nobackup/archive/dal_hpc/runs/558-50184435306/bundles/`. Each campaign's `MANIFEST.csv` in `data/<campaign>/` lists every member with its sha256. The encrypted copies are the Actions artifact `orc-data-50184435306` (age, to the lab's ORC-data and transcript keys).

| Bundle | Jobs | Size | sha256 | Box | OneDrive | Artifact |
|---|---|---:|---|:---:|:---:|:---:|
| `control-ft.tar.zst` | 16498395 16498442 16498443 … (11 jobs, all in `bundles.csv`) | 368.3 kB | `0cef19bc270f7d99…` | ✅ | ✅ | ✅ |
| `dem-post.tar.zst` | 16498053 | 1.4 kB | `446c5cfa774c7d3a…` | ✅ | ✅ | ✅ |
| `gas-purge-a.tar.zst` | 16498461 16498462 16498463 … (10 jobs, all in `bundles.csv`) | 1.9 GB | `2dae973f9f0ebfc0…` | ✅ | ✅ | ✅ |
| `gas-purge-b.tar.zst` | 16498292 16498293 16498294 … (10 jobs, all in `bundles.csv`) | 1.4 GB | `18dfecb8b4ab1a2d…` | ✅ | ✅ | ✅ |
| `gas-purge-c.tar.zst` | n/a (no PROVENANCE.json) | 551.5 MB | `37d6efc0457944da…` | ✅ | ✅ | ✅ |
| `gas-purge-d-co800.tar.zst` | 16500912 | 1.1 GB | `9b1ec6686e61c748…` | ✅ | ✅ | ✅ |
| `gas-test-geom.tar.zst` | 16497934 16498286 16498390 16498536 | 13.8 MB | `9091face41c00af4…` | ✅ | ✅ | ✅ |
| `melt-et-xsec.tar.zst` | 16497984 16497985 16498281 … (10 jobs, all in `bundles.csv`) | 16.6 kB | `5a6495b15a14f2b3…` | ✅ | ✅ | ✅ |
| `melt-xsec-final.tar.zst` | 16497984 16497985 16498281 … (12 jobs, all in `bundles.csv`) | 10.7 kB | `bbbc66882aa723e3…` | ✅ | ✅ | ✅ |
| `melt-xsec-t2-t3b-T100.tar.zst` | 16497984 16497985 16498281 … (12 jobs, all in `bundles.csv`) | 1.3 GB | `f2da0a50d11380ed…` | ✅ | ✅ | ✅ |
| `optics-br.tar.zst` | 16498052 16498783 16498795 … (41 jobs, all in `bundles.csv`) | 521.1 kB | `caade7014fa8b2f6…` | ✅ | ✅ | ✅ |
| `optics-br_v1_no_mirror_metric.tar.zst` | 16498052 16498054 16498055 … (40 jobs, all in `bundles.csv`) | 459.4 kB | `9aac6dec78a88ee2…` | ✅ | ✅ | ✅ |
| `reliability-v1.tar.zst` | 16498051 16498074 16498075 … (141 jobs, all in `bundles.csv`) | 72.8 kB | `91811fc844242f6c…` | ✅ | ✅ | ✅ |
| `reliability-v2.tar.zst` | 16499867 16499868 16499869 … (15 jobs, all in `bundles.csv`) | 11.7 kB | `55e4dacb03fb0ab2…` | ✅ | ✅ | ✅ |
| `screening-v1-v2.tar.zst` | 16500135 16500136 16500137 … (18 jobs, all in `bundles.csv`) | 56.9 kB | `db11c1dc7d69a963…` | ✅ | ✅ | ✅ |
| `structure-ccxtest-logs.tar.zst` | 16497989 16498768 16498909 … (8 jobs, all in `bundles.csv`) | 351.3 MB | `4a866d2c21020ced…` | ✅ | ✅ | ✅ |
| `structure-h2.tar.zst` | 16497986 16498094 16498391 … (9 jobs, all in `bundles.csv`) | 1.1 MB | `73fda4c85e1948cb…` | ✅ | ✅ | ✅ |
| `structure-mesh.tar.zst` | 16499473 | 240.3 MB | `2841d04c3b373d75…` | ✅ | ✅ | ✅ |
| `structure-modal-a.tar.zst` | 16499270 16499273 16499274 … (7 jobs, all in `bundles.csv`) | 949.4 MB | `587b1b2328ad1e3e…` | ✅ | ✅ | ✅ |
| `structure-modal-b.tar.zst` | 16499270 16499271 16499272 … (7 jobs, all in `bundles.csv`) | 796.2 MB | `d3516527ebae0743…` | ✅ | ✅ | ✅ |
| `dem-cal.tar.zst` | 16498053 16499013 16499771 … (6 jobs, all in `bundles.csv`) | 74.0 MB | `436bd23625c51f07…` | ✅ | ✅ | ✅ |

**Jobs still running at 05:27 UTC** (2026-12-18), when this table was written. Their outputs are only on ORC until a later session bundles them:

| Job | Name | What | State | Folder on ORC |
|---|---|---|---|---|
| 16497984 | `abl558-melt-T25` | laserbeamFoam, 503 reference track on a 25 °C plate (both sections already settled) | running 4:29:06 of 1-12:00:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/melt` |
| 16499772 | `abl558-dem-hop` | DEM-Engine hopper on 501 posterior_v1: T3 hopper at 12 V and off (both cases on one GPU) | running 3:05:08 of 2-00:00:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/dem` |

**Not bundled, and still only on ORC:** see [`data/skipped.md`](data/skipped.md).
