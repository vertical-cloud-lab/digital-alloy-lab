# Powder deposit DEM at real particle size on one GPU (DEME on BYU's ORC)

Issue #346. The LAMMPS runs in the folder above coarse-grain the hopper slice (l = 6, checked at l = 4) because a real-size slice has
about a million particles. These scripts run the same two problems at real size (l = 1) with
[Chrono DEM-Engine](https://github.com/projectchrono/DEM-Engine) (DEME 3.2.0; Zhang et al. 2024, Comput. Phys.
Commun. 300, 109196, doi:10.1016/j.cpc.2024.109196), one GPU per job on BYU's ORC cluster.

**They ran on 12 December 2026, on ORC's P100s rather than its L40S nodes.** The L40S partition was full, and
the scheduler's earliest start was a day away. The P100 partition is general access and non-preemptible, with a
3-day limit. Results and fixes are in the next section; the rest of this README describes the set-up as it now
stands.

## Real-size runs on ORC (12 December 2026)

### Spreading (`spread_deme.py`, E 1 MPa unless noted)

Both codes ran the strips at real size: LAMMPS on a CPU, DEME on a P100. Only DEME ran the 112 mm width.

| Case | particles | GPU time (P100) | packing in gap | solid laid (µm) | coverage | holes > D50 | Sa (µm) | CV per 0.1 mm | LAMMPS: coverage, holes |
|---|---|---|---|---|---|---|---|---|---|
| cord, 30 µm, 0.4 mm strip | 1.29e4 | 4 min | 0.205 | 10.8 | 38 % | 19 % | 20.8 | 0.40 | 42 %, 14 % |
| cord, 40 µm, 0.4 mm strip | 1.29e4 | 2.5 min | 0.224 | 13.1 | 45 % | 12 % | 23.0 | 0.32 | 44 %, 11 % |
| cord, 50 µm, 0.4 mm strip | 1.29e4 | 2 min | 0.234 | 14.3 | 51 % | 8 % | 22.3 | 0.31 | 46 %, 9 % |
| cord, 40 µm, E 5 MPa ¹ | 1.29e4 | 9 min | 0.213 | 10.9 | 42 % | 14 % | 19.4 | 0.28 | 44 %, 13 % |
| HSS, 40 µm, 0.4 mm strip | 1.29e4 | 25 min ² | 0.122 | 9.7 | 32 % | 26 % | 26.2 | 0.61 | 38 %, 23 % |
| **cord, 40 µm, 112 mm wide** (8 strips of 14 mm) ¹ | 3.61e6 + 3.7e5 bumps | 8 × 28-33 min = 3.9 GPU-h | 0.221 | 12.95 | 46 % | 12 % | 23.2 | 0.06 ³ | — |

¹ From the state at the end of the stroke (item 4 below); the other strips include the 4 ms tail.
² Shared one P100 with three other jobs; alone it would take a few minutes.
³ Each 0.1 mm of travel averages over 112 mm of width instead of 0.4 mm, so the CV is lower by averaging alone.

Over the 112 mm, the laid solid varies by 1.2 % (CV) from strip to strip (12.7–13.1 µm), and the coverage per mm
of width stays between 41 and 50 % (CV 3.5 %). So the 0.4 mm strip's statistics hold along the whole cord, with no
streaks. The plan took the plate's long side as the width. On FT-1T3 the cord spans the 51 mm side (the slit is
55.4 mm long) and the stroke runs along the 112 mm side, so this run covers twice the real width, over the strip's
3.6 mm of travel. Figures: `out/powder/deposit/spread_deme_vs_lammps.png` and `spread_deme_plate.png`.

### Hopper (`hopper_deme.py`, T3, 1.5 mm slit, E 5 MPa, no refill)

Slices 0.25 mm wide (0.5 mm in one run) between mirror planes, 2.1e5 spheres, against LAMMPS at l = 6 (and 4).
Times are from pulling the plug, after 0.04 s settled with it in.

