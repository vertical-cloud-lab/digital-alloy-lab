# The screw piston: its firmware against its host driver

Part of issue 666 (FT-1 audit Dec 26, 7/8: controls and software). Written Dec 29, 2026.

**What was checked.** PR 510 at `bda5bdc`: `control/firmware/steppiston/steppiston.ino` (Teensy 4.1) and
`control/ftctl/hw/stepdir.py`, with `ftctl/config.py`, `ftctl/supervisor.py` and `control/io-list.csv`. Against them:
PR 294 at `499a3a4` (`shop/out/jan4.csv`, `budget-35k/bought.csv`, `control/io-list.csv`), PR 506 at `2837a3a`
(`wiring/out/*.csv`) and PR 556 at `6b4855a` (`ftctl/hw/xy2.py`, `ftctl/hw/beat.py`).

**How.** The sketch itself was built with g++ against a small stand-in for `Arduino.h` (`shim/Arduino.h`, `rig.cpp`).
The rig keeps a simulated clock, runs the sketch's 10 µs timer as an interrupt, and models the driver, the two
switches, the alarm line and the scale behind the pins. PR 510's own `StepDirAxis` and `SerialLink` then drove it
over a pseudo-terminal in real time. Each statement below says how it is known:
**run** (on the rig), **read** (in the files), **calculated**, **data sheet**, or **suspected**.

Rerun: `/tmp/venv/bin/python run_checks.py` (about 2 minutes; needs PR 510 checked out at `/tmp/wt/pr510`).
Numbers are in `out/results.json`.

Limits of the rig: it is a PC, not a Teensy. `long` is 64 bits there and 32 on the Teensy (no value here comes near
2^31). It has no USB stack, no 74AHCT125, no optocouplers and no motor. Nothing ran on hardware.

The task named `shop/out/bought.csv`. That file does not exist at `499a3a4`; the bought list is
`budget-35k/bought.csv`.

## Short answers

1. **Which axis.** The piston is the BYU-built screw stage on the Teensy. The recoater is the one Zaber stage, a
   used X-LSM150A, already bought. The files do not agree with each other; see finding L9.
2. **Protocol.** Host and firmware agree on every line. No mismatch found (run). Table below.
3. **Units.** 4000 pulses a turn on a 4 mm lead: 1 µm a pulse. After 500 layers of 0.030 mm the firmware's count,
   the screw and the target are all 500 pulses (0.500 mm). Nothing accumulates. No overflow (run, calculated).
4. **Failures.** A killed host: the move finishes if it is under 2 s, otherwise the firmware stops it 2.0 s after
   the last line. No run-on (run). As the sketch reads them, a broken switch wire reads "not there", and the
   over-travel switch is not read in a home. See M1, S1, L3.
5. **Timing.** Pulse 10 µs high, at least 10 µs low, direction 0.2 ms or more ahead in a move from rest, 50 kHz
   at most. The driver's data sheet asks 2.5 µs, 2.5 µs, 5 µs and allows 200 kHz. Inside, with a 4x margin on the
   pulse (run, data sheet). The one exception is a new target sent during a move (L7).
6. **Ports.** The piston and the scan controller both default to `/dev/ttyACM0`. The piston driver has no identity
   query. It stops on a wrong board only because that board does not answer `OK` (run). See L1.
7. **Parts.** The big parts are on `jan4.csv`. The buffer, the board it sits on, the divider resistors and the
   Teensy's USB cable are on no list, and none of this axis's wires are in PR 506's wire list. See L8.

### The protocol, as run

| Host sends (`stepdir.py`) | Firmware (`steppiston.ino`) | Reply | Result |
|---|---|---|---|
| `W 2000` at connect | line 195 | `OK` | match |
| `E 1` at connect, `E 0` at close | line 192 | `OK` | match |
| `?` | line 183 | `S` and 11 integers | match: `parse_status` wants 11 |
| `H 2000 200 1000` | line 216, needs 3 integers | `OK` or `ER ...` | match |
| `M 15500 5000 100000` | line 211, needs 3 integers | `OK` or `ER ...` | match |
| `X` | line 198 | `OK` | match |
| `C` (between `E 0` and `E 1`) | line 201 | `OK` | match |

