# FT-1 audit Dec 26, 7 of 8: controls and software. Cold findings

Issue 666. Written 2026-12-28, committed at 23:23 UTC (559af7c1) and added to until 23:34 UTC (b67b395d; this line
first gave 23:30 and 23:45, which ran ahead of the clock), **before** opening the earlier reviews (`shop/rubber-duck-dec18.md`,
`assumptions-audit/`, `ablation/`, `study-rev-a1/review/system/`). Nothing here has been compared with them yet; the
comparison and the final ratings go in `README.md` beside this file. Where a design document on a listed branch
already says the same thing, the finding says so.

Report only: nothing outside `audit-dec26/controls/` is changed.

## What was audited, at which commits

| Piece | Branch head used | Moved since the hand-off? |
|---|---|---|
| Design base (PR 294) | 499a3a4 | no |
| Firmware, host driver, supervisor steps for the scan controller (PR 556) | 6b4855a | no |
| Supervisor features: hold, resume, state file, stepper piston, UPS (PR 510) | bda5bdc | no |
| Scan controller board, round 6 (PR 653, `study/scan-controller-rev-a1`) | 43c39a4 | no commit was listed |
| Bring-up (PR 649) | 24ce205 | no |
| Wiring and gas (PR 506) | 2837a3a | no |
| Procedures (PR 505), commissioning marks (PR 508), build modules (PR 562), gas monitoring (PR 517), power and safety (PR 500) | 59cf1d8, c7437d4, 85ab455, 4395741, 7fdcf98 | no |

## How it was checked

`harness/` holds the audit's own rig (its `README.md` says how to rerun it). It runs the repository's code unchanged,
joined the way the machine would join it: the supervisor, the host driver through its own serial link, the beat
feeder, the spare Pico's program, and the firmware's C core compiled for the host. Around them is a model of the scan
board's gate chain that I wrote from `scan-controller/design/spec.md` §3 and §3a (the ARM one-shots, the three
permits, the latch, the gate-on time limit), stepped in 0.5 µs cells, and `ftctl`'s own simulated plant for the gas,
heat, stages, safety relay and laser. It is not the repository's test rig, which models the board's latch in Python at
a 0.1 s step.

What the rig cannot show: anything analog, anything about real USB, the real analyzer, laser or scan head, and
anything the simulated plant gets wrong. Every "simulated" below means this rig.

Runs so far: a three-layer build from power-up to shutdown on PR 556's supervisor and on PR 510 joined with PR 556; a
new board with no limits block; every layer of the four committed scan programs through the firmware's list check
(`harness/out/scan-programs.md`); 44 fault cases (`harness/out/faults-pr556.md`), 8 of them again at the board's
fast and slow timer corners; 14 crash, hold and restart cases (`harness/out/restart.json`).

Two helpers worked beside the rig, each alone and without opening the earlier reviews. One traced every signal
the software reads or drives to a parts list and to a port on the Pi (`parts-ports/`, its own `FINDINGS.md` with
items F1 to F17). The other read the makers' data sheets against what the files say about them (`datasheets/`:
98 claims, 63 agree, 20 disagree, 15 could not be found). Where a finding below rests on their work it says so, and says what I checked myself.

## Findings

Ratings are the hand-off's: **must-fix** could hurt someone, damage the laser or scan head, or the machine can't
work; **should-fix** would cost a week or about $500; everything else is **later**. These are first ratings; each
must-fix and should-fix still gets a second, independent check.

### Must-fix

**C-01. `ftctl` cannot start a build without the exhaust's percent O₂ transmitter (G6), and G6 is on the "later"
list.**
- Place: `budget-35k/decisions.csv:16` (499a3a4): G6 deferred "after first coupons", with "the lid opens after a
  timed air purge". `bom-full/bom-full.csv` row B0493: phase `later`. `control/ftctl/supervisor.py` on every branch
  (PR 294, PR 510, PR 556) reads `o2_pct` and faults when its 4-20 mA loop is dead; it opens the trace cell's sample
  valve only when `o2_pct` is under 1.5 %, and ends the vent when it reads 19.5 %.
