# Re-check of the Jan 4 list against audits 3 and 4 (Dec 30)

Read from the sources, not from this PR's notes:

- A3 is audit 3, `origin/claude/audit-ft1-dec26-optics-melt:desktop-lpbf/fast-track/audit-dec26/optics-melt/README.md`.
- A4 is audit 4, `origin/claude/audit-ft1-dec26-powder-gas-heat:desktop-lpbf/fast-track/audit-dec26/powder-gas-heat/README.md`.
  Its by-date list (A4:83-158) was read row by row.
- The list is `shop/out/jan4-final.csv` as on this branch Dec 30 (513 lines).

The proposed rows are in `ops-audits-3-4.csv`: 25 rows, 13 of them new lines. They were dry-run through
`jan4_final.py` on a copy in `/tmp`, appended after ops 202, and all applied. The result is 526 lines:

- BUY +$49 (one spare HEPA element);
- ONLY IF +$1,355;
- PICK +$386;
- HOLD +$387;
- L021's $595 moves to DROP.

Severity: **$** costs money, **D** delays first print, **c** cosmetic.

## Audit 3 (optics and melt)

| Audit | ID | What the audit asks | Report | List line(s) | Verdict | Fix |
|---|---|---|---|---|---|---|
| 3 | F5 lens | A plate in the window's seat with an Ø8 or Ø9 × −12 mm lens. #21-307 (Ø9, 0.98 × limit, nothing on its rim) or LC4291 (Ø8, 0.94 ×). A −9 mm lens if the lid is lower | A3:58, 476-512 (table 484-491) | L267 (#21-027 Ø6 × −12), L019 (#21-029 Ø9 × −13.5), both HOLD | **MISSING** (D) | New `F5-LENS-9`: #21-307, HOLD on decision 16, B4 and L1, with #21-306 (Ø9 × −9) if the seat reads 8 mm or more lower. Decision 16 names this lens's focal length, but no line buys it |
| 3 | F5 lens | L267 too narrow in the seat; L019 good only to about 340 W there | A3:487-489, 497 | L267, L019 waits_on | **PARTLY** (c) | waits_on rewritten. L267's says only "wrong focal length". L019's calls it a like-for-like for a 7.5 mm beam |
| 3 | F5 lid | Each mm the seat comes down costs about 4 % | A3:493-497 | B4 expects 225.7 mm (measuring-sheet.md:41) against the CAD's 226.5 | open (D) | At 225.7 mm, #21-307 is about 1.01 × the limit, by this re-check's arithmetic on A3's 4 %/mm. The Ø8 LC4291 would be about 0.97 ×. Its UV fused silica Ø8 × −12 is on Thorlabs' catalog p. 711; the "-1064" coated variant was not confirmed. Read B4 before ordering. Steps above 300 W need Sterling (decision 16) |
| 3 | F5 elbows | Elbows on the dump's 1/4 in. BSPP ports | A3:513-514 | L266 is straight, 10 mm × 1/4 NPT, line side | **MISSING** (D) | New `F5-ELBOWS`, PICK, 2 × about $8 |
| 3 | F5 stand | Draw the Kentek stand and lens holder; leave MK-31 unmade | A3:58, 520-526, 1218-1220 | MK-31 "off" in `shop/cut-order.md` | OK for MK-31; drawings open (D) | Not an order: CAD and fab owners |
| 3 | F5 burn paper | Burn-paper check before each ladder | A3:517-518 | L265 BUY | OK | none |
| 3 | F6, decision 17 | V-coated slides give back 6 % | A3:59, 542; decisions.md:25 | L228 uncoated P140040 ×2, HOLD | **MISSING** (D) | New `D17-VSLIDE`: Ø101.6 × 1.0 mm, V-coat 1064-1070 nm, ×2, ONLY IF, about $250 each by quote. No exact part is named in the repo. Fallback is L228, with power divided by 0.92-0.93 |
| 3 | F7 | Hold MK-02e until the lid is read. MK-02c/d any height. MK-02a/b can go | A3:60, 650-662 | L118 HOLD, L117 BUY, L069 HOLD (tilt) | OK | none |
| 3 | F8 | Uncoated window #17-561 not for full power (ghost 380-596 kW/cm²) | A3:61, 688-689 | L021 ONLY IF, no condition, holds up S2b | **WRONG** ($595 if bought) | `L021` to DROP |
| 3 | §3 window | #29-605 good enough (about 0.6 % a face at 1070 nm) | A3:1140-1146 | L020 ONLY IF; L227 #29-606 ONLY IF | OK | See W-29608 |
| 3 (8) | window | Audit 8 retry: #29-608 YAG-BBAR (< 0.25 % at 1064 nm, $920, 5 in stock Dec 29) once its coat is confirmed at 1070 nm | a8 README:567-600, 1598-1606 | none | **MISSING** (D) | New `W-29608`, ONLY IF ahead of L020, order_by Jan 4. Its coat is in band at 1070 nm (< 1.0 % average 500-1100 nm); neither coat has a CW figure. Edmund page from a search snapshot Dec 30 (PdfExport returned 403): Corning 7980, CA 90 mm, $920 |
| 3 | F10 | Decide tilt before Jan 4; MK-09, MK-10c follow | A3:63, 780-856 | MK-09a/c-g HOLD, L052 HOLD | OK | none (decision) |
| 3 | F13 | Mirror air: filter, regulator, flowmeter, fitting | A3:66, 912-957 | O-AIR PICK $150 | OK | none |
| 3 | F3 | Focus ladder −8 to +8 mm, or a 10° tilted plate | A3:56, 275-288 | none | open (D), no order | S2 has no stages or piston (`cad/README.md`, FT-0 "without the stages"). `commission.py` focus_ladder moves `m.piston`. A 10° wedge from shop stock does it |
| 3 | F12 | Burn a grid over the T3 field before a T3 build | A3:65, 900-910 | L070 MK-18b 80 × 80 ×2 | later | none for Jan 4 |
| 3 | §6.3 | Bead-blasted plate for the 50 W first shot on no list | A3:1305 | A8-tool-new (blast cabinet) ONLY IF | **PARTLY** | Note only: if the cabinet is not bought, the first-shot plate needs another route |

