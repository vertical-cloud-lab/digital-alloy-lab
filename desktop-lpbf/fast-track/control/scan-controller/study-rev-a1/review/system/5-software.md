# Item 5. Software and firmware against what the board expects

**Answer: the pins, polarities and timing of the real firmware (PR 556) and of the bring-up program (PR 649) match
the board, and a wrong or missing firmware cannot produce light, because the laser is enabled only after the host
has talked to the right firmware. What does not match is the sequence around the board's two latches and its two
heartbeats: S1, S4 and S5, and the smaller items in section 4.**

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

## 5. What I did not check

The PIO programs' timing on real pins, the emulator results in PR 649, and anything about the laser's and the
head's real behavior. The USB stall in 4.6 and the beat gap in 4.3 are reasoning from the code, not measurements.