- What goes wrong: with no transmitter on the input, a run stops in its first second with `O2_HIGH: o2_pct signal
  lost (4-20 mA loop below 3.6 mA)`. No flag turns the check off, and no timed purge exists in the code. The board's
  permit P1 then never comes either, because the sample valve never opens.
- How I know: measured on the files, and simulated (`harness/out/faults-pr556.md`, case `no_pct_sensor`: fault at 0.26 s, nothing
  purged). PR 505's `procedures/README.md` §4 item 20 said the same on Dec 18; it is still open at these heads.
- Smallest fix: one of two. Buy G6 on Jan 4 (one more Macurco OX-6, about $550 at list, the same part as the room
  monitor). Or give `ftctl` a "no percent sensor" mode: a timed purge before the sample valve opens, and a timed air
  purge before `SAFE_TO_OPEN`. The second costs nothing but takes away the only check on the trace cell (C-06).
- The same holds for the four monitoring thermocouples on the MCC 134 (window, beam tube, box air, stage): the
  first three are MON6 on the "later" list (B0491, B0492) and "stage" has no part on any list, and without them
  the run stops at 0.26 s with `TC_OPEN: thermocouple 'window' open` (simulated, case `no_monitor_tcs`; the parts
  helper found it on PR 510's simulator, `parts-ports/FINDINGS.md` F2). The thermocouples are cheap; the software
  has no switch for them either.
- Who: Sterling decides; the control software thread (PR 510 / PR 556) if it is the software. By: Jan 4 if bought.

**C-02. The host beat that the board's permit needs has no parts and no wire.**
- Place: `control/scan-controller/design/spec.md` §3a (IN4, permit P2); `control/xy2-100/host-beat/` on PR 556
  (a second Raspberry Pi Pico running `main.py`, its GP15 to J4-4 and its ground to J4-5). PR 556's
  `xy2-100/README.md:514` asks the purchase list for "one more Pico and a USB lead for the beat; a USB hub (the beat
  is the sixth USB serial device on four ports)". No parts list at any head has a USB hub, and the base list
  (499a3a4) has no Pico at all; PR 556's own list has three bare Pico 2 boards "for firmware bring-up". PR 506's
  wire for IN4 starts at "open" (`parts-ports/board-connections.md`, question 4).
- What goes wrong: with no beat the permit latch cannot be set, and the laser's gate never passes the board. The
  supervisor says so before the purge, so nothing is wasted, but nothing marks.
- How I know: measured on the files (my own search of every branch's `bom-full.csv`, `budget-35k/*.csv`,
  `parts.csv` and `shop/order-now.md` for a Pico, a hub and a second RESET button), and the helper's table.
