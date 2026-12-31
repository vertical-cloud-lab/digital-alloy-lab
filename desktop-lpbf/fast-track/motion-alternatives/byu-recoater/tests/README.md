# BYU-built recoater vs the used Zaber: January bench tests (draft, Dec 19, 2026)

These tests decide whether FT-1 keeps the used Zaber X-LSM150A (from eBay; it lands about Dec 29-30, and the 30-day
return window closes about Jan 29, `budget-35k/bought.csv` M1d) or the BYU-built recoater in [`../`](../) takes its
place. The rule
([decision sheet](#decision-sheet)): **return the Zaber only if the BYU stage passes T1, T1b, T2 and T3 by Tue Jan 19.**
The dates and names are a draft for the people below to confirm. Numbers are labeled measured, model or estimate;
every pass mark is this plan's (estimate) unless it says otherwise.

The dates below are route C, the January bake-off. The [recommendation](../README.md#recommendation) defaults to route
B, because holding both stages through January is over the cap. There, only the Zaber's T0, T1 and T1b's stiffness
check run now, as its acceptance test inside the return window. The BYU tests run after first coupons, with the same
marks, and decide whether the BYU stage replaces the X-LSM150B upgrade.

| Test | Question | Stage | When (draft) | Who (draft) | Time |
|---|---|---|---|---|---|
| T0 | Is the indicator good enough? | none | Wed Dec 30, or the day the Zaber's X-USBDC lands (by Wed Jan 13) | Josh, Audrey | 30 min |
| T1 | Does the blade come back to the same height every stroke? | Zaber | with T0 | Josh, Audrey | 2.5 h |
| T1b (stiffness only) | How far does the blade give under load? | Zaber | with T0 | Josh, Audrey | 15 min |
| Seal check | Does the shaft seal leak? | seal housing on a pot | Tue Jan 12 | Ronnie | 1 h |
| T0 again, T1 | the same | BYU (made Jan 6-11, assembled Tue Jan 12) | Wed Jan 13 | Ronnie, with one of Jacob, Carl or Gage | 5.5 h (two runs) |
| T1b, early seat check | Does the seat come back to the same height after a dose, and after 3,000 of them? | MK-43 and an arm on the bench | Fri Jan 8 | Ronnie | 1 h |
| T1b | Does the breakaway let go only in a crash, and come back to the same height, also after each dose? | BYU | Wed Jan 13, after T1 | the same | 1 h |
| T2 | Does it keep working in powder? | BYU | Thu Jan 14 - Fri Jan 15 | Ronnie, with the same helper | 6 h over 2 sessions |
| T1 again | Did powder change the blade height? | BYU | Fri Jan 15 | Ronnie, with the same helper | 2.5 h |
| T3 | Does the module slow the purge or let O2 and water in? | FT-1's box with BYU (run A: FT-0's purge on Jan 13) | Tue Jan 19, when the recoater goes into FT-1 | Chris, Josh | half a day |
| Decision | Keep or return the Zaber | | Wed Jan 20 | Sterling (his eBay order), Brandon reviews | |

Mon Jan 18 is MLK Day, a BYU holiday (to confirm). FT-0 has the box from Jan 12 to first tracks (about Jan 14-15,
break plan), so T3 waits for it. T3's run B is the day the recoater goes into FT-1 anyway: if the BYU stage passes, it
stays in; if not, the Zaber goes in its drawn place the next day. The build that comes before these dates is in
[`../schedule.md`](../schedule.md).

## Rules for every test

- **The Zaber stays returnable.** No powder near it, ever (it never goes into T2's box or a box that has seen
  powder). Use its own mounting holes, take no cover off, add no grease, keep the box and packing, photograph it and
  note its serial number on arrival.
- **No powder in CB 154 before EHS clears it** (`shop/break-plan.md`). T0, T1, T1b and T3 are clean. T2 runs on a
  non-combustible surrogate until then ([T2 fallback](#if-ehs-hasnt-cleared-powder-by-thu-jan-14)).
- **Every reading goes into a CSV in `data/`**, one row per reading, the same day. Paper is a backup only. Then run
  `python analyze.py` and read `report/report.md` before the next run. Commit the CSVs and the report.
- **Temperature:** let the stage, stand and room settle 30 min with hands off; log the room temperature at the start
  and end in `runs.csv`. The indicator stand is never touched during a set.

## The measurement (T0 and T1)

- **Base:** the stage bolts to a base plate: FT-1's deck (MK-01) or a 1/2 in. aluminum plate with the deck's holes,
  sitting on the granite surface plate or a solid bench. For T1 before and after T2, the BYU module stays bolted to
  the same plate throughout.
- **Moving target:** a ground steel gauge block (about 25 mm) clamped on the hopper beside the silicone cord, its
  bottom face level with the cord's lower edge (within 0.5 mm). The cord itself is too soft to read. Seat the block
  against a flat on the bracket so it goes back to the same place.
- **Indicator:** a 1 µm indicator (or finer) with a lifting cable, on a stand on the base plate, tip up, under the
  target. The BOM's tool rows price two: a Mitutoyo 2109S-10 dial (1 µm, $249.95 at Penn Tool) and the iGaging
  35-A67-25 (1.27 µm counts with a data port, $119.95), the one issue 483's piston plan named. Use the same one on
  both stages. Its tip touches only while the carriage is stopped. A magnetic base won't grip granite or the 6061 deck:
  switch the magnet on over a steel plate clamped down, or stand the base on its weight against a fence.
- **Master (the zero check):** a ground parallel resting on two 1-2-3 blocks on marked spots of the base plate,
  bridging over the tip at the target's height (within the indicator's range). It is read before and after each set
  of 20, so heights can be compared between sets, points and days (target mean minus master mean).

```
        bracket arm ──┐
             hopper  [##]  cord ── blade line
             target  [GB]  gauge block, bottom face at the blade line
                       ^   tip up, retracted while the carriage moves
                      [I]  indicator on its stand
   ══════════════════════════════ base plate (stage bolted to it) ══════════
   master: a parallel on two 1-2-3 blocks, placed over [I] only when the carriage is parked away
```

## T0: instrument floor

**Purpose:** the indicator's own scatter, so T1 measures the stage and not the instrument.
**Equipment:** the indicator, its stand, the master bridge, the base plate. **Setup:** the master bridge over the tip,
left in place (a still target).

- [ ] Settle 30 min, hands off. Add a row to `runs.csv` (run `T0-<date>`, test T0, indicator model and resolution).
- [ ] 20 times: retract the tip with the lifter, let it down gently, wait 2 s, read. One row each in `t0_floor.csv`
      (point `floor`, kind `target`, stroke 1-20).
- [ ] Optional T0b, 5 min: the same 20 reads on T1's target with the stage powered and holding at x = 0, no moves
      (stage `byu` or `zaber`, run `T0b-...`). If it is far above T0, the stage's holding (the closed-loop drive's
      dither, a fan, the bench) adds noise before any motion.

**Pass:** sigma ≤ 0.5 µm. For an indicator with 1 µm counts, all 20 reads on two adjacent digits instead: such an
indicator splitting evenly between two digits shows sigma of about 0.51 µm however good it is (model).
`analyze.py` takes the floor as the larger of sigma and the resolution over √12 (0.29 µm for 1 µm counts).
**If it fails:** clean the tip and target, shorten the stand's arm, use the cable lifter, rerun. Still failing: get a
0.5 µm or 0.1 µm indicator (`../../sensors.md` lists the Mitutoyo ID-C and Sylvac S_Dial Nano).

## T1: blade-height repeatability (both stages, identical)

**Purpose:** does the blade come back to the same height every stroke ([`../requirements.csv`](../requirements.csv)
R1: ±5 µm)? Run clean, no powder. **Equipment:** as above, plus the stage and its controller: the BYU module with the
Pico and CL42T running [`bench_stroke.py`](bench_stroke.py), or the Zaber with its 48 V supply, X-USBDC and a PC
running [`zaber_bench.py`](zaber_bench.py). On the Zaber, run the base branch's `shop/zaber_accept.py` first, the
same day (its settings, homing and drift check, with a 0.5 kg block on the carriage; the base branch's rubber-duck,
section 7). Its rows go to its own `zaber_accept.csv`; T0 and T1 here follow it.

**Setup:**
- The hopper on its bracket on the carriage, with its vibration motor and cord, empty, with a 100 g steel weight
  inside for the powder charge. Weigh the moving assembly; record it in `runs.csv` (`moving_mass_g`). The BYU stage
  uses its new bracket (or a dummy of the same mass and reach), the Zaber the drawn one. The T3 hopper set (MK-28) is
  on the base branch's "order soon" list, not yet placed (`shop/order-now.md`): until a hopper is made, use a dummy
  of the same mass and reach on both stages, the same one, and say so in `runs.csv`. The Jan 8 seat check and T2
  need a real hopper with its vibration motor.
- Marked spots on the base plate for the stand and the master at each point: L, C, R under x = -45, 0, +45 mm
  (hopper center, over the T3 plate); E1, E2 at x = 0 under the two ends of the cord (the roll check: move the target
  to each end).
- BYU: do [Before the first run](#before-the-first-run-software-wiring-first-move) once. Then `home`, put the hopper's
  center over the x = 0 mark (`goto 0`, `jog`) and type `setx0`. The Zaber uses ftctl's offset (69.95 mm) and homes
  itself.

**Steps (each run):**
- [ ] Row in `runs.csv`: run name (`zaber-26`, `byu-40`, `byu-26`), speeds, indicator, mass, room temperature.
- [ ] Settle 30 min with the stage powered.
- [ ] Retract the tip and take the master off first: the stage moves as soon as the run starts. Start: Zaber
      `python zaber_bench.py --port COM5 --run zaber-26 --operator XY`; BYU `t1 byu-40` (40/104 mm/s) or
      `t1 byu-26 26 26` at the Pico prompt. Each runs 50 warm-up strokes, park to park (x -64.0 to +76.5).
      `zaber_bench.py` prints the stage's firmware. Below 7.25 a move can't carry its own speed, so it sets the
      stage's `maxspeed` and `accel` settings instead and puts them back at the end (the base branch's
      `shop/rubber-duck-dec18.md`, section 7, found this).
- [ ] The Zaber's acceptance on route B (the same rubber-duck, section 7, step 5) runs point C only
      (`--points C`). `analyze.py` then shows the Zaber's T1 as incomplete, not failed: only a measured point
      outside its marks fails it. Route C's comparison needs all five points.
- [ ] At each point's prompt: set the stand on its mark, place the master, read it 3 times (retract, release, wait
      2 s, read, type), remove the master. At E1 and E2, first move the gauge block to that end of the cord, and back
      to the middle after E2.
- [ ] 20 strokes. The program moves from the left park to the point at the spread speed (approached from the left),
      stops and waits 1 s. Release the tip onto the target, wait 2 s, read, type the reading, **retract the tip
      fully**, press Enter. Press the button instead only when the reading is written on paper: it logs an empty
      reading and drops anything typed. It then finishes the stroke to the right park and returns to the left park
      at the return speed.
- [ ] After the 20th: read the master 3 times again. Next point.
- [ ] Copy the rows into `data/t1_blade.csv` (the Zaber script appends them itself; the BYU ones are in
      `t1_<run>.csv` on the Pico: Thonny's file pane). Run `analyze.py`.

| Run | Spread / return (mm/s) | Why |
|---|---|---|
| `zaber-26` | 26 / 26 | the Zaber's top speed |
| `byu-40` | 40 / 104 | the spread at FT-1's 40 mm/s; the return at ftctl's 104, quicker than the BYU stage's 40 in a build (R6) but at the same acceleration, so the same load on the seat at each stop |
| `byu-26` | 26 / 26 | like for like with the Zaber |
| `byu-40-postT2` | 40 / 104 | after T2; `baseline` = `byu-40` in `runs.csv` |

**Data:** per reading, `stage, run, point, kind (target or master), stroke, reading_um, stop_mm, time, operator`.

**Pass, at each point:**
- [ ] sigma ≤ 1.5 µm;
- [ ] every stroke within ±5 µm of the point's mean (goal ±3 µm, reported only);
- [ ] the last five strokes' mean within 2 µm of the first five's. At sigma 1.5 µm, noise alone fails this about
      1 time in 30 (model), so rerun a point once (`t1p`, below) before calling it drift. If the master drifted by the same amount,
      the setup moved, not the stage.
- Recorded, not marks: straightness (point C against the line through L and R; flagged over 30 µm) and E2 minus E1.

**Time:** about 30 s a stroke with the reading, 13 min a point, 2.5 h a run with setup and settling (estimate).
**If it fails:** run T0b; check the master's drift; look for one bad point (debris on a rail, a damaged ball) against
all points (preload, a loose bracket or clamp). BYU: check the rail and bracket bolts and that the hopper's moment
loads the two blocks as designed; one fix and a rerun by Fri Jan 15. Zaber: see the [decision sheet](#decision-sheet).

## T1b: the arm and the breakaway (BYU; stiffness on both)

**Purpose:** T1 runs with no load on the blade, so it can't see the arm. T1b checks what the BYU arm adds: the
magnetic kinematic seat must let go in a crash and only then, and come back to the same height. It also measures the
blade's stiffness on each stage. Model ([`../out/requirements.md`](../out/requirements.md) §1, §3):
- release along x at 2.5-4.2 N at the blade's middle ([`../out/seat_statics.md`](../out/seat_statics.md): the
  onset without friction, and the most friction can hold). The blade is 91.5 mm in front of the 11 mm seat, so the
  twist sets it. R10's crash limit is 20 N;
- the magnets hold the arm against tipping forward up to 3.3-3.6 N pulled down at the blade (an estimated 46 N of
  pull at the 0.5 mm gap, 13.5 mm behind the front balls, against the hopper's weight about 66 mm in front);
- **the hopper's vibration motor opens the seat at every dose** ([`../out/seat_statics.md`](../out/seat_statics.md)):
  its unbalance turns 19-36 N at 133-183 Hz, the seat holds 2.4-3.6 N at the motor, and the arm and hopper on the
  seat have modes in that band, so nothing isolates it. Since the vibrator stops before the plate, what matters is
  whether the seat comes back to the same height after each dose. The dosing run below measures that;
- about 12 µm/N at the blade for the BYU T3 arm and 10 µm/N for the Ø40's: CalculiX on the arm held at the balls,
  plus about 3 µm/N for the seat's contacts (Hertz; [`../out/arm_fe.md`](../out/arm_fe.md)). On the Zaber, 16.8 and
  11.0 µm/N for the hopper on its upright with the carriage taken rigid (bed-recoater FE), plus the carriage's own,
  unknown.

**Equipment:** T1's indicator, stand and target. Two slotted masses, 100 g and 200 g, on a wire hook (a lab balance
set). A push-pull force gauge or a spring scale that reads 0.1 N, up to at least 10 N: borrow one (not in the BOM;
a 10 N spring scale is about $15-30, estimate). The hopper's vibration motor on its 12 V supply.

**Early seat check (BYU, Fri Jan 8, once MK-43 is made; about 1 h).** No stage needed. It tells, a week before the rest
of T1b, whether the seat comes back to the same height after a dose, and whether 3,000 doses of chatter wear it, so a
seat that fails stops the BYU route before most of the shop hours are spent. T2 can't test the wear: with AlSi10Mg in
air the brushed vibrator stays off.
- [ ] Clamp the carriage MK-43 (pins pressed in, magnets and shims fitted) to a surface plate or the T1 base plate.
      Set the arm that's made (MK-47, the Ø40's, from Jan 6) on the seat, with a hopper (MK-08 or MK-28, whichever is
      built) and its vibration motor on it, and the 100 g weight wedged in with a PTFE block. Fit the ground jumper
      and route the motor's cable as drawn.
- [ ] T1's indicator on its stand, the tip on a target under the blade's middle. Read the master 3 times.
- [ ] 20 times: type `vib` at the Pico prompt (0.15 s, then braked, as a dose), wait 2 s, read the blade.
- [ ] Read the master 3 times. Type the rows into `data/t1_blade.csv` as run `byu-dose-bench`, point C (kind
      `master`, stroke 0 before and 20 after; kind `target`, strokes 1-20; stage `byu` on every row), with a row in
      `runs.csv` (test `T1b`, stage `byu`).
- [ ] Retract the tip. `vib 0.15 3000 0.6`: 3,000 doses, one every 0.6 s, about 30 min (nobody needs to read).
- [ ] The same 20 doses and reads again, with the masters, as run `byu-dose-bench-3000`; in `runs.csv` its
      `baseline` is `byu-dose-bench`. Run `analyze.py`: it reports both with the dosing runs, and the height change.
- **Pass:** both runs meet T1's marks (sigma ≤ 1.5 µm, every reading within ±5 µm of the mean, the last five within
  2 µm of the first five), and the height (master-referenced) moved ≤ 5 µm over the 3,000 doses, as after T2.
  **If it fails,** tell Sterling the same day. The BYU route stops there, the Zaber stays, and the remaining shop
  hours go back to the plan.

