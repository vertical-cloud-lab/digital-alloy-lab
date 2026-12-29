# The ledger: parts, quantities, vendors, prices and order status

> **Corrections, Dec 29.** An at-source recheck changed five entries of this slice. L05: "no head names SSN4161208" holds only under `fast-track/`; the Dec 12 chamber study (`desktop-lpbf/pareto/chamber/`) names it and fits its maker's STEP into the model. L07: PR 517's five lines are the build powder, its freight, a bar, cans and isopropyl alcohol, not gas-monitoring parts. L02: the Dec 26 cancellation request is Sterling's fact; three PR 294 files say the earlier board order was canceled and refunded Dec 21. L01, L03, L04, L06: commit ids of five files. L03: the HRP-150-15 is also named, in an option study. The text below is as first written; the corrected rows are in [`../contradictions.csv`](../contradictions.csv) and the table of corrections in [`../README.md`](../README.md).

Part of the Dec 26 consistency audit (issue 660), written cold. It covers `parts.csv`, `bom-full/`,
`budget-35k/`, `shop/order-now.md`, the Jan 4 list in `shop/out/` and `shop/jan4-changes/`, `cooling/parts-loop.csv`
and the ledgers the open PRs add, on PR 294 `499a3a4` and the thirteen PR heads named in
[`../merge/README.md`](../merge/README.md). Merge mechanics are in that file.

**No must-fix.** Nothing in the ledger can hurt someone or damage the laser or head by itself. **Eleven
should-fix** (two of them merge mechanics, M1 and M2 in the merge report) and nine later. Every row, with both places and both
values, is in [`contradictions.csv`](contradictions.csv); which file on which branch is the record for each
ledger topic is in [`dor.csv`](dor.csv).

## What to do before Monday Jan 4

1. **Chiller:** pick the model. The budget carries one chiller, the Jan 4 list another, and the open PRs a third (L01).
2. **Scan controller:** point the ledger at round 6. Regenerating the list today puts the rev A board back on it (L02).
3. **Box, 15 V supplies, laser cord:** write Sterling's Dec 26 facts into `bought.csv` and the list (L03, L04, L05).
4. **Interlock station and door switches:** the list orders parts the wiring PR replaced, one of them read at 27
   weeks (L08).
5. **Piston screw and rails:** the list orders 200 mm and 150 mm; the build-module PR needs 250 mm and 200 mm (L20).
6. **Regenerate the Jan 4 list** after 1 to 5, and decide which open PRs' lines go on it (L06, L07).

## Should-fix

### L01. Three chillers

- **Place:** `budget-35k/adds.csv` A06 and A21 and `decisions.csv` L10w (PR 294 `499a3a4`, rows from `c1cb8fcd`);
  `shop/jan4-changes/cooling.csv`, `shop/out/jan4.csv` (`a308c8c4`) and the header of `cooling/series.md`
  (`1cef963d`); `control/power-budget.csv` and `bom-full.csv` B0316 on PR 294; 35 to 40 files on each of PRs 500,
  505, 506, 510, 517 and 562, and PR 510's `control/ftctl/config.py`.
- **What the places say:**

  | Place | Chiller | Price | Freight |
  |---|---|---|---|
  | the budget (`adds.csv`, `decisions.csv`) | S&A CW-5300DH from Boss Laser | $747 | $100 |
  | the Jan 4 list and `cooling/series.md`'s header | Boss CW-6000 (SKU 400019), only as a 110 V DH or DI drawing 10.2 A or less | $1,395 | $250 |
  | the same, as its fallback | Boss CW-5200 110 V (SKU 400018), 1.43 kW | $747 | $100 |
  | `power-budget.csv`, `bom-full.csv`, every open branch | TEYU CW-6000DN, 16.3 A in some files and 17.4 A in others | $999 to $2,000 | |

