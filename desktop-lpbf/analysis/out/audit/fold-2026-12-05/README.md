# The fold of 2026-12-05: what moved in the model, and what was re-run

PR 281 (in-situ monitoring, at `6d1a786`) and PR 270 (used and surplus listings, at `7a33b5f`) were merged into PR 266's branch
on 2026-12-05 (`e9f284c`, `0564a2c`). PR 270 touches no model or analysis file. This note says what the monitoring merge moved in
the CAD model, part by part, and what each re-run check gave before and after. Every table beside it is generated; the commands
are at the end.

**Later the same day, items 11 and 16 were decided and drawn** ([`decisions.md`](../../../../decisions.md)): the door's balance
springs and friction pack, and the left-wall purge tube withdrawn from outside. The side camera's hood is unchanged: the recoater
feedthrough now leaves under the camera. The door finding (§3) and the two failing monitoring-hardware steps (§3a) are fixed
there. The tables below are the fold's own results and are left as they were, but some reports they link to now hold the runs on
the model with items 11 and 16 (MuJoCo, the robot features' interference check, and the exact interference with and without the
monitoring hardware). With the monitoring hardware on, two steps now come before the left liner (the tube pulled out), so the
step §3a calls M3.6 is M3.8.

## 1. What moved

The model was recorded before the merge and after it, one row per part: name, bounding box, centre, volume, mass, material and
BOM line ([`model_snapshot.py`](../../../audit/model_snapshot.py)). Two records are compared part by part
([`model_diff.py`](../../../audit/model_diff.py)): a part has moved if its centre shifted more than 0.01 mm, and is reshaped if
its volume changed by more than 0.01 % or its bounding box by more than 0.01 mm.

| Comparison | M50 | S25 | L75 |
|---|---|---|---|
| **The default model, before and after the merge** (monitoring hardware off) | 2 moved, 274 unchanged ([table](merge-default-M50.md)) | 2 moved, 273 unchanged ([table](merge-default-S25.md)) | 2 moved, 274 unchanged ([table](merge-default-L75.md)) |
| **Monitoring hardware switched on**, against the merged default | 71 added, 2 replaced, 8 reshaped, 266 unchanged ([table](monitoring-on-M50.md)) | 68 added, 2 replaced, 5 reshaped, 268 unchanged ([table](monitoring-on-S25.md)) | 71 added, 2 replaced, 8 reshaped, 266 unchanged ([table](monitoring-on-L75.md)) |
| **The merged monitoring model against PR 281's own head** | 3 replaced, 2 moved, 2 reshaped, 338 unchanged ([table](monitoring-vs-pr281-M50.md)) | 3 replaced, 2 moved, 2 reshaped, 334 unchanged ([table](monitoring-vs-pr281-S25.md)) | 3 replaced, 2 moved, 2 reshaped, 338 unchanged ([table](monitoring-vs-pr281-L75.md)) |

- **The default model: two parts moved, in all three modules.** The PB2 box on the optics bridge and its four M4 screws moved
  12.00 mm in +x (from x −40 to −28, in `cad/electrical_parts.py`). PR 281 did that so its steep lid camera can pass up through
  a cut-out in the bridge beside the box's left tab. Nothing else changed shape or place. The model has 276 parts
  (275 on S25) and 290.88 kg, as before. (The mass budget in §3 prints 290.8 kg: it adds up its modules after rounding
  each to 0.1 kg.)
- **With the monitoring hardware on** (`build(monitoring=True)` or `LPBF_MONITORING=1`): 345 parts (341 on S25) and 300.98 kg
  on M50, 10.10 kg more. The 8 reshaped parts are the ones that gain ports, cut-outs or holes: the chamber frame, the lid, the left
  liner, the guard panels, the optics bridge, and in the module the rod end, heater block and radiation shields (the acoustic
  path, on M50 and L75 only, which is why S25 has 5). The 2 replaced are the coaxial photodiode chain, which becomes a 30 mm
  cage, and the back lower-left liner, which is cut back clear of the new back-wall window. The monitoring hardware is off by default, so every check
  below that does not say "monitoring on" is of the default model.
