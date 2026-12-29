# Round 6 board and order files: my own findings, written cold

Fresh review 1 of 2 (the board and its order files), 2026-12-26. This list was written and pushed **before** I opened
`ROUNDS.md`, `review/`, `round5/`, or round 6's `README.md`, `adversarial/`, `checks/`, `circuit-checks/` and
`part-checks/`. I also stayed out of round 6's `out/`, `jlc_bodies.json`, `jlc_footprint_check.py`,
`assembly_checks.py` and `order/jlc/ORDER-CHECKS.md`, and out of round 4's write-ups.

What I did read: `round6/scan-controller.kicad_pcb`, `design.py`, `order/` (the zip, BOM, placement file,
`ORDER-FORM.md`, `SHA256SUMS`, `stock.csv`), `order-overrides.json`, the design-rule file, the plot lines of
`export.py`, round 4's board file and zip (for the comparison only), and makers' data sheets. Every number below comes
from scripts in `scripts/` and the two helper folders, written for this review; none of the repo's own check scripts
was run.

Weights here are in plain words, because the `ROUNDS.md` definitions were still unread: **stops the order or the
board**, **worth changing before the order**, **can wait**. `README.md` restates them with the `ROUNDS.md` terms.

Pushed at 09:59 UTC (commit `f722dab1`). Three helpers worked under the same rule (none opened the files listed above). One had reported
(`footprints-critical/REPORT.md`). Two were still running: the netlist rebuilt from the zip alone (`order-files/`,
interim numbers below) and the remaining diodes, LEDs, transistors and logic chips against makers' sheets
(`footprints-rest/`). Their reports are added under "Addendum" at the end when they arrive, marked as arriving after
this push.

## The short answer

**I found nothing that would bring the board back unusable or stop it at the assembler.** Eleven things can wait; none
needs a file changed before the order. Three things could not be checked from here and belong to the day of the order
(JLCDFM, the placement preview, stock).

## Findings

Lengths in mm. Board frame: origin top left, y down, connector edge y = 100, right edge x = 166.

