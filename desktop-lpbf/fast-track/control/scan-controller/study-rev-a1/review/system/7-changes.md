# Item 7. The changes: on the board, and everywhere else

**Answer: nothing from this review has to go on the board before a reorder. Every finding can be closed in the
wiring, the firmware and host software, the safety documents, the purchases or the procedures, and each board
option below has an off-board fix that the five rev A boards need anyway. I would add none of them to a board
that has just been verified for ordering. One looked worth taking in a later respin, the isolated RESET input.
Round 4 built it and did not keep it (13:37 UTC; section 1 says why), so there is now none.**

I changed nothing outside this folder. For the second group, each row names the file or thread where the change
belongs. Ratings are `ROUNDS.md`'s. "Mine" marks what this review found; where a row builds on another review, it
says so.

**Added 11:39 UTC.** Rows W1, W2, F3, F4, F7, P1 and P2 close gaps that the procedures thread (PR 505) had already
listed on Dec 18, which I read only at 11:30 UTC. The README's table says which part of each is theirs.

## 1. On the board

Simplest first. None is must-fix.

| # | Change | Why (finding) | Rating | Off-board fix that does the same |
|---|---|---|---|---|
| 1 | RESET as a fifth isolated 24 V input like IN1 to IN3, and J9 deleted | Every build needs one press, at the station, at a moment the program chooses (S4). Builds on the installed review's "Where is RESET pressed?" and the gate review's note on J9's bare node | should-fix if respun; not a reason to respin. **Round 4 built it, checked it and did not keep it (13:37 UTC): see the result below** | an optocoupler and a resistor on J9 inside the box, fed over a spare core of the status cable. It has the same limit that round 4 found |
| 2 | IN4: no change | The machine-fit and installed reviews found the 24 V slip at X4:30, and the machine-fit review offers R44 = 4.7 kΩ if the beat turns out to be 24 V. From the machine's side it will not be: nothing at 24 V in the cabinet can toggle at 20 Hz for long, and the source will be a USB logic output (S1). So 470 Ω stays right, and the slip is closed in the wiring | none on the board | a spare terminal between X4:30 and X4:31, and a "5 V max" label (theirs) |
| 3 | U27's supply by solder jumper (`+12V_L` or `+5V_L`), R34 in a 1206 footprint | The laser's gate input is not the one the 12 V was chosen for until someone measures it (S6) | later; decide values after the measurement | a divider in the BNC adapter |
| 4 | C60's value (permit P2's window) | Only if a long dry run shows the host's beat gaps near 160 ms ([item 5](5-software.md) section 4, point 3) | later; a value, not a layout change | real-time priority for the beat thread |
| 5 | A different footprint for J9 than for JP1 and JP2 | A shunt on the wrong header ([item 6](6-people.md)). Change 1 would have removed it; round 4 kept J9, so this stands | later | mark the headers on the board's sheet |

### For round 4's item 6: what the machine needs from the fifth input (added 12:00 UTC)

**Result (added 13:53 UTC): round 4 built this input, checked it, and did not keep it** (`e9d840d3`, 13:37 UTC;
`round4/circuit-checks/README.md`, "Item 6"). Round 4 stays the board with SW2, J9 and a 5-pin J4. The finding
is that run's, simulated twice with independent decks. What follows it into the machine is mine.

- **What it followed.** Points a to d, e (as C80), h and i: pin 6 beside `0V_F`, a 6-pin plug, the optocoupler's
  collector on `BTN_RC` with SW2 kept, J9 removed. No barrier moved, and every board check passed.
- **What it found.** With the station's button held or stuck closed, or its wire on 24 V, a dip of the field
  24 V of 2 ms or more clears the latch and sets it again with nobody pressing. IN1 and IN2 come back first, so
  the button's edge finds the permits true. The same happens when the field 24 V returns after a longer loss
  with the other permits made. Without point e's capacitor it still sets. SW2 and a contact on J9 stay cleared
  in the same case, because their node never releases.
- **My point g was wrong.** Its second line, "held on through a permit drop, it does not set it again", carried
  the welded-button property over from SW2 (`design/spec.md` section 3a) without asking what holds the node
  down. It is true for a drop made by the oxygen relay, the valve or the beat. It is false for a drop made by
  the 24 V that also feeds the button. Round 4's stage deck also replaces my figures in point e: with the
  indicator LED that is fitted, a press takes 1.05 to 1.21 ms at 24 V (theirs), not 0.63 to 0.75 ms.
- **It applies to the off-board route too.** An optocoupler or relay on J9, fed from 24 V through the station's
  button (W2), behaves the same way, as that run notes. So W2 is rewritten below, and S4's line that a welded
  contact "cannot re-arm the gate by itself" holds only for SW2 and a plain contact on J9.
- **What it does to a build** ([`checks/reset_prompt.py`](checks/reset_prompt.py), new cases 5 and 6, on PR 556's
  supervisor at `213aabbe`; simulated, with the latch's behavior taken from round 4's result). When the latch
  clears and sets itself in the pause between two layers, the build goes on and completes with one RESET
  prompt: the program logs that the permit dropped and that "the board's RESET is needed again", then finds
  the permit set, clears the controller's fault and arms. Nobody is asked. The same during a list ends the
  build with the list cut (`O2_HIGH`, "fault PERMIT"), so there a person still decides. `ROUNDS.md` (14:04
  UTC) names the firmware's latched PERMIT fault as the second barrier in this case. Case 5 shows its limit:
  in the pause the program clears that fault itself at its next look, because the permit reads set. It holds
  for a person only once F24 is in (added 14:08 UTC).
- **How much it matters.** It takes a stuck contact and a supply dip together, and nobody's safety runs through
  this latch ([item 4](4-safety-split.md)). What is lost in that case is the latch's whole purpose, a person
  deciding that the gate may come back, and in the pause nothing notices. By `ROUNDS.md`'s definitions that is
  "later" as the documents stand. It becomes must-fix if the Laser Safety Officer's answer to PR 505's
  question LSO-L5 relies on this reset.
