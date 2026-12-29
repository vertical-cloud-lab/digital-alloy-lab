# The bring-up kit (PR 649) followed as written on a round 6 board

Part of the Dec 26 audit of FT-1 (issue 666, 7 of 8: controls and software). Report only: nothing in the three
branches was changed.

**Sources, read directly** (worktrees under `/tmp/wt`; paths below are under `desktop-lpbf/fast-track/control/`):

| Short name | Branch head | What was read |
|---|---|---|
| the kit | PR 649 @ `24ce205` | `scan-controller/bring-up/` (`pico/main.py`, `pico/host_beat.py`, `bringup.py`, `board_map.py`, `CHECKLIST.md`, `README.md`), rev A's `scan-controller/kicad/` |
| round 6 | PR 653 @ `43c39a4` | `scan-controller/study-rev-a1/round6/` (`design.py`, board file, netlist, `circuit-checks/out/*.json`), `study-rev-a1/ROUNDS.md`, `scan-controller/design/spec.md`, `control/README.md` §5 |
| the firmware | PR 556 @ `6b4855a` | `xy2-100/firmware/` (`pico/main.c`, `pico/xy2_100.pio`, `core/xy2_core.c`), `xy2-100/host-beat/`, `ftctl/hw/xy2.py`, `ftctl/scanctl.py`, `xy2-100/README.md`, `xy2-100/PROTOCOL.md` |

**My own comparison:** [`compare_kit_round6.py`](compare_kit_round6.py) parses the pin maps, nets, designators, pad
positions, drills and host-beat constants out of those files and writes
[`kit-vs-round6-tables.md`](kit-vs-round6-tables.md) (sections 0 to 9). Rerun:
`python -B compare_kit_round6.py --wt /tmp/wt`. It does not use the kit's tests.

How each statement is known is marked: **files** (parsed or read from the files), **run**, **calculated**,
**suspected**. No maker's data sheet was opened and nothing was measured on hardware.

## Short answer

- The Pico's pins are the same on rev A and round 6, and the kit and the firmware agree on every one. No kit step
  drives a pin that round 6 made an input, and no kit step has a laser or a scan head connected. **No must-fix found.**
- As written, the kit **fails every good round 6 board at section B** (one meter reading is now 0 Ω by design), looks
  at the wrong U20 pins in section A, and names removed or changed parts in section D and in one fail-table row. The
  corrections exist only as a sentence in round 6's notes on another branch; nothing in the kit points there.
- The kit's pass numbers for the timers match round 6's own simulated ranges. The kit has no check of the analog
  output, and none of round 6's new dividers.
- The hand-over from the kit's program to PR 556's firmware, including writing the limits block, is described in
  pieces in three places and has no procedure and no tool.

## Findings

### Must-fix

