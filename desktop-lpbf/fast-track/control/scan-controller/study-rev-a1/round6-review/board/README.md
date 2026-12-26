# Round 6, fresh review 1 of 2: the board and its order files

**Answer (Dec 26 2026).** I found no reason for the round 6 board to come back unusable, and no reason for the
assembler to stop it. By `ROUNDS.md`'s definitions there is **no must-fix and no should-fix** finding on the board
or in the order files. The 14 findings below are all "later". Twelve were already known to an earlier review; the
two that were not are small (no LED has its meaning printed; the drill-map files in the zip draw outside the
board).

**From the board and order files' side: order round 6 as it is.** The copper in the zip is the schematic's
circuit (0 opens, 0 shorts, rebuilt from the zip alone by two methods). Every part number is the part the design
means, and JLCPCB's own library footprint for each lands on the right pads the right way round. The only difference
from round 4, the fallback, is the gate isolator and seven parts around it (R12, R31 and R33 changed value, Q2 is
out, C81, C82 and R39 are in) with their tracks, and that change is correct on the board. Round 4 would be no
safer on this side: its copper is the same everywhere else, and its final zip has not been through JLCDFM either
(the paste layer changed after the Dec 25 run). Three things can only be done on the day and are already on the
order form: JLCDFM on the three files, a look at U20 in the placement preview, and U20's stock (130 at JLCPCB this
morning).

That line covers this half only. The circuit and the machine around it are the other review's
([`../circuit/`](../circuit/README.md)). Nothing here was built or measured on a board: every number is measured
on the files, read from a data sheet, calculated, or suspected, and says which.

![The top side, drawn from the order Gerbers](img/top_whole.png)

*The top side as JLCPCB would make it, drawn from the order zip with gerbv (`scripts/crop.sh`). The silkscreen in
twelve tiles at reading size is in [`img/tiles/`](img/tiles/).*

## How this was done

I had not worked on this board. My own list, [`COLD-FINDINGS.md`](COLD-FINDINGS.md), was written from the round 6
files and makers' data sheets and pushed at 09:59 UTC (commit `f722dab1`), before I opened `ROUNDS.md`, `review/`,
`round5/`, or round 6's `README.md`, `adversarial/`, `checks/`, `circuit-checks/` and `part-checks/`. Two helper
reports arrived minutes later and are in its addendum. It is left as written; its corrections are in this file.