- **What goes wrong:** the budget's $747 buys the 1.43 kW CW-5200, not the unit it names: `series.md`'s header
  says Boss sells no CW-5300. The Jan 4 list orders a chiller about $800 dearer than the budget carries. The
  branches still size circuit C for the DN, which PR 294 ruled out on Dec 18.
- **Which is current:** the Jan 4 list's line (Dec 19, the latest commits): the CW-6000 if Boss confirms a DH or
  DI, else the CW-5200.
- **How I know:** measured on the files. Second, calculated: `budget.py` rerun on PR 294's head with A06 at $1,395
  and A21 at $250 gives $35,040 against the $35,000 cap, a FAIL by $40, where the committed plan passes with $758
  to spare. Third, weaker: a web search listing (Boss's pages returned HTTP 429 to the runner, so no page was
  read) showed both Boss items sold out and another price and number for the CW-6000 on the category page. A web
  search of TEYU's product pages (search summaries, not page reads) shows the DN at 14.4 A on one table and 16.3 A
  on another, and 17.4 A on none.
- **Smallest fix:** choose; set A06, A21 and L10w to the choice; ask Boss whether SKU 400019 ships as a DH or DI
  and whether it is in stock; find the money under the cap or accept it: $40 by `budget.py`, about $500 once the Dec 19 change lines on the
  Jan 4 list are counted (`shop/out/jan4-totals.json`; corrected Dec 29).
- **Who and when:** Sterling, by Jan 4. The list's own latest order day is Jan 6.

### L02. The ledger still orders the rev A board

- **Place:** `budget-35k/adds.csv` A30 (part number "scan-controller rev A (control/scan-controller/kicad/out/)",
  5 assembled, about $550) and `bought.csv` A30 ("re-order pending", rev A), PR 294 `499a3a4`. PR 500 `7fdcf98`
  changes the same row to 2 assembled and 3 bare, about $400.
- **What goes wrong:** rerunning `shop/jan4_list.py` on PR 294's head adds the line "A30, JLCPCB, scan-controller
  rev A (control/scan-controller/kicad/out/), about $550", because `bought.csv` says the order is to be placed again.
  Someone ordering from the list would send rev A's files. The version to order is round 6 on PR 653 `43c39a4`,
  in `control/scan-controller/study-rev-a1/round6/order/`; it has no ledger row and no price.
- **How I know:** measured (the rerun, in a scratch copy). Second: the round 6 order folder read directly.
- **Dates:** `bought.csv` A30 says rev A was "cancelled and refunded Dec 21" and that a new order takes "about
  7-10 working days", against a need-by of Jan 12 (the board's bench gate; S1's scanner checks Jan 11-12).
  Calculated from that lead: ordered Jan 4, the board arrives about Jan 13 to 18, after that need-by. Sterling's
  Dec 26 fact (JLCPCB asked on Dec 26 to cancel the earlier order) is newer than the file; inferred, not
  verified: an order placed after Dec 22 that the ledger never recorded.
- **What does agree:** the mating plugs on the Jan 4 list fit round 6. Its JLC BOM has J1 Phoenix MSTBA
  2,5/2-G-5,08, J3 MC 1,5/4-G-3,81, J4 MC 1,5/5-G-3,81 and J2 a DB-25 socket; the list has the 2-pin 5.08 mm, 4-pin
  3.81 mm and 5-pin 3.81 mm plugs and DB-25 plugs.
- **Smallest fix:** A30 points at PR 653's `round6/order/`, with the quantity (5 assembled, or 2 and 3 bare) and
  the price JLCPCB quotes; `bought.csv` A30 says rev A was canceled.
- **Who and when:** Sterling picks the quantity; before the list is regenerated.

### L03. The 15 V supplies are "pending" in the ledger and conditional on the list

- **Place:** `bought.csv` L6 (status pending, $110), `bom-full.csv` B0075 (TRC Electronics, 2 at $48.18),
  `shop/out/jan4.csv` L6 (priority C1, "order only if the Dec 18 order did not go through", Master Electronics,
  2 at $37.60; its note names a third vendor for the Dec 18 order), PR 294 `499a3a4`.