| Case | Job time (P100) | DEME, real size | LAMMPS, coarse-grained |
|---|---|---|---|
| 12 V, 0.3 s | 2.1 h | 14.1 mg/mm; 52 mg/mm/s once flowing; sheet top 0.95 mm | 11.1 (l = 6), 11.5 (l = 4); 40–41 mg/mm/s; 0.91–0.92 mm |
| 12 V, 0.2 s, slice 0.5 mm wide (4.2e5 spheres) | 3.0 h | 8.90 mg/mm by 0.2 s (8.85 at 0.25 mm); sheet top 0.90 mm | — |
| motor off, Γ 1, 0.2 s | 1.6 h | 0.68 mg/mm, then nothing: arches | 1.8 mg/mm, then nothing for 0.4 s |
| motor off, Γ 0.5, 0.3 s | 2.1 h | 2.4 mg/mm by 0.05 s, then 38 mg/mm/s: doesn't hold | 2.4 by 0.05 s, holds ~0.2 s, then leaks at 40 |
| 12 V braked at 0.15 s, 0.3 s | 2.0 h | 10.6 mg/mm by 0.3 s, still 25 mg/mm/s | 9.8 by 0.3 s, 10.8 in all |

Figure: `out/powder/deposit/hopper_deme_vs_lammps.png`; the write-up is in section 7 of `powder-deposit.md`.

**GPU time in all** (`sacct`, P100s): the five hopper runs 10.8 GPU-hours, the 112 mm run 3.9, its first try (lost in
the tail, item 4) 4.4, the 0.4 mm strips 0.5, a hopper smoke run 0.3 and an interactive P100 used for tests 2.8:
about 23 GPU-hours. #354's doser cases add 3.4 for their tests, plus their full runs
(`out/doser-line/orc/README.md`).

### What had to change for DEME 3.2 at real size

