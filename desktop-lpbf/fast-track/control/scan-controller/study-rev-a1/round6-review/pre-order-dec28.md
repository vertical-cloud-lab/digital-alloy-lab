# Round 6: the last check before ordering (requested Dec 28, run Dec 29 from 03:47 UTC)

**Answer: order round 6.** Nothing found since Dec 26 changes the board or its order files. Every finding in
the eight FT-1 audits that touches the board is fixed off the board, and one of them has to be done before J3 or
a generator goes on the laser: measure the laser's gate input first.

A board change counted only if round 6 would be unsafe or unusable without it and no part, cable or setup step
off the board could fix it. No finding passed that test. Nothing on the board or in `round6/order/` was edited,
and `make_order.sh` was not run.

## 1. Audit findings that touch the board

### What was read

Issues 660 to 667, from the `claude/audit-ft1-dec26-*` branches. Each audit's README and side files were read
for the board (helpers read 660, 661 and 667, side files included, and swept 662 to 664), and every row below
was checked here against round 6's files. All heads were fetched again at 04:07 UTC and none had moved:

| Audit | Head |
|---|---|
| 660, consistency | `1dc96df` |
| 661, mechanical | `3eba851` |
| 662, optics and melt | `3782262` |
| 663, powder, gas and heat | `a4f4a19` |
| 664, safety | `5b19c7d` |
| 665, electrical and cooling | `007fd54` |
| 666, controls | `682de15` |
| 667, buying and schedule | `a37b70f` |

### The state of 664 (safety)

At 03:45 UTC 664 was still running: its retry session ran from 03:15 to 03:55 UTC. Its last push, `5b19c7d` at
03:49:34 UTC, is correction 24, "a second check of the retry's rewrites". Its README says those last edits were
"not checked again", and its final comment says the same.

It has no verdict line. Its must-fix items are F1, F2, F3 and F11, and it keeps the Laser Safety Officer (LSO)
packet on hold. Commits after 03:00 rewrote F6's smallest fix. F6's rating, its owner and every other row that
touches the board stayed the same.

### Board-touching rows

Each row was checked against round 6's own files: `round6/design.py`, `design/spec.md`, `enclosure/out/` and the
round 6 circuit review, plus PR 506's wire list at `2837a3a`.