Every number comes from code written for this review (`scripts/`, and the helpers' folders). None of the rounds'
own check scripts was run, and none of their saved results was read before the cold list was pushed. The one
script not mine that I ran is the `pcb-design` skill's order-file check, at the end and only because the request
named the skill; no number here rests on it.
Three helpers worked cold on separate parts of the job, never more than two at once; two more then read the earlier
reviews against my list.

### The checks the request named

The request's footer quotes Sterling's prompt: run the final design through "the same gamut of checks, including
fable runs, simulations, jlcpcb assembly tool, warning checker, PCB skill, etc." For the board and order files:

| Named | In this review |
|---|---|
| Fable runs | this review and its five helpers: three worked cold on parts of the job, two read the earlier reviews after the cold list was pushed |
| Simulations | the XY bus's crosstalk solved again, fields and time domain, with two neighbors switching (`scripts/xy_bus_crosstalk.py`); supply paths as resistor networks. Circuit simulations are the other review's |
| JLCPCB assembly tool | **not run**: JLCDFM and the placement preview need a sign-in, which this review was told not to make. In its place, JLCPCB's own library footprint for every placement row was laid on the pads (item 1) |
| Warning checker | KiCad's rule check with schematic parity on a scratch copy: 0 errors, and each of the 22 warnings read (item 2). JLCDFM's warnings: not run, as above |
| PCB skill | the `pcb-design` skill is on its own branch (PR 650), not installed here. I read its pre-order list after my own checks were done and ran its `order_files_check.py` on scratch copies: no failure (`out/pcb_design_skill_order_files_check.txt`). Its six pre-order steps are all covered above except the board house's own checker |

## The files reviewed

| File | sha256 | Changed while I worked? |
|---|---|---|
| `round6/scan-controller.kicad_pcb` | `462ec1710ce0d94e70b3869af835f2c6339ded7f620085fe596541dfd4fe7749` | no |
| `round6/order/scan-controller-gerbers.zip` | `f55a3d2c3da51fc6284a5d51e64239b007b391cf4e08d9a43a3aeefb1e2ef443` | no |
| `round6/order/jlc/scan-controller-bom.csv` | `f4cae1318882a814279f3879ba4c1ec9922af920d0d6610558a34b6a60d05a1d` | no |
| `round6/order/jlc/scan-controller-cpl.csv` | `5e19019fd29774c2c2330ecd2be2aa31690b741581299c5bcae421a70482d930` | no |
| `round6/order/ORDER-FORM.md` | `9a8fefd5d07cf7fdbc3164f4bd7c0c2a14b4571ac838218fcbcff6c5fdb0acb2` | no |
| `round6/design.py` | `36fed578878dd1a0072734b4c79760426b686f7bf0ba24f575a8f5b3825d3216` | no |

`sha256sum -c SHA256SUMS` in `round6/order/` passes (21 files). The last commit to touch `round6/`, `round4/` or
`ROUNDS.md` is from 08:33 UTC, before this review started at 08:38.

## Findings

Classes are `ROUNDS.md`'s: must-fix if the board could fail, hurt someone, damage the laser or scan head, or be
refused by the assembler; should-fix if it would cost a day or more on the bench or a respin; everything else
later. **Must-fix: none. Should-fix: none.** So there was nothing to confirm a second way under that rule. The
checks that carry the verdict were each made twice anyway, by code that shares nothing: see "Made twice" below.

Lengths in mm. Board frame: origin top left, y down, connector edge y = 100, right edge x = 166.

| No. | Place | What goes wrong | How I know | Smallest fix | Class | New or known |
|---|---|---|---|---|---|---|
| BR-1 | J2 (DB-25), bottom edge | The connector JLCPCB fits (Connfly DS1037, C77838) sits 2.2 further in than the KiCad footprint draws. Its flange face is at y = 98.84, 1.16 inside the board edge, so a wall cannot rest on the flange. Pads, holes, numbering and gender are right, and a hooded plug goes on at the bench | Measured (pin rows 9.26 and 12.10 from the edge, board locks 10.68) against Connfly's drawing (8.10, 10.94, 9.52 from the flange face), read by me and by a helper; JLCPCB's library outline at the placement row ends at y = 104.70 | Off the board, as already decided: J2's own jack screws through the wall, or a spacer frame. My cold list also offered moving J2 in a later board: withdrawn, see "Corrections" | later | known: layout review, finding 13; installed review, `fit/FIT.md`; round 5, C-1; `ROUNDS.md` "still in the board" |
| BR-2 | PS1 (C512048); `design.py` line 234 | The part bought is RLT's B0505S-1WR3, tested to 1000 VDC. The source's note still says "1.5 kVDC". PS2 (EVISUN) is a 1500 VDC part. Nothing fails; the LOGIC to HEAD barrier's rating is lower than the note says | Data sheet (RLT, page 3; LCSC's "1kV" parameter). The source disagrees with itself: `gen_sch.py` line 344 says "1 kVDC" for PS1, line 833 "1.5 kVDC" for both modules | Text only, when the source is next opened | later | known: round 5, C-6, which asked for the note to be fixed; it is still there in round 6 |
| BR-3 | PS1 and PS2, pins 2 and 3 | Copper of two isolated domains is 0.94 apart here on every layer, the modules' own pin spacing, where the silkscreen says "ISOLATION BARRIER 3.5 mm". Every spot under 3.5 is at PS1, PS2 or U32 (list in "Corrections") | Measured twice: my code on the board file (`out/isolation_spots.txt`), and a helper's against the makers' drawings (`footprints-critical/REPORT.md`, finding 3) | None for the order. Say 0.94 where the barrier is described | later | known: round 4's pass 2, A3; layout review; round 5. Left on purpose |
| BR-4 | U1's heat pad | Each of the 4 open thermal vias (0.3 hole) lies inside one of the 4 paste windows. The barrels can hold 0.31 to 0.45 mm3, more than the 0.25 to 0.29 mm3 of solder printed on the pad, so the joint under the pad may be thin or voided. Nothing electrical rests on it (pin 1 is ground too), and U1 and L1 together lose about 0.4 W at the rail's full load | Measured twice, from the board file (`out/paste_mask_edge.txt`) and from the Gerbers alone (`order-files/REPORT.md`, finding 1); volumes and loss calculated (3 W out at 88 %, assumed). TI's PowerPAD report SLMA002H says a drill of 0.33 or smaller "works well", and that covering the vias from the far side, as here, gives more voids than covering them on the part's side | None for the order: see "One place where a helper and I differ". On the first board, feel U1 at full load. In a later board, move the paste windows off the holes | later | known: round 4's pass 3, C3; placement review, finding 8; `ROUNDS.md` (left on purpose, the remark says so). The volumes are new |
| BR-5 | C33 beside PS2; R68, D7, C18, C19 beside PS1 | Pads of 0603 and 0805 parts are 0.56 to 0.75 from the bodies of the two 10 mm tall converters. They are soldered before the converters go in, so assembly is not affected; rework with an iron is cramped | Measured against JLCPCB's own body outlines (`out/assembly_geometry.json`, `out/jlc_body_direction.txt`) | None | later | known: layout review; round 5, C-7 |
| BR-6 | Silkscreen, the 12 LEDs | No LED has its meaning printed (D4 power, D5 gate, D6 armed, D7 head supply, D8 laser supply, D9 gate out, D41 to D43 inputs, D60 to D62 permit chain); nothing is printed within 4 of any of them. A person at the bench needs the bring-up document open to read the board's state | Measured (nearest board text to each LED) and seen on the 600 dpi tiles | None for the order: an LED map in the bring-up document. Legends in a later board | later | **new**: in no earlier review's findings (the installed review says only that no LED can be seen with the lid on) |
| BR-7 | Silkscreen, title | The title reads "FT-1 SCAN CONTROLLER rev A1 ... 2026-12" on round 4 and round 6 alike (all 70 board texts are identical). If both were ever built, only U20's package tells them apart, and they need different bench gates | Object-by-object comparison (`out/round4_vs_round6.json`) | None if only round 6 is built; otherwise mark the boards by hand | later | known: round 6's pass 1, L5 |
| BR-8 | Mounting | The four M3 holes are at (5, 5), (106, 5), (5, 93) and (161, 93). The corner with the Pico's USB socket is 60 from the nearest hole, so it flexes when a plug is pushed in | Measured | None for the order: hold the board at that corner when plugging in | later | known: installed review ("a press on BOOTSEL bends it 0.4 mm"; verdict fine, with an optional stick-on post near (160, 30)) |
| BR-9 | `ORDER-FORM.md`, via row | The form says 280 of the 355 vias are within 0.35 of a pad opening; I count 250. The form's count is from the via's 0.6 ring and mine from the hole's edge; JLCPCB's page does not say which it means. Either way most vias cannot be ink-plugged under JLCPCB's published rule, which is what the remark is for | My count from the board file (`out/order_form_check.txt`); two helpers' own counts (280 and 284 by ring, 249 to 251 by hole, depending on how pad corners are taken); the form's count traced to `review/layout/scripts/jlc_table.py`, which grows each via to its ring; JLCPCB's capabilities page, read today | None | later | known count, other convention: layout review (285 of 351 for round 2); round 6's pass 1 counted 280 the same way |
| BR-10 | U34, U35, U36 (RS-422 drivers), C27 to C29; U30's input | Each driver's 100 nF sits at the far end of the package beside the enable pins: 7.8 in a straight line and 8.6 to 10.8 along 0.4 track from VCC (pin 8). U30's input is 20.6 of track from the nearest capacitor (C19, at PS1's output). At 2 Mbit/s into 120 ohm the extra supply bounce is tens of millivolts; nothing fails | Measured by copper path (`out/decoupling_paths.txt`), seen on a render; calculated (about 10 nH, 30 mA in 5 ns: 60 mV). The placement review simulated 133 to 162 mV with four drivers switching together | None for the order | later | known: round 5 (C-8, and its cold list: 7.8 and 14.6 by straight line); best-practices and placement reviews |
| BR-11 | Silkscreen, small text | The pin digits over J3 (0.7 high) and J4 (0.8) and 20 references (0.8) are under the 1.0 JLCPCB gives as its smallest legible text. The pin names beside both connectors are 1.0 high and say the same | Measured (29 texts); JLCPCB's capabilities page | None for the order | later | known: round 4's pass 2, A5; round 5, C-5; `ROUNDS.md` (29, the same count) |
| BR-12 | The two drill-map files in the zip | They draw legends outside the board (to x = -2.1, y = -124.1). An importer that sized the board from them would read about 168 x 124 instead of 166 x 100 | Measured by a helper and by me (`out/zip_extras.txt`); the effect is suspected | None. Round 4's zip holds the same two files with the same extents, and round 5's cold list says the zip of the first order, which JLCPCB accepted, held the same 16 file names. After upload, check the form shows 166 x 100 | later | the files are known (layout review: "drawings for a person that JLC does not need"); the possible effect on the size is **new**, and weak |
| BR-13 | Silkscreen line widths | 886 footprint outline strokes are 0.12 wide, under the 0.15 JLCPCB states for legible characters; 17 strokes cross the board edge at the connectors and will be cut off | Measured by a helper on the Gerbers | None; cosmetic | later | known in kind: layout review, finding 7 (0.12 lines in round 2); round 4 widened the texts and left the outlines |
| BR-14 | BOM | Six part numbers sit on more than one line (13 lines) | Measured | None: the form already says to tick all 85 rows | later | known: layout review; `ORDER-FORM.md`; round 5 |

