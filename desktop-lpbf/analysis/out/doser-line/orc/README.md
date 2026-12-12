# Doser line on ORC's GPUs: the first runs (12 December 2026)

#354's three DEM-Engine cases (`strip`, `push4`, `doser4`, in
[`../../../doser-line/orc/`](../../../doser-line/orc/README.md)) ran on 12 December 2026 in the same ORC session as
#346's real-size hopper and spreading runs (PR 355's branch). **None of them gives a result yet.** In every case the
particles heat up (speeds of 10–24 m/s), and DEME stops on a non-finite force. Seven variants did not cure it. The
runner's coarse-grained results in `doser-line.md` are therefore still unchecked at real size and at CG 4.

## Set-up

- ORC's L40S partition was full (the scheduler's earliest start was a day away), so the jobs ran on the P100
  partition (`m9g`): `SBATCH_PARTITION=m9g SBATCH_GPUS=1 bash orc_doser.sh smoke`, or `sbatch -p m9g --gpus=1`.
- `--E 1e6` throughout: 1 MPa rather than the script's 10 MPa. That is closer to the runner's 0.2–0.5 MPa, and the
  time step is three times longer. Even so, the full 4 mm `strip` was estimated at about 40 h on a P100.
- DEME 3.2.0 from pip (`deme[cuda12]`), the conda environment `dal-deme` from `orc_doser.sh setup`, and work in `~/dal_hpc`.

## What had to change before the cases would start

All of this is in [`orc_fixes.patch`](orc_fixes.patch), against `deme_doser.py` and `orc_doser.sh` as they are on
#354's branch (identical on PR 355's branch). Apply it with `git apply desktop-lpbf/analysis/out/doser-line/orc/orc_fixes.patch`.

1. `DisableJitifyMassProperties()` and `DisableJitifyClumpTemplates()`. With DEME 3.2's default (mass properties
   compiled into the kernels), 1e-11 kg spheres get non-finite velocities as soon as contacts form. #346's runs hit
   the same problem.
2. `push4`:
   - it pushed the whole 80 mm the CG-11 twin laid, past both ends of the 57 mm cord and out of the box. It now cuts
     one 52 mm line, as `heap_push.line_from_case` does;
   - it dropped parcels at random into a triangular heap, where they overlapped, and DEME 3.2 aborts on overlaps at
     the start. It now stacks each 1 mm bin's parcels on an HCP lattice over the line's 8 mm footprint, and the
     settle slumps them into a heap.
3. `doser4`:
   - the box was ±30 mm in x, which cut off the tilted 6-turn tube (it reaches x = 40 mm); it is now −30..+50 mm;
   - the tube as one mesh patch gave a non-finite force at the first step; `SplitIntoConvexPatches()` fixes that.
4. New options:
   - `--E` and `--width-mm`;
   - `--crr`: DEME's rolling-resistance coefficient, default 0.1;
   - `--safe`: contact detection as #346's runs do it (`SetMaxVelocity(2)`, automatic margin plus 0.2, abort above
     50 m/s) instead of `SetCDUpdateFreq(15)`;
   - `--rr capped`: DEME's Hertz model as a custom model, with the rolling couple capped at what stops the spin in
     one step and a guarded contact radius;
   - `--ext-floor`: the floor or deck as a massive fixed external object instead of `AddBCPlane`;
   - `--sync`: advance in synchronized 0.1 ms steps;
   - `--dt-frac` and `--cd-freq`: the time step as a fraction of the smallest Rayleigh time, and the steps between
     contact detections;
   - `EXTRA_ARGS` in `orc_doser.sh smoke`.

## What happened

| Job | Case (all `--smoke`, `--E 1e6`) | Variant | Job time | How it ended |
|---|---|---|---|---|
| 16309195, 16309196 | `push4`, `doser4` | as first written | 4 min | cancelled (the line cut and the box, item 2 and 3 above) |
| 16309194 | `strip` | base | 18 min | non-finite force, sphere–plane contact (DEME type 20) |
| 16309404 | `push4` | base | 19 min | type 20 |
| 16309405 | `doser4` | base | 3 min | type 20, at the first step (the tube as one patch) |
| 16309649 | `doser4` | convex patches | 1.5 min | type 20 |
| 16311682 | `push4` | `--crr 0` | 9 min | type 20 |
| 16311730 | `push4` | `--safe` | 1 min | type 20 |
| 16311731 | `push4` | `--safe --rr capped` | 3 min | sphere–sphere contact (type 17) |
| 16311842 | `push4` | `--safe --ext-floor` | 3 min | type 20 (an external plane is also an analytical contact) |
| 16312081 | `push4` | `--safe --sync` | 1 min | type 20 |
| 16312337 | `push4` | `--dt-frac 0.05` (a third of the step) | 11 min | type 20 |
| 16312338 | `push4` | `--cd-freq 1` (contact detection every step) | 10 min | type 20 |

