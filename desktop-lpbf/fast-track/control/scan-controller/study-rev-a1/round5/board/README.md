# Round 5, review 1 of 2: the round 4 board and its order files

**Answer (17:03 UTC, Dec 25 2026).** I found no reason for the round 4 board to come back unusable, and no reason
for the assembler to stop it. There is no must-fix and no should-fix finding on the board or in the order files.
Every finding below is "later" by `ROUNDS.md`'s definitions, and all but three small ones were already known to an
earlier review.

**From the board and order files' side: order round 4 as it is.**

That line covers this half only. The circuit and the machine around it are the other review's
(`../circuit/`), and `ROUNDS.md`'s open should-fix No. 13 (the gate optocouplers outside their specified supply
range, with its bench gate) is on that side. Nothing here was built or measured: every number is measured on the
files, read from a data sheet, calculated, or suspected, and says which.

A fresh review of `../../round4/` (the board, the schematic source and `order/`), asked for in
[issue 551](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/551#issuecomment-8069320254). I had not
worked on this board. My own list, [`COLD-FINDINGS.md`](COLD-FINDINGS.md), was written and pushed (16:01 and 16:16
UTC) before I opened `ROUNDS.md`, `review/`, `round4/adversarial/` or `round4/checks/`. It is left as it was
written; the corrections to it are in this file.

![The top side, drawn from the order Gerbers](img/top_from_order_gerbers.png)

*The top side as JLCPCB would make it, drawn from the order zip by `checks/draw_board.py` (silkscreen clipped at
the mask openings).*

## The files reviewed

| File | sha256 | Changed while I worked? |
|---|---|---|
| `round4/scan-controller.kicad_pcb` | `bd74dd59f3a95f7ac8bc34a3aa88fbdd9e2cf03c41b98d27895b140aa835e4dd` | no |
| `round4/order/scan-controller-gerbers.zip` | `8edd1ae9d3c51b8dddd41074b5ca49a4e4ee9933a5cbc050eb4fce42ac772c02` | once (commit `0f7f78c2`, which reached me at 15:31 UTC): the paste was taken off the seven unfitted parts' pads. I compared old and new with my own Gerber reader: copper, mask, outline, drill and silkscreen are identical. Everything here is on the new zip |
| `round4/order/jlc/scan-controller-bom.csv` | `640b53920b6db98a2b4694da518009ff8d2085096a88a17dd1e7eab3e22b435a` | no |
| `round4/order/jlc/scan-controller-cpl.csv` | `bd2d94d8c24133cb5249a9cd236cf91fe86bbd90556a073c6b43a600550d3989` | no |
| `round4/order/ORDER-FORM.md` | `bbc5cd72d4719cca0c31aeffc6ddb4f2f35d3f9d8b8753b917d274c93a44a885` | seven times, after round 4's adversarial passes 2 to 8 (commits of 15:14, 15:44, 16:04, 16:18, 16:36, 16:52 and 17:03 UTC). The fourth took in two points of my cold list (C-1's shell overhang and C-4). I read the whole form again after the sixth, and the seventh's diff (its time stamp and one sentence on reading the stock reader's output). Round 4's own loop ended with pass 8: no must-fix and no should-fix |

`sha256sum -c SHA256SUMS` in `round4/order/` passes (21 files), checked again at 17:03 UTC.

## Findings

Classes are `ROUNDS.md`'s: must-fix if the board could fail, hurt someone, damage the laser or scan head, or be
refused by the assembler; should-fix if it would cost a day or more on the bench or a respin; everything else
later. **Must-fix: none. Should-fix: none.** So there was nothing to confirm a second way under that rule; the
two findings with any consequence (C-1 and C-9) each rest on more than one independent source anyway, named below.

