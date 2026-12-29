<!-- Saved by the reviewer from a helper's final message, unedited below the line. The helper read the earlier
reviews (after the cold list was pushed) and compared them with the cold list; it changed nothing in the repository.
Paths in it are relative to `desktop-lpbf/fast-track/control/scan-controller/study-rev-a1/`. -->

# Comparison, reading half: earlier board material against the fresh round 6 board review

All paths are relative to `desktop-lpbf/fast-track/control/scan-controller/study-rev-a1/` (S). Nothing in the repo was changed; my one helper script is in `/tmp/cmp/`.

**Coverage.** A and C are complete for what I read. B is partial.

- **Read in full:** `ROUNDS.md`, `review/layout/REPORT.md`, `round5/board/COLD-FINDINGS.md`, `round5/board/README.md`, `review/installed/README.md`, `round5/board/footprints/A/REPORT.md`.
- **Read in part:** `review/best-practices/README.md` (lines 28-227), `review/layout/footprints/REPORT.md` (1-160), `review/layout/stock/REPORT.md` (1-30), `review/installed/fit/FIT.md` (129-160, 338-350), `review/installed/ENVIRONMENT.md` (96-117), `review/placement/README.md` (headings and the findings table).
- **Searched only:** `CHECKLIST.md`, `checklist.csv`, `CABLES.md`, `BENCH.md`, `NOISE.md`, `THERMAL.md`, `FACTS.md`, the placement review's `CHECKS.md`, `DATASHEETS.md`, `PASSIVES.md`, `SIM.md`, all of `review/system/`, `round5/board/footprints/B/REPORT.md`, `review/layout/fixes/`.
- **Not opened:** `review/layout/out/*.json`, `review/layout/round3-layout/` (round 3 was dropped), `review/placement/oss/` and `out/`, `round5/board/data/parts_table.md`, `round5/board/checks/*.py`.

Your uncommitted `round6-review/board/out/earlier_claims.txt` already tests six claims; I did not repeat them and cite it below.

## Ratings, quoted

`ROUNDS.md:5`: "A finding is a **must-fix** if the board could fail, hurt someone, damage the laser or scan head, or be refused by the assembler. It is a **should-fix** if it would cost a day or more on the bench or a respin. Everything else is **later**."

Stop rule, `ROUNDS.md:3`: "Stop when a full round finds no must-fix and no should-fix item. Nothing here is ordered."

## A. Your findings: known or new