- Smallest fix: add to the Jan 4 list one Pico (or name one of PR 556's three), a micro-USB lead, a powered USB hub,
  and two wires (signal and return) on PR 506's wire list.
- Who: Sterling (list), the wiring thread (PR 506). By: Jan 4.

**C-03. None of the four committed scan programs is accepted by the scan controller as the supervisor hands it
over.**
- Place: `process/out/*.npz` (the same four files on every branch), against `control/xy2-100/firmware/core/
  xy2_core.c` `xy2_check_list` and `control/ftctl/hw/xy2.py` `check_list` (PR 556, 6b4855a).
- What goes wrong:

  | Program | Refused | Why |
  |---|---|---|
  | `build_first_coupons_15mm` (Ø40 bed) | 298 of 500 layers (216 if the hatch is not turned) | `RUN_SLOW` 294: hatch ends of about 20 µm lit for about 270 µs; `MARK_SHORT` 4. With the driver's sky-writing on: 8, all zero-length marks |
  | `build_t3_three_bars_11mm` (T3 bed) | 366 of 366 | `GATE_LONG` 215, `RUN_SLOW` 133, `MARK_SHORT` 18. Its 292.7 ms contours also miss the limit by 1.5 ms on a board whose JP2 time is at the short end (323.6 ms × 0.9 = 291.2 ms) |
  | `rung1_bare_plate` | whole program | `POWER`: lines at up to 400 W; the limits block caps power at 300 W |
  | `rung2_single_tracks` | whole program | `POWER`: tracks at up to 355 W, same cap |

  The supervisor stops such a program at the recipe check, before the purge. So the first-light ladder (rungs 1 and
  2) and the first build cannot run on this controller as committed. The RTC4 card that would have run them is
  deferred.
- How I know: measured two ways that agree on every layer: the driver's Python rules and the firmware's own C walk
  (`harness/scan_programs.py`, `harness/out/scan-programs.md`). A third count uses neither: it reads the programs'
  own arrays and applies the rules as `PROTOCOL.md` states them, with plain geometry
  (`harness/scan_programs_by_hand.py`). For the hatch as committed it gives the same 216 of 500 and 366 of 366,
  766 coupon marks between 4.5 and 26.9 µm long under the 100 mm/s floor, and 4 rung-1 and 10 rung-2 lines above
  300 W. A full build on the rig stops at the same check
  (`harness/out/full-coupons-pr556.json`). PR 556's `xy2-100/README.md` §5.3 states the coupon and T3 counts; I did
  not find the two rungs' power refusal written anywhere.
- Smallest fix: regenerate the programs for this controller: drop or merge hatch vectors under the speed floor's
  length, cap rungs 1 and 2 at 300 W (or decide the ceiling with IPG's answer on back reflection and write the limits
  block to match), and add the firmware's check to the program generator so a new program is tested when it is made.
- Who: the process thread (the scan program generator) with PR 556. By: before first light (S2 / FT-0). It does not
  touch the Jan 4 orders or machining.

**C-04. No command runs the real machine, and no branch holds the control software as it would run.**
- Place: `control/ftctl/__main__.py` on every branch has `simulate`, `envelope`, `info`, `study-dwell`, `plot`,
  `interlock`, `lasers` (and `resume` on PR 510, which calls `cmd_simulate`). `Machine(` is built only in
  `ftctl/hw/sim.py` (PR 294 :565, PR 556 :569, PR 510 :796, PR 562 :573, PR 508 :552). PR 556's
  `host-beat/README.md:109` says "No command builds a real machine on this controller yet". PR 510 and PR 556 both
  change `supervisor.py`, `logger.py` and `hw/sim.py` and conflict there (five conflicts); the only join is a script
  in PR 556's tests.
- What goes wrong: the laser, scan head, analyzer and stage arrive Dec 28. None can be driven by `ftctl` on the bench
  until someone writes the start-up code that builds the machine from the real drivers (`ipg.py` or `ylr_ac.py`,
  `xy2.py` with its beat, `zaber.py`, PR 510's stepper piston, the Pi's I/O node) and picks the serial ports. That
  code has never run, even against the fakes. Camera capture and the PicoScope acquisition are also not written
  (`control/README.md` §11).
- How I know: measured on the files.
- Smallest fix: merge PR 510 and PR 556 (the join in PR 556's script runs clean on my rig, see "Found fine"), then
  add one `run` command that builds the machine from a ports file, with a dry-run mode against the fakes.
- Who: the control software thread. By: before the first device is powered from `ftctl` (mid-January by the plan's
  dates); it does not touch the Jan 4 orders.

**C-14. Two of the Pi's inputs are on the analog HAT's own Reset and IRQ pins.**
- Place: `control/ftctl/hw/pinode.py` `IN_PINS` on every branch (499a3a4, PR 556, PR 510): `LASER_EMISSION` on
  GPIO 16 and `LIMIT_OK` on GPIO 20. The file's header says the HATs use "GPIO 8-11, 12, 13 and 26", which the map
  avoids. PR 506's wire list brings field wires to both pins, each with a pull-up to 3.3 V
  (`parts-ports/FINDINGS.md` F1 has the lines).
- What goes wrong: the MCC 128, which reads the three 4-20 mA oxygen signals, also uses GPIO 16 as its reset line
  and GPIO 20 as its interrupt line. A field signal pulled high on GPIO 16 can hold the HAT's processor in reset,
  and the HAT drives GPIO 20 itself. The likely result is no analog readings whenever the laser is not emitting,
  so `ftctl` stops on "signal lost", and a `LIMIT_OK` input that reads whatever the HAT is doing. It fails toward
  not running. The effect is not bench-tested; the clash is certain.
- How I know: the maker's library, which I read myself (`mccdaq/daqhats`, `lib/mcc128.c`: `#define RESET_GPIO 16`,
  `#define IRQ_GPIO 20`, and the routine that drives GPIO 16 high for 1 ms to reset the board), and, from the parts
  helper, MCC's electrical specification for the MCC 128 ("GPIO 16, 20 (Reset, IRQ)"). The MCC 134 does not use them.
- Smallest fix: move the two inputs to free pins (GPIO 5 and 6 belong to options that are not being bought), in
  `IN_PINS`, the io-list and PR 506's two wires, before the input board is built. Then try it with the HAT on.
- Who: the control software thread and the wiring thread (PR 506). By: before the Pi's input board is wired; it
  does not touch the Jan 4 order.

### Should-fix

**C-05. The station has no PERMIT RESET button, and with the controller's lid on nothing else can set the latch.**
- Place: board header J9 (PR 653 round 6); `control/ftctl/scanctl.py` (PR 556) prompts the operator to press it at
  every arm and after every permit drop. The only RESET button on any list is the safety relay's (B0434). PR 556's
  `xy2-100/README.md:514` asks for it; no list or wiring page has it.
- What goes wrong: each build needs the controller's box opened to press SW2 on the board, next to the laser gate
  wiring. Smallest fix: a second momentary button, its contact block and a two-core lead on the Jan 4 list, and a
  line in PR 506's wire list. Who: Sterling, the wiring thread. By: Jan 4.

**C-06. A frozen trace O₂ reading or a stuck sample valve is not seen during a build.**
- Place: `control/ftctl/supervisor.py` (PR 556, PR 510): during the build only `o2_ppm` is judged; `o2_pct` is used
  at the purge, when the sample valve opens, and at the vent. The board's IN2 reads the valve's coil, not the valve.
- What goes wrong, simulated on an 80-layer build with an air leak starting at layer 3:

  | Case | With every sensor working | Trace analyzer frozen at its reading | Sample valve stuck shut, coil powered |
  |---|---|---|---|
  | 0.25 L/min leak | held at 1,003 ppm, build ended after 13 layers | all 80 layers scanned, true O₂ up to 2,054 ppm | all 80 scanned, 2,054 ppm |
  | 3 L/min leak | ended after 4 layers | all 80 layers scanned, true O₂ up to **2.1 %** | (same as frozen) |

  The percent sensor read 2.1 % throughout and nothing acted on it. The data sheet helper adds that a trace cell with
  no output looks like pure argon to the analyzer's alarm relay (`datasheets/CLAIMS.md` §1.1, to be confirmed).
- How I know: simulated (`harness/out/faults-pr556.json`, cases `analyzer_frozen_leak_*`,
  `trace_valve_stuck_mid_leak`, against `leak_only` and `leak_big_only`), and measured on the files: in
  `supervisor.py` (PR 556) `o2_pct` is read at the purge (line 482), at the vent (909 to 912) and for a lost
  signal (291); while scanning only `o2_ppm` is compared with a limit (330, 585 to 597).
- Why it matters more here: the first powder is AlSi10Mg, and the trace cell is a used one. The maker's manual says
  "When there is no oxygen present, the output from the sensor is zero" and describes no alarm for an open or
  spent cell, so a cell that dies reads as pure argon to the alarm relay (IN1) and as 0 ppm to `ftctl`
  (`datasheets/CLAIMS.md` §1.1; I read the same pages). `ftctl` does catch a cell that reads too low when its
  sample valve first opens (simulated, `trace_valve_stuck_start_cell_low`), but that check also leans on `o2_pct`.
- Smallest fix: in the supervisor's poll while scanning, fault when `o2_pct` is above a floor its resolution allows
  (0.5 %, say), and when the trace reading has not changed at all for some minutes. Needs G6 (C-01).
- Who: the control software thread. By: before the first build with powder.

**C-07. Started again after a crash, PR 556's supervisor begins at layer 0 with the piston at the build start.**
- What goes wrong: simulated: killed in the third layer and started again, it purged, homed, scanned layers 0, 1 and
  2 a second time, and moved the recoater four times with the last scanned surface 0.06 mm above the blade's plane.
  From layer 300 that would be 9 mm. PR 510's resume from the state file does the right thing (it restarted at the
  interrupted layer with the piston at that layer's height, in every case I ran), but PR 510 is not joined (C-04).
- How I know: simulated (`harness/out/restart.json`: `pr556_kill_mid_rerun`, `joined_kill_mid_resume`).
- Smallest fix: the merge in C-04. Who: the control software thread. By: before the first build.

**C-15. Nothing on the Jan 4 list lets the Pi read its ten 24 V inputs** (from the parts helper,
`parts-ports/FINDINGS.md` F3; confirmed by me on the files: `control/io-list.csv` row P-04 is "part to choose",
PR 506's `wiring/README.md` §2.2 says "The board was the error" and designs the opto board W28, and
`shop/out/jan4.csv` has only the Modbus board as a conditional reorder). The 16-input board that was bought (B0369) is an
RS-485 Modbus board that no code reads; `pinode.py` reads the inputs as Pi pins; the opto board PR 506 designed to
replace it is on that branch's list only. With every input reading "off" the supervisor stops at its first poll.
Smallest fix: PR 506's opto-board parts on the Jan 4 list (a few tens of dollars). Who: Sterling, the wiring thread.
By: Jan 4.

**C-16. The parts helper's other should-fix items** (`parts-ports/FINDINGS.md`), each confirmed by me on the
files named there:
- The scan controller's status cable is 11.4 mm (PR 506 `wiring/out/field-cables.csv:27`, with an M20 gland)
  against the enclosure's M16 EMC gland that clamps 4.5 to 9 mm in a 16.3 mm hole
  (`scan-controller/enclosure/out/enclosure_bom.csv`, the same on PR 653). Settle it before the hood is cut (F5).
- PR 506's wiring purchases have not reached the Jan 4 list: by part number, 23 of its 31 "now" rows are not in
  `shop/out/jan4.csv` (my count; the helper's is 24, and some have an equivalent under another number). They
  include the Pi's input board, the X4 terminal blocks the scan controller's wires land on, and the control cable
  (F6).
- The laser's status pins and the J3 lead wait on the unboxing, and the board's 12 V gate must not be plugged in
  before the laser's modulation input is measured. The files already say so (F8).
- The beam dump's flow switch is to be "wired to a spare input of C3's 16-input board" (`shop/out/jan4.csv`
  line 210), a board no code reads, and `ftctl` has no input name for it. Smallest fix: put the switch in series
  with the WATER_OK string (F9).

**C-19. The ±15 V supplies picked for the scan head are rated at 12 times the ripple SCANLAB asks for.** They are
not bought yet. `parts.csv` row L6 picks two Mean Well HDR-150-15: 120 mV peak to peak at most (Mean Well's
specification). SCANLAB's manual for the same head family: "The residual ripple of the power source should not
exceed 10 mV pp" and "Only use a power supply with soft start" (hurrySCAN 10 manual, Rev. 2.6 e, p. 23; the 2003
hurrySCAN 25's own manual was not found). What goes wrong: position noise in the tracks; nothing is damaged. I
read both documents after the data-sheet helper did (`datasheets/CLAIMS.md` §4.1). Smallest fix: decide before
Jan 4 between a low-ripple (linear) pair and the HDR pair with an LC filter on each rail, and scope the rails at
the head's connector before the head is plugged in. Also set each supply with the head unplugged: the trimmer
reaches 18 V and the head's limit is 16.5 V. Who: Sterling; this belongs with the power audit. By: Jan 4.

### Later

- **C-08. When the control program dies, nothing ends the state it leaves.** Simulated (`kill_mid_hold`, 15 minutes
  on): the laser stays with emission enabled (the gate is blocked by the board within 219 ms), the argon keeps
  flowing at the build flow (about 27 L/min in the plant model), the heaters stay on unless the Pi's I/O node is a
  separate process whose 5 s watchdog drops them, and nothing tells a person. For the procedures: a crash needs
  someone at the machine.
- **C-09. One 50 ms opening of the analyzer's relay, a 3 s USB dropout on the beat Pico, or one supervisor call
  longer than about 2.4 s ends the build on PR 556 alone.** With PR 510's hold enabled (it is off by default) the
  same cases held and resumed to completion on the joined copy, with a person pressing RESET each time.
- **C-10. The scan head's status is first required at arming, after the purge and the heat-up** (17 minutes and
  about 450 L of argon in the plant model). A head with its 15 V supplies off could be refused before the purge.