## Audit 4 (powder, gas and heat), by-date list row by row

| Audit | ID | What the audit asks | Report | List line(s) | Verdict | Fix |
|---|---|---|---|---|---|---|
| 4 | arrivals | Analyzer, stage, CN708 label, Wiegmann | A4:87-97 | measuring sheet O1-O4, B4 | OK | none |
| 4 | G-9 | PR 506's eight gas rows | A4:101-104, 681-727 | A8-A50, A51 (PICK), A52, A53, A54, A66, A64; L302 qty 2; L288 DROP | OK | A53, A54, A66 are BUY with seller "(not chosen)" (c). The O'Keefe orifice is quote-only: ask now (D) |
| 4 | G-1 | Exhaust duct once Facilities answers | A4:105, 196-290 | G-DUCT HOLD | OK | none |
| 4 | G-2 | Air source, needle valve, two 1/2 in. ball valves, housing temperature; start near 1 L/min | A4:105-106, 316-331 | G-VENT PICK $150 | **PARTLY** (D for aluminum) | `G-VENT` item: needle valve, 0.5-10 L/min indicator, thermocouple; $180 |
| 4 | O-2 pump | Sample pump | A4:106-108, 459-470 | A8-G8 ONLY IF $791 | **WRONG** condition (D) | waits_on to measuring sheet O1/O2: 1-2 mbar, 0.5 L/min. It was 5-10 mbar, 0.2 L/min |
| 4 | O-2 parts | 0.1-1 L/min rotameter, in-line filter, own port | A4:106-108, 463-466 | none | **MISSING** (D) | New `O2-SAMPLE` PICK about $120, order Jan 4. Also serves O4 inside the return window |
| 4 | O-2 span | Span gas, regulator, port, about $530, 2 wk lead; decide before Jan 4 | A4:107-108, 466-470 | none | **MISSING** ($530) | New `O2-SPAN` ONLY IF, on the range code and Sterling's call |
| 4 | G-3 | Pressure switch; hold second cylinder and header | A4:108-109, 116 | G-PSW PICK; L243 qty 1; L322, L329-333 HOLD | OK | none |
| 4 | P-1 | Park switch | A4:109, 766-798 | P1-PARK PICK | OK | none |
| 4 | H-1 | Second plate probe for each bed | A4:109, 915-918 | Ø40: L290, L303 ×2. T3: none | **PARTLY** | `L303` item text (still "(well block)") (c). New `H1-T3-PROBES` ×2 HOLD with MK-25 |
| 4 | H-2 | MON6, C7, box-air probe on Jan 4; stage TC | A4:110, 989-994 | MON6-TC PICK order_by Jan 21; H2-STAGE-TC PICK | **WRONG** date (D) | `MON6-TC` order_by Jan 4 (decision 5 says Jan 4); waits_on names the box-air probe as a fourth KMTSS-062U-6 |
| 4 | D-1 | Narrow pan and scoop, tray, gland cap, hose, oil, spare element, more glove bags | A4:110-111, 1005-1016, 1057-1060 | L371 ×3, L369, L360, L300 ×1 | **PARTLY** (D for aluminum) | `L300` qty 2. New `D1-KIT` PICK about $150. New `D1-T3-KIT` HOLD |
| 4 | G-10 | Sealed crossing for nine leads | A4:111-112, 729-764 | G10-CROSSING PICK | OK | none |
| 4 | P-5 | Ø40 hopper walls to 60 mm | A4:113, 867-890 | L348, L349 HOLD (regenerate at 60) | OK | waits_on adds PR 511's rim-check output committed (c) |
| 4 | M-1 | Screw, rails, tall module held | A4:113-114, 116, 1064-1094 | L374, L375, tall-module lines HOLD | OK | L374/L375 item text says 200/150 mm (audit 2's rows) (c) |
| 4 | G-4 | T3 exhaust: low-crack check valve or 3/4 in. housing; decide before Jan 4 | A4:114, 540-578 | L328 CB75, L301 5169K72 BUY; no row anywhere | **MISSING** ($ if the T3 path is the 3/4 in. housing) | New `G4-T3-EXHAUST` HOLD. Keep L328 and L301 for the Ø40, which sits near 8.5 mbar under an 18.5 mbar relief |
| 4 | L-16 | Chain: 6 ft cut, not a drum | A4:114-115, 1198-1205 | L306 PICK local qty 6 at $3 | OK | `L306` item says the quantity is feet (c) |
| 4 | P-2 | Hold MK-28, MK-30 | A4:116, 800-824 | L346, L351-354, L393 HOLD | OK | none |
| 4 | asks | Facilities, EHS, powder storage, fit tests | A4:118-124 | G-DUCT, A8-P2-powder HOLD | OK | Not orders |
| 4 | cap | G-9 and H-2 first | A4:125-130 | as above | OK | none |
| 4 | E-1 | Port plate S drawn by Jan 4-6 | A4:134, 1096-1113 | L091 HOLD, L240 HOLD | open (D) | Not an order: still no drawing |
| 4 | H-1 holes | Second Ø2 hole in MK-25 and in MK-04 by hand | A4:135 | cut-order.md: MK-25 "later" | open | Shop note |
| 4 | P-4 | Cord-clamp slots | A4:136, 849-865 | L348, L349 waits_on | OK | none |
| 4 | P-3 | Shelf under the T3 lasing park, two tapped holes in the block | A4:139, 826-847 | none; not on cut-order.md | **MISSING** (T3 only) | New `P3-SHELF` STOCK $0 (shop work) |
| 4 | G-8, G-10 | No hole from the Saginaw programs | A4:140-141 | measuring sheet B rows | OK | none |
| 4 | G-5 | Pipe the vent's stub into the exhaust ahead of the HEPA; both valves in the SOP | A4:147, 580-594 | L307 vent valve only | **MISSING** (D for aluminum) | New `G5-VENT-LINE` PICK about $40. The SOP half belongs to PR 505 |
| 4 | L-13 | Strip brush across MK-12's slot | A4:1171-1177 | none | **MISSING** (cheap) | New `L13-BRUSH` PICK about $30 |
| 4 | L-4 | Three vibration motors | A4:1150-1152 | L402 PICK ×3 | OK | none |
| 4 | L-14 | Powder on a list | A4:1178-1190 | A8-P2-powder HOLD (EHS) | OK | none |
| 4 | orders | X-LSM150B/100B names on the list | A4:1270-1272 | L347, L391, L392 | OK (c) | Same body as the bought 150A (audit 2) |

## The earlier attempt's rows that touch audits 3 and 4

From `claude/first-attempt-wip-52810484836:desktop-lpbf/fast-track/ops-proposed.csv`:

- **C07-EXHAUST** (row 10): partly right. G-4 and C-07 do have no row (grep of ops.csv). But G-4 is a T3 problem, so it
  should be HOLD on the T3, not PICK by Jan 12. The Ø40 is fine at 27 L/min (A4:565). Taken as `G4-T3-EXHAUST`.
- **O7-ELBOWS** (row 11): right. Taken as `F5-ELBOWS`.
- **F5-LENS-9** (row 12): right. #21-307 is decision 16's focal length and is on no line. Taken, with the −9 mm
  alternate and the B4 and L1 waits added.
- **L019** (row 13): right.
- **L021** (row 14): right on the facts. Here it goes further and DROPs the line.
- **F3-HEAD-SHIMS** (row 18): partly. The gap is real (S2 has no piston to move), but a 10° wedge from shop stock
  closes it, so nothing needs buying.
- **F12-T3-PLATE** (row 23): not for Jan 4. The T3 is later; A3 rates F12 "later".
- **L374, L375** (rows 8, 9): audit 2's M-07, outside this scope. A4 M-1 only asks to hold them, and they are held.

## Still open (not orders)

- **The S2 focus method (F3).**
- **Kentek stand and lens holder drawings (F5).** Needed before Jan 6.
- **Port plate S drawing (E-1).**
- **The O'Keefe orifice.** Quote only: ask now.
- **The G-5 SOP step.** Belongs to PR 505.
- **Decision 16's wording.** It says "only −12 mm", but A3's table has −9 mm meeting the limit in the seat too. The
  Ø6's rim rules out #21-026, not the focal length. The decision's 200 mm/s against A3's "about 300 mm/s"
  (A3:470) is cosmetic.
- **The T3's heat parts.** They follow MK-25. Its cartridges and probes are on no list.
