# Tools, versions, machine and run times

**Contents:** [The machine: a GitHub-hosted runner, no GPU](#the-machine-a-github-hosted-runner-no-gpu) · [Python packages (pinned, as committed)](#python-packages-pinned-as-committed) · [Solvers and system packages](#solvers-and-system-packages) · [Memory caps: what kept the runner alive](#memory-caps-what-kept-the-runner-alive) · [Run times and turns, from the logs](#run-times-and-turns-from-the-logs)

What the desktop LPBF runs actually used, from the committed `requirements.txt`, `rerun_all.sh`, the runner setup
script, the progress comments and the Actions logs. Where a line has no source, it was not confirmed.

## The machine: a GitHub-hosted runner, no GPU

- **Runner:** GitHub-hosted `ubuntu-26.04` image, version 20261111.196.1 (log of
  [run 44747064389](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44747064389)).
- **4 cores, 15 GB RAM, no GPU.** "the runner has 4 cores and 15 GB; one run on this branch died of OOM with several
  simulations at once" (header of
  [`rerun_all.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/rerun_all.sh)).
  Every render was CPU (VTK/pyvista under Xvfb, or MuJoCo's offscreen renderer). Nothing in the record used a GPU.
- **Python:** the runner's default `python3` was 3.14, "which cadquery 2.8 has no wheels for", so everything ran in a
  Python 3.12 venv at `/tmp/venv` (comment in
  [`runner/setup.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/58d28d9044a9b71c8e5e3c47b972766795b12942/desktop-lpbf/cad/robotbuild/runner/setup.sh)).
- **Agent:** Claude Code through `anthropics/claude-code-action@v1`, model `opus` (one run, round 8's first try, used
  `fable`), triggered by `@claude` comments. Job limit 360 minutes on `main`'s workflow; an older branch copy said 180
  ([c7212737569](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7212737569)).
- **Nothing persists between runs.** `/tmp` (venv, meshes, frames, caches) dies with the runner. Round 8 had to re-plan
  and re-render every chapter "because round 7's frames and trajectories were lost with its runner"
  ([c7184800318](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7184800318)). Fresh-runner
  setup took about 5 minutes with `runner/setup.sh`.

## Python packages (pinned, as committed)

[`desktop-lpbf/analysis/requirements.txt`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/requirements.txt):

```
cadquery-ocp==7.9.3.1.1   cadquery==2.8.0      coacd==1.0.14        gmsh==4.15.2
imageio-ffmpeg==0.8.1     imageio==2.38.2      lxml==6.1.3          manifold3d==3.5.5
matplotlib==3.11.2        mujoco==4.0.1        networkx==3.7        numpy==2.5.5
opencv-python-headless==5.1.0.95               pillow==13.0.0       playwright==1.65.2
pycollada==0.9.3          python-fcl==0.7.0.11 pyvista==0.49.2      rtree==1.4.1
scipy==1.18.1             shapely==2.2.0       trimesh==5.2.1       websocket-client==1.9.2
```

What each is for here: CadQuery builds every part and writes STEP; gmsh meshes for CalculiX; trimesh, manifold3d,
python-fcl and rtree do the interference and collision checks; CoACD makes convex pieces for MuJoCo; pyvista renders
stills and frames; imageio-ffmpeg writes GIF/MP4; MuJoCo runs the robot and module-swap scenes. Round 9's setup added
`numba` and the YouTube client libraries.

## Solvers and system packages

| Tool | Version | How it was installed | Source |
|---|---|---|---|
| CalculiX (`ccx`) | 2.21 | `apt-get install calculix-ccx` | low-profile.md §4.3; install scripts in the logs of runs [45963327959](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45963327959) and [46129462575](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/46129462575) |
| OpenFOAM | v2406 | `docker pull opencfd/openfoam-run:2406`, run with `docker run --memory ... --cpus ...` | same logs; `rerun_all.sh` header |
| LIGGGHTS | 3.8 | see [dem-liggghts.md](dem-liggghts.md) | progress comment [c7030227187](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7030227187); `dem_spread.py` docstring |
| MuJoCo | 4.0.1 | pip | requirements.txt |
| FreeCAD (CAM G-code for the real tool paths) | 1.0.2 AppImage, extracted | `curl` from FreeCAD's GitHub release | install scripts in the logs above |
| CAMotics (stock-removal check of the G-code) | not recorded here | the round-4 run fixed its install | [c7074633142](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074633142) |
| Xvfb, ffmpeg, ImageMagick, libglu1-mesa, libosmesa6, libegl1 | Ubuntu 26.04 packages | `apt-get install` | install scripts in the logs above |
| Kokoro-82M (TTS) and Whisper (transcript check) for the narrated video | not recorded here | on the runner | [issue #260 c7025716780](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260#issuecomment-7025716780) |

The install, as run at the start of PR #294's round 2 (from the log of run 45963327959; four jobs in parallel, each
logging to its own file; shortened here):

```bash
sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
    calculix-ccx gmsh xdotool ffmpeg x11-utils imagemagick wmctrl &
docker pull opencfd/openfoam-run:2406 &
python -m pip install --user --break-system-packages -q uv && ~/.local/bin/uv python install 3.12 \
  && ~/.local/bin/uv venv /tmp/venv --python 3.12 \
  && VIRTUAL_ENV=/tmp/venv ~/.local/bin/uv pip install -r desktop-lpbf/analysis/requirements.txt &
curl -fsSL -o FreeCAD.AppImage \
  https://github.com/FreeCAD/FreeCAD/releases/download/1.0.2/FreeCAD_1.0.2-conda-Linux-x86_64-py311.AppImage &
wait
```