| No. | Place | What goes wrong | How I know | Smallest fix | Weight |
|---|---|---|---|---|---|
| BR-1 | J2 (DB-25), bottom edge | The fitted connector (Connfly DS1037, a 7.2 mm type) sits 2.2 further in than the footprint's drawing (a 9.9 mm type). Its flange face is at y = 98.84, so the board edge stands 1.16 in front of the flange, and the shell ends 4.74 past the edge. The part seats (the flange's lower edge is level with the board's top face) and a hooded plug goes on (its flange stops at the jackscrews, 3.6 outside the edge). But a panel cannot sit flat against the flange, and an enclosure wall laid out from the KiCad model would be 2.2 off | Measured on the board file (pin rows 9.26 and 12.10 from the edge, boardlocks 10.68) against Connfly's drawing (8.10, 10.94 and 9.52 from the flange face). Second way: JLCPCB's own library outline placed by the placement row ends at y = 104.70 | None for the order. Tell whoever draws the enclosure: flange face 98.84, jackscrew tops 103.64, shell end 104.74. In a later board, move J2 2.2 toward the edge | Can wait |
| BR-2 | PS1 (C512048) | The part bought is RLT's B0505S-1WR3, tested to 1000 VDC. `design.py`'s note says 1.5 kVDC, and PS2 (EVISUN) is a 1500 VDC part. Nothing fails; the LOGIC to HEAD barrier's rating is lower than the note says | RLT's data sheet, page 3, and LCSC's "1kV" parameter (helper report) | Correct the note; or, later, pick a 1.5 kV B0505S | Can wait |
| BR-3 | PS1 and PS2, pins 2 and 3 | The copper of two isolated domains comes within 0.94 here (pad to pad, every layer); everywhere else it is 3.50, and the silkscreen says "ISOLATION BARRIER 3.5 mm". The modules put their input and output pins 2.54 apart, so this is as close as a 1.6 pad allows. Works; the barrier's smallest distance is 0.94, not 3.5 | Measured from the board copper with my own code (`out/isolation_round6.json`, `out/isolation_detail_round6.txt`); the helper measured the same on its own | None needed. State 0.94 where the barrier is described; a 1.3 wide oval pad would give 1.24 | Can wait |
| BR-4 | U1's heat pad | Each of the 4 open thermal vias (0.3 hole) lies inside one of the 4 paste windows. The four barrels can hold 0.31 to 0.45 mm3, more than the roughly 0.25 to 0.29 mm3 of solder printed on the pad, so the joint under the pad may be thin. Electrically nothing depends on it (pin 1 is also GND) and U1 dissipates about 0.3 to 0.4 W | Measured (`out/paste_mask_edge.txt`); volumes calculated for a 0.10 to 0.12 stencil. TI's PowerPAD guidance allows open vias of this size | None for the order. On the first board, feel U1 at full load | Can wait |
| BR-5 | C33 beside PS2; R68, D7, C18, C19 beside PS1 | Pads of 0603 and 0805 parts are 0.56 to 0.75 from the bodies of the two 10 mm tall converters. They are placed before the converters, so assembly is not affected; rework with an iron is cramped, and JLCPCB's spacing check may list them | Measured against JLCPCB's own body outlines (`out/assembly_geometry.json`, `out/jlc_body_direction.txt`) | None | Can wait |
| BR-6 | Silkscreen, the 12 LEDs | No LED has its meaning printed (D4 power, D5 gate, D6 armed, D7 head supply, D8 laser supply, D9 gate out, D41 to D43 inputs, D60 to D62 permit chain). Nothing is printed within 4 of any of them. A person at the bench needs the bring-up document open to read the board's state | Measured (nearest board text to each LED) and seen on the 600 dpi renders | None for the order: keep an LED map in the bring-up document. Add legends in a later board | Can wait |
| BR-7 | Silkscreen, title | The title reads "FT-1 SCAN CONTROLLER rev A1 ... 2026-12" on round 4 and on round 6 alike (all 70 board texts are identical). If both were ever built, only U20's package tells them apart, and the two need different bring-up steps | Object-by-object comparison (`out/round4_vs_round6.json`) | None if only round 6 is built. Otherwise mark the boards by hand | Can wait |
| BR-8 | Mounting | The four M3 holes are at (5, 5), (106, 5), (5, 93) and (161, 93). The top right corner, where the Pico's USB socket is, is 60 from the nearest hole, so the corner flexes when a USB plug is pushed in | Measured | None for the order: hold the board at that corner when plugging in | Can wait |
| BR-9 | `ORDER-FORM.md`, via row | The form says 280 of the 355 vias are within 0.35 of a pad opening; I count 250 measuring from the hole's edge. Either way most vias cannot be plugged under JLCPCB's published rule, which is what the remark is for | My count from the board file (`out/order_form_check.txt`); JLCPCB's capabilities page, read today | None; the difference is a measuring convention | Can wait |
| BR-10 | U34, U35, U36 (RS-422 drivers), C27 to C29 | Each chip's 100 nF sits at the far end of the package, 7.8 of 0.4 track from VCC (pin 8), beside the enable pins instead. U33 (clock) and U38 have theirs 2.4 and 2.8 away. At 2 Mbit/s into 120 ohm the extra supply bounce is tens of millivolts; nothing fails | Measured (`out/layout_checks.txt`) and calculated (about 10 nH, 30 mA in 5 ns) | None for the order. In a later board, move each capacitor to pins 8 and 5 | Can wait |
| BR-11 | Silkscreen, small text | The pin digits over J3 (0.7 high) and J4 (0.8 high) and 20 references (0.8 high; C42, C43, C63, C81, D20, D24, D42, D43, D61, JP1, JP2, R6, R13, R15, R36, R66, R68, TP11, TP15, TP30) are smaller than the 1.0 that JLCPCB's capabilities page gives as its smallest legible text, so they may print blurred. The pin names beside both connectors ("1 GATE", "IN1" and so on) are 1.0 high and carry the same information | Measured (text heights in the board file); JLCPCB's capabilities page, "Minimum text height 40 mil (1.0mm)", read today | None for the order. In a later board, make them 1.0 | Can wait |

For the circuit review (2 of 2), seen in passing and not judged here: J2's ground pins (11, 23, 24) and supply pins
are not connected on the board, so the XY2-100 link has no ground wire of its own (the shell goes to CHASSIS, and
GND_H reaches CHASSIS through R23 and C32); and U30 (AMS1117) has a ceramic output capacitor.

## What I checked and found nothing

