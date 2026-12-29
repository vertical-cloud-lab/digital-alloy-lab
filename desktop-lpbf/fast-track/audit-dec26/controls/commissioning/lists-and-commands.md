# Commissioning and bench scan lists, and the commands the procedures name (audit 7 of 8, issue 666)

Report only. Nothing in the work trees or the repository's existing files was changed. Written 2026-12-28.

**Branches read:** PR 556 at 6b4855a (driver, firmware, `fieldcal`), PR 508 at c7437d4 (commissioning), PR 510 at
bda5bdc, PR 505 at 59cf1d8 (procedures), PR 653 at 43c39a4 (board spec, round 6), PR 649 (bring-up list, two lines
only). Paths below are under `desktop-lpbf/fast-track/` on the branch named.

**How each finding is known:** *run* (the scripts here), *measured on the files* (read or counted), *calculated*,
*suspected* (not confirmed).

## Findings

| ID | Rating | Place | What goes wrong | How known | Smallest fix |
|---|---|---|---|---|---|
| K-01 | **must-fix** | PR 556 `control/ftctl/fieldcal.py:28-55` (`grid_points`, `grid_layer`); `control/xy2-100/calibration.md:50-58`; `control/ftctl/hw/xy2.py:1360-1373` (`load_layer`) | The calibration grid that `calibration.md` tells a person to burn (`card.load_layer(fieldcal.grid_layer(grid))`, 40 W, 500 mm/s, on the anodized target plate) has one cross centered on the lens axis (0, −30), 12 of its 113 crosses reaching inside the 15 mm back-reflection keep-out, and its L mark 2.1 mm from the axis. The driver and the firmware's C check both accept the list on bed `s2cal`, whose box contains the axis. `load_layer` checks the list rules only; the keep-out check is called only from the supervisor's layer check (`control/ftctl/supervisor.py:794`), which this path does not pass through. The 10 mm grid has 4 such crosses (one on the axis), the half-pitch check grid 9 (nearest center 7.9 mm, nearest vector 7.3 mm). By the repo's own model a polished plate on the axis returns 276 W of 400 W into the fiber (69 %, quoted in PR 505 `procedures/06d-alignment.md:72-75`), so up to about 28 W at 40 W once the anodize is through; whether this laser has back-reflection protection is not known | run (`lists.py`, `commands.py`: `grid` in `commands-results.json`); the 28 W is calculated | In `fieldcal.grid_points`, drop the nodes within `r_min_mm + arm_mm` of the lens axis and put the L at a far corner (the audit's what-if grid, 101 crosses, is accepted); better, have `Xy2Scan.load_layer` run `backref.check_layer` so no caller can skip it. PR 505 already works round it (`procedures/06d-alignment.md:156,269-270`: A11 uses PR 508's 73 crosses until this grid is filtered), so the risk is a person following `calibration.md` as written; the code and `calibration.md` still offer the grid. How much 40 W returns from an anodized plate is not known |
| K-02 | **must-fix** (the machine cannot run as the code stands; known in part) | PR 556 `control/ftctl/__main__.py:97,189-246`; PR 510 `__main__.py:143,255,334-404`; PR 508 `__main__.py:97`; `hw/sim.py:569` (556), `:796` (510), `:552` (508) | On all three branches the only place a `Machine` is put together is `make_sim_machine`. `python -m ftctl` has `simulate`, `envelope`, `info`, `study-dwell`, `plot`, `interlock`, `lasers` (and `resume` on PR 510): every one acts on the simulation or on files. Outside the tests nothing instantiates `Xy2Scan`, `Rtc4Scan`, `IpgYlr` or `RemoteIoNode` for a run (PR 510's `control/program_limits.py:63` gives `Rtc4Scan` a dummy DLL only to read limits), and no subcommand starts a build, runs a commissioning routine, jogs a stage, switches the guide laser or vents. So none of the 13 procedure steps that call for `ftctl` on the machine can be carried out as written, and three more say themselves that the command is missing (table in §C). PR 505 says so for some (`procedures/README.md:150`, `06a-operating-sop.md:137`), and PR 556's `control/README.md` §11 lists "an operator UI"; what is missing is wider than a screen | run (`commands.py`: `--help` on each branch, and a search for every `Machine(` and backend constructor) | A `make_machine()` for the real backends and one subcommand each for: a build, a named commissioning routine, a jog, the guide laser, a stop. Until then `chain_proof_test` (`06a-operating-sop.md:89`, daily) can be reached only from a Python prompt with a hand-built machine object |
| K-03 | should-fix | PR 508 `control/ftctl/commission.py:540-549` (`dump_circle_layer`), `:679` (`power_ladder`) | Every list for S2's first emission (A7) and the calorimetric check and power ladder (A8, checks 4 and 5) is refused whole: `polylines` joins the circle's loops into one run, so the gate is asked on for 1.07 to 1.30 s (the 1 s default) or 5.32 to 6.47 s (the ladder's 5 s lists) against 67.77 ms. 14 of 14 lists, on every bed, with either limits block, either timing, sky-writing on or off. `load_layer` raises before anything is sent, so nothing is damaged; the step cannot run. PR 508's test runs on the simulated scan card, which takes any list. PR 505 flags both as gaps (`06d-alignment.md:152-153,264-265`); the code is unchanged | run | Start each loop one segment (10°) further round than the last ended, so each loop is its own run: accepted by both checks at 40 and 300 W, 159 gates of 33.5 to 40.7 ms, 6,053 records (§B) |
| K-04 | should-fix | PR 556 and PR 508 `control/ftctl/scanprog.py:179,183,188` (`layer_time`); PR 508 `commission.py:607-611` (`_duty`), `:685-687`; PR 556 `hw/xy2.py:1387` | The ladder divides the measured heat by the list's duty, and takes the laser-on time from `layer_time`, which adds the polygon delays to the list time but not to the laser-on time (`seq`). The controller keeps the gate on through them. For the circle (36 vectors a loop) the gate is really on 1.055 to 1.057 times longer than planned with `scanprog`'s default timing (50 µs polygon delay) and 1.27 to 1.28 times with the committed programs' (250 µs). The ladder would report that much more power than the laser gives: a 400 W laser read as 422 to 514 W, or a laser giving 341 W (default timing) or 280 W (committed timing) passing the 360 W mark, and the build then runs that much under its recipe. The same after K-03's fix. The simulation does not show it: its energy comes from the same `layer_time` | run (`gate_on_s` against `gate_on_planned_s` in `lists-results.json`); the consequences calculated | In `power_ladder`, take the on-time from the driver (`scan.last_run["t_laser_on"]`) or from the controller's REPORT (`gate_cells`), or add the polygon delay to `seq` in `layer_time`. Setting the polygon delay to 0 for the dump lists removes most of it and K-09 too |
| K-05 | should-fix | PR 556 `hw/xy2.py:547` (300 W ceiling, one for all beds), `:714-715`; PR 508 `commission.py:204,209`; PR 510 `commission.py:224` | The ladder's 80, 90 and 100 % steps (320, 360, 400 W) and PR 510's monthly 350 W setting are refused (rule POWER, at record 6, never clamped). Check 4's pass mark, 100 % ≥ 360 W, belongs to the laser's 30-day check (PR 556 `control/xy2-100/README.md:633`), and it cannot be measured under the default limits block. Stopping at 75 % (300 W, accepted) leaves the table's top quarter and that mark unmeasured | run | Decide it before S2: either a second limits block with `power_max` for 400 W, written with the SERVICE jumper for the dump steps only and written back after, both hashes in the alignment log (PR 505 `procedures/06d-alignment.md:170` logs the hash already; writing a block needs the SERVICE jumper JP1, PR 556 `control/xy2-100/PROTOCOL.md:137`); or a ceiling per bed, with only `s2cal` at 400 W |
| K-06 | later | PR 508 `commissioning/README.md:31,39,656` | The README names `power_recheck` and `first_heat_stages(sup)` as `ftctl` functions. Neither is defined anywhere on PR 508, PR 510 or PR 556 | measured on the files (`commands.py`) | Write them or take the names out |
| K-07 | later | PR 505 `procedures/06d-alignment.md:152,155,157-159`; PR 508 `commissioning/README.md:301-302`; PR 556 `control/xy2-100/README.md:633-635` | Steps with no list maker on any branch: A7's one loop a gate; A10 (back-reflection test); A12 (telecentricity crosses); A13 (delay test pattern); A14 (drift "+" and "×", which also need a field exception); check 6's gate at 1, 10 and 50 kHz and its analog step "with the gate held on". `build_records` cannot make 10 or 50 kHz (the shortest gate-off in any list here is 230 µs: a jump delay and a mark delay lie between runs), and a held gate ends at 67.77 ms. PR 505 rule 12 (`06d-alignment.md:87-90`) rules out a function generator, while PR 556's README still gives "the head parked" and "a function generator" for the laser's 30-day check | measured on the files | Name, for each, who writes the list; for check 6, either hand-written records or the LSO's word on a function generator |
| K-08 | later | PR 556 `hw/xy2.py:175` (`BED_GATE_NEED`); PR 649 `control/scan-controller/bring-up/bringup.py:402-405`, `CHECKLIST.md:62` | Fitting JP2 does not lengthen what S2 or the Ø40 may do: with the JP2 block `s2cal` and `d40` stay at 67.77 ms, only `t3` goes to 291.24 ms. So JP2 is no way round K-03. Suspected: bring-up step 8 holds the gate request 0.5 s, shorter than the JP2-fitted limit's long corner (574 ms), so on a slow board that time would not be found | run for the first; suspected for the second (two lines read, not run) | Say in PR 505 rule 13 that JP2 changes only the T3 bed; hold step 8's request 0.7 s when JP2 is fitted |
| K-09 | later | PR 508 `commission.py:540-549` with the committed timing | "The beam never parks" is not quite so: with a 250 µs polygon delay the beam stands 0.25 ms at each of the circle's 36 corners with the gate on, 22 % of the gate-on time on 36 points of the dump | calculated from the run | Polygon delay 0 for the dump lists (a 10° corner needs none) |
| K-10 | later | PR 556 `control/ftctl/scanprog.py:83-123`; `control/xy2-100/README.md:624` | The only "guide-beam square" is `scanprog.synthetic` (250 W in its recipe). With its own default timing all 20 layers pass; with the committed programs' timing 4 of 20 are refused (RUN_SLOW, first at record 8 of 397; all 20 pass with sky-writing on) | run | Note which timing the bench session uses |
| K-11 | later | PR 556 `control/ftctl/commission.py:45-48`; PR 508 `commission.py:48-51,636-638,655` | The commissioning routines call `scan.load_layer()` and `scan.start()` themselves, not PR 556's `scanctl.load_list` / `start_list` / `after_list`, so a line or a ladder step gets no end-of-list report check and no PERMIT RESET prompt. A refused start raises, so it is not silent, but the last list of a routine could be cut and still be logged with its planned energy | measured on the files; no caller exists to run it | Route them through `scanctl` when K-02's entry point is written |

## A. Every list, through `build_records` and both checks

**The join.** `lists.py` imports PR 556's `ftctl` (driver, rules, config, `scanprog`, `backref`, `field`,
`fieldcal`). PR 508's and PR 510's `commission.py` are each loaded from their own work tree as an extra module of
that package, so their relative imports resolve to PR 556's files (`backref.py`, `field.py` and `scanprog.py` are
identical on PR 508 and PR 556; `config.py` differs in the gas block only). Each PR 508 and PR 510 list was also made
in a separate process that imports that branch's whole `ftctl`; the vectors, powers and speeds are equal for all 7
(`native_equal`). Each list is built with `Xy2Scan.build_records` (park point of the bed, no link) and checked with
`xy2.check_list` and with the firmware's `xy2_check_list` through `librig.so`. **Python and C agree on the rule and
the record for every one of the 512 cases.** "Checks failed" counts every check the walk fails, not only the first
(the driver's own walk with its raise turned into a note).

**Generators found.** PR 508 `commission.py`: `ladder_layer` / `focus_ladder`, `burned_grid_layer`,
`dump_circle_layer` / `power_ladder`, `pad_layer`. PR 508 `commissioning/marks.py` makes numbers, no lists. PR 556:
`commission.ladder_layer` (the same vectors as PR 508's), `fieldcal.grid_points` / `grid_layer`,
`scanprog.synthetic`. `control/xy2-100/` holds no list maker (its `firmware/test/` and `host-beat/` are test rigs
and the beat Pico). Also found, outside the list given: PR 510 `commission.dump_layer` / `laser_power_check`.

Default limits block, each list on its own bed, sky-writing off (the driver's default). Longest gate and the rest are
given as: `scanprog` default timing / the committed programs' timing. **The JP2 block (323.6 ms board) gives the same
row for every list**, because `s2cal` and `d40` keep 67.77 ms (K-08).

| List | Lists | Bed | Accepted | First rule broken | Checks failed | Longest single gate on | Peak power (code of 49,151) | Records of 16,384 |
|---|---|---|---|---|---|---|---|---|
| 508 focus ladder, 5 lines (556's is identical) | 5 | `s2cal` (and `d40`) | 5 of 5 | none | none | 10.06 / 10.26 ms | 50 W (8,192) | 14 |
| 508 burned grid 9 × 9, 73 crosses and the L | 1 | `s2cal` | yes | none | none | 3.06 / 3.26 ms | 50 W (8,192) | 476 |
| 508 burned grid 8 × 8 (check grid) | 1 | `s2cal` | yes | none | none | 3.06 / 3.26 ms | 50 W (8,192) | 377 |
| 508 dump circle, generator default (1 s), 40 W | 1 | `s2cal` | **no** | GATE_LONG at record 1,159 of 1,165 | GATE_LONG 1 | **1,071 / 1,302 ms** | 40 W (6,554) | 1,165 |
| 508 power ladder, 13 steps, 5 s lists | 13 | `s2cal` | **0 of 13** | GATE_LONG at record 5,731 of 5,737 (10 lists); POWER at record 6 (320, 360, 400 W) | GATE_LONG 13, POWER 3 | **5,323 / 6,468 ms** | 400 W (65,535) | 5,737 |
| 508 single-layer pads | 1 | `d40` | yes | none | none | 25.24 / 26.04 ms | 255 W (41,779) | 1,239 |
| 510 monthly power raster, 100, 200, 350 W | 3 | `s2cal` | **2 of 3** | POWER at record 6 of 74 (350 W) | POWER 1 | 50.06 / 50.26 ms | 350 W (57,343) | 74 |
| 556 calibration grid, 5 mm, 113 crosses | 1 | `s2cal` | yes (K-01) | none | none | 9.12 / 9.52 ms | 40 W (6,554) | 693 |
| 556 calibration grid, 10 mm, 29 crosses | 1 | `s2cal` | yes (K-01) | none | none | 9.12 / 9.52 ms | 40 W (6,554) | 189 |
| 556 check grid, half a pitch off | 1 | `s2cal` | yes (K-01) | none | none | 9.12 / 9.52 ms | 40 W (6,554) | 597 |
| 556 synthetic square, 20 layers | 20 | `d40` | 20 of 20 / 16 of 20 | RUN_SLOW at record 8 of 397 (committed timing only) | RUN_SLOW 4 | 49.16 / 49.96 ms | 250 W (40,959) | 430 |
| what-if: dump circle, one loop a gate, 40 W and 300 W | 1 | `s2cal` | yes | none | none | 33.48 / 40.68 ms | 300 W (49,151) | 6,053 |
| what-if: the same at 400 W | 1 | `s2cal` | no | POWER at record 6 | POWER 1 | 33.48 / 40.68 ms | 400 W (65,535) | 6,053 |
| what-if: 556 grid less the keep-out crosses | 1 | `s2cal` | yes | none | none | 2.46 / 2.66 ms | 40 W (6,554) | 617 |

On the wrong bed the grids are refused for BOX, as they should be (PR 508's 9 × 9: 4 records on `d40`, 16 on `t3`,
183 on `d25`). With sky-writing on, every list is accepted or refused as above, with the same rules (up to 1.7 times
the records, the longest gate 0.05 to 0.25 ms shorter), except the synthetic square with the committed timing
(20 of 20). On the `t3` bed with the JP2 block (291.24 ms) the circle lists are still refused. All rows, beds,
timings and blocks: `lists-results.csv` and `.json`; this table with every timing and block: `lists-results.md`.

## B. The refused lists: the smallest change, and what it does to the measurement

**What the board does at its limit** (PR 653 `control/scan-controller/design/spec.md:105,111-118`; PR 556
`control/xy2-100/PROTOCOL.md:392-394`). When a single gate-on reaches T_max the window closes, GATE_FINAL falls, and
the dwell fault clears the permit latch. The latch sets again only when a person presses RESET (SW2 or a button on
J9) with every permit holding. The firmware stops the list with fault PERMIT and refuses ARM and EXECUTE until then.
So after a trip the gate does not come back by itself at all. After a gate that ends before T_max, the window closes
when the gate falls and opens on the next rising edge; **the spec gives no least off-time**, and PR 556's
`xy2-100/README.md:531-533` lists it as open, to be measured at bring-up. The firmware's rule counts any gate-off of
one 0.5 µs cell as a new gate.

**Dump circle (K-03).** One loop a gate, each loop started 10° further round (`chopped_circle_layer` in
`lists.py`): accepted at 40 W and 300 W by both checks. Per 5 s list: 159 gates of 33.48 ms (default timing) or
40.68 ms (committed timing), under PR 505's own 50 ms rule; the gate off for 420 or 800 µs between loops.

**Does a chopped beam give the power meter a usable average? Yes.** The gate is on 98.6 % (default timing) or
98.0 % (committed) of the list. The calorimeter's time constant is 20 to 40 s (PR 508's estimate,
`commissioning/README.md:264`) against gaps of 0.42 to 0.8 ms every 34 to 41 ms, so the ripple from the chop is
under 0.01 % of the rise (calculated: gap ÷ time constant). The ladder restarts the list when it finds it ended
(polled every 0.25 s at most, PR 508 `commission.py:660`), which loses up to 0.25 s in each 5.4 to 6.6 s and is
counted by `_duty`. So the duty over a hold is between 94 % and 98.6 % (calculated), the same to within 1.5 % as
PR 508's unchopped list would give. **What spoils it is K-04:** the duty the ladder divides by is too small, so the
power comes out 5.5 % (default timing) or 27 % (committed timing) too high on this driver.

| 5 s circle list | Gate on, as the controller runs it | Laser on, as `layer_time` plans it | Power read too high by |
|---|---|---|---|
| PR 508's, default timing | 5.323 s | 5.037 s | 5.7 % |
| PR 508's, committed timing | 6.468 s | 5.037 s | 28.4 % |
| one loop a gate, default timing | 5.323 s | 5.045 s | 5.5 % |
| one loop a gate, committed timing | 6.468 s | 5.077 s | 27.4 % |

**POWER (K-05).** The smallest change that passes is to stop at 300 W. That spoils check 4 (100 % ≥ 360 W) and
leaves the calibration table's top unmeasured. Raising `power_max` for the dump steps keeps the measurement and
gives up the ceiling for as long as that block is in the board, on every bed.

**Synthetic square (K-10).** Run it with its own timing; nothing is measured with it.

## C. Commands the procedures tell a person to type

**There is one literal command line in the two documents,** and it is not for the machine: PR 508
`commissioning/README.md:857`, `python bom_full.py && python reconcile.py && python orders.py && python report.py`
in `bom-full/`. The four scripts exist on PR 508; not run. PR 505's procedures have no command line and no code
block: they name `ftctl` functions and say "with `ftctl`".

`python -m ftctl` on each branch (run, `commands-results.json`):

| Branch | Subcommands | Acts on |
|---|---|---|
| PR 556, PR 508 (`__main__.py` identical) | `simulate`, `envelope`, `info`, `study-dwell`, `plot`, `interlock`, `lasers` | the simulation (`make_sim_machine`, line 97) or files |
| PR 510 | the same and `resume` (`--out`, `--name`, `--stop`, `--inspected`, `--program`) | `resume` writes a request file for a supervisor that is holding, or takes an ended build up again through `cmd_simulate` (line 255): the simulation |

| Procedure step | Needs | PR 556 | PR 510 | PR 508 |
|---|---|---|---|---|
| PR 505 `06a-operating-sop.md:89`, `06b-service.md:90`; PR 508 README:130: the chain proof test | `chain_proof_test` | function, no command | function, no command | function, no command |
| `06a-operating-sop.md:121`: start the build | a build on the machine | none | none | none |
| `06a-operating-sop.md:200`: vent after a safe stop | a command (the step says there is none) | none | none | none |
| `06a-operating-sop.md:291`: resume after a power cut | `resume` | none | simulation only | none |
| `06d-alignment.md:149` (A4): guide-beam squares and grid | lists to the controller | none | none | none |
| `06d-alignment.md:193` (A7 to A16): run the routine | a routine on the machine | none | none | none |
| `06d-alignment.md:211`: guide laser (the step says use a serial terminal) | a command | none | none | none |
| `06e-emission-light-signs.md:89`: stop the build | a stop | none | none | none |
| `06f-lockout-tagout.md:123`, `07a-hopper-fill.md:124`, `07c-cup-overflow-refill.md:76`, `07d-substrate-disc.md:56,85`, `07e-depowder.md:83`: move the piston or the hopper | a jog | none | none | none |
| `08a-hepa-change.md:145`: bleed the argon line (the step says there is no command) | a valve command | none | none | none |
| PR 508 README:166, 288, 341, 614, 790 | `thermostat_proof_test`, `power_ladder`, `burned_grid_layer`, `heater_cutout_test`, `pad_layer` | missing | missing | function, no command |
| PR 508 README:31, 656 | `power_recheck`, `first_heat_stages` | missing | missing | **missing** (K-06) |

## D. Damage to the laser or the head

- **K-01:** the one list here that marks inside the keep-out, and it is accepted.
- **Above the ceiling:** 320, 360 and 400 W (the ladder) and 350 W (PR 510). All refused, none clamped. The beam
  would be in the dump.
- **Leaving the field:** none on its own bed. The `s2cal` box is a ±31.05 mm square, not the Ø62.1 field: its
  corners reach 43.9 mm. The farthest any list here goes is 30.76 mm (PR 556's check grid), 0.3 mm inside.
- **A parked beam:** no list has a zero-length or slow mark on its own timing. K-09 is the nearest thing. No
  command found in PR 556's `PROTOCOL.md` holds the gate on with the mirrors still (searched, not read end to end),
  so "power into the dump with the head parked" (PR 556 `xy2-100/README.md:633-635`) looks impossible through the
  board.
- **A long gate forced through** (a hand-made limits block): the board cuts it at 75 to 134 ms and latches off.
  Read in the spec, not run.

## Checked and found fine

- Python and C give the same rule and record in all 512 cases; no list is over 16,384 records (largest 6,371, the
  one-loop circle with sky-writing on).
- The focus ladder (both branches), PR 508's two burned grids and its pads are accepted on their beds, with the
  gate on 3 to 26 ms. PR 508's grid keeps 17.2 mm (9 × 9) and 16.7 mm (8 × 8) from the lens axis; the focus ladder
  28.2 mm; the pads 24.5 mm. None fails the field or back-reflection checks.
- PR 510's raster at 100 and 200 W is accepted (gate 50.06 to 50.26 ms a line, a hair over PR 505's 50 ms rule,
  under the firmware's 67.77 ms).
- Refusal happens before anything is sent: `load_layer` raises on the driver's own check.
- The work trees are unchanged after the runs (`git status` clean).

## Not checked

- No list was run on the rig's timed board model or through the firmware's executor: only the LIST_END checks and
  the driver's frame model (`run_records`). So underrun and REPORT's counts for the one-loop circle are not shown.
- How short a gate-off the board's timer needs to start again (hardware; open in PR 556's README).
- `commissioning/marks.py` was not rerun: it needs `scipy`, which the audit's environment lacks.
- The `bom-full` command, and PR 508's own tests.
- The commissioning routines end to end on the driver: there is no caller (K-02), so what an exception leaves
  switched on is not known.
- What 40 W returns from an anodized plate on the axis: the 28 W is the polished-plate ratio.
- K-08's bring-up step: read in two places, not run.
- PR 649's and PR 506's documents beyond the lines cited.

## Files

| File | What it is |
|---|---|
| `lists.py` | makes every list, builds its records, runs both checks; the what-if lists |
| `lists-results.json`, `lists-results.csv` | 512 rows: list × bed × limits block × timing × sky-writing |
| `lists-results.md` | each list on its own bed, both timings and blocks |
| `commands.py` | subcommands and functions on each branch against the procedure lines; the grid against the keep-out |
| `commands-results.json` | its output |

Rerun: `/tmp/venv/bin/python lists.py` (40 s) and `/tmp/venv/bin/python commands.py`, after the harness's `setup.sh`.