- **What I would do, simplest first.** (1) Keep the station's button on 24 V through an optocoupler on J9, and
  make a stuck contact visible: an illuminated button with its lamp on the switched side is lit for as long as
  the contact is closed or its wire is on 24 V. (2) Have the program say so when a permit that dropped is set
  again with no press asked for (F24). (3) Put a resistor across the optocoupler's LED: round 4's sweep found
  that 33 µA registers a press on the most sensitive part, which is a leak of 0.58 MΩ to 24 V. (4) Write the
  limit into the bring-up list in place of point g's second line (B-8). If the reset has to hold with a stuck
  contact, the answer is a plain contact: a button on the box wall wired to J9 (`ROUNDS.md` No. 11), which
  takes the press away from the station, or a contact pair from the station onto J9, which puts a logic node
  on a cable. Round 4's two candidates for a later round (clock the latch on the button's release, or delay
  the latch's D input) are changes to the permit logic that neither the gate review nor I have looked at.
- **For the reorder, one thing gets simpler.** Every round now has the same 5-pin J4. Point h's warning about
  spares that differ at J4 no longer applies, and point i and row P6 fall away.

What follows is as it was written at 12:00, kept for the record.

Sterling's 11:22 UTC request for round 4 (issue 551) takes change 1 as its last item, "RESET as a fifth isolated
24 V input like IN1 to IN3", kept only if the isolation barriers need no change and every check passes. I have not
edited `round4/`. This is what the rest of the machine needs from that input. The numbers are arithmetic from the
board's own values. Point e's times were then checked with a numeric model of my own (12:32 UTC); nothing here is a
SPICE run or a measurement.

| | Point | Why | Source or check |
|---|---|---|---|
| a | The new terminal goes at the end of J4, as pin 6 beside `0V_F`. IN1 to IN4 keep pins 1 to 4 | Its only neighbor is then 0 V, and a stray strand there only stops the button working. Beside IN2, which carries 24 V whenever the sample valve opens, or IN1, a bridged pair would press RESET each time the valve opened or the oxygen reading came good, with nobody there. Beside IN4, a press would put 24 V on the 5 V input and on the USB adapter's pin. Pins 1 to 5 also keep PR 506's wire numbers and the bring-up fixture | `kicad/design.py` lines 349 to 356 (J4's pins and `FIELD_USE`). The 24 V on IN4 case is the machine-fit and installed reviews' finding |
| b | A 6-pin 3.81 mm plug | It still fits no other socket on the board: J3 is 4-pin 3.81 mm, J1 is 2-pin 5.08 mm | `design.py`, footprints of J1, J3 and J4 |
| c | The optocoupler's collector goes on `BTN_RC`, in parallel with SW2, and SW2 stays | PR 649's bring-up list presses SW2 with the lid off in steps 4 to 10. No GPIO is needed: the firmware reads the latch (GP0), not the button | `design.py` lines 427 to 433; `bring-up/CHECKLIST.md` on PR 649 |
| d | J9 not fitted, or deleted | With the station's button on J4, J9 has no use, and an empty footprint cannot take JP1's or JP2's shunt. A shunt left on J9 holds RESET pressed: nothing shows, and no later press works ([item 6](6-people.md)). It also takes the gate review's bare node off the list | `design.py` (J9, JP1 and JP2 share one footprint) |
| e | One capacitor across the new input's two LEDs, after the 4.7 kΩ: the 1 µF 50 V 1206 that is already on the parts list as C61 | This is the only input on J4 where a false "on" does something: at IN1 to IN3 it lasts microseconds and the latch ignores it, and here it clocks the latch. As IN1 to IN3 are drawn, nothing filters in that direction. C64 (100 nF) slows the release, but on a press the optocoupler empties it in 0.04 to 0.14 ms. So 24 V on the wire for 0.03 to 0.13 ms, or 0.1 to 0.5 µC coupled onto it while the button is open, sets the latch whenever P1 and P2 are true. With 1 µF there, the shortest 24 V pulse that sets it is 0.63 to 0.75 ms, and coupled noise has to bring 2.9 to 3.5 µC. A 100 nF there instead gives only 0.09 to 0.19 ms and 0.4 to 0.8 µC | Hand estimates first: 100 nF × 2 V out of C64; a transfer ratio of 50 to 160 % (the spec gives 50 % as the least); about 4 mA at 24 V; 4.7 kΩ × 1 µF × ln(24/21) = 0.63 ms; 1 µF × 3 V. Then `checks/reset_input_filter.py` (12:32 UTC), a time-stepping model of my own, not SPICE: transfer ratio held at 50 or 160 %, one 20 µs lag in the optocoupler, Schmitt threshold 0.8 or 1.5 V. It gives the times and charges in this row and agrees with the hand figures (30 to 100 µs and 0.1 to 0.4 µC without the capacitor; 0.6 ms and 3 µC with it). For the charge, the wire is taken as open at the button, so the charge can leave only through the LEDs. The model leaves out the fall of transfer ratio at low current, so the real part needs a longer pulse than this, not a shorter one |
| f | The terminal's label: "PERMIT RESET 24 V" | PR 505's drafts call the button PERMIT RESET (`06a` step 9, `06d` rule 14, `06e`). SW2 can keep "RESET", as round 4's item 4 has it | PR 505's files |
| g | Three lines in the bring-up list | 24 V on pin 6 sets the latch once with P1 and P2 true; held on through a permit drop, it does not set it again (the welded-button case `design/spec.md` section 3a covers for SW2) **[wrong for a drop made by the 24 V itself: see the result above]**; and it does nothing with P1 or P2 false | for PR 649 |
| h | One pin count of status plug per machine (added 12:09 UTC) | Rev A and round 2 have a 5-pin J4; a round 4 board with this input has 6. A 5-pin plug goes into a 6-pin header in two places, as the installed review's `CABLES.md` shows for the 4-pin plug in today's J4. In the right place it works with no RESET. One pin over, SAFETY_OK's 24 V lands on IN4's 5 V input and the beat's pin on `0V_F`. So if round 2 is ordered now and round 4 later, the spares are not interchangeable at J4, and the swap list has to check the plug. If the first order is round 4, all five boards are alike and this does not arise | `../installed/CABLES.md` line 136; `budget-35k/adds.csv` row A30 (five boards) |
| i | The Jan 4 list's plug for J4 becomes the 6-pin one (added 12:09 UTC) | `shop/jan4-changes/power.csv` lists "MC 1,5/5-ST-3,81", quantity 2, for J4 | PR 294's branch |

**How much a false set would matter.** The latch sets only while P1 and P2 are true, the firmware's own PERMIT
fault stays latched until the host clears it, and people's safety does not run through this board
([item 4](4-safety-split.md)). So a false set cannot hurt anyone. What it takes away is the one thing the button is
for: a person deciding that the gate may come back (PR 505, `06d-alignment.md` rule 14). I rate point a
should-fix, because pin order cannot be changed after the board is made, and point e later, because a capacitor
can be added by hand across the new input's reverse diode.

**Which way, from the machine's side** (written at 12:00; the result above replaces it). Keep the input if it goes in beside U41 to U44 without moving the barrier.
The alternative is the optocoupler or small relay on J9 inside the box (W2). That works and needs no board change,
but it is two hand-made joints on the node that sets the latch. Either way the wiring thread owes the same two
things: the button at the station and one spare core of the status cable. `ROUNDS.md` No. 11 still gives the fix
as "button on the box wall, wired to J9". PR 505's drafts need it at the station: `procedures/README.md` asks for
"a PERMIT RESET outside the board's box (LSO-L5)", and `06e` section 7, finding 3, notes that the `now` station
has no place for it yet. The press comes between two other station presses.

**One more use for round 4's item 3.** The unfitted footprint across `GATE_OUT` at J3 (C79 in `round4/design.py`,
an 0603 from `GATE_OUT` to `GND_L`) can take a resistor as well as a capacitor. If the laser's modulation input
turns out to be a 5 V input (S6: nobody has this unit's interface sheet), R34 as 1 kΩ and 750 Ω in C79's place
give 4.9 V from the 12 V driver, with 49 mW in R34 (arithmetic: 750 Ω beside R35's 10 kΩ is 698 Ω, and
12 V × 698 / 1698; 7 V squared over 1 kΩ). That is two values on parts already placed, against board change 3's
solder jumper. The source resistance becomes about 410 Ω, so it suits only an input that draws well under 1 mA:
one that draws the sibling guide's 6 mA would pull it down to about 2.5 V (arithmetic: 6 mA × 410 Ω, added
13:39 UTC), and a 50 Ω input would get 0.5 V. So it fits a logic-level input that 12 V would damage, and nothing
else; the measurement in S6's fix says which input it is. This is a use for a footprint that is already there,
not a request.

