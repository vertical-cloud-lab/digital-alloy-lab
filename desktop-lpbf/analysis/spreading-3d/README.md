# FT-1 powder spreading in 3D, at real particle size (issue 502)

**Status (18 December 2026, 00:00 UTC): a first answer from 36 finished cases and the 24-case hopper sweep.** About
50 more cases are running or queued on ORC (job IDs [at the end](#jobs-on-orc)). They cover the dose chamber, the
roller with one-sided feeds, the cord at 20 µm, 26 mm/s, the lab lots and the contact-set spread, so some answers below
are marked *pending*. Every number is labeled: *simulated* (this DEM, at real particle size), *model* (a calculation
from simulated or drawn numbers), *measured*, or *estimate*. Unless a line says otherwise, a number below is simulated
on the 12 mm plate section, 1 mm wide, with 30 µm layers at 40 mm/s, #346's spec powder (D50 37 µm, 20-75 µm) and
contact set (Γ 1 mJ/m², μ 0.5, μr 0.2), a 2× dose, and is the mean of layers 7-10 of 10 ("late").

## The answer so far

| Question | Answer |
|---|---|
| Which recoater? | **Keep the silicone cord.** It lays the best layer of the five tools with every feed, and it is the only one with a usable first layer on the bare plate. |
| Which layer thickness? | **30 µm with these powders.** At 20 µm the new layer covers 30 % instead of 41 %, and 35-38 % of the area is in holes. |
| Which feed? | **It hardly matters at a 2× dose:** the hopper's sheet, a pile and the doser line give the same layer. Two-sided is a little worse. The dose chamber is pending. |
| Which vibration setting? | **Keep 12 V and set the dose by the pulse.** 9-12 V give the most flow. From 100 to 250 Hz the frequency hardly matters. Amplitude matters at 100 Hz but not at 250 Hz. Off, the base powder arches and stops. |
| Is the Ø40 hopper's 42 g enough? | **Only if all 42 g is usable.** The steady layer needs the design's 0.1 g a stroke, so 42 g is about 420 strokes, or 12.6 mm of build (model). PR 511's 27.5 g usable is about 275 strokes, 8 mm, short of a 10 mm build. |
| Feed piston or vibrated hopper? | **Not settled yet** (pending: the chamber cases rerun with the fixed chamber). |
| What to change? | See [below](#what-to-change-in-the-design): plan about 6 recoats before the first scan, raise the Ø40 hopper's walls, and favor a low-cohesion powder over any tool change. |

![The five tools with every feed](out/tool_feed.png)

### Recoater: the cord

| Tool (hopper sheet; late) | solid laid ÷ 30 µm step | coverage by the new layer | area in holes wider than D50 | roughness Sa | layer 1 coverage (bare plate) |
|---|---:|---:|---:|---:|---:|
| silicone cord (FT-1's) | **0.49** | **50 %** | **9 %** | **33 µm** | **40 %** |
| steel blade (1 mm) | 0.42 | 41 % | 20 % | 42 µm | 3 % |
| rubber blade (2 mm) | 0.41 | 40 % | 21 % | 40 µm | 3 % |
| brush | 0.40 | 39 % | 23 % | 47 µm | 3 % |
| roller, counter-rotating Ø10 (two-sided feed) | 0.52 | 43 % | 14 % | 39 µm | 44 % |

- **The cord leads at every feed** (simulated): sheet, pile and doser line all give 0.49, 50 % and 9 %.
- **The biggest difference is the start.** On the bare plate, the cord's round underside presses powder into the 30 µm
  pocket and covers 40 % of it. The flat blades and the brush shear the heap past it and leave 2-4 % (fines only;
  [layer 1 from above](out/tops_layer1.png)). By layers 7-10 the blades have caught up to within 9-10 points of
  coverage, but they still leave twice the holes and a rougher bed.
- **The roller is not out.** It lays the densest layer of any tool (0.52) and covers 44 % of the bare plate. But its
  only finished case is the two-sided feed: four of its five one-sided cases diverged numerically and rerun at half
  the time step (pending).
- **Solid per layer:** in steady state the cord lays 14.7 µm of solid per 30 µm layer. That is 98 % of a half-packed
  layer (15 µm), the basis of the design's dose (simulated).
- **The tool's drag is small:** the cord pulls 0.04 N per meter of width in late layers. On the bare plate it pulls
  0.57 N/m (0.87 on the full Ø40 plate, 1.1 on the T3), which is 35-45 mN across a 40 mm cord (model).

![Layer by layer](out/layers.png)

![Layer 10 from above: where the new layer is on top](out/tops_layer10.png)

### Layer thickness: 30 µm

| Hopper sheet, late | step | solid ÷ step | coverage | holes | layer 1 coverage |
|---|---:|---:|---:|---:|---:|
| steel blade | 30 µm | 0.42 | 41 % | 20 % | 3 % |
| steel blade | 20 µm | 0.42 | 30 % | 35 % | 1 % |
| rubber blade | 20 µm | 0.43 | 30 % | 35 % | 1 % |
| brush | 20 µm | 0.43 | 30 % | 38 % | 1 % |
| silicone cord | 30 µm | 0.49 | 50 % | 9 % | 40 % |
| silicone cord | 15 µm | 0.39 | 28 % | 33 % | 4 % |

The bed packs the same at 20 and 30 µm (solid ÷ step 0.42-0.43 for the blades), but a 20 µm or 15 µm step is thinner
than most of a D50 37 µm, 20-75 µm powder. The new layer then covers less of the bed and leaves 1.7-1.8 times the
holes. The cord at 20 µm diverged numerically and reruns (pending). Thinner layers need a finer powder, such as a
15-45 µm cut; that has not been simulated yet.

### Feed

For each tool, the hopper's sheet, a pile and the doser line give the same late layer within 0.01 in solid ÷ step
and 1 point of coverage (simulated). With a 2× dose the tool reshapes any dose into the same rolling heap. Two-sided
recoat, where the dose alternates sides and every pass spreads, is a little worse for the cord: 0.48, 45 % and 12 %
holes, against 0.49, 50 % and 9 %.

### Powder and contact set: cohesion matters more than the tool

Issue 501's point for commercial AlSi10Mg is a 20-63 µm powder with Γ 0.2 mJ/m², μ 0.4 and μr 0.05. Spread by the
cord, it gives solid ÷ step 0.57, 59 % coverage, 3 % holes and Sa 20 µm. That is better than any change of tool. The
prior ensemble (Γ 0.5-3 mJ/m², low and high friction), the commercial cut at the base contact set, and the seven lab
lots are running (pending). Softening the contacts to E = 1 MPa doesn't change the first four layers: at 5 MPa they
cover 31-33 %, against 27-40 % at 1 MPa (simulated). The 25 MPa check diverged and reruns.

### Segregation, overflow and powder thrown into the box

- **No size segregation to speak of once the bed has built up** (simulated, layers 7-10). Every tool lays powder with
  a D50 of 37.7-37.9 µm by volume from a 37.2 µm dose, slightly coarse: 13-14 % above 53 µm against 12 %, and 8 %
  below 25 µm against 8.5 %. The first and last thirds of the plate differ by under 1 µm in D50.
- **Layer 1 is where it segregates.** On the bare plate the steel and rubber blades and the brush keep only fines:
  D50 25-27 µm, and 30-55 % of what they lay is below 25 µm. The cord lays the full size there (D50 37 µm, 8 % fines).
- **Overflow:** 54 % of each dose ends on the plate with the cord, 42-44 % with the blades and the brush, and 64 %
  with issue 501's commercial point (by volume, late layers). The rest goes to the overflow slots and the piston gaps,
  which sets the overflow bins' size: with the cord, about half of each 0.1 g dose.
- **Thrown into the box: essentially none.** At most 0-4 of the ~19,000 particles dosed per layer rise above 3 mm at
  any moment, and 34 with the cord at 15 µm. The DEM has no gas, so dust raised by the argon flow over the bed, the
  likelier source of fines on the window and the seals, is not in these numbers.

### Hopper vibration (real-size slice of each hopper, QFF-130DHVZ motor from MuJoCo)

| Run (the hopper moves with the stage, vibrating throughout) | discharge once flowing (mg per mm of slit per s) |
|---|---:|
| T3, 6 / 7.5 / 9 V | 33 / 36 / 48 |
| T3, 12 V waveform at 100 / 250 Hz | 41 / 44 |
| T3, 12 V, 0.5× / 2× amplitude (169 Hz) | 40 / 54 |
| T3, 12 V, 2× amplitude at 100 / 250 Hz | 55 / 41 |
| T3, 12 V, Γ 0.5 / Γ 2 mJ/m² | 62 / 43 |
| Ø40 (1.5 mm slit, 1 mm lips), 12 V / 7.5 V | 35 / 33 |
| Ø40, 12 V, 0.5× / 2× amplitude | 34 / 41 |
| Ø40, 12 V, braked at 0.15 s | 5.9 (6.8 mg/mm in all) |
| Ø40, motor off | 0 (1.0 mg/mm, then it arches) |
| Ø40, motor off, Γ 0.5 | 5.4 (it keeps leaking) |

- **Flow needs the vibrator** (simulated).
- **Frequency hardly matters.** At the 12 V amplitude, going from 100 to 250 Hz moves the T3's flow from 41 to 44
  mg/mm/s (+6 %).
- **Amplitude matters at low frequency only.** At 100 Hz, halving or doubling the amplitude moves the T3's flow by
  -22 % and +33 %. At 250 Hz it stays at 41-44. On the Ø40 at the 12 V frequency, the change is -2 % and +18 %.
- **For the T3 at 12 V itself**, #346's real-size run gave 52 mg/mm/s; this sweep didn't repeat it.
- **Any setting from 7.5 to 12 V flows**, so the setting isn't critical: the pulse length sets the dose. A
  lower-cohesion lot keeps leaking with the motor off, so a free-flowing commercial lot needs the slit's shutter, as
  the earlier work found.
- **Pulse-dosing while parked hasn't been run at real size yet** (job 16496092 is queued: 0.06 s and 0.1 s pulses on
  the Ø40). These runs vibrate while the hopper moves, which is the sheet feed. That mode lets out 35 mg/mm/s on the
  Ø40, about 1.6 g/s across its ~45 mm slit (model; the slit length is from the coarse-grained 0.11 g at 2.45 mg/mm).
  Vibrating through a 50 mm stroke at 26-40 mm/s would lay 20-30 times the 0.1 g dose (model), so FT-1 must dose
  parked, as designed.

![Hopper sweep](out/hopper.png)

### The Ø40 hopper's 42 g

- **The dose:** the design doses 0.1 g a stroke on the Ø40: 2 × a half-packed 30 µm layer, 0.050 g (fast-track
  `control/README.md`). In the simulated steady state the cord lays 14.7 µm of solid per layer, which is 0.049 g on
  the 39.8 mm plate (model). About 54 % of each dose lands on the plate and the rest overflows (simulated). So the
  0.1 g dose is about what the steady layer needs. The 1.5× and 3× dose cases are running.
- **The capacity:** 42 g at 0.1 g a stroke is about 420 strokes, 12.6 mm of build at 30 µm (model). That is enough for
  a 10 mm build (333 layers) but not for 15 mm.
- **Open PR 511** finds the hopper as drawn holds 27.5 g usable (model). That is about 275 strokes, 8.3 mm, short of
  a 10 mm build. PR 511's taller walls (59 g) would cover 15 mm.

### Feed piston (dose chamber) or vibrated hopper

- **Not settled at real size yet.** The 10-layer chamber cases from 17 December ran before the chamber fix. Steel,
  rubber and brush on the fixed chamber are running now. The cord and roller on the chamber rerun at half the time
  step, because the cord's chamber canary diverged as the floor rose for layer 2.
- **The one finished 10-layer chamber case can't be compared yet.** It is the cord at Γ 0.5 on the old code: no dose
  reached layers 1-4, and its later layers are still working off a catch-up surplus (36, 28, 19, 18, then 16 µm of
  solid).
- **The feed-shape result above matters here:** sheet, pile and doser line lay the same layer over 10 layers, which
  agrees with PR 474's finding that both feeds lay the same solid per milligram.

### What to change in the design

1. **Keep the cord.** Don't switch to a blade or a brush. Re-check the counter-rotating roller once its one-sided
   reruns land, since it may lay a denser bed.
2. **Keep 30 µm layers** with the current powders. Leave 15-20 µm for a finer cut, which isn't simulated yet.
3. **Plan about 6 recoats before the first scan.** With every tool, layers 2-5 lay 2-8 µm of solid where layers 7-10
   lay 12-15 µm. Layer 1 lays 12 µm with the cord and under 1 µm with the blades (simulated;
   [layers figure](out/layers.png)).
4. **Raise the Ø40 hopper's walls**, or plan a refill, for builds past about 8 mm (PR 511's 27.5 g as drawn).
5. **Keep the hopper at 12 V and dose parked**, calibrating the pulse per lot. Fit the shutter for a free-flowing lot.
6. **Choose the powder before the tool.** Issue 501's low-cohesion commercial point lays a better layer with the cord
   (0.57, 3 % holes) than any change of tool does.

### What changes from the earlier DEM

| Earlier conclusion (source) | Now: real size, 10 layers, 1 mm strip, 30 µm | Changes? |
|---|---|---|
| The cord is best of four tools. On one layer with a 40 µm gap: cord 43 % coverage / 14 % holes, HSS blade 28 % / 33 %, roller 14 % / 51 %, so "the roller is out" (issue 388, real size, 0.4 mm strip). | The cord is best of five (50 % / 9 %). The roller lays the densest layer (0.52) with 14 % holes, on the two-sided feed. | **The cord still wins. The roller is back in** (pending its one-sided reruns). The blades' deficit is mostly the first layers. |
| The first layer was the measure (#346, issue 388, PR 474: single layers on a bare plate). | Layers 1-5 lay a third to half the solid of layers 7-10. Blades cover 3 % of the bare plate and 41 % by layer 7. | **Single-layer results describe the start, not the build.** |
| 30 µm chosen; 15-20 µm never simulated for spreading (#260, #346). | 20 µm: 30 % coverage, 35-38 % holes. 15 µm (cord): 28 %, 33 %. | **Confirms 30 µm.** New: 15-20 µm is poor with these powders. |
| The gap barely changes packing: 0.22 at 30-50 µm (#346). | Solid ÷ step is 0.42 at both 20 and 30 µm (blades). | Same. |
| Hopper: 39 mg/mm/s at 12 V (×6 coarse-grained), 52 at real size; 28 at 7.5 V and 32 at 6 V. Off, it arches and stops (#346). | Real size: T3 33, 36 and 48 at 6, 7.5 and 9 V, and 41-44 at 12 V's amplitude from 100 to 250 Hz. Ø40 35. Off, it stops; at Γ 0.5 it leaks. | **Same picture.** New: amplitude matters, frequency hardly does, and 9 V isn't a weak point for flow. |
| The Ø40's re-cut slit, parked, gives 0.11 g from a 0.1 s pulse (×6 coarse-grained, `pareto/bed-recoater`). | Not yet at real size (job 16496092 queued). Moving with the vibrator on, real size lets out 35 mg/mm/s. | Pending. |
| 0.1 g a stroke; 42 g is about 420 strokes; PR 511: 27.5 g usable as drawn. | The steady layer needs about 0.1 g a stroke; half of it reaches the plate. | **Confirms the dose.** The capacity issue stands. |
| Feed piston: keep the hopper. The chamber packs denser on one first layer: 0.178 against 0.153, and 0.211 vibrated in one run (PR 474). | Feed shape doesn't change the 10-layer result. The chamber reruns are pending. | Pending. |
| Two-sided: the same second layer either way. A return at the layer's height drags it, 21 % less solid mid-stroke (`two-sided-recoat/`). | Two-sided cord: 0.48, 45 %, 12 % against 0.49, 50 %, 9 %. Return-before-step cases are running. | **Slightly worse**, consistent. |
| Doser line: "the layer is the cord's" (`doser-line.md`). | Doser line = sheet = pile for every tool. | Same. |
| Slow spreading helps: 50 mm/s instead of 150 gave 10-18 % more packing (#260, HSS blade). | 20 and 26 mm/s cases are running. | Pending. |

### Animations

The silicone cord and the steel blade on layer 1, on the bare plate. Particles are colored by diameter (light: 20 µm;
dark: 70 µm). The view is a cabinet projection of the 1 mm strip, and the camera follows the tool:

![Layer 1: cord and steel blade](out/anim_layer1_cord_vs_steel.gif)

The cord (best of the five tools) and the brush (worst) on layer 10:

![Layer 10: cord and brush](out/anim_layer10_cord_vs_brush.gif)

Make more with `render.py anim` (any cases, side by side) and `render.py tops --fresh` (from above).

## What is run

[`s3d.py`](s3d.py) runs FT-1's recoat in 3D on one GPU with Chrono DEM-Engine 3.2 (pyDEME), one sphere per powder
particle (no coarse-graining), layer after layer:

- **The strip.** A strip of the bed along the stroke, 1 mm wide (0.5 mm on the T3 full plate), closed across by
  frictionless, non-cohesive mirror planes as in #346 (DEME has no periodic boundary). Along the stroke, as drawn:
  end land, overflow slot, land, piston gap, build plate, piston gap, land, overflow slot. The plate starts one layer
  below the land and steps down a layer after every stroke. Powder buried deeper than 2.5 D50 freezes onto the
  plate, and powder in the slots and gaps is counted and removed.
- **The beds** (`cad/geometry.json`, from the fab models): the T3's 112 mm plate, the Ø40's 39.8 mm plate, and a
  12 mm section of plate with the T3's lands and slots (`sec`), which the many-case matrix uses.
- **Recoaters** (`--tool`): FT-1's 3 mm silicone cord in its clamp, as cut from the CAD
  ([`cad/`](cad/README.md)); a rigid 1 mm steel blade; a 2 mm rubber blade; a brush (three staggered rows of 60 µm
  bundles, #346's geometry); a Ø10 mm counter-rotating roller.
- **Feeds** (`--feed`): the hopper's sheet as #346's real-size slit lays it (0.95 mm tall at 0.5 solid); a pile; a
  doser line (a narrow 35° heap, as the powder-doser line lays it); the feed piston's dose chamber (PR 474: a chamber
  in the land whose floor rises each layer); two-sided recoat (the dose alternates sides and every pass spreads).
- **Powders:** #346's spec PSD (D50 37 µm, 20–75 µm) by default; a commercial 20–63 µm cut; the seven lab lots
  (`feedstock-mechanisms/data/al-lots-psd/`) sieved to 20–63 µm. As atomized, the lots run to 280 µm (D50 ~100 µm
  by volume), far coarser than a 30 µm layer, so they are not run unsieved.
- **Contact model:** Hertz–JKR with Mindlin friction and rolling resistance (`powder/deposit/gpu/deme_common.py`,
  #346's LAMMPS model ported to DEME). The base set is #346's: work of adhesion 1 mJ/m², sliding friction 0.5
  (0.4 on walls), rolling friction 0.2, E softened to 1 MPa. Issue 501's `posterior_v0.json` (17 Dec) is still its
  prior, and its lab-lot point is this base set. Until its posterior lands, the matrix runs a prior ensemble
  around it, plus 501's point for commercial AlSi10Mg (w 0.2 mJ/m², μ 0.4, μr 0.05).
- **Cord and roller overlap cap.** The rigid cord and roller sit at zero clearance on the rigid land, and crushed
  grains wedged under them. Their contacts cap the overlap at 0.15 of the grain's radius (`p_dcap`), so a wedged
  grain passes under at a bounded force, as it would under silicone.
- **Motion:** prescribed in-kernel (DEME family velocities) at ftctl's 40 mm/s. The return is either instantaneous
  (default) or simulated at 104 mm/s before the plate steps down, as FT-1 runs it (`--ret sim`).
- **Hopper vibration:** [`powder/deposit/gpu/hopper_deme.py`](../powder/deposit/gpu/hopper_deme.py) runs #346's
  hopper slice at real size, shaken by MuJoCo's model of the QFF-130DHVZ motor. `--f-hz` and `--a-scale` time-warp
  and scale its waveform, so frequency and amplitude can be swept apart.

## The cases ([`matrix.py`](matrix.py))

| Set | Cases | What |
|---|---:|---|
| m1 A | 25 | every tool × every feed: 12 mm section, 30 µm layers, 40 mm/s, 10 layers |
| m1 B | 8 | 20 µm layers (all tools, sheet); 15 µm (cord, steel, roller) |
| m1 C | 4 | 20 and 80 mm/s (cord, steel) |
| m1 D | 4 | the tool 10 and 20 µm above the land (cord, steel) |
| m1 E | 8 | commercial 20–63 µm and the seven lab lots (cord, sheet) |
| m1 F | 9 | prior ensemble: w 0.5/2/3 mJ/m², low and high friction (cord, sheet; cord, chamber; steel, sheet) |
| m1 G | 2 | the return simulated before the step, 30 and 20 µm |
| m1 H | 2 | dose 1.5× and 3× a layer |
| x | 3 | 501's commercial AlSi10Mg point; E 5 and 25 MPa |
| fl | 5 | the full Ø40 plate (cord or steel on the sheet; cord on the chamber; cord at 20 µm), 10 layers; the full T3 plate, 4 layers |
| hopper | 24 | T3 and Ø40: 6–12 V, frequency 100/169/250 Hz × amplitude 0.5/1/2×, w 0.5/2, pulse braked at 0.15 s, motor off |
| r3 | 10 | reruns at half the time step (`--dt-fac 0.1`) under their m1/fl/x names: the 6 cases that diverged at 0.2 t_R (4 roller cases, the cord at 20 µm, E 25 MPa), the cord and roller on the chamber, the cord on the chamber at Γ 2, the full Ø40 plate on the chamber |
| m2 | 7 | 26 mm/s, the `now` X-LSM150A's top speed (issue 544): every tool on the sheet; cord and steel on the chamber |
| cn3 | 2 | canaries for the half time step: the cord on the chamber, the roller on the sheet (2 mm plate, 3 layers) |
| hopper v2 | 3 | the Ø40 dosing parked at real size: 0.06 s and 0.1 s pulses, and 0.1 s at Γ 0.5 |

**The time step.** `s3d.py` steps at 0.2 of the smallest sphere's Rayleigh time by default. On 17 December, 6 of 59
10-layer cases and the cord's chamber canary diverged at that step: DEME aborts above 50 m/s, and their angular
velocities reached 10⁸ rad/s. The contact law's own notes (`deme_common.py`, SDS rolling) put the rolling spring's
and damper's explicit-step numbers for a 20 µm sphere at 1.3 and 1.8 at 0.2 t_R. At 0.1 t_R they fall to about 0.3
and 0.9 (model). The reruns use `--dt-fac 0.1`, which costs twice the GPU time. The cases that finished at 0.2 are
kept as they are.

## Running it on ORC

[`orc/`](orc/) holds the Slurm scripts. Every job sources `orc/env_s3d.sh`, which keeps every write (DEME's JIT
cache, CUDA's cache, matplotlib) under the run folder on scratch: ORC's home folder is at its file-count quota.

```bash
export RUN_DIR=~/nobackup/archive/dal_hpc/runs/<thread>-<run id>
RUN_DIR=$RUN_DIR CASES_FILE=$RUN_DIR/jobs/cases_m1.txt sbatch -p m13l,m9g --gpus=1 --array=0-61 \
    --time=1-00:00:00 --output=$RUN_DIR/logs/%x_%A_%a.out orc/s3d.sbatch
python orc/status.py $RUN_DIR/s3d m1_                      # progress and finish estimates
RUN_DIR=$RUN_DIR sbatch -p m12 --constraint=zen3 orc/post.sbatch   # post.py on every case (CPU)
python collect.py $RUN_DIR/s3d out && python figures.py out
python render.py anim out/cord_sheet.gif $RUN_DIR/s3d/m1_cord_sheet:cord
python render.py tops out/tops.png $RUN_DIR/s3d/m1_cord_sheet:cord $RUN_DIR/s3d/m1_steel_sheet:steel --layer 9 --fresh
```

On 17-18 December the `gpu` QOS's limit of 20 nodes per user held new GPU jobs. Short cases can run as a step inside an
allocation the thread already holds; the cn3 canaries ran that way (`srun --jobid=<job> --overlap --gres=gpu:1 ...`),
sharing a P100 with a full-plate case.

On 18 December, post-processing ran on the GitHub runner. The case folders were copied over ssh without their frames,
post.py, collect.py and figures.py ran there, and the text outputs went into [`out/cases/`](out/cases/).

## Jobs on ORC

As of 18 December 2026, 00:00 UTC. The run folder is `~/nobackup/archive/dal_hpc/runs/502-49981033648` (scratch);
its `jobs/job_ids.txt` lists every job.

| Job | What | State |
|---|---|---|
| 16478292 | hopper sweep, 24 cases | done, in `out/hopper/` |
| 16478496 | m1 matrix, 62 cases | 25 done 10 layers (in `out/`); 6 diverged (rerun in r3); tasks 31-53, 55, 57-60 running since 23:40 UTC (4-13 h each); 56 (cord, chamber, Γ 2) and 61 held or pending |
| 16478805, 16479012 | m1 chamber cases (fixed chamber) | steel, rubber, brush released (pending, behind the node limit); cord and roller still held, superseded by r3 |
| 16478497 | fl: full Ø40 and T3 plates | 4 running since 09:35 UTC 17 Dec (Ø40 at layers 4-5 of 10, T3 at 2 of 4; 1-2 more days); the Ø40 chamber held, superseded by r3 |
| 16479056 | x: 501's point, E 5 and 25 MPa | done (E 25 diverged, rerun in r3) |
| 16495819 | r3: half-time-step reruns, 10 cases | pending (node limit), up to 3 days each |
| 16495820 | m2: 26 mm/s, 7 cases | pending (node limit) |
| 16495821 | cn3 canaries | pending; the same two cases run now as steps 16478497_3.0 and 16478497_4.0 |
| 16496092 | hopper v2: the Ø40's parked pulses | pending (node limit) |

