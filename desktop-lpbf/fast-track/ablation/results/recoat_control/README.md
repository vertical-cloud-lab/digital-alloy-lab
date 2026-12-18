# recoat_control: recoating DEM, ftctl variants, recoat timing (issue 558)

Rows: `recoat_control_results.csv` (208 rows; built by `sims/recoat_control/make_results.py` from `raw/`). ORC run folder
`runs/558-50184435306`; every task has a PROVENANCE.json under `raw/*/`. Labels: `simulated` = DEM; `model` = ftctl (lumped
thermal and gas model), MuJoCo kinematic playback; `estimate` = counts from the I/O list and BOM.

## What ran
- **DEM (GPU, P100, qos standby):** 502's `s3d.py` (branch 0017b399, copy under `$ABL_RUN/dem/repo`) on 501's `ref501` powder
  (D50v 42 um, 15-75 um) with posterior_v1 medians at E_sim 1 MPa: w 0.57 mJ/m2, mu_pp 0.38, mu_pw 0.39, mu_r 0.085, e 0.47.
  e is set by scaling the damping x1.23 (linear in 1-e from 0.57; not re-measured: `model`; patch in `dem/dem_py_patch.diff`).
  **Reduced from 502:** 0.5 mm wide, 6 layers, one seed (502: 1 mm, 10 layers took 5-10 h on a P100). Cases: cord one-sided
  (16499771; the first try, 16498053_0, was killed by my own `scontrol update TimeLimit`), steel blade and cord two-sided
  (16498053_1, _2; the doser case was cancelled to free a GPU). Hopper T3 12 V vs off: job 16499772 (below).
- **ftctl** (`ftvar.py`, job 16498442, physics2 standby, 10 tasks of 4 min): baseline, `--loop`, `--no-vent`, H1 (set point
  35 C = `Thermal.ambient_C`), M5 sensor removal with the hazard injected, one- vs two-sided. Builds: 2 mm on D40 and T3, the
  366-layer T3 program and the 500-layer D40 program (laser preset ylr-300-ac). **Seeds do not matter: 5 seeds gave identical results.**
- **MuJoCo** (`mujoco_recoat.py`): `sequence.py`'s layer plan with the return stroke removed, T3 and D40.