**Considered and not proposed**, because each adds parts for something the machine already covers or that a
procedure covers better:

| Idea | Why not |
|---|---|
| SAFETY_OK (IN3) in the hardware permit | The firmware already drops the gate within its 1 ms poll, and a hung firmware loses the gate in 6 ms by the watchdog. It would save about 2 ms on a path nobody may count ([item 4](4-safety-split.md)), and every E-stop would then need a second RESET |
| A "status line alive" detector on the head's STATUS pair | The firmware can do it for nothing once S2 is fixed (the word's fixed bits) |
| Read-back of the line drivers, to catch a lost data pair (B3) | It sees a dead driver, not a broken wire, and adds parts on the isolated side. A guide-beam square after any work on the board, the head or the cable sees both, and PR 505's task A4 already asks for it |
| JP2's state on a GPIO (B1) | The gate review notes that every GPIO is in use. Measuring the time at bring-up and writing it on the board's sheet does the job |
| A settle delay in P1 after the sample valve opens ([item 1](1-interfaces.md), note 1) | A timer on the board to cover 90 s once per build. The RESET prompt coming after the purge test covers it |
| Board-revision straps | Only if a later round changes what a pin means. The Pico's own serial number already tells boards apart |

**If a later round needs pins (added 11:25 UTC).** The gate review's fix for its finding 2 asks for a second request
pin and three read-backs, and notes that every GPIO is in use. Five of those are held for the optional W5500
Ethernet header, J6 (GP16 to GP19 and GP21; `design/spec.md` section 2). Nothing in the machine's plans uses it:
J6 is not fitted, PR 556's `main.c` has no Ethernet code, and PR 510's recovery plan puts the board on the Pi's
USB. The price is the Ethernet option itself, and the one argument for keeping it is USB beside a 400 W laser's
supply (the firmware's own failure table lists a hub reset by EMI). That is for the board's owner to weigh, and it
is not a round 2 matter.

## 2. Wiring: PR 506

| # | Change | File | Finding | Rating |
|---|---|---|---|---|
| W1 | A source for wire 851 (the host beat), once the adapter is chosen. Since 12:16 UTC PR 556 has chosen it: a spare Pico on USB, GP15 to J4 pin 4 and its ground to J4 pin 5. The plan draws 851 as one wire to X4:30 with no return; the ground needs a wire and a terminal of its own (X4:32 already holds a twin ferrule), run as a pair with 851. It joins two grounds that the scan board's USB cable already joins, so put both Picos on one hub ([item 5](5-software.md), point 22). Checked a second way at 14:14 UTC, against the plan's generated tables in place of its script: `wiring/out/wire-list.csv` has one row for 851 (from "(USB GPIO adapter, issue 549)" to X4:30, marked open) and none for a return, and `core-maps.csv` gives `scan_status` core 5 as X4:32, "twin ferrule with scan 24 V core 2" | `wiring/make_wiring.py` (wire 851), `wiring/out/bom-rows.csv`, `core-maps.csv` rows 128 and 132 | S1 | must-fix |
| W2 | The PERMIT RESET button that PR 505's finding 22 asks for: a button of its own on the station, a spare core of `scan_status`, and an optocoupler on J9 inside the box, so that no logic node leaves it. **Since round 4's result of 13:37 UTC (section 1; added 13:53 UTC):** wired this way, a stuck contact and a dip of the field 24 V of 2 ms or more set the latch with no press. So use an illuminated button with its lamp on the switched side, which shows a stuck contact or a wire on 24 V; put a resistor across the optocoupler's LED so that a leak cannot press it; and write the limit down. If the Laser Safety Officer's answer to PR 505's question LSO-L5 relies on this reset, use a plain contact on J9 instead, since only that keeps SW2's stuck-button behavior | `wiring/make_wiring.py` (station, `scan_status` cores 6-11) | S4 (the button is PR 505's; the isolation is mine; the stuck-contact limit is round 4's) | must-fix for the button; the limit is later as the documents stand |
| W3 | The analyzer's alarm: which relay and contact, fail-safe on (the installed review), and its instrument-fault relay in series on a spare core of `ao3000` | `wiring/out/core-maps.csv` rows `ao3000` 5-11 | [item 1](1-interfaces.md) | should-fix |
| W4 | A diode across valve G-04's coil at its lever splice. The installed review asked for the suppressor "the wiring plan already suggests"; the plan suggests it for G-01's plug only | core map rows `valve_g04` | item 1 | should-fix |
| W5 | Tags on the laser's gate lead and on the two DE-9 leads; the head's power lead routed clear of the laser's rear panel | `wiring/README.md` (labels) | [item 6](6-people.md) | should-fix |
| W6 | A DC fuse or electronic breaker for the +24 V field group that feeds the board over 20 AWG, if the electrician's review asks for one | `wiring/make_wiring.py` (X3:33-38) | item 1 | later; not checked against the code |
| W7 | Use PR 505's name for the board's button, PERMIT RESET, on the panel and in the program's prompt | station drawing | item 6 | later |

## 3. Firmware and host software: PR 556 (and PR 510 for the supervisor's newer copy)

| # | Change | File | Finding | Rating |
|---|---|---|---|---|
| F1 | `head_ok()`: refuse all ones, all zeros and wrong fixed bits whatever the mask; then set the mask on the bench | `xy2-100/firmware/core/xy2_core.c`, `ftctl/hw/xy2.py` | S2 | must-fix; **done on PR 556** (`c201c71d`), re-run here at 12:24 UTC. The mask on the bench is still to do |
| F2 | After `configure()`: require the laser's status bits for modulation and analog control; check the head before `EMON`; after `EMON` with the gate low, require no power | `ftctl/hw/ipg.py`, `ylr_ac.py`, `ftctl/supervisor.py` `arm()` | S3 | must-fix; **first two parts done on PR 556** (`25e8fee7`), re-run here; the third is F19 |
| F3 | The host beat: a small thread that toggles the adapter only while the supervisor's loop has checked in within about 2 s | `ftctl/hw/xy2.py` or a new `ftctl/hw/beat.py` | S1 | must-fix; **done on PR 556** (`a12107f5`: `ftctl/hw/beat.py` and `xy2-100/host-beat/main.py`), tried here with `checks/host_beat_chain.py`. Not run on a real Pico. The adapter, its wire and a start-up command that builds the driver with it are still to do (P1, W1) |
| F4 | A step in `arm()` that asks for PERMIT RESET and waits for the PERMIT flag, in every `arm()`: first start, resume and take-up; the same whenever PERMIT is false at a layer start | `ftctl/supervisor.py` | S4, S13 | must-fix; **done on PR 556** (`4c8bb18a`), with the press before `EMON`; checked here with `checks/reset_prompt.py` |
| F5 | DISARM before the vent and in `safe_stop()`; RESET_FAULT in `arm()`; a test of two builds in a row with the permit tied to the valve | `ftctl/supervisor.py`, `ftctl/hw/xy2.py`, tests | S5, S13 | should-fix; **done on PR 556** (`4c8bb18a`), re-run here at 12:24 UTC |
| F6 | After each layer's wait, read the controller's fault and end-of-list report, raise the fault by its name with `permit_drop`'s cause, and log the report with the layer | `ftctl/supervisor.py` `build()` | S11 | should-fix; **done on PR 556** (`8ea3d223`), re-run here at 12:24 UTC. Since `7ab2b11d` (that run's own review, 14:28 UTC) a layer that a fault cut carries its report too: in the joined run's two lid cases the cut layer's row and report were missing and are now there (re-run 14:40 UTC, `checks/after-7ab2b11d/`) |
| F7 | A way to run without the percent-O2 sensor (a timed purge and vent), unless the sensor is bought. PR 562 has written it on its own copy of `ftctl` (`Gas.pct_fitted`, `--no-pct`, issue 544), which has no driver for this board: bring that path into the supervisor that has `hw/xy2.py` | `ftctl/supervisor.py` `startup()`, `finish()`, `_check()` | S8 | should-fix |
| F8 | Per-bed gate-on limits under the installed board's measured dwell time | `ftctl/hw/xy2.py` `default_limits()` | B1 | should-fix; **done on PR 556** (`2fd579e2`), re-run here at 12:50 UTC. That re-run did not try marks that join: the rule limited each run and not the stretch, which PR 556's own review found and firmware 2.0.5 closes (`1e5a3d36`; reproduced and re-run at 14:52 UTC, `checks/joined_marks.py`). The measurement and the block written from it are still to do on each board (B-3, B-4) |
| F9 | PosAck in the bench list, then in the mask. The mask alone would end a build at its first long jump, because the firmware acts on a single frame: F23's filter comes first (`checks/posack_ignored.py`, added 13:20 UTC) | `xy2-100/PROTOCOL.md` section 6 | B2 | should-fix as a bench question |
| F10 | Compare firmware version, limits hash and the Pico's serial number at `connect()`; refuse to arm with the SERVICE flag set; open the port by serial number | `ftctl/hw/xy2.py` | items 5 and 6 | later; the port by serial number moves to should-fix once a second Pico is on USB ([item 5](5-software.md) section 4, point 21; 12:24 UTC) |
| F12 | In `check_recipe()`, run the controller's list rules over every layer before the purge (the driver's `check()`), and report the layer, rule and record as a recipe fault | `ftctl/supervisor.py`, `ftctl/hw/xy2.py` | S12 | should-fix; **done on PR 556** (`58ea02d1`), re-run here at 12:24 UTC. The programs themselves are F13 |
| F13 | Scan programs that pass the controller's rules: no zero-length or 20 µm marks from the hatch generator, and no short runs added when the hatch is turned toward the lens axis. PR 556's README already lists the first as open | `process/scan_program.py`, `ftctl/backref.py` `inward_program()`; issue 550's thread | S12 | should-fix |
| F14 | Where PR 510 and PR 556 are merged: a test of a hold, a resume and a take-up on the XY2-100 controller with the permit behind a latch, and a line in PR 510's hold text that a resume needs the board's RESET | PR 510's `tests/test_hold.py`, `control/README.md` section 14 | S13 | should-fix; **the test is done on PR 556** (`9ebcd61a`: `tests/test_xy2_pr510.py`, on a join made in a temporary folder), run here at 13:16 UTC with `checks/pr556_joined_run.py`. Still PR 510's: the merge, for which that test's `pr510_join.py` lists the five conflicts and the one change to PR 510's loop, and the line in its hold text |
| F15 | `EMOFF` and a status read in `connect()`, so that a run started after a crash does not purge and heat with emission still enabled | `ftctl/supervisor.py`, `ftctl/hw/ipg.py` | item 5, point 13 | later; two lines, with F2; **done on PR 556** (`EMOFF` in `connect()`; read in the code) |
| F16 | At `connect()`, with the sample valve just shut, refuse to go on if the board reports it open (`FL_VALVE_OPEN`), unless the run declares PR 505's P1 BYPASS test plug. That catches the plug left in, a shorted input and a miswired J4, and turns the plug's log check into a program check | `ftctl/supervisor.py`, `ftctl/hw/xy2.py` | [item 6](6-people.md) section 2, point 5 | should-fix; a few lines |
| F17 | At `connect()`, before the program sends its first beat, require the board to report the host beat absent (`FL_HOST_OK` clear). If it is present, something else is making it, such as the bring-up kit's second Pico, which sends 20 Hz for as long as it has power: P2 is then true with no program running. Refuse, and name the cause (added 12:09 UTC) | `ftctl/hw/xy2.py`, `ftctl/supervisor.py` | S1; [item 6](6-people.md) section 2, point 6 | should-fix; **done on PR 556** (`6a848ab6`), tried here: `checks/host_beat_chain.py` case 7 stops at `connect()` before the purge (13:34 UTC) |
| F18 | The RESET prompt's wording: "Press PERMIT RESET at the station (on the bench: SW2 on the board)", not "on the scan controller board", and the cause in the prompt when it comes between layers. SW2 and D62 are inside a box that PR 505's lockout draft does not let anyone open with the key in (added 12:24 UTC) | `ftctl/scanctl.py` `_ask_reset()` on PR 556 | S4; PR 505's `06d` rule 14 and `06f` section 4 | should-fix; **done on PR 556** (`6a848ab6`; read in the code, 13:34 UTC) |
| F19 | The third part of F2: one read of the laser's output power (`ROP`) after `EMON` and before the first list; with the gate low it must be zero (added 12:24 UTC) | `ftctl/scanctl.py`, `ftctl/hw/ipg.py` on PR 556 | S3 | later; A2 is the same test by a person. **Should-fix if A2 finds that the laser gives power at 0 V with the gate high:** this read is then the only automatic check that sees a gate stuck on before the first list ([item 3](3-beam-stopped.md), section 2a; added 13:18 UTC) |
| F20 | `after_list()`: a layer whose report says END with every frame and no fault of its own is complete, even if the controller has latched a fault since. That later fault belongs to the pause, where `before_list()` already asks for RESET. Today a permit lost in the poll after the last frame ends the build as "cut the list short (END after N of N frames)" (added 12:26 UTC) | `ftctl/scanctl.py` `after_list()` on PR 556 | `checks/reset_prompt.py`, cases 3 and 4 | later; **done on PR 556** (`6a848ab6`), re-run here: case 3 now completes with a second RESET prompt (13:34 UTC) |
| F21 | No call from the layer loop may keep the supervisor for more than about 2 s once the beat is tied to its loop: above about 2.4 s the board's latch clears and a person has to press RESET (4 presses for 3 layers with a 2.6 s call; 0 layers with nobody there). Say so where the camera's `capture()` is declared and in the beat's README; a slow call runs off the loop. A layer's load is the one such call today (up to 113 packets for a T3 layer, not timed): read the longest gap on the first dry run on the Pi (added 12:50 UTC). On PR 510's loop the same goes for the PicoScope recorder's `stop()`, which joins a thread for up to 5 s, and for the spread check on each photo (added 13:16 UTC) | `ftctl/hw/interfaces.py` (`Camera`), `xy2-100/host-beat/README.md` on PR 556 | S1; [item 5](5-software.md), point 22; `checks/host_beat_chain.py` | should-fix once a real camera is fitted; nothing to do for a build without one. **The rule is written on PR 556** (`6a848ab6`: at `Camera` and in the beat's README); timing the real calls on the Pi is still to do |
| F22 | Cooldown and the vent poll every 2.0 s, so `worst_checkin_gap_s` reads 2.0 s on every complete run and cannot size the beat's 2 s limit: poll them at 0.5 s or keep the armed part's figure apart. A missing beat Pico at the start is reported as `INTERNAL_ERROR`: give it a code of its own. When the controller reports INTERLOCK while the supervisor's own SAFETY_OK input reads closed, say so: it is the wire to IN3 or the board's input ([item 2](2-sequences.md), section 5) (added 12:50 UTC) | `ftctl/supervisor.py` lines 890 and 902, `ftctl/hw/beat.py` on PR 556 | item 5, point 22 | later; **done on PR 556** (`6a848ab6`), re-run here: the armed gap reads 0.1 s on a plain run, a missing beat Pico is `RTC_ERROR` with a plain message, and the IN3 message names the wire (13:34 UTC) |
| F23 | The head's status check, now always on (F1), acts on a single frame: one bad frame at one 1 ms poll ends the build, during a list or in the pause between lists. Count the frames that fail the check (every frame, in core 1's loop) and report the count; fault on three bad polls running. Mine, and a consequence of my own F1 (added 13:02 UTC). **Tried on a temporary copy of the C core (13:45 UTC, `checks/status_filter_trial.py`, simulated):** the filter has to count milliseconds, not polls (every poll bad for 2 ms), because each USB packet polls too and three packets inside one millisecond trip a count of polls. With it, one or two bad ticks no longer end the list, and a head that dies is cut after 300 frames (3 ms) instead of 100. The filter is in the core, which the runner can build and test; only the count needs `main.c`. The count cannot be left out: with the filter alone, a line that is bad at every other poll runs a whole list with nothing reporting it | `xy2-100/firmware/pico/main.c` lines 114 and 158, `firmware/core/xy2_core.c` `xy2_poll()` on PR 556 | [item 5](5-software.md), point 24; `checks/one_bad_status_frame.py` | should-fix as a bench question: the counter first, so that the head's first test can say whether the rest is needed. **The counter is done on PR 556** (`578a8650`, 13:54 UTC: firmware 2.0.4 counts the status frames it reads and the ones that fail, `STATUS` reports both with the last frame that failed, and the supervisor logs a rise after each layer). Re-run here at 14:07 UTC: all 20 scripts, no outcome changed; in the trial's noisy-line case the count reads 42,500 failed frames of 92,026, where before nothing reported it. **Open: the filter.** PR 556 leaves it until the count has been read on the bench. Its README agrees that the rule has to count 1 ms ticks and not calls, and adds one thing I had missed: the supervisor's own check reads one frame every 0.2 s while a list runs (`scanctl.require_head`), so it needs the same patience or it becomes the path that ends the build. **Confirmed here at 14:11 UTC** (`checks/status_filter_supervisor.py`, simulated): with the trial's filter in the firmware and one wrong frame in hand at one of the supervisor's reads, the controller raises no fault and the supervisor ends the build itself (`SCANNER_FAULT`, "the status word's two bytes differ", 0 layers). So the second step has two places, the firmware's poll and `require_head` |
| F24 | When the controller has latched PERMIT in the pause and the permit reads set again before the program has asked for a press, say so in the log and on the screen: "the permit came back with no RESET press asked for; if nobody pressed PERMIT RESET, its button or wire is stuck on". Today the log says "the board's RESET is needed again" and no prompt follows. It is the one moment at which the program can tell that the latch set itself (a stuck button otherwise shows only at the next build's prompt, where the press does nothing). Mine, from round 4's result (added 13:53 UTC) | `ftctl/scanctl.py`, `_make_ready()` on PR 556 | section 1, the result of round 4's item 6; `checks/reset_prompt.py`, case 5 | later |
| F11 | Watch the controller and the head in the pause between layers; the O2 relay's set point against the supervisor's; the arming log line; `README.md`'s "5 V CMOS inverter" | `ftctl/supervisor.py`, `xy2-100/README.md` | item 5 | later |

## 4. Bring-up: PR 649

| # | Change | File | Finding | Rating |
|---|---|---|---|---|
| B-1 | A DB-25 loop-back step for J2's drivers and receiver | `bring-up/CHECKLIST.md`, `pico/main.py` | [item 6](6-people.md) | should-fix |
| B-2 | A meter step for `AOUT` at 0, 5 and 10 V, and its clamp | the same | item 6 | should-fix |
| B-3 | Step 8 with JP2 fitted as well as open | `bring-up/CHECKLIST.md` | B1 | should-fix |
| B-4 | The spare-board list (six lines; [item 6](6-people.md), section 5.2). Since PR 556's `2fd579e2` two of them are one job in a fixed order: the limits block in the Pico's flash carries the board's measured gate-on time, so time step 8 with JP2 as the bed needs, then write the block from that time, and do both again after a swap or whenever JP2 is fitted or removed. A label on the lid has the time, the date and JP2's state | `bring-up/README.md` | item 6; [item 5](5-software.md), point 23 | should-fix |
| B-5 | "Unplug J3 before running this on an installed board" | `bring-up/README.md` | [item 5](5-software.md) | later |
| B-6 | A train of gates like a build's: a minute of 40 ms on and 0.6 ms off with JP2 open, then 250 ms on and 1.3 ms off with JP2 fitted: no trip; then step 8's long gate must still trip in its band. Then the shortest gap the controller lets through: 61 ms on and 10 µs off, JP2 open (firmware 2.0.5 ends a stretch at any gate-off of a cell or more; `checks/joined_marks.py`, case 8; added 14:54 UTC). If the timer needs a longer gap, the controller's rule should take a least gap for a new stretch (PR 556's `xy2_core.c` and `check_list`) | `bring-up/CHECKLIST.md`, `pico/main.py` | B4 | should-fix; tell the gate review if it fails |
| B-7 | Name where the bench gate's tools come from, before the boards land: the list asks for a 2-channel scope, a 24 V supply with a current limit and a second Pico. PR 345's survey of Dec 9 says the lab then owned no scope and no bench supply, the budget defers the PicoScope and borrows "a department scope" for one other test, and no purchase list I read has a loose Pico. Whether they are in hand now I could not tell from the repository (added 12:10 UTC) | `bring-up/CHECKLIST.md` ("You need"); `desktop-lpbf/fabrication-gaps.md` on PR 345's branch; `budget-35k/decisions.csv` row MON8 | [item 6](6-people.md) section 3 | should-fix; the bench gate has no float |
| B-8 | For the station's button, once W2 is wired: a press sets the latch once with P1 and P2 true; held through a drop of IN1, it does not set it again; held through an interruption of the field 24 V, it does. The last is the limit that round 4 found, to be written down, not passed (added 13:53 UTC) | `bring-up/CHECKLIST.md` | section 1, the result of round 4's item 6 | later |

