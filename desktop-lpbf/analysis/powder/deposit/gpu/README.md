# Powder deposit DEM at real particle size on one GPU (DEME on BYU's ORC)

Issue #346. The LAMMPS runs in the folder above coarse-grain the hopper slice (l = 6, checked at l = 4) because a real-size slice has
about a million particles. These scripts run the same two problems at real size (l = 1) with
[Chrono DEM-Engine](https://github.com/projectchrono/DEM-Engine) (DEME 3.2.0; Zhang et al. 2024, Comput. Phys.
Commun. 300, 109196, doi:10.1016/j.cpc.2024.109196), one NVIDIA L40S per job on BYU's ORC cluster.

**None of this has run on a GPU yet.** What has been checked is listed under "What was verified".

## What runs where

| File | Runs on | What it does |
|---|---|---|
| `deme_common.py` | imported | The contact law as a DEME custom force model (CUDA source), materials, size classes, the vectorized packer, wall meshes, the host-side wall driver, dump writers |
| `hopper_deme.py prep` | CPU (job or login node) | MuJoCo motion table (`motor_mujoco.dem_motion`, as `hopper_dem.setup()`), initial fill of the V |
| `hopper_deme.py run` | GPU | The hopper slice: settle 0.04 s with the plug in, then `t_end` with the bed moving and the walls vibrating |
| `hopper_deme.py post` | CPU | `hopper_dem.post()` on the result, written as `out/powder/deposit/hopper_deme_<case>.json` |
| `spread_deme.py prep/run/post` | CPU / GPU / CPU | The spreading stroke, as `spread_dem.py`, 0.4 mm wide or across the plate; `run` calls `post` |
| `orc/env.sh` | ORC login node and jobs | Conda environment, repo clone, paths and JIT caches |
| `orc/hopper.sbatch`, `orc/spread.sbatch` | ORC, one L40S | One case per job |
| `orc/submit_all.sh` | ORC login node | Submits the cases (`smoke`, `hopper`, `spread`, `all`; `TEST=1` for `sbatch --test-only`) |

## The model, and how it differs from the LAMMPS runs

- **Same contact law.** `deme_common.JKR_MODEL` is LAMMPS's `granular` model as `dem.model()` writes it: JKR
  normal force with viscoelastic damping, Mindlin tangential, SDS rolling and Marshall twisting, with the history
  rotated and rescaled as LAMMPS does. The constants are parsed from the `dem.model()` string, so a change there
  carries over. The contact radius is solved by Newton's method in float; it matches LAMMPS's closed form to 4e-12
  in double (`deme_common.jkr_check`). Wall curvature: the cord and HSS nose use their own radius (`p_Rw`); LAMMPS
  treats region walls as flat.
- **Same geometry, materials and motion.** Wall prisms come from `hopper_dem.walls()`, the lip and cord positions
  from `hopper_dem.LIP`/`XC`, the cases from `hopper_dem.CASES` and `spread_dem.CASES` (with `__key=value`
  overrides). Walls are moved from the host every 0.1 ms (`--sub`) along MuJoCo's table.
- **No periodic boundary.** DEME has none. The slice is closed at y = 0 and y = W by frictionless, non-cohesive
  planes (mirror planes). The hopper default is W = 1 mm; `submit_all.sh hopper` also runs `t3_12V__W=2e-3` to
  check that the walls don't change the answer.
- **Sizes in 48 classes** (log-spaced over 20-75 um, one DEME template each, within 1.4 % in diameter).
- **Exits are counted, not deleted.** Spheres past the exit lines change family, lose all contacts and drift
  away; `exits.txt` has LAMMPS's columns and meaning.
