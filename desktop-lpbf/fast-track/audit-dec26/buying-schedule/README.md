# FT-1 audit of Dec 26, part 8 of 8: buying, budget and schedule

Issue 667. Audited: the Jan 4 list (`shop/out/jan4.csv`) and the cap plan (`budget-35k/`) at PR 294's head,
`499a3a4`, with the open FT-1 PRs at the commits the issue names, and Sterling's note of Dec 26 for what the repo
does not have yet. Written Dec 28, 2026. This is a report: nothing in the design, the list or any other PR was
changed.

**Status of this file: the cold pass.** Sections 1 to 7 were written before any earlier review was opened.
Section 8 (the comparison with the earlier reviews) is added after this version is pushed.

**In one line: ready after named changes.** The list can go to the office on Jan 4 once the changes in
section 9 are made. As it stands it would order three interlock parts that will not arrive before summer, leave
out the powder, and land over the cap.

## 1. What was checked, and how

| question | how it was checked | where the evidence is |
|---|---|---|
| Is each line in stock and correctly priced? | Digi-Key and Mouser lines through the makers' APIs with a reader written for this audit (`checks/dk_mouser_read.py`); every other vendor's line by reading the vendor's own product page on Dec 28 (two helper agents, one row a list line), with spot re-reads by me | `out/dk-*.jsonl`, `out/mouser-*.jsonl`, `out/vendor-reads-a.csv`, `out/vendor-reads-b.csv`, joined in `out/line-check.csv` |
| Is each line still needed, and the right part? | the line's own text and note against the page it points to; against Sterling's Dec 26 note; against the picks and cuts on the open PRs | `checks/verdicts.csv`, `out/line-check.csv`, `out/open-pr-lines.csv` |
| Is anything missing? | a search of the list for every buy on the open PRs (`checks/open_pr_lines.py`), for the powder, and for what the scan controller's bench list needs | `out/open-pr-lines.csv`, section 4 |
| Does it fit under $35,000? | the list added up again from the CSV, plus what it leaves out, with nothing taken from `budget-35k`'s scripts (`checks/budget_check.py`) | `out/budget.md`, section 5 |
| What sets first tracks and first tensile bars? | an activity network written for this audit (`checks/schedule_model.py`); it imports none of the repo's schedule scripts and takes only the design's inputs (which step needs which part, hours a step, each row's lead) | `out/schedule.md`, `out/schedule.json`, section 6 |

Line numbers below are lines of `shop/out/jan4.csv` at `499a3a4` (the header is line 1).

What could not be checked:

- **Prices that need a login or a quote:** Swagelok (7 lines), the local argon supplier, Boss Laser's freight, and
  anything the list itself calls an estimate with no vendor (39 lines, $1,108). They are marked "not read" or "no
  price shown" in `out/line-check.csv`.
- **Whether the list was approved in ME Orders by Dec 23**, as its summary asks, and what has been bought since the
  ledger of Dec 22 beyond what Sterling's note says. The repo has no record after Dec 23.
- **What the five Dec 28 deliveries look like.** The laser's rear panel, the head's connectors and the Wiegmann
  box's studs decide about a dozen lines (section 3.3); none could be seen.
- **Tariffs.** Digi-Key's API flags 10 of its 13 lines as tariffed but gives no amount.

## 2. Findings

No finding here is rated must-fix: nothing in the buying or the schedule can by itself hurt someone or damage
the laser or the head. Eleven are should-fix (each costs a week or about $500 if left), and the rest are later.
Each should-fix was confirmed a second, independent way; the second way is named in its row.

| id | rating | finding | fix by |
|---|---|---|---|
| B1 | should-fix | Three interlock-station parts on the list have no stock anywhere read, with a 27-week factory lead | before the list is approved (Jan 3) |
| B2 | should-fix | Nine AutomationDirect lines are backordered into late January, the two safety contactors among them | Jan 3 |
| B3 | should-fix | The list leaves out the buys and cuts of four open PRs, 39 lines in all | Jan 3 |
| B4 | should-fix | The build powder is on no list | Jan 3 |
| B5 | should-fix | Seventeen lines would be ordered as written although their own notes, or a decision elsewhere in the repo, say not to | Jan 3 |
| B6 | should-fix | The Wiegmann box replaced the Saginaw; six lines and one cut piece still assume the Saginaw | when the box lands (about Dec 30) |
| B7 | should-fix | Facilities' 208 V receptacle has no date, and the laser's 30-day guarantee ends about Jan 27 | ask this week |
| B8 | should-fix | Round 6 and the head's two 15 V supplies are not ordered; as planned the head is first driven one working day before its return window closes | on a card by Dec 30 |
| B9 | should-fix | The plan is over the cap: about $600 as listed, $1,500 with the powder, $2,300 to $3,100 with shipping, tax and tariffs | Jan 3 |
| B10 | should-fix | 39 lines have no vendor, and three of them sit on the S1 path with negative slack on the list's own dates | Jan 3 |
| B11 | should-fix | One stock line on the zero-float chain cannot be ordered as written (the gas panel's plate) | Jan 3 |
| B12 | later | Wrong parts and changed prices on smaller lines (section 3.2) | with the order |
| B13 | later | The office would place about 67 vendor orders on one day | with the order |
| B14 | later | The tensile bars' second cylinder needs the industrial hygienist's answer by about Jan 25 | Jan 11 |
| B15 | later | `scripts/vendor_api.py digikey` fails: the stored Digi-Key id and secret each carry one stray leading character | any time |

### B1. Three interlock-station parts cannot be had in January (should-fix)

- **Place:** `shop/out/jan4.csv` lines 246 (IDEC FB3W-413Z station box), 252 (IDEC HW1K-2PB11 key switch), 254
  (IDEC XW1E-BV403M-R E-stop), PR 294 at `499a3a4`.
- **What goes wrong:** the list gives the key switch and the E-stop "lead 2-4 working days" from IDEC and nine
  working days of slack. Both are out of stock at both distributors read; Digi-Key gives a 27-week factory lead for
  each, and Mouser 149 days for the E-stop. The box's line still names Digi-Key and FB3W-413Z as the thing to buy, although its own
  note says Digi-Key has a 27-week lead. S2a ("interlocks wired and proven") cannot close without the station, and
  nothing after S2a can run: no full power, no first tracks. The laser's guarantee ends about Jan 27 (B7), so a
  late station also means the laser is never proven at power inside it.
- **How I know:** data, read Dec 28 22:22-22:35 UTC through both makers' APIs (`out/dk-list-rows.jsonl`,
  `out/dk-cross.jsonl`, `out/mouser-cross.jsonl`): HW1K-2PB11 0 and 0; XW1E-BV403M-R 0 and 0; FB3W-413Z 0 and 0.
  In my schedule model, ordering the station as listed moves first tracks by 124 working days; the realistic cost,
  if the backorder is noticed a few days after Jan 4 and a substitute is approved and ordered, is one to two weeks.
- **Second way:** two independent distributors agree, and PR 506 (`2837a3a`, Dec 18) found the same for the key
  switch on its own ("none in stock, 27 weeks") and chose substitutes. Those substitutes never reached the list
  (B3).
- **Smallest fix:** change three lines before the list is approved. Key switch: PR 506's pick, Schneider XB5AG21
  with two ZBE101 contact blocks (in stock Dec 28: 26 at Digi-Key, 27 at Mouser, about $90 and $12 each). E-stop:
  the same IDEC family in stock, XW1E-BV404M-R (4 NC; 603 at Digi-Key, $60.27) or XW1E-BV402M-R (2 NC; 423,
  $50.65). Station box: one that shows stock on the day it is ordered. PR 506 wants the 5-hole FB3W-512Z "at RS";
  it is also at zero at Digi-Key and Mouser, and I could not read RS's US stock, so confirm it or pick another
  22 mm 5-hole box.
- **Who:** Sterling picks; the interlock audit should confirm the contact count each substitute needs (see
  section 7). **By:** before the list is approved, Jan 3 at the latest.

### B2. Nine AutomationDirect lines are backordered, the two safety contactors among them (should-fix)

- **Place:** lines 317 (two WEG CWBS12-33-30C03 safety contactors, K1 and K2: earliest Jan 29), 260 (PATLITE
  signal tower: Jan 19), 185 (14/3 SJOOW cord: Jan 29), 193 and 194 (M20 and M25 cable glands: Jan 20), 189 and
  192 (wire: Jan 26), 123 (DN-LA100 tags: Jan 15), 124 (DN-G10-10: delayed).
- **What goes wrong:** the list gives each "lead 1-2" or "2-4 working days". K1 and K2 are needed for the bed heat
  at F0b, about Jan 22 in my model; waiting for Jan 29 moves first tracks by 5 working days. If the cabinet waits
  for its cord, wire and glands, 9.
- **How I know:** read on AutomationDirect's pages Dec 28 (helper, `out/vendor-reads-a.csv`); simulated in
  `checks/schedule_model.py` (the two "backorder" what-ifs).
- **Second way:** I re-read the contactor's page myself in a separate fetch: "Backordered", "180 more, earliest
  1/29/2027", $120.00.
- **Smallest fix:** for each of the nine, name an in-stock equal before the order goes in. The glands and wire
  have many; PR 500 already replaces the 14/3 cord with 12/3 (H11131203-1) and PR 506 defers the tags. K1 and K2
  need a deliberate pick: a safety contactor with mirror contacts and a 24 VDC coil that is in stock (the bed-heat
  audit should confirm the rating).
- **Who:** whoever maintains the list, with Sterling's OK on K1 and K2. **By:** Jan 3.

### B3. The list leaves out the buys and cuts of four open PRs (should-fix)

- **Place:** `shop/out/jan4.csv` against `budget-35k/adds.csv` and `decisions.csv` on PR 506 (`2837a3a`), PR 500
  (`7fdcf98`), PR 562 (`85ab455`) and PR 517 (`4395741`). All four were last changed Dec 17-18; the list was built
  Dec 19 from PR 294's own plan and three reviewers' change files.
- **What goes wrong:** of the 54 buys those PRs add or change, 39 have no line on the list
  (`out/open-pr-lines.csv`). Among them, parts FT-1 cannot be wired or run without: the 18-core station cable
  (the list's 12-core is six cores short, PR 506), 17 double-level terminal blocks, the START button, the flow-cap
  orifice, the 40 psig line relief, the box's pressure gauge and its tap, the purge branch, the F1 heater-bus
  breaker and its 10 AWG lead (PR 500, in no BOM row), the chiller's hookup fittings, and the tall module's seals,
  plugs, hopper and guard (PR 562). In the other direction the list buys what a PR has replaced or cut: the
  200 mm ball screw that PR 562 found too short (line 374), 150 mm rails (375), the piston brackets (344, 389),
  the breakers FAZ-C20-2-NA and FAZ-C6-1-NA-SP (lines 183, 184) where PR 500 names FAZ-C15-2-NA-L and
  FAZ-C6-1-NA-L-SP, and the IDEC parts of B1. Each PR passes the cap alone against its own base; nobody has added the four together, and two of them
  count the same $680 cut.
- **The add ids collide.** PR 506 and PR 562 both use A40 to A53, for different parts; PR 517 reuses A32 and A33;
  and PR 294 has since given A30 to A41 to other things again. A merge by id would silently lose lines.
- **How I know:** measured on the files (`checks/open_pr_lines.py`: by part number over the whole list, and by
  id).
- **Second way:** a plain text search of `jan4.csv` for 25 of the PRs' part numbers and names: 20 are absent
  (among them L602018, FAZ-B20, XB5AG21, FB3W-512Z, D4NS-4CF, 3044636, Magnehelic, O'Keefe, 3190K809, 4084T66).
- **Smallest fix:** one pass that renumbers the PRs' adds, merges their adds and decisions into PR 294's plan, and
  rebuilds the list. Until then, treat the list as incomplete for the cabinet, the station, the gas panel and the
  tall module.
- **Who:** Sterling decides which PRs' picks stand; a `@claude` run can do the merge. **By:** Jan 3, since most of
  these are 1-4 day items that can also ride a second request in the week of Jan 4 without moving first tracks.

### B4. The build powder is on no list (should-fix)

- **Place:** `shop/out/jan4.csv` (no line); `budget-35k/` on PR 294 (no row); PR 517 `supply/README.md` section 1
  names it: 10 kg of AlSi10Mg, 20-63 µm, $830 plus about $100 of hazmat freight, in stock on Dec 17.
- **What goes wrong:** FT-0's first tracks need powder. If nobody adds it and it is missed at the readiness check,
  first tracks move 6 working days in my model. PR 517 also says to ask EHS first where a hazmat parcel may be
  delivered; that question has no owner or date either.
- **How I know:** measured (a search of the list and of PR 294's plan for the powder, its maker, its seller and
  "AlSi": nothing). The 1 kg bottle the cap plan mentions is the atomizer's.
- **Second way:** PR 517's own gap table says the same in its row 1.0091: "the build powder isn't on any order
  list".
- **Smallest fix:** add the line, and ask EHS the delivery question the same day. **Who:** Sterling. **By:**
  Jan 3; the EHS question this week.

### B5. Seventeen lines would be ordered as written although the repo says not to (should-fix)

- **Place and what goes wrong:** the office works from vendor, part number and quantity. These lines carry a
  priority of 1 to 4 and count in the total, but a note or a decision says otherwise:

  | line | as written | what the repo says |
  |---|---|---|
  | 119 | MK-01 deck plate at OSH Cut, $160 | "CHANGE before ordering": two PRs' holes are not in the DXF; and see B6 |
  | 240 | MK-07 gland plate at Xometry, $203 | "don't order MK-07 as drawn"; the money is for port plate S |
  | 91 | port plate S, no price | "owner and drawing needed by Dec 28"; there is no drawing |
  | 22 | laser cord, L6-20P to C13 | "HOLD until Facilities answers" (B7) |
  | 156, 157 | CW-6000 chiller and freight, $1,645 | only on Boss's written word that it is the 110 V version, and Sterling's OK to go further over the cap; Boss's page on Dec 28 names no version |
  | 246 | FB3W-413Z at Digi-Key | "buy the in-stock box instead" (B1) |
  | 243 | two argon cylinders | `budget-35k/t3.md`: buy one until the industrial hygienist allows a second |
  | 322, 329-333 | two-cylinder header set, $480 | the same hold |
  | 102 | workbench, $769, freight | PR 562: use the bench already in CB 154 if it passes its checks |
  | 173 | isopropyl alcohol, carton of 12, $139 | PR 517: one pint, $9 |
  | 398 | paint cans, carton of 34, $156 | PR 517: six cans, $52 |

- **How I know:** measured on the list's own notes and on the PRs' decision files.
- **Second way:** the list's summary (`jan4-summary.md`) names the same holds for MK-07, MK-01 and the chiller in
  prose; the CSV, which is what gets ordered from, does not act on them.
- **Smallest fix:** give held lines a priority the office skips (the list already has C for conditional), and
  rebuild the total. **Who:** whoever maintains the list. **By:** Jan 3.

### B6. The Wiegmann box replaced the Saginaw (should-fix)

- **Place:** lines 17 and 18 (Saginaw reorder and fallback: both now moot), 255 (a second Saginaw quarter-turn
  latch, $28), 58 (3/8-16 nuts "on the box's front panel studs"), 160 (sealing washers "under the box's mounting
  screws"), 282 (two toggle clamps "near each of the door's front corners"), 119 (MK-01, which sits "on the panel
  studs").
- **What goes wrong:** the Wiegmann SSN4161208 closes with clamps, not quarter-turn latches, so line 255 buys a
  part for a box that is not coming. The stud, washer and clamp lines were sized from the Saginaw's drawing. MK-01
  is a $160 cut piece with a 2-4 day lead on the S2 path; cut to the wrong stud pattern, it costs the piece and
  about a week.
- **How I know:** maker's spec sheet for SSN4161208 (single door, clamps, 304 stainless, 24 lb), read Dec 28.
- **Second way (the wall thickness Sterling could not confirm):** calculated. A 16 x 12 x 8 in. box and door in
  14 gauge 304 (0.078 in.) weigh about 20.6 lb of sheet before hinge, clamps and studs; in 16 gauge, about 16.5 lb.
  The listed 24 lb fits 14 gauge and not 16. Two distributors' listings also say 14 gauge. Measure it on arrival.
- **Smallest fix:** drop lines 17, 18 and 255. Hold lines 58, 160, 282 and 119 until the box is measured (studs,
  mounting holes, door edge), about Dec 30. **Who:** whoever unpacks the box; then the list's maintainer. **By:**
  before MK-01 is released to OSH Cut.

### B7. Facilities' 208 V receptacle has no date (should-fix)

- **Place:** line 22 and its note; `budget-35k/bought.csv` row L1 ("30-day guarantee from delivery"). No file at
  `499a3a4` records an answer from Facilities, a work-order date or an owner.
- **What goes wrong:** the laser needs a 208 V receptacle that the room does not have. In my model it has 5
  working days of float against an assumed Jan 11; a receptacle on Jan 25 moves first tracks 4 working days, one
  on Feb 8 moves them 14. The laser was due Dec 28, so its guarantee ends about Jan 27: in the base case full
  power is first reached Jan 21, four working days inside it; in the high case Jan 29, two days after it. The
  cord (line 22) also waits on which receptacle is fitted.
- **How I know:** calculated in `checks/schedule_model.py` (float table, "Facilities" what-ifs, window table).
- **Second way:** by hand from the list's own dates: S2 full power needs S1 done and the box and interlocks
  proven; the list's middle case has S2 on Jan 25 with the receptacle assumed, two days before Jan 27.
- **Smallest fix:** ask Facilities this week for a date and the receptacle type, and write both into the plan. If
  the date is after about Jan 18, ask the seller to extend the guarantee, or plan a short power check as soon as
  water, eyewear and the Laser Safety Officer's approval allow. **Who:** Sterling. **By:** Dec 30.

### B8. Round 6 and the head's 15 V supplies (should-fix)

- **Place:** `budget-35k/bought.csv` rows A30 ("re-order pending") and L6 ("pending"); list line 11 (the two
  HDR-150-15, still "only if the Dec 18 order did not go through"); round 6 on PR 653 (`43c39a4`), "nothing is
  ordered". Sterling's note: neither is bought.
- **What goes wrong:** the list's dates assume the board lands Jan 4-7 and passes its bench gate Jan 12. Ordered
  Jan 4, round 6 is in hand about Jan 15 and through its bench list about Jan 20, so the scan head is first driven
  on Jan 20. The head's return window closes Jan 21-25 (line 11's note). That is one working day of margin in the
  base case and minus five in the high case. The board's order date has one working day of float before it moves
  first tracks: ordered a week late, first tracks move 4 working days. If round 6 fails its bench gate and needs
  another spin, the factory's new-year shutdown (Chinese New Year is Feb 6, 2027) sits in the way: I assumed 25
  more working days, which moves first tracks to early March. The supplies have a 17-19 week factory lead and
  stock in the tens at two distributors.
- **How I know:** calculated in `checks/schedule_model.py` (window table; "round 6" what-ifs). Stock read Dec 28:
  HDR-150-15 19 at Digi-Key, 38 at Mouser, 165 at Master Electronics, all $37.60.
- **Second way:** by hand: Jan 4 plus 9 working days (the ledger's "7-10 working days after the new order", plus
  the two confirmations the order form asks for) is Jan 15; two days of bench work across the Jan 18 holiday ends
  Jan 20.
- **Smallest fix:** order round 6 and the two supplies on a card this week. With the supplies, the cables and the
  frame also on a card, the head's first driven test moves to about Jan 15, and a failed board is known a week
  sooner. The bench list also needs a second Pico and the J1, J3 and J4 plugs (lines 23, 261, 262: in stock at
  Digi-Key, $1.81, $4.19 and $5.24); put them on the same card order. **Who:** Sterling. **By:** Dec 30.

### B9. Over the cap (should-fix)

Section 5 has the arithmetic. As the list has it the plan is about $600 over; with the powder about $1,500 over;
with shipping, tax and tariffs, which no row carries, $2,300 to $3,100 over. Cuts the repo has already decided
or offered, none applied to the list, come to about $2,700. Taking all of them lands within about $400 of the cap
either way, so the chiller choice and the bench decide it.

- **How I know:** calculated (`checks/budget_check.py`, from the CSV and the ledger).
- **Second way:** the list's own summary says the plan is $402 over before shipping and duties. Mine differs by
  the Wiegmann box's higher price (about $155) and rounding.
- **Smallest fix:** take the CW-5200, hold the second cylinder and header, check the CB 154 bench, take PR 517's
  two swaps, and carry a line for shipping and tariffs. **Who:** Sterling. **By:** Jan 3.

### B10. Lines with no vendor (should-fix for three, later for the rest)

39 lines to buy ($1,108) say "(vendor to choose)", and 24 carry an estimated price. The office cannot place a
line with no vendor. Three are on the S1 path, where the list's own dates already show negative slack: line 23
(the board's J1 plug, "number not confirmed"), line 24 (two Schottky diodes for the 15 V pair) and line 27 (two
DB-25 male connectors). All three are in stock at Digi-Key: the plug's number is right (Phoenix 1757019, $1.81,
56,696 in stock).

- **How I know:** measured on the list; stock by API. **Second way:** Mouser lists the same Phoenix plugs.
- **Smallest fix:** name Digi-Key on those three and on the J3 and J4 plugs, and name a vendor on the rest or move
  them to a second request. **Who:** the list's maintainer. **By:** Jan 3.

### B11. The gas panel's plate cannot be ordered as written (should-fix)

Line 45 is "6061-T651 plate, 1/4 in. x 20 x 20 in." at Speedy Metals for $75 with no part number. Speedy's web
store sells that plate in set widths; it has no 20 x 20 in. piece, and its 12 in. width cannot give the
380 x 460 mm panel (helper's read of the page, Dec 28). The line is in the shop-stock group, which has zero float
in my model: every day the stock is late, first tracks are a day late.

- **Second way:** not yet done; my own fetch of the page landed on the wrong product. Listed as open in section 3.
- **Smallest fix:** name a seller and a size that exist. **Who:** the list's maintainer. **By:** Jan 3.

### B12 to B15 (later)

- **B12. Smaller lines:** section 3.2 lists the wrong parts (six Fastenal lines, two Bolt Depot, three others)
  and the prices that moved. The largest single price change is the loop's flowmeter, McMaster 4350K47, $149
  against the list's $90.
- **B13. Sixty-seven vendors on one day.** The list assumes the office places every order on Jan 4. At 12 vendor
  orders a day, in the list's own order, first tracks do not move but first coupons move 2 working days. Send the
  first 12 vendors of the list's order (stock, frame, cabinet, 15 V supplies) as their own request.
- **B14. The second cylinder.** A three-bar T3 build takes about 1.6 cylinders (`t3.md`). If the industrial
  hygienist's answer comes after about Jan 25, the header arrives after the bars could have started (4 working
  days later for an answer on Feb 1). The fallback, a cylinder change mid-build, is untested. Ask now.
- **B15. Digi-Key credentials.** `scripts/vendor_api.py digikey` returns "Invalid clientId". The stored id and
  secret each begin with one character that is not a letter or digit; with it removed the token request works.
  Mouser's key is fine. Every Digi-Key price in this audit came through `checks/dk_mouser_read.py`, which strips
  it. Fix the two stored values, or strip in the script.

## 3. The list, line by line

`out/line-check.csv` has one row for each of the 414 lines: what was read (price, stock, lead, whether the page
is the part the line describes), a second source where there is one, an automatic check, and a verdict (keep,
keep at a new price, change, hold, recheck, drop, decide). `out/line-check.md` is its summary. This section is
filled in from that file in the next version, when both helpers have finished; at the time of this version 315
of the 384 lines to buy had been read.

### 3.1 Digi-Key and Mouser lines (read through the APIs)

| line | part | list | read Dec 28 | stock | note |
|---|---|---|---|---|---|
| 162 | Weidmüller 8937920000 | $35.79 | $35.79 | 267 | tariff flag |
| 163 | Phoenix 2966171 | $16.61 | $16.61 | 11,300 | tariff flag |
| 164 | Phoenix 2966841 | $5.63 | $5.63 | 922 | tariff flag |
| 177 | Mean Well SDR-240-24 (Mouser) | $94.20 | $97.10 | 2,644 | |
| 246 | IDEC FB3W-413Z | $54.61 | $49.10 | **0** | 27 weeks; Mouser 0 (B1) |
| 247 | Omron G9SE-201 | $275.29 | $275.29 | 186 | tariff flag; Mouser 151 at $261.27 |
| 248 | Omron D4DS-K1 | $13.93 | $13.93 | 96 | tariff flag; Mouser 0 |
| 249 | Omron D4NS-2CF | $96.91 | $96.91 | 353 | Mouser 61 at $78.73 |
| 250 | Sensata 67L075 | $8.11 | $8.11 | 2,343 | |
| 319 | Crydom D1D20 | $93.36 | $93.36 | 1,252 | Mouser 0 |
| 384 | Teensy 4.1 | $31.50 | $31.50 | 4,963 | the list's number, DEV-16771, is SparkFun's; Digi-Key's is 1568-16771-ND |
| 385 | ams AS5311 adapter board | $46.66 (estimate, with a strip) | $19.40 | **0** | "Not For New Designs"; not needed for first tracks |
| 386 | ebm-papst LZ30-4 | $11.58 | $12.08 | 2,442 | |
| 387 | ebm-papst 4414 F | $42.12 | $46.44 | 155 | |

Ten of the thirteen Digi-Key lines carry Digi-Key's tariff flag. The one catalog order of Dec 18 with a tariff
line paid about 29 % on a Mean Well supply.

### 3.2 Other vendors

Filled in from `out/line-check.csv` in the next version.

### 3.3 Lines that wait on something being unpacked

The laser's rear panel (lines 22, 263 and the USB-serial cable), the head's water fittings (line 126's
push-to-connects, "measure on arrival"), the collimator's beam size (line 19) and the Wiegmann box (B6). The
laser, head and box were due Dec 28-30; one hour with calipers and a camera settles all of them before Jan 4.

## 4. What is missing from the list

| missing | why it is needed | about | source |
|---|---|---|---|
| build powder, 10 kg AlSi10Mg, and its hazmat freight | first tracks | $930 | PR 517 |
| round 6 scan controller boards | S1's scanner checks | $580 | PR 653; the ledger's row A30 |
| two HDR-150-15 as a firm line | the head's power | $75 | line 11 is conditional |
| a second Pico 2 | the board's bench list | $6 | PR 649's checklist; 17,785 in stock at Digi-Key |
| 18-core station cable, terminal blocks, START button, key switch and box that are in stock, third door switch | the interlock station | about $570 (about $80 more than the lines they replace) | PR 506 |
| flow-cap orifice, 40 psig relief, box pressure gauge and tap, purge branch | the gas panel | about $195 | PR 506 |
| F1 heater-bus breaker and its 10 AWG lead | the bed heat | $44 | PR 500 |
| chiller hookup fittings | the cooling loop | $65 | PR 500 |
| tall Ø40 module's seals, plugs, hopper, guard | FT-1's module | about $265 | PR 562 |
| a line for shipping, tax and tariffs | the cap | $800 to $1,600 | section 5 |
| a date from Facilities, an answer from the industrial hygienist, EHS's word on the powder parcel | the path | none | sections 6, B7, B14, B4 |

Sterling's "not bought" items: the eyewear is on the list (line 212, three Thorlabs LG1, 140 in stock on Dec 28);
the two 15 V supplies are on it only as a conditional line (B8); the chiller is on it twice with the choice open
(B5, B9); the 80/20 frame is on it (lines 74-88), and 80/20's processing time is the frame's whole lead; the laser
cord is on it and on hold (B7).

## 5. The total against the $35,000 cap

From `out/budget.md` (`checks/budget_check.py`):

| | amount | running total |
|---|---|---|
| paid or due on delivery through Dec 22 (rounded) | $8,500 | $8,500 |
| the Wiegmann box, ordered Dec 23 (public listings, estimate) | $850 | $9,350 |
| the Jan 4 list's 384 lines to buy | $25,571 | $34,921 |
| two HDR-150-15 supplies | $75 | $34,997 |
| round 6 boards (estimate) | $580 | $35,577 |
| **the plan as the list has it** | | **$35,577: over by about $600** |
| build powder and hazmat freight | $930 | $36,507: over by about $1,500 |
| shipping, tax and tariffs on what is left (3 % to 6 %, estimate) | $800 to $1,600 | over by $2,300 to $3,100 |

The list adds up: its 384 lines come to $25,571.41 against the file's own $25,571.46. No vendor's lines pass the
P-card's $3,500 limit (the largest is AutomationDirect at $2,920), so no purchase order is needed.

Shipping, tax and tariffs are in no row. The three catalog orders of Dec 18 that can be compared came to 7 %,
10 % and 31 % over their plan rows. Many of the list's vendors ship free above a threshold, so I used 3 % to 6 %.

Cuts already decided or offered somewhere in the repo, none applied to the list:

| cut | saves |
|---|---|
| CW-5200 chiller in place of the CW-6000 | $798 |
| second argon cylinder and the two-cylinder header, held for the industrial hygienist | $680 |
| the bench already in CB 154, if it passes its checks | $769 |
| isopropyl alcohol by the pint | $130 |
| six paint cans, not 34 | $104 |
| piston brackets MK-15a, b and d to later | $179 |
| second Saginaw latch | $28 |
| **all of them** | **$2,688** |

With every cut the plan comes to about $33,800 before shipping, tax and tariffs, and $34,600 to $35,400 with
them: within about $400 of the cap either way. Prices that moved on re-reading and the open PRs' net adds are
added in the next version.

## 6. The critical path

From `out/schedule.md`. The base case places everything on Mon Jan 4, uses the middle of each lead, 16
person-hours a day on assembly, and the approval dates the repo assumes.

| | base | low | high | the repo's own middle case |
|---|---|---|---|---|
| first tracks | Mon Jan 25 | Wed Jan 20 | Mon Feb 1 | Thu Jan 28 |
| first coupons | Wed Feb 3 | Wed Jan 27 | Mon Feb 15 | Mon Feb 8 |
| first tensile bars | Wed Feb 10 | Fri Jan 29 | Fri Feb 26 | not given |

My model and the repo's agree within three working days, built separately.

**The chain that sets first tracks:** shop stock ordered Jan 4, in Jan 12; S1's shop pieces done Jan 19; S1
optics Jan 19; box and interlocks Jan 20; FT-0 in the box Jan 21; purge and heat Jan 22; first tracks Jan 25.
**The chain that sets the tensile bars:** FT-1's shop pieces (Jan 25), then the T3 bed's own pieces (Feb 5),
then three working days. First coupons do not gate the bars in the base case; the shop does.

Float before first tracks moves:

| input | float (working days) |
|---|---|
| shop stock (Speedy Metals, Bolt Depot, MSC, McMaster) | 0 |
| round 6's order date | 1 |
| 80/20 frame, Unistrut | 1 |
| workbench | 2 |
| 86 L/min regulator | 3 |
| flat pieces, Pi node, anchors | 4 |
| Facilities' 208 V receptacle (assumed Jan 11) | 5 |
| interlock station and safety relay; gas panel fittings; Xometry's five pieces coming off hold | 5 |
| Laser Safety Officer: power (assumed Jan 13); EHS's powder review (assumed Jan 14) | 6 |
| Laser Safety Officer: guide beam (assumed Jan 11) | 7 |

**Approvals and outside answers on the path:**

| approval | needed for | assumed | float | state |
|---|---|---|---|---|
| ME Orders approval of the corrected list | every office order | in time for Jan 4 | 0: each day costs a day | the list asked for Dec 23; no record |
| Facilities: 208 V receptacle | S1 optics, laser on | Jan 11 | 5 | no date (B7) |
| Laser Safety Officer: guide-beam work | S1 checks | Jan 11 | 7 | the numbers sheet is on hold over the 20 ms stop time (Sterling) |
| Laser Safety Officer: registration and procedure | full power | Jan 13 | 6 | the same sheet |
| EHS: powder work | first tracks | Jan 14 | 6 | not recorded |
| EHS: where the powder parcel may be delivered | the powder order | before ordering | - | not asked (B4) |
| industrial hygienist: a second, manifolded cylinder | tensile bars on one build | by Jan 25 | - | not recorded (B14) |
| Xometry: the question on MK-05's countersinks | the window stack and Ø40 bed | off hold Jan 4 | 5 | on hold since Dec 20 in the ledger |
| the board's bench gate | S1 checks | Jan 20 | 0 to 1 | round 6 not ordered (B8) |

**Return and guarantee windows:**

| window | closes | first real test, base | high case | with the Dec 29 card orders |
|---|---|---|---|---|
| scan head, 30-day return | Jan 21 to 25 | Jan 20: 1 working day inside | Jan 28: outside | Jan 15: 3 inside |
| laser, 30-day guarantee from delivery | about Jan 27 | Jan 21: 4 inside | Jan 29: outside | Jan 19: 6 inside |

**What moves the dates most** (one change each, working days on first tracks):

| change | first tracks | first bars |
|---|---|---|
| interlock parts ordered as listed (27 weeks) | +124 | +122 |
| round 6 fails its bench gate once, re-spin after the new-year shutdown (assumed) | +27 | +25 |
| Facilities' receptacle on Feb 8 | +14 | +12 |
| 8 person-hours a day and high leads | +9 | +12 |
| AutomationDirect's backordered cabinet lines hold the cabinet | +9 | +7 |
| powder never added | +6 | +4 |
| safety contactors wait for Jan 29 | +5 | +3 |
| Xometry's five still on hold on Jan 18 | +5 | +3 |
| high leads and hours | +5 | +12 |
| round 6 ordered a week late; or Facilities on Jan 25; or the Laser Safety Officer or EHS 10 working days late | +4 | +2 |
| 8 person-hours a day, middle leads | +3 | +1 |
| first ordering day Jan 5 | +1 | +1 |
| stock, flat pieces, frame and round 6 on a card Dec 29 | -2 | -2 |

### The five actions that protect the most days

1. **Swap the parts that are not in stock before the list is approved** (B1, B2): the key switch, the E-stop, the
   station box and the two safety contactors. Protects 5 working days at the least (the contactors) and, for the
   IDEC parts, the whole schedule.
2. **Order round 6, the two 15 V supplies and the board's plugs on a card by Dec 30** (B8). The order date has one
   day of float; a week's slip costs 4 days; it moves the head's first test from one day inside its return window
   to about a week inside; and it keeps a re-spin clear of the factory's new-year shutdown, which would cost about
   five weeks.
3. **Get a date and a receptacle type from Facilities this week** (B7). Five days of float on an assumed date;
   each week past Jan 18 costs a week, and the laser's guarantee ends about Jan 27.
4. **Add the powder and ask EHS where it may be delivered** (B4). Six working days if it is missed.
5. **Put the shop stock, the flat pieces and the 80/20 frame on a card this week, and fix the stock lines that
   cannot be ordered** (B11). The stock is the zero-float input: a card order on Dec 29 gains 2 working days on
   first tracks and on the bars, and every day the stock is late after Jan 12 costs a day.

After these, the largest single sensitivity is people: at 8 person-hours a day instead of 16, first tracks move
3 days with middle leads and 9 with high ones.

## 7. For the other audits

- **Interlocks and laser safety:** B1's substitutes change contact counts (XB5AG21 with two ZBE101; E-stop with 2
  or 4 NC in place of 3 NC) and PR 506 changes the door switches to three D4NS-4CF. Line 274 buys "small" plug
  lockouts for 120 V plugs; the laser's plug is a 250 V locking plug. Line 212's eyewear text says OD 7+ and
  D LB6 at 950-1080 nm; the page data read on Dec 28 did not show the marking, so check it against the maker's
  sheet for 1070 nm at 400 W.
- **Power and cabinet:** line 22's cord is 14 AWG, 15 A, on a circuit Facilities may fit at 20 A (the line's own
  hold). PR 500's breakers (15 A two-pole and a 240 VAC series) are not the ones on the list. Line 185's text
  calls SJOOW a 600 V cord; the page says 300 V.