## 5. The safety circuit and its documents: PR 500, and `day0/` on PR 294

The circuit itself needs nothing from this review: it does not use the board, and the board cannot defeat it.

| # | Change | File | Finding | Rating |
|---|---|---|---|---|
| D1 | The stop times for the Laser Safety Officer: the safety function's 515 ms and 1,015 ms (the assumptions audit, PR 561, already has this as EHS-10), the gate path marked "not counted", the hazard distances' √2 | `fast-track/day0/lso_numbers.py` (lines 70-72), `day0/lso-numbers.md` | S7 | must-fix, before the request is sent |
| D2 | The request's "/STOP ... stops in hardware" sentence, and the same wording in the safety calculation and the control README | `day0/README.md` section 1.2; `install/safety-pl.md` lines 88-89 and 283-290 (PR 500); `control/README.md` lines 152 and 394-395; `control/io-list.csv` rows S-13 and S-16 | S7 | must-fix for the request; later for the rest |
| D3 | The question for the LSO about the lid: put it as "a firmware stop of about 17 ms (estimate) on an output that is not a safety output", not "the K3 path's millisecond stop" | `install/safety-pl.md` section 7 | S7 | should-fix |
| D4 | Record that "lasing needs chamber O2 below the set point" (GAS-06) rests on the supervisor and this board's permit, neither rated, and whether that is enough for the powder in use | PR 500's thread; `pareto/safety/README.md` GAS-06 | [item 4](4-safety-split.md) | should-fix, a decision |
| D6 | The every-step video's script: the safety relay's outputs are the laser's two loops; it tells the scan controller, which stops the list in firmware. And 27-38 µs is the frame watchdog's time, not the answer to an open chain | PR 620, `video/every-step/ch6/STORYBOARD.md` beat 6.0030 and `ch8/STORYBOARD.md` beat 8.0044 | [item 4](4-safety-split.md) section 4, point 8 | should-fix; wording |
| D5 | State P1's limits where it is described: it reads "OK" from valve-open until the cell has caught up, and it is only as good as the analyzer's relay setting | `control/custom-control/gate-permit-board.md` | item 1 | later |