**Steps (T3 arm, MK-46; repeat the release and re-seat on the Ø40 arm, MK-47, if time allows).** Fit the short ground
jumper across the breakaway ([`../argon-review.md`](../argon-review.md) §4) and route the vibration motor's cable as
drawn, as they will be in FT-1: at 2.5-4 N of release, either can pull the arm off its seat.
- [ ] Row in `runs.csv` (run `byu-t1b` or `zaber-t1b`, test `T1b`, stage `byu` or `zaber`). Stop the stage at x = 0 (BYU: `home`, then
      `goto 0` at the Pico prompt; Zaber: `python zaber_bench.py --port COM5 --park 0`), the tip under the target at
      point C. One row per reading in `data/t1b_arm.csv`.
- [ ] **Stiffness (both stages):** read 3 times with nothing hung (retract, release, wait 2 s, read). Hang 100 g from
      a wire loop around the hopper's bottom at its middle, next to the target; read 3 times. Then 200 g, then none
      again. Check `stiffness`, trial 1-4, `load_n` 0, 0.98, 1.96, 0. On the Zaber, stop here.
- [ ] **Vibration (BYU):** read once (kind `before`). Run the vibration motor for 30 s at its dosing voltage (`vib 30`
      at the Pico prompt), wait 5 s after it stops, read once (`after`). 5 times (check `vibration`, trial 1-5). Listen and feel for the
      seat chattering while it runs, and note it (the model says it will). This is the worst case: a dose is 0.15 s.