- **What goes wrong:** they were not bought. A conditional line is easy to skip, and the scan head's 30-day
  return window needs them for its incoming test (the retry run's correction: eBay counts a late package's
  window from its estimated delivery date, Dec 24, not from delivery on Dec 28, so about Jan 23; C-16).
- **What does agree:** the model. Mean Well HDR-150-15, two in series, is named in 64 to 91 files on each of the
  fourteen heads. The only other 15 V supply named is the LRS-100-15 that `parts.csv` L6 says it was chosen over
  (Dec 10): `control/power-budget.csv` line 4, written by `control/make_tables.py` line 134, still labels the
  scan-head supplies "2 x Mean Well LRS-100-15 class" (later; for the electrical slice).
- **Smaller disagreements:** two vendors and prices; the head's control cable is 20 ft on the list and 10 ft in
  `shop/jan4-changes/power.csv`.
- **How I know:** measured on the files; counted by search on all fourteen heads. Sterling's facts of Dec 26 for the
  status.
- **Smallest fix:** `bought.csv` L6 becomes not bought; take B0075 out of `PENDING_BOM` in `shop/jan4_list.py`
  (line 121), which is what makes the line conditional; one vendor, with its two diodes and the cable.
- **Who and when:** Sterling, Jan 4.

### L04. Three different laser cords

- **Place:** `shop/out/jan4.csv` "L1 (new)" (PR 294): a molded L-com cord, L6-20P to IEC C13, 14 AWG, $31.79,
  need-by Dec 31, and a line that drops the loose plug. PR 500 `7fdcf98` `adds.csv` A494-7 and A494-8: a loose
  L6-20P plug on 3 m of 12/3 SJOOW, 12 AWG "so the laser's cord is protected by circuit A's 20 A breaker".
  PR 506 `2837a3a` `adds.csv` A49: a second loose L6-20P plug.
- **What goes wrong:** the molded cord works only if the laser has an IEC C14 inlet. `parts.csv` L1 says it has
  one, from the listing's photos; PR 500 says "a terminal block". Nobody has read the laser itself yet.
  (Corrected Dec 29: this first said no file states the inlet.) After PRs 500 and 506 merge, the plug is carried twice while the list drops it. The need-by has passed.
- **Which is current:** not decidable from the repo. It is decided by the laser's rear panel, due Dec 28.
- **How I know:** measured on the files (three independent places). Not verified: the inlet.
- **Smallest fix:** read the inlet on arrival; keep one cord line and delete the other two.
- **Who and when:** Sterling, Dec 29 for the decision, Jan 4 for the order. The wire gauge question goes to the
  power audit.

### L05. Every ledger still says Saginaw

- **Place:** `parts.csv` E1, `bom-full.csv` B0093, `bought.csv` E1 ("backordered"), `shop/out/jan4.csv` "E1
  (B0093)" (a conditional re-order), "E1 alt" (an unnamed stock box at $700) and "E1 (B0088)" (a second Saginaw
  latch, $28), PR 294 `499a3a4`. The part number SCE-16EL1208SSLP is in 115 files on PR 294 (24 under `cad/`,
  18 under `bom-full/`, 8 under `shop/`) and 106 to 116 on each of the other thirteen heads. None names SSN4161208.
- **What goes wrong:** the box is now a Wiegmann SSN4161208, ordered Dec 23. No file names it; the two files that
  name Wiegmann name another model, N412161208SSC, as an untried candidate. The list as written can order a second
  box (about $700) and a latch for the wrong box.
- **How I know:** counted by search on all fourteen heads. Second: distributor listings for the SSN4161208 (web search;
  the pages refused the runner): 304 stainless, single door closed with clamps, about 24 lb. From that weight,
  832 sq in. of 0.075 in. sheet is 18 lb and of 0.0625 in. is 15 lb, so 14 gauge is the likelier wall. That is my
  estimate, not the maker's figure.