The frames show the heating before the abort:

- **`strip`** starts calm (the fastest sphere at 0.09 m/s in frame 0). By frame 18 the fastest are at 10–11 m/s, all
  of them the smallest size (r 13 µm). 1,282 spheres are faster than 0.5 m/s, and some are thrown 3 mm up.
- **`push4`** is already hot in frame 0, after its 0.05 s settle: the fastest parcels are at 10–11 m/s. By frame 8,
  8,990 parcels are faster than 0.5 m/s, and some are thrown 55 mm up, out of the 12 mm box.

Ruled out as the cause:

- the rolling resistance (`--crr 0` heats too);
- the floor as an `AddBCPlane` (`--ext-floor` heats too);
- the contact detection interval and margin (`--safe` fails sooner, and `--cd-freq 1` fails within 2 frames);
- the time step (`--dt-frac 0.05` heats the same way);
- the host stepping (`--sync` fails as fast).

The same DEME build, the same P100s and the same modulus (1 MPa) run #346's spreading strips stably, at real size
with 1.3e4 to 4.5e5 spheres, and its hopper slices with 2e5 to 4e5 spheres over 0.3 s. The difference is the contact
model: #346 uses its own JKR, Mindlin and SDS rolling model (`powder/deposit/gpu/deme_common.JKR_MODEL`), while the
doser uses DEME's built-in Hertz–Mindlin with CoR damping and a constant rolling couple.

## Next steps

1. **Run the doser on #346's contact model.** `deme_common.make_solver` and its materials carry over, and Γ = 0 gives
   #354's cohesionless powder. Its SDS rolling is the spring-dashpot rolling of LIGGGHTS's `epsd2`, which the
   runner's DEM used, so it is the closer match to the runner anyway.
2. **Two more `push4` smoke tests ruled out the time step and the contact detection** (`--smoke --E 1e6`):
   - a time step a third as long (`--dt-frac 0.05`, job 16312337) heats the same way: 10.5 m/s and 5,982 parcels
     faster than 0.5 m/s by frame 7, some thrown 55 mm up, then type 20 after 8 frames;
   - contact detection at every step (`--cd-freq 1`, job 16312338) is at 11.2 m/s in frame 0 and stops with type 20
     after 2 frames.

   So the heating doesn't come from the step or from contacts found late. It comes from the contact model or
   the materials it is given. DEME's Hertz model copied into a custom model (`--rr capped`) heats too.
3. If the built-in model has to stay, report it to DEME's forum with a rendering of the frames before the abort, as
   DEME's error message asks.

GPU time: the 13 batch jobs above took 1.5 GPU-hours on P100s. Some of the variants were first tried in an
interactive P100 allocation shared with #346's tests; that allocation's 2.8 GPU-hours are counted with #346's runs.

## Resume

From an ORC session (the repo's CLAUDE.md, "BYU supercomputer"), with #354's branch in `~/digital-alloy-lab/pr354`:

```bash
cd ~/digital-alloy-lab/pr354 && git apply ~/path/to/orc_fixes.patch       # or check out a branch with it applied
O=~/digital-alloy-lab/pr354/desktop-lpbf/analysis/doser-line/orc/orc_doser.sh
SBATCH_PARTITION=m9g SBATCH_GPUS=1 EXTRA_ARGS="--E 1e6" bash $O smoke
tail -f ~/dal_hpc/logs/dal-doserline_<job>.out
```

Outputs go to `~/dal_hpc/doser-line/<name>/`, with CSV frames and `meta.json`. Logs are in `~/dal_hpc/logs/`. The
core dumps from these aborts are in `~/dal_hpc/core.*`; nothing reads them, so they can be deleted.