- [ ] **Dosing run (BYU):** wedge the 100 g weight in the hopper with a PTFE block so it can't rattle. At the Pico
      prompt: `t1p byu-dose C 40 104 dose`. That is T1 at point C (master reads before and after, 20 stop-and-read
      strokes), with the vibrator's 0.15 s dose at the left park before each stroke and braked during the move out,
      as in FT-1 (`config.py` DOSE_S). Row in `runs.csv` (run `byu-dose`, test `T1b`); copy `t1_byu-dose.csv` into
      `data/t1_blade.csv`.
- [ ] **Tip (BYU):** retract the tip and swing the indicator clear. Hook the force gauge on the wire loop and pull
      straight down, slowly, until the back ball lifts off its pins (watch the gap against a light). Note the force
      and let the arm back down gently. 3 times (check `tip`, `load_n`). The tip force also gives the magnets'
      real pull (model: 0.8 N at 30 N of pull, 3.3 N at 46 N, 8.7 N at 80 N, 13.1 N at 108 N; `../out/seat_statics.md`).
- [ ] **Release (BYU):** indicator still clear. Pull along +x at the loop, slowly, until the arm lets go; note the
      peak (check `release+x`). Let it drop back by itself, don't push it. 5 times, then 5 along -x (`release-x`).
- [ ] **Re-seat (BYU):** after each of the first 5 releases, swing the indicator back and read the target at C once
      (check `reseat`, kind `release`). Then lift the arm off by hand and set it back 5 times, as for a hopper swap,
      reading after each (kind `hand`).
