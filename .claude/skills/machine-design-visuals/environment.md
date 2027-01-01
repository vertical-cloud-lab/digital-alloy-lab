# Running heavy design checks on a shared or CI machine

Several solvers and renderers at once can run a machine out of memory, and it may die without saying why. In the
worked example a cloud CI runner (4 cores, 15 GB, no GPU) just got a shutdown signal (exit code 143) 86 minutes into
running OpenFOAM, a DEM, MuJoCo and CAD sweeps together. Cap every heavy job, run heavy jobs one after another, and keep
results somewhere that outlives the machine.

## Memory

- Give every heavy job a hard cap. What ran was a wrapper, `capmem <limit> cmd ...`, around a user systemd scope:
  ```bash
  #!/bin/bash
  # limit like 3G, 3 (GB) or 500M; MemoryMax with no swap
  lim=$1; shift
  case "$lim" in *[GgMmKk]) ;; *) lim="${lim}G";; esac
  exec systemd-run --user --scope -q -p MemoryMax="$lim" -p MemorySwapMax=0 "$@"
  ```
  Solvers in Docker take `docker run --memory ... --cpus ...` instead. Set `OMP_NUM_THREADS` to 1 or 2 per job.
- Run the heavy checks in sequence from one script, each under its own cap and logging to its own file, with one
  summary line per step in a TSV.
- For parallel workers, add a shared ledger: each job reserves its GB, waits first come first served until the reserved
  total fits the budget, then runs under `capmem` (`memslot.py <GB> <cmd...>`; budget in `MEMSLOT_BUDGET`, 14 of 15 GB
  in the example).
- After about 4.5 h, processes inside a systemd scope could no longer reach the Xvfb display ("Render window is not
  current"). Test a render inside the cap late in a long run; the example then dropped the scopes and kept the ledger.
- Sizes from the example: caps of 4.5-5 GB for FEA, 4 GB for MuJoCo and a coarse CFD, 3 GB for the rest; a 4K
  renderer peaked at 3.1 GB and a 4K encoder at 1.3 GB. Retried with caps, the session that had died peaked at 8.2 GB.

## Time

- Give the agent a time budget and ask for a plan up front, in priority order. A session with no budget stopped after
  a 35-minute pass, and one that read its limit from a stale copy of its job config planned for half the real time.
- Some agent harnesses stop a background job after a fixed time (30 min in the example): run long jobs as detached
  processes and poll them.
- Most single cases took 1-25 min (a cold convex decomposition took 57); a round that re-ran every check and rendered
  the results took 1-6 h.

## Keep results

- Treat the machine's disk as temporary. Commit scripts and small results (Markdown and JSON tables, stills, the final
  video) as each piece finishes, so a stopped session's successor starts from the last push.
- Keep a one-command setup for a fresh machine (about 5 min in the example), and budget a full re-render into any
  video round whose frames were not kept.
- Several sessions on one branch: write to separate files and rebase before each push. Give parallel workers their own
  git worktrees, merge them, then re-run the checks on the merged model.

## Install and versions

- A Python 3.12 venv (made with uv): CadQuery 2.8 had no wheels for Python 3.14. Build it from the requirements file
  on a fresh machine before trusting the file; pycollada, scipy and imageio were missing until a fresh venv failed.
```
cadquery==2.8.0 cadquery-ocp==7.9.3.1.1 gmsh==4.15.2 trimesh==5.2.1 manifold3d==3.5.5 python-fcl==0.7.0.11 rtree==1.4.1
mujoco==4.0.1 coacd==1.0.14 pyvista==0.49.2 imageio==2.38.2 imageio-ffmpeg==0.8.1 pycollada==0.9.3 pillow==13.0.0
numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 shapely==2.2.0 networkx==3.7 lxml==6.1.3 opencv-python-headless==5.1.0.95
```
- From apt: calculix-ccx (2.21), gmsh, Xvfb, ffmpeg, libglu1-mesa, libosmesa6, libegl1. OpenFOAM v2406 as the Docker
  image `opencfd/openfoam-run:2406`. FreeCAD 1.0.2 AppImage (extracted) for CAM tool paths. LIGGGHTS 3.8: install route
  not recorded.

Source scripts: [rerun_all.sh](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/rerun_all.sh), [memslot.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/58d28d9044a9b71c8e5e3c47b972766795b12942/desktop-lpbf/cad/robotbuild/runner/memslot.py), [setup.sh](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/58d28d9044a9b71c8e5e3c47b972766795b12942/desktop-lpbf/cad/robotbuild/runner/setup.sh), [requirements.txt](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/requirements.txt)
