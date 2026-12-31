# Dec 30 re-check: audits 7 (controls) and 8 (buying schedule) against the Jan 4 list

Checked from the source files, not from `fixes/`. Sources:

- audit 7: `audit-dec26/controls/README.md` on `claude/audit-ft1-dec26-controls` (`682de153`);
- audit 8: `audit-dec26/buying-schedule/README.md` on `claude/audit-ft1-dec26-buying-schedule` (`a37b70fb`);
- open PRs: 506 (`2837a3a2`), 510 (`bda5bdc4`), 562 (`85ab4559`), 517 (`43957418`), and round 6 at `a7b9f3b`.

`A7` below is audit 7's README, `A8` audit 8's. The list is `shop/out/jan4-final.csv`. The proposed rows are in
[`ops-audits-7-8.csv`](ops-audits-7-8.csv).

## How audit 8's files were applied

- The five files in `shop/jan4-final/in/` are byte-identical to audit 8's `out/` originals (`cmp`, all five).
- `shop/jan4_final.py`, run on a copy of `shop/`, gives a `jan4-final.csv` byte-identical to the committed one.
- All 154 rows of `in/audit8-changes.csv` land on a line. A script compared each row with its line. Every
  difference comes from a later op or read with a stated reason, except the item texts and the window below.
- Nine change rows changed a line's part, pack or use but kept the old item text, because audit 8's own row carried
  it: L184, L185, L189, L193, L254, L274, L374, L375, L398. Ops 153, 155 and 156 had already fixed L317, L252 and L249.

## Verdicts