| No. | Place | What goes wrong | How I know | Smallest fix | Class | New or known |
|---|---|---|---|---|---|---|
| C-1 | J2, the DB-25 | The flange of the part JLCPCB fits (Connfly DS1037-25FNAKT74-0CC, C77838) is 1.16 mm **inside** the board edge, so a panel cannot rest on it. The pads, holes, numbering and gender are right, and a cable plugs in on the bench | data sheet (Connfly's drawing: 8.10 mm from the flange face to the near pin row; read by me and separately by a helper); JLCPCB library (its body for C77838, placed at the placement row); KiCad's own 7.70 mm variant of the footprint | off the board: a 2.4 mm conductive spacer frame between flange and wall, or J2's own jack screws through the wall (the installed review's fix). My cold list also offered moving J2 on the board: **withdrawn**, see "Corrections" | later | known: Dec 23 review; layout review, finding 13; installed review, `fit/FIT.md` B1; `ROUNDS.md` "Still open" |
| C-2 | J1, J3, J4, J2, the Pico's USB socket | Their fronts lie in four planes: J1's body 0.90 mm past the lower edge, J3 and J4 0.10 mm inside it, J2's flange 1.16 mm inside it, the USB socket level with the right edge | data sheet (Kefa's and Connfly's drawings, Raspberry Pi's) and measured pad positions | none on the board; the box drawing should use these numbers | later | known: installed review, `fit/FIT.md` B2 |
| C-3 | J2 pins 7-13 and 20-25 | J2 carries no ground contact, so the HEAD island's 0 V follows the head only through the signal pins | measured (the netlist) | none here: SCANLAB's pin-out offers no ground on this connector (installed review, `noise/NOISE.md`). Handed to the other review | not a board finding | known |
| C-4 | `order/ORDER-FORM.md` | It did not say: quantity, "Confirm Parts Placement" and "Confirm Production file", what to choose for JLCPCB's order mark, and that every other field stays at its default | read against the files and JLCPCB's form | **done by round 4 at 16:18 UTC** (commit `4a530680`), from this list | later | the two confirmations were known as an order-day item (best-practices review, AS9); the rest new, now closed |
| C-5 | top silkscreen; bottom side | 29 texts are under JLCPCB's 1.0 mm (20 part references at 0.8 mm, J4's pin numerals at 0.8 mm, J3's at 0.7 mm). The pin **names** at J3 and J4 are 1.0 mm, so wiring does not depend on the small digits. The bottom side has no print at all | measured (board file); JLCPCB's capability page | none for this order | later | known: `round4/checks/TABLE.md`; adversarial pass 2 |
| C-6 | PS1 | JLCPCB's C512048 is RLT's B0505S-1WR3, rated 1000 VDC for a minute, not 1500. Pins, pitch, holes and body side are right for both makers | data sheet (RLT p. 1-2; EVISUN for PS2) | text only: `design.py` lines 230 and 288 still note "1.5 kVDC" | later | known (the spec was corrected on Dec 17; installed review); the stale notes in `design.py` are new |
| C-7 | C33 at PS2; D7 and R68 at PS1 | Pads stand 0.6 to 0.7 mm from the modules' body ends (0.21 mm at the end of the makers' tolerance). Nothing overlaps at any tolerance | data sheet bodies against measured pads; JLCPCB's library bodies: the smallest body gap on the board is C19 to PS1 at 0.83 mm | none: all five neighbors stand exactly where JLCPCB's collision check accepted them for the Dec 23 order | later (a note) | known in kind (layout review, section 6) |
| C-8 | buck and decoupling | C3's path to U1's VIN pin runs through vias (3.8 mm and 5.5 mm from the pins); six bypass capacitors are more than 5 mm from their pin (U20's nearest is 7.0 mm away); WD_HB runs 37 mm on the bottom layer with no copper beside it on In2 | measured (`checks/decoupling.py`, `checks/return_paths.py`) | none for this order | later | known: layout review, finding 6; placement review, `PASSIVES.md` and finding 13 |
| C-9 | U30 (AMS1117-3.3, HEAD island), C20 | Its only output capacitors are ceramics. The maker names a 22 µF solid tantalum for stability and gives no ESR range, so the 3.3 V rail of the five RS-422 parts could ring or oscillate. A meter would still read 3.3 V | data sheet (AMS1117 p. 4, "Stability"; second source: TI's LM1117 sheet asks for 0.3 to 22 Ω of ESR); measured (the netlist: C20 and eight 100 nF, nothing else). Suspected, not simulated: there is no maker's model | no change to the order. **One bring-up line:** scope on TP30 against TP31, AC-coupled, with the cable to the head unplugged and plugged. If it rings or oscillates, replace C20 by hand with a 22 µF tantalum, case A, 6.3 V or more, positive end on pad 1 (the pad toward U30) | later | the fact is known since Dec 17 (`design/spec.md` section 7; Dec 23 review; best-practices PW6). **New:** it is in neither `ROUNDS.md`'s "Still open" list nor the bring-up checklist, whose newest version (PR 649) reads TP30 with a meter only |
| C-10 | CHASSIS copper at J2's shell and MH2 | It is 0.30 mm from HEAD copper on all four layers. The two are joined on purpose by R23 and C32, so this gap, not C32's 1 kV, limits a transient between the box and the head's 0 V | measured (`checks/barriers.py` with J2 as a barrier part) | next revision: 1 mm or more | later | known: layout review; Dec 23 review; best-practices |
| C-11 | MH1, MH4 | The two upper mounting pads have no net | measured (rebuilt netlist and board file) | none for this order | later | known: Dec 23 review |
| C-12 | U22, R20, R34, the green LEDs, the one-shots' capacitors | Parts near a rating or dim: U22 0.24 W typical and 0.43 W worst against 0.4 W; R20 and R34 reach 0.1 W at 3.46 V and 32 mA; four green LEDs run at 0.4 to 0.8 mA | calculated from data sheets (`footprints/B/REPORT.md`) | none for this order; U22's case temperature at bring-up | later | known: best-practices review; adversarial pass 2; placement review |
| N-1 | `round4/field.kicad_sch`, the notes at J4 | The sheet still says "the four 24 V inputs" and "R44 (4.7k) ... D44 lights". The board has R44 = 470 Ω, no D44, and IN4 is a 3.3 to 5 V input. The **silkscreen** is right ("5 V max" at IN4) | read against the netlist and the board | text only, when the source is next opened | later | new |
| N-2 | U23's pin-1 triangle | It stands beside U20's unconnected pad 4. It points at U23, and U20 has its own notch mark | looked at the drawn silkscreen (`checks/polarity_marks.py`) | none | later (a note) | new |

Details, pages and numbers for C-1 to C-12 are in [`COLD-FINDINGS.md`](COLD-FINDINGS.md).

## To carry along with the order (no file changes)

1. **On the day:** run JLCDFM's board check on the final zip, and read the stock again. Both are already in the
   order form. JLCDFM has not seen this zip. Its assembly check (run by hand at 15:05 UTC, recorded in
   `ROUNDS.md`) saw this BOM, this placement file and the zip from before the paste change; my own comparison of
   the two zips finds them the same in copper, mask, outline, drill and silkscreen, so the gap is the paste
   taken off the unfitted parts' pads and nothing else.
2. **In JLCPCB's placement preview, look at ten parts.** They are the only ones that differ from what JLCPCB
   accepted for the Dec 23 order: Q2, R8, R9, U20, U21 and U50 (new part numbers), and C4, C5, C10 and D3
   (moved; C5 and D3 also turned). Of the placement file's 190 rows, 184 are character for character the rows of
   the accepted file; the six that differ are C4, C5, C10 and D3 (their new places) and Q2 and U50 (Mid X by 0.08
   and 0.04 mm, the new parts' library origins) (measured). Also C1's "+", and decline any offer to turn D5, D6 or
   D9, as the form says. U22 and U30 will show 0.72 and 0.18 mm off KiCad's origin: that is right, JLCPCB's
   library origins differ and the leads land on the pads.
3. **Bring-up list:** add C-9's line for U30, and have five 22 µF tantalum capacitors (case A, 6.3 V or more) on
   the bench before the boards arrive, so that a ringing U30 costs minutes and not a wait for parts.
4. **Box drawing:** C-1 and C-2's numbers.
5. **Schematic source, when next opened:** N-1 and the "1.5 kVDC" notes (C-6).

## New, known, and earlier conclusions I think are wrong

- **New:** N-1, N-2, the order-form gaps of C-4 (closed), the stale notes of C-6, and the missing bring-up line of
  C-9. None is more than "later".
- **Known:** everything else, with where it was known in the table above.
- **Earlier conclusions I think are wrong: none.** I tried these against my own measurements, made with my own
  Gerber reader and scripts, and each held:

  | Earlier statement | Mine |
  |---|---|
  | DRC with parity 0 / 0 / 0 (`round4/checks/TABLE.md`) | 0 errors, 0 unconnected, 0 parity on a copy; 22 warnings (2 slivers, 1 stub, 19 silkscreen) |
  | Netlist rebuilt from the Gerbers: 0 shorts, 0 opens | the same, from the zip and JLCPCB's library pads only, against a fresh schematic netlist (164 nets) |
  | No via in a surface-mount pad but U1's four | 350 of 354 vias covered by mask on both sides; no via hole within 0.2 mm of a mask opening; the four are U1's |
  | 29 texts under 1.0 mm; 24 of 24 test points named | 29; 24 of 24 (`checks/label_checks.py`) |
  | Every part reference within 1.0 mm of its part, test points apart | all 203 within 0.4 mm of their own courtyard |
  | Isolation 3.5 mm, with exceptions at PS1, PS2 and U32 | the same exceptions (see "Corrections") |
  | Copper per layer 81.8 / 89.4 / 79.6 / 85.3 % (layout review) | 81 / 89 / 80 / 85 % |
  | D5, D6, D9 are numbered anode-first in JLCPCB's library and placed right | the same, by pin name |

  Three numbers differ by definition only. `TABLE.md`'s 2.827 mm is the smallest gap between two domains' tracks,
  vias and pours; with pads counted the smallest away from the supplies' pins is 2.394 mm (below). The order form
  gives J1's body as 1.16 mm past the edge by JLCPCB's body outline; Kefa's drawing gives 0.90 mm. And 15 test
  points' own numbers (TP19, TP21, TP44 and others) stand 1.2 to 2.4 mm from their own courtyards, because the
  signal name stands between; I looked at all 24 and each reads as one block with its pad (`img/test_points.png`).
- **Three things earlier passes said they could not check, checked here:**
  - C1's polarity ("the order gate cannot verify pin 1 of that can"): JLCPCB's library footprint has its "+" and
    chamfers at pad 1, the placement row puts pad 1 on +24V, and the printed "+" is at that pad.
  - Whether J2's flange reaches below the board's top surface: in Connfly's drawing its lower edge is level with
    the seating plane.
  - Where U22 and A1 land: every lead of both is on its pad at the placement row.

## Corrections to my own cold list

1. **Isolation.** I wrote "3.5 mm or more between every two islands on every layer and between neighboring
   layers, except 0.94 mm at PS1's and PS2's own pins". That was too broad. Measured on the Gerbers, with pads
   counted (`checks/barriers.py` now prints every spot under 3.5 mm):

   | Between | Smallest gap | Where |
   |---|---|---|
   | LOGIC and HEAD, LOGIC and LASER | 0.94 mm | PS1 and PS2, pin 2 to pin 3: the modules' own pin spacing, on all four layers |
   | LOGIC and LASER | 2.39 mm | the logic ground pour around PS2's pin 2, to pin 3's pad (bottom and inner layers); 3.27 mm on top |
   | LOGIC and HEAD | 3.00 mm | U32's own pads (KiCad's SOIC-8 land), three pad pairs, top layer |
   | LOGIC and HEAD | 3.14, 3.39 and 3.48 mm | the ground pour beside U32; H_STATUS over +5V on In2 under U32; +5V to +5V_H at PS1 on In2 |
   | everything else between two islands | 3.5 mm or more | |

   The smallest gap anywhere is still the 0.94 mm at the supplies' pins, so none of these changes what the
   barriers withstand. Round 4's own table lists the same exceptions.
2. **C-1's board fix is withdrawn.** I offered moving J2 1.6 to 2.2 mm toward the edge. The installed review
   shows that with J2 moved out the board no longer goes into the 1590D flat (the shell would reach 5.9 mm past
   the wall's inside face against 5.42 mm of room, `fit/FIT.md`). The fix belongs at the box.
3. **Shared part numbers (C-12).** Six part numbers sit on more than one BOM line (five on two lines, one on
   three), 13 lines in all, not "five". In each case the one part meets the strictest line.
4. **The "J6" text.** I wrote that it stands closer to D4's pads than to J6. Measured, it touches J6's own
   courtyard and is 0.23 mm from D4's: nothing to fix.

## What I checked, by the six items

All with my own scripts in `checks/`, none of the repository's earlier check scripts or their saved results.

1. **Footprints against the makers' drawings.** 78 part numbers: 18 by the first helper (`footprints/A/`: the
   Pico 2, the isolators, PS1, PS2, U1, L1, C1, J2, the terminals, the optocouplers, the headers, SW2, F1), 60 by
   the second (`footprints/B/`: every diode, LED and transistor, the regulators, reference, DAC, op-amp, gate
   driver, RS-422 parts, logic, and the capacitor and resistor lines), and my own separate reading of the pin
   tables and drawings of 29 of the part numbers that would ruin the board: the three isolators, PS1, PS2, J2,
   the three terminals, U1, U27, Q2, U50, U30, the RS-422 part, U22 and the gate optocoupler in the cold pass;
   then, after it, the one-shot, the two AND gates, the Schmitt inverter, the flip-flop, the DAC, the reference,
   the op-amp, the field optocoupler, the TVS array, Q1 and the RESET button, and the Pico 2's 40 pins by name. Pads, holes,
   pin 1, numbering and polarity: nothing wrong. No enable or strap pin sits at a wrong level either: the
   isolators' and gate optocouplers' enables are high, the four RS-422 drivers are enabled with their receivers
   off, the one receiver is enabled with its driver off, and the DAC's feedback pin is tied to its output (the
   netlist against the pin tables). For every IC the pin names in JLCPCB's own library symbol agree with the
   data-sheet pin map, a reading that does not depend on the helpers'. Heights are from the makers' drawings
   where the cold list names one (PS1, PS2, J2, the terminals) and from KiCad's 3D models for the rest.

   Two more readings of my own, made last because each is a fault this board has had or nearly had
   (`data/parts_table.md` has every pad's net and hole):
   - **Each diode's direction in the circuit** (27 diodes and LEDs, from the board's nets). D1 passes +24V_F to
     +24V. The three one-way TVS diodes have their cathodes on the protected line and their anodes on that
     island's 0 V: D2 on +24V, D10 on AOUT, D11 on GATE_OUT. D3 passes +5V to the Pico's VSYS. Every LED points
     toward its 0 V; D41 to D43 are in series with their optocoupler's LED, both pointing toward 0V_F. D51 to D54
     lie reversed across the four field inputs. The five fitted SM712 arrays have pins 1 and 2 on one RS-422
     pair and pin 3 on GND_H. The optocouplers' LEDs: anode on pin 1 (EL357N) and pin 2 (6N137S), as the data
     sheets number them.
   - **Each through-hole against its pin** (board file and makers' drawings): J1 1.6 mm for 1.0 mm square pins
     and J3 and J4 1.4 mm for 0.8 mm pins (Kefa's own sizes; rev A's were 1.4 and 1.2 mm);
     J2 1.0 mm for its 25 contacts and 3.2 mm for its two board locks; PS1 and PS2 1.0 mm for 0.5 by 0.3 mm
     pins (the makers' size); the three 2-pin headers 1.0 mm for 0.64 mm square pins.
   - **SW2, the RESET button** (XKB TS-1187A, C318884), whose four leads are joined in pairs inside the part.
     XKB's drawing joins A to B (the two upper leads) and C to D (the two lower ones), and the switch closes
     between the pairs. The footprint numbers both upper pads 1 and both lower pads 2, with `BTN_RC` on the
     upper pair and GND on the lower, so the button reads open until it is pressed. The pads are XKB's own
     layout (1.0 by 0.75 mm at 3.0 and 1.875 mm from the center). It is the 1.5 mm high version, and J9's
     8.6 mm pins stand 6 mm from its center, so a pen tip is easier than a fingertip.
2. **The order files on their own.** From only the zip, the BOM and the placement file, with JLCPCB's library
   footprint for each part number: 190 designators in the BOM = 190 placement rows = 190 fitted schematic parts;
   634 of 634 JLCPCB pads land on copper; the netlist rebuilt from copper and drill has no open and no short
   against a fresh schematic netlist. Each of the 85 BOM lines is the part, value, voltage rating and package the
   schematic means. Against the files JLCPCB accepted on Dec 23: the same 16 file names in the zip, the same
   header lines in the Gerber, drill, BOM and placement files, no unplated hole in either, and only the ten parts
   named above differ in the BOM or the placement file.
3. **Power and layout.** The buck's values against TI's data sheet (calculated: 4.99 V out, 396 kHz, starts at
   12.4 V; the ripple network R6, C7, C8 gives 30 mV at the feedback pin at 24 V in and 23 mV at 12.4 V, against
   TI's 20 mV typical and 12 mV minimum; C7 is at its 3.3 nF minimum), its loops, track and via current, what
   lies under every fast net, the nearest capacitor to each supply pin, isolation, copper per layer, thermal
   relief on every plane-connected through-hole pad, and JLCPCB's fabrication limits (nine distances, all inside).
   I also drew the two inner layers and the bottom copper from the order Gerbers and looked at them: In1 is four
   unbroken ground islands, In2 carries the supply tracks between pours, and no copper lies in any barrier strip
   on any layer except at PS1's and PS2's own pins.
4. **Assembly.** Paste on all 582 fitted surface-mount pads but the Pico's TP2 and TP3 (deliberate), none on a
   through-hole or unfitted pad. The Pico 2's 40 paste openings are 2.2 by 3.8 mm on 1.6 by 3.2 mm pads (measured
   on the paste Gerber): 163 % of the pad, which is what Raspberry Pi's Pico 2 data sheet asks for (section 3.2,
   Figure 6), so they are larger than the pads on purpose. Every pour meets its pads through 0.4 mm spokes,
   except the four mounting pads, U1's heat pad and U22's tab, which are solid on purpose (board file): small
   parts are not heated unevenly, and hand rework is possible. A mask opening over all 837 pad faces; mask webs
   of 0.15 mm; JLCPCB's library
   bodies at the placement rows (no overlap; smallest gap 0.83 mm); tall parts beside small ones; the mating
   plugs' widths and reach; the room between the connectors' courtyards along the edge (J2 to J3 25.9 mm, J3 to
   J4 9.8 mm, J4 to J1 4.6 mm; the plugs are no wider than their headers); washers at the mounting holes.
   Under the Pico 2, which lies flat on the board with bare test points on its underside: no mask opening
   inside the module's 51 by 21 mm body is over anything but the Pico footprint's own pads, no other part's pad
   lies there, and the footprint's 13 pads beyond the 40 pins (four for the USB shell, three debug, six test
   points) have no net, so a touch or a solder joint there connects nothing (`checks/under_pico.py`, measured
   on the top mask and copper Gerbers).
5. **A person's look.** Both sides rendered and drawn from the Gerbers, looked at region by region at reading
   size; then one close-up of each of the 74 polarized or keyed parts with pad 1 ringed
   (`checks/polarity_marks.py`), and one of each test point. Every polarized part has a printed mark at pad 1
   that survives the mask clipping. All 24 test points carry their own signal name nearest to the pad. J1, J3, J4
   and J9 carry pin numbers and names at the right pads, and "5 V max" stands at IN4. Someone can wire, test and
   debug this board from its top-side labels. What a person would miss: any print on the bottom, and pin numbers
   at J2 (pin 1 is the square pad only).

   ![The connector edge](img/connector_edge_j3_j4_j1.png)

   ![The 24 test points](img/test_points.png)
6. **`ORDER-FORM.md`.** Layers, size, thickness, finish, via covering, smallest hole and track, the 85 BOM rows,
   the remark's claims and the rail sides are right against the files. With round 4's changes up to 17:03 UTC I
   find nothing missing, and nothing JLCPCB would stop to ask about that the remark does not answer already.

## What I could not check

- JLCPCB's own DFM and placement preview on these files: I did not sign in, and nothing was uploaded.
- How JLCPCB's line turns a placement row into a placement. Every landing check assumes what JLCPCB documents
  (the library footprint's origin at the row's point, turned counterclockwise). The ten changed parts are the
  ones without an accepted order behind them.
- JLCPCB's real rail options, fees and the remark's length limit.
- Capacitance under DC bias from the makers' curves, and the passives' data sheets beyond value, rating and case.
- U30's stability and U22's temperature: bench only.
- `review/gate/` and `review/system/` I know only through `ROUNDS.md` and the issue thread. They are the other
  review's ground.
- The enclosure CAD itself.
- Nothing was built or measured on hardware.

## How it was done

Cold first, then the comparison. Two helpers, never more than two at once, each given a list of part numbers and
no conclusions; neither started helpers of its own. I re-read the lines I lean on. Makers' data sheets are not
committed: each is named by its URL and page in the helpers' records and the cold list. JLCPCB's library
footprints are read from EasyEDA's public API and are not committed either (source: JLCEDA/EasyEDA Official
Library, https://easyeda.com, https://lceda.cn/). Nothing in `round4/`, `kicad/`, `production/` or `ROUNDS.md` was
changed, no pull request was opened, and nothing was sent to Slack, a vendor or JLCPCB.

| File | What it is |
|---|---|
| [`COLD-FINDINGS.md`](COLD-FINDINGS.md) | the cold list, parts 1 and 2, as written before the earlier rounds were opened |
| `checks/extract_board.py` | reads the round 4 board with KiCad 9.0.8's own loader and a fresh schematic netlist; every part, pad, pin name and net |
| `data/parts_table.md` | that extract as a table: for each part, each pad's position, size, hole, symbol pin name and net |
| `checks/gerber.py` | a small Gerber and Excellon reader written for this review (shapely geometry) |
| `checks/fetch_jlc_footprints.py` | JLCPCB's own library footprint for each LCSC number in the BOM, fetched fresh from EasyEDA's public API |
| `checks/rebuild_from_order_files.py` | rebuilds nets and placement from only the Gerber zip, the BOM and the placement file, and compares them with the schematic |
| `checks/jlc_bodies.py` | JLCPCB's library body for each part at its placement row: collisions between bodies, and bodies over pads |
| `checks/assembly_geom.py` | paste, mask webs, via covering, through-hole pads and hole spacing, measured on the Gerbers |
| `checks/hole_copper.py` | smallest hole-to-copper, copper-to-copper and copper-to-edge distances on the Gerbers, for JLCPCB's limits |
| `checks/barriers.py` | isolation distances between the islands, per layer and between neighboring layers, on the Gerbers; lists every spot under 3.5 mm |
| `checks/return_paths.py` | what lies under every fast net, thermal relief at each through-hole pad, close holes (board file) |
| `checks/decoupling.py` | the nearest decoupling capacitor to each supply pin (board file) |
| `checks/layout_checks.py` | zones, track widths, vias and silkscreen text sizes (board file) |
| `checks/heights_spacing.py` | part heights from the 3D models, courtyard gaps, parts at the board edge (board file) |
| `checks/draw_board.py` | draws both sides from the order Gerbers, for the look at reading size |
| `checks/polarity_marks.py` | one close-up per polarized or keyed part, drawn from the order Gerbers with pad 1 ringed; with `tp`, one per test point |
| `checks/label_checks.py` | the nearest printed text to each test point and to each pin of J1, J3, J4 and J9, with the pad's net; each part reference's distance from its own part and from the nearest other part |
| `checks/under_pico.py` | bare metal under the Pico 2's body that is not one of its own pads; other parts' pads there; the footprint's pads beyond the 40 pins |
| `checks/extra_checks.py` | mask opening over every pad; mounting-hole surroundings; the placement file, BOM and drill files against the ones JLCPCB accepted for the Dec 23 order |
| `img/` | four pictures drawn from the order Gerbers: the top side, the connector edge (two) and the 24 test points |
| `footprints/A/` | the first helper's record: 18 part numbers against their makers' drawings (`REPORT.md`, `parts.json`, its scripts) |
| `footprints/B/` | the second helper's record: 60 part numbers against data sheets and the BOM (`REPORT.md`, written by `make_report.py` from its `parts.json`; its scripts) |