- **Against PR 281's own head, the merged monitoring model differs only where this branch changed after PR 281 branched off:**
  the rack frame (580 mm tall, was 560), its side panels, the process fibre's route, the hinge pins (17-4 PH, were 316), the
  guard panels (−0.016 % in volume) and the inlet-plenum screws and inserts (−1.14 mm in x). Every monitoring part is where
  PR 281 put it. So PR 281's own analyses of its parts stand, and the two branches' changes are tested together only by the
  checks in §2 and §3.
- **How close the two branches' changes come to each other** ([`gaps-branch-vs-monitoring-M50.md`](gaps-branch-vs-monitoring-M50.md),
  exact distances, [`merge_gaps.py`](../../../audit/merge_gaps.py)): 4.31 mm from the PB2 box's screws to the PB2 vent fan; 4.75 mm
  from the inlet-plenum screws to the back-wall window's clamp frame; 9.50 mm from the rack frame and its side panels to the
  plugs outside the guard's bulkhead. The re-routed fibre is not within 25 mm of any monitoring part.
- **What this branch itself had changed since its last interference run** ([`since-round6-M50.md`](since-round6-M50.md); `5b43043`
  of 2026-11-25 against `61c286c`, the head before the merge): the fibre, the rack frame and side panels, the guard panels and
  one inlet-plenum screw, from rounds 9 and 10 of the robot-build work. Today's runs are the first exact check of those too.

## 2. Interference

Six runs of [`analysis/interference.py`](../../../interference.py), two at a time: exact OpenCascade booleans on every candidate
pair, in six static states and eight sweeps each.

| Model | M50 | S25 | L75 |
|---|---|---|---|
| Default | 276 parts, **0** ([report](../../interference.md)) | 275 parts, **0** ([report](../../variants/interference-S25-S.md)) | 276 parts, **0** ([report](../../variants/interference-L75-L.md)) |
| Monitoring on | 345 parts, **0** ([report](../../monitoring/mech/interference-monitoring-M50-M.md)) | 341 parts, **0** ([report](../../monitoring/mech/interference-monitoring-S25-S.md)) | 345 parts, **0** ([report](../../monitoring/mech/interference-monitoring-L75-L.md)) |

## 3. The other checks, before and after

"Same" means the script reproduced the committed output with no difference in any number.