- **Smallest fix:** E1 becomes the Wiegmann, bought; take B0093 out of `PENDING_BOM` in `shop/jan4_list.py` and
  delete the alternative and the latch from `shop/jan4-changes/power.csv` and the BOM lines; record the cancellation.
- **Who and when:** Sterling, before the list is regenerated. The geometry (door, clamps, studs, cutouts) is in
  the "for the parent" list.

### L06. The Jan 4 list is older than the ledger it is built from

- **Place:** `shop/out/jan4.csv`, `jan4-summary.md`, `jan4-doc.md`, `jan4-totals.json`, last written at
  `a308c8c4` (Dec 19 06:13 UTC). `bought.csv` and the plan are from `154942fd` (Dec 22 21:31 UTC).
- **What goes wrong:** rerunning the list's own script on PR 294's head changes it: 414 lines to 413, the total
  from about $25,500 to about $26,000, C3's two conditional lines gone (they were bought), the rev A board added.
  Neither version has the Dec 23 to 26 changes.
- **How I know:** measured (rerun in a scratch copy). Second: the two files' commit dates.
- **Smallest fix:** after L01 to L05, run `shop/order_list.py`, `bom-full/bom_full.py`, `bom-full/orders.py`,
  `budget-35k/budget.py`, `shop/jan4_list.py`, `shop/jan4_summary.py` and commit.
- **Who and when:** whoever keeps the ledger, by Jan 3.

### L07. Fifty lines the open PRs need are not on the list

- **Place:** `shop/out/jan4.csv` (PR 294) against each PR's `budget-35k/out/plan-rows.csv` and `adds.csv`.
- **What goes wrong:** the PRs add 55 lines to the buy-now plan, about $3,000; 50 have no line on the list:

  | PR | Lines added to now | Not on the list | About |
  |---|---|---|---|
  | 506 wiring and gas (cables, glands, terminal blocks, station parts, orifice, relief, box gauge) | 24 | 23 | $1,000 |
  | 517 gas monitoring and powder | 5 | 5 | $1,000 |
  | 562 build-module interface | 13 | 10 | $500 |
  | 500 breakers, heater lead, cord | 9 | 9 | $300 |
  | 556 controller bench kit | 3 | 3 | under $100 |
  | 505 third plug lockout | 1 | 0 | |

  Each PR also took lines out of the plan to stay under the cap by itself (506 about $1,100, 517 about $1,000,
  562 about $1,800, 500 about $300). Nobody has computed the cap with all of them in. Of the 47 lines the PRs
  took out of the now plan or made cheaper, 39 part numbers are still on the list (matched by part number only;
  quantities not compared; `out/plan-rows-delta.csv`). The ones that are replacements, not trims, are L04, L08,
  L09, L10 and L20; the largest of the rest are PR 562's workbench and the two-cylinder header (PRs 517 and 562). PR 506 also reprices
  the G9SE-201 safety relay, same model, from $275.29 to $202.56.
- **How I know:** measured ([`plan_rows_delta.py`](plan_rows_delta.py)). Second, from a different file: of the
  PRs' `adds.csv` rows marked now or soon, 40 of 48 are not on the list ([`jan4_coverage.py`](jan4_coverage.py);
  the script prints 41 of 49 because it also counts PR 500's changed board row, L02). Matching is by part number,
  so a line with no part number counts as missing.
- **Smallest fix:** merge 506, 500, 562 and 517 before the list is regenerated, or copy their now lines into
  `shop/jan4-changes/`.
- **Who and when:** Sterling decides which PRs go in; by Jan 3.

### L08. The list orders the interlock parts the wiring PR replaced