- **The initial fill** reaches about 0.34 solid in the V before the settle (LAMMPS's RSA fill is similar).

## Install on ORC

Verified here (a GitHub runner with no GPU):

- `pip install "deme[cuda12]==3.2.0"` installs from PyPI in under a minute (manylinux x86_64 wheels for Python
  3.9-3.14; CUDA runtime and NVRTC come as pip packages). It needs a driver for CUDA 12.8 or later; the L40S nodes'
  580 driver (CUDA 13.0) qualifies.
- `import deme` works once `libcuda.so.1` can be found (tested with a stub driver library). On a login node with no
  NVIDIA driver it fails with `ImportError: libcuda.so.1`, so check the import inside a job.
- The custom force model compiles with the wheel's NVRTC for the L40S (sm_89), inside a mock kernel with DEME's
  own `CUDAMathHelpers.cuh`.

Not tested: any run on a GPU; DEME's own JIT of the full kernels; a source build or a container. The steps below
follow byu-vcl's `hpc/byu_rc` set-up (miniforge3 module, mamba env, pip with long timeouts, work in `~/vcl_hpc`).

```bash
# on an ORC login node (compute nodes have no internet)
# until PR 355 is merged, these files are on its branch: add -b claude/issue-346-20261210-1406
git clone --filter=blob:none https://github.com/vertical-cloud-lab/digital-alloy-lab.git ~/digital-alloy-lab
bash ~/digital-alloy-lab/desktop-lpbf/analysis/powder/deposit/gpu/orc/env.sh setup
bash ~/digital-alloy-lab/desktop-lpbf/analysis/powder/deposit/gpu/orc/submit_all.sh smoke
```

If the pip wheel fails on the nodes, the fallback is a source build of DEME (CMake, CUDA 12.8+ module, Eigen) as its
README describes. That route is a guess for ORC and has not been tried.

DEME compiles its kernels at run time. The first job can spend tens of minutes on this. `env.sh` keeps compiled
kernels in `~/vcl_hpc/deme_jit_cache`, shared by later jobs. Whether two jobs can safely write it at once is not
known; run the smoke jobs first, alone.

## Running

```bash
cd ~/digital-alloy-lab/desktop-lpbf/analysis/powder/deposit/gpu/orc
bash submit_all.sh smoke             # a 0.25 mm, 10 ms hopper slice and the 0.4 mm cord stroke (1 h limit each)
TEST=1 bash submit_all.sh all        # check every request with sbatch --test-only
bash submit_all.sh hopper            # 13 jobs, 24 h limit each
bash submit_all.sh spread            # 14 jobs at 0.4 mm and 4 across the plate, 8 h limit each
squeue --me
```

The last three hopper jobs come from the LAMMPS results: the motor braked 0.3 s into the stroke (the remedy in
`../../../../powder-deposit.md`, section 8) at real size, and a whole 3.6 s stroke at l = 2 with the motor on
throughout (as drawn) and pulsed. The whole stroke answers what the coarse runs couldn't: whether the pile against
the cord grows for the whole stroke or chokes the slit.

One case by hand, in a job or an interactive GPU session:

```bash
source orc/env.sh && activate
python hopper_deme.py run --case t3_12V            # prep runs first if needed
python spread_deme.py run --case cord_g40 --width 0.112
```

`QOS`, `TIME`, `GPUS` and `EXCLUDE` override the defaults (no QOS, so ORC puts the jobs on m13l with QOS gpu;
`l40s:1`; the A100 nodes excluded, as byu-vcl does).

## Expected GPU time

DEME's README gives about 1 h for 1e6 three-sphere clumps over 1e6 steps on RTX 3080s, about 8e8 sphere-steps/s.
The custom model here does more work per contact (a Newton solve, 8 history values). The estimates below assume
**1e8 to 3e8 particle-steps/s** on one L40S. Add the JIT compile on a cold cache, and the time to sync the host
every 0.1 ms (about 4,400 times per hopper run).

| Run | Particles | Steps | GPU time |
|---|---|---|---|
| Hopper T3, W = 1 mm | about 1.0e6 (1.14e6 asked at 0.42 solid in the V; the packer places about 72 %) | (0.04 + 0.40) s / 2.53e-7 s = 1.74e6 | 1.7e12 particle-steps: 1.6-4.8 h |
| Hopper T3, W = 2 mm | about 2.0e6 | 1.74e6 | 3.2-9.7 h |
| Spread, 0.4 mm strip | 1.29e4 powder + 1.3e3 bumps | (0.015 + 0.09 + 0.004) s / 5.67e-7 s = 1.92e5 | minutes (the GPU is mostly idle at this size) |
| Spread, 112 mm plate | 3.6e6 powder + 3.7e5 bumps | 1.92e5 | 7.7e11 particle-steps: 0.7-2.1 h |

The time step is `dem.timestep(E, 1, 0.20)`: E = 5 MPa for the hopper, 1 MPa for spreading. `progress.tsv` in
each case folder logs the wall time per chunk, so the first smoke job gives the real rate.

## How results come back

Results stay on ORC in `$DEME_WORK` (default `~/vcl_hpc/deme`):

- hopper: `hopper/<case>/` with `exits.txt`, `meta.json`, `motion.csv`, `dump.<step>.npz` every 5 ms, `final.txt`,
  `progress.tsv`, `wall.json`;
- spread: `spread/deme_<case>[_w<mm>]/` with `final.txt`, `dump/d.<step>.npz`, `progress.tsv`, `wall.json`, and the
  post's `spread_deme_*.json` in the ORC clone's `out/powder/deposit/`.

Run `hopper_deme.py post` on ORC or after fetching. byu-vcl's `orc.sh` has a tested way to bring results back: pack a
tarball on ORC into `~/vcl_hpc/fetch`, scrub `$HOME`, `$USER` and the uid from logs, then copy it to the runner over
the SSH control connection (`orc.sh fetch`). digital-alloy-lab has no ORC connection job yet. byu-vcl's
`hpc/README.md` ("For digital-alloy-lab") describes the port. Until then a person copies the tarball:

```bash
# after the posts have run on ORC: the small files per case, the logs, and the posts' JSON and figures
cd ~/vcl_hpc && find deme/hopper deme/spread \( -name exits.txt -o -name '*.json' -o -name motion.csv \
    -o -name progress.tsv \) | tar czf fetch/deme_runs.tgz -T - logs/dal-*.out
(cd ~/digital-alloy-lab/desktop-lpbf/analysis/out/powder/deposit && \
    tar czf ~/vcl_hpc/fetch/deme_post.tgz hopper_deme_* spread_deme_*)
```

Scrub the logs as byu-vcl's pack does before anything is posted. Dumps and `final.txt` stay on ORC (the
full-plate `final.txt` alone is about 0.6 GB of text). The MuJoCo table is sampled every 0.04 ms; pass
`--sub 4e-5` to follow it exactly.