Seen and passed to the circuit review, not judged here: J2 carries no ground contact (known: round 5, C-3; the
head maker's sheet marks those pins "do not connect", by the installed review); U30 (AMS1117) has only ceramic
output capacitors where its sheet names a tantalum (known: round 5, C-9, whose bring-up line and spare tantalums
are in no `ROUNDS.md` list); the four green LEDs on 3.3 V through 1 k run at 0.4 to 0.9 mA (known: round 5); D11's
15 V standoff on a gate driven from the unregulated 12 V rail.

### One place where a helper and I differ

The helper that rebuilt the order files, working without the order form, wrote that it would move U1's paste or
vias before ordering (BR-4). I keep it at "later", for four reasons. TI's own report on this package type says a
0.33 mm or smaller drill in the thermal land works well. The pad is not the chip's only ground. The loss is small:
about 0.4 W in U1 and L1 together, which is under 20 K at TI's 43 K/W with the pad soldered, and about 40 K even
at 100 K/W, my assumption for a pad that carries no heat at all (calculated; U1 is rated to 150 °C). And round 4's
zip, with the same four vias under the same paste, went through JLCDFM on Dec 25, which listed them as four "Lead
to hole distance" results; the order form's remark names them as intended. Changing it now would mean a new board
export that no check has seen, to improve a thermal joint that has margin.

### Made twice

The checks the verdict rests on, each by two methods that share no code:

| What | One way | Another way |
|---|---|---|
| The copper is the schematic's circuit | KiCad's rule check with schematic parity on a scratch copy of the board: 0 unconnected, 0 parity differences (mine) | the netlist rebuilt from the zip's Gerbers and drill files alone, as polygons and again from a 20 um picture: 0 opens, 0 shorts, 11 planted faults all caught (helper) |
| The zip is this board | a fresh plot of the board against the zip's 16 files, line for line (mine) | that same netlist from the zip against the schematic (helper); every via's mask read from the zip's picture (mine) |
| Each part lands the right way round | JLCPCB's library footprint placed by the row's point and rotation, pad on pad, 192 rows (mine) | the same by a helper's own code; body outlines for the parts that fit their holes both ways (mine); makers' drawings for pin 1 and polarity (two helpers) |
| Each part number is the part meant | LCSC's record for all 85 lines (mine) | makers' data sheets for the 50 semiconductors and the critical parts (helpers) |
| Only the gate isolator changed from round 4 | the two board files, object by object (mine) | the two sets of order files, row by row; and the decoupling paths, plane openings and return paths of both boards, which differ only at the gate parts (mine) |
| Isolation distances | every pair of copper objects of two domains (`scripts/isolation_spots.py`) | the makers' pin spacing for PS1 and PS2 (helper); the round log's and round 5's numbers for the same copper, found after mine |
| U1's vias under paste | the board file (mine) | the Gerbers alone (helper) |
| Crosstalk on the XY bus | the round's model, pair by pair (earlier) | my field solution and ngspice run, which reproduces its longest pair to within one point of the limit and adds two neighbors at once |

## To carry along with the order (no file changes)

1. **On the day**, as the form says: JLCDFM's board and assembly checks on the three files; stock, with U20 first.
2. **After upload, check the form shows 166 x 100 mm** before rails are added (BR-12).
3. **In the production file, check the rails are on the two 100 mm sides.** The form's own setting puts them on the
   166 mm sides, under J1 to J4 (the order form's note, read live on Dec 25). The remark asks for the short sides.
4. **In the placement preview, look at 13 parts.** Five differ from round 4's file, the one JLCDFM matched on
   Dec 25: U20 (a new part on an unchanged row), C81, C82 and R39 (new rows) and R12 (moved 0.25 mm). The form names
   U20; the other four are small two-pad parts. Eight more differ from the first order's file, which JLCPCB
   accepted, and are round 5's list: C4, C5, C10 and D3 (moved), R8, R9, U21 and U50 (new part numbers). Also C1's
   "+", and decline any offer to turn D5, D6 or D9, as the form says.
5. **Expect a question about the vias.** The remark answers it, but JLCPCB paused the first order on Dec 24 to ask
   about vias in pads (layout review), and the order gate does not test JLCPCB's 0.35 rule for plugged vias. Watch
   for a message after ordering and answer as the remark says.
6. **Bring-up document:** an LED map (BR-6).
7. **Schematic source, when next opened:** PS1's "1.5 kVDC" note (BR-2).

## New, known, and earlier conclusions I think are wrong

Two helpers read the earlier material against my list after it was pushed: the round log and the reviews of rounds
2 to 5 ([`compare/earlier-reviews-A.md`](compare/earlier-reviews-A.md)), and round 6's own passes, checks and
order notes ([`compare/earlier-reviews-B.md`](compare/earlier-reviews-B.md)). I read `ROUNDS.md` and round 5's
board review myself. The findings table's last column gives the place for each.

**New** (in no earlier review):

- **BR-6**, no LED has its meaning printed.
- **BR-12**, that the drill maps could change the size JLCPCB reads. The files themselves were known. The
  accepted first order's zip had the same file names, so this is a check after upload and nothing more.
- **Numbers on known findings:** BR-4's solder volumes; decoupling by copper path, pad by pad
  (`out/decoupling_paths.txt`); what lies under every fast track, layer by layer (`out/return_paths.txt`).
- **A gap round 6's passes listed as open is closed:** neither pass fetched JLCPCB's library footprint for U20
  again. My landing check uses the record for C2878299 fetched today, and pin 1 lands on pad 1.
- **One thing round 6 improved that no one recorded.** C81, added for U20, is also 2.95 of copper from pin 1 of
  U23, the isolator's logic-side supply. In round 4 that pin's nearest capacitor is 14.7 of copper away (C72), and
  the placement review called it the worst supply pin on the board.

**Known:** the other twelve findings and all four cross-notes. Each was left on purpose with a reason on record,
and I agree with each reason. My review reaches round 5's findings again from other code: J2's position (C-1),
PS1's rating (C-6), the 0.94 at the converters (round 4's A3), the pads beside the converters (C-7), decoupling
(C-8), the small texts (C-5), U30's capacitor (C-9).

**Earlier conclusions I think are wrong.** None that touches the order. Eleven statements are wrong or stale as
written; the two helpers' reports list where each was found:

| Statement | Where | What I measure |
|---|---|---|
| PS1 "5 V -> 5 V isolated, 1 W, 1.5 kVDC" | `round6/design.py`, line 234 | the part on the BOM is tested to 1000 VDC (BR-2). Line 292's note for PS2 is right |
| "every part's reference is within 1.0 mm of its own part" | `ROUNDS.md`, round 4's check 4 | true of the 205 parts; 18 test-point labels stand 1.04 to 2.91 from their pads (two-line labels), which round 5 also said. Each still names the nearest pad |
| U1's vias under paste: "Not in the board file: a fab option" | `review/placement/DATASHEETS.md`, row U1-28 | they are in the board file: the four vias are open on top in the zip's mask layer (`out/mask_over_vias.txt`) and the remark asks JLCPCB to leave them unplugged. `ROUNDS.md` has it right: TI's advice is unmet on purpose |
| U1's vias are "0.4 mm", and "one plated barrel holds about 0.15 mm3" | `round4/adversarial/pass3.md`, finding C3; `round5/board/COLD-FINDINGS.md` ("4 of 0.4 mm (U1)") | the four 0.4 holes are `+24V` vias at (147.90, 36.30), (149.60, 31.49), (146.26, 72.50) and (152.35, 43.91); U1's four are 0.3 (`out/plane_openings.txt`), and a 0.3 barrel holds 0.08 to 0.11 mm3. `ROUNDS.md` has the size right (pass 7's K-L1); the finding itself stands |
| "Our vias are tented, not plugged; via_in_smd_pad covers the case that matters" | `round6/out/assembly_checks/SUMMARY.md`, on JLCPCB's 0.35 rule | stale: the form now orders "Plugged". So the order gate does not test that rule on 250 to 280 vias, and only the remark carries it |
| "every stroke is at least 0.15 mm" | `round4/adversarial/pass2.md`, on the silkscreen | true of the texts; 886 footprint outline strokes are 0.12 (BR-13) |
| "No mask opening at any via on either side" | `round4/adversarial/pass3.md` | U1's four are open on top (`out/mask_over_vias.txt`); the same pass's finding says so |
| "30 test points"; the Pico's pads "1.57 mm from the edge" | `round4/adversarial/pass4.md` | 24 test points; 1.75 (`out/assembly_geometry.json`). Slips |
| Two pieces of one GND pour 0.1265 apart on In2: "within JLCPCB's 0.09 mm capability" | `round4/adversarial/pass2.md` | JLCPCB's page has its own row for this, "Same-net track spacing 0.25mm", so the sentence cites the wrong row. I find the same spot, (63.2, 15.2), and about 50 more notches under 0.25 in the top-layer pours (`out/same_net_gaps.txt`). The conclusion stands: copper of one net closing up changes nothing, and JLCDFM's board check saw this copper on Dec 25 |
| "PS2 and U20 reach their 85 °C ratings first" | `review/installed/README.md` | that U20 was the optocoupler; round 6's U20 is another part. Stale, and the circuit review's to judge |
| Order "Tented" | `review/layout/REPORT.md`; round 5's cold list | superseded by the order form's live reading of Dec 25 (only "Plugged" is offered). I could not test either |

Three more differ in a number and in nothing else. The form's 280 vias against my 250 is a convention (BR-9).
J1 stands "1.16 mm past" the edge on the form and 1.03 in my output: the form's figure is the outer edge of the
outline in JLCPCB's library record, mine its center line, and the part itself is 0.90 by Kefa's drawing. J2's shell
is 4.62 past the edge on the form by JLCPCB's body shape, 4.70 by the library's silkscreen line that I read, and
4.74 by Connfly's drawing. No rail goes on that side whichever is used.

**Earlier statements I tested and found right:**

| Statement | Where | My measurement |
|---|---|---|
| Rule check 0 errors, 0 unconnected, 0 parity, 22 warnings, as round 4 | `ROUNDS.md`, comparison table | the same, on a scratch copy |
| 162 nets, 688 pins, 0 opens, 0 shorts | the same | the same, from the zip alone (helper) |
| The zip equals a fresh plot | the same | 0 differing lines in 16 files |
| Smallest gap between two domains' tracks, vias and pours 2.827; U20's pads 8.85 apart | the same | 2.827; 8.850 |
| No via in or within 0.20 of a surface-mount pad but U1's four | the same | the same; closest 0.232 (`out/earlier_claims.txt`) |
| Nothing closer than 0.5 to a mounting pad | the same | nearest track 0.596, nearest pour 0.500 |
| 29 small texts; 24 of 24 test points named | round 4's checks | 29 (4 + 5 + 20); 24 of 24, by position |
| R66 0.99 and C8 1.38 from the right edge, a via 0.95 | order form | 0.99, 1.38, 0.95 |
| J2's flange 1.16 inside the edge | layout review, finding 13 | 1.16 |
| "J1's leads too short" in JLCDFM is a false alarm | `ROUNDS.md`, round 4 | Kefa's drawing: pins 4.10 ± 0.30 long, so about 2.5 through a 1.6 board |
| U20's pins 0.67 apart; `GATE_L` 0.26 from `+5V_L`; `NARM`'s via 0.15 from TP40; D5's reference nearer R15 | round 6's pass 1 | 0.670; 0.260; 0.152; yes (`out/earlier_claims.txt`, `out/return_paths.txt` part 3) |
| CHASSIS copper 0.30 from HEAD copper on all four layers | round 5, C-10 | 0.30 (`out/isolation_round6.json`) |
| Longest opening in a ground plane that is not a barrier: 3.7 (round 2) | layout review | 3.74 by 1.20, twice, in rounds 4 and 6 alike (`out/plane_openings.txt`) |
| `WD_HB` runs 69 on the bottom, 37 of it with no copper beside it on In2 | round 5's cold list | 69.4, of which 38.3 |
| The crosstalk model: `XY_X` beside `XY_Y`, 119 at a 0.152 gap, 42.6 % of its 0.8 V limit | `round6/checks/round6/raw/crosstalk_pairs.json` | same gaps (0.152, 0.203); lengths within 4 for three pairs, and 84 closer than 0.5 where the model has 119, so the model is the more cautious; solved again at the model's length: 43 % (`out/xy_bus_crosstalk.txt`) |

## Corrections to my own cold list

1. **Isolation.** I wrote "3.50 everywhere except" the 0.94 at PS1 and PS2. That was too broad, in the same way
   round 5's reviewer found of their own cold list. My check had left the isolating parts' own pads out of the
   layer-by-layer minimum. With every pad counted (`scripts/isolation_spots.py`, `out/isolation_spots.txt`, 62 pairs
   of copper objects):

   | Between | Smallest gap | Where |
   |---|---|---|
   | LOGIC and HEAD, LOGIC and LASER | 0.94 | PS1 and PS2, pin 2 to pin 3, on all four layers |
   | the same | 1.54, 2.23, 2.39, 2.83, 3.00, 3.27, 3.48 | around the same two parts: the +5V track into pin 2, the pours on either side, the IN2 track on In2, and the modules' other pins |
   | LOGIC and HEAD | 3.00, 3.14, 3.29 | U32's own pads (a narrow SOIC-8 isolator) and the pours beside them, top layer |
   | LOGIC and HEAD | 3.39 | a +5V track and the H_STATUS track on In2, beside U32 |
   | everything else between two isolated domains | 3.5 or more | |

   The earlier reviews list the same places for round 4's identical copper, and the numbers agree to within 0.03
   (round 5: 2.39, 3.00, 3.14, 3.39, 3.48; the layout review: 1.5, 3.0, 3.36; the round log: 2.827). The smallest
   is still the 0.94 at the supplies, so nothing changes in what the barriers withstand. Between the four isolated
   domains no copper of one lies over another's on a neighboring layer. CHASSIS copper (J2's shell and MH2) is
   another matter and not a barrier: it is 0.30 from HEAD copper on all four layers and overlaps it by 5 to 13 mm2
   between layers (known: round 5, C-10).
2. **BR-1's board fix is withdrawn.** I offered moving J2 2.2 toward the edge in a later board. The installed review
   shows the board then no longer goes into the 1590D box flat (`review/installed/fit/FIT.md`), and round 5's
   reviewer withdrew the same idea for that reason. The fix belongs at the box.
3. **Counts.** The cold list's short answer says "eleven things"; with the helpers' addendum there are 14.
4. **Eight placement rows fail my library check's strict test** (same pad number on the same pad). I had resolved
   each by hand; `out/jlc_library_exceptions.txt` now prints them pad by pad. All eight are electrically right: A1
   (the library draws its lands 0.40 further out and has three debug pads where the board has unconnected lands),
   D5, D6 and D9 (numbered anode first; cathodes land on the ground pads), J2 (shell pads numbered 26 and 27 against
   0), SW2 (four numbers against two), U22 and U30 (tab pads drawn and numbered differently).
5. **Decoupling.** My first table (`out/layout_checks.txt`, section C) gave one line per chip and rail, the pin
   nearest a capacitor by straight line, so a second pin of the same rail could hide behind the first. A helper
   caught this at U23's pin 1. `scripts/decoupling_paths.py` now lists every pad with its path along the copper.
   BR-10's numbers come from it, and so does the improvement at U23 noted above.
6. **Return paths.** The cold list said "no slot" in the In1 planes. Exactly: no opening is longer than 3.74 by
   1.20 except around mounting holes and connector pins (`out/plane_openings.txt`).
7. **The cold list's round 4 to round 6 row left out D5's reference text**, which moved and grew in round 6. My
   comparison file had it; my sentence did not. A helper caught it from round 6's pass 1.
8. **BR-5's cold wording** said JLCPCB's spacing check may list the parts beside PS1 and PS2. Round 4 has them in
   the same places, and the red results of its JLCDFM run name none of them.

## What I checked, by the seven items

### 1. Every footprint against its maker's drawing

- **The parts that would ruin the board** ([`footprints-critical/REPORT.md`](footprints-critical/REPORT.md), a
  helper, with page references and URLs): the Pico 2, U20, U21, the three digital isolators, the four field
  optocouplers, PS1, PS2, U1 and L1, J2, the three terminals, the headers, SW2, C1 and F1. Pads, holes, pin 1, pin
  numbering, polarity: nothing wrong.
- **The remaining 50 semiconductors, 24 part numbers** ([`footprints-rest/REPORT.md`](footprints-rest/REPORT.md), a
  second helper): every diode, TVS, LED, the transistor, the regulators, the reference, DAC, op-amp, gate driver,
  RS-422 parts and logic. None would be fitted backwards, has a pinout that differs from the board, or misses its
  pads.
- **My own readings.** U20 against TI's sheet: pins 1 IN, 2 and 3 VCCI, 4 GND, 5 and 6 VSS, 7 OUT, 8 VDD; pads 1.8
  by 0.6 in rows 10.65 apart for an 11.5 lead span; pin 1 at the top right, on the logic side of the barrier.
  J2 against Connfly's drawing: the 13-pin row is the rear row and pin 1 is at the +x end, which is right for a
  socket seen from its mating face; hole pattern and board locks agree (BR-1 is about where the part sits, not
  whether it fits). The other review checked J2's pin functions against SCANLAB's sheet, so the chain from the
  head's pin to the copper pad is covered by two people.
- **JLCPCB's own library footprint for each of the 192 placement rows**, placed by the row's point and rotation
  (`scripts/jlc_library_landing.py`): every one lands on the right pads, and the library's pin names (K, A, G, S, D,
  VIN, GND and so on) sit on the nets the schematic means. A helper made the same check with its own code and got the
  same result. The bodies of the parts that fit their holes both ways point the right way (`out/jlc_body_direction.txt`):
  J1, J3 and J4 open toward the edge, PS1's and PS2's bodies are on the side drawn.