## Headline
| Ablation | Result (T3 three-bar build, 366 layers, ftctl default: block at set point, A 0.45) | Label |
|---|---|---|
| R1 no hopper vibration | Ø40 hopper: 35 mg/mm/s at 12 V, 0 with the motor off (1 mg/mm then it arches): no flow, motor stays | simulated (502) |
| R2 steel blade | 502: solid/step 0.42 vs 0.49, coverage 41 vs 50 %, holes 20 vs 9 %, Sa 42 vs 33 um, **layer 1 coverage 3 vs 40 %**. Calibrated powder (this run): layer 1 coverage 4 vs 34 %; layer 3 coverage 26 vs 36 %, holes 37 vs 22 %; layer 5 39 vs 45 %, holes 21 vs 15 %; layer 6 57 vs 59 %, holes 8 vs 5 % | simulated |
| R3 two-sided | 502: 0.48, 45 %, 12 % holes (cord 0.49, 50 %, 9 %). Calibrated, layer 3: coverage 33 vs 36 %, holes 25 vs 22 %; layer 5: 41 vs 45 %, holes 15 vs 15 %. Recoat 5.68 -> 4.23 s (T3), 3.42 -> 2.68 s (D40): the return is 26 % / 22 %. ftctl T3 build: **-1.6 to -9.1 min** (8.35 -> 8.30 h at A 0.45; 4.71 -> 4.56 h at A 0.30, block -20 K); at most 8.9 min if scan-paced | simulated / model |
| R4 doser line | same as the hopper sheet (502: 0.49, 50 %, 9 %) | simulated (502) |
| G6 loop | argon **26.6 -> 12.6 m3** per T3 build (-53 %); +0.37 h (purge 0.22 -> 0.51 h, vent +0.09 h). On the D40 coupons the loop uses **more** (3.3 -> 7.4 m3: ftctl's baseline already throttles argon in the dwells) | model |
| G1/G5 no vent | skips cool-down and vent: 9.62 -> 8.58 h total (-1.04 h: 0.73 cool-down + 0.31 vent); argon -0.2 m3. The box is left hot under argon | model |
| H1 no bed heater | build time (no heat-up, no cool-down) 8.35 h -> **35.3 h** with ftctl's dwell gate (plate <= set point + 5 K); 15.9 h at +30 K; **4.7 h** with no gate (plate floats to 179 C, which is a process change). Total 9.6 -> 35.7 / 16.3 / 5.7 h. Heat-up 0.22 h and cool-down 0.73 h go away | model |
| M5 fewer TCs | table below | model |
| G4 one flow meter | ftctl reads neither: B0250 rotameter is a hand-set indicator, B0335 turbine meter is the beam dump's calorimetry; the only flow input is the WATER_OK switch (H-03). 0 decisions lost | estimate |
| C1 trim unused I/O | 12 of 73 channels unused as drawn (8 with the loop): Pi GPIO 1 of 26, MCC 128 5 of 8 (2 with the loop), opto input board 6 of 16 (7 w/o door sign), MCC 134, 8 MOS modules, 10 relays and RS-485 all fully used | estimate |

| Channel removed (supervisor reads a fixed value) | Decisions reading it | Hazard injected at layer 20 | Caught without the sensor? | Peak reached (limit) |
|---|---|---|---|---|
| plate TC | 5 | plate SSR shorted | CN708 hardware limit, `LIMIT_TRIPPED` | 241 C (soft 225) |
| block TC | 4 | block SSR shorted | yes, via plate TC, `PLATE_OVERTEMP` (0.07 h late) | block 255 C (225) |
| window TC | 3 | cover slide fouled 20 % | bimetal switch, `INTERLOCK_OPEN` | 75 C (65) |
| beam tube TC | 2 | 30 W stray beam | bimetal switch, `INTERLOCK_OPEN` | 75 C (60) |
| box air TC | 3 | box fan stops | only via the window TC, `WINDOW_HOT` | box 63 C (50, stages rated 50) |
| stage TC | 1 (TC_OPEN only) | +20 K box rise | yes, `BOX_AIR_HOT`, same time | unchanged |
| trace O2 | 6 | 0.5 L/min leak | the build cannot start (cell sanity check) | n/a |

Plate and block TCs are the heaters' own sensors on the SOLO PIDs, so removing them also removes control: the runs only blind the supervisor.

## Limits used (all `control/ftctl/config.py`)
Thermal: soft limit 225 C, CN708 240 C, window fault 65 C, beam tube 60 C, box air 50 C, bimetal 75 C, dwell gate set point + 5 K,
dwell max 600 s. Gas: O2 start 1000 ppm, trip 1500 ppm. DEM has no limits; results are relative to the cord baseline.

## Caveats
- **DEM is small.** 0.5 mm wide, 6 layers, one seed. The cord baseline (16499771_0) and the steel blade (16498053_1) finished
  all 6 layers; the two-sided recoat (16498053_2) hit its 3.5 h limit after 5, and the doser (16498053_3) was cancelled after 1.
  post.py ran at 05:10 UTC (16503608) and again on the finished baseline at 05:25 UTC (16504651). The bed is still building up,
  so absolute values sit below 502's late-layer numbers and compare only layer to layer. e 0.47 is a damping scale, not a new
  calibration.
- **Hopper T3 12 V vs off (16499772) was still running when the session ended.** At 05:27 UTC the 12 V case was at chunk
  91 of 150 and the motor-off case at 71 of 100 (0.22 and 0.18 s simulated). At that pace both finish by about 07:30 UTC, well
  inside the job's 2-day limit. Collect: `hopper_deme.py post --case <name>` (DEME_WORK `$ABL_RUN/out/dem-cal/<name>`).
- **ftctl is a lumped model** with deterministic seeds. H1's answer rests on the dwell-gate rule, not on powder behavior; no
  powder-bed-temperature effect on porosity or distortion is in it. M5's "removed" = fixed nominal value, not a re-wired machine.
- The two-sided README quotes 4.03 -> 3.88 h for the T3 build; the current ftctl gives 4.71 -> 4.56 h for the same case (same 9 min saved).