- [ ] Run `analyze.py`.

**Pass (BYU):**
- [ ] every release along ±x between 2 and 20 N (2 N is 5 times the powder's 0.4 N of drag; 20 N is the crash
      limit; model 2.5-4.2 N);
- [ ] tipping forward takes at least 2 N pulled down at the blade;
- [ ] each 30 s of vibration moves the blade by at most 5 µm (T1's stroke mark);
- [ ] the dosing run passes T1's marks at C: sigma ≤ 1.5 µm, every stroke within ±5 µm of the mean, the last five
      within 2 µm of the first five (`analyze.py` reports it under T1b and gates the decision on it);
- [ ] every re-seat within ±5 µm of the re-seats' mean.
- Recorded, not a mark: the stiffness at the blade on each stage, flagged over 25 µm/N. Above that, FT-1's
  predicted scatter passes the top of the budget (`analyze.py` reports it).

**Time:** about 1 h for the early seat check; 1 h on the BYU stage with the dosing run; 15 min on the Zaber
(estimate).
**If it fails:** thinner 304 shims under the magnets close the gap and raise the pull. That raises the tipping
margin a lot and the release along x only a little (model). Change them and rerun T1b (15 min). A release under 2 N
needs a larger seat: a 14 mm radius gives 3.4-5.3 N, or 5.3-8.9 N with the magnets at full pull (model). That is a
new foot (MK-46) and mount block, about 2-3 h of shop time. A re-seat out of the mark: clean the balls and pins, check
the pins are pressed home, rerun.

**A dosing run out of T1's marks** can't be fixed by pull or seat size (model: even 300 N holds only 5.6-11 N at the
motor). Try the vibrator at a lower voltage and rerun, if the hopper still doses (its force falls with the speed
squared). Otherwise give up the breakaway: new arms (MK-46 and MK-47) with flat feet bolted to the carriage, about
3.5 h in the shop (estimate; bolting the present feet down would crush the balls into the pins). A hard hit then
peaks at 39-71 N at 40 mm/s on the T3 and Ø40 arms ([`../out/requirements.md`](../out/requirements.md) §3, model,
upper bounds), past the 20 N limit, and the motor pushes on until the CL42T's position-error alarm trips, so that
limit must be set tight and tested. A bolted arm is a redesign: keep the Zaber.

## T2: endurance in powder (BYU stage only)

**Purpose:** 3,000 strokes in powder (about six 15 mm T3 builds at 30 µm a layer, model): no alarms, no lost
position, no growing drag, and the same blade height afterwards.

**Equipment:** the BYU module on its T1 base plate inside a covered, grounded metal box, the motor outside through a
plate cut like FT-1's left wall (so the seal housing sees powder too); a flat tray under the stroke at the blade line
with catch pans at both ends; about 100 g of AlSi10Mg (or the surrogate); the hopper; the Pico and CL42T with an
ACS724 current sensor in the 48 V feed; the inductive home switch; S17's grounding cables, S18's non-sparking scoop.

**Powder safety (NFPA 484 practice; the lab's own rules come first):**
- [ ] EHS has cleared AlSi10Mg work in CB 154. If not, use the surrogate.
- [ ] PPE per the lab's rules: FR lab coat (S15), nitrile gloves (S16), safety glasses, and the fit-tested respirator
      for open powder (S13, the lab's masks).
- [ ] Bond the box, base plate, module, hopper and tray to the room's ground with S17's cables. An ohmmeter reads under
      10 Ω from each to ground (estimate for a sound metal bond).
- [ ] No ignition sources: no flames, grinding or hot work in the room; the motor, driver and supply outside the box;
      inductive switches only. **The hopper's QFF-130 vibration motor is a 130-size DC motor, so most likely brushed
      (check): its brushes spark.** With AlSi10Mg in air, don't run it in the box: start T2 with
      `t2 byu-t2 3000 1 50 nodose` (the vibrator stays off, and it pauses every 50 strokes), and at each pause scoop
      the pans' powder back onto the tray's left end, about 30 g (the T3 dose, 0.6 g a stroke, times 50). With the
      surrogate it may run.
- [ ] Only the 100 g out of the container; the lid on the box while it runs; someone in the room the whole time.
- [ ] The room's Class D (Amerex B570) and S19's Met-L-X pail within reach. Never water or CO₂ on a metal fire.
- [ ] Clean up with the lab's NFPA 484 vacuum only (no shop vacuum, compressed air or brushing into the air). Spent
      powder goes into a sealed steel can.

**Setup:** tray level, the cord 0.1 mm above it (feeler gauge); `zero` with the 48 V off (the current sensor's zero);
`home`; check `pins`; hopper filled; box shut.

**Steps:**
- [ ] At the Pico prompt: with AlSi10Mg in air, `t2 byu-t2 3000 1 50 nodose` (the vibrator off, a pause every 50
      strokes, above); with the surrogate, `t2 byu-t2 3000 1 150`. Each stroke: the vibrator (unless `nodose`) pulses
      0.15 s at the left park (`config.py` DOSE_S, T3), the spread to the right park at 40 mm/s starts 0.05 s after
      it, the return at 104 mm/s. The supply current
      is averaged over each move. Every 100 strokes it creeps onto the home switch and logs the edge in the first
      homing's frame. It pauses every 50 or 150 strokes, as started.
- [ ] At each pause, return the tray's and pans' powder with the scoop (to the hopper, or with `nodose` to the tray's
      left end), shut the box, press the button. At the T3 dose (0.60 g a stroke, `config.py`) 100 g lasts about 165
      strokes, hence the pause every 150 (type `p` and Enter for an extra one).
- [ ] It stops on any CL42T alarm, over-travel or home edge out of tolerance: write down what you saw and heard,
      photograph it, fix it, press the button (it re-homes and goes on).
- [ ] To stop for the day: at any pause (or type `p` for one), type `q` and Enter. It logs the stop and prints the
      command that resumes the run, `t2 byu-t2 3000 <next stroke> <pause>` (with `nodose` if it was off).
- [ ] After stroke 3,000: photos of the rails, wipers, screw cover, seal housing and box, before any cleaning. Wipe
      the module's outside only (no new grease) and run T1 `byu-40-postT2` with the same target and master.
- [ ] Then lift the arm off its seat and photograph the balls and pins under a 10x loupe: dents, fretting marks,
      powder in the grooves (the seat chatters at every dose when the vibrator runs, model:
      [`../out/seat_statics.md`](../out/seat_statics.md)).
- [ ] Then clean the module and box (NFPA 484 vacuum, wipe) for T3.

**Data:** `t2_<run>.csv` on the Pico into `data/t2_endurance.csv` (stroke, event, time, home edge, rest, spread and
return currents, alarm).

**Pass:**
- [ ] no CL42T alarm;
- [ ] every home edge within ±0.1 mm of the first homing (a coupling or nut slip the motor's encoder can't see). The
      switch alone repeats to about 0.05 mm (estimate), and the module warms 13-17 K over T2, so a tighter mark would
      fail a healthy stage;
- [ ] spread-stroke current: the last 100 strokes' median ≤ 1.2 × the first 100's. It is read on the 48 V feed, where
      the seal's friction and the driver dominate (the spread itself takes about 0.08 W), so it catches only gross
      binding; the home edge and T1 after T2 are the finer checks;
- [ ] T1 after T2 passes, and each point's height (master-referenced) moved ≤ 5 µm.

**Time:** about 5.3 s a stroke (model, from the speeds and 1,000 mm/s²), so 3,000 strokes take about 4.5 h, plus
about 1.5 h of pauses. The bench returns at ftctl's 104 mm/s, harder on the stage than the 40 mm/s a BYU build would
use (requirements R6, for the crash limit), and quicker. **If it fails:** an alarm: read the CL42T's LED code. An edge out of tolerance: check the
couplings' set screws and the nut. Rising current: powder in the blocks or nut; inspect the wipers and covers. One fix
and a 1,000-stroke rerun if it fits before Jan 19; otherwise keep the Zaber.

### If EHS hasn't cleared powder by Thu Jan 14

- Run all 3,000 strokes on a non-combustible surrogate: T05's glass beads (McMaster 3398K15, 170-325 mesh, about
  45-90 µm: coarser than AlSi10Mg's 20-63 µm, and no finer one was read; spherical, about 2.5 g/cm³ against
  AlSi10Mg's 2.67, estimate), or alumina of the powder's cut (angular and harder: the harsher case for wear). Wear
  the respirator: it is a fine dust.
- After the approvals, repeat a short run with AlSi10Mg in FT-1 under argon: 300 strokes, a home check every 100,
  current logged, then T1 at one point.
- Say "surrogate" on the decision sheet. The short AlSi10Mg run counts only if it is clean by Fri Jan 22, the last
  day to open a return. Without it, Sterling decides on the surrogate's result by then; a decision not made by
  Jan 22 keeps the Zaber (the base branch's rubber-duck, section 7).

## T3: the box with the stage inside

**Purpose:** does the BYU module (its dead volume, crevices, grease and the seal housing in the left wall) slow the
purge or let O2 and water in?

**Equipment:** FT-1's box (E1) on its deck, door shut; argon through the gas panel; G9's diffuser and the vent; the
trace O2 analyzer (G5); a humidity sensor on the exhaust line (an SHT45 breakout, or a borrowed trace hygrometer that
reads frost point); the box's pressure gauge; the flowmeter; a blank flange for the left-wall hole; the Pico for the
shaft.

**Setup, the same in every run:**
- The box's contents as FT-0 has them, apart from the module; bed heaters off; box at room temperature.
- The same analyzer plumbing, valve and sample flow (write the flow down). Log every 10 s: O2, RH and temperature (or
  frost point), box pressure, flow. The Pi I/O node logs G5 if it is wired; otherwise film its display.
- The trace cell opens only below 1.5 % O2 (`config.py` trace_open_below_pct). The exhaust's percent-range
  transmitter waits in budget-35k, so read a borrowed 0-25 % O2 meter on the exhaust, or open the cell by 2.0 min (the
  CFD has 1.5 % at about 1.5 min and 1000 ppm at 3.1 min, model). The cell reads low until the box's gas reaches it
  (t90 about 30 s), so opened at 2.75 min or later it can miss run A's 1000 ppm crossing altogether, and the run is
  lost. `analyze.py` takes the time after which O2 stays below each mark.

**Runs:** **A**, the baseline: no module, the left-wall hole blanked (FT-0's own purge on Wed Jan 13 counts if logged
the same way). **B**, the BYU module, its seal housing in the left wall, the motor outside. **C** (optional), the
clean Zaber in its drawn place, the hole blanked. If time allows, run A twice: the +1 min mark only means something if
two A runs agree to well under a minute.

**Steps (each run):**
- [ ] Door open 10 min, then shut (start from air). Logging on.
- [ ] Purge: argon on at 20 L/min through G9, vent open (t = 0), until O2 < 100 ppm or 45 min.
- [ ] Idle: 5 L/min for 15 min (the floor).
- [ ] Hold: close the vent, bring the box to about +10 mbar, argon off, 30 min. Run B: the shaft runs a stroke every
      30 s (`every 60 30`).
- [ ] **The analyzer's draw:** +10 mbar is only about 0.3 L of extra gas in 23.6 L, so a 0.5 L/min sample flowing
      out empties it in about half a minute (model; the flow is an estimate). Return the analyzer's outlet to the box,
      or close its valve in the hold and read it at 0, 10, 20 and 30 min (90 s each, topping up to +10 mbar after
      each). Do the same in every run.
- [ ] Vent, open, note anything odd. One row per reading in `t3_purge.csv` (phase `purge`, `idle` or `hold`).

**Pass (B against A; C the same, for information):**
- [ ] time to 1000 ppm ≤ A's + 1 min and ≤ 1.3 × A's;
- [ ] idle floor (the last 5 min at 5 L/min) ≤ A's + 50 ppm, and under 500 ppm;
- [ ] O2 rise in the hold ≤ 1.5 × A's (A's taken as at least 1 ppm/min, so noise can't fail it);
- [ ] water at the end of the purge no higher than A's within the sensor's resolution, compared at the same minute
      (the shorter purge's end): 0.25 %RH for the SHT45, 2 °C of frost point for a hygrometer (estimates).

**Seal check on the bench (before the module goes in):**
- [ ] The seal housing (shaft, bearings, both lip seals, PFPE grease) bolted over its face O-ring to a small sealed pot
      (1-2 L, with a valve, and a gauge reading 0.1 mbar). Write down the pot's volume.
- [ ] Three runs, each: +20 mbar, valve shut, 5 min to settle, then the pressure every 30 s for 10 min: `blank` (a
      blank flange in place of the housing), `still` (housing, shaft still), `turning` (the shaft at the bench's
      104 mm/s return: about 620 rpm on a 10 mm lead, 1,560 rpm on a 4 mm lead; a build's 40 mm/s is 240 rpm). Turn
      it with a cordless drill on the shaft's outer end and read the speed with a phone tachometer app or a strobe.
      Rows in `t3_seal.csv`, with `shaft_rpm` on every row (0 for `blank` and `still`): a turning run with no rpm
      reads as not run.
- [ ] Hands off the pot: 1 K moves its pressure about 3 mbar (model).
- Proposed pass: the turning seal leaks ≤ 0.02 mbar·L/s more than the blank (estimate: 15 % of the 0.13 mbar·L/s that
  would empty the box's +10 mbar in a 30 min hold).

**Time:** about 1.5 h a run, so half a day for A and B (A on Jan 13 with FT-0 if logged the same way); 1 h for the
seal check. **If it fails:** a slower purge means dead volume (the covers, blind holes, the screw cover): check that
the sweep runs at 1.5 L/min and the screws are vented. A higher floor or hold rise means a leak: soap the flange and shaft from outside with the box at +10 mbar.
More water means a wet part: only metal, PTFE, PEEK and FKM go inside. One fix and a rerun of B by Tue Jan 19.

## Decision sheet

Fill it from `report/report.md` (its last section builds the same table) on Tue Jan 19.

| Test | BYU stage | Zaber X-LSM150A |
|---|---|---|
| T0 indicator floor | | (same indicator) |
| T1, clean (40/104 and 26/26 for BYU; 26/26 for the Zaber) | | |
| T1b, release, tip, vibration, re-seat (stiffness recorded) | | stiffness only |
| T1b dosing run on the stage (Jan 13): T1's marks at C with a dose before each stroke | | - |
| T2, 3,000 strokes (AlSi10Mg or surrogate: say which) | | not run |
| T1 after T2: every point within T1's marks, heights moved ≤ 5 µm | | - |
| T1b's bench seat (Jan 8): 20 doses within T1's marks before and after 3,000 more, moved ≤ 5 µm | | - |
| T3, B (and C) against A | | (optional) |
| Seal check (proposed mark) | | - |

- **Rule:** return the Zaber only if the BYU stage passes T1, T1b, T2 (with T1 after it) and T3 by **Tue Jan 19**.
  Sterling opens the eBay return by **Wed Jan 20**, and any return on the stage by **Fri Jan 22** at the latest. The
  window closes about Jan 29, 30 days from delivery: read the exact date off the order. Otherwise keep the Zaber.
- **If the Zaber fails its own T1:** open the return whatever the BYU result. If it repeats worse than Zaber's own
  3 µm at point C, that is a not-as-described return, opened the same day (the base branch's rubber-duck, section 7);
  otherwise it works as described and goes back as a remorse return, which the buyer pays for. FT-1 then needs the BYU stage, or the X-LSM150B-E03 on a requisition (first coupons slip to
  February, PR 484).
  - On route B (the default) the Zaber's T1 runs first, the day its X-USBDC lands (Dec 30, or about Jan 8-13 if
    Zaber's holidays hold it; Wed Jan 13 at the latest), before any BYU parts are bought.
  - A fail there turns route B into route C: order the BYU parts that day, with the refund making room under the
    cap ([`../out/cost.md`](../out/cost.md)), and run these dates with the BYU stage as FT-1's only recoater. They
    assume the parts are ordered Dec 21, so a later fail moves them by about as many days.
- **If T2 ran on the surrogate:** the short AlSi10Mg run in FT-1 counts only if it is clean by Fri Jan 22. Without
  it, Sterling decides on the surrogate's result by then; a decision not made by Jan 22 keeps the Zaber.
- **If the early seat check fails on Fri Jan 8:** stop the BYU route that day and keep the Zaber; the rest of the
  shop hours go back to the plan.
- **If any BYU test is late or unclear:** keep the Zaber. It is the hedge.

## Data and programs

| File | What it is |
|---|---|
| [`data/runs.csv`](data/runs.csv) | one row per run: test, stage, date, speeds, indicator and resolution, moving mass, `baseline` (the run a repeat compares against), room temperature |
| [`data/t0_floor.csv`](data/t0_floor.csv), [`data/t1_blade.csv`](data/t1_blade.csv) | one row per reading: `test, stage, run, point, kind, stroke, reading_um, stop_mm, time, operator, notes`. Points L, C, R, E1, E2 (T0: `floor`); kind `target` or `master` (masters: stroke 0 before, 20 after) |
| [`data/t1b_arm.csv`](data/t1b_arm.csv) | one row per reading: `test, stage, run, check, trial, kind, load_n, reading_um, time, operator, notes`. Checks `stiffness`, `vibration` (kind `before` or `after`), `tip`, `release+x`, `release-x`, `reseat` (kind `release` or `hand`) |
| [`data/t2_endurance.csv`](data/t2_endurance.csv) | one row per stroke or event (`stroke`, `home`, `pause`, `alarm`, `end`): time, home edge (mm), rest, spread and return currents (A) |
| [`data/t3_purge.csv`](data/t3_purge.csv) | one row per 10 s: run (A, B, C), phase, `t_s` from argon on, O2 (ppm), RH (%) and gas temperature, or frost point (°C), box pressure (mbar gauge), flow, shaft on or off |
| [`data/t3_seal.csv`](data/t3_seal.csv) | one row per 30 s: run (`blank`, `still`, `turning`), shaft rpm, `t_s`, pot pressure (mbar gauge), pot volume (L) |
| [`analyze.py`](analyze.py) | `python analyze.py` writes `report/report.md` and charts: each mark PASS or FAIL, and the decision table. numpy and matplotlib only. It removes only each point's mean (and the master, for heights) |
| [`bench_stroke.py`](bench_stroke.py) | MicroPython for the Pico 2 (or RP2040): step and direction into the CL42T with trapezoidal moves, homing on the inductive switch, T1's stop-and-read, T2's loop, T3's `every`. Pins, lead, steps/rev and speeds at the top; `help` lists the commands |
| [`zaber_bench.py`](zaber_bench.py) | T1 on the Zaber from a PC (`pip install zaber-motion`), 26 mm/s at most, on any firmware (below 7.25 through the speed settings, put back at the end); logs the stage's position after each stop; `--sim` runs it without the stage |
| [`example/`](example/) | **synthetic** data from `make_example.py` and the report it gives ([`example/report.md`](example/report.md)). Its run B misses the 1000 ppm mark on purpose, to show a FAIL |

The BYU stage's motor turns the screw through a 1:1 GT2 belt outside the wall, so the screw's lead and the CL42T's
steps/rev set the scale: 1600 / 10 mm = 160 steps/mm on the SFU1610 (`LEAD_MM = 10`), 400 on the SFU1204 fallback
(`LEAD_MM = 4`). `bench_stroke.py`'s defaults are the piston and hopper board's pins (`control/custom-pcbs/README.md`) with
`BOARD = False` for a bare Pico. Its smoke test, with the step generator and switches simulated in desktop Python, ran
homing, strokes and 250 T2 strokes with a 0.15 mm slip injected: the next home check caught it against the ±0.1 mm
mark, and a `q` at its prompt printed the resume command. It has not run on hardware.

### Before the first run (software, wiring, first move)

- [ ] **PC:** Python 3 with `pip install zaber-motion numpy matplotlib` (`zaber_bench.py` and `analyze.py`), and
      Thonny for the Pico. The X-USBDC shows up as its own serial port (Device Manager on Windows, `/dev/ttyUSB*` on
      Linux): use that port, not the examples' COM5. The base branch's `shop/zaber_accept.py` is on branch
      `claude/desktop-lpbf-fast-track`, not this one.
- [ ] **Pico:** flash MicroPython's UF2 for the Pico 2 (hold BOOTSEL, plug in, drop the file). In Thonny, open
      `bench_stroke.py`, set the CONFIG block, save it to the Pico as `main.py` (or press F5 to run it), and type
      `op XY` (your initials) after each start.
- [ ] **Bench wiring for a bare Pico** (`BOARD = False`; the header of `bench_stroke.py`): a 74AHCT125 buffer for PUL
      and DIR, PC817-class opto modules for the 24 V switches and ALM, a 24 V supply for the switches, a push button,
      and for `vib` a logic-level MOSFET with a flyback diode on GP16 (a bare Pico can't brake the vibrator). Only
      the current sensor is in `../bom.csv`; the rest comes from the lab's stock (estimate). The piston and hopper
      board has all of it once its recoater channel is built.
- [ ] **First move, before the first `home`:** set the CL42T's steps/rev to `STEPS_PER_REV` and its S3 switch to
      5 V. With `pins`, put the flag in front of each switch and set `HOME_ACTIVE` and `OT_ACTIVE` to the levels you
      read; power up with the encoder unplugged to read `ALM_ACTIVE`. Then `jog 5`: the carriage must move away from
      the home switch, toward the right park; if it doesn't, flip `DIR_PLUS`. `home` doesn't watch the over-travel
      switch, so a reversed direction would drive into the far end. Measure the travel from the home edge to the
      over-travel side and set `TRAVEL_MM`.
- [ ] **To redo a point** (T1's drift rule): `t1p <new run> C 40 104` (or the point and speeds needed), with its own
      row in `runs.csv`. Never reuse a run name: the files append.

## Open points (risks in this plan)

- **The indicator sets how sharp T1 is.** With 1 µm counts (the iGaging's are 1.27 µm), the ±3 µm goal is about two
  counts and the 2 µm drift mark under two. A 0.5 µm or 0.1 µm indicator makes T1 decisive.
- **T3's analyzer:** no percent-range O2 on the exhaust (deferred), and its sample draw empties a +10 mbar hold in
  under a minute (model). Settle both before Jan 13 so FT-0's purge can stand in for run A.
- **The SHT45 can't see the water that matters.** 1 %RH at room temperature is about 300-370 ppmv (model), while
  `config.py` warns at a frost point of -62 °C (about 10 ppm). It only catches a wet part. A borrowed trace hygrometer
  would answer the real question.
- **The seal-check mark is proposed here,** and so is T3's 1 ppm/min slope floor. Confirm both.
- **The decision may rest on the surrogate,** if EHS is late.
- **The vibration motor** is most likely brushed: no AlSi10Mg dosing with it in air.