`xdotool` and `wmctrl` are desktop-automation tools (the same prompt asked for headed Chromium with mouse automation);
the models don't need them.

## Memory caps: what kept the runner alive

Running OpenFOAM, the DEM, MuJoCo and CAD sweeps at once killed a run at 86 minutes (see
[failure-modes.md](failure-modes.md)). Three fixes followed, in this order:

1. **A hard cap per job** (round 8's `/tmp/capmem`, written in the session, from the log of
   [run 45770679576](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45770679576)):

   ```bash
   #!/bin/bash
   # /tmp/capmem <limit> cmd ...   limit like 3G, 3 (GB) or 500M; a user systemd scope with MemoryMax and no swap
   lim=$1; shift
   case "$lim" in *[GgMmKk]) ;; *) lim="${lim}G";; esac
   exec systemd-run --user --scope -q -p MemoryMax="$lim" -p MemorySwapMax=0 "$@"
   ```

2. **Run the heavy checks one after another, each under its own cap**, with
   [`rerun_all.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/rerun_all.sh):
   4.5 GB for the structural and hot-swap FEA, 5 GB for the module thermal model, 4 GB for the door-seal FEA, MuJoCo,
   the M50 operations sweep and the coarse CFD, 3 GB for the rest. Logs go to `/tmp/rerun/<step>.log`, one line per step to
   `/tmp/rerun/summary.tsv`.
3. **A shared ledger for parallel workers**, [`memslot.py`](memslot.py) (copied from
   [round 9's commit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/58d28d9044a9b71c8e5e3c47b972766795b12942/desktop-lpbf/cad/robotbuild/runner/memslot.py)):
   each heavy job reserves its GB, waits first-come-first-served until the total fits in 14 of the 15 GB, then runs.
   Round 9 then made `/tmp/capmem` a pass-through (`shift; exec "$@"`), because "after about 4.5 h of uptime processes
   inside a scope could no longer reach Xvfb ("Render window is not current"), so the ledger is the only guard"
   ([`runner/setup.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/58d28d9044a9b71c8e5e3c47b972766795b12942/desktop-lpbf/cad/robotbuild/runner/setup.sh)).

`rerun_all.sh` also sets `OMP_NUM_THREADS` to 1 or 2 for each job.

## Run times and turns, from the logs

Duration and turns come from each log's final result line; "API" means start and end times from the Actions API
because the downloaded log stops partway (the logs of rounds 8–10, #294 rounds 2–3 and version 4 include the
session's tool calls and stop 2–22 minutes in).

| Run | Date | What it did | Duration | Turns | Outcome |
|---|---|---|---|---|---|
| [44175484091](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44175484091) | 11-17 | low layout; first interference, MuJoCo and CalculiX | 88 min | 133 | success |
| [44603686881](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44603686881) | 11-19 | plate materials, first build animation | 48 min | 150 | success |
| [44642216392](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44642216392) | 11-20 | narrated video (issue #260) | 40 min | – | runner shut down (exit 143) |
| [44673179904](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44673179904) | 11-20 | follow-up simulations, first try | 86 min | – | runner shut down (exit 143) |
| [44747064389](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44747064389) | 11-20 | follow-up simulations, retry with caps: CFD, DEM, ops, FEA | 2 h 19 min | 178 | success |
| [44820172522](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44820172522) | 11-20 | UR12e and machinist review, first try | 30 min | 65 | out of usage credits |
| [44825064084](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44825064084) | 11-20 | same, retry: chamber rework, robot cell, full re-run | 4 h 22 min | 301 | success |
| [44988489128](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44988489128) | 11-22 | round 4: optics, electrical, interlock, CAMotics | 1 h 55 min | 122 | success |
| [45277676390](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45277676390) | 11-23 | round 5: not-done list, 7 workers | 2 h 14 min | 158 | success |
| [45518785837](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45518785837) | 11-25 | round 6: 8 workers, video v3 | 4 h 8 min | 204 | success |
| [45559848102](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45559848102) | 11-25 | PR #281 opened: sensors, melt-pool, plume and optics models (most commits) | 2 h 56 min (API) | – | out of usage credits at 09:14 |
| [45701973182](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45701973182) | 11-25 | round 7: robot-build video, 23 min long | 4 h 3 min | 428 | success |
| [45701968298](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45701968298) | 11-25 | PR #281 monitoring, continued | 1 h 52 min | 140 | success |
| [45750583417](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45750583417) | 11-26 | round 8, first try (`fable`) | 33 min | 123 | error |
| [45760549020](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45760549020) | 11-26 | PR #294 round 1: FT-0/FT-1/FT-1V CAD | 35 min | 88 | success |
| [45770679576](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45770679576) | 11-26 | round 8: video re-made | 2 h 23 min (API) | – | success |
| [45960315186](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45960315186) | 11-27 | round 9: audit fixes, first upload | 5 h 37 min (API) | – | success |
| [45963327959](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45963327959) | 11-27 | PR #294 round 2: vendor STEP, CFD, FEA, video | 5 h 6 min (API) | – | success after a credits retry |
| [45963412193](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45963412193) | 11-27 | PR #281 not-done list, finished | 3 h 31 min (API) | – | success after a credits retry |
| [46044443685](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/46044443685) | 11-27 | round 10: no real clipping | 4 h 23 min (API) | – | success |
| [46129462575](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/46129462575) | 11-28 | PR #294 round 3: re-run on CAD v2 | 2 h 2 min (API) | – | success after a credits retry |
| [46426899499](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/46426899499) | 11-30 | build animation version 4, 3840×2160 | 1 h 33 min (API) | – | success |

Per-model run times (single CalculiX case, one CFD case, one DEM case, one MuJoCo scene) are in each model's file.
