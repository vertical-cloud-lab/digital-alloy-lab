# Chapter 7: operation

83 beats, about 25 minutes of narration (`es.py check 7`). The chapter follows one full build on FT-1 in
order: the first-coupon program (five cubes, 15 mm tall, 500 layers of 30 µm, AlSi10Mg) on the Ø40 bed, from
drying the powder the night before to putting the powder and the waste away. Every step a person takes is on
screen with its tools, settings, checks and time; `ftctl`'s part (purge to safe-to-open) comes from its own
simulation of this build. FT-1 has no robot, and the chapter says so before showing what the robot studies found.

| Beats | Section |
|---|---|
| 7.0001-05 | Title, the build, who does what, the day at a glance (full-width timeline), where chapters 6 and 8 take over |
| 7.0006-08 | The day before: drying the lot, the lot record, enough argon |
| 7.0009-11 | Start of the day: the daily checks, power up, PPE |
| 7.0012-18 | Powder: how much, whether one hopper lasts, the glovebox, the lid and beam tube, filling the hopper, spills, storage |
| 7.0019-22 | The dose for a new lot: the calibration, weighing, picking the pulse, the 20-cycle confirmation |
| 7.0023-28 | The plate: a fresh disc, bead-blasted, screwed down, the rope wiper and gap, cover slide and cord, lid down |
| 7.0029-33 | Start: the recipe check, the dwell choice, the decay check, the purge, how long a real purge takes |
| 7.0034-38 | Heat, home and arm (the person at SAFETY RESET and LASER START) |
| 7.0039-49 | One layer, step by step: return, step, dose, spread, camera frame, scan, the vectors, polling, log and dwell, where the time goes |
| 7.0050-56 | 500 layers: duration, holds, what a person watches, argon, the data, faults, the last layer |
| 7.0057-59 | Cool under argon, vent, safe to open |
| 7.0060-66 | Respirator, lid open, loose powder, disc and coupons out, depowdering, sieving, the wet wipe-down |
| 7.0067-72 | Coupons off the disc, acceptance, reconditioning the disc, ready for the next build, how the T3 day differs |
| 7.0073-76 | Powder back to the cabinet, waste, the filter, end of day |
| 7.0077-80 | The robot: none in FT-1; PR 266's robot jobs; PR 474's reach test; PR 474's MuJoCo feed |
| 7.0081-83 | The time ledger, the biggest gaps, hand-over to chapter 8 |

## Rebuilding

```bash
python desktop-lpbf/fast-track/video/every-step/ch7/build_storyboard.py              # charts too
python desktop-lpbf/fast-track/video/every-step/ch7/build_storyboard.py --no-charts  # storyboard only
python desktop-lpbf/fast-track/video/every-step/ch7/build_storyboard.py --sim        # rerun ftctl's simulation
```

The script imports `ftctl`'s `config.py` and `faults.py`, reads the files below, and writes `storyboard.json`.
A number on screen is read from its source file wherever one exists, so a change in the control code, the
process files or the maintenance plan flows into the chapter on the next run. `config.py`'s own comments decide
whether a threshold is tagged `source` or `estimate`.

- `sim-15mm-d40.json` is a trimmed copy of `ftctl simulate --state FT-1 --bed d40 --height 15 --name coupons15`
  (run from `desktop-lpbf/fast-track/control/`, about 30 s, deterministic); `--sim` reruns it.
- `assets/timeline.png` (1840 x 880), `layer-time.png` and `layers.png` (1300 x 880) are drawn by the script on
  #0d1117, inside `es.py`'s `heavy_slot`. `layers.png` decodes layers 1 and 2 of
  `process/out/build_first_coupons_15mm.npz` (every sixth hatch line drawn).
- `assets/robot-reach-lance.png` is PR 474's `robot_access_hopper_refill_lance_door21.png`, copied from
  `origin/claude/feed-piston-20261216` (not merged).
- 7.0080's clip is PR 474's `sequence_t3_piston.gif` played twice, converted to `/tmp/es/ch7/feed_piston_t3_x2.mp4`
  by the script (no MP4 in the repo). If the branch can't be read, the beat falls back to a list.
- 19 clips come from v4's 720p chapters 4-7 with `"crop": "v4"`, located through `v4/out/timeline.json` and
  `v4/out/narration_cues.json`. 7.0019 shows chapter 6's `assets/dose.png`.

## Sources

- `desktop-lpbf/fast-track/README.md`: §3.3-3.7a (the gas purge table and CFD notes, argon use per build and per
  cylinder, the cross-flow, the HEPA as a fire hazard, the safety kit and NFPA 660 storage rule, the powder spec's
  cut), §FT-1T3 (plate-and-rod removal lifted 104 mm, cover-slide holder off first, two cylinders), "no robot
  features" (lines 171-174, 555-558), the T3 hopper's 164 g load "without a refill" (line 782), the lid being
  "tight for hand-spreading and plate changes".
