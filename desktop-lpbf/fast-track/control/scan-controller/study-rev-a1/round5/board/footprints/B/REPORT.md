# Footprints and part numbers against the makers' data sheets, helper B's parts

Round 5 board review, item 1 (second half) and item 2 ("each JLCPCB part number is the part, value, voltage rating
and package the design means"). A helper agent did this work cold, from the round 4 board file, the BOM, the placement
file and the data sheets LCSC links for each part number; it was told not to open `ROUNDS.md`, `review/`,
`round4/adversarial/` or `round4/checks/`. Its session could not write report files, so I (the reviewer) wrote this
page with `make_report.py` from its record, `parts.json`, as that stood at 16:16 UTC, Dec 25 2026. Its scripts are in `scripts/`.

**Result: no pin map, polarity or land pattern is wrong on any of the 60 part numbers, and every BOM line is the
part, value, voltage rating and package the schematic means. 10 notes (classes: B, C; A would stop the
order, B costs work, C is a note).**

How each fact is known, in the helper's labels: **ds** = the maker's data sheet (page given in `parts.json`);
**file** = measured on the board file; **lcsc / easyeda** = the public record for the LCSC number, and JLCPCB's
library footprint and symbol (source: JLCEDA/EasyEDA Official Library, https://easyeda.com, https://lceda.cn/);
**calc** = calculated; **suspected** = not confirmed. Data sheets and library files are not in the repository:
each entry of `parts.json` gives the URL and the PDF's sha256.

## Cross-checks over all of its parts

- **bom vs board:** 85 BOM lines, 190 designators, 190 CPL rows: every BOM designator is on the board, fitted, with the same footprint, LCSC number and value text; every CPL row is in the BOM (file; scripts/bom_vs_board.py).
- **my placements:** All 166 fitted placements that carry one of my 60 LCSC numbers are on the top side, are in the BOM with the same number and are in the CPL as 'Top'; the three unfitted ones (D24, U2, U37) are in neither file (file).
- **jlc part pages:** For all 60 LCSC numbers in my list the JLCPCB part page names the same maker, part number and package as the LCSC record (scripts/jlc_page_parse.py); each entry carries the page's values under 'jlc_page'.
- **library symbols:** For every IC, regulator and transistor in my list (Q1, Q2, U22, U30, U25, U24, U26, U27, SP3485, and the six logic types) the pin names of JLCPCB's library symbol are the same as the data-sheet pin map used here (easyeda), a second reading independent of mine. For the two-pad diodes the symbols name pad 1 K (or C, or '-') and the footprints draw '-' at pad 1, except C113958 whose symbol has only the numbers 1 and 2 (its footprint is the same library footprint as C113957's, '-' at pad 1). The SM712 symbol is generic (pin 3 'K', pins 1 and 2 'A1'). LEDs: see C2.
- **cpl landing:** Placing each JLCPCB library footprint at its CPL position and rotation puts every library pad on the board pad of the same number: within 0.23 mm for 44 of the 51 semiconductor placements and within 0.12 mm for all 115 fitted capacitors and resistors of my lines (scripts/cpl_landing_b.py). The other 7 are explained: D5, D6, D9 (library pad 1 is the anode and lands on the board's anode pad, see C2); Q2 and U25 (0.2 / 0.4 mm on one pad, the library pads sit closer together than KiCad's; all three leads still on their own pads); U30 (the library numbers the tab 4, KiCad numbers it 2; lead pads coincide); U22 (the library draws lead 2 and the tab as one pad; leads coincide). The check assumes the assembler puts the library footprint's origin at the CPL position.
- **logic inputs:** Every input pin of U10-U13 and U50-U57 is on a net with a driver or a pull resistor; none floats (file; netpins).
- **courtyard cover:** For all 51 fitted semiconductor placements the footprint's courtyard (file) is larger than the part's largest outline in the maker's drawing (ds: lead tip to lead tip by body length, maxima) by 0.22 mm or more on every side (scripts/courtyard_body.py). Smallest: SOT-23-5 / SOT-23-6, 0.22 mm along the body. Overlaps between neighboring courtyards are a board-level check and were not done here.

## Semiconductors: pin map, polarity, land pattern

| LCSC | Maker's part | Package | Parts | Pin map | Pin 1 / polarity | Land pattern |
|---|---|---|---|---|---|---|
| C14996 | MDD(Microdiode Semiconductor) SS210 | SMA(DO-214AC) | D1 | ok | ok | ok |
| C135085 | DIODES SMBJ58A-13-F | SMB | D2 | ok | ok | ok |
| C8598 | JSCJ B5819W SL | SOD-123 | D3 | ok | ok | ok |
| C113957 | MDD(Microdiode Semiconductor) SMAJ12A | DO-214AC(SMA) | D10 | ok | ok | ok |
| C113958 | MDD(Microdiode Semiconductor) SMAJ15A | DO-214AC(SMA) | D11 | ok | ok | ok |
| C81598 | ST(Semtech) 1N4148W | SOD-123 | D51, D52, D53, D54 | ok | ok | ok |
| C32677 | PROTEK PSM712-LF-T7 | SOT-23 | D20, D21, D22, D23, D25 | ok | ok | ok |
| C12624 | Hubei KENTO Elec KT-0603G | 0603 | D4, D7, D8, D41, D42, D43, D60, D61, D62 | ok | ok | ok |
| C2286 | Hubei KENTO Elec KT-0603R | 0603 | D5, D9 | ok | ok | ok |
| C2287 | Hubei KENTO Elec KT-0603Y | 0603 | D6 | ok | ok | ok |
| C8545 | JSCJ 2N7002 | SOT-23 | Q1 | ok | ok | ok |
| C75547 | Nexperia BSS138P,215 | SOT-23 | Q2 | ok | ok | ok |
| C347258 | UMW 78L05 | SOT-89-3 | U22 | ok | ok | ok |
| C6186 | Advanced Monolithic Systems AMS1117-3.3 | SOT-223 | U30 | ok | ok | ok |
| C11334 | TI REF3025AIDBZR | SOT-23 | U25 | ok | ok | ok |
| C524800 | TI DAC8551IADGKR | VSSOP-8-0.65mm | U24 | ok | ok | ok |
| C79274 | TI OPA197IDR | SOIC-8 | U26 | ok | ok | ok |
| C99395 | TI UCC27517DBVR | SOT-23-5 | U27 | ok | ok | ok |
| C8963 | MaxLinear SP3485EN-L/TR | SOIC-8 | U33, U34, U35, U36, U38 | ok | ok | ok |
| C77273 | Nexperia 74LVC1G123DC,125 | VSSOP-8 | U10, U12, U51, U52 | ok | ok | ok |
| C7666 | TI SN74LVC1G08DBVR | SOT-23-5 | U11, U13, U54 | ok | ok | ok |
| C2859595 | TI SN74LVC1G02DBVT | SOT-23-5 | U50 | ok | ok | ok |
| C98856 | TI SN74LVC3G14DCUR | VSSOP-8-0.5mm | U53 | ok | ok | ok |
| C22046 | TI SN74LVC1G11DBVR | SOT-23-6 | U55, U57 | ok | ok | ok |
| C128412 | TI SN74LVC1G175DBVR | SOT-23-6 | U56 | ok | ok | ok |

## Capacitor and resistor lines: value, rating, package

| LCSC | Maker's part | Package | BOM comment | Parts | Worst voltage or power in use | Check |
|---|---|---|---|---|---|---|
| C55151 | CL32B225KCJSNNE | 1210 | 2.2uF 100V | C2, C3 | 24 V in use; D2 clamps at 93.6 V at 6.4 A (D2's sheet p. 3), below the 100 V rating | ok |
| C12891 | CL31A226KAHNNNE | 1206 | 22uF | C4, C5, C20 | 5 V | ok as a BOM line; C20 as U30's output capacitor: see finding B1 |
| C1604 | 0603B222K500NT | 0603 | 2.2nF | C6 | about 5 V (suspected: the bootstrap supply of U1, not my part) | ok |
| C1613 | CL10B332KB8NNNC | 0603 | 3.3nF | C7 | well under 5 V | ok |
| C14663 | CC0603KRX7R9BB104 | 0603 | 100nF (33 parts) and 100nF X7R (C52) | C8, C15, C16, C17, C22-C31, C37, C38, C39, C42, C45, C47, C48, C50, C53, C54, C64-C72 (33) and C52 | 12 V (13.2 V if +12V_L runs 10 % high, the top of the envelope in PS2's sheet p. 3) | ok; X7R, so the one part meets both comments |
| C15850 | CL21A106KAYNNNE | 0805 | 10uF (5 parts) and 10uF 25V (C34) | C10, C18, C19, C33, C36 and C34 | 12 V on C34 (13.2 V if 10 % high, the top of the envelope in PS2's sheet p. 3); 5 V on the others | ok; 25 V, so the one part meets both comments. X5R, not X7R: at 12 V C34 keeps well under 10 uF (suspected, no curve read); it is a bulk capacitor, not a timing or loop part |
| C106246 | CC0603JRNPO9BN102 | 0603 | 1nF C0G | C14, C43, C63 | 3.3 V | ok |
| C9192 | 1206B472K102NT | 1206 | 4.7nF 1kV | C32 | whatever stands between the head-side ground and the chassis; the pair is limited by R23's 150 V rating, not by C32 | ok for the BOM comment; an ordinary 1 kV ceramic, not a safety-rated (Y) capacitor (lcsc) |
| C28323 | CL21B105KBFNNNE | 0805 | 1uF (3 parts) and 1uF 25V (C46, C49) | C35, C40, C41 and C46, C49 | 12 V (13.2 V if 10 % high, the top of the envelope in PS2's sheet p. 3) | ok; 50 V, so the one part meets both comments |
| C1653 | CL10C220JB8NNNC | 0603 | 22pF C0G | C44 | 7.5 V (10.03 V out, 2.5 V at the inverting input, calc) | ok |
| C1848 | CL31B105KBHNNNE | 1206 | 1uF 50V X7R | C60, C61 | 3.3 V | ok; tolerance and dielectric: finding C8 |
| C342695 | C3216X7R1H335KT000E | 1206 | 3.3uF 50V X7R | C62 | 3.3 V | ok; tolerance and dielectric: finding C8 |
| C25967 | 0603WAF3162T5E | 0603 | 31.6k 1% | R1, R3 | R1: 3.8 V (calc: 5 V x 31.6 / 41.6); R3: the voltage of U1's RON pin, not read (U1 is not my part) | ok |
| C25804 | 0603WAF1002T5E | 0603 | 10k 1% (R2) and 10k (9 parts) | R2 and R11, R33, R35, R51-R54, R63, R66 | 12 V on R35 = 14 mW (calc) | ok; +/-1 %, so the one part meets both comments |
| C25803 | 0603WAF1003T5E | 0603 | 100k 1% (R4, R61) and 100k (R6, R30) | R4, R61 and R6, R30 | R4: 21 V at 24 V in, 51 V at D2's 58 V standoff, 82 V during a 93.6 V clamp (calc; the last is above the 75 V working voltage but only for the length of a surge); R6: 19 V peak at 24 V in, 53 V at 58 V in (calc: input minus the 5 V output) | ok; +/-1 %, so the one part meets both comments |
| C2930064 | FRC0603F1372TS | 0603 | 13.7k 1% | R5 | 2.9 V at 24 V in (calc) | ok |
| C4190 | 0603WAF2201T5E | 0603 | 2.2k | R7, R24 | 2.5 V | ok |
| C23162 | 0603WAF4701T5E | 0603 | 4.7k | R8, R9, R36 | R36: about 10 V = 22 mW (calc) | ok |
| C137745 | RC0603FR-0730K1L | 0603 | 30.1k 1% | R10 | 3.3 V | ok |
| C22808 | 0603WAF1500T5E | 0603 | 150R | R12, R13 | (3.3 - 1.38) / 150 = 12.8 mA with a full 3.3 V drive and typical VF, 25 mW; (3.0 - 1.70) / 150 = 8.7 mA with a 3.0 V drive and maximum VF (calc; VF 1.38 V typ, 1.70 V max at 10 mA, and the sheet recommends 5 to 15 mA: Lite-On sheets 5/19 and 6/19) | ok |
| C21190 | 0603WAF1001T5E | 0603 | 1k | R14, R15, R18, R19, R31, R32, R62, R64, R65, R67, R68, R69 | 5 V = 25 mW on R18, R31, R32 (calc) | ok |
| C23182 | 0603WAF470JT5E | 0603 | 47R | R16, R17 | no steady voltage in normal use (3.3 V logic) | ok. LCSC's own record shows stock 0; JLCPCB's part page shows 524484 |
| C22787 | 0603WAF1200T5E | 0603 | 120R | R20 | see finding C6 | ok; power margin: finding C6 |
| C23228 | 0603WAF6800T5E | 0603 | 680R | R21, R22 | 1.5 V, 3.4 mW idle (calc) | ok |
| C17514 | 0805W8F1004T5E | 0805 | 1M | R23 | rated 150 V; see C9192 | ok |
| C110776 | RT0603BRD071KL | 0603 | 1.00k 0.1% | R26 | 2.5 V when Q1 clamps OPA_IN (6 mW, calc) | ok |
| C705764 | RT0603BRD0730K1L | 0603 | 30.1k 0.1% | R27 | 7.5 V | ok; gain 1 + 30.1/10.0 = 4.01 (calc) |
| C95204 | RT0603BRD0710KL | 0603 | 10.0k 0.1% | R28 | 2.5 V | ok |
| C23185 | 0603WAF499JT5E | 0603 | 49.9R | R29 | normal use: microwatts into a 10 k load. A shorted AOUT at 10 V would be 2 W if U26 could supply it; with the 65 mA output current the JLCPCB page lists for U26 it is about 0.2 W (calc) | ok in normal use; a lasting short on AOUT overloads it (calc) |
| C22775 | 0603WAF1000T5E | 0603 | 100R | R34 | see finding C10 | ok in normal use: finding C10 |
| C17477 | 0805W8F0000T5E | 0805 | 0R | R37 | 0 V | ok |
| C23184 | 0603WAF4992T5E | 0603 | 49.9k 1% | R38 | 3.3 V | ok |
| C17936 | 1206W4F4701T5E | 1206 | 4.7k | R41, R42, R43 | 24 V in: (24 - 2.75 - 1.2) / 4.7k = 4.3 mA, 86 mW; 30 V in: 5.5 mA, 145 mW (calc) | ok |
| C114945 | RC1206FR-07470RL | 1206 | 470R | R44 | 5 V in: 8 mA, 31 mW; 24 V in by mistake: 48 mA, 1.1 W (calc) | ok for the 5 V the silkscreen allows; see finding C1 |
| C2933177 | FRC0603F2493TS | 0603 | 249k 1% | R60 | 3.3 V | ok; see finding C8 |

## Notes

### B-B1 (class B). U30 (AMS1117-3.3, C6186) with C20 (22 uF 25 V X5R ceramic, C12891) as its output capacitor

- **What:** The AMS1117 sheet's 'Stability' paragraph (p. 4) reads: 'The circuit design used in the AMS1117 series requires the use of an output capacitor as part of the device frequency compensation. The addition of 22uF solid tantalum on the output will ensure stability for all operating conditions.' It gives no ESR range and names no other capacitor type. On +3V3_H the board has C20, a 22 uF X5R ceramic, and eight 100 nF ceramics (C23, C25-C31) and nothing else (file). A ceramic's ESR is a few milliohm to a few tens of milliohm (suspected, not read from a sheet), far below a tantalum's, so stability is not covered by the maker's statement. What could go wrong: ringing after load steps or a steady oscillation on +3V3_H, the supply of the five RS-422 transceivers and of the head side of U31 / U32 (suspected; nothing was measured). Many boards run this regulator with ceramic output capacitors without trouble; that is general experience, not evidence about this board.
- **How known:** ds p. 4 (AMS1117) + file (the parts on +3V3_H) + lcsc (C12891 is an X5R ceramic)
- **Second check:** A second document, for the same regulator type from another maker: TI's LM1117 sheet (https://www.ti.com/lit/ds/symlink/lm1117.pdf, p. 15, section 9.2.2.1.3 'Output Capacitor') says the output capacitor 'must meet the required conditions for both minimum amount of capacitance and equivalent series resistance (ESR)' and 'The ESR of the output capacitor should range between 0.3 ohm to 22 ohm'. It agrees in kind: this regulator type wants some ESR. It is not AMS's part, and AMS gives no number, so it does not prove that the AMS1117 needs 0.3 ohm.
- **Fix:** No board change. Either order as is and look at +3V3_H (TP30) on a scope at bring-up, with the four drivers working into the terminated cable and again with the cable unplugged; if it rings or oscillates, replace C20 by hand with a 22 uF solid tantalum of 6.3 V or more in case A (EIA 3216), positive end on pad 1 (+3V3_H), which fits the 1206 pads. Or, to settle it before ordering, change C20's BOM line to such a tantalum: C20 then becomes a polarized part on an unpolarized footprint, so its direction must be checked by eye in JLCPCB's placement preview. I did not choose or check a tantalum part number.
- **Why this class:** Low on the B scale: I expect the board to work as it is. It was C5 in my first pass; raised to B because the maker's stated stability condition is not met and TI's sheet for the same regulator type sets an ESR floor.

### B-C1 (class C). R44 / U44 / J4 pin 4 (notes on field.kicad_sch)

- **What:** Stale notes: the sheet says 'J4: the four 24 V inputs' and 'R44 (4.7k) ... D44 lights', but the board has R44 = 470R (C114945, 1206), no D44, and another note says IN4 is a 3.3-5 V host heartbeat. 24 V on J4 pin 4 would give about (24-1.2)/470 = 48 mA in U44's LED and about 1.1 W in R44 (calc; a 1206 is rated 0.25 W). At 3.3-5 V it is 4.5-8 mA (calc), fine.
- **How known:** file (board values, nets) + schematic text; calc. The board itself is right: the silkscreen prints '5 V max' above 'IN4' (file: text at x 132.31, y 80.39 / 82.89 on F.SilkS).
- **Fix:** Correct the two schematic notes at the next edit. Nothing to change on the board or the order.

### B-C2 (class C). D5, D9 (C2286 red), D6 (C2287 yellow)

- **What:** JLCPCB's library footprints for the red and yellow LEDs number the ANODE as pad 1 (the maker's own drawing also numbers 1 = +), while KiCad's pad 1 is the cathode. Placement is by position and rotation, and in all three library footprints the cathode is on the -x side at 0 deg, the same side as KiCad's pad 1, with CPL rotation = board rotation, so the parts land the right way round.
- **How known:** easyeda (pad positions and the +/- marks drawn on the library footprints); ds p. 2; file
- **Fix:** None needed; when checking JLCPCB's placement preview compare the cathode mark, not the pad number.

### B-C3 (class C). D7, D60, D61, D62 (green C12624 on 3.3 V nets through 1k)

- **What:** VF of KT-0603G is 2.5-3.0 V at 5 mA (ds p. 3), so through 1k from 3.3 V these run at 0.3-0.8 mA by that VF range (calc); VF is lower at such small currents, so the upper end is the more likely (suspected). Dim but visible: the part gives 175-360 mcd at 5 mA (ds p. 3).
- **How known:** ds + calc
- **Fix:** None needed; 470R would make them brighter.

### B-C4 (class C). U22 (78L05, C347258, UMW, SOT-89): +12V_L to +5V_L

- **What:** Load on +5V_L when armed with the gate on, from the loads' data sheets: U20 + U21 (6N137) 8.3 mA typ / 13 mA max each with the LED on (Lite-On DS70-2008-0035 Rev. D, sheet 7/19, VCC 5 V table); R31 + R32 pull-ups about 4.6 mA each (calc); U23's laser side 2.5-4.1 mA typ, 6.2 mA max up to 1 Mbps (Chipanalog CA-IS374x v1.05 p. 10, IDDB); DAC, reference and D8 about 1.5 mA (calc). Total about 31 mA typ, 43 mA with every maximum (calc). In U22: (12.0 - 5) x 0.031 + 12 x 0.002 = 0.24 W typ; with +12V_L 10 % high and every maximum, 0.43 W (calc; +10 % is the top of the tolerance envelope at 10 % load in PS2's data sheet, p. 3 figure; PS2 is unregulated and not my part, and at this load it will sit lower). UMW's absolute-maximum table gives Pd = 400 mW for SOT-89 and a junction range of -20 to 120 C (ds p. 2), with no thermal resistance or mounting condition. The tab pad joins the F.Cu GND_L pour solid, without thermal spokes, and one GND_L via sits 1.2 mm from it (file), so the board cools it better than free air; I cannot put a number on the junction temperature because the sheet gives no thermal resistance. Class C because the typical figure is 60 % of the maker's limit and the tab is on copper; under the rule that the sum of all maxima must stay below the absolute maximum it would be a B.
- **How known:** ds (three sheets) + calc + file
- **Fix:** Nothing before ordering. At bring-up measure U22's case temperature after 10 minutes armed with the gate on. If it runs hot, R31 / R32 can go from 1k to 2.2k (6N137 pull-up range 330R to 4k, Lite-On sheet 5/19), which saves about 5 mA.

### B-C6 (class C). R20 (120R 0603, C22787) across ST_P / ST_N

- **What:** A 0603 is rated 100 mW (lcsc, JLCPCB page). R20 dissipates Vdiff^2 / 120: 33 mW at 2.0 V, 75 mW at 3.0 V, 100 mW at 3.46 V (calc). The scan head's STATUS driver is not on this board and I do not know its swing (suspected: a 5 V RS-422 driver gives about 3 V into this load).
- **How known:** calc; the head's driver is unknown to me
- **Fix:** Nothing before ordering. If the head drives more than about 3 V differential, use an 0805 or 1206 at the next revision.

### B-C7 (class C). CPL positions of U22, U30, Q2, U25 (and smaller shifts on the SOT-23 family)

- **What:** The CPL moves these parts off the footprint origin: U22 by -0.72 mm in x, U30 by -0.18 mm, Q2 and U25 by +0.10 mm, D20-D25 by 0.06 mm, the SOT-23-5 parts by 0.03 mm (file). For U22 and U30 JLCPCB's library footprint has its origin away from the body center (by 0.62 mm and 0.10 mm, easyeda), so a shift is needed. With the shifts as they are, the library's body outline lands within 0.10 mm of the KiCad footprint's center for all 51 semiconductor placements (U22 -0.10, U30 -0.08, Q2 and U25 +0.10, the rest 0.06 or less), and for U22, U30, Q1, Q2, U25 and D20 I checked that every lead shape lands inside its pad (scripts/landing_body.py). For Q2 and U25 the 0.10 mm is the shift itself: that library footprint is symmetric about its origin, so no shift was needed; it is harmless (leads stay on the pads with 0.18 mm or more to the pad end). All this holds if JLCPCB puts the library origin at the CPL position, which I cannot verify from outside.
- **How known:** file + easyeda (body and lead shapes of the library footprints) + calc
- **Fix:** Before confirming the order, look at U22 and U30 in JLCPCB's placement preview: body inside the outline, leads on the pads.

### B-C8 (class C). C52, C60, C61, C62 (X7R timing capacitors) with U12, U51, U52; R60

- **What:** Nexperia: tW = K x REXT x CEXT with K = 1 when CEXT > 10 nF (ds p. 10, note 3); at 10k / 0.1 uF tW is 1.0 ms typ, 1.05 ms max (ds p. 9). So U12 = 49.9k x 100 nF = 5.0 ms, U51 = 249k x 1 uF = 249 ms, U52 = 100k x 1 uF = 100 ms, or 100k x 4.3 uF = 430 ms with JP2 fitted (calc; the silkscreen says 'T_MAX 430 ms'). The capacitors are X7R +/-10 % (lcsc), so each period is within about +/-10 % at room temperature and up to another +/-15 % over the X7R temperature range (dielectric class limit); they see at most 3.3 V on 50 V parts, so DC-bias loss is small (not read from a curve). R60 = 249k and C61 + C62 = 4.3 uF lie beyond the sheet's plotted curves (REXT up to 200k, CEXT up to 1 uF, Fig. 11-13); the sheet itself tests retrigger time with CEXT = 100 uF (p. 10).
- **How known:** ds + lcsc + calc
- **Fix:** Nothing before ordering. Measure the three periods at bring-up (TP21 DWELL_WIN, TP22 P2_OK). If T_MAX has to be tighter than about +/-15 %, trim R61 or use a film / C0G capacitor.

### B-C9 (class C). BOM lines that share an LCSC number: C14663, C15850, C28323, C25804, C25803

- **What:** Each of these numbers is on two BOM lines with different comments. In every pair the one part meets the stricter comment: C14663 is X7R 50 V ('100nF X7R'), C15850 is 25 V ('10uF 25V'), C28323 is 50 V X7R ('1uF 25V'), C25804 and C25803 are +/-1 % ('10k 1%', '100k 1%') (lcsc + JLCPCB pages). How JLCPCB's BOM upload treats two lines with one number I could not check without signing in.
- **How known:** file + lcsc + JLCPCB part pages
- **Fix:** None needed. If the upload objects, merging each pair into one line is safe.

### B-C10 (class C). R34 (100R 0603, C22775) between GATE_DRV_L and GATE_OUT

- **What:** R34 carries the whole gate-output current. Its 100 mW rating is reached at 32 mA (calc). A short from GATE_OUT to GND_L while the gate is high puts up to 12 V across it, 1.4 W (calc), limited in practice by what PS2 can deliver (84 mA full load in the selection table of its data sheet; PS2 is not my part).
- **How known:** calc + PS2's data sheet p. 1
- **Fix:** Nothing before ordering. Keep the load on GATE_OUT below about 30 mA; a larger resistor size is a next-revision item.

## Not checked

- Capacitor and resistor data sheets were not downloaded. Value, tolerance, voltage, dielectric, size and power come from the LCSC record, the JLCPCB part page and the maker's part-number code, which agree for all 35 lines. Capacitance against DC bias was not read from any curve: C34 (10 uF 25 V X5R at 12 V) and C4 / C5 / C20 (22 uF 25 V X5R at 5 V / 3.3 V) will be well under their nominal values (suspected 30-70 % lower).
- How JLCPCB's line turns a CPL row into a placement. cpl_landing_b.py and landing_body.py assume the library footprint's origin goes to the CPL position, turned counter-clockwise by the CPL rotation.
- Stock: read from the public JLCPCB part pages' 'canPresaleNumber' at about 15:30 UTC on 2026-12-25 (assumed to be the quantity that can be ordered). Lowest: C2859595 501, C77273 1140, C524800 2733, C342695 3324, C705764 9528. LCSC's own record shows 0 for C23182 while JLCPCB's page shows 524484. Not checked in the order flow.
- LED cathode mark of the KENTO parts: one reading of one drawing (p. 2), no text. The placement direction does not rest on it (it rests on the library footprint's +/- marks and pin names), only the visual check does.
- UMW 78L05 pin 1 side in SOT-89: the outline drawing (p. 16) has no pin numbers. The order Output / GND / Input = 1 / 2 / 3 comes from the p. 1 sketch and block diagram and from JLCPCB's library symbol (1 OUT, 2 GND, 3 IN).
- SP3485 package drawing: the PDF LCSC links (Exar, 2012, 9 pages) has none. Read instead from MaxLinear's current sheet, https://www.maxlinear.com/ds/sp3485.pdf Rev. 2.0.2 p. 8 (NSOIC8, POD-00000108).
- Thermal resistance of U22 and U30 on this board. PS1 / PS2 are not my parts: from PS2's sheet I read only the tolerance envelope (p. 3 figure: +10 % at most at 10 % load, nominal input), which keeps +12V_L under about 13.2 V, below U27's 18 V recommended maximum and D11's 15 V standoff (calc).
- Solder-mask webs and paste apertures of the 0.5 mm pitch parts (the board has pad_to_mask_clearance 0, file): not part of my list.
- Body heights: taken from the data sheets for the semiconductors (body_h_max). The tallest of my parts are C2 / C3 (2.5 mm nominal by Samsung's thickness code J in the part number, not read from a sheet) and D2 (2.50 mm max, ds). Not compared with any enclosure limit; I know of none.