| Check | Script | Before | After |
|---|---|---|---|
| Every model part against the BOM | `analysis/audit/completeness.py` | 272 parts: 125 priced, 3 unpriced, 50 generic, 82 custom, 2 missing, 9 inconsistent, and the powder left out | same counts. With monitoring on (new): 341 parts: 165 / 5 / 59 / 100 / 2 / 9; of the 71 added parts, 45 map to line T4, 24 to T5, 1 to A2 and 1 to T2 ([`completeness-audit.md`](../../../../completeness-audit.md)) |
| One BOM | `analysis/audit/bom_reconcile.py` (new) | no check existed | every list agrees with its line ([`bom-reconcile.md`](../bom-reconcile.md)) |
| Mass on the tray | `analysis/mass_budget.py` | 290.7 kg | 290.8 kg: the committed file predated the 580 mm rack (side panels +0.13 kg). Not from the merge |
| Tray budget | `analysis/tray/tray_budget.py` | | same |
| Seals | `analysis/seals/seals.py` | | same |
| Mechanical checks | `analysis/mech/mech_checks.py` | | same |
| Joint calculations | `analysis/hotswap/joint_calcs.py` | | same |
| Electrical I/O list | `analysis/electrical/io_list.py` | 96 signals + PR 281's 29, appended by hand | same file, now from the generator (it used to drop the 29) |
| Electrical BOM rows | `analysis/electrical/bom_build.py` | | same, after the generator stopped adding to whatever `bom.csv` held |
| Power budget | `analysis/electrical/power_budget.py` | | same |
| Interlock logic | `analysis/electrical/interlock_logic.py` | P1–P8: 0 violations in 49 cases | same |
| Monitoring's mechanical checks | `analysis/monitoring/mech/mech_monitoring.py` | | same numbers. The output files are left as committed: their header would also re-date the CalculiX bridge-mode run, which was not repeated |
| Monitoring's BOM | `analysis/monitoring/fab/build_bom.py` | | same file, byte for byte |
| Hand operations, M50 | `analysis/ops/run_ops.py` | round 6 (2026-11-25, `results-M50-r6.md`): 98 pass, 1 warn, 24 fail; 99 / 1 / 23 once A2.36 was fixed and A2 re-run the same day | 99 pass, 1 warn, 23 fail: the same, step for step, as round 6 after its A2.36 fix. `results-M50.md` had been left at an older run (83 pass, 2 warn, 38 fail); it and the S25 and L75 files now hold today's runs. With the monitoring hardware on: §3a |
| Hand operations, S25 and L75 | the same, on round 6's selection of 8 operations | 20 pass, 3 fail each | same, step for step: 20 pass, 3 fail each (M8.1 to M8.3) |
| Optics BOM | `analysis/optics/optics_bom.py` | | same |
| MuJoCo | `analysis/mujoco_check.py` | the committed report was from 2026-11-21, on the 224-part model: 107 bodies, 5,693 convex pieces. Every contact a designed joint or a decomposition artefact. Gravity held the unlatched door shut up to 11.0°; past that it reached 1.71 m/s at its free edge and 13.4 N·m at the stop. On the tray in transit nothing slid or tilted up to 2 m/s² (1.4 mm in the combined case) | 123 bodies, 6,005 pieces, 61 min ([`mujoco.md`](../../mujoco.md)). Contacts: the same verdict. Tray transit: the same picture (0.004 mm at most up to 2 m/s²; 1.3 mm in the combined case). **The door result has changed: gravity no longer holds the unlatched door shut** (0° against 11°). The door with what it now carries is 2.30 kg (was 1.46), and released from closed it reaches 1.89 m/s at its free edge and 25.8 N·m at the stop. The piston axis needs 9.0 N peak and 6.9 N to hold (5.1 and 4.1). All of this comes from the model's changes since 11-21 (rounds 4 to 10), not from the merge, which moved only the PB2 box. See the note under the table |
| Robot operations (the arm on its mobile base: doors, plate, drawer, reservoir, blade, module, jar, vacuum, liners) | `analysis/robot/ops.py` | round 6's 18 jobs on the merged model of 2026-11-25 (`ops_r6b.json`): all pass. The four S25 and L75 plate jobs were last run on 2026-11-21 | 22 jobs, all pass ([`ops_fold.md`](../../robot/ops_fold.md)). Round 6's 18: the same verdicts, and the same frame counts and closest clearances in 16 of them (opening the chamber door now has 6.2 mm at its closest, was 2.5; the left liner's path is 3 frames longer). The PB2 box is the nearest part in none, before or after. The four S25 and L75 plate jobs pass with 0.2 to 1.3 mm at their closest (0.6 to 1.0 mm on 2026-11-21, before rounds 4 to 6 changed the modules). With the monitoring hardware on: §3a |
| The automation parts' interference (handles, actuators, grip fins, tags) | `analysis/robot/automation_check.py M50` | the committed report was of an earlier model with 11 automation parts: 0 interferences | 12 automation parts, 0 interferences in five states and four sweeps ([`automation_interference.md`](../../robot/automation_interference.md)) |
| Door seal (CalculiX, 10 load cases) | `analysis/seals/door_seal_fea.py` | round 6's 8 cases: the lowest squeeze is 15.2 to 23.9 %, by case | the same within meshing: the lowest squeeze agrees to 0.003 percentage points in every case, and no load, squeeze or safety factor moves by more than 1.5 %. The mesh is 76,223 nodes (76,165 to 76,609 in the committed cases). The run also gives two cases the committed table lacks, D1780 and F1200 ([`door-seal-fea-rerun.md`](door-seal-fea-rerun.md)). The committed files are left, because [`seals.md`](../../../../seals.md) quotes them |
| Hot-swap joints (CalculiX: plate lugs, block ledge, kinematic seat, screws) | `analysis/hotswap/hotswap_fea.py` | | the same within meshing. The largest change in a stress is 1.7 % (L75 block ledge: 45.8 to 46.6 MPa, its margin on yield 2.25 to 2.21). The plate lugs are 42.9 MPa on M50 (43.0) and 107.1 MPa on L75 (107.1). The committed files are left |
| Structural FEA (CalculiX): chamber, chamber with lid, lid, door, recoater, Z arm, optics bridge, window | `analysis/fea/fea.py` | cases 1, 1b and 6 last run on 2026-11-23; 2 and 4 on 2026-11-22; 3, 5 and 7 before 2026-11-22 (when runs began to be recorded) | every case run again ([`fea.md`](../../fea/fea.md) now holds this run). **The same within meshing in cases 1, 1b, 4, 5, 6 and 7:** the chamber 54.4 MPa (53.9), SF 5.1; with its lid 27.6 MPa (28.8), SF 10.0 (9.6); the recoater as built, blade 5.1 µm as before, still just over its 5 µm limit, hit SF 23.6 (24.1); the Z arm's tilt 7.0 µm; the bridge's f1 128 Hz; the window SF 46 (45). **Two cases rose and still pass, because their last runs were older than their parts, not because of the merge:** the lid (case 2) 50.5 MPa, SF 5 (47.3, SF 6; run 2026-11-22, before rounds 5 and 6 changed the lid), and the door (case 3) 10.0 MPa, SF 28 (7.2, SF 38), with its peak now in the 0.5 mm deboss of the logo added on 2026-11-23. The recoater's as-built body would not mesh: `clean()` left it invalid, so `fea.py` now meshes the fused body when that happens (44 faces against 39, 0.015 % more volume) |
| The module's heat | `analysis/thermal_module.py` | | same |
| The laser's heat, with the water-jacket table | `analysis/thermal_laser.py` | | same |
| Argon cross-flow CFD as drawn, coarse and fine meshes (OpenFOAM v2406 in Docker: 174k cells, 1,500 iterations; 427k cells, 600 iterations from the coarse field) | `analysis/cfd/make_case.py`, `run_case.sh`, `post.py --tag fold` | round 6 (2026-11-25, `cfd_r6.json`) | re-solved, 8 min each on two ranks ([`cfd_fold.json`](../../cfd/cfd_fold.json)). **The input is byte-identical to round 6's** (regenerated from `47795aa`), as it is to the model's before the merge (§4 gave that check). **Near the bed and in total the numbers agree within about 1 %.** The speed at 3 mm over Ø75 is 1.62 m/s coarse (1.61) and 1.77 fine (1.79); the pressure drop 526.7 Pa (526.4) and 525.1 (524.6); the bed shear over Ø75 0.0695 Pa (0.0689) and 0.0703 (0.0703). **Above the jet, and in the tracer fates, the numbers scatter.** Under the cover slide: 0.39 m/s coarse (0.46), 0.36 fine (0.31). 10–30 mm condensate into the slide recess: 3.8 % coarse (6.2 %), 2.4 % fine (2.1 %). 50 µm spatter back on the Ø75 plate: 7.0 % coarse (3.5 %), 3.8 % fine (3.2 %). This is run-to-run scatter, not a change. In these runs the probes at 10 mm and under the window swing ±13–20 % over the last 300–500 iterations, against ±2–7 % at 3 mm, because the steady solver's residuals stall near 2–4 × 10⁻³ ([`gas-flow.md`](../../../../gas-flow.md) §8), and the tracers are counted on one snapshot of that field. Round 6's comparison with the outlet at the right (0.11 m/s under the slide and 0.7 % into the recess, coarse) still stands well outside it |

**The door, from the MuJoCo re-run.** On 2026-11-21 gravity held the unlatched chamber door shut until it was pulled past 11°,
and [`low-profile.md`](../../../../low-profile.md) §4.2 counted on that ("a released latch doesn't drop it"). On today's model
the door, with what it now carries, is 2.30 kg (it was 1.46 kg), and gravity opens it from the closed position. Released there
with no damping, it reaches 1.89 m/s at its free edge and 25.8 N·m at the stop. The door has a rotary actuator
([`robot-ops.md`](../../../../robot-ops.md)), but no note says it holds the door when the latches release or when it is
unpowered. This is in [`decisions.md`](../../../../decisions.md) under item 11. It is not from the merge: the last MuJoCo run
was on 2026-11-21, before rounds 4 to 10.

## 3a. The operations with the monitoring hardware on

Nobody had run the operations with PR 281's hardware fitted. PR 281 checked its own parts in place, and this branch checked the
operations on the default model. Both kinds were run here with `LPBF_MONITORING=1`, on all three modules. M50 got every hand
operation ([`results-M50-monitoring.md`](../../ops/results-M50-monitoring.md)) and the robot's 14 M50 jobs
([`ops_fold_monitoring.md`](../../robot/ops_fold_monitoring.md)). S25 and L75 got round 6's eight hand operations
([`results-S25-monitoring.md`](../../ops/results-S25-monitoring.md), [`results-L75-monitoring.md`](../../ops/results-L75-monitoring.md))
and the robot's four plate, module and jar jobs ([`ops_fold_monitoring_S25_L75.md`](../../robot/ops_fold_monitoring_S25_L75.md)),
as the default model did.

**Two fixes came first; neither changes a default-model result.**
- **Parts that ride along.** Some monitoring parts are fixed to a part an operation takes out, and now leave with it: the cover
  slide and its clip on the left liner; the steep camera's adapter, window, cover slide, filters, lens and camera, and the
  G-10 ring under them, on the lid; and the acoustic-emission waveguide, cartridge, spring, sensor and feedthrough in the module's rod end
  (`RIDERS` in [`operations.py`](../../../ops/operations.py); `job_liner` in [`robot/ops.py`](../../../robot/ops.py)). The
  waveguide's domed head rests on the build plate's spigot on its spring, so the robot's plate job counts that as a contact by
  design, as it does the plate on its block (`job_plate`). None of these parts is in the default model. Before these fixes the robot's
  plate job failed on the waveguide's head, and its left liner also on the cover slide, which had stayed behind.
- **A false pass in the hand-operations check.** PR 281's cut-outs leave the guard panels' mesh open, so it doesn't close into a
  solid, and the check put its convex hull in its place, 100 times the panels' volume. Once one exact check had cleared a contact
  between two parts, the path check passed over the rest of their contacts on that path. That let M9.2's roller coupling pass
  through the back guard panel. Every contact with a stand-in hull is now confirmed exactly ([`checks.py`](../../../ops/checks.py)).
  No part of the default model needs a stand-in hull, and all 171 of its steps re-run identical. The two models' meshes had
  also shared one cache file, whose key now includes the part list.

| Run | Hand operations | The robot's jobs |
|---|---|---|
| M50, default model | 99 pass, 1 warn, 23 fail (123 checked steps) | 14 pass |
| M50, monitoring hardware on | 97 pass, 1 warn, 25 fail | 13 pass; the left liner fails |
| S25 and L75 each, default model | 20 pass, 3 fail (23 checked steps) | 4 pass |
| S25 and L75 each, monitoring hardware on | 18 pass, 5 fail: M3.6 and M8.4, as on M50 | 4 pass, the same as on the default model in every frame and closest clearance |

What differs, step by step. The table is M50's; S25 and L75 differ in the same steps of their selection. Three steps that pass
report 0.02 to 0.04 mm more room to the chamber body (M3.7 and M3.8, and A2.18 on M50). The robot's job that differs is in the last row:

| Step | Default model | Monitoring on | What it means |
|---|---|---|---|
| M3.6: the left liner out, for an alloy change | pass | **fail**: the left-wall port's purge tube stops it after 2 mm | **Real.** The 1/8 in. tube comes through the wall's Ø4 passage and a Ø5 hole in the liner, then bends down inside the liner to blow across the cover slide. The liner can't make the 4 mm move off the wall that starts its way out, and bent, the tube can't be drawn back out through its passage. In [`decisions.md`](../../../../decisions.md) under item 16 |
| M8.4: the recoater shaft's feedthrough off the left wall | pass | **fail**: the side camera's hood stops it after 65 mm | **Real, for line T5 only** (the side high-speed camera, an option). Taking the camera and its hood off first isn't in the operation list. Item 16 |
| M8.1 to M8.3 (the hand to the recoater servo, the servo off its standoff, the motor standoff) and M10.2 (the left through-beam head) | fail: the optics bridge's posts, the guard panels, the chamber | fail: the side camera, its hood, wedge and duct, filters and lens are met first | the same failures, met sooner when T5 is fitted |
| M7.2: the gland plate, heater stack, rod and rod end down out of the bore | pass | pass, with the acoustic-emission parts riding in the rod end | |
| M9.2: the roller drive's coupling and feedthrough | fail | fail, the same | passed falsely before the fix above |
| The robot's left liner | pass | **fail**, in all 7 of the planner's variants: the purge tube, at the first 4 mm off the wall | **Real**, the same finding as M3.6. The robot's other 13 jobs pass. Twelve of them give the same frames and the same closest clearance as on the default model; the cover-slide drawer's path changed, 0.6 mm at its closest (1.8 mm) |

## 4. Not re-run

Each of these is left as committed.

| What | Why it was left | What supports leaving it | To run it |
|---|---|---|---|
| Argon cross-flow CFD: the variants (the outlet at the right, the "fix" layouts, on both meshes) | about an hour more (eight cases); the case as drawn was re-solved on both meshes (§3) | **The solver's input is unchanged.** `analysis/cfd/make_case.py` writes the same case, file for file, from the model before the merge (`61c286c`) and after it: the coarse case (14 files), the fine case (14) and the "fix" variant (15) | [`gas-flow.md`](../../../../gas-flow.md) §9, round 6's block |
| Powder-spreading DEM (LIGGGHTS) | LIGGGHTS is not installed on this runner | it does not read the CAD model, and the merge did not touch `analysis/powder/` | `bash desktop-lpbf/analysis/rerun_all.sh dem_baseline` |
| The robot-build assembly check (`analysis/assembly/run_assembly.py`) | its latest result, run 15 of round 10, planned and recorded in one process in 95 minutes; a run without the recording leaves out the picks from the long table (`run_assembly.py` sets the table up only when `ASM_RECORD` is set), so it would not compare like for like (one was started on 2026-12-05 and stopped for that reason) | the PB2 box appears nowhere in its results (`results.json`, `results_run13.json`, `results_run15.json`, `round10_run15.json`) or its scripts, neither as a part placed nor as the nearest part to any path, and no other part of the default model moved | as run 15 was made: [`assembly.md`](../../../../assembly.md), round 10 (`ASM_RECORD=<dir>`); then compare with `results_run15.json` |
| Machining and CAM, the robot shop's plan, the manufacturing routes, should-cost, and the optics calculations (beam path, layer camera, thermal lens) | their parts did not change shape or place (§1) | §1's first comparison | each note's last section has its commands |
| PR 281's own analyses under `analysis/monitoring/`, other than its mechanical checks and its BOM: cooling and the guard CFD, the melt-pool models, ray trace and radiometry, plume, timing, the CAM of its parts, and the bridge's modes in CalculiX | they were run on PR 281's branch | every monitoring part is where PR 281 put it (§1's third comparison) | [`monitoring.md`](../../../../monitoring.md) |
| Renders, stills and video | outside this run | | |
| `robot-build/hud.json` and its two CSVs (the video's cost and lead-time panels) | they are the published video's numbers, on the BOM of 2026-11-25 | | `python desktop-lpbf/analysis/robotbuild_data/build_hud.py`; see the 2026-12-05 note at the top of [`robot-build/lead-times.md`](../../../../robot-build/lead-times.md) first |

## 5. Re-run

```bash
# records of the model, and the comparisons in this folder
python desktop-lpbf/analysis/audit/model_snapshot.py /tmp/snap/M50.json M50                 # or: S25 S | L75 L; add --monitoring
python desktop-lpbf/analysis/audit/model_snapshot.py /tmp/snap/old.json M50 --cad=/path/to/another/checkout/desktop-lpbf/cad
python desktop-lpbf/analysis/audit/model_diff.py /tmp/snap/old.json /tmp/snap/M50.json out.md --title="..."
python desktop-lpbf/analysis/audit/merge_gaps.py out.md "PB2 process-module box" "Process fiber" --within=25

# interference, each about 5 to 8 minutes
python desktop-lpbf/analysis/interference.py M50          # S25 S | L75 L
LPBF_MONITORING=1 python desktop-lpbf/analysis/interference.py M50

# the audits (the completeness audit's own list is in analysis/audit/completeness-head.md)
python desktop-lpbf/analysis/audit/bom_reconcile.py
bash desktop-lpbf/analysis/rerun_all.sh mass tray seals mech joint_calcs ops_M50 ops_S25 ops_L75
bash desktop-lpbf/analysis/rerun_all.sh mujoco                                    # about an hour, one core
bash desktop-lpbf/analysis/rerun_all.sh door_seal_fea hotswap_fea fea thermal_module thermal_laser   # CalculiX (apt install calculix-ccx)

# the robot's operations (12 min for all 22 jobs without pictures) and the automation parts' interference (2 min)
cd desktop-lpbf
UR_ARM_CACHE=/tmp/robot/ur_arm_cache CELL_ACM_CACHE=/tmp/robot/cell_acm.json OMP_NUM_THREADS=1 MUJOCO_GL=egl xvfb-run -a python analysis/robot/ops.py --tag _fold
python analysis/robot/automation_check.py M50

# §3a: the operations with the monitoring hardware on (hand about 5 min on M50 and 2 on S25 or L75; robot about 8 min on M50, 6 on S25 and L75)
LPBF_MONITORING=1 OMP_NUM_THREADS=1 python analysis/ops/run_ops.py cad M50 --no-png --tag=-monitoring
LPBF_MONITORING=1 OMP_NUM_THREADS=1 python analysis/ops/run_ops.py cad S25 --no-png --only=S1,S2,S3,U1,U2,U4,M3,M8 --tag=-monitoring   # or L75
LPBF_MONITORING=1 UR_ARM_CACHE=/tmp/robot/ur_arm_cache CELL_ACM_CACHE=/tmp/robot/cell_acm.json OMP_NUM_THREADS=1 MUJOCO_GL=egl xvfb-run -a python analysis/robot/ops.py --modules M50 --tag _fold_monitoring
LPBF_MONITORING=1 UR_ARM_CACHE=/tmp/robot/ur_arm_cache CELL_ACM_CACHE=/tmp/robot/cell_acm.json OMP_NUM_THREADS=1 MUJOCO_GL=egl xvfb-run -a python analysis/robot/ops.py --jobs plate_drawbar,plate_bayonet,module_swap,overflow_jar --modules S25,L75 --tag _fold_monitoring_S25_L75

# the CFD case as drawn solved again on both meshes (8 min each on two ranks, Docker image opencfd/openfoam-run:2406) and compared
# with round 6's; post.py also rewrites cfd_summary.md from these cases, so put that file back afterwards (git checkout)
python analysis/cfd/make_case.py --res coarse --iters 1500 --out /tmp/cfd-fold/coarse --cad-dir cad
python analysis/cfd/make_case.py --res fine --iters 600 --out /tmp/cfd-fold/fine --cad-dir cad
analysis/cfd/run_case.sh /tmp/cfd-fold/coarse
analysis/cfd/run_case.sh /tmp/cfd-fold/fine map /tmp/cfd-fold/coarse
python analysis/cfd/post.py --tag fold --coarse /tmp/cfd-fold/coarse --compare-name none
python analysis/cfd/post.py --tag fold --merge --fine /tmp/cfd-fold/fine --compare-name none

# the CFD case from two versions of the model, to see whether the solver's input changed (seconds; no solve)
python analysis/cfd/make_case.py --res coarse --iters 1500 --out /tmp/cfd/a --cad-dir cad
python analysis/cfd/make_case.py --res coarse --iters 1500 --out /tmp/cfd/b --cad-dir /path/to/another/checkout/desktop-lpbf/cad
diff -r /tmp/cfd/a /tmp/cfd/b
```