- `desktop-lpbf/fast-track/control/README.md` §1.1-1.5 and §7, and `control/ftctl/` (`config.py`, `states.py`,
  `faults.py`, `commission.py`): the 18 states, the arming sequence, the layer loop, holds, the safe stop, the
  dose calibration and the dose-spread test, the dwell modes, the vent rule, every threshold shown.
- `desktop-lpbf/fast-track/process/README.md` §R3.2-R3.3 and `process/out/`: `build_first_coupons_15mm.npz`
  (the program), `scan_program.json`, `rtc4.json` (commands and dry-run time per layer), `build_times_v2.csv`
  (the thermal FE's layer times by dwell mode and absorptivity).
- `desktop-lpbf/reliability/maintenance-plan.md`: the daily, before-build and after-build tasks and their times,
  drying, passivation, the filter log.
- `desktop-lpbf/fast-track/parts.csv`: S3, S13-S22, S24 and P1 (PPE, bonding, bronze tools, spill kit, the listed
  vacuum, the storage cabinet and cans, the Class D extinguisher, the glovebox). Prices are public catalog prices;
  the vacuum's $3,189.78 is said as "about $3,000".
- `desktop-lpbf/powder-deposit.md` §6 and §8: the Ø40 and T3 hoppers and overflow slots, the T3 overflow "wants
  emptying twice during the build", the 0.01 g scale.
- `desktop-lpbf/fast-track/analysis/configurations/readme_parts/powder.md` (lines 17-26) and
  `analysis/out/configurations/configurations_long.csv`: hopper volumes, the T3 build's 164 g (94 % of 175 g),
  "One refill, or a larger hopper", the unfilled «AL_STROKES»-style placeholders.
- `desktop-lpbf/powder-spreading.md` (drying under vacuum, ~200 °C, 2 h, via Edison) and
  `desktop-lpbf/preheat-and-plates.md` (powder from a hot build is its own lot).
- `desktop-lpbf/fast-track/fab/parts.py` (the disc's bead blast and flatness) and
  `desktop-lpbf/analysis/optics/back-reflection/README.md` (blast after each skim; the surface-finish figure).
- `desktop-lpbf/fast-track/cad/README.md`: the beam-tube half-shells, the quarter-turn latches, the 21° lid and
  its 105.9 mm front edge. CAD renders from `desktop-lpbf/fast-track/img/` and `control/img/`, `control/diagrams/`.
- `desktop-lpbf/safety.md` (PR 266's): the fire steps quoted in 7.0017's gap.
- `desktop-lpbf/analysis/out/robot/ops_r6b.md` (PR 266's robot jobs and times) and, on PR 474's unmerged branch,
  `feed-piston/README.md` §5, `out/mujoco/robot_access.md` and `sequence.md`.

## Tags

- `source`: read from the files above, from `ftctl`'s code, or from a public catalog price in `parts.csv`.
- `model`: `ftctl`'s simulation of this build, the thermal FE (`build_times_v2.csv`), the DEM dose, the gas CFD,
  the robot simulations, and arithmetic on these (powder per build, excess to the overflow).
- `estimate`: thresholds that `config.py` marks as estimates, the maintenance plan's task times, and this
  chapter's own estimates of the person's steps (below).
- `gap`: not designed, written, chosen or quoted yet.

## Gaps shown on screen

28 red banners (`es.py gaps 7`):

- 7.0006: no vacuum oven in `parts.csv`.
- 7.0007: `powder-spec.md`, which holds the lot record's form (§8), isn't in this branch (the README links it).
- 7.0008: the manifold's pressure transducers that the plan reads aren't designed.
- 7.0011: PPE is open with EHS (respirator required or voluntary, the FR coat, grounding the person); goggles have
  no line in `parts.csv`.
- 7.0013: whether the Ø40's hopper (~30 cm³, ~42 g) and overflow slot (12 cm³) last a 15 mm build (45-50 g,
  ~25 g of excess) without a stop isn't checked; refilling and emptying mid-build aren't written.
- 7.0014: whether the lab has a glovebox free; no balance in `parts.csv`.
- 7.0016: how the hopper is filled (through the 21° lid, or off its carriage in the glovebox) isn't written.
- 7.0017: FT-1's spill response isn't written (PR 266's fire steps: E-stop, leave, call 911).
- 7.0020: no balance in `parts.csv`; how the calibration cup is emptied (in air or under argon) isn't written.
- 7.0024: no bead blaster in `parts.csv` (the shop's is assumed).
- 7.0025: the disc's screw torque, fitting order and flatness check aren't written.
- 7.0026: the stroke-current check isn't in `ftctl` yet.
- 7.0030: whether routine builds run the well block 20 K below the plate isn't decided.
- 7.0031: the box-pressure transmitter for the decay check isn't in the design.
- 7.0033: the purge time is open: 3.1 min (CFD with a low diffuser), 14.6 min (`ftctl`), 13-31 min (the study).
- 7.0044: the check of each camera frame for bumps and bare patches isn't written.
- 7.0052: whether a build may run unattended, or overnight, isn't written.
- 7.0054: `ftctl`'s acquisition code for the PicoScope isn't written.
- 7.0055: holding and resuming a build isn't written; today every fault ends the build.
- 7.0062: whether the room's air-powered vacuum is listed for Class II Group E dust is open.
- 7.0064: FT-1's depowdering steps, and where they happen, aren't written.
- 7.0065: no sieve for recovered powder in `parts.csv`; no reuse limit.
- 7.0067: how the coupons come off the disc (saw or wire EDM), and who does it, isn't chosen.
- 7.0068: the coupons' acceptance test isn't designed.
- 7.0069: the reuse limit for a disc isn't written.
- 7.0071: refilling the T3's hopper and emptying its overflow during a build aren't written.
- 7.0074: how the fines are passivated and who takes them is open with EHS.
- 7.0079: no robot step in FT-1's design; PR 474's reach study isn't merged.

Gaps tagged in lists and panels besides the banners: the attendance rule (7.0003, 7.0052), the cabinet choice
(EHS, 7.0018), the coupons' testing (7.0005), coupon removal and disc reconditioning times (7.0081).

## Where the files disagree

- Purge to 1000 ppm: 3.1 min in round 3's CFD (low diffuser, vent in the door), 33-50 min through the slot nozzle
  alone, 14.6 min in `ftctl`'s simulation, 13-31 min in the README's mixing estimate.
- The T3 hopper: the README says its 164 g load fits "without a refill"; `readme_parts/powder.md` says the
  367-layer build needs "One refill, or a larger hopper" (292 strokes a hopper).
- Powder for this build: 45 g by `fast_track.py`'s 1.8x sizing, 50 g at the 0.100 g dose a stroke.
- Drying: Edison's 2 h under vacuum at ~200 °C (powder-spreading.md); "overnight" in the maintenance plan.
- Layers with the block 20 K below: about 1.6 h in `control/README.md`, 1.75 h in `build_times_v2.csv` at
  absorptivity 0.45 (1.2-2.3 h over 0.3-0.6). At the set point: 4 h 21 min in `ftctl`'s simulation, 4.4 h in
  the FE at 0.45.
- `control/README.md` counts 22 fault codes; `faults.py` has 26.
- The lid: the fast-track README's CAD summary says it opens 24°; `cad/README.md` says 21° since the real
  box's parts were modeled (the lid sits 15.7 mm higher and turns about the hinges' L-pins; 25° with the camera
  unclipped). The chapter uses 21°, as PR 474's reach test does.

## The estimates that matter most

- The machine's run, simulated (`model`): purge 14.6 min, heat 8.8 min, ready 23 min after the start, 500 layers
  in 4 h 21 min (31.3 s a layer: 4.1 s scan, 3.0 s recoat, 24.3 s dwell), cool 47 min, vent 19 min to 19.5 % O₂;
  5 h 50 min start to safe-to-open, 3.5 m³ of argon, the laser on for 33 min, the plate's peak 206.9 °C.
- The person's steps, this chapter's estimates (`ch7 estimate` in the script, `estimate` on screen): PPE 3-5 min,
  weighing out 10-20, opening the lid 2-4, filling the hopper 5-10, fitting the disc 5-10, closing up and the decay
  check 3-5, loading the program 2-5; after the build, opening and looking 4-8, lifting the disc out 5-10,
  putting powder and waste away 5-10; dose calibration for a new lot 40-60 min. The rest come from the
  maintenance plan. In all: preparation 55-84 min, unloading 51-85 min, a day of about 8 h.
- The dwell mode sets the build's length: about 4.4 h of layers with the block at the set point, about 1.6 h with
  it 20 K below. Which is routine isn't decided.
- Powder: ~42 g in the Ø40 hopper against 45-50 g needed, and ~25 g of excess against a 12 cm³ overflow slot.
- The dose pulse for the base lot, 0.11 s, is the DEM's, not measured.

## The robot's role

None, as designed. FT-1 has no robot features ("robot features later" in the fast-track README), so a trained
person does every powder, plate and part step, a person at the machine arms each build, and `ftctl` runs
everything from the purge to safe-to-open. The chapter then shows what exists elsewhere: PR 266's low-profile
machine has simulated robot jobs (UR12e, 2F-85, D405 on a MiR250) at 8-31 s each, and PR 474 (not merged) found
that a bottle can't reach the hopper through FT-1's 21° lid, while a 260 mm fill lance reaches the T3 hopper with
4 mm to spare and gets out only with the arm bolted to the bench. Its MuJoCo feed sequence is motors only.

## Not done

- No narration audio or render, as the brief said (`es.py tts` and `render` were not run).
- No step is measured: FT-1 isn't built, so every hands-on time is the plan's or this chapter's estimate.
- The dose-pick chart (`assets/dose-pick.png`) wasn't drawn; 7.0021 shows a list instead.
- PR 474's only MuJoCo animation is the dose-chamber variant on the T3, which FT-1 didn't adopt; the beat says so.
- The reach test was run at the T3 hopper, not the Ø40's; the beat says so.