## Gaps and guesses

- Nothing has run on a GPU. API calls were checked against DEME's source at commit `0f15962` (bindings, `API.h`,
  `APIPublic.cpp`, `AuxClasses.cpp`, the query kernels) and its Python demos (`ball_drop.py`, `centrifuge.py`,
  `single_sphere_collide.py`), and the run scripts were exercised end to end against a mock `deme` module.
- Mirror planes instead of periodic boundaries: compare W = 1 and 2 mm before trusting the hopper's numbers.
- Wall motion is set from the host every 0.1 ms (piecewise-constant velocity, exact position at each update).
  MuJoCo's table is sampled finer, so the highest vibration harmonics are smoothed.
- `SetFamilyExtraMargin` (3x JKR's pull-off distance) is assumed to be enough for DEME to hand the force model
  pairs that are just apart, so the JKR neck can hold in tension. It has not been checked on a GPU.
- Refill adds spheres while the run is going (`AddClumps` then `Update`), as DEME's `single_sphere_collide.py`
  demo does. That has not been tested at this scale.
- The 0.4 mm spreading strip is too small to use a GPU well. It exists to compare with LAMMPS.
- The throughput (1e8-3e8 particle-steps/s) is an estimate, not a measurement.
- The shared JIT cache and the source-build fallback are untested on ORC.