- **C-11. A frozen plate thermocouple is noticed only by the 4 h cool-down timeout** (the CN708 limit still trips
  on a real over-temperature: `LIMIT_TRIPPED` 58 s after an SSR failed shorted, simulated).
- **C-12. A vent valve stuck shut, or an argon valve stuck open, at the end of a build is reported after 3 h**; the
  stuck-open case used about 5,500 L of argon by then (simulated).
- **C-13. Loss of argon flow during a build is not detected** unless the O₂ rises (simulated: valve stuck shut for
  the last 12 minutes of 80 layers, O₂ reached 857 ppm, no fault, no cross-flow over the bed). For the gas audit.
- **C-17. After the scan board's USB device goes away and comes back, the running program cannot use it again.**
  The driver opens its port once and never reopens it (`ftctl/hw/xy2.py` `open()`). Simulated on the joined copy
  with hold enabled: a pulled-and-replaced cable, or a watchdog restart of the board, went to HELD, the resume
  failed twice on the dead port, and the build ended with `RTC_ERROR`. Starting the program again resumed from the
  state file at the interrupted layer and finished, so the cost is a restart, a purge and a heat-up.
- **C-20. The trace analyzer's settings that the software and the board assume are not written down as bench
  steps.** From the maker's manual, read by the helper and by me (`datasheets/CLAIMS.md` §1.2, §1.3): a
  three-range analyzer changes range by itself and its 4-20 mA is full scale on whichever range is in use
  ("the interface device cannot distinguish which range is in use"), while `pinode.py:37` reads one fixed 0 to
  10,000 ppm scale; and the relays' fail-safe switches (SW6, 1 to 4) are OFF from the factory, so an unpowered
  analyzer can look like "O2 OK" to IN1 unless the switch is set and the right contact is wired. `ftctl` itself
  catches a dead analyzer by its 4-20 mA (simulated). Fix: on arrival read the range code, lock the range or set
  the scale to match, set SW6, and write the terminal numbers on PR 506's wiring page.
