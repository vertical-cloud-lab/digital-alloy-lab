# FT-1 audit of Dec 26, part 8 of 8: buying, budget and schedule

Issue 667. Audited: the Jan 4 list (`shop/out/jan4.csv`) and the cap plan (`budget-35k/`) at PR 294's head,
`499a3a4`, with the open FT-1 PRs at the commits the issue names, and Sterling's note of Dec 26 for what the repo
does not have yet. Written Dec 28-29, 2026 (UTC). This is a report: nothing in the design, the list or any other
PR was changed.

**How it was written.** Sections 1 to 7 were first written and pushed cold (commit `f9ea45dc`, 22:54 UTC), before
any earlier review was opened. The earlier reviews were then read, the findings labeled against them (section 9),
and four findings corrected or added; each change from the cold version is marked "after the cold pass" (commit
`df53c94d`, 23:20 UTC). A third pass read the vendor pages that refuse the runner through the lab's browser rig, ran
the schedule under uncertainty, and added B19; its changes are marked "third pass". A fourth pass (from 23:50 UTC on
Dec 28 into Dec 29) checked my own schedule model against the people it assumes and against the calendar: it added
B20, re-ranked the five actions, and corrected two things of mine (the model had not made the shop and the assembly
share people, and its calendar had left out Presidents' Day); its changes are marked "fourth pass". Last, a helper
agent that had seen none of the working was given the report at commit `aabbc207` and the evidence files, and asked
to find what did not match. It reported 13 wrong numbers, 3 wrong dates, 2 wrong line descriptions, 10
contradictions, 9 claims stronger than their evidence and 7 unclear passages. All but one were accepted and
corrected here (the exception is the date of JLCPCB's lead-time notice, which a second read confirmed;
`out/jlcpcb-notices.md`). None changed a rating in the summary table or the readiness line (B10's heading now gives
the one rating the table always had); the ones that changed a conclusion are items 11 to 13 of section 9. A second
helper, also with no view of the working, then reviewed the corrected report at commit `f91c06d4` the same way and
reran four of the scripts (their outputs matched the stored ones byte for byte). It reported 29 items: 9 numbers
that did not match the evidence, 8 contradictions, 3 findings with a part not labeled, 9 claims stronger than their
evidence, and no wrong weekday or working-day count. All 29 were applied; the two that changed a conclusion are item
12's second half and item 14 of section 9. Last of all (01:30 to 01:50 UTC on Dec 29) I searched the list by
function for what a first run needs, and the plan's own files for what they say is "not on the list". That found
B21, which the cold pass and the comparison with the earlier reviews had both missed; it is marked "last pass".
The same pass read the cap plan's rows of things put off or counted as owned, one by one (the sample pump in B18,
the fallback card in B8), and had a helper compare the Dec 19 review with this report item by item; the ten gaps
that could cost a week or about $500 were each checked and taken in (section 9, last part). A second helper did
the same for the other three reviews within a narrower scope; twelve items came in from it, among them the
approvals whose worst case is weeks (B17) and one correction of a cut I had counted without its condition. One
thing went wrong in running it: that helper started seven sub-agents of its own, over this run's limit of two
helpers at once. I stopped them about five minutes later and narrowed its task; one unfinished batch of theirs
(fifteen rows on the laser's area) is in its table, marked, and I re-checked the two rows of it used here.
**Retry (Dec 29, from 02:20 UTC).** The first run stopped at 02:10 UTC when its allowance ran out. A retry, run by
a different model, did the following:
- It reran the 17 analysis scripts, whose 20 outputs matched the stored files byte for byte, and checked the list's
  total and the cap by hand.
- It read Sterling's two Dec 28 comments on PR 294, which came after the cold pass, and Edmund's other Ø100 mm
  windows. That found an in-stock window whose specified coat band includes 1070 nm (B16).
- It read the stock behind the swaps, the powder and the not-bought items again.
- It checked that no vendor's order passes $3,500 once this audit's changes are in.
- It had a helper that had not seen its working check the final comment against these files. Two slips the helper
  found were in this report too, and are corrected here (section 10 item 5 and the B9 row: the cap is reached only
  with the smaller chiller as well).

Its changes are marked "retry" and summed up in section 12. It changed no rating and not the readiness line.

**In one line: ready after named changes.** The list can go to the office on Jan 4 once the changes in section 10
are made. As it stands it would order interlock parts that distributors do not have, safety contactors that are
backordered to Jan 29, thermocouples for the laser's power check that are made to order in four weeks, and a
chamber window with no ship date; it leaves out the powder and 39 lines from open PRs; and it lands over the cap.

**Words used below.** FT-1 is the fast-track desktop laser powder bed machine. FT-0 is its first half (the same
optics, box and heated plate without the stages, powder spread by hand) and makes the first tracks; FT-1 adds the
stages and makes the first coupons on a Ø40 mm bed; the T3 bed, which replaces that one afterward, can print three
sub-size tensile bars a build (the first builds are planned one bar at a time on one cylinder, B14). Steps: S1a
frame, S1r cabinet rails, S1w cabinet wiring, S1b optics, S1c the scanner's checks with the guide beam, S2a box and
interlocks, S2b full power into the beam dump, F0g gas panel, F0a FT-0 in the box, F0b purge and bed heat, F0c first
tracks. "Round 6" is the sixth review round of the scan controller board (PR 653), the version to be ordered;
XY2-100 is the digital link from that board to the scan head. EHS is the university's environmental health and
safety office, as the repo calls it; the Laser Safety Officer is the university's, and the industrial hygienist is
the College's (the repo's "EHS's cylinder rule" is the hygienist's). ME Orders is the department's ordering office,
which places approved lines; a P-card is a university purchasing card (limit $3,500 a transaction). 117 EB is the
shop where the students machine the pieces, and CB 154 is the lab room. "The list" is `shop/out/jan4.csv`, "the
ledger" is `budget-35k/bought.csv`, and "the cap" is $35,000 of hardware.

## 1. What was checked, and how

| question | how it was checked | where the evidence is |
|---|---|---|
| Is each line in stock and correctly priced? | Digi-Key and Mouser lines through the distributors' APIs with a reader written for this audit (`checks/dk_mouser_read.py`); every other vendor's line by reading the vendor's own product page on Dec 28 (helper agents, one row a list line), with re-reads by me of the lines behind each should-fix; pages that refuse the runner (Omega, Gems, IDEC, Sager, Global Industrial) through the lab's browser rig | `out/dk-*.jsonl`, `out/mouser-*.jsonl`, `out/vendor-reads-*.csv`, `out/vendor-notes-*.md`, joined in `out/line-check.csv` |
| Is each line still needed, and the right part? | the line's own text and note against the page it points to; against Sterling's Dec 26 note; against the picks and cuts on the open PRs | `checks/verdicts.csv`, `out/line-check.csv`, `out/open-pr-lines.csv` |
| Is anything missing? | a search of the list for every buy on the open PRs (`checks/open_pr_lines.py`), for the powder, and for what the scan controller's bench list and the control program need | `out/open-pr-lines.csv`, section 4 |
| Does the list agree with the BOM it was built from, and with the ledger of what is bought? | every line to buy matched to its BOM line and to the ledger: price labels, quantities, already bought, duplicates, vendors by order size (`checks/list_vs_bom.py`) | `out/list-vs-bom.md`, section 3.6 |
| Does it fit under $35,000? | the list added up again from the CSV, plus what it leaves out, less every cut an open PR has decided, counted once at the level of list lines (`checks/budget_check.py`, `checks/merge_estimate.py`); nothing taken from `budget-35k`'s scripts | `out/budget.md`, `out/merge-estimate.md`, section 5 |
| What sets first tracks and first tensile bars? | an activity network written for this audit (`checks/schedule_model.py`); it imports none of the repo's schedule scripts and takes only the design's inputs (which step needs which part, hours a step, each row's lead) | `out/schedule.md`, `out/schedule.json`, section 6 |
| Which steps do the bad lines sit on? | the line check laid along the list's own `need_for` column (`checks/path_lines.py`) | `out/path-lines.md`, section 3.5 |
| Can the office place each line as it is written? | every line to buy put under the first thing that would stop an order: a hold, no vendor, a file to upload, a vendor that does not sell that way, no part number, no stock, the wrong part (`checks/orderable.py`) | `out/orderable.md`, section 3.8 |
| Is there a seller with stock for each line that names no vendor? | a helper's search on Dec 29 for one in-stock part at a named US seller for each of the 39 lines and the conditional line 9 (Digi-Key and Mouser through the APIs, the rest from pages or, for eight rows, search snippets); recounted against the list by `checks/no_vendor_sellers.py`; 13 of its API reads repeated by me, all matching | `out/no-vendor-sellers.csv`, `out/no-vendor-sellers.md`, `out/vendor-notes-d.md`, `out/dk-no-vendor-recheck.jsonl`, `out/mouser-no-vendor-recheck.jsonl`, section 3.9 |
| Is there an in-stock equal for each backordered line? | a helper's search of the same vendor's catalog on Dec 29 (all 65 ferrules of the category, the glands, cords and signal towers), then Digi-Key and Mouser through the APIs; each recommended part read again by me | `out/in-stock-equals.csv`, `out/vendor-notes-f.md`, B2 |
| Does the committed list match its own inputs, and would this audit's change file merge? | the list's builder run unchanged in a temporary copy of the branch, then again with the change file as a fourth reviewer's file (`checks/merge_test.py`); nothing in the repo written | `out/merge-test.md`, section 3.6 |
| Are the list's leads the vendors' leads? | each line's assumed lead against the lead text read from its vendor's page (`checks/lead_check.py`) | `out/lead-check.md`, section 3.7 |
| Do the shop's pieces and the assembly fit in the same people's hours? | each shop piece's hours (the design's own, `out/shop-hours.json`) and the eleven assembly steps leveled day by day against one pool of person-hours and the machines' hours (`checks/people_check.py`), and the same on the 2,000 sampled cases (`checks/people_mc.py`) | `out/people-check.md`, `out/people-mc.md`, B20, section 6 |
| Does the plan itself name things that are needed and on no list? (last pass) | a search of the list by function (34 kinds of thing a first run needs: a sieve, a regulator, wipes, fuses, a blast cabinet and so on), and a search of the shop plan, the README, the cap plan and the BOM for "not on the list", "still needed", "not in the BOM" and "borrow" | B21, section 4 |
| Does the cap plan put off or count as owned anything the first runs need sooner? (last pass) | the 20 "later", 5 "owned by the lab" and 6 "drop" rows of `budget-35k/decisions.csv` read one by one against the steps to first tracks; for the trace analyzer's sample pump, the maker's manual, one seller's page and my own estimate of the flow (`checks/sample_line.py`) | B18, B9; `out/sample-pump.md`, `out/sample-line.md` |
| How much do the dates lean on what is not known, and what is each action worth? | the same network run 2,000 times with leads, hours and the offices' answer times sampled, each action switched on and off on the same draws (`checks/schedule_mc.py`) | `out/schedule-mc.md`, section 6 |

Line numbers below are lines of `shop/out/jan4.csv` at `499a3a4` (the header is line 1).

What could not be checked:

- **Prices that need a login, a quote or an upload:** Swagelok (7 lines), the local argon supplier, Boss Laser's
  freight, the cut pieces at SendCutSend and OSH Cut (34 lines, $1,644), and nine of the 39 lines with no vendor
  (four at McMaster-Carr, which shows stock but no price without a login, two kits with no part numbers, and
  three with nothing to name; section 3.9), with four more priced only from search snippets. They are marked
  "not read" or "no price shown" in `out/line-check.csv`, which still shows the no-vendor lines as the list has
  them.
- **Whether the list was approved in ME Orders by Dec 23**, as its summary asks, and what has been bought since the
  ledger of Dec 22 beyond what Sterling's note says. The repo has no record after Dec 23.
- **Whether two cancellations went through:** the backordered Saginaw box and the scan controller order that
  JLCPCB was asked on Dec 26 to cancel. If either fails, the plan pays for a part it no longer uses (about $700 and
  about $600).
- **What the Dec 28 deliveries look like.** The laser's rear panel, the head's connectors and the Wiegmann box's
  studs decide about a dozen lines (section 3.4); none could be seen.
- **Tariffs.** Digi-Key's API flags 10 of its 13 lines as tariffed but gives no amount.
- **Stock counts** at 80/20, McMaster, Bolt Depot and Speedy Metals: their pages show none. IDEC's own store
  shows a count only after a login to its portal.
- **RS Americas, Master Electronics, Onlinecomponents and Zoro** refuse both the runner and the lab's rig (third
  pass). The station box's stock at RS (B1) therefore rests on an aggregator's figure. Master Electronics
  answered one helper's search between 22:36 and 22:44 UTC on Dec 28 and has refused every read since, so its
  figures in B1 and B8 (two E-stops, 165 supplies) are a single read that nothing confirms. The list's own
  label for line 11 quotes the same "IN STOCK: 165" from Dec 19, so that count may be a page that does not
  change.
- **The people (fourth pass).** How many hours each of the four students can give from Jan 6 to Feb 12, and
  which of 117 EB's machines each is signed off on; whether any of the CAM the break plan puts before Jan 6 has
  been done (the leveling gains nothing from it either way); and how 117 EB's machines are booked in the first
  weeks of the term (the leveling gives the lab each machine 7 h a day, and loses nothing at half that).
- **Ship dates of the two marketplace items** (the by-the-foot cable of line 26 and the PTFE wire of line 292):
  Digi-Key's API gives the maker's lead, not the day a marketplace seller ships.

## 2. Findings

