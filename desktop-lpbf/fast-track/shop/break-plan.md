# Winter-break build schedule: Thu Dec 17, 2026 to Fri Jan 15, 2027

Issue 455. This turns PR 466's shop plan into a day-by-day plan for the break and the first week and a half of Winter
semester. It covers what gets made or bought when, on which machine, by whom and with what supervision, and what has
to be ordered by when.

**Revised the evening of Dec 16: the shops are closed over the break** (see
[lab access](#lab-access-over-the-break-as-of-wed-dec-16-2026)). The CNC pieces are now bought now or made from Jan 6,
and the break goes to work that needs no shop. This is a draft for the people named below to confirm. **Nothing is
booked or ordered yet.** ME Orders and approvals are Sterling's.

- **Orders:** [`order-now.md`](order-now.md) sorts every part into order now, order soon and wait. It gives today's
  stock, lead times and order-by dates. Its section 5b lists the CNC pieces to buy outside.
- **Buy or make:** [`out/cnc-compare.md`](out/cnc-compare.md) weighs each CNC piece on the path to FT-1 three ways:
  - SendCutSend, ordered now (today's price and date, read live);
  - Xometry, ordered now (the Dec 11 quotes);
  - 117 EB from Jan 6.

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

- **There is no shop until Wed Jan 6, so the 16 CNC pieces on the path to FT-1 split three ways**
  ([`out/cnc-compare.md`](out/cnc-compare.md)):
  - **SendCutSend, ordered by 12:00 PM Pacific on Thu Dec 17 (1 pm Mountain): MK-09c and MK-09g.** They cost $627 at
    today's live price and arrive about Tue Dec 22. They are S1's only CNC pieces loose enough (±.005″) for SendCutSend,
    which machines from the model alone. MK-09g's three M5 holes are tapped by hand at the bench.
  - **Xometry, ordered Dec 17 after a fresh quote: MK-02a, MK-02b, MK-03, MK-04, MK-05 and MK-07.** They cost about
    $1,500 at the Dec 11 prices and arrive about Jan 4-7. Each is too tight for SendCutSend, and the shop couldn't
    finish it before assembly needs it. Today's re-quote stopped at a captcha on Xometry's sign-in, so the re-quote
    needs Sterling.
  - **Made in 117 EB from Wed Jan 6: MK-22b, MK-10a, MK-10c, MK-06a, MK-03s, MK-19b, MK-21a and MK-15c.** That is about
    40 h, CAM and bench work included.
    - MK-22b's bore is cut to the collimator as measured.
    - Xometry has no Macor for MK-03s.
    - The shop finishes each of the others within 2 working days of the date assembly needs it. Buying one of them in
      time would cost $688 to $2,538. MK-15c is the exception: Xometry's economy tier, $244, is the fallback if
      January's shop time runs short.
- **When each state's pieces are done.** This is at the expected hours, with Chris, Josh and Audrey, plus Ronnie from
  Jan 6:
  - S1: Wed Jan 6;
  - S2: Thu Jan 7;
  - FT-0: Thu Jan 7;
  - FT-1: Fri Jan 8.
- **Assembly:**
  - cabinet rails: Mon Dec 21;
  - S1's frame: Mon Jan 4;
  - cabinet wiring and the gas panel: Tue Jan 5;
  - S1's optics: Fri Jan 8;
  - S2's box and interlocks: Mon Jan 11;
  - FT-0 in the box: Tue Jan 12;
  - purge and heat: Wed Jan 13.
- **Earliest first tracks (FT-0): about Thu Jan 14. Earliest first coupons (FT-1): about Tue Jan 26.**
  - Before the shops closed, the plan had Wed Jan 13 and Mon Jan 25. The closure costs only about a working day,
    because the approvals, the PC and the chilled water hold first tracks until about then anyway.
  - Both dates hold only if the LSO, EHS and Facilities clear their parts by about Jan 11-13. See the
    [critical path](#critical-path-to-first-tracks-and-first-coupons).
- **Buying is worth about $2,500.** If every CNC piece were made in January instead:
  - S1's optics would wait until Mon Jan 11;
  - first tracks would slip about another working day, to about Fri Jan 15;
  - January's shop would need about 22 more hours of machine and bench time (plus about 19 h of CAM, which fits in the
    break).
- **101 CTB on Mon Dec 21, if TJ can open it as a favor.**
  - Make MK-06a, the 304 stainless piston rod. SendCutSend can't make it, and Xometry would cost $688 to have it in
    time.
  - Then do MK-10a's lathe work as far as the day goes.
  - The session moves no date in the plan, but it takes about 6 hours off January's first week.
  - The [tooling and stock](#101-ctb-on-mon-dec-21-if-the-favor-session-happens) have to be in hand by Fri Dec 18.
- **The break goes to [work that needs no shop](#work-that-needs-no-shop):**
  - orders and receiving;
  - CAM and simulation for January;
  - the lab's printers;
  - bench work on the bought pieces;
  - the cabinet's rails (Dec 21) and its wiring;
  - the gas panel;
  - the 80/20 frame, when it lands (about Jan 4).
- **Remote work:**
  - Brandon checks the order list and the buy-or-make table on Sat Dec 19 and the January CAM on Sun Dec 20, then each
    working day's video.
  - Ronnie and Chris review videos on Dec 21, 23 and 30.
  - Audrey prepares remotely on Dec 19-20.

## People

| Person | In person | Remote | In this plan | To confirm |
|---|---|---|---|---|
| Chris | Dec 17; Dec 18 until midday; back about Jan 4; classes from Jan 6 | reviews videos now and then | Dec 17-18: CAM, fit-check prints, 117 EB bookings for Jan 6-15, the hand-off video. Jan 4-5: bench and assembly. From Jan 6: 117 EB and assembly | hours on Jan 4-5 and from Jan 6 |
| Josh | Dec 21-23, and Dec 28 on, outside BYU holidays; classes from Jan 6 | - | the 101 CTB session if it happens (Dec 21); bench work on the bought pieces; the cabinet; the frame; from Jan 6, 117 EB and assembly | Dec 17; TJ's answer about Dec 21; MFGEN 220 or ME EN 382 |
| Audrey | "a lot" from Sat Dec 19; classes from Jan 6 | yes | Dec 19-20: remote prep and the receiving checklist. Dec 21 and Dec 28: bench and cabinet. Jan 4: cabinet wiring. From Jan 6: 117 EB and assembly | her days and hours; machine sign-offs |
| Brandon | - | from Dec 19: videos, drawings, CAM, the order list | the order list and the buy-or-make table (Dec 19), the January CAM (Dec 20), then each working day's video and the next shop day's programs | time of day for reviews |
| Ronnie | away until classes start; assumed in from Jan 6 | reviews videos | video reviews on Dec 21, 23 and 30; from Jan 6, 117 EB, bench work and S1's optics | whether he's in from Jan 6, and his hours |
| Michael Keyes | works in 117 EB | - | word of any day 117 EB's lights are on over the break; Haas sign-offs from Jan 6 | - |
| Jacob, Carl, Gage | unknown | unknown | the open slot in the "+ one more" scenario | availability |
| Sterling | - | - | orders through ME Orders (SendCutSend before its noon Pacific cut-off), the Xometry re-quote, approvals | - |

Audrey is the plan's third person: with Chris and Josh alone, FT-1's pieces aren't done by Jan 15 at the expected
hours. The open slot stays for whichever of Jacob, Carl or Gage can come in.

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
    there. Its manual machines need MFGEN 220 or ME EN 382.
  - Over the break it is possible only on Mon Dec 21 (building open 7:30-3:30), only as a personal favor, and only
    with our own tooling.
- **CB 154 (the build's lab): receiving, bench work, wiring and assembly.** No laser and no powder before the
  approvals, so nothing beyond the lab's own rules. Two questions below are still open: whether the building is open to
  us on the break's working days, and where packages land.
- **Lab printers:** prints run unattended. Read each printer's nozzle diameters before sending.

## The schedule, one line a day

These are the expected hours in scenario C:

- no shop from Dec 18 to Jan 5;
- 117 EB at semester hours from Jan 6;
- the CNC pieces bought as `out/cnc-compare.md` says;
- Chris, Josh and Audrey, plus Ronnie from Jan 6.

This is a copy of [`out/break-summary.md`](out/break-summary.md). [`out/break-days.md`](out/break-days.md) splits each
day into sessions, with the low, expected and high hours and the supervision. The 101 CTB session shows on Dec 21 as an
option: if it happens, Josh is there all day, and his bench and cabinet work moves to Audrey and Dec 22-23. The
scenario table shows that this moves no date.

<!-- summary:start (break_plan.py fills this in) -->
| Date | In person | 117 EB machines (pieces, expected h) | Bench, prints and assembly | Remote and desk |
|---|---|---|---|---|
| Thu Dec 17 | Chris | - | H2D prints MK-18a; bench: MK-18a (Chris); fit-check prints (Chris) | CAM MK-22b, MK-10a, MK-10c (Chris); orders (Sterling); bookings (Chris) |
| Fri Dec 18 | Chris | - | H2D prints MK-17b, MK-20a, MK-20c; hand-off (Chris) | CAM MK-10c, MK-06a (Chris) |
| Sat Dec 19 | - | - | - | review (remote) (Brandon); prep (remote) (Audrey) |
| Sun Dec 20 | - | - | - | CAM review (remote) (Brandon); prep (remote) (Audrey) |
| Mon Dec 21 | Josh, Audrey | - | bench: MK-17b, MK-20a, MK-20c (Josh); **assembly: cabinet rails** (Josh, Audrey); 101 CTB favor session (Josh (if 101 CTB agrees)) | CAM MK-15c, MK-12 (Audrey); CAM MK-06a, MK-03s (Josh); video review (remote) (Ronnie, Chris) |
| Tue Dec 22 | Josh | - | bench: MK-01, MK-09a, MK-09c, MK-09d, MK-09f, MK-09g, MK-02c, MK-02e, MK-12, MK-15a (Josh) | video and CAM review (remote) (Brandon) |
| Wed Dec 23 | - | - | - | video review (remote) (Ronnie, Chris); video and CAM review (remote) (Brandon) |
| Thu Dec 24 | BYU holiday | | | |
| Fri Dec 25 | BYU holiday | | | |
| Mon Dec 28 | Josh, Audrey | - | bench: MK-16, MK-15b (Audrey); bench: MK-09e, MK-18b, MK-22a, MK-02d, MK-11a, MK-11b, MK-16 (Josh) | video and CAM review (remote) (Brandon) |
| Tue Dec 29 | - | - | - | video and CAM review (remote) (Brandon) |
| Wed Dec 30 | - | - | - | video review (remote) (Ronnie, Chris); video and CAM review (remote) (Brandon) |
| Thu Dec 31 | BYU holiday | | | |
| Fri Jan 1 | BYU holiday | | | |
| Mon Jan 4 | Chris, Josh, Audrey | - | bench: MK-02b, MK-04 (Chris); **assembly: S1 frame** (Chris, Josh); **assembly: cabinet wiring** (Josh, Audrey) | video and CAM review (remote) (Brandon) |
| Tue Jan 5 | Chris | - | **assembly: cabinet wiring** (Chris); **assembly: gas panel** (Chris) | video and CAM review (remote) (Brandon) |
| Wed Jan 6 | Chris, Josh, Audrey, Ronnie | ST-25Y MK-06a, MK-10a (3.5 h, Chris, Josh, Ronnie); DM-1 MK-22b (2.6 h, Chris); VF-4 E1 box, MK-10a, MK-10c (7.0 h, Audrey, Josh) | bench: MK-22b (Chris); bench: MK-10a, E1 box (Audrey); bench: E1 box, MK-02a (Ronnie) | video and CAM review (remote) (Brandon) |
| Thu Jan 7 | Chris, Josh, Audrey, Ronnie | ST-25Y MK-03s, MK-06a, MK-19b, MK-21a (4.3 h, Chris, Josh); VF-4 MK-10c, MK-19b, MK-21a (4.5 h, Audrey, Chris, Josh) | bench: MK-10c (Chris); bench: MK-06a, MK-03s, MK-19b, MK-21a (Audrey); bench: MK-21a, MK-03, MK-05, MK-07 (Ronnie); **assembly: S1 optics** (Ronnie) | video and CAM review (remote) (Brandon) |
| Fri Jan 8 | Chris, Josh, Audrey | DM-1 MK-15c (3.5 h, Audrey, Josh) | bench: MK-15c (Audrey); **assembly: S1 optics** (Chris, Josh) | video and CAM review (remote) (Brandon) |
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
  in at the middle of today's lead time, ordered Dec 17.
- **Then FT-1's pieces,** in what is left after that.
- **Hours:** 7 h a day on the break's working days for whoever is in, and 4 h a day each from Jan 6, around classes.
- **Arrivals:**
  - The McMaster stock arrives Mon Dec 21 (ordered Dec 17). MK-06a's and MK-10a's tubes arrive Fri Dec 18 if the
    101 CTB session happens.
  - The OSH Cut pieces arrive Tue Dec 22 (will-call in Spanish Fork). The SendCutSend CNC pieces also arrive Tue Dec 22,
    and the SendCutSend sheet pieces Mon Dec 28.
  - Each Xometry piece arrives on its own estimate, Jan 4-7.
  - The cabinet's DIN-rail parts from AutomationDirect arrive Mon Dec 21. The box (E1) is assumed in on Jan 4, because
    its page gives no lead time.
- **Left out:** the pieces waiting on a decision (MK-08a-e on the feed piston, issue 422; MK-15d on MON5), and FT-1T3's
  and FT-1V's pieces.

## Work that needs no shop

| Work | Who | When | Notes |
|---|---|---|---|
| Place the orders | Sterling | Thu Dec 17 | [`order-now.md`](order-now.md): the "order now" group, the rows due Dec 17, SendCutSend's two CNC pieces before 12:00 PM Pacific, the six Xometry pieces after a fresh quote, and the McMaster stock |
| Check the order list and the buy-or-make table | Brandon | Sat Dec 19 | against `parts.csv` and the vendor pages; comments on issue 455 |
| Receiving checklist | Audrey | Dec 19-20 (remote) | what to measure on each bought piece, from its drawing |
| Receive and check each delivery | Josh and Audrey | as each lands: Dec 21-22, Dec 28, Jan 4-7 | photos and a POV video of each. Unbox each used one-off (L1, L3, L4, L5b, G5) the day it lands, and check it while it can still be returned |
| CAM and simulation for the pieces kept for January | Chris (Dec 17-18), Josh and Audrey (Dec 21), Brandon (Dec 20, then before each shop day) | by Tue Jan 5 | simulate in CAMotics or NC Viewer. The set-up sheets are in [`../fab/out/setup-sheets.md`](../fab/out/setup-sheets.md). Every January program should be proven in simulation before Jan 6 |
| Fit-check prints | Chris | Thu Dec 17 on 117 EB's printers (its last open day), then the lab's H2D | window stack MK-02a/d/e, beam-tube half-shells MK-10a, T3 block and heater plate MK-24/25, T3 nozzle and collector MK-27a/c. If 101 CTB happens, also two Ø88.8 end plugs for MK-10a |
| Bench work on the bought pieces | Josh | Dec 22 (SendCutSend CNC and OSH Cut), Dec 28 (SendCutSend sheet), Jan 4-7 (Xometry) | deburr and check each piece, and tap MK-09g's three M5 holes by hand |
| Cabinet: DIN rails cut and loaded, labeled and pre-wired | Josh and Audrey | Mon Dec 21 | AutomationDirect's rail parts (C6), in on Dec 21 if ordered Dec 17. This needs no enclosure, laser or frame |
| Cabinet: enclosure, supplies, relays and the Pi I/O node (C2-C6, C6b) | Josh, Audrey and Chris | Jan 4-5 | once its parts are in: the supplies (C5) and the 80/20 table (C6b) about Jan 4 |
| Gas panel (G1, G3, G7, G10, G10d) | Chris | Tue Jan 5 | G7's valves and G10's hardware have no part chosen yet, so they are assumed in Jan 4. Choosing them on Dec 17 would move the panel into the break. No argon until FT-0 |
| 80/20 frame and bench (B1, B2) | Chris and Josh | Mon Jan 4 | the lengths are ordered cut only, so tap their ends by hand at the bench. The bench (B1) lands about Dec 28 |
| Reviewing the build videos | Brandon (each working day), Ronnie and Chris (Dec 21, 23, 30) | within a day | comments on issue 455 |

## Orders: what this schedule needs, and when

The full list is [`order-now.md`](order-now.md). For this schedule:

- **Thu Dec 17 (Sterling, through ME Orders):**
  - The "order now" group (23 rows, about $21,500) and the "order soon" rows due Dec 17.
  - **SendCutSend CNC, before its 12:00 PM Pacific cut-off:** MK-09c (4 pieces) and MK-09g (2 pieces), $627.36. They
    are in hand about Tue Dec 22 ([`order-now.md` section 5b](order-now.md#5b-cnc-pieces-bought-outside-follow-up-of-dec-16-no-shop-access-dec-18---jan-5)).
  - **Xometry, after a fresh quote:** MK-02a, MK-02b, MK-03, MK-04, MK-05 (10 pieces) and MK-07, about $1,500 at the
    Dec 11 prices. They are in hand about Jan 4-7. Section 5b gives each piece's tier and date.
  - The outside-cut pieces at OSH Cut and SendCutSend (section 5).
  - The shop stock from McMaster (section 6), now only for the pieces kept for January. MK-06a's and MK-10a's tubes are
    needed by Fri Dec 18 if the 101 CTB session happens.
  - The cabinet's DIN-rail parts from AutomationDirect (C6), which land about Dec 21.
  - The 80/20 lengths, cut only.
  - The Zaber stages, through a requisition (over the P-card's $3,500 limit).
- **Only if the 101 CTB session happens:** the [tooling below](#101-ctb-on-mon-dec-21-if-the-favor-session-happens),
  bought on Dec 17 for Fri Dec 18, or borrowed.
- **These can't arrive before Jan 6:**
  - G10b, the cylinder stand. S22's wall brackets stand in until it comes.
  - MON1, the HQ camera, and MON2's LED.
  - M1e's cordset.
  - S1's IDEC FB3W-413Z box, which takes 27 weeks from the factory. Any in-stock 4-hole box for 22 mm operators takes
    the same switches, and the plan assumes one by Jan 4. The tower light ships in about 15 days. It is needed for full
    power, not for proving the interlocks.
  - MON4's XY mount and SM1T2, 3-4 weeks from Thorlabs' overseas stock. S1's optics go together without the coaxial
    branch, and MON4 is fitted after S1's checks.
  - G1b, the argon regulator. It arrives just after the break, before FT-1 needs it.
- **No date given:** L8b's window and L9's dump. The in-stock fallbacks are in `order-now.md` section 1a.

## Critical path to first tracks and first coupons

Inside the team's control, the path now runs:

1. the Dec 17 orders (SendCutSend before noon Pacific, Xometry after a re-quote);
2. 117 EB's first day, Jan 6: S1's last piece, MK-22b, bored to the collimator measured over the break;
3. S1's optics (Jan 7-8);
4. S1's checks, which need the PC;
5. S2 at full power.

Outside the team's control are the LSO's registration and SOP, the 208/240 V circuit, the chilled-water tie-in and
EHS's review. [`../flat/README.md`](../flat/README.md) found that the critical path runs from the LSO registration and
SOP through S1, S2 and FT-0 to FT-1's powder layers. At its shortest that is 14 working days.

| Step | Earliest | Waits on |
|---|---|---|
| Orders placed | Thu Dec 17 | Sterling (ME Orders); SendCutSend's cut-off is 12:00 PM Pacific; Xometry needs a fresh quote |
| Cabinet rails on the bench | Mon Dec 21 | AutomationDirect's rail parts (C6) |
| SendCutSend CNC and OSH Cut pieces in, then bench work | Tue Dec 22 | the Dec 17 orders |
| 80/20 frame lengths in | about Mon Jan 4 (Dec 28 to Jan 6) | ordered cut only on Dec 17 |
| S1: bench, frame and fiber mast | Mon Jan 4 | the frame lengths and the bench (B1) |
| Cabinet wired; gas panel | Tue Jan 5 | the supplies (C5) and the 80/20 table (C6b) about Jan 4; G7 and G10 (no part chosen yet) |
| Xometry pieces in | about Jan 4-7 | a fresh quote and the order on Dec 17 |
| S1's last shop piece (MK-22b) | Wed Jan 6 | 117 EB's first day; the collimator, which comes with the laser (L1, about Dec 30) |
| S1: laser, head and optics on the bench | Fri Jan 8 | MK-22b; the laser, head, lens and card; the cabinet |
| S1: guide-laser and scanner checks (2 days) | Mon-Tue Jan 11-12 | **a PC with a free PCIe slot (C1: a spare in the lab, or a new one about Jan 8); the LSO's word on guide-laser work** |
| S2: box fitted, interlocks wired and proven | Mon Jan 11 | the box (E1: no date shown, assumed Jan 4; cut on the VF-4 Jan 6-7); MK-10a and MK-10c (Jan 7); an in-stock 4-hole box in place of IDEC's FB3W-413Z (27 weeks) |
| S2: full power into the dump | about Wed Jan 13 | **the LSO's registration and SOP; the 208/240 V circuit; the chilled-water loop (L10w)**; the PATLITE tower light (about 15 days). L10w takes 12-13 business days from its order, so about Jan 11 if ordered Dec 17. With the in-stock ASCO 8210G002 in place of the Bürkert valve it takes days, if the tap gives 0.35 bar or more ([`../cooling/README.md`](../cooling/README.md)) |
| FT-0: in the box, then purge and heat | Tue Jan 12 and Wed Jan 13 | S2's box; FT-0's pieces (Thu Jan 7; MK-03, MK-04, MK-05 and MK-07 from Xometry); argon (G2, a call); the O2 analyzer (G5) |
| **FT-0: first tracks** | **about Thu Jan 14** | S2 at full power; **EHS's review of the aluminum powder work** |
| FT-1: upgrade, re-commission, powder layers (3 days), coupons (2 days) | **about Tue Jan 26** for first coupons | about 7 working days after first tracks; FT-1's pieces (Fri Jan 8); MLK Day (Jan 18) is a BYU holiday |

- **Slack.** FT-0 goes into the box on Tue Jan 12, so the Xometry pieces due about Jan 7 have about two working days in
  hand. S1's optics on Jan 8 lead the PC and the LSO by a working day.
- **What moves first tracks:**
  - the PC and the LSO's word on guide-laser work (each day they slip past Jan 11 moves first tracks a day);
  - the LSO's registration and SOP, the circuit, the chilled water and EHS;
  - MK-22b, if the laser and its collimator land after Jan 5.
- The dates after Jan 6 assume 4 h days for each person, around classes. The step lengths are
  [`../flat/out/schedule_flat.md`](../flat/out/schedule_flat.md)'s, which count full working days. With classes on,
  FT-1's steps may take longer.

## Buy or make the CNC pieces

This summarizes [`out/cnc-compare.md`](out/cnc-compare.md), which has each piece's tightest callout, hours, both vendors'
prices and dates, and the reason for its call.

| Call | Pieces | Cost | In hand |
|---|---|---|---|
| SendCutSend, ordered Dec 17 by 12:00 PM Pacific | MK-09c (4), MK-09g (2) | $627.36 (today's live price) | about Tue Dec 22 |
| Xometry, ordered Dec 17 after a fresh quote | MK-02b, MK-04 (standard); MK-02a, MK-07 (domestic economy); MK-03, MK-05 (10) (economy) | $1,679.22 at the Dec 11 prices | about Jan 4-7 |
| 117 EB from Wed Jan 6 | MK-22b, MK-10a, MK-10c, MK-06a, MK-03s (4), MK-19b (2), MK-21a (2), MK-15c | about 40 h, CAM and bench work included | Jan 6-11 |

- **SendCutSend** machines 6061-T6 only, from the model, to ±.005″ overall ("We do not offer specialized or custom
  tolerancing for milled parts"), and doesn't tap unless asked.
  - Every other piece has a tighter callout (±.0005″ to ±.002″) or isn't 6061: MK-06a is 304 stainless and MK-03s is
    Macor. The comparison lists SendCutSend's live prices for them for reference only.
  - The prices were read live from its configurator with no login, between 23:28 and 23:39 UTC on Dec 16, and include
    its default media-blast finish ([`out/sendcutsend-cnc-2026-12-16.csv`](out/sendcutsend-cnc-2026-12-16.csv)).
  - Order from the STEP files in [`../fab/`](../fab/) and keep the default finish.
- **Xometry** quoted each piece with its drawing, so to its tolerances.
  - Today's re-quote stopped at a "Verification Required" slider captcha on Xometry's sign-in, and the run stopped there
    without trying it.
  - Re-quote from a browser that passes the check, and check each piece's own date before ordering.
  - Its holiday page says CNC orders had to be in by Dec 9 to arrive by Dec 31, so the plan's estimates start at Jan 4.
  - The economy tier is made outside the US, so allow for customs.
- **MK-22b stays in the shop, whatever the price.** Its bore is cut to the collimator's measured diameter + 0.10, and
  the collimator comes with the laser.
- **MK-19b and MK-21a are anodized black for stray light.** The plan counts them done at their last shop session and
  anodizes them after first tracks; the route masks the O-ring groove and the seat. That is a decision to confirm
  (Chris). Otherwise FT-0 waits for an anodizer.
- **A middle way, not costed:** SendCutSend could cut a tight 6061 piece from a model with stock left on its tight
  features, and the shop would finish those features in January.

## 101 CTB on Mon Dec 21 (if the favor session happens)

The building is open 7:30 am - 3:30 pm. With no paid staff, the lab opens only if TJ does it as a personal favor, and we
bring our own tooling. Josh asks him. Chris and Josh settle it on Thu Dec 17, because the stock and any tooling bought
must be ordered that day to be in hand on Fri Dec 18.

**Pieces, in order.** These are manual hours from a desk estimate that no machinist has checked. They come out about
equal to the CNC plan's machine hours, because these pieces are nearly all setups. Someone new to the machines could
take 25-50 % longer.

| # | Piece | h | Steps |
|---|---|---:|---|
| 0 | Start-up | 0.25 | Lay out the tools, tram the vise, set the lathe tool on center. |
| 1 | MK-06a piston rod (FT-0) | 3.0 | Mic the tube's OD (accept 0.497-0.501 in.). Cut 2 blanks about 86.5 long with a tubing cutter. **Lathe**, in an ER collet: face both ends to 84.6 ±0.1, square within 0.05, with a 0.5 x 15° lead-in chamfer on the top end. **Mill**, in a 1/2 in. collet in a hex 5C block: a Ø2.5 x 1.2 dimple 3.0 from the top on one flat, then the three 7 x 6.5 notches on the flats at 60, 180 and 300° with a 1/8 in. carbide end mill. **Lathe:** polish the gland zone with 320, 400 then 600 grit to Ra 0.4. Deburr inside and out. |
| 2 | MK-10a beam tube (S2), lathe work only | the rest of the day, about 3 | Saw to length. Face both ends to 108.9 ±0.2. Bore the Ø92 +0.1/0 x 3.5 counterbore. Hold the 3.18 mm wall on a printed Ø88.8 end plug so the chuck doesn't crush it. Its 4 x M3 holes, and the slit into two half-shells (0.8 mm kerf), wait for 117 EB in January. |

- **Lunch and cleanup:** lunch is 12:15-12:45, and machine cleanup takes 3:00-3:30.
- **MK-09c and MK-09g** would fit instead of MK-10a (about 3.75 h, with a vise stop, R8 collets, 4.2, 5.5 and 6.6 mm
  drills and M5 taps). If the session is certain before SendCutSend's cut-off on Dec 17, making them here saves the
  $627. If it isn't, buy them.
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

**Stock, in hand by Fri Dec 18.** McMaster's pages read "Delivers tomorrow" on Dec 16. Someone has to receive it.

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
- **A:** the plan before the follow-up (117 EB open all break, everything made there), for comparison.

This is a copy of [`out/break-scenarios.md`](out/break-scenarios.md).

<!-- scenarios:start (break_plan.py fills this in) -->
| Plan | People | Hours | S1 | S2 | FT-0 | FT-1 | Assembly done by Jan 15 |
|---|---|---|---|---|---|---|---|
| C: buy as out/cnc-compare.md says (the plan) | Chris + Josh | low | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Mon Jan 11 | S1 frame Mon Jan 4; cabinet rails Mon Dec 21; cabinet wiring Tue Jan 5; gas panel Tue Jan 5; S1 optics Mon Jan 11; S2 box and interlocks Wed Jan 13; FT-0 in the box Thu Jan 14; FT-0 purge and heat Fri Jan 15 |
| C: buy as out/cnc-compare.md says (the plan) | Chris + Josh | expected | Wed Jan 6 | Thu Jan 7 | Mon Jan 11 | after Jan 15 (<1 h left) | S1 frame Mon Jan 4; cabinet rails Wed Dec 23; cabinet wiring Tue Jan 5; gas panel Tue Jan 5; S1 optics Tue Jan 12; S2 box and interlocks Thu Jan 14 |
| C: buy as out/cnc-compare.md says (the plan) | Chris + Josh | high | Wed Jan 6 | Fri Jan 8 | Wed Jan 13 | after Jan 15 (6 h left) | S1 frame Tue Jan 5; cabinet rails Tue Dec 29; cabinet wiring Wed Jan 13; gas panel Fri Jan 15 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey (the plan) | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Mon Jan 4; cabinet rails Mon Dec 21; cabinet wiring Mon Jan 4; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey (the plan) | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Fri Jan 8 | S1 frame Mon Jan 4; cabinet rails Mon Dec 21; cabinet wiring Tue Jan 5; gas panel Tue Jan 5; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey (the plan) | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Mon Jan 11 | S1 frame Mon Jan 4; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Fri Jan 8; S1 optics Mon Jan 11; S2 box and interlocks Wed Jan 13; FT-0 in the box Thu Jan 14; FT-0 purge and heat Fri Jan 15 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey + one more | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Mon Jan 4; cabinet rails Mon Dec 21; cabinet wiring Mon Jan 4; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey + one more | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Fri Jan 8 | S1 frame Mon Jan 4; cabinet rails Mon Dec 21; cabinet wiring Mon Jan 4; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy as out/cnc-compare.md says (the plan) | + Audrey + one more | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Tue Jan 12 | S1 frame Mon Jan 4; cabinet rails Mon Dec 21; cabinet wiring Tue Jan 5; gas panel Tue Jan 5; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: make every CNC piece from Jan 6 | + Audrey (the plan) | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | S1 frame Mon Jan 4; cabinet rails Mon Dec 21; cabinet wiring Mon Jan 4; gas panel Mon Jan 4; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: make every CNC piece from Jan 6 | + Audrey (the plan) | expected | Wed Jan 6 | Thu Jan 7 | Mon Jan 11 | Mon Jan 11 | S1 frame Mon Jan 4; cabinet rails Wed Dec 23; cabinet wiring Mon Jan 4; gas panel Tue Jan 5; S1 optics Mon Jan 11; S2 box and interlocks Tue Jan 12; FT-0 in the box Wed Jan 13; FT-0 purge and heat Thu Jan 14 |
| C: make every CNC piece from Jan 6 | + Audrey (the plan) | high | Thu Jan 7 | Fri Jan 8 | Wed Jan 13 | Fri Jan 15 | S1 frame Mon Jan 4; cabinet rails Tue Dec 29; cabinet wiring Tue Jan 5; gas panel Tue Jan 5; S1 optics Wed Jan 13; S2 box and interlocks Fri Jan 15 |
| C: buy, plus 101 CTB's Dec 21 session (MK-06a; Josh there all day) | + Audrey (the plan) | low | Wed Jan 6 | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | S1 frame Mon Jan 4; cabinet rails Mon Dec 21; cabinet wiring Mon Jan 4; gas panel Mon Jan 4; S1 optics Thu Jan 7; S2 box and interlocks Fri Jan 8; FT-0 in the box Mon Jan 11; FT-0 purge and heat Tue Jan 12 |
| C: buy, plus 101 CTB's Dec 21 session (MK-06a; Josh there all day) | + Audrey (the plan) | expected | Wed Jan 6 | Thu Jan 7 | Thu Jan 7 | Fri Jan 8 | S1 frame Mon Jan 4; cabinet rails Mon Dec 21; cabinet wiring Tue Jan 5; gas panel Tue Jan 5; S1 optics Fri Jan 8; S2 box and interlocks Mon Jan 11; FT-0 in the box Tue Jan 12; FT-0 purge and heat Wed Jan 13 |
| C: buy, plus 101 CTB's Dec 21 session (MK-06a; Josh there all day) | + Audrey (the plan) | high | Wed Jan 6 | Thu Jan 7 | Fri Jan 8 | Mon Jan 11 | S1 frame Mon Jan 4; cabinet rails Tue Dec 22; cabinet wiring Tue Jan 5; gas panel Fri Jan 8; S1 optics Mon Jan 11; S2 box and interlocks Wed Jan 13; FT-0 in the box Thu Jan 14; FT-0 purge and heat Fri Jan 15 |
| A: before the follow-up (117 EB open all break, all made here) | + Audrey (the plan) | low | Mon Dec 28 | Mon Jan 4 | Mon Dec 28 | Mon Dec 28 | S1 frame Mon Jan 4; cabinet rails Wed Dec 23; cabinet wiring Mon Jan 4; gas panel Tue Jan 5; S1 optics Tue Jan 5; S2 box and interlocks Wed Jan 6; FT-0 in the box Thu Jan 7; FT-0 purge and heat Fri Jan 8 |
| A: before the follow-up (117 EB open all break, all made here) | + Audrey (the plan) | expected | Mon Dec 28 | Mon Jan 4 | Wed Dec 30 | Wed Jan 6 | S1 frame Mon Jan 4; cabinet rails Mon Jan 4; cabinet wiring Tue Jan 5; gas panel Tue Jan 5; S1 optics Wed Jan 6; S2 box and interlocks Thu Jan 7; FT-0 in the box Fri Jan 8; FT-0 purge and heat Mon Jan 11 |
| A: before the follow-up (117 EB open all break, all made here) | + Audrey (the plan) | high | Mon Dec 28 | Mon Jan 4 | Wed Jan 6 | Thu Jan 14 | S1 frame Thu Jan 7; cabinet rails Fri Jan 8; cabinet wiring Mon Jan 11; gas panel Fri Jan 8; S1 optics Tue Jan 12; S2 box and interlocks Thu Jan 14; FT-0 in the box Fri Jan 15 |
<!-- scenarios:end -->

- **Buying moves the pieces earlier.** At the expected hours:
  - FT-0's and FT-1's pieces move from Mon Jan 11 to Jan 7-8;
  - S1's optics move from Mon Jan 11 to Fri Jan 8;
  - purge and heat moves from Thu Jan 14 to Wed Jan 13.
- **With Chris and Josh alone,** FT-1's pieces aren't done by Jan 15 at the expected hours.
- **The 101 CTB session moves no date.** It frees about 6 hours in January's first week, which is buffer against the
  high hours.
- **Compared with the plan before the follow-up (A),** the closure moves S1's optics from Wed Jan 6 to Fri Jan 8, and
  purge and heat from Mon Jan 11 to Wed Jan 13.

## Open questions, short enough to paste into Slack

- **Chris:**
  - Can you book 117 EB's ST-25Y, DM-1 and VF-4 for Jan 6-15 tomorrow? The plan uses Jan 6-8.
  - Is it OK to anodize MK-19b and MK-21a after first tracks? Otherwise FT-0 waits for an anodizer.
  - When the laser lands (about Dec 30), can someone measure the collimator, so MK-22b's bore is set before Jan 6?
  - How many hours a day can you give from Jan 6? The plan assumes 4.
- **Josh:**
  - Will TJ open 101 CTB on Mon Dec 21 as a favor? We need to know by Thu Dec 17 morning, so the stock and tooling can
    be ordered for Fri Dec 18.
  - Do you have MFGEN 220 or ME EN 382, for 101 CTB's manual machines?
  - Are you free on Thu Dec 17? The plan has you in on Dec 21-22, Dec 28 and Jan 4. Does that work?
  - Which 117 EB machines are you signed off on?
- **Audrey:**
  - Which days and hours can you be in? The plan has you in on Dec 21, Dec 28 and Jan 4, then 4 h a day from Jan 6.
  - Can you write the receiving checklist on Dec 19-20?
  - Which 117 EB machines are you signed off on?
- **Brandon:**
  - Can you check `order-now.md` and `out/cnc-compare.md` on Sat Dec 19, and the January CAM on Sun Dec 20?
  - What time of day suits you for reviewing each working day's video?
- **Ronnie:**
  - Are you in from Wed Jan 6? The plan has you at 117 EB, the bench and S1's optics on Jan 6-7 and Jan 11.
  - Do the video reviews on Dec 21, 23 and 30 work for you?
- **Michael Keyes:**
  - If 117 EB's lights are on any day between Dec 18 and Jan 5, could you let Chris or Josh know?
  - Can a lab assistant sign Josh, Audrey and Ronnie off on the Haas machines in the first week of classes?
- **Jacob, Carl and Gage:**
  - Can any of you be in between Dec 21 and Jan 15? Which days?
- **Sterling:**
  - Can the "order now" group, the Dec 17 rows and SendCutSend's two pieces go to ME Orders tomorrow, with
    SendCutSend's before 12:00 PM Pacific?
  - Can you re-quote the six Xometry pieces? The run's sign-in stopped at a captcha.
  - Is there a spare Windows PC with a free PCIe slot in the lab, for the RTC4 card?
  - Are there any dates yet from the LSO (registration and SOP), EHS (powder review) and Facilities (the circuit and
    the chilled-water tie-in)?
  - Is CB 154 open to the team on the break's working days? Where do packages land while the department is closed?
- **Anyone:** is MK-09g's design frozen? Its notes say MK-09's FEA is to be re-run, and SendCutSend would cut it on
  Dec 17.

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
    Dec 16.
  - Each person gives 7 h on the break's working days, and 4 h a day from Jan 6, around classes. Ronnie from Jan 6 is
    an assumption.
  - Jacob, Carl and Gage are the open slot.
- **Machines:** one person per machine at a time.
- **Parts:** an order placed Dec 17 arrives in the middle of today's lead time ([`order-now.md`](order-now.md)). A row
  whose page gives no lead time is assumed in by Jan 4.
- **Buy or make:** [`cnc_compare.py`](cnc_compare.py)'s rules ([`out/cnc-compare.md`](out/cnc-compare.md)).
  - SendCutSend was read live on Dec 16.
  - Xometry's prices are the Dec 11 quotes. Its dates are estimates: production days from Dec 17, plus shipping, and
    not before Jan 4.
- **Not modeled:**
  - ME Orders' own turnaround: allow a working day before each order-by date.
  - Machine sign-off and training time.
  - Travel between 117 EB and CB 154.
  - The approvals' own dates.
  - Customs on Xometry's economy tier.