1. **No overlaps at the start.** DEME 3.2 aborts on spheres that overlap when it starts ("Non-finite
   rollingResistanceLength"). The packers now:
   - use the template sizes (`deme_common.snap`), since the 48 class templates are up to 1.4 % larger than the
     packed diameters;
   - leave a 0.1 % gap after float32 rounding;
   - keep 1.001 r from the mirror planes and the cord.
   Separately, wall-wall pairs are switched off: their R* = 0 gives NaN in the force model.
2. **Mass properties read from memory.** With DEME's default of jitified mass properties and clump templates,
   1e-11 kg spheres get non-finite velocities as soon as real contacts form. The default Hertz model and the custom
   model both do this. `make_solver` calls `DisableJitifyMassProperties()` and `DisableJitifyClumpTemplates()`.
3. **The HSS and brush piles** were packed into the tool (the nose and body; the bundles) and blew up at the start.
   `inside()` now keeps them out.
4. **The tail.** `spread_dem.py` runs 4 ms more after the stroke with the tool still moving at V. That jams the
   pile left in front of the tool against the end wall at x = 6 mm. DEME aborts there on the squeezed spheres,
   where LAMMPS loses them quietly (`thermo_modify lost ignore`). All 8 strips of the 112 mm run finished the stroke
   and then aborted in the tail. `run` now writes `final.txt` at the end of the stroke and rewrites it if the tail survives.
   The measured zone ends 0.6 mm behind the tool's end point.
5. **Hopper refill does not work in DEME 3.2 here.** Spheres added mid-run (`AddClumps` + `Update`) are mostly the
   smallest size, because the refill draw clips to 20 µm. Within 2 ms of the first refill they reach 1–7 m/s, and
   about 4 ms later something runs away to 1e4 m/s. `DEME_DEBUG_FAST=1` prints the fastest owners each step.
   - Without refill, none of the original spheres goes fast.
   - A bare refill test (`AddClumps` + `Update` onto a settled bed, with the same custom model, moving meshes and
     family changes) runs cleanly: masses, moments of inertia, families and wall positions all stay right.
   - Capping the rolling spring and damper (`DEME_ROLL_CAP=0.15`) holds the refilled spheres near 1 m/s, but the
     runaway still comes.
   The cause is not found. The hopper runs therefore go without refill (`EXTRA=--no-refill`). At the default top
   of 10 mm, the 0.333 RSA fill settles to about 7.6 mm, close to LAMMPS's 7 mm head, and falls by under 1 mm
   over 0.2–0.3 s of discharge.
6. **Spreading with the motor on (cord_g40_12V)** aborts as soon as the stroke starts. MuJoCo's cord comes down to
   g_min = 11 µm over the bed, and a kinematic cord crushes the spheres under it. LAMMPS loses those spheres; DEME
   aborts. Not run.

A per-contact cap on the SDS rolling spring and damper is in `deme_common` (`DEME_ROLL_CAP`, off by default). For
a 20 µm sphere on a wall at dt = 0.2 t_R, LAMMPS's single kr and gr give kr R*² dt²/I = 1.3 and gr R*² dt/I = 1.8,
past the explicit limit. It did not cure items 5 and 6, so the runs keep LAMMPS's values.

### Measured speed

| Run | P100 rate |
|---|---|
| hopper slice, settle (plug in, walls still) | 4.1e7 particle-steps/s |
| hopper slice, walls driven from the host every 0.1 ms | 3.8e7–3.9e7 particle-steps/s (2.2e7–2.9e7 when two jobs share a node's PCIe) |
| 0.4 mm spreading strip (1.4e4 spheres) | 1e7–3e7 effective (the GPU is mostly idle) |
| 14 mm strip of the 112 mm run (4.5e5 spheres) | 5.4e7 particle-steps/s |

That is 2.5–8 times below the 1e8–3e8 this README assumed for an L40S before the runs. The L40S partition never came
free during the run, so how much faster an L40S is remains unmeasured.

## What runs where

| File | Runs on | What it does |
|---|---|---|
| `deme_common.py` | imported | The contact law as a DEME custom force model (CUDA source), materials, size classes, the vectorized packer, wall meshes, the host-side wall driver, dump writers |
| `hopper_deme.py prep` | CPU (job or login node) | MuJoCo motion table (`motor_mujoco.dem_motion`, as `hopper_dem.setup()`), initial fill of the V |
| `hopper_deme.py run` | GPU | The hopper slice: settle 0.04 s with the plug in, then `t_end` with the bed moving and the walls vibrating |
| `hopper_deme.py post` | CPU | `hopper_dem.post()` on the result, written as `out/powder/deposit/hopper_deme_<case>.json` |
| `spread_deme.py prep/run/post/merge` | CPU / GPU / CPU / CPU | The spreading stroke, as `spread_dem.py`, 0.4 mm wide or up to 112 mm (in `--parts` strips, then `merge`); `run` calls `post` |
| `real_size_figs.py` | CPU | The comparison figures (`strips`, `plate`, `hopper`) |
| `orc/env.sh` | ORC login node and jobs | Conda environment, repo clone, paths and JIT caches |
| `orc/hopper.sbatch`, `orc/spread.sbatch` | ORC, one GPU | One case (or one strip of a wide run) per job |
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
  planes (mirror planes). The real-size hopper runs use W = 0.25 mm (about 7 D50) and repeat the motor-on case at
  W = 0.5 mm to check that the planes don't set the answer. Spreading strips are 0.4 mm, as in LAMMPS.
- **Sizes in 48 classes** (log-spaced over 20-75 um, one DEME template each, within 1.4 % in diameter).
- **Exits are counted, not deleted.** Spheres past the exit lines change family, lose all contacts and drift
  away; `exits.txt` has LAMMPS's columns and meaning.
- **The initial fill** reaches about 0.33 solid in the V before the settle (LAMMPS's RSA fill is similar).
- **The time step** is `dem.timestep(E, 1, 0.20)`: E = 5 MPa for the hopper (2.53e-7 s), 1 MPa for spreading
  (5.67e-7 s). LAMMPS used a fraction of 0.15.

## Install on ORC

What worked on 12 December 2026, from a login node (compute nodes have no internet):

```bash
git clone --filter=blob:none --sparse -b <branch> https://github.com/vertical-cloud-lab/digital-alloy-lab.git ~/digital-alloy-lab/<name>
git -C ~/digital-alloy-lab/<name> sparse-checkout set desktop-lpbf/analysis
VCL_HPC_DIR=~/dal_hpc DAL_REPO=~/digital-alloy-lab/<name> bash ~/digital-alloy-lab/<name>/desktop-lpbf/analysis/powder/deposit/gpu/orc/env.sh setup
```

- `pip install "deme[cuda12]==3.2.0"` installs from PyPI in under a minute. `import deme` fails on a login node
  (no `libcuda.so.1`) and works in a job. The P100 nodes' driver runs the wheel's CUDA 12 kernels.
- DEME compiles its kernels at run time. The JIT cache in `~/dal_hpc/deme_jit_cache` is shared by all jobs; up to
  thirteen jobs at once shared it without trouble.
- Keep this repo's ORC work in `~/dal_hpc`, apart from byu-vcl's `~/vcl_hpc`.

## Running

The L40S partition (`m13l`) was full all day; the P100 partition (`m9g`) had idle nodes. Override the defaults in
`submit_all.sh` (`GPUS=l40s:1`), or submit by hand from `~/dal_hpc` as this run did:

```bash
cd ~/dal_hpc
export VCL_HPC_DIR=~/dal_hpc DAL_REPO=~/digital-alloy-lab/<name>
export ORC_HERE=$DAL_REPO/desktop-lpbf/analysis/powder/deposit/gpu/orc
# a hopper slice, without refill (see item 5 above)
CASE=t3_12V__W=0.00025__t_end=0.3 EXTRA=--no-refill sbatch -p m9g --gpus=1 --time=04:30:00 --export=ALL $ORC_HERE/hopper.sbatch
# a 0.4 mm spreading strip
CASE=cord_g40 WIDTH=0.0004 sbatch -p m9g --gpus=1 --time=01:00:00 --export=ALL $ORC_HERE/spread.sbatch
# 112 mm of cord as 8 strips of 14 mm, then the merge
for k in 0 1 2 3 4 5 6 7; do
  CASE=cord_g40 WIDTH=0.112 PARTS=8 PART=$k sbatch -p m9g --gpus=1 --time=01:30:00 --job-name=dal-plate --export=ALL $ORC_HERE/spread.sbatch
done
source $ORC_HERE/env.sh && activate && cd $GPU_DIR
python spread_deme.py merge --case cord_g40 --width 0.112 --parts 8
```

A strip of the 112 mm run exits non-zero when the tail aborts (item 4 above); the end-of-stroke `final.txt` is still there. Run
`spread_deme.py post --case cord_g40 --width 0.112 --parts 8 --part <k>` on each before the merge.

`hopper_deme.py run` writes a dump every 5 ms, a row of `progress.tsv` per 2 ms chunk, and a log line every 10
chunks. `DEME_DEBUG_FAST=1` prints the
fastest spheres after each 0.1 ms sub-step. `hopper.sbatch` passes `EXTRA` on to `run` (e.g. `--no-refill`).

## How results come back

Results stay on ORC in `$DEME_WORK` (`~/dal_hpc/deme`):

- hopper: `hopper/<case>/` with `exits.txt`, `meta.json`, `motion.csv`, `dump.<step>.npz` every 5 ms, `final.txt`,
  `progress.tsv`, `wall.json`;
- spread: `spread/deme_<case>[_w<mm>][_p<k>of<n>]/` with `final.txt`, `dump/d.<step>.npz`, `progress.tsv`,
  `wall.json`, and the post's `spread_deme_*.json` in the ORC clone's `out/powder/deposit/`.

On 12 December the posts ran on ORC and the JSON files came back to the runner over the SSH control connection
of the ORC-connected Claude workflow (`scp orc:<path>`). Dumps and `final.txt` stay on ORC (the 112 mm run's eight
`final.txt` are about 0.6 GB of text). The MuJoCo table is sampled every 0.04 ms; pass `--sub 4e-5` to follow it
exactly.

## Gaps

- **Refill** (item 5 above) is the main gap for the hopper: without it the head falls a little over the run, and
  the whole 3.6 s stroke at l = 2, which needs refill, was not run.
- **Squeezed spheres abort the run.** DEME stops on a non-finite force where LAMMPS drops the sphere. That ended the
  spreading tail and the motor-on spreading stroke.
- **Mesh normals must face the powder.** DEME takes a triangle's normal for the outside, where LAMMPS and LIGGGHTS
  treat mesh walls as two-sided. #354's doser cord was wound inside out, and every doser case heated up until it was
  fixed; its auger tube had most faces the wrong way too (`out/doser-line/orc/README.md`). The wall meshes here (`deme_common.write_obj`) face outward: 12 of 12 faces
  for a box.
- Mirror planes instead of periodic boundaries: W = 0.25 and 0.5 mm are compared for the motor-on hopper.
- Wall motion is set from the host every 0.1 ms (piecewise-constant velocity, exact position at each update).
  MuJoCo's table is sampled finer, so the highest vibration harmonics are smoothed.
- `SetFamilyExtraMargin` (3x JKR's pull-off distance) hands the force model pairs that are just apart, so the JKR
  neck can hold in tension. The strips' coverage and packing agree with LAMMPS's, which suggests it works, but it
  was not checked on its own.
- The 0.4 mm spreading strip is too small to use a GPU well. It exists to compare with LAMMPS.
