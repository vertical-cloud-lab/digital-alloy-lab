# Doser line on ORC's GPUs: the first runs (12 December 2026)

#354's three DEM-Engine cases (`strip`, `push4`, `doser4`, in
[`../../../doser-line/orc/`](../../../doser-line/orc/README.md)) ran on 12 December 2026 in the same ORC session as
#346's real-size hopper and spreading runs (PR 355's branch).

- **Every case heated up and aborted at first:** particles at 7–24 m/s, then a non-finite force or the 50 m/s limit.
  Ten variants (twelve runs) didn't cure it, #346's own contact model among them.
- **The cause was the cord's mesh.** Its faces were wound inside out (fix 1 below). A bisection of `push4`'s settle
  found it: only the run without the cord stayed calm.
- **With the mesh fixed,** the `strip` smoke run completes, with DEME's Hertz model and with #346's JKR model. So does
  `push4` with #346's JKR model and its rolling cap.
- **`doser4`'s tube mesh had the same kind of fault** in most of its faces (item 4 below). With every face wound toward
  the powder, its smoke run completes too.
- **Running past this session:**
  - the full real-size `strip`, job 16313676, ~20 h (a frame every 30 min, 40 frames);
  - the full `push4`, job 16313638, ~1.3 h (24 frames over its 3 s stroke);
  - the full `doser4` (3.1 s at 120 rpm, 62 mm of gantry travel): job 16314104 failed at 0.93 s, when one parcel spun
    up to 2.6e10 rad/s as `push4`'s did before the rolling cap. It was resubmitted with the cap at 0.05 of the
    explicit limit (`DEME_ROLL_CAP=0.05`), job 16314775, ~1.4 h.
- No doser result is in yet, so the runner's coarse-grained results in `doser-line.md` are still unchecked at real
  size and at CG 4.

## Set-up

- ORC's L40S partition was full (the scheduler's earliest start was a day away), so the jobs ran on the P100
  partition (`m9g`): `SBATCH_PARTITION=m9g SBATCH_GPUS=1 bash orc_doser.sh smoke`, or `sbatch -p m9g --gpus=1`.
- `--E 1e6` throughout: 1 MPa rather than the script's 10 MPa. That is closer to the runner's 0.2–0.5 MPa, and the
  time step is three times longer.
- DEME 3.2.0 from pip (`deme[cuda12]`), the conda environment `dal-deme` from `orc_doser.sh setup`, and work in `~/dal_hpc`.

## What had to change before the cases would start

All of this is in [`orc_fixes.patch`](orc_fixes.patch), against `deme_doser.py`, `orc_doser.sh` and `make_inputs.py`
as they are on #354's branch (identical on PR 355's branch). Apply it with `git apply desktop-lpbf/analysis/out/doser-line/orc/orc_fixes.patch`.

1. **The cord mesh, wound inside out.** `write_obj_cylinder_y` wound every face of the cord (the 48 sides and both
   end caps) so that its normal pointed into the cord. DEME takes a triangle's normal for the outside, so spheres
   touching the cord from outside were handled as if inside it, and gained energy at every touch. That was the
   heating (below). The faces are now wound outward (checked: 192 of 192, against 0 of 192 before).
2. `DisableJitifyMassProperties()` and `DisableJitifyClumpTemplates()`. With DEME 3.2's default (mass properties
   compiled into the kernels), 1e-11 kg spheres get non-finite velocities as soon as contacts form. #346's runs hit
   the same problem.
3. `push4`:
   - it pushed the whole 80 mm the CG-11 twin laid, past both ends of the 57 mm cord and out of the box. It now cuts
     one 52 mm line, as `heap_push.line_from_case` does;
   - it dropped parcels at random into a triangular heap, where they overlapped, and DEME 3.2 aborts on overlaps at
     the start. It now stacks each 1 mm bin's parcels on an HCP lattice over the line's 8 mm footprint, and the
     settle slumps them into a heap.
4. `doser4`:
   - the box was ±30 mm in x, which cut off the tilted 6-turn tube (it reaches x = 40 mm); it is now −30..+50 mm;
   - the tube as one mesh patch gave a non-finite force at the first step; `SplitIntoConvexPatches()` fixes that;
   - **the tube's faces pointed the wrong way in most places.** `make_inputs.py` wrote `auger_triangles()` as they
     come, and LIGGGHTS takes mesh walls as two-sided, so it never mattered on the runner. The bore, the shelf at the
     top of the funnel, the cone, the exit throat and the flights' inner edges had their normals out of the powder, and
     both faces of each flight pointed up. `make_inputs.face_the_powder` now probes a point on each side of every face
     and winds the face toward the side the powder can fill. The 294 bore faces a flight covers are solid on both
     sides; they are wound inward. Checked: the bore 1,440 of 1,440 inward, the shelf 160 of 160 up, the flights'
     undersides 1,440 of 1,440 down, the 24 end caps out of the flights. A first version probed only 0.1 mm off each
     face, which left 6 faces wrong in the thin wedge where the first flight leaves the shelf; spheres that got into
     the wedge were thrown out of the funnel (job 16313765). It now probes closer, down to 1 µm, before it gives up.