No finding here is rated must-fix: nothing in the buying or the schedule can by itself hurt someone or damage
the laser or the head. Eighteen are should-fix (each costs a week or about $500 if left), and three are later.
Three come close to "the machine can't work" and are still rated should-fix, because what each costs if missed
is days, not a redesign: the interlock station's parts (B1: the machine cannot go to full power without them,
and substitutes are in stock), the powder (B4: six working days if it is found missing at the readiness check)
and the percent-range O2 sensor (B18: the control program on the list's branch cannot purge without it, and
another branch's copy can). If nobody acts on B1 at all it is 27 weeks, which is why it is first.
Each should-fix was confirmed a second way, named in its entry and in section 7. For most the second way is
independent of the first (another source, a hand calculation, another review's finding); for B2, B11 and B16 it
is a second read of the same vendor's pages at a later time (stored in `out/rereads-dec29.md`), which is as far
as a vendor's own stock status can be confirmed.

The last column names the commit behind each finding: PR 294's head for the list and the plan, and the head of
each other PR the finding reads. These are the commits the issue names, except PR 653's, which the issue does
not name: `43c39a4` was its head at every read. None had moved when the retry checked them (section 12). B15
is about a script on `main`.

| id | rating | finding | against the earlier reviews | fix by | commits read |
|---|---|---|---|---|---|
| B1 | should-fix | Three interlock-station parts on the list are out of stock at the distributors, with a 27-week factory lead | key switch and box known, still on the list; E-stop new | before the list is approved (Jan 3) | PR 294 `499a3a4`; PR 506 `2837a3a` |
| B2 | should-fix | Seven AutomationDirect lines are backordered to Jan 19-29, the line for the two safety contactors among them; one more to Jan 15, and one is due back Dec 30 | new | Jan 3 | PR 294 `499a3a4`; PRs 500 `7fdcf98`, 506 `2837a3a` |
| B3 | should-fix | The list leaves out the buys and cuts of four open PRs, 39 lines in all | id clash known; the missing lines new | Jan 3 | PR 294 `499a3a4`; PRs 506 `2837a3a`, 500 `7fdcf98`, 562 `85ab455`, 517 `4395741` |
| B4 | should-fix | The build powder is on no list | known and still open | Jan 3 | PR 294 `499a3a4`; PR 517 `4395741` |
| B5 | should-fix | Seventeen lines would be ordered as written although their own notes, or a decision elsewhere in the repo, say not to | known in prose, still open in the CSV | Jan 3 | PR 294 `499a3a4`; PRs 562 `85ab455`, 517 `4395741` |
| B6 | should-fix | The Wiegmann box replaced the Saginaw; six lines and one cut piece still assume the Saginaw | new | when the box lands (about Dec 30) | PR 294 `499a3a4` |
| B7 | should-fix | Facilities' 208 V receptacle has no date, and the laser's 30-day guarantee ends about Jan 27 | known and still open | ask this week | PR 294 `499a3a4` |
| B8 | should-fix | Round 6 and the head's ±15 V supply are not ordered; ordered Jan 4, the head is first driven one to five working days before its return window closes | known and still open; dates new | on a card by Dec 30 | PR 294 `499a3a4`; PR 653 `43c39a4`; PR 506 `2837a3a` |
| B9 | should-fix | Over the cap: about $600 as listed, about $3,900 with what the list lacks, and at the cap only with every cut the open PRs have decided plus the smaller chiller (retry: the chiller added here, as B9 itself has it) | known, larger now | Jan 3 | PR 294 `499a3a4`; PRs 506 `2837a3a`, 500 `7fdcf98`, 562 `85ab455`, 517 `4395741` |
| B10 | should-fix | 39 lines have no vendor; eleven are for S1 steps, five of them at priority 1 | known and still open | Jan 3 | PR 294 `499a3a4` |
| B11 | should-fix | One stock line on the zero-float chain cannot be ordered as written (the gas panel's plate) | new | Jan 3 | PR 294 `499a3a4` |
| B14 | should-fix | FT-1's first argon cylinder is a third in the booth and waits on the industrial hygienist; nobody has a date | in two PRs' notes, on no gate list | ask this week | PR 294 `499a3a4`; PRs 517 `4395741`, 562 `85ab455` |
| B16 | should-fix | The chamber window on the list has no stock and no ship date; its fallback is the last unit | a watch item, now triggered | this week | PR 294 `499a3a4` |
| B17 | should-fix | The requests to the Laser Safety Officer and EHS have not gone out, and the plan assumes their answers on Jan 11 to 14; three possible answers would cost weeks and are in no plan | known and still open | this week | PR 294 `499a3a4` (PR 505 not read) |
| B18 | should-fix | The percent-range O2 sensor is on no list, and the control program cannot purge without it | known and still open | Jan 3 | PR 294 `499a3a4`; PRs 562 `85ab455`, 653 `43c39a4` |
| B19 | should-fix | The two thermocouples of the laser's power check are made to order in four weeks, and its flow sensor takes 20 days; the list gives both 3 to 10 working days | new | Dec 30 on a card, or Jan 3 on the list | PR 294 `499a3a4`; PR 562 `85ab455` |
| B20 | should-fix | The dates assume four students at 4 h every class day from Jan 6, and nobody's term hours are confirmed (two students have confirmed days in the break only); with the shop and the assembly on one pool of people, first tracks is 1 working day later with four people, 3 with three and 9 with two | known and still open; the leveled dates are new | Jan 4 | PR 294 `499a3a4` |
| B21 | should-fix | What the shop plan itself calls "not on the list, still needed" has no line and no answer on record: a way to glass-bead blast the substrate discs before the first melt pool, and the gauges for the shop's checks ($985) | known and still open (the blast); the gauges new | ask the shop this week; on the list by Jan 3 | PR 294 `499a3a4` |
| B12 | later | Wrong parts, pack sizes and changed prices on smaller lines (section 3.3) | new | with the order | PR 294 `499a3a4` |
| B13 | later | The office would place orders with 66 named vendors on one day | new | with the order | PR 294 `499a3a4` |
| B15 | later | `scripts/vendor_api.py digikey` fails with the Digi-Key id and secret as they are stored for the job; they work once trimmed | new | any time | `scripts/vendor_api.py` on `main`, last changed in `4ad3f8c2` (the same at `main`'s `4e7123c9`) |

### B1. Three interlock-station parts cannot be had from the distributors (should-fix)

- **Place:** `shop/out/jan4.csv` lines 246 (IDEC FB3W-413Z station box), 252 (IDEC HW1K-2PB11 key switch), 254
  (IDEC XW1E-BV403M-R E-stop), PR 294 at `499a3a4`.
- **What goes wrong:** the list gives the key switch and the E-stop "lead 2-4 working days" and nine working days
  of slack. The box's line still names Digi-Key and FB3W-413Z as the thing to buy, although its own note says
  Digi-Key has a 27-week lead. S2a ("interlocks wired and proven") cannot close without the station, and nothing
  after S2a can run: no full power, no first tracks.
- **How I know (read Dec 28, 22:22 to 22:45 UTC):**

  | part | Digi-Key | Mouser | others read | the list's vendor |
  |---|---|---|---|---|
  | key switch HW1K-2PB11 | 0, 27 weeks | 0 | Master Electronics 0 (13 weeks), Sager 0 (10 weeks, $153.57), Newark 0 | IDEC's own store: $247.52 (list $235.61); the count needs a login |
  | E-stop XW1E-BV403M-R | 0, 27 weeks | 0, 149 days | Master Electronics 2 at $82.70 (read once at 22:44 UTC, refused since); an aggregator shows 10 at one more seller | IDEC's own store: $83.47 (list $79.46); the count needs a login |
  | box FB3W-413Z | 0, 27 weeks | 0 | an aggregator shows 23 at RS at $54.61; RS's own pages refuse the runner and the rig | Digi-Key (the line's vendor cell) |

  In my schedule model, the station ordered as listed and never chased moves first tracks by 124 working days. If
  the backorder is caught a week after Jan 4 and substitutes are ordered then, first tracks do not move (the
  station has 5 working days of float); caught two weeks late, they move a week.
- **Second way:** two distributors' APIs agree on all three, and PR 506 (`2837a3a`, Dec 18) found the same for the
  key switch on its own ("none in stock, 27 weeks") and chose substitutes. Those substitutes never reached the list
  (B3).
- **After the cold pass:** the cold version said "no stock anywhere read". That was too strong for the E-stop (two
  at Master Electronics, by one read) and the box (RS, through an aggregator). The key switch has none at any of the five
  distributors read.
- **Third pass (through the lab's rig, 23:08 to 23:21 UTC):** IDEC's store prints a price for all four parts,
  and its pages' structured data carry an "in stock" flag whatever the count. Its "Check Availability" button
  (pressed on one of the four pages) leads to a login, so the list's vendor for the key switch and the E-stop
  cannot be checked by a visitor. Sager has no key switch and quotes a 10-week factory
  lead. PR 506's door switch, Omron D4NS-4CF, is in stock: 139 at Digi-Key, 36 at Mouser, 4 at Sager.
- **Smallest fix:** change three lines before the list is approved. Key switch: PR 506's pick, Schneider XB5AG21
  with two ZBE101 contact blocks (in stock Dec 28: 26 at Digi-Key, 27 at Mouser, about $90 and $12 each; 24 at
  Digi-Key at 01:11 UTC on Dec 29, `out/rereads-dec29.md`). E-stop:
  the same IDEC family in stock, XW1E-BV404M-R (4 NC; 603 at Digi-Key, $60.27) or XW1E-BV402M-R (2 NC; 423,
  $50.65); the two of the listed part at Master Electronics are a second choice, since that stock rests on one
  read. Station box: name RS on the line and confirm stock on the day; PR 506
  wants the 5-hole FB3W-512Z from RS (it is at zero at Digi-Key and Mouser).
- **Who:** Sterling picks; the interlock audit should confirm the contact count each substitute needs (section 8).
  **By:** before the list is approved, Jan 3 at the latest.

### B2. Seven AutomationDirect lines are backordered to Jan 19-29, the safety contactors among them (should-fix)

- **Place:** seven lines backordered to Jan 19-29: 317 (two WEG CWBS12-33-30C03 safety contactors, K1 and K2:
  earliest Jan 29), 260 (PATLITE signal tower: Jan 19), 185 (14/3 SJOOW cord: Jan 29), 193 and 194 (M20 and M25
  cable glands: Jan 20), 189 and 192 (wire ferrules for 22 and 12 AWG: Jan 26). Two more are out of stock but
  back sooner: 123 (DN-LA100 tags: Jan 15) and 124 (DN-G10-10: delayed to Dec 30, before the order).
- **What goes wrong:** the list gives each "lead 1-2" or "2-4 working days". K1 and K2 are needed for the bed heat
  at F0b, about Jan 22 in my model; waiting for Jan 29 moves first tracks by 5 working days. If the cabinet waits
  for its cord, ferrules and glands, 9.
- **How I know:** read on AutomationDirect's pages Dec 28 (helper, `out/vendor-reads-a.csv`); simulated in
  `checks/schedule_model.py` (the two "backorder" what-ifs). The in-stock equals: the sellers' pages and
  Digi-Key's API on Dec 29, by a helper and then by me.
- **Second way:** I read all nine pages again myself at 00:55 UTC on Dec 29, two and a half hours after the
  helper: the same status and date on each (the contactor: "Backordered 180 more, earliest 1/29/2027", $120.00).
  The reads are stored in `out/rereads-dec29.md`. This is a second read of the same vendor, which is as far as a
  vendor's own stock status can be confirmed.
- **Smallest fix:** for each of the seven, name an in-stock equal before the order goes in (line 124 needs only a
  look on the day, and PR 506 defers the tags of line 123). For K1 and K2 the same family's 18 A unit,
  **CWBS18-33-30C03** (24 VDC coil, the same 3 NO + 3 NC safety auxiliaries), showed "34 Available" at $137.00 on
  Dec 28 and again on Dec 29, and the 9 A CWBS9-33-30C03 "50 Available" at $108.00 (my reads of both pages,
  `out/rereads-dec29.md`; the 25 A unit is backordered to Jan 29 too). The 18 A unit costs $34 more for the pair;
  the bed-heat audit should confirm it for the heater bus. For the other five (a helper's search of Dec 29, 01:09 to
  01:16 UTC, each recommended part then read again by me at 01:19 UTC; `out/in-stock-equals.csv`,
  `out/vendor-notes-f.md`):
  - **the cord (185):** PR 500's 12/3, H11131203-1, reads "In Stock" at $2.04 a foot (20 ft minimum, $40.80).
    No 14/3 cord of any jacket is in stock at AutomationDirect;
  - **the glands (193, 194):** the same Bimed glands in light gray, BM-ENX-12-W ("131 Available") and
    BM-ENX-13-W ("2 Available"), at the same prices; if the M25 pack is gone, BMBCX-E3 in plated brass
    ("28 Available", $28.50);
  - **the ferrules (189, 192):** AutomationDirect has no single-wire ferrule for 22, 20 or 12 AWG in stock (all
    65 items of the category were read), so these go to Digi-Key: Weidmüller 9025770000 (22 AWG) and 9019190000
    (12 AWG), 188,374 and 141,048 in stock, $9.22 and $11.13 a hundred ($41 and $50 for the 500 a pack holds);
  - **the signal tower (260):** its Jan 19 date is inside the line's slack if it holds. If it slips,
    LR4-302WJBW-RYG is the same tower with a buzzer, "13 Available" at $150.00 (+$47).
- **Who:** whoever maintains the list, with Sterling's OK on K1 and K2. **By:** Jan 3.

### B3. The list leaves out the buys and cuts of four open PRs (should-fix)

- **Place:** `shop/out/jan4.csv` against `budget-35k/adds.csv` and `decisions.csv` on PR 506 (`2837a3a`), PR 500
  (`7fdcf98`), PR 562 (`85ab455`) and PR 517 (`4395741`). All four were last changed Dec 17-18; the list was built
  Dec 19 from PR 294's own plan and three reviewers' change files.
- **What goes wrong:** of the 54 buys those PRs add or change, 39 have no line on the list by a search on part
  number and then on name (`out/open-pr-lines.csv` shows each match and miss, so a wrong one can be seen; the count
  could be off by a line or two either way). Among them, parts FT-1 cannot be wired or run without: the 18-core
  station cable (the list's 12-core is six cores short, PR 506), 17 double-level terminal blocks, the START button,
  the flow-cap orifice, the 40 psig line relief, the box's pressure gauge and its tap, the purge branch, the F1
  heater-bus breaker and its 10 AWG lead (PR 500, in no BOM row), the chiller's hookup fittings, and the tall
  module's seals, plugs, hopper and guard (PR 562). In the other direction the list buys what a PR has replaced or
  cut: 28 lines, $2,937 (`out/merge-estimate.md`), among them the 200 mm ball screw that PR 562 found too short
  (line 374), the piston stage's cut pieces MK-15a, b and d (389, 344, 345), the breakers FAZ-C20-2-NA and
  FAZ-C6-1-NA-SP (lines 183, 184) where PR 500 names FAZ-C15-2-NA-L and FAZ-C6-1-NA-L-SP, and the IDEC parts of B1.
- **Added together for the first time:** applied to the list line by line, the four PRs add $1,701 (without the
  board) and take off $3,176, a net of about $1,500 less. Each PR passes the cap alone against its own base;
  PRs 562 and 517 both count the same $680 cut.
- **The add ids collide.** PR 506 and PR 562 both use A40 to A53, for different parts; PR 517 reuses A32 and A33;
  and PR 294 has since given A30 to A41 to other things again. A merge by id would silently lose lines.
- **How I know:** measured on the files (`checks/open_pr_lines.py`: by part number over the whole list, and by
  id; `checks/merge_estimate.py`: each decision matched to list lines by its BOM id).
- **Second way:** a plain text search of `jan4.csv` for 25 of the PRs' part numbers and names: 20 are absent
  (among them L602018, FAZ-B20, XB5AG21, FB3W-512Z, D4NS-4CF, 3044636, Magnehelic, O'Keefe, 3190K809, 4084T66).
- **Smallest fix:** one pass that renumbers the PRs' adds, merges their adds and decisions into PR 294's plan, and
  rebuilds the list. Until then, treat the list as incomplete for the cabinet, the station, the gas panel and the
  tall module.
- **Who:** Sterling decides which PRs' picks stand; a `@claude` run can do the merge. **By:** Jan 3, since most of
  these are 1-4 day items that can also ride a second request in the week of Jan 4 without moving first tracks.

### B4. The build powder is on no list (should-fix)

- **Place:** `shop/out/jan4.csv` (no line); `budget-35k/` on PR 294 (no row). PR 517's `supply/README.md` section
  1 names it: 10 kg of AlSi10Mg, 20-63 µm, $830 plus about $100 of hazmat freight, in stock on Dec 17. PR 517
  holds it in "wait" on one question: where EHS lets 22 lb of aluminum powder be kept.
- **What goes wrong:** FT-0's first tracks need powder. If nobody adds it and it is missed at the readiness check,
  first tracks move 6 working days in my model. The EHS question has no owner or date.
- **How I know:** measured (a search of the list and of PR 294's plan for the powder, its maker, its seller and
  "AlSi": nothing).
- **Second way:** PR 517's own gap table says the same in its row 1.0091: "the build powder isn't on any order
  list".
- **After the cold pass:** the cold version said a 1 kg bottle in the cap plan "is the atomizer's". I could not
  support that and have removed it.
- **Third pass:** the seller's page on Dec 28 (23:12 UTC): $830 for 10 kg, "In stock", "In US stock, ready to
  ship", sent as two 5 kg containers, shipping priced at checkout; its safety data sheet classes the powder as a
  flammable solid. So the powder itself is a two-to-seven-day item; what holds it is the storage answer.
- **Smallest fix:** add the line, and ask EHS the storage and delivery question the same day. **Who:** Sterling.
  **By:** Jan 3; the EHS question this week.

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
  | 243 | two argon cylinders | `budget-35k/t3.md`: buy one until the industrial hygienist allows a second (and see B14) |
  | 322, 329-333 | two-cylinder header set, $480 | the same hold |
  | 102 | workbench, $769, freight | PR 562: use the bench already in CB 154 if it passes its checks (but see section 9: the lab inventory says those benches are in use) |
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
- **Second way (the wall thickness Sterling could not confirm):** calculated. The six faces of a 16 x 12 x 8 in.
  box are 832 sq in. In 14 gauge 304 (0.078 in., 0.289 lb per cu in.) that is 18.8 lb of sheet, and about
  20.6 lb with a tenth added for the door's and the body's flanges (the tenth is my allowance); in 16 gauge
  (0.0625 in.), 15.0 and about 16.5 lb. The listed 24 lb leaves 3 to 5 lb for the hinge, clamps, feet and gasket
  in 14 gauge and 7 to 9 lb in 16 gauge, so 14 gauge is much the likelier. Two distributors' listings also say
  14 gauge. Measure it on arrival.
- **Smallest fix:** drop lines 17, 18 and 255. Hold lines 58, 160, 282 and 119 until the box is measured (studs,
  mounting holes, door edge), about Dec 30. **Who:** whoever unpacks the box; then the list's maintainer. **By:**
  before MK-01 is released to OSH Cut (the box is due about Dec 30).

### B7. Facilities' 208 V receptacle has no date (should-fix)

- **Place:** line 22 and its note; `budget-35k/bought.csv` row L1 ("30-day guarantee from delivery"). No file at
  `499a3a4` records a date from Facilities.
- **What goes wrong:** the laser needs a 208 V circuit that the room does not have. In my model it has 5 working
  days of float against an assumed Jan 11; a receptacle on Jan 25 moves first tracks 4 working days, one on Feb 8
  moves them 14. The laser was due Dec 28, so its guarantee ends about Jan 27: in the base case full power is
  first reached Jan 21, four working days inside it; in the high case Jan 29, two days after it. The cord (line
  22) also waits on which receptacle is fitted, and the chiller's 120 V circuit is on the same work order.
- **How I know:** calculated in `checks/schedule_model.py` (float table, "Facilities" what-ifs, window table).
- **Second way:** by hand from the list's own dates: S2 full power needs S1 done and the box and interlocks
  proven; the list's middle case has S2 on Jan 25 with the receptacle assumed, two days before Jan 27.
- **After the cold pass:** the cold version said the receptacle had no owner. The Dec 19 shop review records that
  Facilities walked the room on Dec 17, called the circuit "about $1,000 and a day of work" and "feasible before
  the end of the year", and that Sterling's work order went in on Dec 17-18. What is still missing is the date
  and the receptacle type.
- **Third pass:** with the buying fixed, the receptacle is what most often sets first tracks: in 55 % of 2,000
  sampled cases, against 31 % for the Laser Safety Officer's answer (`out/schedule-mc.md`, study A; the spread of
  Facilities' date is my assumption, 0 to 20 working days after Jan 11). In the same cases the laser reaches full
  power inside its guarantee about half the time, with every action in section 6 taken.
- **Smallest fix:** ask Facilities this week for the install date and the receptacle type, and write both into the
  plan. Ask the laser's seller now, in writing, to count the guarantee from the first power-up or to extend it
  to the end of February: it costs nothing to ask, and the dates above say it will probably be needed. If
  Facilities' date is after about Jan 15, the Dec 19 review's fallback stands and is not in this report's dates: a
  one-hour boot test on another 208/240 V receptacle on campus, so that the laser is checked inside its
  guarantee. Its other question is also still open: whether the laser turns its guide beam on with no cooling
  water and with the interlock loop open (to the seller now, and to IPG with the serial number). If it needs
  water, S1's guide-beam checks wait for the cooling loop, whose chiller is not chosen (B5). **Who:** Sterling.
  **By:** Dec 30.

### B8. Round 6 and the head's ±15 V supply (should-fix)

- **Place:** `budget-35k/bought.csv` rows A30 ("re-order pending") and L6 ("pending"); list line 11 (the two
  HDR-150-15, still "only if the Dec 18 order did not go through"); round 6 on PR 653 (`43c39a4`), "nothing is
  ordered". Sterling's note: neither is bought. The committed list has no line for the board; rebuilt today
  from the branch's own files it gets one, for rev A at priority 4 (section 3.6).
- **What goes wrong:**
  - The list's dates assume the board lands Jan 4-7 and passes its bench gate Jan 12. Ordered Jan 4, round 6 is
    in hand about Jan 15 and through its bench list about Jan 20, so the scan head is first driven on Jan 20,
    on the bench (the board, the two supplies, the XY2-100 cable and the cabinet's 24 V supply; no frame, laser or
    208 V circuit is needed for that test).
  - The head's return window closes Jan 21-25 on the list's dates (from a Dec 24 delivery estimate), or about
    Jan 27 if it was delivered on Dec 28 as Sterling's note says. That is one to five working days of margin in
    the base case and none in the high case (Jan 27). In the sampled cases the head is driven by Jan 21 in 75 %
    with a Jan 4 order and 99 % with a card order this week.
  - The f-theta lens, in hand since Dec 23, has a window that closes about Jan 22, and its test (the scan field
    with the guide beam) needs the frame, the laser and Facilities' circuit as well as the board: Jan 20 in the
    base case, and inside the window in only about a third of the sampled cases.
  - JLCPCB's notice of Dec 18 adds 2 days to standard, non-expedited multilayer "bulk" orders (4 to 32 layers;
    round 6 has 4). It does not say whether five boards count. If it applies, a Jan 4 order is through its bench
    list on Jan 22, a day after the list's date for the head's window, and first tracks move a day.
  - The board's order date has one working day of float before it moves first tracks: ordered a week late, first
    tracks move 4 working days.
  - If round 6 fails its bench list once and is re-ordered three working days later, first tracks move 13 working
    days with the first order on Jan 4 and 11 with it on Dec 29. A first order a week late (Jan 11) that fails puts
    the re-spin into the factory's new-year stop (New Year's Day is Feb 6, 2027), and first tracks move 20: five for
    the week (the board's one day of float is gone once it fails), the 13, and two for the stop. If the re-spin also
    needs a part on pre-order, the factory takes none in around the holiday and first tracks move 28, whichever day
    the first order went in. No notice for the 2027 Spring Festival was on the first page of JLCPCB's news list on
    Dec 29. The dates are by analogy with its 2026 notice (the lines stopped for four days around New Year's Day,
    builds "around 2 days" longer, parts on pre-order unavailable for nine days; `out/jlcpcb-notices.md`) and are an
    assumption. (Corrected after the fourth pass, with the independent review's corrections: until then this report
    used the longer dates of the 2025 holiday, which put a plain failure at 15 working days and a held re-spin at
    28; section 9.)
  - One more factory notice bears on the order (Dec 24): epoxy-filled and capped vias are suspended on 2- and
    4-layer boards "until further notice". Round 6's order form asks for plugged vias and no filling, so the
    order as written is not affected. But JLCPCB stopped the first order to ask about vias in pads, and if it
    asks again the only filled option it now offers on a 4-layer board is copper paste (about $345 more, by the
    form's own note).
  - The supply itself is an open question. PR 653's system review (S9) found the HDR-150-15's rated ripple, 120 mV
    peak to peak, against 10 mV in the manual of a sibling head, and asks for a low-ripple supply or filters. The
    HDR-150-15 has a 17-19 week factory lead and stock in the tens at two distributors.
- **How I know:** calculated in `checks/schedule_model.py` (window table; "round 6" what-ifs) and sampled in
  `checks/schedule_mc.py`; JLCPCB's three notices read on its news pages Dec 28, and again on Dec 29 with its 2026
  holiday notice (titles, dates and the lines quoted: `out/jlcpcb-notices.md`). Stock read Dec 28:
  HDR-150-15 19 at Digi-Key, 38 at Mouser, 165 at Master Electronics (one read), all $37.60; a linear ±15 V supply, Bel
  HCC15-3-AG (3 A), 235 at Digi-Key at $326.52 (`out/dk-15v-options.jsonl`). The ripple figures are the system
  review's reading of the two makers' documents; I did not re-read them.
- **Second way:** by hand: Jan 4 plus 9 working days (the ledger's "7-10 working days after the new order", plus
  the two confirmations the order form asks for) is Jan 15; two days of bench work across the Jan 18 holiday ends
  Jan 20.
- **Smallest fix:** this week, on a card: order round 6; decide the head's supply (the HDR pair with filtering, or
  the linear unit for about $250 more) and order it; and put what connects to the board on the same order: the J1,
  J3 and J4 plugs (lines 23, 261, 262: Phoenix 1757019, 1803594, 1803604, in stock at Digi-Key at $1.81, $4.19 and
  $5.24), two Pico 2 boards for the heartbeat adapter and the bench list (17,785 in stock at $6.12; on no list),
  the DB-25 connectors for the XY2-100 cable (line 27, no vendor), and the USB to RS-232 cable for the laser
  (PR 506's FTDI US232R-100-BULK, 631 in stock at $26.80; on no list). The head's first driven test then moves to
  about Jan 15, and a failed board is known two working days sooner (2 to 4 in the sampled cases).
- **What it is worth, honestly:** if the board passes, almost nothing on first tracks (it matters in one sampled
  case in ten). Its value is the head's return window and the failure cases: 2 to 4 working days in nearly
  every case where the board fails once (2.4 on average), and a re-spin kept clear of the factory's new-year
  stop, which a first order a week late would meet (two more working days on top of the week). Card orders
  pay sales tax where the vendor collects it (7.45 %; the office's orders are exempt, `budget-35k/README.md`):
  under $50 on this order.
- **The head's bench test has to be written for a board that is not armed (last pass, from the system review's
  item A8).** Running a list needs the board armed, and arming needs 24 V on three inputs, the heartbeat, a RESET
  press and a limits block loaded; single steps to a point work unarmed. So the test inside the head's return
  window is either written with single steps, or the bench set has three 24 V jumpers and the heartbeat adapter
  (the Pico on this order). Nobody is named to write or run it, and the assumptions audit put the controller's
  bench time at 20 to 40 hours to first traces (CTL-10), which is in nobody's hours (B20).
- **The fallback for a failed board is tied to a date the board can no longer meet (last pass).** The cap plan
  keeps a used RTC4 card and a Windows PC as the fallback (`budget-35k/decisions.csv`, rows L5b and C1), bought
  "only if the scan controller board (A30) misses its Jan 12 bench gate", with "about a week" to find and ship a
  card ($400 on a listing of Dec 11) and a $415 PC or a borrowed one. With round 6 not ordered, the board reaches
  the bench about Jan 15 at the earliest, so read as written the rule fires on Jan 12 whatever the board does.
  Nobody has re-dated it, and no listing for a card has been read since Dec 11. In my model the card, ordered the
  day after a failed bench list and taking 5 to 10 working days to arrive and 2 to fit (assumed), costs first
  tracks 9 working days against the re-spin's 13 (`out/schedule.md`). Whether the control program's RTC4 path has
  ever driven a head is for the controls audit. Re-date the trigger to the end of the bench list, look once for
  a card and a PC with the right slot before then, and decide which of the two the fallback is. **Who:** Sterling,
  with the controls audit. **By:** Jan 8.
- **Who:** Sterling. **By:** Dec 30.

### B9. Over the cap (should-fix)

- **Place:** the list's total with the ledger (`shop/out/jan4.csv`, `budget-35k/bought.csv`) against the cap
  plan's $35,000, and the four open PRs' decision files. Section 5 has the arithmetic.

- **What goes wrong:** as the list has it the plan is about $600 over. With what the machine needs and the list
  lacks (the powder, the open PRs' 35 lines for now, and prices as read on Dec 28 and 29) it is about $3,900
  over, and $4,800 to $5,600 over with shipping, tax and tariffs, which no row carries. Every cut the open PRs
  have already decided, plus the smaller chiller, takes off about $4,000: that lands about $100 under the cap
  before shipping, tax and tariffs and $650 to $1,400 over with them. The ablation study's four further cuts
  ($478) bring it to between $150 and $900 over. (Third pass: Omega's and Gems's prices, read through the rig,
  added $217. Fourth pass: a seller's price for 29 of the no-vendor lines added $358, about half of it pack
  sizes that another seller could avoid; section 3.9. A price was found for 30; line 322 is the thirtieth, and
  an open PR cuts it.)
- **The total rests on more estimates than the list shows (third pass).** The list labels 24 prices as
  estimates ($1,125). Another 52 lines ($2,671) are labeled "vendor" although the BOM line they come from says
  "estimate" or "not read" (`out/list-vs-bom.md`): the list's builder looks for the word in one column and the
  BOM keeps it in another. Ten of those 52 could be read on Dec 28, and they came to $1,198 against $666 on the
  list (the Omega and Gems lines of B19, and the cylinder header's parts); four of the labeled 24 were read
  too, at $207 against $170. On Dec 29 a seller's price was found
  for 30 of the no-vendor lines: $1,025 against $652. So of the 76 lines whose price is an estimate, 44 now
  have a price from a seller (four of them from search snippets, not the seller's page), at $2,430 against
  $1,488 on the list (1.6 times). The other 32, about $2,300, nobody has read: Swagelok's seven lines (six
  fittings and a sealant), the argon cylinders, the chiller's freight, the two kits and the cut pieces.
- **Two things that would break it outright:** the cap plan counts four owned items as free pending checks
  (`budget-35k/README.md`: the lab's vacuum must show Class II Division 1 Group E on its nameplate and have its
  maker's written OK for AlSi10Mg, or a $3,190 vacuum is bought; a Class D extinguisher, respirators and a powder
  cabinet bring the four to $4,906). No file records that the nameplate has been read. And $769 of the cuts is a
  workbench that the lab inventory says is not free (section 9).
- **How I know:** calculated (`checks/budget_check.py` and `checks/merge_estimate.py`, from the CSV, the ledger and
  the PRs' decision files).
- **Second way:** the list's own summary says the plan is $402 over before shipping and duties. Mine differs by
  the Wiegmann box's higher price (about $155) and rounding. For the estimates: the BOM's own column, and the
  builder's code (`shop/jan4_list.py`, where the label is set), read separately.
- **Smallest fix:** take the CW-5200, hold the second cylinder and header, take PR 517's two swaps, check the
  bench and the vacuum's nameplate this week, carry a line for shipping and tariffs, and ask Sterling whether an
  overrun of a few hundred dollars is acceptable or which further cut pays for it. **Who:** Sterling. **By:**
  Jan 3.

### B10. Lines with no vendor (should-fix)

- **Place:** `shop/out/jan4.csv`, PR 294 at `499a3a4`: the 39 lines to buy ($1,108) whose vendor is "(vendor to
  choose)"; 17 of them carry an estimated price. One row each in `out/no-vendor-sellers.csv` (section 3.9).
- **What goes wrong:** the office cannot place a line with no vendor. By the list's own `need_for` column,
  eleven are for S1 steps (S1b: 23, 24, 26, 27 and 205 to 209; S1c: 210; S1a's stock: 28), and five of those are
  at priority 1. Of the five, three show negative slack on the list's own dates: line 23 (the board's J1 plug,
  "number not confirmed"), line 24 (two Schottky diodes for the 15 V pair) and line 28 (a short length of 12 in.
  PVC pipe for the fiber reel's ring; the list's lead is 5 to 10 working days, "vendor hint: a plumbing
  supplier"). Two have a day or less: line 26 (the XY2-100 cable, "Belden 8105 class", by the foot) and line 27
  (two DB-25 male connectors). The rating is for those five; the other 34 would be "later" one at a time, but
  the office cannot place any of them as written. (Third pass: the first full report named three of the five.
  An independent review of this report on Dec 29 counted the eleven.)
- **What a search for sellers found (fourth pass, Dec 29; section 3.9):** the plug, the diodes and the
  connectors are in stock at Digi-Key, and the plug's number is right (Phoenix 1757019, $1.81, 56,696 in
  stock). 28 of the 39 are in stock at a named seller, 21 of them at Digi-Key; for ten of the 28 the part found
  meets the line only in part (lines 105, 210, 221, 263, 275, 289, 292, 309, 311 and 373; the note on each row
  says how). Six more have a seller whose stock could not be read; two are kits with no part numbers (lines 126
  and 264) and three have nothing to name yet (154, 229, 288). Two things came out of it for the S1 path. The
  cable of line 26 is not a $3-a-foot item: the smallest put-up of Belden 8105 is a 100 ft spool ($925 to $992,
  one in stock at each distributor), and the by-the-foot cables of the same build cost $6.46 to $7.07 a foot and
  ship from their makers through Digi-Key Marketplace, with no ship date shown. And for the pipe of line 28 one
  seller of a short length was found, McMaster-Carr (48925K314, 2 ft, shown in stock); its price and delivery
  time were not read. The 30 lines with a price come to $1,025 against $652 on the list (B9); four of the 30
  prices are from search snippets, not from the seller's page (lines 155, 265, 283, 322).
- **How I know:** measured on the list (the vendor column and the list's own slack); stock by distributor API
  and by the sellers' pages, read by a helper on Dec 29.
- **Second way:** Mouser lists the same Phoenix plugs; and I re-read 13 of the helper's API reads myself, which
  all matched (`out/dk-no-vendor-recheck.jsonl`, `out/mouser-no-vendor-recheck.jsonl`).
- **Smallest fix:** take the 33 seller rows of `out/jan4-changes-audit8.csv` (30 new ones and the rows it
  already had for lines 23, 24 and 27; one a line, in the list's columns) after a person has read each note;
  have someone with a McMaster login read four prices; ask for the cable's ship date at checkout and keep the
  stand-in cable of line 12 if it is later than Jan 8; give the two kits part numbers or move them to a second
  request.
- **Who:** the list's maintainer. **By:** Jan 3.

### B11. The gas panel's plate cannot be ordered as written (should-fix)

- **Place:** `shop/out/jan4.csv` line 45, PR 294 at `499a3a4`: "6061-T651 plate, 1/4 in. x 20 x 20 in." at
  Speedy Metals for $75, with no part number.
- **What goes wrong:** Speedy's web store sells that plate only as 12 x 12, 12 x 18 and 12 x 24 in.; a 12 in.
  width cannot give the 380 x 460 mm panel, and custom cuts are "call or e-mail". The line is in the shop-stock
  group, which has zero float in my model: every day the stock is late, first tracks are a day late.
- **How I know:** the vendor's page, read by a helper on Dec 28.
- **Second way:** I read the same page myself in two separate fetches (Dec 28, and 00:56 UTC Dec 29, stored in
  `out/rereads-dec29.md`): the same three sizes ($59.51, $76.51, $89.26), no 20 x 20 or 24 x 24 in., and "Speedy
  metals can custom cut plate materials to size. Call or e-mail us for more info".
- **Smallest fix:** name a seller and a size that exist, or have the panel cut by the flat-piece vendor.
- **Who:** the list's maintainer. **By:** Jan 3.

### B14. FT-1's first argon cylinder waits on the industrial hygienist (should-fix)

- **Place:** line 243 (two size-300 cylinders, "local gas supplier", no hold in its note); `budget-35k/t3.md`,
  "EHS's cylinder rule"; PR 517's decision on G2b ("FT-1's one cylinder is already a third in CB 154, pending
  EHS"); PR 562's decision on B0247 ("FT-1's own third cylinder now").
- **What goes wrong:** the College's industrial hygienist allows at most two argon or nitrogen cylinders in the
  inert-gas booth, not manifolded, "or ask first" (`t3.md`, from issue 190). The atomizer has two there. FT-1's
  first cylinder is a third. The purge (F0b) needs it, and so does the first real test of the used trace O2
  analyzer, whose return window closes about Jan 27. The list and the repo's schedule gates treat argon as a
  purchase with a 3-10 day lead and nothing else. In my model the cylinder has 6 working days of float: an OK by
  Jan 19 costs nothing, on Jan 25 three working days, on Feb 1 eight, and puts the analyzer's first reading five
  working days past its return window.
- **The second cylinder and its header** (lines 243's second unit, 322, 329-333) are a separate, later question:
  PR 562 runs T3 builds one bar at a time on one cylinder, so the first bar does not need them. For three-bar
  builds, an answer after about Jan 25 moves the bars (4 working days for an answer on Feb 1).
- **How I know:** read in the three files above; simulated (`checks/schedule_model.py`, the "third in the booth"
  what-ifs and the window table).
- **Second way:** two PRs record it independently from two of Sterling's comments of Dec 17 (PR 517 from the
  08:37 UTC comment, PR 562 from issue 544), and `t3.md` at PR 294's head has the rule itself.
- **After the cold pass:** the cold version had only the second cylinder, rated later. Reading `t3.md` for the
  tensile-bar path showed that the first one is the one on the first-tracks path.
- **Smallest fix:** ask the industrial hygienist now, in one message, for a third cylinder in the booth for FT-1
  and for a fourth on a manifold later. Until the answer, plan the first purge on one of the atomizer's two
  cylinders. Change line 243 to one cylinder and note the hold. **Who:** Sterling. **By:** Dec 30.

### B16. The chamber window has no stock and no ship date (should-fix; added after the cold pass)

- **Place:** line 227 (Edmund #29-606, Ø100 x 5 mm fused silica, NIR II coat, $905, priority 3) and its
  alternatives, lines 20 (#29-605, NIR I, $905) and 21 (#17-561, uncoated, $595).
- **What goes wrong:** the line's own rule is "order #29-606 only if Edmund's ship date puts it in hand by about
  Fri Jan 22", and line 20's is "change to this if Edmund gives no date by Jan 4. It is the last unit." On Dec 28
  Edmund's page shows "Contact Us" where the stock count goes for #29-606, and "1 In Stock" for #29-605. Nobody
  is named to ask Edmund, and the CSV orders #29-606 as written. A window that lands Feb 8 moves first tracks 11
  working days in my model. If the last #29-605 sells first, the fallback is the uncoated window (11 in stock),
  which the list says to swap for a coated one before full-power builds: a second $595.
- **How I know:** the vendor's pages, read by a helper on Dec 28 at 22:26 and 22:28 UTC.
- **Second way:** I fetched both pages myself at 23:04 UTC by a different route, and all three again at 00:56 UTC
  on Dec 29 (stored in `out/rereads-dec29.md`): the same stock texts, "Contact Us" and "1 In Stock", both at
  $905.00, and "11 In Stock" for the uncoated window.
- **A simplification in my model (found in the last pass):** it asks for the window at S2's full-power step. The
  list's own note on line 227 says S2's parked power steps "don't need it: run them with the window and slide
  out", so the window is first needed a step later, when FT-0 goes into the box. That changes no base date; a late
  window would cost one working day more than the 11 shown here.
- **Retry (Dec 29, 02:29 to 02:31 UTC): Edmund has been asked, and a window in stock has a coat at 1064 nm.**
  Sterling's comment on PR 294 of Dec 28 (23:52 UTC) says Edmund was asked for #29-606's lead time and for
  in-stock alternatives ("20-159, or a 100 mm window with a YAG-BBAR or 1064 nm V-coat"), and has sent only an
  auto-reply. So the ask is done, and what remains is the choice. Edmund's pages, read from the runner, show:
  - **#29-608** is the same Ø100 x 5 mm λ/10 fused-silica window as #29-606, with the YAG-BBAR coat. It shows
    **"5 In Stock" at $920.00**.
  - Its coat is specified R_abs < 0.25 % at 1064 nm and R_avg < 1.0 % over 500 to 1100 nm. The laser's 1070 nm is
    inside that band, where #29-605's NIR I band ends at 1050 nm.
  - #29-606 and #20-159 (2 mm, uncoated) both show "Contact Us" where the count goes. #29-605 still shows 1 and
    #17-561 shows 11.

  Read again at 02:51 UTC, both by the product page and by a search for the stock number, which opens the same
  page: #29-608 still shows "5 In Stock" at $920.00, and #29-606 still "Contact Us" at $905.00.
  The reads, with each page's specification rows, are in `out/retry-dec29.md`.
- **Smallest fix:** this week, ask Edmund for #29-606's ship date. With no date in hand, buy #29-605 on a card
  while it shows stock, and settle its coat first (see section 8: its band ends at 1050 nm). **Retry:** the ask is
  done. With no date by Dec 30, buy **#29-608** in place of #29-606 rather than the last #29-605. It has five in
  stock, costs $15 more than line 227, and has a coat specified at 1064 nm. The one check first: the optics audit
  confirms the coat at 1070 nm under CW power, since Edmund's damage figure is for 10 ns pulses. **Who:** Sterling,
  with the optics audit on the coat. **By:** Dec 30.

### B17. The requests to the Laser Safety Officer and EHS have not gone out (should-fix; added after the cold pass)

- **Place:** `day0/README.md` line 10 at `499a3a4`: "Status: nothing here has been sent." Sterling's note of
  Dec 26: the numbers sheet for the Laser Safety Officer is on hold over the 20 ms stop time.
- **What goes wrong:** the schedule assumes the Laser Safety Officer's word on guide-beam work by Jan 11, the
  registration and procedure by Jan 13, and EHS's review of the powder work by Jan 14. A request that leaves on
  Jan 4 gives those offices five to eight working days. The three gates have 6 to 7 working days of float; answers
  on Feb 1 move first tracks 7 working days.
- **How I know:** read in the file; calculated in `checks/schedule_model.py` (the gate floats and the "answers on
  Feb 1" what-ifs).
- **Second way:** the Dec 19 shop review found the same file in the same state ("nothing in day0/ has been sent")
  and asked for the requests to go by Dec 21; Sterling's note confirms the sheet is still held.
- **The answers start clocks of their own (third pass).** The same unsent requests ask for the operators'
  laser training and the authorized-user list, and whether respirator use for the powder is required. If it
  is, `day0/safety-equipment.md` says each wearer needs medical clearance, training and a fit test, and the cap
  plan counts on the operators being "the two fit-tested on the lab's masks". None of this has a date, and none
  can be booked until the offices answer.
- **Smallest fix:** send what does not depend on the stop time now (the registration, the room, the eyewear, the
  guide-beam alignment rules), and say the stop-time figure follows; the laser-safety audit owns the number
  itself. Ask EHS the powder questions (B4) in the same week, and name who will run the machine so that training
  and fit tests can be booked with the answers. Ask the officer in the same message for the days on which S2 can
  be witnessed: the Dec 19 review's S2 table has the chain's proof test "witnessed by the LSO" and the power ramp
  with the officer present, and no day is booked. **Who:** Sterling. **By:** Dec 30.
- **Three possible answers that no plan has sized (last pass, from the assumptions audit's rows).** The drafted
  request to EHS asks "whether a UL 2011 field evaluation is needed" and whether laser melting in a closed machine
  needs a hot-work permit (`day0/README.md`, section 2). The assumptions audit calls this "the one safety approval
  with no engineering workaround", says the Fire Marshal's office "has no recorded contact at all", and sizes a yes
  as "weeks and unknown cost; FT-1 cannot run powder until it passes" (EHS-33). A full dust hazard analysis before
  powder would also be "weeks" (EHS-17). And the Laser Safety Officer has not accepted Class 1 with no barrier: a
  curtain is $2,000 to $3,000 with no delay, a barrier $3,720 to $4,500 and 4.6 weeks, a lit sign $500 (EHS-01,
  EHS-12, EHS-16). In my model, powder work allowed three weeks later than assumed moves first tracks 8 working
  days, six weeks later 22, and a barrier before first light 17 (`out/schedule.md`). None of these is likely
  enough to plan around, and all three are reasons the requests should go on Dec 30 and not after the list: they
  are the only items on the path whose worst case is measured in weeks and that money cannot shorten. PR 505's
  drafts carry more questions for the officer (the system review names LSO-L4, L5, L7 and O5); this audit did not
  read PR 505, and they belong in the same message.

### B18. The percent-range O2 sensor is on no list (should-fix; added after the cold pass)

- **Place:** `budget-35k/decisions.csv` row G6 at `499a3a4`: "later", "after first coupons"; no line on the list
  (`parts.csv` G6: a second Macurco OX-6, $553.50 to $663).
- **What goes wrong:** PR 653's system review (S8) and the procedures thread before it found that the control
  program cannot start a purge without this sensor's reading; PR 562's copy of the program has a `--no-pct` switch
  for running without it. So either the sensor is bought (about $554 more against the cap, and one seller showed
  "Limited Stock" for the OX-6 on Dec 28), or the program that runs FT-1 has to be the copy with the switch.
  Neither is decided, and the purge is on the first-tracks path.
- **How I know:** measured for the purchase half (the decisions row; a search of the list for G6, "percent" and
  the part: nothing). For the program half I read the code on PR 294's head and did not run it
  (`control/ftctl/supervisor.py`: a missing percent reading is a fault on every safety pass; the purge opens the
  trace analyzer's valve, and so can end, only once the percent reading is below 1.5 %; "safe to open" waits for
  it to reach 19.5 %; and `--no-pct` is in PR 562's copy only). The lines are in `out/rereads-dec29.md`.
- **Second way:** two earlier reviews reached it by running the program (the procedures thread on Dec 18 and the
  system review on Dec 25).
- **Smallest fix:** buy it with the room monitor (same part, same seller), or name the program copy that runs
  without it. **Who:** Sterling, with the controls audit. **By:** Jan 3.
- **The trace analyzer's sample pump is deferred the same way, on a lead that is wrong (last pass; a check this
  week, not a purchase).** The same file defers the pump (row G8: "only if the box can't push the trace analyzer's
  sample", and then "the analyzer reads late until the pump is bought (1-5 days)"). Three things say the "if" is
  close. The maker's manual (Rev 4.0619, specifications and section 5.2.7) asks for 0.1 to 1.5 psig at the inlet
  and 0.5 to 1.0 L/min, and says "If the sample pressure is insufficient to move the gas through the sensor
  housing, a sample pump may be required". The box runs at 0.07 to 0.15 psig (`control/README.md`). And the loop
  study on this branch says outright that the box's pressure can't feed the sample (`analysis/argon/README.md`,
  3.1); the blower it uses instead is on no list. My own estimate (`checks/sample_line.py`,
  `out/sample-line.md`): the 25 ft sample line of list line 234 takes 2.3 to 4.7 mbar at the maker's flow, so the
  inlet sees its 6.9 mbar only with the box at the top of its range, and the box alone would push about 0.27 to
  0.54 L/min. That is at or under the maker's 0.5 and inside the 0.2 to 1.2 slpm that the manual's addendum 3
  suggests, so the analyzer will probably read, slowly. It is not certain: the estimate assumes how the analyzer's
  own flow path behaves, and the used unit's options are not known. What is wrong is the lead. The one seller's
  page read for the named pump (PMP-24, $791.00) says "Usually ships in 6-8 weeks" (Dec 29), not 1 to 5 days. In
  my model a pump from stock, found necessary at the first purge, costs first tracks 4 working days; nobody would
  wait the 36 that the maker's pump would cost (`out/schedule.md`). **Smallest fix:** when the analyzer is
  unpacked, read whether it has the manual's flow meter and pump options (3FLM, 3PMP); a fitted pump closes the
  question. If it has none, read its flow at 5 to 10 mbar with the first inert gas on hand, and keep the sample
  line short (5 ft in place of 25 ft gives about a quarter more flow). Under about 0.2 L/min, choose a pump then
  (the gas audit's choice: the maker's at 6 to 8 weeks, or a small diaphragm pump from stock) and not at the first
  purge. **Who:** a student, with Sterling. **By:** Jan 8. The manual's lines and the seller's are in
  `out/sample-pump.md`.
- **Retry (Dec 29): the pump question is with the maker.** Sterling's comment on PR 294 of Dec 28 (23:52 UTC)
  says the analyzer's maker answered about the replacement sensor, the PMP-24 pump and a factory calibration. The
  lab's answers (target O2, sample pressure) are drafted and not sent. The maker's answer is not summarized
  there, because of a confidentiality notice, and is not here. Sending the drafted answers this week, with the
  look at the unpacked analyzer, is the cheapest way to learn before Jan 4 whether a pump is needed and how long
  the maker's takes. **Who:** Sterling. **By:** Dec 30.

### B19. The power check's thermocouples are made to order (should-fix; added in the third pass)

- **Place:** line 224 (two Omega TC-T-NPT-U-72 probes, $50 each, "lead 3-10 working days (row (assumed))", slack
  "6 working days") and line 223 (Gems 173931 flow sensor, $120, the same assumed lead), both row L9, both needed
  for "S2 full power"; `fast-track/README.md`, acceptance step 4: "output power against setpoint, with a
  calorimetric check". The plan's own files carry both as "estimate: not read".
- **What goes wrong:** these three instruments are the only measurement of the used laser's power: water flow times
  temperature rise across the beam dump, stepped from 50 to 400 W. On Dec 28 the maker's page gives the probe as
  "Units made to Order", "Lead Time: 4 weeks", at $98.78; Gems gives the sensor "Lead time: 20 days" at $204.54,
  without saying which kind of days: as calendar days it is in hand about Jan 28 (the reading the schedule model
  uses), as working days it ships about Feb 3 (the reading `out/lead-check.md` uses when it sets the lead beside the
  list's). Ordered Jan 4 the probes land about Feb 4. The laser's 30-day guarantee ends about Jan 27. So either full
  power waits for the probes (first tracks move 9 working days, to Feb 5, and the laser's power is first measured
  six working days after the guarantee ends), or the laser runs at a power nobody has measured. Ordered from the
  maker on a card on Dec 29, they would still land about Jan 28. The two lines also cost $182 more than the list
  has.
- **How I know:** the makers' pages, read through the lab's rig on Dec 28 at 23:09 and 23:17 UTC
  (`out/vendor-reads-c.csv`); simulated in `checks/schedule_model.py` (the "power check" what-ifs and the last
  column of the window table).
- **Second way:** Digi-Key's API, which now lists Omega's probes: maker's lead 4 weeks for the same part number.
  It also shows the way out: 3 in stock at Digi-Key on Dec 28 at $102.73, and 26 of the type K twin,
  TC-K-NPT-U-72, at the same price (`out/dk-powercheck-parts.jsonl`). The Gems sensor is at neither Digi-Key nor
  Mouser.
- **Smallest fix:** change line 224's vendor to Digi-Key and order while the three show; if they go, take the
  type K twin (the thermocouple board reads both types, and the check zeroes the two probes against each other
  with the beam off, so the type does not change its accuracy). For the flow, the list's own change (line 264)
  puts the dump on tap water to the drain: time a marked bucket at the drain hose, which is good to a few
  percent with no part at all. Keep the Gems sensor for logging if it is wanted, at its real price and lead, and
  do not let full power wait for it.
- **The same maker, one more line:** line 303, the bed's type K probe (KMTXL-062U-6): $80.22, not $45; one in
  stock at the maker on Dec 28 and "additional stock ships in 4 weeks"; none at Digi-Key. The list gives it 1 to
  2 working days, and PR 562 wants two more. Buy the one now or name a stocked 1/16 in. probe.
- **Who:** Sterling, on a card with the Digi-Key parts of B8, while Digi-Key shows three. **By:** Dec 30. If
  they do not go on that order, the list's maintainer changes line 224 by Jan 3.

### B20. The dates assume four students at 4 hours every class day (should-fix; added in the fourth pass)

- **Place:** `shop/break_plan.py` (`PEOPLE` and `TERM_DAYS`: "Winter semester from Jan 6: everyone has classes, so
  the plan assumes a class day (4 h) each, to confirm"); `shop/break-plan.md` ("From Jan 6 the plan gives each
  person 4 h a day around classes", with the question "Which days and hours can you be in?" still open);
  `shop/out/jan4-v2.md`'s dates rest on it. My own model in section 6 is more generous still: it gives every step
  16 person-hours a day whatever else is under way, and has the shop's pieces done in a fixed four days.
- **What goes wrong:** the work to first tracks is 163 person-hours at the design's expected hours: 62 in the
  shop (S1's, S2's and FT-0's pieces, with Xometry's five and the flat pieces bought) and 101 of assembly and
  checks. About 140 of them cannot start before the stock and the frame land on Jan 12 to 14, and four people at
  4 h give 144 person-hours in the nine working days from Jan 12 to Jan 25. Leveled against one pool of people,
  with the best order of work the check could find, first tracks is **Tue Jan 26**, one working day after the
  model's Jan 25 (Jan 27 if the checks on the used parts are taken first, which their return windows favor;
  section 6), and every working day from Jan 12 on is
  full. With three people it is Jan 28 (+3). With two it is **Fri Feb 5 (+9)**, and the first bars
  **Thu Mar 4 (+15)**. Shop hours at twice the estimate (first pieces by new machinists) cost four days with
  four people and move the bars seven. Nothing in the repo records an answer from any of the four on their
  hours in the term.
- **How I know:** simulated. `checks/people_check.py` levels each shop piece's CAM, machine and bench hours
  (`fab/out/hours.csv` as the Jan 4 plan routes them, dumped to `out/shop-hours.json`) and the eleven assembly
  steps against one pool of person-hours and the machines' 7 h a day, day by day, with this audit's arrival
  dates, and keeps the best of 126 orders of work; `out/people-check.md`. With no limit on people it gives
  Jan 22, so four people cost two working days against unlimited hands, one of them already inside the model's
  fixed shop days. The 2,000 sampled cases
  leveled the same way (`checks/people_mc.py`): with the buying fixed, two people in place of four cost about
  six working days of first tracks and fourteen of the bars.
- **Second way:** by hand: 163 h at 16 h a day is 10.2 full working days for four people and 20.4 for two; 20.4
  working days from Jan 4 end on Feb 2 with no waiting for anything. And the repo's other planner
  (`fab/out/plan.md`, with older routes) has FT-0's pieces done on working day 5.9 with three people, 8.7 with
  two and 17.3 with one.
- **Smallest fix:** ask each of the four for the hours they can give each week from Jan 6 to Feb 12, and put the
  answers in the plan in place of 4 h a day. If they come to less than about 12 person-hours a day, decide
  before the list goes in which pieces to buy rather than make: T3's pieces are 66 of the shop's 144 hours and
  set the first bars, and a bought piece has to be on the Jan 4 list (and under the cap, B9). Before any of
  T3's pieces is quoted, the Xometry manifest needs the fix the Dec 19 review asked for: it still pairs the flat
  study's model with the as-drawn drawing for MK-26 (the T3 bed's plates) and MK-29b
  (`analysis/outsourcing/xometry/fast_track_manifest.py`), the same mismatch that put the MK-05 order on hold.
- **A second estimate of the assembly hours (last pass):** the ablation study puts assembly and commissioning at
  134 h as drawn (90 h for its lean set), against the 101 h used here. That is inside the 73 to 158 h range my
  sampled cases draw from, and at four people it is about two working days.
- **The same people have to be signed off on the machines (last pass).** The shop's pieces are CNC work on
  three Haas machines. `shop/break-plan.md` plans "Haas sign-offs from Jan 6", asks two of the students "Which
  117 EB machines are you signed off on?" and the shop "Can a lab assistant sign [them] off on the Haas machines
  in the first week of classes?", and lists "machine sign-off and training time" under "Not modeled". The repo
  has no answer to either question. In my model, sign-offs done by Mon Jan 11 cost nothing, because the stock
  is not in before Jan 12; done on Fri Jan 15 they cost first tracks 3 working days, and on Jan 22 seven
  (`out/schedule.md`). Ask with the hours, and book the sign-offs for Jan 6 to 8.
- **Who:** Sterling asks; the four answer. **By:** Jan 4, because it changes what is ordered.

### B21. The bead blast of the substrate discs and the shop's gauges are on no list (should-fix; added in the last pass)

- **Place:** `shop/README.md` at `499a3a4`, "Not on the list, still needed: ... a bead-blast cabinet for MK-05's
  top faces; ... the measuring tools in `../../tooling-bom.csv` section K", and MK-05's route in
  `shop/out/routes.md` ("glass-bead the top face (a blast cabinet: not on the list)"); `fast-track/README.md`,
  "What the back-reflection study changed"; `shop/order-now.md` section 7, "Gauges for the shop's checks"; the
  list and the ledger (no line, no row).
- **What goes wrong:**
  - The design's rule since the back-reflection study (issue 451) is that the substrates are "glass-bead blasted
    evenly matte after facing": by the README's figures a faced disc returns 4 W into the fiber's core at 400 W
    (22 W in 1 % of spots), and a blasted one 0.05 W. The ten MK-05 discs for first tracks come from Xometry as
    machined (the ledger's row; the Dec 19 review's suggested reply to Xometry says "we will bead blast it
    ourselves"). No line buys a cabinet or beads. The shop's route sheet has the blast only as a hand step for
    discs made here, with the note "a blast cabinet: not on the list"; for the bought discs no step, date or
    name has it. And the repo records no answer from the 117 EB shop about a cabinet on campus, which the
    Dec 19 review asked for by Dec 23. The T3 plates and the Ø25 discs, made at BYU, need the same.
  - If it comes up only when FT-0 goes into the box, or at first tracks' readiness check, a cabinet ordered the
    next working day moves first tracks 4 working days in my model (2 to 5 working days to arrive, assumed).
    The other way it can come up is worse: the first melt pool is made on a bright disc.
  - The gauges the shop plan's gates call for are marked "buy" in `shop/order-now.md` and are on no list: a
    35-60 mm dial bore gauge for MK-03's Ø40 H7 bore ($436), go/no-go thread plug gauges for M3, M4 and M6
    ($163, $144, $113) and a roughness comparator plate ($128), $985 together. The M4 gauge read "Delivers in
    7-8 weeks" at McMaster on Dec 16, and the plan wants the thread gauges "from the first holes tapped in the
    shop (117 EB, from Jan 6)". The same file lists micrometers ($593) and telescoping gauges ($114) "only if
    117 EB has none", and `shop/README.md` notes that the 18-35 mm bore gauge for MK-29a's Ø25 bore "is not in
    the BOM". Conditional lines 9 and 10 (a force gauge and a 1 µm indicator) wait on the same unanswered
    question to the shop.
  - None of it is in the cap arithmetic of section 5: about $1,250 to $1,400 if the shop has neither a cabinet
    nor the gauges.
- **How I know:** measured: a search of the list, the ledger, the cap plan's files and the BOM's order rows for
  "blast", "bead", "bore gauge", "plug gauge" and "comparator" finds no line or row (the only hits are the shop
  plan's own notes and the Dec 19 review); the passages above read at `499a3a4`; simulated for the days
  (`checks/schedule_model.py`, the two "bead blast" what-ifs).
- **Second way:** the Dec 19 review reached the blast on its own ("The bead-blasted plate for the 50 W first
  shot may not exist ... no blast cabinet is on the list") and counted "a blast cabinet ($150-300) if none can
  be borrowed" among what the cap leaves out. For the gauges, `tooling-bom.csv` flags the same five "buy for
  this job" in a file written a month before `shop/order-now.md`'s table. For the price, search snippets on
  Dec 29 showed benchtop cabinets at $260 to $400 (five listings at three sellers; no seller's page read, no
  stock confirmed), above the review's estimate.
- **Smallest fix:** one message to the 117 EB shop lead this week: is there a blast cabinet with glass beads the
  lab may use, and does the shop have M3, M4 and M6 thread plug gauges, a bore gauge for 40 mm, a roughness
  comparator, a 1 µm indicator and a force gauge? What the answer leaves out goes on the Jan 4 list; the rows
  are in `out/jan4-changes-audit8.csv` as "ONLY IF". The other route for the discs: Xometry lists bead blast as
  a standard finish, and its order for them was still on hold on Dec 22, so the blast could be asked for there
  (a re-quote; whether Xometry's blast is the even matte face the study assumed is for the optics audit). Give
  the blasting a step and a name in the plan, before FT-0 goes into the box.
- **Who:** Sterling asks; the list's maintainer adds what is missing. **By:** the question by Dec 30; the lines
  by Jan 3.
- **Why should-fix and not more:** in this audit's topic it is a missing line and an unanswered question, a few
  hundred dollars to about $1,400 and up to four working days. Whether a melt pool on an unblasted disc can
  damage the used laser is the optics and laser audits' to rate (section 8).

### B12, B13 and B15 (later)

A second confirmation was asked only of the must-fix and should-fix findings; these three have one source each.

- **B12. Smaller lines.** **Place:** the lines named here and in section 3.3. **What goes wrong:** the ones that
  would stop an order: Fastenal 33163 (line 92) is a case of 13,000 for $2,892.50, not $44; MSC sells the wiring
  duct of line 176 only in multiples of 120 ($2,611.20) and the cover of line 175 in sixes; line 388 is a pack
  of 100 ties for $128 that ships in three weeks, for one tie; Digilent no longer sells direct (lines 165, 166:
  Digi-Key has both); Conrad (line 401) delivers within Europe only; LJ Device's web address (line 402) does not
  resolve; and all seven Brennan lines are 20 % above the list (+$215) and need an account to order. **How I
  know:** each vendor's page, read on Dec 28 (`out/line-check.csv`, one row a line). **Smallest fix:** the rows
  for these lines in `out/jan4-changes-audit8.csv`. **Who:** the list's maintainer. **By:** with the order,
  Jan 3.
- **B13. Sixty-six named vendors on one day.** **Place:** the list's summary (`shop/out/jan4.md`), which has
  every order placed on Jan 4. **What goes wrong:** at 12 vendor orders a day, in the list's own order, first
  tracks do not move but first coupons move 2 working days. **How I know:** calculated (`out/schedule.md`, the
  "office places" rows); the count of vendors is measured on the list. **Smallest fix:** send the first 12
  vendors of the list's order (stock, frame, cabinet, 15 V supplies) as their own request. **Who:** Sterling,
  with the office. **By:** Jan 4.
- **B15. Digi-Key credentials.** **Place:** `scripts/vendor_api.py` on `main`, with the id and secret stored for
  the job. **What goes wrong:** `scripts/vendor_api.py digikey` returns "Invalid clientId", so nobody can check
  a Digi-Key line the way the repo's instructions say. Mouser's key is fine. **How I know:** measured: the
  script's own error, and the same token request working once the two values are trimmed of what is not a
  letter or a digit (`checks/dk_mouser_read.py`, which read every Digi-Key price in this audit). **Smallest
  fix:** store the two values again, or trim them in the script. **Who:** Sterling (the stored values) or the
  script's maintainer. **By:** any time; before the next person checks the list.

## 3. The list, line by line

`out/line-check.csv` has one row for each of the 414 lines: what was read (price, stock, lead, whether the page
is the part the line describes), a second source where there is one, an automatic check, and a verdict.
`out/line-check.md` is its summary and prints every line that is not clean.

### 3.1 Summary

Of the 384 lines to buy, 315 were looked up on Dec 28 ($22,356 of the $25,571), and 281 of them gave a price
(12 pages could not be read at all, and 22 showed no price). The rest need a login, a quote or an upload, or
have no vendor (section 1).

| automatic check | lines | list value |
|---|---|---|
| read, and nothing wrong found: the right part, and the price within 10 % or $5 (stock was shown on about 130 of them; the others are sellers whose pages show no count, such as Bolt Depot and Speedy Metals). Seven of the 241 are no-vendor lines (23, 24, 207, 208, 261, 262, 313) whose part was found in stock at a distributor with no price compared; at the seller found on Dec 29, three of them cost 35 % to 87 % more than the list (section 3.9) | 241 | $16,095 |
| not read (cut pieces, no vendor, the gas supplier) | 69 | $3,215 |
| unclear (a stated substitute, a kit, or a page without the detail) | 26 | $2,759 |
| price moved by 10 % and $5 or more | 18 | $1,763 |
| no stock, backordered or made to order | 14 | $888 |
| no price shown (Swagelok and three others) | 10 | $665 |
| wrong part or pack | 6 | $186 |

My verdicts: keep 222; keep, not read 61; change 42; recheck 21; hold 13; keep at a new price 13; keep, price not
shown 8; decide 3; drop 1. Prices read against the list's, over the lines with both, come to a net +$853 (up
$934, down $82); $320 of that is on lines the open PRs cut, most of it the two-cylinder header.

### 3.2 Digi-Key and Mouser lines (read through the APIs)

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
line paid "about $41" on a Mean Well supply whose plan row was $153 (the ledger's row H2b): a little over a
quarter.

### 3.3 Other vendors

**No stock, backordered or made to order (14 lines whose first fault is stock; lines 246 and 385 are also at zero
and are counted under price).** The nine AutomationDirect lines of B2 (seven backordered to Jan 19-29, lines 123 and
124 back sooner), the power check's thermocouples (B19), and: line 97 (MSC O-ring for the gland's face seal:
backordered, no date; the size is a stock item elsewhere), line 153 (Woodcraft 10-24 inserts: ship Jan 8), line 360
(Ampco D-50 dustpan: sold out at the named seller), line 49 (filament: some colors out on the maker's Canadian
store; its US store was not read). Close calls: line 303 (the bed's probe: one in stock, B19); line 316 (SOLO
temperature controller) showed 2 available for a quantity of 2, down from 3 on Dec 19; the room O2 monitor's seller
showed "Limited Stock"; line 230 (Dwyer RMC-104 flowmeter) "1 to 2 weeks", on a row with 3 working days of float;
line 146 (pump clamp) "very low stock".

**Cannot be bought as written.**

| line | vendor | what the page says | the list has |
|---|---|---|---|
| 45 | Speedy Metals | no 20 x 20 in. plate; 12 in. wide only (B11) | $75, no part number |
| 92 | Fastenal 33163 | a case of 13,000 for $2,892.50; the small pack is another SKU, 100 for $22.25; EPDM, where the row wants FKM | $44 |
| 176 | MSC | multiples of 120 lengths: $2,611.20 | 2 lengths, $43.52 |
| 175 | MSC | multiples of 6: $31.50 | 2, $10.50 |
| 388 | MSC | pack of 100 ties, $128, ships in 3 weeks | one tie needed |
| 306, 305, 377 | Fastenal | a 1,500 ft spool of chain ($3,120), a case of 600 snaps ($1,596), a case of 12,500 pins; the chain is plain where the row wants zinc, the pin h8 and 10 mm where it wants m6 and 8 mm | 6 ft, 4 snaps, 4 pins |
| 160 | Fastenal 1133165 | a 1/4 in. washer, pack of 200; and sized for the Saginaw (B6) | |
| 165, 166 | Digilent | "delivered through our global distributor network": no direct sale. Digi-Key has the MCC 128 (520) and MCC 134 (257) at the list's prices | vendor Digilent |
| 401 | Conrad | "delivery within Europe"; priced in euros a meter | $0.45 |
| 402 | LJ Device | the web address does not resolve | $6 |
| 278 | Bolt Depot 3882 | a slotted round-head wood screw | a pan head |
| 232, 233, 241, 323-326 | Brennan | every price 20 % above the list (+$215 in all); a visitor can only "add to quote"; orders need an account and a $25 minimum | $1,073 |
| 374 | Amazon | the listing opens on the 200 mm variation; PR 562 needs the 250 mm one | 200 mm |

**Prices that moved (the larger ones).** Lines 224, 223 and 303, the Omega probes and the Gems sensor: $98.78,
$204.54 and $80.22 against $50, $120 and $45 (+$217 in all; B19). Line 36, Speedy 2 x 4 in. flat: $8.71 an inch, not
$3.48 (+$52), and Speedy's short cuts can cost up to half again over the per-inch price. Line 202, the loop's
flowmeter, McMaster 4350K47: $149.33, not $90. Line 147, the loop's relief valve: $71.69, not $48.97. Line 113, the
Macor rod: $76.56, not $68.59. Lines 332 and 333, the header and its valve at another seller: $467.93 and $112.40
against estimates of $200 and $60 (held, B5). Down: line 328, the CB75 check valve, $58.29 on special against
$81.61; line 385.

**Vendors that checked out clean.** 80/20 (17 lines: every price matches; cut-to-length ships in 2-5 working days,
7-10 with the end taps of lines 2 and 3; it sells direct by card). McMaster (17 of 19 match; "delivers tomorrow").
Bolt Depot (55 lines: every price matches). Speedy Metals (13 of 14 per-inch prices match; 2-3 business days).
AutomationDirect (46 lines to buy: every price but one matches; 9 out of stock, B2). Thorlabs (the eyewear: 140 in US
stock at the list's price). Procon pump, motor, flow switch and strainer (match, in stock).

**Closed around the order day.** AutomationDirect Dec 31 to Jan 1; Bolt Depot from noon Dec 31 (orders ship
Jan 2); MSC Jan 1; one small vendor Dec 30 to Jan 3; the Unistrut seller Dec 25 to Jan 2. None is closed on Jan 4.

### 3.4 Lines that wait on something being unpacked

The laser's rear panel (lines 22, 263 and the USB-serial cable), the head's water fittings (line 126's
push-to-connects, "measure on arrival"), the collimator's beam size (line 19) and the Wiegmann box (B6). The
laser, head and box were due Dec 28-30; one hour with calipers and a camera settles all of them before Jan 4.

### 3.5 The line check along the path

From `out/path-lines.md`: the lines to buy grouped by the step the list says needs them.

| needed for | lines | amount | read and clean | lines to fix before ordering |
|---|---|---|---|---|
| S1 frame | 40 | $2,298 | 35 | 102 (bench: decide), 173 |
| cabinet rails and wiring | 52 | $3,534 | 42 | 123, 124, 165, 166, 175, 176, 185, 189, 192, 193, 194 |
| S1 optics and checks | 16 | $1,103 | 9 | 22, 23, 24, 27 |
| 117 EB's stock | 59 | $1,553 | 50 | 45, 49, 92, 97 |
| flat pieces bought outside | 14 | $1,228 | 0 (quotes, not read) | 119 |
| cooling loop | 14 | $2,685 | 7 | 156, 157 |
| S2 box and interlocks | 24 | $1,324 | 19 | 246, 249, 252, 254, 255, 260 |
| S2 full power | 23 | $2,179 | 13 | 223, 224, 227 |
| gas panel | 21 | $1,369 | 10 | 278 |
| FT-0 in the box | 19 | $1,050 | 8 | 91, 240, 303 |
| FT-0 purge and heat | 21 | $2,429 | 11 | 243, 306, 317 |
| FT-0 first tracks | 15 | $2,041 | 13 | 360, 398 |
| FT-1's parts (the T3 bed's are in this group) | 66 | $2,776 | 24 | 322, 329-333, 344, 374, 375, 377, 379, 384, 385, 388, 389, 401, 402 |

"Read and clean" here counts a no-vendor line as clean when its part was found in stock at a distributor: four
of the nine in the S1 optics row are such lines (23, 24, 207, 208), and ten of that row's 16 lines name no
vendor at all (B10).

The frame and the shop stock, which set the dates, are the cleanest groups. The steps with the most to fix are
the cabinet's wiring, the interlock station and FT-1's own parts.

### 3.6 The list against the BOM and the ledger (third pass)

From `out/list-vs-bom.md` (`checks/list_vs_bom.py`); measured on the files, nothing read from a vendor.

- **Price labels:** 52 lines to buy ($2,671) say "vendor" where the BOM says estimate or not read (B9). They
  include lines 223, 224 and 303, which is how a four-week part came to carry a "3-10 working days" lead.
- **Quantities and prices:** of the 341 lines that name a BOM line, 12 catalog lines differ from it. Five are
  reviewers' changes and one is a deliberate cut (one 1/2 in. plate, not three, since most of its pieces are
  bought as cut pieces). Line 36 has $3.48 an inch where the BOM has $8.71, which is also what the vendor's page
  says. Line 162's $35.79 is right and the BOM's $15.84 is stale.
- **Already bought:** no line to buy carries a BOM or add number that the ledger has as bought, and no bought
  item's part number is on a line to buy. (The Saginaw box, the 15 V pair and the board, which the ledger has as
  backordered or pending, are B6 and B8.)
- **Duplicates:** no vendor and part number appears on two lines to buy.
- **Small orders:** of the 66 named vendors, 35 have a single line, and 15 have a whole order under $50 (11 of
  them under $25, $130 in all). For most of those the shipping will cost more than the part, and each is one
  more order for the office (B13). Moving them to a vendor already on the list would cut both.
- **Rebuilt from its own inputs (fourth pass).** `checks/merge_test.py` runs the list's builder, unchanged, in a
  temporary copy of the branch (`out/merge-test.md`). The committed list was built on Dec 19, and the ledger and the
  cap plan's rows were updated on Dec 22, so a rebuild today is not the committed list: 413 lines, 385 of them to
  buy ($26,124), against 414, 384 and $25,571. The rebuild loses the two conditional lines for parts the ledger now
  has as bought (C3's input board and RS-485 adapter). And it gains the scan controller board as a line to buy: rev
  A, from the canceled order's files, $553, at priority 4. Whoever rebuilds the list to merge any change file will
  therefore get the old board on it at the lowest priority; that line has to become round 6 at priority 1 (B8). New:
  a search of the earlier reviews found no mention of it.
- **How this audit's change file merges (fourth pass).** The same script puts `out/jan4-changes-audit8.csv` in the
  copy as a fourth reviewer's file and runs the builder again. All 154 rows are read without an error. 96 change the
  line they name, 31 are adds and become new lines as meant, 8 are conditional adds (the O2 sensor and the sample
  pump of B18 and the six tool rows of B21) that become new conditional lines outside the total, and 19 name a line
  the builder does not take as a target (a line another reviewer's file added, an alternative, or a line no longer
  on the rebuilt list), so it adds them beside the old line. Those 19 need a hand edit; `out/merge-test.md` lists
  them. The builder files every conditional add as C4; the tool rows ask for C1.

### 3.7 The list's leads against the leads the pages showed (third pass)

From `out/lead-check.md` (`checks/lead_check.py`): the lead in each line's note against the lead text read from
its vendor on Dec 28, for every line where the page gave one. Fifteen lines showed a lead longer than the list's
high lead. Seven are late for their step on the list's own dates: the 14/3 cord and two ferrule lines of the cabinet
(B2), the power check's thermocouples and flow sensor and the bed's probe (B19), and line 379, ten 3/32 in.
stainless blind rivets that Fastenal "ships from the manufacturer within 63 days" where the list has 2 to 5
working days (a stock item elsewhere; B12). The safety contactors land exactly on their slack on the list's own
dates (B2); in my model, which needs them sooner, they are 5 working days late (section 6). The other
seven are inside their slack. A page with no lead text is not in this count: for 80/20, McMaster, Bolt Depot and
Speedy Metals the list's lead is the vendor's general statement, not a line's.

### 3.8 Can the office place each line as written? (fourth pass)

From `out/orderable.md` (`checks/orderable.py`): each of the 384 lines to buy, counted once under the first thing
that would stop the office from placing it from the list alone.

| | lines | list value |
|---|---:|---:|
| can be placed as written | 233 | $13,419 (52 %) |
| held, to be decided or dropped by a note or decision in the repo (B5, B6, B14, B16) | 17 | $4,385 |
| the vendor named does not sell that way: a maker, an unnamed distributor, an account or a quote (Brennan 7 lines, Swagelok 7, IDEC 4, Digilent 2, the gas supplier, nine more lines) | 30 | $3,165 |
| a cut or made piece: a file to upload and a quote to accept first (SendCutSend 22, OSH Cut 9) | 31 | $1,322 |
| no vendor on the line (B10; the 39 less line 322, which is counted with the held lines) | 38 | $1,093 |
| not in stock, backordered or made to order on Dec 28 (B2, B19 and section 3.3; B1's key switch and E-stop are in the row for vendors above, and its box in the last row below) | 14 | $888 |
| another change this audit asks for (a PR's replacement, a wrong number, a new seller) | 14 | $1,062 |
| no part number, the wrong part, or a pack many times the need (B12) | 7 | $237 |
| **needs something first** | **151** | **$12,152 (48 %)** |

The 17 held lines of this table are not B5's seventeen: this table counts each line once under its first
stop, so it has the window (227), the second latch (255) and two of the piston stage's cut pieces (344, 389)
among the held, and puts four of B5's lines (173, 243, 246, 398) under other rows.

Half the list by value can go to the office as it stands. The other half is 151 lines that each need a person
to do something first, and most of that is small work nobody has been given: choose a seller for 38 lines, name
the distributor for 30, prepare 31 cut-piece carts. If the list goes in unchanged, those lines come back from
the office one at a time during the first week of the term (B13), which is when the path has no float.

### 3.9 A seller for each line with no vendor (fourth pass)

From `out/no-vendor-sellers.md`. A helper looked on Dec 29 (00:02 to 00:24 UTC) for one in-stock part at a named
US seller for each of the 39 lines to buy that say "(vendor to choose)" and for the conditional line 9: Digi-Key
and Mouser through their APIs, the rest from the sellers' pages or, for eight rows, search snippets (six of
them marked weak). Its table is `out/no-vendor-sellers.csv` and its
notes `out/vendor-notes-d.md`; `checks/no_vendor_sellers.py` recounts the table against the list.

| what was read | lines | on the list | at the seller |
|---|---:|---:|---:|
| in stock at a named seller, price read (21 at Digi-Key, one each at Mouser, AutomationDirect and TEquipment) | 24 | $482 | $805 |
| in stock at McMaster-Carr, which shows no price without a login (lines 28, 105, 106, 321) | 4 | $115 | not read |
| a seller named, stock not read (lines 9, 155, 222, 265, 283, 290, 322) | 7 | $188 | $234 |
| a kit with no part numbers, one item priced (lines 126, 264) | 2 | $210 | - |
| nothing to name yet (lines 154, 229, 288) | 3 | $132 | - |

- **Price.** The 31 lines priced whole come to $1,038 against $670 on the list, 1.55 times. About half of the
  $369 is price: the SSR heat sinks (line 313: $56.13 each, not $30, the same at Mouser), the XY2-100 cable
  (line 26), the dump's flow switch (line 210: $100.58, not $60), the heater plate's thermocouple (line 290:
  $80.22, not $45) and the D-sub hoods (lines 207 and 208). The other half is the smallest pack the seller found
  offers: 1,500 ft of lacing tape where a small roll is wanted (line 289: $74, not $15), 25 ft of PTFE wire for
  7 ft (line 292: $65, not $6), 100 ft of sleeving and of tube (lines 312, 209) and six rolls of paper (line
  265). A different seller could avoid most of that half.
- **The five priority-1 lines for S1.** The plug (line 23), the diodes (24) and the DB-25 connectors (27) are in
  stock at Digi-Key, $11 together. The cable (26) and the pipe (28) are in B10.
- **Lines that wait on something nobody has seen.** The D-sub genders (line 206), the M12 plugs' coding (221),
  the DA-15 and BNC lead (263), the laser's water thread (154) and the sink's faucet thread (264) wait on the
  laser and the room. For the D-subs, three of each gender is $8 and removes the wait. Line 229's six screws
  have no size, and Dwyer's instructions say the flowmeter comes with its mounting hardware, so the line may
  not be needed.
- **Line 288, the box's passive pressure relief** (opens below 20 mbar, passes 119 L/min). No catalog part was
  found that does both: the low-pressure relief vents found are 1/8 NPT. PR 506 drops the line. Passed on in
  section 8.
- **Marketplace items.** Two of the sellers (the cable of line 26 and the PTFE wire of line 292) are Digi-Key
  Marketplace listings, which ship from the maker and showed no ship date.
- **Checked a second way.** I re-read 13 of its API reads myself at 00:26 UTC, across 13 of its 22 API rows: every
  price and stock figure matched. I corrected one row (line 290, where the helper carried the list's $45; my own Dec
  28 read of the same probe for line 303 was $80.22 with one in stock, so a second probe is four weeks out) and
  three references to other lines that were one low.

`out/jan4-changes-audit8.csv` now has a row for each of the 33 lines that have a seller and are not held: 30
new rows, and the rows it already had for lines 23, 24 and 27, which now carry the seller's part.

## 4. What is missing from the list

| missing | why it is needed | about | source |
|---|---|---|---|
| build powder, 10 kg AlSi10Mg, and its hazmat freight | first tracks | $930 ($830 on the seller's page Dec 28, in US stock; shipping priced at checkout) | PR 517 |
| round 6 scan controller boards | S1's scanner checks | $580 | PR 653; the ledger's row A30 |
| the head's ±15 V supply as a firm line | the head's power | $75, or $327 for a linear unit | line 11 is conditional; PR 653's review, S9 |
| two Pico 2 boards and a USB lead | the heartbeat adapter (the system review's S1: "the heartbeat adapter isn't on any order") and the board's bench list | $15 to $20 | PR 653's review; 17,785 in stock at Digi-Key |
| USB to RS-232 cable for the laser | the Pi's serial link to the laser | $27 | PR 506 (A48); 631 in stock |
| a powered USB hub | six USB serial devices on the Pi's four ports | about $30 | PR 653's review (P4) |
| the percent-range O2 sensor, or a decision to run without it | the purge (B18) | $554 | PR 653's review, S8 |
| the trace analyzer's sample pump, if the box's 5 to 10 mbar cannot push the sample | the purge's trace reading (B18) | $791 at the one seller read, "Usually ships in 6-8 weeks" (Dec 29); a stock diaphragm pump not priced | `budget-35k/decisions.csv` G8 ("only if", "1-5 days"); `out/sample-pump.md` |
| 18-core station cable, terminal blocks, START button, key switch and box that are in stock, third door switch | the interlock station | about $570 (about $80 more than the lines they replace) | PR 506 |
| a PERMIT RESET button and its optocoupler, resistor and diode | the station (the system review's S4) | about $30 | PR 653's review (P5) |
| flow-cap orifice, 40 psig relief, box pressure gauge and tap, purge branch | the gas panel | about $195 | PR 506 |
| F1 heater-bus breaker and its 10 AWG lead | the bed heat | $44 | PR 500 |
| chiller hookup fittings | the cooling loop | $65 | PR 500 |
| tall Ø40 module's seals, plugs, hopper, guard | FT-1's module | about $265 | PR 562 |
| an anemometer, borrowed | the T3 bed's 86 L/min checks ("none is in the BOM") | none | `budget-35k/t3.md` |
| a two-channel oscilloscope and a current-limited bench supply, if the lab still has neither | the board's bench list | not priced | PR 653's review (B-7) |
| black anodizing of the camera and light port blocks (MK-19b, MK-21a), by an outside finisher | stray light at the monitoring ports; the plan counts the blocks done without it and asks "Is it OK to anodize MK-19b and MK-21a after first tracks?" | not priced, no finisher named (`shop/README.md`: "not on the list") | `shop/break-plan.md` |
| a ferrule crimping tool, if the lab has none | the cabinet's wiring (lines 189 to 192 buy four sizes of wire ferrules) | $25 to $40 | no file says the lab owns one |
| a glass-bead blast of the substrate discs' top faces: a cabinet with beads that can be borrowed, one bought, or the finish bought from Xometry | the first melt pool (back reflection into the fiber) | $260 to $400 for a benchtop cabinet by search snippets; nothing if one can be borrowed | `shop/README.md` ("not on the list, still needed"); the Dec 19 review; B21 |
| the shop's gauges: M3, M4 and M6 thread plug gauges, a 35-60 mm bore gauge, a roughness comparator plate, if 117 EB has none | the gates on the tapped holes, on MK-03's bore and on the seal faces | $985 (McMaster, read Dec 16 by the plan; the M4 gauge 7 to 8 weeks) | `shop/order-now.md` section 7 ("buy"); B21 |
| a way to take the bars off the plate, finish them and pull them (a saw or wire EDM, a test frame with grips for sub-size bars, an extensometer) | the first tensile bars as a test result: the schedule in section 6 ends on the day the bars are printed | not priced; most likely borrowed | no list line or schedule row names it, and `budget-35k/t3.md` and the shop's plans do not mention it |
| a line for shipping, tax and tariffs | the cap | $870 to $1,740 | section 5 |
| dates and answers from people | the path | none | section 6 |

Sterling's "not bought" items: the eyewear is on the list (line 212, three Thorlabs LG1, 140 in stock on Dec 28);
the two 15 V supplies are on it only as a conditional line (B8); the chiller is on it twice with the choice open
(B5, B9); the 80/20 frame is on it (lines 74-88), and 80/20's processing time is the frame's whole lead; the laser
cord is on it and on hold (B7).

## 5. The total against the $35,000 cap

From `out/budget.md` (`checks/budget_check.py`, with `checks/merge_estimate.py` for the open PRs):

| | amount | running total |
|---|---|---|
| paid or due on delivery through Dec 22 (rounded) | $8,500 | $8,500 |
| the Wiegmann box, ordered Dec 23 (public listings, estimate) | $850 | $9,350 |
| the Jan 4 list's 384 lines to buy | $25,571 | $34,921 |
| two HDR-150-15 supplies | $75 | $34,997 |
| round 6 boards (estimate) | $580 | $35,577 |
| **the plan as the list has it** | | **$35,577: over by about $600** |
| build powder and hazmat freight | $930 | $36,507 |
| the open PRs' buys with no line on the list, "now" or "soon" (35 lines; the board is the row above) | $1,506 | $38,013 |
| prices as read on Dec 28, net, on the lines that stay | $532 | $38,545 |
| the no-vendor lines at the price of the seller found for each on Dec 29, net (the 29 lines that stay; fourth pass) | $358 | $38,903 |
| **with what the machine needs and the list lacks** | | **$38,903: over by about $3,900** |
| shipping, tax and tariffs on what is left to buy (3 % to 6 %, estimate) | $870 to $1,740 | over by $4,800 to $5,600 |

The list adds up: its 384 lines come to $25,571.41 against the file's own $25,571.46. No vendor's lines pass the
P-card's $3,500 limit (the largest is AutomationDirect at $2,920), so no purchase order is needed.

Shipping, tax and tariffs are in no row. The three catalog orders of Dec 18 that can be compared came to 7 %,
10 % and 31 % over their plan rows. Many of the list's vendors ship free above a threshold, so I used 3 % to 6 %.
A second way, by counting orders (`checks/shipping_estimate.py`, `out/shipping-estimate.md`; the charge per
parcel is assumed, no checkout was opened): 44 small parcels at $9 to $15, 14 heavy or long ones (the frame, the
metal stock, the cylinders) at $25 to $60 and the bench's freight come to $900 to $1,800, or 3.5 % to 7 %. The
same count shows where shipping is wasted: 23 of the orders are under $100 and carry $974 of goods between them,
and their shipping would be $200 to $350. Moving those lines to vendors already on the list saves most of that
and 23 orders for the office (B13).
Tax depends on who pays: orders placed by the office are exempt, and card and marketplace buys pay 7.45 %
(`budget-35k/README.md`). Every dollar moved from the Jan 4 request to a card this week therefore costs 7 cents
more where the vendor collects tax: about $320 if the shop stock, the flat pieces and the frame's group without
the bench (about $4,300 of the list) went that way.

Cuts that a file in the repo has already decided, none applied to the list:

| cut | saves | running total before shipping, tax and tariffs |
|---|---|---|
| the 28 list lines the open PRs replace, drop or move to later: the CB 154 bench in place of line 102 ($769), the two-cylinder header ($480), the IDEC parts PR 506 replaces, the piston stage's cut pieces, the carton buys, the cabinet's pack sizes | $2,937 | $35,966 |
| quantity changes in the same PRs: one argon cylinder, one plug lockout, 3 in. of bar | $239 | $35,727 |
| CW-5200 chiller in place of the CW-6000 (the list's own alternative, line 14; it comes with a condition, in the table below) | $798 | $34,929 |
| second Saginaw latch | $28 | $34,901 |
| **all of them** | **$4,002** | **$34,901: under by about $100** |

With shipping, tax and tariffs on what is then left to buy, that is $35,650 to $36,400: **over by about $650 to
$1,400.** The ablation study (PR 564) offers four more cuts, $478 in all (eight of the ten 80/20 supports of line
74, the exhaust check valve and its two fittings, aluminum for the Macor standoffs, some screws); with those the
range is $150 to $900 over. One of the four should not be taken for first tracks (corrected in the last pass): the
study drops the check valve ($183) only "once the door seam passes a leak test", and without it the box sits at the
exhaust's pressure and not at +5 to +10 mbar, which is what pushes the trace analyzer's sample (B18). Without that
cut the four are $295 and the range is $350 to $1,100 over. Leaving the Gems flow sensor for later (B19) would take
off another $205, and buying the no-vendor lines' tape, wire, sleeving, tube and paper in smaller packs from another
seller up to $180 (section 3.9).

In no total above:

| item | about |
|---|---|
| a linear ±15 V supply in place of the HDR pair (B8) | +$250 |
| the percent-range O2 sensor (B18) | +$554 |
| the trace analyzer's sample pump, if the bench check says it is needed (B18) | +$791 for the maker's |
| Pico boards, USB lead, hub and RESET button parts (section 4; its RS-232 cable is already in the open PRs' row) | about +$75 |
| the in-stock ferrules at Digi-Key if 500 of each are bought as the list's packs hold (100 of each cost $9 less than the list); the signal tower with a buzzer if the listed one slips (B2) | +$61; +$47 |
| the bench, if no free one is found (it is $769 of the cuts above) | +$769 |
| a blast cabinet and the shop's gauges, if 117 EB has neither (B21) | +$1,250 to $1,400 |
| the CW-6000 after all, if the CW-5200 passes 24 °C in its 30-minute log at S2's first full-power run (the condition on list line 14; the Dec 19 review) | about +$1,650 with freight, and 7 to 9 working days |
| a used stage that fails after its return window, or whose import fee is not paid when asked (the Dec 19 review) | about $1,500 lost; a new stage is about $3,000 |
| duties on the used stage above the ledger's figure, and on its supply and cable (the Dec 19 review's estimate) | about +$70 to $110 |
| the vacuum, if the lab's fails its nameplate check (B9) | +$3,190 |
| a curtain or a barrier, or a lit sign, if the Laser Safety Officer does not accept the closed box as Class 1 (the assumptions audit; B17) | +$2,000 to $4,500; +$500 |
| the eyewash, first-aid and bump-test kits the cap plan puts off, if EHS asks for them (the assumptions audit, EHS-32) | +$1,131 |
| a V-coated cover slide in place of the uncoated one on line 228, if the optics audit wants the slide its analyses assumed (the assumptions audit, LAS-10) | +$200 to $400 (its estimate) |
| an isolator, if IPG says the laser has no back-reflection protection (the assumptions audit, LAS-18) | $5,000 to $15,000 (its estimate) |
| the three other owned items with a check (extinguisher, respirators, powder cabinet) | up to +$1,716 |
| either cancellation failing (section 1) | +$600 or +$700 |
| the estimates nobody has read (section 3.6): 32 lines, about $2,300; the 44 that could be read ran 60 % over | not known |
| Facilities' circuit (about $1,000 by the Dec 19 review) | whether it counts toward the cap is Sterling's call |

So the plan fits only with every decided cut taken and nothing in this last table going wrong; any one of the
larger rows puts it over.

## 6. The critical path

From `out/schedule.md`. The base case places everything on Mon Jan 4, uses the middle of each lead, 16
person-hours a day on assembly, and the approval dates the repo assumes. Working days leave out BYU's holidays:
Dec 24 and 25, Dec 31, Jan 1, Mon Jan 18 and Mon Feb 15.

| | base | low | high | the repo's own middle case |
|---|---|---|---|---|
| first tracks | Mon Jan 25 | Wed Jan 20 | Mon Feb 1 | Thu Jan 28 |
| first coupons | Wed Feb 3 | Wed Jan 27 | Tue Feb 16 | Mon Feb 8 |
| first tensile bars | Wed Feb 10 | Fri Jan 29 | Mon Mar 1 | not given |

My model and the repo's agree within three working days, built separately. The gap has two known parts. The
base has every order with its vendor on Mon Jan 4, which needs the corrected list approved in ME Orders before
the office opens that day; the list's own notes say "if placed Jan 5" (approved on the 4th, placed a day later),
which is one working day on every date. And the base does not make the shop and the assembly share people
(B20, and the last subsection), which is one more. With both, my model gives first tracks Wed Jan 27 and first
coupons Fri Feb 5, each one working day ahead of the repo's middle case. So approving the corrected list by
Sun Jan 3 is itself worth a working day.

**If nothing changes before Jan 4** (the station's parts caught and re-ordered a week late, the contactors on Jan
29, the power check's thermocouples on Feb 4, the powder found missing at the readiness check, Facilities on Jan 25,
the office placing 12 vendor orders a day): first tracks **Tue Feb 16**, first bars **Tue Mar 2**. Approvals
arriving on Feb 1 would not add to that. **With the swaps made, the powder on the list and the offices answering by
the dates the plan assumes** (the base case above, which is what the five actions at the end of this section buy):
first tracks **Mon Jan 25**, 15 working days sooner, or Jan 26 to 27 once the shop and the assembly share four
people (13 to 14). **With the card orders of this week as well** (stock, flat pieces, frame, cabinet, supplies,
cables, round 6; they are not among the five, because people then set the date): first tracks **Thu Jan 21** in the
single-date model, 17 working days sooner (Jan 22 once four people share the work), and first bars **Mon Feb 8**.
(Third pass: the first full report had Feb 9 and Feb 23 for the do-nothing case; the thermocouples of B19 add the
rest.)

**The chain that sets first tracks:** shop stock ordered Jan 4, in Jan 12; S1's shop pieces done Jan 19; S1
optics Jan 19; box and interlocks Jan 20; FT-0 in the box Jan 21; purge and heat Jan 22; first tracks Jan 25.

**The chain that sets the tensile bars:** the same stock; FT-1's shop pieces (Jan 25); the T3 bed's own pieces
(Feb 5; `t3.md` gives 37 to 83 shop hours, "with FT-1's own pieces ahead of them"); then three working days for
the bed swap, the 86 L/min checks and the first build. First coupons do not gate the bars in the base case; the
shop does. The T3 bed's purchases: its well block is bought (due Jan 4-8); the 86 L/min regulator and flowmeter
are on the list (the flowmeter at "1 to 2 weeks", 3 working days of float against first tracks, more against the
bars); its stock, hopper pieces and cartridges are in the FT-1 group of section 3.5; the anemometer is to be
borrowed; one bar at a time runs on one cylinder (B14).

Float before first tracks moves:

| input | float (working days) |
|---|---|
| shop stock (Speedy Metals, Bolt Depot, MSC, McMaster) | 0 |
| round 6's order date | 1 |
| 80/20 frame, Unistrut | 1 |
| workbench | 2 |
| 86 L/min regulator and flowmeter | 3 |
| flat pieces, Pi node, anchors | 4 |
| Facilities' 208 V receptacle (assumed Jan 11) | 5 |
| interlock station and safety relay; gas panel fittings; Xometry's five pieces coming off hold | 5 |
| argon cylinder; the cooling loop; cabinet parts from Digi-Key; the head's supplies and cables | 6 |
| Laser Safety Officer: power (assumed Jan 13); EHS's powder review (assumed Jan 14) | 6 |
| Laser Safety Officer: guide beam (assumed Jan 11) | 7 |
| chamber window | 8 |
| build powder | 9 |
| bed heat (controllers, contactors) | 10 |

These are floats on the list's own leads. Three inputs are already known to miss them: the interlock station's
parts (B1), the safety contactors (B2: 5 working days past their float) and the power check's instruments (B19:
6 working days of float on the list's lead, 9 working days late at the maker's).

**Approvals, checks and outside answers on the path:**

| approval or answer | needed for | assumed | float | state on Dec 28 |
|---|---|---|---|---|
| ME Orders approval of the corrected list | every office order | in time for Jan 4 | 0: each day costs a day | the list asked for Dec 23; no record |
| Facilities: 208 V receptacle (and the chiller's circuit) | S1 optics, laser on | Jan 11 | 5 | work order in since Dec 17-18; no date (B7) |
| Laser Safety Officer: guide-beam work | S1 checks | Jan 11 | 7 | request not sent; the numbers sheet is on hold (B17) |
| Laser Safety Officer: registration and procedure | full power | Jan 13 | 6 | the same |
| EHS: powder work | first tracks | Jan 14 | 6 | request not sent (B17) |
| EHS, and the Fire Marshal's office through it: whether the machine needs a UL 2011 field evaluation, a hot-work permit or a full dust hazard analysis | any powder work | "not required" | none if the answer is no; weeks if yes | in the drafted request, which is not sent; the Fire Marshal's office has no contact on record (B17) |
| Laser Safety Officer: that the closed box is Class 1 with no barrier | first light | accepted | none if accepted; a barrier is 4.6 weeks | not put to the officer (B17) |
| Laser Safety Officer: a day to witness S2's chain test and power ramp | full power | - | - | no day booked (B17) |
| EHS: where 22 lb of powder may be kept and delivered | the powder order | before ordering | - | not asked (B4) |
| industrial hygienist: a third cylinder in the booth | the purge; the O2 analyzer's test | not in the plan | 6 | not asked on record (B14) |
| industrial hygienist: a fourth cylinder, manifolded | three-bar builds | by Jan 25 | - | not asked on record (B14) |
| the vacuum's nameplate and its maker's written OK | powder work; $3,190 | passes | - | no record (B9) |
| Edmund: ship date for #29-606 | the window choice | by Jan 4 | 8 | not asked on record (B16). Retry: asked by Dec 28, auto-reply only (Sterling's Dec 28 comment on PR 294); #29-608, in stock, removes the wait |
| Boss Laser: which CW-6000 it ships | the chiller choice | before ordering | 6 | no answer on record (B5) |
| Xometry: the question on MK-05's countersinks | the window stack and Ø40 bed | off hold Jan 4 | 5 | on hold since Dec 20 in the ledger |
| the board's bench gate | S1 checks | Jan 20 | 0 to 1 | round 6 not ordered (B8) |
| the four students: hours they can give each week, Jan 6 to Feb 12 | every step and every shop piece | four people at 4 h each class day | none: three people in place of four cost 1 to 2 working days of first tracks, two in place of four 6 or more | the plan's own "to confirm"; no answer on record (B20) |
| 117 EB: the students signed off on the Haas machines | every shop piece | "in the first week of classes" (the plan's question to the shop) | 0 to Jan 11; a day for each working day after | no answer on record; "not modeled" by the plan (B20) |
| the laser's seller: the guarantee counted from first power-up, or extended | the power check | not in the plan | - | not asked on record (B7) |
| the 117 EB shop lead: a blast cabinet with glass beads; thread, bore and roughness gauges | the substrate discs before FT-0; the shop's gates | not in the plan (the Dec 19 review asked for Dec 23) | - | no answer on record (B21) |

**Work on the path that no schedule counts (last pass).** The Dec 19 review gave dates to several pieces of work
that full power and first tracks need. Since Dec 19 the branch's files have changed only for the scan controller,
the ledger and one photo, so none of this work has a record of being done or started, and neither the shop's
62 hours, the list's dates nor my network contains it:

| work | needed for | the review's date | state at `499a3a4` |
|---|---|---|---|
| a stand for the Kentek beam dump (and a lens holder if the parked beam is picked): to draw, then to make | S2 full power | drawn by Jan 6 | no Kentek part in `cad/`; in no route, hours table or list |
| which S2 setup stands (circling or parked beam), and S2's procedure revised for it and sent to the Laser Safety Officer | S2 full power; the review allows 2 to 3 weeks for the officer's reading | Dec 30 | no record; `day0/README.md`: nothing sent (B17) |
| the control program's S2 mode for that setup | S2 full power | Jan 11 | `control/ftctl/config.py` still has the replaced EKSMA dump's field; no `dump_fitted` flag anywhere in `control/` |
| port plate S: an owner and a drawing | FT-0 in the box | Dec 28 | no drawing (B5) |
| the head's tilted mount (1.5°); until it is fitted, the rule that keeps tracks 30 mm from the lens axis | FT-0's first track | by FT-0 in the box | the mount is not drawn; the rule is written (`process/README.md`, "Until the head is tilted"; an earlier wording here said it was not); MK-02d and MK-02e are on the list as drawn |
| a blasted disc | FT-0's first melt pool | Dec 23, for the question to the shop | B21 |
| IPG's answer on back-reflection protection for this laser's serial number | FT-0's first melt pool | sent the day the label is read | "not sent" by the review; the laser was due Dec 28 |
| scan programs that pass the controller's rules (the system review's F13: the committed programs are refused, and a build on this path ends after a few layers) | first coupons and the bars | open on Dec 25 | not checked at PR 294's head; PR 556 has the early check, not the programs |
| the head's bench test written for an unarmed board, and somebody to run the board's bench list (the system review's A8 and B-1 to B-7) | the head's return window | before the board lands | nobody named (B8) |

Read in the review's tables and "What to do" lists (`shop/rubber-duck-dec18.md`, sections 2 to 4) and checked
against the branch's files and its commit log since Dec 19. Not checked: whether PRs 505 and 508 carry any of it.
The substance belongs to the laser, optics and controls audits (section 8). The point for the schedule is that S2
and first tracks have predecessors with dates before Jan 11 that nobody's hours include; with four people already
full from Jan 12 (B20), a stand or a mount that still has to be drawn and made is a day or more each.

**Return and guarantee windows against the first real test of each used part:**

| window | closes | first real test | base | high case | with this week's card orders | Facilities on Jan 25 |
|---|---|---|---|---|---|---|
| scan head, 30-day return | Jan 21 to 25 on the list's dates; about Jan 27 from a Dec 28 delivery | driven by the board on the bench | Jan 20: 1 to 5 working days inside | Jan 27: the last day at best | Jan 15: 3 to 7 inside | Jan 20 |
| f-theta lens, 30-day return (in hand Dec 23) | about Jan 22 | the scan field with the guide beam, in the frame | Jan 20: 2 inside | Jan 28: outside | Jan 15: 4 inside | Jan 26: outside |
| laser, 30-day guarantee from delivery: first power-up | about Jan 27 | on its circuit and water, guide beam on | Jan 19: 6 inside | Jan 22: 3 inside | Jan 14: 8 inside | Jan 25: 2 inside |
| the same guarantee: power measured | about Jan 27 | the calorimetric check at full power | Jan 21: 4 inside with stocked thermocouples; Feb 4 as listed: outside (B19) | Jan 29: outside | Jan 19: 6 inside | Jan 27: the last day |
| trace O2 analyzer, 30-day return | about Jan 27 | read on argon in the closed box | Jan 22: 3 inside | Jan 28: outside | Jan 20: 5 inside | Jan 28: outside |
| used recoater stage, 30-day return | about Jan 27 to 29 (Jan 27 if it came on Dec 28, as Sterling's note says) | a bench test on a PC, about 3 h, once its supply and cable land (due Dec 28 to Jan 4); the Dec 19 review wants it by Jan 8, Jan 13 at the latest, and any return opened by Jan 22 | - | - | - | - |

With the third-cylinder OK on Feb 1 the analyzer's first reading in the box is Feb 3. If round 6 fails its
bench list once, the head is first driven by the board after its window has closed in every one of the 2,000
sampled cases, whichever day the first order went in; only a way of driving the head that does not wait for
round 6 covers that case (section 8). Each seller's order page gives the exact last day; nobody has written
those dates down in one place.

(Third pass: the first full report tied the head's test to the frame and the analyzer's to the bed heat. Neither
is needed: the head can be driven on the bench, which the Dec 19 review also asked for, and the analyzer needs
only the closed box, the gas panel and a cylinder.) Two of these tests could come sooner still, for the optics
and gas audits to confirm: the analyzer read at the bench on the atomizer's argon this week, and the lens
inspected and its focal length checked with any collimated visible beam, without waiting for the frame.

**What moves the dates most** (one change each, working days):

| change | first tracks | first bars |
|---|---|---|
| interlock parts ordered as listed and never chased (27 weeks) | +124 | +122 |
| round 6 fails its bench list once and the re-spin needs a part on pre-order (none taken in around the factory's holiday) | +28 | +26 |
| round 6 ordered a week late (Jan 11) fails once: the re-spin meets the factory's holiday stop | +20 | +18 |
| round 6 (ordered Jan 4) fails its bench list once and is re-ordered three working days later | +13 | +11 |
| the same, with the first order on a card Dec 29 | +11 | +9 |
| Facilities' receptacle on Feb 8 | +14 | +12 |
| the chamber window ordered with no ship date, landing Feb 8 | +11 | +9 |
| two people at 4 h a class day in place of four, the shop and the assembly on one pool (B20); +8 and +16 against four people sharing | +9 | +15 |
| the power check's thermocouples at the maker's 4 weeks, full power waiting for them | +9 | +7 |
| AutomationDirect's backordered cabinet lines hold the cabinet | +9 | +7 |
| the third-cylinder OK on Feb 1 | +8 | +6 |
| the Laser Safety Officer (and EHS) answer on Feb 1 | +7 | +5 |
| EHS or the Fire Marshal asks for a field evaluation or a dust hazard analysis first: powder work three weeks after the assumed date; six weeks (B17) | +8; +22 | +6; +20 |
| the Laser Safety Officer asks for a barrier before first light (4.6 weeks by the assumptions audit) (B17) | +17 | +15 |
| powder never added | +6 | +4 |
| the substrate discs' bead blast found missing when FT-0 goes into the box, or at the readiness check (B21) | +4 | +2 |
| the trace analyzer's sample pump found necessary at the first purge, with a pump from stock in 1 to 5 working days (B18) | +4 | +2 |
| round 6 fails its bench list once and a used RTC4 card is bought in place of a re-spin (5 to 10 working days to arrive, 2 to fit; assumed) (B8) | +9 | +7 |
| safety contactors wait for Jan 29 | +5 | +3 |
| Xometry's five still on hold on Jan 18 | +5 | +3 |
| high leads and hours | +5 | +12 |
| three people in place of four (B20); +2 and +4 against four people sharing | +3 | +3 |
| the students' sign-offs on the CNC machines not until Fri Jan 15 (B20) | +3 | +3 |
| round 6 ordered a week late; or Facilities on Jan 25; or the Laser Safety Officer or EHS 10 working days late; or the power check waiting for the flow sensor (Jan 28) | +4 | +2 |
| four people as planned, but the shop and the assembly sharing them (B20) | +1 (+2 with the used parts tested first) | -1 (0) |
| first ordering day Jan 5 | +1 | +1 |
| JLCPCB's two extra days apply to round 6 | +1 | 0 |
| stock, flat pieces, frame and round 6 on a card Dec 29 | -2 | -2 |

### The same network under uncertainty (third pass)

The single dates above hide how much rests on guesses. `checks/schedule_mc.py` runs the network 2,000 times with
each lead, each step's hours and the shop's days drawn between the list's low and high, Facilities' day drawn
between Jan 11 and Feb 9, and each office's answer 3 to 20 working days after the request reaches it (the
industrial hygienist's 2 to 15). Those spreads are my assumptions, not data: read the result as which things
matter, not as a forecast. Five things are switched on and off in it, "the sampled actions" below. They are not
the same five as the ranked actions at the end of this section, which are wider:

- the swaps for the station's parts, the contactors and the power check's thermocouples (the ranked action 1
  also names the cabinet's lines and the chamber window, whose single what-ifs are in the table above);
- the powder on the list;
- the requests to the Laser Safety Officer, EHS and the industrial hygienist sent Dec 30 instead of Jan 4 (the
  ranked action 3 adds Facilities and the laser's seller, and is about getting dates back, which a sample
  cannot show);
- round 6 and the head's supply on a card Dec 29;
- the shop stock, flat pieces and frame on a card Dec 29 (not among the ranked five; the students' hours take
  its place there, because people then set the date).

Facilities' day is drawn the same way whatever is done, and people are not limited here (see the last
subsection).

| | first tracks, middle (10th to 90th percentile) | first bars, middle (10th to 90th) |
|---|---|---|
| nothing changes before Jan 4 | Feb 16 (Feb 12 to Feb 18) | Mar 3 (Mar 1 to Mar 5) |
| the five sampled actions all taken | Jan 29 (Jan 25 to Feb 8) | Feb 16 (Feb 9 to Feb 24) |

| what sets first tracks | nothing changes | all five sampled actions |
|---|---|---|
| the power check's thermocouples (B19) | 86 % of cases | 0 % |
| Facilities' 208 V receptacle | 11 % | 55 % |
| the Laser Safety Officer's answers | 3 % | 31 % |
| the board, the frame, EHS, the cylinder's OK, the shop stock | under 1 % | 14 % together |

| used part | tested inside its window: nothing changes | all five sampled actions |
|---|---|---|
| scan head driven on the bench by Jan 21 | 75 % | 99 % |
| f-theta lens's field checked by Jan 22 | 34 % | 42 % |
| laser powered up by Jan 27 | 79 % | 79 % |
| laser's power measured by Jan 27 | 0 % | 48 % |
| trace O2 analyzer read in the box by Jan 27 | 56 % | 59 % |

Three things follow. Once the buying is fixed, the dates belong to Facilities and the Laser Safety Officer, and
nothing on the list can buy them back. Even with every action taken, the laser's power is measured inside its
guarantee in about half the cases and the lens's field inside its window in fewer, so the guarantee and the
order of the acceptance tests need their own attention (B7, and the note under the window table). And if round
6 fails its bench list once, the board sets first tracks in nearly every case (Feb 11 with the actions, Feb 24
without; Mar 8 and Mar 16 if the re-spin also needs a part on pre-order, which the factory does not take in
around its holiday).

### The five actions that protect the most days

Ranked by the working days of first tracks each protects, from the sampled cases (taken alone, and on top of the
others) and the single what-ifs. (Fourth pass: the two "ask" actions of the earlier passes are one action now,
and the people's hours take the place that freed.)

1. **Swap what is not in stock before the list is approved** (B1, B2, B16, B19): the key switch, the E-stop, the
   station box, the two safety contactors, the cabinet's cord, ferrules and glands, the power check's two
   thermocouples and the chamber window. 4 to 5 working days on average, and 8 to 9 or more in one sampled case
   in ten, for the station, contactors and thermocouples together; one at a time, 9 for the
   thermocouples, 5 for the contactors, 9 for the cabinet lines, 11 for the window, and the whole schedule for
   the IDEC parts if nobody chases them. Every substitute named with a stock figure in section 2 was in stock
   on Dec 28 or 29. Three still need a check: the station box at RS rests on an aggregator's figure, the
   in-stock window's coat is not settled, and the key switch's and E-stop's substitutes change the contact
   count (section 8). (Retry: the in-stock window is now #29-608, with five in stock and a coat specified at
   1064 nm. What is left for it is the coat at 1070 nm under CW power, B16.)
2. **Add the powder, and ask EHS where it may be kept** (B4). About 6 working days (5 to 7) in every case if it
   is missed.
3. **Ask the four offices this week, and get dates back** (B7, B17, B14): Facilities for the day and type of
   the 208 V receptacle, the Laser Safety Officer, EHS, and the industrial hygienist; and ask the laser's seller
   about the guarantee. With the buying fixed, Facilities sets first tracks in about half the cases and the
   Laser Safety Officer in a third; a receptacle on Jan 25 costs 4 days and one on Feb 8 costs 14; answers on
   Feb 1 cost 7 to 8. Sending on Dec 30 instead of Jan 4 is by itself only one working day: what protects the
   schedule is replacing four assumed dates with real ones while there is still time to re-plan. The same
   requests carry the three answers whose worst case is weeks, not days: a field evaluation or a dust hazard
   analysis before powder (8 to 22 working days in my what-ifs) and a barrier before first light (17); B17.
4. **Get each student's hours for Jan 6 to Feb 12, and act on a shortfall before the list goes in** (B20). The plan
   needs four people at 4 h every class day. With the other actions taken, three people in place of four cost about
   one working day of first tracks and two of the bars; two in place of four cost about six of first tracks and
   fourteen of the bars. The remedies are more hands, or buying T3's pieces rather than making them, and the second
   has to be on the Jan 4 list.
5. **Order round 6, the head's supply and the board's plugs on a card by Dec 30** (B8). This is insurance. It is
   worth almost nothing if the board passes and 2 to 4 working days in nearly every case where it fails once.
   It keeps a re-spin clear of the factory's new-year stop, which a first order a week late would meet (two
   more working days on top of the week). And if the board passes, it takes the head's bench test from three
   chances in four to near certain inside its return window; if the board fails, no order date does (section
   8).

Not in the five, and the sixth if there were one: putting the shop stock, the flat pieces and the frame on a
card this week. In the single-date model it gains 1 working day (2 with round 6 on the card too), because the
stock is the zero-float input. With the people counted and everything else on its planned date it gains two
working days, with four people or with two (Jan 22 in place of Jan 26; Feb 3 in place of Feb 5). With four
people the frame has to be in the set: the stock and flat pieces without it gain nothing. With two, the stock
and flat pieces alone give the two days and the frame adds nothing (`out/people-check.md`). In the sampled
cases it gains a fifth of a day on average with four people and 0.8 with two, because an office or Facilities
usually holds the date instead. It costs about $320 in sales tax. What matters more for the stock is that its
lines can be ordered at all on Jan 4 (B11) and that the office places them first (B13). (An independent review
of this report on Dec 29 found that an earlier wording here, "nothing by itself with four people", was not
what the check gives once the frame is in the set; the case is now a stored row.)

**Every card order above assumes the card has room (last pass).** The Dec 19 review opens with "Purchasing over the
break is by card only and the card is nearly used up", and asked Sterling to ask the department's Finance Business
Partner on Dec 21 when the card's monthly cycle closes, and for a higher limit or the department custodian's card.
No answer is on record, and Sterling's note for this audit gives Jan 4 as the next ordering day. The card orders
this report asks for by Dec 30 are small: round 6 and what connects to it, $725 with the HDR pair or $975 with the
linear supply (B8); the two thermocouples, $205 at Digi-Key (B19); and the in-stock window, $905, only if Edmund
gives no date (B16). That is about $1,000 to $2,250 with tax. If no card can take them, they go in on Jan 4 with the
rest. The fifth action is then lost (the board's base case is a Jan 4 order already), and the thermocouples and the
window become swaps on the list, at the risk that the three probes and the one window are gone by then. So the first
question of the week is to the Finance Business Partner: is there room for about $2,250 before Jan 4, on this card
or the custodian's?

### The same path when the shop and the assembly share people (fourth pass)

Every date above is the date the parts and the approvals allow. The model gives each step 16 person-hours a day
and has the shop's pieces done a fixed number of days after the stock, as if the two never competed.
`checks/people_check.py` levels both against one pool of people (`out/people-check.md`). A greedy fill is not the
best plan a person would make, so each row is the best of 126 orders of work (the shop first or the assembly
first; the steps as listed, the chain to first tracks first, the checks first, and 60 random orders):

| people, at 4 h a class day | first tracks | against Jan 25 | first bars | against Feb 10 |
|---|---|---:|---|---:|
| four (the plan's assumption, not confirmed) | Tue Jan 26 | +1 | Tue Feb 9 | -1 |
| four, the checks on the used parts taken first | Wed Jan 27 | +2 | Wed Feb 10 | 0 |
| three | Thu Jan 28 | +3 | Tue Feb 16 | +3 |
| two | Fri Feb 5 | +9 | Thu Mar 4 | +15 |
| four, shop hours at each piece's high estimate | Wed Jan 27 | +2 | Thu Feb 11 | +1 |
| four, shop hours at twice the estimate | Fri Jan 29 | +4 | Mon Feb 22 | +7 |
| four, high assembly hours and high shop hours | Mon Feb 1 | +5 | Thu Feb 18 | +5 |
| four, each machine free only half the day | Tue Jan 26 | +1 | Tue Feb 9 | -1 |
| no limit on people | Fri Jan 22 | -1 | Fri Feb 5 | -3 |

So read the base as **first tracks Jan 26 or 27 with four people who each give 4 h on every class day**. Jan 26
needs the work ordered so that the box, FT-0 and the purge go ahead of the scanner checks when both are ready,
and that order tests the used parts later: the scan field is checked on Fri Jan 22 in place of Wed Jan 20 (the
lens's window closes about Jan 22), and the laser's power is measured on Mon Jan 25 in place of Fri Jan 22 (its
guarantee ends about Jan 27). Taking the checks first keeps them on Jan 20 and Jan 22 and gives first tracks on Jan 27.
Unless the sellers extend the windows (B7), the checks should go first: a day of first tracks is cheaper than a
lens or a laser that can no longer be sent back. With fewer people the tests slip as well: with three the scan
field is checked on Jan 21 at the earliest and the power measured on Jan 25; with two, Jan 25 and Jan 28, both
after the windows close (the table of orders in `out/people-check.md`). The machines are not the limit (half
days cost nothing); the people are. After first tracks the check gives FT-1's upgrade half the pool (assumed)
and the shop the rest. The bars come a day sooner than the base in the first row because the leveled shop
finishes T3's pieces sooner than the base's fixed nine days.

Card orders this week help as a set, and with four people the frame is the piece the set needs. With the stock, the
flat pieces and round 6 on a card the model alone says Jan 22, but with four people it is still Jan 26, because the
frame still lands in the second week of term; the frame alone gains nothing either. Put the frame (80/20 and
Unistrut) on the card with the stock and the flat pieces and first tracks moves to Jan 22 with four people: the gain
is work moved into Jan 6 to 11, when the plan has people and nothing to build. With two people the stock and flat
pieces alone give Feb 3 in place of Feb 5, and the frame adds nothing, because two people cannot use the frame any
sooner. The bench and the cabinet's parts on the card as well add nothing more. In the sampled cases the set is
worth 0.2 working days on average with four people and 0.8 with two (`out/people-mc.md`), because an office or
Facilities usually holds the date instead. So the card orders stay out of the five, and matter most if the offices
answer on time or the people turn out to be short.

The sampled cases, leveled the same way (`checks/people_mc.py`, `out/people-mc.md`; the same 2,000 draws, with
the shop's hours drawn between the pieces' low and high estimates, the best of six orders of work in each):

| | people at 4 h | first tracks, middle (10th to 90th) | first bars, middle (10th to 90th) | later than the unleveled case, mean |
|---|---|---|---|---:|
| the five sampled actions all taken | four | Feb 1 (Jan 26 to Feb 9) | Feb 17 (Feb 9 to Feb 25) | +0.7 working days |
| | three | Feb 2 (Jan 27 to Feb 10) | Feb 19 (Feb 12 to Feb 26) | +2.0 |
| | two | Feb 8 (Feb 4 to Feb 17) | Mar 9 (Mar 2 to Mar 18) | +6.7 |
| nothing changes before Jan 4 | four | Feb 16 (Feb 12 to Feb 18) | Mar 3 (Mar 1 to Mar 8) | +0.1 |
| | two | Feb 19 (Feb 17 to Feb 25) | Mar 8 (Mar 3 to Mar 15) | +3.0 |

With the buying fixed, four people cost under a day on average against the dates of the table above, three
people in place of four cost one more day of first tracks and two of the bars, and two in place of four cost
about six working days of first tracks and fourteen of the bars. When something else holds the date (the
thermocouples, an office), the people have time to catch up and cost less.

The same draws show what the order of work does to the first tests of the used parts (all five sampled actions
taken; `out/people-mc.md`):

| people at 4 h | order of work | lens's field checked by Jan 22 | laser's power measured by Jan 27 | first tracks, middle |
|---|---|---:|---:|---|
| not shared (the table above) | - | 42 % | 48 % | Jan 29 |
| four | the order with the earliest first tracks | 34 % | 41 % | Feb 1 |
| four | the checks on the used parts first | 42 % | 45 % | Feb 1 |
| three | the earliest first tracks | 17 % | 35 % | Feb 2 |
| three | the checks first | 35 % | 39 % | Feb 2 |
| two | the earliest first tracks | 3 % | 1 % | Feb 8 |
| two | the checks first | 22 % | 11 % | Feb 9 |

Taking the checks first costs a day on the planned dates (Jan 27 in place of Jan 26) and nothing at the middle
of the sampled cases with four or three people, and it raises the chance of testing the lens inside its window
from a third to two in five with four people, and from one in six to one in three with three. With two people
neither order tests the laser inside its guarantee in more than one case in nine. So the order of work is a
nearly free choice that protects the returns, and the count of people is not.

## 7. Second confirmations, in one place

| finding | first way | second way |
|---|---|---|
| B1 | Digi-Key's API | Mouser's API; three more distributors' pages; PR 506's read of Dec 18; IDEC's and Sager's pages through the rig |
| B2 | helper's read of AutomationDirect's pages | my own fetches of all nine pages on Dec 29 and of the 9 A and 18 A units' pages, stored in `out/rereads-dec29.md` (the same vendor at a later time: not an independent source) |
| B3 | match by part number and add id | plain text search for 25 part numbers and names |
| B4 | search of the list and the plan | PR 517's own gap table |
| B5 | the lines' notes and the PRs' decisions | the list's summary names the same holds |
| B6 | the maker's spec sheet | weight calculation for 14 and 16 gauge (the areas are in B6); two distributors' listings |
| B7 | schedule model | by hand from the list's dates; the Dec 19 review's record of the work order |
| B8 | schedule model | by hand: Jan 4 + 9 working days + 2; the sampled cases |
| B9 | my roll-up | the list's own summary ($402 over), reconciled to mine |
| B10 | the list | Digi-Key's and Mouser's APIs for the three parts |
| B11 | helper's read of the page | my own fetches of the same page, the second stored in `out/rereads-dec29.md` (the same vendor at a later time) |
| B14 | `t3.md` and two PRs' decision notes | schedule model; the two PRs cite different comments |
| B16 | helper's read of Edmund's pages | my own fetches 36 minutes and two and a half hours later, the second stored in `out/rereads-dec29.md` (the same vendor at a later time) |
| B17 | `day0/README.md` | Sterling's note; the Dec 19 review; schedule model |
| B18 | the decisions row and a search of the list; the program's code read on PR 294's head (`out/rereads-dec29.md`). The sample pump: the maker's manual and the repo's two statements | two earlier reviews' runs of the program. The sample pump: my own calculation of the line's drop and the flow (`out/sample-line.md`) |
| B19 | the makers' pages through the rig | Digi-Key's API: the same 4-week maker's lead, and its own stock of the part |
| B20 | day-by-day leveling of the shop's and the assembly's hours against one pool of people | by hand: 163 h against 16 or 8 person-hours a day; the repo's other planner (`fab/out/plan.md`) by number of people |
| B21 | a search of the list, the ledger, the cap plan and the BOM's order rows; the shop plan's and the README's own text | the Dec 19 review's own finding and its "not counted" list; `tooling-bom.csv`'s flags; search-snippet prices |

## 8. For the other audits

- **Interlocks and laser safety:** B1's substitutes change contact counts (XB5AG21 with two ZBE101; E-stop with 2
  or 4 NC in place of 3 NC) and PR 506 changes the door switches to three D4NS-4CF. Line 274 buys "small" plug
  lockouts for 120 V plugs; the laser's plug is a 250 V locking plug. The eyewear (line 212): Thorlabs' spec sheet
  for the LG1 gives OD 7+ and D LB6 + IRM LB7 from above 950 to 1080 nm, and OD 5+ from above 1080 to 1090 nm; the
  laser's 1070 nm is 10 nm inside the band's edge. The stop-time figure that holds the numbers sheet also holds
  the first approval on the path (B17).
- **Optics:** the fallback window #29-605 has Edmund's NIR I coat, specified for 600 to 1050 nm (average
  reflectance 0.5 % or less); the laser is at 1070 nm, outside it. #29-606's NIR II is specified for 750 to
  1550 nm. The list already says to ask Edmund for NIR I's reflectance at 1070 nm; that answer now decides a
  purchase this week (B16). **Retry:** Edmund's #29-608 (Ø100 x 5 mm λ/10 fused silica with the YAG-BBAR coat,
  R_abs < 0.25 % at 1064 nm, R_avg < 1.0 % at 500 to 1100 nm) shows 5 in stock at $920. Is that coat good at
  1070 nm under the CW beam where the window sits? Edmund's damage figure is for 10 ns pulses. If it is, the
  NIR I question no longer decides anything. The ablation study's 2° wedge window and tilt shim are not on the list. The f-theta
  lens's return window (about Jan 22) closes before its planned test in most sampled cases: is there a bench
  check of the lens that needs no frame and no laser?
- **Optics and laser safety:** the plan fits the camera and light port blocks (MK-19b, MK-21a) bare for first
  tracks and anodizes them black afterward "for stray light"; the question is still open in
  `shop/break-plan.md`, and no finisher, price or lead is on any list (section 4).
- **Laser and acceptance tests:** the power check has no thermocouples in time as listed (B19). If the type K
  twin or a timed bucket is used instead, the check's error budget in `fast-track/README.md` (0.05 K on a 1.3 to
  2.0 K rise) should be redone for them. The laser's guarantee ends about Jan 27 and the power is measured inside
  it in about half the sampled cases at best (B7).
- **Power and cabinet:** line 22's cord is 14 AWG, 15 A, on a circuit Facilities may fit at 20 A (the line's own
  hold). PR 500's 12/3 cord is 10.9 mm across: inside the M20 gland's 6 to 12 mm range by about 1 mm, and just under
  the M25 gland's 11 mm lower limit. The gland pages say "Mounting hardware included" and name no locknut (gray nuts
  BML-12 and BML-13 are in stock). The 22 AWG ferrule in stock is a true 0.34 mm² one: does the lab's crimp tool
  take it (section 4 has no crimp tool on any list)? PR 500's breakers (15 A two-pole and a 240 VAC series) are not
  the ones on the list. Line 185's text calls SJOOW a 600 V cord; the page says 300 V. K1 and K2 may need to be the
  18 A unit (B2).
- **Scan controller and what connects to it:** the head's supply ripple (the system review's S9) decides a purchase
  this week (B8). If round 6 fails its bench list once, no order date gets the head driven by the board inside its
  return window (none of 2,000 sampled cases, with or without the card order): is there a way to drive the head on
  the bench that does not wait for round 6, enough to see both mirrors move and hold? The heartbeat adapter's Pico,
  the hub, the RS-232 cable and the RESET button's parts are on no list (section 4). For the board's order: JLCPCB
  suspended epoxy-filled and capped vias on 2- and 4-layer boards on Dec 24, and on Dec 18 added 2 days to standard
  multilayer "bulk" orders; round 6's form asks for plugged vias, so only a second question from the factory about
  the four vias in U1's pad would run into the first (B8). U20 showed 130 in stock at JLCPCB on Dec 26 by the form's
  own read.
- **Box and shop programs:** `shop/README.md` still sends the T3 well block's bore to wire EDM (6 to 16
  working days) and the shop's piece table still mills the block here (7.3 hours), while `budget-35k/t3.md` and
  the ledger have the block bought from Xometry on Dec 18 with the bore in its price. The people check above
  counts it as bought. The Wiegmann's door closes with clamps and its wall is most likely 14 gauge (B6).
  Every program and drawing that takes the Saginaw's studs, latch positions, hinge side or wall thickness needs the
  box measured first. `bom-full/lines/bed-recoater-holes.csv` says four Ø5.5 holes for #10 studs where line 58
  buys 3/8-16 nuts for the same studs.
- **Cooling:** Boss's page for SKU 400019 says "110-240VAC AND 50/60 HZ" and names no DH, DI or DN version. The
  loop's flowmeter (line 202) is $149, not $90; its relief valve (line 147) $72, not $49. The dump's flow sensor
  (line 223) is $204.54 at Gems with a 20-day lead; Gems also lists a 173931-C at $212.79 that differs in two
  rows of its table (a 3 ft cable where the plain part has spade terminals, and 212 °F where it has 180 °F).
  Gems prints the flow range of both as "0.13 - 1.3" with no unit (in gallons a minute that is 0.5 to 5 L/min).
- **Gas and box:** line 288 asks for a passive relief that opens below 20 mbar and passes 119 L/min, with no
  vendor or part. A search found none in a catalog (the relief vents at that pressure are 1/8 NPT), and PR 506
  drops the line; whether the box then has any passive relief is for the gas audit. Sized two ways, by the
  helper as an orifice and by me with the gas form of the valve-coefficient formula, 119 L/min of argon under
  20 mbar needs a flow coefficient of about 2.5, a clear bore of about 10 mm: a 1/2 in. or larger check valve
  with a very light spring, or a bubbler of that bore.
- **Cooling (from section 3.9):** the dump's flow switch (line 210) asks for "about 3 L/min (0.8 gpm)". The Gems
  FS-380 listings found step from 0.5 to 1.0 gpm (3.79 L/min), so either the tap is run above about 4 L/min or
  the line needs an adjustable switch. Line 126's kit asks for about 20 ft of 3/8 in. Push-Lok while line 226
  buys 19 ft of Parker 801-6 and line 268 its barbs: one hose or two?
- **Interlocks and laser safety (from section 3.9):** line 222's labels have no count, size or wording, and the
  label found at Clarion with the "when open and interlocks defeated" text is in the IEC format, not ANSI
  Z535.4: which does the Laser Safety Officer want?
- **Scan controller and what connects to it (from section 3.9):** the by-the-foot cables found for line 26 give
  no impedance or outside diameter in their records (the hood's clamp has to take it). Lines 309 to 311 do not
  say whether the "header" is soldered to a board or is a wire-to-wire mate, and the horizontal headers that
  pair with those plugs are out of stock at Digi-Key (one of them at Mouser too, 70 days).
- **Optics and laser (from B21):** the plan's rule is that the first melt pool is made on a glass-bead blasted
  disc, and nothing on any list provides the blast. By the README's figures a faced disc returns 4 W into the
  fiber's core at 400 W (22 W in 1 % of spots) against 0.05 W blasted. Is an unblasted disc a must-fix for the
  used laser, at the 50 W of the first shot as well as at 400 W? And is Xometry's standard bead blast the
  "evenly matte" face the study assumed?
- **Laser, optics and controls (from section 6):** the Dec 19 review's dated work for S2 and first tracks has no
  record of being done: the Kentek dump's stand is not drawn, the control program's S2 field is still the
  replaced EKSMA dump's, the choice between the circling and the parked beam was due Dec 30, the head's tilted
  mount is not drawn, and the question to IPG about back-reflection protection had not been sent.
- **Gas and powder:** line 243 buys two cylinders and lines 322, 329-333 the header, with no hold; FT-1's first
  cylinder is a third in the booth (B14). MSC's O-ring for the gland's face seal (line 97) is backordered with no
  date. The percent-range O2 sensor is deferred while the program needs it (B18). The vacuum's nameplate check has
  no record (B9).
- **Optics (from the item-by-item comparison, last pass):** line 228 buys two uncoated cover slides, and its note
  says the optics reviewer's change file leaves it so; the assumptions audit found that the back-reflection and
  optics analyses assume a V-coated slide (uncoated: 6 % less power at the plate and a 13.5 W ghost in the tube;
  "Decide before ordering"). And the ablation study asks for the T3 scan cone to be checked against the window's
  90 mm clear aperture ("Below k = 0.72, use a window with at least 95 mm of clear aperture or trim the T3
  field"): that bears on either window of B16 before $905 is spent.
- **Powder (from the item-by-item comparison, last pass):** the assumptions audit found a commercial 20 to 63 µm
  AlSi10Mg lot that "gave NO flow in the Hall and Carney funnels", and asks for a Carney funnel check when the
  powder lands; if the bought lot does not flow, the 1.5 mm slit hopper needs a wider slit or the piston feed. No
  funnel is on any list. First tracks spread by hand and do not need the hopper; the first coupons do.
- **Controls and the recoater (from the item-by-item comparison, last pass):** the control program on the list's
  branch still names the planned recoater stage and passes a speed and an acceleration with every move
  (`control/ftctl/config.py`, `control/ftctl/hw/zaber.py`). The Dec 19 review found that the used stage's firmware
  has to be 7.25 or later for that call, that nobody knows this unit's firmware, and that a unit on firmware 6
  "would need to be returned to Zaber"; its fix is marked "Not done". The acceptance test in section 10 reads the
  firmware. The bought stage is also slower (26 mm/s against 104), which the review puts at about 66 minutes more
  on a 20 mm build. PR 562's drive plates that the review calls not drawn were not checked here.
- **Gas (from B18, last pass):** the trace analyzer's sample is pushed by the box alone on the plan as bought (no
  blower, no pump). The maker asks for 0.1 psig at the inlet; the box gives 0.07 to 0.15, less 2.3 to 4.7 mbar in
  25 ft of 1/4 in. tube at the maker's flow. I estimate 0.27 to 0.54 L/min, without the G-04 valve's orifice, which
  the list does not state (a 3/64 in. orifice would take about 3 mbar more at 1 L/min). Does the purge's timing
  (the cell's 90 s of sampling, the 3.4 min to 1000 ppm at the exhaust) hold at a quarter to a half of the flow it
  assumed? And which pump, if one is needed: the maker's is 6 to 8 weeks at the one seller read.

## 9. Compared with the earlier reviews

Read after the cold pass was pushed: `shop/rubber-duck-dec18.md` (the Dec 19 shop review, PR 294), the
assumptions audit (PR 561, `7df1093`), the ablation study (PR 564, `1edb650`) and the system review of the scan
controller (PR 653, `study-rev-a1/review/system/`).

| finding | label | where it was known | what this audit adds |
|---|---|---|---|
| B1 key switch | known and still open | PR 506's decision B0435 (Dec 18): "none in stock, 27 weeks" | the substitute is still off the list on Dec 28; stock re-read |
| B1 station box | known and still open | the line's own note | the line's vendor cell was never changed |
| B1 E-stop | new | - | two left at one distributor; in-stock family members |
| B2 | new | PR 506 noted only that the tags were backordered | nine lines out of stock, with dates (seven of them Jan 19-29); the in-stock 18 A contactor |
| B3 the id clash | known and still open | the Dec 19 review ("two name clashes between open PRs") | PR 517's and PR 294's reuse of ids |
| B3 the 39 lines | new | - | the count, and the four PRs added together for the first time |
| B4 | known and still open | PR 517 (Dec 17-18); the assumptions audit (CST-24) | six working days if missed; not in PR 294's plan either |
| B5 | known and still open | the list's summary and notes | the CSV still orders all seventeen |
| B6 | new | the reviews predate the box swap | the weight calculation for the wall |
| B7 | known and still open | the Dec 19 review; the assumptions audit (CST-20, "no dates from the Laser Safety Officer, EHS, Facilities") | float and what-ifs on Sterling's Dec 28 delivery date |
| B8 | known and still open | the system review ("the board is on the critical path for accepting the scan head"); the Dec 19 review ("lash up the head by Jan 15") | the dates for a Jan 4 order; the factory holiday; the supply decision as a purchase |
| B9 | known, larger now | the list's summary ($402 over); the assumptions audit (CST-21, CST-22: tax or a 3 % drift breaks the cap; CST-24: no contingency) | $3,900 with what is missing and the sellers' prices; at the cap only with every decided cut |
| B10 | known and still open | the Dec 19 review ("36 lines marked 'vendor to choose'") | three of the five priority-1 lines for S1 are in stock at Digi-Key; a seller found for 34 of the 39 (33 rows in the change file, since line 322 is held) |
| B11 | new | - | |
| B12 | new | - | pack sizes, a vendor that no longer sells direct, one that does not ship to the US, one whose site is gone |
| B13 | new | - | |
| B14 second cylinder | known and still open | `t3.md`; PRs 517 and 562; the assumptions audit (CST-07) | the date by which the answer matters |
| B14 first cylinder | known in two PRs' notes, on no gate list | PR 517's and PR 562's decision notes | it is on the first-tracks path and the analyzer's return window |
| B15 | new | - | |
| B16 | a watch item, now triggered | the Dec 19 review ("watch #29-606's ship date"); the list's own rule | no stock or date on Dec 28; one unit of the fallback left |
| B17 | known and still open | the Dec 19 review ("nothing in day0/ has been sent"; send by Dec 21); the assumptions audit (CST-20) | still unsent on Dec 28 by the repo's record; the float |
| B18 | known and still open | the system review (S8); the procedures thread | it is on no list; stock; the cap |
| B8, the fallback card | known and still open | the cap plan (rows L5b and C1, which cite `control/xy2-100/README.md` and Sterling's follow-up of Dec 19) | its trigger date (Jan 12) is before the board can arrive; a what-if: 9 working days against the re-spin's 13 |
| B18, the sample pump | known and still open | `control/README.md` ("a sample pump may be needed"); the loop study ("which the box's pressure can't"); the cap plan defers it | the lead: 6 to 8 weeks at the one seller read against the plan's "1-5 days"; an estimate of the flow; a check that can be made when the analyzer is unpacked |
| B19 | new | the plan's own files mark both lines "estimate: not read" (Omega's site refused the earlier readers too) | the leads, the prices, what they do to the power check and the guarantee, and the stocked source |
| B20 | known and still open | the assumptions audit (CST-18: both dates "rest on 4 person-hours a day after Jan 6 ... At 2 h a day, first tracks slip past Jan 15"); the Dec 19 review ("four people at 4 h each ... The high hours cost 1 day") | the shop and the assembly leveled on one pool with today's arrivals: +1 working day with four people (+2 with the used parts tested first), +3 with three, +9 with two; no answer on anyone's hours, or on the machine sign-offs, in the repo |
| B21 the blast | known and still open | `shop/README.md` ("not on the list, still needed"); the Dec 19 review (section 3: ask the shop lead by Dec 23, or add a cabinet to the Jan 4 list) | still no line and no answer on Dec 28; 4 working days if found at FT-0; prices; the Xometry route. Missed by this audit's cold pass and by its first comparison with the reviews |
| B21 the gauges | new | `shop/order-now.md` section 7 marks them "buy"; no review names them | on no list, in no total; $985; the M4 gauge's 7 to 8 weeks |

**Known and fixed since the earlier reviews:** the 80/20 order is cut-only (the Dec 19 review's first change); the
board's three plugs, the laser's cord and the two diodes are on the list now (lines 23, 261, 262, 22, 24), though
four of them still have no vendor (23, 24, 261, 262); the out-of-stock beam dump was replaced and bought; the
recoater stage's supply and cable were bought in time for a bench test inside its return window; the RTC4-era cable
line is marked to drop.

**Earlier conclusions I think are wrong, or no longer true:**

1. **"Lead 2-4 working days" for the IDEC parts and 1-4 days for nine AutomationDirect lines** (the list's notes,
   built Dec 19). Wrong on Dec 28: 27 weeks at distributors; eight of the nine backordered to Jan 15-29 and one
   due back Dec 30.
2. **The bench cut.** PR 562 and the ablation study both count $769 for using "the bench already in CB 154".
   `budget-35k/t3.md` at PR 294's head records the lab inventory's finding that CB 154's tables are "in use by the
   atomizer" and that "the machine needs its own bench". Until someone finds a free 72 x 36 in. bench, the cut is
   not real, and the bench is a freight item with two working days of float.
3. **The $680 cut counted twice.** PR 517 pays for the powder with the second cylinder and header; PR 562 counts
   the same cut toward the tall module. Together they have one $680, not two.
4. **The dates in `t3.md` and the Dec 19 review** (first tracks about Jan 14 or Jan 22-28, the board's bench gate
   Jan 12, first bars Jan 29 to Feb 3). They assumed the card orders of Dec 21-28 and a board ordered on Dec 18.
   Neither happened; the base case is now Jan 25 and Feb 10.
5. **The cap plan's "$758 of headroom"** (`budget-35k/out/summary.json`). True of the plan's rows, not of the
   list that will be ordered from, which is about $600 over before anything is added.
6. **The ablation study's lean set as a saving "now".** None of its cuts reached the list, and its largest is the
   bench of item 2.
7. **"Lead 3-10 working days (assumed)" for the power check's instruments** (lines 223 and 224), with six working
   days of slack. The makers give 20 days and 4 weeks (B19).
8. **My own first full report's "if nothing changes" dates** (Feb 9 and Feb 23). With B19, and with Presidents'
   Day counted, they are Feb 16 and Mar 2.
9. **My own base date of Jan 25 for first tracks.** The model behind it never made the shop and the assembly
   compete for people. On one pool of four people at 4 h it is Jan 26, or Jan 27 if the used parts are tested
   first (B20).
10. **My own calendar until the fourth pass.** It left out Presidents' Day (Mon Feb 15), which BYU keeps and
    the repo's plan counts. Every date on or after Feb 15 in the earlier passes was one working day early; the
    differences in working days were right. Corrected in the schedule and people models and in this report;
    `checks/lead_check.py` took the holiday on Dec 29, with no change in what it prints.
11. **My own dates for the board factory's new-year holiday.** The third pass took them from JLCPCB's 2025
    notice (thirteen days). Its 2026 notice, read on Dec 29, stopped the lines for four days and held only
    parts on pre-order for nine (`out/jlcpcb-notices.md`). On those dates a board that fails once costs 13
    working days (20 if the first order is a week late, and 28 only if the re-spin needs a part on pre-order),
    not 15 to 28, and a card order this week saves 2 to 4 of them, not "up to 18".
12. **My own "nothing by itself with four people" for a card order of the stock, flat pieces and frame.** The
    stored check had the stock and flat pieces without the frame. With the frame in the set it is two working
    days with four people when everything else is on its planned date (section 6). Found by the first
    independent review. The correction then overreached ("the frame has to be in the set" for any crew): the
    second review ran the two-person case, where the stock and flat pieces alone give the two days and the frame
    adds nothing. Both cases are now stored rows of `out/people-check.md`.
13. **Smaller statements of mine that an independent review corrected on Dec 29:** "nine AutomationDirect lines
    backordered into late January" (seven are Jan 19-29; one is Jan 15 and one is due back Dec 30); "five
    no-vendor lines on the S1 path" (eleven are for S1 steps, five of them at priority 1); "sending on Dec 30
    instead of Jan 4 is two working days" (one: Dec 31 and Jan 1 are holidays); and Belden 8105 "sold only by
    the 100 ft spool" (that is its smallest put-up).
14. **My own "in-stock substitutes exist for all of them" and "the order of work is a free choice."** The
    second review held both against the evidence. Three of the substitutes still need a check (the station
    box's stock at RS is an aggregator's figure, the in-stock window's coat is not settled, and the key
    switch's and E-stop's substitutes change the contact count), and on Dec 28 the cord, glands and ferrules
    had no named equal at all; they have one now, read on Dec 29 (B2, `out/in-stock-equals.csv`). Testing the
    used lens and laser first costs one working day on the planned dates with four people and a day at the
    middle of the sampled cases with two; it is nearly free, not free (section 6).

### The Dec 19 review, item by item (last pass)

The comparison above started from my findings. To see what that missed, a helper went the other way: every item
of the Dec 19 review (98 items, from all 2,292 lines) against this report (`out/coverage-dec19-review.md`). 56
were covered, 17 partly and 25 not. Most of the 25 are not buying or schedule matters (a measurement at S2, a
check in the CAD, the steps of the cooling loop's commissioning). Ten could cost a week or about $500. I checked
each against the review's lines and the repo's files before taking it in, and all ten are "known and still
open":

| the review's item | what this report had | where it is now |
|---|---|---|
| the card "is nearly used up": ask when its cycle closes, and for a higher limit or the custodian's card | card orders by Dec 30, with no word on the limit | section 6, after the five actions; section 10 |
| the used stage: pay its import fee when asked, run its acceptance test by Jan 8 to 13, open any return by Jan 22 | one row of the window table | section 6 (window table); sections 5 and 10 |
| Xometry's hold on the five bought pieces needs an answer | its float and a what-if, but no action | section 10 |
| the CW-5200 is bought only with a 30-minute temperature log at S2, and the CW-6000 follows if it fails | a $798 cut with no condition | section 5 |
| parcels due over the closure, and duties due on delivery | Sterling's note for the deliveries; no receipt but the lens's is on record | section 10 (the fees; each delivery into the ledger) |
| a boot test of the laser on another receptacle if Facilities is late; whether the guide beam needs water and a closed interlock loop | the date and the guarantee only | B7 |
| owners for the dated work, to be named on Dec 21 | the work listed, nobody asked to name its owners | section 10 |
| the Laser Safety Officer in the room on S2 day | the officer's answers only | B17 |
| the Xometry manifest pairs the wrong model with MK-26 and MK-29b | nothing, while B20 suggests buying T3's pieces | B20 |
| a stage that fails after its window: about $3,000 for a new one | in no total | section 5 |

The same pass found two statements of mine out of date, both corrected: the rule that keeps tracks 30 mm from
the lens axis is written (section 6 said it was not), and the stage's window is Jan 27 if it came on Dec 28.
Smaller gaps it lists and I left as they are: the two-order question for a vendor with card and office lines,
whether an approval through Jan 3 still makes Jan 4 (section 6 assumes it does; a day if not), PR 484's two
holes in the box's wall, the PTB2 plugs that were tied to a reorder that did not happen ($10), and the cooling
loop's day of building and commissioning, which my network counts as a purchase and not as a step.

### The other three reviews, item by item (last pass)

A second helper did the same for the assumptions audit, the system review and the ablation study
(`out/coverage-other-reviews.md`), limited to items that name something to buy or make, a lead, an approval or a
dated decision, or a step whose failure costs about a week or about $500. Its read was partial, and its file says
where: one of the assumptions audit's eight areas (the laser's) is covered only by an unfinished batch of fifteen
rows, and the other areas were filtered by keyword. Within that, 92 rows: 48 covered, 26 partly, 18 not. I
checked the ones below against the reviews' own lines before taking them in; all are "known and still open"
except the two marked as corrections of mine.

| the review's item | what this report had | where it is now |
|---|---|---|
| a UL 2011 field evaluation, a hot-work permit or a full dust hazard analysis may be required, and nobody has asked (the assumptions audit, EHS-33, EHS-17): "weeks" | the unsent request to EHS, without this | B17; section 6 (approvals table, what-ifs: 8 and 22 working days) |
| the Laser Safety Officer may not accept Class 1 with no barrier: $2,000 to $4,500, and 4.6 weeks for a barrier (EHS-01, EHS-12, EHS-16) | the unsent request and its float | B17; sections 5 and 6 (a what-if: 17 working days) |
| the committed scan programs are refused by the controller (the system review, S12 and F13) | nothing | section 6, the table of uncounted work |
| the head's bench test needs single steps, or jumpers and the heartbeat (the system review, A8) | the dates only | B8; section 6 |
| the cover slide on line 228 is uncoated and the analyses assume V-coated (LAS-10) | nothing | sections 5 and 8 |
| the bought powder may not flow through the hopper's slit, and no funnel is on any list (POW-14) | the powder's purchase only | section 8 |
| the check-valve cut holds only after a leak test, and the valve gives the box its pressure (the ablation study, G3) | the cut counted with no condition | section 5: **a correction of mine** |
| the cost if IPG says the laser has no back-reflection protection (LAS-18) | the unsent question | section 5 |
| the T3 scan cone against the window's 90 mm clear aperture (the ablation study) | nothing | section 8 |
| PR 505's own questions to the Laser Safety Officer (the system review) | "not checked" | B17 |
| the eyewash, first-aid and bump-test kits the cap plan puts off ($1,131 if EHS asks; EHS-32) | nothing | section 5 |
| the ablation study's 134 h of assembly against the 101 h used here | nothing | B20 |
| the window is not needed for S2's power steps (the list's own note on line 227, found while checking these) | the model asks for it at S2 | B16: **a simplification of mine**, one working day on a late window |

Left as they are: the PL d relays ($143 to $286, if the officer asks), a three-bar build that may run past one
attended day, hoppers that hold less than a build doses (PR 562's taller hopper is in section 4), argon refills
as a running cost, and several instruments for day-one checks that cost under $50 each (a clamp meter, a
hygrometer).

## 10. The five findings that matter most

1. **Parts on the list that cannot be had in time.** The interlock station's key switch, E-stop and box are out of
   stock at distributors with a 27-week lead; the two safety contactors, the cabinet's cord, ferrules and glands and
   the signal tower are backordered to Jan 19-29; the two thermocouples that measure the laser's power are made to
   order in four weeks, which is a week after the laser's guarantee ends; the chamber window has no ship date. An
   in-stock substitute is named for each of them (B1, B2, B16, B19). Three need a short check before the swap: the
   station box's stock at RS, the coat of the window that is in stock, and the contact count of the substitutes for
   the key switch and the E-stop. Swap them before the list is approved. (Retry: for the window, Edmund's #29-608
   has five in stock and a coat specified at 1064 nm. The last #29-605's coat ends at 1050 nm, so #29-608 is the
   better swap if the optics audit confirms its coat at 1070 nm.)
2. **The list is missing the powder and 39 other lines.** Four open PRs added parts the machine needs, and none
   of them reached the list; the oxygen sensor the control program needs is on no list either. Merge them, or add
   those lines by hand. The list also lacks two things the shop's own plan says are still needed: a way to
   bead-blast the substrate discs before the first melt pool, which is there to keep the beam from reflecting
   back into the laser, and the shop's gauges (B21). One question to the 117 EB shop settles both.
3. **The dates depend on people who have not been asked.** Facilities' 208 V outlet has no date; the requests to
   the Laser Safety Officer and EHS have not been sent; the industrial hygienist has to allow FT-1's argon
   cylinder; EHS has to say where the powder may be kept. The plan assumes all of them by mid-January. It also
   counts on four students giving 4 hours on every class day from Jan 6 and being signed off on the shop's
   machines in the first week; neither is confirmed. With two students, first tracks is nine working days later
   (Feb 5) and the first bars three weeks later. Once the buying is
   fixed, these people set the date of first tracks, not any vendor. The unsent requests also carry the only
   questions on the path whose worst answer is weeks: whether the machine needs a field evaluation or a dust
   hazard analysis before any powder work, and whether the closed box is accepted as Class 1 with no barrier.
4. **The board that drives the scan head is not ordered, and neither is the head's power supply.** Order both
   this week on a card, if the card has room: the Dec 19 review said it was nearly used up, and no answer is on
   record (section 6). Waiting for Jan 4 leaves as little as one day before the head's return window closes.
   A board that fails its bench checks once costs about 13 working days and puts the head's first test after
   its return window whatever is done; ordering now takes 2 to 4 days off that and keeps the second order clear
   of the factory's new-year stop.
5. **The plan is over the cap.** About $600 over as listed and about $3,900 over once the missing lines are in
   and the prices are the ones sellers showed. Every cut the open PRs decided, including a bench the lab may not
   have, brings it back to the cap with about $100 to spare and nothing for shipping, which is $650 to $1,400
   more. (Retry: that needs the smaller chiller too, the list's own CW-5200 alternative ($798), and the second
   latch ($28). The open PRs' cuts alone leave it about $730 over before shipping, as section 5 and B9 have it.)

One more thing to do this week that costs nothing: ask the laser's seller to count the 30-day guarantee from the
first power-up. On these dates the laser's power is first measured within days of the guarantee's end at best.

Who does what, by which day (from the findings' own lines; BYU is closed Dec 31 and Jan 1, so Wed Dec 30 is the
last working day before the list is due):

| by | who | what | finding |
|---|---|---|---|
| Wed Dec 30 | Sterling | ask the department's Finance Business Partner whether the card has room for this week's orders (about $1,000 to $2,250), or whether the custodian's card can place them | section 6; B8, B16, B19 |
| Wed Dec 30 | Sterling, on a card | order round 6; choose and order the head's ±15 V supply; with them the board's three plugs, the DB-25 connectors, two Pico 2 boards and the laser's USB to RS-232 cable | B8 |
| Wed Dec 30 | Sterling, on a card | the two type T thermocouples for the power check, from Digi-Key while it shows three | B19 |
| Wed Dec 30 | Sterling | ask Facilities for the receptacle's day and type; ask the laser's seller to count the guarantee from first power-up | B7 |
| Wed Dec 30 | Sterling | send the Laser Safety Officer what does not depend on the stop time, with the Class 1 question, PR 505's questions and a request for a day to witness S2; send EHS the drafted request, which holds the field-evaluation, hot-work and dust-analysis questions, and ask about the powder's storage and delivery; ask the industrial hygienist about a third and a fourth cylinder | B17, B4, B14 |
| Wed Dec 30 | Sterling | ask Edmund for the chamber window's ship date; with no date, buy the in-stock window once the optics audit has settled its coat. **Retry:** Edmund was asked by Dec 28 and has sent only an auto-reply; with no date by Dec 30, buy #29-608 (5 in stock, its coat covers 1070 nm) once the optics audit confirms it under CW power | B16 |
| Wed Dec 30 | Sterling | send the analyzer's maker the drafted answers (target O2, sample pressure) on the PMP-24 pump (retry) | B18 |
| Wed Dec 30 | Sterling | ask the 117 EB shop lead for a blast cabinet with glass beads the lab may use, and which gauges the shop has (thread plug gauges, a bore gauge for 40 mm, a roughness comparator, a 1 µm indicator, a force gauge) | B21 |
| Wed Dec 30 | Sterling | answer Xometry's hold on the five bought pieces (the Dec 19 review has the reply and a corrected model ready); released after Jan 11, each day moves first tracks a day | section 6 |
| the day the carrier asks | Sterling | pay the import fee on the used stage and on its supply and cable, and write each delivery into the ledger | section 6 |
| about Dec 30 | whoever unpacks it | measure the Wiegmann box (studs, holes, door edge, wall) | B6 |
| about Dec 30, and by Jan 8 | whoever unpacks it, then a student | read whether the trace analyzer has a pump and a flow meter fitted; if it has no pump, read its flow at 5 to 10 mbar with the first inert gas on hand | B18 |
| Sun Jan 3 | Sterling | decide: which open PRs' picks stand, the cuts for the cap, the chiller, the O2 sensor, the bench and the vacuum's nameplate | B3, B9, B5, B18 |
| Sun Jan 3 | the list's maintainer (a `@claude` run can do it) | rebuild the list with the PRs' adds and cuts, the powder, the in-stock swaps for the station and the seven backordered AutomationDirect lines, sellers on the no-vendor lines, the held lines marked, the Wiegmann's lines, and round 6 in place of the rev A board the rebuild brings back | B1, B2, B3, B4, B5, B6, B10, B11, section 3.6 |
| Mon Jan 4 | Sterling | name an owner for each piece of work in section 6's table of uncounted work (the Dec 19 review asked for a commissioning, a controls, a cooling, a CAD and a fab lead by Dec 21; no file names them) | section 6 |
| Mon Jan 4 | Sterling and the four students | each student's hours for Jan 6 to Feb 12, and which 117 EB machines each is signed off on (book the sign-offs for Jan 6 to 8); with them, which of T3's pieces to buy rather than make | B20 |
| Fri Jan 8, Jan 13 at the latest | two students | the used stage's acceptance test on a PC (about 3 h) once its cable is in; read the last day for a return off the order, and open any return by Jan 22 | section 6 |

**Readiness: ready after named changes.** The Jan 4 order can go once the list has (a) in-stock parts for B1, B2,
B16 and B19, (b) the powder, the open PRs' lines and a decision on the oxygen sensor, (c) its held lines marked so
the office skips them, (d) the cuts of section 5, and (e) a seller on each no-vendor line and a plate that can be
ordered (B10, B11). Round 6 and the head's supply should not wait for Jan 4 at all, if the card can take them, and
the requests of finding 3 should go out this week, the question to the four students and the one to the 117 EB shop
(B21) among them. As it stands, about half the list by value (233 of 384 lines) can be placed as written; the other
151 lines each need something first (section 3.8). `out/jan4-changes-audit8.csv` has the line changes in the list's
own columns, for whoever rebuilds it: in a trial merge 135 of its 154 rows went in as they stand and 19 need a hand
edit (section 3.6).

**For the machining that starts Jan 4 to 6:** 117 EB opens on Jan 6 (`shop/break-plan.md`), and by the repo's record
of Dec 22 none of the shop stock has been bought (the ledger has no stock row). By the list's own notes, stock
ordered on Jan 4 is in hand between Jan 7 (McMaster-Carr, 7 lines) and Jan 13 (Speedy Metals, 22 of the 59 stock
lines; Bolt Depot's fasteners Jan 12). So the first week of the term is CAM, the cabinet's rails and the few pieces
whose stock comes first, and in the leveled plan the people have almost nothing to do on Jan 8 and 11. Nothing in
this audit holds the CAM. Two things hold cutting: the gas panel's plate cannot be ordered as written (B11), and the
Wiegmann box has to be measured before its cut piece is released (B6). The thread gauges the shop plan wants from
the first tapped holes are on no list (B21). Only a card order of the stock and the frame
this week moves the first chips into the first week (section 6: two working days of first tracks with four people
when everything else is on time).

## 11. Files

| file | what |
|---|---|
| `checks/dk_mouser_read.py` | Digi-Key and Mouser reader (read-only; trims the stored values, B15) |
| `checks/schedule_model.py` | the activity network; `out/schedule.md` and `out/schedule.json` are its output |
| `checks/schedule_mc.py` | the same network sampled 2,000 times, with each action on and off; `out/schedule-mc.md` |
| `checks/budget_check.py` | the cap arithmetic; `out/budget.md` |
| `checks/open_pr_lines.py` | the open PRs' buys against the list; `out/open-pr-lines.csv` |
| `checks/merge_estimate.py` | the four PRs applied to the list line by line; `out/merge-estimate.md`, `.json` |
| `checks/line_check.py`, `checks/verdicts.csv` | the join and my verdicts; `out/line-check.csv`, `out/line-check.md` |
| `checks/path_lines.py` | the line check along the path; `out/path-lines.md` |
| `checks/list_vs_bom.py` | the list against the BOM, the ledger and itself; `out/list-vs-bom.md` |
| `checks/lead_check.py` | each line's assumed lead against the lead its vendor's page showed; `out/lead-check.md` |
| `checks/shipping_estimate.py` | shipping sized by counting vendor orders (assumed charge per parcel); `out/shipping-estimate.md` |
| `checks/orderable.py` | each line under the first thing that would stop the office placing it; `out/orderable.md` |
| `checks/people_check.py`, `out/shop-hours.json` | the shop's pieces and the assembly leveled against one pool of people; `out/people-check.md`. The JSON is the design's own hours for each piece, dumped from the repo's piece table |
| `checks/people_mc.py` | the sampled cases of `schedule_mc.py` leveled the same way, for four, three and two people; `out/people-mc.md` |
| `out/dk-*.jsonl`, `out/mouser-*.jsonl` | API reads, Dec 28 and 29 (`-recheck` files are the second reads) |
| `out/vendor-reads-a.csv`, `out/vendor-reads-b.csv`, `out/vendor-notes-a.md`, `out/vendor-notes-b.md` | vendor-page reads, Dec 28, one row a list line, and the helpers' notes |
| `out/vendor-reads-c.csv`, `out/vendor-notes-c.md` | the pages that refuse the runner, read through the lab's browser rig (third pass) |
| `checks/no_vendor_sellers.py`, `out/no-vendor-sellers.csv`, `out/no-vendor-sellers.md`, `out/vendor-notes-d.md` | a seller for each line with no vendor (a helper's reads of Dec 29, with its notes), recounted against the list; `out/dk-no-vendor-recheck.jsonl` and `out/mouser-no-vendor-recheck.jsonl` are my own re-read of 13 of its rows |
| `checks/proposed_changes.py`, `out/jan4-changes-audit8.csv` | this audit's line changes in the list's own columns (154 rows): a proposal, applied to nothing |
| `checks/merge_test.py` | the list's builder run in a temporary copy: the committed list against a rebuild, and a trial merge of the change file; `out/merge-test.md` |
| `out/rereads-dec29.md` | my second reads of the vendor pages behind B2, B11 and B16, the lines of the control program behind B18, the API read of the substitutes and the few-left parts at 01:11 UTC, and a last read of both at 02:08 to 02:10 UTC (nothing moved but one count) |
| `out/in-stock-equals.csv`, `out/vendor-notes-f.md` | an in-stock equal for each backordered AutomationDirect line (a helper's reads of Dec 29 with its notes; the last two columns are this audit's recommendation and its own second read) |
| `checks/sample_line.py`, `out/sample-line.md`, `out/sample-pump.md` | the flow the box's pressure would push through the trace analyzer's sample line (an estimate), and the maker's and one seller's lines behind it (last pass) |
| `out/coverage-dec19-review.md` | a helper's table of the Dec 19 review's 98 items against this report (last pass); the ten gaps it found are in section 9 |
| `out/coverage-other-reviews.md` | the same for the assumptions audit, the system review and the ablation study (92 rows; partial, as its own header says) |
| `out/jlcpcb-notices.md` | the board factory's notices that bear on round 6's order and on a re-spin: titles, dates and the lines quoted |
| `out/retry-dec29.md`, `out/dk-retry-recheck.jsonl`, `out/mouser-retry-recheck.jsonl` | the retry's reads and checks: branch heads, every script rerun, the hand sums, B15 again, Sterling's Dec 28 comments, Edmund's Ø100 mm windows, and the last stock read through the APIs and on AutomationDirect's pages (section 12) |

## 12. The retry's checks (Dec 29, from 02:20 UTC)

The first run stopped at 02:10 UTC with its last commit pushed (`93a4b383`). The retry was run by a different
model. It did not redo the first run's reads or reviews. It checked what the first run had left to check, and
read the few things that came in after the cold pass. Its evidence is in `out/retry-dec29.md`.

| check | result |
|---|---|
| Have the branch heads moved past the commits the task names? | No. All thirteen were as named at 02:25 UTC, and PR 653 was at `43c39a4`, as the report says. |
| Do the scripts give the stored outputs? | Yes, byte for byte, for all 20 outputs, the two 2,000-draw runs included (02:22 to 02:27 UTC). This shows the files are what the scripts give, not that the scripts are right. |
| Does the list add up as the report says, counted by hand? | Yes. 384 lines to buy, $25,571.41. As the list stands, with the box, the 15 V pair and round 6, the plan is about $577 over the cap (B9). |
| Does `scripts/vendor_api.py digikey` still fail (B15)? | Yes: HTTP 401 at 02:30 UTC. Mouser's half works. The stored values carry a character that is not a letter or a digit, so they need storing again. |
| Has anything come in since the cold pass that the report missed? | Sterling's two comments on PR 294 of Dec 28. They say Edmund has been asked about the window and has sent only an auto-reply (B16), and that the analyzer's maker answered about the sample pump while the lab's reply is still a draft (B18). Cloudray's CW-6000DN is ruled out, which the list's line 156 already allows for. Nothing else in them bears on FT-1's list. |
| Is there a better in-stock window than the last #29-605? | Yes. Edmund's #29-608 is the same size, flatness and material, with the YAG-BBAR coat (R < 0.25 % at 1064 nm, band 500 to 1100 nm). It shows 5 in stock at $920, read twice (02:31 and 02:51 UTC, the second time also through a search for the stock number). B16's swap is now #29-608, once the optics audit confirms the coat at 1070 nm under CW power. |
| Does any vendor's order pass the card's $3,500 once this audit's changes are in? A purchase order takes 5 to 15 office days. | No. In the trial merge with `out/jan4-changes-audit8.csv`, AutomationDirect comes to $3,117 (48 lines) and Digi-Key to $2,920 (45 lines). The list builder's own `over_3500` check is empty, and ME Orders' lines pay no sales tax. AutomationDirect has only about $380 of room, so run that check again when the list is rebuilt (`out/retry-dec29.md`, section 9). |
| Are the items Sterling's note lists as not bought still in stock? | Yes, all five, at the vendor the list names (02:34 to 02:47 UTC): the eyewear (140 at Thorlabs on Dec 28; its page cannot be read from the runner today), the two 15 V supplies, both chillers, the 80/20 profile and the laser cord. Decisions hold them (B7, B8, B9), not stock. The build powder is also still in stock at its seller (B4). `out/retry-dec29.md`, sections 10 and 11. |
| Has the stock behind B1, B2, B8 and B19 moved since the first run's last read? | No. The same 26 API reads at 02:34 UTC differ only in one connector count. The thermocouple is still at 3, the key switch's substitute at 24, and the head's supply at 19 and 38. AutomationDirect's 14 pages at 02:39 UTC give the same backorder dates and in-stock equals as at 00:55 and 01:19 UTC. |

No rating changed, and the readiness line stands.