## 6. Purchases and decisions: PR 294's thread

| # | Change | File | Finding | Rating |
|---|---|---|---|---|
| P1 | The heartbeat adapter: issue 550's addition A14, planned on Dec 17 and never listed. A spare Pico would do as an adapter that the program drives edge by edge. The bring-up kit's `host_beat.py`, which runs by itself, would not: it makes P2 true with no program running. Since 12:16 UTC PR 556 has the program for it (`xy2-100/host-beat/`), so the row is one Pico or Pico 2 and a USB lead, apart from the bring-up kit's | `budget-35k/`, `shop/out/jan4.csv` | S1 | must-fix |
| P2 | The percent-O2 transmitter back on the first order, or F7 | `budget-35k/decisions.csv` row G6 | S8 | should-fix |
| P3 | The head's ±15 V supply: a low-ripple one, or filters and a measurement | `budget-35k/bought.csv` row L6 | S9 | should-fix |
| P4 | PR 510 puts `ftctl` on the Pi 5: carry that into the wiring plan and the defaults, and draw the Pi's USB tree (six serial devices, four ports) | PR 510's `control/recovery.md`, PR 506's `wiring/`, `ftctl/config.py` | S10 | should-fix |
| P5 | An optocoupler, a resistor, a diode for G-04 and the PERMIT RESET button for the station (PR 505's finding 22 asks for the button "inside the cap or as a named cut") | `shop/out/jan4.csv` | S4, W4 | with W2 and W4 |
| P6 | If round 4 keeps the fifth input: the 6-pin plug for J4 in place of the Jan 4 change list's 5-pin one (quantity 2). The same list already has the board's other plugs, the lead to the laser, the M12 mates and the USB to RS-232 set, from the Dec 19 shop review (added 12:09 UTC) | `shop/jan4-changes/power.csv` | section 1, point i | not needed: round 4 did not keep the input (13:37 UTC) |

## 7. Arrival checks and procedures: PR 294's arrival sheets and PR 505's drafts

| # | Change | Where | Finding | Rating |
|---|---|---|---|---|
| A1 | One rule added to the arrival table's gate row, which already has the impedance and threshold measurement: J3 is not plugged into the laser until that row is filled in. First resistance, then current against voltage to 5 V at 10 mA, laser off. The same section's other test, a function generator on that input with the beam on, is the one PR 505's finding 26 rules out | `control/README.md` section 5; `installed/CABLES.md` | S6 | must-fix |
| A2 | Two tests at the first emission into the dump, both at the 10 % floor first: emission on, gate low, analog at the floor: no light. Gate high, analog at 0 V: read the power. Since PR 556's `25e8fee7` the program refuses emission unless status bits 12 and 4 are set, as IPG's YLR command set numbers them. That command set is unconfirmed for this unit (`ipg.py`'s own header), so this test is also what shows that the two bits mean what the program takes them to mean (added 13:05 UTC). Write the second step's reading down: it is the power a stuck gate puts on the middle of the bed between layers ([item 3](3-beam-stopped.md), section 2a; added 13:18 UTC) | PR 505's `06d-alignment.md`, task A7 | S3 | must-fix |
| A3 | The BNC's shell and the analog common to the laser's chassis; the laser's gate input left open with emission on (does it stay dark?) | arrival sheet, first light | [item 1](1-interfaces.md) | should-fix |
| A4 | The head: protocol and status word before anything else; ripple at its power connector before it is plugged in | the head's arrival sheet | S2, S9 | should-fix |
| A5 | The analyzer: its stored alarm configuration, fail-safe on, a power-off test of the contact | the analyzer's arrival sheet; `wiring/BENCH-TESTS.md` | item 1 | should-fix |
| A6 | A dry build with J3 unplugged and a scope on the gate, through every sequence of item 2 | the commissioning plan | [item 6](6-people.md) | should-fix |
| A7 | Operating rules that I did not find in PR 505's drafts: head supply last on and first off, and off before the Pico is flashed or J2 unplugged; a tag on the laser's gate lead; what a board fault mid-build means for the build. Already theirs: nothing else on the laser's modulation input (rule 12), and the guide-beam field check after any work on the board (task A4) | PR 505's `06d-alignment.md` and `06f-lockout-tagout.md` section 4 | items 1, 3 and 6 | should-fix |
| A8 | The head's acceptance test on the bench, which has to fall inside its return window (Jan 21-25, the shop review's dates): say how the board is brought to run a list there. `EXECUTE` needs the board armed, and arming needs 24 V on IN1 to IN3, a beat on IN4, a RESET press and a limits block loaded. `GOTO` needs none of that: single steps to a point work unarmed, with the gate off. So either the test is written with `GOTO` steps, or the bench set has three 24 V jumpers and the bring-up kit's beat (added 12:09 UTC). The test also reads F23's counter (in the firmware since PR 556's `578a8650`): zero failed status frames in ten minutes of jumps, with the stages and the vibrator running beside the cable (added 13:02 UTC) | the shop review's head test, step 5b (`shop/rubber-duck-dec18.md` section 8); PR 505's task A4 | `xy2_core.c`, the `GOTO`, `EXECUTE` and `ARM` cases (read); S1 | should-fix |
| A9 | The bring-up kit's second Pico: a label, "BENCH BEAT, never in the machine", and a line in the board's install list that J4 pin 4 goes to the adapter the program drives (added 12:09 UTC) | PR 649's `bring-up/README.md`; PR 505's `06d-alignment.md` | S1, F17 | should-fix |
| A10 | A conflict I noticed and did not judge: the shop review's receiving table has the trace analyzer powered and read on room air the day it lands, and the control plan says its cell "should not sit in air". The analyzer's relay is P1's source (added 12:09 UTC) | `shop/rubber-duck-dec18.md` section 9; `control/README.md` lines 62-63 | item 1 | later; for the receiving sheet's owner |
| A11 | The operating draft's arming steps: the PERMIT RESET press now comes when the program asks, which on PR 556 is after LASER START and before `EMON`. The draft has it after `EMON` and the red lamp (added 12:24 UTC) | PR 505's `06a-operating-sop.md` lines 127-130 | S4; the README's notes on PR 556's fixes | should-fix; the screen and the sheet must agree |

## 7a. Commissioning lists: PR 508 (added 11:47 UTC)

PR 505's finding 21 already asks for the first two. The numbers are from `checks/commissioning_lists.py`
(simulated).

| # | Change | File | Finding | Rating |
|---|---|---|---|---|
| C1 | The dump circle as one loop a gate: as written, the 1 s and 5 s lists are refused when loaded (`GATE_LONG`). A loop is 40.7 ms on this controller, not 31 ms | `ftctl/commission.py` `dump_circle_layer()`, `power_ladder()` | PR 505's finding 21; [item 5](5-software.md) point 16 | should-fix |
| C2 | A scan object made for the `s2cal` bed for the burned grid: on the Ø40 bed's limits the grid is refused (`BOX`) | `ftctl/commission.py`, `ftctl/hw/xy2.py` | item 5, point 16 | should-fix |
| C3 | A command for the gate-low test: a power set point, a wait, no mark | `ftctl/commission.py` or `ftctl/hw/xy2.py` | S3; item 5, point 17 | with A2 |
| C4 | Check 6 (the gate's response) needs a photodiode that is an option and not bought; say what shows a laser that ignores its gate without it (A2 does) | `commissioning/README.md` section 6 | S3 | later |

## 8. For the reorder decision

- **Nothing here stops a reorder of round 2,** and nothing here needs to be on it.
- **Round 4 is a drop-in for round 2 from the machine's side (added 13:57 UTC).** Round 4's final board (items 1
  to 5, with order files at `59c1d57d`) has the same connectors, pins and Pico pin map as rev A and round 2.
  I compared its circuit source with rev A's (`diff kicad/design.py round4/design.py`): with its RESET switch
  off, the differences are two resistor values (R8 and R9), three part choices (the gate optocouplers, Q2 and
  U50's reel), one unfitted footprint (C79) and comments. So the wiring plan, the firmware, the bring-up kit
  and every row of this list apply to it unchanged. Two of its changes close things this review leans on. Q2
  closes the one power-up order in which the gate could pulse in front of an enabled laser, the board's 24 V
  lost and restored ([item 2](2-sequences.md), section 2; the finding and the figures are the gate review's and
  round 4's: 58 of 1,035 simulated runs on rev A at the worst threshold, 0 of 6,210 on round 4). And its
  silkscreen names J4's pins and prints "5 V max" at IN4, which is where [item 6](6-people.md)'s wrong-wire
  cases are. I did not review its layout or order files; those belong to its own run and the layout review.
  If they hold, I see no reason on the machine's side to order round 2 in its place.
- **The same checked a second way, from the board files (added 14:20 UTC;
  [`checks/drop_in_board_files.py`](checks/drop_in_board_files.py), reading only).** The circuit sources say
  what was meant; the three `.kicad_pcb` files are what gets made. All three outlines are 166.0 x 100.0 mm. I
  compared the 51 parts that the enclosure, a cable or a hand meets: seven connectors, four mounting holes, the
  RESET button, two jumpers, the Pico (and so its USB socket), 24 test points and 12 indicator LEDs.
  - Round 2 to round 4: none of the 51 differs in footprint, side, place, rotation, value, or in any pad's
    place, net or hole. Round 4 adds C79, changes five values (Q2, R8, R9, U20 and U21, the list the circuit
    sources gave) and moves four parts, none of them one of the 51: C4 and C5 go to the 5 V buck, and C10 and
    D3 make room (the capacitors' distance was another review's finding, in `ROUNDS.md`).
  - The ordered board to round 2: the only difference among the 51 is the drilled holes of J1, J3 and J4,
    0.2 mm wider (round 2's repair of the undersized holes). Places and nets are the same, so the ordered board, round 2 and round 4
    take the same enclosure, cables and plugs.
  - Round 4's printed pin names: all 14, at J1, J3, J4 and J9, stand at the pad that carries that net. Each
    far-end name in the wiring plan's two cables to the board (`scan_status` cores 1 to 5 and `scan_24v` cores
    1 and 2, in `wiring/out/core-maps.csv` on PR 506 at `2837a3a2`) is printed at a pad with the matching net.
    The plan's `0V_F` is printed as "0V" and its J1 "0 V" as "2 GND". The ordered board and round 2 print
    none of these names, so on those a person counts pins from pin 1.
  - Net by net (added 14:26 UTC; [`checks/pins_from_the_board_files.py`](checks/pins_from_the_board_files.py),
    check 7): each board has 130 nets. No net has a pad more or a pad less on round 2 than on the ordered board.
    Between round 2 and round 4, two nets differ, `GATE_OUT` and `GND_L`, each by one pad of C79. So round 4's
    circuit is round 2's with C79 added and five values changed, as its circuit source says.
  - Not seen by this check: heights, copper, clearances and the order files.
- **The board is on the critical path for accepting the scan head (added 12:09 UTC; the dates are the budget's and
  the shop review's, on PR 294's branch).** No board is on order: the Dec 18 order was canceled and refunded on
  Dec 21, and the budget gives about 7 to 10 working days from a new order. An order placed on Mon Dec 28 would
  then land about Jan 7 to 12 (my count, skipping Jan 1). The board's bench gate is Jan 12. "Only A30 can drive
  the head: no RTC4 or PC was bought", the shop review wants the head driven by Jan 15, and the head's return
  window closes Jan 21-25. So each day spent waiting for a cleaner round comes off the head's test, and from
  the machine's side the first round that passes its order checks is the one to order. Nothing this review found
  needs a board change that would justify the wait.
- **Nothing here is a reason to wait for the laser either,** with one caution: the gate's level (S6) is the only
  place where the laser's arrival could ask for a board change, and a divider or a lifted pin covers it on any
  board.
- **One question only a board on the bench can answer, the same for every round (added 11:47 UTC):** whether the
  dwell timer behaves under a build's train of gates (B4, bring-up step B-6). I have no evidence that it does
  not; it has not been tried in simulation or on the bring-up list.
- **What does have to happen before the laser is fired through any of these boards** is the must-fix list off the
  board: W1, W2, F1 to F4, D1, D2, P1, A1 and A2.
- **Corrected 11:39 UTC:** this list first ended "only A1's measurement is already in a plan; the rest has not been
  started in the files I read". I had not read PR 505. Its drafts raised W1, W2, F3 and the press behind F4 on
  Dec 18, hold every emission until the button is wired, and put three questions to the LSO that block the first
  emission (LSO-L4, L5 and L7). What is true is narrower: the branches that own those changes (PR 506, PR 556,
  PR 510) have not changed since Dec 18, and F1, F2, D1, D2 and A2 are in no plan I have read.
