# Item 6. People: assembly, wrong plug, test, repair, and a spare board mid-build

**Answer: a person can assemble, plug, test and repair this board without a way to get hurt or to damage the laser
that the installed review has not already listed, with three additions (a BNC, two DE-9s, and four things called
RESET). A spare board cannot be swapped in mid-build: the swap itself is a shutdown of the laser and the head, and
the control program cannot carry a build on after it is restarted. A spare is for between builds, and it is only
interchangeable if six things are done to it beforehand (section 5).**

The installed review covers the box, the cables, hot-plugging and every wrong-plug pairing of the board's own
connectors (`../installed/CABLES.md` sections 5 to 7). I build on it and do not repeat it. Labels are the README's.

## 1. Assembly

| Step | What can go wrong for the machine | Who has it |
|---|---|---|
| The assembler fits the SMD parts and the Pico; the three green headers have undersized holes | a header stands off or tilts, and J1 "comes loose in the box" | the bring-up list, part A (PR 649) |
| JP1 (SERVICE), JP2 (T_MAX) and J9 (RESET) are the same bare 2-pin 2.54 mm header | a shunt meant for JP2 goes on J9: the latch is clocked by RESET's edge (U56 is an edge-clocked flip-flop), so it gets one press and never another, and the gate stays off after the first trip. That fails dark. Or the shunt goes on JP1: the board runs in service mode, where the limits can be rewritten, and nothing refuses to build in it (section 5.2) | **mine**: mark the three on the board's sheet and check them in the swap list below. On a reorder, a different footprint for J9 (a 2-pin JST or a 3.81 mm terminal) ends the mix-up; later |
| Each board gets its own Pico, soldered down | firmware, the limits block and the status mask live on that board, not in the machine | **mine**: section 5 |
| Nothing on the board says which of the five it is | results, measured times and the installed board cannot be matched | the bring-up list numbers them 1-5 with a marker; the firmware could report the Pico's own serial number (section 5) |

## 2. Wrong plug

The board's own plugs: see the installed review's table. Its verdict stands: the three terminal plugs differ in
pitch or pin count, and the one slip that does damage is 24 V on IN4 at the cabinet's terminal X4:30. Beyond the
box:

1. **Anything with a BNC plug fits the laser's MODULATION INPUT (should-fix; procedure and a label).** The bench
   has a signal generator (the bring-up list offers one as the host beat) and will have photodiode and scope leads
   (PR 506's off-cabinet cables). The control plan's own arrival test drives this BNC from a function generator,
   with the beam in the dump (`control/README.md` section 5), so for that test the generator is there on purpose
   and the board's protections are out of the path. With emission enabled, the laser follows whatever is on that BNC, and none of the
   board's protections is in the path. Smallest fix: the gate lead stays on the laser's BNC from the day J3 is
   wired, with a tag ("scan controller only"), and the operating steps say that nothing else is ever plugged
   there with the key on, outside that one arrival test, and that the generator's lead comes off before the next
   emission. S6's first measurement of that input is done with the laser off. Goes to the procedures (PR 505)
   and the laser's arrival sheet.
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
   for the second. Call the board's button something else on the panel and in the prompt, for example "GATE
   PERMIT". Goes to PR 506 and PR 556.
4. **The bring-up program on an installed board** ([item 5](5-software.md) section 3): one line in its README,
   "unplug J3 first". PR 649.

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
| The real firmware with the real host driver | the bring-up program is a different program on the same Pico; S2, S5 and the layer-logged-as-finished fault are all in the real pair | on the bench, with the three switches on J4: arm, run a list, open each switch in turn; then two builds back to back (`checks/second_build.py` does this in simulation) | PR 556's bench list |
| The whole machine before first light | items 2 and 3: each sequence has a time and a "who recovers" that so far are a model | a dry build with J3 unplugged from the laser and a scope on the gate: E-stop, lid, O2 relay, USB out, host killed, Pico restarted, head supply off. Write down what the gate did and what it took to start again | the commissioning plan (PR 500's arrival checks) |
| Daily | a dead axis or a lost data pair (B3) | a small square with the guide beam before each build | the operating steps (PR 505) |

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

### 5.1 Mid-build: not as PR 556 stands; possible on PR 510's supervisor once two fixes are in

**Corrected 11:15 UTC.** This section first said a spare cannot go in mid-build because the program cannot carry a
build on, and that PR 510 "has hold and resume inside one run, not across a restart". The second part was wrong:
PR 510 also takes an ended build up from a state file in a new run (`python -m ftctl resume`,
`Supervisor.run(layers, resume_layer=k)`; the state file is on by default).

1. **The swap is still a shutdown of the board's side.** The rules are: laser key off before J3 is unplugged (what
   the laser does with its gate input open is not stated anywhere), head supply off before J2 (SCANLAB: power off
   before unplugging), 24 V off before J1 (the installed review's rules; its noise report says an accidental live
   J1 does no harm). Then the hood, six lid screws, the plugs, the DB-25's jack screws and the board's screws. My
   estimate is 30 to 60 minutes for someone who has done it before; nobody has. If "24 V off" is done at the
   breaker, the valves and both O2 instruments go off with it, so the box has to be purged again in any case.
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
still runs the MicroPython bring-up program.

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
| Measured times (dwell limit, both watchdogs) | the board's bring-up sheet | a short-running board under a bed's gate-on limit (B1) | no |
| `AOUT` scale | the DAC, its reference and gain resistors | laser power shifts by the parts' tolerance between boards; not measured by any list (section 3) | no |
| Which board it is | nowhere on the board | the build file cannot say which board made a part | the Pico SDK's USB serial port carries the chip's own serial number by default (not checked on a board); the driver does not read it |

**The spare-board list (procedure; should-fix; goes to PR 649's README and the operating steps):**

1. Bring-up parts A to C passed, with the added J2 loop-back and `AOUT` steps, and the sheet filed.
2. The real firmware flashed, and its version and build id written on the sheet.
3. The limits block written for the bed in use, JP1 then removed.
4. The status mask set to the value found on the bench for this head.
5. JP2 as the bed needs, and the dwell time measured in that state.
6. The board's number and the Pico's serial number on the sheet and on the box's label.

**And two host-side checks that make the list hard to skip (later; PR 556):** compare the firmware version, the
limits hash and the Pico's serial number with the machine's configuration at `connect()`, and refuse to arm with
the SERVICE flag set.

## 6. What I did not check

The box's mechanics and the cable fits (the installed review has them), the assembler's process, and PR 505's
procedure drafts, which are in no checkout I have. The 30 to 60 minutes is an estimate. The DE-9 case rests on pin
numbers from data sheets; the laser port's gender and the midpoint's earth are unknown.