| # | Audit, ID (rating) | Finding | Round 6, checked | Board change? | Off-board fix | By when |
|---|---|---|---|---|---|---|
| 1 | 665 S5 (must, as an arrival rule); 666 C-27, C-16c; 660 C-27; 664 item 16 | J3 drives the laser's BNC gate input at 11.0-13.6 V through 100 Ω. Nobody has measured what this laser's input takes. Into 50 Ω the board would push 73-91 mA, and its isolated 12 V supply is rated 83 mA (660); R34, rated 0.1 W, would take 0.54-0.82 W (660's recheck file) | U27 on +12V_L, R34 100 Ω (`design.py:373`), R35 10 kΩ and D11 at J3 (`:384`) | **No.** The input's level is unknown. A series resistor or divider in the J3 lead, or an outside driver, fits any answer, and R34 can be changed on a built board. For the high-impedance 5-24 V input that IPG's interface describes, round 6 is right as it is | Measure the BNC: resistance, open-circuit voltage, and I-V from 0 to 5 V on a 10 mA-limited supply. Ask IPG for the interface. J3's lead stays unplugged, and no generator above 5 V touches the input, until the numbers are written down. The J3 lead on the Jan 4 list (line 263) only partly fits and waits on the laser's rear-panel photos (667's files). J3's other half, AOUT (0-10 V), goes to the laser's DA-15 (ANALOG CONTROL), whose pins and range are also unread: ring it out with INTERLOCK and RESET at the unboxing (660 E-12) | **Now** (the laser is in), before J3 or a generator touches the input |
| 2 | 664 F6 (should); 664 fault rows 10-12, 26-28 and 34; 660 C-30b | The board's stop on SAFETY_OK (IN3) is firmware only. The PosAck bits are masked. Nothing reads the gate back after J3 | U50 takes IN1 and IN2 only (`design.py:448`). IN3 goes to the Pico. `spec.md` says the permit is not a safety function for people | **No.** The stop for people is the G9SE loop opening the laser's interlock, outside the board. 664's own fallback is "a relay contact in the gate lead, outside the board" | Firmware: put PosAck back with a time filter, and keep the IN3 stop. Measure the laser's stop time (664 F1). If it is slow, add a relay contact in the J3 lead. Never pull J2 or the head's supply plug live, or flash the Pico with the head's supply on (PR 653 rule A7, not yet written as a rule anywhere else) | Before first light at power |
| 3 | 665 S3; 666 C-02 (must); 667 B8 | No heartbeat source, USB lead or hub is on any list, so P2 never sets and the board can't arm | IN4 is R44 470 Ω into U44 (`design.py:417-421`), J4 pins 4 and 5 | **No** | Two Pico 2 boards (the adapter and the bench set), USB leads, a powered hub. Wire 851 gets its source (GP15) and a return core to J4 pin 5 | Jan 4 order at the latest; needed for any armed test of the head |
| 4 | 665 S4; 666 C-05; 660 C-28; 664 F10 and item 18; 661 (passed on) | PERMIT RESET can't be pressed with the lid on, and no list wires J9 | SW2 and J9 are on BTN_RC (`design.py:497-504`), with `RESET_INPUT = False` (`:22`). The latch U56 is clocked by the button's edge (`:487-490`), so a stuck button plus a dip in the field 24 V doesn't set it again. Round 4's problem doesn't carry over | **No** | A box-wall button to J9 (only a hole), or a station button through an opto or relay across J9 (system review W2). Until then, SW2 with the lid off | Decide before the box or hood is machined (Jan 4-6); parts on the Jan 4 order |
| 5 | 665 L1; 666 C-16a (should) | The 11.4 mm status cable doesn't fit the hood's M16 EMC gland (4.5-9 mm) | The hood has three M16 glands in 16.3 mm holes. The J4 and J1 glands are about 22 mm apart (`enclosure/out/enclosure_bom.csv` lines 4-6) | **No** | A shielded six-core cable of 9 mm or less. The other route, an M20 EMC gland (7-13 mm) in a 20 mm hole, probably won't clear J1's gland. The cable PR 506 names for STATUS IN (12 cores, its add A41) is probably on no list either (667's evidence files) | Before the hood is cut |
| 6 | 665 S1 (should) | The O2 instruments' and the Pi's grounds return through USB grounds. One path runs through the board: Pico USB, GND, then J1 pin 2 and R37 to the box and PE | R37 0 Ω, GND to CHASSIS_E at MH3 (`design.py:149`, `:523`) | **No** | One 18 AWG wire, X3:39 to X2:7 (PR 506) | Cabinet wiring, Jan 5-7 |
| 7 | 665 L3; 664 item 14 | R37 makes a second 0 V-PE bond | R37 0 Ω is fitted, C51 is not fitted, and the note reads "(or 1M)" (`design.py:149`) | **No.** No BOM change | Choose one bond. Record it, or fit 1 MΩ for R37 and fit C51 on the boards that go in the cabinet | Before cabinet wiring |
| 8 | 665 E5 (later); 664 item 12 | Swapped wires in J1's plug put +24 V on board GND, which R37 bonds to PE and USB bonds to the Pi: a short that bypasses F1 and D1. The 24 V bus has no DC fuse | F1 and D1 are in the + leg only (`design.py:115-127`) | **No** | A 1-2 A fuse terminal in the + core of J1's lead. Check the plug's polarity before it first goes in | Jan 4 order; before first power in the cabinet |
| 9 | 665 S2 (should) | Valve G-04's coil, sensed on IN2, has no suppressor: -276 V to about 2 kV across R42, rated 200 V. If R42 opens, IN2 reads "valve shut" and the gate stays blocked | R41-R43 4.7 kΩ 1206, with a 1N4148W across each input (`design.py:410-415`). IN3 on K3's coil node stays inside R43's 200 V (circuit review, `1ae3dd1`) | **No.** The fix belongs at the coil | Diodes or suppressor plugs on all four valve coils | Jan 4 order; before the valves are switched with the board connected |
| 10 | 665 L6; 663 O-2 (should; must if a battery pack is fitted); 664 item 7; 663 L-15 (later, suspected) | The analyzer's alarm relay ships non-fail-safe, so a dead analyzer reads "O2 OK" on IN1. A 10 A contact switching IN1's 4.4 mA may also read open now and then; that fails safe | IN1: 4.7 kΩ from 24 V (`design.py:406`, `:412`) | **No** | Set SW6-1 to fail-safe and wire COM 26 / NO 27. Check that IN1's LED goes dark with the analyzer unplugged. If the input chatters, add a wetting load across it at the terminals (about 1.2 kΩ, 1 W) or a small-signal relay | Cabinet wiring, Jan 5-7 |
| 11 | 665 L7 (later) | 24 V on X4:30 (IN4) burns R44 (1.1 W). That fails safe: P2 drops | R44 470 Ω 1206; the silkscreen gives 3.3-5 V | **No** | Tag X4:30 "5 V max" | Cabinet wiring |
| 12 | 666 C-31 (later); 660 E-04 and its PR 649 row; 664 items 20-22 | PR 649's bring-up kit is written for rev A. It fails a good round 6 board, which reads 0 Ω across U20 pins 5-6. It has no ±15 V set-and-meter step, and it runs with J3 plugged | U20 UCC5304 pins 5 and 6 are both GND_L (`design.py:347-351`) | **No** | Rewrite the kit for round 6. Add the laser-input step (row 1) and the ±15 V step. Unplug J3 for bring-up. Put BENCH item 10 before item 8 | Before the boards arrive (about Jan 12) |
| 13 | 666 C-03, C-26 (must), C-28; 662 F14 (must), F5, F2; 664 F2; 660 C-08 (must, before the first power check), C-21a and b | Programs and the calibration grid break the firmware's limits (the 300 W ceiling, 67.77 ms gate-on, the 100 mm/s floor) or burn inside the 15 mm keep-out. The firmware refuses 216 or 298 of 500 coupon layers, and 242 of 366 T3 layers with JP2 fitted (all 366 without it) | Those limits are the firmware's limits block (FW-8, writable only with JP1). The hardware's shortest gate time is 71.9 ms, above 67.77 ms (circuit review, line 182) | **No** | Rewrite the programs to the limits; 660 found one power check that fits them all (a Ø0.5 mm circle, 49 ms bursts). Drop the crosses inside the keep-out, and send the grid through the supervisor. Set S2's field to the lens. Try the gate timer on a train of gates on the bench first (circuit review L7, bench step B-6) | Before first light (S2's first power step, about Jan 13) |
| 14 | 664 item 23 (later); 665 note to the other audits | JP1 left fitted lets the limits be rewritten, and nothing checks for it. STATUS is sampled 100 ns after the clock edge against a 126-290 ns round trip (suspected) | SERVICE goes to the Pico (pin 2, R66; `design.py:158`, `:507`). STATUS comes back through an RS-422 receiver to GP7 (`:265`), and the PIO program sets when it is sampled | **No.** Firmware | Firmware refuses to arm with JP1 fitted. Move the STATUS sampling point, and check it with the head on the bench | Bench gate, inside the head's return window |
| 15 | 664 F1, F3 (must, documents); 660 E-01 | The LSO sheet gives a 20 ms stop and a hardware /STOP that round 6 doesn't have | IN3 is firmware only (`design.py:448`; `spec.md:203`) | **No** | Rebuild the LSO sheet from the machine as built, and measure the stop time | Before the LSO packet goes out (on hold) |
| 16 | 667 B8, B10 (should); 660 C-16, E-03 (should) | Round 6 isn't ordered, and only it can drive the used head before the head's return window closes: the audits' files give Jan 17-21, Jan 21-25 and about Jan 27, and 660 reads about Jan 23. The board's J1, J3 and J4 plugs, the XY2-100 cable and its DB-25s have no vendor on the Jan 4 list, with a day or less of slack (B10). JLCPCB's Dec 24 suspension of epoxy-filled vias doesn't touch this order | The order form asks for **Plugged** vias. Its remark covers U1's four thermal vias and says no other via is in a pad (`order/ORDER-FORM.md:32-34`) | **No.** This is a reason to order now | Order this week. Buy with it the J1, J3 and J4 plugs (Phoenix 1757019, 1803594, 1803604), the DB-25s for the XY2-100 cable and the laser's USB to RS-232 cable. Ask the cable's ship date, and keep the DB-25 bench stand-in (list line 12) if it is later than Jan 8. Order the cables from `jan4-changes/power.csv`, not the RTC4-era rows: J2 and the head's DIGITAL IN are both female, so the XY2-100 cable is male-male with five pairs (660 E-03). Decide the head's ±15 V supply (S9 ripple). Re-date the RTC4 fallback rule, which fires on Jan 12 | This week |
| 17 | 663 P-1 (should) | A hopper park sensor needs an input, and the board has none spare | IN1-IN4 are all assigned (`design.py:406-409`) | **No.** 663 itself prefers the laser's enable chain | Read the sensor on the Pi, or put it in the enable chain | Before the first powder build |
| 18 | 661 M-05, F-02, O-4 (must-fix for the callout); M-18 | The head's plate MK-09a has no window for the plugs in the head's DIGITAL_IN (the far end of J2's cable) and POWER IN, and it covers POWER IN. MK-09d has no slot over the plug. The laser-cut files on the Jan 4 list predate the fix | Not the board: J2 and its cable are as drawn | **No** | Redraw MK-09a and MK-09d, and keep them (with MK-09f and MK-02e) off the Jan 4 order until then | Before the plates are ordered (Jan 4) |
| 19 | 660 E-10 (later) | Round 6's note says the heartbeat is "10 Hz or more"; the rest of the machine says 20 Hz or more and sends 50 Hz. Against the board's shortest window (162 ms), 10 Hz survives no missed edge | The note is in `design.py:409` and the schematic text (`gen_sch.py:324`), not in the order files | **No.** Only the note is wrong | Run the heartbeat at 20 Hz or more (PR 556 sends 50 Hz); correct the note in the next round's files | Before the heartbeat is wired |
| 20 | 660 E-13 (later, suspected) | Three ground schemes for the head's data link | The board's head side is isolated, with 1 MΩ and 4.7 nF to chassis (R23, C32 at MH2), and J2 has no ground pin | **No.** The board is the one 660 calls current | At the head's arrival check, test POWER IN pins 3, 7 and 8 to the head's case. If open, bond the ±15 V midpoint to earth at one point, and correct PR 556's sentence | Head's arrival check |
| 21 | 660 (its io-list diff; no row follows it up) | PR 517 maps the DAQ's channel 7 (MCC 128) to the board's PERMIT_OK. Round 6 has no such output | PERMIT reaches only the Pico (R64 to GP0, `design.py:505`) and a test point (`:517`) | **No.** The host already gets the permit state over USB | Correct PR 517's I/O list to read the permit from the Pico | Before the DAQ is wired |

Not about the board, so not in the table:

- the head's ±15 V (660 E-04, 665 L5/E3, 666 C-19), except as the bench step in row 12;
- the DE-9 mix-ups (665 L4 and L9, 664 item 17);
- the analyzer on battery and the room monitor's relay (665 E13 and E15);
- the E-stop's reach and the chain's PL (664 F8 and F9).

Found fine:

- 661: round 6's outline, holes, J1 to J9, Pico and button sit where the 1590D design expects (20 of 20 positions).
- 660: the 18 firmware pins and 59 connector pins match round 6, and the mating plugs on the Jan 4 list fit.
- 666: the board blocks the gate on every input or program failure.

## 2. Stock

Read with `part-checks/stock_read.py`, following "Stock" in `order/ORDER-FORM.md`. The runner was not refused and
no tunnel was needed. The outputs are in `pre-order-dec28/` (stock and need only, no prices).

| Boards | Read (UTC) | Lines read | Short | Flags | Exit |
|---|---|---|---|---|---|
| 5 | 03:49-03:54 | 85 of 85 (78 LCSC numbers) | 0 | 2 | 0 |
| 4 | 03:54-03:59 | 85 of 85 | 0 | 2 | 0 |

- **U20 (C2878299): 105 at JLCPCB**, down from 130 on Dec 26. That is 21 times the need for 5 boards and 26 for 4.
  It is still the thin line, so order soon.
- L1 (C83451) has 772 and still no LCSC record (flagged on Dec 26 too).
- The next thinnest lines, for 5 boards:

  | Line | Stock | Times the need |
  |---|---|---|
  | C77273 (U10, U12, U51, U52) | 1163 | 58 |
  | J2 (C77838) | 382 | 76 |
  | U50 (C2859595) | 462 | 92 |
  | A1 Pico 2 (C41407547) | 979 | 196 |

## 3. Upload files: unchanged

Branch `study/scan-controller-rev-a1` is still at `43c39a4`, and `order/` last changed in `7cfebea`. All 21 files
pass `sha256sum -c SHA256SUMS`:

| File | sha256 |
|---|---|
| zip | `f55a3d2c3da51fc6284a5d51e64239b007b391cf4e08d9a43a3aeefb1e2ef443` |
| BOM | `f4cae1318882a814279f3879ba4c1ec9922af920d0d6610558a34b6a60d05a1d` |
| placement | `5e19019fd29774c2c2330ecd2be2aa31690b741581299c5bcae421a70482d930` |

## 4. Off the board, before J3 or the laser is connected

1. **Now:** measure the laser's BNC gate input and ring out its DA-15 (ANALOG CONTROL), and keep J3 unplugged
   until both are written down (row 1).
2. **This week, with the board order (Jan 4 at the latest):**
   - the J1, J3 and J4 plugs;
   - the DB-25s and the XY2-100 cable (ask its ship date), and the laser's USB to RS-232 cable;
   - two Pico 2 boards, USB leads and a powered hub;
   - a 1-2 A fuse terminal for J1's lead;
   - suppressors for the four valve coils;
   - the PERMIT RESET parts;
   - J4's plug by the bench gate, not by Jan 25 as the list has it (arming needs IN1 to IN4), and a spare
     J3 and J4 plug (the list has two each);
   - the box line (list line 211) written out part by part: the hood, the M16 EMC glands, the M5 ground stud,
     the standoffs and the gasket (only the 1590D itself was looked up);
   - for the bench gate, if the lab has none: a two-channel scope, a current-limited 24 V supply, a ±15 V
     supply limited to 0.5 A and three 24 V jumpers;
   - a status cable of 9 mm or less;
   - a slim micro-B USB lead for the Pico (overmold 11 x 8 mm or less, straight for 10 mm), which no list has
     (665 L8; `enclosure/README.md` line 146), and the 4 mm² strap from the box's ground stud, which no wire
     list has;
   - a sixth hole in the station box if PERMIT RESET goes there (the listed 5-hole box also shows no stock);
   - the head's ±15 V supply.
3. **Before the box or hood is machined (Jan 4-6):** where the RESET button goes (a box-wall hole to J9, or the
   station through an opto), and the status cable's gland. Keep the head's plates MK-09a and MK-09d off the Jan 4
   order until they are redrawn with room for the head's plugs.
4. **Cabinet wiring (Jan 5-7):**
   - X3:39 to X2:7;
   - the analyzer relay set fail-safe on 26/27, with IN1 tested dark;
   - wire 851's source and return;
   - X4:30 tagged "5 V max";
   - one 0 V-PE bond (R37);
   - J1's polarity checked.
5. **Before the boards arrive (about Jan 12):**
   - PR 649's kit corrected for round 6, with the laser-input and ±15 V steps;
   - the same laser-input step in `ROUNDS.md`'s bench gate;
   - the head's bench test written for an unarmed board, or for three 24 V jumpers plus the heartbeat adapter.
6. **Before first light:**
   - the firmware items in rows 2, 13 and 14;
   - the laser's stop time measured, then the decision on a gate-lead relay;
   - the LSO sheet rebuilt.

## What this check did not do

- It re-ran none of the audits' scripts or simulations.
- It did not read IPG's or SCANLAB's documents again.
- It did not check 664's last, unchecked edits beyond the rows that touch the board.
- Each audit was read for the board, its connectors, supplies, hood and cables, not for the rest of FT-1.
