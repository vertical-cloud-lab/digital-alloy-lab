# BOM stock and exact part numbers, and whether C7394016 can replace U50's part

Read live on **2026-12-25, 07:19 to 07:57 UTC**, from JLCPCB's parts library and LCSC, for the released rev A BOM
(`kicad/out/jlc/scan-controller-bom.csv`: 84 lines, 190 parts, 77 LCSC numbers). Round 2 uses the same BOM.

**Answer.** One line stops an order as the BOM stands: **U50's part, C16360, has 0 at JLCPCB and 0 at LCSC.** Change
that BOM line to **C2859595**. It is the same Texas Instruments device (SN74LVC1G02DBVT, the 250-piece reel of the
SN74LVC1G02DBVR), JLC has 583, and the CPL row stays as it is. The UMW part (C7394016) fits the pads and works in this
circuit, but it is a different chip with a different input specification, so it isn't a true drop-in, and it isn't
needed. Every other line is in stock at JLC with at least 6 times what 5 boards need.

Per-line table: [`bom_stock.csv`](bom_stock.csv). Scripts: [`scripts/`](scripts/).

**Read again at 10:12 to 10:18 UTC, all 77 numbers** ([`stock_reread.csv`](stock_reread.csv)). The answer is
unchanged. U50's C16360 is still at 0 and C2859595 still at 583. No other line is at 0 or under 200. One thing
changed for the better: **the Pico 2 (C41407547) was restocked, from 34 at 09:13 UTC to 994** (LCSC 960), read twice.
L1's C83451 is at 970, where it was at 09:13. The largest fall is C1's C45162, 5,307 to 4,787, which is 800 times
what five boards need. The tables below show the first read.

**A third read at 11:24 UTC, by the repo's own resolver.** `kicad/jlc_parts.py`, run in a scratch copy with patch 01
applied, read every line again from JLC (the last column of [`stock_reread.csv`](stock_reread.csv)). All 84 lines
resolve, each with stock for five boards, and the script raises no stock flag. Its only flags are the Pico's two
notes: Standard assembly only, and X-ray inspection. Under 1,000 at JLC: J2's C77838 460, U50's new number C2859595
583, L1's C83451 970, the Pico 994. No line moved by more than 5 % since 10:15 except one resistor line that was
restocked. The same script without patch 01, at 11:32 UTC, raises its error for U50: "stock 0 < 40 needed: out of
stock for this order". So C16360 was still at 0 then, and the repo's own check sees it; its stored result dates
from Dec 17.

**A last read at 11:48 UTC, inside the order-file chain.** `RESOLVE=1 bash ../fixes/make_order_files.sh` on round 2
runs the same resolver live and then the export (the column `jlc_stock_repo_resolver_2026-12-25T11:48Z`). No stock
flag again, the same four lines under 1,000 with the same figures, no line moved by more than 5 % since 11:24, and
the thinnest line holds 57 times its order quantity. A minute later this review's own script read the six numbers
that matter: C16360 0 at JLC and 0 at LCSC, C2859595 583 (LCSC 437), L1's C83451 965 (five fewer than at 11:48),
its alternative C354635 29,406, the Pico 994 (LCSC 960), J2's C77838 460 (LCSC 92).

**And once more at 12:25 UTC**, with the same script, for the thin lines and for round 4's changed numbers: C16360
still 0 at JLC and 0 at LCSC; C2859595 583 (LCSC 437); the Pico 994 (LCSC 960); J2's C77838 460 (LCSC 92). **L1's
C83451 was at 864**, about 100 fewer than 37 minutes earlier, which is its fastest fall today. That is still many
times what five boards need, and C354635 stands behind it. Round 4's numbers: C75547 (Nexperia BSS138P,215) 281,459 at JLC and 281,440
at LCSC; C92651 (Lite-On 6N137S-TA1-L) 98,145 and 98,185; C23162 (4.7 kΩ, basic) 21.3 million at JLC.

