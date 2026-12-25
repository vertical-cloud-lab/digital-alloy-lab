# Item 5. Software and firmware against what the board expects

**Answer: the pins, polarities and timing of the real firmware (PR 556) and of the bring-up program (PR 649) match
the board, and a wrong or missing firmware cannot produce light, because the laser is enabled only after the host
has talked to the right firmware. What does not match is the sequence around the board's two latches and its two
heartbeats: S1, S4 and S5, and the smaller items in section 4.**

**State after PR 556's fixes of Dec 25 (added 12:56 UTC).** This item describes the branches as they stood on the
morning of Dec 25, with PR 556 at `efac29e0`. Between 11:48 and 12:41 UTC a run on PR 556 fixed the program's
side of S1 to S5, S11, S12 and B1, and I re-ran each fix. The [README](README.md)'s first table has every
finding's state now. For this item: section 4's points 1 to 18 are as found; points 21 to 23 say what the board needs
from the fixes and what I found when I tried them.

Read on the branches of PR 556 (`claude/xy2-100-linux-20261217`) and PR 649 (`claude/issue-551-20261225-0426`) as
fetched 2026-12-25. Verified means I read it in the file named. Nothing was run on a Pico.

## 1. Pins, polarity and timing

| The board expects (`design/spec.md` section 2, netlist) | Real firmware, `firmware/pico/main.c` and `xy2_100.pio` | Bring-up, `bring-up/pico/main.py` | Verdict |
|---|---|---|---|
| GP2 CLK, GP3 SYNC, GP4 X, GP5 Y, GP6 Z to the isolator | same pin numbers; Z not driven | same; Z held low | match |
| SYNC: a rising edge every frame, inside U10's window (about 30 µs) | frames every 10 µs whenever the firmware runs, armed or not; if core 1 stops, the PIO stalls with SYNC low | a fixed frame every 10.000 µs from the PIO | match, 3 frames of margin |
| WD_HB (GP9): rising edges inside U12's window (3.3 ms at the short end, simulated) | toggled once a millisecond from the main loop, only if core 1's frame count moved: a 2 ms period | 2 ms period from a PIO that runs on leases the loop tops up | match; margin 1.65 at the short end (section 4.6) |
| GATE_REQ (GP8) active high, R8 to ground | PIO side-set; forced low at the pad before the PIO owns it; dropped on a stall and on every abort | high only for bounded jobs (1 s, or 1 kHz for 120 s) | match |
| DAC on GP10, GP11, GP13 | a second PIO program; code 0 in every idle frame | lines held idle: the DAC stays at 0 V | match |
| Inputs GP0 PERMIT, GP12 LASER_PG, GP14 ARM, GP20 HOST_OK, GP22, GP26, GP27 (IN1-IN3), with the board's own pulls | read every millisecond; internal pulls switched off | read only, never driven | match |
| GP28 (IN4, the host beat) | never set up or read; the pad keeps its reset state | read | later: set it up like the others |
| GP7 STATUS from the head | sampled 100 ns after each rising CLK | not exercised (J2 unplugged) | the bit order and the mask are bench work (S2) |
| GP1 SERVICE (JP1) | the limits block is written only with it fitted | read | match |
| JP2 (long dwell limit) | cannot be read | cannot be read | later: see item 6 |
| RESET (SW2, J9) | cannot press it, cannot see it | a person presses SW2 in step 4 | S4 |

How I checked: the pin enum at `main.c` line 44, `pins_init()` (lines 235-248), `tick()` (lines 218-233), the header
of `xy2_100.pio`, and lines 34-48 of the bring-up `main.py`, against the board's GPIO table.

**Checked a second way at 14:24 UTC, against the board files in place of the board's table**
([`checks/pins_from_the_board_files.py`](checks/pins_from_the_board_files.py), reading only). The table above
compares each program with the board's description of itself. The script takes the net on each of the Pico's
pads from the three `.kicad_pcb` files (the ordered board's, round 2's and round 4's) and compares:

- The Pico's footprint is numbered as the Pico is on all three boards (pads 1 to 20 down one side and 21 to 40
  back up the other, seen from above, on the front), and its eight ground pads are on `GND`. A mirrored
  footprint is the error that would move every signal at once.