- Line ending: the host sends LF. The firmware drops CR and ends a line on LF. It replies with CR LF, which the host
  strips. A line ended by CR alone gets no reply.
- Case: upper case only. `e 1` gets `ER 6`.
- Numbers: integers only. `M 1.5 1000 1000` gets `ER 6`. The host always rounds to integers.
- Baud: 115200 on both sides; USB serial ignores it.
- Timeouts: the host waits 0.5 s a line, for up to 3 lines, and does not resend. A home may take up to 50 s in
  `StepDirAxis.home` and 60 s in the supervisor. The firmware's own search runs 100 s (L4).
- Over the pseudo-terminal: connect, a refused move before the home, a home (6.4 s), the move to 15.5 mm (3.2 s),
  20 layers, stop, clear, close. Every reply parsed. The count and the screw ended equal (14,900 pulses).

## Must-fix

### M1. The over-travel switch on the order list is normally closed; the sketch reads it as normally open, so the piston cannot home

- **Place.** `steppiston.ino` line 68 (`otActive()` is "pin high", with no polarity setting; `HOME_ACTIVE_HIGH`
  exists only for the home switch). PR 510 `io-list.csv` M-25 says PNP NO. `shop/out/jan4.csv` line 382 (row A12,
  PR 294 `499a3a4`) changes that switch to DW-AS-624-M8-001, normally closed.
- **What goes wrong.** A normally closed PNP switch is high everywhere except at the top. The sketch takes high as
  "at over-travel". The home's back-off is the first upward move, so it stops at once with error 2 and the
  over-travel latch. The piston is never homed, and every move is refused.
- **How I know.** Run: home ends `S -500 -500 0 0 0 1 1 1 ... 2`; the next `M` gets `ER alarm latched`.
- **Smallest fix.** Add `OT_ACTIVE_HIGH` beside `HOME_ACTIVE_HIGH`, set it to 0 for the normally closed part, and
  correct M-25. Keep the normally closed switch: with it a broken wire reads as over-travel.
- **Weight.** Must-fix only in the sense that the axis cannot work as the files stand. The fix is one line. It would
  show on the first home on the bench. It does not change the Jan 4 order.

## Should-fix

### S1. In a home, the over-travel switch is ignored; a motor that turns the wrong way drives the platen up to the hard stop

- **Place.** `steppiston.ino` line 85: the switch is read only when the sketch believes it is moving up
  (`dir > 0`). A home's two search passes are "down".
- **What goes wrong.** Direction is a compile-time sign (`DIR_SIGN`), the driver's SW5 and the coil order. If any
  is the wrong way at the first coupled home, the platen rises. It passes the over-travel switch and pushes on the
  top stop until the driver's own alarm. The supervisor homes the recoater at the same time
  (`supervisor.py` lines 790 to 797), so the blade may meet a platen standing above the deck. Where the top stop
  is against the deck was not checked.
- **How I know.** Run: with the motor reversed in the rig, the screw went through the switch at 20,500 to the stop
  at 22,000 and pushed 4,000 pulses; the over-travel latch never set; it ended on ALM. Calculated: a 52 N·cm motor
  on a 4 mm lead can push about 700 N at stall (2π x 0.52 x 0.9 / 0.004).
- **Smallest fix.** In `tick()`, stop on the over-travel switch in any direction while `homePhase` is not idle. The
  sketch's header already asks for a direction check with the motor off the screw; keep that step too.
- **Weight.** Bent blade, arm or platen parts are remade outside: about a week.

### S2. One bad frame from the scale ends the build

- **Place.** `steppiston.ino` lines 137 to 139 and 184 (each `?` reads the scale once and reports that one read).
  `stepdir.py` lines 167 to 168 (flag FQ). `supervisor.py` lines 433 to 447 (any F flag is STAGE_FAULT).
  `config.py` lines 443 to 445 (STAGE_FAULT is not a fault that holds, so the build ends).
- **What goes wrong.** A single frame with a bad parity bit or a status bit, at the moment of a status request,
  ends the build. A build makes tens of thousands of status requests.