**Round 4's own BOM, every line, 12:41 to 12:45 UTC.** Round 4 got order files at 12:34 UTC, so this review's
script read all 78 part numbers of `round4/order/jlc/scan-controller-bom.csv` once
([`round4_bom_stock.csv`](round4_bom_stock.csv), sorted by JLC stock). None is at 0. The same four lines are under
1,000 at JLC: **J2's C77838 385** (460 twenty minutes earlier, its largest step today; LCSC 92), U50's C2859595
583, L1's C83451 864, the Pico 994. The thinnest line by stock over the five-board quantity is still C77273
(1,154 for 20 pieces, 57 times); J2 holds 77 times its five pieces. 46 numbers are extended parts and 32 basic;
all are offered for Economic and Standard assembly except the Pico 2, which is Standard only. J2 and L1 are on
round 2's BOM too, so the figures hold for either order. No alternative was searched for J2; a drop-in would
need the same pin-row and flange geometry (finding 13 of the main report).

## What should stop an order

| Line | Part | JLC stock | Needed for 5 boards | What to do |
|---|---|---|---|---|
| U50 | C16360, TI SN74LVC1G02DBVR | **0** (3 on Dec 23, 217 on Dec 17) | 9 (5 + 4 attrition) | Change the BOM line's LCSC number to **C2859595** |

Not checked: whether JLC still holds the parts bought for the first order, and whether a reorder can draw on them.
That needs the JLC account. If it can, U50 is covered without a change.

## Low stock and alternatives

Rule: JLC stock of 0, or under 5 times the 5-board need, or under 200 pieces.

| Line | Part | JLC now | LCSC now | Dec 23 | Dec 17 | Need (5 / 2 boards) | Alternative in stock at JLC |
|---|---|---|---|---|---|---|---|
| U50 | C16360, TI SN74LVC1G02DBVR | 0 | 0 | 3 | 217 | 9 / 6 | C2859595, TI SN74LVC1G02DBVT: 583. See the ranking below |
| A1 | C41407547, Raspberry Pi Pico 2 | 34 (**994 at 10:15 UTC**, restocked) | 34 (960 at 10:15) | 44 | 395 | 5 / 2 | None at JLC. If it runs out, buy Pico 2 boards from a distributor and fit them by hand, or consign them |

Two more lines pass the rule but are worth a look before a later order:

| Line | Part | JLC now | LCSC now | Dec 23 | Dec 17 | Why | Alternative |
|---|---|---|---|---|---|---|---|
| L1 | C83451, Sunlord SWPA6045S330MT | 987 | not listed | 1621 | 1891 | Down 39 % in two days, and LCSC no longer lists it | C354635, CENKER CKCS6045-33uH/M: 29,409, same ratings (1.45 A, 1.65 A, 137 mΩ) and the same JLC footprint. Or C404504, TDK VLS6045EX-330M: 7,204, 1.5 A, 175 mΩ, same JLC footprint (TDK's land pattern not checked against our pads) |
| J2 | C77838, CONNFLY DS1037-25FNAKT74-0CC | 460 | 92 | 530 | 716 | Falling slowly | Not searched |

A1 is also the one part JLC places on **Standard PCBA only**, and its page says X-ray inspection is required. Seven
part numbers are wave or hand soldered (J1, J2, J3, J4, the 1 × 2 headers, PS1, PS2). The other 69 are plain SMT on
Economic or Standard.

## Every line: exact part numbers

Verified by script against both the JLC record and the LCSC record, then compared with the earlier reads:

- **All 77 part numbers exist at JLC and can be bought** (`isBuyComponent` = 1). LCSC marks all 76 it lists as
  `normal` life cycle. None is flagged discontinued or not recommended.
- **No maker part number has changed** behind any LCSC number since the Dec 17 and Dec 23 reads.
- **Values:** 0 mismatches. 71 lines were checked by script: resistance and tolerance, or capacitance, voltage rating
  and dielectric, and the package against the footprint, or the maker part number against the BOM text. The other
  13 lines (LEDs, fuse, connectors, headers, inductor, button) carry a label and not a part number, so each record
  was read by hand. All 13 are the intended part. The CSV says which lines were read by hand and what the record says.
- **Against the Dec 23 BOM review:** no disagreement. It found 0 wrong lines too, and its notes (dim green LEDs on
  3.3 V, U22's power, R20, R29 and R34) are about ratings and not about part identity. Its "re-order risk" for U50
  (3 in stock then) is now a stop for a new order.
- **32 basic and 45 extended** part numbers, as on Dec 23.
- **Stock:** 76 of 77 part numbers cover 5 boards. Median JLC stock is 94 % of the Dec 17 read. Besides the lines
  above, only C55151 (C2, C3) fell by more than 40 %, and it still has 23,625.

## U50: TI against UMW and the other candidates

Data sheets read: TI SCES213Y (August 2026, from ti.com), UMW "Jan. 2025" (13 pages, from umw-ic.com), Nexperia
74LVC1G02 Rev. 17 (2024, LCSC's copy), onsemi NC7SZ02/D (from onsemi.com). JLC stock at 07:52 UTC.

| | TI SN74LVC1G02DBVR / DBVT | UMW SN74LVC1G02DBVR | Nexperia 74LVC1G02GV,125 | onsemi NC7SZ02M5X |
|---|---|---|---|---|
| LCSC number | C16360 / **C2859595** | C7394016 | C131307 | C232809 |
| JLC stock | 0 / **583** | 40,983 | 28 | 1,180 |
| Pins 1 to 5 | A, B, GND, Y, VCC | IN B, IN A, GND, Y, VCC | B, A, GND, Y, VCC | A, B, GND, Y, VCC |
| Function | Y = NOT (A OR B) | same | same | same |
| Supply | 1.65 to 5.5 V | same | same | same |
| Input high, minimum at 3.3 V | 2.0 V | 0.7 × VCC = 2.31 V | 2.0 V | 0.7 × VCC = 2.31 V |
| Input low, maximum at 3.3 V | 0.8 V | 0.3 × VCC = 0.99 V | 0.8 V | 0.3 × VCC = 0.99 V |
| Input type | standard CMOS | standard CMOS | Schmitt-trigger action | standard CMOS |
| Inputs accept 5.5 V | yes | yes | yes | yes |
| Input leakage, maximum | ±5 µA to 125 °C | ±1 µA to 85 °C | ±1 µA to 125 °C | ±10 µA to 85 °C |
| Leakage with VCC at 0 V | ±10 µA | 10 µA | ±2 µA | 10 µA |
| Output at 3 V | 2.4 V at −16 mA, 0.4 V at 16 mA | same numbers | similar | similar |
| Delay at 3.3 V, 50 pF, maximum | 4.5 ns | 7.6 ns | 4.5 ns | 5.2 ns |
| Input edge rate limit at 3.3 V | 10 ns/V | 10 ns/V | 10 ns/V | 10 ns/V |
| Temperature | −40 to 125 °C | −40 to 85 °C | −40 to 125 °C | −40 to 85 °C |
| ESD | 2 kV HBM, 1 kV CDM | 2 kV HBM, CDM not given | over 2 kV HBM | 4 kV HBM, 2 kV CDM |
| Package | SOT-23-5 (DBV) | SOT23-5, inside TI's outline | SC-74A (SOT753), same lands | SC-74A, same lands |
| Top mark | C02J and others | C02J and "UMW yww" | V02 | 7Z02 |
| JLC's list price for one | $0.23 / $0.62 | $0.05 | $0.17 | $0.05 |

Pin 1 and rotation (verified from JLC's library footprints, read through EasyEDA's public API): C16360 uses
`SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR`. C7394016 and C2859595 both use `SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BR`. The pads sit
0.2 mm closer in, but pin 1 is in the same corner in both, and in the Nexperia and onsemi footprints. So the rev A
CPL row for U50 (rotation 180) places any of them correctly. Our KiCad pads span 0.48 to 1.80 mm from the center
line; the leads of both TI's and UMW's package land between 0.70 and 1.50 mm.

### Does each difference matter here?

U50 makes P1_OK from IN1 and IN2: the O₂ and valve optocouplers pull those lines to about 0.1 to 0.2 V when lit, and
10 kΩ pull-ups take them to 3.3 V otherwise. Its output feeds one CMOS input and an LED through 1 kΩ.

| Difference | Round 2 (rev A circuit) | Round 3 (100 kΩ in series, 1 MΩ to 3.3 V at each gate input) |
|---|---|---|
| Pin names A and B swapped | No effect: a NOR gate's inputs are interchangeable | No effect |
| CMOS thresholds (2.31 V and 0.99 V) | No effect: the inputs swing from about 0.2 V to the full rail | Helps: the pin sits at about 0.48 V when "low" (0.2 V plus 9 % of the rail through the divider) |
| Input leakage | No effect behind 10 kΩ | Matters. Worst-case leakage through 91 kΩ moves the pin by 0.09 V (UMW, Nexperia), 0.45 V (TI) or 0.91 V (onsemi). So "low" is at most 0.57 V with UMW or Nexperia, **0.94 V with TI against its 0.8 V limit**, and 1.39 V with onsemi against 0.99 V |
| 85 °C limit | Fine: the board's hottest part is 75 °C in 44 °C air (simulated), and U50 makes no heat | Same |
| Slower (7.6 ns) | No effect: this is a status path | Same |
| No CDM rating, 13-page data sheet, no curves | A weaker pedigree for a part in the gate-permit chain. `jlc_parts.py` asks for TI originals there | Same |
| No hysteresis (TI and UMW alike) | The opto edges are far slower than 10 ns/V with either part. spec.md already notes it. Only Nexperia claims Schmitt action | Same |

The TI line in the round 3 column is arithmetic from data sheet limits. Real leakage at room temperature is far below
5 µA, so a TI part will work on the bench; it just has no margin on paper. That is a round 3 circuit question for
the gate review, not a reason to pick a different part.

### Ranking for U50 (and for round 3's second NOR gate, U60)

1. **C2859595, TI SN74LVC1G02DBVT.** The same device and data sheet as the part on the BOM. 583 in stock; JLC lists no
   minimum and no attrition, so 5 boards take 5 (10 with U60). It costs $1 to $4 more per 5 boards.
2. **C131307, Nexperia 74LVC1G02GV,125.** A true equivalent with lower leakage and Schmitt-action inputs, which suits
   the slow opto edges. Only 28 in stock (7 needed).
3. **C232809, onsemi NC7SZ02M5X.** A major maker, 1,180 in stock. CMOS thresholds, 85 °C, and the highest leakage of
   the four, so not for round 3's high-value resistors.
4. **C7394016, UMW.** Works here and has the most stock. Use it only if the first three are gone.

Diodes' 74LVC1G02W5-7 (C460516) has 0, and its automotive version (C4470734) has 6.

## Round 3's added parts

All are in stock, counting the parts the board already uses:

| Round 3 adds | Part number | JLC stock | Per board with round 3 |
|---|---|---|---|
| U60, 74LVC1G02 | C2859595 (as U50) | 583 | 2 |
| U58, U59, 74LVC1G11, SOT-23-6 | C22046, TI SN74LVC1G11DBVR | 31,769 | 4 |
| U61, 74LVC1G175, SOT-23-6 | C128412, TI SN74LVC1G175DBVR | 43,586 | 2 |
| D12, B5819W | C8598 (as D3) | 1,425,465 | 2 |
| 1 kΩ, 100 kΩ, 1 MΩ 0805, 100 nF | C21190, C25803, C17514, C14663 | millions each, all basic | |

Second sources with stock, same package: Diodes 74LVC1G11W6-7 (C460526, 1,656), Nexperia 74LVC1G175GV,125 (C548290,
2,058), TI SN74LVC1G175DBVT (C2677755, 220).

## Checked a second way

- **Stock:** JLC's number against LCSC's for every part (both in the CSV), and a second JLC read of the twelve
  parts that matter at 07:52 UTC. No number moved between the reads.
- **A third read, by the reviewer and not by the script, at 07:57 UTC** (one request per part to JLC's parts
  library): C16360 0; C2859595 583 (Texas Instruments, SN74LVC1G02DBVT, minimum 1, attrition 0); C7394016 40,983;
  C131307 28; C232809 1,180; C41407547 34; C83451 987; C354635 29,409; C22046 31,769; C128412 43,586. All agree
  with the table. JLC's record for C16360 also shows a minimum purchase of 40 pieces, which no longer matters at 0.
- **A fourth read by the reviewer at 09:13 UTC**, the same way: C16360 still 0; C2859595 581 (two fewer in 76
  minutes); C7394016 40,973; the Pico 2 (C41407547) still 34; L1 (C83451) 970, 17 fewer in 76 minutes; C22046
  31,719; C128412 43,586; D12's part C8598 1,420,229. L1's line is the one to watch before a Sunday order: have
  C354635 ready as its replacement (table above).
- **Thresholds, read again from the two PDFs:** UMW's table gives VIH 0.7 × VCC and VIL 0.3 × VCC for 2.3 to 5.5 V,
  −40 to 85 °C, and ±1 µA input leakage; TI's gives VIH 2 V and VIL 0.8 V at 3 to 3.6 V, and −40 to 125 °C.
- **UMW's data sheet:** LCSC's copy against the one on UMW's own site. The text is the same except one SC70
  dimension, which isn't our package.
- **TI's data sheet:** ti.com's Rev. Y against LCSC's older Rev. X. Thresholds, leakage and pinout are the same.
- **Pin 1:** JLC's footprint for each candidate against our KiCad pads and the CPL row.

## Could not confirm

- Whether JLC holds parts from the first order for a reorder (needs the account).
- How a real UMW part behaves beyond its data sheet. Its tables follow the layout and numbers of onsemi's NC7SZ02
  sheet, which suggests they were adapted from it rather than measured (suspected, not verified).
- TDK's land pattern for the VLS6045EX against L1's pads.
- Nexperia's data sheet on nexperia.com: its file server returned a web page to the runner, so LCSC's copy was used.
- Stock is a snapshot. JLC allocates parts only when an order is paid.

## To make the change

In the BOM, the U50 line becomes `74LVC1G02,U50,SOT-23-5,C2859595`. In `kicad/jlc_parts.py`, `PICKS` names C16360
for `("74LVC1G02", "SOT-23-5")`. The CPL does not change. `kicad/jlc_bodies.json` has no record for C2859595 yet,
so the order checks need it fetched once.

## To rerun

    python3 scripts/fetch_live.py /tmp/stock --bom ../../../../kicad/out/jlc/scan-controller-bom.csv C7394016
    python3 scripts/bom_stock.py ../../../.. /tmp/stock bom_stock.csv
    python3 scripts/search_jlc.py /tmp/stock 74LVC1G02 NC7SZ02 74LVC1G11 74LVC1G175 "6045 33uH"
    python3 scripts/easyeda_fp.py /tmp/stock C16360 C7394016 C2859595 C232809 C131307

The raw vendor records and data sheet PDFs stay outside the repository. The parts API answers HTTP 403 to requests
that carry the cookies a part page sets, so `fetch_live.py` uses no shared session.

Sources: [TI SN74LVC1G02 data sheet, Rev. Y](https://www.ti.com/lit/ds/symlink/sn74lvc1g02.pdf);
[UMW SN74LVC1G02 data sheet](https://www.umw-ic.com/static/pdf/f2b18a51317f90038ab67debe75c8e14.pdf);
[LCSC page for C7394016](https://www.lcsc.com/product-detail/C7394016.html);
[onsemi NC7SZ02 data sheet](https://www.onsemi.com/pdf/datasheet/nc7sz02-d.pdf);
[Nexperia 74LVC1G02 data sheet, LCSC's copy](https://datasheet.lcsc.com/datasheet/pdf/0fcc239a862721717bf4186b7c70d1aa.pdf?productCode=C131307);
[JLC part page for C16360](https://jlcpcb.com/partdetail/TexasInstruments-SN74LVC1G02DBVR/C16360).