- All 26 GPIOs have a net, the same net on all three boards.
- PR 556's firmware at `578a8650`: the 17 pins in its enum, and the 5 its PIO program reaches by counting up
  from SYNC (X, Y, Z, the STATUS slot it does not drive, and the gate request), each sit on the pad whose net
  has that name. 22 of 22.
- PR 649's bring-up program at `24ce2057`: its 11 driven pins and its 10 inputs, the same. 21 of 21.
- Named by neither program: GP16 to GP19 and GP21, the W5500 option's five lines (J6 has no module). Named by
  the bring-up program only: GP28, IN4, which is the row above.

A net's name is the schematic's, so this does not follow a net to the part at its far end on the board.

## 2. Who trips first

The timeouts from shortest to longest, with where each lives. A fault's name depends on which one wins.

| Time | What | Where |
|---|---|---|
| 27-38 µs (simulated) | frames stopped: ARM, gate and 0-10 V drop | board, U10 |
| 41-201 µs (simulated) | O2 relay or sample valve: latch clears | board, P1 |
| 1 ms | the firmware's poll of SAFETY_OK, the permit, ARM, the head and the host timer | firmware |
| 3.3-6.1 ms (simulated) | firmware heartbeat stopped: ARM drops | board, U12 |
| 15 ms (maker) | safety relay off | safety circuit |
| 75-134 ms, or 324-574 ms with JP2 (simulated) | gate held high: latch clears | board, P3 |
| 100 ms | chip watchdog resets the Pico (2 s in the bring-up program) | firmware |
| 162-333 ms (simulated) | host beat stopped: latch clears | board, P2 |
| 250 ms | no packet from the host: abort | firmware |
| 0.05 s and 0.2 s | the supervisor's loop and its laser and controller status reads | host |
| 0.5 s after the loops open (maker) | laser diode power off | laser |
| 1 s | the driver gives up on a silent controller (4 tries of 0.25 s) | host |
| 5 s | the Pi node drops heaters, vibrator, lights and blower. It has no laser output | Pi |

Two pairs overlap. The host beat (162-333 ms) and the firmware's host timer (250 ms) watch nearly the same thing,
so a dead host is reported as PERMIT on one board and HOST_TIMEOUT on another. Only PERMIT needs the board's RESET.
And the analyzer's relay and the supervisor's O2 trip are both planned at 1,500 ppm (section 4.4).

## 3. Version check, and the wrong firmware

`open()` pings the controller and checks the protocol number (2). It logs the firmware version, build id and limits
hash in the build file, but compares none of them with anything.

| What is on the Pico | What happens | Light possible? |
|---|---|---|
| Nothing (a new Pico) | pins float; R8 and R9 hold GATE_REQ and WD_HB low: no frames, ARM false. The host finds no serial port and stops at `connect()` | no |
| The bring-up program | all outputs off until its laptop program says HELLO. The driver's packets are an error to it. No reply: the run stops at `connect()`, before the purge | no |
| MicroPython alone, or someone's test script | to give light it would have to make 100 kHz frames, the heartbeat and a gate request, with the latch set by a person, **and** the laser would have to be enabled, which only the supervisor does, after a good ping | no, unless the laser was left enabled by a crashed run (item 2) and someone then drives the board by hand |
| The two Picos' programs swapped (two Picos share the host since S1's fix; added 13:34 UTC) | the beat program on the board's Pico drives only its GP15, which on the board is `AUX1_RAW`, a spare header pin; every other pin floats, so the gate request stays low, and the driver gets no reply. The controller's firmware on the beat Pico does not answer as `ft-beat`, and nothing drives IN4. Either way the run stops at `connect()`. Read in `kicad/design.py` (the Pico's pin 20, to the AUX header through R16) and `host-beat/main.py`; not run | no |
| PR 556's firmware, older protocol | refused at the ping | no |
| PR 556's firmware, a debug or modified build with the same protocol number | accepted. Its limits block still has to be valid for ARM | yes, as far as that build allows |
| PR 556's firmware, no limits block (a new board) | ARM refused (`NAK LIMITS`) until the block is written with JP1 fitted | no |
| PR 556's firmware on a board of another revision | accepted: the firmware cannot tell which board it is on | depends on what the revision changed |

So the wrong-firmware cases fail safe today. Two gaps are worth closing, both later:

- **The host should refuse a firmware it does not expect.** Put the expected firmware version (or build id) and
  limits hash in the machine's configuration and compare them at `connect()`. Goes to PR 556.
- **The firmware should know its board.** If round 4 changes any pin's meaning (a second gate request, a gate
  read-back), rev A firmware on a round 4 board, or the reverse, would be accepted. Two or three strap resistors
  on spare GPIOs, read at start-up and reported in PONG, close that. It belongs on the board only if round 4
  changes the pin map. The five rev A boards will stay in the lab as spares either way.

