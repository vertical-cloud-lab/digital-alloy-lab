# Item 6. People: assembly, wrong plug, test, repair, and a spare board mid-build

**Answer: a person can assemble, plug, test and repair this board without a way to get hurt or to damage the laser
that the installed review has not already listed, with three additions (a BNC, two DE-9s, and four things called
RESET). A spare board cannot be swapped in with the build running on: PR 505's lockout draft makes any work on
the board or its cables a lockout of the cabinet with the argon bled, so the Pi, the purge and the heat go with
it. PR 510's take-up could carry such a build on afterwards, once two fixes are in and the LSO allows it
(section 5.1). A spare is only interchangeable if six things are done to it beforehand (section 5.2).**

**Corrected 11:39 UTC.** I wrote this item without PR 505's procedure drafts, and said so at its end. I have now
read their passages on the board. They already had the rule for the laser's BNC (section 2, point 1) and a name
for the board's button (point 3). They add a test plug that defeats P1 on purpose (point 5) and a lockout rule
that changes section 5.1.

The installed review covers the box, the cables, hot-plugging and every wrong-plug pairing of the board's own
connectors (`../installed/CABLES.md` sections 5 to 7). I build on it and do not repeat it. Labels are the README's.

## 1. Assembly

| Step | What can go wrong for the machine | Who has it |
|---|---|---|
| The assembler fits the SMD parts and the Pico; on rev A the three green headers have undersized holes | a header stands off or tilts, and J1 "comes loose in the box" | the bring-up list, part A (PR 649). Round 2 repaired the holes (`ROUNDS.md`, round 1's findings; the layout review's "three connectors' holes"), so this row is for a rev A board only (added 13:24 UTC) |
| JP1 (SERVICE), JP2 (T_MAX) and J9 (RESET) are the same bare 2-pin 2.54 mm header | a shunt meant for JP2 goes on J9: the latch is clocked by RESET's edge (U56 is an edge-clocked flip-flop), so it gets one press and never another, and the gate stays off after the first trip. That fails dark. Or the shunt goes on JP1: the board runs in service mode, where the limits can be rewritten, and nothing refuses to build in it (section 5.2) | **mine**: mark the three on the board's sheet and check them in the swap list below. On a reorder, a different footprint for J9 (a 2-pin JST or a 3.81 mm terminal) ends the mix-up; later. Round 4 keeps J9 and the three like headers, and its silkscreen names the two jumpers and J9's pins (`ROUNDS.md`, round 4, change 4), which makes the slip less likely on that board (added 14:10 UTC) |
| Each board gets its own Pico, soldered down | firmware, the limits block and the status mask live on that board, not in the machine | **mine**: section 5 |
| Nothing on the board says which of the five it is | results, measured times and the installed board cannot be matched | the bring-up list numbers them 1-5 with a marker; the firmware could report the Pico's own serial number (section 5) |

## 2. Wrong plug

The board's own plugs: see the installed review's table. Its verdict stands: the three terminal plugs differ in
pitch or pin count, and the one slip that does damage is 24 V on IN4 at the cabinet's terminal X4:30. Round 4's
silkscreen prints "5 V max" at IN4 and the pin names at J1, J3 and J4 (added 14:10 UTC; each name stands at the pad
with that net, and IN1 to IN4 are the wiring plan's own names for those cores' far ends:
[`checks/drop_in_board_files.py`](checks/drop_in_board_files.py), added 14:20 UTC); the slip itself is at the
cabinet's terminal, where only the wiring plan's label helps. Beyond the box:

1. **Anything with a BNC plug fits the laser's MODULATION INPUT (should-fix; procedure and a label).** The bench
   has a signal generator (the bring-up list offers one as the host beat) and will have photodiode and scope leads
   (PR 506's off-cabinet cables). The control plan's own arrival test drives this BNC from a function generator,
   with the beam in the dump (`control/README.md` section 5), so for that test the generator is there on purpose
   and the board's protections are out of the path. With emission enabled, the laser follows whatever is on that BNC, and none of the
   board's protections is in the path. **PR 505 already has the rule** (read 11:30 UTC): "Never a function
   generator, a jumper or a wire on the laser's modulation input" (`06d-alignment.md` rule 12), and its finding
   26 rules out the control plan's generator test. What is left of mine: the gate lead stays on the laser's BNC
   from the day J3 is wired, with a tag ("scan controller only"), and S6's first measurement of that input is
   done with the laser off. Goes to PR 506 (the tag) and the control README (the test).
2. **Two DE-9s near each other carry ±15 V and RS-232 (should-fix; a label, or a keyed lead).** The head's POWER IN
   is a DE-9 male, so its lead ends in a female plug carrying +15 V, 0 V and −15 V from supplies rated 8.55 A
   (data sheet). The laser's RS-232 port and the USB serial adapter's plug are DE-9s too, and the laser port's
   gender is unknown. Where the head's lead fits, it puts +15 V on the serial port's ground pin (pin 5) and
   −15 V on pins 1, 2 and 6. Whether current then flows depends on the ±15 V midpoint's earth bond, which is not
   decided. The installed review checked the DE-9 against the DB-25 only. How sure: medium (pin numbers from
   SCANLAB's current sheet; no part on the bench). Smallest fix: tag both leads at the plug, and route the head's
   power lead so that it cannot reach the laser's rear panel. Goes to PR 506.
3. **Four things are called RESET** (later; labels and wording). The board's RESET (SW2 and J9) sets the gate
   permit. SAFETY RESET on the station resets the safety relay. The laser has a RESET connector whose function is
   unknown. The firmware has a `RESET_FAULT` command. S4's fix adds a prompt for the first, right after a prompt
   for the second. PR 505's drafts already call the board's button PERMIT RESET: use that name on the panel and in
   the prompt (corrected 11:39 UTC: I had proposed a new name). Goes to PR 506 and PR 556.
4. **The bring-up program on an installed board** ([item 5](5-software.md) section 3): one line in its README,
   "unplug J3 first". PR 649.
5. **A plug made to defeat P1 (should-fix; a program check; added 11:39 UTC).** PR 505's alignment draft plans a
   test plug on IN1 and IN2, labeled "P1 BYPASS: commissioning only", for closed-box tasks before the gas system
   exists. It goes in and comes out under lockout, and every row of the alignment log says whether it was in
   (`06d-alignment.md` rule 12; question LSO-L4; the plug is not built). That plan is theirs, and it is sound:
   P1 guards the part and the powder's atmosphere, not people. Its weak point is the one they mark themselves:
   before a build someone has to see that the plug is out, and "`ftctl` doesn't show the board's permits yet".
   With the plug left in, the board never drops the gate for O2 or the valve, and the supervisor's own O2
   reading is all that is left. Smallest fix: the controller's status already carries both inputs (`FL_O2_OK`
   and `FL_VALVE_OPEN`; verified in `ftctl/hw/xy2.py`, PR 556). At `connect()` the supervisor has just shut the
   sample valve, so "valve open" from the board means the plug is in, an input is shorted or J4 is miswired:
   refuse to go on, unless the run declares the plug. Goes to PR 556 (F16 in [item 7](7-changes.md)).
6. **A beat source made to run by itself (should-fix; a label and a program check; added 12:09 UTC).** PR 649's
   bring-up kit has a second Pico that sends the host beat for as long as it has power (`host_beat.py`: "Run this
   on a SECOND Pico"). It is the right tool on the bench and for the head's first test. Wired into the machine,
   because the real adapter is not bought yet (S1), it makes P2 true with no control program running, and nothing
   would show it: the HOST LED is lit either way. Label it "BENCH BEAT, never in the machine" (A9), and have the
   program refuse at `connect()` if the board already reports a beat before the program has sent one (F17).
   *State at 13:34 UTC: the program now does (PR 556, `6a848ab6`; `checks/host_beat_chain.py`, case 7). The
   label is still worth having: the refusal comes at the start of a run, after the board is back in the machine.*

## 3. Test

What the bring-up list (PR 649) proves on each board, with no laser and J2 unplugged: the solder joints it can
see, the gate's level into a 2.0 kΩ load, the frame and firmware watchdogs, permits P1 and P2, the latch, the
dwell limit with JP2 open, and that a Pico held in reset gives no gate. Its own part D says what it cannot find.

What no list tests yet, and the machine needs (each **mine**; each should-fix as a test to add, none a board
change):

| Not tested | Why it matters | Smallest test | Goes to |
|---|---|---|---|
| J2: the four RS-422 drivers, the STATUS receiver, the head-side 5 V | the first thing plugged into them is a used head with no manual; a dead driver channel is the "lost data pair" case that nothing in the machine sees ([item 3](3-beam-stopped.md), B3) | a DB-25 loop-back plug: CHAN1 (16, 3) to STATUS (19, 6). The Pico then reads back the X words it sends. Move the two wires to CHAN2, CLOCK and SYNC in turn, or look at those with the scope | PR 649 |
| J3 pins 3-4: the DAC, `AOUT` and its clamp | the laser's power set point; the clamp is the only protection that does not pass through the gate (S3) | a meter on J3 3-4: 0 V, 5 V and 10 V commanded; then stop the frames and read under 0.2 V | PR 649 |
| The dwell limit with JP2 fitted | the T3 bed needs it (B1) | step 8 again with the shunt on | PR 649 |
| The dwell timer under a build's gate train (added 11:47 UTC) | a layer is hundreds of gates with gaps under 1 ms, and the timer's capacitor is 10 to 43 times the largest the maker characterizes ([item 3](3-beam-stopped.md), B4) | a minute of 40 ms on, 0.6 ms off: no trip; then step 8's long gate still trips | PR 649 |
| The real firmware with the real host driver | the bring-up program is a different program on the same Pico; S2, S5 and the layer-logged-as-finished fault are all in the real pair | on the bench, with the three switches on J4: arm, run a list, open each switch in turn; then two builds back to back (`checks/second_build.py` does this in simulation) | PR 556's bench list |
| The whole machine before first light | items 2 and 3: each sequence has a time and a "who recovers" that so far are a model | a dry build with J3 unplugged from the laser and a scope on the gate: E-stop, lid, O2 relay, USB out, host killed, Pico restarted, head supply off. Write down what the gate did and what it took to start again | the commissioning plan (PR 500's arrival checks) |
| After any work on the board, the head or J2's cable | a dead axis or a lost data pair (B3) | PR 505's task A4 already does this: the guide-beam squares and grid, with the box open. I first proposed it before every build (corrected 11:39 UTC): that needs the lid open each time, and a guide-beam command, which no program has (the laser driver has `guide()`; nothing calls it) | PR 505's `06d-alignment.md` task A4; a guide-beam command for PR 556 |

## 4. Repair

- **A repaired board starts again at part A of the bring-up list.** The list says so, and it is right: 291 vias sit
  in pads, so rework can open a joint next to the one that was fixed.
- **Flux across a barrier.** The board has three isolated sides. After rework near the optocouplers, the digital
  isolators or the DC-DC converters, clean the gap. A leaky barrier does not show in any bring-up step. Later.
- **Do not repair in the box.** The box's floor screws are under the board and the hood does not slide back over
  the clamped cables (installed review), so a repair in place means working on a live cabinet's field wiring.
  Swap the board and repair on the bench.
- **A fuse that blows.** F1 is a soldered 1206 fuse. A board whose F1 has opened is a board with a fault: it goes
  to the bench, and the spare goes in.

## 5. A spare board

### 5.1 Mid-build: the swap ends the run; PR 510's take-up could carry the build on afterwards

**Corrected 11:15 UTC.** This section first said a spare cannot go in mid-build because the program cannot carry a
build on, and that PR 510 "has hold and resume inside one run, not across a restart". The second part was wrong:
PR 510 also takes an ended build up from a state file in a new run (`python -m ftctl resume`,
`Supervisor.run(layers, resume_layer=k)`; the state file is on by default).

1. **The swap is a lockout, and it ends the run (corrected 11:39 UTC from PR 505's lockout draft).** Its row for
   "the scan controller board: opening its box, the JP1 (SERVICE) and JP2 (longer dwell) jumpers, new firmware,
   its cables, the P1 BYPASS test plug" asks for the key out, the laser's disconnect locked, the argon bled and
   the cabinet locked out, with the LSO told before; afterwards the guide-beam field check (task A4) and the
   chain's proof test (`06f-lockout-tagout.md` section 4). The cabinet takes the Pi, the valves, the heaters and
   both O2 instruments with it, so the program stops and the box goes back to air. I had written this point from
   the installed review's connector-by-connector rules (key off before J3, head supply off before J2, 24 V off
   before J1). Those say what the board survives. The lockout draft says what the person does, and it is the
   stricter of the two. The two documents should say the same thing: for PR 505 and the installed review's
   `CABLES.md` section 6. The work itself is the hood, six lid screws, the plugs, the DB-25's jack screws and the
   board's screws: my estimate is 30 to 60 minutes for someone who has done it before; nobody has.
2. **On PR 556's supervisor the program cannot carry a build on.** `run()` has a `startup=False` switch, but a new
   program start with it fails at once: `INTERNAL_ERROR: transition IDLE -> PLATE_STEP not allowed`
   (`checks/no_startup_run.py`, simulated). With `startup=True` the run goes to the build's start height, not to
   the layer it stopped at.
3. **On PR 510's supervisor it can, in software.** The build ends on the board's fault, the board is swapped, and
   `python -m ftctl resume` takes it up: the key off and on, SAFETY RESET, purge, heat, both stages homed hot, the
   piston to layer k's height, LASER START, and layer k redone from its spread. Joined to PR 556's driver and run
   with a fresh controller in place of the first one ([`checks/hold_resume.py`](checks/hold_resume.py),
   simulated), the take-up **fails as the code stands** (`ARM: NAK PERMIT`: the only RESET press came with the
   sample valve shut) and **completes layers 1 to 3** once the board's RESET is asked for at the end of `arm()`
   (fix F4). On the same board, not swapped, it also needs the controller's fault cleared there (fix F5).
   *State at 13:16 UTC: PR 556's joined test has this case (`9ebcd61a`, "take-up, lid, spare board"). Run from
   here with [`checks/pr556_joined_run.py`](checks/pr556_joined_run.py), it completes layers 1 to 3 on the
   spare with one press of the board's RESET in the take-up, asked for after LASER START. Simulated; the join
   exists only in that test until PR 510 and PR 556 are merged.*
4. **What the simulation does not cover:** the spare has to be ready first (section 5.2: firmware, limits block,
   status mask, JP2, its measured times), the field correction and the DAC's scale are the board's own, and layer
   k is marked again over whatever part of it was already marked. PR 510's own note says to keep held builds out
   of fatigue tests unless the mark is machined away.

**What PR 510 already plans (added 11:24 UTC).** Its `control/recovery.md` section 5 lists "A second scan controller
board" as a spare to hold now ("A30 buys five assembled boards") with a swap time of "10 min: its cables, and its
firmware from the Pi" (its estimate). That is a boxed spare, where only the plugs move; my 30 to 60 minutes is
for changing the board inside the box. Keeping one spare boxed is the simpler plan, and it is theirs. What its one
line leaves out is section 5.2 below: the limits block, the status mask, JP2 and the board's measured times stay
with the board, and "its firmware from the Pi" works without opening the box only for a blank Pico or one that
still runs the MicroPython bring-up program. Under PR 505's lockout row (point 1) the ten minutes sit inside a
cabinet lockout, a new purge and task A4.

**And the LSO has not allowed it yet (added 11:39 UTC).** PR 505's question LSO-O5 asks whether a build may be held
after an interlock opens or must always end; PR 510's hold stays off by default until that is answered.

### 5.2 Between builds: what makes a spare interchangeable

The Pico is soldered to the board, so everything in its flash stays with the board, and everything set by a shunt
or a part's tolerance stays with it too. The host checks one thing today: the protocol number.

| Per-board item | Where it lives | What goes wrong if the spare differs | Can the host see it today? |
|---|---|---|---|
| Firmware build | the Pico's flash | bring-up program still loaded: the run stops at `connect()`, safe. Once the real firmware is on, any later flashing needs the lid off and the BOOTSEL button, with J1 pulled: the board has no reset button and the firmware has no USB reset interface (verified: `firmware/pico/CMakeLists.txt` lines 3 and 19-20). A Pico still on the MicroPython bring-up program can be sent to its bootloader over USB (MicroPython's `machine.bootloader()`; not tried on this board), and a blank one starts there | protocol number only; the version and build id are logged, not compared |
| Limits block (power ceiling, speed floor, gate-on limit per bed) | the Pico's flash; writable only with JP1 fitted | none written: ARM refused. Written for the other bed: lists refused, or a gate-on limit that does not match JP2 (B1) | its hash is logged, not compared |
| Status mask (`status_mask_min`) | the limits block | 0, the default: the head check is off again (S2) | no |
| JP2 (T_MAX) | a shunt on the board | missing on a T3 build: the first contour trips the dwell limit after the purge and heat-up (B1) | no; the Pico cannot read it |
| JP1 (SERVICE) | a shunt | left on after the limits were written: the board stays in service mode | yes, a status flag (`FL_SERVICE`). Neither the firmware's ARM nor the host tests it (verified: a search of `xy2_core.c`, `xy2.py` and `supervisor.py`) |
| Measured times (dwell limit, both watchdogs) | the board's bring-up sheet | a short-running board under a bed's gate-on limit (B1) | no. Since PR 556's `2fd579e2` (Dec 25) the dwell limit is also a number in the limits block (`board_gate_max`), and a bed whose limit is not under it takes no list. It is whatever was written: the Pico still cannot read JP2 or time its own board |
| `AOUT` scale | the DAC, its reference and gain resistors | laser power shifts by the parts' tolerance between boards; not measured by any list (section 3) | no |
| Which board it is | nowhere on the board | the build file cannot say which board made a part | the Pico SDK's USB serial port carries the chip's own serial number by default (not checked on a board); the driver does not read it |

**The spare-board list (procedure; should-fix; goes to PR 649's README and the operating steps):**

1. Bring-up parts A to C passed, with the added J2 loop-back and `AOUT` steps, and the sheet filed.
2. The real firmware flashed, and its version and build id written on the sheet.
3. JP2 as the bed needs, and the dwell time measured in that state (bring-up step 8).
4. The limits block written for the bed in use **from that measured time**, JP1 then removed. Since PR 556's
   `2fd579e2` the block carries the board's time, so this step comes after step 3 and is done again whenever JP2
   is fitted or removed (reordered 12:56 UTC; these were steps 5 and 3).
5. The status mask set to the value found on the bench for this head.
6. The board's number, the Pico's serial number, the measured dwell time and JP2's state on the sheet and on the
   box's label.

**And two host-side checks that make the list hard to skip (later; PR 556):** compare the firmware version, the
limits hash and the Pico's serial number with the machine's configuration at `connect()`, and refuse to arm with
the SERVICE flag set.

## 6. What I did not check

The box's mechanics and the cable fits (the installed review has them), and the assembler's process. Of PR 505's
procedure drafts I read, at 11:30 UTC, the passages that name the board, its permits and its jumpers (P-01,
P-06a to P-06f, the questions and README section 4), not the drafts as a whole. The 30 to 60 minutes is an estimate. The DE-9 case rests on pin
numbers from data sheets; the laser port's gender and the midpoint's earth are unknown.