5. New options:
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
   - `--jkr`: #346's contact model (`powder/deposit/gpu/deme_common.JKR_MODEL`) at zero adhesion, with the same
     friction, and #346's contact-detection settings. `DAL_DEPOSIT` points at #346's `powder/deposit` folder if
     this checkout doesn't have it;
   - `--like346`: the powder in a family of its own, one template per clump, and no box boundaries, as #346 sets up;
   - `--bisect` (`push4` only): `settle-only` writes a frame every 5 ms of the settle and stops; `no-cord`,
     `one-size` and `floor-wall` take out the cord, use one parcel size, or give the floor a wall material;
   - `EXTRA_ARGS` in `orc_doser.sh smoke`.

## What happened

| Job | Case (`--smoke`, `--E 1e6` unless noted) | Variant | Job time | How it ended |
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
| 16312664 | `push4` | `--jkr`: #346's JKR, Mindlin and SDS model at zero adhesion | 2.5 min | over 50 m/s |
| 16312665 | `strip` | `--jkr` | 3 min | over 50 m/s |
| 16312752 | `push4` | `--jkr --like346`: also the powder in a family of its own, one template per clump, no box boundaries | 2 min | over 50 m/s |
| 16312753 | `strip` | `--jkr --like346` | 3 min | over 50 m/s |
| 16312754 | `push4` | `--like346` with DEME's Hertz model | 14 min | GPU launch failure, after heating to 11.5 m/s |
| 16313131 | `push4` | `--jkr --bisect settle-only` | 3 min | calm to 30 ms of the settle, 7.2 m/s at 35 ms, over 50 m/s |
| 16313132 | `push4` | the same, `no-cord` | 3 min | **calm all 50 ms (0.19–0.39 m/s)** |
| 16313133 | `push4` | the same, `one-size` | 3 min | heats at 35 ms (3.7–7.5 m/s) |
| 16313134 | `push4` | the same, `floor-wall` | 3 min | heats at 35 ms (7.2 m/s) |
| 16313135 | `push4` | the same at 5 MPa | 3 min | heats at 30 ms (16 m/s) |
| 16313243 | `push4` | `--jkr --bisect settle-only`, **cord wound outward** | 3 min | calm all 50 ms |
| 16313245 | `strip` | base (DEME's Hertz), cord wound outward | 19 min | **completes**, fastest 0.22 m/s |
| 16313247 | `strip` | `--jkr`, cord wound outward | 4 min | **completes**, fastest 0.24 m/s |
| 16313244 | `push4` | base (DEME's Hertz), cord wound outward | 14 min | type 20 after heating to 10 m/s during the push |
| 16313246 | `push4` | `--jkr`, cord wound outward | 3 min | one parcel at 315 m/s and 7.7e7 rad/s: the rolling spring |
| 16313507 | `push4` | `--jkr` and `DEME_ROLL_CAP=0.15`, cord wound outward | 6 min | **completes**, fastest 0.79 m/s |
| 16313508 | `push4` | `--crr 0` (DEME's Hertz, no rolling resistance), cord wound outward | 14 min | GPU launch failure, after heating (1.7 m/s in frame 2) |
| 16313637 | `strip`, full (not smoke) | DEME's Hertz, cord wound outward | 1.5 min | cancelled: at the smoke's speed it needs ~77 h, so it was resubmitted with `--jkr` (job 16313676), ~20 h |
| 16313765 | `doser4` | `--jkr`, `DEME_ROLL_CAP=0.15`, tube wound toward the powder (first version, 0.1 mm probe) | 3.4 min | hot from 17 ms where the first flight leaves the shelf (7 m/s), then DEME's velocity limit |
| 16313887 | `doser4` | the same, every face wound toward the powder | 12 min | **completes**: 0.5 s at 120 rpm, 8,500 of 147,925 parcels out of the exit. The fastest is mostly under 0.7 m/s, with up to 9 parcels at 1–3.8 m/s near the first flight's lower end |
| 16314104 | `doser4`, full (not smoke) | the same | 26 min | one parcel at 4.4e4 m/s and 2.6e10 rad/s at 0.93 s (frame 18 of 60), then DEME's velocity limit |
| 16314775 | `doser4`, full | the same with `DEME_ROLL_CAP=0.05` | — | running at the end of the session |

Before the cord was fixed, the frames show the heating before the abort:

- **`strip`** starts calm (the fastest sphere at 0.09 m/s in frame 0). By frame 18 the fastest are at 10–11 m/s, all
  of them the smallest size (r 13 µm). 1,282 spheres are faster than 0.5 m/s, and some are thrown 3 mm up.
- **`push4`** is already hot in frame 0, after its 0.05 s settle: the fastest parcels are at 10–11 m/s. By frame 8,
  8,990 parcels are faster than 0.5 m/s, and some are thrown 55 mm up, out of the 12 mm box.

None of these changed it: no rolling resistance (`--crr 0`), the floor as an external object (`--ext-floor`),
#346's contact detection (`--safe`), contact detection at every step (`--cd-freq 1`), a third of the time step
(`--dt-frac 0.05`), synchronized stepping (`--sync`), #346's JKR model (`--jkr`), and #346's families, templates and
box (`--like346`).

**The bisection.** `push4` heats within its 0.05 s settle, so each test takes 3 min of GPU time. Frames every 5 ms
show the parcels in free fall (up to 0.4 m/s) until 30 ms. At 35 ms the slumping heap reaches the cord, which sits
fixed 1 mm beyond the heap's edge, and the speeds jump to 7 m/s. Without the cord the settle stays calm. With one
parcel size, a wall material on the floor, or 5 MPa, it heats all the same. The cord's OBJ had every face wound
inward (0 of 192 normals pointing out). With them wound outward, the settle is calm, and so is the `strip`, where the
heating had started as the cord reached the heap.

**What remains for `push4`:**
- with DEME's Hertz model it still heats once the push starts (10 m/s, then type 20);
- with #346's JKR model one parcel spun up to 7.7e7 rad/s. That is the SDS rolling spring, which at this time step
  is past its explicit limit for the smallest parcels, as #346's `deme_common.ROLL_CAP` comment works out;
- capped at 0.15 of that limit (`DEME_ROLL_CAP=0.15`), the smoke run completes;
- with DEME's Hertz model and no rolling resistance (job 16313508) it fails as well, so `push4` runs with #346's model.

## Next steps

1. **Fetch the three running jobs and compare them with the runner** (`doser-line.md` §2.2–2.4):
   - `strip_g80_jkr`: whether the heap lasts to x = 112 mm, and the thickness along x;
   - `push4_jkr`: the profile's CV against travel, against `../dem/` at CG 11;
   - `doser4_jkr_cap05`: the line's mass per mm and its CV along the gantry's path, against L4 at CG 11 (14.2 mg/mm, CV
     within the counting noise).

   Both use #346's JKR model at zero adhesion, with SDS rolling (μ_r 0.1, capped). The runner used LIGGGHTS's Hertz
   model with `epsd2` rolling, so the contact laws are close but not the same.
2. **The few fast parcels in `doser4`.** Its smoke run has up to 9 parcels at 1–3.8 m/s near the first flight's lower
   end, which sits on the shelf above the funnel, against a tip speed of 0.06 m/s. Check the full run's frames for
   them; if they grow, look at how that end meets the shelf.
3. **`push4` with DEME's Hertz model** fails during the push even with the cord fixed (jobs 16313244 and 16313508).
   The runs use #346's JKR model with the rolling cap.

GPU time: the 33 smoke and test jobs above took 3.4 GPU-hours on P100s. Some of the variants were first tried in an
interactive P100 allocation shared with #346's tests; that allocation's 2.8 GPU-hours are counted with #346's runs.
The two full runs come on top.

## Resume

From an ORC session (the repo's CLAUDE.md, "BYU supercomputer"), with #354's branch in `~/digital-alloy-lab/pr354`:

```bash
cd ~/digital-alloy-lab/pr354 && git apply ~/path/to/orc_fixes.patch       # or check out a branch with it applied
O=~/digital-alloy-lab/pr354/desktop-lpbf/analysis/doser-line/orc/orc_doser.sh
python ${O%/*}/make_inputs.py                     # doser4's tube, wound toward the powder, and its fill (in the dal-deme env)
SBATCH_PARTITION=m9g SBATCH_GPUS=1 EXTRA_ARGS="--E 1e6 --jkr" DEME_ROLL_CAP=0.15 bash $O smoke
tail -f ~/dal_hpc/logs/dal-doserline_<job>.out
```

The two full runs (submitted with `sbatch` from `~/dal_hpc`, `DAL_DEPOSIT` set to PR 355's `powder/deposit`):

```bash
squeue -j 16313676,16313638,16314775            # strip (40 h limit), push4 and doser4 (8 h limits)
ls ~/dal_hpc/doser-line/{strip_g80_jkr,push4_jkr,doser4_jkr_cap05}   # CSV frames, and meta.json once a run ends
# from a runner with the ORC connection: the frames are small enough to fetch whole
scp -r orc:dal_hpc/doser-line/push4_jkr orc:dal_hpc/doser-line/doser4_jkr_cap05 orc:dal_hpc/doser-line/strip_g80_jkr /tmp/doser-runs/
```

Outputs go to `~/dal_hpc/doser-line/<name>/`, with CSV frames and `meta.json`. Logs are in `~/dal_hpc/logs/`. The
core dumps from these aborts (and #346's) are in `~/dal_hpc/core.*`: 34 files, 79 GB at the end of 12 December. Nothing
reads them, so they can be deleted (`rm ~/dal_hpc/core.*`, left for a person to OK); `ulimit -c 0` in the job files
would stop new ones.
