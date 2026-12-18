# Not bundled (ORC archive of issue 558)

All paths are relative to the run folder on ORC (`~/nobackup/archive/dal_hpc/runs/558-50184435306/`).

## Still running when the session ended (only on ORC)

| What | Folder | Size then | Why |
|---|---|---|---|
| DEM hopper, Slurm 16499772 | `out/dem-cal/hop_t3_*`, `out/dem-cal/t3_*`, `dem/logs/abl558-dem-hop_16499772.out` | small | running |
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
- `dem-cal` was added at 05:27 UTC, after the cord baseline (16499771_0) finished: the four calibrated-powder cases, the killed first
  cord attempt, the post-processing records (16503608, 16504651) and their logs. The cases themselves never had a PROVENANCE.json
  (their jobs predate the wrapper); the post-processing has one.
- `gas-purge-e-t3long` (06:09 UTC) is the T3 no-vent run continued from 1,710 to 2,500 s (16504853). Building it showed that
  `bundle.py`'s node-name pattern missed physics2's `phys-N-N` names; it was fixed first, so this bundle has none. The 21 bundles
  built before it may still hold such a name in a log from a physics2 job. They are only on Box, OneDrive and the encrypted
  artifact (none is public); rebuild them with today's `bundle.py` before anything publishes them.
- Text members up to 600 MB (OpenFOAM `log.solve` files, VTK plane files) are scrubbed; binary members (HDF5, restart data, VTK binary) are copied as they are. The independent scan found no user name, home path, host name or uid in any text member; the e-mail pattern matches only random bytes in binary members.
- Melt campaign `melt-et-xsec` and `melt-xsec-final` repeat `melt/logs` and `melt/meltpool_summary.csv` as they stood at the time.