- **C-21. The default field scale uses 0.35 rad for a head whose data sheet gives 0.26 and 0.40 rad**
  (`ftctl/config.py:254`; SCANLAB's hurrySCAN data sheet, type table, 25 mm column, read by me). Until K is
  measured with the guide beam, lengths and the firmware's bed limits may be about 20 % off. PR 556's bench
  steps already measure it before any powered beam.
- **C-22. The laser fault mask includes status bit 6**, "module disconnected" in the 2012 guide and "reserved"
  in the April 2015 guide (`datasheets/CLAIMS.md` §3.1, not re-read by me). If the 2015 unit sets it, every poll
  raises `LASER_FAULT`; read `STA` on arrival and adjust the mask.
- **C-18. Smaller items from the parts helper** (`parts-ports/FINDINGS.md` F10 to F17): the Pi's boot settings are
  written nowhere as a list; the 250 ohm shunts for the 4-20 mA inputs, the Pi's power pigtail and a clock battery
  are on no list; GPIO 4 and 6 are pulled up at reset; the IN4 terminal sits between 24 V terminals and needs a
  label; stale "PC" wording.

## Found fine (simulated on the joined rig)

- A build of layers the controller accepts runs from power-up to shutdown: purge, heat, home, SAFETY RESET, LASER
  START, the board's RESET, 6 or 80 layers, cool-down, vent. All the gate time asked for came out (18.176 s of
  18.176 s over 6 layers), the longest single gate was 50.24 ms against the board's shortest limit of 75.3 ms.