| Finding | Known? | Where, and quote | Concluded there; rating | Numbers (earlier / yours) |
|---|---|---|---|---|
| BR-1, J2 flange | Known, four places | `review/layout/REPORT.md:130` (finding 13): "the flange's front face lands 1.16 mm inside the board edge, not 1.04 mm beyond it". Also `ROUNDS.md:145`, `round5/board/README.md:47` (C-1), `review/installed/fit/FIT.md:146-147` | No board change; fix at the box (2.4 mm conductive spacer frame, or J2's own jack screws through the wall). Later (round 5). Still open (`ROUNDS.md:145`, `:305`) | 1.16 inside / 1.16. Near row 9.26 / 9.26 (I re-read the board: rows 9.26, 10.68, 12.10). 8.10, 9.52, 10.94 / same. Shell 4.74 by drawing (`round5/board/footprints/A/REPORT.md:27`) / 4.74. JLCPCB outline end y 104.62 (`round5/board/COLD-FINDINGS.md:50`) / 104.70: differs by 0.08. The real wall is 2.42 behind the flange (`FIT.md:147`); your 2.2 is against the KiCad model, as the layout review's |
| BR-2, PS1 is 1000 VDC | Known | `round5/board/README.md:52` (C-6): "JLCPCB's C512048 is RLT's B0505S-1WR3, rated 1000 VDC for a minute, not 1500." Also `review/installed/noise/NOISE.md:320`, `review/placement/DATASHEETS.md:88` | Text only. Later. Round 5 asked for the notes to be fixed "when next opened" (`README.md:81`); round 6 did not: `round6/design.py:234` and `:292` both still say "1.5 kVDC" (PS2's is right) | 1000 VDC / 1000 VDC |
| BR-3, 0.94 at PS1 and PS2 | Known | `ROUNDS.md:100`: "0.94 mm gaps at PS1's and PS2's own pins (A3)". `review/layout/REPORT.md:153`: "0.94 mm between each one's pins 2 and 3, 1.5 mm from pin 3 to the +5V track at pin 2". Also `round5/board/README.md:122` | Left on purpose. Later. `REPORT.md:154`: the spec accepts it for circuits of 24 V or less. The installed review weighs the same gap harder: `NOISE.md:262` suspects flashover in a static discharge with no `GND_L` tie (open finding No. 6, should-fix, fixed off the board) | 0.94 (0.948, `REPORT.md:316`; 0.95, `review/best-practices/README.md:193`) / 0.94. Your "everywhere else it is 3.50" does not hold: see B1 |
| BR-4, U1's vias in the paste windows | Known | `ROUNDS.md:142`: "Solder can wick into the four 0.3 mm vias, or gas can be trapped under their tents, leaving voids under the exposed pad." Also `review/placement/README.md:155` (finding 8) | Left; "the vias are intended, and the remark says so". Later. Carried into round 6 (`ROUNDS.md:305`). The placement review adds that TI asks for 5 to 9 vias and the board has 4 (`DATASHEETS.md:67`) | 4 vias, 0.3 mm / same (I read both board files: 0.6/0.3). Your solder volumes are new |
| BR-5, parts beside PS1 and PS2 | Known | `review/layout/REPORT.md:253`: "C19 (0.8 mm from PS1), R68 and D7 (1.0 mm from PS1), C18 and C33 (1.2 mm from PS1 and PS2)". `round5/board/README.md:53` (C-7): "Pads stand 0.6 to 0.7 mm from the modules' body ends" | None. Later (a note). Round 5 says all five stood in the same places when JLCPCB's collision check accepted the Dec 23 order, which weakens "JLCPCB's spacing check may list them" | 0.6 to 0.7 pad to maker's body, 0.83 body to body, 0.8 to 1.2 pad to pad / 0.56 to 0.75 pad to JLCPCB body. Compatible |
| BR-6, no LED legends | **Not found as a finding** | Nearest: `review/installed/README.md:180` ("None can be seen with the lid on"); `review/best-practices/README.md:204` lists the LEDs as fine; `round5/board/README.md:211-212` lists what a person would miss, without the LEDs | Open finding No. 5's silkscreen list never included LED names | I listed the board's 70 texts: none is an LED legend. Searched: LED with silk, label, legend, printed, named; D4, D5, D6, D60 to D62 |
| BR-7, same title on rounds 4 and 6 | Known, in round 6's own pass only | `ROUNDS.md:253`: "The board is marked like round 4 (L5)." Older mentions describe the title only (`review/layout/REPORT.md:124`, `:202`) | Left: "each would mean another board export". Later | I read both boards: the title is "FT-1 SCAN CONTROLLER   rev A1" on each |
| BR-8, unsupported Pico corner | Known | `review/installed/README.md:160`: "It overhangs the nearest standoffs by 54 mm; a press on BOOTSEL bends it 0.4 mm". Also `review/installed/ENVIRONMENT.md:103-112` | "Verdict: fine" for vibration; optional stick-on post near (160, 30), which cuts the bend to 0.05 mm. No rating; not in `ROUNDS.md` | Same four holes. 54 mm outside the line between the two nearest standoffs / 60 corner to nearest hole. Both right: the corner is 53.5 from that line |
| BR-9, 280 against 250 vias | Known count, other convention | `review/layout/REPORT.md:156`: "285 of round 2's 351 vias lie within 0.35 mm of a pad opening"; 284 of 354 for round 4 (`:533`) | Then: order "Tented". Since overturned (see B4) | The layout script counts from the via's 0.6 mm ring (`review/layout/scripts/jlc_table.py:263-265`); you count from the hole. My own count on round 6, pads taken as rectangles: 251 by hole, 284 by ring. Your explanation holds |
| BR-10, C27 to C29 far from pin 8 | Known, three reviews | `round5/board/COLD-FINDINGS.md:123`: "U34, U35, U36 VCC to C27, C28, C29 at 7.8 mm". Also `review/best-practices/README.md:152-153`, `review/placement/PASSIVES.md:29-31`, `review/placement/sim/SIM.md:96` | Later everywhere; no failure | 7.8 / 7.8. Others: 6.3 mm apart, 9.7 to 10.8 mm of copper. Inductance 8 nH (round 5), 3.0 to 3.3 nH (placement) / about 10 nH. Dip 25 mV (round 5), 133 to 162 mV simulated with four drivers switching together (`SIM.md:96`, `:148`) / tens of mV. The simulated dip is 2 to 6 times yours; same verdict |
| BR-11, small texts | Known | `ROUNDS.md:29`: "25 are 0.8 mm and 4 (J3's pin numbers) 0.7 mm, each where 1.0 mm did not fit". Also `ROUNDS.md:100` (A5), `round5/board/README.md:51` | Left. Later | 29 / 29 (4 + 5 + 20). C81's 0.8 mm reference is left for a next export (`ROUNDS.md:255`) |
| BR-12, drill maps | The maps are known; the size effect is **not found** | `review/layout/REPORT.md:146`: "two drill maps (`-drl_map.gbr`), drawings for a person that JLC does not need" | No concern. The first order's zip had the same two maps, and round 5 says round 4's zip holds the same 16 file names as the accepted one (`round5/board/COLD-FINDINGS.md:332`), which weakens the suspected effect | No earlier number. Searched: drill map, drl_map, drill drawing, 168, 124 |
| BR-13, 0.12 strokes, strokes over the edge | Known for round 2 | `review/layout/REPORT.md:124`: "all 226 are 0.8 mm high with 0.12 mm lines (JLC's page asks 1.0 mm and 0.15 mm)". `:325` counts 8,212 strokes at 0.12 mm. `:151`: "12 silkscreen near the edge" | Finding 7 is "answered in round 4, with the 29 small texts as the remainder" (`:431`). That covers texts; round 4's check counts texts only (`ROUNDS.md:29`) | Your 886 outline strokes at 0.12 are what round 4 left. 12 edge warnings (16 with JLCPCB's rule file, `review/layout/fixes/round2b/checks/SUMMARY.txt:7`) / 17 |
| BR-14, shared part numbers | Known | `review/layout/REPORT.md:47-48`: "13 rows share a part number with another row (counted from the BOM: six numbers, on 13 rows)". Round 4: `:524-526`; `round5/board/README.md:133-134` | Tick every row. No rating | Six numbers, 13 rows / same |
| Cross-note, J2 ground pins | Known, and read differently | `round5/board/README.md:49` (C-3): "J2 carries no ground contact, so the HEAD island's 0 V follows the head only through the signal pins". `review/installed/CABLES.md:114`: 7 to 13 and 20 to 25, no connection, "do not connect" | "Not a board finding". The head maker's sheet marks those pins "DO NOT CONNECT" (`review/installed/sources/FACTS.md:501-502`). "Ground on 11, 23, 24" is the generic assignment, which round 5's helper marked "SUSPECTED" (`footprints/A/REPORT.md:115`). Bench check: `review/installed/BENCH.md:23` | No numbers. I could not read the maker's sheet |
| Cross-note, U30's ceramic | Known | `round5/board/README.md:55` (C-9): "The maker names a 22 µF solid tantalum for stability and gives no ESR range". Also `review/best-practices/README.md:111` | No order change. Later. Round 5 asked for a scope on TP30 and five 22 µF tantalum capacitors on the bench (`README.md:78-79`). `ROUNDS.md` mentions neither U30 nor TP30 (I counted 0 of each), so that line is still in no list | C20 is 22 µF X5R plus eight 100 nF / same |

## B. Earlier conclusions to test, conflicts first

**Conflicts**

1. **Your own sentence, not an earlier one.** BR-3 and your isolation row say 3.50 everywhere but the 0.94. The earlier material says otherwise, and your raw file agrees with it:
   - `ROUNDS.md:50` and `:199`: smallest gap between two domains' tracks, vias and pours 2.827 mm.
   - `review/layout/REPORT.md:153`: 1.5 mm from pin 3 to the +5V track; 3.0 mm between U32's pad rows; a +5V track on In2 3.36 mm from the head's pours.
   - `round5/board/README.md:120-126`: 2.39, 3.00, 3.14, 3.39, 3.48 mm.
   - Your `out/isolation_detail_round6.txt`: 2.827 mm (F.Cu and In2.Cu), PS1 and PS2 pad 3 to a LOGIC track 1.540 mm, U32 pad to pad 3.000 mm, U32 pad 5 to the LOGIC pour 3.294 mm.
   - Round 5's cold list made the same slip and corrected it (`round5/board/README.md:116-118`). The layout review adds that the spec's exceptions sentence should name U32 as well.
2. **Round 5's cold list is wrong about the 0.4 mm holes.** `round5/board/COLD-FINDINGS.md:330`: "4 of 0.4 mm (U1)". On both boards the four 0.8/0.4 vias are on +24V, at (147.90, 36.30), (149.60, 31.49), (146.26, 72.50) and (152.35, 43.91). U1's four are 0.6/0.3. `ROUNDS.md:105` (K-L1) has it right, and so does BR-4.
3. **The placement review closes TI's rule on a wrong ground.** `review/placement/DATASHEETS.md:68`: "Not in the board file: a fab option. The layout review asks for tented vias in the order notes." The four vias are open on top (your `out/mask_over_vias.txt`: 4 of 355 open on top, 0 on the bottom). The remark also tells JLCPCB to leave them unplugged (`round6/order/ORDER-FORM.md:34`), and the order is now "Plugged". The rule is unmet on purpose; `ROUNDS.md:142` is the honest record.
4. **"Tented" is superseded.** `review/layout/REPORT.md:41` chose "Tented", not "Plugged", and `round5/board/COLD-FINDINGS.md:81` checked "tented vias" as right. `ROUNDS.md:13`: "JLCPCB no longer offers tented vias on this board, only plugged", and "neither reviewer has seen that change". Not tested by the fresh review; see D2.
5. **Reference positions, as worded.** `ROUNDS.md:29`: "every part's reference is within 1.0 mm of its own part". Your `out/earlier_claims.txt` item 6 has 18 test-point numbers 1.04 to 2.91 mm away. It holds only with test points left out, which round 5 said (15 of them at 1.2 to 2.4 mm, `round5/board/README.md:104-106`).
6. **A stale thermal statement.** `review/installed/README.md:76-77`: "PS2 and U20 reach their 85 °C ratings first." That U20 was the optocoupler; round 6's is another part. The model's loads are rev A's (`review/layout/REPORT.md:447`). Not tested by the fresh review.
7. **Your decoupling row hides U23.** "Every IC has a capacitor within 4.8 of each supply pin except BR-10" holds in round 6 only by straight line, through U20's new C81, 2.75 mm from U23 pin 1. Your `out/layout_checks.txt` has no line for U23 pin 1 (only pins 16 and 7). U23's own C37 sits at pin 7, an enable pin, 8.21 mm from pin 1 (my reading of `out/round6_pads.csv`). Earlier: 8.2 mm (`round5/board/COLD-FINDINGS.md:124`), 6.7 mm (`review/best-practices/README.md:152`), 24 mm of copper and 112 mV dips, "the worst supply pin on the board" (`review/placement/README.md:151`, later). The copper path from C81 to U23 pin 1 is not tested.
8. **Smaller number differences, same conclusions.**
   - U30 pin 2 to C20: 9.08 mm in your `out/layout_checks.txt:80`, against 1.2 mm (`review/best-practices/README.md:222`, which says its own first figure was "to the tab"). Yours is probably to the tab pad too.
   - The remark's "about 4.6 mm" for J2's shell (`ROUNDS.md:87`), against 4.74 by the drawing.
   - "Longest slot that isn't a barrier: 3.7 mm" in the In1 plane of round 2 (`review/layout/REPORT.md:158`), against your "no slot". Probably merged via clearances; not tested on round 6.

**Agrees with the fresh review** (first three rows are my own reads of the round 6 board)

| Claim | Where | Result |
|---|---|---|
| R66 0.99 mm and C8 1.38 mm from the edge; a via 0.95 mm from it | `ROUNDS.md:155` | 0.985, 1.375; `BUCK_FB` via center 0.950 (ring edge 0.65) |
| C79 2.5 mm from J3 pin 1's pad | `ROUNDS.md:28` | 2.51 mm |
| J2's near pin row 9.26 mm from the edge | `review/layout/REPORT.md:130` | 9.26 |
| No via in or under 0.20 mm of a pad but U1's four; closest 0.232 mm | `ROUNDS.md:56`, `REPORT.md:401` | `out/earlier_claims.txt` item 1: same, 0.232 at U53.2 |
| Mounting pads: track 0.596 mm, pour 0.5 mm | `ROUNDS.md:57` | item 2: same |
| U20's pad gap 8.85 mm | `ROUNDS.md:200` | 8.850 |
| CHASSIS 0.30 mm from HEAD on all four layers; 11.6 mm² of bottom CHASSIS copper over HEAD on In2 | `round5/board/COLD-FINDINGS.md:263-265` | your `out/isolation_round6.json`: 0.3005 on all four; 11.59 mm². It also shows HEAD on F.Cu and In1 over bottom CHASSIS copper (12.6, 12.7 mm²) and top CHASSIS copper over HEAD (5.4 to 5.5 mm²), which your cold list does not mention |
| LASER and FIELD 8.7 and 17 mm from chassis copper | `review/layout/REPORT.md:155` | 8.7, 17.3 |
| MH1 and MH4 carry no net | `round5/board/README.md:57` | `out/paste_mask_edge.txt`, section 4 |
| Copper to edge 0.65; mask web 0.15; via holes 0.265 apart | `review/layout/REPORT.md:156` | same (`out/paste_mask_edge.txt`, `out/drill_check.txt`) |
| Round 4 drill counts, 456 holes | `round5/board/COLD-FINDINGS.md:330-332` | round 6: one more 0.3 mm hole, 457 |
| Placement offsets U22 0.72, A1 0.31, U30 0.18, U25 0.10 mm | `review/layout/footprints/REPORT.md:81-83` | `order-files/REPORT.md:144`: same |
| J1's body 0.90 past the edge; USB socket flush | `round5/board/README.md:48` | `footprints-critical/REPORT.md:50`, `:117` |
| 162 nets, 688 pins, 0 shorts, 0 opens; DRC 0/0/0 with 22 warnings; 29 small texts; D5, D6, D9 anode-first | `ROUNDS.md:194-195`, `:207`; `REPORT.md:127` | same in your cold list |

**Not tested by the fresh review**

- "J1's leads read as 0.56 mm too short. That last one is a false alarm" (`ROUNDS.md:89`). It rests on Kefa's 4.10 ± 0.30 mm pin (`review/layout/footprints/REPORT.md:91`); I found no pin length in your helper reports.
- "the form turns "Tented" off for this board" (`round6/order/ORDER-FORM.md:32`).
- PS2 5.0 K over its full-load rating in the hottest case (`ROUNDS.md:305`): a model.
- Round 5's claim under BR-5 that JLCPCB's collision check accepted the five neighbors on Dec 23.
- The crosstalk, ringing and ripple rows (`ROUNDS.md:201-203`): models.
- How JLCPCB turns a placement row into a placement (`round5/board/README.md:224-226`). 184 of round 4's 190 rows equal an accepted order's; round 6's new rows have no such backing.

## C. Still open for round 6

**The "Open findings" table, `ROUNDS.md:315-341`, compact**

| No. | Finding | Level | State |
|---|---|---|---|
| 1 | C4 and C5 away from L1 | should (was must) | fixed; 7.4 mV in round 4 |
| 2 | U50 out of stock | must | fixed in round 4 (C2859595) |
| 3 | Round 3's second gate channel | must, round 3 only | round 3 dropped |
| 4 | U27 pins 4 and 5 bridged | closed | |
| 5 | Silkscreen names, RESET, pin numbers, "5 V max" | should | fixed in round 4 |
| 6 | No `GND_L` tie to chassis at J3 | should | **off the board**: 4.7 nF 1 kV and 1 MΩ from J3 pin 2 to the hood's stud |
| 7 | Plain 6N137 has no rated noise immunity | should | U20 replaced in round 6; U21 unchanged, rated at 350 Ω with 1 kΩ fitted |
| 8 | Q2's threshold at power-up | should | fixed in round 4, closed in round 6 |
| 9 | 28 vias too close to a pad | should | done in round 2b |
| 10 | HASL under 0.5 mm pitch parts | should | order form: ENIG |
| 11 | RESET can't be pressed with the lid on | should | **open** |
| 12 | Mounting-pad clearances | later | fixed in round 4 |
| 13 | Gate optocoupler outside its specified supply (B1) | should | round 4 boards: open, bench gate. Round 6: settled on paper |
| 14 | Fault-list estimates | later | re-rated by hand |
| 15 | Paste on unfitted pads; order-gate swap; no rail line | later | fixed in round 4 |
| 16 to 18 | Bench gate as first written; rail row; C79 note | should | fixed |
| 19 | `+5V_L` over 7 V if U22 fails shorted | later | **open** |
| 20 to 24 | Bench-gate and form corrections | should | fixed |
| 25 | Gate no longer forced off when `+5V_L` is missing | later | **open** |
| 26 | U20 pins 1 and 2 bridged: new dangerous solder fault | later | found by bench step 7a |
| 27 | U20 stock 130, no alternative in JLCPCB's library | later | **open** |

**Other open board and order items**

| Item | Rating | Recorded |
|---|---|---|
| JLCDFM has not seen round 6's files; run both checks on the day | day of the order | `ROUNDS.md:244`, `:300` |
| Placement preview: U20; D3, C5, C1; decline turning D5, D6, D9; U22 and U30 will look offset | day of the order | `ROUNDS.md:244`, `:155`; `round5/board/README.md:71-77` |
| A person's look at the silkscreen | day of the order | `ROUNDS.md:155` |
| Stock re-read; U20 first | day of the order | `ROUNDS.md:299` |
| Quantity and order-number mark left to the person ordering; job file says 1 oz inner copper and no finish, form says 0.5 oz and ENIG | day of the order | `ROUNDS.md:155` |
| Rails off before the first USB connection; then look at R66, C8 and the Pico's edge pads | on arrival | `ROUNDS.md:155` |
| U1's thermal vias; R34 on a `GATE_OUT` short; PS2 in the thermal model | later | `ROUNDS.md:305` |
| Layout findings 5 (U57's via neighbors), 6 (C3's path), 12 (sharp corners), 13 (J2); the Pico's RUN pin has no net or test point | no rating; "still in the board" | `ROUNDS.md:145`, `:305` |
| Bridges to inspect: Pico pins 10 and 11; U54 pins 1 and 2 | carried | `ROUNDS.md:305` |
| U21's own supply bands and common-mode estimate | later | `ROUNDS.md:297` |
| Round 6 pass 1: U20 pins 0.67 mm apart; `GATE_L` 0.26 mm from `+5V_L`; copper under U20; D5's reference; `NARM` via 0.15 mm from TP40 | later, left | `ROUNDS.md:253` |
| U30's bring-up line and five tantalum capacitors | later | `round5/board/README.md:55`, `:78`; **in no `ROUNDS.md` list** |
| CHASSIS 0.30 mm from HEAD copper; next revision 1 mm | later | `round5/board/README.md:56`; not in `ROUNDS.md` (0 mentions) |
| MH1 and MH4 carry no net | later | `round5/board/README.md:57` |
| U22 0.43 W worst case against 0.4 W; R20 and R34 near rating; dim green LEDs | later | `round5/board/README.md:58` |
| Stale notes on the schematic sheet (N-1) | later | `round5/board/README.md:59`; still in `round6/field.kicad_sch` (R44 is 470 Ω on the board) |
| Bottom silkscreen blank; no pin numbers at J2 | later | `round5/board/README.md:51`, `:211-212` |
| L1 saturates at 1.65 A against U1's limit of up to 1.75 A | later | `review/placement/README.md:156` |
| Placement findings 2 to 16, among them C37 and C38 at U23's enable pins, one ground via per TVS, no series resistor on the XY lines | later | `review/placement/README.md:149-163` |
| Clamp diodes on branches (GATE_OUT 11.0 mm); SM712 clamps at 19 to 26 V against about ±15 V; no clamp at J9; no pull-up on DAC_CS; dry contacts only on IN1 to IN3 | no rating | `review/best-practices/README.md:68-80`, `:131-158` |
| Box and wiring: plug cutouts the wrong height, DB-25 spot face, status cable gland, no RESET button | off the board | `review/installed/README.md:153-158` |

I did not verify each placement and best-practices row on the round 6 board; round 6 changed only the gate parts, so they should stand.

## D. What else to know before the verdict

1. **Earlier verdicts.** Round 5's board review: "order round 4 as it is" (`round5/board/README.md:8`). Round 6's loop stopped with no must-fix and no should-fix (`ROUNDS.md:14`). Round 4 "stays the fallback order" (`ROUNDS.md:159`), but it reopens No. 13: boards that fail the bench gate "cannot drive a laser until those parts are changed or a fix is designed" (`ROUNDS.md:13`).
2. **Via covering is the largest untested assumption on the form.** The order is "Plugged" with a remark asking for mask only on the 250 (by hole) to 280 (by ring) of 355 vias that break JLCPCB's own 0.35 mm rule. The form's ground is that rev A "was ordered and accepted as Plugged with vias closer to pads than these" (`round6/order/ORDER-FORM.md:32`). JLCPCB paused the first order to ask about vias in pads (`review/layout/REPORT.md:51-52`), so a hold with a question is a known outcome.
3. **JLCDFM.** It has never seen round 6. On round 4 its board check ran before the last silkscreen change and its assembly check before the paste change (`ROUNDS.md:155`). Expected red results: U1's four vias, connectors at the edge, the Pico's edge pads, and J1's leads (`ROUNDS.md:89`).
4. **What the log admits got worse in round 6** (`ROUNDS.md:219-227`, `:185`):
   - one new dangerous solder fault, U20 pins 1 and 2 bridged (dangerous faults 53 to 52 overall);
   - latent faults 88 to 100;
   - the gate is no longer forced off when `+5V_L` is missing;
   - gate delay about 25 ns more per edge;
   - a crosstalk row at 33.4 % by the model's default drive, 0.9 % with the real drive;
   - text boxes overlapping, 94 to 96;
   - U20 stock 130 with no alternative; buying about ten is suggested;
   - $2.78 more per board.
5. **Round 6 rerouted gate nets after round 5's two fresh reviews.** Round 4 had declined such a change because "it reroutes a gate net that no review has seen" (`ROUNDS.md:137`). Before yours, only round 6's own two passes saw that copper.
6. **Risks accepted on purpose:** the 0.94 mm at the converters' pins, CHASSIS at 0.30 mm, U1's open vias, the small texts, J2's position, and no chassis tie on the board. The tie cannot be routed: "`ROUNDS.md` No. 6 can't be routed as written" (`review/placement/README.md:81`).
7. **Your BR-1 board fix was offered and withdrawn in round 5.** With J2 moved out, the shell reaches 5.9 mm past the wall's inside face against 5.42 mm of room, so the board no longer goes into the box flat (`round5/board/README.md:130-132`; `FIT.md:402`).
8. **Rev A boards are on order with the same silkscreen sizes, U30 circuit and J2 position.** Earlier reviews point to them for text legibility (`review/layout/REPORT.md:124`) and U30 on a scope (`review/best-practices/README.md:111`, `:173`). They can settle BR-1, BR-11, BR-13 and the U30 note without waiting for round 6.
9. **Installed limits:** keep the air around the box at or below 35 °C, 30 °C with the W5500 fitted or the lid covered (`review/installed/README.md:26`). The whole-machine review says "nothing from this review has to go on the board before a reorder" (`review/system/7-changes.md:3`).
10. **Order-form facts from the layout review:** Standard assembly because of the Pico 2, with an X-ray line on the quote (`review/layout/REPORT.md:42-43`); tick all 85 rows.
11. **The Edison note:** treat the gate chain "as functional only"; it cannot be credited as a safety function under ISO 13849 (`ROUNDS.md:343`).