| Item | Check, made with my own code unless noted | Result |
|---|---|---|
| 2 | Netlist rebuilt from only the zip's copper and drill files, then compared with `design.py` (helper, interim; `order-files/results.json`) | 162 nets, 688 pins, 0 opens, 0 shorts, by two methods (polygons, and a 20 um raster); planted faults were caught |
| 2 | The zip against the board: fresh plot with the same options, compared line by line | All 16 files identical (dates aside) |
| 2 | KiCad's rule check with schematic parity, scratch copy | 0 errors, 0 unconnected, 0 parity; 22 warnings, the same 22 as round 4 |
| 2 | Board against `design.py`: value, footprint, part number, and the net on every pad | 0 differences in 229 footprints, 785 pads |
| 2 | BOM and placement file against the board | 192 fitted parts = 192 BOM designators = 192 placement rows; 9 unfitted parts in neither |
| 2 | Each BOM line against LCSC's record (`out/bom_identity.csv`) | Value, tolerance, voltage rating and package agree on all 85 lines. Every capacitor's rating is at least 1.6 times the highest voltage its nets can carry. L1 has no LCSC record; its identity rests on JLCPCB's page and Sunlord's sheet |
| 1, 2 | JLCPCB's library footprint for each part number, turned by the placement row (`out/jlc_library_landing.json`) | All 192 rows land on the right pads. Library pin names agree with the nets on every diode, LED, regulator, transistor and IC. D5, D6 and D9 are numbered anode-first in the library; the placement rows put their cathodes on the ground pads |
| 1 | Body direction of the parts that fit their holes both ways (`out/jlc_body_direction.txt`) | J1, J3, J4 open toward the edge; PS1 and PS2 bodies on the side drawn |
| 1 | Critical footprints against makers' drawings (helper, `footprints-critical/REPORT.md`) | Pico 2, U20, U21, U23, U31, U32, U41 to U44, PS1, PS2, U1, L1, J1 to J4, headers, SW2, C1, F1: pads, holes, pin 1, pin functions and polarity all agree |
| 1 | U20 against TI's sheet, by me as well | Pins 1 IN, 2 and 3 VCCI, 4 GND, 5 and 6 VSS, 7 OUT, 8 VDD; pads 1.8 x 0.6, rows 10.65 apart for an 11.5 lead span |
| 2 | Drill files against the board (`out/drill_check.txt`) | 457 holes, all plated, sizes and positions identical; no slots |
| 3 | Isolation: copper of different domains, every layer and layer pair | 3.50 everywhere except BR-3 above; no copper of one domain over another's |
| 3 | Ground plane under signals (In1.Cu) | Each domain's plane is one piece with no slot; the only openings are pad and via clearances |
| 3 | Supply paths solved as resistor networks (`out/under_parts_and_drops.txt`) | Largest drop 47 mV (5 V to PS1 at 0.3 A). The 24 V path is 0.8 and 0.6 track; 5 V, 3.3 V and the isolated rails are 0.4 |
| 3 | Decoupling distance for every supply pin (`out/layout_checks.txt`) | Every IC has a capacitor within 4.8 of each supply pin except BR-10; U20's two new capacitors are 2.7 and 4.8 from their pins. The converters' and regulators' bulk capacitors are 2.3 to 14.6 away, which suits them |
| 3 | Buck loops | The bulk capacitor C1 feeds VIN directly on the top layer. The ceramic C3 is 3.8 from VIN and reaches it through two vias and 5.7 of inner-layer track; the switch node is 10.3 of 0.8 track; the feedback divider is 3.3 from FB. Not tight, adequate for 24 V and under 1 A |
| 3 | Copper balance and thermal relief | 80 to 89 % cover on all four layers, even left to right; pads join pours through 0.4 spokes, and KiCad reports no starved pad |
| 4 | Paste and mask (`out/paste_mask_edge.txt`) | All 587 fitted pads have paste except the Pico's TP2 and TP3 (on purpose); no unfitted pad has any; smallest mask bridge 0.15; copper 0.65 from the edge |
| 4 | Spacing (`out/assembly_geometry.json`) | No courtyards overlap; no pads of different parts and nets closer than 0.5; nothing on the bottom side |
| 4 | Under the Pico 2 | No other part's pad and no open via under the module; its own test lands carry no net |
| 4 | Connector access | J1, J3, J4 plugs enter from the edge; J2 as in BR-1; the USB socket's front is level with the right edge |
| 5 | Silkscreen, top side in 12 tiles at 600 dpi, and the bottom | Every connector pin, all 24 test points and the four blocks are named, and each label sits at the pin it names (checked by position too). Pin 1 marks agree with the pads. All 229 references are printed. The bottom has no text |
| 6 | Round 4 against round 6, every object | Only the gate-isolator change: U20, R12, R31, R33, U27's pins 3 and 4, Q2 out, C81, C82, R39 in, 35 segments out, 51 in, 7 vias out, 8 in, one via reused on another net. Outline, holes, texts, zones' outlines and the other 220 parts are identical. Project, rule and library files are byte-identical |
| 7 | `ORDER-FORM.md` against the files and JLCPCB's published rules | Size, layers, counts, unfitted list, rail sides and the remark's via statements are right. JLCPCB's page confirms the 0.35 rule for plugged vias, rails and fiducials for Standard assembly, and a 0.10 mask bridge |
| 7 | The zip's file names against JLCPCB's KiCad 9 export page | `.gtl`, `.g1`, `.g2`, `.gbl`, masks, pastes, silkscreens, `.gm1` and both `.drl` files are the names that page lists; the inner layers' numbers give the stack order (ground planes second, routing third) |
| 4 | Parts a person must solder after delivery | None. The 9 unfitted parts are options (Ethernet module and its regulator, AUX header, the Z driver and its diode, two optional capacitors). JLCPCB solders the through-hole parts; the bottom side has no parts and every via is covered there, so a wave cannot reach anything but the pins |
| 4 | Plugs side by side on the connector edge | J2 spans x 10.5 to 63.5, J3 90.9 to 107.1, J4 118.4 to 138.6, J1 145.4 to 155.6: 27, 11 and 7 between neighbors, and 2.4 from J1 to the screw head at MH3 |
| 4 | Test points | 24 bare 1.5 pads on the top side, each with mask opening and no paste |