- **Box and shop programs:** the Wiegmann's door closes with clamps and its wall is most likely 14 gauge (B6).
  Every program and drawing that takes the Saginaw's studs, latch positions, hinge side or wall thickness needs the
  box measured first. `bom-full/lines/bed-recoater-holes.csv` says four Ø5.5 holes for #10 studs where line 58
  buys 3/8-16 nuts for the same studs.
- **Cooling:** Boss's page for SKU 400019 says "110-240VAC AND 50/60 HZ" and names no DH, DI or DN version. The
  loop's flowmeter (line 202) is $149, not $90.
- **Gas and powder:** line 243 buys two cylinders and lines 322, 329-333 the header, with no hold. MSC's O-ring
  for the HEPA (line 97) is backordered with no date.
- **Scan controller:** the list's dates assume the first board order; nothing on the list or in the cap plan
  carries round 6's price or date.

## 8. Compared with the earlier reviews

Not yet written. The earlier reviews were not opened before this version was pushed.

## 9. The five findings that matter most

1. **Three safety parts on the list cannot be bought in time.** The key switch, the E-stop and the station box
   are out of stock with a 27-week lead, and the two safety contactors are backordered to Jan 29. Swap them for
   parts that are in stock before the list is approved.
2. **The powder is missing, and so are 39 other lines.** Four open PRs added parts the machine needs, and none
   of them reached the list. Merge them, or add those lines by hand.
