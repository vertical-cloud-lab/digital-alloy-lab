# Re-check of the must-fix and should-fix rows (issue 666, Dec 29)

The first run of this audit stopped at 01:20 UTC on Dec 29 when its seat ran out of credits. This folder holds the
re-check it had planned, done by the retry. The aim was a second look at each must-fix and should-fix row in
`../README.md`, made without the audit's rig or its outputs. No branch head named in the hand-off had moved when it
started (checked 01:23 UTC). Paths below are under `desktop-lpbf/fast-track/`.

## C-38: the lid and the E-stop while the program is not armed

**Second check: confirmed, and the rating stays must-fix.**

The first run found this on its own rig (`../harness/unarmed_stops.py`). This check uses none of the rig: no board
model, no fake USB link, no host beat. `c38_cli.py` builds the machine the way `python -m ftctl simulate` does
(`ftctl/__main__.py` `cmd_simulate`). It uses the repository's own named faults, `lid_open` and `estop` from
`FAULTS` in `ftctl/__main__.py`, and the `synthetic` scan program, so the refusals of C-03 do not end the run early.
A listener on the simulated clock records both stages' positions, the plate temperature and the supervisor's state
every 0.5 s. The one thing it shares with the rig is `ftctl`'s own plant model, `hw/sim.py`.

On PR 556 (6b4855a), with no fault, the purge ends at 213.5 s, the heat-up at 1,030.0 s and the home at 1,040.9 s,
when the laser is armed.

| Cause, at | Version | State at the cause | Stages in the next 120 s | Plate | The program's first reaction |
|---|---|---|---|---|---|
| Lid opened, 600 s | PR 556 | heat-up, plate 199.0 °C | not commanded until 1,030 s, then homed with the lid open | heaters stay on, up to 202.5 °C | 1,634.9 s: `INTERLOCK_OPEN`, "operator prompt 'safety_reset' not answered in 600 s" |
| E-stop, 600 s | PR 556 | heat-up, 198.8 °C | not commanded | the E-stop's third contact drops K1, so it falls to 61.7 °C | 2,913.5 s: `HEAT_TIMEOUT` after 2,700 s. The E-stop is never named |
| Lid opened, 1,031.4 s | PR 556 | home, recoater moving at 10.2 mm | **piston 15.5 mm, recoater 28.7 mm: both finish their moves** | heaters stay on | 1,634.9 s: `INTERLOCK_OPEN` at the 600 s prompt |
| E-stop, 1,031.4 s | PR 556 | the same | **the same 15.5 mm and 28.7 mm** | heaters off | the same, at 1,634.9 s |
| Lid opened, 600 s | PR 510 joined with PR 556 | heat-up, 199.0 °C | homed at 1,030 s with the lid open | up to 202.5 °C | 1,634.9 s, as on PR 556 |
| Lid opened, 1,031.4 s | the join | home | 15.5 mm and 28.7 mm | heaters stay on | 1,634.9 s |
| E-stop, 1,031.4 s | the join | home | 15.5 mm and 28.7 mm | heaters off | 1,634.9 s |

The join is `/tmp/joined510`, made by `../harness/setup.sh`. The results are in `out/c38-*.json`.

What I read for this check, separately from the runs:

- `ftctl/supervisor.py:313-316` (6b4855a): `SAFETY_OK` is checked only under `if self.armed:`. `LID_CLOSED` is
  in `INPUTS` and `pinode.py`, and no line of the supervisor reads it. The first place the chain is asked about is
  `arm()` (`:556-558`), after the purge, the heat-up and the home, and that prompt waits 600 s.
- PR 510 (bda5bdc) and the join have the same `if self.armed:` gate (`supervisor.py:395`, joined `:397`). PR 510
  reads `ESTOP_OK` and `LID_CLOSED` from its input module (`hw/pinode.py:49`), but uses them only in
  `contacts.open_contacts()`, which names the open contact in `arm()`'s prompt. That also comes after the home.
- `ftctl/faults.py` (6b4855a), the repository's own table, says `INTERLOCK_OPEN` is detected "while the build runs",
  and that its action is to "stop both stages where they are (a person may be at the lid)".
- PR 500 (7fdcf98) `install/safety-pl.md` §1: the E-stop (SF3) and the lid (SF1) switch the laser's two interlock
  loops through the G9SE-201. The E-stop's NC3 also drops the heater contactor K1. Neither touches the stages.
  `install/power.md:259`: "The PC and the Zaber supply plug in beside the cabinet, not through Q1."

So nothing in hardware stops the stages when the E-stop is pressed or the lid is opened, and the software notices
only once it has finished homing and asks for SAFETY RESET. The forces involved are a pinch or crush hazard to a
hand in the box, not a laser hazard. Zaber gives 25 N continuous for the X-LSM150B recoater and 100 N for the
X-VSR20A piston of PR 556's default set (`../datasheets/claims.csv:77-78`). I did not check the thrust of the used
X-LSM150A that was bought for the recoater. The as-bought screw piston is about 700 N at stall (calculated in
`../piston/`). The fix is still small: stop both
stages and the heat on `LID_CLOSED` low or `K1_ON` off in every state, and correct the sentence in PR 505's
procedures until then.

## The new process box (Sterling's Dec 23 order): found fine for the controls