## What I could not check

- **JLCDFM and the placement preview.** Both need a sign-in. The library check above uses JLCPCB's library data, not
  the drawing JLCPCB shows after upload; a reel loaded differently from its library drawing would not show.
- **The live order form.** I did not open it, so the claim that "Tented" is unavailable for this board rests on the
  form's own note.
- **Stock on the day.** U20 had 130 at JLCPCB at 09:04 UTC.
- **Anything on a bench.** No board exists.
- **Enclosure fit.** I do not know where the walls are.

## Addendum: helper reports that arrived after the push

Both helpers returned at about 10:00 and 10:02 UTC. Neither had opened any of the files listed at the top. By then I
had listed the section headings of `ROUNDS.md` (at 09:59, after the push) and read none of its text; I read it, and
the earlier reviews, only after this addendum was written.

**The order files rebuilt on their own** (`order-files/REPORT.md`). The netlist rebuilt from only the zip's copper and
drill files has 0 opens and 0 shorts against the schematic (162 nets, 688 pins), by two methods that share no code
(polygons, and a 20 um raster from gerbv), and all 11 planted faults were reported. BOM, placement file, schematic and
`design.py` name the same 192 parts. Its own library check agrees with mine on all 192 rows. Every fabrication number
is at or inside JLCPCB's published limit. What it adds to the list above:

| No. | Place | What goes wrong | How known | Smallest fix | Weight |
|---|---|---|---|---|---|
| BR-4, again | U1's heat pad | The helper measured the same four open vias under the paste windows, from the Gerbers alone, and would move the paste or the vias before ordering. I keep my weight: the joint may be thin, nothing electrical rests on it, and the bottom of each via is covered | Measured twice, by two people's code | As BR-4 | Can wait |
| BR-12 | The two drill-map files in the zip | They draw legends outside the board (to x = -2.15, y = -124.2). An importer that sized the board from them would read about 168 x 124 instead of 166 x 100. JLCPCB's naming page recommends including drill drawings | Measured; the effect is suspected | None. After upload, check the form shows 166 x 100 | Can wait |
| BR-13 | Silkscreen line widths | 886 footprint outline strokes are 0.12 wide, under the 0.15 JLCPCB states for legible characters; 17 strokes cross the board edge at the connectors and will be cut | Measured | None; cosmetic | Can wait |
| BR-14 | BOM | Six part numbers sit on more than one line (C14663, C15850, C28323, C25804, C25803, C492401). `ORDER-FORM.md` already says to tick all 85 rows | Measured | None | Can wait |

**The remaining semiconductors** (`footprints-rest/REPORT.md`). None of the 50 fitted diodes, LEDs, transistors,
regulators, analog and logic chips (24 part numbers) would be fitted backwards, has a pinout that differs from the
board, or misses its pads. Passed to the circuit review, not judged here: U30's sheet asks for a tantalum output
capacitor; the green LEDs on 3.3 V through 1 k are dim (about 0.4 to 0.9 mA); D11 (15 V standoff) sits on a line
driven from the unregulated 12 V rail.

**Eight rows of my own library check** fail its strict same-number test, and I had resolved each by hand before the
push; `out/jlc_library_exceptions.txt` now prints them pad by pad: A1 (the library draws its lands 0.40 further out,
and has three debug pads where the board has unconnected lands), D5, D6, D9 (numbered anode-first, cathodes on the
ground pads), J2 (shell pads numbered 26 and 27 against 0), SW2 (four numbers against two), U22 and U30 (tab pads
drawn and numbered differently). All eight are electrically right.
