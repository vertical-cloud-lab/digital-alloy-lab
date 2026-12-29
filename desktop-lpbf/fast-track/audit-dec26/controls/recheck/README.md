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
| E-stop, 1,031.4 s | PR 562 (85ab455) | home | 15.5 mm and 28.7 mm | heaters off | 1,634.9 s |
| Lid opened, 1,031.4 s | PR 562 | home | 15.5 mm and 28.7 mm | heaters stay on | 1,634.9 s |

The join is `/tmp/joined510`, made by `../harness/setup.sh`. PR 562 is the third copy of the supervisor that would
be merged (C-04). The results are in `out/c38-*.json`.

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
X-VSR20A piston of PR 556's default set (`../datasheets/claims.csv:77-78`). The used X-LSM150A that was bought for the
recoater is also 25 N ("Maximum Continuous Thrust: 25 N", Zaber's product page, read 2026-12-29; PR 510's
simulator uses the same, `control/ftctl/hw/sim.py:789`, bda5bdc). The as-bought screw piston is about 700 N at stall (calculated in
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

### A trap in C-14's fix

The fix moves the two inputs to GPIO 5 and 6 and drops the two options that hold them, the door sign's `SIGN_LIT`
and the gas loop's `BLOWER`. The I/O node's watchdog names `BLOWER` in its own list:
`for n in ("HEAT_EN", "VIBRATOR", "LEDS", "BLOWER"): self.outs[n].off()` (`control/ftctl/hw/pinode.py:118-123` on
6b4855a, `:228-233` on bda5bdc), in a thread with no `try`. `blower_watchdog.py` runs the real `PiIoNode` on
gpiozero's mock pins with a 0.5 s watchdog: two sessions each switch `HEAT_EN` on and go quiet.

| Branch | `BLOWER` in `OUT_PINS` | `HEAT_EN` after session 1 goes quiet | After session 2 | Watchdog thread | Output |
|---|---|---|---|---|---|
| PR 556 | yes | off | off | alive | `out/blower-watchdog-pr556-kept.json` |
| PR 556 | removed | off | **on** | ended, `KeyError: 'BLOWER'` | `out/blower-watchdog-pr556-removed.json` |
| PR 510 | yes | off | off | alive | `out/blower-watchdog-pr510-kept.json` |
| PR 510 | removed | off | **on** | ended, `KeyError: 'BLOWER'` | `out/blower-watchdog-pr510-removed.json` |

So whoever makes C-14's change has to take `BLOWER` out of the watchdog's list and out of `connect()`'s list of
outputs switched off at start (`supervisor.py:469` on 6b4855a) in the same commit. Left in `connect()`, the name fails
loudly at the first start: the node answers with an error and its client raises (`pinode.py:186-188`, and
`RemoteIoNode._call`). The watchdog fails silently. Added to C-14's fix; it does not change C-14's rating.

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

## C-41, new: a blade held by a curled part on FT-1 as bought

Found by the retry while it checked C-38's forces. Every figure below is on PR 510 at bda5bdc, joined with PR 556 by
PR 556's `tests/pr510_join.py`, with `Config().now_set()` (the used X-LSM150A recoater, no camera, no spread check).

What the code does:

- The used stage has no encoder. `ZaberAxis.following_error_um()` returns None when `encoder.pos.error` can't be
  read (`control/ftctl/hw/zaber.py:86-96`), `move()` samples only a value that isn't None, and the per-stroke load
  check needs it, so no stroke is judged.
- `now_set()` turns the camera and the spread check off (`config.py:595-605`).
- What is left is the drift check: the stage goes to its Hall home sensor without resetting its position, and a
  difference over `Rehome.stop_um` (50 um) is `STROKE_LOAD` (`supervisor.py:527-568`). It runs every
  `Rehome.every_layers` layers, 5 by default and marked "estimate" (`config.py:544`), and in `_layer` it runs after
  the return and before the plate step, the spread and the scan (`supervisor.py:1134`). A spread held at the curl is
  therefore scanned before any check can see it.
- With the run current capped at 0.6 (`config.py:550`) the stage slips steps at the curl, and the controller counts on
  to the right park and reports the move done on time (the class's own docstring, `hw/sim.py:527-531`).
- Both parks are set so the hopper on the carriage is clear of the beam (`config.py:149-152`). Held at the curl, the
  carriage and the hopper are over the plate during the scan.

The simulation (`stuck_blade.py`) uses PR 510's own model of this stage, `SimNoEncoderAxis.slip_next_um`, to lose
60 mm of every spread from layer K0 on (the carriage stops at the curl), and counts the scan lists started while the
carriage is held:

| K0 | `every_layers` | Lists scanned with the carriage held | How the build stops | Output |
|---|---|---|---|---|
| 5 | 5 (PR 510's value) | 5 (layers 5 to 9) | `STROKE_LOAD` at layer 10 | `out/stuck-blade-k5-every5.json` |
| 6 | 5 | 4 (layers 6 to 9) | `STROKE_LOAD` at layer 10 | `out/stuck-blade-k6-every5.json` |
| 6 | 1 | 1 (layer 6) | `STROKE_LOAD` at layer 7 | `out/stuck-blade-k6-every1.json` |

Rerun: `python stuck_blade.py /tmp/joined510 <K0> 60 <layers> [every_layers]`, with 12 layers for the first two rows
and 8 for the third.

The cost of checking every layer (`layer_time.py`, 20 layers of the synthetic program, `now_set()`): mean layer time
12.46 s with every 5 layers, 13.56 s with every layer, about 1.1 s or 9 % more
(`out/stuck-blade-layer-time.json`).

The two ways it is known are the code read and the simulation. The rig's 56 fault cases had no held blade, and the
repo's own `recoater_slip` fault slips 61 um, which the drift check catches at its next turn and which does not hold
the carriage over the plate.

Rated should-fix: at the least a scrapped part and a marked blade, and a remade blade or hopper part could cost a
week. It is not rated must-fix, because what the beam does to the blade and hopper (and any light they send back) is
not modeled. Smallest fix: `every_layers = 1` in `now_set()` for the first builds. To catch the blade before any
scan, read a sensor at the right park before each list, or park the blade on its home side for the scan.

## A could-not-check line corrected: SCANLAB's switch-on order

The first run's report listed as unchecked whether the head tolerates XY2-100 frames while its ±15 V is off, and
said the hurrySCAN 10 manual gives no switch-on order. Page 28 of that manual (Rev. 2.6 e, §5.5, "Safe Start-up and
Shutdown Sequences", fetched by the retry) gives one: "(1) Turn on the controlling PC containing the RTC", "(2) Turn
on the power supply for the scan head", "(3) Turn on the laser", and "When shutting down the system, turn off the
components exactly in reverse order". The data-sheet helper had already quoted it (`../datasheets/CLAIMS.md` §4.3).
So frames on the head's inputs before its supply is on is the order SCANLAB asks for, and the report now says so.
Still open: what the head does with one rail up and the other not, since the two supplies start separately. The
order is now a bench step in the report's scan head row, because PR 556's README and protocol do not give it.

## The helpers' re-check of the other rows

Two helpers, run at the same time, each re-read its rows against the files at the cited commits. Each was told not
to use the rig, its outputs or the other helper folders, and to look hardest for wrong counts, wrong lines,
overstated effects, cheaper fixes and inflated ratings. Helper A had C-01, C-02, C-03, C-04, C-14, C-26, C-05 and
C-15. Helper B had C-06, C-07, C-16, C-19, C-23, C-27, C-28, C-29, C-35 and C-37. Neither found a wrong count. I
checked every correction they proposed before taking it into `../README.md`, as the third column says.

| Row | The helper's verdict | My check of the correction | What changed in the report |
|---|---|---|---|
| C-01 | Confirmed. B0444, B0445 and B0448 are connectors and a fitting, not sensors; `:288-289` is the room O₂ check | Read the cited lines | Place `:291-299`; the Jan 4 row names the parts for what they are |
| C-02 | Corrected: "no Pico on a purchase list" is not literally true | No Pico in PR 294's `bought.csv` or `shop/out/jan4.csv`; PR 556's `bom-full.csv` B0579 and `xy2-100/bom.csv` X01 list three Pico 2 H "for firmware bring-up before the JLC boards arrive"; PR 649's bring-up `README.md` (lines 13-15, 38-40) needs a second Pico for its bench beat. The board's own Pico 2 is in round 6's JLCPCB assembly (C41407547), so it is not a gap | Wording; the cheaper fix (B0579 onto the Jan 4 list, plus one) |
| C-03 | Counts confirmed (216, 298, 366 by three ways); the fix incomplete, and a cheaper path missed | PR 556's `xy2-100/README.md` §5.3 says the same: `RUN_SLOW`, "with sky-writing on, 8 layers are still refused, each for a zero-length mark". `backref.make_inward` (`:155-181`) splits hatch at the foot of the perpendicular from the axis; 298 - 216 = 82 layers come from those pieces | The fix now names `RUN_SLOW`, `make_inward`, sky-writing, and the JP2 case (84 or 242 T3 layers) |
| C-04 | Confirmed; "thirteen steps" not recounted (the list is in a folder the helper was told not to use) | None needed | None |
| C-14 | Confirmed; the effect probably understated | PR 506 `wiring/README.md:157`: "Each GPIO gets a 10 kΩ pull-up to 3.3 V"; `pinode.py:92` `pull_up=True`; the reset is active high in MCC's library | The effect is "likely" unless the HAT's own pull-down is under about 3 kΩ; the fix moves the pull-ups too |
| C-26 | Confirmed (113 crosses, 12 inside 15 mm, 25 of 228 vectors, the L at 2.12 mm, the 15.6 mm drop radius right) | None needed | Wording: the supervisor checks per layer and per recipe; 69 to 78 % |
| C-05 | Confirmed; the rating borderline | The way round it is SW2 with the controller's lid off | Re-rated later; the button stays on the Jan 4 list |
| C-15 | Confirmed; a possible cheaper path (the bought 24DIA16 on PR 510's Modbus path) | Not checked | Noted as unchecked |
| C-06 | Confirmed: `o2_pct` is judged only as a lost signal; the purge's "cell never rose" check runs once | None needed | None |
| C-07 | Confirmed, with a nuance | PR 556 `supervisor.py:762` computes z from the absolute layer index, `:544` parks the blade before the rise; PR 510 `:785` goes to `layer_z(resume_layer)` | A smaller fix added |
| C-16 | Confirmed, with corrections to (b) and to (d)'s fix, and a cheaper (a) | `WATER_OK` is checked whenever armed (`supervisor.py:319`, which I had read for C-38) | (a) the M20 gland first; (b) 22 or 23 of 31, with the swaps; (d) a spare MCC 128 channel, not the `WATER_OK` string |
| C-19 | One overstatement ("it did not" go through); SCANLAB's figure could not be checked (the saved page is a challenge page) | "Not bought" is Sterling's fact in the hand-off. I fetched the manual's page 23 (hurrySCAN 10, Rev. 2.6 e): "The residual ripple of the power source should not exceed 10 mV" pp, "Only use a power supply with soft start", "±(15+1.5) V with a maximum current of 3 A per pole"; it says nothing about the order of switching on | Sources named; the quote re-read |
| C-23 | Confirmed (Jan 4 + 7 to 10 working days = Jan 13 to 18; the head's window Jan 21 to 25) | None needed | None |
| C-27 | Confirmed; "arguably must-fix" by the letter | IPG's general guide and io-list L-04 give CMOS to 24 V | A note: it becomes must-fix if the unboxing shows a lower limit |
| C-28 | Confirmed (1.071 s and 6.468 s gates; all 14 lists refused) | None needed | None |
| C-29 | Confirmed; the numbers reproduced on the real code (5.0372 s on, 5.3233 s and 6.4679 s gate) | None needed | None (35 against 36 corners a loop moves the share by 0.2 points) |
| C-35 | Confirmed (`otActive()` at `:68`, the check only when `dir > 0` at `:85`, both stages homed at once) | None needed | None |
| C-37 | Wrong line: `supervisor.py:742` is the envelope check | Read `:480-484` and `:740-743` | Place `:482-483` and `:508-512`; the argon figure's basis |

No must-fix or should-fix row was found wrong in substance. One was re-rated down (C-05). One effect was made
stronger (C-14), and three fixes were made smaller or more complete (C-03, C-07, C-16).