The bring-up program driving an installed board is the remaining case: it can hold the gate request high for 1 s.
Its README has the person confirm that no laser is connected. With a laser connected and left enabled it would give
light only if the latch were also set and the 0-10 V input did not matter, since it never writes the DAC. I would
add one line to `bring-up/README.md`: unplug J3 before running it on a board that is installed. Goes to PR 649.

## 4. The supervisor and driver against the board

Findings S1 to S5 are in the README. The rest, each later unless marked:

1. **Emission is enabled before the head is checked.** `arm()` sends `EMON`, waits for the laser to confirm, and
   only then reads the head's status (`supervisor.py` lines 558-563). With the laser gating properly it makes no
   difference. In S3's worst case it does: light at `EMON` on a head that is not there. Check the head first.
   Should-fix, with S3. PR 556.
2. **The host-beat fix in S1 needs care.** A beat toggled directly by the supervisor's loop stops whenever the
   loop is busy, and `load_layer()` uploads a whole layer over USB inside the loop, between layers, with the
   firmware armed. A beat that stops there clears the latch and ends the build (S5). A free-running thread or PWM
   never stops, so a hung loop marks on to the end of the layer (model: 60 s against 333 ms). What works: a small
   thread that toggles the pin at 20 Hz only while a counter that the loop bumps has moved within a time you
   choose, say 2 s. PR 556.
3. **The beat window is tight for a Linux host.** P2 drops 162-333 ms after the last edge, 3 to 6 beats at 20 Hz.
   A stall that long (a log write to an SD card, a busy USB bus) clears the latch and ends the build, and there
   is no resume. What P2 protects is a host that has stopped watching, and a second of unwatched marking harms
   nothing, since P1 covers O2 without the host. Measure the beat's worst gap over a long dry run before the first
   build. If it comes near 160 ms, give the beat thread real-time priority, or lengthen the window (C60, a value
   change). Should-fix as a measurement; the board change only if the measurement asks for it.
4. **The O2 relay and the supervisor trip at the same 1,500 ppm**, and the supervisor's hold band (1,000 to
   1,500 ppm for up to 600 s) only works below the relay's point. Above it the latch clears, and the build ends
   at the next layer even if the O2 comes back. Either set the relay above the supervisor's trip, so that the
   software acts first and the board is the backstop, or teach the hold to ask for RESET and clear the fault.
   Record the set point in the commissioning sheet. Should-fix. `control/custom-control/gate-permit-board.md` and
   PR 556.
5. **The supervisor does not watch the controller between layers.** It reads the controller's fault and the
   head's status only while scanning. A permit drop or a dead head in the pause is found at the next `start()`.
   Read them in the pause too. PR 556.