None found. The closest item is S2 (the laser's gate input level): see why it is rated should-fix there.

### Should-fix

**S1. The kit's text is still rev A's; a good round 6 board fails it, and the corrections are not in the kit.**

- Place: PR 649, `scan-controller/bring-up/CHECKLIST.md:40` (B: "U20 pin 6 (lower edge, second from left)-TP45 ...
  about 1 kΩ or more"), `:18` (A: "U20 5-6"), `:71` (D: "Q2, U21 pins 5-6, R33"); `bring-up/README.md:69` (step 3
  fail row: "U20 5-6, U27 4-5"). The corrections: PR 653, `scan-controller/study-rev-a1/ROUNDS.md:232` only.
- What goes wrong: on round 6, U20 is a different part (isolated gate driver); its pins 5 and 6 are both `GND_L`
  (`round6/design.py:335-357`). The B reading is 0 Ω on every good board, which the list calls a fail: "set the board
  aside ... it never drives a laser" (`CHECKLIST.md:3-4`). Section A looks at a harmless pair and not at pins 1-2
  (bridged: U20 asks for the gate all the time) or 7-8 (bridged: U20's output tied to +12V_L). Section D names Q2,
  which round 6 removed, and R33, which now does another job. The step 3 row sends a person to the wrong joints.
  PR 653's own `bring-up/` holds only the pre-kit `CHECKLIST.md` (the same blob as the merge base), so the four
  lines quoted in ROUNDS.md cannot be found there either.
- How I know: files (tables, sections 2 and 5: of 100 designators the kit names, 88 are identical; Q2, R8, R9, R33,
  U20, U21, U27 differ). Steps 3 and 1 do catch a 1-2 or 7-8 bridge with no laser connected (reasoned from the nets).
- Smallest fix: apply ROUNDS.md:232's four lines to PR 649's files (or add a "round 6 board" box at the top of
  `CHECKLIST.md`), plus the "later" text items below, and link ROUNDS.md's bench gate from the kit.

**S2. The kit reads as the gate for driving a laser, and neither it nor round 6's bench gate carries the
measurement of the laser's gate input.**

- Place: PR 649, `bring-up/README.md:60-61`, `bring-up/CHECKLIST.md:3-4`, `bring-up/bringup.py:267` and `:474-475`
  ("ALL STEPS PASSED"). PR 653, `study-rev-a1/ROUNDS.md:258-290` (the gate, steps 0 to 8) and `:153` (round 4's
  list: "Measure the laser's modulation input before J3 is plugged in"); `control/README.md:487-496`.
- What goes wrong: (a) a round 6 board with a latent fault in the new parts (R12 bridged, R39 open, R31 bridged, R33
  open, R32 open) passes every kit step; only the gate's steps 7b and 8 find them (ROUNDS.md:286). (b) Section B
  has no isolation reading, and the set-up then joins `GND_L` and `GND` through the scope clips
  (`CHECKLIST.md:45-48`), where ROUNDS.md:273 wants "TP3 to TP45 ... open" read first. (c) The board puts about
  11 to 13.6 V on the laser's gate input; this unit is a 2015 OEM laser whose input level is not in any file, and the
  line that says to measure it first sits only in round 4's list, not in the gate a builder would follow.
- Why not must-fix: no kit step connects a laser, and the kit's wording is a necessary condition, not a go-ahead.
  The damage needs a person to plug J3 in on the kit's "passed" alone.
- How I know: files. The 11 to 13.6 V figure is PR 653's own (its round 6 circuit review); not from a data sheet.
- Smallest fix: one paragraph in the kit ("passing this is not enough for a round 6 board: do
  `study-rev-a1/ROUNDS.md`, 'Before a laser is connected'"), and one line added to that gate: measure the laser's
  gate input before J3 is plugged in.

**S3. The hand-over to PR 556's firmware is not written as a procedure, and there is no tool to write the limits.**

- Place: PR 556, `xy2-100/firmware/core/xy2_core.c:1071` (ARM refused without a valid limits block) and `:1146`
  (LIMITS_WRITE refused without the SERVICE jumper); `ftctl/scanctl.py:141-144` (points to `xy2-100/README.md`);
  `xy2-100/README.md:515` and `xy2-100/PROTOCOL.md:433-437` (prose only); `ftctl/hw/xy2.py:1125` (`write_limits`,
  called by no script outside the tests); `xy2-100/firmware/pico/CMakeLists.txt:3` (the only loading instruction).
  PR 649, `bring-up/CHECKLIST.md:44` ("no jumper caps on JP1, JP2, J9"), `bring-up/bringup.py:401` and `:407-408`.
  PR 653, `study-rev-a1/ROUNDS.md:263`.
- What goes wrong: a board that passed everything still cannot arm until someone works out, from four files, how to
  build and load the image, fit JP1, make a limits block and write it. PR 556 asks the kit for step 8's time "with
  JP2 as it will be used", but the kit calls 324-574 ms a fail and holds the request for only 500 ms, so a board
  with JP2 fitted cannot be timed above 500 ms. ROUNDS.md:263 needs the two programs swapped seven times or more per
  board (step 5 is listed under the firmware though it begins with the kit's C1 to C4), each swap a BOOTSEL load
  with the 24 V off.
- How I know: files (grep for `write_limits`; the lines above).
- Smallest fix: a short "after the kit" section in `xy2-100/README.md` (load the image, JP1 on, write limits from
  the measured step 8 time, JP1 off, record the hash), a small script that calls `default_limits` and
  `write_limits`, and a JP2-fitted variant of step 8 (`GATE HIGH 700`, pass 324-574 ms).

### Later

| No. | Place | What | How known | Fix |
|---|---|---|---|---|
| L1 | PR 649 `bring-up/CHECKLIST.md:40` | "TP16-TP15 over 50 kΩ": R8 is 4.7 kΩ on round 6 (`round6/design.py:169`), so a good board can read low on some meters | reasoned, not measured | "over 4 kΩ" |
| L2 | PR 649 `bring-up/README.md:96-97`, `bring-up/pico/main.py:41-42`; PR 556 `xy2-100/firmware/pico/main.c:244`; PR 653 `design/spec.md:57-58` | "100 k" pull-downs: 4.7 kΩ on round 6 | files | edit |
| L3 | PR 649 `bring-up/CHECKLIST.md:24-30` | terminal-hole paragraph: round 6's drills are 1.6 mm (J1) and 1.4 mm (J3, J4), so the pins fit | files (tables, section 9) | drop for round 6 |
| L4 | PR 649 `bring-up/CHECKLIST.md:5-6`, `bring-up/board_map.py:24` | "prints only part numbers" and the map are rev A's: round 6 prints net names (TP22 "P2_OK", TP19 "GATE_FINAL", "T_MAX 430 ms" at JP2), and its net `GATE_L` is not the kit's LED name "GATE_L" (D9) | files; `board_map.py` run on round 6's board works with only the path changed | redraw from round 6 |
| L5 | PR 649 `bring-up/CHECKLIST.md:61` (step 7), `bring-up/pico/host_beat.py` | from the last rising edge, round 6's simulated range is 187-333 ms; the kit's low limit 162 ms is 25 ms lenient. Held-low is reached only through held-high | files (round 6's `permit_round6.json`) | 187-333 ms |
| L6 | PR 649 `bring-up/bringup.py:429`; PR 653 `design/spec.md:87` | step 9a's 40 µs limit sits inside spec.md's own "35-45 µs" estimate; "last SYNC pulse" is ambiguous by one pulse width | files | settle one number |
| L7 | PR 649 `bring-up/pico/main.py` (DAC never written) | no kit step reads the analog output; round 6's gate reads it only clamped. First unclamped reading is PR 556 `xy2-100/PROTOCOL.md:427-429` | files | meter on TP43 at code 0 and full scale before J3 is plugged in |
| L8 | PR 556 `ftctl/hw/xy2.py:938`, `:1313-1318`; `xy2-100/host-beat/README.md:104-105` | "the program now refuses to start" with the bench beat on J4 holds only if the driver is given `beat=`; the default is `None`, and no non-test code passes one | files (grep) | make the beat required in the machine's configuration; label the bench Pico |
| L9 | PR 556 `xy2-100/firmware/pico/main.c:50` | the limits block is the last flash sector; MicroPython's file system is believed to reach the end of flash, so reloading the kit after the limits are written can lose one or the other (the firmware then refuses to arm: fail-safe) | suspected | write limits after the last kit run; say so |
| L10 | PR 649 `bring-up/README.md:26-36` | loading over USB powers +3V3 before A and B | files | load after B |
| L11 | PR 649 `bring-up/CHECKLIST.md:51` (step 1 "12-13.5 V") and `:57` (step 5 "11-13 V") | with 2.0 kΩ on J3 the level is 0.943 of +12V_L (11.3-12.7 V): inside. Round 6's lighter laser-side load may lift +12V_L past 13.5 V | calculated; the lift is suspected | check on the first board |
| L12 | PR 653 `study-rev-a1/round6/design.py:409` | "10 Hz or more" for the host beat; spec.md:104 says 20 Hz | files | edit |

## The seven questions

1. **Pins.** Tables, section 1: GP0 to GP22 and GP25 to GP28, one row each, three columns. Every net is the same on
   rev A and round 6 (`design.py`, netlist and board file agree, section 0). The kit and the firmware agree on
   direction for every pin both use. Only difference: the kit reads GP28 (IN4) and the firmware does not.
2. **Designators.** J1, J3, J4, J9 pin-outs, JP1, JP2, SW2, all 24 test points and the LEDs have the same nets and
   have not moved (0 of 94 named parts moved or turned; sections 3 and 4). Different: U20 (every pin), U27 pins 3
   and 4, R33, R8, R9, Q2 (gone). Never named by the kit: R12, R31, R39, C81, C82.
3. **Numbers.** Section 8. Gate-on limit 75-134 ms and 324-574 ms, host-beat window 162-333 ms, frame stop 27-38 µs
   and heartbeat stop 3.3-6.1 ms all equal round 6's simulated ranges. `spec.md` gives only nominal values and still
   describes rev A's U20, U21 and Q2 (`design/spec.md:165-167`). RESET (step 4) is unchanged. Inputs are tested at
   24 V or 0 V only; no threshold numbers. Exceptions: L1, L5, L6, L7, L11 and S1's B reading.
4. **Damage.** None found as written. See S2 for the two "measure first" items the kit does not carry.
5. **Host beat.** Same pin (GP15), different behavior: the kit's runs at 20 Hz from power-up with no host; PR 556's
   runs at 50 Hz only while fed a lease and answers `?`. A bench Pico with PR 556's program is silent, so step 2
   fails in view. A machine Pico with the kit's program holds the host permit with the host hung; the bench steps
   pass by design, and the driver catches it only under L8's condition.
6. **PR 653's copy.** Only `bring-up/CHECKLIST.md`, identical to the merge base (older than the kit). The needed
   changes are at `study-rev-a1/ROUNDS.md:229-232` (four lines) and the bench gate at `:258-290`.
7. **Which program when.** Written at `ROUNDS.md:263` per gate step; the loading and the limits block are not (S3).

## Found fine

All Pico pins and directions across the three sources; the kit's off levels (GATE_REQ low, DAC chip select high);
every connector, jumper, switch, test point and LED the kit names; every place phrase ("lower edge, second from
left", pin 1 marks) on round 6's board; the timer pass numbers; heartbeat 2 ms against U12's window; IN4 at 3.3 V;
ROUNDS.md's description of holding the board unarmed or armed with `bringup.py`; a clean merge of the two
`CHECKLIST.md` files. The kit's own tests, on a copy: 37 passed (`test_pico_logic.py`, `test_dry_run.py`); they
read no board design file, so they show only that the kit agrees with itself.

## Not checked

Nothing on hardware. No maker's data sheet (U20, the isolated converter's load regulation, the Pico, the laser's
interface). MicroPython's flash layout (L9). The kit's PIO timing tests and emulator run (`pioemu` missing). The
board map images drawn for round 6 were not looked at. Meter behavior in L1 is reasoned. The earlier reviews that
the audit excludes were not opened; `round6-review/` and `round6/adversarial/` were read only as matching lines.