- **How I know.** Run for the firmware and driver: one frame with a wrong parity bit gave `scale_ok` 0 and
  `flags()` returned FQ; the next read was good. Read for the supervisor. How often a real frame is bad is not
  known: it depends on the strip's gap and on 1 MHz, 3.3 V wiring that is not drawn (suspected).
- **Smallest fix.** Report FQ only after several bad reads in a row (say 50 ms of them), in the sketch or in
  `flags()`.

### S3. Nothing opens the real piston

- **Place.** `stepdir.py` line 202 (`open_piston`) has no caller. `ftctl/__main__.py` builds only the simulated
  machine (`make_sim_machine`). `Machine(` appears only in `hw/sim.py`, in PR 510 and in PR 556. `config.py` line
  533 says "or on the Pi, through the Pi node"; `hw/pinode.py` has no code for that.
- **What goes wrong.** The driver works against the sketch (run), but no program puts it in a real machine. This is
  wider than this axis: the same holds for `open_chain` (the Zaber).
- **How I know.** Read (grep of both branches).
- **Smallest fix.** A real-machine builder that calls `open_piston` with a port named by `/dev/serial/by-id`.

## Later

**Before the first motion (bench settings and small firmware changes):**

- **L1. Port and identity.** `config.py` line 533 defaults to `/dev/ttyACM0`. So does the scan controller
  (PR 556 `xy2.py` lines 863 and 933). The beat Pico is a third `/dev/ttyACM*`. PR 510's own `io-list.csv` M-21 says
  to name the Teensy by `/dev/serial/by-id`; no code does. The sketch has no identity request (`I` gets `ER 6`).
  Run: opened on a silent board, or on one that answers only `?` as the beat Pico does, the driver wrote `W 2000`,
  waited 0.5 s and raised `TimeoutError`. So no motion command reaches another board, but 7 bytes do, and the
  message does not say "wrong device". Fix: a by-id default, and an identity line checked at connect, as
  `beat.py` does.
- **L2. ALM polarity.** `steppiston.ino` line 40 (`ALM_ACTIVE_LOW 1`) expects the output to close on an alarm. The
  maker's data sheet: "In default, the resistance between ALM+ and ALM- is low impedance in normal operation and
  become high when the driver goes into error." Run: with that default the sketch latches an alarm as soon as it
  is enabled and refuses the home; no pulse is sent. Set `ALM_ACTIVE_LOW 0` and leave the driver's default: then a
  broken ALM wire reads as an alarm. With the sketch's setting a broken wire hides every alarm (run). The sketch's
  header lists this as a bench check, so it is a setting, not a surprise.
- **L3. Home switch wire.** It is normally open (`jan4.csv` line 381). A broken wire reads "not home". Run: the
  home then drives into the bottom stop. With the alarm seen it ends after 4,000 pulses (2 s; the limit is a driver
  setting). With the alarm not seen it pushes for the host's whole 50 s (96,404 pulses in the rig). The data sheet
  says the driver frees the shaft on a position error, which bounds it.
- **L4. Search length.** `steppiston.ino` line 225 searches 200,000 pulses (200 mm, 100 s) for a 20 mm stroke.
  `FakeController` (`stepdir.py` line 400) gives up after 30.75 mm, so the tests' "home not found" (flag FH) comes
  far sooner than on the board. Run: with nobody stopping it the board reports error 4 only after 100 s. Fix: the
  host passes the search length (travel plus a margin).
- **L5. A home that starts more than the back-off inside the switch's zone gives a wrong zero, with no error.**
  Run: started 3 mm below the switch edge, the home ended "homed", zero 2 mm below the edge. Whether the nut can
  sit there depends on where the bottom stop is (not checked). Fix: after the back-off, fault if the switch is
  still on.
- **L6. The count survives a freed motor.** `setEnable(false)` (line 116) and an ALM stop keep `homed` and `pos`.
  Run: `E 0`, the screw moved while free, `E 1`: status still `homed 1`, and a move was accepted; the count said
  3000, the screw was at 623. The data sheet: on a protection "the motor shaft will be free", and "Reset the driver
  by repowering it", so `clear_flags()`'s `E 0`, `C`, `E 1` (`stepdir.py` lines 175 to 180) will not reset it. The
  supervisor homes at every start-up, which covers its own runs. Fix: clear `homed` on `E 0` and on ALM, and write
  "cycle the 48 V" into the recovery steps.
