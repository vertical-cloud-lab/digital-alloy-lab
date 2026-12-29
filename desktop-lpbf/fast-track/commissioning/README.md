# FT-1 commissioning pass marks (issue 489)

Chapter 6 of the every-step video ([`../video/every-step/GAPS.md`](../video/every-step/GAPS.md), video
https://youtu.be/fHOmK-BAYaE) shows the commissioning steps whose pass mark or method was never written down. This
folder sets them, in ladder order. Each check gives the procedure, the pass mark, what a failure means, and the basis.
Every number carries a label:

- **(source):** read from a datasheet, a standard, a paper or one of this repo's sourced rows;
- **(model):** computed by [`marks.py`](marks.py) ([`out/marks.md`](out/marks.md)) or by a model elsewhere in the repo;
- **(estimate):** judgment. Replace it when a measurement comes in.

Where the pass marks live:

- **Runs and scoring in `ftctl`:** the functions added to [`../control/ftctl/commission.py`](../control/ftctl/commission.py)
  are named in each check, and `commission.Marks` holds every threshold. The existing functions are unchanged. Tests:
  [`../control/tests/test_commission_marks.py`](../control/tests/test_commission_marks.py).
- **The fast-track README:** its commissioning list (§3.11) points here.
- **BOM:** three lines in [`../bom-full/lines/monitoring-safety.csv`](../bom-full/lines/monitoring-safety.csv) (PR 473
  merged on 2026-12-17): the dose calibration's milligram balance (P4, the item PR 517 adds to parts.csv), and the
  coupons' 0.1 mg analytical balance and its density kit (P7). [`parts-row.csv`](parts-row.csv) is P7 as one proposed
  parts.csv row, not yet added (check 16 says why).

## Summary

| # | Stage | Check (video beat) | Pass mark | Basis | `ftctl` |
|---|---|---|---|---|---|
| 1 | S1 | [Guide-laser field](#1-s1-the-guide-laser-field-60018) (6.0018) | axes as configured; ±20 mm square within ±2 % in scale; every point of a 5 × 5 grid within ±0.5 mm of its best fit; lens axis within ±2 mm of (0, −30) | hurrySCAN 25 gain and offset (source) at f = 254.4 (model); reading ±0.25 mm (estimate) | `grid_points`, `field_fit`, `s1_field_verdict` |
| 2 | S2 | [Protective-earth bonds](#2-s2-protective-earth-bonds-60021) (6.0021) | ≤ 0.1 Ω from the PE bar to every bonded part, 4-wire at ≥ 0.2 A | IEC 61010-1 via test-equipment vendors (source); the electrician's NFPA 79 review governs | `bond_check` |
| 3 | S2 | [Opening each 75 °C thermostat](#3-s2-opening-each-75-c-thermostat-60024) (6.0024) | bench: opens at 70–80 °C; in place: SAFETY_OK drops before 80 °C, stays down until reset | 67L075 75 ± 5 °C (source) | `thermostat_bench_check`, `thermostat_proof_test` |
| 4 | S2 | [Calorimetric power check](#4-s2-the-calorimetric-power-check-60032) (6.0032) | the two probes in series opposition on one input; raw offset ≤ ±1.0 K; zero drift ≤ ±0.03 K over 5 min; flow by timed catch; 100 % setpoint ≥ 360 W; repeats within ±2 % or ±3 W | 0.03 K is 10 % of the 0.29 K rise at 40 W (model); IPG stability (source) | `pair_rise_K`, `zero_check`, `calorimetric_power`, `power_uncertainty` |
| 5 | S2 | [Power ladder's steps and holds](#5-s2-the-power-ladders-steps-and-holds-60033) (6.0033) | 10 → 100 % in 10 % steps, then 75, 50, 25 %; hold ≥ max(120 s, 5τ + 60 s), mean of the last 60 s; table monotone. Monthly: 300 W within ±5 % of the table; over 10 % off, the laser is suspect | thermal time constant measured at the first step (model); 2 % repeat band (estimate); 5 % is 3σ of the calorimeter at 300 W (model) | `power_ladder`, `ladder_table`, `power_recheck` |
| 6 | S2 | [Laser step responses](#6-s2-the-lasers-step-responses-60034) (6.0034) | gate: 10–90 % ≤ 20 µs and ≥ 90 % modulation at 50 kHz; analog: 10–90 % ≤ 100 µs | IPG's 24-pin guide (source, `control/README.md` §5) | `step_response`, `modulation_depth`, `step_response_verdict` |
| 7 | S2 | [Burned grid](#7-s2-the-burned-grid-and-its-acceptance-60043) (6.0043) | 9 × 9 crosses at 5 mm over ±20 mm (the 8 that would reach into the keep-out left out); after correction, a half-pitch check grid within ±50 µm, RMS ≤ 25 µm | correXion pro's 20 µm at f = 163 → 31 µm here (source, model); a quarter of the 0.10 mm hatch (estimate) | `burned_grid_layer`, `grid_verdict`, `lens_axis_action` |
| 8 | S2 on | [Drift that fails a build](#8-the-drift-that-fails-a-build-60044) (6.0044) | ≤ 0.15 mm passes; 0.15–0.5 mm: build stands, head checked; > 0.5 mm: build fails, head out of service | 0.6 mrad in 8 h (source) = 0.15 mm (model); half the 1 mm between the 15 mm keep-out and the 14 mm large-return radius (source, model) | `drift_check` |
| 9 | FT-0 | [Trace O₂ response and sample flow](#9-ft-0-the-trace-o-cells-response-and-sample-flow-60051) (6.0051) | system t90 ≤ 30 s both ways; sample flow 0.5–1.0 L/min at the box's +5 mbar | Series 3000: < 10 s cell, 1–2 SCFH (source); ftctl's 90 s settle is 3 × t90 (source, estimate) | `o2_step_response`, `o2_verdict` |
| 10 | FT-0 | [Cross-flow over the Ø40](#10-ft-0-the-cross-flow-over-the-ø40-60057) (6.0057) | mean at 3 mm within 1.75–3.25 m/s (±30 % of the CFD's 2.50); no point under 60 % of the mean; 10 min blow test moves no powder | CFD (model); ±30 % (estimate); the coupled model's open cohesion question (model) | `crossflow_check` |
| 11 | FT-0 | [Thermocouple calibration and polarity](#11-ft-0-thermocouple-calibration-and-polarity-60058) (6.0058) | each probe within its ASTM E230 class at 0 °C and at the local boiling point (95.3 °C at 85.6 kPa); warm-tip test moves only its own channel the right way; open lead → TC_OPEN; at 200 °C plate, block and limit within ±5 K | ASTM E230, E563 (source); Antoine (source, model) | `warm_tip_check`, `fixed_point_check`, `hot_agreement`, `boiling_point_C` |
| 12 | FT-0 | [Proving the 240 °C cutout](#12-ft-0-proving-the-240-c-cutout-60059) (6.0059) | CN708 set to 100 °C trips K2 at 100 ± 5 °C on its own probe, latches, needs a manual reset; ftctl's soft limit trips when lowered; 240 °C restored and read back by a second person | the CN708's own setpoint (source); never above 120 °C on the plate (estimate) | `heater_cutout_test` |
| 12a | FT-0 | [First heat's steps and holds](#12a-ft-0-the-first-heats-setpoint-steps-and-holds-60060) (6.0060) | 100, 150, then 200 °C; hold 10, 10 and 30 min after the ready band (± 3 K for 60 s); at each, plate, block and limit within ±5 K, box air < 45 °C, ring < 55 °C | ftctl's ready band and limits (source); the plate's 113–150 s time constant (model); holds (estimate) | `first_heat_stages` |
| 13 | FT-0 | [Cover slide's loss that retires it](#13-ft-0-the-cover-slides-loss-that-retires-it-60062) (6.0062) | keep < 1 %; clean and re-measure 1–2 %; retire ≥ 2 %; the 5 min full-power test must show < 1 % | thermal lens: 2 % → 0.61 z_R, −28 % peak irradiance (model); calorimeter resolution (model) | `slide_loss` |
| 14 | Rung 1 | [Bare-plate widths, and sectioning](#14-rung-1-the-bare-plate-tracks-numeric-acceptance-and-sectioning-60065-60070) (6.0065, 6.0070) | lines where programmed (±0.3 mm); STA bit 3 clear; widths monotone; one absorptivity fits all melted lines, RMS log error ≤ 0.25, A within 0.05–0.6 | Eagar–Tsai on 6061 (model); the model's 10–17 % on published tracks (source) | `rung1_fit`, `table_model` |
| 15 | Pads | [Single-layer pads](#15-single-layer-pads-60071) (6.0071) | six 5 × 5 mm pads at the cube set and its neighbors; continuous over ≥ 95 % of the area, no balling, bonded; section with Tang ≤ 0.6 | Tang 2017 criterion and the cube set (source, model); 95 % (estimate) | `pad_layer`, `pad_verdict`, `tang_value` |
| 16 | FT-1 | [A balance for the dose calibration](#16-ft-1-the-balance-for-the-dose-calibration-60074) (6.0074) | needed: 1 mg for the dose, which is PR 517's P4 (Scout STX223, 2 mg 1σ); its 100 mg check weight reads 0.100 ± 0.003 g. The coupons need 0.1 mg (check 17): borrow an analytical balance with a density kit first | dose 0.025–0.100 g (model); B311's Table 1 (source); coupon uncertainty table (model) | — |
| 17 | Rung 4 | [Coupons' acceptance](#17-rung-4-the-coupons-acceptance-60082) (6.0082) | judged on the nominal cubes (A, d, e): Archimedes (ASTM B311) ≥ 98.5 % of 2.67 g/cm³ on each; then a polished section of cube A ≤ 1.5 % area porosity above the first 0.3 mm, no cracks; the variants B and C scored, not judged | Bosio 2019's < 1.5 % (source); B311 (source) | `coupon_density`, `coupon_verdict` |

The checks that are not this folder's are listed [at the end](#not-settled-here).

---

## 1. S1: the guide-laser field (6.0018)

**When and on what.** S1, guide laser only: the laser's interlock loops are open, so the main laser can't emit. The
target is an MK-18b plate (80 × 80 × 3.2 mm, black anodized) on the MK-18a stand, whose height puts the plate's top at
the powder plane to ±0.05 mm (source: `fab/parts.py` `mk18()`). On a black plate the red guide spot is dim, so lay a
paper grid on it:

- Print a 1 mm grid with 10 mm major lines, about 70 × 70 mm. Check the print with a steel rule first: office printers
  scale by up to about 1 % (estimate), which would be 0.4 mm over 40 mm.
- Paper adds about 0.1 mm of height. That's negligible against the 3.88 mm Rayleigh range (source: process README §1.2).

**Procedure.**

1. Load the scan card with SCANLAB's correction file for this head and lens, or the 1:1 file with ftctl's
   K = 2²⁰ / (2 f θ). ftctl's `Scan.focal_mm` is 254.0, the lens's nominal; its EFL is 254.4 mm (source: the
   comment in `config.py`). The 0.16 % between them is far inside this check's ±2 %.
2. Jog the guide spot to +x, then +y. It must move toward the machine's +X (recoat direction) and +Y (back). If it
   doesn't, set `Scan.swap_xy`, `flip_x` and `flip_y` now. The burned grid (check 7) confirms them.
3. Park the spot at the card's field origin, which is the lens axis. Read where it lands.
4. Park the spot in turn on a 5 × 5 grid, 10 mm pitch, centered on the bed (machine (0, 0)). Read each center
   against the paper grid with a loupe, or photograph each from a fixed tripod.
5. Drive the spot to 8 points on the Ø62.1 circle (S2's scan field, `config.FIELDS`) and 8 on the Ø39.8 bed edge.
   The spot must stay round and as bright as at the center. A clipped or dimmer spot means an aperture, the lens mount
   or the window holder cuts the beam.

**Pass.**

| Quantity | Pass | Basis |
|---|---|---|
| Axis directions | as configured (pass or fail) | — |
| Scale: the ±20 mm square's sides | 40.0 ± 0.8 mm (±2 %) on both axes | hurrySCAN 25 gain error < 5 mrad (source) is 1.9 % of galvo 1's ±0.26 rad and 1.2 % of galvo 2's ±0.40 rad (model) |
| Distortion: each 5 × 5 point from its best-fit position (offset, rotation, one scale per axis) | ≤ 0.5 mm | expected under 0.1 mm: the head's nonlinearity scaled to ±20 mm is 0.04 mm (model, quadratic scaling an estimate); reading ±0.25 mm (estimate) |
| Lens axis (card origin) | within ±2 mm of machine (0, −30) | zero offset < 5 mrad = 1.27 mm (source, model) plus the mount (estimate) |
| Reach | round, unclipped spot at all 16 edge points | — |

**If it fails.**

- A scale error of several percent: a wrong correction file or K. A 163 mm file on this 254.4 mm lens is 56 % off.
- One point off its fit: a mirror loose on its shaft, or a lens tilted in its mount.
- Lens axis 2–5 mm off: carry on. Check 7 measures it.
- Lens axis more than 5 mm off: the head or its bracket is mounted wrong. Fix it before S2: the 15 mm keep-out and the
  field limits assume (0, −30).

**ftctl.** `grid_points(n, pitch)` gives the grid. `field_fit(commanded, measured)` returns the offset, rotation,
scales and residuals of an affine fit, and `s1_field_verdict(fit, axis_measured)` applies these marks.

## 2. S2: protective-earth bonds (6.0021)

**Procedure.** Before any mains is landed, with the supply locked out, measure from the cabinet's protective-earth
bar to each part that must be bonded:

- the frame (each section that carries a bonded part);
- the box shell, and its door and lid through their jumpers, not through hinges;
- the laser chassis, the chiller, and the scan head;
- the cabinet and its door;
- every metal assembly that carries or sits near mains wiring.

A ground stud is not a bond until it measures as one. Anodize is an insulator, so hinges and anodized joints never
count: each needs a jumper with star washers on a bare land.

**Instrument.** A low-resistance (4-wire) ohmmeter, or the continuity function of an installation tester (IEC 61557-4
class: at least 0.2 A, 4–24 V open circuit). Electricians carry one. A multimeter's 2-wire ohms won't do: its leads
add 0.1–0.3 Ω and it resolves 0.1 Ω, as much as the limit (estimate).

**Pass.** Every bond ≤ **0.1 Ω**.

- Source: IEC 61010-1's protective-bonding limit is 0.1 Ω, or 0.2 Ω for equipment with a non-detachable cord. It is
  tested at 25 A, or 1.5 times the rated current, for 1 min. Read as summarized by test-equipment vendors (Hioki, In
  Compliance Magazine); the standard itself was not read.
- Sense check (model): 1 m of 14 AWG copper is 8.3 mΩ. A reading over 0.1 Ω is a bad joint (paint, anodize, a loose
  lug), not long wire.
- The qualified electrician's review governs: NFPA 79 in the US, whose continuity test asks for readings "within the
  expected range" (source, not read in full). If they run the 25 A test, record it too.

**If it fails.** Fix the joint and measure again. Never land mains on an assembly that fails.

**ftctl.** `bond_check(readings_ohm, limit_ohm=0.1)` scores a dict of readings and lists the failures.

## 3. S2: opening each 75 °C thermostat (6.0024)

The chain proof operates each device alone (`commission.chain_proof_test`). The E-stop, key, lid and beam-tube
switches are operated by hand. The four thermostats must be heated to open:

- **What they are:** Sensata-Airpax 67L075, normally closed, TO-220 (parts.csv S6). One per channel at each of the
  beam tube and the window ring, so each G9SE channel carries two (`control/README.md` §2.1).
- **Rating:** open at 75 ± 5 °C, re-close near 50 °C, 130 °C maximum (source: distributor listings and RS's sheet,
  read through search on 2026-12-17).

**Procedure.**

1. **Bench first, all four, before mounting.** Put a thin type K probe against the tab, under Kapton tape. Set the
   switch on a 6061 block on a hot plate, and put a multimeter on continuity across its leads. Near 60–85 °C, heat at
   no more than 2 K/min so the tab and the probe agree. Record where it opens and where it re-closes.
2. **In place, one at a time** (S2's dead state: loops closed through the G9SE, laser key off, so it can't emit):
   - Heat the one thermostat with a hot-air rework station at about 120 °C, nozzle 1–2 cm away, through a foil
     shield so its neighbors and the window don't heat. Tape a thin type K probe beside it.
   - Watch SAFETY_OK on the Pi.
   - Let it cool below 45 °C. A single thermostat opens only one channel, and the G9SE latches a channel mismatch
     until both channels open (source: Omron's sheet, `control/README.md` §2.1). So press and release the E-stop,
     then SAFETY RESET.
   - Heating the ring's pair will raise ftctl's WINDOW_HOT. That is expected with the laser off; clear it after.

**Pass.**

- Bench: each opens between **70 and 80 °C** and re-closes on cooling. Basis: 75 ± 5 °C (source).
- In place: SAFETY_OK drops before the probe reads **80 °C**, for each of the four alone. After cooling, nothing
  re-arms until the E-stop cycle and the reset.

**If it fails.**

- A switch that hasn't opened by 90 °C: stop heating and replace it. Never heat past 100 °C (estimate: margin to the
  130 °C rating, and to the window gasket and the adhesive patch probes).
- SAFETY_OK doesn't drop: that channel's wiring bypasses the switch, or a jumper is still in. Fix it before any
  emission.

**ftctl.** `thermostat_bench_check({name: (open_C, close_C)})` scores the bench readings.
`thermostat_proof_test(sup, operate, read_probe_C)` runs the in-place test: it prompts each heating, records the probe
temperature when the chain opens, and prompts the E-stop cycle and the reset. For the test it lifts ftctl's window
and beam-tube faults above the abort temperature, and puts them back after.

## 4. S2: the calorimetric power check (6.0032)

Power is P = ṁ c_p ΔT across the water-cooled dump (parts.csv L9: EKSMA 990-0820, a Gems FT-110 flowmeter, a type T
probe in a tee on each line). At 2 L/min, ṁ c_p = 139.2 W/K, so 400 W raises the water 2.88 K and 40 W only 0.29 K
(model, `out/marks.md`).

**Reading the probes.** The two probes (Omega TC-T-NPT-U-72, type T, ungrounded; `cad/vendor/laser-optics/lo_parts.py`)
have no input yet. The MCC 134's four inputs are the window ring, the beam tube, the box air and the stage, all type K
(`control/ftctl/hw/pinode.py`).

- **Wire the pair in series opposition:** the two constantan legs joined, the two copper legs to one input. The pair
  then gives (outlet − inlet) directly, with no cold-junction term: 40.3 µV/K near 20 °C (model, NIST ITS-90
  polynomial), 11.6 µV at 40 W and 116 µV at 400 W.
- **One MCC 134 input reads it** as a voltage: ±78.125 mV at 24 bits, updated once a second (source: MCC 134
  electrical specification rev 1.0, read 2026-12-17). Its noise isn't specified, so the zero test below is the test.
- **Borrow the stage's input (ch3)** while the heaters are off: at S2, and for check 13's readings. ftctl only logs
  the stage, and a connected pair can't raise TC_OPEN. Put the stage's probe back before any heat.
- **For an input of its own,** a second MCC 134 stacks on the first (parts.csv C3: $153). It would also take the two
  probes the back-reflection thread proposes (6.0047). That is the wiring thread's call: not added to the BOM here.
- The inlet water's temperature needs only ±2 K: read it off the chiller. It sets the water's density and heat
  capacity, and the pair's sensitivity, which moves 0.2 % a kelvin (model).

**The probes' agreement.** The question is what the pair reads with the laser off, and how steady that is. Its raw
offset doesn't matter: it is zeroed. Its drift over the measurement does.

1. **Raw offset.** With water flowing and the laser off, the pair reads within **±1.0 K** (±40 µV). Two
   standard-class type T probes may each be ±1.0 °C (source: ASTM E230), but probes from one reel agree far better.
   Past 1.0 K, one probe or its connection is suspect: swap the probes between the lines and see whether the offset
   follows.
2. **Zero drift.** Take 10 s means of (outlet − inlet) for 5 min with the laser off. Every mean stays within
   **±0.03 K** (±1.2 µV) of their average. Repeat after the measurement, and again mid-ladder: the before and after
   zeros agree within **±0.03 K**. Basis (model): 0.03 K is 10 % of the 0.29 K rise at 40 W and 1 % of the 2.88 K at
   400 W.
   - If the 10 s means scatter more than that, average over 30 s and hold each step longer.
   - The chiller cycling shows up as a slow ripple in the zero. If it does, average over whole chiller cycles.
3. **Flow.** Measure the flow by a timed catch at the outlet: about 2 L into a tared bucket, timed over about 60 s,
   weighed on any 1 g scale. That gives ±0.5 % (estimate). The FT-110's ±3 % of reading (source) is too coarse to
   carry the power. Repeat the catch at the end.

**Uncertainty** (model, `out/marks.md`), with a ±0.03 K rise and a ±0.5 % catch: ±10 % at 40 W, ±4 % at 100 W,
±2 % at 200 W, ±1.2 % at 400 W. For steps at 100 W or less, the flow can drop to 0.5 L/min, which quadruples the
rise: 40 W gives 1.15 K, about ±3 %. Catch the flow again at that setting.

**Pass for the laser.**

- **Full power:** 100 % setpoint delivers **≥ 360 W** at the powder plane (90 % of the nameplate 400 W).
  - Rung 2's single-track grid tops out at 355 W (process README), the highest power the plan asks for after rung 1.
    Rung 1's 400 W lines run at 100 % whatever the table's top is: `Laser.setpoint_pct` clamps at 100 % (source:
    `config.py`). Check 14 records them at the measured top power.
  - Expected (estimate): 370–385 W, after the lens's > 96 % transmission (source), the window and the slide.
- **Repeats:** the repeated steps agree with the first pass within **±2 % or ±3 W**, whichever is larger (estimate:
  twice the calorimeter's uncertainty at 200–400 W).
- **Stability:** at 300 W for 10 min, 30 s means stay within **±1 %**. IPG gives ±0.5 % over 4 h for the YLR series
  (source: datasheet rev 2/26).
  - A drifting inlet reads as power: the outlet lags the inlet by the dump's time constant, so an inlet ramp of
    0.2 K/min with τ = 25 s shows as 0.08 K, 4 % at 300 W (model). If the zero shows the chiller's ripple, take the
    means over whole chiller cycles instead of 30 s.
- **Monotone:** each step delivers more than the one below it.

**If it fails.**

- Under 360 W at 100 %: measure again with the slide and window out. If they account for the gap, clean or replace
  them.
- Still under 360 W: the laser is weak. Raise it with the seller inside the 30-day return window (the plan's day ~21).
  Under 355 W, rung 2's top row is out of reach.
- Unstable or not monotone: read the STA word and the laser's own power monitor before blaming the calorimeter.

**ftctl.** `pair_rise_K(volts_V, zero_V, water_C)` turns the pair's voltage into the rise (ITS-90 type T).
`zero_check(means_K)` scores the zero. `calorimetric_power(dT_K, flow_Lpm, duty)` returns watts from the zeroed rise,
and `power_uncertainty(P_W, flow_Lpm)` its 1σ.

## 5. S2: the power ladder's steps and holds (6.0033)

The ladder's result replaces `config.Laser.calibration`. Until then that table assumes a straight line from 40 W at 10 %
to 400 W at 100 % (estimate).

**Beam pattern.** Scan a closed Ø10 mm circle at the dump's center, continuously, at 1000 mm/s for the whole hold. This
spreads the heat on the absorbing cone, and stays far above ftctl's 100 mm/s floor. Before the first step, read in
EKSMA's manual what a converging beam may do to the cone. The list's duty (laser-on time over list time) corrects the
reading: P = P_measured / duty.

**Steps.**

1. Zero (5 min, laser off).
2. Up from **10 % to 100 % in 10 % steps** (10 steps).
3. Back down at **75, 50 and 25 %** (repeats).
4. A mid-ladder zero after the 100 % step, and a final zero.

**Hold at each step.** Hold for **at least max(120 s, 5τ + 60 s)**, and average the last 60 s.

- τ is the water's thermal time constant (dump body, tees, probes). Fit it to the first step's rise (model: a first
  order response reaches 99 % in 5τ).
- A step is steady when the slope of the 10 s means is under 0.5 % of the step's rise per minute (estimate). If it isn't
  steady at the end of the hold, extend the hold.
- At τ = 20–40 s (estimate) the holds are 3–4 min. The ladder then takes about an hour with the zeros.

**Pass.**

- The table is monotone.
- The 75, 50 and 25 % repeats fall within ±2 % or ±3 W of the up pass (estimate).
- The 100 % point passes check 4.
- The table goes into `Laser.calibration` as (setpoint %, W) pairs.
- The backup laser takes the same ladder, stopping at 200 W (the video's beat 6.0033).
- **The monthly re-check** (8.0021's gap: how far the power may drift before the laser is suspect). Re-check 300 W
  after any slide or window change, and once a month, with a fresh zero and flow catch and this check's hold:
  - within ±5 % of the table: pass. Basis: three times the calorimeter's ±1.5 % at 300 W (model), so a sound laser
    rarely fails it;
  - 5–10 % off: measure again. If it holds, re-run the ladder and replace the table;
  - over 10 % off: the laser is suspect. Check the slide and window (check 13) before blaming it.

  PR 510 (issue 490) adds a monthly `laser_power_check` to `commission.py` with the same 10 % band, and 5 % against last
  month. It fires 30 s at each setting. At the dump's τ of 20–40 s (estimate), 30 s reaches only 53–78 % of the
  steady rise (model: 1 − e^(−t/τ)). So its reading needs this check's hold, max(120 s, 5τ + 60 s), or a fit of the
  rise.

**Not the heaters.** The video's gap at 6.0033 is the laser's setpoint steps, set above. The heaters' setpoint steps
and holds for the first heat are check 12a.

**ftctl.** `power_ladder(sup, read_dT, flow_Lpm)` runs the ladder into the dump, re-starting the circle's list for the
whole hold. It fits τ on the first step, holds each step until steady, and divides by the laser-on share of the lists
actually run, gaps included. It returns the rows, the zeros and the table. `ladder_table(rows)` checks the table and
gives the calibration pairs. On the simulation, with a laser delivering 93 % of its table, it reads within 1 % and
fits τ within 1 s.

## 6. S2: the laser's step responses (6.0034)

A fast photodiode looks into the dump's mouth: parts.csv L9b, Thorlabs DET10A2, an option at quantity 0 ($496). Read
it on the PicoScope.

**Procedure.**

- Pulse the gate (LASERON) at 1, 10 and 50 kHz, 50 % duty, at about 100 W.
- Step the analog input from 10 to 90 % with the gate held on.
- Record the 10–90 % rise and fall, and the delay from the command edge.

**Pass** (source: IPG's 24-pin guide, as quoted in `control/README.md` §5):

| Input | Pass | IPG's figure |
|---|---|---|
| Gate | 10–90 % rise and fall each ≤ **20 µs**; at 50 kHz the light still modulates ≥ **90 %** | 20 µs, up to 50 kHz |
| Analog | 10–90 % step ≤ **100 µs** | 100 µs; NIST measured 50–60 µs on a YLR-1000-SM (source) |

**If it fails.** It isn't a reason to return the laser unless emission can't be controlled at all. Slower responses
change the RTC's laser delays (`set_laser_delays`) and rule out closed-loop power control (mode 3) on this unit. Record
the measured delays in `config` either way.

**ftctl.** `step_response(t, y, t_edge)` returns the 10–90 % time and the delay from a scope trace.
`modulation_depth(y)` reads the 50 kHz trace, and `step_response_verdict(...)` applies the table.

## 7. S2: the burned grid and its acceptance (6.0043)

**Target.** An MK-18b plate on the MK-18a stand, at the powder plane (±0.05 mm, source). The height matters:

- An f-theta lens isn't telecentric. At r = 20 mm the chief ray is tilted about 20/254 rad (model), so 1 mm of
  height error moves a mark about 80 µm. That's more than the acceptance below.
- The stand's ±0.05 mm costs about 4 µm (model).
- The four countersunk M3 holes sit at (±24, ±24), outside the grid.

**The pattern** (`burned_grid_layer`):

- **9 × 9 crosses at 5 mm pitch over ±20 mm, centered on machine (0, 0).** This covers the Ø39.8 bed and the plate
  margin. Each cross has arms ±1 mm long, marked at 50 W and 1000 mm/s. Black anodize takes a crisp white line; the
  arms' intersection doesn't depend on the marking delays.
- **Leave out the crosses whose arms would reach into the 15 mm keep-out about the lens axis:** the five at y = −20
  (x = −10 to +10) and three at y = −15 (x = −5, 0, +5), leaving 73. The beam never scans there in a build, so the
  correction doesn't need them. If correXion pro insists on a full grid, give those nodes values interpolated from
  their measured neighbors.
- **An orientation mark:** an L of two 3 mm lines from (+23, 0), pointing +X and +Y, outside the grid. It confirms
  the axis directions from check 1.
- **No mark at the lens axis itself,** though (0, −30) lies on the 80 mm plate: it is the center of the keep-out. The
  fit gives the axis: the card's origin mapped into the plate's frame.
- **Run it with ftctl in S2** (`cfg.for_state("S2")`). The corner crosses reach 29 mm from the center, and FT-0's and
  FT-1's fields refuse anything past the Ø39.8 bed. S2's Ø62.1 field (the dump's aperture) has no bed limit and
  takes it with 2 mm to spare.

**Measurement.**

- Scan the plate on a flatbed scanner at 2400 dpi (10.6 µm pixels), next to a chrome-on-glass reference grid. Flatbed
  scanners stretch by a few tenths of a percent along their travel (estimate), and the glass grid removes that.
- Or measure it on a CMM or a video measuring machine (BYU's metrology lab).
- Find each cross's center by fitting lines to its two arms.

**Acceptance.**

1. Feed the measured grid to correXion pro. It writes `ft1_hs25_f254.ct5` (`config.Scan.correction_file`).
2. With the new file loaded, burn a **check grid offset by half a pitch** on the spare plate: 8 × 8 crosses at
   x, y = −17.5, −12.5, … +17.5 mm, leaving out the four at y = −17.5 near the keep-out (60 crosses). It tests the
   interpolation between the nodes, not the nodes themselves.
3. After removing the best-fit offset and rotation, but not scale:
   - every point within **±50 µm**;
   - RMS **≤ 25 µm**.

Basis:

- correXion pro reaches < 20 µm at f = 163 mm (source: SCANLAB). Scaled with f, that's 31 µm here (model).
- 25 µm RMS is a quarter of the 0.10 mm hatch, and a third of the 76 µm spot (estimate).
- Scale is kept in the fit because it is what the correction fixes.

**If it fails.**

- Burn and measure again, after checking focus (the focus ladder), the plate's height and the scanner's calibration.
- After two tries between 50 and 100 µm: accept it for FT-1's density coupons, and note it in the build log. Their
  geometry isn't judged.
- Over 100 µm: something mechanical is loose. Check the head, the lens and the stand.

**The lens axis.** From the grid, set `Scan.x_offset_mm` and `y_offset_mm`:

| Offset of the measured axis from (0, −30) | Action |
|---|---|
| ≤ 1 mm | keep the fields and the keep-out as they are |
| 1–3 mm | set the new offsets; recompute the scan fields and the back-reflection keep-out (`cad/ft_checks.py`) |
| > 3 mm | fix the head's mount; the back-reflection study assumed (0, −30) |

Basis (estimate): 1 mm is the gap between the 15 mm keep-out and the 14 mm radius where the large returns begin
(`ftctl/backref.py`). 3 mm is where the back-reflection study's geometry starts to change.

**ftctl.** `burned_grid_layer(cfg)` builds the crosses, with the keep-out's left out, and checks them against S2's
field and `backref.check_layer`; `burned_grid_layer(cfg, n=8, orientation=False)` is the check grid. `grid_verdict(commanded,
measured)` scores the check grid with a rigid fit. `lens_axis_action(measured_xy)` picks the row of the table.

## 8. The drift that fails a build (6.0044)

The galvos date from 2003. The delay test pattern (beat 6.0044) measures their tracking error. This check sets how much
**drift** over a build fails it.

**What drift costs.** Drift moves every mark against the lens axis.

- The keep-out stops vectors at 15 mm from the axis, and a smooth melt pool's large returns start inside 14 mm
  (source: `ftctl/backref.py`). The Ø30 build area's front edge sits right at 15 mm. Drift toward the axis eats that
  1 mm.
- For FT-1's density coupons the geometry isn't judged, so the keep-out is what sets the limit.

**Pass and fail** (the start-to-end shift of a reference mark):

| Drift over the build | Verdict | Basis |
|---|---|---|
| ≤ 0.15 mm | pass | the head's 8 h drift is < 0.6 mrad (source: process README §6) = 0.153 mm at f = 254.4 (model) |
| 0.15–0.5 mm | the build stands; the head isn't meeting its spec. Re-run the drift test below after a 1 h warm-up; check the chilled water (issue 411: the loop halves the head's drift, model) and the room (+5 K of room moves the spot 37 µm, model: `analysis/coupled/`) | estimate |
| > 0.5 mm | the build fails: anything planned within 0.5 mm of the keep-out had less than half its margin. Take the head out of service until the drift test passes | half of the 1 mm margin (estimate) |

**How to measure it.** The video's plan, a cross on the plate's margin at the start and end of each build, can't work
as written: by the end, the plate is 15 mm down, under powder. Measure drift two ways instead:

1. **The commissioning drift test** (S2 or FT-0, then monthly and after any service on the head). It's this folder's,
   and it needs nothing new.
   - Mark a "+" at five points: (0, 0), (±12, +12) and (±12, −2), all 30 mm or more from the axis. At S2, mark them on
     a bare MK-18b on its stand. From FT-0 on, use a black-anodized Ø40 disc in the bore, raised to the powder plane.
   - After a 30 min warm-up, run a 4 h build list with the laser off, the chilled water on, and from FT-0 on the plate
     at 200 °C under argon.
   - Mark a "×" (the same cross turned 45°) at the same commanded centers.
   - Measure each "×" center against its "+" center under a microscope with a reticle or stage micrometer
     (±10–20 µm, estimate).
2. **Every build** needs one of these, neither of which is this folder's to make:
   - a reference mark where the end of a build can reach it, for example a black-anodized witness insert in the well
     block's top beside the bore, marked at the first and last layer. That needs a CAD change, and a field exception
     in ftctl for the two marks, because the field check allows only the Ø39.8 bed;
   - or the layer camera's view of each layer's contours against the plan, which waits on the camera's capture code.

**ftctl.** `drift_check(start_xy, end_xy)` returns the largest shift and the verdict.

## 9. FT-0: the trace O₂ cell's response and sample flow (6.0051)

The trace analyzer is an Alpha Omega Series 3000 (parts.csv G5). Its data (source: datasheet text read 2026-12-17):

- 90 % response < 10 s, typical, for the cell; ranges of 50 ppm and under depend on the sample system;
- sample flow 1.0–2.0 SCFH (0.5–1.0 L/min) at 0.1–1.5 psig;
- accuracy ±1 % of full scale.

ftctl assumes `Gas.analyzer_t90_s` = 30 s (estimate: "not in the Series 3000 sheet") and settles for
`trace_settle_s` = 90 s, three times t90.

**The span gas and its port are PR 517's** (issue 495, `gas-monitoring/README.md` §4.1 on its branch): G5b, 500 ppm
O₂ in N₂ (±2 %) through a fixed 0.5 L/min stainless regulator, into a span port (a tee and a ball valve) just before
the analyzer's inlet. The sample isolation valve G-04 (`control/io-list.csv`) closes while the span gas flows.

**Procedure.**

1. **Sample flow.** Put a flowmeter in the sample line: a 0–5 SCFH rotameter for argon, or a timed soap film. With the
   box at its build pressure (+5 mbar) and the build flow on, read the sample flow.
2. **Span.** Close G-04, open the span valve, and adjust the analyzer to read the gas, as its manual says. Record the
   as-found reading first.
3. **The cell's t90, at the span port.** Once the box reads under 100 ppm after the purge (estimate: a step five or
   more times its own size), switch from the box's gas to the span gas, and back. Log the reading at 1 Hz. t90 is the
   time from the switch to 90 % of the step. Take the slower of the two directions.
4. **The line's delay.** The sample line adds its volume over the flow (model): 2 m of 1/8 in. tube (1.75 mm bore)
   at 0.5 L/min adds under 1 s, and 3 m of 1/4 in. tube (4.6 mm bore) adds 6 s. Add any filter's or flowmeter's
   volume. The system's t90 is the cell's plus the line's.
5. **The OX-6 percent transmitter (G6),** the same way: its t90 to a step from air. The room monitor's bump kit
   (parts.csv S23) fits it, since G6 is the same OX-6 model as the room's S4.

**Pass.**

| Quantity | Pass | Basis |
|---|---|---|
| Sample flow at +5 mbar | 0.5–1.0 L/min | the analyzer's 1.0–2.0 SCFH (source) |
| System t90 (the cell's, the slower direction, plus the line's delay) | ≤ 30 s | ftctl's assumption; the cell's < 10 s (source) leaves 20 s for the line |
| OX-6 t90 | ≤ 30 s | sets `Gas.pct_t90_s` (15 s, estimate) |
| Span | after adjusting, reads 500 ± 20 ppm on the 0–1,000 ppm range, steady for 2 min | the analyzer's ±1 % of full scale plus the gas's ±2 % (source); 2 min (estimate) |

**If it fails.**

- t90 of 30–60 s: set `Gas.analyzer_t90_s` to the measured value and `trace_settle_s` to three times it. A layer then
  waits longer. That isn't a failure.
- t90 over 60 s: shorten or narrow the sample line, or move the analyzer closer.
- Flow under 0.5 L/min: fit the PMP-24 pump (parts.csv G8, $0–791; the low end means not needed). The analyzer asks
  for 0.1–1.5 psig at its inlet (source), and the box's +5 mbar is 0.07 psig, so expect to need it.
- A cell that won't span, or one whose as-found reading is far off and drifts: fit the spare cell (G5c, PR 517).

**ftctl.** `o2_step_response(t, ppm, t_switch)` returns one direction's t90. `o2_verdict(t90_up, t90_down,
sample_Lpm)` applies the table and gives the settings to write.

## 10. FT-0: the cross-flow over the Ø40 (6.0057)

On the Ø40 bed, a 45 × 4 mm slot nozzle (MK-11a) blows 27 L/min of argon: 2.5 m/s at the exit (source:
`config.Gas.build_flow_Lpm`). The CFD gives 2.50 m/s 3 mm above the build area, and 94–99 % of the fume caught (model:
`analysis/out/cfd/results.md`, which notes that nothing there has been checked against a measurement). The plan checks
the T3 bed's gas sheet, not this one.

**The probe: measure in argon with a total-pressure tube.** A thermal anemometer calibrated in air misreads argon, and
the published LPBF measurements calibrated their hot-film probe in argon with a free jet (source: Schniedenharn,
Wiedemann and Schleifenbaum 2018, doi:10.1108/RPJ-07-2017-0149).

- Use a hypodermic tube, Ø0.8–1.2 mm, its square end facing the flow.
- Read it against a static tap in the box wall on a micromanometer that resolves 0.1 Pa, for example The Energy
  Conservatory's DG-1000 (estimate: ±0.9 % of reading or 0.12 Pa).
- At 2.5 m/s, argon at 85.6 kPa and 20 °C (1.40 kg/m³) gives 4.4 Pa of dynamic pressure, so v comes to about ±1.5 %
  (model).
- At Re ≈ 160 on a 1 mm tube, a total-pressure tube needs no viscous correction (estimate).
- A thermal anemometer calibrated in argon is the alternative. Or measure in air at the same volumetric flow: Re then
  differs by about 11 % (model: ν of argon and air at Provo).

**Procedure.**

- Mount the tube on the recoater carriage through a gland, its tip 3 mm above the plate, set with a feeler gauge. The
  carriage runs along X; move the mount for each Y.
- Points: x = −15, −7.5, 0, 7.5 and 15 mm, at y = −10, 0 and +10 mm (the flow runs along Y), all at z = 3 mm. Add
  z = 1.5 and 6 mm at the center.
- Box closed, purged, build flow on. 30 s per point.
- A light tuft of PTFE thread on the tube shows the direction.

**Pass.**

- The mean of the 15 points at z = 3 mm lies within **1.75–3.25 m/s**, ±30 % of the CFD's 2.50 m/s. Basis
  (estimate): RANS slot jets near walls typically land within 10–20 % of measurements, plus the probe.
- **No point is under 60 % of the mean** (estimate). A starved side is a blocked hole or a lifted screen.
- **The blow test moves no powder.** Spread one layer of the lot to be used, run the build flow for 10 min with the
  laser off, and photograph the bed under raking light before and after. Basis (model):
  - On the Ø40, the CFD's bed shear averages 0.055 Pa over the build area, with a maximum of 0.071 Pa, and 0.083 Pa
    on the plate (`analysis/out/cfd/results.md`).
  - 63 µm AlSi10Mg starts to lift somewhere in 0.0525–0.1179 Pa, depending on the powder's cohesion
    (`analysis/coupled/README.md` Q3). The Ø40's shear sits at the band's bottom.
  - The coupled model found the same on the T3 bed at 86 L/min: the gas side settled, the cohesion open, and "a
    10-minute blow test ... settles it". The same test serves the Ø40.

**If it fails.**

- Too slow or lopsided: check the nozzle's seating and the screens before changing the flow.
- The blow test moves powder: lower the flow in 10 % steps until it doesn't. Then confirm the fume still clears in the
  first single tracks (camera, window ring temperature).

**ftctl.** `crossflow_check(points, p_box_kPa, T_C, blow_test_ok)` turns the pressures into speeds (argon's density
from the box's pressure and temperature) and returns the mean, the low point and the verdict.

## 11. FT-0: thermocouple calibration and polarity (6.0058)

The probes:

- **Type K:** plate, block and the CN708's limit (parts.csv H3); window ring and beam tube (MON6 patches, IEC-coded);
  box air and stage.
- **Type T:** the calorimeter's two probes (check 4).

**Polarity first, before any heat.**

1. **Colors.** On ANSI-coded probes (US) the red lead is negative. On IEC-coded probes (the Labfacility patches,
   MON6) the white lead is negative. Mixing the two codes in one harness is the usual way to reverse a probe.
2. **Magnet.** Type K's negative leg (alumel) is magnetic; its positive leg isn't. On type T the copper leg is
   positive.
3. **Warm-tip test.** Warm each tip with fingers or a hair dryer on low, one channel at a time.
   - Pass: the named channel rises **≥ 2 K**; every other channel moves **< 0.5 K**; none falls.
   - A channel that falls is reversed. If it rises but the reading is offset, warm the connector instead: a reversed
     extension cable shows as a reading that moves the wrong way when its connector is warmed.
4. **Open lead.** Pull each plug. ftctl raises TC_OPEN within a poll. Its check covers the plate, block, window ring,
   beam tube, box air and stage channels. The limit probe is the CN708's, which shows its own sensor break.

**Calibration, before installing** (all probes from one batch together):

1. **Ice point (ASTM E563):** crushed ice from distilled water in a Dewar, topped with water and stirred, 15 min. Each
   probe reads **0 °C within its ASTM E230 class**: type K standard ±2.2 °C, special ±1.1 °C; type T standard ±1.0 °C,
   special ±0.5 °C (source).
2. **Boiling point:** a rolling boil in a tall pot, probe tips 2 cm under the surface, clear of the bottom. At the
   day's station pressure, water boils at **95.3 °C at 85.6 kPa** (model: Antoine, NIST WebBook parameters). That's
   0.32 K per kPa, so read the pressure (not the sea-level value) on a barometer or a weather station. Pass: within the
   same class tolerance (±2.2 °C for type K standard at 95 °C, source).
3. Enter each probe's offset at the ice point as the SOLO's PV offset (plate and block). Note the window and box
   probes' offsets for the record.

**In place, hot.** At the first 200 °C hold (check 12a's step 3), after 30 min steady:

- the plate, block and limit probes agree within **±5 K**;
- the window ring and box air probes read plausibly against the model.

Basis: two standard type K probes may differ by 4.4 K (source), plus about 1 K of real gradient across the block
(estimate). Past 5 K, check each probe is seated (a probe that lifts reads low), then swap two probes to separate
probe from position.

**ftctl.** `warm_tip_check(channel, rises_K)` scores the warm-tip test. `fixed_point_check(readings, p_kPa)` scores the
ice and boiling points against `e230_tolerance_C`, and `boiling_point_C(p_kPa)` gives the local boiling point.
`hot_agreement(readings_C)` checks the 200 °C spread.

## 12. FT-0: proving the 240 °C cutout (6.0059)

The CN708 reads its own type K probe and opens K2 at 240 °C, latching. ftctl stops at 225 °C first
(`Thermal.soft_limit_C`). Proving it at 240 °C would push the plate past its 225 °C soft limit. Prove it at a lowered
setpoint instead, then restore it.

DwyerOmega lists the CN708 as discontinued, and its successor, the TSF-4040, displays only °F (parts.csv H2's note).
On that unit the values below are 212 °F to test, a pass band of 203–221 °F, and 464 °F to restore.

**Procedure** (no powder, box closed and purged as for the first heat):

1. **Record the CN708's settings.** Photograph its menu values: setpoint, the latch, the sensor type.
2. **Lower its setpoint to 100 °C.** Set ftctl's soft limit to 110 °C for the test (`Thermal.soft_limit_C`; this
   folder's function does it and puts it back).
3. **Heat** with the SOLOs set to 115 °C, and log the limit probe, the plate probe and K2's state.
4. **Pass:**
   - K2 opens when the limit probe reaches **100 ± 5 °C** (estimate: the CN708's own accuracy plus the probe's class);
   - the heater current drops to zero (a clamp meter on the heater bus);
   - LIMIT_OK drops on the Pi, and ftctl raises LIMIT_TRIPPED;
   - after cooling below the setpoint, K2 stays open until the CN708's manual reset is pressed.
5. **Soft limit:** with the CN708 still at 100 °C, set ftctl's soft limit to 90 °C and heat again. ftctl raises
   PLATE_OVERTEMP and turns the heaters off before the CN708 trips.
6. **Restore:** set the CN708 back to 240 °C and ftctl's soft limit to 225 °C. A second person reads both back and signs
   the log.
7. **Optional, and better:** with a type K simulator (a calibrator that sources the mV for a temperature) in place of
   the limit probe, step it to 235, 239, 240 and 241 °C with the setpoint at 240 °C. K2 must open between 238 and
   242 °C (estimate). This proves the real setpoint without heating anything. Borrow one: a lab or the electrician
   will have one.

**Never above 120 °C on the plate** during the test (estimate: well under the 225 °C soft limit and the sealed parts'
ratings). If K2 hasn't opened by 110 °C, stop: turn the SOLOs off and find out why.

**If it fails.** K2 not opening, or re-closing without the reset: the CN708 is wired or set wrong (no latch, wrong
sensor type, K2's coil on the wrong output). FT-0 doesn't heat until it passes.

**ftctl.** `heater_cutout_test(sup, operate, test_C=100)` runs steps 2–6. It heats with the SOLOs 15 K over the test
setpoint and expects ftctl's LIMIT_TRIPPED (the CN708 opening K2), then PLATE_OVERTEMP with the soft limit under it.
It restores ftctl's limits, and asks for the CN708 to be set back, even if the test fails.

## 12a. FT-0: the first heat's setpoint steps and holds (6.0060)

The first heat already has its pass (source: ftctl's `Thermal.ready_band_K` and `ready_hold_s`): plate and block at
200 °C ± 3 K for 60 s. The thermal FEA reaches 199 °C at the substrate in 6.5 min with the four block heaters, 9.5 min
with two (model: fast-track README, "What else the thermal FEA found"). ftctl allows 45 min
(`Thermal.heat_timeout_s`, whose note expects 15–20 min). What the video doesn't give is how to get there. Step up
rather than go straight to 200 °C: each step shows a wrong probe, a hot spot or a seal giving off fumes while there is
still margin.

**When.** After checks 11 and 12, with no powder, the box closed and purged under 1 % O₂ (ftctl's `Gas.heat_below_ppm`), and
O₂, box air, window ring and stage logged throughout.

**Steps and holds.** The hold starts when plate and block reach the ready band (± 3 K for 60 s).

| Step | Setpoint | Hold | At the end of the hold |
|---|---|---|---|
| 1 | 100 °C | 10 min | plate, block and limit probes within ±5 K of each other; box air under 45 °C; window ring under 55 °C |
| 2 | 150 °C | 10 min, then the SOLOs' autotune | the same |
| 3 | 200 °C | 30 min | the same; this is check 11's hot agreement. Then measure the plate's decay (6.0061) while it is hot |

Basis:

- 10 min is four or more of the plate's time constants, which the models put at 113–150 s (model: the video's
  6.0061). That's long enough for the plate to settle (estimate).
- 30 min at 200 °C is what check 11's hot agreement asks (estimate).
- ±5 K: two standard-class type K probes may differ by 4.4 K, plus about 1 K of real gradient (check 11).
- Box air under 45 °C and ring under 55 °C: ftctl's hold and warning (source: `config.Thermal`). The Zaber stages are
  rated to 50 °C, and the model puts the stage at 37 °C with the fan on (the video's 6.0060).
- The whole heat takes about 1 h 10 min (estimate: three holds and the warm-up).

**If it fails.**

- Not in the ready band within 45 min: a heater, an SSR or a SOLO output is wrong. Stop and check them cold.
- Probes more than 5 K apart: stop, let it cool, and check the probes' seating and polarity (check 11).
- Box air at 45 °C or the ring at 55 °C: stop at that step. Check the stage fan and the box's insulation before going
  higher.
- A smell or visible fumes: stop, cool down, and find the seal or adhesive before going higher (estimate).

**ftctl.** `first_heat_stages(sup)` runs the three steps: it sets each setpoint, waits for the ready band, holds, and
scores the end of each hold. A person reads the CN708's display for the limit probe (`read_limit_C`). It restores the
setpoint, and turns the heaters off at the end unless asked to leave them on for the decay test.

## 13. FT-0: the cover slide's loss that retires it (6.0062)

The slide soots up with fume. The beat's test: scan a hatch at full power on aluminum, under argon, for 5 min, never
parking the beam. Then refit the dump under the window, and measure what the slide still passes.

**Measuring loss.** Use the calorimeter (check 4) at 300 W, alternating slides in the same session: **new, used, new,
used**. Loss = 1 − (mean with the used slide / mean with the new one).

- The same-session repeatability is about ±0.5–0.7 % (estimate, from check 4's uncertainty at 300 W, part of which
  cancels between back-to-back readings).
- A loss under 1 % is not distinguishable from none.

**Pass and retire.**

| Measured loss | Action |
|---|---|
| < 1 % | keep |
| 1–2 % | clean as the slide's maker allows, measure again |
| ≥ 2 % | **retire the slide** |
| the 5 min full-power test shows ≥ 1 % | the gas isn't keeping fume off the window: check the cross-flow (check 10) before any build |

Basis:

- **Model, the process README §1.4 thermal lens (the cautious one):** at 2 % absorbed, the transient focus shift
  while scanning reaches 2.34–2.38 mm, about 0.6 of the Rayleigh range (this folder's recomputation: 2.36 mm). The
  spot grows 17 % and the peak irradiance drops 28 %, counting the 2 % lost (`out/marks.md`).
  - The coupled model gives a far smaller layer-mean shift for 2 % soot: 0.033–0.074 mm (`analysis/coupled/` Q2).
- **Model, the coupled model at 2 % soot:** the slide reaches 152 °C (102 °C with ftctl's dwell) and its stress
  1.23 MPa, against fused silica's 6.9 MPa. Stress scales with absorbed power, so about 5 % loss would reach half the
  limit (model, linear scaling an estimate). Never run a slide past 5 % loss.
- **Model, the same:** ftctl's window-ring probe can't see soot. 2 % moves the ring only 1.6–3.2 K. An IR thermometer
  on the slide would: about 40 °C clean, 100–160 °C sooted. If one is fitted, inspect the slide whenever it reads over
  100 °C (estimate).
- **Until the fouling rate is known,** change the slide every build (process README §1.4), and measure each used one
  as above. Once three used slides in a row show < 2 % after a full build, change it at that interval.

**ftctl.** `slide_loss(p_new_W, p_used_W)` returns the loss, its uncertainty from the readings' scatter, and the
action.

## 14. Rung 1: the bare-plate tracks' numeric acceptance, and sectioning (6.0065, 6.0070)

**The program** (`process/scan_program.py` `ladder_programs`): 18 lines of 10 mm, 1.5 mm apart, on a bead-blasted or
anodized 6061 disc at room temperature.

- Two at 50 W, 0.5 m/s, then 100–400 W in 100 W steps × 0.25, 0.5, 1 and 2 m/s.
- The lines stay inside r = 14 mm of the plate center, scanned from +Y to −Y.

**Top view.** Read each line's width under a microscope at 100–200× with a stage micrometer, at 2.5, 5 and 7.5 mm
along it.

**Sectioning** (6.0070), the method the plan lacked:

1. **Cut** once across all 18 lines at mid-length, with a precision saw and a diamond wafering blade, slow, with
   coolant.
2. **Mount** in cold-setting epoxy, cut face down.
3. **Grind** with SiC, 320 → 600 → 1200 grit (→ 2500 for aluminum).
4. **Polish** with 3 µm, then 1 µm diamond, and finish with colloidal silica.
5. **Etch** with Keller's reagent, about 10–20 s, to show the fusion boundary.
6. **Measure** at 100–500× with a calibrated scale bar: each track's width at the surface and its depth below the
   original surface, in ImageJ.

BYU's metallography lab has the saw, press and polishers (estimate: ask the lab that runs them). The same method serves
rungs 2–3 and the pads.

**Pass.**

| Quantity | Pass | Basis |
|---|---|---|
| Placement | pitch 1.5 ± 0.05 mm; length 10 ± 0.1 mm; the pattern's center within ±0.3 mm of the plate's | the burned grid's accuracy (check 7) and the plate's seating (estimate) |
| Back reflection | STA bit 3 ("High Back Reflection Level") clear for every line | the bit is logged from rung 1's first line (process README §1.5, item 3); ftctl stops on it (`faults.py`, BACK_REFLECTION) |
| Trend | at each speed, width rises with power; at each power, width falls with speed (within ±10 %, the reading's scatter) | Eagar–Tsai (model) |
| One absorptivity | a single A fitted to every line that melted (Eagar–Tsai on 6061, `marks.py`) gives an RMS log error ≤ 0.25 | the model's own fits: ±17 % over 15 published AlSi10Mg tracks, ±10 % over Bosio's 11 (source: process README) |
| Plausible A | 0.05 ≤ A ≤ 0.6 | flat aluminum ~0.05 (Boley 2016 via process README); 0.6 is past any conduction-mode figure for Al at 1070 nm (estimate) |
| Continuity | every line the fitted model says should melt is continuous over ≥ 90 % of its length | estimate |

The 200 W, 0.5 m/s line, for orientation: 70 µm wide at A = 0.1, 117 µm at A = 0.2 (model). On an anodized disc A
starts higher, and the fit takes that in.

**What A means.** The model's width depends only on A × P at a given speed, so A also absorbs any error in the power
table. Check 4 pins the power, so the fitted A is the plate's. If A comes out outside 0.05–0.6:

- recheck the power table (check 4), the focus (the focus ladder) and the surface finish before blaming the model;
- don't fail the machine for it.

**The 400 W lines.** ftctl turns a power into a setpoint through the ladder's table, and clamps at 100 % (source:
`Laser.setpoint_pct`). If 100 % delivers less than 400 W, the four 400 W lines run at the table's top: give the fit
that power for them (`delivered_W`), not 400 W. `lasers.power_check` compares a program against the nameplate 400 W,
not the table, so it won't flag them.

**ftctl.** `rung1_fit(rows, model)` fits A by least squares on log width, and checks the trend, the RMS, the range
and the continuity. The model's widths come from `process/meltpool.py`, or from `out/marks.json`'s table through
`table_model(rows)`.

## 15. Single-layer pads (6.0071)

Between single tracks and coupons: hatched areas one layer thick. Rungs 2–3 have set the starting set by then.

**The program** (`pad_layer`): six 5 × 5 mm pads, at 200 °C, one 30 µm layer spread by the recoater.

| Pad | P (W) | v (m/s) | Hatch (mm) | Tang value (model) | Energy (J/mm³) | Role |
|---|---:|---:|---:|---:|---:|---|
| A | 255 | 1.25 | 0.08 | 0.34 | 85 | a denser neighbor |
| B | 255 | 1.25 | 0.10 | 0.45 | 68 | the cube set (source: process README §2.2) |
| C | 255 | 1.25 | 0.12 | 0.59 | 57 | variant B (wider hatch) |
| D | 255 | 1.25 | 0.14 | 0.76 | 49 | finds the edge |
| E | 255 | 1.0 | 0.10 | 0.39 | 85 | variant C (the slower set) |
| F | 205 | 1.25 | 0.10 | 0.59 | 55 | 50 W under |

- Each pad has one contour at 150 W, 0.8 m/s (the process README's contour set).
- Centers at x = −7, 0, +7 and y = +4, −3, with 2 mm gaps. Every pad sits inside r = 12 mm of the plate's center and
  24 mm or more from the lens axis.
- Hatch along X (sideways to the beam tilt), turned toward the lens axis by `backref.make_inward`.
- The program passes ftctl's field check and back-reflection rules (the tests check it).
- The Tang values are the process model's at A = 0.20 and 200 °C (`out/marks.md`): Tang, Pistorius and Beuth's 2017
  criterion, where (H/W)² + (t/D)² ≤ 1 means full overlap. `tang_value(W, D, hatch)` recomputes them from the track
  widths and depths rung 3 measured.

**Pass.**

- **Top view (all pads).** Pad B and pad A are continuous over **≥ 95 %** of their area: no bare stripes between
  tracks, no balling (beads) along the tracks. Every pad is flat and bonded: no edge lifts more than 0.1 mm (a feeler
  gauge under a straightedge). Basis (estimate).
- **Section (pads B and C,** cut across the hatch at mid-pad, as in check 14). Fused to the plate everywhere, no gaps
  between tracks, and the measured Tang value ≤ **0.6** for the hatch carried to rung 4. Basis: Tang's ≤ 1 (source)
  with the process model's margin (variant B is 0.60).
- **During the scan:** STA bit 3 clear, O₂ under 1000 ppm (ftctl's layer start, source).

**Carry to rung 4:** the largest hatch whose pad passes, but no more than 0.10 mm. If B fails and A passes, the coupons
take A's hatch.

**ftctl.** `pad_layer(cfg)` builds the layer and checks it (field and back-reflection). `pad_verdict(results)` picks
the hatch for rung 4. A section over 0.6 rules out its own hatch and every wider one.

## 16. FT-1: the balance for the dose calibration (6.0074)

**Needed: yes, one that reads 1 mg.** The dose calibration (`commission.dose_calibration`) weighs what each stroke
leaves in the overflow cup: 0.100 g at its target of two layers on the Ø40, and 0.025 g at its free-flow mark of half
a layer (model: `layer_mass_g`, 0.050 g a layer). The 20-cycle test (`dose_spread_test`) asks for a CV under 15 %
(source). Nothing in parts.csv on this branch weighs to a milligram.

**The balance is parts.csv P4, from PR 517.** PR 517 (issue 495) adds P4, an Ohaus Scout STX223. Its specifications
(source: TEquipment's page, read 2026-12-17; the hook and the cells from Ohaus's datasheet and Transcat's page, as
summarized by search and in PR 517):

- 220 g capacity, 0.001 g readability;
- repeatability 0.002 g (1σ), linearity ±0.003 g;
- a weigh-below hook;
- runs on AA cells as well as its adapter, so it works inside the glovebox.

It meets the dose's need (model, [`out/marks.md`](out/marks.md)):

- 2 mg (1σ) is 2 % of one stroke's dose at the target;
- at the free-flow mark, the mean of the three repeats carries 4.6 %;
- in the 20-cycle test, a true CV of 15 % reads 15.1 %.

PR 505's procedures name an A&D EJ-123 (120 g × 0.001 g) for the same job and defer to PR 517's pick. **This folder
adds no third balance.**

**Check the balance before each dose calibration** (estimate, from its datasheet):

- level it, and shield it from drafts: the box's open door, the glovebox's circulation;
- a 100 mg check weight (OIML class F1 or better) reads 0.100 ± 0.003 g;
- ten weighings of the empty cup scatter no more than 0.002 g (1σ).

If it fails, fix the setup before blaming the dose.

**The coupons need a finer balance (check 17).** ASTM B311's Table 1 asks for a balance that reads 0.0001 g on
specimens under 10 g (source, as summarized by search; the standard itself was not read). FT-1's cubes weigh 1.0–4.0 g
(model). On P4, one weighing of a 5 × 5 mm cube carries ±0.63 % on its density (model), against a 1.5 % pass band. P4's
weigh-below hook can screen the 10 mm cubes (±0.16 %, model), but not judge rung 4. So rung 4 needs a 0.1 mg analytical
balance with a density kit:

- **Borrow one first.** BYU's chemistry and materials labs have analytical balances (estimate).
- **If none can be borrowed,** buy one. Prices (source, read 2026-12-17):
  - the Ohaus Pioneer PX124 AM (120 g × 0.1 mg, internal calibration, catalog 30429838): about $3,000 at TEquipment
    (list about $3,500; in stock);
  - Rice Lake lists the PX's density kit (its part 191877) at about $1,500.

  A bridge and basket made in house does the kit's job for about $50 (estimate).

**In the BOM.** PR 473's `bom-full/` merged into the fast-track branch while this was written, so the balances are
three lines in [`../bom-full/lines/monitoring-safety.csv`](../bom-full/lines/monitoring-safety.csv), under Lab safety
equipment beside P1's glovebox. Like the glovebox's line, each carries the bought price, with "$0 if borrowed" in its
notes.

| Line | Item | FT-0 / FT-1 / FT-1V | Price (source, 2026-12-17) |
|---|---|---|---|
| P4 | Ohaus Scout STX223 (catalog 30253006), the dose's balance | 1 / 1 / 1 | $784.13 at TEquipment (list $1,318.00) |
| P7 | Ohaus Pioneer PX124 AM (catalog 30429838), the coupons' balance | 0 / 1 / 1 | about $3,000 at TEquipment |
| P7 | Rice Lake 191877, its density kit | 0 / 1 / 1 | about $1,500 (list) |

- **P4 is PR 517's pick, entered once.** TEquipment's page was read here; PR 517's parts.csv row prices it at
  $889.99–1,337.00 from search results. When PR 517 merges, don't add a second P4 line. PR 517's own line
  (`supply/bom-lines.csv` on its branch) names the sub-assembly "Powder handling", which `bom-full/lines.py` doesn't
  accept.
- **The generated BOM isn't re-run here.** A new line renumbers every later row's B-number, about 650 generated lines,
  which would conflict with every other PR that touches the BOM. Re-run it once the parallel PRs have merged:
  `python bom_full.py && python reconcile.py && python orders.py && python report.py` in `bom-full/`. That run moves
  FT-1's shop-route total from $72,000 to $77,000 (about +$5,000), and FT-0's by +$784 (model: a trial run of the
  same scripts).
- **parts.csv:** [`parts-row.csv`](parts-row.csv) gives P7 as one proposed row, $0 to about $4,500, with the low end
  for a borrowed balance as P1 does for the glovebox. P7 follows PR 517's P2–P6; renumber it if another row takes P7
  first. It is not in parts.csv yet: parts.csv feeds the fast-track README's totals and the order lists, which other
  threads are editing now, so it goes in with the next run of `fast_track.py`.

## 17. Rung 4: the coupons' acceptance (6.0082)

The first build is three 10 × 10 mm cubes and two 5 × 5 mm cubes, 15 mm tall (process README; §3.11 asks for at least
2–5 mm). The three 10 mm cubes bracket the starting set: A is the nominal set (255 W, 1.25 m/s, 0.10 mm hatch), B a
0.12 mm hatch, and C 1.0 m/s. The two 5 mm cubes, d and e, repeat the nominal set (source: the build file's parts,
`process/out/build_first_coupons_15mm.npz`). The reference is Bosio et al. (2019, doi:10.1016/j.matdes.2019.107949):
cubes of this size reached under 1.5 % porosity.

**Method.**

1. **Archimedes, every cube** (ASTM B311).
   - Saw or break each cube off the plate; remove the support stubs and loose powder (ultrasonic bath, then dry).
   - Weigh it dry in air, then suspended in distilled water with a drop of surfactant, on the density kit. Read the
     water temperature for its density.
   - Weigh each cube three times and average.
   - The as-built surface is rough and traps air: wet it, look for bubbles on the basket. If readings scatter more than
     0.1 %, coat the cube (a thin lacquer, weighed) or rely on the section.
2. **A polished section of cube A, and of whichever nominal cube scores lowest.** Cut along the build direction
   (XZ), mid-cube, and prepare it as in check 14, without etching.
   - Image the whole face at 50–100×, stitched.
   - Measure porosity by thresholding in ImageJ, above the first 0.3 mm (the first 10 layers aren't representative:
     §3.11).
   - Look for cracks at 200×.

**Pass.**

| Measure | Pass | Basis |
|---|---|---|
| Archimedes density, each nominal cube (A, d, e) | ≥ **98.5 %** of 2.67 g/cm³, i.e. ≥ 2.630 g/cm³ | Bosio's < 1.5 % porosity (source); AlSi10Mg at 2,670 kg/m³ (source: Tang's inputs in `process/meltpool.py`) |
| Section porosity, above 0.3 mm | ≤ **1.5 %** of the area | the same reference |
| Cracks | none | the alloy shouldn't crack (AlSi10Mg); the crack-prone alloys come later |
| Build | completed to height, no recoater crash or ftctl abort | FT-1's own exit (fast-track README) |

- **The rung is judged on the nominal cubes.** B and C are scored on the same marks and recorded: they place the
  window, and a variant that fails doesn't fail the rung. If the nominal cubes fail and B or C passes, the next build
  runs that set on all five cubes and is judged on it.
- The reference density is uncertain by about ±0.01 g/cm³ (±0.4 %, estimate: published AlSi10Mg values range
  2.66–2.68). That is why the section decides when the two disagree.
- A helium pycnometer reading on the powder lot would pin the reference better. Use one if BYU has one free.

**If it fails.** The O₂ log decides what comes next:

- O₂ under 1000 ppm throughout: the process set is off. Move along the pads' and tracks' evidence: hatch first, then
  speed.
- O₂ high or wandering: the vacuum cube (FT-1V) is the next step, per FT-1's exit.

**ftctl.** `coupon_density(m_air_g, m_water_g, water_C)` returns the density. It takes the water's density at its
temperature (Tanaka et al. 2001) and corrects for the air's buoyancy. `coupon_verdict(densities, section_porosity,
sets=FIRST_BUILD_SETS)` applies the table to the nominal cubes, scores the variants, and names the set for the next
build if the nominal fails.

---

## Instruments

Borrow first. Only the balances are BOM lines (check 16): P4 for the dose, and P7, the analytical balance, $0 if
borrowed. The rest are standard lab or electrician's kit, and the build team should line them up before the stage that
needs them.

| Instrument | Check | Note |
|---|---|---|
| Printed 1 mm grid, steel rule, loupe or phone on a tripod | 1 | — |
| Low-resistance ohmmeter or installation tester (IEC 61557-4) | 2 | the electrician's |
| Hot-air rework station, thin type K probes, Kapton tape, hot plate | 3, 11 | — |
| 5–10 L bucket, stopwatch, 1 g scale | 4, 5 | the timed flow catch |
| An MCC 134 input for the calorimeter's series-opposed pair | 4, 5, 13 | the stage's ch3, borrowed with the heaters off; or a second MCC 134 ($153, parts.csv C3), the wiring thread's call |
| Thorlabs DET10A2 kit (parts.csv L9b, option) and the PicoScope | 6 | $496 (source) |
| Spare MK-18b plates (already ×2), flatbed scanner at 2400 dpi with a chrome-on-glass grid, or a CMM | 7, 8 | metrology lab |
| Microscope with a reticle or stage micrometer | 8, 14, 15 | — |
| Span gas, 500 ppm O₂ in N₂, its 0.5 L/min regulator and the span port (G5b and its port, PR 517); a 0–5 SCFH rotameter | 9 | G5b is PR 517's row; the rotameter isn't priced |
| Hypodermic total-pressure tube and a 0.1 Pa micromanometer, or an argon-calibrated thermal anemometer | 10 | not priced |
| Ice Dewar, distilled water, barometer; type K simulator (optional) | 11, 12 | — |
| Clamp meter | 12 | the peak-hold meter from first power-up |
| Precision saw, mounting press or cold epoxy, polisher, Keller's reagent, colloidal silica | 14, 15, 17 | BYU metallography |
| Milligram balance (P4) and a 100 mg check weight, class F1 | 16 | the dose; bom-full's P4 line, PR 517's parts.csv row |
| Analytical balance, 0.1 mg, with density kit | 17 | borrow; else bom-full's P7 lines |

## Not settled here

- **The LSO's Class 1 check (6.0036):** the LSO's to set and sign.
- **The IPG back-reflection question (6.0030):** IPG's answer, with the unit's serial number.
- **The purge time (6.0052–6.0053):** the self-consistency thread's (issue 493, PR 509). On this branch the plan's
  13–31 min (`control/README.md`) and the CFD's 3.1 min to 1000 ppm (fast-track README) still disagree. PR 509
  settles it on the CFD: 3.1 min in the box, 3.4 min at the exhaust where the trace cell samples (model). It hadn't
  merged when this was written. Checks 9, 10 and 13 start after "the purge", whatever its length.
- **The back-reflection ramp's steps (6.0047):** the back-reflection thread's.
- **Per-build drift** (check 8) needs a witness insert (CAD) and a field exception (ftctl), or the layer camera's
  capture code. Each belongs to its own thread.
- **An input of its own for the calorimeter** (check 4): a second MCC 134, or the stage's input borrowed as check 4
  describes. The wiring thread's call.

## Sources

Read on 2026-12-17 unless noted. No publisher PDFs are kept here.

- SCANLAB hurrySCAN 25 product page: nonlinearity < 3.5 mrad / 44°, gain error < 5 mrad, zero offset < 5 mrad, skew
  < 1.5 mrad, galvo ranges ±0.26 and ±0.40 rad. SCANLAB correXion pro: < 20 µm after correction at f = 163 mm (as
  summarized by search).
- IEC 61010-1 protective bonding (0.1 Ω, 0.2 Ω with a non-detachable cord; 25 A or 1.5 × rated, 1 min), as summarized
  by Hioki and In Compliance Magazine. NFPA 79 and IEC 60204-1 continuity tests (not read in full).
- Sensata-Airpax 67L075 (75 ± 5 °C, NC, TO-220): distributor listings and RS's sheet, through search.
- Alpha Omega Series 3000 trace O₂ analyzer datasheet (response, sample flow and pressure, accuracy).
- MCC 134 electrical specification, rev 1.0 (2019): 24 bits, ±78.125 mV, types J, K, R, S, T, N, E and B, 1 s
  update interval; no noise figure given.
- IPG YLR-series datasheet (rev 2/26) and the 24-pin interface figures quoted in `control/README.md` §5.
- ASTM E230 (thermocouple tolerances), ASTM E563 (ice point), ASTM B311 (density of PM materials, < 2 % porosity).
- NIST Chemistry WebBook, water: Antoine parameters (Bridgeman and Aldrich 1964, 344–373 K). NIST Monograph 175:
  type T polynomial.
- Schniedenharn, Wiedemann and Schleifenbaum (2018), Rapid Prototyping Journal 24(8): 1296–1304,
  doi:10.1108/RPJ-07-2017-0149: hot-film shielding-gas measurements in an LPBF chamber, calibrated in argon.
- Bosio et al. (2019), Materials & Design 181: 107949, doi:10.1016/j.matdes.2019.107949.
- Tanaka et al. (2001), Metrologia 38: 301–309, doi:10.1088/0026-1394/38/4/3: the density of water against
  temperature, used by `coupon_density`.
- Prices: TEquipment's Ohaus PX124 AM page (catalog 30429838: $2,884.05, list $3,393.00, in stock); Rice Lake's
  Pioneer PX series page, Options table (191877, density kit, list $1,465.00), read through the CubXL Pi rig because
  the page refuses the runner. Fisher's kit page (01919323) put up a security check, so it wasn't read.
- Tang, Pistorius and Beuth (2017), the lack-of-fusion criterion, as used in `process/meltpool.py`.
- This repo: `process/README.md` (§1.2, §1.4, §2.2, §6), `process/meltpool.py`, `analysis/out/cfd/results.md`,
  `analysis/coupled/README.md`, `control/README.md`, `control/ftctl/config.py`, `fab/parts.py`, `parts.csv`.