3. **The board that drives the scan head is not ordered.** Order round 6 and the head's two power supplies this
   week on a card. Waiting for Jan 4 leaves one day before the head's return window closes.
4. **The laser's wall outlet has no date.** Facilities has to fit a 208 V receptacle, nobody has a date, and the
   laser's guarantee ends about Jan 27.
5. **The plan is over the cap.** About $600 over as listed, $1,500 with the powder, more with shipping. Take the
   smaller chiller, hold the second cylinder, use the bench the lab has, and it fits, just.

**Readiness: ready after named changes.** The Jan 4 order can go once the list has (a) in-stock parts for B1 and
B2, (b) the powder and the open PRs' lines, (c) its held lines marked so the office skips them, and (d) the cuts
of section 5. Round 6, the 15 V supplies, the shop stock and the frame should not wait for Jan 4 at all.

## 10. Files

| file | what |
|---|---|
| `checks/dk_mouser_read.py` | Digi-Key and Mouser reader (read-only; strips the stray character of B15) |
| `checks/schedule_model.py` | the activity network; `out/schedule.md` and `out/schedule.json` are its output |
| `checks/budget_check.py` | the cap arithmetic; `out/budget.md` |
| `checks/open_pr_lines.py` | the open PRs' buys against the list; `out/open-pr-lines.csv` |
| `checks/line_check.py`, `checks/verdicts.csv` | the join and my verdicts; `out/line-check.csv`, `out/line-check.md` |
| `out/dk-*.jsonl`, `out/mouser-*.jsonl` | API reads, Dec 28 |
| `out/vendor-reads-a.csv`, `out/vendor-reads-b.csv` | vendor-page reads, Dec 28, one row a list line |