| Audit | ID | What the audit asks | Report | List line(s) | Verdict | The fix |
|---|---|---|---|---|---|---|
| 7 | C-01, C-37 (= 8 B18) | The exhaust's OX-6 (G6), once it is shown to read near zero, or run without it | A7:56, :117, :139; A8:641-686 | A8-G6 (ONLY IF, vendor "(the room monitor's seller)") | PARTLY | Name JMAC Supply (L308's seller, $553.50) and put decision 5's argon test in its waits text |
| 7 | C-01 | The monitoring thermocouples (B0491 probe, two B0492 patches, B0444, B0445, B0448) and a part for "stage" | A7:57, :117 | MON6-TC (PICK, $290 lump, need Jan 28 F0c); H2-STAGE-TC (PICK, $30, no part) | WRONG | Named parts, BUY, need Jan 27 (F0b): ftctl stops at its first reading, so they are needed the first time it runs with the MCC 134. Three XE-3450-001 patches (the third is the stage's), three XE-1100-001 plugs, three XE-1102-001 sockets, SS-100-61BT, one KMTSS-062U-6. H2-STAGE-TC to DROP |
| 7 | C-25 | Buy insulated-junction thermocouples | A7:159 | as above | OK with the fix | The patches and the ungrounded KMTSS probe are insulated |
| 7 | C-02 | Pico 2 H x 3 plus one, a USB lead, two cores to J4 | A7:58, :118 | A8-A30-bench (SC1632 x 4), R6-USB, R6-BEAT-PAIR | OK | none |
| 7 | C-02 | Mains-powered 7-port USB hub | A7:59 | A8-C2-new (Tripp Lite U223-007, $40.46) | OK | none |
| 7 | C-05 | A momentary button at the station, and an optocoupler or small relay on J9 inside the controller's box | A7:60, :146; system review W2, P5 (`7-changes.md:147, :217` at `a7b9f3b`) | R6-RESET (bench button on J9) only | PARTLY | New C05-STATION-RESET, ONLY IF on decision 11: an illuminated 22 mm button (lamp on the switched side), a one-hole box, and an optocoupler with series and bleed resistors and a diode. With the station, R6-STATUS-CABLE needs 6 cores |
| 7 | C-15, C-16 | PR 506's Pi input board (W28) | A7:61, :131 | A8-A63-PR-506 (BUY, "LTV-847 + passives", $35) | PARTLY | No cart can take that part number. Make it PICK with the full bill (PR 506 `wiring/README.md` §2.2). Use a lower input resistor on GPIO 2 and 3 (F11, `parts-ports/FINDINGS.md:247`) |
| 7 | C-16(b) | The rest of PR 506's "now" rows | A7:61, :132 | every W row has a line | PARTLY | Two quantities are short: see audit 8, A41 and A44 |
| 7 | C-18 (F13) | Three 250 ohm 0.1 % resistors, four with a spare | A7:62, :154; `FINDINGS.md:251` | C18-SHUNTS (PICK x 4, "$3", loose spec) | PARTLY | A precise spec: 250 ohm ±0.1 %, ≤25 ppm/°C, metal film, axial, ≥0.25 W. The loops are ch0-ch2 (`pinode.py` MA_CHANNELS; PR 506 wire list 701-703) |
| 7 | C-16(a) | An M20 EMC gland, or a shielded 6-core cable ≤9 mm | A7:63, :132 | R6-STATUS-CABLE (PICK) | PARTLY | Standing decision: the thinner cable. It still needs a named part (another helper). 6 cores if the station reset is chosen |
| 7 | C-19 | An LC filter on each 15 V rail, or a low-ripple pair | A7:64, :133 | C15-CAPS (BUY) | OK | Decision 13 takes audit 6's capacitors |
| 7 | C-23 | Two AM26C31 and two AM26C32 in DIP | A7:65, :134 | C14-RS422, C14-RS422R | OK | none |
| 7 | C-18 (F14, F15, L8) | The Teensy's lead; R490-01 to -03; the Pi's USB-C pigtail; 74AHCT125, board, 22k and 3.3k x 2 | A7:66, :154; `FINDINGS.md:253-261`; `piston/piston-firmware-vs-driver.md:172-177` | C18-HOST-BITS (PICK, $45 lump) | PARTLY | Split it. C18-BUFFER: BUY Mouser 595-SN74AHCT125N, $1.23 (PR 510 R490-01). C18-PISTON-BOARD: PICK (R490-02, R490-03, headers, terminals). C18-PI-PIGTAIL: PICK, 5 A, 16 AWG. C18-RTC-BATT: ONLY IF. R6-USB 3 to 4 (the Teensy 4.1 is micro-B). Drop C18-HOST-BITS |
| 7 | C-15 | PR 510's 8-input Modbus module R490-06, or `--no-di` | A7:67, :131 | C15-MODBUS (ONLY IF, "(vendor to choose)", $60) | WRONG | PR 510's `control/bom-rows-490.csv` names it: Waveshare Modbus RTU IO 8CH, $23.99 (read 2026-12-17T09:30Z). Stays ONLY IF |
| 7 | C-16(d) | An input for the dump's flow switch | A7:132 | L210 (PICK, MCC 128 input) | OK | none |
| 7 | C-38 | Stages' 48 V on the E-stop | A7:123; decision 15 | no line | open | Decision 15 is pending. If the contactor is chosen, the electrical re-check adds a line |
| 8 | B1 | E-stop: XW1E-BV404M-R or BV402M-R in place of BV403M-R | A8:167-205 | L254 | PARTLY | Part right, item text still says BV403M-R, 3 NC. Fix the text (cosmetic) |
| 8 | B1 | Key switch XB5AG21 + 2 ZBE101; station box | A8:167-205 | L252 (op 155), L246 (HOLD on decision 11) | OK | none |
| 8 | B2 | Backordered AutomationDirect lines to in-stock equals | A8:207-241 | L249 (op 156); L184, L185, L189, L193 | PARTLY | Parts right; four items still describe the old part. Fix the texts (cosmetic) |
| 8 | B3 | PR 506 A41: 30 ft more of A3092012-1 | `in/audit8-open-pr-lines.csv:3`; A8:243-271 | L025 (20 ft) | WRONG | "On the list: yes" is wrong: L025's 20 ft is the ±15 V run's alone. PR 506's runs total 11,004 mm (36.1 ft) by `field-cables.csv`, 9,580 mm if scan_status moves to R6-STATUS-CABLE. Qty 40 (+$76.80). Costs money if short: a second order |
| 8 | B3 | PR 506 A44: one more pack of M16 glands | `open-pr-lines.csv:6` | L195 (2 packs) | WRONG | PR 506's `holes-cabinet-body.csv` has 18 M16 holes (5 drawn, 13 new). Its own 3 packs give 15, so buy 4 (+$12.50) |
| 8 | B3 | PR 506 A58, A62, A65; PR 500 A494-5, -6, -7 | `open-pr-lines.csv:20, 24, 27, 49-51` | L248, L197, L302, L126, L155, L005 / A8-A49-PR-506 | OK | none |
| 8 | B3 | PR 562 A07, A08: 250 mm screw, 200 mm rails | `open-pr-lines.csv:57-58`; `in/audit8-changes.csv:106-107` | L374, L375 (HOLD) | PARTLY | Prices right, items still say 200 mm and 150 mm. Amazon's page opens on a 200 mm screw-only variation, so ordering from the item buys the wrong screw. Fix the texts (costs money) |
| 8 | B3 | PR 562 A43: the drive's plates and the port plates, $109.27 | `open-pr-lines.csv:62` | "yes" by 18 generic stock lines | MISSING | PR 562's `decisions.csv:46` has the drive as A07-A16 plus A43, so A43 comes on top of L372 (A15). New PR562-A43a/b/c, HOLD on decision 3 (p-2285 30 in., p-2345 9 in., p-2453 2 in.) |
| 8 | B3 | PR 562 A45, A46, A47, A49 (the tall module's stock and two probes) | `open-pr-lines.csv:64-66, 68` | "yes" by generic lines; L303 | MISSING | L042, L039 and L044 hold other pieces, and op 062 gives L303's two probes to the well block and the limit. New M-TALL-SQ, -RD, -TUBE, -PROBES, HOLD with the tall module's waits text |
| 8 | B3 | PR 562 A48; A44 | `open-pr-lines.csv:67, 63` | M-TALL-HEATERS (op 061), L281 to 8; A44 is "later" | OK | none |
| 8 | B3 | PR 517 A32: six cans, 4084T66 | `audit8-changes.csv:114` | L398 | PARTLY | $17.42 x 3 is a pack of 2 (PR 517 `budget-35k/adds.csv` A32). The item still says "carton of 34". Fix the text (costs money if misread) |
| 8 | B3 | PR 506 B0522: plug lockouts | `audit8-changes.csv:74` | L274 (op 059) | PARTLY | Item still names the laser's plug. Fix the text (cosmetic) |
| 8 | B4 | Powder, held until EHS answers | A8:273-290 | A8-P2-powder (HOLD) | OK | none |
| 8 | B5, B6, B12 | Lines the repo says not to order; Saginaw lines; wrong packs and prices | A8:292-336, :824-849 | per change rows | OK | Applied row by row, apart from the item texts above |
| 8 | B8 | Round 6 on a card by Dec 30; HDR pair; Picos; plugs | A8:368-449 | A8-A30-round-6 (BUY $580, note "on a card this week, not on Jan 4") | PARTLY | It is BUY in the Jan 4 list too, so if both happen it is a $580 double order. The item text now says to strike it once bought (decision 7) |
| 8 | B10 | Name a seller for every line | A8:490-524 | 8 BUY lines with no seller. Three are PR 506 gas fittings, "(not chosen)": A8-A53, A8-A54, A8-A66-PR-506 | PARTLY | For the price helper: name the brass fittings (about $49) |
| 8 | B11 | L045 can't be bought as written; name a seller | A8:526-538 | L045 (PICK, $150, no seller; zero-float chain) | PARTLY | For the price helper: a 24 x 24 in. plate from a named seller, or have the panel cut by the flat-piece vendor |
| 8 | B14 | One cylinder; ask the hygienist | A8:540-563 | L243 (BUY 1) | OK | none |
| 8 | B16 | With no date for #29-606, buy #29-608 (5 in stock, $920, coat specified at 1064 nm), not the last #29-605 | A8:565-602, :1984; `out/retry-dec29.md` §6 | L227, L020, L021 all ONLY IF; #29-608 on no line | MISSING | New W-29608, ONLY IF, after the optics check of the coat at 1070 nm under CW power. L227's waits text names the choice. Audit 3 (optics-melt README:73, :1140-1146) calls #29-605 good enough on typical data. One window must be picked by Jan 4 (delays first print: a Feb 8 window costs 11 working days) |
| 8 | B19 | Probes from Digi-Key; Gems at its real price | A8:688-721 | L224 (Digi-Key, 3 in stock), L223 ($204.54) | OK | none |
| 8 | B21 | Blast cabinet and gauges, only if the shop lacks them | A8:772-822 | A8-tool-new, A8-K1/K5/K6/K8/K11 (ONLY IF) | OK | none |
| 8 | B7, B9, B13, B15, B17, B20 | Asks, the cap, people, a script | A8:338-366, :451-488, :604-639, :723-770, :824-849 | none | n/a | Not list lines |
| 8 | retry | Keep each vendor under the card's $3,500 | A8:1971-1989 | totals | OK | With these rows, Digi-Key comes to $3,205 and AutomationDirect to $2,870, both still under $3,500 |

The proposed rows were applied as ops 900-937 on a copy of `shop/`, after the current 202 ops. They ran with no
error and gave 530 lines. BUY goes from 349 lines ($19,274) to 354 ($19,670), ONLY IF rises by $950 and HOLD by $363.

## The earlier attempt's rows that touch audits 7 and 8

From `claude/first-attempt-wip-52810484836:desktop-lpbf/fast-track/ops-proposed.csv`:

- **L025 to 40 ft (row 2): right.** Same count and reason as here.
- **L195 to 3 packs (row 3): partly right.** It is right to raise it, but the attempt counted only the 13 new
  holes. The body has 18 M16 holes, so 4 packs.
- **L374 item to 250 mm (row 9): right.**
- **L375 (row 8): right on 200 mm.** Class H from a rail maker is audit 2's call (decision 3 agrees). Its placeholder
  part number would clear the Amazon link and reads. Left to the audit 2 re-check; this file fixes only the length.
- **L021 waits text, "not a fallback for full power" (row 14): right** (audit 3 F8). It bears on B16. It is not
  repeated here.
- **L160 waits text (row 21): right, and already in the list.**
- **A8-A43-PR-562 (row 24): right to add, wrong in detail.** It has no price ($109.27). The "A8-" id makes it look
  like audit 8's own row. It puts three Speedy Metals products on one line, where the cart takes priced-per-inch
  lines. Its waits text calls L372 "the older drive's stock", but PR 562 keeps A15 (L372) together with A43
  (`decisions.csv:46`). Replaced here by PR562-A43a/b/c.
- **M12-GLAND (row 19): its note says L195 covers "the cabinet's 13 holes".** There are 18, which is why L195 goes
  to 4.

## Still open

- Decision 11 (where PERMIT RESET goes) sets C05-STATION-RESET, L246 and the status cable's core count.
- Decision 5: G6 waits for the argon test on L308 the day it lands.
- Stock to read on Jan 4: XE-3450-001 at Digi-Key (maker's lead 14 weeks; with none, pick a stocked insulated type K
  patch), and SS-100-61BT's date (Swagelok's page files it under made-to-order).
- KMTSS-062U-6 showed 5 in stock on Dec 29. L290, L303 and MON6-PROBE take 4; M-TALL-PROBES would make 6.
- The window: one of L227, W-29608 and L020 by Jan 4.
