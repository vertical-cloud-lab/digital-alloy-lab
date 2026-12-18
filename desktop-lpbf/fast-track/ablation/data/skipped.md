# Not bundled (ORC archive of issue 558)

All paths are relative to the run folder on ORC (`~/nobackup/archive/dal_hpc/runs/558-50184435306/`).

## Still running when the archive was cut (only on ORC)

| What | Folder | Size then | Why |
|---|---|---|---|
| DEM calibration, Slurm 16498053 (tasks 1 and 2) and 16499771 | `out/dem-cal/*` (cal_cord_doser, cal_cord_sheet, cal_cord_sheet_killed_16499012, cal_cord_two-sided, cal_steel_sheet, the two `t3_*` and two `hop_t3_*` cases) | about 0.4 GB | jobs still writing at 05:03 UTC; partial outputs not bundled |
| DEM hopper, Slurm 16499772 | `out/dem-cal/hop_t3_*`, `dem/logs/abl558-dem-hop_16499772.out`, `dem/logs/abl558-dem-cal_16498053_1.out`, `_2.out`, `abl558-dem-cal_16499771_0.out` | small | running |
| laserbeamFoam reference T25, Slurm 16497984 | `out/melt-T25/ref-T25`, `melt/cases/ref-AlSi10Mg-255W-1.25-s110-dx5-T25` | 2.0 GB | running (T100 finished and is bundled) |

Their other copies (Box, OneDrive, artifact) do not exist yet. A later session should bundle them with the same `orc/bundle.py` and spec files in `code/orc/`.

## Duplicates of bundled data

- `structure/archive/modal-*.tar.zst` (1.8 GB) and `SHA256SUMS.txt`: compressed copies of `out/structure-modal/<case>`, which is bundled in `structure-modal-a` and `structure-modal-b`.
- `gas/keep/out/gas-purge/*.tar.zst` (3.2 GB): compressed copies of `out/gas-purge/<case>`, bundled in `gas-purge-a` to `gas-purge-d-co800`.
- `reliability/*.tar.zst`: bundled as members of the reliability bundles (the unpacked `out/reliability-*` is bundled too).

## Code in git, environments, caches and clones

- Stream scripts at the top of each stream folder (`*.py`, `*.sh`, `*.sbatch`, task lists except `gas/purge_tasks.txt`, `gas/restart_tasks.txt`, `dem/cases.txt` and `structure/sims/cases.txt`, which are bundled): committed in the repo; each PROVENANCE.json records the commit and the input sha256 values.
- `repo/` (2.0 GB clone), `dem/repo`, `structure/h2/desktop-lpbf` (0.7 GB clone), `control/src`: checkouts of the repo.
- `control/venv`, `*/venv`, `dem/deme` (empty build folder), `cache/` (0.8 GB), `dem/cache` (4.2 GB): environments and caches; the environment lock is `envlock/env-lock.txt` (small, in the repo's provenance records).
- `structure/ccxtest` and `structure/slurm` are bundled (logs), `structure/sims` is code.

## Dropped for another reason

- `structure/h2/core.894689` (164 MB): a core dump from a crashed debugging run. It holds process memory (environment strings, paths) that cannot be scrubbed, and has no scientific content.
- `out/structure-modal/*/bin/ccx`: symlinks to the shared CalculiX install; stored as symlinks with a scrubbed target.

## Notes on the bundles

- `gas-purge-c` (`G2_door_bare_20_co50`, `T3_G1_none_dif_20_co150`) and `gas-purge-d-co800` have no PROVENANCE.json; their jobs had ended when bundled (no matching job in `squeue`), but their records are the logs and `post*.log` inside.
- `out/dem-cal/*` never had PROVENANCE.json (jobs predate the wrapper).
- Text members up to 600 MB (OpenFOAM `log.solve` files, VTK plane files) are scrubbed; binary members (HDF5, restart data, VTK binary) are copied as they are. The independent scan found no user name, home path, host name or uid in any text member; the e-mail pattern matches only random bytes in binary members.
- Melt campaign `melt-et-xsec` and `melt-xsec-final` repeat `melt/logs` and `melt/meltpool_summary.csv` as they stood at the time.