- **L7. A new `M` or `H` during a move.** `handle()` does not refuse it (lines 211 to 227). Run: 200 reversals sent
  mid-move; in 20 the count ended 2 pulses from the screw, and the direction line led a pulse by as little as
  0.57 µs (the data sheet asks 5 µs). The supervisor never does this today. Fix: reply `ER busy` while moving.
- **Smaller.**
  - The watchdog (lines 260 to 262) is fed by any line: noise ending in a newline (run) or an empty line (read,
    line 268). `W 0` turns it off (run).
  - The scale's zero is taken from a read up to 0.5 ms old (line 169): a constant 1 µm lag in every run on the rig,
    a quarter of `warn_um`.
  - The factory DIP setting is 1600 pulses a turn (data sheet: "on off on on off off off off"); `config.py` line
    515 assumes 4000 (SW1 on, SW2 off, SW3 on, SW4 off). Left as shipped, every move is 2.5 times too long.
    `control/README.md` §15.1's check list does not name the DIP switches.
  - The firmware has no soft limits: `M -4000` is accepted (run). Only the host clamps (`stepdir.py` line 141).

**For the order and the lists:**

- **L8. Parts on no list** (`jan4.csv`, `budget-35k/bought.csv`, PR 506's `wiring/out/*.csv`): the 74AHCT125
  buffer; the board it and the Teensy sit on, with headers and terminals; two 22k and two 3.3k resistors; the
  Teensy's micro-USB cable (A11 lists the board alone). Row A16 names the AS5311 adapter board and prices a magnetic
  strip, but gives no part number for the strip. PR 506's wire list has no row for this axis at all: the 48 V
  feed to the driver, the switches' 24 V, ALM, the scale's cable, the motor and encoder leads. All small, but a
  second order costs days.
- **L9. The files name three different stage sets.**
  - Bought (`budget-35k/bought.csv` rows M1d, C5, M1e): the used Zaber X-LSM150A, its 48 V supply and USB cable.
    No piston.
  - `jan4.csv` lines 244, 245, 372, 374 to 376 and 381 to 385 (A07 to A16): the screw piston's parts. The same
    list still buys pieces
    named for the Zaber X-VSR20A (lines 60, 344, 365, 389: MK-15a, MK-15b and two sets of M6 screws). Check whether
    the screw stage uses them.
  - `config.py` lines 501 to 502: the default is still the Zaber pair (X-VSR20A, X-LSM150B). Only `now_set()`
    (line 602, `--now`) picks the screw piston and the X-LSM150A.
  - `io-list.csv` at `499a3a4`, M-01 to M-03: X-VSR20A piston and X-LSM100B recoater, no screw piston. PR 510 adds
    M-20 to M-28 and keeps the old rows.
- **L10. The driver's supply.** PR 510 `io-list.csv` M-20 feeds the CL42T from the 48 V stage supply. The data
  sheet's table gives 48 V as the maximum and says: "Ideally it is suggested to use a power supply with the output
  of +24VDC, leaving room for power line voltage fluctuation and back-EMF." The kit's lead time is 8 to 12 working
  days (`jan4.csv` line 244). Either feed it from 24 V or put a second kit on the same order.

## Found fine

- **Protocol** (run): every line and reply, both ways, as in the table.
- **Steps and units** (run, calculated): 1 µm a pulse in the driver and the config; the sketch works in pulses only.
  500 layers: each exactly 30 pulses; count, screw and target equal at every layer. With other DIP settings the
  host's rounding still does not accumulate (1000 a turn: layers of 28 and 32 µm, 2 µm worst position error).
- **Overflow** (calculated): 20,000 pulses at 20 mm, 85,000 at the T3 bed's 85 mm, 200,000 in the home search.
  `int32` holds 2.1e9 and `float` is exact to 16.7e6. `millis()` and `micros()` differences are wrap-safe (read).
- **Pulse timing** (run, data sheet): high 9.99 µs; low 10.0 µs at the fastest; direction ahead by 0.2 ms or more
  in every move that starts from rest; 10 kHz at the config's 10 mm/s. Asked for 100 or 200 kHz, the sketch makes
  50 kHz and the count stays exact. Data sheet: "Minimal pulse width 2.5 μS", "Minimal direction setup 5.0 μS",
  "Pulse input frequency 0 - 200 kHz". The kit's page gives the same pulse width and frequency for V4.1.
- **4000 pulses a turn** is a real DIP setting (data sheet table).
- **ENA** (data sheet): wired as the sketch says, an energized input frees the motor, as `ENA_ACTIVE_DISABLES 1`.
- **Host killed** (run, real driver, real time):
  - a 20 mm move at 1 mm/s, host killed 1.5 s in: stopped 2.0 s later at 3.47 mm, error 3, still homed;
  - a 20 mm move at 10 mm/s (2.1 s), host killed 0.3 s in: the move finished at 20,000;
  - a layer step: done in 26 ms;
  - a home with a broken home wire, host killed: stopped 2.0 s later.
- **Second program start** (run): the board keeps its count and `homed` while it stays powered; a move is accepted
  with no home. After a killed home it answers `ER not homed`.
- **Power-up or reset** (run): no pulses; ENA high (motor freed); count 0; not homed. `M` and `H` are refused until
  `E 1`, and `M` until a home.
- **Port gone** (run): the driver raises at the next request and does not reopen. The supervisor turns any such
  error into INTERNAL_ERROR (read, lines 1081 and 1795). A board that comes back is a fresh one: flag WR.
- **ALM in a move** (run): no pulse after it; the count is kept; moves are refused until `C`.
- **Over-travel, normally open** (run): stops at the switch, latches, allows the way down, stops the way up again.
- **What holds the platen with the motor free** (calculated, estimates): the Ø40 platen, rod and powder weigh under
  about 10 N; the O-rings' drag in the config is 23 N. It should stay. A full T3 bed of steel powder is nearer
  35 N, with less margin. PR 510 `io-list.csv` M-27 itself says the screw may back-drive.

## Not checked

- **Anything on hardware.** No Teensy, driver, motor or switch was here. The sketch was not built with Teensyduino.
- **The V4.1 manual.** `files.omc-stepperonline.com` returned 403 to this runner for it and for the motor's data
  sheet. The copy read is the maker's CL42T full data sheet (a 2019 PDF,
  <https://www.omc-stepperonline.com/download/CL42T.pdf>), and the
  [kit's page](https://www.omc-stepperonline.com/1-axis-closed-loop-stepper-cnc-kit-52ncm-73-64oz-in-nema-17-motor-driver-1-cl42t-s05-v41).
  Confirm ALM's default, the DIP table and the 5 V / 24 V input switch on the V4.1 unit itself.
- **The buffer and the board.** No drawing exists. Not known: the 74AHCT125's 5 V source, what its inputs do while
  the Teensy boots or has no power (stray pulses are possible with floating inputs), and its high level at the
  10 to 16 mA the driver's inputs take.
- **USB unplugged for real.** The Teensy's 5 V is the USB's (M-21), so the board dies with the cable. The rig only
  killed the board's process. pyserial's exact error on a real unplug was not seen.
- **Whether the E-stop or the lid switch removes the driver's 48 V.** The sketch says the safety chain does not
  pass through it, and PR 506's wire list has no 48 V row. A screw that can push hundreds of newtons should not
  move with a hand in the well. For the wiring part of the audit.
- **The scale.** The AS5311's data sheet could not be fetched (two links gave 404). The gap it needs, and whether
  the adapter board's kit includes a strip, are not checked.
- **Where the bottom stop is** against the home switch (L5), and whether MK-15a and MK-15b fit the screw stage (L9).
- **The driver's position-error limit.** The rig used 4,000 pulses; the real value is set in the maker's software.
- **`/dev/ttyUSB*`.** The piston is not one of these. The Zaber cable, the RS-485 adapter and the laser's serial
  cable share the same naming hazard; not looked at here.