- A new board (no limits block in flash) is refused in the first second with a message that names the bench step.
- The join of PR 510 with PR 556 (PR 556's `tests/pr510_join.py`) runs builds, holds and resumes: a kill in a layer,
  a kill between layers, the Pi losing power, the lid opened, the relay chattering, the beat lost and the loop hung
  each ended with the remaining layers done after a resume, the interrupted layer redone at its own height.
- Time from a cause to the board's gate output going low for the last time:

  | Cause | Fast timers | Nominal | Slow timers | Path |
  |---|---|---|---|---|
  | Lid opened or E-stop (IN3 falls) | 0.5 ms | 0.5 ms | 0.5 ms | firmware's 1 ms poll |
  | Analyzer relay opens (IN1) | 0.5 ms | 0.5 ms | 0.5 ms | the latch, in hardware |
  | Board's frame generator stops | 0.5 ms | 0.5 ms | 0.5 ms | SYNC one-shot |
  | Board's other core stops | 2.8 ms | 3.2 ms | 5.6 ms | heartbeat one-shot; the chip restarts at 100 ms |
  | Scan board's USB pulled, or the program killed | 219 ms | 219 ms | 219 ms | firmware's 250 ms host watchdog |
  | Beat Pico's USB pulled | 150 ms | 238 ms | 322 ms | permit P2's window |
  | Supervisor's loop hung | 2.32 s | 2.41 s | 2.49 s | beat withheld after 2 s, lease 0.4 s, P2's window |

  These are the board's times only. They leave out the safety relay's own response before IN3 falls, the DMA queue
  (0.64 ms) and the opto delays. None of them is the safety function: the interlock chain to the laser does not pass
  through the board. For the Laser Safety Officer's numbers sheet (`day0/lso-numbers.md:23-25`: 1 ms, 20 ms and
  100 ms rows), the short figures can only describe the gate path, which is not rated. The rated path is the
  safety relay plus the laser's own interlock response, up to 515 ms (PR 500 `install/safety-pl.md:280`), which
  at 400 W is 206 J on a stationary spot, not 8 J.
