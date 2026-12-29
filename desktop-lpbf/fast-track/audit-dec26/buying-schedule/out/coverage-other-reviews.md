<!-- A helper agent's table (Dec 29, 01:43 to about 02:10 UTC), copied as it was written. It is partial in the
ways its own "What I read" table says. The items at the top were each checked again by the audit's author against
the reviews' own lines before they went into the report (README, section 9). -->

# Earlier reviews against audit 8 (buying, budget, schedule), review item by review item

Written 2026-12-29, 01:43 to about 02:10 UTC. Read-only: nothing in the repository was changed and no repo
script was run.

**The report was being edited while I read it.** I searched `audit-dec26/buying-schedule/README.md` between
01:51 and 02:03 UTC; its file time moved from 01:41 to 02:02 in that time. Three things I had as "not covered"
were added to it meanwhile and are marked covered below: the trace analyzer's sample pump (now in B18), the
RTC4-and-PC fallback (now in B8) and the CW-6000 bought after all (now in section 5's "In no total above"). The
"covered?" column is the report as it stood at 02:03:58 UTC (its file time); the topics of the top list and of
the "no" rows were searched again in that version and were still absent. I cite finding ids and section numbers, not line numbers, because the lines move.

**Scope (narrowed by the coordinator at about 01:50 UTC):** only items that name (a) something to buy, borrow or
make that first tracks or the tensile bars need, (b) a lead, delivery, approval or decision with a date, or (c) a
step or test whose failure would cost about a week or about $500. Design-only items are counted, not listed.

**What I read, and how completely**

| review | read in full | read in part | not read |
|---|---|---|---|
| assumptions audit (`7df1093`) | `areas/CST.csv` (25 rows, every field), `areas/CST-notes.md` | `README.md`: lines 1-134 and 395-469 in full, lines 135-394 only through a search for prices, orders, leads and dates. `areas/EHS, GAS, POW, CTL, PW, STR, THM .csv`: a keyword filter (prices, buy, order, lead, stock, approval, dates) showed 89 of their 209 rows, with long fields cut at 110 to 230 characters. The seven `*-notes.md` of those areas: only the lines the same kind of search returned (about 55 lines, cut at 300 characters) | `areas/LAS.csv` and `LAS-notes.md` (see below; I checked one quoted line of the notes); `recompute/`, `out/`, `method/` |
| system review (`43c39a4`) | `7-changes.md`, `6-people.md` | `README.md`: lines 19-87 (the answer and the findings table) and 780-826 (S8 to S10). `1-interfaces.md` to `5-software.md`: only the 45 lines a keyword search returned | the rest of `README.md` (the write-ups of S1 to S7 and S11 to S13; their changes are rows of `7-changes.md`); `checks/` |
| ablation study (`1edb650`) | `candidates.csv` (40 rows, fields cut at 150 characters) | `README.md`: lines 14-95 and 149-284 (the answer, the lean set, over- and under-engineered, recommended changes) | `README.md` lines 96-148 and 285-434 (the ablation table, method, ORC data, caveats); `design.md`; data folders |

**Rows from a stopped sub-agent.** I started seven sub-agents at 01:45 UTC; the coordinator stopped them. One
left a first batch, `/tmp/work/agentI/parts/B-rows-1.md`: 15 rows on the LAS area only (it had not reached POW
and wrote no summary). Those rows are in the first table marked **(h)**, shortened, and are unfinished work: I
re-checked two of them (the cover slide's list line 228 and the report search for it; the chiller lines 14 and
156) and none of the others.

## Not covered, or only partly, and could cost a week or about $500 (most serious first)

1. **A hot-work permit and a UL 2011 field evaluation by the Fire Marshal's office.** Assumptions audit, EHS-33
   (`areas/EHS.csv`), also CST-20's "EHS field evaluation" and the README's EHS and LSO table ("Hot work and
   field evaluation: none ... not asked"). "If a field evaluation is required: weeks and unknown cost; FT-1
   cannot run powder until it passes"; "the one safety approval with no engineering workaround"; the office "has
   no recorded contact at all". The report's B17 has the unsent EHS request and its float, and never names the
   Fire Marshal, a field evaluation or hot work. At PR 294's head `day0/README.md` section 2 drafts both
   questions and line 10 says "nothing here has been sent". EHS-17 belongs with it: "If EHS wants a full dust
   hazard analysis (NFPA 660 Ch 7) before powder: weeks".
2. **What it costs if the Laser Safety Officer does not accept Class 1 with no barrier.** Assumptions audit,
   EHS-01, EHS-12, EHS-16 (`areas/EHS.csv`; README's "ranking" and EHS and LSO table). "LSO picks a fallback:
   +$2,000-3,000 (curtain, no delay) or +$3,720-4,500 and +4.6 wk (PLSP-02 before first light)"; "If the
   'emission light' means the lit sign outside the strip doors: +$500". B17 covers the unsent request and the
   days a late answer costs; no row of section 5's "In no total above" carries a "no", and the 4.6 weeks is in
   no what-if. The list has the NOTICE sign and the signal tower (lines 271, 260) and no lit sign or curtain.
3. **The scan programs are still refused by the controller.** System review, S12 and F13 (`README.md` findings
   table; `7-changes.md` section 3): "The committed scan programs end a build on this path after a few layers";
   "Open: the programs still break the rules (F13)" ("no zero-length or 20 µm marks from the hatch generator").
   A program the first builds need, not yet written, in nobody's hours. The report does not name it: section 6's
   "work on the path that no schedule counts" lists the Dec 19 review's work only. Not checked at PR 294's head.
4. **The scan head's bench test inside its return window has no written way to run.** System review, A8
   (`7-changes.md` section 7): the test "has to fall inside its return window (Jan 21-25 ...)"; "`EXECUTE` needs
   the board armed, and arming needs 24 V on IN1 to IN3, a beat on IN4, a RESET press and a limits block
   loaded", so "either the test is written with `GOTO` steps, or the bench set has three 24 V jumpers and the
   bring-up kit's beat". B8 has the dates (one to five working days of margin) and section 8 asks for another
   way to drive the head; neither says what the bench set or the test needs. Not checked at the head (the test is
   in the Dec 19 review, which the other helper reads).
5. **The cover slide on the list is uncoated; the optics and back-reflection analyses assume a V-coated one.**
   Assumptions audit, LAS-10 (`areas/LAS.csv`; README "Also consequential"). "A V-coated slide is about $200-400
   (estimate)"; "Decide before ordering B0096". Not in the report. List line 228 still buys two uncoated Esco
   P140040 at $122.49, with the note "the optics reviewer's change file leaves it as the plan has it". (h),
   re-checked.
6. **The bought powder may not flow through the hopper's slit, and no flow check is planned or tooled.**
   Assumptions audit, POW-14 (`areas/POW.csv`; README day-0/1 measurement 7). A commercial 20-63 µm AlSi10Mg
   "gave NO flow in the Hall and Carney funnels"; "If the bought lot has Carney flow over ~20 s/50 g or no flow,
   expect arching at 1.5 mm: needs a wider slit with the shutter, or the piston feed". B4 covers buying the
   powder only. No funnel in `jan4.csv`, `bought.csv`, `decisions.csv` or `adds.csv`.
7. **The check-valve cut is offered without its condition, and against B18's own sample-flow estimate.**
   Ablation study, G3 (`README.md` "What can go"; `candidates.csv`): drop the exhaust check valve and two
   fittings ($183) "once the door seam passes a leak test"; without it "the box sits at the building exhaust's
   pressure instead of +5 to +10 mbar". Assumptions audit, GAS-26: "box pressure below 7 mbar at the sample port
   starves the analyzer: G8 ($791) becomes a must-buy". Section 5 counts the valve among the study's "four more
   cuts, $478 in all" with no condition; B18 (as extended at about 01:56 UTC) finds the box's 5 to 10 mbar
   barely feeds the analyzer and the pump is "6-8 weeks".
8. **If IPG says the laser has no back-reflection protection.** Assumptions audit, LAS-18 and LAS-19 (h); the
   ablation study's "Confirm the laser's back-reflection protection". "adding a return photodiode (~$1,000
   estimate) or isolator first". Section 6 has the unsent question; the cost of a "no" is in no table.
9. **The T3 scan cone against the window's clear aperture.** Ablation study, "Under-engineered": "Below
   k = 0.72, use a window with at least 95 mm of clear aperture or trim the T3 field" (the Ø100 window has
   90 mm). Not in the report, whose B16 has the $905 window bought "this week". Not checked at the head.
10. **PR 505's questions to the Laser Safety Officer.** System review (`7-changes.md` section 8; `6-people.md`
    5.1): its drafts "put three questions to the LSO that block the first emission (LSO-L4, L5 and L7)", and
    LSO-O5 decides whether a held build may go on. B17 covers `day0/`'s request; the report says of PRs 505 and
    508 "Not checked". Each is an answer on the same path as B17's gates.
11. **Smaller, each under a week or near $500:** the O2 monitor's bump-test kit, eyewash and first-aid kits
    (EHS-32: "$1,131 not spent now; each comes back the day EHS asks"); the PL d relays (README risk 2: "one or
    two Dold LG5925 relays ($143-286), which aren't under the cap"); a T3 build that may not fit one attended day
    (PW-15: "above about 14 h the build needs an overnight pause plan"); the hopper that holds less than a build
    doses (POW-11, POW-05); the ablation study's 134 h of assembly and commissioning against B20's 101 h.

## 1. Assumptions audit (`7df1093`, `desktop-lpbf/fast-track/assumptions-audit/`)

Counts: CST, all 25 rows are below. Seven other areas: 209 rows, of which 120 never matched the keyword filter
(I did not see them) and 89 were shown; 53 ids are cited below and the other 156 were skipped as design-only,
superseded or under the threshold (not listed). CTL-35 and THM-32 are cited from the README; they are not rows
of the area files at `7df1093`. LAS: 31 rows, of which the stopped sub-agent's 15 rows name 15 ids; I judged
none of the rest.

| # | where (file, id or line) | the item, in one sentence | who and by when, in the review's words | covered by the audit report? | what the files at PR 294's head show | could it cost a week or about $500? |
|---|---|---|---|---|---|---|
| 1 | `areas/CST.csv` CST-01, CST-02 | The `now` total and its headroom ($253.73, then $49 in the README) with no contingency. | "any single miss above that breaks the cap" | yes: B9, section 5 | - | - |
| 2 | CST-03 | The `later` total, $24,531.24, sizes the follow-on budget request. | none | no: outside the report's scope (nothing first tracks or the bars need) | not checked | no |
| 3 | CST-04 | BYU shop time, $9,460.97, is labor and outside the cap "by rule". | "Only matters if Sterling's cap rule changes" | no: the report never states the shop's hours as a cost outside the cap (B20 counts the hours) | not checked | no, by the rule |
| 4 | CST-05; `areas/EHS.csv` EHS-26; CST-notes "Cheap measurements" | The lab's vacuum must pass its nameplate check and have its maker's written OK for AlSi10Mg, or a $3,190 vacuum is bought. | "Day 0: read the Nilfisk's nameplate (minutes, $0)" | yes: B9, section 5 ("In no total above"), section 6's approvals table | - | - |
| 5 | CST-06 | The T3 well block from Xometry at $256.99 with the bore in the price, "re-quote before ordering". | "Ask Xometry to re-quote MK-24-S with the bore callouts" | yes: section 8 (Box and shop programs): bought Dec 18 with the bore in its price; `shop/README.md` still says wire EDM | - | - |
| 6 | CST-07; EHS-18, EHS-19, EHS-20; README risk 1 | FT-1's first cylinder is a third in the booth and the second on a manifold needs the industrial hygienist's OK. | "T3 bed ... stays in now only if EHS answers by Jan 11"; "ask EHS in writing about a third cylinder" | yes: B14 | - | - |
| 7 | CST-08, CST-25; CST-notes | The used laser's 30-day guarantee runs from delivery; first power comes weeks later. | "Ask OCO for 30 days from first power"; "Delay of first power past Feb 4 loses the guarantee" | yes: B7, section 6's window table | - | - |
| 8 | CST-09 | The used scan head's return window "closes Jan 17-21; pair test ... on Dec 29". | PR 563's dates | yes: B8, section 6's window table | - | - |
| 9 | CST-10 | The used recoater stage: last unit, import fee an estimate, "test the day it lands". | "30-day returns buyer pays" | yes: section 6's window table; section 5's "In no total above" (the stage failing after its window; duties); section 9 "Known and fixed" | - | - |
| 10 | CST-11; README risk 3 | The chiller's stock, ship-from, freight and return terms were unread ("Not in Stock, Consult"). | "Phone Cloudray for ship-from and date" | yes: B5 and B9 (the list now names another dealer, lines 14, 156, 157; "which CW-6000 it ships" is in section 6's table) | - | - |
| 11 | CST-12, CST-15, CST-16, CST-17; CST-notes "Inconsistencies" | The break plan's dates (first tracks Jan 14, first coupons Feb 4) rest on a requisition for new stages that the budget no longer buys. | "Current for cost: the budget. The schedule is stale." | yes: section 6 (its own network), section 9 item 4; section 5 ("no purchase order is needed") | - | - |
| 12 | CST-13 | The card's $3,500 limit; a line above it "becomes a PO (adds 1-3 weeks)". | none | yes: section 5 | - | - |
| 13 | CST-14; CST-notes | The office's ordering lag and whether it places orders in the break. | "Day 1: confirm with the ME office whether it places orders Dec 21-23 and Dec 28-30" | yes: section 6's approvals table (the ME Orders approval, "no record"); the break question is past | - | - |
| 14 | CST-18, CST-19; README "Schedule" | Four hours a person a day from Jan 6, self-stated; the shops shut Dec 18 to Jan 5. | "At 2 h/day instead of 4 from Jan 6, first tracks past Jan 15" | yes: B20 | - | - |
| 15 | CST-20 | The outside gates (Laser Safety Officer, Facilities, beam dump, "EHS field evaluation") land Jan 11-13 with no date from any. | "Any gate after Jan 13 moves first tracks one-for-one" | partly: B7 and B17 have the gates and their floats, and the dump was replaced and bought; missing: the field evaluation (row 30) | see row 30 | see row 30 |
| 16 | CST-21, CST-22 | Sales tax on card buys and a 3 % price drift each exceed the headroom. | none | yes: B9, section 5 | - | - |
| 17 | CST-23 | Xometry's and SendCutSend's made pieces: instant quotes, economy pieces made abroad ("customs risk"). | "Re-make from overseas misses the Jan 7 FT-0 date; domestic +700" | yes: section 6 (Xometry's five pieces and the question on hold), section 3.3 | - | - |
| 18 | CST-24; `areas/GAS.csv` GAS-21 | Powder, argon beyond the first fill, consumables and a contingency are not in the cap ("$149-463 a build" of argon). | "One extra cylinder fill or powder reorder (about 100-300) exhausts headroom" | partly: B4 (powder), B9 (no contingency); missing: argon refills as a cost in no total | not checked | no: "about 100-300" a fill |
| 19 | README risk 2; `areas/CTL.csv` CTL-12; EHS-11 | The interlocks reach PL c, not PL d; "PL d needs one or two Dold LG5925 relays ($143-286), which aren't under the cap". | "Put both, and PR 500's PL finding, to the LSO" | partly: B17 (the stop time holds the numbers sheet) and B2 (the two safety contactors are on the list); missing: the relays and the PL question as part of the request | not done: no Dold or LG5925 in `jan4.csv`, `bought.csv`, `decisions.csv`, `adds.csv` | no for the part; a week if the officer asks for PL d (not sized by the review) |
| 20 | README "Cheap measurements on day 0 or 1" (14 rows); `GAS-notes.md`, `CTL-notes.md` "Cheap measurements" (searched lines only) | The day-0/1 checks need a clamp meter, a hygrometer, a fast photodiode with a scope ("DET10A2 (~$500, an option)"), a Carney funnel, a balance, a 1 µm indicator, a force gauge and a handheld percent O2 meter ("about $100-200"). | "day 0 or 1" | partly: B21 (indicator, force gauge), section 4 (scope and bench supply, a borrowed anemometer), B19 (the power check); missing: clamp meter, hygrometer, photodiode, funnel, handheld O2 meter | not on `jan4.csv` (searched each but the O2 meter); the balance is "the lab's" in PR 517's decision rows (the report's `out/open-pr-lines.csv`) | no, each is small but the photodiode ("~$500"); see row 36 for the funnel |
| 21 | README risk 6; CTL-35; CTL-10 | If the board misses its bench gate, the fallback is an RTC4 card and a Windows PC ("$414.99 refurbished", or a loan). | "ask CAEDM for the loan PC now"; "passes its Jan 12 bench gate" | yes: B8 (added in the last pass, about 01:57 UTC); the request to borrow a PC "now" has no row | `decisions.csv` rows L5b and C1: "defer ... only if the scan controller board (A30) misses its Jan 12 bench gate" | - |
| 22 | CTL-10 | The controller needs "20-40 h to first traces plus 20-40 h to match RTC4 behavior" of bench time. | "more than ~2 working weeks of bench time" flips it | partly: B8 gives the bench list about five days; these hours are not set against B20's pool (not checked whether the 101 h include them) | not checked | yes, if the hours are real and uncounted: 40 to 80 h is 2.5 to 5 days of four people at 4 h |
| 23 | CTL-02; EHS-10; README risk 2 | The stop time given to the Laser Safety Officer credits 20 ms; "The laser drops diode power within 500 ms, or 1,000 ms with one loop failed". | `EHS-notes.md`: "Ask IPG the interlock response of the unit (500 ms): $0, email" | yes: B17 (the numbers sheet is on hold over the stop time); the question to IPG is not named | - | - |
| 24 | EHS-01, EHS-12, EHS-16; README EHS and LSO table | The officer has not accepted Class 1 or "no service barrier"; a "no" costs a curtain, a barrier or a lit sign. | "+$2,000-3,000 (curtain, no delay) or +$3,720-4,500 and +4.6 wk (PLSP-02 before first light)"; "+$500" | partly: B17 (request unsent, float); missing: the cost and the 4.6 weeks of a "no" | not asked: `day0/README.md` line 10; no curtain or lit sign in `jan4.csv` | yes: up to $4,500 and "+4.6 wk" |
| 25 | EHS-14 | First light at S2 runs as Class 4 until the officer's seam check; it "Requires the LSO present or approving at S2; the schedule gives no date for that". | "S2 slips by the review time (5-15 working days modeled)" | partly: B17's gate is an answer by Jan 13; the officer's own check at S2 has no row | not checked | yes, a week if the officer's day is late |
| 26 | EHS-15; README "LSO review time" | The officer's review takes "5-15 working days". | "request goes out day 0" | yes: B17 | - | - |
| 27 | EHS-13, EHS-31 | Three pairs of eyewear ($652) and the lockout kit, one more plug lockout in PR 505. | none | yes: section 8 (Interlocks and laser safety), section 5 | - | - |
| 28 | EHS-17 | "EHS has approved the lab's aluminum work" is Sterling's statement; no reply is on record. | "If EHS wants a full dust hazard analysis (NFPA 660 Ch 7) before powder: weeks" | partly: B17 and B4 (the powder request and the storage question); missing: the analysis as a case that takes weeks | not asked: `day0/README.md` line 10 | yes: "weeks" |
| 29 | EHS-21; GAS-28 | A room O2 monitor is bought now although EHS did not ask for one. | none | yes: B18 names it on the list and its stock | - | - |
| 30 | EHS-33; README EHS and LSO table | A hot-work permit and a UL 2011 field evaluation are assumed not required; nobody has asked the Fire Marshal's office. | "If a field evaluation is required: weeks and unknown cost; FT-1 cannot run powder until it passes" | partly: B17 (the EHS request is unsent); missing: this approval and this office | drafted, not sent: `day0/README.md` section 2 (lines 123, 142) and line 10 | yes: "weeks and unknown cost" |
| 31 | EHS-25, EHS-27, EHS-28, EHS-34 | The extinguisher, respirators and powder cabinet are counted as owned; each has a check ("+$4,906" if all fail). | "a fit-test queue is the schedule risk" | yes: B9, section 5 ("up to +$1,716"), B17 (respirators, fit tests) | - | - |
| 32 | EHS-32 | The bump-test kit, eyewash and first-aid kits are put off: "S28 $250 + S27 $211 + S23 $670". | "each comes back the day EHS asks" | no (the last pass read the cap plan's "later" rows and names only the pump) | `decisions.csv` rows S23, S28, S27: "defer"; S23 "before the room O2 monitor's first scheduled bump test (within the first month)" | yes, $670 if asked; "none moves the schedule" |
| 33 | EHS-24 | EHS may want a floor stand for the cylinder in place of wall brackets. | "+$440 (G10b)" | no | not checked | no |
| 34 | GAS-18, GAS-19, GAS-20 | A T3 build takes more than one cylinder in every recompute (15 to 23.7 std m³). | "read the regulator's gauge before and after the first purge" | yes: B14 (one bar at a time on one cylinder; the fourth-cylinder question) | - | - |
| 35 | GAS-22 | The Dwyer RMC-104 flowmeter and its regulator for 86 L/min. | none | yes: sections 3 and 6 (line 230, "1 to 2 weeks") | - | - |
| 36 | `areas/POW.csv` POW-14; README measurement 7; `POW-notes.md` | The bought lot may not flow through the 1.5 mm slit; the check is a Carney and Hall funnel on arrival. | "Day 0, on arrival, in the glovebox bag ... (balance P4 + a cup and cylinder, under $200)"; if it fails, "needs a wider slit with the shutter, or the piston feed" | no (B4 is the purchase only) | no funnel on any list (`jan4.csv`, `bought.csv`, `decisions.csv`, `adds.csv`) | yes: a remade hopper or feed |
| 37 | POW-01, POW-15 | The build powder: 10 kg, "$830 + $50-150 freight", on PR 517 only. | "no powder, no first coupons" | yes: B4 | - | - |
| 38 | POW-11, POW-05, POW-02; README risk 7 | The hoppers hold less than a build doses (T3: 198 g against ~175 g; Ø40: 56 g against ~27.5 g usable). | "a second fill or the doser line (~$1,000)"; "the 60 mm rim fixes it" (PR 511) | partly: section 4 lists PR 562's tall-module hopper as missing; the shortfall and a written refill step are not named | not checked | no if the taller hopper is made; "~$1,000" for the doser line |
| 39 | POW-22 | Powder drying needs a vacuum oven ("P3, $1,800 + $600-1,000 pump"). | "drying plan and day-before step" | partly: counted in bulk through PR 517's rows (B3); the report's text does not name the oven or PR 517's "no drying" decision | the report's `out/open-pr-lines.csv`, row P3: "later ... each build takes fresh powder from a sealed container" | no while that decision stands |
| 40 | POW-18, POW-29; `GAS-notes.md` "Open PRs" | A 63 µm sieve (P5, "~$190") after every build; PR 517 also adds a cylinder switchover ("about $1,974"), a spare analyzer cell ("$572") and span gas with its regulator ("$121 and $410"). | none | partly: as row 39 (PR 517's rows are counted in bulk in B3; the sieve is "the lab's", the span gas "later") | the same file, rows P5 and G5b; the switchover and the cell: not checked | no while they stay `later` |
| 41 | GAS-24 | The used trace analyzer's range may be 0-10,000 ppm (±100 ppm at a 1,000 ppm gate). | "a different listing, +$0-300" | partly: section 6's window table has its first test and return date; missing: reading the range on arrival | not checked | no |
| 42 | GAS-26 | The analyzer needs 0.1 psig at its inlet; below 7 mbar "G8 ($791) becomes a must-buy". | none | yes: B18 (added at about 01:56 UTC), sections 4, 5 and 6 | - | - |
| 43 | GAS-10 | Industrial argon has no O2 spec; UHP is "+$140 a build". | none | no | not checked | no |
| 44 | `areas/PW.csv` PW-15, PW-12; README risk 8 | A three-bar build is 5.5 to 11 h by the design and 18.5 h by the recompute. | "A 12 h build is past one attended day; above about 14 h the build needs an overnight pause plan" | no (section 6 ends on the day the bars are printed) | not checked | no: a day, and the first builds are one bar |
| 45 | `areas/STR.csv` STR-09 | The bench is assumed to be one already in CB 154. | "bought $769 bench if it fails the checks" | yes: B9, section 9 item 2 | - | - |
| 46 | STR-19; README risk 9 | The piston's $22.79 rails state no class and may tilt the plate. | "Then fit H-class rails or a tilt adjustment" | no (B21 has the indicator the test needs) | `jan4.csv` line 375 buys the same pair | no |
| 47 | `areas/THM.csv` THM-04; README "Also consequential" | No room humidity sensor is in the `now` set; PR 510's program "refuses to arm within 2 K of the supply". | "Measure it with a 20 USD logger on day 0" | no | no hygrometer or SHT45 on `jan4.csv`, `decisions.csv`, `adds.csv`; whether the program on PR 294's branch needs one: not checked | no for the part ($15 to $20) |
| 48 | THM-13, THM-14; README risk 3 | The CW-6000DN draws up to 17.4 A on a 20 A circuit that Facilities is asked for "($500-2,000, outside the cap)". | "if the full-load amps are above 16 A, ask for a 30 A circuit (about $500-1,000 more)" | yes: B7 and section 5 ("whether it counts toward the cap is Sterling's call"); the amps are not named | done: `jan4.csv` lines 14 and 156 name 110 V versions at up to 6.7 A and 10.2 A | - |
| 49 | THM-32, THM-07, THM-18 | The chiller came in without a relief, bypass or gauge; the heater bus needs a 20 A F1. | "a $10-35 gauge on day 0" | yes: section 4 (chiller fittings, F1 breaker), section 8 (Cooling) | done: `jan4.csv` lines 147 and 201 | - |
| 50 | README "Open PRs" (PR 528, PR 481) | The request to Facilities rests on PR 528; the atomizer's yield is 10 %, so bought powder is needed. | none | yes: B7, B4 | - | - |
| 51 (h) | `areas/LAS.csv` LAS-10 | The cover slide on order is uncoated; the analyses assume V-coated. | "Decide before ordering B0096"; "$200-400, estimate" | no | not done: `jan4.csv` line 228 (re-checked) | yes, about $500 |
| 52 (h) | LAS-30, LAS-29 | The laser rejects "1,060 typ / 1,790 high" W; the cooling was judged against the larger chiller only. | none | yes: section 5's "In no total above" (added at about 02:02 UTC: the CW-6000 after all, "about +$1,650 with freight"), and B9's $798 cut; the heat figure against the CW-5200's 1.43 kW is not set out | `jan4.csv` line 14 carries the condition (re-checked) | - |
| 53 (h) | LAS-29 | The laser's water figures are a sibling's; "The laser's actual manual is not in hand". | "Ask IPG with the serial for ... water spec" | partly: B5, B9, B7; missing: the question to IPG | `day0/README.md`: the drafted question has no water item | no |
| 54 (h) | LAS-18, LAS-19 | IPG publishes no return limit; without protection a photodiode or an isolator comes first. | "Day-0 check: read STA over RS-232"; "~$1,000 estimate" | partly: section 6 (the unsent question, the mount not drawn); missing: the cost of a "no" | `day0/README.md` line 10: nothing sent | yes, if the answer is no |
| 55 (h) | LAS-28 | The guide laser's class is the sibling's sheet; Class 3R would change the open-box rule. | "on arrival" | partly: B17; missing: that the class is unread | no label read on record | yes, if 3R (not sized) |
| 56 (h) | LAS-21 | The in-stock fallback window is coated for 600-1050 nm. | none | yes: B16, section 8 (Optics) | - | - |
| 57 (h) | LAS-04; `areas/PW.csv` PW-07 | The collimated beam's diameter is unverified. | "Read the collimator label on arrival" | yes: section 3.4 | - | - |
| 58 (h) | LAS-01, LAS-11 | Nobody has measured the used laser's power. | "Day 0/1" | yes: B19, section 6's window table | - | - |
| 59 (h) | LAS-01, LAS-08, LAS-24 | The laser, head and lens to buy; the head is a 2003 unit with no manual. | none | yes: sections 5 and 6, B8 | done: `bought.csv` rows L1, L3, L4 | - |
| 60 (h) | `LAS-notes.md` "Open PRs" | PR 563's return terms for the chiller and the used parts. | none | partly: the windows are in B7, B8 and section 6; PR 563 is not named | not checked | not checked |
| 61 (h) | LAS-31, LAS-23, LAS-25; LAS-notes | A power floor that may need a neutral-density filter; spare cover slides; the head's optional range; an NIR card. | "Day 1"; "Under $100" | no (four small items; the thermal paper is a no-vendor line of B10) | no filter or card line on `jan4.csv` | no |

## 2. System review of the scan controller (`43c39a4`, `.../study-rev-a1/review/system/`)

Counts: `7-changes.md` has 71 numbered rows and its section 8; 33 of them are in the 19 rows below. The other 38
are firmware already "done on PR 556", wording, labels or board options, counted as design-only and not listed.

| # | where (file, id or line) | the item, in one sentence | who and by when, in the review's words | covered by the audit report? | what the files at PR 294's head show | could it cost a week or about $500? |
|---|---|---|---|---|---|---|
| 1 | `README.md` S1; `7-changes.md` P1, W1 | The host beat needs "one Pico or Pico 2 and a USB lead", on no list; wire 851 has no return. | "must-fix" | yes: section 4, section 5, B8's Dec 30 card order; the wire's return is not named | - | - |
| 2 | S4; W2, P5, W4 | The station needs a PERMIT RESET button, an optocoupler, a resistor, and a diode for valve G-04. | "must-fix for the button" | yes: section 4 | - | - |
| 3 | S8; P2, F7 | The percent-O2 transmitter back on the first order, or a program path that runs without it. | "should-fix" | yes: B18 | - | - |
| 4 | S9; P3 | The head's ±15 V supply: "a low-ripple one, or filters and a measurement". | "should-fix; a purchase not yet made" | yes: B8, section 5 | - | - |
| 5 | S10; P4 | Six USB serial devices on the Pi's four ports; PR 510's choice of host not carried into the wiring. | "should-fix" | yes: section 4 (a powered hub) | - | - |
| 6 | `7-changes.md` B-7 | The bench gate needs a 2-channel scope, a current-limited 24 V supply and a second Pico. | "before the boards land"; "the bench gate has no float" | yes: section 4 | - | - |
| 7 | `7-changes.md` section 8 | No board is on order; ordered Dec 28 it lands "about Jan 7 to 12", and the head's window "closes Jan 21-25". | "the first round that passes its order checks is the one to order" | yes: B8 | - | - |
| 8 | S7; D1, D2 | The stop times and the "/STOP ... stops in hardware" sentence must be corrected in the request. | "must-fix, before the request is sent" | yes: B17 | - | - |
| 9 | S12; F13 | The committed scan programs are refused by the controller. | "Open: the programs still break the rules (F13)" | no | not checked | yes: unwritten work on the path |
| 10 | A8 | The head's bench test needs `GOTO` steps or a bench set with three 24 V jumpers, the beat and a limits block. | "inside its return window (Jan 21-25, the shop review's dates)" | partly: B8 (the dates); missing: the test's own needs | not checked | yes: the margin is one to five days |
| 11 | section 8; A1, A2 | Before the laser is fired through the board: "W1, W2, F1 to F4, D1, D2, P1, A1 and A2". | "F1, F2, D1, D2 and A2 are in no plan I have read" | partly: P1, W2 (section 4), D1, D2 (B17); missing: the two arrival rules A1 and A2, and that F1 to F4 sit on an unmerged PR | not checked | yes, if found at first emission |
| 12 | S6; A1; `1-interfaces.md` line 38 | The laser's gate input is unmeasured; the lead and the M12 mates "wait for photographs of the laser's rear panel". | "must-fix as an arrival rule" | yes for the parts: sections 3.4 and 3.9 (list lines 221, 263); the rule itself is in row 11 | - | - |
| 13 | S13; F14 | PR 510's hold and resume are not merged with this board's driver. | "Still PR 510's: the merge" | partly: B18 asks which program copy runs FT-1; the merge is in nobody's hours | not checked | not sized by the review |
| 14 | section 8; `6-people.md` 5.1 | PR 505 puts "three questions to the LSO that block the first emission (LSO-L4, L5 and L7)"; LSO-O5 decides on held builds. | none | partly: B17; the report did not check PR 505 | not checked | yes, as B17's gates |
| 15 | C1, C2, C3 | The S2 dump-circle lists "are refused when loaded (`GATE_LONG`)"; the burned grid is refused on the Ø40 limits. | "should-fix" | partly: section 6 has the program's S2 mode as unwritten work (Jan 11); these two refusals are not named | not checked | no: part of the same work |
| 16 | B-1 to B-6; `6-people.md` 5.2 | Bring-up steps to add (a DB-25 loop-back, a meter step, the gate train) and a six-step spare-board list. | "should-fix" | partly: B8 gives the bench list a duration; the steps are not named | not checked | no |
| 17 | A10 | The receiving table powers the trace analyzer in room air; the control plan says its cell "should not sit in air". | "later; for the receiving sheet's owner" | no | not checked | not sized by the review |
| 18 | C4 | Commissioning check 6 "needs a photodiode that is an option and not bought". | "later" | no | `decisions.csv`: the photodiode rows are "defer" | no |
| 19 | W6 | A DC fuse or electronic breaker for the 24 V field group "if the electrician's review asks for one". | "later; not checked against the code" | no (the report names no electrician's review) | not checked | no |

## 3. Ablation study (`1edb650`, `desktop-lpbf/fast-track/ablation/`)

Counts: 40 candidates; 12 are named in seven of the 12 rows below, and the other five rows are README items
with no candidate id. The other 28 candidates are parts the study keeps, options not in FT-1, or safety rows it
leaves alone; I did not check line by line that each kept part is still on the list.

| # | where (file, id or line) | the item, in one sentence | who and by when, in the review's words | covered by the audit report? | what the files at PR 294's head show | could it cost a week or about $500? |
|---|---|---|---|---|---|---|
| 1 | `README.md` "What can go"; S6 | Drop the new bench ($769) "if an existing lab bench can be anchored and passes a tap test". | none | yes: B9, section 9 item 2 | - | - |
| 2 | S1, H2, F1 | Drop eight of ten 45° supports ($218), swap Macor for aluminum standoffs ($57), halve low-load screws ($20). | none | yes: section 5 | - | - |
| 3 | G3 | Drop the exhaust check valve and two fittings ($183). | "once the door seam passes a leak test" | partly: section 5 counts the cut; missing: the condition, and that the valve gives the box the pressure B18's sample flow needs | not checked | yes: B18's pump is $791 and "6-8 weeks" |
| 4 | "The answer" 1; lean set | The lean set saves "$1,235 of the `now` hardware (3.6 %)". | none | yes: section 9 item 6 | - | - |
| 5 | M4 | Keep the exhaust percent-O2 transmitter off the `later` plan ($554). | none | partly: B18 says to buy it; section 9 does not list the study's opposite advice among the earlier conclusions it disagrees with | - | no: B18 already prices it |
| 6 | M6 | Sample pump "off the `later` plan unless the box can't push the sample" ($791). | none | yes: B18 | - | - |
| 7 | M2, M3, H3 | Photodiode, acoustic emission and scope, and the chilled-water loop off the `later` plan ($10,768 together). | none | no: outside the report's scope (the `later` plan) | not checked | no |
| 8 | O2, O5; "Recommended changes" | Add a 1° tilt shim ("about $50 (estimate)") and a 2° wedged window ("to quote"). | none | yes: section 8 (Optics), section 6 (the tilted mount is not drawn); no price or lead for the wedge | `jan4.csv` line 6: a quote-only row, "not on this list" | - |
| 9 | "Under-engineered" | Check the T3 scan cone against the window's 90 mm clear aperture. | "Below k = 0.72, use a window with at least 95 mm of clear aperture or trim the T3 field" | no | not checked | yes: the window is $905 (line 227) |
| 10 | "Under-engineered" | "Confirm the laser's back-reflection protection" with IPG. | none | yes: section 6 | - | - |
| 11 | "The answer" table | Assembly and commissioning: "134 h" as drawn, 90 h lean (estimate). | none | partly: B20 levels 101 h of assembly and checks; the two figures are not compared | not checked | no: 33 h is about two days of four people at 4 h |
| 12 | "Under-engineered" | "Site the machine on a slab, or measure the floor"; the box fan is load-bearing for the recoater stage. | none | no | not checked | no: a decision and a setting |

## Counts by "covered"

| review | yes | partly | no | rows |
|---|---|---|---|---|
| assumptions audit | 33 | 17 | 11 | 61 |
| system review | 9 | 6 | 4 | 19 |
| ablation study | 6 | 3 | 3 | 12 |
| all | 48 | 26 | 18 | 92 |

Eleven of the assumptions audit's 61 rows (51 to 61, marked (h)) are the stopped sub-agent's 15 rows, merged
and shortened: 5 yes, 4 partly, 2 no.