- **Holes against pins:** J1 1.6 for 1.0 square pins, 4.10 long (Kefa); J3 and J4 1.4; J2 1.0 and 3.2; PS1 and PS2
  1.0; headers 1.0. The drill file has exactly the board's 457 holes (`out/drill_check.txt`).
- **Height:** J2's flange 12.5, C1 10.7, PS2 10.2, PS1 10.0, headers 8.6, J1 8.4, J3 and J4 7.0 (makers' drawings).
  The Pico 2's height with its USB socket is not in its data sheet.
- **Not compared one by one with a maker's drawing:** the chip resistors and capacitors. Their package is checked
  against LCSC's record (item 2) and JLCPCB's library footprint lands on their pads.

### 2. The order files on their own

- **Netlist from only the zip** ([`order-files/REPORT.md`](order-files/REPORT.md), a helper): its own Gerber and
  drill reader builds 175 copper groups from 4,244 objects and 457 holes; against the schematic that is 162 nets,
  688 pins, **0 opens, 0 shorts**. A second method (gerbv's picture of each layer at 20 um, flood filled) gives the
  same groups. Eleven planted faults (a track removed on each layer, a via removed, shorts added, pins swapped, a
  part turned) were each reported.
- **Parts list and placement from the BOM and placement file:** 85 lines, 192 designators, 192 rows, the same set
  as the schematic's fitted parts; value, footprint and part number agree for all 192. The 37 parts in neither file
  are the 9 unfitted ones, 4 mounting holes and 24 test points, and none has paste.
- **The zip is this board:** a fresh plot of the board file with the same options matches all 16 files line for
  line (mine); KiCad's rule check with schematic parity on a scratch copy gives 0 errors, 0 unconnected, 0 parity
  differences and 22 warnings, the same 22 as round 4.
- **The 22 warnings, one by one** (`out/drc_warnings.txt`): 11 are connector outlines drawn to the board edge (J1 5,
  J2 2, J3 2, J4 2), which will be cut off there (BR-13); 8 are silkscreen lines over bare copper (four at J3's and
  J4's pads, four where the sides of a block frame, x 53.2 to 101.1 and y 26.1 to 42.4, pass over pad openings, one
  of them the edge of D5's pad 2), which JLCPCB clips at mask openings; 2 are copper
  slivers that KiCad gives no position for; 1 is a loose track end 0.10 long on `+3V3` on In2 at (81.18, 30.10).
  Round 4 has the same 22 in the same places. None affects function or assembly.
- **Each JLCPCB part number against LCSC's record** (`out/bom_identity.csv`): maker, part, value, tolerance, voltage
  rating and package agree on all 85 lines. Every capacitor is rated at least 1.6 times the highest voltage its nets
  can carry. L1 has no LCSC record; its identity rests on JLCPCB's page and Sunlord's sheet.
- **Fabrication numbers against JLCPCB's published limits** (helper, from the Gerbers): track 0.20 (limit 0.09),
  copper gap 0.15 (0.09), via ring 0.15, hole to other copper 0.30 (0.2), copper to edge 0.65 (0.2), mask web 0.15
  (0.10). Nothing is under a limit. One number is on its limit: the 0.15 between surface-mount pads at U24, U12,
  U51 and U52, which is those packages' own pad spacing.
- **What JLCPCB's importer could misread:** the names `.gtl`, `.g1`, `.g2`, `.gbl`, `.gm1` and the two `.drl` files
  are the ones JLCPCB's KiCad 9 page lists, and the inner layers' numbers give the stack order. The outline is one
  closed contour with a round notch in the bottom edge. The drill maps are BR-12. The job file in the zip says
  1 oz inner copper and no finish where the form says 0.5 oz and ENIG (`out/zip_extras.txt`; known, in `ROUNDS.md`);
  the form's settings are what JLCPCB builds to, and my path resistances use the form's 0.5 oz.

### 3. Power and layout

- **Buck (U1, LM5164).** C1 feeds VIN directly on the top layer; the ceramic C3 is 3.8 from VIN and reaches it
  through two vias and 5.7 of inner track (known: layout finding 6); the switch node is 10.3 of 0.8 track with no
  via, all of it over ground; the feedback divider is 3.3 from FB. Not tight, adequate for 24 V and under 1 A.
- **Current.** Supply paths solved as resistor networks with 35 um outer and 17.5 um inner copper
  (`out/under_parts_and_drops.txt`): the largest drop to a real load is 47 mV (5 V to PS1 at 0.3 A); 24 V input
  to U1 63 mohm. The 24 V path is 0.8 and 0.6 track; 5 V, 3.3 V and the isolated rails are 0.4. The largest
  copper loss on a real load is 16 mW (24 V into U1 at 0.5 A; 5 V into PS1 at 0.3 A is 14 mW; calculated from the
  solved resistances), so track heating is not a question.
- **Return paths** (`scripts/return_paths.py`, `out/return_paths.txt`). All four layers carry each domain's ground
  pour, and each domain's plane on In1 is one piece. For 39 fast nets (XY2-100 on both sides of the barrier, the
  RS-422 pairs, both SPI buses, the gate chain, the heartbeat, the switch node; 1,966 of track): top-layer tracks
  have ground on In1, 0.2 below, for 86 % of their length; tracks on In2 have the bottom pour 0.2 away for 83 % and
  In1 across the core for 95 %; the 139 on the bottom have In1 for 88 %. The longest stretch of any fast track with
  ground on neither neighbor is 2.05, between the pins of the unfitted header J7; the usual one is the 0.6 at a
  via's own clearance hole. No fast track crosses a gap between two planes: the barriers are crossed only inside
  the isolators. Openings in the planes: "Corrections", item 6.
- **Side by side, and crosstalk solved a second way.** The logic-side XY2-100 lines run as a bus on In2 with 0.152
  gaps: `XY_STATUS` beside `XY_Z` for 87, `XY_X` beside `XY_Y` for 84, `XY_CLK` beside `XY_X` for 48 and beside
  `XY_Z` for 25; the DAC's clock and data run 43 at 0.203. The round's crosstalk model has the same pairs, one pair
  at a time, at 16 to 43 % of its 0.8 V limit. My own field solution and ngspice run
  (`scripts/xy_bus_crosstalk.py`, `out/xy_bus_crosstalk.txt`) first reproduces the model's figure for its longest
  pair: `XY_X` beside `XY_Y` over the model's 119 with 2.5 ns edges gives 0.35 V, 43 % of the limit, against the
  model's 42.6 %. Then the case the model does not have, both neighbors switching together over their measured
  lengths: at most 0.37 V (47 %) with 2.5 ns edges and 0.58 V (72 %) with 1 ns edges, at `XY_X` and at the
  Pico's `XY_STATUS` input. The clock's own edge, with both its neighbors switching against it, still crosses each
  level once. Assumed: 3.3 V drivers of 30 ohm, which is stiff (it makes the lines overshoot by about 1 V where the
  round's ringing model has 0.06 V), 3 pF receivers, and the edge times, which the Pico's data sheet does not give.
  The bus passes with two neighbors as well.
- **Decoupling**, by copper path, pad by pad (`out/decoupling_paths.txt`). Every chip's supply pin has a capacitor
  within 6.3 of copper, except U34 to U36's VCC (8.6 to 10.8) and U30's input (20.6), which are BR-10, and the two
  converters, whose bulk capacitors are up to 10.2 from their pins (PS2's input; PS1's are 6.9 and 7.2). U20's new
  capacitors are 5.0 and 6.3 from its two input-side supply pins and 3.2 from its output-side supply pin. Longer paths in the table belong to enable
  and logic pins tied to a rail (U31 pin 10, U33 pins 2 and 3, U51 pin 2) and to the Pico, which carries its own
  capacitors.
- **Isolation.** See "Corrections", item 1.
- **Copper balance and thermal relief.** 80 to 89 % cover on all four layers, even left to right; pads join pours
  through 0.4 spokes; KiCad reports no starved pad.

### 4. Assembly

- **Paste.** All 587 fitted surface-mount pads have paste except the Pico's TP2 and TP3 (on purpose); no unfitted
  pad has any; the 24 test points are bare pads. The Pico's 43 paste openings are larger than their pads (2.2 by 3.8
  on 1.6 by 3.2): that is KiCad's stock Pico footprint, drawn so for reflow.
- **Mask.** In the zip's mask files every via is covered on both sides except U1's four, open on top only
  (`out/mask_over_vias.txt`, from gerbv's picture). Smallest mask bridge 0.15.
- **Spacing.** No courtyards overlap; no pads of different parts and nets closer than 0.5; nothing on the bottom
  side. Tall beside small: BR-5.
- **Under the Pico 2:** no other part's pad and no open via; its own extra lands carry no net.
- **Connectors with plugs in.** Along the edge J2 spans x 10.5 to 63.5, J3 90.9 to 107.1, J4 118.4 to 138.6, J1
  145.4 to 155.6, so 27, 11 and 7 between neighbors. J1, J3 and J4 take their plugs from the edge. J2 is BR-1. The
  USB socket's front is level with the right edge, so the right rail must come off before USB is used (on the form).
- **Inspection and rework.** Every joint can be seen from above or the side except U1's heat pad (BR-4) and the
  four pasted lands under the Pico, which carry no net. Standard assembly X-rays the Pico (the form's PCBA row).
  Rework is cramped only beside PS1 and PS2 (BR-5).
- **Hand soldering.** None after delivery: the 9 unfitted parts are options. JLCPCB solders the through-hole parts;
  with nothing on the bottom and every via covered there, a wave reaches only the pins.

### 5. A person's look

I drew the top side from the order Gerbers in twelve tiles at 600 dpi and read each, and drew the bottom and both
inner layers. Every connector pin is named at its pad (J1 "1 +24V", "2 GND"; J3 "1 GATE" to "4 GND"; J4 "IN1" to
"IN4" and "0V", with "5 V max" over IN4, which is the one 3.3 to 5 V input; J9 "RESET 1", "GND 2"). All 24 test
points have their signal name beside them, and each label sits at the pad it names (checked by position as well).
The two jumpers and the four blocks are named. Pin 1 marks agree with the pads. **Someone can wire, test and debug
this board from its top-side labels.** What a person would miss: what each LED means (BR-6), pin numbers at J2 (pin
1 is the square pad), which round the board is (BR-7), and any print on the bottom. D5's reference stands nearer R15
than D5 (known: pass 1, L4).

### 6. What changed from round 4

Compared object by object from the two board files (`scripts/diff_boards.py`, `out/round4_vs_round6.json`), and
the two sets of order files row by row:

- **Board:** U20's footprint and part; R12, R31 and R33's values; U27's pins 3 and 4 exchanged roles; Q2 out; C81,
  C82 and R39 in; D5's reference text moved 4 mm and grew from 0.8 to 1.0 high; 35 track segments out and 51 in;
  7 vias out and 8 in; one via kept in place on another net (`+5V_L` to `GND_L`, which is right: R33 now pulls
  down). The outline, all holes, all 70 board texts and 74 graphics, every zone outline and the other 220 parts are
  identical. The project, rule and library files are byte for byte the same.
- **Pours.** 11 of the 16 filled pours are identical (0.000 mm2 of difference). The other five (LOGIC's on top,
  LASER's on all four layers) differ only inside x 80 to 110, y 40 to 85, around the gate parts
  (`out/pour_changes.txt`).
- **Order files:** Q2's placement row out; C81, C82 and R39's in; R12's moved 0.25 mm; U20's row is unchanged (same
  center and rotation, and the new library footprint lands pin 1 on pad 1 with it). 77 of 85 BOM lines are identical;
  the other eight are U20's, Q2's and six value lines that gained or lost a designator.
- **The new copper.** Round 6 rerouted gate nets after round 5's fresh reviews, so before this review only round
  6's own passes had seen that copper. Nearest neighbors of each gate net, pours left out (`out/return_paths.txt`,
  part 3): nothing closer than the board's 0.15 rule; `GATE_L` 0.260 from `+5V_L` and 0.364 from `DAC_OUT`, beside
  which it runs for 7.8 on In2; `NARM`'s via 0.153 from TP40's pad (`+12V_L`). All three are in round 6's pass 1 or
  its crosstalk row. The new nets have ground under 89 to 100 % of their length.
- **Side effects, measured on both boards:** decoupling paths differ only at U20 and at U23's pin 1 (better, see
  "New"); the LASER plane on In1 has 21 openings where round 4's has 23, and the longest are unchanged; return paths
  differ only at the gate nets.
- **Nothing changed by accident.** I looked at U20 and U27 side by side for both rounds
  (`img/u20_round4_vs_round6.png`, `img/u27_round4_vs_round6.png`).

### 7. `ORDER-FORM.md`

Right against the files: layers, size, thickness, the via counts (355: 351 of 0.3, 4 of 0.4), smallest hole and
track, 85 BOM rows on 78 part numbers for 192 designators, the unfitted list, all placement rows on top, the four
vias in U1's pad and no other via in a surface-mount pad, and which parts stand past which edge. Right against
JLCPCB's published pages, read today: filled (plugged) vias must have no mask opening on either side, be 0.35 or
more from other mask openings and no wider than 0.5; Standard assembly needs rails and fiducials; boards ship with
rails on unless removal is asked for; mask bridge 0.10.

What JLCPCB could stop to ask about, and where the form already answers:

| Question | Answered by |
|---|---|
| Vias in U1's pad | the remark's first sentence |
| Vias that cannot be plugged | the remark's third sentence. A question is still possible: see "To carry along", item 5 |
| Rails on the long sides would sit under J1 to J4 | the remark's last sentence; check the rail sides in the production file |
| BOM rows sharing a part number left unticked | "tick all 85 rows" |
| Turning D5, D6 or D9 | "decline" |
| J1's leads "too short" in JLCDFM | a false alarm: Kefa's drawing gives 4.10 pins, 2.5 through a 1.6 board (I read the drawing) |
| An X-ray fee for the Pico 2 | the form's PCBA row |

I find nothing missing that an order needs. Two things the form could add when it is next written, neither needed:
the other rows to look at in the preview (item 4 of "To carry along"), and the size check after upload.

## What I could not check

- **JLCDFM and JLCPCB's placement preview** on round 6's files: both need a sign-in. Every landing check here uses
  JLCPCB's library data and its documented rule (the library footprint's origin at the row's point, turned
  counterclockwise). A reel loaded differently from its library drawing would not show. Round 5 notes that 184 of
  round 4's 190 rows are character for character rows of the first order's file, which JLCPCB accepted; round 6's
  four new rows have no such backing, which is why item 4 of "To carry along" names them.
- **The live order form.** That "Tented" is no longer offered, what the form does with rail sides, that JLCPCB
  confirms by itself after 48 and 72 hours, the remark's length limit, and whether rails are V-cut or tabs, rest on
  the order form's notes of Dec 25 or are in no file.
- **That no other part in JLCPCB's library fits U20's footprint and pinout** (round 6's part check). I did not
  search for one.
- **Silkscreen against mask openings.** The order gate counts 39 silkscreen items within 0.15 of a pad opening;
  I looked at the tiles and did not count them.
- **Stock on the day.** U20 had 130 at JLCPCB at 09:04 UTC (125 orderable).
- **The enclosure CAD.** BR-1's fit rests on the installed review.
- **The models.** The thermal model is the earlier reviews'. Of the crosstalk model I solved the XY bus again and
  none of its other pairs, among them its worst (`ETH_RST` onto `IN4`, 46.7 %), which belongs to the
  unfitted Ethernet option.
- **Bias-dependent capacitance, and passives beyond value, rating and package.**
- **Anything on a bench.** No board exists.

One thing about the method that a later run should know: JLCPCB's public library endpoint (easyeda.com) began
answering HTTP 403 to this runner partway through. All 78 records had been fetched by then. One helper went back to
it after refusals, more slowly, until I stopped it; that was against my instruction to note a block and move on. No
sign-in was involved anywhere.

## Files

| File | What it is |
|---|---|
| [`COLD-FINDINGS.md`](COLD-FINDINGS.md) | the cold list, as pushed before the earlier reviews were opened, with the helpers' addendum |
| [`footprints-critical/`](footprints-critical/REPORT.md) | helper: the parts that would ruin the board against makers' drawings (report, results, scripts) |
| [`footprints-rest/`](footprints-rest/REPORT.md) | helper: the remaining 50 semiconductors against makers' sheets |
| [`order-files/`](order-files/REPORT.md) | helper: netlist, parts list and placement rebuilt from only the zip, BOM and placement file; fabrication limits |
| [`compare/`](compare/earlier-reviews-A.md) | two helpers' readings of the earlier reviews against the cold list |
| `scripts/sexp.py`, `board_dump.py`, `copper.py` | my reader for KiCad board files and the copper geometry built from it |
| `scripts/diff_boards.py`, `out/round4_vs_round6.json` | round 4 against round 6, every object |
| `scripts/jlc_library_landing.py`, `jlc_library_exceptions.py`, `jlc_body_direction.py` | JLCPCB's library footprint and body for each placement row |
| `scripts/bom_identity.py`, `out/bom_identity.csv` | each BOM line against LCSC's record |
| `scripts/isolation.py`, `isolation_detail.py`, `isolation_spots.py` | distances between the isolated domains |
| `scripts/layout_checks.py`, `under_parts_and_drops.py` | track widths, buck loops, straight-line decoupling distances, planes, supply path resistances, what lies under the Pico |
| `scripts/decoupling_paths.py`, `return_paths.py`, `plane_openings.py` | decoupling by copper path; ground under the fast nets, side-by-side runs and the gate nets' neighbors; openings in the In1 planes |
| `scripts/assembly_geometry.py`, `paste_mask_edge.py`, `mask_over_vias.py`, `drill_check.py` | courtyards, spacing, paste, mask, vias and holes |
| `scripts/order_form_check.py`, `zip_extras.py` | the order form's counts recounted; the zip's job file and drill maps, rounds 6 and 4 |
| `scripts/pour_changes.py`, `same_net_gaps.py` | where round 6's pours differ from round 4's; narrow gaps inside one net's copper |
| `scripts/xy_bus_crosstalk.py`, `out/xy_bus_crosstalk.txt` | the XY bus's cross-section solved for capacitance and inductance, then ngspice with two neighbors switching |
| `scripts/drc_warnings.py`, `out/drc_warnings.txt` | KiCad's 22 warnings, each with its place, rounds 6 and 4 |
| `out/pcb_design_skill_order_files_check.txt` | the `pcb-design` skill's own order-file check, run on scratch copies |
| `scripts/earlier_claims.py`, `out/earlier_claims.txt` | numbers the round log states, measured again |
| `scripts/crop.sh`, `img/` | pictures drawn from the order Gerbers with gerbv |

Makers' data sheets are not committed; each is named by URL, revision and sha256 in the helpers' reports. JLCPCB's
library footprints were read from EasyEDA's public API and are not committed either. Nothing in `round4/`,
`round6/`, `kicad/`, `production/` or `ROUNDS.md` was changed, no pull request was opened, and nothing was sent to
Slack, a vendor or JLCPCB.

**From the board and order files' side: order round 6 as it is**, because the copper is the schematic's circuit,
every part is the right one and lands the right way round, the only change from round 4 is the gate isolator and it
is correct, and nothing in the files would make JLCPCB stop that the form's remark does not already answer.