The Wiegmann SSN4161208 has the same outside size as the Saginaw SCE-16EL1208SSLP it replaces, 16 × 12 × 8 in (PR
294 `README.md:624`). `ftctl`'s gas model uses `box_volume_L = 23.5` from the CAD (`ftctl/config.py:16`, 6b4855a),
and the purge's timeout is 3,600 s, against about 3 to 5 minutes in the CFD. A box of the same size does not
change either one. The lid switch's bracket and key on the new door are a mechanical item, so they are listed for
the other audits.

## Two "later" items looked at again

- **C-20, the trace analyzer's range: stays later, with a sharper bench step.** The maker's manual (Alpha Omega
  Series 3000 instruction manual, §1.2, §5.2.6 and §5.2.6.1, pp. 1, 23 and 24) says a three-range unit leaves the
  factory on [Auto]. Its 4-20 mA is full scale on whichever range is in use, and only the RNG1 to RNG3 TTL lines tell
  which one that is. A fixed range can be set from the front panel (Alarm 1 and Alarm 3 together), and above it the
  unit shows OL. The order row says only "Alpha Omega Series 3000 trace O2 analyzer, used" (PR 294
  `budget-35k/bought.csv`, row G5), so the range code in its model number is not known yet. `pinode.py:37` and
  `config.py:36` (6b4855a) read a fixed 0 to 10,000 ppm. That fits a unit coded Z (0-10,000 ppm single range), or one
  coded Y (0-100/1,000/10,000) once it is set by hand to its top range. Any other code reads high by its range's
  ratio, never low: no build would start in bad gas, but none might start at all. The bench step: read the range
  code off the unit's label the day it is unpacked, set a fixed range, and set `MA_CHANNELS["o2_ppm"]` and
  `analyzer_range_ppm` to it.
- **C-39, the scan driver's reply wait: stays later, and the read is confirmed.** `Xy2Scan._send` (PR 556
  `ftctl/hw/xy2.py:990-1002`, 6b4855a) holds `self.lock` for the whole of each try. Each try waits up to
  `reply_timeout_s = 0.25` s (`:938`), and there are four tries. The firmware aborts with `XY2_F_HOST_TIMEOUT` once
  `now_ms - last_rx_ms > host_timeout_ms` (`xy2_core.c:868`, default 250 at `:782`), counting any packet from the
  host. So when one reply is lost, the resend reaches the board 250 ms plus the write time after the last packet,
  with the 20 Hz beat stuck behind the same lock. The resend therefore loses that race. The board accepts a
  host timeout from 50 to 2,000 ms (`:943`), so either a reply wait of about 60 ms or a limits block with a longer
  host timeout fixes it. It stops a build safely and is rare over USB, so it is not a should-fix.

## C-14, the two inputs on the analog HAT's pins: my own notes (the helper's check is below)

- MCC's library drives GPIO 16 and 20 only in `mcc128_enter_bootloader()` and `mcc128_bl_ready()`, the firmware
  update path (`lib/mcc128.c` lines 2686-2732, read from MCC's repository, master). Opening the HAT and reading it
  do not touch them. So in normal running the clash is electrical, not a software claim on the line. The library
  1.5.0.2 does run on a Pi 5: its `gpio.c` opens `gpiochip4`, falling back to `gpiochip0`, and requests a line only
  when it uses it.
- The reset is active high. The library holds GPIO 16 at 0 and pulses it to 1 for 1 ms to reset the HAT's
  controller. MCC's electrical specification (Rev 1.0, p. 3, Table 8) lists "GPIO 16, 20 (Reset, IRQ)" and gives no
  level or pull resistor for either.
- `pinode.py:92` (6b4855a) opens every input with `pull_up=True`, and the input board pulls a pin low only when its
  24 V signal is present. So GPIO 16 is pulled up toward 3.3 V whenever the laser is not emitting, which is most of
  a run. Whether that holds the HAT in reset depends on a pull-down inside the HAT that MCC does not publish. That
  is why the effect stays "suspected", while the clash is certain. GPIO 20 has the Pi's pull-up and the opto's
  transistor on a line the HAT drives.
- The rating stays must-fix ("the machine cannot work" if the HAT is held in reset). The fix stays a table change
  before the input board is built.

## What a commissioning routine leaves on when it raises (the first run could not check this)

Read in PR 508's `control/ftctl/commission.py` (c7437d4), with `Supervisor.wait_until` and `poll` in PR 556's
`supervisor.py:159-173`, `:368-381` (6b4855a). This adds to C-33 and stays later.

- **The two routines that fire the laser leave the stop to their caller.** `focus_ladder` (`:39-60`) starts each
  list with no `try`. On an overrun it calls `m.scan.stop()` and raises. On any other exception it neither stops the
  list nor sends EMOFF. `power_ladder` (`:614-700`) wraps each list in `try ... finally`, but its `finally` waits up
  to the list's length plus 2 s (its lists are 5 s circles into the dump) for the list to end, instead of stopping
  it.
- **The supervisor's checks still run during those waits.** `wait_until` calls `poll`, which calls `_check`, so a
  lid, cooling, back-reflection or stray-beam fault still raises within one poll. Only an exception that is not a
  fault, such as a calorimeter read that fails, lets a dump list run on to its end, and that beam is into the dump.
- **The heater routines clean up after themselves.** `heater_cutout_test` (`:876-940`) switches `HEAT_EN` off and
  restores the CN708's set point in a `finally`. `thermostat_proof_test` (`:438-494`) sends EMOFF first.
- So the command that C-04 asks for has to run each routine inside the supervisor's own safe stop (the scan
  stopped, EMOFF, the stages stopped), as `run()` does for a build. The routines cannot be called bare from a
  Python prompt with the laser armed.