6. **The heartbeat's margin is 1.65 at the short end of U12's window**, and `tick()` runs from the main loop,
   which can wait up to 2 ms in a USB write. A long logic-analyzer capture of WD_HB on the bench (the firmware
   project's parts list has the analyzer) would show the longest gap. PR 556's bench list.
7. **The driver opens `/dev/ttyACM0` by default.** With a second USB serial device on the host (the beat adapter
   may be one), the numbers can swap between boots. The ping makes that fail safe, but it will puzzle someone.
   Open the port by the Pico's USB serial number, and log it. PR 556. PR 510's README section 15.3 already asks
   for this (`/dev/serial/by-id/...`); it is theirs first.
8. **A layer that the controller aborts is usually logged as finished.** `build()` waits for "not busy", tested
   every 0.05 s, and an abort makes the controller not busy at once. The controller's fault is read only every
   0.2 s, so about three aborts in four leave the wait as a normal end (`supervisor.py` lines 366-379 and 328-334).
   The layer is logged complete, the next layer is spread, and the fault surfaces at the next `start()` as
   `INTERNAL_ERROR`. In the last layer it does not surface at all, and the build is reported as done. After the
   wait, read the controller's end-of-list report and fault, and raise the real cause. Should-fix. PR 556.
   **Run on the firmware's C core (`checks/c_core.py`): 7 of 8 aborts were logged as a finished layer, and 7 of 8
   aborts in the last layer left the build reported complete.** Written up as S11 in the README.
9. **The arming log line names the RTC5** (`supervisor.py` line 565). Wording.
10. **The controller's list rules are applied one layer at a time, during the build.** `check_recipe()` runs the
    field, back-reflection and envelope checks on the whole recipe before the purge, but not the driver's
    `check()`. With the committed programs the fourth layer (Ø40) or the second (T3) is refused after the purge and
    heat-up. Should-fix. Written up as S12 in the README (`checks/refused_layers.py`).
11. **No test in PR 556 runs the T3 bed on this path,** and no program builds a real machine with `Xy2Scan`
    (PR 510's README section 14 already says so: "No command runs a build on the machine yet"; that part is
    theirs): it is
    constructed only in tests, on the Ø40 bed and the S2 calibration field. `checks/gate_on_runs.py` is the first run of the T3 program
    through the driver that I know of; its layers 0 and 200 pass and run, with a longest gate of 292.72 ms
    (simulated). Later: add the T3 bed to PR 556's tests when F13 is done.

12. **PR 510's hold, resume and take-up have never met this board's driver** (added 11:16 UTC). Joined as they
    stand, no resume works: the controller's fault is never cleared and nothing asks for the board's RESET.
    Should-fix. Written up as S13 in the README (`checks/hold_resume.py`).

13. **A program start never switches the laser's emission off** (added 11:24 UTC). `connect()` opens the laser's
    port and reads its identity, nothing more, on both branches. After a host crash the laser is still
    emission-enabled from the run before, and it stays so through the next run's purge, heat-up and homing, with the
    gate low. On PR 510 a take-up asks for the key to be turned off first, which ends it by hand. Send `EMOFF` in
    `connect()` and read the status back. Later by `ROUNDS.md`'s scale, but it is two lines and belongs with F2.
14. **Nothing in the program checks that the P1 test plug is out** (added 11:39 UTC). PR 505's drafts plan a plug
    that makes P1 for commissioning and mark as a gap that `ftctl` does not show the board's permits. The status
    flags carry both inputs. At `connect()`, with the sample valve just shut, "valve open" from the board is a
    plug left in, a shorted input or a wiring slip ([item 6](6-people.md) section 2, point 5; F16).
15. **The procedures thread's own list for this software** (added 11:39 UTC; PR 505, `questions-ehs-lso.md`, the list
    for other threads, Dec 18) names five things that PR 556 and PR 510 do not have: the host beat on IN4, a
    guide-laser command, a way to run without the percent-O2 sensor, a command that opens one argon valve by
    hand, and a timed vent. The first and third are S1 and S8 here. None is on either branch a week later.
