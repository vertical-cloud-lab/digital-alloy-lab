# ORC brief: the coupled FT-1T3 chamber model's 3D sweep (issue 424)

**Status: written, not submitted.** Nothing here has run on ORC. An approval-gated ORC session would run it, following
CLAUDE.md's ORC section ("ORC provenance and data retention"). Everything below was sized from runs on the GitHub runner.

## What it would run, and which question each group settles

| Group | Rows of `cases.csv` | Jobs | What | Why the runner couldn't |
|---|---|---:|---|---|
| A_mesh | 1-6 | 6 | REF 86 L/min and OPT 100 L/min, bed 200 °C, at the medium, fine and xfine meshes (0.49, 1.17, 2.8 M cells) | The runner reached fine (1.18 M) for REF: the peak shear converged to ±0.3 %. ORC repeats the ladder on one machine, adds OPT and goes to 2.8 M |
| B_sweep | 7-42 | 36 | Both nozzles × 60, 75, 86, 100, 110, 130 L/min × bed 200, 230, 260 °C, fine mesh | The runner's sweep is 6 flows at 200 °C on the medium mesh (485 k REF / 600 k OPT cells), with x-coarse alongside. This replaces Q3's response surface |
| B_provo | 43-44 | 2 | The two working points at Provo's 85.6 kPa | Same as B |
| C_hold | 45-47 | 3 | 5, 15 and 30 L/min with the walls at Q4's two-way temperatures | The purge-off case on the runner is xcoarse only |
| D_precice | 48-53 | 6 | The CalculiX bed coupled two ways through preCICE to the fine gas, A = 0.3, 0.45, 0.6, both nozzles | The runner coupled the xcoarse gas only |
| E_box | 54-57 | 4 | The box walls exchanged with the gas (two passes) at the fine mesh: the design point (box fan, ftctl's dwell) at A = 0.3, 0.45, 0.6, and the bound (no fan, planned duty) at A = 0.45 | The runner did all four at xcoarse, plus the bound at A = 0.3, and the design point at A = 0.45 on the coarse mesh |

## Size (`size_jobs.py`, written to `sizing.md`)

- **173 CPU-hours** for the 57 jobs, or **216** with 25 % for reruns.
- **About 39 GB** of fields on ORC, with every written time kept.
- Each job uses 8 cores and 4, 8 or 16 GB of memory (medium, fine, xfine). Set no QOS. Jobs with no constraint land on
  m8. `--constraint=zen3` gets the AMD nodes on m12, which should run faster. No GPU is needed.
- **The cost model**: buoyantSimpleFoam took 3.6e-6 to 6.7e-6 core-seconds per cell-iteration on the runner, measured
  on four meshes (xcoarse 86,526 cells, coarse 201,814, medium 485,272, fine 1,178,598: 6.4e-6). The sizing uses 8e-6 to cover slower m8
  cores and 80 % parallel efficiency. A preCICE case costs its fluid run × 1.3, and a box case × 2 (two passes).
- **Wall time**: with 12 jobs at a time, the campaign takes about 2 hours of fine-mesh work plus the 3 xfine jobs
  (about 6 h each on 8 cores). Order matters only for D and E, which start from group B's results.

## Setup (once, on a login node)

Work in `~/dal_hpc/runs/ft-coupled-424`. Run every command as `ssh orc 'bash -lc "<cmd>"'`.

1. **A worktree at the commit to run.** `git -C ~/digital-alloy-lab fetch -q origin claude/ft-coupled-cht-20261212`,
   then `git -C ~/digital-alloy-lab worktree add -q --detach ~/dal_hpc/runs/ft-coupled-424/repo <commit>`. Then
   `export REPO=~/dal_hpc/runs/ft-coupled-424/repo` in every job's environment.
2. **Python for the drivers.** `module load miniforge3`, then `conda create -y -p ~/dal_hpc/runs/ft-coupled-424/env python=3.12 numpy scipy`.
   Check `module avail` first in case the cluster's own Python stack already has numpy and scipy.
3. **The OpenFOAM image.** `apptainer pull ~/dal_hpc/runs/ft-coupled-424/sif/openfoam2406.sif docker://opencfd/openfoam-dev:2406`.
   This is the same image the runner used, as a SIF.
4. **The preCICE image.** Download the three files `../precice/INSTALL.md` lists and check their sha256 against it.
   Then run `apptainer build --fakeroot dal-precice2406.sif ../precice/apptainer.def` (same contents as
   `../precice/Dockerfile`). If `--fakeroot` is not allowed, build it on the runner instead, with `docker build` and
   then `apptainer build dal-precice2406.sif docker-daemon://dal-precice:2406`, and copy the SIF over with `scp`.
5. **Smoke test.** Run row 1 alone with `sbatch --array=1 --time=01:00:00 cht_sweep.sbatch` after cutting its
   iterations to 20 (`ITERS_SMOKE=20`). Check that `campaign/runs/REF86_200_medium/PROVENANCE.json` lists the inputs,
   the outputs and the lock.

## Submit (from `~/dal_hpc/runs/ft-coupled-424/campaign`)

```
sbatch --array=1-6 cht_sweep.sbatch           # A, the mesh ladder (the xfine rows: add --mem=16G --time=16:00:00)
sbatch --array=7-44%12 cht_sweep.sbatch       # B and B_provo
sbatch --array=45-47 cht_sweep.sbatch         # C, the hold flows with the hot walls
# once B's REF86_200_fine and OPT100_200_fine are done:
sbatch --array=48-53 precice_bed.sbatch       # D, the bed two ways through preCICE
sbatch --array=54-57 cht_sweep.sbatch         # E, the box walls and the gas
```

## Watch, bring back, report

1. **Watch.** Use `squeue --me`, and read each `campaign/runs/<case>/driver.log` as it lands. If a case fails, read
   its `log.buoyantSimpleFoam` and `driver.log`, fix the cause in the repo on the thread's branch, and resubmit that
   row alone. Cancel nothing you didn't submit.
2. **Close the campaign.** Run `python3 -I repo/desktop-lpbf/fast-track/analysis/coupled/orc/provenance.py manifest campaign`,
   then `... provenance.py scan campaign/runs/*/*.json campaign/runs/*/log.* campaign/MANIFEST.csv`, which must print
   `clean`.
3. **Bundle.** Make one `tar --zstd` per job of its run folder and its checkpoints, each under 5 GB:
   `tar --zstd -cf bundles/<case>.tar.zst -C campaign runs/<case> $(cd campaign && ls checkpoints/<case>_* 2> /dev/null)`.
   Add the bundles' sizes and sha256 to the report's data table.
4. **Bring back.** Copy the small files to the runner with `scp`: each run's `PROVENANCE.json`, `env_lock-*.txt`,
   `<case>.json` and `driver.log`, plus `MANIFEST.csv`. They go into `coupled/out/orc/` (about 2 MB). Upload the
   bundles to Box and OneDrive as CLAUDE.md says.
5. **Analyze on the runner:**
   - `python validate/validate.py` with the fine and xfine levels added to `LADDER` (the GCI on the finest three);
   - `python sweep/rs.py gas` with a `fine` entry added to `GAS_CASES` (the response surface at 1.18 M cells; add `fine` to
     the plot's mesh list too);
   - Q2's purge-off row from group C, Q1's from group D, and Q4's from group E, as the table below says.
6. **Report** in the thread, kept short:
   - the GCI and the shear verdict;
   - the refit surfaces;
   - what changed in the README's answer table;
   - the data table: file, size, sha256, where each copy lives, and what is still only on ORC.

  Never print the ORC username, home paths, the numeric user id or hostnames.

## Data kept (CLAUDE.md, "ORC provenance and data retention")

**Per job (`campaign/runs/<case>/`):**
- `PROVENANCE.json` (`provenance.py`): job id, array task, partition, node type, UTC start and end, exit code, commit,
  command, and the environment lock's sha256. It lists every input and output with size and sha256.
- The lock itself (`env_lock-<hash>.txt`): pip freeze, module list, the Apptainer version, both SIFs' sha256, and
  OpenFOAM's version inside the image.
- A copy of the Slurm script, `driver.log`, every solver log, and the `out/q3/<case>.json` summary.

**Checkpoints.** Every written time directory is kept. `lib.sh`'s `keep_checkpoints` copies each one aside under a dated
name (`campaign/checkpoints/<case>_t<time>_<UTC>.tar.zst`). The cadence is set by `lib.sh`: the gas writes every 200
iterations (`WRITE_EVERY`; the runner wrote only the last), and the coupled fluid every 250. CalculiX writes its `.frd`
every 40 windows. A job that hits its time limit restarts from its latest write (`startFrom latestTime`).

**Campaign.** Run `provenance.py manifest campaign` to write `MANIFEST.csv`, one line per file of every job.

**Where each copy goes:**
- **In the repo** (about 2 MB, well under the 50 MB cap): each job's summary JSON, `PROVENANCE.json` and lock, plus
  `MANIFEST.csv`. These go into `coupled/out/orc/`.
- **Box and OneDrive** (`BOX_ORC_UPLOAD_LINK`, `ONEDRIVE_ORC_UPLOAD_LINK`): per-job `tar --zstd` bundles of at most
  5 GB, holding the fields and checkpoints.
- **Zenodo**: the public copy, through `zenodo-dataset.yml` (`environment: orc-data`).

**Before anything leaves ORC:** run `provenance.py scrub` on the text outputs, and require `provenance.py scan` to
come back clean. This strips usernames, home paths, numeric UIDs, full hostnames and emails.

The ORC session's report ends with the data table: file, size, sha256, where each copy lives, and what is still only
on ORC.

## What comes back, and where it goes

| Group | Feeds |
|---|---|
| A | The GCI on the plate's peak and p99 shear and on its heat. This decides the three-bar shear verdict, or confirms the runner's |
| B | `sweep/rs.py gas`, the fine-mesh response surface for spatter, fume capture and shear against flow, nozzle and bed temperature |
| C | `q2_window/window.py`'s purge-off row, with the gas under the slide from the fine case |
| D | Q1's two-way row at the fine mesh, compared with the runner's xcoarse preCICE cases |
| E | Q4's wall temperatures at the fine mesh |
