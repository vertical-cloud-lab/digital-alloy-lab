# Winter-break build schedule: Thu Dec 17, 2026 to Fri Jan 15, 2027

Issue 455. This turns PR 466's shop plan into a day-by-day plan for the break and the first week and a half of Winter
semester. It covers what gets made or bought when, on which machine, by whom and with what supervision, and what has
to be ordered by when.

**Revised the evening of Dec 16: the shops are closed over the break** (see
[lab access](#lab-access-over-the-break-as-of-wed-dec-16-2026)). The CNC pieces are now bought now or made from Jan 6,
and the break goes to work that needs no shop.

**Revised again early on Thu Dec 17: every arrival now includes BYU's ordering lag** (Sterling's follow-up on issue
455; [`byu_orders.py`](byu_orders.py)). After Sterling approves an order, the ME office places it, often the next
business day, so most of Thursday's orders are placed Fri Dec 18 and their lead times start then. They ship to the ME
office at 350 EB, where someone picks them up. Quotes, requisitions and POs take 1-3 weeks more before the vendor even
has the order. Sterling's card is the only route that skips the office's queue. The bench work moves to the days its
parts can land, and the days between get work that needs nothing new ([short answer](#short-answer)).

**Revised again on Thu Dec 17: Jacob joins** (his comment on issue 455). He has run CNC machines, written
toolpaths and done manual machining. He is in person until Tue Dec 22, then works remotely until Jan 5. The plan gives
him the machinist's checks the plan was missing, and the January programs ([what he does](#jacob-dec-17---jan-5)).

**Revised again on Thu Dec 17: Jacob's answers** ([his second comment on issue 455](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/455#issuecomment-7797244301), 06:23 UTC).
- **His hours:** Thu Dec 17 in the afternoon, Fri Dec 18 and Mon Dec 21 any time, and Tue Dec 22 from 11:30 am to 2 pm.
  The 101 CTB rating moves from Thursday noon to Thursday afternoon.
- **His skills:** he is signed off on all of 117 EB's machines and programs in Fusion 360, so the January programs are
  his, in Fusion 360 with 117 EB's Haas posts.
- **Josh runs the 101 CTB session, or it's skipped.** Jacob holds ME EN 372, which isn't one of the two courses 101 CTB's
  manual machines require, and he'd rather Josh ran it ([101 CTB](#101-ctb-on-mon-dec-21-if-the-favor-session-happens)).
- **From Jan 6** he expects about 4 h a week, and 4 h a day at best. The day-by-day plan leaves him out from Jan 6 until he
  names his days, and [what his hours would change](#what-jacobs-hours-from-jan-6-would-change) compares the two.
- **No date moves.**

This is a draft for the people named below to confirm. **Nothing is booked or ordered yet.** ME Orders and approvals
are Sterling's.

- **Orders:** [`order-now.md`](order-now.md) sorts every part into order now, order soon and wait. For each row it
  gives today's stock and lead time, the route (ME Orders, a quote or PO, or Sterling's card), and the approve-by,
  placed and in-hand dates. Its section 0 is Thursday morning's order of work, and its section 5b lists the CNC pieces
  to buy outside.
- **Buy or make:** [`out/cnc-compare.md`](out/cnc-compare.md) weighs each CNC piece on the path to FT-1 three ways:
  - SendCutSend, ordered now (the Dec 16 price and date, read live);
  - Xometry, ordered now (the Dec 17 re-quote for the six pieces it makes, else the Dec 11 quotes);
  - 117 EB from Jan 6.

  It gives each vendor's price and date both through ME Orders and on Sterling's card.
  [`cnc_compare.py`](cnc_compare.py) writes it.
- **Every session:** [`out/break-days.md`](out/break-days.md) lists each session's machine or bench, pieces, low,
  expected and high hours, person and supervision. The same sessions are in [`out/break-plan.csv`](out/break-plan.csv),
  and in [`out/break-plan.ics`](out/break-plan.ics) to import into a calendar.
- **Scenarios:** [`out/break-scenarios.md`](out/break-scenarios.md). [`break_plan.py`](break_plan.py) writes all of
  these.
- **Video:** every shop, bench and assembly session is filmed on the neck-mounted first-person (POV) camera, talks with
  lab TAs included (Slack #lpbf-build, Dec 16). The remote reviews below work from those videos.

## Lab access over the break (as of Wed Dec 16, 2026)

On Wed Dec 16, Josh talked with TJ at 101 CTB and with Nick Hawkins at 117 EB. Sterling passed it on in his follow-up
on issue 455 that evening.

| Lab | Over the break (Dec 16) | What the plan does |
|---|---|---|
| **101 CTB** (Crabtree machining lab) | The building is open Mon Dec 21, 7:30 am - 3:30 pm, but no staff are paid over the break. Nobody can open the lab except as a personal favor, and even then we'd need our own tooling. | One favor session on Mon Dec 21, if TJ agrees: MK-06a, then MK-10a's lathe work ([pieces, tooling and stock](#101-ctb-on-mon-dec-21-if-the-favor-session-happens)). Nothing else. |
| **117 EB** (ME prototyping lab) | Nick says we're welcome to check whether the lights are on and someone is working, but he's sure nobody will be there all break. | No machining from Dec 18 to Jan 5. If the door happens to be open, use it, but don't plan on it. From Wed Jan 6, the first day of classes, it keeps semester hours: Mon-Fri 8:15-5, closed Tue 10:30-noon. |
| **CB 154** (the build's own lab) | Not a shop. Building access over the break is still to confirm. | Receiving, bench work, wiring, assembly and the lab's printers, on BYU working days. |

- **So the plan has no shop access from Fri Dec 18 through Tue Jan 5.** Thu Dec 17 is 117 EB's last open day. The
  fit-check prints run there and are collected by 5 pm. Nothing is machined that day, because the stock isn't in yet.
- BYU's holidays in that stretch are Dec 24-25 and Dec 31 - Jan 1. Winter classes start Wed Jan 6, 2027.
- From Jan 6 the plan gives each person 4 h a day around classes, and assumes Ronnie is back.

## Short answer

- **Jacob (from Dec 17):** in person on Thu Dec 17 (afternoon), Fri Dec 18, Mon Dec 21 and Tue Dec 22 (11:30-2), then
  remote until Jan 5 ([his tasks](#jacob-dec-17---jan-5)).
  - **Thu Dec 17, afternoon:** he rates each 101 CTB piece from its drawing and STEP file, and marks the tooling list,
    before Sterling buys its stock and tooling on the card. Until now no machinist had checked them. Before 117 EB
    closes at 5 pm that day, he also writes down what the January programs have to match: the Haas holders, the
    ST-25Y's turret and jaws, its control, and the lab's Fusion 360 posts.
  - **Dec 17-18:** the January CAM, with Chris, before Chris leaves at midday on Dec 18.
  - **Mon Dec 21:** he fits the Dec 17 prints together at CB 154. Josh runs the 101 CTB session if TJ opens the lab and
    Josh holds MFGEN 220 or ME EN 382.
  - **Tue Dec 22, 11:30-2:** he checks January's stock if it has landed, then hands off.
  - **Remote, Dec 23 - Jan 5, in Fusion 360:** he programs and checks the January pieces:
    - Haas programs for the DM-1 and VF-4, in place of the repo's FreeCAD `linuxcnc` posts;
    - the ST-25Y programs, which don't exist yet;
    - MK-22b's bore, once the collimator is measured;
    - a run sheet for the Jan 6-8 shop days.
  - **No date moves** with his hours as given, at the low, expected or high hours: his in-person days come before the
    parts do. What he adds is a machinist on the programs that January's three shop days depend on, which the plan's
    hours already assume are right.
  - **From Jan 6, about 4 h a week (4 h a day at best).** Neither moves first tracks or first coupons. A 4 h block on
    Wed Jan 6 finishes FT-1's pieces a day sooner, as 4 h a day does; a Friday block changes nothing. Where his hours
    count is after Jan 15: FT-1T3's and FT-1V's 35 pieces still need about 136 h (72-205 h). At 4 h a day he could make
    most of the T3 bed by first coupons; at 4 h a week, one slice of it
    ([details](#what-jacobs-hours-from-jan-6-would-change)).
- **BYU's ordering lag is now in every date** ([`order-now.md` section 0](order-now.md#0-thursday-morning-dec-17-in-this-order)).
  - Sterling approves on Thu Dec 17. The ME office places most orders on Fri Dec 18, and each vendor's lead time
    starts then. In-stock US orders are in hand Mon Dec 21 - Mon Dec 28 if 350 EB takes in packages over the break,
    and Mon Jan 4 if it doesn't.
  - Anything approved after Fri Dec 18 may not be placed until Mon Jan 4, so the plan has every order approved on
    Thursday.
  - Nobody knows yet whether the office places orders and takes in packages on Dec 21-23 and Dec 28-30. Sterling asks
    it first thing Thursday ([the line to send](#open-questions-short-enough-to-paste-into-slack)).
- **What the lag moved:**
  - **The cabinet rails:** from Mon Dec 21 to Tue Dec 22, when AutomationDirect's parts are in (Mon Dec 21 on
    Sterling's card).
  - **Bench work on the bought pieces:** SendCutSend's CNC pieces and OSH Cut's from Tue Dec 22 to Wed Dec 23, and
    SendCutSend's sheet pieces from Mon Dec 28 to Wed Dec 30.
  - **Dec 21 and Dec 28 now hold work that needs nothing new:** CB 154 prep and the safety paperwork the approvals
    need (Audrey). The Pi I/O node goes on Tue Dec 29 (Josh), when C2's Pi lands (Dec 30 at worst), and the laser
    check-in on Wed Dec 30, the laser's middle date.
  - **S1's frame:** from Mon Jan 4 to Tue Jan 5, when the 80/20 lengths are in. The gas panel moves up to Jan 4 in its
    place.
  - **101 CTB's Dec 21 session needs its stock on Sterling's card.** Placed by the office on Friday, McMaster's tubes
    land Mon Dec 21 at the earliest, too late for a 7:30 am start.
  - **First tracks don't move: about Thu Jan 14.** S1's optics stay on Fri Jan 8, and the approvals, the PC and the
    chilled water hold first tracks until about then anyway.
  - **First coupons move from about Tue Jan 26 to about Thu Feb 4.** The Zaber stages (M1d and M2, with C5's 48 V
    supply, about $6,000) are over the card's $3,500 limit, so they go on a requisition. It reaches Zaber about
    Thu Jan 14 (Mon Dec 28 at best), and the stages are in hand about Wed Jan 20 - Fri Jan 29. FT-1 waits for them.
- **If 350 EB takes in no packages from Dec 19 to Jan 3,** the cabinet rails wait until Mon Jan 4, and so do the
  bench work, the Pi I/O node and the laser check-in set for Dec 23-30 (OSH Cut's will-call pieces excepted). At the
  expected hours no later assembly step moves: first tracks still come about Thu Jan 14, and the Zaber stages still
  land Jan 20-29 ([scenarios](#scenarios)).
- **If the requisition takes 3 weeks to reach Zaber** (15 office days, not 10), it gets there about Fri Jan 22. The
  stages then land as late as Fri Feb 5, and first coupons slip to about mid-February.
- **Card candidates** ([`order-now.md` section 0a](order-now.md#0a-card-candidates)). The card is the only route that
  skips the office's queue. It takes up to $3,500 a transaction, and an order can't be split to fit:
  - SendCutSend's two CNC pieces ($627): in hand Tue Dec 22, against Wed Dec 23 through the office, or Mon Dec 28 if
    the office misses Friday's cut-off;
  - 101 CTB's stock: the session can only happen with the card;
  - AutomationDirect's order ($1,000): the cabinet rails' parts a day sooner;
  - the used one-offs and L9: each held a day sooner, with no eBay paperwork in the office's queue;
  - anything approved after Fri Dec 18: placed that day, not on Mon Jan 4.
  - Not the Zaber stages: they're over the limit, and BYU won't raise it.
  - Not Xometry's six pieces any more: on the Dec 17 re-quote their cheapest tier is in time through the office too,
    at the same price (in hand Tue Jan 5, or Mon Jan 4 on the card).
- **There is no shop until Wed Jan 6, so the 16 CNC pieces on the path to FT-1 split three ways**
  ([`out/cnc-compare.md`](out/cnc-compare.md)):
  - **SendCutSend: MK-09c and MK-09g, $627 at the Dec 16 live price.** On Sterling's card by 1 pm Mountain on Thursday
    (SendCutSend's 12:00 PM Pacific cut-off), they are in hand Tue Dec 22. Through ME Orders they are in hand
    Wed Dec 23 if the office places them by 1 pm Mountain on Friday, and Mon Dec 28 if it doesn't. They are S1's only
    CNC pieces loose enough (±.005″) for SendCutSend, which machines from the model alone. MK-09g's three M5 holes are
    tapped by hand at the bench.
  - **Xometry: MK-02a, MK-02b, MK-03, MK-04, MK-05 (10) and MK-07 on quote Q45-2968-7519, about $1,500, in hand
    Tue Jan 5 through ME Orders.** The run re-quoted them early on Dec 17 through the lab's Pi rig, with each piece's
    drawing. Each one's cheapest tier, economy, arrives Jan 4 by Xometry's own date for an order placed Thursday, so
    the office's Friday order has them Tue Jan 5, ahead of S2's Jan 6 and FT-0's Jan 7. On the card they land Mon Jan 4,
    which moves no assembly date. Economy is made outside the US, so allow for customs; made in the US (domestic
    economy), the six cost about $2,000 with the same date. Set MK-05's quantity to 10 before checkout: the quote ended
    at 1. Each piece is too tight for SendCutSend, and the shop couldn't finish it before assembly needs it.
  - **Made in 117 EB from Wed Jan 6: MK-22b, MK-10a, MK-10c, MK-06a, MK-03s, MK-19b, MK-21a and MK-15c.** That is about
    40 h, CAM and bench work included.
    - MK-22b's bore is cut to the collimator as measured.
    - Xometry has no Macor for MK-03s.
    - The shop finishes each of the others within 2 working days of the date assembly needs it. Buying one of them in
      time would cost $688 to about $2,500. MK-15c is the exception: Xometry's economy tier, $244, is the fallback
      if January's shop time runs short.
- **When each state's pieces are done.** This is at the expected hours, with Chris, Josh and Audrey, Jacob until Jan 5,
  and Ronnie from Jan 6:
  - S1: Wed Jan 6;
  - S2: Thu Jan 7;
  - FT-0: Thu Jan 7;
  - FT-1: Fri Jan 8.
- **Assembly:**
  - cabinet rails: Tue Dec 22;
  - the gas panel: Mon Jan 4;
  - S1's frame: Tue Jan 5;
  - the cabinet wiring: Tue Jan 5, with its last 1.5 h on Thu Jan 7;
  - S1's optics: Fri Jan 8;
  - S2's box and interlocks: Mon Jan 11;
  - FT-0 in the box: Tue Jan 12;
  - purge and heat: Wed Jan 13.
- **Earliest first tracks (FT-0): about Thu Jan 14. Earliest first coupons (FT-1): about Thu Feb 4.**
  - Before the shops closed, the published plan had Wed Jan 13 and Mon Jan 25. Before the ordering lag, it had Thu Jan 14
    and Tue Jan 26. (Scenario A re-runs the pre-closure plan with the lag and today's hours.)
  - Jan 14 is the earliest. S1's checks and S2's full power share Jan 11-13 with S2's box and FT-0, so at the
    expected hours Fri Jan 15 is more likely.
  - First tracks hold only if the LSO, EHS and Facilities clear their parts by about Jan 11-13. First coupons hold only
    if the Zaber requisition starts on Thursday. At the high end of the stages' lead, they come about Tue Feb 9. See
    the [critical path](#critical-path-to-first-tracks-and-first-coupons).
- **Buying costs about $2,000, the same on the card or through the office.** If every CNC piece were made in January
  instead:
  - S1's optics would wait until Mon Jan 11;
  - first tracks would slip about another working day, to about Fri Jan 15;
  - January's shop would need about 22 more hours of machine and bench time (plus about 19 h of CAM, which fits in the
    break).
- **101 CTB on Mon Dec 21, if TJ can open it as a favor.**
  - Josh runs it, if he holds MFGEN 220 or ME EN 382. 101 CTB's page allows no other way onto its manual machines
    ("No exceptions to this rule"), and Jacob's ME EN 372 isn't on it. Without Josh, skip the session: it moves no date.
  - Jacob rates each piece from its drawing and STEP file, and marks the tooling list, on Thursday afternoon.
  - Make MK-06a, the 304 stainless piston rod. SendCutSend can't make it, and Xometry would cost $688 to have it in
    time.
  - Then do MK-10a's lathe work as far as the day goes.
  - The session moves no assembly date, at the low, expected or high hours. It takes about 4 hours off January's first
    week (MK-06a's lathe and bench work; about 5 with MK-10a's lathe work), which is buffer if the shop runs long.
  - The [tooling and stock](#101-ctb-on-mon-dec-21-if-the-favor-session-happens) have to be in hand by Fri Dec 18,
    which only Sterling's card can do. Without it, skip the session.
- **The break goes to [work that needs no shop](#work-that-needs-no-shop):**
  - orders and receiving;
  - CAM and simulation for January;
  - the lab's printers;
  - bench work on the bought pieces;
  - the cabinet's rails (Dec 22) and its wiring;
  - the gas panel;
  - CB 154 prep and the safety paperwork, which need nothing new, then the Pi I/O node and the laser check-in as the
    Pi and the laser land;
  - the 80/20 frame, when it lands (about Jan 4-5).
- **Remote work:**
  - Brandon checks the order list and the buy-or-make table on Sat Dec 19 and the January CAM on Sun Dec 20, then each
    working day's video.
  - Ronnie and Chris review videos on Dec 21, 23 and 30, and Ronnie the gas panel's on Jan 5.
  - Audrey prepares remotely on Dec 19-20.
  - Jacob programs and checks the January pieces in Fusion 360 from Dec 23 to Jan 5.

## People

| Person | In person | Remote | In this plan | To confirm |
|---|---|---|---|---|
| Chris | Dec 17; Dec 18 until midday; back about Jan 4; classes from Jan 6 | reviews videos now and then | Dec 17-18: CAM with Jacob, fit-check prints, 117 EB bookings for Jan 6-15, the hand-off video. Jan 4-5: bench and assembly. From Jan 6: 117 EB and assembly | hours on Jan 4-5 and from Jan 6 |
| Josh | Dec 21-23, and Dec 28 on, outside BYU holidays; classes from Jan 6 | - | the 101 CTB session if it happens (he runs it), else the fit-check of the prints (Dec 21); bench work on the bought pieces; the cabinet; the Pi I/O node (Dec 29) and the laser check-in (Dec 30); the frame and the cabinet wiring (Jan 5); from Jan 6, 117 EB and assembly | Dec 17; TJ's answer about Dec 21; MFGEN 220 or ME EN 382 |
| Audrey | "a lot" from Sat Dec 19; classes from Jan 6 | yes | Dec 19-20: remote prep and the receiving checklist. Dec 21: CB 154 prep and the safety paperwork. Dec 21-23, Dec 28-30 and Jan 4: receiving, the paperwork (Dec 28) and bench work (Dec 30). Jan 5: cabinet wiring. From Jan 6: 117 EB and assembly | her days and hours; machine sign-offs |
| Brandon | - | from Dec 19: videos, drawings, CAM, the order list | the order list and the buy-or-make table (Dec 19), the January CAM (Dec 20), then each working day's video and the next shop day's programs | time of day for reviews |
| Ronnie | away until classes start; assumed in from Jan 6 | reviews videos | video reviews on Dec 21, 23 and 30, and Jan 5; from Jan 6, 117 EB and bench work (Jan 6-7), the cabinet wiring's last 1.5 h (Jan 7), and S2's box (Jan 11) | whether he's in from Jan 6, and his hours |
| Michael Keyes | works in 117 EB | - | word of any day 117 EB's lights are on over the break; Haas sign-offs from Jan 6 | - |
| Jacob | Thu Dec 17 afternoon; Fri Dec 18 and Mon Dec 21 any time; Tue Dec 22 11:30-2. From Jan 6 about 4 h a week (4 h a day at best), days not set | from Dec 22 to Jan 5 | signed off on all of 117 EB's machines; CAM in Fusion 360; volunteers. Dec 17: the 101 CTB rating, the 117 EB read-off, CAM. Dec 18: CAM; 101 CTB's stock and kit, if the session is on. Dec 21: the fit-check of the prints. Dec 22: the January stock check and his hand-off. Remote, in Fusion 360: Haas programs and checks (by Dec 29), the ST-25Y programs (by Jan 4), MK-22b's bore (from Dec 30), the Jan 6-8 run sheet (Jan 4). From Jan 6: only in the scenarios | his rating of the 101 CTB pieces; how he'd make MK-03s; his day and hours from Jan 6 |
| Carl, Gage | unknown | unknown | the open slot in the "+ one more" scenario | availability |
| Sterling | - | - | Thu Dec 17: the line to the ME office, the Zaber requisition, the card orders (SendCutSend by 1 pm Mountain) and everything else through ME Orders, Xometry's quote included; approvals | the ME office's answer |

Audrey is the plan's third person: with Chris and Josh alone at the expected hours, S1's optics wait until Thu Jan 14
and S2's box isn't done by Jan 15, so first tracks slip past the plan's window. Jacob moves no date in the model: his
in-person days come before the parts land, and the plan doesn't count him from Jan 6 until he names his days. His value
is the machinist's work on the programs, which the hours assume. The open slot stays for whichever of Carl or Gage can come
in.

## Jacob, Dec 17 - Jan 5

Jacob (issue 455, Dec 17) has run CNC machines, written toolpaths and done manual machining. He is signed off on all of
117 EB's machines, programs in Fusion 360, and volunteers. He is in on Thu Dec 17 in the afternoon, Fri Dec 18 and
Mon Dec 21 any time, and Tue Dec 22 from 11:30 am to 2 pm, then works remotely until Jan 5. These are his sessions in
the plan.

| When | Where | Task |
|---|---|---|
| Thu Dec 17, afternoon | desk | **101 CTB rating.** Rate each piece in the [101 CTB table](#101-ctb-on-mon-dec-21-if-the-favor-session-happens) from its drawing and STEP file: sure, probably, or not in a day, with your own hours. Mark the tooling list: what 101 CTB or 117 EB can lend, what Sterling buys on the card that day, and what to drop. Josh runs the session |
| Thu Dec 17, before 5 pm | 117 EB, on its last open day | **Read-off,** with the lab assistant's OK. Write down the DM-1's and VF-4's holders (CT40, per Michael Keyes) and the tools the lab stocks, and the ST-25Y's turret stations, live-tool holders, jaws and control version. Also note whether the lab has soft jaws for thin tube, which Fusion 360 posts it uses for the three Haas machines, and whether the collet lathe takes MK-03s's 5/16 in. Macor rod. The programs and set-up sheets have to match these, and the repo only has the makers' published figures |
| Thu Dec 17 - Fri Dec 18 | desk, with Chris | **The January CAM.** In the generated plan, MK-10c, MK-06a, MK-03s, MK-15c and MK-12 are his. Settle with Chris before he leaves at midday on Dec 18: Fusion 360, with 117 EB's Haas posts |
| Fri Dec 18 | CB 154 | **101 CTB prep,** only if the session is on (Josh is away Dec 18-20). Receive its stock and tooling; mic MK-06a's tube (0.497-0.501 in.); print MK-10a's two Ø88.8 end plugs on the lab's H2D; pack the kit for Josh |
| Mon Dec 21 | CB 154 | **Fit-check.** Fit the Dec 17 prints together and against their drawings (with Josh, if he isn't at 101 CTB), and log what to change before January's metal |
| Tue Dec 22, 11:30-2 | CB 154 | **January stock check,** if McMaster's stock has landed (Audrey checks it in otherwise). Check alloy, size and length against each set-up sheet, mark the blanks, and stage each piece's stock with its printed set-up sheet. Then **the hand-off** by 2 pm: commit the CAM and notes, and list on issue 455 what is left |
| By Tue Dec 29 | remote | **Haas programs and checks** for January's mill setups on the DM-1 and VF-4: MK-22b, MK-10a's mill work, MK-10c, MK-15c, MK-19b, MK-21a and the box (E1). Program each in Fusion 360 from its STEP file and post it with 117 EB's Haas posts, in place of the repo's FreeCAD `linuxcnc` posts. Put G54 at each set-up sheet's stock corner, and number the tools as 117 EB loads them. Simulate each, check each set-up sheet's holding, stock, tools and stick-out, and commit the posted programs and Fusion's set-up sheets beside the old ones |
| By Mon Jan 4 | remote | **The ST-25Y programs,** which don't exist yet, for MK-06a, MK-10a, MK-19b and MK-21a, in Fusion 360. That covers the turned and live-tool operations, the turret's tool list, and how each thin wall is held (MK-06a's 0.89 mm; MK-10a's 3.18 mm on its end plugs). Simulate each |
| From Wed Dec 30 | remote | **MK-22b's bore.** Once Josh has measured the collimator at the laser check-in, set the bore to the measured diameter + 0.10, then re-post and simulate it. MK-22b is S1's last piece, cut on Jan 6, so this is on the critical path |
| Mon Jan 4 | remote | **The Jan 6-8 run sheet:** each Haas machine's setups in order, the tools to load, the stock cut list and the questions for the lab assistant. Flag any session whose hours look wrong. Brandon reviews it on Jan 5 |

- **Where the programs are.** The repo's are FreeCAD CAM posted for LinuxCNC: [`../fab/gcode/`](../fab/gcode/), written
  by [`../fab/cam.py`](../fab/cam.py). Their set-up sheets are in [`../fab/out/setup-sheets.md`](../fab/out/setup-sheets.md),
  generated and not yet checked by a machinist. Jacob programs in Fusion 360. Each piece's STEP file is in
  [`../fab/out/xometry/step/current/`](../fab/out/xometry/step/current/) (the design merged at `7f43d8c9`), else
  [`../flat/out/step-machined/`](../flat/out/step-machined/), and its drawing, which governs, in
  [`../fab/drawings/`](../fab/drawings/). Each posted program and its set-up sheet go in the repo beside the old ones.
- **No extra hours.** The plan's CAM allowance covers this work: 14 h for the pieces kept for January (7-20 h). The
  remote days are where it lands if Dec 17-18 runs short.
- **MK-03s is Macor.** Michael Keyes says the ST-25Y's jaws would crush it, but the plan still has it on the ST-25Y on
  Thu Jan 7 (1.5 h) until Jacob says how he'd make it by hand.
  - **The files:** [drawing](../fab/drawings/MK-03s.pdf) and [STEP](../flat/out/step-machined/MK-03s.step).
  - **The piece:** four standoffs that hold FT-0's heated well block (MK-03, about 200 °C) up off the deck, each on an
    M3 304 screw from below. Each is Ø7.94 (the 5/16 in. rod as bought: McMaster 8489K75, `parts.csv` H4) x 12.70
    +-0.02 long, with a Ø3.4 hole through, and the four have to match within 0.01 so the block sits level.
  - **The fab plan's steps:** part off at 13.2, face both ends to length, and drill 3.4 through, with carbide, a slow
    feed (0.02 mm/rev, pecking) and coolant to keep the dust wet. `route.py`'s other way is a diamond saw and a drill
    press.
  - **Questions for Jacob:** does 117 EB's collet lathe (it takes stock under 1 in.) hold the rod without crushing it?
    Would the lab allow Macor on it? Would you lap the four together to length?
  - **The same question comes back later:** MK-24s, the T3 block's Macor standoffs (FT-1T3), is made the same way.

### What Jacob's hours from Jan 6 would change

Jacob expects about 4 h a week from Jan 6, and 4 h a day at best. The plan runs both, with his weekly block early in the
week (Wednesdays, so Jan 6, 117 EB's first day) or late (Fridays), because the day matters as much as the hours. The
comparison is with the plan, which leaves him out from Jan 6. These are the
[scenario rows](#scenarios) "with Jacob in from Jan 6".

| From Jan 6 | Expected hours, through Jan 15 | High hours, through Jan 15 | First tracks and first coupons |
|---|---|---|---|
| None (the plan) | FT-1's pieces done Fri Jan 8; FT-0's purge and heat Wed Jan 13 | FT-1's pieces Mon Jan 11; S2's box Thu Jan 14; FT-0 in the box Fri Jan 15; purge and heat after Jan 15 | about Thu Jan 14 (Fri Jan 15 more likely), and about Thu Feb 4 |
| 4 h a week, on Wednesdays | FT-1's pieces Thu Jan 7, a day sooner | S2's box Wed Jan 13; FT-0 in the box Thu Jan 14; purge and heat Fri Jan 15 | no change |
| 4 h a week, on Fridays | no change | no change | no change |
| 4 h a day | FT-1's pieces Thu Jan 7, a day sooner | FT-1's pieces Fri Jan 8; S1's optics Mon Jan 11; S2's box Tue Jan 12; FT-0 in the box Wed Jan 13; purge and heat Thu Jan 14 | no change |

- **Neither moves first tracks or first coupons.** First tracks wait on the LSO, EHS, Facilities and a PC (about
  Jan 14-15), and first coupons on the Zaber stages (about Feb 4). Through Jan 15, his hours are insurance for the high
  case. At 4 h a day they bring FT-0's purge and heat back inside the window, and a Wednesday block nearly does.
- **Where his hours count is after Jan 15.** FT-1T3, the T3 bed (21 pieces), and FT-1V, the cube (14 pieces), still
  need about 136 h of machine, CAM and bench time: 72 h at the low hours, 205 h at the high ones. About 60 h of that is
  on the Haas machines (`route.py`'s recommended mix). The T3 bed is 73 h of it (40-113 h): 14 h on the ST-25Y, 15 h on
  the DM-1, 1 h on the router, 14 h at the bench and 29 h of CAM. Its block's wire EDM takes 6-16 working days out and
  back, so the block goes first.
  - **At 4 h a day,** he gives about 84 h from Jan 6 to first coupons, about Thu Feb 4 (21 working days, MLK Day out).
    The plan's work through Jan 15 doesn't need him, so most of that could go to the T3 bed: about all of it at the
    expected hours. He could own its machining while the others assemble and run FT-0 and FT-1.
  - **At 4 h a week,** he gives about 16-20 h by Feb 4: one slice, such as the T3 bed's ST-25Y pieces (14 h), or the
    Macor standoffs (MK-03s, then MK-24s) and the tight bores, or the programs. Chris, Josh, Audrey and Ronnie make the
    rest while they also assemble and run FT-0 and FT-1.
- **Either way, the machinist's work is what the plan lacks most:** the programs, the setups and the tight pieces
  (MK-22b's bore, MK-19b's and MK-21a's ±.0005″ bores, the Macor standoffs). Four hours a week on those is worth more
  than the same hours on bench work anyone can do.

## Labs and supervision

- **117 EB, the ME prototyping lab:** the Haas ST-25Y, DM-1 and VF-4, and the ShopSabre router.
  - It is closed to us from Dec 18 to Jan 5 ([above](#lab-access-over-the-break-as-of-wed-dec-16-2026)). From Wed Jan 6
    it keeps semester hours: Mon-Fri 8:15-5, closed Tue 10:30-noon.
  - After hours, access is by permission from the lab's supervisor or Dave Laws.
  - The plan caps each machine at 7 h a day (5.5 h on Tuesdays) and runs one person per machine. A 117 EB lab
    assistant runs or signs off each Haas session.
  - In the plan the three Haas machines run on Jan 6, 7 and 8. Chris books Jan 6-15 on Dec 17, to leave room for the
    high hours.
- **101 CTB machining lab:**
  - In term, book at least 2 h ahead. A TA lets you in, one person per project, and a staff member has to meet us
    there. Its manual machines need MFGEN 220 or ME EN 382. Its page (read through the lab Pi at 06:29 UTC on Dec 17)
    says: "In order to use the Manual Machining Equipment during Open Hours, you must have completed, or be enrolled
    in, MFGEN 220 or ME EN 382. No exceptions to this rule."
  - Over the break it is possible only on Mon Dec 21 (building open 7:30-3:30), only as a personal favor, and only
    with our own tooling.
- **CB 154 (the build's lab): receiving, bench work, wiring and assembly.** No laser and no powder before the
  approvals, so nothing beyond the lab's own rules. Two questions below are still open: whether the building is open to
  us on the break's working days, and whether the ME office takes in packages at 350 EB on Dec 21-23 and Dec 28-30.
- **Lab printers:** prints run unattended. Read each printer's nozzle diameters before sending.

## The schedule, one line a day

These are the expected hours in scenario C:

- no shop from Dec 18 to Jan 5;
- 117 EB at semester hours from Jan 6;
- the CNC pieces bought as `out/cnc-compare.md` says;
- every order approved Thu Dec 17, with BYU's ordering lag, and 350 EB taking in packages on the break's working days;
- Chris, Josh and Audrey; Jacob in person on his hours until Dec 22 and remote to Jan 5; Ronnie from Jan 6.

This is a copy of [`out/break-summary.md`](out/break-summary.md). [`out/break-days.md`](out/break-days.md) splits each
day into sessions, with the low, expected and high hours and the supervision. The 101 CTB session shows on Dec 21 as an
option: if it happens, Josh is there all day, and Jacob does the fit-check of the prints. The scenario table shows that
this moves no assembly date.

<!-- summary:start (break_plan.py fills this in) -->
| Date | In person | 117 EB machines (pieces, expected h) | Bench, prints and assembly | Remote and desk |
|---|---|---|---|---|
| Thu Dec 17 | Chris, Jacob | - | H2D prints MK-18a; bench: MK-18a (Chris); 117 EB read-off (Jacob); fit-check prints (Chris) | CAM MK-22b, MK-10a, MK-10c (Chris); CAM MK-10c (Jacob); orders (Sterling); bookings (Chris); 101 CTB rating (Jacob) |
| Fri Dec 18 | Chris, Jacob | - | H2D prints MK-17b, MK-20a, MK-20c; bench: MK-17b, MK-20a, MK-20c (Jacob); hand-off (Chris); 101 CTB prep (Jacob) | CAM MK-10c, MK-06a (Chris); CAM MK-06a, MK-03s, MK-15c, MK-12 (Jacob) |
| Sat Dec 19 | - | - | - | review (remote) (Brandon); prep (remote) (Audrey) |
| Sun Dec 20 | - | - | - | CAM review (remote) (Brandon); prep (remote) (Audrey) |
| Mon Dec 21 | Josh, Audrey, Jacob | - | 101 CTB favor session (Josh (if 101 CTB agrees)); fit-check of the printed copies (Jacob, Josh); CB 154 prep (Audrey); receiving (Audrey) | video review (remote) (Ronnie, Chris); safety paperwork (Audrey) |
| Tue Dec 22 | Josh, Audrey, Jacob | - | **assembly: cabinet rails** (Josh); January stock check (Jacob); receiving (Audrey) | hand-off (Jacob); video and CAM review (remote) (Brandon) |
| Wed Dec 23 | Josh, Audrey | - | bench: MK-01, MK-09a, MK-09c, MK-09d, MK-09f, MK-09g, MK-02c, MK-02e, MK-12, MK-15a (Josh); receiving (Audrey) | video review (remote) (Ronnie, Chris); Haas programs and checks (remote) (Jacob); video and CAM review (remote) (Brandon) |
| Thu Dec 24 | BYU holiday | | | |
| Fri Dec 25 | BYU holiday | | | |
| Mon Dec 28 | Audrey | - | receiving (Audrey) | safety paperwork (Audrey); ST-25Y programs (remote) (Jacob); video and CAM review (remote) (Brandon) |
| Tue Dec 29 | Josh, Audrey | - | Pi I/O node bring-up (Josh); receiving (Audrey) | video and CAM review (remote) (Brandon) |
| Wed Dec 30 | Josh, Audrey | - | bench: MK-16, MK-15b (Audrey); bench: MK-09e, MK-18b, MK-22a, MK-02d, MK-11a, MK-11b, MK-16 (Josh); laser check-in (Josh); receiving (Audrey) | video review (remote) (Ronnie, Chris); MK-22b's bore (remote) (Jacob); video and CAM review (remote) (Brandon) |
| Thu Dec 31 | BYU holiday | | | |
| Fri Jan 1 | BYU holiday | | | |
| Mon Jan 4 | Chris, Audrey | - | **assembly: gas panel** (Chris); receiving (Audrey) | Jan 6-8 run sheet (remote) (Jacob); video and CAM review (remote) (Brandon) |
| Tue Jan 5 | Chris, Josh, Audrey | - | bench: MK-02a, MK-02b, MK-04, MK-03, MK-05, MK-07 (Chris); **assembly: S1 frame** (Chris, Josh); **assembly: cabinet wiring** (Josh, Audrey); receiving (Josh) | video review (remote) (Ronnie); video and CAM review (remote) (Brandon) |
| Wed Jan 6 | Chris, Josh, Audrey, Ronnie | ST-25Y MK-06a, MK-10a (3.7 h, Chris, Josh, Ronnie); DM-1 MK-22b (2.6 h, Chris); VF-4 E1 box, MK-10a, MK-10c (7.0 h, Audrey, Josh) | bench: MK-22b (Chris); bench: MK-10a, E1 box (Audrey); bench: E1 box (Ronnie) | video and CAM review (remote) (Brandon) |
| Thu Jan 7 | Chris, Josh, Audrey, Ronnie | ST-25Y MK-03s, MK-06a, MK-19b, MK-21a (4.1 h, Chris, Josh); VF-4 MK-10c, MK-19b, MK-21a (4.5 h, Audrey, Chris, Josh); DM-1 MK-15c (2.4 h, Ronnie) | bench: MK-10c (Chris); bench: MK-06a, MK-03s, MK-19b, MK-21a (Audrey); bench: MK-21a (Ronnie); **assembly: cabinet wiring** (Ronnie) | video and CAM review (remote) (Brandon) |
| Fri Jan 8 | Chris, Josh, Audrey | DM-1 MK-15c (1.1 h, Audrey) | bench: MK-15c (Audrey); **assembly: S1 optics** (Chris, Josh, Audrey) | video and CAM review (remote) (Brandon) |
| Mon Jan 11 | Chris, Josh, Audrey, Ronnie | - | **assembly: S2 box and interlocks** (Chris, Josh, Audrey, Ronnie) | video and CAM review (remote) (Brandon) |
| Tue Jan 12 | Chris, Josh, Audrey | - | **assembly: FT-0 in the box** (Chris, Josh, Audrey) | video and CAM review (remote) (Brandon) |
| Wed Jan 13 | Chris, Josh | - | **assembly: FT-0 purge and heat** (Chris, Josh) | video and CAM review (remote) (Brandon) |
| Thu Jan 14 | - | - | - | video and CAM review (remote) (Brandon) |
| Fri Jan 15 | - | - | - | video and CAM review (remote) (Brandon) |
<!-- summary:end -->

How the plan is filled ([`break_plan.py`](break_plan.py)):

- **Shop work only when a shop is open:** 117 EB from Jan 6, and none before.
  - The pieces go in [`out/queue.md`](out/queue.md)'s order, S1 first.
  - A piece's CAM comes before its first machine step, and its bench step after its last.
- **Bought pieces become bench work on the day they arrive.** That means deburring and checking each one against its
  drawing, and tapping MK-09g's holes by hand: 0.25 h a piece, plus 0.1 h a hole.
- **Then assembly,** in the time that is left, once its parts are in and its state's pieces are done. A part counts as
  in on its middle in-hand date in [`out/order-now.csv`](out/order-now.csv): approved Dec 17, placed by the ME office
  (Fri Dec 18 for most), then the middle of today's lead time, counted in BYU working days.
- **Then FT-1's pieces,** in what is left after that.
- **Hours:** 7 h a day on the break's working days for whoever is in, and 4 h a day each from Jan 6, around classes.
  Remote days (Jacob's, Dec 23 - Jan 5) carry desk work only, never bench or assembly.
- **Arrivals,** through ME Orders unless marked:
  - The McMaster stock arrives Tue Dec 22. MK-06a's and MK-10a's tubes arrive Fri Dec 18 only if they go on Sterling's
    card on Thursday, for the 101 CTB session.
  - The OSH Cut pieces are ready Wed Dec 23 (will-call in Spanish Fork). The SendCutSend CNC pieces arrive Wed Dec 23,
    and the SendCutSend sheet pieces Wed Dec 30.
  - The six Xometry pieces arrive Tue Jan 5: Xometry's own date, Jan 4 for an order placed Thursday, plus the office's day.
  - The cabinet's DIN-rail parts from AutomationDirect arrive Tue Dec 22. The box (E1) is assumed in on Jan 4 (Jan 7 at
    worst), because its page gives no lead time.
  - The 80/20 lengths arrive about Jan 4-5. The laser (L1, on the card) arrives about Wed Dec 30, through BYU's freight
    dock at the ELLB.
  - In the "350 EB closed" scenario, everything due between Dec 19 and Jan 3 arrives Mon Jan 4 instead, except OSH
    Cut's pieces: their will-call in Spanish Fork stays Wed Dec 23.
- **Left out:** the pieces waiting on a decision (MK-08a-e on the feed piston, issue 422; MK-15d on MON5), and FT-1T3's
  and FT-1V's pieces.

## Work that needs no shop

| Work | Who | When | Notes |
|---|---|---|---|
| Place the orders | Sterling | Thu Dec 17 | in [`order-now.md` section 0](order-now.md#0-thursday-morning-dec-17-in-this-order)'s order: the line to the ME office; the Zaber requisition; on the card, SendCutSend's two CNC pieces by 1 pm Mountain, the used one-offs and L9, and 101 CTB's stock if that session happens; everything else through ME Orders, which places it Friday, Xometry's six pieces (quote Q45-2968-7519) included |
| Check the order list and the buy-or-make table | Brandon | Sat Dec 19 | against `parts.csv` and the vendor pages; comments on issue 455 |
| Receiving checklist | Audrey | Dec 19-20 (remote) | what to measure on each bought piece, from its drawing |
| CB 154 prep | Audrey | Mon Dec 21 | clear and measure the bench area; mark S1's footprint and the cabinet's place; check the outlets, the network drop and where the chilled-water tap is; set up a receiving shelf with bins labeled by `parts.csv` id. Needs nothing new |
| Safety paperwork | Audrey, with Brandon's review | Mon Dec 21 and Mon Dec 28 (desk) | drafts of the laser SOP and the authorized-user list (S11) for the LSO, then the powder-handling notes for EHS's review. The LSO's word and EHS's review gate first tracks |
| Receive and check each delivery | Audrey (Josh on Jan 5) | each working day 350 EB may take in packages: Dec 21-23, Dec 28-30, Jan 4-5 | pick up at 350 EB, and freight over 70 lb (the laser, the bench) at the ELLB freight dock; photos and a POV video of each. Unbox each used one-off (L1, L3, L4, L5b, G5) the day it lands, and check it while it can still be returned |
| CAM and simulation for the pieces kept for January | Chris and Jacob (Dec 17-18), then Jacob remotely in Fusion 360 (Haas programs by Dec 29, the ST-25Y programs by Jan 4, MK-22b's bore from Dec 30); Brandon reviews (Dec 20, then before each shop day) | by Tue Jan 5 | simulate in CAMotics or NC Viewer. The set-up sheets are in [`../fab/out/setup-sheets.md`](../fab/out/setup-sheets.md). Every January program should be proven in simulation before Jan 6 |
| Fit-check prints | Chris | Thu Dec 17 on 117 EB's printers (its last open day), then the lab's H2D | window stack MK-02a/d/e, beam-tube half-shells MK-10a, T3 block and heater plate MK-24/25, T3 nozzle and collector MK-27a/c. If 101 CTB happens, also two Ø88.8 end plugs for MK-10a (Jacob, Dec 18) |
| 101 CTB rating, and 117 EB read-off | Jacob | Thu Dec 17, afternoon (117 EB closes at 5 pm) | a machinist's rating of the 101 CTB pieces and tooling before the card orders; the Haas holders, turret, jaws, control and Fusion 360 posts, written down while 117 EB is still open |
| Fit the prints together | Jacob, with Josh if he isn't at 101 CTB | Mon Dec 21 | the Dec 17 prints against each other and their drawings; log what to change before January's metal. Needs nothing new |
| January stock check | Jacob (Audrey if the stock isn't in by 2 pm on Dec 22) | Tue Dec 22, 11:30-2 | McMaster's stock against each set-up sheet; mark the blanks; stage each piece's stock with its set-up sheet for Jan 6 |
| Jan 6-8 run sheet | Jacob, with Brandon's review | Mon Jan 4 (remote) | each Haas machine's setups in order, the tools to load, the stock cut list and the questions for the lab assistant |
| Bench work on the bought pieces | Josh, Audrey and Chris | Wed Dec 23 (SendCutSend CNC and OSH Cut), Wed Dec 30 (SendCutSend sheet), Tue Jan 5 (Xometry) | deburr and check each piece, and tap MK-09g's three M5 holes by hand |
| Cabinet: DIN rails cut and loaded, labeled and pre-wired | Josh | Tue Dec 22 | AutomationDirect's rail parts (C6), in on Dec 22 through ME Orders (Dec 21 on the card). This needs no enclosure, laser or frame |
| Pi I/O node bring-up | Josh | Tue Dec 29 | flash the Pi 5's card and install the control software; test the MCC HATs on the bench as they land (C3's HATs about Dec 23, C2's Pi about Dec 29; C3's opto input board, about Jan 5, can wait for the cabinet). No cabinet needed |
| Laser check-in | Josh | Wed Dec 30 (the laser's middle date), or the day it lands | unbox the laser (L1: Dec 28 - Jan 5, through the ELLB freight dock), photograph its label, and measure the collimator for MK-22b's bore. No power |
| Cabinet: enclosure, supplies, relays and the Pi I/O node (C2-C6, C6b) | Josh and Audrey, then Ronnie | Tue Jan 5, with the last 1.5 h on Thu Jan 7 | once its parts are in: C5's 24 V supply about Jan 4 and the 80/20 table (C6b) about Jan 5. C5's 48 V supply rides on the Zaber requisition (Jan 20-29), and only the stages need it. C3's opto input board (eletechsup, "6-10 days") lands about Jan 5, Jan 7 at worst; its inputs can be wired on S2's day |
| Gas panel (G1, G3, G7, G10, G10d) | Chris | Mon Jan 4 | G7's valves and G10's hardware have no part chosen yet, so they are assumed in by Jan 4 (Jan 7 at worst). Choosing them on Dec 17, from McMaster, would put them in about Dec 22 and move the panel into the break. No argon until FT-0 |
| 80/20 frame and bench (B1, B2) | Chris and Josh | Tue Jan 5 | the lengths are ordered cut only, so tap their ends by hand at the bench. The bench (B1) lands about Jan 4, through the ELLB freight dock, and the lengths about Jan 5 |
| Reviewing the build videos | Brandon (each working day), Ronnie and Chris (Dec 21, 23 and 30), Ronnie (Jan 5) | within a day | comments on issue 455 |

## Orders: what this schedule needs, and when

The full list is [`order-now.md`](order-now.md). Its [section 0](order-now.md#0-thursday-morning-dec-17-in-this-order)
gives Thursday morning's order of work, and its [section 0a](order-now.md#0a-card-candidates) the card candidates. For
this schedule:

- **Thu Dec 17, first thing (Sterling):**
  - the line to the ME office about its break staffing and Thursday's and Friday's order cut-off (it's under
    [Sterling's questions](#open-questions-short-enough-to-paste-into-slack));
  - the Zaber requisition (M1d, M2 and C5's 48 V supply, about $6,000), the slowest order to place. It reaches Zaber
    about Thu Jan 14 (Mon Dec 28 at best, Fri Jan 22 if it takes 3 weeks), and FT-1's first coupons wait for it.
- **Thu Dec 17, on Sterling's card:**
  - **SendCutSend CNC, by 1 pm Mountain (12:00 PM Pacific):** MK-09c (4 pieces) and MK-09g (2 pieces), $627.36, in
    hand Tue Dec 22 ([`order-now.md` section 5b](order-now.md#5b-cnc-pieces-bought-outside-follow-up-of-dec-16-no-shop-access-dec-18---jan-5)).
  - The used one-offs (L1, L3, L4, L5b, G5) and L9, each its own order under the limit.
  - Only if the 101 CTB session happens: MK-06a's and MK-10a's tubes from McMaster, and whatever of the
    [tooling below](#101-ctb-on-mon-dec-21-if-the-favor-session-happens) can't be borrowed, for Fri Dec 18.
- **Thu Dec 17, through ME Orders** (the office places them Fri Dec 18):
  - everything else in "order now" and "order soon": 74 rows, about $27,500;
  - the outside-cut pieces at OSH Cut and SendCutSend (section 5): OSH Cut's ready about Wed Dec 23 (Mon Dec 28 at
    worst), SendCutSend's in hand about Wed Dec 30 (Mon Jan 4 at worst);
  - **Xometry's six pieces on quote Q45-2968-7519** (MK-02a, MK-02b, MK-03, MK-04, MK-05 and MK-07), about $1,500 on
    the economy tier, in hand Tue Jan 5 (Mon Jan 4 on the card). Set MK-05's quantity to 10 before checkout. Section 5b
    gives each piece's price and date;
  - the shop stock from McMaster (section 6), only for the pieces kept for January, in hand Tue Dec 22;
  - the cabinet's DIN-rail parts from AutomationDirect (C6), in hand Tue Dec 22;
  - the 80/20 lengths, cut only, in hand about Jan 4-5.
- **If the card isn't used,** SendCutSend's two CNC pieces go through ME Orders too. They then land Wed Dec 23 if the
  office places them by 1 pm Mountain on Friday (Mon Dec 28 if not). The day plan uses these dates.
- **These may not be in hand by Jan 6:**
  - the Zaber stages (above), about Jan 20-29;
  - G10b, the cylinder stand. S22's wall brackets stand in until it comes;
  - MON1, the HQ camera (about Jan 7-11), and MON2's LED;
  - M1e's cordset;
  - S1's IDEC FB3W-413Z box, which takes 27 weeks from the factory. Any in-stock 4-hole box for 22 mm operators takes
    the same switches, and the plan assumes one by Jan 4. The tower light ships in about 15 days. It is needed for full
    power, not for proving the interlocks;
  - MON4's XY mount and SM1T2, 3-4 weeks from Thorlabs' overseas stock. S1's optics go together without the coaxial
    branch, and MON4 is fitted after S1's checks;
  - G1b, the argon regulator, about Jan 6-11, well before FT-1 can use it;
  - a new PC (C1), if the lab has no spare: Mon Jan 11 through ME Orders, Fri Jan 8 on the card.
- **No date given:** L8b's window and L9's dump. The in-stock fallbacks are in `order-now.md` section 1a.

## Critical path to first tracks and first coupons

Inside the team's control, the path now runs:

1. Thursday's orders: the Zaber requisition first, then the card orders (SendCutSend by 1 pm Mountain), then ME
   Orders;
2. 117 EB's first day, Jan 6: S1's last piece, MK-22b, bored to the collimator measured over the break;
3. S1's optics (Fri Jan 8);
4. S1's checks, which need the PC;
5. S2 at full power;
6. for FT-1, the Zaber stages.

Outside the team's control are the LSO's registration and SOP, the 208/240 V circuit, the chilled-water tie-in, EHS's
review, and now the ME office's queue over the break. [`../flat/README.md`](../flat/README.md) found that the critical
path runs from the LSO registration and SOP through S1, S2 and FT-0 to FT-1's powder layers. At its shortest that is 14
working days.

The in-hand dates are through ME Orders unless marked. The date in brackets is the one if 350 EB takes in no packages
from Dec 19 to Jan 3.

| Step | Earliest | Waits on |
|---|---|---|
| Orders approved | Thu Dec 17 | Sterling. The ME office places most of them Fri Dec 18 (ask it Thursday morning about break staffing and the cut-off). SendCutSend's cut-off is 12:00 PM Pacific (1 pm Mountain) |
| Zaber requisition reaches Zaber | about Thu Jan 14 (Mon Dec 28 at best) | the ME office and BYU Purchasing: over $3,500, so a PO; past the $5,000 at which Purchasing recommends bids; Zaber may need setting up as a vendor |
| Cabinet rails on the bench | Tue Dec 22 (Mon Dec 21 on the card) [Mon Jan 4] | AutomationDirect's rail parts (C6) |
| SendCutSend CNC and OSH Cut pieces in, then bench work | Wed Dec 23 (SendCutSend Tue Dec 22 on the card) [SendCutSend's Mon Jan 4; OSH Cut's will-call stays Wed Dec 23] | the Dec 17 orders; SendCutSend's land Mon Dec 28 if the office misses Friday's cut-off |
| 80/20 frame lengths in | about Tue Jan 5 (Dec 29 to Jan 7) | ordered cut only on Dec 17, placed Dec 18 |
| Gas panel | Mon Jan 4 [the same] | G7 and G10 (no part chosen yet, assumed in Jan 4, Jan 7 at worst) |
| S1: bench, frame and fiber mast | Tue Jan 5 | the frame lengths and the bench (B1, about Jan 4) |
| Cabinet wired | Thu Jan 7 (all but 1.5 h on Tue Jan 5) | C5's 24 V supply about Jan 4, and the 80/20 table (C6b) and C3's opto input board about Jan 5 (the board Jan 7 at worst; S2's interlocks need it Jan 11). C5's 48 V supply comes with the Zaber requisition, and only the stages need it |
| Xometry pieces in | Tue Jan 5 (Mon Jan 4 on the card) | quote Q45-2968-7519, approved Dec 17: economy, made outside the US, so allow for customs. Xometry's own date is Jan 4 for an order placed Thursday |
| S1's last shop piece (MK-22b) | Wed Jan 6 | 117 EB's first day; the collimator, which comes with the laser (L1, on the card: about Wed Dec 30 through the ELLB freight dock, Tue Jan 5 at worst); the bore in its program, which Jacob sets remotely once Josh has measured the collimator |
| S1: laser, head and optics on the bench | Fri Jan 8 | MK-22b; the laser, head, lens and card; the cabinet |
| S1: guide-laser and scanner checks (2 days) | Mon-Tue Jan 11-12 | **a PC with a free PCIe slot (C1: a spare in the lab, or a new one, Mon Jan 11 through ME Orders or Fri Jan 8 on the card); the LSO's word on guide-laser work** |
| S2: box fitted, interlocks wired and proven | Mon Jan 11 | the box (E1: no date shown, assumed Jan 4, Jan 7 at worst; cut on the VF-4 Jan 6); MK-10a and MK-10c (Jan 7); an in-stock 4-hole box in place of IDEC's FB3W-413Z (27 weeks) |
| S2: full power into the dump | about Wed Jan 13 | **the LSO's registration and SOP; the 208/240 V circuit; the chilled-water loop (L10w)**; the PATLITE tower light (about 15 days). L10w takes 12-13 business days from its order, so about Tue Jan 12 if approved Dec 17. If Facilities answers after Fri Dec 18, only the card places it before Jan 4. With the in-stock ASCO 8210G002 in place of the Bürkert valve it takes days, if the tap gives 0.5 bar or more ([`../cooling/README.md`](../cooling/README.md)) |
| FT-0: in the box, then purge and heat | Tue Jan 12 and Wed Jan 13 | S2's box; FT-0's pieces (Thu Jan 7; MK-03, MK-04, MK-05 and MK-07 from Xometry); argon (G2, a call); the O2 analyzer (G5) |
| **FT-0: first tracks** | **about Thu Jan 14** | S2 at full power; **EHS's review of the aluminum powder work** |
| Zaber stages in hand | about Tue Jan 26 (Wed Jan 20 - Fri Jan 29; Fri Feb 5 if the requisition takes 3 weeks) | the requisition, then Zaber's 3-10 business days with customs. 350 EB's break closure doesn't move it |
| FT-1: upgrade, re-commission, powder layers (3 days), coupons (2 days) | **about Thu Feb 4** for first coupons (Tue Feb 9 at the high end; about mid-February if the requisition takes 3 weeks) | about 7 working days after the stages land; FT-1's pieces (Fri Jan 8); MLK Day (Jan 18) is a BYU holiday |

- **These are the earliest dates.** The plan doesn't place S1's checks (about 14 h) or S2 at full power (about 7 h),
  because each waits on a gate. On Jan 11-12, S2's box and FT-0 leave about 8 person-hours free, so at the expected
  hours the checks run into Wed Jan 13, full power into Thu Jan 14, and first tracks come about Fri Jan 15.
- **Slack.** The Xometry pieces, due Tue Jan 5, lead S2's box (Jan 11) by three working days and FT-0 in the box
  (Jan 12) by four. S1's optics on Jan 8 lead the PC and the LSO by a working day. FT-1's pieces (Jan 8) lead the
  stages by about two weeks.
- **What moves first tracks:**
  - the PC and the LSO's word on guide-laser work (each day they slip past Jan 11 moves first tracks a day). A new PC
    bought through ME Orders lands Mon Jan 11, the day the checks start; on the card it lands Fri Jan 8;
  - the LSO's registration and SOP, the circuit, the chilled water and EHS;
  - MK-22b, if the laser and its collimator land after Jan 5.
- **What moves first coupons:** the Zaber requisition. Each office day it waits to start moves first coupons about a
  day, and a start after Fri Dec 18 waits for Jan 4. It can't go on the card: it is over the $3,500 limit, BYU won't
  raise the limit, and an order can't be split to fit under it.
- The dates after Jan 6 assume 4 h days for each person, around classes. The step lengths are
  [`../flat/out/schedule_flat.md`](../flat/out/schedule_flat.md)'s, which count full working days. With classes on,
  FT-1's steps may take longer.

## Buy or make the CNC pieces

This summarizes [`out/cnc-compare.md`](out/cnc-compare.md), which has each piece's tightest callout, hours, both vendors'
prices and dates, and the reason for its call.

| Call | Pieces | Cost | In hand |
|---|---|---|---|
| SendCutSend, on Sterling's card Dec 17 by 1 pm Mountain (12:00 PM Pacific) | MK-09c (4), MK-09g (2) | $627.36 (the Dec 16 live price) | Tue Dec 22; through ME Orders, Wed Dec 23 (Mon Dec 28 if the office misses Friday's cut-off) |
| Xometry, quote Q45-2968-7519 (Dec 17), through ME Orders | MK-02a, MK-02b, MK-03, MK-04, MK-05 (10), MK-07, all on the economy tier | $1,334.81 (made in the US, domestic economy: $2,031.44, same date) | Tue Jan 5; Mon Jan 4 on the card |
| 117 EB from Wed Jan 6 | MK-22b, MK-10a, MK-10c, MK-06a, MK-03s (4), MK-19b (2), MK-21a (2), MK-15c | about 40 h, CAM and bench work included | Jan 6-8 |

- **SendCutSend** machines 6061-T6 only, from the model, to ±.005″ overall ("We do not offer specialized or custom
  tolerancing for milled parts"), and doesn't tap unless asked.
  - Every other piece has a tighter callout (±.0005″ to ±.002″) or isn't 6061: MK-06a is 304 stainless and MK-03s is
    Macor. The comparison lists SendCutSend's live prices for them for reference only.
  - The prices were read live from its configurator with no login, between 23:28 and 23:39 UTC on Dec 16, and include
    its default media-blast finish ([`out/sendcutsend-cnc-2026-12-16.csv`](out/sendcutsend-cnc-2026-12-16.csv)).
  - Order from the STEP files in [`../fab/`](../fab/) and keep the default finish.
- **Xometry** quoted each piece with its drawing, so to its tolerances.
  - The six pieces were re-quoted at 01:46-01:54 UTC on Dec 17 through the lab's Pi rig, as quote Q45-2968-7519
    ([`out/xometry-requote-2026-12-17.csv`](out/xometry-requote-2026-12-17.csv)). The Dec 16 attempt had stopped at a
    captcha on the sign-in; this one met none.
  - For an order placed Dec 17, Xometry's own date is Jan 4 on the economy and domestic economy tiers and Dec 28 on
    standard. Placed by the office on Friday, each is a working day later, so economy is in time either way.
  - The economy tier is made outside the US, so allow for customs.
  - The quote is in Sterling's Xometry account. MK-05's quantity ended at 1 on it, so set 10 before checkout. Xometry
    showed every price as 30-43 % off a list price with no code entered, so check the total at checkout.
- **MK-22b stays in the shop, whatever the price.** Its bore is cut to the collimator's measured diameter + 0.10, and
  the collimator comes with the laser.
- **MK-19b and MK-21a are anodized black for stray light.** The plan counts them done at their last shop session and
  anodizes them after first tracks; the route masks the O-ring groove and the seat. That is a decision to confirm
  (Chris). Otherwise FT-0 waits for an anodizer.
- **A middle way, not costed:** SendCutSend could cut a tight 6061 piece from a model with stock left on its tight
  features, and the shop would finish those features in January.

## 101 CTB on Mon Dec 21 (if the favor session happens)

The building is open 7:30 am - 3:30 pm. With no paid staff, the lab opens only if TJ does it as a personal favor, and we
bring our own tooling. Josh asks him, and settles it with Chris on Thu Dec 17, because the stock and any tooling bought
must go on Sterling's card that day to be in hand on Fri Dec 18. Check that McMaster's pages still say "Delivers
tomorrow" when paying: Jacob's rating comes in the afternoon, not by noon.

**Josh runs the session,** if he holds MFGEN 220 or ME EN 382. 101 CTB's page, read through the lab Pi at 06:29 UTC on
Dec 17, says: "In order to use the Manual Machining Equipment during Open Hours, you must have completed, or be enrolled
in, MFGEN 220 or ME EN 382. No exceptions to this rule." Jacob holds ME EN 372, *Mechanical System Design Fundamentals*
in BYU's catalog, which isn't one of the two. He volunteers, and he'd rather Josh ran it if Josh is willing. **If Josh
holds neither course, skip the session:** it moves no date. The lab takes one person per project, so Jacob fits the
Dec 17 prints together at CB 154. If TJ allows a second person, that one films and assists. Placed by the ME office on
Friday, McMaster's tubes would land Mon Dec 21 at the earliest, too late for the session.

**Pieces, in order.** These are manual hours from a desk estimate that no machinist has checked yet. Jacob rates each
piece, and the tooling list below, on Thursday afternoon: sure, probably, or not in a day, with his own hours. They come
out about equal to the CNC plan's machine hours, because these pieces are nearly all setups. Someone new to the
machines could take 25-50 % longer.

| Piece | Drawing (governs) | STEP | CNC set-up sheets (for the features) |
|---|---|---|---|
| MK-06a piston rod (FT-0), 1 | [`MK-06a.pdf`](../fab/drawings/MK-06a.pdf) | [`MK-06a.step`](../fab/out/xometry/step/current/MK-06a.step) | [MK-06a_A](../fab/out/setup-sheets.md#mk-06a_a-piston-rod-box-846-long--y-up), [MK-06a_B](../fab/out/setup-sheets.md#mk-06a_b-piston-rod-box-846-long-y-up): the sheet's 7 x 4.5 notch is out of date; cut 7 x 6.5, as drawn |
| MK-10a beam tube (S2), 1 | [`MK-10a.pdf`](../fab/drawings/MK-10a.pdf) | [`MK-10a.step`](../fab/out/xometry/step/current/MK-10a.step) (the tube before slitting; the slit is on the drawing) | [MK-10a_A](../fab/out/setup-sheets.md#mk-10a_a-beam-tube-center-section-long-box-ø95-1089-long-split-in-two-half-shells-y-up), [MK-10a_B](../fab/out/setup-sheets.md#mk-10a_b-beam-tube-center-section-long-box-ø95-1089-long-split-in-two-half-shells--y-up): its M3 holes, for January |

| # | Piece | h | Steps |
|---|---|---:|---|
| 0 | Start-up | 0.25 | Lay out the tools, tram the vise, set the lathe tool on center. |
| 1 | MK-06a piston rod (FT-0) | 3.0 | Mic the tube's OD (accept 0.497-0.501 in.). Cut 2 blanks about 86.5 long with a tubing cutter. **Lathe**, in an ER collet: face both ends to 84.6 ±0.1, square within 0.05, with a 0.5 x 15° lead-in chamfer on the top end. **Mill**, in a 1/2 in. collet in a hex 5C block: a Ø2.5 x 1.2 dimple 3.0 from the top on one flat, then the three 7 x 6.5 notches on the flats at 60, 180 and 300° with a 1/8 in. carbide end mill. **Lathe:** polish the gland zone with 320, 400 then 600 grit to Ra 0.4. Deburr inside and out. |
| 2 | MK-10a beam tube (S2), lathe work only | the rest of the day, about 3 | Saw to length. Face both ends to 108.9 ±0.2. Bore the Ø92 +0.1/0 x 3.5 counterbore. Hold the 3.18 mm wall on a printed Ø88.8 end plug so the chuck doesn't crush it. Its 4 x M3 holes, and the slit into two half-shells (0.8 mm kerf), wait for 117 EB in January. |

- **Lunch and cleanup:** lunch is 12:15-12:45, and machine cleanup takes 3:00-3:30.
- **MK-09c and MK-09g** would fit instead of MK-10a (about 3.75 h, with a vise stop, R8 collets, 4.2, 5.5 and 6.6 mm
  drills and M5 taps). If the session is certain before SendCutSend's cut-off on Dec 17, making them here saves the
  $627. If it isn't, buy them. Their files: [`MK-09c.pdf`](../fab/drawings/MK-09c.pdf) and
  [`MK-09c.step`](../flat/out/step-machined/MK-09c.step); [`MK-09g.pdf`](../fab/drawings/MK-09g.pdf) and
  [`MK-09g.step`](../fab/out/xometry/step/current/MK-09g.step).
- **Not this session:**
  - MK-03s: Macor dust on a borrowed lathe needs the lab's OK, and the piece needs lapping.
  - MK-04 and MK-07: too tight for a manual day, and bought from Xometry anyway.
  - MK-22b: it needs the collimator, which comes about Dec 30.
  - MK-19b and MK-21a: ±.0005″ bores, so they go to 117 EB in January.

**Tooling to bring.** Codes like K11 are rows of the gauge list in
[`order-now.md` section 7](order-now.md#7-gauges-for-the-shops-checks). Most of the rest is in `../fab/`'s tooling list
as "usually on hand", so borrow what the lab has and buy the rest on Dec 17.

| Item | Size or spec | For | Qty |
|---|---|---|---:|
| ER32 collet chuck, straight shank, held in the 3-jaw | 1/2 in. (12-13 mm) collet and nut wrench | MK-06a's facing and polish; keeps jaw marks off the seal OD. Snug, not full torque, on the 0.89 mm wall | 1 set |
| Turning tool | 1/2 in. shank holder (for example SCLCR) with CCMT 21.51 inserts for stainless, or a ground HSS bit | facing; the 15° chamfer with the compound | 1 + 4 inserts |
| Tool-post holder | to fit the lathe's post (QCTP AXA, BXA or CXA, or shims for a 4-way post) | the 1/2 in. tool | 1 |
| Tubing cutter | stainless-rated wheel, for 1/2 in. tube | MK-06a's blanks, so no parting tool is needed | 1 |
| 5C hex collet block and 5C collet | 1/2 in. collet | MK-06a's dimple and its notches on 60° flats | 1 + 1 |
| Center drill and drill | #1 center drill; 2.5 mm cobalt jobber drill | the dimple on the curved 304 wall | 1 + 2 |
| End mill | 1/8 in. 4-flute AlTiN carbide | the notches in 304: top rpm, about 0.0005 in. a tooth, 0.2-0.3 mm steps | 2 |
| Abrasive strips | 1 in. wide wet/dry, 320, 400 and 600 grit, with a flat backing stick | the gland zone to Ra 0.4 (never wrap a strip around a hand) | 5 each |
| Cutting oil | chlorine-free, for 304 | MK-06a | 1 |
| Live center | the tailstock's taper (MT2 or MT3) | steadies MK-06a's open end while polishing | optional |
| Boring bar | with inserts for aluminum, reaching 3.5 deep at Ø92 | MK-10a's counterbore | 1 |
| Micrometer and telescoping gauges | 3-4 in. outside mic; telescoping gauges (K2, K3) | MK-10a's Ø92 +0.1/0 and its OD | 1 set |
| End plugs | Ø88.8, printed beforehand | MK-10a's 3.18 mm wall in the chuck | 2 |
| Saw | bi-metal hacksaw with 18 and 24 TPI blades, or the lab's bandsaw if we may use it | MK-10a to length | 1 + 4 blades |
| R8 collets and drill chuck | 1/8, 1/4, 3/8 and 1/2 in. collets; a 0-1/2 in. keyless chuck on an R8 shank | the end mill, drills and edge finder | 1 each |
| Milling vise and parallels | 6 in. vise, only if the mill has none | the mill setups | 1 |
| Edge finder | 0.200 in. tip | every mill setup | 1 |
| Test indicator | 0.0005 in. or 0.01 mm, with a magnetic base | tramming the vise; runout in the ER chuck (0.02 max). K12 takes up to 7 weeks, so buy an in-stock one | 1 |
| Micrometer | 0-1 in., reading 0.0001 in. | MK-06a's OD, 0.497-0.501 in. | 1 |
| Caliper | 6 in. (150 mm) digital, with a depth rod | lengths, notch and dimple positions | 1 |
| Squares | 4 in. machinist's square with feeler gauges | MK-06a's ends, square within 0.05 | 1 |
| Roughness comparator | 22-specimen plate (K11) | Ra 0.4 on MK-06a | 1 |
| Deburring | swivel handle and blades, countersinks, needle files, flat and half-round files, maroon pads | every edge; MK-06a's inside burrs at the notches and dimple | 1 each |
| Shop kit | chip brush, rags, hex keys (inch and metric), adjustable wrench, IPA to degrease the rod, labeled bags, printed drawings | all | 1 |
| PPE | Z87 safety glasses and closed shoes; no gloves at the spindles | all | each person |

**Stock, in hand by Fri Dec 18, on Sterling's card.** The McMaster stock pages read on Dec 16 said "Delivers tomorrow",
but neither tube's page was read (no part number is chosen yet), so check that its page says so before paying. Someone
has to receive it on Friday.

| Piece | Stock | Bring | Part number |
|---|---|---|---|
| MK-06a | 304 seamless tube, 1/2 in. OD x 0.035 in. wall (12.70 x 0.89), no weld seam | a 1 ft length: three 89 mm blanks, two of them spares | McMaster 89895K family (the 1/2 x 0.035 suffix not read) |
| MK-10a | 6061 round tube, 3-3/4 in. OD x 0.125 in. wall (95.25 x 3.18; ID 88.9) | one 108.9 mm blank plus a spare | not read |

**To settle before the session:**

1. **The machines.** Ask TJ:
   - the mill's spindle taper (R8 is assumed) and top rpm;
   - whether a vise stays on the mill;
   - the lathe's tool-post series and tailstock taper;
   - whether it has a 5C closer;
   - whether we may use the bandsaw.
2. **Sign-on.** With no paid staff, who signs the person on, and are stainless and our own cutting oils allowed?
3. **MK-06a's notch.** The drawing, `pieces.json` and `cam.json` say 7 x 6.5 (issue 364), and so does
   [`README.md`](README.md) as of this change. [`../fab/out/setup-sheets.md`](../fab/out/setup-sheets.md) still says
   7 x 4.5. Cut 7 x 6.5. The 1/8 in. end mill leaves R1.6 corners, not the CNC plan's R1: confirm that's fine. Also
   confirm whether the chamfer's 0.5 is axial or radial, and how long the gland zone is.
4. **The tube's OD.** It passes only at 0.497-0.501 in. (ASTM A269 allows ±0.005 in.), so mic it when it lands.

## Scenarios

When each state's shop pieces are done, and how far the assembly gets by Jan 15:

- **C, the plan:** buy as `out/cnc-compare.md` says.
- **C, make every CNC piece from Jan 6:** nothing bought.
- **C, plus the 101 CTB session:** MK-06a made on Dec 21, with Josh there all day.
- **C, with Jacob in from Jan 6:** at 4 h a day (his best case), or at 4 h a week (his likely case) in one block on
  Wednesdays (Jan 6 and 13) or on Fridays (Jan 8 and 15). His days aren't set yet.
- **C, if 350 EB takes in no packages Dec 19 - Jan 3:** everything due in that window is in on Mon Jan 4.
- **A:** the plan before the follow-up (117 EB open all break, everything made there), for comparison.

This is a copy of [`out/break-scenarios.md`](out/break-scenarios.md).

<!-- scenarios:start (break_plan.py fills this in) -->
| Plan | People | Hours | S1 | S2 | FT-0 | FT-1 | Assembly done by Jan 15 |
|---|---|---|---|---|---|---|---|
| C: buy as out/cnc-compare.md says (the plan) | Chris + Josh | low | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Fri Jan 8 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Fri Jan 8; gas panel Mon Jan 4; S1 optics Mon Jan 11; S2 box and interlocks Wed Jan 13; FT-0 in the box Thu Jan 14; FT-0 purge and heat Fri Jan 15 |
| C: buy as out/cnc-compare.md says (the plan) | Chris + Josh | expected | Wed Jan 6 | Thu Jan 7 | Mon Jan 11 | Thu Jan 14 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 12; gas panel Mon Jan 4; S1 optics Thu Jan 14 |
| C: buy as out/cnc-compare.md says (the plan) | Chris + Josh | high | Wed Jan 6 | Fri Jan 8 | Wed Jan 13 | after Jan 15 (2 h left) | S1 frame Wed Jan 13; cabinet rails Mon Dec 28; cabinet wiring Fri Jan 15; gas panel Mon Jan 4 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey, without Jacob | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey, without Jacob | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Fri Jan 8 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Thu Jan 7; gas panel Mon Jan 4; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey, without Jacob | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Mon Jan 11 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Mon Jan 11; gas panel Mon Jan 4; S1 optics Tue Jan 12; S2 box and interlocks Thu Jan 14; FT-0 in the box Fri Jan 15 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey + Jacob (the plan) | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey + Jacob (the plan) | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Fri Jan 8 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Thu Jan 7; gas panel Mon Jan 4; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey + Jacob (the plan) | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Mon Jan 11 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Mon Jan 11; gas panel Mon Jan 4; S1 optics Tue Jan 12; S2 box and interlocks Thu Jan 14; FT-0 in the box Fri Jan 15 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey + Jacob + one more | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey + Jacob + one more | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Fri Jan 8 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey + Jacob + one more | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Fri Jan 8 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Fri Jan 8; gas panel Mon Jan 4; S1 optics Mon Jan 11; S2 box and interlocks Tue Jan 12; FT-0 in the box Wed Jan 13; FT-0 purge and heat Thu Jan 14 |
| C: make every CNC piece from Jan 6 | + Audrey + Jacob (the plan) | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: make every CNC piece from Jan 6 | + Audrey + Jacob (the plan) | expected | Wed Jan 6 | Thu Jan 7 | Mon Jan 11 | Mon Jan 11 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Mon Jan 11; S2 box and interlocks Tue Jan 12; FT-0 in the box Wed Jan 13; FT-0 purge and heat Thu Jan 14 |
| C: make every CNC piece from Jan 6 | + Audrey + Jacob (the plan) | high | Thu Jan 7 | Fri Jan 8 | Wed Jan 13 | Thu Jan 14 | S1 frame Tue Jan 5; cabinet rails Wed Dec 23; cabinet wiring Wed Jan 13; gas panel Mon Jan 4; S1 optics Thu Jan 14 |
| C: buy, plus 101 CTB's Dec 21 session (MK-06a; Josh there all day) | + Audrey + Jacob (the plan) | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy, plus 101 CTB's Dec 21 session (MK-06a; Josh there all day) | + Audrey + Jacob (the plan) | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Thu Jan 7; gas panel Mon Jan 4; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: buy, plus 101 CTB's Dec 21 session (MK-06a; Josh there all day) | + Audrey + Jacob (the plan) | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Mon Jan 11 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Mon Jan 11; gas panel Mon Jan 4; S1 optics Tue Jan 12; S2 box and interlocks Thu Jan 14; FT-0 in the box Fri Jan 15 |
| C: buy, if 350 EB takes in no packages Dec 19 - Jan 3 | + Audrey + Jacob (the plan) | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Mon Jan 4; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy, if 350 EB takes in no packages Dec 19 - Jan 3 | + Audrey + Jacob (the plan) | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Fri Jan 8 | S1 frame Tue Jan 5; cabinet rails Mon Jan 4; cabinet wiring Thu Jan 7; gas panel Mon Jan 4; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: buy, if 350 EB takes in no packages Dec 19 - Jan 3 | + Audrey + Jacob (the plan) | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Thu Jan 14 | S1 frame Tue Jan 5; cabinet rails Mon Jan 4; cabinet wiring Mon Jan 11; gas panel Mon Jan 11; S1 optics Tue Jan 12; S2 box and interlocks Thu Jan 14; FT-0 in the box Fri Jan 15 |
| C: buy, with Jacob in from Jan 6 at 4 h a day (his best case) | + Audrey + Jacob (the plan) | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy, with Jacob in from Jan 6 at 4 h a day (his best case) | + Audrey + Jacob (the plan) | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Thu Jan 7; gas panel Mon Jan 4; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: buy, with Jacob in from Jan 6 at 4 h a day (his best case) | + Audrey + Jacob (the plan) | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Fri Jan 8 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Fri Jan 8; gas panel Mon Jan 4; S1 optics Mon Jan 11; S2 box and interlocks Tue Jan 12; FT-0 in the box Wed Jan 13; FT-0 purge and heat Thu Jan 14 |
| C: buy, with Jacob in from Jan 6 at 4 h a week, on Wednesdays (Jan 6 and 13) | + Audrey + Jacob (the plan) | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy, with Jacob in from Jan 6 at 4 h a week, on Wednesdays (Jan 6 and 13) | + Audrey + Jacob (the plan) | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Thu Jan 7; gas panel Mon Jan 4; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: buy, with Jacob in from Jan 6 at 4 h a week, on Wednesdays (Jan 6 and 13) | + Audrey + Jacob (the plan) | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Mon Jan 11 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Mon Jan 11; gas panel Mon Jan 4; S1 optics Tue Jan 12; S2 box and interlocks Wed Jan 13; FT-0 in the box Thu Jan 14; FT-0 purge and heat Fri Jan 15 |
| C: buy, with Jacob in from Jan 6 at 4 h a week, on Fridays (Jan 8 and 15) | + Audrey + Jacob (the plan) | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy, with Jacob in from Jan 6 at 4 h a week, on Fridays (Jan 8 and 15) | + Audrey + Jacob (the plan) | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Fri Jan 8 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Thu Jan 7; gas panel Mon Jan 4; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: buy, with Jacob in from Jan 6 at 4 h a week, on Fridays (Jan 8 and 15) | + Audrey + Jacob (the plan) | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Mon Jan 11 | S1 frame Tue Jan 5; cabinet rails Tue Dec 22; cabinet wiring Mon Jan 11; gas panel Mon Jan 4; S1 optics Tue Jan 12; S2 box and interlocks Thu Jan 14; FT-0 in the box Fri Jan 15 |
| A: before the follow-up (117 EB open all break, all made here) | + Audrey + Jacob (the plan) | low | Wed Dec 30 | Mon Jan 4 | Wed Dec 30 | Wed Dec 30 | S1 frame Tue Jan 5; cabinet rails Mon Dec 28; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Wed Jan 6; S2 box and interlocks Thu Jan 7; FT-0 in the box Fri Jan 8; FT-0 purge and heat Mon Jan 11 |
| A: before the follow-up (117 EB open all break, all made here) | + Audrey + Jacob (the plan) | expected | Wed Dec 30 | Mon Jan 4 | Wed Dec 30 | Wed Dec 30 | S1 frame Tue Jan 5; cabinet rails Tue Dec 29; cabinet wiring Tue Jan 5; gas panel Mon Jan 4; S1 optics Wed Jan 6; S2 box and interlocks Thu Jan 7; FT-0 in the box Fri Jan 8; FT-0 purge and heat Mon Jan 11 |
| A: before the follow-up (117 EB open all break, all made here) | + Audrey + Jacob (the plan) | high | Wed Dec 30 | Mon Jan 4 | Tue Jan 5 | Mon Jan 11 | S1 frame Wed Jan 6; cabinet rails Wed Jan 6; cabinet wiring Thu Jan 7; gas panel Fri Jan 8; S1 optics Mon Jan 11; S2 box and interlocks Wed Jan 13; FT-0 in the box Thu Jan 14; FT-0 purge and heat Fri Jan 15 |
<!-- scenarios:end -->

- **Buying moves the pieces earlier.** At the expected hours:
  - FT-0's and FT-1's pieces move from Mon Jan 11 to Jan 7-8;
  - S1's optics move from Mon Jan 11 to Fri Jan 8;
  - purge and heat moves from Thu Jan 14 to Wed Jan 13.
- **Jacob moves no date as the plan has him** (the "+ Audrey + Jacob" rows match "+ Audrey, without Jacob" at every
  hour level). His in-person days come before the parts land, and his remote days are desk work.
- **If Jacob is in from Jan 6** ([what his hours would change](#what-jacobs-hours-from-jan-6-would-change)):
  - **At 4 h a day,** FT-1's pieces finish Thu Jan 7, a day sooner, at the expected hours. At the high hours S1's optics
    move from Tue Jan 12 to Mon Jan 11 and S2's box from Thu Jan 14 to Tue Jan 12, and FT-0's purge and heat is done
    Thu Jan 14 instead of after Jan 15.
  - **At 4 h a week on Wednesdays,** the expected hours gain the same day on FT-1's pieces. At the high hours S2's box
    moves to Wed Jan 13, and purge and heat is done Fri Jan 15.
  - **At 4 h a week on Fridays,** nothing moves.
- **With Chris and Josh alone,** at the expected hours S1's optics wait until Thu Jan 14 and S2's box isn't done by
  Jan 15. FT-1's pieces are done Thu Jan 14.
- **The 101 CTB session moves no assembly date, at any of the three hour levels,** with Josh there. At the
  expected hours FT-1's pieces finish a day sooner (Thu Jan 7), still well before the Zaber stages. It frees about 4 hours in January's first week
  (about 5 with MK-10a's lathe work), which is buffer if the shop runs long.
- **If 350 EB takes in no packages from Dec 19 to Jan 3,** the cabinet rails wait until Mon Jan 4, and so do the bench
  work, the Pi I/O node and the laser check-in set for Dec 23-30 (OSH Cut's will-call pieces excepted). At the low and
  expected hours no later assembly step moves: S1's optics stay Fri Jan 8 and purge and heat Wed Jan 13. At the high
  hours it also moves the gas panel from Mon Jan 4 to Mon Jan 11 and FT-1's pieces from Mon Jan 11 to Thu Jan 14, still
  well before the Zaber stages.
- **Compared with the plan before the follow-up (A),** the closure moves S1's optics from Wed Jan 6 to Fri Jan 8, and
  purge and heat from Mon Jan 11 to Wed Jan 13. Every scenario here, A included, counts BYU's ordering lag.

## Open questions, short enough to paste into Slack

- **Chris:**
  - Can you book 117 EB's ST-25Y, DM-1 and VF-4 for Jan 6-15 on Thu Dec 17? The plan uses Jan 6-8.
  - Is it OK to anodize MK-19b and MK-21a after first tracks? Otherwise FT-0 waits for an anodizer.
  - When the laser lands (Dec 28 - Jan 5, through the ELLB freight dock), can someone measure the collimator, so
    MK-22b's bore is set before Jan 6? The plan has Josh check it in on Wed Dec 30, or the day it lands.
  - How many hours a day can you give from Jan 6? The plan assumes 4.
- **Josh:**
  - Will TJ open 101 CTB on Mon Dec 21 as a favor? We need to know on Thu Dec 17, so the stock and tooling can go on
    Sterling's card for Fri Dec 18.
  - Do you have MFGEN 220 or ME EN 382? 101 CTB's manual machines need one of them, with no exceptions. Jacob would
    rather you ran the session if you're willing (his ME EN 372 isn't on the list). Without either course, we skip it:
    it moves no date.
  - Are you free on Thu Dec 17? The plan has you in on Dec 21-23 (the fit-check, or 101 CTB, on Dec 21), Dec 29-30
    and Jan 5. Does that work?
  - Which 117 EB machines are you signed off on?
- **Audrey:**
  - Which days and hours can you be in? The plan has you in on Dec 21-23, Dec 28-30 and Jan 4-5, then 4 h a day from
    Jan 6.
  - Can you draft the laser SOP, the authorized-user list and the powder-handling notes on Dec 21 and Dec 28?
  - Can you write the receiving checklist on Dec 19-20?
  - Which 117 EB machines are you signed off on?
- **Brandon:**
  - Can you check `order-now.md` and `out/cnc-compare.md` on Sat Dec 19, and the January CAM on Sun Dec 20?
  - What time of day suits you for reviewing each working day's video?
- **Ronnie:**
  - Are you in from Wed Jan 6? The plan has you at 117 EB and the bench on Jan 6-7, finishing the cabinet wiring on
    Jan 7, and on S2's box on Jan 11.
  - Do the video reviews on Dec 21, 23 and 30 work for you, and the gas panel's on Jan 5?
- **Michael Keyes:**
  - If 117 EB's lights are on any day between Dec 18 and Jan 5, could you let Chris or Josh know?
  - Can a lab assistant sign Josh, Audrey and Ronnie off on the Haas machines in the first week of classes?
  - Which Fusion 360 posts does 117 EB use for the DM-1, VF-4 and ST-25Y? Jacob is programming January's pieces in
    Fusion 360.
  - Could MK-03s, four small Macor standoffs from 5/16 in. rod, go on the collet lathe, cut wet?
- **Jacob:**
  - Can you rate the 101 CTB pieces (MK-06a, MK-10a's lathe work) from their drawings and STEP files on Thursday
    afternoon: sure, probably, or not in a day? [The links](#101-ctb-on-mon-dec-21-if-the-favor-session-happens).
  - Did you mean ME EN 372? BYU's catalog lists it as *Mechanical System Design Fundamentals*. If it was ME EN 382,
    101 CTB's rule covers you, and you and Josh can settle who runs the session.
  - MK-03s ([drawing](../fab/drawings/MK-03s.pdf), [STEP](../flat/out/step-machined/MK-03s.step)): how would you make
    the four, and where? Would 117 EB's collet lathe hold the rod?
  - From Jan 6: which day of the week would your 4 h be, and would you rather take the T3 bed's ST-25Y pieces, the
    Macor and tight-bore pieces, or the programs?
- **Carl and Gage:**
  - Can either of you be in between Dec 21 and Jan 15? Which days?
- **Sterling:**
  - **First thing Thursday, send the ME office this line:** "Over the winter break, will the ME office place orders and
    receive packages on Dec 21-23 and Dec 28-30? And what is the latest time on Thu Dec 17 and Fri Dec 18 for an
    approved order to be placed the same day?"
  - Can the Zaber requisition (M1d, M2 and C5's 48 V supply, about $6,000) start Thursday morning? Is Zaber set up as a
    vendor, and does Purchasing want bids at that size? Each office day it waits moves first coupons about a day.
  - Can SendCutSend's two CNC pieces (by 1 pm Mountain), the used one-offs and L9 go on your card on Thursday? And
    101 CTB's stock, if that session happens?
  - Can everything else in "order now" and "order soon" go to ME Orders on Thursday, so the office places it Friday?
  - Xometry's six pieces are on quote Q45-2968-7519 in your account, about $1,500 on economy. Can ME Orders place it
    with the rest, with MK-05 set to 10? On the card they'd land a day sooner, which moves no assembly date.
  - For the eBay one-offs, does the office prefer your card, or its "special purchasing requirements"?
  - Is there a spare Windows PC with a free PCIe slot in the lab, for the RTC4 card? If not, a new one lands Mon Jan 11
    through ME Orders or Fri Jan 8 on the card, if BYU lets a PC be bought that way.
  - Are there any dates yet from the LSO (registration and SOP), EHS (powder review) and Facilities (the circuit and
    the chilled-water tie-in)?
  - Is CB 154 open to the team on the break's working days?
- **Anyone:**
  - Is MK-09g's design frozen? Its notes say MK-09's FEA is to be re-run, and SendCutSend would cut it on Dec 17.
  - Can G7's valves and G10's hardware be chosen on Thursday? From McMaster they'd be in about Dec 22, and the gas
    panel could go together in the break.
  - E1, the box, shows no lead time: can someone ask its seller for a ship date?

## Method and assumptions

- **Days:** BYU working days only.
  - BYU's HR holiday schedule closes Dec 24-25 and Dec 31 - Jan 1.
  - Winter classes start Wed Jan 6, 2027 (BYU's academic calendar). MLK Day, Mon Jan 18, is a holiday.
  - Weekends are remote work only.
- **Shops:** none from Dec 18 to Jan 5 ([above](#lab-access-over-the-break-as-of-wed-dec-16-2026)). 117 EB keeps
  semester hours from Jan 6.
- **Hours:**
  - The shop hours come from PR 466's recommended mix ([`route.py`](route.py)), as low, expected and high.
  - The box (E1) adds 4 h on the VF-4 and 2 h at the bench.
  - The assembly steps are this plan's estimates.
  - A bought piece adds 0.25 h at the bench, plus 0.1 h for each hole tapped by hand.
- **People:**
  - Only the windows given on issue 455 carry work: Chris and Josh, plus Audrey and Brandon from the follow-ups of
    Dec 16, and Jacob from his comments of Dec 17. Jacob's hours are his own: 4 h on Thu Dec 17 (his afternoon; the plan takes 1-5 pm), 7 h on
    Dec 18 and 21, and 2.5 h on Dec 22 (11:30-2), less his fixed sessions. His remote days (Dec 23 - Jan 5) take desk
    work only.
  - Each person gives 7 h on the break's working days, and 4 h a day from Jan 6, around classes. Ronnie from Jan 6 is
    an assumption.
  - Carl and Gage are the open slot. Jacob isn't counted from Jan 6 until he names his days. The scenarios put him at
    4 h a day, or at 4 h a week in one block on Wednesdays or on Fridays.
- **Machines:** one person per machine at a time.
- **Parts,** with BYU's ordering lag ([`byu_orders.py`](byu_orders.py), from Sterling's records of past orders):
  - Every order is approved Thu Dec 17. Through ME Orders the office places it the next office day, Fri Dec 18 (the
    same day at best). On Sterling's card it is placed Thursday. A quote, requisition or PO reaches the vendor 5-15
    office days later (10 expected).
  - The office is assumed to place orders on Dec 17-18 and from Jan 4, and 350 EB to take in packages on BYU's working
    days. The "350 EB closed" scenario takes in nothing from Dec 19 to Jan 3.
  - Then the vendor's lead time, counted in BYU working days. A part counts as in at the middle of it. Freight over
    70 lb (the laser, the bench, the cylinder stand, a glovebox) goes through BYU's freight dock at the ELLB first,
    2 more working days.
  - A row whose page gives no lead time is assumed at 3-10 business days (1-2 at McMaster), so in hand about Jan 4.
- **Buy or make:** [`cnc_compare.py`](cnc_compare.py)'s rules ([`out/cnc-compare.md`](out/cnc-compare.md)).
  - SendCutSend was read live on Dec 16. Its CNC dates hold if it is paid on the card on Thursday; placed by the office
    on Friday, each moves a working day.
  - Xometry's prices and dates for the six pieces it makes are the Dec 17 re-quote's, with Xometry's own date a
    working day later for each day the order is placed after Thursday. The other pieces keep the Dec 11 quotes, whose
    dates are estimates: production days from the day the order is placed, plus shipping, and not before Jan 4.
- **Not modeled:**
  - The ME office's real break staffing (asked on Thursday), and how long a package takes from BYU's mail center to
    350 EB.
  - Machine sign-off and training time.
  - Travel between 117 EB and CB 154.
  - The approvals' own dates.
  - Customs on Xometry's economy tier.