16. **The commissioning lists on this controller** (added 11:47 UTC). PR 508 wrote its lists for the RTC4. Put through
    PR 556's driver and the firmware's C core ([`checks/commissioning_lists.py`](checks/commissioning_lists.py),
    simulated, default limits):

    | List (PR 508's builder) | Result | Longest gate |
    |---|---|---|
    | Dump circle, 1 s: the first emission as written | refused when loaded, `GATE_LONG` | – |
    | Dump circle, 5 s: the power ladder's list | refused when loaded, `GATE_LONG` | – |
    | Dump circle, one loop | runs | 40.7 ms |
    | Dump circle, 32 loops, one loop a gate (PR 505's rule 13; my construction) | runs: 32 gates, 0.8 ms apart | 40.7 ms |
    | Burned grid, 9 × 9 and 8 × 8, controller on the `s2cal` bed | runs | 3.3 ms |
    | Burned grid, controller left on the Ø40 bed | refused when loaded, `BOX` | – |
    | Rung 1 track | runs | 10.3 ms |
    | Single-layer pads | runs | 26.0 ms |

    The two refusals confirm PR 505's finding 21 from the firmware's side, and they come before any light. Three
    things for PR 508 and PR 556 beyond it: a loop is 40.7 ms here, not 31 ms; the driver takes its bed when it is
    constructed, so the burned grid needs a scan object made for `s2cal`, and nothing in PR 508 or the supervisor
    makes one; and none of these lists has been run on this driver by either branch's tests.
17. **A gate-low test of the laser can be a list** (added 11:47 UTC). A list with a power set point, a jump and a
    1 s wait, and no mark, passes the controller's rules and runs with the gate low throughout and the analog
    output at the set value for the whole second (same script: 100,000 frames at the asked code, none with the
    gate on). That is S3's first test. No command builds such a list today.
18. **A known gap that is not mine: requirement FW-2 against the board** (added 11:49 UTC). The firmware requirements
    ask for the gate to drop within 30 µs of the frames stopping; the board's simulation gives 27 to 38 µs. PR 620's
    storyboard already shows it as a gap (chapter 6, beat 6.0014: "The requirement and the board disagree"), and
    beat 6.0018 notes that the bench gate has no numeric pass mark for the watchdog tests. Nothing in the machine
    depends on those 8 µs: the requirement is the thing to change. For issue 550's requirements and PR 649's list.
19. **A beat that is not the program's** (added 12:09 UTC; should-fix, F17). PR 649's bring-up kit makes the host
    beat with a second Pico running `host_beat.py`, 20 Hz for as long as it has power. Left on J4 pin 4, it makes
    P2 true whether or not any control program is running, and nothing in the driver would notice. The status
    word has the bit that tells: `FL_HOST_OK` (the board's read-back of P2). At `connect()`, before the program
    has sent a beat, it must be clear; P2's window is at most 333 ms (simulated), so after any restart of the
    program it has had time to drop. Read in `xy2_core.c` (status flags) and `ftctl/hw/xy2.py`; not run.
    *State at 13:34 UTC: done on PR 556 (`6a848ab6`). The driver gives a beat left by an earlier run 1.5 s to
    stop, then refuses; tried in `checks/host_beat_chain.py`, case 7.*
20. **The run without the percent-O2 sensor exists on a third copy of `ftctl`** (added 12:09 UTC). PR 562 added
    `Gas.pct_fitted` and `--no-pct` (issue 544). Its copy has the RTC4 and RTC5 drivers and no `hw/xy2.py`.
    PR 556 has this board's driver, PR 510 has hold and resume, PR 508 has the commissioning lists, and PR 562
    has this. S13 showed what joining two of them takes; F7 is the same work for this one.
21. **What the board and the machine need from the heartbeat program** (added 12:24 UTC, for the run on PR 556
    that is writing it; should-fix as a set).
    - **The signal.** 3.3 V push-pull into J4 pin 4, its ground on J4 pin 5: 470 Ω and the optocoupler's LED,
      about 4 mA (the board's spec, section 6). Low at power-on and after a reset. A level stuck either way
      drops P2, which is what the edge trigger is for.
    - **The adapter makes the 20 Hz from its own timer.** P2's window is 162 to 333 ms (simulated), and the timer
      is retriggered once per beat, every 50 ms at 20 Hz. The shortest window survives two missing beats (a
      150 ms gap) and not three. Edges sent one at a time from Linux over USB would put the host's scheduling
      jitter straight into that margin.
    - **It beats only while keep-alives arrive, and stops by itself when they stop.** With a timeout of about
      100 ms the gate is off 0.26 to 0.43 s after the last keep-alive (timeout plus window; arithmetic).
    - **The keep-alives are tied to the supervisor's loop,** not sent by a thread that runs on while the loop is
      hung. The driver's own 20 Hz thread already keeps the firmware's 250 ms host timeout fed for as long as the
      process lives, so a beat tied to that thread would add nothing. A hung loop with a live process is the one
      case that only P2 can catch. A test for it belongs with the program.
    - **Two Picos on one host.** The board and the adapter both appear as `/dev/ttyACM*`, in an order that can
      change, and the driver's default is `/dev/ttyACM0` (`hw/xy2.py` line 785). Open each by its USB serial
      number. A swapped order does fail safe today, at `connect()`'s protocol check, but it would look like a
      dead board. This moves F10's "open the port by serial number" from later to should-fix.
    - **`connect()` finds no beat before the program has sent a keep-alive** (F17, point 19).
    - **It is not the bring-up kit's `host_beat.py`,** which runs by itself by design. Keep the two apart by
      name and by label (A9).
22. **The heartbeat as PR 556 wrote it (`a12107f5`, 12:16 UTC), tried from the machine's side** (added 12:50 UTC).
    `xy2-100/host-beat/main.py` is a MicroPython program for a spare Pico: 50 Hz on GP15 from the Pico's own
    timer, only while a lease lasts (at most 1 s; the pin is low otherwise, and from power-up). `ftctl/hw/beat.py`
    renews the lease with `F400` every 0.1 s, only while `Supervisor.poll()` has checked in within 2 s. It opens
    the Pico by USB serial number and refuses a device that does not answer as `ft-beat`. That is point 21, apart
    from two things: the scan board's own port is still opened by name, and nothing checks that IN4 is silent
    before the first feed (F10, F17).

    | Case, in [`checks/host_beat_chain.py`](checks/host_beat_chain.py) | Result (simulated, PR 556 at `2fd579e2`; the rig steps 0.1 s) |
    |---|---|
    | Two program runs in a row, three layers each | both complete; one RESET prompt each; the beat is still running 1 s after the last poll and has stopped by 4 s |
    | A call in the layer loop that takes 0.5, 1.0, 1.5 or 2.0 s (the camera's `capture()`, twice a layer) | no effect |
    | The same at 2.3 s | the Pico's lease runs out once; the latch holds |
    | The same at 2.6, 3.0 or 5.0 s, RESET pressed whenever asked | the latch clears at every call: 3 warnings, 4 RESET prompts for 3 layers, build complete |
    | The same at 3.0 s with nobody there after the first press | 0 layers: "layer 0: the scan board's PERMIT did not set (its inputs are true: RESET was not pressed); operator prompt 'scan_reset' not answered in 600 s" |
    | The loop hangs 0.3 s into a 5 s list | the list is cut 2.65 s later with the board's window at 162 ms, 2.85 s at 333 ms; the fault names the host beat |
    | The beat Pico is unplugged 0.3 s into a list | the list is cut 0.6 s later, same fault; a new run with it still unplugged ends at `connect()` as `INTERNAL_ERROR` "unexpected: OSError('device not there')" |
    | Another device on the beat's port | ends at `connect()` as `INTERNAL_ERROR` "unexpected: BeatError(...)"; the run goes straight to its safe stop, with no purge |

    *At `213aabbe` (13:34 UTC), after PR 556's `6a848ab6`: the last two rows end as `RTC_ERROR` with a plain
    message; a beat on IN4 that the program is not sending stops the run at `connect()` (new case 7, F17); and
    the check-in gap with the controller armed is kept apart, 0.1 s in the first row's runs (F22). The
    [README](README.md)'s note 11 has the rest.*

    What follows from it:
    - **No call from the layer loop may take more than about 2 s** (F21). Above about 2.4 s the latch clears and
      a person has to press RESET. The supervisor's own waits poll at 0.5 s or faster while armed. A layer's
      load is the one call with no poll in it, and the simulation gives it no time. It sends 84 records to a
      1 kB packet, each acknowledged: up to 1,931 records in 23 packets for a coupon layer, and up to 9,462
      records, 114 kB in 113 packets, for a T3 layer, which is 58 % of the controller's list limit
      ([`checks/layer_upload_size.py`](checks/layer_upload_size.py); the host's own build and check took under
      25 ms a layer on the runner). At 3 to 5 ms a packet over USB, my estimate, that is 0.3 to 0.6 s for the
      largest T3 layer. Not timed: the first dry run on the Pi with the T3 program has to show the longest gap.
      The camera (two captures a layer, no real driver yet), a slow write to the SD card and a closed-loop
      planner are the other calls to watch. The 2 s is the figure my row F3 suggested.
    - **`worst_checkin_gap_s` is 2.0 s in every complete run**, because cooldown and the vent poll every 2.0 s
      (`supervisor.py` lines 890 and 902). It cannot be used to size the 2 s as `host-beat/README.md` suggests
      until those waits poll faster or the figure is kept for the armed part alone (F22).
    - **On the Pico, what the tests cannot run:** the timer, USB and the watchdog. By reading: the edges are made
      in the timer's callback, which checks the lease itself, so a stuck main loop cannot keep the wave going past
      1 s; any freeze leaves a level, and a level is no beat; the watchdog resets a stuck loop in 2 s and the
      program starts silent. `host-beat/README.md` lists the scope checks for the first real Pico.
    - **The wire:** the Pico's ground goes to J4 pin 5. That ground is already joined to the Pi's through the
      scan board (J4 pin 5 and J1's 0 V share X4:32, and the board's logic ground reaches the Pi over USB), so
      this adds a second path and not a new tie. PR 506's wire 851 has no return drawn (W1).
23. **The gate-on limits as PR 556 fixed them (`2fd579e2`, 12:40 UTC)** (added 12:50 UTC). The limits block has a
    new field, `board_gate_max`: the installed board's own time limit, 75.3 ms until someone measures it. Each bed
    gets what its programs need and never more than 0.9 of that, and a bed that is not under it takes no list
    (`GATE_BOARD`). Re-run: the round beds and the T3 bed are all at 67.8 ms with the default block; single marks
    of 300 to 390 ms on the T3 bed, which were accepted, are refused when checked; all 366 T3 layers are refused
    before the purge until the block is written for a board measured with JP2 fitted
    (`checks/after-2fd579e2/gate_on_runs.json`, `refused_layers.json`, `commissioning_lists.json`). The block lives
    in the Pico's flash and the Pico cannot read JP2, so the number has to be kept true by a list: after a board
    swap or a JP2 change, time bring-up step 8 again and write the block again (B-4).

24. **With S2 fixed, one bad status frame ends a build, and nothing counts bad frames** (added 13:02 UTC;
    should-fix as a bench question, F23). This follows from the fix I asked for in F1, and I had not thought it
    through. Since `c201c71d` the firmware's 1 ms poll checks the head's frame whenever the controller is armed,
    in a list or between lists: the fixed bits must be right and the word's two bytes equal. The frame it looks at
    is whichever one the PIO received last (`firmware/pico/main.c` line 158, `ctl.head_raw = pio_sm_get(...)`,
    and line 114). There is no parity check on it, no "bad on N polls running", and no count of frames that fail.
    [`checks/one_bad_status_frame.py`](checks/one_bad_status_frame.py), on the firmware's C core at `2fd579e2`:

    | One frame wrong, for one poll only | Result |
    |---|---|
    | one bit of the status word, during a list (three different bits tried) | `HEAD_STATUS` at once; the list is cut at 1,981 of 86,926 frames; controller disarmed. In the supervisor that ends the build |
    | the same in the pause between two lists, controller armed | `HEAD_STATUS`; the next list is refused |
    | a bit of the frame outside the 16-bit word (its lowest bit, its highest) | nothing; the list runs to its end. So the frame's parity is not looked at |
    | any of these on PR 556 as found (`efac29e0`, mask 0) | nothing: the check was off, which was S2 |

    How often a real frame fails is unknown, and it is the head's side of the board that nobody has seen work:
    a 2003 head with no manual, a status line sampled by a PIO program whose timing is only simulated, and a cable
    that shares a cabinet with stepper drives, a vibrator relay and the laser's supply, all of them busy in the
    pause between layers while the controller is armed. Two ways a frame could fail without anything being wrong
    with the head: a bit error on the line, and a head that does not latch its status once per frame, so that a
    position-acknowledge bit changing between the two copies makes the bytes differ for one frame. The second is
    a guess about a part I cannot read; it would show within seconds of the first jumps. The poll sees one frame
    in a hundred, so a rate that looks harmless on a scope can still end a five-hour build.
    **Smallest fix:** in core 1's loop, where every frame is already read, count the frames that fail the check
    and put the count in the report; and fault only when the frame is bad on three polls running. Three polls is
    3 ms, against the 150 ms this path had before S2's fix and the 75 ms the board's own timer allows. Then the
    head's acceptance test has a number to read: zero failed frames in ten minutes of jumps with the stages and
    the vibrator running (A8).

    **The filter tried on the C core (added 13:45 UTC).** PR 556 put F23 off because the frame count belongs in
    `main.c`, which the runner cannot build. The filter is in `xy2_poll()` in the core, which the runner can
    build. [`checks/status_filter_trial.py`](checks/status_filter_trial.py) changes that function in a temporary
    copy (PR 556's files are untouched) and compares three builds at `213aabbe`. Time is counted in whole
    milliseconds: 100 frames, then one poll. Simulated:

    | The head's frame is wrong... | as PR 556 is | a fault on three polls running | a fault when every poll for 2 ms was bad |
    |---|---|---|---|
    | at one tick, or at two running | `HEAD_STATUS`, list cut | no fault; the list runs to its end | the same |
    | at three ticks running | `HEAD_STATUS` | `HEAD_STATUS` | `HEAD_STATUS` |
    | for good: the head dies | 100 more frames with the gate on (1 ms) | 300 (3 ms) | 300 (3 ms) |
    | while three packets arrive inside one millisecond | `HEAD_STATUS` | **`HEAD_STATUS`** | no fault |
    | at every other tick for a whole list (425 of 850 ticks) | `HEAD_STATUS` at the first | no fault, and nothing reports it | the same |
    | at one tick in the pause between two lists | fault; the next list is refused | no fault; the next list is accepted | the same |
    | at the moment `ARM` is asked for | `NAK HEAD`; accepted when asked again | the same | the same |

    Two things I had not seen when I wrote the fix. **"Three polls" has to be counted in milliseconds, not in
    polls.** `xy2_poll()` runs at the 1 ms tick and again for every USB packet (`xy2_handle_frame()`), so three
    packets arriving together, as in a layer's upload during the pause, are three polls of the same moment
    (the fourth row). And **the filter without the count hides a noisy line altogether** (the fifth row), so the
    count is the half that cannot be left out: it is the only thing that would show such a line. The filter
    costs 2 ms of light when a head really dies: 3 ms in all, against the 75 ms the board's own timer allows.
    `ARM` still decides on one frame; a refusal there comes before any light, and the next request is accepted.

    *State at 14:07 UTC: the count is on PR 556 (`578a8650`, firmware 2.0.4), and the supervisor logs a rise in it
    after each layer. Re-run here on that head: the trial's fifth row now reports 42,500 failed frames of
    92,026. The filter is open. PR 556's README adds that the supervisor's own 0.2 s check of the head acts on
    one frame as well (`scanctl.require_head`), so a filter in the firmware alone would leave that path.
    Confirmed by a run at 14:11 UTC ([`checks/status_filter_supervisor.py`](checks/status_filter_supervisor.py),
    simulated): with the trial's filter in, one wrong frame at one of the supervisor's reads raises no fault in
    the controller, and the supervisor ends the build with `SCANNER_FAULT`. It reads one frame in 20,000 where
    the firmware's poll reads one in 100, so it is the rarer path, but it is still one frame.*

## 5. What I did not check

The PIO programs' timing on real pins, the emulator results in PR 649, and anything about the laser's and the
head's real behavior. The USB stall in 4.6 and the beat gap in 4.3 are reasoning from the code, not measurements.
