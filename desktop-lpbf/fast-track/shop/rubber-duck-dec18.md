# Rubber-duck of the Dec 18 buys (FT-1), Sat Dec 19, 2026

Sterling placed twelve orders on Fri Dec 18 ([`../budget-35k/bought.csv`](../budget-35k/bought.csv)), and four more
were pending that evening. Purchasing over the break is by card only and the card is nearly used up, so the next
chance to buy is ME Orders on Mon Jan 4. This file takes each buying decision in turn, as if it had to be defended to
a reviewer who doubts it, and checks it against the repo, the open PRs and the vendors' pages.

- Each section ends in **keep** (nothing to do), **change** (do something different, with its cost) or **watch**
  (the decision stands, with a check and a date).
- Every figure is labeled **measured** (read off a file or a part in this review), **vendor** (a vendor's page or
  document), **model** (arithmetic from stated inputs), **simulated** (a solver's output) or **estimate**.
- Nothing here was ordered, booked or sent. No vendor was contacted.
- "The first attempt" is an earlier pass at this review on Dec 19 that stopped partway (sections 3, 4 and 10, and
  round 2 recorded, at commit `0605bf17`); its work is folded in here. Stage names: S1a frame, S1b optics, S1c the
  guide-laser checks; S2a the box and its interlocks, S2b full power into the dump. Budget rows that share those
  names (S1 the safety relay chain, S2 the eyewear) are called "row S1" and "row S2".

## Summary

### The three findings that matter most

1. **The used one-offs could go back to their sellers before anyone tests them** (sections 7, 8 and 9).
   - **Missed deliveries:** about $6,100 of used one-offs are due Dec 22-30: the laser, the head, the stage, the
     f-theta and the analyzer. Counting the new parts due then, it is about $7,000. BYU is closed Dec 24-25 and
     Dec 31-Jan 1. UPS and FedEx try three times, then send a parcel back; they don't hold it until Jan 4 (vendor).
     The fix is free:
     - carrier alerts on every order;
     - a same-day redirect for each missed delivery;
     - a full-time BYU employee's name on every label.
   - **Return windows:** the head's closes Jan 21-25, the laser's Jan 27-30 and the stage's Jan 28-29. Accept the
     stage the day its X-USBDC lands, by Wed Jan 13 at the latest.
   - **The laser's boot:** it can't even show its guide beam without Facilities' 208 V circuit, which has no date,
     and a C13 cord that no list had ($32). The cord is rated 15 A, so it needs a 15 A breaker and an L6-15R, or the
     electrician's OK on the planned 20 A (section 8).
2. **Three changes that add no cost set the first-tracks date** (model, section 1). With the 80/20 lengths cut only,
   first tracks are Thu Jan 28 in the middle case. Approval before the break makes it Wed Jan 27, and the S1 parts
   bought on the card by Mon Dec 28 make it about Fri Jan 22.
   - Order the 80/20 lengths cut only. The 15 end taps put the whole order on a 7-10 day schedule: 5 working days on
     every state. Dropping them saves $46 and costs about an hour of tapping in 117 EB.
   - Get the Jan 4 list approved by Wed Dec 23: 1 day. The few lines that wait on the laser's unboxing or on Boss's
     answer go in a second request, sent by Tue Jan 5 so the office places it by Wed Jan 6.
   - On Mon Dec 21, ask the ME Finance Business Partner when the card's cycle closes, and for a higher limit or the
     department custodian's card, to buy the S1 parts (about $7,000) Dec 22-28. Leave what goes on the card out of the
     Dec 23 approval. First tracks then move to about Fri Jan 22 if every card order is placed by Mon Dec 28 (up to 2
     working days later if the chiller is placed Mon Jan 4, and a day more for each day after).
   - Send the LSO's and EHS's requests on Dec 21 too, with PR 505's procedure drafts. They have 3-9 working days of float, or −1 to 5 if S1 comes early (S2's procedure's review sets the low end).
3. **The chiller line names a unit Boss doesn't sell, and its series loop runs the laser at the top of IPG's 1.5-3.5
   bar window, past it if a line blocks** (model, section 5).
   - **A06:** its "$747 CW-5300DH" is Boss's CW-5200, rated 1.43 kW (vendor), against a load of 1.2-1.5 kW (estimate).
   - **The pick:** Boss's CW-6000 ($1,395), if Boss confirms a 110 V DH or DI at 10.2 A or less and Sterling accepts
     going over the cap (below). Else the CW-5200 ($747).
   - **Either way:** the Procon booster with its relief at 35 psi, the laser alone on the chiller line, the head on a
     needle-valved branch and the dump on tap water. Order by Wed Jan 6.
   - **The cap:** with this review's other changes, the CW-6000 puts the plan about $400 over the
     $35,000 cap, and the CW-5200 leaves about $400 (estimate). That is before shipping, about $70-110 of
     duties, any of the $429 of conditional tools, a second box (E1 alt, about $700) if Saginaw ships late,
     and a blast cabinet ($150-300) if none can be borrowed (section 3). So the CW-6000 also needs
     Sterling's OK to go over, or that much cut elsewhere. Without it, buy the CW-5200 and log its water
     temperature for 30 minutes at S2's first full-power run.

### Verdicts

| § | Decision | Verdict | What to do | Cost of being wrong |
|---|---|---|---|---|
| 1 | Ranking and critical path | keep, change, watch | Order the 80/20 cut only, approve the Jan 4 list by Wed Dec 23, and ask for a card limit for the S1 parts. Watch the box's ship date and the LSO, EHS and 208 V gates | 5 working days for the end taps; 1 day for a late approval; first tracks Jan 22 against Jan 28 for the S1 parts, if the chiller comes early too (model) |
| 2 | The window stack | keep, change, watch | Keep the flat window. Plan a 1.5° head tilt rather than a wedge. Measure k along both galvos at S2. Watch #29-606's ship date | A wedge now is about $1,000-2,000 (estimate) and February. The flat stack wrong costs only scan length on the T3 blanks |
| 3 | Xometry part data | change, watch | Send the note and the corrected STEP now. Watch the holds over the break and the blast | A hold longer than about 11 working days moves S2 (model) |
| 4 | MK-03 and plan (a) | keep, change | Port plate S needs an owner this week: drawn by Dec 28, made Jan 6-8 | Found missing when the box closes (about Jan 20): about 8 working days from Xometry, so FT-0 slips 4-5 days; or 6 h at BYU |
| 5 | The chiller and loop | change, watch | Loop R; booster relief at 35 psi; the CW-6000 if Boss confirms 110 V and the cap can go about $400 over, else the CW-5200 | A06 as written buys a 1.43 kW chiller as if it were 2.4 kW |
| 6 | Laser safety before full power | change | Send the LSO's request and IPG's questions. By Wed Dec 30, settle which S2 setup stands (PR 505's and PR 508's circling beam, or the parked beam on the dump's lens) and draft S2's procedure as a revision of PR 505's `06d-alignment.md` A7-A8 (its §2 rule 10 forbids the parked beam). For the parked beam: the dump's lens at h ≈ 120 mm with the target 137 mm or more below, centered to ±0.5 mm, the 5 mm collimator confirmed, and a parked-beam mode in ftctl. For the circling beam: check the dump's 150 W/cm² rule, and PR 508's dump routines in ftctl gates of 50 ms or less | A burned target or lens ($420 or $145) and a week; a fiber fuse if IPG's trip is missing |
| 7 | The used Zaber | keep, change, watch | Accept it by Fri Jan 8, Wed Jan 13 at the latest, and open any return by Fri Jan 22. Fix ftctl's move call for the firmware (PR 484 has fixed its own). Watch the X-USBDC and the import fee | About $1,500 for a stage that fails after its window |
| 8 | Power supplies | keep, change, watch | Add the laser's C13 cord (rated to match the breaker), the XY2-100 cable's part numbers, A30's plugs, a USB-RS232 set and two diodes. Lash up the head by Jan 15 | A faulty head, about $1,500, with no return |
| 9 | Receiving | change, watch | Carrier alerts, a BYU employee's name on every label, same-day redirects; the laser is a 100 lb parcel | About $6,100 of used one-offs (about $7,000 with the new parts) on their way back by about Jan 5 |
| 10 | The budget | keep, watch | Round 2 kept the cap ($787 of headroom). This review's changes then cost about $1,190 more with the CW-6000 (about $400 over) or about $390 more with the CW-5200 (about $400 left) | The CW-6000 puts the plan about $400 over the $35,000 cap |

**Owners to name on Mon Dec 21 (Sterling):** the commissioning lead, the controls lead, the cooling lead, the CAD and
fab leads, and who unboxes the head (the laser, the stage and PR 484's T1 are Audrey's or Josh's, sections 5-9).
The sections give these roles dates from Dec 22 on.

**The Jan 4 list** is [below](#the-jan-4-me-orders-list), with every line in [`out/jan4.csv`](out/jan4.csv):
414 lines, about $25,500 unconditional at list prices, in 65 vendor orders, plus 7 conditional ones and 40
lines that still need a vendor named (36 before the Dec 23 approval; 41 with E1 alt, whose vendor is picked
only if it is needed). No vendor's order is over $3,500. Approve it in ME Orders by Wed Dec 23. Without a
raised limit, up to four
lines go on the card before Jan 4: the laser's power cord (about $32), once Facilities names the receptacle
and breaker, and the X-USBDC (with its two PTB2) and the two HDR-150-15 if their Dec 18 orders didn't go
through (sections 7 and 8). With a limit raised for the S1 wall, the S1 wall, the booster and the chiller may go on it too; with a smaller raise, only 80/20's order
(section 1, What to do 3). Leave out of the Dec 23 approval whatever will go on the card, and the cord in
any case.

The questions for Sterling to send are in [Questions to send](#questions-to-send), and in full in
[`out/questions-dec19.md`](out/questions-dec19.md).

## 1. Ranking and the critical path

**The question.** Sterling: "The working rule was: the laser and scan board are bought, so the Xometry pieces set first
tracks; buy what is scarce or on that path, defer the rest to Jan 4. The review on this PR (comment 7857309381)
disagreed on several items (80/20 first, the Saginaw box for the Jan 6 VF-4 cut, the SL4848s, HDR-150-15, X-USBDC).
Re-derive the critical path from the schedule files, with the 80/20 lengths deferred to Jan 4 ordering, and say what
actually sets S1, S2, FT-0 and FT-1 now."

**What was checked.**

- The first attempt's driver, [`jan4_plan.py`](jan4_plan.py) (committed here with this review). It imports
  `shop/break_plan.py` and `shop/byu_orders.py` at `0605bf17` unchanged. Re-run in a copy, it reproduced the first
  attempt's output line for line.
- Its inputs, checked against these sources:
  - `budget-35k/bought.csv` (both rounds) and `budget-35k/out/order-now-cap.csv` / `plan-rows.csv`, for the cap plan's
    substitutes;
  - `shop/break-plan.md`, and PR 545/548's branches (`claude/issue-455-20261217-0536` at `9b9109f4`, `-0623` at
    `873536b0`: Jacob is remote Dec 23 - Jan 5 and gives about 4 h a week from Jan 6, which moves no date);
  - the holidays in `byu_orders.py` (Dec 24-25, Dec 31 - Jan 1, Mon Jan 18), from HR's schedule, and Presidents' Day
    (Mon Feb 15), which this review's check added to `jan4_plan.py`;
  - `day0/README.md` ("Status: nothing here has been sent");
  - PR 528 (`claude/custom-ded-cb154-power` at `596219b7`): Facilities walked CB 154 on Dec 17. FT-1's laser gets a new
    208 V circuit through existing conduit, "about $1,000 and a day of work", and Sterling's work order went in
    Dec 17-18, with no date;
  - `flat/out/schedule_flat.md`, which gives FT-0 to FT-1 as an upgrade (1 day), re-commission (1), powder layers (3)
    and coupons (2).
- Rig reads (the lab Pi's browser, Dec 19 02:17-02:21 UTC):
  - AutomationDirect: closed Dec 24-25. SL4848-VR-D $143 with 3 available; SL4848-VR $143 with 37.
  - Zaber: closed Dec 25, Dec 28 and Jan 1, with "lead times may be longer than advertised until Jan 4, 2027". X-USBDC
    $46, 1-5 days.
  - Solutions Direct: the Saginaw box at $694.24, with no stock or ship date shown.
  - Digi-Key and Mouser refused the rig, so their figures here are repo reads.
- BYU's card pages, through the Internet Archive (live byu.edu returns 403 to the runner), read Dec 19 02:16-02:25 UTC:
  purchasing.byu.edu/purchasing-cards (snapshot 2026-07-22), purchasing.byu.edu/university-credit-cards and the 2022
  card application. The limits are on the archived purchasing-cards page
  (web.archive.org/web/20260722201522/https://purchasing.byu.edu/purchasing-cards).
- The corrected driver is new: `shop/jan4_v2.py`. It imports `jan4_plan.py` and patches its inputs in memory.
  `shop/jan4_list.py` builds the Jan 4 list (`shop/out/jan4.csv`) from it, and `shop/jan4_summary.py` sums it by
  vendor (`shop/out/jan4-summary.md`). These three and `jan4_plan.py` are new on this branch.

**What the first attempt got right, and what it got wrong.**

- **Right: first tracks about Thu Jan 28** (middle case), against Fri Jan 15 with every order on its Dec 17 date. That
  is 8 working days, and it holds after the corrections below (**model**).
- **Wrong: "the 80/20 frame sets S1, and deferring it alone cost about 8 working days."** The 8 days is what deferring the
  80/20 costs if every other order had kept its Dec 17 date. Every other order was deferred too. Bought early on its
  own, the 80/20 order gains **1** working day, because four other Jan 4 orders land the same week (**model**):
  - C5's 24 V supply, Jan 14;
  - the bench, Jan 14;
  - SendCutSend's S1 pieces, Jan 13;
  - the shop's stock, Jan 7-13.
- **It missed the cap plan's substitutes:**
  - FT-0's purge and the gas panel use G1b (the 86 L/min regulator and RMC-104, 6-12 working days) in place of G1, so
    the gas panel waits until Jan 19. That is off the path.
  - H2b's remaining lines (SL4848-VR-D, D1D20, contactor) replace H2.
  - M4 isn't bought.
  - Round 2 left C5's SDR-240-24 and DDR-30G-12 on the Jan 4 list, and C5 feeds S1's cabinet wiring.
- **It had no FT-1**, because `break_plan.py`'s network stops at first tracks. It is added here from the progression
  network's 7 working days, with the BYU-built piston (A07-A16) and the X-USBDC as parts.
- **Its greedy fill gave the gas panel its hours before S1's optics.** That is harmless on Jan 4 dates. On Dec 17 dates
  with the substitutes, it put first tracks at Jan 20. The gas panel now comes after S2's full power, so no Jan 4 case
  moves and the Dec 17 check is back to Jan 15.

**What sets each state now: middle case** (Sterling approves Mon Jan 4, the office places it Tue Jan 5, middle leads;
**model**, `jan4_v2.py`):

1. Every unbought order reaches its vendor Tue Jan 5.
2. In hand:
   - 80/20's order (S1's frame, the fiber mast and the cabinet's table; 5-10 working days, vendor read Dec 16):
     **Fri Jan 15**, if it is cut only (see the end taps below);
   - C5's 24 V supply (5-9): Thu Jan 14;
   - the bench, by freight: Thu Jan 14;
   - SendCutSend's S1 pieces: Wed Jan 13.
3. S1's frame (12 h) and the cabinet wiring (9 h) can both start Jan 15. They share four people at 4 h each (class
   days), and Mon Jan 18 is a holiday, so both are done **Tue Jan 19**. Each alone has a day of float; together they set
   the path.
4. S1's optics, Wed Jan 20. **S1 (guide-laser and scanner checks) done Thu Jan 21.**
5. S2's box and interlocks, Fri Jan 22. **S2 (full power into the dump) Mon Jan 25.**
6. FT-0 in the box Tue Jan 26, then purge and heat Wed Jan 27. **FT-0 first tracks Thu Jan 28.**
7. **FT-1 first coupons Mon Feb 8:** 7 working days after first tracks.
   - The BYU-built piston is ready Mon Jan 25. Its slow line is A14, StepperOnline's motor cable from China at 8-12
     days; any shielded 4-core cable replaces it.
   - G1b is in Jan 19.
   - The used Zaber is due Dec 29-30.
   - None of these sets the date.

| case (**model**) | S1 checks done | S2 full power | FT-0 first tracks | FT-1 first coupons |
|---|---|---|---|---|
| Dec 17 plan (`break-plan.md`) | Jan 11-12 | about Jan 13 | Jan 14-15 | about Feb 4 |
| this driver, every order on its Dec 17 date | Tue Jan 12 | Wed Jan 13 | Fri Jan 15 | Wed Feb 3 |
| **middle: placed Tue Jan 5, middle leads** | **Thu Jan 21** | **Mon Jan 25** | **Thu Jan 28** | **Mon Feb 8** |
| high: placed Jan 5, high leads | Mon Jan 25 | Wed Jan 27 | Mon Feb 1 | Tue Feb 16 |
| high leads and high hours | Tue Jan 26 | Thu Jan 28 | Tue Feb 2 | Wed Feb 17 |
| best: placed Mon Jan 4, low leads | Thu Jan 14 | Tue Jan 19 | Fri Jan 22 | Fri Jan 29 |
| middle, approved before the break ends (placed Mon Jan 4) | Wed Jan 20 | Fri Jan 22 | Wed Jan 27 | Fri Feb 5 |
| middle, office backlog (placed Wed Jan 6) | Fri Jan 22 | Tue Jan 26 | Fri Jan 29 | Tue Feb 9 |

- **The order rows still ask 80/20 to end-tap the profiles.** That is the largest risk on the path.
  - The lines: B5's 13 x 30-7059 (M8, in the 30-series center bores) and B2's 2 x 45-series M12 taps, $46 together.
  - What 8020.net says: "2-5 processing days for cut-to-length aluminum extrusion profiles"; "7-10 processing days for
    cut-to-length aluminum profiles ... requiring additional machining such as counterbores, end taps" (**vendor**,
    shipping-information page, read Dec 17 00:56 UTC, `shop/out/order-now.csv`).
  - `order-now.md` already says "order the lengths cut only and tap the ends by hand", but the order rows didn't follow
    it.
  - With the taps, the order lands about **Mon Jan 25** (Wed Jan 27 high), and S1, S2, first tracks and FT-1 each slip
    **5 working days**: first tracks Thu Feb 4, FT-1 Tue Feb 16 (**model**).
  - Tapping 15 bores in 117 EB is about an hour (**estimate**).
- **What sets the high case:** the same chain, one or two days later. 80/20's high end is Wed Jan 20, so S1's frame and
  the cabinet are done Jan 20-21, and the rest follows a day per step. FT-1 is 10 working days after first tracks.
- **Results that don't move the middle case:**
  - the pending four not going through;
  - C5's supply bought from a distributor's own stock (2-4 days);
  - 350 EB taking nothing in Dec 19 - Jan 3, but only if every missed parcel is redirected to a carrier hold and
    collected. UPS and FedEx return a parcel after three delivery attempts (section 9; Dec 24 is a carrier
    day but a BYU holiday). Without the redirect, the used one-offs due Dec 22-30 go back to their sellers: the head,
    lens, analyzer, laser and stage, about $6,100. That means replacements bought Jan 4 or later, 1-3 weeks
    (**estimate**).
  - SendCutSend's black anodizing on MK-18b, S1's target plate: their anodizing page says clear and black add 1-3 days
    (**vendor**, sendcutsend.com/services/anodizing, read through search Dec 19 02:41 UTC; older pages said 7-10). It
    lands Jan 14-19 (Mon Jan 18 is MLK Day) against S1's checks on Jan 21.
- **Results that do:** the high hours add 1 day.

**The items the earlier review ranked higher** (working days on S1 / S2 / FT-0 / FT-1, against the middle case;
**model**, prices are the plan's):

| item | deferred to Jan 4 costs | bought early would have taken | note |
|---|---|---|---|
| 80/20 lengths (all 17 80/20 Inc. lines, $1,596 plus shipping) | 1 / 1 / 1 / 1 (high case: 1) | $1,596 of card room | the same 1 day bought Dec 18, Dec 22 or Dec 28; with C5's SDR-240-24 ordered Jan 4 from Mouser's stock (TRC had none on Dec 18), the same card buy gives 2 days (model, re-run Dec 19: first tracks Tue Jan 26, `out/jan4-v2.md`) |
| Saginaw box E1 (pending, $694) | 0 if in hand by **Wed Jan 20** (Fri Jan 22 high), then day for day; backordered 15-25 working days: +9 on S2, FT-0 and FT-1 | $694 (spent, if it went through) | the Jan 6 VF-4 cut isn't on the path: the box has about 9 working days of float after it. Its risk is the ship date: none shown (rig, 02:21 UTC), and AutomationDirect showed "Backordered" on Dec 18 |
| 2 x SL4848-VR-D ($286) | 0 (FT-0's heat has about 12 working days of float) | $286 | scarce, not slow: 3 available (rig, 02:20 UTC). The SL4848-VR (AC supply, $143, 37 available) is a same-price fallback |
| 2 x HDR-150-15 (pending, about $110) | 0: a Jan 4 order (2-4 days) lands Jan 8, against S1's optics on Jan 20 | $110 | none |
| X-USBDC (pending, $46) | 0 on S1-FT-1 | $46 | it gates the used X-LSM150A's bench test. The 30-day return window closes about Jan 28-29: accept it by Fri Jan 8 (Wed Jan 13 at the latest) and open any return by Fri Jan 22 (section 7). Zaber's holiday notice means even the Dec 18 order may land about Jan 8-13 (**estimate**) |
| Xometry's five (bought, about Jan 6) | ordered Jan 4: 0 at the US-made "Fastest" option (about Jan 15, **estimate**), +1 at economy (about Jan 25) | $820 paid, $311 under the plan (a holiday discount of about $400, less tax and shipping) | about 11 working days of float after Jan 6 (in hand Fri Jan 22 moves nothing; Jan 25 moves S2, FT-0 and FT-1 a day, not S1) |

- **Was buying Xometry first right?** Yes on money, and neutral on days.
  - On money: the Dec 18 economy order came in about $300 under the plan, and a January order at the US-made "Fastest"
    option would have cost more (MK-07 was $203 economy against $318 for the US-made "Fastest" option, **vendor**, Dec 17).
  - On days: their pieces aren't on the path.
  - The card room round 2 used (about $1,500, plus about $875 pending) would have bought the 80/20 order. That buys 1
    working day.
  - The CN708 (6 in stock, then 12 weeks) and Zaber's 48 V supply (the return-window test) were scarce or time-boxed,
    and were right to buy. The HRP-600-24 could have waited.
- **Can it still be bought before Jan 4?**
  - What BYU's page says: each card has a monthly spending limit, higher for a card assigned to a department
    custodian than for one assigned to an individual. Limits can be adjusted: "discuss your request with your Finance Business
    Partner. They can submit a request to the Card Management team" (**vendor**: BYU's purchasing-cards page, read
    live through the lab Pi at 02:35 UTC, and as its 2026-07-22 snapshot at 02:16 UTC).
  - What no BYU page says: when the month resets. Card issuers let each client set its own cycle close (two other
    universities close on the 6th and the 10th: weak, non-BYU evidence). The safe reading is that every
    31-day window stays under the monthly limit, and December's purchases leave little room (**estimate**).
  - What each card date would buy:
    - **A card order Fri Jan 1 - Sun Jan 3 gains nothing over the office.** The vendors take it on Mon Jan 4, the same
      as an ME Orders request approved before the break ends, which the office places Jan 4. Both are 1 working day
      ahead of the middle case.
    - **A card order Dec 22-23 or Dec 28-30 gains 1 to 4 working days.** It is possible only with a raised limit, the
      department custodian's card, or a cycle that closed before then:
      - the 80/20 order alone: 1 day;
      - the 80/20 order on the card and C5's SDR-240-24 from Mouser's stock on the Jan 4 list: 2 days (model,
        re-run Dec 19: first tracks Tue Jan 26);
      - the whole "S1 wall" (the 80/20 order, the bench, the cabinet's electronics, AutomationDirect's cabinet lines
        and the S1-FT-0 flat pieces, five of `jan4_v2.py`'s card groups; the gas panel gains no day): about $7,000 in
        about 21 vendors' orders, each under $3,500. Placed by Mon Dec 28, they give S1 Thu Jan 14, S2 Tue Jan 19, first
        tracks **Fri Jan 22** (4 days) and FT-1 Wed Feb 3 (3 days); placed Dec 29, first tracks Mon Jan 25, and Dec 30,
        Tue Jan 26 (model). At BYU's "typically 5-10 transactions per day", those orders, the booster's 4 and the
        chiller's 1 take 3-6 card days, and Dec 22, 23 and 28 are the only ones before Dec 29: place the 80/20 order and the
        bench first, then the flat pieces once MK-02d's and MK-02e's DXFs are settled (decided Tue Dec 22, redrawn by
        Dec 23, section 2).
    - The gain comes from the break days (Josh and Audrey 7 h on Dec 28-30 and Jan 4-5), which sit idle while nothing
      for S1 is in hand.
- **What gates the dates that isn't a purchase.** Each gate's float is in working days (**model**), and shrinks to −1 to 5
  days if the S1 wall comes early (S2's procedure's review sets the low end, section 6; the chiller's float goes to 0 to −2
  unless it goes on the card too):

  | gate | assumed (not anyone's commitment) | float, middle (to) | float, high | float, best / S1 wall early |
  |---|---|---|---|---|
  | scan controller board's bench gate (issue 549) | Tue Jan 12 | 6 (Thu Jan 21) | 8 | 2 |
  | the LSO's word on guide-laser work in CB 154 | Mon Jan 11 | 7 (Thu Jan 21) | 9 | 3 |
  | the LSO's registration and SOP, and the 208 V circuit | Wed Jan 13 (Jan 13-20 with S2's procedure, sent Dec 30, section 6) | 3-7 (Mon Jan 25) | 5-9 | −1 to 3 |
  | EHS's review of the aluminum powder work | Thu Jan 14 | 9 (Thu Jan 28) | 11 | 5 |
  | chiller and booster commissioned (section 5) | Jan 13-15 | 2-4 (Wed Jan 20, before S2a) | 4-6 (Fri Jan 22) | 0 to −2 (needed by Wed Jan 13; buy the chiller and booster on the card by Mon Dec 28 to hold Jan 22) |
  | the same chiller, if IPG requires water whenever the laser is powered (then it gates S1's checks) | commissioned Jan 13-15 (section 5's **estimate**, ordered Jan 4) | no state moves | no state moves | 1 day on S1 (none on first tracks) if commissioned Jan 15 |

  - **The LSO and EHS requests:** the repo says nothing in `day0/` has been sent. Sent Jan 4, with 2-3 weeks of review
    each (**estimate**), they land Jan 18-25: at or past the LSO's float (Jan 21 and Jan 25), inside EHS's (Jan 28).
  - **The 208 V circuit:** "a day of work", which Facilities called feasible before the end of the year (Dec 17), with
    no date booked. It is needed for full power (by Jan 25). It is also needed for
    S1's guide-laser checks (by Jan 21) if the YLR's guide laser needs mains power: the laser has one 200-240 V input,
    "1/N/PE 200-240 VAC, 10 A" on its label.
  - **Port plate S** (review section 4): not drawn yet. FT-0 in the box can take it as late as Tue Jan 26. Made in 117
    EB (about 6 h, 3-13) or ordered Jan 4 at Xometry's US-made "Fastest" option (about Jan 15, **estimate**: 4 days of lead plus transit; not the option labeled
    "Standard", whose lead alone is 8 days), it is in time if it
    is drawn by early January.
  - **The box's cutouts on the VF-4:** 4 h plus 2 h of fitting. They fit before Jan 20 if the box is in.
  - **Receiving:** the laser ships UPS as a parcel (about 100 lb) to the parcel address, not the freight dock. BYU's
    Capstone shipping page (read through the lab Pi, 02:28 UTC; section 9) says "Regular packages must NOT be
    sent to the freight address", and every package must be "addressed to a full-time BYU employee". On the Jan 4
    list, only the bench (B1) and a chiller shipped LTL go to the freight address (2350 N Freedom Blvd). The model
    adds 2 working days at the dock for the bench.
  - **People:** S1's frame and the cabinet wiring need about 21 h on Jan 15-19, against the 16 h a day that four people
    give on class days. The high hours cost 1 day.
- **Holidays.** BYU's closure (Dec 24-25, Dec 31 - Jan 1), MLK Day (Mon Jan 18, 2027, inside the critical week) and
  Presidents' Day (Mon Feb 15; hrs.byu.edu, read through the lab Pi) are in the model, which skips them.
  AutomationDirect is closed Dec 24-25, and Zaber Dec 25, Dec 28 and Jan 1 (**vendor**).

**Cost of being wrong.**

- **80/20's order sent with its end taps:** +5 working days on every state (first tracks Thu Feb 4, FT-1 Tue Feb 16),
  against $46 and an hour of tapping (**model**).
- **Approval only on Jan 4, with an office backlog** (placed Wed Jan 6): +1 working day on every state (first tracks
  Fri Jan 29). With the high leads as well: first tracks Tue Feb 2 and FT-1 Wed Feb 17 (**model**).
- **The box backordered 3-5 weeks:** +9 working days (first tracks Wed Feb 10, FT-1 Mon Feb 22).
- **The LSO, EHS or the 208 V circuit past its float:** day for day, from S1 Jan 21, S2 Jan 25 and first tracks Jan 28.
- **The SL4848-VR-D sold out:** $0 and 0 days (the SL4848-VR at the same price).
- **The S1 wall bought early on a raised limit** (about $7,000): no change to the $35k cap, since it is the same lines
  sooner. It does take the gates' float down to −1 to 5 days, and the chiller's to 0 to −2 unless the chiller and booster
  go on the card too (about $2,100 at list with the CW-6000, about $1,300 with the CW-5200).

**What to do.**

1. **Sterling, before the Jan 4 list goes in: drop 80/20's two end-tap lines** (B5's 30-7059 x 13 and B2's 45-series
   x 2), so the order is cut only, and tap the 15 center bores in 117 EB. That is 5 working days on every state
   ([`out/jan4.csv`](out/jan4.csv), priority D).
2. **Sterling, by Wed Dec 23:** approve the Jan 4 list in the ME Orders system, so the office places it Mon Jan 4
   and not Tue Jan 5. Leave out the few lines that wait on the laser's unboxing (read the working day after it
   lands, Dec 29 to Jan 5) or on Boss's answer, and send them as one second request the day the laser's labels are
   read, Tue Jan 5 at the latest, so the office places it by Wed Jan 6 (the Jan 4 list below). That gains 1 working day on every state and costs nothing.
   Priority-1 lines first ([`out/jan4.csv`](out/jan4.csv)).
3. **Sterling, Mon Dec 21: ask the ME Finance Business Partner two things.** These are BYU working days, as are Dec 22-23
   and 28-30.
   - When the card's monthly cycle closes.
   - For a temporary monthly limit for the S1 wall, or the department custodian's card (a higher monthly limit).

   If either comes through by Dec 23, leave the S1 wall's lines (rows E4, B10, L12, C6b, B2, B9, B5, B3, B1, B7, B8 and C2-C6, less the two D rows (B2's and
   B5's end taps, What to do 1), C6's eight S rows (PSC stock) and C3's two conditional reorders (B0369, B0361) unless the
   Dec 18 C3 order failed; and the 14 flat pieces whose `need_for` ends "(FLAT)", all in `out/jan4.csv`: about $6,800 at
   list) and
   the booster set (A36-A39) out of the Dec 23 approval, and buy them on the card from Dec 22: the 80/20 order and the bench first, then the flat pieces once MK-02d's and MK-02e's DXFs are settled (section 2). Add the
   chiller (A06 or A06 alt, and A21) by Mon Dec 28 if Boss has answered and the cap is settled: first tracks Jan 22
   against Jan 28 (model, all placed by Mon Dec 28; Dec 29-30 cost 1-2 days; up to 2 working days later if the chiller is placed
   Mon Jan 4, and a day more for each day after). If the raise is small, buy only 80/20's order (cut only) on the card, and keep the rest of the S1 wall's rows and
   A36-A39 in the Dec 23 approval. With the SDR-240-24 from Mouser's stock on the
   Jan 4 list, that gives 2 days (model); the DDR-30G-12 isn't needed for S1. A vendor with S1 lines and later lines then gets two orders,
   one on the card and one from the office, each under $3,500: ask the Finance Business Partner whether that is fine
   (question 2 under Questions to send). **Leave out of the Dec 23 approval whatever goes on the card**, so nothing is
   bought twice. Put any S1-wall, booster or chiller line that the card hasn't bought by Wed Dec 30 and that isn't in the approved
   request (left out of it for the card, or taken off it by ME Orders; the chiller only with the limit raised for the S1
   wall) in a request approved that day, which the office
   places Mon Jan 4 if approvals through Jan 3 make it (question 5 under Questions to send); don't hold it for the
   second request. If the raise comes after Dec 23, buy on the card only what ME Orders confirms it has taken off the
   approved request (question 5). The S1 wall's parcels then
   join section 9's receiving plan, and the bench's freight (and an LTL chiller's) needs the ELLB dock on a working
   day (Dec 28-30 or Jan 4).
4. **Sterling, Mon Dec 21: send the LSO and EHS requests in `day0/`**, with PR 505's procedure drafts, if they haven't
   gone, and ask Facilities for the
   208 V circuit's date. Their float is 3-9 working days now, and −1 to 5 if the S1 wall comes early (S2's
   procedure's review sets the low end, section 6).
5. **Sterling, before Jan 4: get the Saginaw box's ship date** from Solutions Direct or the order confirmation. If it is
   later than about Jan 15, buy an in-stock 16 x 12 x 8 stainless NEMA 4X box on Jan 4 (the late date is Wed Jan 20;
   the list's conditional line E1 alt).
   A second box costs about $700 more unless the first order can be canceled, on a plan that is already about $400
   over the cap with the CW-6000, or about $400 under with the CW-5200 (section 10).
6. **Mon Dec 21 (Sterling):** if the Dec 18 X-USBDC order didn't go through, reorder it, with its two PTB2, on the
   card before Dec 24 (section 7). Test the used stage the day its X-USBDC lands, Wed Jan 13 at the latest.
7. **Jan 4, first thing: order the two SL4848-VR-D** (3 left; the SL4848-VR is the fallback).
8. **Port plate S:** drawn by Dec 28 (PR 562), with its 117 EB time booked for Jan 6-8 (review section 4).
9. **Sterling (or whoever collects), Dec 21-31:** redirect any parcel that misses 350 EB to a carrier hold, and collect
   it. Address every Jan 4 order to a full-time BYU employee. The bench and an LTL chiller go to the freight dock;
   everything else goes to the parcel address.

**Verdict: keep** the Dec 18 ranking: Xometry first came in about $300 under the plan and cost no days, and the 80/20 order alone would
have gained 1 working day, because what sets first tracks is when the whole S1 batch is placed. **Change** the 80/20
order to cut only (5 days), approve the Jan 4 list by Wed Dec 23 (1 day), and ask for a card limit to buy the S1
wall before Jan 4 (4 days). **Watch** the box's ship date and the LSO, EHS and 208 V gates (3-9 days of float).

## 2. The window stack (MK-02a, MK-02b and the Ø100 window)

**The question.** MK-02a and MK-02b were bought for the flat Ø100 × 5 mm window. PR 564's ablation recommends a 2°
wedge window (thick edge +y) plus a 1° head tilt, to keep back reflection into the fiber under about 1 W, and flags the
T3 scan cone against the 90 mm clear aperture below k = 0.72. Does the bought ring still work for S2 and first tracks?
What changes if the wedge goes ahead, and can BYU remake the pieces in January from PR 504's Haas programs? What is
the real k of the bought hurrySCAN 25 with the f = 254 mm LINOS?

**What was checked.**

- PR 564 (`origin/claude/ablation-20261217`, head `1edb6501`): `ablation/README.md`,
  `results/optics_melt/README.md`, `data/br_factorial.csv` (the 2⁵ back-reflection factorial),
  `sims/optics_melt/window_cone.py` and its `window_cone.json`, and `br_cell.py`.
- The tracer PR 564 runs unchanged: `analysis/optics/back-reflection/sim/beamline.py` and README §10.4 and §10.8.
- The repo's own aperture check: `process/out/ft1t3-optics.md` §2, `process/optics_t3.py`, `cad/ft_model.py`
  (`P['win_t3']`, `T3`) and `fab/parts.py` `mk02_box()`, all at `0605bf17`.
- `pareto/process/out/telecentricity.md` (k from LINOS's data sheets) and `process/README.md` §1.1 and R3.1.
- Data sheets downloaded by the first attempt (Dec 19, 01:30-01:36 UTC): LINOS 4401-288-000-20 (2021.12-V4 and
  2025.09-V5) and SCANLAB hurrySCAN (2009). LINOS 4401-526-000-21 and 4401-499-000-26 on Digi-Key, and
  OptoSigma, Edmund, Thorlabs and Newport wedged-window pages, read Dec 19, 02:21-02:26 UTC.
- Edmund #29-606, #29-605, #17-561 and #22-070, read through the lab Pi's browser (Dec 19, 02:17-02:19 UTC).
- PR 504 (`origin/claude/ft1-shop-programs-20261217`, head `cf54bf05`): `shop/programs/README.md` and
  `shop/programs/haas/`. Hours from `shop/out/cnc-compare.md`.
- New in this review (in [`duck/`](duck/)):
  - `window_cone.py` traces the chief rays with `beamline.py` (both galvos on their own mirrors) to every opening
    of the stack, beam counted to 2w as the CAD does. It adds a head tilt and a wedge as first-order shifts of the
    footprint, trims the blanks and moves the unmade slide holder's bore;
  - three tracer cells with PR 564's own `br_cell.py`: the head at 1.0°, 1.5° and 2.0°, no wedge, melt pool,
    uncoated slide, folded by `tilt_cells.py` with `br_aggregate.py`'s masks.

**What k is.**

- k is the ratio of the chief ray's angle on the plate to the scan angle: u = k θ (`process/README.md` §1.1;
  `beamline.py`: a chief ray that crosses the axis d before the lens's front principal plane leaves at k = 1 − d/F).
- The CAD's checks and `ft1t3-optics.md` use one k for both galvos, 0.58 to 0.86. "2w, k 0.58" in `ft_checks.py`
  means the beam's 1/e² radius doubled, with the chief rays pivoting 439 mm above the focus (F/k).
- `beamline.py` (and so PR 564) puts each galvo's pivot on its own mirror. The hurrySCAN 25's X mirror (galvo 1) sits
  29.88 mm farther up the beam than the Y mirror (galvo 2), so **k1 = k2 − 29.88/254.4 = k2 − 0.117**. The T3 blanks'
  104 mm length runs along x, on galvo 1.

**Findings.**

- **The real k is not published, and two readings of LINOS's data bracket it** (model, from the vendor sheets):

  | | at the lens's entrance pupil | galvo 2 (y) with the head as drawn | galvo 1 (x) |
  |---|---:|---:|---:|
  | DT read at the field's corner | 0.51 | **0.60** | **0.48** |
  | DT read at the field's edge | 0.72 | 0.81 | 0.70 |

  - The 4401-288's sheet gives no telecentric error (vendor). Its 980 nm twin, the 4401-526 (same housing; its back
    reflex foci match the 288's within 0.7 mm), gives "Telecentric error (maximum deviation) DT 9.8°" over
    120 × 120 mm, "calculated for a 1-mirror system" (vendor). The 4401-499 gives 15.5° at ±21.2° (vendor). LINOS
    doesn't say whether DT is taken at the field's corner or its edge (not found on any public page).
  - Mounting (vendor drawings): LINOS recommends the Y mirror 23.0 mm before the first lens surface and the mirrors
    25.6 mm apart. The hurrySCAN 25 puts the Y mirror 18.6 mm before it and the mirrors 29.88 mm apart, which raises
    k2 by 0.09 over the pupil value and lowers k1 by 0.03 (model, through the lens's principal plane:
    [`telecentricity.md`](../../pareto/process/out/telecentricity.md) gives 0.601 and 0.483 on the corner reading,
    and 0.583 along galvo 2 at LINOS's own spacing).
  - Jenoptik's JENar 255, whose telecentricity Edmund gives at the field's corner, has k 0.55 at its pupil (vendor,
    `telecentricity.md`). That supports the corner reading.
  - **Best estimate: k2 = 0.60, with 0.56 to 0.83 possible; k1 = k2 − 0.117 = 0.48** (model). Uncertainty: the
    reading of DT (0.21), the 526-to-288 scaling (about ±0.03) and the head's real mirror height (about ±0.02 per 5 mm).

- **The Ø40 bed (S2's dump, first tracks, FT-0) clears every opening of the stack by 14 to 19 mm at any k from 0.45
  to 0.86** (model, `window_cone.py`). The tightest is the lens collar. The window's clear aperture is not close.

- **The T3 blanks clear only if k2 ≥ 0.62** (model, two-pivot trace, beam to 2w):

  | k2 (k1) | MK-02b flange bore Ø88 about (0, −10) | MK-02c clamp ring Ø90 | window Ø90 clear | cover-slide holder Ø92 | beam tube Ø88 |
  |---|---:|---:|---:|---:|---:|
  | 0.58 (0.46) | **−1.78** | −0.89 | +0.30 | −0.40 | −0.66 |
  | 0.60 (0.48), best estimate | **−0.84** | −0.05 | +1.19 | +0.33 | +0.32 |
  | 0.62 (0.50) | +0.10 | +0.79 | +2.08 | +1.06 | |
  | 0.72 (0.60) | +4.72 | +4.83 | +5.58 | +3.24 | |
  | 0.81 (0.70), edge reading | +8.52 | +6.94 | +7.79 | +5.04 | |

  - The worst points are the blanks' back corners, (±52, 31): the cone there leans to +y and the flange's bore is
    centered 3.5 mm toward −y, on the beam tube.
  - With one k for both galvos, as the CAD and `ft1t3-optics.md` count it, the same script gives +2.17 mm at k 0.58,
    matching the file's +2.21. So **the CAD's 2.2 mm margin comes from treating galvo 1 like galvo 2**, not from a
    different geometry.
  - At −0.84 mm the 2w edge sits at 1.46 w: 0.18 % of the beam, 0.7 W at 400 W, grazes the bore at those corners
    only. At −1.78 mm it is 4.5 %, 18 W (model).
  - Trimming the scanned blanks to x ±50 gives +0.45 mm at k2 0.60 (−0.48 at 0.58); to ±48, +1.72 (+0.81) (model).
  - **The whole plate, PR 564's case, clears only from k2 0.73** (model; PR 564's "k 0.72"). That includes the
    plate's margin strips, where `ft1t3-optics.md` §2 lets focus ladders and reference crosses go "anywhere" and
    `day0/safety-equipment.md` §2 #14 puts the build's reference crosses. On the corner reading they clip by 3 to
    5 mm there.
  - PR 564's "94.6 mm needed against 90 mm" is a circle with a free center around the whole plate at the window's
    lower face. For the blanks the window itself is not the limit (+0.3 to +1.2 mm); MK-02b's bore is.
  - Tilting the head 1° the right way moves the footprint about 2.7 mm toward −y at the window. That helps the flange
    (−0.84 → +0.35 at k2 0.60) and hurts the cover-slide holder (+0.33 → −0.12). A 2° wedge on top takes the holder to
    −0.96 (model, `window_cone.py`).

- **Back reflection with the flat window and no tilt** (400 W; PR 564's factorial, the 451 tracer, model):

  | Source | Ø40 bed (first tracks) | T3 blanks |
  |---|---:|---:|
  | each window face, NIR II (≤ 1.0 % a face, vendor), on the lens axis | 2.5 mW into the core | same |
  | each face of the uncoated slide (3.4 %), on the lens axis | 12 mW | same |
  | any face, 6.6 mm or more off the axis (every scanned point) | under 1 µW | same |
  | blasted plate / powder / polished plate | 0.05 / 0.02 / 0.24 W | 0.05 / 0.02 / 0.24 W |
  | **melt pool, hatch rule on, 15 mm keep-out** | **4.3 W** core, 18 W cladding | **4.1 W**, 16 W |
  | melt pool, head tilted 1° (about the bed) | 1.2 W | 1.1 W |
  | melt pool, 2° wedge only / 1° tilt + 2° wedge | 1.5 / 0.89 W | 1.4 / 0.89 W |

  - The window's own faces are not the problem: a face 152 mm above the focus returns a beam whose waist is 304 mm out
    of place, so it couples 6.5 × 10⁻⁴ of its 4 W into the core even on the axis (model, as `ft1t3-optics.md` §4.1).
    That holds for the uncoated fallback (#17-561, 3.4 % a face): 9 mW a face on the axis.
  - The melt pool sets every number. It scales with power: 2.7 W at 255 W and 1.7 W at 155 W on the Ø40 bed. It
    falls with distance from the lens axis: 4.1 W at 16-20 mm, 2.2 W at 20-25 mm, 1.2 W at 25-30 mm and 0.9 W beyond
    (back-reflection README §10.4, model).
  - The 1 W figure is the tracer's fiber-fuse estimate. IPG publishes no limit (section 6).

- **So the flat window in the bought ring works for S2 and first tracks.**
  - S2 fires into the dump, where the window adds milliwatts.
  - First tracks on the Ø40 bed put the pool's 1.7 to 3.8 W (155 to 355 W) into the core at the bed's front edge.
    The wedge would make that 1.5 W at most, and the tilt or distance does more.
  - Single tracks and pads placed 30 mm or more from the lens axis return 0.9 W or less at 400 W, with no tilt and no
    wedge. That is the Ø40 bed's back half, y ≥ 0 (model).

- **A wedge is a custom part, and no Ø100 one is stocked** (vendor, 02:22-02:23 UTC):
  - Edmund's wedged windows stop at Ø50 × 3 mm, 30′. Thorlabs' stop at Ø2 in., Newport's at Ø50.8.
  - OptoSigma's WSSQ-100C15-20-1 is Ø100 × 15 mm, 1° and uncoated: about $2,500, "In Stock" on the US snippet but
    "6 to 12 weeks" on the UK page. Its 0.45° deviation is half of what PR 564 traced, it is three times as thick,
    and it is uncoated, so it doesn't fit the stack.
  - **A 2° Ø100 wedge with a NIR coat is quote-only.** Price and lead were not read.
  - #29-606 is flat: parallelism under 10 arcsec (vendor).

- **What a 2° wedge changes** (model, from `fab/parts.py` and the measured STEP files):
  - The window: 100 × tan 2° = 3.49 mm of taper, so 5.0 mm at the thin edge and 8.5 at the thick (+y). The focus
    moves 0.54 mm further at the center (6.75 × 0.31 − 1.55), and the field shifts 2.4 mm toward +y.
  - **MK-02a:** the 5.50 mm seat can't hold an 8.5 mm edge plus the 0.8 mm gasket. Either:
    - (a) a level seat about 9.5 mm deep, so the ring grows from 7.50 to about 11.5 mm on 1/2 in. stock (3/8 in.
      now); or
    - (b) a seat floor cut at 2° (3.5 mm of fall across Ø100.5, with the ring on a 2° shim in the vise), so the
      window's top face stays level. The ring grows to about 11 mm.
  - **MK-02b:** under (a) the 0.70 mm recess must become a 2° inclined clamp face (or a separate 2° tapered ring);
    under (b) it stays as bought.
  - Either way the stack's top rises 1.75 to 4 mm. The beam tube's half-shells (MK-10a/b) must come down by the same
    amount, or the lens collar goes up.
  - The thick edge must face +y. Installed backward, it returns 4.3 W into the core and 122 W onto the collimator's
    housing (§10.8, model). The seat or the ring needs a key so it can't go in turned.

- **A tilted flat window is not a cheaper equivalent.** A tilted plate doesn't deviate the beam: 5 mm of glass at 2°
  offsets it 0.05 mm sideways. The wedge works as a prism (0.9° of deviation, "like a 0.5° tilt"), not through the
  window's own reflections. Tilting the slide or the window doesn't move the ghosts off the lens either (§10.6).

- **The head tilt does what the wedge does, for no part.** PR 564 gives 1° at 1.1 W and 1° plus the wedge at 0.89 W;
  §10.4 gives 3° at 0.97 W. This review's cells, PR 564's `br_cell.py` unchanged (400 W, melt pool, hatch rule, keep-out
  on, uncoated slide, no wedge; Dec 19, 02:23-02:39 UTC; simulated):

  | Head tilt | T3 blanks, core | Ø40 bed (r ≥ 16), core | keep-out off: T3 / bed | cladding: T3 / bed |
  |---|---:|---:|---:|---:|
  | 0° (PR 564) | 4.10 W | 4.30 W | 4.34 / 5.90 W | 16.1 / 17.6 W |
  | 1.0° (matches PR 564's 1.108 / 1.217 W) | 1.11 | 1.22 | 1.41 / 2.94 | 8.1 / 8.8 |
  | **1.5°** | **0.89** | **0.93** | 1.14 / 1.33 | 6.8 / 8.8 |
  | 2.0° | 1.00 | 0.89 | 1.00 / 0.99 | 6.8 / 6.7 |
  | 1° + 2° wedge (PR 564) | 0.89 | 0.89 | 1.11 / 1.27 | 7.3 / 7.9 |

  - **1.5° alone matches 1° plus the wedge.** 2° is no better on the blanks, but keeps every point, keep-out off,
    at 1.0 W or less.
  - With scan directions unrestricted, every case still returns 16 to 26 W into the core. So ftctl's inward hatch has
    to stay on whatever is tilted.
  - **The aperture cost of 1.5°** (model, `window_cone.py`): at k2 0.60 the T3 blanks' worst opening
    becomes the cover-slide holder, at −0.58 mm. The holder (MK-02d/e, bought outside on the Jan 4 list) and MK-02c aren't made yet. A holder bore
    of Ø94 centered at (0, −5), in place of Ø92 at (0, −3), gives +1.25 mm at k2 0.60 (+0.83 at 0.58). MK-02c's
    +0.55 (+0.08) is then the tightest. The slide's ledge in the holder has to be checked. The Ø40 bed keeps 6.6 mm or
    more at 1.5° (4.1 mm at 2°).
  - These shifts hold the beam tube and its collar fixed to the box. Turned about the bed, the head's nose moves
    7.8 mm toward the nozzle at 1.5° (README §3.2 item 6 gives 5.2 mm at 1°), and has to clear the collar.
  - The tilt must turn about the bed. A shim alone turns the head about its seat, puts the lens axis 6 mm nearer the
    plate and returns 3.0 W at 1° (§10.4, model). **PR 564's "1° tilt shim, about $50" is that case.** The mount also
    has to move 6.05 mm toward −y (9.1 mm at 1.5°).
  - A tilt in the wrong direction returns 10.3 W at 1°. The sign check with the guide beam is written (fast-track
    README §3.2 item 6).
  - None of this is in the CAD or `parts.csv`. The tilt is in the procedures only as optional "if the alarm trips"
    (`process/README.md` §5 item 6 and §1.5 rung 1). The wedge is only in PR 564 and in back-reflection §10.8,
    labeled custom.

- **BYU can remake the flat pieces in January, not the wedge versions as programmed:**
  - PR 504 posts MK-02a (O10211, O10212) and MK-02b (O10221) for the Haas mills, and ST-25Y lathe programs for both,
    "proven only in simulation".
  - Expected shop time: 4.6 h (2.7-10.3) for MK-02a and 3.9 h (1.9-5.5) for MK-02b (model, `cnc-compare.md`). The
    lathe programs need prove-out first.
  - A wedge version needs `parts.py` changed, MK-02a re-blanked from 1/2 in. plate, and either a new 3D finishing
    pass or a manual setup on a 2° shim. That is about 1 to 2 days of drawing, CAM and prove-out on top of the
    machining (estimate).
  - Xometry's economy tier was $196 and $195 for the two pieces, about 10 business days (vendor, Dec 17).
  - PR 504 also notes that Saginaw's latch cutout in the door sits under MK-02a's gasket face, with the stack's M3
    hole at 225° breaking into it. That is a purge leak path to seal at assembly.

- **The window itself isn't ordered** (vendor, 02:17-02:19 UTC):
  - #29-606 (NIR II, Rabs ≤ 1.0 % at 800-1550 nm): "CONTACT US", $905.
  - #29-605 (NIR I): 1 in stock, $905. NIR I's band ends near 1050 nm, so its reflectance at 1070 nm is not given.
  - #22-070 (VIS-NIR): 5 in stock, $920.
  - #17-561 (uncoated): 11 in stock, $595.
  - The uncoated one makes the window's ghosts 3.4 times stronger: 13.5 W a face at 400 W, about 41 to 133 kW/cm²
    where they cross the lens's nose, against 12 to 39 kW/cm² with NIR II (model, scaling `ft1t3-optics.md` §4.3).
    Fine for S2 and the low-power ladders; not for full-power builds.
  - With the parked beam, S2's power steps don't need the window, and run better without it (section 6, What to do
    5): the stack stays light-tight with MK-02b bolted down and the tube on it. PR 505's and PR 508's circling beam
    runs them with the window and slide in. The focus ladder, the field calibration and anything under argon do need
    it.

**Cost of being wrong.**

- **Keeping the flat stack, if k2 turns out 0.58 to 0.61:** no money. The T3 blanks lose 2 to 4 mm of scanned length,
  or their back corners graze MK-02b's bore with 0.7 to 18 W at 400 W. The margin strips can't take crosses or
  ladders. A Ø90 re-bore of MK-02b doesn't fix it alone, because the beam tube is Ø88 about the same center.
- **Going ahead with the wedge now:**
  - a quote-only window, probably $1,000 to $2,000 (estimate, not read) and 4 to 8 weeks, so it lands in February
    at the earliest;
  - MK-02a and MK-02b remade: about $390 at Xometry or about 9 to 11 h at BYU, plus 1 to 2 days of drawing and CAM
    (estimate);
  - the tube shortened;
  - and the cover-slide holder's margin drops by about 0.8 mm (model).
  - The T3 builds would wait for the window, for a gain of 1.1 → 0.89 W over the 1° tilt alone. A 1.5° tilt gets
    the same 0.89 W with no window (simulated).
- **No tilt and no wedge at T3 full power:** 4.1 W into the core against a 1 W estimate. If that damages the used
  laser's fiber, it costs a $2,190 laser plus IPG's repair, and weeks (estimate).
- **#29-606 not in hand by about Jan 22:** S2's focus ladder and FT-0 wait, and so does the calorimetric check if the circling beam is picked (section 6, What
  to do 5). In section
  1's middle case the window can arrive as late as Mon Jan 25 without moving a state (model).

**What to do.**

1. **Keep MK-02a and MK-02b as bought** (Sterling, nothing to do). Check the window in the seat on arrival (section 3,
   item 4), and seal the door's latch cutout under MK-02a's gasket at assembly (PR 504's note).
2. **Window, Jan 4 (Sterling, ME Orders):**
   - If Edmund's ship date puts #29-606 in hand by about Fri Jan 22, order it. S2's full power is Mon Jan 25 in
     section 1's middle case. The earlier cutoff, about Jan 8, came from the Dec 17 plan.
   - If not, order #29-605 (NIR I, the last one) at the same $905.
   - If that one is gone, order #17-561 (uncoated, $595) for S2 and FT-0, and the NIR II when it ships.
   - Ask Edmund for #29-605's reflectance at 1070 nm ([questions](out/questions-dec19.md)).
3. **Don't order a wedge window, or change MK-02a and MK-02b for one, before k is measured and the tilt is tried.**
   Put "2° wedge: quote only, 4-8 weeks" on the list of options for after FT-0 (Sterling, now).
4. **Measure k1 and k2 at S2 (the commissioning lead, about Jan 22-25):** the telecentricity crosses of `process/README.md`
   §6, burned along **x as well as y**, at r = 10 and 30 mm. Then:
   - if k2 ≥ 0.62, the T3 blanks are fine as drawn;
   - if it is lower, with the head level, trim the scanned blanks to x ±50 (or ±48 below 0.58);
   - with the 1.5° tilt and the holder moved (item 6), the full-length blanks clear down to k2 0.58, where MK-02b's
     bore sits on the 2w line (−0.02 mm, model);
   - keep reference crosses and focus ladders inside the blanks' outline until k2 ≥ 0.73 is measured. Correct
     `ft1t3-optics.md` §2 and `day0/safety-equipment.md` §2 #14 to say so (done in this review).
5. **Add the two-pivot model to the CAD's aperture check** (a CAD run, by Jan 11): k1 = k2 − 29.88/F in
   `ft_model.beam_rect` and `beam_need_r`, and in `optics_t3.py`. Re-run `ft_checks.py` at k2 0.58 / 0.62 / 0.86.
6. **Make the head tilt a planned part, not a fallback** (a CAD run on the head's mount, by FT-0 in the box, about
   Jan 26):
   - 1.5°, turned about the bed, with the mount slotted for the 9 mm move toward −y (6 mm at 1°), and the collar
     cleared for the nose's 7.8 mm move;
   - the cover-slide holder redrawn with a Ø94 bore centered at (0, −5), and its slide ledge checked. MK-02d
     (SendCutSend) and MK-02e (OSH Cut) are on the Jan 4 list as drawn (Ø92 at (0, −3)), which works until the tilt
     goes in. Sterling decides by Tue Dec 22: a CAD run redraws their bore by Dec 23 (it costs nothing at the cutters),
     or the list buys them as drawn (the default) and both are remade with the tilt (about $80, vendor prices on the
     list);
   - sign and pivot checked with the guide beam as README §3.2 item 6 writes it.
   - Until it is fitted, single tracks and pads go 30 mm or more from the lens axis (the Ø40 bed's back half). Put
     that in `process/README.md` §2.2 rungs 1-3 (done in this review).

**Verdict: keep** MK-02a, MK-02b and the flat window. They work for S2, first tracks and FT-0 on the Ø40 bed.
**Change:** don't pursue the wedge: a 1.5° head tilt about the bed returns the same 0.89 W (simulated). Plan that
tilt, with the unmade slide holder's bore moved to suit. Measure k along both galvos at S2 before the T3 blanks are
scanned, and fix the CAD's one-pivot aperture check. **Watch:** #29-606's ship date (Jan 4).

## 3. Xometry part data

**The question.** MK-05's quote note says the STEP is the flat study's Ø39.60 version while the drawing says Ø39.80
0/−0.025. Which will Xometry machine to, and do the other pieces' STEP files match their drawings?

**What was checked.** Each STEP file the Dec 17 re-quote uploaded was measured with CadQuery
([`step_measure.py`](step_measure.py): bounding box, every cylindrical and conical face) and compared with its drawing's
text. The re-quote's own record
([`../fab/out/xometry/results/10-dec17-requote.json`](../fab/out/xometry/results/10-dec17-requote.json)) gives what
Xometry measured from each upload and what was typed into each part's notes.

| Piece | Uploaded STEP (measured) | Drawing | Same? |
|---|---|---|---|
| MK-02a window ring | Ø120.00 × 7.50; seat Ø100.50 from z 2.00 to 7.50 (5.50 deep); aperture Ø90.00; 8 × Ø3.40 through at r 55.0 | the same | yes |
| MK-02b window flange | Ø120.00 × 6.00 with a Ø91.00 × 3.00 spigot and a Ø88.00 bore, both about (0, −3.5); recess Ø100.50 × 0.70; 8 × Ø3.40 with 90° countersinks to Ø6.90 | the same | yes |
| MK-03 well block | 80 × 80 × 40.00; bore Ø40.000 through; 4 × Ø6.10 × 21 heater holes from −x; Ø2.00 × 15 thermocouple hole; 7 × 44 slot; 11 M3 tap drills (4 on top, 7 underneath) | the same, 11 × M3 | yes |
| MK-04 heater plate | Ø39.80 × 24.00; rope groove Ø33.80 × 3; socket Ø12.95 × 8; 2 × Ø6.10 × 21; 3 × M2 tap drills at r 17.1 (90°, 210°, 330°); one M3 set-screw hole | the same | yes |
| **MK-05 discs (10)** | **39.60 across, a many-sided outline (the laser-cut blank); 3 × Ø2.40 plain holes at r 17.1; no countersinks** | **Ø39.80 0/−0.025; 3 × Ø2.4 with 90° countersinks to Ø4.4; top face glass-bead blasted** | **no: three differences** |
| MK-24-S T3 block | 136 × 91 × 40.00; bore 112.20 × 51.20 with R5 corners about (0, 8.5); the 5 × 57 slot (from the volume); 4 × M3 and 4 × M2 tap drills; no heater or thermocouple holes (BYU drills them) | the same | yes |

- **MK-02b's "8 threads" is a misread, and nothing can go wrong from it.** Xometry's drawing reader counted the eight
  countersunk M3 clearance holes as threads. The quote has 0 threads and the note says clearance. A Ø3.4 hole is
  larger than an M3 thread's 3.0 mm major diameter, so there is nothing to tap.
- **MK-05 has three differences, not one:**
  1. **Diameter.** The uploaded model is 39.60 (Xometry's own measurement: 39.60 × 39.60 × 6.00 mm). The drawing and
     the typed note say Ø39.80 0/−0.025.
  2. **Countersinks.** The model's three holes are plain. The drawing and the note call for M2 countersinks.
  3. **Top face.** The drawing in the tree on Dec 17 was the Dec 15 version (commit `d5959d7e`), which asks for a
     glass-bead blasted top face (issue 451, back reflection). The quote's finish is "Standard", and the typed note
     says "top face flatness 0.02, Ra 1.6" and "as machined".
- **Which one Xometry machines to** (vendor:
  [Model, Drawing, and Quote Discrepancies](https://community.xometry.com/kb/articles/690-model-drawing-and-quote-discrepancies),
  read Dec 19, 01:40 UTC):
  - "Xometry is a model-based company, but there are times when a drawing may supersede what is derived from the CAD
    model."
  - "In instances where a discrepancy is intentional, please make note of this in the part notes section while
    building your quote." The MK-05 note does that for the diameter and names the countersinks.
  - "If we do not receive your feedback within the requested timeframe, Xometry will proceed according to our
    standard process and manufacture the part using the 3D CAD model as the primary reference."

  So the expected result is Ø39.80 with countersinks and an as-machined top. If Xometry's engineers put the order on
  hold to ask, and the question sits unanswered over the break, the fallback is the model: 39.60 across, plain
  holes. A hold also stops the lead-time clock. The order is due about Jan 6, with about 11 working days of float:
  in hand by Fri Jan 22 moves nothing (model, section 1).
- **Either diameter fits MK-03's bore and the heater plate** (model, from the drawings' limits):

  | | Ø39.80 0/−0.025 (drawing) | 39.60 (model) |
  |---|---|---|
  | diametral clearance in the 40.000 to 40.025 bore | 0.200 to 0.250 mm, the heater plate's own fit | 0.387 to 0.438 mm at ±0.013 mm |
  | on MK-04 (Ø39.80, 3 × M2 at r 17.1, 90°/210°/330°) | flush with the plate; same hole pattern (measured in both files) | 0.10 mm inside the plate all round; same hole pattern |
  | powder seal | the rope in MK-04's groove, under the disc | the same |
  | screws | flat heads 0.1 to 0.2 mm under the top | plain holes: the heads stand about 1.2 mm proud until someone countersinks 30 holes |

  The flat study drew 39.60 on purpose: the heater plate guides and seals, so "the substrate only has to stay inside
  it" ([`../flat/README.md`](../flat/README.md)). PR 562's tall Ø40 module uses a Ø39.6 plate stack for the same
  reason.
- **The blast is the part that matters for the laser.** [`../README.md`](../README.md) runs the first 50 W shot on a
  bead-blasted disc so the plate scatters the beam and doesn't return it to the fiber. As ordered, the discs will most
  likely arrive faced and bright. The shop's own list says a blast cabinet is "not on the list"
  ([`README.md`](README.md), "Not on the list, still needed").

**Cost of being wrong.**

- Discs to the model (39.60, plain holes): no money. About 1 h at a drill press to countersink 30 holes (estimate),
  before FT-0.
- Discs arrive unblasted and no cabinet is found: first light waits. A remake isn't needed. A benchtop blast cabinet
  with glass beads is about $150 to $300 (estimate, not read), and it needs shop air.
- A hold nobody answers: it eats the order's float, for all five pieces on that order. A hold longer than about 11
  working days moves S2, because the window ring and flange gate it (model, section 1).
- A full remake of ten discs, if it ever came to that: $268 at Xometry's economy tier and about 10 business days (vendor,
  the Dec 17 re-quote), or 5.1 h (2.9 to 7.1) on the ST-25Y (model, [`out/cnc-compare.md`](out/cnc-compare.md)).

**What to do.**

1. **Now (Sterling, 5 minutes):** message Xometry on the order. Suggested text: "MK-05, qty 10: please make to the
   drawing, not the model. OD 39.80 0/−0.025 mm, three Ø2.4 through holes countersunk 90° to Ø4.4 on the top face.
   The top face may be left as machined (Ra 1.6); we will bead blast it ourselves. A corrected STEP is attached."
   The corrected file is [`../fab/out/xometry/step/current/MK-05.step`](../fab/out/xometry/step/current/MK-05.step),
   exported from `fab/parts.py` in this review (measured: Ø39.80 × 6.00, three Ø2.4 holes with 90° countersinks to Ø4.4).
2. **Dec 21 to Jan 4 (Sterling):** read the Xometry account's e-mail daily and answer any hold the same day.
3. **By Wed Dec 23 (Sterling):** ask the 117 EB shop lead for a blast cabinet with glass beads on campus. If there
   is none, add one to the Jan 4 list before approving it (about $150 to $300, estimate; it needs shop air), or
   anodize two discs black as the README's other option.
4. **On arrival (about Jan 6):** check each piece against the table at the top of this section before anything is assembled: the
   discs' diameter and countersinks, MK-03's bore with MK-04 (it should slide through with 0.20 to 0.25 mm of play),
   and the window in MK-02a's seat.
5. **Before any re-quote:** the manifest still pairs the flat study's STEP with the as-drawn drawing for MK-05,
   MK-26 and MK-29b (`analysis/outsourcing/xometry/fast_track_manifest.py`, the notes that say "the STEP is the flat
   study's ... version"). Export each from `fab/parts.py`, as done here for MK-05, so the model and the drawing agree.

**Verdict: change** (send the note and the corrected STEP now), then **watch** (holds over the break, the blast).

## 4. MK-03 and plan (a)

**The question.** Sterling chose three modules (plan a). Are MK-03, MK-04 and MK-05 consistent with PR 562's module
definitions and with MK-24-S, and does PR 484's BYU-built recoater change the bed interface?

**What was checked.** PR 562's `build-modules/README.md` at `85ab4559`, PR 484's `motion-alternatives/` at
`133a0c00` (pushed Dec 19, 01:09 UTC, still running), and the measured STEP files of section 3.

- **The three bought bed pieces are plan (a)'s shallow Ø40 module as PR 562 defines it:** bore Ø40.00 × 40 mm
  (MK-03), a Ø39.8 plate (MK-04) and its discs (MK-05). The tall Ø40 module is BYU-made, with its own Ø39.6 plate
  stack. Nothing bought is orphaned by plan (a). Under plan (b), two modules, only MK-03 ($251) would have gone.
- **MK-24-S is PR 562's T3 module block:** bore 112.2 × 51.2 mm with R5 corners (measured), on the same Macor
  standoffs. BYU still drills its four Ø6.10 × 21 heater holes and the thermocouple hole.
- **The heater supply bought on Dec 18 covers all three modules** (PR 562: the HRP-600-24's 27 A against the T3's
  16.7 A, the largest).
- **Skipping MK-07 was right, and it leaves a piece nobody owns.**
  - PR 562 cuts a Ø57 port through the deck (MK-01) and the box floor, and seals it from below with **port plate S**:
    MK-07 redrawn as a Ø100 flange with a face O-ring and a boss.
  - MK-07 as drawn can't seal that port. It is a 60 × 60 mm plate whose face O-ring (AS568-031, 44.2 mm inside
    diameter) would sit inside a Ø57 hole (model).
  - **Port plate S isn't drawn.** PR 562 lists "port plate S's boss" under "Not done yet", and no shop plan has
    hours for it. The tower, hanger and carriage-arm plates of the 120 mm drive aren't drawn either.
  - **First tracks need it.** The shallow Ø40 module's rod passes the box floor through port plate S. Without it the
    floor has an open hole and the box can't purge to 1,000 ppm O₂.
- **PR 484 doesn't touch the bought bed pieces.** Its BYU-built recoater fits in the X-LSM150B's place with 0
  clashes on both beds (PR 484's fit check). It adds:
  - ten M5 tapped holes in the deck, MK-01;
  - two holes in the box's left wall (Ø40 and Ø12);
  - a new route for the well block's leads.

  The deck isn't ordered yet (OSH Cut, on the Jan 4 list), and the box is a pending order.
- **Two name clashes between open PRs:**
  - PR 484 numbers its recoater pieces MK-40 to MK-49. PR 562 uses MK-40 for the tall well and MK-41 for its hopper.
  - PR 562 and PR 506 both number added budget lines from A42. This review's new line for the X-USBDC is A70 for that
    reason.

**Cost of being wrong.**

- If port plate S is found missing when the box is closed for S2 (about Wed Jan 20 in section 1's middle case): at
  Xometry's US-made "Fastest" option (not the one labeled "Standard") a piece like MK-07 was $318 with 4 working days of lead and 4 days of transit
  (vendor, Dec 17), so about 8 working days from the order, about Mon Feb 1. FT-0 in the box (Tue Jan 26) then slips
  about 4 to 5 working days (model). At BYU it is about 6 h (3 to 13) of lathe and mill time (model, MK-07's hours in
  [`out/cnc-compare.md`](out/cnc-compare.md)) plus a day to draw it, which still makes Jan 26 if the shop has the
  hours that week (estimate).
- If MK-01 is ordered as drawn and both PRs go ahead: the deck goes back on the VF-4 for the Ø57 port, its six
  holes and PR 484's ten M5 holes, about 1.5 to 2.5 h and one more setup (estimate).

**What to do.**

1. **By Dec 28 (Sterling starts one run on PR 562):** draw port plate S: Ø100 flange, face O-ring, MK-07's two AS568-112 rod-seal
   grooves and 12.95 throat, the boss, two Ø6 dowel holes and four M5 holes.
2. **Jan 4 (Sterling, or the fab lead he names on Dec 21):** book about 6 h on the ST-25Y and DM-1 for it on Jan 6 to 8, so it is in hand well before the box
   closes for S2 (about Jan 20, middle case). Xometry's US-made "Fastest" option is the fallback (about $320, estimate
   from MK-07's quote; ordered Jan 4 it arrives about Jan 12 to 15, 7 or more working days before FT-0 in the box
   needs it on Jan 26). MK-07's $203 row in the plan pays for the stock or most of the
   quote.
3. **Before MK-01 is ordered on Jan 4:** add the Ø57 port, its four tapped and two dowel holes, and PR 484's ten M5
   holes to the deck's DXF, so OSH Cut cuts them and the shop only taps.
4. **Before either PR merges:** renumber one set of MK-40s.

**Verdict: keep** MK-03, MK-04, MK-05 and MK-24-S. **Change:** port plate S needs an owner this week: drawn by Dec 28 (a run on PR 562), made in 117 EB on Jan 6-8.

## 5. The chiller

**The question.** Sterling: "Two answers on this PR disagree: CW-5300DH plus a Procon booster (about $2,000,
`cooling/series.md`) versus a 25 m-pump CW-5300DI on a head-then-laser series loop with the dump separate. The review
also says `cooling.py` models a parallel loop. Settle the loop, then the chiller, with the laser's 1.5–3.5 bar and
3.5 L/min, the head's 5 L/min, and a 120 V / 20 A circuit. Give one pick for ME Orders on Jan 4, its fallback, and what
to ask the seller first."

**What was checked.**

- Repo, branch `claude/desktop-lpbf-fast-track` at `0605bf17`:
  - `cooling/cooling.py`: `DEVICES`, and `secondary_hydraulics()`, the parallel loop at lines 727–750;
  - `cooling/series.py` and `cooling/series.md`;
  - `budget-35k/adds.csv` A06, A21 and A36–A41;
  - `control/power-budget.csv` and `control/README.md` §3;
  - `day0/cb154-facility.md`, `shop/break-plan.md`, and L11 in `parts.csv`.
- Open PRs:
  - PR 500 (`install/chilled-water.md`, `install/chiller_calc.py`);
  - PR 506 (`wiring/README.md` §3.9, the `water` cable);
  - PR 528 (`custom-ded/day0/out/circuits.md`: FT-1's circuits and Facilities' walkthrough of Dec 17).
- The schedule driver's middle case ([`jan4_plan.py`](jan4_plan.py)).
- Datasheets read from local copies:
  - SCANLAB's hurrySCAN sheets of 12/2014 ([Laser 2000 copy](https://photonics.laser2000.co.uk/wp-content/uploads/2021/08/06_hurrySCAN_scan-head-series.pdf)) and 12/2011;
  - IPG's YLR-500-WC sheet (G22-15681 rev 05) and YLR-1500-U-K sheet (G22-29734 rev 01).
- Pages, read Dec 19 from 02:15 to 02:41 UTC. The runner was refused by eBay, Amazon, Newegg, Motion, Fisher, Zoro,
  McMaster, Cole-Parmer, Galco and Dwyer Omega; Boss Laser and Wide Image Solutions rate-limited it (429). The lab-Pi
  browser read these pages:
  - Boss Laser's chiller collection, its CW-5200 110 V page and its CW-6000 page (02:22–02:30 UTC);
  - Sign-In Global's "US Stock" CW-5300DI and CW-6000DN listings;
  - Wide Image Solutions' 5300DI page.
- The runner read:
  - TEYU's CW-5200, CW-5300 and CW-6000 spec tables (02:16–02:22 UTC);
  - Thermo's ThermoFlex and TSC16 pages, Boyd's Kodiak manual, PolyScience's DuraChill pages, and the used and
    surplus listings on LabX, Surplus Record and Motion Surplus (02:19–02:35 UTC);
  - the line parts at SIM Supply, AutomationDirect, DirectMaterial and Pi Shop US (02:27–02:41 UTC).
- A new loop model: [`../cooling/layouts.py`](../cooling/layouts.py) → `cooling/out/layouts.md` and `layouts.json`.
  It reuses `cooling.py`'s hose formula and sweeps the laser's own pressure drop, because IPG doesn't publish it.

### What has to be cooled, and what each element needs

| Element | When | Flow | Pressure | Water | Heat to water |
|---|---|---|---|---|---|
| Laser, YLR-400-SM-EOS (L1) | whenever it emits; whether also while only powered (S1c's guide-laser work) is for its manual, on arrival | 3.5 L/min minimum (vendor, YLR-500-WC sheet) | 1.5 min, 3.5 max bar on a gauge at the laser's INPUT fitting (vendor, same sheet); the laser's own drop is not published | 21 / 22 / 25 °C, "always above dew point"; "Tap or DI-water" (vendor) | 1.0–1.2 kW typical at 400 W out, 1.6 kW upper bound (estimate; IPG asks for a 1.2 kW chiller for the 500 W unit) |
| Scan head, hurrySCAN 25 (L3) | whenever the laser fires | "Typical water requirements 5 l/min at Δp < 0.1 bar" (vendor) | "p < 4 bar" (vendor) | operating range 25 ± 10 °C; no water temperature or quality published (vendor) | 60–190 W (estimate, `cooling.py`) |
| Beam dump, Kentek ABD-2CNP (L9) | power checks only (S2, then now and then) | 3/4 gpm (2.84 L/min) for 201–500 W (vendor, as `series.py` records it) | 50 psi (3.45 bar) maximum (vendor) | not published | up to 400 W, the beam |

- **The head's water is standard equipment on the 25, but no sheet says it's required at 400 W, and 5 L/min is
  "typical", not a minimum.**
  - Both SCANLAB sheets say the 20, 25 and 30 "provide water-cooling connections for the entrance aperture,
    electronics and galvanometer scanners", and that this "ensures constant working conditions and excellent long-term
    stability ... even in high-laser-power applications" (vendor). Cooling is listed as "optional" only for the
    smaller heads (vendor, footnotes (1) and (9)).
  - Neither sheet gives a minimum flow, a water temperature or a laser power above which water is needed.
  - **The head needs about 1 L/min, not 5.** Its 60–190 W at 1.0 L/min warms the water 0.9–2.7 K (model). Keep it
    on water, because the water-cooled entrance aperture is what takes any clipped beam, but on a needle-valved branch.
- **The head's push-ins may be 6 or 8 mm.** The CAD draws Ø6 tubes, scaled from the listing photos to about ±1.5 mm
  (`cad/vendor/laser-optics/lo_parts.py`). At 4 L/min, 2 × 0.3 m of tube costs:
  - 1.1 bar in 6 mm tube (4 mm bore);
  - 0.19 bar in 8 mm tube (6 mm bore) (model).

  SCANLAB's "< 0.1 bar at 5 l/min" fits 8 mm better. The head arrives Dec 22–26: measure the push-ins then. Any
  layout with the head in series hangs on the answer. The recommended one doesn't.
- **Where the 1.5 bar is read.** The 1.5–3.5 bar window is read on a gauge on a tee at the laser's INPUT fitting.
  - IPG's minimum only makes sense if 1.5 bar at the inlet, returning to an open tank, passes the 3.5 L/min minimum.
    So the laser's own drop at 3.5 L/min is most likely 1.5 bar or less (inference).
  - The model sweeps 0.6, 0.9, 1.2 (`cooling.py`'s estimate), 1.5 and 2.0 bar. 2.0 is kept as the pessimistic case:
    the YLR-400-SM-EOS has no sheet of its own.
  - A second gauge at the laser's OUTPUT gives its actual drop at commissioning. That settles the unknown for good,
    for $22 (vendor).

### The loop

Four layouts (`layouts.py`'s names: its S1 and S2 are loop layouts, not the commissioning stages S1 and S2), each
with the pressure the chiller must make for 4.0 L/min through the laser (model; laser drop 1.2 /
1.5 bar at 3.5 L/min):

| Layout | Source must make | Laser's inlet | Verdict |
|---|---|---|---|
| **P**, `cooling.py`'s parallel loop (laser 4.5 + head 5 + dump 2 L/min at a 2.0 bar manifold) | 11.5 L/min at 2.48 bar | 2.0 bar | sized for the building loop's 190 gph Procon. Of the 110 V TEYU pumps only the DN's makes it, and the DN draws 17.4 A. The I pump gives 0.7–1.2 bar at 11.5 L/min |
| **S1**, series.md: laser → head → dump, 6 mm head tubes | 4.02 / 4.41 bar | **3.84 / 4.23 bar, over IPG's 3.5** | needs the head's bypass, which brings it to 2.97 / 3.37 bar with the inlet at 2.80 / 3.19 bar |
| **S2**, head → laser, dump apart (the review comment) | 6 mm tubes 3.02 / 3.41 bar; 8 mm 2.11 / 2.50 bar | 1.63 / 2.02 bar | everything rides on the head's tube size |
| **R**, laser alone on the line; head on a needle-valved 1 L/min branch; dump apart | **1.87 / 2.26 bar at 5.0 L/min** | 1.66 / 2.05 bar | lowest pressure. No series element can starve the laser, and the head's tube size doesn't matter |

- **`cooling.py` does model a parallel loop**, and its numbers don't carry over to a chiller. Its 11.5 L/min at a
  2.0 bar manifold (lines 731–738) is the building loop's secondary, fed by a 190 gph Procon with a bypass. Neither
  `series.md` nor anything else on the PR uses it for the chiller.
- **R is the loop.** Its parts, in the order the water meets them:
  1. the chiller, then a 100 µm Y-strainer;
  2. the booster, with the relief teed off its outlet back to the chiller's return;
  3. a tee to the head's branch (needle valve, spinner indicator, the head, then back to the return);
  4. the flow switch, the rotameter and a gauge tee, at the laser's INPUT;
  5. the laser, then a gauge tee at its OUTPUT;
  6. the return.

  With the booster below, the laser's inlet sits at 2.0–2.3 bar with nothing after the laser, whatever its drop
  (model). So R needs no back-pressure valve. A chiller alone would need one: with a laser drop under about 1.2 bar,
  its inlet falls under 1.5 bar.
- **The dump goes on its own supply: tap water to the drain for the short calorimetric checks.**
  - Its line takes 0.55 bar at 2.84 L/min (0.83 bar with the estimates 1.5×). An adjustable hose-thread
    regulator set to 20 psi (1.4 bar) covers it. A blocked drain then puts at most 20 psi on the Kentek, under its
    50 psi (model). A vacuum breaker at the faucet keeps the loop's water out of the building's supply.
  - 400 W warms the water 2.0 K, and a 10 minute check uses about 28 L (model). CB 154 has a sink and drain
    (`day0/cb154-facility.md`).
  - Teed onto the chiller instead, during the check, the dump costs the laser flow:
    - a CW-5300DI alone, with the head's branch closed, falls to 2.4 L/min on the straight-line curve (model);
    - with the booster below, the laser keeps 3.9–5.0 L/min for laser drops up to 1.5 bar (model). So with the
      CW-6000, whose 3 kW also covers the dump's 400 W, a valved third branch is the fallback if the sink is too far.

### The pump: why a booster, and why at 2.4 bar

- **TEYU's 110 V pumps** (vendor: TEYU's CW-5300 and CW-6000 tables, 02:16–02:22 UTC; Sign-In Global's CW-5300DI
  table, 02:24 UTC):
  - H: 0.05 kW, 1.2 bar;
  - I: 0.09 kW, 2.5 bar, "rated flow" or, on Sign-In's 110 V table, "Maximum Flow" 10 L/min. An older manual gives
    25 m and 16 L/min;
  - N on the DN: 0.6–0.75 kW, 4–5.3 bar.

  TEYU publishes no curve. A 2018 TEYU blog post says a CW-5200AI with the 25 m / 16 L/min pump "could only reach
  1.2bar" in a customer's system (vendor).
- **What each source does on R** (model; L/min through the laser at its inlet pressure, for laser drops of 1.2 / 1.5 /
  2.0 bar):

  | Source | Laser flow and inlet pressure |
  |---|---|
  | I pump alone, straight line to 16 L/min | 3.8 @ 1.5 / 3.5 @ 1.6 / **3.1 @ 1.7** |
  | I pump alone, straight line to 10 L/min (Sign-In's "Maximum Flow") | **2.6 @ 1.5** in every case |
  | I pump alone, parabola to 16 L/min | 4.3 @ 1.9 / 4.0 @ 2.0 / 3.5 @ 2.1 |
  | H pump alone (CW-5200DH, CW-5300DH, CW-6000DH) | can't reach 1.5 bar at the inlet at any flow (wide open, for a 1.2 bar drop: 2.65 L/min at 0.74 bar) |
  | Procon booster, relief cracking at 2.4 bar (35 psi) | **4.6 @ 2.2 / 4.2 @ 2.3 / 3.7 @ 2.3** |
  | Procon booster at 3.1 bar on series.md's S1 with the head's bypass | 4.2 @ 3.1 / 3.9 @ 3.1 / 3.6 @ 3.1 |

  So whether the DI alone meets IPG's window depends on a curve TEYU doesn't publish: 2.6–4.3 L/min at a 1.2 bar
  drop. The booster, a positive-displacement pump behind a relief, meets IPG's window in every case swept, at
  3.7–6.1 L/min.
- **Set the relief to crack at 2.4 bar, not 3.1.**
  - On R, 2.4 bar puts the laser's inlet at 2.0–2.3 bar, mid-window (model).
  - If the laser's line is blocked, the booster's whole 8.8 L/min goes through the relief, and the relief rises
    10–20 % from cracking to full flow (estimate). The laser's inlet then reads:
    - 2.64–2.88 bar at a 2.4 bar setting;
    - 3.41–3.72 bar at series.md's 3.1 bar setting: at or over IPG's 3.5 maximum (model).
  - The Aquatrol 55B adjusts over 0–100 psi (snippets), so A39 can be reset from 45 to 35 psi. Procon's external
    bypass with the 30–59 psi D spring is the alternative (PR 500 §1).

### The chiller candidates

**Boss Laser lists no CW-5300 of any kind.** The plan's A06, "CW-5300DH, Boss Laser, $747", is Boss's "CW-5200
ACTIVE COOLING WATER CHILLER – 110V (SKU: 400018)" at $747.
- Boss's collection page lists the CW-5200 110 V at $747, the CW-5200 220 V at $895, the CW-6000 at $1,395
  and the CW-6100 at $2,295 (vendor, Pi browser 02:22 UTC).
- A CW-5200 cools 1.43 kW, not the 2.13–2.4 kW `series.md` counted (vendor, TEYU).
- The load is 1.2–1.5 kW typical and 1.9 kW at the upper bound: the laser's 1.0–1.2 kW (1.6 kW bound), the head's
  0.06–0.19 kW and the booster's 0.13 kW of pump work (estimates; `cooling.py`, `series.md`). So the CW-5200 runs at
  its limit, and the CW-6000 has 1.6–1.9 kW in hand.

| Candidate | Cooling at 20–22 °C | Pump at 4–6 L/min | Current at 110–120 V; fits circuit C's 16 A? | Price | US stock, ship | Refrigerant | Alarm contact |
|---|---|---|---|---|---|---|---|
| **Boss CW-6000 (SKU 400019)**, if Boss ships the 110 V DH or DI | 3,000 W (vendor, Boss); 3.14 kW (vendor, TEYU) | DH 1.2 bar shut-off; DI 2.5 bar: needs the booster | DH 0.5–10.2 A, DI 0.4–10.1 A (vendor, TEYU); with the booster 15.2 A on C, or 10.2 A with the booster on another receptacle (row F). Yes. **A DN is 7.5–17.4 A: no** | $1,395 (vendor) | schema "InStock"; Boss's page gives "110-240VAC AND 50/60 HZ" and no suffix; 125 lb with water, so freight or a heavy parcel from Sanford, FL | not stated: ask whether it arrives charged | "Multi-alarm functionality" (vendor); contact not specified |
| **Boss CW-5200 110 V (SKU 400018)**: the item A06 actually priced | 1.43 kW (vendor, TEYU) | DH 1.2 bar: needs the booster | DH 0.5–5.4 A, DI 0.6–6.7 A (vendor, TEYU); 10.4 A with the booster. Yes | $747 (vendor) | "Select machines in stock" banner, no stock text; 25 kg gross (vendor, TEYU), parcel | not stated: ask | not specified |
| CW-5300DI, Sign-In Global "US Stock" | 2.4 kW (vendor) | I pump: 2.6–4.3 L/min on R by curve (model) | 0.6–10.7 A (vendor). Yes | $1,499 (vendor) | "Free Shipping for USA Customers, Arrival in 4-6 weeks."; the page's HTML also carries "Estimated between 3-6 Days", and says it ships from China if US stock is out (vendor) | R-410A/R-32 (vendor). "Refrigerant is forbidden by express company, so we could not put it into the package. You can buy it locally and fill it out." (vendor) | NO and NC relay contacts, under 5 A and 300 V (vendor) |
| CW-5300DI, Wide Image Solutions | the page's table is the 220 V 50 Hz model (vendor) | as above | not stated for 110 V | $1,140 (vendor) | no stock or ship-from text (vendor) | not stated | not stated |
| CW-6000DN, Sign-In Global "US Stock" | 3.14 kW (vendor) | 0.75 kW, 5.3 bar, 75 L/min: needs a bypass at the chiller (PR 500 §0) | **6–16.3 A (vendor, Sign-In); 7.5–17.4 A (vendor, TEYU): over 16 A** | $2,099 (vendor) | "Arrival in 2-3 Business Days" (vendor) | the same refrigerant note (vendor) | alarm signal "to stop the laser" (vendor) |
| ThermoFlex 1400, used | 1,400 W at 20 °C, 60 Hz (vendor) | P1 7.9 / P2 15.1 L/min at 4.1 bar, internal relief (vendor) | wants a dedicated 20 A circuit and a 5-20P (vendor, manual U00939); 14.6 A (`cooling.py`). Yes, alone | $2,000 used, no warranty (Surplus Solutions, RI); $3,850 refurbished, 60-day parts warranty (EquipX, CA) (vendor, LabX 02:26 UTC); $1,474, "fair condition" (Aucto, TX; vendor, Surplus Record 02:35 UTC); new $7,150–9,380 (snippets) | one-offs, LTL freight; voltage and pump letter not listed | R-134a, charged | relay contacts with the Analog I/O option, 24 V 2 A (vendor) |
| Lytron RC011G03BB2C007, surplus | 1,650 W (vendor, Boyd's manual) | PD pump, 4.9 L/min in all, relief preset as high as 90 psig: needs a relief at 35 psi | about 14.3 A (vendor). Yes, alone | $1,850 (vendor, Motion Surplus, 02:23 UTC) | "In stock: 1 Item"; its title says "Water-Cooled", which may mean it needs facility water (not checked) | charged | fault relay, 250 V 0.5 A (vendor, Boyd's manual) |
| PolyScience DuraChill CA03 PD, Boyd Kodiak RC009, Thermo TSC16-T1 | 1.4 / 1.05 / 1.55 kW (vendor) | PD or turbine | 16.2 A (snippet) / 12.2 A / not published | $7,585 / $9,133, 25-week lead (Digi-Key) / by quote (vendor) | | | |

- **Booster parts:**
  - Procon 113A140F31BA, $182.99, "In Stock; Lead Time: Ships in 1 days" (vendor, GovETS, series.md's read);
  - Marathon 4725 motor, $214.95, "SHIPS SAME DAY" (vendor);
  - the relief (Aquatrol 55B-50), $48.97 (vendor, a search snippet; Jahnda's page returned 429 and wasn't read).
- **Materials against IPG's "tap or DI" rule.** The booster's wetted parts are a stainless body and rotor,
  carbon-graphite vanes and a nitrile seal (vendor, Procon's catalog via series.md). The relief is bronze, the
  FS-380 and the fittings brass. There is no aluminum.
- **The fill.** The cooling README fills with distilled water and a low-conductivity inhibitor, but both lines (B0301
  and B0302) sit in the deferred L10w list, so nothing on the Jan 4 list fills the chiller. [`out/jan4.csv`](out/jan4.csv) brings back the
  distilled water ($10) and holds the inhibitor (about $120) until the laser's manual says whether it wants one.

### Where it plugs in, and what shares the circuit

- **Location.** The purchases are delivered to 350 EB, but FT-1 is installed in CB 154, inside the containment
  enclosure, on the bench by the laser's new 208 V circuit (PR 528 §2; `day0/cb154-facility.md`).
- **The chiller's circuit.** It takes circuit C: a new dedicated 120 V 20 A circuit, on the same work order as the
  laser's 208 V circuit. Sterling requested it Dec 17–18 for the CW-6000DN, and Facilities called the laser's circuit
  about a day of work and feasible before the end of the year (PR 528 §2).
- **Nothing else is planned on C** (`control/power-budget.csv`).
  - Circuit B, the rest of FT-1, is already at 15.2 A of 16 A. It can't take a booster.
  - The booster's motor may go on circuit C or on any room receptacle with 5 A to spare (row F, kept for the
    building loop's identical Procon motor).
  - Tell Facilities the chiller now draws at most about 10.2 A, not the CW-6000DN's 17.4 A in the work order.
    Question A8 (a circuit larger than 20 A) then falls away.

### When it's needed, and the latest order dates

The cooling string is part of S2's interlocks, so the chiller should be filled and commissioned before S2a starts.
If IPG's manual requires water whenever the laser is powered, S1c (the guide-laser checks) needs it too. S1c starts
no earlier than S2a in every case modeled, so the date stands.

| Plan (`jan4_plan.py`) | S1c / S2a / S2b (full power), done | Cooling commissioned by |
|---|---|---|
| Dec 17 plan's order dates | Tue Jan 12 / Mon Jan 11 / Wed Jan 13 | Fri Jan 8 |
| Middle case: orders placed Jan 4–5, middle lead times | Thu Jan 21 / Fri Jan 22 / Mon Jan 25 | Wed Jan 20 (MLK Day is Mon Jan 18) |
| Best case / high case | Thu Jan 14 / Fri Jan 15 / Tue Jan 19 ; Mon Jan 25 / Tue Jan 26 / Wed Jan 27 | Wed Jan 13 ; Fri Jan 22 |

| Candidate | Working days from order to commissioned, counting both (estimate) | Latest order, Dec 17 plan | Latest order, middle case |
|---|---|---|---|
| Boss CW-6000 + booster | 8–9 (ships from Florida, 5 days of ground, ELLB dock 1–2 days, 1 day to build) | Mon Dec 28 (card only) | Thu Jan 7 |
| Boss CW-5200 + booster | 7–8 (a parcel to 350 EB) | Tue Dec 29 (card only) | Fri Jan 8 |
| Sign-In CW-5300DI "US Stock", as its page reads | 20–30 ("4-6 weeks") | none | none |
| CW-5300DI from China by express | 8–15, plus a refrigerant charge if it comes empty | none | Tue Dec 29 |
| Used ThermoFlex 1400 by LTL | 8–12 | Tue Dec 22 (card only) | Mon Jan 4 |

Each latest date uses the longer lead.

**Through ME Orders on Jan 4, the chiller and booster are commissioned about Jan 13–15 (estimate).** That is 3–5
working days after the Dec 17 plan wanted them (Fri Jan 8), and 2–4 working days before the middle case needs them
(Wed Jan 20). The rest of S2's parts are on the same Jan 4–5 orders, so the chiller doesn't set S2's date in the
middle case.

### Interlock and gauges (on the laser's line, R)

| Part | What | Price | Stock (read) |
|---|---|---|---|
| Gems FS-380 168433, 0.5 gpm, 3/8 in. MNPT, SPST-NO, 20 VA | in the laser's line after the head's tee, in series with the chiller's alarm contact on WATER_OK (`water` cable, PR 506 §3.9). It closes on rising flow between 1.5 and 2.3 L/min and opens on falling flow between 1.2 and 1.8 L/min: it catches a stop or a blockage (model, from Gems' ±20 % set point and 20 % differential) | $201.78 (vendor, SIM Supply) | "Current Stock: 22", "Expected to ship in 1-2 business days" (vendor, 02:27 UTC) |
| The chiller's alarm contact | the contact that is closed while the chiller runs without an alarm. TEYU gives both NO and NC contacts, under 5 A and 300 V (vendor), so the inverting relay PR 506 §3.9 worried about isn't needed. Ask Boss whether that contact opens when the chiller loses power: if not, a switched-off chiller would leave the booster circulating uncooled water past a closed FS-380 ([questions](out/questions-dec19.md), Boss Laser 4) | in the chiller | |
| A power relay for the booster's motor: Digital Loggers IoT Power Relay v2 (3–60 V DC control input, 12 A breaker; the Marathon draws 5.0 A) | the motor runs only while the chiller's alarm contact is closed, so a low tank or a pump fault stops the Procon before it runs dry (Procon allows about 2 minutes dry, per series.md). Feed its input from the WATER_OK loop between the chiller's contact and the FS-380, so one contact serves both | $46.75 (vendor, Pi Shop US) | "IN STOCK" (vendor, 02:41 UTC) |
| 2 × gauge, 0–60 psi (0–4 bar), 2.5 in., liquid-filled: ProSense G25-SL60-4CB, 1/4 in. NPT back mount | at the laser's INPUT (IPG's window) and OUTPUT (its actual drop) | $22.00 each (vendor, AutomationDirect) | "42 Available" (vendor, 02:31 UTC). The bottom-mount -4LB is backordered to Jan 25. WIKA 213.53, bottom mount: $55.95–60.05 (snippets) |
| Y-strainer, 3/8 in. FNPT, 316 stainless, 100 µm screen: DirectMaterial VYSS1-038-100mc | on the booster's suction (Procon's requirement), which also guards the laser. 100 µm is the filtration Gems asks for on the FS-380 (snippet) | $18.85 (vendor, DirectMaterial) | no stock text (vendor, 02:32 UTC) |
| Inline variable-area flowmeter, acrylic, 0.3–3 gpm (1.1–11.4 L/min), 3/8 in. FNPT (McMaster 4350K47 class, snippet) | on the laser's line: the start checklist reads 3.5 L/min or more there, because the 0.5 gpm switch can't enforce it | about $60–120 (estimate; McMaster refuses the runner) | |
| Head's branch: 1/4 in. needle valve and a spinner flow indicator | sets about 1 L/min. L11's switch moves to the dump's tap line, set at about 3 L/min (section 6, row 6) | about $40 (estimate) | |

- **Why not a 1.0 gpm switch:** it closes anywhere from 3.0 to 4.5 L/min (vendor ±20 %). On R with the booster the
  laser runs 3.7–4.6 L/min for laser drops of 1.2–2.0 bar (model), so it could fail to close.
- **Why not an adjustable switch:** they cost $371 to about $1,000 (Gems FS-200 with a 1 in. port, Dwyer AFS, Gems
  FS-10798; snippets).
- **If the measured flow is 4.6 L/min or more, swap in the 1.0 gpm 168434** ($169–284, snippets) for a closer trip.

### Why series.md's pick is wrong, in numbers

1. **The chiller it names doesn't exist where it says.** Boss Laser has no CW-5300. Its $747 item is a CW-5200
   110 V: 1.43 kW against the 2.13–2.4 kW counted. On Jan 4, ME Orders would either buy a smaller chiller than
   planned or stop to ask.
2. **Its series line puts the laser at the top of IPG's window.**
   - With 6 mm head tubes, laser → head → dump puts 3.8–4.2 bar at the laser's inlet at 4 L/min (model), over IPG's
     3.5. Hence the needle valve across the head.
   - With the relief at 3.1 bar, the inlet runs at 3.0–3.1 bar, and a blocked line takes it to 3.4–3.7 bar (model,
     10–20 % relief rise).
3. **The dump sits in the laser's line.** The laser's flow then depends on the dump's tubes and glands inside the
   box, for a device used only during power checks.
4. **Nothing reads the laser's 3.5 L/min.** The 0.5 gpm switch opens at 1.2–1.8 L/min, and the chiller's own flow
   alarm sees the booster's 8.8 L/min, as series.md notes. R keeps the same switch (a 1.0 gpm one could fail to
   close) and adds a rotameter and an outlet gauge, so the start checklist reads the flow and the laser's drop.
5. **Nothing stops the booster running dry** if the chiller's tank runs low, though Procon allows it no more than two
   minutes dry (series.md).

What it gets right: a positive-displacement booster behind a relief is the one way found to get 1.5 bar at
3.5 L/min from a 110 V TEYU under 16 A, and its parts are in US stock.

**Cost of being wrong.**

| If... | Money | Days |
|---|---|---|
| A06 is ordered as written ("CW-5300DH, Boss") | $0 if caught on Jan 4 | 1 day while ME Orders asks; or a 1.43 kW chiller bought as if it were 2.4 kW |
| The pick (CW-6000 + booster) is wrong because Boss ships a DN or a 220 V unit | $0 if Boss answers before the order | 0 |
| Boss ships a DN anyway: 17.4 A on a 20 A circuit, over NEC's 80 % rule | return freight on 125 lb, about $150–300 (estimate) | 8–9 working days for the fallback |
| The fallback (CW-5200 + booster) runs out of capacity: the load passes 1.43 kW and the water climbs past IPG's 25 °C in long 400 W runs | about $1,650 for Boss's 3 kW CW-6000 later, with freight (estimate) | 7–9 working days. S2's minutes-long power checks still run; long FT-0 tracks may wait |
| The DI alone instead (the review comment's route) and its curve is the 10 L/min one | the booster set, about $450, bought late | 4–6 working days to order, ship and fit it |
| The DI from Sign-In's "US Stock" listing | $1,499 | 4–6 weeks: past S2 in every plan; plus a local charge if it comes without refrigerant |
| The pick against the plan | about $950 more than the plan's cooling lines (A06, A21, A36–A41 and L11): the chiller $648, freight about $150 (estimate), the R parts about $150 net ([`out/jan4.csv`](out/jan4.csv)). The fallback adds about $150 | |

**What to do.**

1. **Mon Dec 21 to Wed Dec 23 (Sterling, 10 minutes): ask Boss Laser** about SKU 400019: which S&A model and suffix
   it ships to a 120 V 60 Hz customer, its rated current and pump, stock in Sanford, freight or parcel, and whether
   it arrives charged ([questions](out/questions-dec19.md), Boss Laser).
2. **The chiller (A06 or A06 alt, and A21):** on the card by Mon Dec 28 if the limit is raised for the S1 wall (not
   the small raise of section 1, What to do 3), Boss has answered and the cap is settled (if it is already in the
   approved request, only once ME Orders confirms it has taken it off). With that raise, if it isn't in the approved
   request and the card hasn't bought it by Wed Dec 30, it goes in that day's request (section 1, What to do 3).
   Otherwise in the Dec 23 approval if Boss has answered by then, or else in the second request
   (section 1, What to do 2), placed by Wed Jan 6 at the latest:
   - **Pick:** Boss Laser's CW-6000 (SKU 400019, $1,395), if Boss confirms a 110 V 60 Hz DH or DI of 10.2 A or
     less, **and** Sterling accepts going about $400 over the $35,000 cap, or cuts that much elsewhere. With this
     review's other changes the Jan 4 list costs about $1,190 more than the plan, against $787 of headroom, and
     the CW-6000 with its freight is $798 of that (estimate; the Jan 4 list below).
   - **Fallback:** Boss Laser's CW-5200 110 V (SKU 400018, $747), if Boss says DN, 220 V, or hasn't answered when the chiller's request goes in (Dec 30 or the second request),
     or if the cap holds. It leaves about $400 of headroom, and step 6 tells whether the CW-6000 is needed.
   - Either way, the booster set (A36–A39) goes in the Dec 23 approval, or on the card with the S1 wall (section 1,
     What to do 3). The R parts in [`out/jan4.csv`](out/jan4.csv) go in the Dec 23 approval, except A41b, the laser's adapters (step 4). Drop series.md's bypass valve across the head
     (A41 keeps the head branch's own needle valve and spinner). Keep L11's switch, moved to the dump's tap line at
     about 3 L/min (section 6, row 6). Placed by Thu Jan 7, the chiller holds the middle case; by Wed Jan 6, it also keeps the Dec 23 approval's day. Holding the Dec 17 plan
     instead takes a card order by Mon Dec 28.
3. **The day the head lands, Dec 22–26 (the unboxer):** measure the head's WATER push-ins (6 or 8 mm).
4. **The working day after the laser lands (Dec 29 to Jan 5; Audrey or Josh):** read the laser's
   water fittings and its manual's cooling page: the pressure, whether water must flow while it is powered, and any
   filter rule. Buy A41b, the laser's BSPP adapters, in the second request (section 1, What to do 2), or from a local hydraulics
   or hardware store the same day (estimate).
5. **At commissioning (the day before S2a; the cooling lead):**
   - fill with distilled water (and the inhibitor, if the laser's manual asks for one), and run the booster and
     chiller with the laser's line on the gauges;
   - set the relief to 35 psi;
   - record the laser's inlet and outlet pressures and the flow on the rotameter;
   - check that WATER_OK drops when the booster is unplugged and when the chiller is switched off, and that
     unplugging the chiller's alarm lead stops the booster and drops WATER_OK;
   - set the head's valve to 1 L/min by a timed fill.
6. **At S2's first full-power run (fallback chiller only):** log the chiller's water temperature for 30 minutes at
   400 W. If it passes 24 °C, order the CW-6000 the same day.
7. **PR owners:**
   - mark `series.md`'s A06 row and its series layout as superseded;
   - move PR 506's `water` cable's switch from the head's return to the laser's line (same cable, same X3:17);
   - update PR 500 §0 and PR 528's L-C row to the new chiller's current.

**Verdict: change.** The loop: R, with the laser alone on the line, the head on a 1 L/min branch and the dump on tap
water. The pump: series.md's booster, its relief at 2.4 bar, with a dry-run relay. The chiller: A06 names a
chiller Boss doesn't sell, so buy Boss's CW-6000 if Boss confirms 110 V and 10.2 A or less and Sterling accepts about $400 over the
cap, else its CW-5200.
**Watch:** Boss's answer before Jan 4, the laser's measured drop at commissioning and, on the fallback, the water
temperature at S2.

## 6. Laser safety before full power

**The question.** Back-reflection protection on the used YLR-400-SM-EOS, the 1° tilt, the wedge, and the 150 W/cm²
dump rule with the −12 mm diverging lens. What must be true before anyone fires above low power, and is it in the
procedures?

**What was checked.**

- At `0605bf17` (and `c1cb8fcd`, 02:34 UTC, for README §3.2 item 4 and A35):
  - fast-track `README.md` §3.2 items 4-6;
  - `day0/safety-equipment.md` §1-§5 and `day0/README.md` §1;
  - `process/README.md` §1.5, §2.2, §5 and §6;
  - `control/README.md` (faults, §5, §8);
  - `control/ftctl/backref.py`, `commission.py` and `config.py` (`ScanField` S2);
  - `analysis/optics/back-reflection/README.md` §3, §4, §10.4 and §10.8;
  - `budget-35k/adds.csv` A35.
- PR 563's `shop/returns.md` T-L1 (`origin/claude/returns-20261217`) and PR 564 (section 2).
- Vendor sources:
  - Edmund's lens page, read through the lab Pi's browser (02:17-02:19 UTC) and on Edmund's EU and India sites
    (02:19 UTC);
  - Kentek's TRAP-IT text from search snippets of kenteklaserstore.com and photonics.com, whose pages refuse the
    runner (02:24 UTC), and a live read of Laser Focus World's listing (02:25 UTC);
  - IPG's YLR-Series User Guide P21-010078 rev A (02/2012, manualslib.com, pages 37 and 85, 02:26 UTC);
  - IPG's YLR-500-WC (G22-15681 rev 5), YLR-1000-K and YAR-10 sheets (02:25 UTC), and the IPG data sheets the first
    attempt downloaded.
- New arithmetic: [`duck/dump_lens.py`](duck/dump_lens.py).

**Findings.**

- **The diverging lens's part number was wrong, and is now fixed.**
  - "#47-630" is the page id in Edmund's URL. The product is **Stock #21-027**: Ø6.0 mm × −12 mm, UV fused silica,
    plano-concave, 1064 nm V-coat. Its specs: CA 5.4 mm, CT 2.00, R1 −5.50 mm, Rabs < 0.25 % at 1064 nm, 15 J/cm²
    at 10 ns, no CW threshold. 3 in stock, $145 (vendor, 02:17-02:19 UTC).
  - Edmund's search finds no #47-630.
  - At `0605bf17` the wrong number was in fast-track `README.md` §3.2 item 4, `budget-35k/adds.csv` A35 and
    `order-now.md`. Commit `c1cb8fcd` (Dec 19, 02:34 UTC) corrected all three, and `budget.py`'s note. This
    review's edit to README §3.2 fixes the placement and the centering below.

- **The lens can't sit where README §3.2 puts it, and the target then has to go lower** (model, `dump_lens.py`;
  5 mm beam, 400 W):
  - "About 140 mm above the focal plane (just under the window)" collides with the cover-slide holder, whose lower lip
    is at z 125.5. With the holder in, the lens's center can be at about 120 mm.
  - At h = 120 the beam on the lens is 2.36 mm (1/e²). The −12 mm lens makes it diverge from a point 13.6 mm above
    the lens (f = −12.24 mm at 1070 nm; Edmund quotes −12.00 mm at 587.6 nm).
  - On the Kentek's 50.8 mm target:

    | target below the lens | spot (1/e²) | Gaussian peak | within 150 W/cm²? |
    |---:|---:|---:|---|
    | 100 mm | 19.7 mm | 263 W/cm² | no |
    | 120 mm | 23.1 mm | 190 W/cm² | no |
    | 134 mm | 25.6 mm | 156 W/cm² | no |
    | 137 mm | 26.1 mm | 150 W/cm² | the limit |
    | 140 mm | 26.6 mm | 144 W/cm² | yes |

  - So with the holder in, the target must sit about 137 mm or more below the lens (draw it at 140), at z −17 or
    lower.
  - With the holder out (h 140), README's own "24-32 mm" gives 188 W/cm² peak at the 100 mm end. The target then
    needs 114 mm or more.
  - Kentek: "maximum power density rating of 150 W/cm²". Its text says the limit "could increase depending on
    supplied cooling loop capabilities and your ability to expand the laser beam" (vendor snippets, 02:24 UTC).
  - Kentek's drawing isn't in hand, and the stand (MK-31) and the lens holder aren't drawn (README §3.2).

- **On the lens** (model):
  - At h = 120: 18 kW/cm² peak (9 kW/cm² average). At h = 140: 13.5 kW/cm² peak (6.7 average), as first
    estimated.
  - The linear power density is 1.5-2.0 kW/cm.
  - Edmund gives only a pulsed threshold. A clean V-coat on fused silica usually takes far more CW than this, but
    no vendor CW figure was found. That is an estimate, not a rating.
  - The real risk is dirt on the coating. Inspect and wipe the lens before each step.

- **Centering on the Ø6 mm lens's 5.4 mm clear aperture** (model; watts on the lens's rim and mount at 400 W):

  | beam | h | centered | 0.5 mm off | 1.0 mm off |
  |---|---:|---:|---:|---:|
  | 5 mm | 120 | 0.01 W | 0.09 W | 1.4 W |
  | 5 mm | 140 | 0.18 W | 0.70 W | 4.7 W |
  | 7.5 mm | 120 | 3.8 W | 6.9 W | 20 W |

  - **±0.5 mm at h 120, and only with IPG's 5 mm collimator.** The collimator's diameter (5 or 7.5 mm, README §3.2
    item 3) isn't known until its label is read.
  - The beam's place on the lens depends on k: the chief ray to the field center crosses z 120 at y −8.5 (k 0.60) to
    −11.3 (k 0.80). So the guide laser has to set it, and it is red. The f-theta's lateral color at 30 mm off axis
    isn't published.
  - An Ø8 mm × −12 mm lens (Thorlabs LC4291-1064, a search snippet; price not read) has the same throw and takes
    1 mm of error with 0.004 W clipped (5 mm beam) or 1.3 W (7.5 mm; model, CA estimated at 90 %).

- **The lens's own reflections don't reach the fiber** (model; Rabs < 0.25 % a face, so at most 1 W each at 400 W):
  - **Plano face up:** it returns a converging beam that focuses at z ≈ 2h (240 mm, inside the beam tube). On the
    lens axis it couples 1.0 × 10⁻³ of its 1 W into the core: 1 mW. At the field center (30 mm off axis) the return is
    tilted about 8°, so effectively nothing reaches the core, and 1 W lands near the f-theta's exit rim.
  - **Concave face up:** R 5.5 mm makes it a 2.75 mm mirror. It focuses its 1 W 2.75 mm above itself, then spreads
    it into a ±20-27° cone, about 5 mW/cm² at the lens nose.
  - **Retro-reflection:** a concave face returns a beam on itself only if the beam converges to its center of
    curvature, 5.5 mm away. This beam converges 120-140 mm below, so it can't. That changes only if the lens is ever
    set within about 6 mm of the focus.
  - The 2-3° tilt in README §3.2 is harmless and not needed for the fiber.
  - **The bigger S2 ghosts are the stack's own.** The uncoated cover slide sends 13.5 W a face back up, focused near
    z 262 in the tube, against 4 W a face from the NIR II window. Neither couples to the core off axis
    (`ft1t3-optics.md` §4).
  - The calorimetric check needs no slide (no powder, no fume). Taking it out removes that ghost and the slide's
    6.6 % loss, which would otherwise make the dump read low.
  - **A parked beam parks the window's ghosts too.** At the field center, about 30 mm off the lens axis and inside the
    lens's Ø70 exit, the window's two ghosts focus inside the f-theta's last element and stay there for the whole
    step: 4 W a face with NIR II, 13.5 W with the uncoated #17-561 (model, from `ft1t3-optics.md` §4.3, which counts
    them only while scanning). The power steps need neither the window nor the slide: the stack stays light-tight
    with MK-02b bolted down and the tube seated on it (section 2). So, with the parked beam, run them with both out (What to do 5).

- **The calorimetric reading needs its losses counted.** The dump sees P × stack × lens × (1 − target reflectance):
  0.915 (NIR II window + uncoated slide) × 0.995 × (1 − R_t). Kentek gives no reflectance for the ABD target (its LR
  line is quoted < 3.5 %), so expect the dump to read 9 to 12 % under the set point with the slide in (model), or
  0.5 to 4 % under with the window and slide out. README §3.2 item 4's ±4 % covers the probes only.

- **ftctl can't run S2 as written.**
  - S2 parks the beam (the lens is 6 mm across), but `backref.py` refuses any mark slower than 100 mm/s, and
    `config.py` still sets S2's field to Ø62.1 mm, from the EKSMA's Ø66.3 mouth.
  - README §3.2 notes the field "still has to be redone". No dump mode or parked-beam exception is written.
  - The power-check steps (50, 100, 200, 400 W) and PR 563's T-L1 step 4 (10, 25, 50 %) have no ftctl routine.

- **Back-reflection protection on the used laser: what IPG documents, and what it doesn't** (vendor):
  - The YLR-Series User Guide (P21-010078 rev A, 2012), Table 17, "HIGH BACK REFLECTION": "The back reflected power
    exceeded the preinstalled maximal applicable level." "Laser emission is switched off." Reset with RERR. The
    YLR-200-AC guide puts it on status bit 3 (0 = OK).
  - No YLR-SM sheet read gives the level. The guide points to "the SPECIFICATION ... document included with this
    product". IPG's per-unit sheet for a YAR-10 amplifier gives "Permissible Back Reflection Level 200 mW", a
    different product.
  - The YLR-500-WC and YLR-1000-K sheets have no back-reflection row. The YLR-200-SM-EOS sheet doesn't mention it
    (back-reflection README §3).
  - `ftctl` reads STA once before arming and refuses with bit 3 set. It polls it at 5 Hz while scanning, so a trip is
    seen within about 0.2 s, after the laser has already shut itself off (control README, BACK_REFLECTION).
  - **Unknown without IPG and the serial number:**
    - whether this EOS unit has the sensor fitted and enabled;
    - its trip level, in watts or as a share of the output;
    - whether it sees cladding light (7 to 18 W in the model) or only the core;
    - the affixed collimator's rating for light on its face and housing (34 to 58 W in the model at the worst
      point);
    - the collimator's beam diameter;
    - the fiber length;
    - and the laser's cooling limits (flow, pressure, temperature).
  - The tracer's 1 W core figure is a fiber-fuse estimate, not IPG's.
  - The question to IPG is written (control README "back-reflection protection in this unit"; back-reflection
    README §10.8 rank 13, "Proposed (not sent)"), but **not sent**.

- **The 1° tilt and the wedge are not in the CAD or the parts list.**
  - The tilt is in the procedures as optional, "only if the back-reflection alarm trips" (`process/README.md` §5
    item 6). Its sign and pivot check is written (README §3.2 item 6; back-reflection README §10.8).
  - The wedge appears only in PR 564 and in back-reflection §10.8, labeled custom.
  - Neither matters at S2: the dump at the field center is 30 mm off the lens axis, and nothing there forms a melt
    pool. They matter from FT-0's first melt pool on (section 2).

- **The bead-blasted plate for the 50 W first shot may not exist** (section 3): MK-05 will most likely arrive
  machined, and no blast cabinet is on the list.

**What must be true before anyone fires above low power** ("low" = the guide laser; S2 starts at 50 W):

| # | Item | Where it is written (branch `claude/desktop-lpbf-fast-track` unless named) | Who confirms | By when |
|---:|---|---|---|---|
| 1 | The LSO's sign-off: Class 1 in operation, first light before the Class 1 check, eyewear, signs, interlock proof | questions in `day0/README.md` §1 and `day0/safety-equipment.md` §5; PR 563 T-L1: "No emission before the LSO's sign-off". **No reply recorded** | Sterling with the LSO | send Mon Dec 21; signed by Jan 12 |
| 2 | Registration, written SOP with an emergency section, training, authorized-user list (the LSO asked for written alignment and maintenance procedures, `budget-35k/README.md`) | **drafts on PR 505** (open, Dec 18; none approved): `procedures/06a-operating-sop.md` with its posted emergency section, `06b-service.md`, `06c-training-records.md`, `06d-alignment.md`, `06e-emission-light-signs.md`, `06f-lockout-tagout.md`, `08c-incident-plan.md` and `questions-ehs-lso.md`. The operating SOP leaves commissioning to README §3.11, but `06d-alignment.md` drafts S2's dump work (tasks A7 and A8, and its §5), with the beam circling the dump's center under the window and never parked (its §2 rule 10). **This section's S2 (a parked beam on the dump's lens, with the window and slide out, rows 10 and 15) is not written, and contradicts 06d.** PR 508's Ø10 mm circle runs 5 mm from the dump's center (about 3.1-3.6 mm at the lens's height, model), so with the Ø6 lens in place it would sweep the lens's rim and mount; and neither PR 505 nor PR 508 mentions the dump's 150 W/cm² rule (row 7) | Sterling and the commissioning lead | PR 505's drafts to the LSO Mon Dec 21; S2's procedure, a revision of 06d's A7 and A8, by Wed Dec 30 (with 2-3 weeks of review, estimate, back by Jan 13-20, before S2 in the middle case) |
| 3 | The closed box: Saginaw box (E1), door and beam-tube switches (row S5, D4NS-2CF), G9SE-201 chain (row S1), E-stop, key | `day0/safety-equipment.md` §1-§2; `control/README.md` §2. **E1 is a pending order; rows S1 and S5 are Jan 4 lines** | Sterling (orders), the controls lead (wiring) | confirm E1's ship date Dec 21; the box in hand by Wed Jan 20, the switches and chain by Jan 8 |
| 4 | Chain proof test with the laser off; drop timing with the supply on and emission off (EMOFF), < 500 ms | `control/ftctl/commission.py` `chain_proof_test`; `day0/safety-equipment.md` §2 #6 | the controls lead, witnessed by the LSO | S2 day, before the first EMON |
| 5 | Eyewear: three Thorlabs LG1 (OD 7+, D LB6 at 1070 nm), worn until the Class 1 check passes; NOTICE sign posted. `day0/safety_kit.py` works at 300 W, the laser planned before Dec 18. At the bought laser's 400 W, LG1 still has OD margin (5.3 needed against 7+), but D LB6 holds the collimated beam only to 98 W, and the full 400 W only from 0.51 m past the focus, against 0.44 m at 300 W (model, [`duck/safety_400.py`](duck/safety_400.py)). So the eyewear is a backup for a leak at the 100-400 W steps, not protection from a direct hit. Give the LSO the 400 W numbers | `day0/safety-equipment.md` §1, §3.1-3.2 (rows S2 and S10: Jan 4 lines) | Sterling | in hand by Jan 11 |
| 6 | Cooling on and proven: laser water in IPG's window (21-25 °C; 1.5-3.5 bar and ≥ 3.5 L/min on the YLR-500-WC sheet; L1's own sheet not read), the head's aperture, and the dump at ≥ 2.84 L/min for 201-500 W (0.95 L/min up to 200 W), ≤ 50 psi (Kentek, vendor) | `cooling/series.md`; `control/README.md` COOLING_FAULT (**the head's flow switch only**). Under section 5's loop R the dump runs on tap water to the drain (20 psi regulator), the head's branch has a needle valve and a spinner, and nothing interlocks the dump's flow. The Jan 4 list now moves L11 to the dump's tap line, set at about 3 L/min (Kentek wants 2.84 L/min or more above 200 W), on a spare input of C3's board; until ftctl reads it, read the dump's flow at each power step (a spinner, or a timed bucket at the drain). **Not written** | the cooling lead | S2 day: flow read at each step |
| 7 | The dump's 150 W/cm² rule: lens #21-027 (or an Ø8 mm × −12 mm), its holder and the dump's stand drawn for h ≈ 120 mm and the target ≥ 137 mm below the lens (drawn at 140) | README §3.2 item 4 (part number fixed at `c1cb8fcd`; **h 140 collides with the slide holder; stand and holder not drawn**) | the CAD and fab leads | drawn by Jan 6, made by Jan 11 |
| 8 | The collimator's beam diameter read (5 or 7.5 mm): it decides whether the Ø6 lens works | README §3.2 item 3; PR 563 T-L1 step 1 photographs the label | Audrey or Josh (the working day after the laser lands); IPG with the serial number | Dec 29 to Jan 5 |
| 9 | Beam position and size proven before power: guide beam centered on the lens; then a short low-power shot (5-10 W, under 1 s) on thermal paper or a black-anodized coupon over the lens holder (centering) and on the target plane (spot ≥ 26 mm) | README §3.2 item 4 (this review's edit) has the guide-beam check and the 5-10 W burn check; **not yet in an SOP** | the commissioning lead | S2, before 50 W |
| 10 | ftctl's S2 mode, for the setup picked (What to do 5). Parked beam: a parked beam allowed only with the dump fitted, at a fixed galvo command on the lens; S2's field replaced (Ø62.1 → the lens). Circling beam: PR 508's dump routines in gates of 50 ms or less (06d §2 rule 13) | **not written** (`config.py` still EKSMA; `backref.py` refuses parked beams; PR 508's `dump_circle_layer` chains about 32 loops into one gate of about 1 s, 06d A7) | the controls lead | by Jan 11 |
| 11 | The power ramp and who stops it: 50, 100, 200, 400 W, with the hold criteria at each step (ΔT matches the setpoint within the stack's loss; STA bit 3 clear; no rise on the head or collimator; camera clear) and a named person at the E-stop | steps: README §3.2 item 4, PR 563 T-L1 step 4 (10/25/50 %). PR 508 (open, Dec 17, `commissioning/README.md` checks 4-5) sets a different ladder, 10 to 100 % in 10 % steps then back down, each hold at least max(120 s, 5τ + 60 s), with the beam circling a Ø10 mm circle in the dump and the window and slide in. PR 505's `06d-alignment.md` A8 already uses it, and its receiving procedure (P-01 §5.1) uses PR 563's 10/25/50 %. **Pick one ladder and beam pattern, and make PR 505's drafts match; the stop person is not written** | the commissioning lead, the LSO present | in the SOP (row 2) |
| 12 | Back-reflection checks before melting: 50 W lines on a bead-blasted plate, with STA bit 3 watched; ftctl's keep-out, speed floor and inward hatch on | README §3.2 item 6; `process/README.md` §2.2 rung 1; `backref.py`. **The blasted disc is missing** (section 3) | the commissioning lead | FT-0 (not S2) |
| 13 | IPG's answer on back-reflection protection for this serial number (sensor fitted, trip level, cladding, collimator rating, beam diameter) | question written (control README; back-reflection §10.8 rank 13), **not sent** | Sterling | send with the serial the day the label is read (What to do 4); answer before FT-0's first melt pool |
| 14 | The head tilt (1.5°: 0.89 W into the core on the blanks, simulated, section 2), turned about the bed, sign and pivot checked with the guide beam, or tracks kept 30 mm or more from the lens axis until it is fitted | README §3.2 item 6 (the check); `process/README.md` §5 item 6 (optional only). **The mount is not drawn, and the 30 mm rule is not written** (this review adds it to `process/README.md` §2.2) | the CAD lead; the commissioning lead | before FT-0's first track |
| 15 | The window and cover slide out for the parked power steps, and fitted for anything at the powder plane (focus ladder, field grid, FT-0); the beam tube seated on MK-02b for every shot | `cad/ft_model.py` `P['win_t3']`; `day0/safety-equipment.md` §2 #7. **The window isn't ordered** (section 2) | the commissioning lead | S2's ladder; Jan 4 order |

**Cost of being wrong.**

- **The lens set as written** (Ø6, h 140, target 100 mm down):
  - the Kentek's target sees 188 W/cm² peak;
  - a 0.5-1 mm miss puts 0.7 to 4.7 W on the lens's rim at 400 W;
  - with a 7.5 mm collimator, 13 W even when centered (model).
  - A burned target or lens costs $420 or $145 and a week. A dump damaged at 400 W inside the closed box is also an
    LSO question.
- **The part number:** ordering "#47-630" on Jan 4 would have failed or brought the wrong item, and the lens would
  have had to be reordered (S2 is about Mon Jan 25 in the middle case, section 1; Jan 13 on the Dec 17 dates). Fixed
  at `c1cb8fcd`.
- **IPG's protection unknown at FT-0:** the model puts 0.9-4.3 W into the core from a melt pool. If the unit has no
  working trip, a fiber fuse is possible: the $2,190 laser plus IPG's repair, and weeks (estimate). Asking costs a
  message.
- **No ftctl S2 mode:** S2 runs by hand outside the supervisor's checks, or slips a day or two while it is written
  (estimate).

**What to do.**

1. **In the second request (section 1, What to do 2; Sterling):** the lens as **Edmund #21-027**, as A35 now says (`c1cb8fcd`), if the parked beam
   is picked (What to do 5) and the collimator reads 5 mm (item 3). Or an Ø8 mm × −12 mm (Thorlabs LC4291-1064, if its page shows stock) to take the centering
   error. Correct README §3.2 item 4's "about 140 mm ... 100–140 mm below" to h ≈ 120 and 137 mm or more (done in this
   review).
2. **By Jan 6 (CAD run):** draw the dump's stand, and the lens holder if the parked beam is picked (What to do 5), for the Kentek:
   - the lens at h = 120 ± 5 mm, centered at the field center's crossing (y −8.5 to −11.3, set on the guide beam,
     with ±2 mm of travel);
   - the target 137 mm or more below the lens (drawn at 140), or h 140 with the slide holder out and the target
     114 mm or more below;
   - the lens tilted 2°.
   - Read Kentek's drawing first (through the lab Pi's browser if Kentek's site refuses the runner).
3. **The working day after the laser lands (Dec 29 to Jan 5; Audrey or Josh):** read the
   collimator's label for its beam diameter. If it says 7.5 mm, order an Ø8 mm
   × −12 mm or Edmund #21-029 (Ø9 mm × −13.5 mm, 1 in stock on the Canadian listing) in the second request (section 1, What to do 2) in place of #21-027.
   At h 120 they clip 0.10 W and 0.01 W centered, against 3.8 W on the Ø6 (model; CA taken as 90 % of the diameter,
   estimate), and the target then needs 87 mm (Ø8) or 99 mm (Ø9) below the lens. With only the Ø6 in hand, lower it
   to h ≈ 100 (0.5 W clipped centered; target 110 mm or more below).
4. **Send IPG the back-reflection questions with the serial number** ([questions](out/questions-dec19.md)), the day the label is read.
5. **By Wed Dec 30 (Sterling and the commissioning lead):** first settle which S2 setup stands: PR 505's and PR 508's
   circling beam (no dump lens, the window and slide in; its 150 W/cm² check not done) or rows 10 and 15's parked beam
   on the lens. Then draft S2's procedure from rows 1-15 as a revision of PR 505's `06d-alignment.md` tasks A7 and A8
   (and of its §2 rule 10 if the parked beam is picked), not an addition. Say in the Dec 21 message to the LSO that A7 and A8 will change. The draft has:
   - the ladder and its holds: PR 508's checks 4-5 (already 06d's A8) or the steps above, with the beam pattern and
     window that go with the setup picked;
   - the low-power burn check of the beam's position and size (row 9);
   - the window and the slide out for the power steps, if the parked beam is picked (row 15);
   - the stack and lens losses in the power reading;
   - and who stops the ramp.

   Send it to the LSO (the sign-off questions and PR 505's drafts went Mon Dec 21, rows 1 and 2). With 2-3 weeks of review (estimate) it comes
   back Jan 13-20, before S2 in the middle case (Mon Jan 25, section 1); with the S1 wall bought early (S2 Tue Jan 19),
   only a two-week review is in time. A Jan 8 draft would come back Jan 22-29. The stand, ftctl's S2 mode for the setup
   picked (row 10, What to do 6), and for the parked beam the lens (rows 7 and 8), follow in a revision.
6. **By Jan 11 (controls run), for the S2 setup picked (What to do 5):** for the parked beam, an ftctl S2 dump mode (parked beam allowed only in S2 with a `dump_fitted` flag, at
   one galvo command; field = the lens), and a routine for the 50/100/200/400 W steps that logs the dump's ΔT and the
   STA word; for the circling beam, PR 508's dump routines in gates of 50 ms or less (06d §2 rule 13).
7. **Before FT-0's first track:** the head tilt mount (section 2), or single tracks 30 mm or more from the lens axis.
   Plus a blasted disc (section 3).

**Verdict: change.** The safety plan (closed box, chain, eyewear, ramp, STA bit 3) is sound and mostly written.
But S2 is written two ways that contradict, and neither can run as written:
- the parked beam (README §3.2, corrected in this review, and this section): the lens (its part number now fixed) has
  no stand or holder drawn for h ≈ 120 mm with the target 137 mm or more below; it needs centering to ±0.5 mm and a 5 mm collimator nobody has confirmed; and ftctl
  refuses the parked beam;
- the circling beam (PR 505's alignment draft and PR 508): no dump lens, the dump's 150 W/cm² rule not checked, and PR
  508's dump routines hold one gate of about 1 s against 06d's 50 ms rule (row 10);
- and the LSO, the SOP and IPG are all still open.

None needs money beyond about $145. Each row needs a named owner by Mon Dec 21: the collimator read comes the day
after the laser lands, S2's setup and procedure are due Wed Dec 30 (a revision of PR 505's `06d-alignment.md` A7 and A8), and the stand (and, for the parked beam, the lens holder) Jan 6.

## 7. The used Zaber and its hedge

**The question.** "With the PS14S and X-USBDC bought, is anything else needed for its bench test (cables, controller
settings, the M8 limit sensors)? Is the Jan 20 decide-by and Jan 29 return date still right?"

**What was checked.**

- Zaber's pages, read Dec 19 between 02:15 and 02:30 UTC: the [X-LSM150A](https://www.zaber.com/products/linear-stages/X-LSM/details/X-LSM150A)
  page and the [X-LSM user's manual](https://www.zaber.com/manuals/X-LSM); the [PS14S-48V37](https://www.zaber.com/products/accessories/PS14S-48V37),
  [X-USBDC](https://www.zaber.com/products/accessories/X-USBDC) and [PTB2](https://www.zaber.com/products/accessories/PTB2)
  pages (the X-USBDC again through the lab Pi at 02:20 UTC, with Zaber's holiday banner);
  [Firmware 6 to Firmware 7 Changes](https://www.zaber.com/firmware-6-to-firmware-7-changes); the Zaber Motion
  Library's [supported platforms](https://software.zaber.com/motion-library/docs/support/platforms); the ASCII
  [protocol manual](https://www.zaber.com/protocol-manual)'s `move abs` entry (downloaded 02:28 UTC); the X-LSM150A
  datasheet PDF (02:48 UTC; its speed charts are images and weren't read).
- The code that will drive the stage: ftctl's `control/ftctl/hw/zaber.py` at `0605bf17` and on PR 510 (`bda5bdc4`),
  and PR 484's `byu-recoater/tests/zaber_bench.py`.
- PR 484 `motion-alternatives/` at `3cc39c38` (pushed 02:07 UTC today): README §5, `byu-recoater/tests/README.md`,
  `byu-recoater/out/cost.md`. PR 563 `shop/returns.md` at `de42c333` (eBay's rules as read through the Pi on Dec 17;
  eBay's help pages showed the review's browser a bot check at about 02:30 UTC).
- `budget-35k/bought.csv` and `adds.csv` (A12, A13, A17-A19, A70), `parts.csv` M1d, M1e and C5,
  `control/custom-pcbs/README.md` (all at `0605bf17`). AutomationDirect's
  [7000-08101-0310500](https://www.automationdirect.com/adc/shopping/catalog/cables_(terminated)/circular_connection_cables/7000-08101-0310500)
  page (about 02:31 UTC).

Findings:

- **What the used stage is** (vendor, Zaber's page and manual):
  - built-in controller, a 2-phase stepper (200 steps a turn, 600 mA a phase, 3.5 mH), a 0.6096 mm lead screw that doesn't back-drive
    (datasheet), and **no encoder**;
  - 152.4 mm travel, **26 mm/s top speed**, 25 N continuous and 55 N peak thrust, 250 N centered load, repeatability
    under 3 µm, backlash under 12 µm, 50 µm accuracy;
  - power: 24-48 VDC, 350 mA at most, on a **2-pin screw terminal** (pin 1 supply, pin 2 ground);
  - data: two locking 4-pin M8 connectors, Prev and Next, RS-232 at 115,200 baud in Zaber ASCII. Pin 1 of each
    carries the supply (up to 4 A), so "X-Series devices carry power through the daisy chain";
  - homing: a **magnetic Hall sensor**, at the motor end as the manual implies. The manual describes no away
    sensor: the ends of travel are software limits (`limit.min`, `limit.max`) once it is homed. Until it is homed
    it moves only toward the sensor.
- **Against the X-LSM150B-E03 the plan drew:**

  | | X-LSM150A (bought, used) | X-LSM150B-E03 (planned) |
  |---|---|---|
  | top speed | 26 mm/s (vendor) | 104 mm/s (vendor) |
  | lead, microstep | 0.6096 mm a turn, 0.0476 µm (vendor) | 2.4384 mm a turn, 0.1905 µm (vendor, PR 510's notes) |
  | thrust | 25 N continuous, 55 N peak (vendor) | 25 N continuous (vendor) |
  | encoder | none: a stall loses steps with no flag | 200 lines a turn, 3.05 µm a count; a stall raises FS (PR 510's notes) |
  | envelope | the same 84.8 × 21.0 × 290.0 mm, knob, M8s and power terminal in the same places (PR 484, Zaber's STEP files) | |
  | weight | 0.41 kg (vendor) | 0.43 kg (vendor) |

  What the speed costs: a 140.5 mm stroke (parks at −64.0 and +76.5) at 26 mm/s each way takes 10.8 s a layer,
  against 4.9 s at `config.py`'s 40 mm/s spread and 104 mm/s return (model, acceleration left out). That is 5.9 s more
  a layer, about 66 min more on a 20 mm build at 30 µm (model). The powder studies spread at 40 mm/s
  (`budget-35k/README.md`), so a layer spread at 26 mm/s is untested here.
- **The PS14S-48V37 fits.** It gives 48 V at 3.75 A through a "2-pin 5 mm pitch terminal block" and is sold for
  "X-Series and E-Series products" (vendor). Zaber sells the same plug alone, PTB2 ($5), for "X-Series ... products
  that take 24-48 V" (vendor). The stage draws 9 % of it, and the BYU piston's CL42T can share it
  (`custom-pcbs/README.md`: "The plan doesn't say"; about 1-2 A, estimate). **48 V is the right choice for this
  stage:** at 26 mm/s the motor turns 42.7 times a second, 117 µs a full step, and the winding needs about 44 µs to
  reach 0.6 A at 48 V against 88 µs at 24 V (model, L·I/V). Its torque at top speed depends on that margin.
- **The X-USBDC is the only cable the bench test needs, and its order is still pending.** It is a "6 ft (2 m) M8
  female to USB-A conversion cable", $46, 1-5 days, and "Only one X-USBDC is needed per X-Series daisy-chain"
  (vendor). It plugs straight onto the stage's Prev connector. Zaber "will be closed Dec 25, Dec 28, and Jan 1 and have
  limited service from Dec 24 — Jan 1" (vendor banner, 02:20 UTC), so neither Zaber part is sure to be in by Dec 30.
  The stage still powers up and moves on its own knob with no PC (vendor manual), which is a first check.
- **The M8 limit sensors belong to the BYU-built piston, not the Zaber.** `adds.csv` A12 buys 2 × AutomationDirect
  DW-AS-623-M8-001 inductive switches ($23.50 each) and A13 two CD08-0A-020-A1 cables ($12.50 each) for the screw
  piston's home and over-travel. Neither is bought, and the Zaber needs neither. `custom-pcbs/README.md` asks that the
  over-travel switch be the normally closed DW-AS-624-M8-001, so that a cut cable reads as tripped. Make that change
  when A12 is ordered.
- **What the bench test needs beyond the two Zaber parts:** nothing more from a vendor, but five things from the lab.

  | item | what | status | cost |
  |---|---|---|---|
  | PC | any Windows or Linux laptop with USB; Zaber Launcher (free); Python 3.10 or later with `zaber-motion` (needs glibc 2.35 on Linux; 64-bit Arm is supported, so the Pi 5 works) | lab | $0 |
  | base | a 1/2 in. 6061 plate with the deck's holes, or an optical breadboard. The stage has M3 and M6 threaded holes (vendor): check its pattern against the breadboard | lab stock, about 1 h in the shop (estimate) | $0-30 |
  | load | the hopper and its bracket aren't made yet: a 0.3-0.5 kg steel block on the carriage's tapped holes in their place, and a 25 mm gauge block as T1's target | lab | $0 |
  | indicator | 1 µm, with a stand and a lifter: PR 484 prices a Mitutoyo 2109S-10 ($249.95, Penn Tool) and an iGaging 35-A67-25 ($119.95). Neither is bought | borrow (the 117 EB shop) | $0, or $120-250 |
  | force | a push-pull gauge or a luggage scale reading 0.1 N up to 30 N, and a 0.5 kg mass on a string over a pulley for a 5 N drag | borrow | $0, or $15-20 (estimate) |

- **Controller settings: ftctl's move call needs firmware 7.25 or later (PR 484's bench program has handled older
  firmware since `e9fc6208`, What to do 2), and nobody knows this unit's firmware.**
  - In `move abs <position> [<maxspeed> [<accel>]]`, the speed and acceleration arguments were "Introduced in 7.25"
    (vendor, ASCII protocol manual).
  - ftctl's `ZaberAxis.move_abs` (base branch and PR 510) passes a speed and an acceleration with every move, so on
    older firmware the stage would reject every move. PR 484's `zaber_bench.py` did the same until `e9fc6208`.
  - X-LSM stages moved to firmware 7 in June 2019. Firmware 6 units have a **green** power receptacle and firmware 7
    units a **black** one, and going from 6 to 7 "would need to be returned to Zaber to have the controller replaced"
    (vendor). The Motion Library needs firmware 6.14 or later for ASCII (vendor).
  - PR 510's drift check (`tools gotolimit home neg 1 0`) needs 7.07 or later (its own docstring) and returns False
    on older firmware. It is FT-1's only stand-in for the missing encoder.
  - On the base branch, ftctl's `DEVICES` looks for an "X-LSM150B" and an "X-VSR20A" on the chain, so it would refuse
    the used stage. PR 510's `DEVICES_NOW` and `MODEL_SPEC` (26 mm/s, 260 mm/s²) fix that once merged.
  - A used stage keeps its last owner's settings: `maxspeed`, `accel`, `limit.max`, `driver.current.run`, the device
    number, even the baud rate. Read and save them all before changing any.
  - **The fix if the firmware is older than 7.25:** set `maxspeed` and `accel` with `axis.settings.set(...)` when the
    speed changes, and call `move_absolute` without them. That is about ten lines in each program (estimate).
- **The dates:**
  - **Delivery:** eBay's estimate is Dec 29-30 (PR 563's read through the Pi, 23:44 UTC on Dec 17). eBay's clock starts at the actual
    delivery if it comes early, and at the **estimate** if it comes late (eBay's Money Back Guarantee text, PR 563).
    So the window closes **Thu Jan 28 or Fri Jan 29**, and a carrier holding the box over the break for its import
    fee doesn't move that. If the fee isn't paid, the guarantee doesn't cover the item ("The buyer didn't pay
    applicable import charges").
  - **PR 484 (3cc39c38):** the Zaber's T0 and T1 on Dec 30 (or Jan 4-5), BYU parts made Jan 6-11, T3 on Jan 19, and
    the decision on **Wed Jan 20**. That date belongs to route C, the January bake-off. PR 484 *recommends* route B:
    keep the Zaber and build the BYU stage after first coupons. Holding both through January was $1,088 over the cap
    at $639 of headroom; at today's $787 it is about $940 over (model). On route B the only decision inside the
    window is the Zaber's own acceptance test.
  - **A remorse return** (route C passes): the buyer pays, and "If you use an eBay shipping label, it will be
    deducted from your refund amount" (item page, PR 563). To Israel: USPS Priority Mail International about $90-125
    (4-7 lb), a courier $150-300, plus insurance (PR 563, estimate). A CN23 customs form or commercial invoice
    marked "returned goods" goes with it: a Canadian-made stage, $999. That is under $2,500, so no export filing
    (estimate). The import fee doesn't come back without a customs drawback claim, which isn't worth filing at
    $120 (PR 563).
  - **A not-as-described return** (it fails its test): the seller pays the return and refunds the price, whatever
    the listing says about returns, and "use ... necessary to determine the quality or functioning of the item" is
    allowed (eBay's text, PR 563).

  | outcome | paid | back | net cost |
  |---|---:|---:|---:|
  | keep it | $1,390 | $0 | $1,390 |
  | remorse return (route C passes) | $1,390 + $90-300 return shipping | $1,073 (the stage and its tax), or about $1,270, everything but the import fee | **$210-617** |
  | not-as-described return (fails its test) | $1,390 | about $1,270 | **about $120** (the import fee) |

  (paid and back: vendor and PR 563's figures; net: model)
- **Is Jan 20 still right?**
  - **On route B** (the only route the cap allows today), Jan 20 decides nothing. The decision is the acceptance
    test, and it should come early: the BYU fallback needs its parts made Jan 6-11 (PR 484). So decide the day the PC
    test runs: Fri Jan 8 if the X-USBDC is in by then, **Wed Jan 13 at the latest** (Zaber's holiday notice may hold
    it to Jan 8-13, section 1).
  - **On route C,** Jan 20 leaves 8 days before Jan 28: enough to open a return and ship it. But PR 484's clause
    "If T2 ran on the surrogate: return only once the short AlSi10Mg run in FT-1 is clean (by about Mon Jan 25)"
    leaves 3 days, or 2 if the stage lands a day early. Drop that clause: a decision that isn't made by Jan 22 keeps
    the Zaber.
- **For FT-1, outside the bench test:** inside the box the stage takes its 48 V and its data through one cordset. The
  X-VSR20A used to put the 48 V on that chain, so PR 484 adds a junction box, JB1, to put 48 V on the cordset's pins
  (the lean plan prices it at $20-50, estimate). JB1 is not in `budget-35k`. PR 484's option H kept the
  field-wireable M8 male (bought Dec 18) because a new X-VSR20A was to carry the 48 V. With the BYU-built piston,
  nothing on the chain does. JB1 can still use that plug, on a short 4-core pigtail for the X-USBDC to plug into: a
  small box, two glands and a 4-way terminal strip (estimate).
  - The cordset (Tameson 7000-08101-6310500, ships from Europe) was deferred, and `order-now.md` has it in hand about
    Jan 22.
  - AutomationDirect lists the same family's 4-pole right-angle M8 female, 5 m, PUR cordset (7000-08101-0310500) at
    $15.00 with "82 Available" (vendor, 02:31 UTC). It ships from the US, about Jan 6-8 if ordered Jan 4 (estimate).
  - Its cutsheet gives no voltage rating. `parts.csv` M1e chose this family for 60 V DC, so check the rating before
    ordering.
  - The piston and hopper board's README routes the recoater's 48 V "on bought barrel-jack pigtails", but the PS14S
    ends in a 2-pin terminal plug (vendor). Use PTB2 plugs ($5) there. The board isn't bought.

**Cost of being wrong.**

- **The PS14S or the X-USBDC comes late** (Zaber closed Dec 25, 28 and Jan 1): no money lost. The PC test moves from
  Dec 30 to Jan 4-8, and the knob test still runs on the day the stage lands. If the stage then fails, the BYU fallback
  starts that much later, and first coupons slip day for day (model).
- **The firmware is older than 7.25 and nobody checks first:** PR 484's bench program and `zaber_accept.py` handle
  it, but ftctl's move call (PR 510) rejects every move at FT-1. It costs no money and about 1 h to patch
  (estimate).
  - Older than 7.07: no drift check in FT-1, only full re-homes.
  - Older than 6.14: no ASCII through the Motion Library, so ftctl needs a binary-protocol path (1-2 days, estimate)
    or Zaber replaces the controller (a quote, weeks).
- **It fails after the window closes:** about $1,500 for a stage that doesn't work. FT-1 then needs the BYU stage, or the
  X-LSM150B-E03 (about $3,000) on a requisition, and first coupons move to February (PR 484).
- **Route C runs past Jan 22 and the window is missed:** FT-1 keeps both stages, about $940 over the cap (model).
- **The import fee comes in above $120:** the $120 in A19 is an estimate (about 10 % of the price). Zaber's own tariff
  FAQ puts "motorized positioners with or without controllers" under Section 232 at 15 %, even when Canadian-made
  (vendor, 02:31 UTC). That is about $150 on the $999 price, plus the carrier's brokerage fee (estimate). Budget about
  $150-190: every dollar over $120 comes out of the cap's headroom (section 10), and the table above rises by the same
  $30-70. The carrier's bill settles it.
- **The import fee isn't paid when the carrier asks over the break:** the box waits at the carrier, eBay's clock
  runs anyway, and eBay's guarantee doesn't cover the stage. That puts about $1,500 at risk.
- **The cordset comes from Tameson on Jan 4:** it lands about Jan 22, three days after PR 484 puts the recoater in
  FT-1 (Jan 19). From AutomationDirect it is about $5 less and about two weeks sooner (estimate).

**What to do.**

1. **Now (Sterling, 10 minutes):**
   - Confirm in Zaber's e-mail that the X-USBDC order went through. If it didn't, reorder it on the card before
     Zaber's limited service starts Dec 24 ($46 plus shipping and tax).
   - Name who pays the import fee when the carrier asks. PR 563 suggests the person receiving over the break
     (Audrey), or ship it to someone in town.
2. **Before Dec 29 (Audrey or Josh, who run PR 484's T1):**
   - A firmware check in `zaber_bench.py`: **done on PR 484** (`e9fc6208`, Dec 19 03:17 UTC, from this section).
     It reads the firmware and, below 7.25, sets `maxspeed` and `accel` and puts them back at exit. Checked
     there with `--sim` and a stub library only. PR 484 also took this section's dates (`38a48235`): acceptance by
     Fri Jan 8 and any return opened by Fri Jan 22. Jan 8 holds if the X-USBDC is in by then; Wed Jan 13 is the
     latest (step 4).
   - Make the same change in ftctl's `ZaberAxis.move_abs` on PR 510 before FT-1. **Not done.**
3. **The day it lands (Dec 29-30, Audrey or Josh): the knob test.**
   - Photograph the stage and note its serial number and the color of its power receptacle (green: firmware 6;
     black: firmware 7).
   - Keep the box and keep powder away from the stage.
   - Measure the base's hole pattern and the carriage's height against Zaber's current STEP: PR 484's fit check used
     today's model, and an older revision may differ.
   - Power it from the PS14S, or from a lab 24-48 V supply through a PTB2 plug: the green LED should come on.
   - Turn the knob. If the stage moves only toward the motor end, that is the manual's unhomed behavior, not a fault.
     If it doesn't move at all, it may already be at that end: leave that to the PC test.
   - A red LED, or grinding, is a not-as-described return, opened that day.
4. **The PC test (Audrey or Josh), the day the X-USBDC lands (about Jan 8-13 given Zaber's holiday notice, estimate, section 1;
   decide by Wed Jan 13 at the latest, still 9 days inside Jan 22).** About 3 h, with a
   0.5 kg block on the carriage, the stage bolted to the base. Every row goes into PR 484's `data/` CSVs.
   [`zaber_accept.py`](zaber_accept.py), new in this review, runs steps 1 to 4 on firmware 6.14 or later (Zaber's Motion Library refuses older). It takes the speed
   through the settings below 7.25, skips the drift check below 7.07, saves the stage's settings first, and puts the
   run current back afterwards. Below 7.25 it leaves `maxspeed` and `accel` changed: restore them from the saved
   file. It has run only in its `--sim` mode.
   1. Connect in Zaber Launcher. Save every setting to a file, and record `get version`, `system.serial`,
      `system.voltage` (about 48 V expected) and `system.temperature`. Clear the warnings; there should be no FF or
      FV.
   2. Home it 20 times from different positions. On firmware 7.07 or later, `tools gotolimit home neg 1 0` after
      each home gives the sensor edge as the controller sees it.
   3. Run 50 strokes, 1 to 151.4 mm, at 26 mm/s at the stage's own current, then the drift check. A stepper
      that stalls loses a whole electrical cycle (4 full steps, 12.2 µm here, model), so drift under 12 µm means no
      steps were lost.
   4. Set `driver.current.run` to the cap that keeps a crash under 20 N (about 36 % of the stage's own current,
      20 N against 55 N peak, estimate). Repeat step 3 against a 5 N drag (0.5 kg over a pulley). Then push the
      moving carriage with the gauge until it stalls, and record the force. The cap is right if the stage holds the
      strokes and stalls between 5 and 20 N.
   5. Run PR 484's T1 at point C only: 20 strokes read on the indicator. Its marks are σ ≤ 1.5 µm and every stroke
      within ±5 µm.
   - **Keep** it if all of these pass.
   - **Open a not-as-described return the same day** if it:
     - won't power up, or shows a fault flag at 48 V;
     - won't home, or travels less than 152.4 mm;
     - grinds or has a rough spot;
     - loses steps at its own current against 5 N;
     - repeats worse than Zaber's 3 µm at point C.
   - **If it passes everything except step 4** (it can't hold 5 N at a current that keeps a crash under 20 N), it
     works as described. Take that to Sterling as a design question: route C's breakaway arm, or a higher crash force.
5. **Jan 4 list:**
   - the cordset from AutomationDirect (7000-08101-0310500, $15) in place of Tameson's;
   - JB1's parts;
   - A12 with one DW-AS-624-M8-001 (normally closed) for over-travel.
   ([`out/jan4.csv`](out/jan4.csv))
6. **The dates: done on PR 484** (`38a48235` to `8edaf679`, read Dec 19 about 04:30 UTC):
   - Wed Jan 20 kept as route C's decision date;
   - **Fri Jan 22 the last day to open any return** on this stage, with acceptance by Wed Jan 13 at the latest;
   - the Jan 25 surrogate clause gone: the short AlSi10Mg run counts only if it is clean by Jan 22.
   - Still for Sterling: read the real close date off the order the day it lands (30 days from the estimate or the earlier actual
     delivery).

**Verdict: keep** the stage: it is the hedge the cap allows, and its supply fits. **Change** the dates (acceptance by
Fri Jan 8, Wed Jan 13 at the latest; any return opened by Fri Jan 22) and ftctl's move call before FT-1. PR 484 has
already made both changes on its side. **Watch** the X-USBDC
order and the import fee.

## 8. Power supplies

**The question.** "HRP-600-24, HDR-150-15 ×2 (the head's ±15 V), the 48 V Zaber supply, and the deferred
SDR-240-24/DDR-30G-12: check each against the loads and the cabinet layout. Is anything now missing for S1's head
test?"

**What was checked.**

- Mean Well's datasheets for the HDR-150 (dated 2026-10-09), HRP-600, SDR-240 and DDR-30, from meanwell.com at
  02:34 UTC. SCANLAB's hurrySCAN 20/25/30 datasheets (2009 and 12/2014, the first attempt's downloads) and its
  current pin-out sheet for the 20-30 mm heads (read 02:18 UTC). Zaber's PS14S-48V37 page (02:16 UTC).
- `control/power-budget.csv`, `cad/out/electrical.md` and `cad/ft_electrical.py` at `0605bf17`. PR 506's wire list
  and `wiring/README.md` (`2837a3a2`), PR 500's `install/power.md` and `install/bom-rows.csv` (`7fdcf988`), PR 528's
  circuits (`596219b7`), `day0/cb154-facility.md`, `control/scan-controller/design/spec.md` and its KiCad BOM,
  `control/custom-pcbs/README.md`, and `bom-full/order-rows.csv` rows L6, L7, C5 and C6.
- Stock pages: Master Electronics for the HDR-150-15 (02:22 UTC) and L-com for a C13 cord (02:24 UTC). Digi-Key,
  Mouser, Octopart and TrustedParts refused the runner.

Findings:

- **Every supply covers its loads.** Ratings are vendor figures; loads are the repo's model unless marked.

  | supply | rating at 115 VAC | load | use | where | mains feed | status |
  |---|---|---|---|---|---|---|
  | **HRP-600-24** (H2b) | 24 V 27 A, 648 W; PF over 0.99; 7.6 A in at full load; 35 A cold-start inrush; fan; 218 × 105 × 63.5 mm, not DIN | T3 bed 8 × 50 W = 16.7 A; Ø40 bed 6 × 50 W = 12.5 A | 62 % / 46 % | side-mounted on the back panel under rail C, by its M4 side holes | Q4 FAZ-C10. 35 A is 3.5 times 10 A, under a C curve's 5 times | bought |
  | **2 × HDR-150-15** in series (L6) | 15 V, **8.55 A (128.3 W) at 115 VAC**; 9.5 A is the 230 VAC figure. Adjusts 13.5-18 V; limits current at 105-135 %, hiccups below half voltage; Class II; 35 A cold-start inrush each; 105 mm wide each | the head: "±(15 +1.5) V DC, max. 3 A (max. 6 A for hurrySCAN 20-30)" (SCANLAB); no typical current published | 6 A of 8.4 A at the 15.3 V set point (0.31 V for the cable, `electrical.md`): **72 %, 1.4 times** | rail A, 210 mm | Q2 FAZ-C6. Two cold starts are 70 A, above a C6's 30-60 A magnetic band | pending |
  | **PS14S-48V37** (C5) | 48 V 3.75 A; 2-pin 5 mm terminal plug | X-LSM150A 0.35 A at most (Zaber); the BYU piston's CL42T if it shares (1-2 A, estimate) | 9 % alone, 36-63 % shared | a brick by the bench | its own cord to a receptacle on circuit B, not through the cabinet | bought |
  | **SDR-240-24** (C5) | 24 V 10 A, 240 W; PF 0.99; 2.6 A in; 33 A inrush; 150 % (15 A, 360 W) for 3 s; DC-OK contact; 63 mm wide | 24 V control: 70 W typical, 140 W max (`power-budget.csv`); 3.3 A in FT-1 (`electrical.md`); plus the scan board's 0.1-0.15 A (estimate) | 33 % (60 % at max) | rail A, on the deep TS35 × 15 | Q3 FAZ-C6, shared with the Pi's HDR-60-5 | deferred: Jan 4 |
  | **DDR-30G-12** (C5) | 9-36 VDC in, 12 V 2.5 A, 30 W; 35 mm wide | the hopper's vibration motor, about 0.45 A (`custom-pcbs/README.md`, estimate); 1.0 A in `electrical.md` | 18-40 % | rail D (full, PR 506) | from the 24 V bus (X2) | deferred: Jan 4 |

- **The ±15 V pair has less margin than the repo says, and still enough.** `parts.csv` L6 and `electrical.md` use
  9.5 A ("63 %"), which is the 230 VAC rating. At 115 VAC Mean Well's table gives 8.55 A (128.3 W). At the 15.3 V
  set point that is 8.4 A, 1.4 times the head's 6 A peak (model); at 16.5 V it is 7.8 A, 1.3 times. Over its limit,
  the supply holds the current rather than hiccuping until the output falls below half. A galvo peak lasts
  milliseconds, so this is enough. No change.
- **Two things the series pair needs that no list has:**
  - **A reverse diode across each output** (2 × 15 A Schottky, about $2). A Mean Well distributor's note on series
    connection: "In general practice it is recommended that you put a diode across the output of each power supply.
    This is to prevent reverse voltage across the power supplies, should one start before the other." It adds that
    only "a few MEAN WELL power supplies" have them inside, and "with most models diodes are definitely needed across
    the output"
    ([Power Supplies Australia](https://www.power-supplies-australia.com.au/blog/connecting-mean-well-power-supplies-series),
    vendor's distributor, read 03:1x UTC). The HDR-150's sheet doesn't say either way, so fit the $2 diodes.
  - **Both from one switch.** Both rails should come up together, and PR 506 already feeds both from Q2 and X1:4/5.
    Keep it that way: never one breaker or one DC switch per rail.
  - PR 506 makes the midpoint, X2:11 (G2 −V and G3 +V), the head's 0 V. The 24 V 0 V is bonded to PE at X2:8. The
    ±15 V midpoint's earth bond isn't stated: decide it in PR 506 before the head's cable is made.
- **Inrush on the two C6 breakers is the one known risk, and PR 500 already handles it.** Q2 sees about 70 A
  (two HDR-150-15) and Q3 about 33 A plus the HDR-60-5's, against a C6's 30-60 A. PR 500 (`install/power.md`):
  "Every cabinet breaker's instantaneous release needs 3–34 times more I²t than the supplies' inrush delivers
  (estimate)", so power up in steps with a peak-hold clamp, and if a C6 trips, fit the D-curve FAZ-D6-1-NA-L-SP. Keep
  that plan.
- **The cabinet's layout holds them** (model, `cad/out/electrical.md`): every plug has 30 mm free to pull it (10 of
  10), and no rail is reported full except D.
  - The cabinet is C6: a 24 × 24 × 8 in. steel wall-mount enclosure with a back panel, on its own T-slot stand at the
    bench's right end (`ft_electrical.py`).
  - Rail A, cut to 480 mm (`order-rows.csv` B0371), carries Q1 (2-pole), Q2-Q4, the SDR-240-24, both HDR-150-15 and
    the HDR-60-5. That is 35 + 3 × 17.5 + 63 + 2 × 105 + 52.5, about 413 mm, plus end clamps: about 430 mm of 480
    (model, from the makers' widths). There is no room on it for anything more.
  - The HRP-600-24 is side-mounted on the back panel, not on a rail. The PS14S sits outside the cabinet.
  - Heat: 139 W inside in FT-1's warm-up, 20.4 K over the room; 79 W, 11.6 K, with the heaters held.
  - About 45 °C inside in a 25 °C room at warm-up (model). Check that against each supply's derating chart when it
    lands (the curves weren't read here).
- **Mains feeds** (PR 506 wire list, PR 500):
  - The cabinet: one cord (12/3 SJOOW with a 5-15P, PR 500) into Q1. PR 500 changes Q1 to FAZ-C15-2-NA-L. Q1 feeds
    Q2 (G2 and G3: Class II, no PE), Q3 (G1 SDR-240-24 and G4 HDR-60-5) and Q4 (G5 HRP-600-24, with PE). The
    machine's peak is 14.0 A on a 15 A branch with the PC and the Zaber supply on a second receptacle (PR 500).
  - The PS14S has its own cord ("IEC C13 to NEMA 5-15P, 18 AWG, supplied", `ft_electrical.py`'s cable table;
    Zaber's page doesn't say).
  - The laser is on circuit A, 208 V on a 20 A two-pole breaker (Facilities, requested Dec 17-18, no date). PR 528
    records Facilities' first figure as "about 30 A". That would take an L6-30R, which IPG's 20 A limit rules out and
    an L6-20P cord won't fit, so buy the cord only once the receptacle is confirmed.
  - **The cord this review first picked doesn't suit a 20 A breaker either.** A C13 cord is rated 15 A at most (L-com's
    PPA00017-6FT: 15 A, 14 AWG). PR 500 books 12/3 SJOOW with an L6-20P "so the 20 A breaker protects it (14/3 would
    not be)". So ask Facilities (Dec 21, with the date question) for a **15 A two-pole breaker and an L6-15R**: the
    laser's label reads 10 A, and IPG allows a breaker up to 20 A. Then buy an L6-15P to C13 cord of the same class (no part named yet: a
    Dec 19 web search found only L6-20P and 5-15P versions at L-com; name one the day Facilities answers).
    If the circuit stays 20 A, buy PPA00017-6FT only once the electrician accepts a listed cord set on it in writing.
  - PR 528 also notes that the label reads 1/N/PE. On 208 V two-pole, the "N" terminal sits 120 V from ground, which
    is safe only if the laser fuses and switches both lines: read IPG's manual before first power.
- **S1's head test is missing parts, and the head's return window may close before it is ever driven.** S1 is the
  laser, the head and the lens on the frame, guide beam only, with the scan board A30 driving the head over XY2-100.

  | needed | part, connector | status |
  |---|---|---|
  | the laser's circuit | 208 V 1-phase, two-pole, lockable disconnect: ask for 15 A with an L6-15R (below); PR 528 and PR 500 suggested 20 A with an L6-20R | **requested, no date** ("feasible before the end of the year", Facilities, PR 528) |
  | the laser's cord | the laser has an **IEC C14 inlet** (`parts.csv` L1, listing photos), so the cord needs a C13: L-com PPA00017-6FT, L6-20P to C13, 15 A 250 V, 14 AWG, $31.79, 71 available (vendor, 02:24 UTC) | **missing.** PR 500 books 12/3 SJOOW and a loose L6-20P (A494-7, -8); a C13 doesn't take 12 AWG |
  | the guide-beam command | RS-232 on the laser's DE-9: `ABN`, aiming beam on (IPG's YLR command set in `ftctl/hw/ipg.py`); this EOS unit's port and command set aren't confirmed | protocol known; unit unconfirmed |
  | USB to RS-232 | any FTDI-chip adapter to a DE-9 male, a straight extension and a null-modem adapter (gender unknown), about $30-45 (estimate) | **missing** on the base list (PR 506's US232R-10 showed 0 in stock, 34 weeks, in a Digi-Key snippet) |
  | the laser's INTERLOCK and RESET plugs | two M12-type receptacles (photos); coding and pin count unknown | **missing**; S2, or S1 if the guide beam needs the loop closed (unknown) |
  | XY2-100 cable, A30 to the head | **DB-25 male to male**: A30's J2 and the head's DIGITAL IN are both female (spec.md §5, SCANLAB sheet). Pairs 1/14, 2/15, 3/16, 4/17 and 6/19, no ground pin, foil and braid, metal hoods | **Jan 4** (L7), but L7's cable (B0043) and DB-25 cups (B0048) have **no vendor or part number** |
  | head power | ±15 V from the HDR pair; POWER IN is a DE-9 **male**: −15 V on 1, 2, 6; GND on 3, 7, 8; +15 V on 4, 5, 9 (SCANLAB's current sheet; the head was built in 2003) | supplies **pending** |
  | head power cable | DE-9 female and hood (L7) on L6's 3 × 16 AWG cable. A 16 AWG core won't go into a D-sub cup (about 20 AWG at most, estimate). Use a 9- or 12-core 20 AWG shielded cable, three cores a rail: 0.3 V drop at 6 A on a 2.4 m cable, counting the return (model) | **Jan 4**, needs the cable changed |
  | the supplies' rail, Q2, terminals and cord | all in C6, the cabinet ($2,351 row) | **Jan 4**; wired Jan 5-8 in the plan, Jan 15-19 in the Jan 4 driver's middle case |
  | A30's 24 V | J1, 2-pin 5.08 mm; about 0.1-0.15 A at 24 V (model, spec.md §1) | the SDR-240-24 is deferred; the bought HRP-600-24 or a lab supply stands in on the bench |
  | A30's mating plugs | J1 5.08 mm 2-pin, J3 3.81 mm 4-pin (laser gate and 0-10 V), J4 3.81 mm 5-pin (status): Phoenix MSTB 2,5/2-ST-5,08, MC 1,5/4-ST-3,81 and MC 1,5/5-ST-3,81 fit those pitches (estimate) | **missing** from every list |
  | the host | Pi 5 (C2, $192) or any lab laptop | Jan 4; a laptop will do |
  | first head power-up | a ±15 V bench supply limited to 0.5 A (`control/README.md` §5) | **not recorded** whether the lab has one |
  | cooling for a guide-beam check | SCANLAB makes air and water cooling optional only "for hurrySCAN III 10 and 14, hurrySCAN II 7-14 and hurrySCAN 10". For the 20-30 mm heads it lists 5 L/min of water and 20 L/min of clean air as typical (vendor, 12/2014 sheet, note 9). Minutes of mirror moves with no laser power should be fine dry while the head's temperature is watched (estimate). The laser's chassis is water-cooled with no fans, and whether it boots and stays fault-free dry is unknown | ask SCANLAB (question 2) and IPG (4) or OCO (3) (`out/questions-dec19.md`) |

- **The windows** (model, from `bought.csv` and the sellers' terms):
  - the head's eBay window closes **Jan 21-25** (in hand Dec 22-26);
  - the laser's OCO guarantee runs out **Jan 27-30**;
  - A30's bench gate is Jan 12.

  The Jan 4 driver's middle case ([`jan4_plan.py`](jan4_plan.py)) puts S1's checks on Thu Jan 21,
  at or past the head's window. Only A30 can drive the head: no RTC4 or PC was bought.
- **If the HDR-150-15 order didn't go through:** Master Electronics showed "IN STOCK: 165", "Can Ship immediately",
  $37.60 each (vendor, 02:22 UTC). Snippets, not opened: Onlinecomponents 14 at $36.50, TRC "In Stock: 2". The
  factory lead is 19 weeks, so take stock, not a backorder.
  - On the card by Dec 22: in hand about Dec 28-30. Through ME Orders on Jan 4: about Jan 7-8. Both estimates.
  - A lab dual bench supply (±15 V, 1 A or more a rail) can stand in for holding and slow scans, not the 6 A peaks.

**Cost of being wrong.**

- **The head is first driven after its window:** a faulty head is about $1,500 with no return. A used hurrySCAN 25 found
  again takes weeks (estimate), and S1 slips with it.
- **The laser can't boot before Jan 27-30:** a fault found later leaves a laser of about $2,000 with no return, and S1 and S2 slip
  day for day.
- **The cord:** $32 and 2-5 days if the C13 is found missing on the day. PR 500's $24 L6-20P may go unused. A 15 A
  cord on a 20 A breaker that the electrician won't accept is the same $32 again, plus 2-5 days.
- **XY2-100 cable or A30's plugs ordered without part numbers on Jan 4:** ME Orders sends it back for details, which
  costs 1-3 days on S1 (estimate). The parts are $5-15 for the plugs and about $150 for L7.
- **The HDR-150-15s on a 19-week backorder:** S1 and everything after it waits. From stock: about $80-90 with
  shipping (estimate) and 3-8 days.
- **No reverse diodes:** a supply driven backward at power-up can fail. That is $40-55 and 3-8 days for a
  replacement, and the head's servos see one rail without the other. The diodes cost $2.
- **A C6 that trips at switch-on:** minutes, and $20-30 for a D6 (PR 500).

**What to do.**

1. **Mon Dec 21 (Sterling):**
   - Check the Mouser confirmation for the two HDR-150-15. If it didn't go through, order two from Master Electronics'
     stock on the card that day, or put them first on the Jan 4 list. Never on backorder.
   - Ask Facilities for the 208 V circuit's install date and its receptacle ([questions](out/questions-dec19.md)). If it is after Fri Jan 15,
     find another 208/240 V receptacle on campus for a one-hour boot test, so the laser is checked inside OCO's
     window.
2. **The working day after the laser lands, Dec 29 to Jan 5, once it has warmed up overnight (Audrey or Josh):**
   photograph its rear panel. Confirm the C14 inlet, the
   RS-232 connector's gender, the DA-15, and the M12 receptacles' coding and pin count. These set three lines of the
   second request (the USB-RS232 set, the M12 mates and A30's laser lead), and confirm the C13 cord's inlet end.
3. **By Wed Dec 23, before the approval (a run on PR 506, or Sterling):** fill L7's blanks. A 5-pair 24 AWG foil-and-braid cable (Belden
   8105 class) about 3 m long, two DB-25 male solder cups with the two HARTING hoods already listed, and a 9- or
   12-core 20 AWG shielded cable for the head's power (AutomationDirect A3092012-1 is already in PR 506's rows). Drop
   L7's RTC4-era laser lines: the laser has a DA-15 and a BNC, not a DB-25.
4. **The Jan 4 list** ([`out/jan4.csv`](out/jan4.csv)):
   - in the Dec 23 approval: A30's mating plugs, two of each (six); two Schottky diodes for the ±15 V pair; the
     SDR-240-24 and DDR-30G-12 (on the card instead, with rows C2-C6, if the limit is raised by Dec 23 for the S1
     wall, not the small raise: section 1, What to do 3);
   - in the second request (What to do 2): a USB-RS232 adapter with a straight extension and a null-modem adapter,
     the M12 mates once their coding is read, and the DA-15 and BNC lead;
   - the laser's C13 cord on the card, or in the second request if Facilities answers late (L6-15P or L6-20P, above).
5. **Test the head in two steps, both inside its window (the controls lead):**
   - **(a) The day it lands, Dec 22-26:** continuity-check POWER IN against SCANLAB's sheet. If the lab has a dual
     bench supply, power the head at ±15 V with a 0.5 A limit and check that the servos hold.
   - **(b) The day A30 passes its bench gate (about Jan 12):** drive the head from A30 on a bench lash-up of C6's
     parts as they land: 300 mm of DIN rail on a board, the two HDR-150-15 with their diodes, Q2, a 14/3 cord with a
     5-15P, and a cover over the AC terminals. Finish by Fri Jan 15.
6. **The guide beam (Sterling):** ask OCO now, and IPG with the serial number the working day after the laser lands
   (Dec 29 to Jan 5), whether the aiming beam comes on over
   RS-232 with the interlock loop open and no cooling water ([questions](out/questions-dec19.md)). Until they answer, plan S1's guide-beam
   check with the interlock wired through the safety chain, never jumpered.
7. **On the first power-up of the cabinet:** close Q1, then Q4, Q3 and Q2 one at a time with a peak-hold clamp
   (PR 500). Set each HDR-150-15 to about 15.3 V at its terminals, so the head still sees 15 V at its 6 A peaks
   (`electrical.md`'s 0.31 V cable drop).

**Verdict: keep** all five supplies: each covers its load at 115 VAC (HRP-600-24 62 %, the HDR-150-15 pair 72 % at the
head's peak, PS14S 9 % alone and up to 63 % if the piston shares it, SDR-240-24 33 %, DDR-30G-12 up to 40 %).
**Change:** S1's head test is missing the laser's C13 cord, the XY2-100 cable's part numbers, A30's plugs, a USB-RS232
adapter and the right head power cable. The cord's rating has to match the breaker: ask Facilities for 15 A and an
L6-15R, or the electrician's OK for a 15 A cord on 20 A. It also needs a bench lash-up so the head is driven by Jan 15, before its
window closes on Jan 21-25. **Watch:** the HDR-150-15 order and Facilities' date for the 208 V circuit (both Dec 21).

## 9. Receiving over the break

**The question.** Sixteen orders (twelve bought, four pending) land from about Tue Dec 22 to Fri Jan 8, while BYU is on
break. What arrives when? What happens to a package nobody signs for? Which are fragile or heavy, and which need the
ELLB dock?

**What was checked.**

- [`../budget-35k/bought.csv`](../budget-35k/bought.csv) (each vendor's date) and [`break-plan.md`](break-plan.md)
  (receiving: Audrey on Dec 21-23, Dec 28-30 and Jan 4, Josh on Jan 5; whether the ME office takes in parcels at
  350 EB over the break has been an open question since Dec 16).
- BYU's own pages, read through the lab Pi's browser on Dec 19 at 02:28 UTC (vendor):
  - [HR's holiday schedule](https://hrs.byu.edu/holiday-schedule): Christmas Dec 24-25, New Year's Dec 31 - Jan 1,
    and Martin Luther King Jr. Day on Mon Jan 18, 2027.
  - [BYU Mail Services](https://print-mail.byu.edu/mail): Mon-Fri 8:15-5:15, closed Dec 24-25 and Dec 31-Jan 1 (MLK
    Day isn't listed), and Tuesdays 10:45-12:00 for devotionals.
  - [The College of Engineering's Capstone shipping page](https://capstone.byu.edu/shipping-and-receiving). It says
    "All packages sent to BYU must be addressed to a full-time BYU employee". Items "more than 70 pounds need to be
    shipped by freight rather than by parcel services". Freight goes to 2350 N Freedom Blvd, and "Regular packages
    must NOT be sent to the freight address."
- The carriers' rules (vendor; read from search results, Dec 19):
  - **UPS** "may make up to three delivery attempts", and an undeliverable package goes back to the sender after the
    last one ([InfoNotice](https://www.ups.com/us/en/support/tracking-support/where-is-my-package/how-to-use-infonotice)).
    A UPS Access Point holds a package for 7 calendar days.
  - **FedEx** reattempts "up to three times", then returns the package to the shipper
    ([delivery options](https://www.fedex.com/en-us/delivery-options.html)). FedEx's pages give 5, 7 or 10 days for
    a hold at one of its locations.
  - **eBay** sellers need signature confirmation on orders of $750 or more, shipping and tax included, to be protected
    against an item-not-received claim
    ([policy](https://www.ebay.com/help/policies/member-behavior-policies/signature-confirmation-policy?id=5154)).
  - **UPS's year-end schedule** ([`order-now.md` §8](order-now.md#8-holiday-closures-and-shipping-cut-offs)): no
    delivery on Dec 25 or Jan 1, and Air only on Dec 31.
- [Zaber's U.S. tariff FAQ](https://www.zaber.com/tariff-faqs) (vendor, read 02:31 UTC):
  - Import costs "are not included in Zaber's prices or shipping fees".
  - The carrier or broker bills them "prior to delivery, as a separate invoice after delivery, or charged directly
    to the recipient's shipping account".
  - "Grippers, cables, power supplies, parts, and accessories of Chinese-origin" carry Section 301 at 25 %.
  - "Motorized positioners with or without controllers" carry Section 232 at 15 %, and "Section 232 and 338 tariffs
    still apply to Canadian-origin goods".
  - Tariffs aren't refunded on a 30-day return.
- Vendor banners (read 02:20 UTC):
  - Zaber: "closed Dec 25, Dec 28, and Jan 1", with "limited service from Dec 24 — Jan 1".
  - AutomationDirect: closed Dec 24-25, with no UPS shipping on Wed Dec 23.

**Every arrival, in date order.** Dates are the vendors' estimates from `bought.csv`. Signature and fee are estimates
from the rules above unless the order said so.

| Lands | Row | What | From; carrier | Signature or fee | Handling | Return window closes | Check on the day it lands |
|---|---|---|---|---|---|---|---|
| Dec 22-26 | L3 | hurrySCAN 25 head, used | eBay (CDN Systems); carrier not stated | likely a signature (over $750) | **fragile:** galvo mirrors; keep it upright and the apertures capped | Jan 21-25 (30 days) | photos, the label, mirrors and windows by flashlight, the connector pins |
| Dec 22-28 | L4 | LINOS f-theta lens, used | eBay (Maverick Industrial Sales) | under $750, may be left without one | **fragile:** glass; let it warm up before opening | Jan 21-27 | both faces, the M85 × 1 thread, the label (4401-288-000-20) |
| Dec 22-28 | H2b + M1e | Omega CN708 and the M8 plug | Digi-Key, from Minnesota | none expected | - | Digi-Key's terms | count against the order |
| Dec 22-28 | H2b | Mean Well HRP-600-24 | Mouser, from Texas | none expected | - | Mouser's terms | the label |
| Dec 23-30 | G5 | Alpha Omega Series 3000 O₂ analyzer, used | eBay (Surplus Asset Holdings) | under $750 | **fragile:** its sensor; keep it upright and above freezing (estimate) | Jan 22-29 | power it and read room air (20.9 %); the sensor's date |
| Dec 28-30, or Mon Jan 4 (UPS delivers Air only on Dec 31, and BYU is closed) | L1 | IPG YLR-400-SM-EOS laser, used, about **100 lb** | OCO Industrial, El Paso; **UPS parcel**, not freight | likely a signature | **heavy:** two people and a hand truck. **Fragile:** the fiber and its collimator. Water may be left in its circuit | Jan 27-30 (OCO's 30 days, with an RMA) | outside only: the label, the fiber jacket, the QBH cap, water at the ports. No water, no power |
| Dec 28-30, or Mon Jan 4 | L9 | Kentek ABD-2CNP dump | Kentek, from New Hampshire, by ground | - | - | Kentek's terms (not read) | the target face; the 10 mm tubes |
| Dec 29-30 | M1d | Zaber X-LSM150A, used | eBay, from Israel; carrier not stated | likely a signature (over $750) and **an import fee before or at delivery: $120 counted, about $150 at Zaber's 15 % (section 7)** | keep it flat | about Jan 28-29; buyer pays return shipping; the fee isn't refunded | the bench test (section 7) |
| Dec 28 - Jan 6 | C5 | Zaber PS14S-48V37 supply | Zaber, from Vancouver; carrier not stated | **tariffs not in the price; may be billed before delivery** | - | Zaber's 30 days; tariffs not refunded | the label |
| Jan 4-7 | A30 | 5 scan controller boards | JLCPCB; UPS, duties prepaid | none (prepaid) | keep in their antistatic bags | none (custom) | count; look for lifted parts |
| Jan 5-8 | F1e | MK-24-S | Xometry, economy | none expected | - | remade if out of tolerance | measure against its drawing |
| about Jan 6 | L8 + bed | MK-02a, MK-02b, MK-03, MK-04, MK-05 × 10 | Xometry, economy (made outside the US) | none expected | - | remade if out of tolerance | measure (section 3: MK-05's diameter and countersinks) |
| if confirmed | E1 | Saginaw 16 × 12 × 8 in. stainless box | Solutions Direct (no ship date shown) | - | about 20-25 lb (estimate) | the seller's terms | the door gasket and latches |
| if confirmed | L6 | 2 × Mean Well HDR-150-15 | Mouser | none expected | - | Mouser's terms | the labels |
| if confirmed | A70 | Zaber X-USBDC cable | Zaber, from Vancouver | Section 301 at 25 % if Chinese origin | - | Zaber's 30 days | - |
| if confirmed | C3 | eletechsup 24DIA16 and a USB to RS485 adapter | China | duty may be due on delivery | - | - | - |

**What I found.**

1. **No Dec 18 order needs the ELLB dock now. The laser comes to the parcel address as a 100 lb parcel.**
   - The break plan sends the laser "through the ELLB freight dock". It now ships by UPS, and BYU's rule is that
     regular packages must not go to the freight address (the College of Engineering Capstone page's rule, taken as
     BYU's; confirm with the ME office on Dec 21). So it comes wherever the order sends parcels, presumably
     350 EB.
   - It is over BYU's 70 lb line between parcel and freight. Whoever receives it needs a second person, a hand truck
     and a place to keep it closed until the check-in.
   - The dock is for the Jan 4 list's freight: the bench (B1), and the chiller if it ships LTL. Give those orders the
     freight address and every other order the parcel address.
2. **A missed delivery doesn't wait for Jan 4. After three attempts it goes back to the seller.**
   - The break plan's fallback (its line 529) reads "C, if 350 EB takes in no packages Dec 19 - Jan 3: everything due
     in that window is in on Mon Jan 4." That assumes the carriers hold parcels for two weeks.
   - They don't. UPS and FedEx try up to three times, then return the package. A held package waits 5 to 10 days at
     most.
   - Dec 24 is a carrier delivery day but a BYU holiday, so it can use up an attempt. A UPS package first missed on
     Wed Dec 23 can be tried Dec 23, Dec 24 and Mon Dec 28 (model). It is safe only if someone takes it on Dec 28.
   - The used one-offs (head, lens, analyzer, laser, stage) may not be listed again, and the card can't pay for a
     replacement before Jan 4.
3. **Someone has to take each parcel on the day it comes, or redirect each missed one that day.** It costs nothing,
   and it has to be set up by Mon Dec 21:
   - **Sterling:** list each order's carrier and tracking number privately (not in this repo). Turn on the carriers'
     free delivery alerts (UPS My Choice, FedEx Delivery Manager) for every one.
   - **Audrey, Mon Dec 21 at 8:15:** ask the ME office whether 350 EB takes in parcels on Dec 21-23 and Dec 28-30. If
     it doesn't, ask BYU Mail Services where UPS and FedEx leave 350 EB's parcels over the break.
   - **On a missed attempt:** redirect the package that day to a hold at a UPS Access Point or customer center, or a
     FedEx location, and collect it within the hold.
   - **Check the ship-to name on every order.** The Capstone page's rule (taken as BYU's) is "addressed to a full-time
     BYU employee": Sterling, not a student. eBay sellers who haven't shipped can still change it.
4. **Three or four parcels may be held until a duty is paid.** These are the used Zaber (A19 counts $120; Zaber's
   own FAQ puts motorized positioners under Section 232 at 15 %, which is about $150 plus the carrier's brokerage,
   estimate, section 7), Zaber's 48 V supply and its X-USBDC cable (Section 301 at 25 % if Chinese origin), and the
   eletechsup board from China.
   - The importer is the consignee, BYU, through Sterling. The carrier's notice goes to the buyer's e-mail or phone.
   - **Pay each one the day it comes.** An unpaid import is held, then sent back. On a returned stage the import fee
     and the return shipping are both lost.
   - **The 48 V supply's tariff isn't in `bought.csv`:** about $28 (model: 25 % of the $112 plan price) plus the
     carrier's brokerage fee (not stated), and about $12 on the X-USBDC. They and the stage's fee above $120 come out
     of the cap's headroom (section 10).
5. **The cold:**
   - **Let each optic warm up before it is opened.** Provo's late-December nights are below freezing (estimate), and
     parcels sit overnight in trucks and on docks. Leave the head and the lens closed for a few hours and the laser
     overnight, so water doesn't condense on the mirrors, the lens or the fiber's end.
   - **Ask OCO whether the laser's water circuit was drained and blown dry before it shipped.** Water left in a
     cold-plate can freeze in transit (estimate). Look for water at its ports when it is unboxed.
6. **The return windows close soon after the first powered tests.**
   - **The hurrySCAN 25:** its eBay window closes Jan 21-25. It first moves at S1's checks, Thu Jan 21 in the middle
     case (section 1). That leaves 0-4 days to find a fault and open a return, unless section 8's bench lash-up drives
     it from A30 by Fri Jan 15 (section 8, What to do 5). Either way it needs the ±15 V supplies (L6, pending) and A30
     (Jan 4-7).
   - **The laser:** OCO's 30 days close Jan 27-30, or about Feb 3 if it lands Mon Jan 4. It can't lase before the
     chiller (A06, not bought; on the card by Mon Dec 28 if the limit is raised for the S1 wall, else placed Jan 4-6) and S2's box and interlocks. S2's full power is about Mon Jan
     25 in the middle case (Tue Jan 19 at best, Wed Jan 27 in the high case; section 1). That leaves 2-5 days in the
     middle case and 0-3 in the high case.
   - **The used Zaber:** its window closes about Jan 28-29: accept it by Fri Jan 8 (Wed Jan 13 at the latest) and
     open any return by Fri Jan 22 (section 7).
   - **What to do:**
     - Do every check that needs no power on the day each part lands: photos, the label, the optics by eye. PR 505's
       draft receiving procedure (`procedures/01-receiving.md`, not merged) lists the checks for each box. It still
       sends the laser's crate to the ELLB dock (its §3 step 5 and §5.1, from the break plan): take the laser at the
       parcel address, as a 100 lb parcel, instead (item 1 above).
     - Read the O₂ analyzer on room air the day it lands.
     - Ask OCO now whether its 30 days can run from first power, or be extended to mid-February because of the
       break.

**Cost of being wrong.** Suppose no one takes in parcels on Dec 21-30 and the missed ones aren't redirected. Then
about $7,000 of the Dec 18 orders (everything due before Dec 31) could be on their way back to the sellers by about
Jan 5 (model). The one-offs can't be bought again before ME Orders on Jan 4, and S1 would wait for replacements:
1-3 weeks (estimate).

**Verdict: change** the receiving plan: carrier alerts on every order, a BYU employee's name on every label, a
same-day redirect for each missed delivery, and the laser treated as a 100 lb parcel, not freight. **Watch** the duty
notices and the return windows: the head Jan 21-25, the laser Jan 27-30 (about Feb 3 if it lands Jan 4), the stage
Jan 28-29.

## 10. The budget

**The question.** Re-run `bom-full/check.py --cap` with round 2 in. Did skipping MK-07 or MK-24-S's new price change
the cap result?

`python3 bom-full/check.py --cap`, Dec 19 (model, from `bought.csv` and the order rows):

| | before round 2 | with round 2 | if the four pending orders went through as recorded |
|---|---:|---:|---:|
| now total, with tax and known shipping | $34,361 | **$34,213** | $34,219 |
| headroom under $35,000 | $639 | **$787** | $781 |
| left to buy now | $27,131 | $25,273 | $24,404 |
| result | PASS | **PASS** | PASS |

- **Round 2 came in $148 under the plan:**
  - Xometry's five pieces were about $820 against $1,131 planned ($311 less; the holiday discount was about $400);
  - the HRP-600-24 was $47 more (Mouser with shipping and tax, against TRC's $153);
  - MK-24-S was $33 more ($271 plus tax against $256.99);
  - the CN708 with the M8 plug was $26 more, and Zaber's 48 V supply $8 more;
  - the X-USBDC adds $49: `parts.csv` listed it under M1e, but the order rows had no line for it (new line A70).
- **Skipping MK-07 changed nothing.** Its $203.46 row is still in the plan, because the gland (or port plate S,
  section 4) still has to be bought or made.
- **MK-24-S at $271 did not change the result.** It took $33 of headroom.
- **The pending four move the total $6:** if they go through as recorded ($875 against $873.02 of plan rows), the
  total rises from $34,213 to $34,219 (the model's tax on the rows makes up the rest).
- **What the $787 has to cover that isn't in the plan yet:** the items this review adds. The Jan 4 list below
  totals them (model, from list prices, before shipping and duties):
  - the chiller: $798 more with the CW-6000 and its freight, or nothing more with the CW-5200 (section 5);
  - everything else, net of what it replaces: about $390. That is loop R's parts and the dump's flow switch,
    power's cord, cables, plugs and diodes, and optics' burn paper and angle gauge, less the dropped end taps;
  - so about $1,190 with the CW-6000, which puts the plan about $400 over the cap, or about $390 with the
    CW-5200, which leaves about $400.
  - Not counted:
    - duties on Zaber's two Dec 18 parts (25 % on Chinese-origin supplies and cables, section 9): about $28 on
      the PS14S and $12 on the X-USBDC (estimate);
    - any import fee on the used stage beyond the $120 already counted. Zaber's tariff page puts motorized
      positioners at 15 %, which is about $150 plus the carrier's brokerage (estimate, section 7);
    - $429 of conditional tools and extras, bought only if needed;
    - a second box (E1 alt, about $700) if Saginaw ships late (section 1, What to do 5);
    - a blast cabinet ($150-300) if none can be borrowed (section 3);
    - about $80 to remake MK-02d and MK-02e with the head tilt if they are bought as drawn (section 2).

**Verdict: keep** round 2: the cap passed with $787 of headroom. **Watch:** this review's changes use most of
it, and the CW-6000 fits only if Sterling accepts about $400 over the cap (section 5).

## The Jan 4 ME Orders list

`shop/jan4_list.py` builds the list from the $35k cap plan's unbought lines and merges the optics, power and cooling reviewers' changes (`shop/jan4-changes/`). It has 414 lines: about $25,500 unconditional, plus $848 of conditional reorders and $429 of conditional extras, at list prices before tax and shipping (vendor reads, repo reads and estimates, labeled per line).

- **Approve the list in ME Orders by Wed Dec 23**, so the office places it Mon Jan 4 (ask the ME Orders office whether an approval through Jan 3 still makes Jan 4, and whether a line can be taken off an approved request: question 5 under Questions to send, question 3 in `out/questions-dec19.md`). That is 1 working day sooner on every state than Tue Jan 5 (model, section 1). **Leave out these rows, which wait on the laser's unboxing** (read the working day after it lands, Dec 29 to Jan 5): L1/C2 (new) USB-RS232 set; L1 (new) M12 mates (vendor to choose; not L-com's PPA00017-6FT cord); L7 (new) DA-15 and BNC lead (vendor to choose; not L-com's CSMN25MM-10); A35 (or A35 alt) lens, which goes in the second request only if S2 uses the parked beam (section 6); A41b, the laser's BSPP water adapters; and B0302 (L10w), the inhibitor, only if the laser's manual asks for it. **Leave out A06, A06 alt and A21 too if Boss hasn't answered by Dec 23.** Send those as one second request the day the laser's rear panel and labels are read, Tue Jan 5 at the latest, so the office places it by Wed Jan 6. Place the orders in the order of the table below. No vendor's order passes $3,500 (the largest is AutomationDirect, about $3,000), so each is one card purchase by the office; don't split one further. **Leave out of the request whatever will go on the card**: the cord; the X-USBDC (with its two PTB2) and the two HDR-150-15 if they are reordered on the card (sections 7 and 8); and, with a raised limit, the S1 wall's rows, A36-A39 and perhaps the chiller (only 80/20's order if the raise is small; section 1, What to do 3). A vendor with lines in both then gets one card order and one office order (question 2 under Questions to send). Nothing is then bought twice.
- **80/20 cut only.** The two end-tap lines are dropped (D): tap the 15 center bores in 117 EB (about 1 h, estimate). With the taps, 80/20 ships on its 7-10 day machining schedule and every state slips 5 working days (model).
- **Conditional lines (C) aren't in the total.** The pending four ($848) are reorders only if a Dec 18 order didn't go through: check Mon Dec 21, and reorder the X-USBDC on the card before Dec 24. The tools are bought only if none can be borrowed, and the inhibitor goes in the second request only if the laser's manual asks. The alternatives (A06's CW-5200, A35's Ø9 lens, L8b's #29-605 and #17-561 windows) replace their line only if its condition holds. E1 alt is bought only if Saginaw's ship date is after about Jan 15 (section 1, What to do 5): it then replaces E1's reorder if the Dec 18 order didn't go through, or is a second box (about $700) if it did, unless that order can be canceled.
- **Addresses.** Address every package to a full-time BYU employee. The bench (B1, Global Industrial) and the chiller (A06, if it ships LTL) go to the freight address (ELLB dock, 2350 N Freedom Blvd). Everything else goes to the parcel address.
- **Before approving:** name a vendor for the 36 lines marked 'vendor to choose' that go in the Dec 23 approval (the other 4, A41b (new) BSPP adapters, L1/C2 (new) USB-RS232 set, L1 (new) M12 mates, L7 (new) DA-15 and BNC lead, are named with the second request; about $1,000 for all 40, mostly estimates; 41 with E1 alt, whose vendor is picked only if it is needed). Decide A06 if Boss Laser has answered by Dec 23: the CW-6000 only with Boss's word that SKU 400019 ships as a 110 V DH or DI **and** Sterling's OK to go about $400 over the cap; otherwise the CW-5200 (A06 alt, whose freight on A21 is about $100 rather than $250, estimate; section 5). If Boss hasn't answered, leave A06, A06 alt and A21 out. With the limit raised for the S1 wall, buy the chiller on the card by Mon Dec 28 if Boss answers and the cap is settled by then (if it is in the Dec 23 approval, only once ME Orders confirms it has taken it off); if the card hasn't bought it and it isn't in the Dec 23 approval, put it in the Dec 30 request (section 1, What to do 3; section 5). Without that raise, a chiller left out of the Dec 23 approval goes in the second request. Either way, the CW-5200 if Boss is still silent the day it goes in. Settle MK-02d and MK-02e's DXFs: redrawn for the head tilt by Dec 23, or bought as drawn (section 2). One line needs to be in hand before Jan 4 (Power cord to IEC C13, L-com, $32): buy it on the card the day Facilities names the laser's receptacle and breaker (through Wed Dec 30), and leave it out of the Dec 23 approval. If Facilities answers later, put it in the second request, or in a request of its own if that has gone (sections 1 and 8).
- **Late in both cases at list leads** (priority 1 and 2; working days against the line's need-by): A30 (new) Pluggable terminal plug, 2-pin 5.08 mm (-1/-2); L6 (new) Schottky diode 15 A 45 V, axial (-1/-2); L12 (B0076) PVC pipe, 12 in. Schedule 40 (OD 12.75 in.) (-2/-2). Buy these from local or distributor stock the week of Jan 4 (estimate), or check that their step can start without them.
- **Against the cap:** the merged lines cost about $1,190 more than the plan's lines ($798 of it the chiller change), against $787 of headroom, so the list goes over the $35k cap by about $400 before shipping and duties (estimate). With the CW-5200 and its $100 freight, about $400 of headroom is left. So the CW-6000 needs Sterling's OK to go over the cap, or that much cut elsewhere; without it, buy the CW-5200 (section 5). Conditional extras bought ($429), a second box (E1 alt, about $700) if Saginaw ships late, and a blast cabinet ($150-300, section 3) if none can be borrowed would come out of the headroom too.

**The vendor orders, in the order to place them** (highest priority, then first need-by; list prices):

| order # | vendor | lines | total | first need-by | highest priority | rows |
|---:|---|---:|---|---|---|---|
| 1 | L-com | 2 | $31.79 (vendor) + $30.79 if conditional | 2026-12-31 | 1 | L7 (new), L1 (new) |
| 2 | AutomationDirect | 46 | $2,919.60 (vendor, estimate) | 2027-01-08 | 1 | L6, C6, C2, new (cooling), E1, S1, A33, E8, G7, H3, H2b... |
| 3 | Speedy Metals | 26 | $705.35 (vendor, estimate) | 2027-01-13 | 1 | B4, B5, B7, F1, G10, F1t, G3b, A15 |
| 4 | Bolt Depot | 55 | $143.20 (vendor) | 2027-01-13 | 1 | F1, C6, B2, B3, B5, B7, C6b, L12, B4, S1, S5, S6, G10, H4... |
| 5 | Bambu Lab | 1 | $23.99 (vendor) | 2027-01-13 | 1 |  |
| 6 | SendCutSend | 23 | $970.68 (vendor) | 2027-01-14 | 1 | cnc-compare, outside pieces, L12, S1, S5, E7 |
| 7 | 80/20 Inc. | 15 | $1,549.80 (vendor) | 2027-01-19 | 1 | B10, B2, B9, C6, E4, L12 |
| 8 | Unistrut (Unistrut Ohio) | 2 | $94.00 (vendor) | 2027-01-19 | 1 | B5 |
| 9 | MSC Industrial Supply | 19 | $1,007.49 (vendor, estimate) | 2027-01-13 | 2 | F1, B5, C6, A34, L9, G4, H4, M3 |
| 10 | Thorlabs | 4 | $785.39 (vendor) | 2027-01-13 | 2 | F1, S2, S10 |
| 11 | Fastenal | 14 | $352.56 (vendor) | 2027-01-13 | 2 | F1, C6, E4, L12, G7, H3, B6, G9, F1t, M3 |
| 12 | Global Industrial | 3 | $1,144.02 (vendor) | 2027-01-19 | 2 | B1, S15, S17 |
| 13 | TRC Electronics | 2 | $62.14 (vendor) | 2027-01-19 | 2 | C5, C2 |
| 14 | McMaster-Carr | 19 | $847.32 (vendor, estimate) | 2027-01-13 | 3 | F1, H4, new (cooling), G10c, G3, G4, G7, G3b, F1t, M1d, M3 |
| 15 | OSH Cut | 11 | $673.79 (vendor) | 2027-01-14 | 3 | outside pieces |
| 16 | Boss Laser (S&A / TEYU dealer) | 3 | $1,645.00 (vendor, estimate) | 2027-01-19 | 3 | A06 alt, A06, A21 |
| 17 | Digi-Key | 13 | $1,388.80 (repo read, estimate) | 2027-01-19 | 3 | C3, C4, S1, S5, S6, H2b, A11, A16, E7 |
| 18 | Digilent | 2 | $352.00 (vendor) | 2027-01-19 | 3 | C3 |
| 19 | GovETS | 2 | $264.60 (vendor) | 2027-01-19 | 3 | A36, G3b |
| 20 | Electric Motor Warehouse | 1 | $214.95 (vendor) | 2027-01-19 | 3 | A37 |
| 21 | SIM Supply | 1 | $201.78 (vendor) | 2027-01-19 | 3 | A40 |
| 22 | CanaKit | 1 | $110.00 (vendor) | 2027-01-19 | 3 | C2 |
| 23 | Mouser | 1 | $94.20 (repo read) | 2027-01-19 | 3 | C5 |
| 24 | Woodcraft | 3 | $69.96 (vendor) | 2027-01-19 | 3 | B8, E6 |
| 25 | PiShop.us | 2 | $68.70 (vendor) | 2027-01-19 | 3 | C2, new (cooling) |
| 26 | Simpson Strong-Tie (distributor) | 1 | $65.00 (vendor) | 2027-01-19 | 3 | B5 |
| 27 | Jahnda | 1 | $48.97 (vendor) | 2027-01-19 | 3 | A39 |
| 28 | Phoenix Contact | 1 | $20.00 (vendor) | 2027-01-19 | 3 | C3 |
| 29 | DirectMaterial | 1 | $18.85 (vendor) | 2027-01-19 | 3 | new (cooling) |
| 30 | Winford Engineering | 1 | $13.88 (vendor) | 2027-01-19 | 3 | C2 |
| 31 | Fresh Water Systems | 1 | $2.05 (vendor) | 2027-01-19 | 3 | A38 |
| 32 | Newark (Hammond, LAPP, Harwin, TE), McMaster-Carr, Adafruit | 1 | $97.93 (estimate) | 2027-01-21 | 3 | A31 |
| 33 | Edmund Optics | 5 | $1,050.00 (vendor, estimate) | 2027-01-25 | 3 | A35 alt, L8b alt 1, L8b alt 2, L8b, A35 |
| 34 | Esco Optics | 1 | $244.98 (vendor) | 2027-01-25 | 3 | L8b |
| 35 | Omega Engineering (DwyerOmega) | 2 | $145.00 (vendor) | 2027-01-25 | 3 | L9, H3 |
| 36 | Gems Sensors | 1 | $120.00 (vendor) | 2027-01-25 | 3 | L9 |
| 37 | Parker Hannifin | 2 | $94.00 (vendor) | 2027-01-25 | 3 | L9 |
| 38 | Brennan Industries | 7 | $1,072.64 (vendor) | 2027-01-26 | 3 | G7, G9, G3b |
| 39 | Swagelok | 7 | $568.00 (vendor) | 2027-01-26 | 3 | G10, G1b, G3, G7, G3b |
| 40 | Xometry | 1 | $203.46 (vendor) | 2027-01-26 | 3 | cnc-compare |
| 41 | Global Test Supply (Dwyer) | 1 | $180.54 (vendor) | 2027-01-26 | 3 | G1b |
| 42 | Baker's Gas & Welding (Harris) | 1 | $149.31 (vendor) | 2027-01-26 | 3 | G1b |
| 43 | Pexco | 1 | $40.00 (vendor) | 2027-01-26 | 3 | G7 |
| 44 | local gas supplier | 1 | $400.00 (vendor) | 2027-01-27 | 3 | G2 |
| 45 | Unistrut (distributor) | 1 | $82.00 (vendor) | 2027-01-27 | 3 | A05 |
| 46 | StepperOnline (OMC) | 2 | $51.96 (vendor) | 2027-01-28 | 3 | A09, A14 |
| 47 | IDEC | 4 | $366.78 (vendor) | 2027-01-22 | 4 | S1 |
| 48 | Uline | 9 | $737.00 (vendor) | 2027-01-25 | 4 | S11, S26, S22, S16, S19, S21, S24 |
| 49 | LulzBot | 1 | $300.00 (vendor) | 2027-01-26 | 4 | H1 |
| 50 | JMAC Supply | 1 | $553.50 (vendor) | 2027-01-27 | 4 | S4 |
| 51 | Simpson Strong-Tie (Nail Gun Depot) | 1 | $68.92 (vendor) | 2027-01-27 | 4 | B6 |
| 52 | Safety Emporium | 2 | $505.25 (vendor) | 2027-01-28 | 4 | S19 |
| 53 | Harris Products (Lincoln Electric) | 5 | $465.00 (vendor) | 2027-01-28 | 4 | G2b |
| 54 | PartsSource | 2 | $387.35 (vendor) | 2027-01-28 | 4 | S18 |
| 55 | SustainableSupply | 1 | $211.66 (vendor) | 2027-01-28 | 4 | S19 |
| 56 | Sigma-Aldrich | 1 | $130.00 (vendor) | 2027-01-28 | 4 | A01 |
| 57 | DENIOS | 1 | $107.00 (vendor) | 2027-01-28 | 4 | S17 |
| 58 | Amazon | 3 | $97.23 (vendor) | 2027-01-28 | 4 | A07, A08, A10 |
| 59 | BeePlastic | 1 | $50.87 (vendor) | 2027-01-28 | 4 | F1t |
| 60 | Alcobra Metals | 1 | $41.90 (vendor) | 2027-01-28 | 4 | F1t |
| 61 | SafetySign.com | 1 | $20.03 (vendor) | 2027-01-28 | 4 | S24 |
| 62 | Motion | 1 | $15.40 (vendor) | 2027-01-28 | 4 | F1t |
| 63 | Zoro | 1 | $8.99 (vendor) | 2027-01-28 | 4 | F1t |
| 64 | LJ Device | 1 | $6.00 (vendor) | 2027-01-28 | 4 | M3 |
| 65 | Conrad | 1 | $0.45 (vendor) | 2027-01-28 | 4 | M3 |
| 66 | Zaber | 2 | $56.00 if conditional | 2026-12-30 | C1 | M1e, A70 |
| 67 | Penn Tool | 1 | $249.95 if conditional | 2027-01-08 | C1 | M1d (tool) |
| 68 | Master Electronics | 1 | $75.20 if conditional | 2027-01-08 | C1 | L6 |
| 69 | eletechsup | 1 | $20.00 if conditional | 2027-01-19 | C1 | C3 |
| 70 | Fisher Scientific | 1 | $120.00 if conditional | 2027-01-19 | C3 | B0302 (L10w) |
| 71 | Waveshare | 1 | $12.99 if conditional | 2027-01-19 | C3 | C3 |
| 72 | Solutions Direct (Saginaw) | 1 | $694.24 if conditional | 2027-01-22 | C3 | E1 |
| - | (vendor to choose) | 41 | $1,108.40 (estimate): not one order | 2027-01-08 | 1 | M1d (tool), E1 alt, A30 (new), L6 (new), L7, L12, F1, A41... |
| - | 117 EB (make) or Xometry (fallback) | 1 |  | 2027-01-26 | 1 | F0a |

Lines of priority D, C, 1 and 2, and every line a reviewer changed or added (each is the list price and its label; need-by is the middle case; the slack is middle/high, in working days):

| priority | row | vendor | part number | qty | item | each | need-by | note |
|---|---|---|---|---:|---|---|---|---|
| D | B2 (B0024) | 80/20 Inc. |  | 2 | 80/20 end tap, 45 series | $3.71 vendor | 2027-01-19 | DROP (critical path): as B0025, the two M12 x 1.75 end taps in the 45-series front posts: tap them in 117 EB |
| D | B5 (B0025) | 80/20 Inc. | 30-7059 | 13 | 80/20 end tap, 30 series | $3.00 vendor | 2027-01-19 | DROP (critical path): don't have 80/20 end-tap the 13 profiles. 8020.net puts end-tapped cuts on its '7-10 processing... |
| D | L7 (B0045) | AutomationDirect | Q8508-1 | 1 | Multi-pair cable, 4 twisted pairs 24 AWG | $22.80 vendor | 2027-01-20 | power: DROP: RTC4-era line; the laser has a DA-15 (ANALOG CONTROL) and a BNC (MODULATION), and A30's J3 is a 3.81 mm... |
| D | L1 (PR 500 A494-7) | Fastenal | 0701327 | 1 | Loose NEMA L6-20P plug for the laser's 12/3 SJOOW cord | $23.76 repo read |  | power: DROP: the molded C13 cord (L1 new) replaces it, whichever receptacle Facilities fits. Keep A494-8's SJOOW for... |
| D | (none) | Edmund Optics or OptoSigma... |  | 0 | Ø100 mm 2° wedged fused-silica window with a NIR coat | no price |  | optics: DON'T ORDER on Jan 4. No stock Ø100 2° wedge exists: Edmund stops at Ø50 x 3 mm 30', Thorlabs at Ø2 in.... |
| C1 | M1e | Zaber | PTB2 | 2 | Zaber PTB2 power terminal plug, 2-pin 5 mm pitch | $5.00 vendor | 2026-12-30 | power: optional; only on the same order as a reordered X-USBDC; lead 5-10 d, slack -10/-12 d, reviewer's need-by |
| C1 | A70 | Zaber | X-USBDC | 1 | Zaber X-USBDC, M8 female to USB-A, 2 m | $46.00 vendor | 2027-01-05 | power: ONLY IF the Dec 18 order did not go through: reorder on the card before Dec 24. Add 2 x PTB2 (the PTB2 line) to...; lead 5-10 d, slack -8/-10 d, reviewer's need-by |
| C1 | M1d (tool) | (vendor to choose) | luggage scale or push-pull... | 1 | Force gauge for the stall-force check at the capped run... | $18.00 estimate | 2027-01-08 | power: ONLY IF none can be borrowed; lead 2-5 d, slack -1/-2 d, reviewer's need-by |
| C1 | M1d (tool) | Penn Tool | Mitutoyo 2109S-10 | 1 | Dial indicator, 1 um | $249.95 repo read | 2027-01-08 | power: ONLY IF no 1 um indicator can be borrowed (ask the 117 EB shop by Dec 23). iGaging 35-A67-25 ($119.95, 1.27 um)...; lead 2-5 d, slack -1/-2 d, reviewer's need-by |
| C1 | L6 (B0075) | Master Electronics | HDR-150-15 | 2 | Mean Well HDR-150-15 DIN-rail supply | $37.60 vendor | 2027-01-08 | power: ONLY IF the Dec 18 Mouser order did not go through (check Mon Dec 21). Card on Dec 21-22 lands about Dec 28-30...; lead 2-4 d, slack 0/-1 d, reviewer's need-by |
| C1 | L7 (new) | L-com | CSMN25MM-10 | 1 | Molded shielded DB-25 male-male straight-through cable | $30.79 vendor | 2027-01-11 | power: optional: not twisted pairs; fine for a 2-3 m bench check (estimate); lead 2-4 d, slack 1/0 d, reviewer's need-by |
| C1 | C3 (B0369) | eletechsup | 24DIA16_R | 1 | eletechsup 24DIA16_R 16-channel NPN opto input board | $20.00 vendor | 2027-01-19 | CONDITIONAL: order only if the Dec 18 order (C3) did not go through; lead 6-10 d, slack 1/1 d |
| C3 | A06 alt | Boss Laser (S&A / TEYU dealer) | CW-5200 110V (SKU 400018) | 1 | Recirculating chiller, S&A (TEYU) CW-5200, 110 V | $747.00 vendor | 2027-01-19 | cooling: FALLBACK for A06, if Boss says SKU 400019 is a DN or 220 V, hasn't answered when the chiller's request goes...; lead 3-5 d, slack 5/6 d |
| C3 | B0302 (L10w) | Fisher Scientific | Opti Temp OptiShield II | 1 | Corrosion inhibitor for laser loops | $120.00 estimate | 2027-01-19 | cooling: HOLD: buy only if the laser's manual (read the working day after the laser lands, Dec 29 to Jan 5) asks for...; lead 2-5 d, slack 5/6 d |
| C3 | C3 (B0361) | Waveshare | USB TO RS485 (SKU 17286) | 1 | Waveshare USB TO RS485 adapter (FT232 | $12.99 vendor | 2027-01-19 | CONDITIONAL: order only if the Dec 18 order (C3) did not go through; lead 2-4 d, slack 6/7 d |
| C3 | E1 alt | (vendor to choose) |  | 1 | Stainless NEMA 4X box, 16 x 12 x 8 in., from stock | $700.00 estimate | 2027-01-20 | power: FALLBACK for E1, only if Saginaw's ship date (Solutions Direct, asked Dec 21) is after about Jan 15 (section 1...; lead 2-5 d, slack 6/5 d, reviewer's need-by |
| C3 | E1 (B0093) | Solutions Direct (Saginaw) | SCE-16EL1208SSLP | 1 | 304 stainless NEMA 4X wall-mount box | $694.24 vendor | 2027-01-22 | CONDITIONAL: order only if the Dec 18 order (E1) did not go through; lead 3-10 d, slack 5/4 d |
| C4 | A35 alt | Edmund Optics | 21-029 | 1 | Diverging lens Ø9.0 mm x -13.5 mm FL | $150.00 estimate | 2027-01-25 | optics: CHANGE A35 to this only if the collimator reads 7.5 mm: 0.01 W clipped centered at h 120 against 3.8 W on the...; lead 2-4 d, slack 10/11 d |
| C4 | L8b alt 1 | Edmund Optics | 29-605 | 1 | Chamber window Ø100 x 5 mm fused silica | $905.00 vendor | 2027-01-25 | optics: CHANGE to this if #29-606 can't be in hand by about Jan 22, or Edmund gives no date by Jan 4. It is the last...; lead 2-4 d, slack 10/11 d |
| C4 | L8b alt 2 | Edmund Optics | 17-561 | 1 | Chamber window Ø100 x 5 mm fused silica | $595.00 vendor | 2027-01-25 | optics: Only if #29-605 is gone too. 3.4 % a face: 6.7 % of the beam lost, and its ghosts on the lens's nose are 3.4...; lead 2-4 d, slack 10/11 d |
| 1 | L1 (new) | L-com | PPA00017-6FT | 1 | Power cord to IEC C13 | $31.79 vendor | 2026-12-31 | power: ADD: the laser has an IEC C14 inlet (parts.csv L1, listing photos); PR 500's 12/3 SJOOW cannot take a C13....; lead 2-4 d, slack -5/-6 d, reviewer's need-by |
| 1 | A30 (new) | (vendor to choose) | Phoenix MSTB 2,5/2-ST-5,08... | 2 | Pluggable terminal plug, 2-pin 5.08 mm | $2.00 estimate | 2027-01-08 | power: ADD: on no list (A30's BOM places only the headers, KF2EDGR-5.08-2P). Check the pitch on the board when it...; lead 2-5 d, slack -1/-2 d, reviewer's need-by |
| 1 | L6 (new) | (vendor to choose) | 15SQ045 | 2 | Schottky diode 15 A 45 V, axial | $1.00 estimate | 2027-01-08 | power: ADD: usual practice for series-connected supplies (estimate): a late or hiccuping supply is not driven backward...; lead 2-5 d, slack -1/-2 d, reviewer's need-by |
| 1 | L6 (B0044) | AutomationDirect | A3092012-1 | 20 | Control cable 12 x 20 AWG, overall shield, by the foot | $3.84 vendor | 2027-01-08 | power: CHANGE: in place of A3131603-1 (3 x 16 AWG, $46): a 16 AWG core does not fit a D-sub solder cup (about 20 AWG...; lead 1-2 d, slack 1/1 d, reviewer's need-by |
| 1 | L7 (B0043) | (vendor to choose) | Belden 8105 class | 10 | Multi-pair cable, 5 pairs 24 AWG, foil + braid, by the foot | $3.00 estimate | 2027-01-11 | power: CHANGE: B0043 has no vendor or part number (6-pair, 9 ft, $22.50). Pairs 1/14, 2/15, 3/16, 4/17, 6/19; 5/18 and...; lead 2-4 d, slack 1/0 d, reviewer's need-by |
| 1 | L7 (B0048) | (vendor to choose) | DB-25 male solder cup | 2 | D-sub 25 male, solder cup | $4.00 estimate | 2027-01-11 | power: CHANGE: B0048 has no vendor or part number and says 'gender to suit'; it is male-male. The two HARTING...; lead 2-4 d, slack 1/0 d, reviewer's need-by |
| 1 | L12 (B0076) | (vendor to choose) |  | 1 | PVC pipe, 12 in. Schedule 40 (OD 12.75 in.) | $60.00 vendor | 2027-01-13 | lead 5-10 d, slack -2/-2 d |
| 1 | B4 (B0539) | Speedy Metals | p-2181 (12 in.) | 1 | 6061-T6 aluminum equal angle 1 x 1 x 1/8 in. | $4.19 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | B4 (B0543) | Speedy Metals | p-2198 (24 in.) | 1 | 6061-T6 aluminum equal angle 2 x 2 x 1/4 in. | $24.98 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | B5 (B0561) | Speedy Metals | p-3947 (12 in.) | 1 | A36 hot-rolled steel equal angle 2 x 2 x 1/4 in. | $9.57 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | B7 (B0562) | Speedy Metals | p-3961 (12 in.) | 1 | A36 hot-rolled steel equal angle 3 x 3 x 3/8 in. | $21.60 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0545) | Speedy Metals | p-2272 | 22 | 6061-T6511 aluminum flat bar | $2.45 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0550) | Speedy Metals | p-2335 | 6 | 6061-T6511 aluminum flat bar | $10.48 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0551) | Speedy Metals | p-2343 | 8 | 6061-T6511 aluminum flat bar | $3.27 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0552) | Speedy Metals | p-2366 | 10 | 6061-T6511 aluminum flat bar | $3.48 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0554) | Speedy Metals | p-2453 | 8 | 6061-T6511 aluminum round bar | $2.36 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0555) | Speedy Metals | p-2464 | 3 | 6061-T6511 aluminum round bar | $3.08 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0556) | Speedy Metals | p-2467 | 7 | 6061-T6511 aluminum round bar | $4.81 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0558) | Speedy Metals | p-2501 | 13 | 6061-T6511 aluminum square bar | $2.83 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0559) | Speedy Metals | p-2505 | 3 | 6061-T6511 aluminum square bar | $5.78 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0560) | Speedy Metals | p-2507 | 2 | 6061-T6511 aluminum square bar | $11.35 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0564) | Speedy Metals | p-4630 | 5 | 6061-T6 aluminum round tube | $4.49 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | F1 (B0565) | Speedy Metals | pc-4469 | 11 | 304 stainless steel round tube | $0.61000 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | G10 (B0538) | Speedy Metals |  | 1 | 6061-T651 aluminum plate, 1/4 in. x 20 x 20 in. | $75.00 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | G10 (B0540) | Speedy Metals | p-2186 (24 in.) | 1 | 6061-T6511 aluminum angle, 2 x 2 x 1/8 in., 24 in. | $13.04 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | G10 (B0542) | Speedy Metals | p-2198 (12 in.) | 1 | 6061-T6511 aluminum angle, 2 x 2 x 1/4 in., 12 in. | $16.65 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | G10 (B0546) | Speedy Metals | p-2275 (12 in.) | 1 | 6061-T6511 aluminum bar, 1/2 x 1 in., 12 in. | $9.84 vendor | 2027-01-13 | lead 4-7 d, slack 0/1 d |
| 1 | B0532 | Bambu Lab | PC filament (color variant... | 1 | Bambu Lab PC filament | $23.99 vendor | 2027-01-13 | lead 3-7 d, slack 1/1 d |
| 1 | F1 (B0035) | Bolt Depot | 6407 | 10 | Socket cap screw M5 x 0.8 x 10 mm | $0.12000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0036) | Bolt Depot | 6409 | 12 | Socket cap screw M5 x 0.8 x 16 mm | $0.15000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0037) | Bolt Depot | 6419 | 6 | Socket cap screw M6 x 1.0 x 20 mm | $0.24000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0039) | Bolt Depot | 6676 | 6 | Flat head socket cap screw M5 x 0.8 x 20 mm | $0.24000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0079) | Bolt Depot | 6410 | 6 | Socket cap screw M5 x 0.8 x 20 mm | $0.17000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0082) | Bolt Depot | 7219 | 6 | Button head socket cap screw M3 x 0.5 x 8 mm | $0.06000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0086) | Bolt Depot | 4515 | 6 | Flat washer M5, 18-8 stainless | $0.05000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0098) | Bolt Depot | 7217 | 10 | Flat head socket cap screw M3 x 0.5 x 20 mm | $0.10000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0177) | Bolt Depot | 2565 | 4 | Hex nut, 3/8-16, 18-8 stainless | $0.18000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0184) | Bolt Depot | 22491 | 3 | Socket head cap screw | $0.35000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0187) | Bolt Depot | 22525 | 6 | Socket head cap screw | $0.68000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0188) | Bolt Depot | 24863 | 7 | Socket flat head screw | $0.09000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0189) | Bolt Depot | 25700 | 4 | Socket set screw, M3 x 0.5 x 8 mm | $0.11000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0290) | Bolt Depot | 24894 | 4 | Socket head cap screw, M3 x 0.5 x 14 mm, 316 stainless | $0.12000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0293) | Bolt Depot | 6382 | 4 | Socket head cap screw, M3 x 0.5 x 16 mm, 18-8 stainless | $0.06000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | F1 (B0330) | Bolt Depot | 6690 | 3 | Flat head socket cap screw M6 x 1.0 x 30 mm | $0.31000 vendor | 2027-01-13 | lead 3-6 d, slack 1/2 d |
| 1 | cnc-compare (B0029) | SendCutSend | MK-09g | 2 | Head-plate gussets over the input stack | $48.04 vendor | 2027-01-14 | lead 4-7 d, slack 1/2 d |
| 1 | cnc-compare (B0031) | SendCutSend | MK-09c | 4 | Angle brackets, plates to the cross-beams (4 | $132.82 vendor | 2027-01-14 | lead 4-7 d, slack 1/2 d |
| 1 | outside pieces (B0029) | SendCutSend | MK-09e | 2 | Head-plate gusset, full triangle | $6.93 vendor | 2027-01-14 | lead 4-7 d, slack 1/2 d |
| 1 | outside pieces (B0056) | SendCutSend | MK-02d | 1 | Cover-slide holder base Ø120 | $33.45 vendor | 2027-01-14 | lead 4-7 d, slack 1/2 d |
| 1 | outside pieces (B0058) | SendCutSend | MK-18b | 2 | Target plate 80 x 80 x 1/8 in. | $8.85 vendor | 2027-01-14 | lead 4-7 d, slack 1/2 d |
| 1 | outside pieces (B0153) | SendCutSend | MK-16 | 1 | Overflow cup | $1.23 vendor | 2027-01-14 | lead 4-7 d, slack 1/2 d |
| 1 | outside pieces (B0282) | SendCutSend | MK-11a | 1 | Slot nozzle 45 x 4 | $9.31 vendor | 2027-01-14 | lead 4-7 d, slack 1/2 d |
| 1 | outside pieces (B0283) | SendCutSend | MK-11b | 1 | Exhaust collector | $7.43 vendor | 2027-01-14 | lead 4-7 d, slack 1/2 d |
| 1 | B10 (B0002) | 80/20 Inc. | 30-2565 | 10 | 80/20 30-2565 45 degree support | $27.23 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | B2 (B0041) | 80/20 Inc. | 13129 | 22 | 80/20 13129 M6 standard drop-in T-nut | $1.19 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | B9 (B0351) | 80/20 Inc. | 30-4336 | 4 | 80/20 30-4336 tall gusseted inside corner bracket | $11.16 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | C6 (B0003) | 80/20 Inc. | 30-4302 | 58 | 80/20 30-4302 30 series 2-hole inside corner bracket | $5.25 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | C6 (B0017) | 80/20 Inc. | 13117 | 138 | 80/20 13117 30 series M6 standard drop-in T-nut | $1.30 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | C6 (B0376) | 80/20 Inc. | 30-3030 | 12520 | 80/20 30-3030 T-slot profile | $0.01810 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | C6 (B0377) | 80/20 Inc. | 30-3030 cut charge | 30 | 80/20 cut charge, 30-3030 cut to length (one cut a piece | $3.00 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | E4 (B0022) | 80/20 Inc. | 14014 | 8 | 80/20 14014 pivot joint | $31.24 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | E4 (B0023) | 80/20 Inc. | 45-4545 | 2629 | 80/20 45-4545 T-slot profile | $0.04020 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | E4 (B0026) | 80/20 Inc. | 45-4545 cut charge | 4 | 80/20 cut charge, 45-4545 cut to length | $3.00 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | E4 (B0032) | 80/20 Inc. | 11-6518 | 8 | M6 x 18 mm socket head cap screw (80/20 11-6518) | $0.61000 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | E4 (B0033) | 80/20 Inc. | 11-8525 | 10 | M8 x 25 socket head cap screw (80/20 11-8525) | $0.61000 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | E4 (B0034) | 80/20 Inc. | 75-3595 | 4 | 80/20 75-3595 bolt assembly | $1.89 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | E4 (B0040) | 80/20 Inc. | 13049 | 4 | 80/20 13049 M8 self-aligning slide-in T-nut | $2.73 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | L12 (B0083) | 80/20 Inc. | 13115 | 7 | 80/20 13115 M5 standard drop-in T-nut | $1.30 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | B5 (B0053) | Unistrut (Unistrut Ohio) | P1000 | 1 | Unistrut P1000 strut channel | $82.00 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | B5 (B0074) | Unistrut (Unistrut Ohio) | P1010 | 4 | Unistrut P1010 channel nut with spring | $3.00 vendor | 2027-01-19 | lead 5-10 d, slack 1/1 d |
| 1 | F0a | 117 EB (make) or Xometry... | port plate S (PR 562) | 1 | Port plate S: MK-07 redrawn as a Ø100 flange with a face... | no quote | 2027-01-26 | NEW: not in the order rows. Owner and drawing needed by Dec 28 (review section 4) |
| 2 | F1 (B0197) | Fastenal | 33163 | 1 | Bonded sealing washer (Dowty) | $44.00 vendor | 2027-01-13 | lead 2-5 d, slack 2/3 d |
| 2 | B0572 | MSC Industrial Supply | 00262352 | 1 | Cutting and tapping fluid for aluminum | $14.30 vendor | 2027-01-13 | lead 2-4 d, slack 3/4 d |
| 2 | F1 (B0100) | MSC Industrial Supply | 31940042 | 3 | Viton (FKM) rubber sheet | $88.56 vendor | 2027-01-13 | lead 2-4 d, slack 3/4 d |
| 2 | F1 (B0147) | MSC Industrial Supply | 30930200 | 1 | High-vacuum silicone grease | $75.16 vendor | 2027-01-13 | lead 2-4 d, slack 3/4 d |
| 2 | F1 (B0199) | MSC Industrial Supply | 45289147 | 1 | O-ring AS568-112 (1/2 in. ID x 3/32 in.) | $6.50 vendor | 2027-01-13 | lead 2-4 d, slack 3/4 d |
| 2 | F1 (B0200) | MSC Industrial Supply | 45289303 | 1 | O-ring AS568-031 (1-3/4 in. ID x 1/16 in.) | $9.30 vendor | 2027-01-13 | lead 2-4 d, slack 3/4 d |
| 2 | F1 (B0148) | Thorlabs | 353NDPK | 1 | Vacuum-compatible high-temperature epoxy | $90.58 vendor | 2027-01-13 | lead 2-4 d, slack 3/4 d |
| 2 | C6 (B0403) | Bolt Depot | 5188 | 25 | M6 x 1.0 x 12 mm Phillips pan head machine screw | $0.22000 vendor | 2027-01-14 | lead 3-6 d, slack 2/3 d |
| 2 | C6 (B0413) | Bolt Depot | 4514 | 20 | M4 flat washer, DIN 125 | $0.05000 vendor | 2027-01-14 | lead 3-6 d, slack 2/3 d |
| 2 | C6 (B0414) | Bolt Depot | 4516 | 25 | M6 flat washer, DIN 125 | $0.06000 vendor | 2027-01-14 | lead 3-6 d, slack 2/3 d |
| 2 | B1 (B0004) | Global Industrial | 606987BL | 1 | Workbench 72 x 36 in. | $769.00 vendor | 2027-01-19 | ship to the freight address (ELLB dock, 2350 N Freedom Blvd), addressed to a full-time BYU employee; lead 3-7 d, slack 2/2 d |
| 2 | C5 (B0391) | TRC Electronics | DDR-30G-12 | 1 | Mean Well DDR-30G-12 DIN-rail DC-DC converter | $35.36 vendor | 2027-01-19 | two reviewers; power: keep as planned; not needed for S1. Load about 0.45-1.0 A of 2.5 A; lead 5-9 d, slack 2/2 d |
| 2 | L12 (B0059) | SendCutSend |  | 1 | Reel disc, 5052-H32 aluminum 1/4 in. | $60.00 vendor | 2027-01-19 | lead 4-7 d, slack 3/4 d |
| 3 | A41 | (vendor to choose) |  | 1 | Loop R fittings: tees and adapters | $150.00 estimate | 2027-01-19 | cooling: CHANGE A41 from $225 to $150 (estimate): drop series.md's bypass valve across the head, and keep the head...; lead 3-7 d, slack 4/4 d |
| 3 | new (cooling) | DirectMaterial | VYSS1-038-100mc | 1 | Y-strainer, 3/8 in. FNPT | $18.85 vendor | 2027-01-19 | cooling: ADD (was inside A41); lead 3-6 d, slack 4/5 d |
| 3 | A39 | Jahnda | Aquatrol 55B-50 | 1 | Relief valve, Aquatrol 55B-50 | $48.97 vendor | 2027-01-19 | cooling: CHANGE the setting only: 35 psi, not 45. At 45 psi a blocked laser line reads 3.4-3.7 bar at the laser, at or...; lead 3-7 d, slack 4/4 d |
| 3 | A41b (new) | (vendor to choose) |  | 2 | BSPP adapters from the laser's water fittings to the... | $15.00 estimate | 2027-01-19 | cooling: ADD (split from A41): only these wait on the laser's fittings, so they go in the second request (section 1...; lead 2-5 d, slack 5/6 d |
| 3 | B0301 (L10w) | (vendor to choose) |  | 1 | Distilled water, 5 gal | $10.00 estimate | 2027-01-19 | cooling: ADD back from the deferred L10w list: nothing else on the Jan 4 list fills the chiller; lead 2-5 d, slack 5/6 d |
| 3 | A06 | Boss Laser (S&A / TEYU dealer) | CW-6000 (SKU 400019) | 1 | Recirculating chiller, S&A (TEYU) CW-6000 | $1,395.00 vendor | 2027-01-19 | cooling: CHANGE A06 (the pick). Boss lists no CW-5300: A06's $747 item is its CW-5200 110 V (1.43 kW). Order only...; lead 3-5 d, slack 5/6 d |
| 3 | A21 | Boss Laser (S&A / TEYU dealer) |  | 1 | Freight for the chiller | $250.00 estimate | 2027-01-19 | cooling: CHANGE A21 from $100 to about $250 for the CW-6000 (LTL or a heavy parcel, to the ELLB dock); keep $100 for...; lead 3-5 d, slack 5/6 d |
| 3 | C5 (B0395) | Mouser | 709-SDR240-24 | 1 | Mean Well SDR-240-24 DIN-rail supply, 24 V 10 A, PFC | $94.20 repo read | 2027-01-19 | two reviewers; power: CHANGE vendor: order row B0395 is TRC ($104.38), which had none. Load 3.3 A of 10 A in FT-1 (model). Until it...; lead 2-4 d, slack 6/7 d |
| 3 | new (cooling) | PiShop.us | Digital Loggers IoT Power... | 1 | Power relay: 3-60 V DC control input; 1 always-on | $46.75 vendor | 2027-01-19 | cooling: ADD. The booster's motor plugs into a normally-off outlet. The input comes from the WATER_OK loop after the...; lead 2-4 d, slack 6/7 d |
| 3 | A40 | SIM Supply | Gems FS-380 168433 | 1 | Flow switch, Gems FS-380 168433 | $201.78 vendor | 2027-01-19 | cooling: CHANGE vendor and price (was $210, estimate) and move it to the laser's own line, in series with the...; lead 2-4 d, slack 6/7 d |
| 3 | new (cooling) | AutomationDirect | G25-SL60-4CB | 2 | Pressure gauge, ProSense | $22.00 vendor | 2027-01-19 | cooling: ADD. The bottom-mount G25-SL60-4LB is backordered to Jan 25. AutomationDirect is closed Dec 24-25. WIKA...; lead 1-2 d, slack 7/9 d |
| 3 | new (cooling) | McMaster-Carr | 4350K47 (or equal) | 1 | Flowmeter, variable area | $90.00 estimate | 2027-01-19 | cooling: ADD. The 0.5 gpm switch opens at 1.2-1.8 L/min, so only this meter shows a flow between that and IPG's 3.5; lead 1-2 d, slack 7/9 d |
| 3 | L1/C2 (new) | (vendor to choose) | USB to RS-232 DE-9 male... | 1 | USB-RS232 set for the laser's RS-232 (guide beam on with ABN | $40.00 estimate | 2027-01-20 | power: ADD: on no base-branch list (PR 506's FTDI US232R-10 showed 0 in stock and 34 weeks in a Digi-Key snippet)....; lead 2-5 d, slack 6/7 d |
| 3 | L11 (B0332) | (vendor to choose) |  | 1 | Water-flow switch, set point about 3 L/min (0.8 gpm | $60.00 estimate | 2027-01-21 | cooling: CHANGE (the review's check, Dec 19): under loop R the dump runs on tap water and nothing proves its flow, so...; lead 3-10 d, slack 4/3 d |
| 3 | L1 (new) | (vendor to choose) | M12 field-wireable plug... | 2 | Mates for the laser's INTERLOCK and RESET M12 receptacles | $22.00 estimate | 2027-01-22 | power: ADD after the rear-panel photos (the working day after the laser lands, Dec 29 to Jan 5). Never jumper the loops; lead 2-5 d, slack 8/9 d |
| 4 | A30 (new) | (vendor to choose) | Phoenix 1803594 (MC... | 2 | Pluggable terminal plug, 4-pin 3.81 mm | $2.00 estimate | 2027-01-25 | power: ADD: as above (header KF2EDGR-3.81-4P); lead 2-5 d, slack 9/10 d |
| 4 | A30 (new) | (vendor to choose) | Phoenix 1803604 (MC... | 2 | Pluggable terminal plug, 5-pin 3.81 mm | $2.50 estimate | 2027-01-25 | power: ADD: as above (header KF2EDGR-3.81-5P); lead 2-5 d, slack 9/10 d |
| 4 | L7 (new) | (vendor to choose) | DA-15 male + hood, BNC cable | 1 | A30's J3 (gate, 0-10 V) to the laser's DA-15 and... | $20.00 estimate | 2027-01-25 | power: ADD after the rear-panel photos confirm the connectors; lead 2-5 d, slack 9/10 d |
| 4 | new (cooling) | (vendor to choose) |  | 1 | The dump's tap-water kit | $60.00 estimate | 2027-01-25 | cooling: ADD. Takes the dump off the chiller: 0.55-0.83 bar at 2.84 L/min, 2.0 K rise at 400 W, about 28 L per 10 min...; lead 2-5 d, slack 9/10 d |
| 4 | new (optics) | (vendor to choose) |  | 1 | Thermal (fax) paper roll or laser burn paper | $20.00 estimate | 2027-01-25 | optics: NEW: the burn check in section 6 row 9 (5-10 W, under 1 s). Black-anodized offcuts from the shop do as well.; lead 2-5 d, slack 9/10 d |
| 4 | new (optics) | (vendor to choose) |  | 1 | Digital angle gauge | $40.00 estimate | 2027-01-26 | optics: NEW: README §3.2 item 6 reads the head's tilt with 'a digital angle gauge on the head's mounting face', and no...; lead 2-5 d, slack 10/11 d |
| 4 | M1e (new: JB1) | (vendor to choose) | JB1 | 1 | JB1 junction box outside the process box | $35.00 estimate | 2027-01-28 | power: ADD: not in budget-35k; PR 484 lists it 'through ME Orders'. Needs part numbers before Jan 4: a small box, two...; lead 2-5 d, slack 12/13 d |
| 4 | A12 | AutomationDirect | DW-AS-623-M8-001 | 1 | BYU-built piston: home and over-travel inductive prox... | $23.50 vendor | 2027-01-28 | power: (split) 1 of this line's qty becomes DW-AS-624-M8-001, the next line; lead 2-4 d, slack 13/14 d |
| 4 | A12 | AutomationDirect | DW-AS-624-M8-001 | 1 | Inductive prox switch, M8, normally closed | $20.00 estimate | 2027-01-28 | power: CHANGE A12: one of its two DW-AS-623-M8-001 (normally open, $23.50) becomes this. These M8 switches are the...; lead 2-4 d, slack 13/14 d |
| 4 | M1e (B0211) | AutomationDirect | 7000-08101-0310500 | 1 | Murrelektronik M8 female right-angle cordset | $15.00 vendor | 2027-01-28 | power: CHANGE: in place of Tameson 7000-08101-6310500 ($19.82, ships from Europe, in hand about Jan 22 per...; lead 1-2 d, slack 14/16 d |

All 414 lines, with each line's lead, in-hand dates, slack and full notes, are in `out/jan4.csv`; `out/jan4-summary.md` sums them by vendor.

## Questions to send

Sterling sends these; nobody has contacted anyone. The full list, with every question each section raised, is in
[`out/questions-dec19.md`](out/questions-dec19.md). These are the ones whose answers change an order or a date.

**Mon Dec 21, at BYU (each answer moves a date or saves a part):**

1. **ME office, and Mail Services as the fallback:** who takes in 350 EB's parcels on Dec 21-23 and Dec 28-30? A
   missed parcel goes back after three attempts (section 9).
2. **ME Finance Business Partner (to Card Management):** on what day does the card's monthly cycle close? Can the
   limit go up for Dec 21-31? Or can the department custodian's card place about $7,000 of S1 orders Dec 22-30 (by Dec 28 for the full gain), and about $1,300-2,100 more
   for the chiller and booster? A vendor with S1 lines and
   later lines would then get two orders, one on the card and one from the office, each under $3,500: is that fine?
   Bought Dec 22-28, they move first tracks from Jan 28 to Jan 22 (model, section 1).
3. **Physical Facilities:** the date for the laser's 208 V circuit, and its receptacle. The laser takes a C13 cord,
   rated 15 A at most, and its label reads 10 A: can the circuit be a 15 A two-pole breaker with an L6-15R? If it
   stays 20 A, will the electrician accept a listed 14 AWG cord set on it? Also tell them the chiller now draws at
   most about 10.2 A, not 17.4 A (sections 1, 5 and 8).
4. **RMS (the LSO) and EHS:** the laser registration with the sign-off questions, and the powder review, each with PR 505's
   procedure drafts and their questions (`questions-ehs-lso.md`, one message per office), sent Mon Dec 21; S2's procedure follows by Wed Dec 30 (section 6), as a revision of PR 505's alignment tasks A7 and A8 (`06d-alignment.md`), which will change. When can each answer come, and how long does an
   SOP review take (sections 1 and 6)?
5. **ME Orders office:** is the last day to approve for a Mon Jan 4 placement Wed Dec 23, or any day through Jan 3?
   Can a line be taken off a request after it is approved, if it is bought on the card first? The lines that wait
   on the laser's unboxing (read the working day after it lands, Dec 29 to Jan 5) would go in a second request
   (section 1).

**Edmund Optics (by Wed Dec 23):**

1. When can #29-606 (Ø100 × 5 mm, NIR II) ship? It is needed by about Jan 22. If there is no date, #29-605 (NIR I,
   1 in stock) is the fallback. What is its reflectance per face at 1070 nm (section 2)?
2. Is there a CW damage figure at 1064-1070 nm for #21-027 (Ø6 × −12 mm)? What are the US price and stock of
   #21-029 (Ø9 × −13.5 mm), in case the collimator is 7.5 mm (section 6)?

**Boss Laser, the chiller seller (by Wed Dec 23):**

1. Which S&A suffix ships as SKU 400019 (CW-6000) to a 120 V 60 Hz customer, DH, DI or DN? What is its rated
   current? A DH or DI (about 10.2 A at most) fits the 20 A circuit. A DN (up to 17.4 A) doesn't (section 5).
2. The same for SKU 400018 (CW-5200 110 V). Are both in stock? Do they ship by freight or parcel, and do they arrive
   charged with refrigerant?
3. Does it have an alarm output? Which contact is closed while it runs without an alarm, and does it open on power
   loss? What are the water connections (Rp 1/2 thread or barb)?

**IPG Photonics (with the serial number, read the working day after the laser lands, Dec 29 to Jan 5):**

1. Is the back-reflection sensor fitted and enabled, at what returned power does it trip, and does it see the
   cladding? The model puts 0.9-4.3 W into the core at 400 W. The 1 W limit used here is our own estimate
   (sections 2 and 6).
2. Please send this unit's specification. In particular: the water's pressure drop at 3.5 L/min; whether 1.5-3.5
   bar is the inlet gauge pressure or the drop; and must water flow whenever the laser is powered (section 5)?
3. Can the aiming beam be switched on over RS-232 with the interlock loop open and emission disabled? What are the
   pin-outs of ANALOG CONTROL, INTERLOCK, RESET and RS-232 (sections 6 and 8)?

**Now, in writing:**

- **OCO, about the laser:**
  - was its water drained before shipping?
  - which carrier is it on, and does it need a signature?
  - is the mains input an IEC C14 inlet?
  - can the 30 days run from first power (sections 8 and 9)?
  - can the aiming beam be switched on over RS-232 with the interlock loop open (section 8)?
- **The Zaber's eBay seller:**
  - which carrier is it on, and is the import fee collected before delivery?
  - which firmware does the stage report? Below 7.25, ftctl's move call rejects every move; PR 484's bench program
    now handles it (sections 7 and 9).

## What this review changed in the repo

All on this PR's branch, Dec 19, from 01:37 UTC (the branch's log has each commit's time).

- **Round 2 recorded** (first attempt; section 10):
  - `budget-35k/bought.csv` and the table in `budget-35k/README.md`, with the four pending orders marked;
  - the X-USBDC's added line, A70;
  - `parts.csv`, `bom-full/bom-full.csv`, `budget-35k/out/` and `shop/order-now.md`, regenerated.
- **Xometry and MK-03** (first attempt; sections 3 and 4): `fab/out/xometry/step/current/MK-05.step` and
  `shop/step_measure.py`.
- **The dump's lens is Edmund #21-027** (section 6), not "#47-630", which is only its page's id. Fixed in
  `budget-35k/adds.csv` A35, `budget.py`, `order-now.md` and the fast-track `README.md` §3.2 item 4.
- **Optics** (sections 2 and 6):
  - `README.md` §3.2 item 4 places the dump's lens at h ≈ 120 mm, clear of the slide holder, with the Kentek's
    target 137 mm or more below, drawn at 140 (Edmund's focal length taken at 1070 nm, −12.24 mm). It also adds
    centering to ±0.5 mm, the power steps with the window and slide out, and a 5-10 W burn check.
  - `day0/safety-equipment.md`: D LB6's distance at 400 W (0.51 m) beside the 300 W figure. Row 14: reference
    crosses go in the T3 plate's strips only once k2 ≥ 0.73 is measured along both galvos.
  - `process/README.md` §2.2: until the head is tilted, every line above 50 W goes 30 mm or more from the lens axis.
  - `process/out/ft1t3-optics.md` §2: corrected for the two galvos' separate pivots (k1 = k2 − 0.117).
  - New: [`duck/window_cone.py`](duck/window_cone.py), [`duck/dump_lens.py`](duck/dump_lens.py),
    [`duck/tilt_cells.py`](duck/tilt_cells.py) and [`duck/safety_400.py`](duck/safety_400.py) (`day0/safety_kit.py`'s
    eyewear numbers at the bought laser's 400 W), with their outputs in `duck/out/`.
- **Cooling** (section 5):
  - new [`../cooling/layouts.py`](../cooling/layouts.py), with its outputs `cooling/out/layouts.md` and
    `layouts.json`. It models the loop layouts against the laser's unpublished pressure drop;
  - `order-now.md` (through `budget.py`'s chiller note), `cooling/series.md`, `cooling/README.md` and
    `budget-35k/README.md` now say that the $747 item is the CW-5200, and point to section 5. This is text only:
    the cap model is unchanged.
- **The used Zaber** (section 7): new [`zaber_accept.py`](zaber_accept.py), the stage's acceptance test. It has run
  only with `--sim`.
- **The Jan 4 list** (section 1 and the list above):
  - scripts: [`jan4_plan.py`](jan4_plan.py), `jan4_v2.py`, `jan4_list.py` and `jan4_summary.py`;
  - the sections' line changes: `jan4-changes/`;
  - outputs: `out/jan4.csv`, `out/jan4-summary.md`, `out/jan4-doc.md` (this file's Jan 4 section), `out/jan4-totals.json`,
    `out/jan4-v2.md` and `out/late-dates.json`;
  - after the review's own checks: Presidents' Day (Mon Feb 15) in `jan4_plan.py`'s calendar, L11's flow switch
    moved to the dump's tap line (about 3 L/min), the laser's cord held until Facilities names the breaker, A06's
    CW-6000 made conditional on the cap, an in-stock box as E1's fallback (E1 alt), and the lines that wait on the
    laser's unboxing named in the list's text.
- **The questions:** [`out/questions-dec19.md`](out/questions-dec19.md).
- **Pointers:** `order-now.md` (through `budget.py`) and this folder's `README.md` file table now point to this
  review, the Jan 4 list and the questions.

**Left for Sterling, on purpose:**

- **A06's chiller.** It waits on Boss's answer and on the cap (section 5). `adds.csv` still prices it at $747, which
  buys the CW-5200.
- **The 80/20 rows' end taps** (B5 and B2). Dropping them is section 1's change, made on the Jan 4 list, not in
  `order-now.md`.
- **The stage's return window:** read its real close date off the order the day the stage lands (section 7). PR 484
  took the acceptance and return dates on its own branch (`38a48235` to `8edaf679`).
- **Every vendor and BYU question.** Nobody was contacted.