- **Place:** `shop/out/jan4.csv` S1 and S5 (PR 294): IDEC FB3W-413Z 4-hole box, IDEC HW1K-2PB11 key switch
  ($235.61, lead "2-4 working days"), 2 x Omron D4NS-2CF. PR 506 `2837a3a` `adds.csv` A55, A56, A57, A47 and
  `wiring/README.md`: IDEC FB3W-512Z 5-hole box with a START button, Schneider XB5AG21 key switch ("the
  HW1K-2PB11: none in stock, 27 weeks"), 3 x Omron D4NS-4CF, one on the lid and two on the beam tube.
- **What goes wrong:** ordered as listed, the station has no hole for START, the key switch may be 27 weeks out,
  there are two door switches for three positions, and their G1/2 entries do not take PR 506's M20 glands. These
  parts are the safety chain, which gates first emission.
- **Which is current:** PR 506's, for the wiring audit to confirm. Its wire list, glands and station are built on them.
- **How I know:** measured on the files (three places in PR 506 say three switches). Data sheet: Omron's D4NS
  ordering table gives D4NS-2CF as G1/2 and D4NS-4CF as M20, both 2NC/1NO slow-action. Not re-read: the key
  switch's stock.
- **Smallest fix:** put A55 to A57 and A47 on the list in place of the three listed parts.
- **Who and when:** Sterling with the wiring audit, Jan 4.

### L20. The piston's screw and rails are too short for the tall module

- **Place:** `budget-35k/adds.csv` A07 and A08 and the same rows of `shop/out/jan4.csv` (PR 294 `499a3a4`): a
  200 mm SFU1204 ball screw kit and two 150 mm MGN12 rails. PR 562 `85ab455` `adds.csv` A07 and A08: 250 mm and
  200 mm, "the 200 mm ... is too short for the tall build module's 120 mm stroke", the screw mounted flipped.
- **What goes wrong:** the list orders the short parts. By the list's own estimate the screw kit and rails are
  2 to 5 working days away (`shop/out/jan4.csv` rows A07, A08), so a second order costs about a week on the tall
  module. (Corrected Dec 29: this first gave 8 to 12 days, which is the motor cable's lead, row A14.)
- **Which is current:** PR 562's, if the tall module stays in the plan. Inferred, not checked: the longer
  parts also fit the shallow modules.
- **How I know:** measured on the files. Second, PR 562's design files agree with its ledger:
  `control/ftctl/modules.py` line 73 (250 mm screw, 200 mm rails, about 150 mm of travel) and
  `build-modules/cad/tall_module.py` lines 16, 257 and 259. PR 294 names no 250 mm screw anywhere. Third,
  calculated with catalog sizes from memory (an estimate): a 150 mm rail less a 45 mm MGN12H block leaves about
  105 mm of travel, under the 120 mm stroke.
- **Not verified:** PR 562's prices for the longer parts are its own estimates (the same listings in the longer
  size, not read).
- **Smallest fix:** read the listings' longer sizes, then order the 250 mm kit and the 200 mm rails (about $16
  more by PR 562's estimate).
- **Who and when:** Sterling, Jan 4.

### L11 and L12. Ids

Added-line ids used twice (18) and BOM row numbers that shift after the merge (362 of 381 references) are M2 and
M1 in [`../merge/README.md`](../merge/README.md). Both change what the ledger says without any conflict.

## Later

| Id | Topic | Two values | Current |
|---|---|---|---|
| L09 | Cabinet breakers | list: FAZ-C20-2-NA and 2 x FAZ-C6-1-NA-SP; PR 500: FAZ-C15-2-NA-L, 2 x FAZ-C6-1-NA-L-SP and a new F1 (FAZ-B20-1-NA-L-SP) | PR 500's, if the power audit agrees |
| L10 | Pi input board C3 | bought Dec 18: eletechsup 24DIA16; PR 506: a BYU-built 12-input opto board | the wiring audit decides; about $30 either way |
| L13 | Balance P4, and P7 | PR 517 and PR 508 add the same balance from different vendors; P7 has no `parts.csv` row | one line; add the row |
| L14 | Argon cylinder deferral | PR 517 and PR 562 word the same decision two ways | keep one |
| L15 | RTC4 fallback card | $400 (Dec 11) on PR 294; $340 (Dec 17) on PR 556 | PR 556's read |
| L16 | Plug lockouts S26 | 2 on PR 294; 3 on PR 505 | PR 505's |
| L17 | `bought.csv`'s own rows | X-USBDC's paid column is about twice the "about $50" in its own note; three arrival dates of Dec 23-24 | Sterling's Dec 28 |
| L18 | Laser eyewear | none: Thorlabs LG1, 3 pairs, $217.47 each everywhere; need-by Jan 11 in one file, Jan 21 on the list | consistent |
| L19 | 80/20 frame hardware | PR 498 adds two part numbers to E4 and shortens B3's screws to M6 x 55 | PR 498's |

## For the parent (outside the ledger)

- **Process box geometry.** `parts.csv` E1's notes tie the design to Saginaw's door (15.50 x 11.63 in.), its
  formed collar, its latch position against the window bore, two square latch cutouts, and its 3/8-16 panel studs.
  The Wiegmann SSN4161208 closes with clamps. Every `cad/`, `fab/` and shop-program dimension taken from Saginaw's
  STEP needs checking against the Wiegmann.
- **Chiller current on circuit C.** `control/power-budget.csv` (PR 294 and PR 500) carries the CW-6000DN at
  17.4 A on a 20 A circuit; `cooling/series.md` says 16.3 A for the same unit and 15.2 A for a DH with the booster.
- **Relief valve setpoint.** `adds.csv` A39 and `decisions.csv` say 45 psi (3.1 bar); `cooling/series.md`'s header
  says 35 psi (2.4 bar) on "loop R".
- **Relay designator.** PR 510 renames the cooling string's force-guided relay from K5 (2 NO + 1 NC) to K6
  (3 NO + 1 NC) for the same Omron G7SA-3A1B.
- **XY2-100 cable ends.** The list buys two DB-25 plugs for "both ends". Round 6's J2 is a socket, so its end
  is right; the head's connector gender is unverified (inferred concern, not checked).
- **Control tests.** Seven fail on PR 294's head in a fresh environment (merge report, M5).
- **Two schedules.** `bought.csv`'s need-by column says the laser is on the bench Jan 8 and at full power about
  Jan 13. The Jan 4 list's need-by dates (`shop/out/late-dates.json`, middle case) put the S1 checks about Jan 21
  and first emission about Jan 22.

## What I could not check

- Vendor pages: Boss Laser, Hubbell and Zoro refused the runner (HTTP 429 and 403). Prices and stock for the
  chiller and the Wiegmann box come from search listings only.
- The merged plan against the cap: `budget.py` needs a hand merge first.
- The 80/20 cut list, fastener counts and the made parts' quotes, beyond the rows that differ between branches.
  (The retry run later read the cut list: the BOM lines carry all 30 lengths of 30-3030 and the four posts;
  `parts.csv` E4's text is stale, C-45.)
- Whether any `parts.csv` price has moved since it was read; nothing was re-read.
- Cold rule: `shop/rubber-duck-dec18.md`, `shop/duck/`, `assumptions-audit/`, `ablation/` and
  `study-rev-a1/review/system/` were not opened. `cooling/series.md`'s header and the Jan 4 change files quote
  the Dec 19 review's conclusions; those lines were read as part of the design files.

## Files

| File | What |
|---|---|
| [`contradictions.csv`](contradictions.csv) | 20 rows: both places, both values, which is current and why, rating, how known, second check, fix, who, when |
| [`dor.csv`](dor.csv) | which file on which branch and commit is the record for each ledger topic |
| [`threeway.py`](threeway.py) | row-and-field three-way comparison of the keyed ledgers on every branch; `out/threeway-branch-vs-branch.csv` is kept, and the field-level table (`threeway-fields.csv`, 360 kB) is rewritten by the script |
| [`plan_rows_delta.py`](plan_rows_delta.py), [`jan4_coverage.py`](jan4_coverage.py) | what each PR adds to the plan, and whether the Jan 4 list has it |
| [`write_tables.py`](write_tables.py) | writes the two tables above |