- The 44 fault cases end the same way on PR 510 joined with PR 556 (hold off, its default) as on PR 556 alone
  (`harness/out/faults-joined.md`).
- The laser's control mode is checked before emission and while armed (`scanctl.py:193`, `ipg.py`
  `ylr_mode_faults`): modulation enabled, and power taken from the analog input, so a laser left on its stored
  set point is refused. It rests on the status bits of IPG's general guide, since no document for the EOS unit
  was found.
- A lid opened with the board's IN3 shorted closed: the gate ran on for 272 ms until the supervisor's own SAFETY_OK
  input stopped the list. The laser's interlock loops had already opened in that case.
- The analyzer losing power, the scan head losing its supplies, the board losing its laser-side supply, the percent
  sensor frozen, and the relay welded closed with a leak were all caught.

## Not checked yet

PR 649's bring-up kit against round 6, and the commissioning lists of PR 508 against the board's gate-on limit
(PR 505's README item 21 says they are too long): two helpers are on these, working cold. The comparison with the
earlier reviews. For the other audits: the safety relay and the room monitor ask for a Class 2 supply and a
protective device and sit unfused on the 10 A rail (`datasheets/CLAIMS.md` §2.1, §8.2); the head supply's 0 V is
not bonded to PE in PR 506's wiring (§4.3); argon keeps flowing after the program dies (C-08).
