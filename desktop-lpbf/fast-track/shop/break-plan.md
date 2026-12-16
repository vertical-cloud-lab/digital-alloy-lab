# Winter-break build schedule: Thu Dec 17, 2026 to Wed Jan 6, 2027

Issue 455. This turns PR 466's shop plan into a day-by-day plan for the break. It covers what gets made when, on which
machine, by whom and with what supervision, and what has to be ordered by when. It is a draft for the people named
below to confirm. **Nothing is booked or ordered yet.** ME Orders and approvals are Sterling's.

- **Orders:** [`order-now.md`](order-now.md) groups every part into order now, order soon and wait, with today's
  stock, lead times and order-by dates.
- **Every session:** [`out/break-days.md`](out/break-days.md) gives each session's machine, pieces, low, expected and
  high hours, person and supervision. The same sessions are in [`out/break-plan.csv`](out/break-plan.csv), and in
  [`out/break-plan.ics`](out/break-plan.ics) to import into a calendar.
- **Scenarios:** [`out/break-scenarios.md`](out/break-scenarios.md). [`break_plan.py`](break_plan.py) writes all of
  these.
- **Video:** every shop, bench and assembly session is filmed on the neck-mounted first-person (POV) camera,
  conversations with lab TAs included (Slack #lpbf-build, Dec 16). The remote reviews below work from those videos.

## Short answer

- **The shop work fits in the break with three people.** In the plan, Josh and Audrey are in on the eight BYU working
  days from Dec 21 to Jan 5, and Chris on Dec 17-18 and Jan 4-6. At the expected hours, S1-FT-1's pieces are done on
  these dates:
  - S1: Mon Dec 28, when the SendCutSend pieces arrive;
  - FT-0: Wed Dec 30;
  - S2: Mon Jan 4, once the box is in;
  - FT-1: Tue Jan 5.

  That is about 104 hours of people's time in the shop (65 at the low end, 157 at the high end), the box included,
  plus about 8 hours of unattended printing and 38 hours of assembly. At the high hours, FT-1 has about 12 hours left
  on Jan 6. With Chris and Josh alone, FT-0 and FT-1 aren't done by Jan 6 even at the expected hours.
- **The shop isn't the critical path. Parts and approvals are.**
  - The 80/20 frame lengths are due about Jan 4 (Dec 28 at best, Jan 6 at worst), so S1's assembly is on Jan 4-5.
  - S1's guide-laser checks need a Windows PC with a free PCIe slot. That is a spare in the lab, or a new one about
    Jan 8.
  - S2's full power waits on the LSO's registration and SOP, the 208/240 V circuit and the chilled-water tie-in.
  - First tracks also wait on EHS's review of the powder work.
- **By Jan 6:**
  - S1's frame (Jan 4) and its laser, cabinet and optics (Jan 5) are assembled.
  - S2's box and interlocks are about two person-hours short.
- **Earliest first tracks (FT-0): about Wed Jan 13. Earliest first coupons (FT-1): about Mon Jan 25.** Both dates
  hold only if every approval clears by Jan 6, the chilled-water parts are ordered Dec 17, and the break's pace goes on
  into term. See [the critical path](#critical-path-to-first-tracks-and-first-coupons).
- **If 117 EB is closed over the break:**
  - S1's pieces slip from Dec 28 to Jan 4.
  - FT-0 and FT-1 still have about 7 and 4 hours left on Jan 6.
  - No assembly gets done by Jan 6.
  - First tracks slip less than that, because the approvals and the chilled water come later still.
- **Remote work:**
  - Brandon checks the order list (Dec 19) and Monday's CAM (Dec 20), then each shop day's video and the next day's
    programs.
  - Ronnie and Chris review the milestone videos.
  - Audrey prepares remotely on Dec 19-20.

## People

| Person | In person | Remote | In this plan | To confirm |
|---|---|---|---|---|
| Chris | Dec 17; Dec 18 until midday; back about Jan 4 | reviews videos now and then | Dec 17-18: CAM, prints, 117 EB bookings, the DM-1 hand-off video. Jan 4-6: the box on the VF-4, then assembly | hours on Jan 4-6 |
| Josh | Dec 21-23, and Dec 28 on, outside BYU holidays | - | the DM-1, ST-25Y and VF-4 sessions, bench work, assembly | Dec 17; about 7 h a day; machine sign-offs |
| Audrey | "a lot" from Sat Dec 19 | yes | Dec 19-20 remote prep; lab sessions on every working day from Dec 21 (7 h assumed, half of Jan 6) | her days and hours; sign-offs; weekends |
| Brandon | - | from Dec 19: videos, drawings, CAM, the order list | the order list (Dec 19), Monday's CAM (Dec 20), then the videos and programs each shop day | time of day for reviews |
| Ronnie | away until classes start; maybe between Christmas and Jan 6 | reviews videos | milestone video reviews (Dec 21, 23, 30) | any day in person |
| Michael Keyes | works in 117 EB | - | access and sign-off over the break, if he can (not confirmed) | 117 EB's break hours |
| Jacob, Carl, Gage | unknown | unknown | the open slot in the "+ one more" scenario | availability |
| Sterling | - | - | orders through ME Orders, approvals | - |

Audrey makes the plan's third person, so the earlier "+1 person" scenario is now the base plan. The open slot stays
for whichever of Jacob, Carl, Gage or Ronnie can come in.

## Labs and supervision

- **ME prototyping lab, 117 EB:** the Haas ST-25Y, DM-1 and VF-4, and the ShopSabre router.
  - Semester hours are Mon-Fri 8:15-5, closed Tue 10:30-noon. The break hours are unknown: a photo of the posted sign
    is coming, and an email to the supervisor is drafted.
  - After hours, access is by permission from the lab's supervisor or Dave Laws.
  - The plan caps each machine at 7 h a day (5.5 h on Tuesdays) and runs one person per machine. A 117 EB lab
    assistant runs or signs off each Haas session.
- **101 CTB machining lab:**
  - Book at least 2 h ahead. A TA lets you in, one person per project, and a staff member has to meet us there.
  - Its manual machines need MFGEN 220 or ME EN 382.
  - The base plan doesn't use it. It is the fallback if 117 EB is closed (see below). Carl has contacted them.
- **CB 154 (the build's lab): bench work, wiring and assembly.** No laser and no powder before the approvals, so
  nothing beyond the lab's own rules. Whether CB 154 is open over the break is one of the questions below.
- **Lab printers:** prints run unattended. Read each printer's nozzle diameters before sending.

## The schedule, one line a day

Expected hours, scenario A (117 EB keeps its semester hours on BYU working days), with Chris, Josh and Audrey. This is
a copy of [`out/break-summary.md`](out/break-summary.md). [`out/break-days.md`](out/break-days.md) splits each day
into sessions, with the low, expected and high hours and the supervision.

<!-- summary:start (break_plan.py fills this in) -->
| Date | In person | 117 EB machines (pieces, expected h) | Bench, prints and assembly | Remote and desk |
|---|---|---|---|---|
| Thu Dec 17 | Chris | - | H2D prints MK-18a; fit-check prints (Chris) | CAM MK-09c, MK-09g, MK-22b (Chris); orders (Sterling); bookings (Chris) |
| Fri Dec 18 | Chris | - | bench: MK-18a (Chris); hand-off (Chris) | CAM MK-22b, MK-02a, MK-02b (Chris) |
| Sat Dec 19 | - | - | - | review (remote) (Brandon); prep (remote) (Audrey) |
| Sun Dec 20 | - | - | - | CAM review (remote) (Brandon); prep (remote) (Audrey) |
| Mon Dec 21 | Josh, Audrey | ST-25Y MK-02a, MK-02b (3.6 h, Audrey); DM-1 MK-09c, MK-09g, MK-22b (6.4 h, Josh) | bench: MK-09g, MK-22b (Audrey); bench: MK-09c, MK-09g (Josh) | CAM MK-02b, MK-10a (Audrey); video review (remote) (Ronnie, Chris) |
| Tue Dec 22 | Josh, Audrey | VF-4 MK-10a, MK-10c (4.9 h, Audrey, Josh); ST-25Y MK-10a (1.2 h, Josh) | bench: MK-02a (Audrey); bench: MK-01, MK-09a, MK-09d, MK-09f (Josh) | CAM MK-10c (Audrey); CAM MK-10a (Josh); video and CAM review (remote) (Brandon) |
| Wed Dec 23 | Josh, Audrey | ST-25Y MK-06a, MK-19b, MK-21a (4.8 h, Audrey, Josh); VF-4 MK-19b, MK-21a (2.7 h, Audrey, Josh) | H2D prints MK-17b, MK-20a, MK-20c; bench: MK-02a, MK-02b, MK-10a, MK-10c, MK-02c, MK-02e (Josh) | CAM MK-06a (Audrey); video review (remote) (Ronnie, Chris); video and CAM review (remote) (Brandon) |
| Thu Dec 24 | BYU holiday | | | |
| Fri Dec 25 | BYU holiday | | | |
| Mon Dec 28 | Josh, Audrey | ST-25Y MK-03s, MK-04, MK-06a (5.1 h, Audrey, Josh) | bench: MK-09e, MK-18b, MK-22a, MK-02d (Josh) | CAM MK-03s, MK-05 (Audrey); CAM MK-04 (Josh); video and CAM review (remote) (Brandon) |
| Tue Dec 29 | Josh, Audrey | ST-25Y MK-05, MK-07 (4.5 h, Audrey, Josh); DM-1 MK-03 (2.6 h, Audrey) | bench: MK-06a, MK-04, MK-03s (Audrey) | CAM MK-03 (Audrey); CAM MK-05, MK-07 (Josh); video and CAM review (remote) (Brandon) |
| Wed Dec 30 | Josh, Audrey | DM-1 MK-15c (0.6 h, Audrey) | bench: MK-11a, MK-11b, MK-16 (Audrey); bench: MK-03s, MK-05, MK-07, MK-19b, MK-21a, MK-03, MK-17b, MK-20a, MK-20c, MK-11a (Josh) | CAM MK-15c (Audrey); video review (remote) (Ronnie, Chris); video and CAM review (remote) (Brandon) |
| Thu Dec 31 | BYU holiday | | | |
| Fri Jan 1 | BYU holiday | | | |
| Mon Jan 4 | Chris, Josh, Audrey | VF-4 E1 box (4.0 h, Chris); DM-1 MK-15c (2.9 h, Audrey) | bench: E1 box (Chris); **assembly: S1 frame** (Chris, Josh, Audrey) | CAM MK-12 (Audrey); video and CAM review (remote) (Brandon) |
| Tue Jan 5 | Chris, Josh, Audrey | - | bench: MK-15c, MK-12, MK-15a, MK-15b (Audrey); **assembly: S1 optics** (Chris, Josh) | CAM MK-12 (Audrey); video and CAM review (remote) (Brandon) |
| Wed Jan 6 | Chris, Josh, Audrey | - | **assembly: S2 box and interlocks** (Chris, Josh, Audrey) | video and CAM review (remote) (Brandon) |
<!-- summary:end -->

How the plan is filled ([`break_plan.py`](break_plan.py)):

- **Shop work first.** S1-FT-0's shop pieces go first, in [`out/queue.md`](out/queue.md)'s order. A piece's CAM comes
  before its first machine step, and its bench step after its last.
- **Then assembly.** It goes into the time that is left, once its parts are in (the middle of today's lead time,
  ordered Dec 17) and its state's pieces are done.
- **Then FT-1's pieces,** in what is left after that.
- **Arrivals:**
  - Stock is in on Mon Dec 21 (McMaster, ordered Dec 17).
  - The OSH Cut pieces are in on Tue Dec 22 (will-call in Spanish Fork), and the SendCutSend pieces on Mon Dec 28.
  - The box (E1) is assumed in on Jan 4: its page gives no lead time.
- **Left out:** the pieces waiting on a decision (MK-08a-e on the feed piston, issue 422; MK-15d on MON5), and FT-1T3's
  and FT-1V's pieces.

## Work that needs no shop

| Work | Who | When | Notes |
|---|---|---|---|
| Check the order list against `parts.csv` and the vendor pages | Brandon | Sat Dec 19 | comments on issue 455 |
| CAM, and checking the programs in [`../fab/gcode/`](../fab/gcode/) | Chris (Dec 17-18), Audrey (Dec 19-20), Brandon (Dec 20, then before each shop day) | before each machine day | simulate in CAMotics or NC Viewer. The set-up sheets are in [`../fab/out/setup-sheets.md`](../fab/out/setup-sheets.md) |
| Fit-check prints on the lab printers | Chris | Thu Dec 17 | window stack MK-02a/d/e, beam-tube half-shells MK-10a, T3 block and heater plate MK-24/25, T3 nozzle and collector MK-27a/c |
| Bench work: deburring, tapping, inserts, potting | Josh and Audrey | after each machine step | in the day-by-day table |
| Wiring the control cabinet on the bench (C6's rails, breakers and supplies; the Pi I/O node C2-C3) | whoever is free, or the open slot | once its parts are in (Dec 21-23 for those in stock) | doesn't need the laser or the frame |
| 80/20 frame and bench | Chris, Josh, Audrey | Jan 4, or as soon as the lengths land | order the lengths cut only, and tap the ends in the shop |
| Reviewing the build videos | Brandon (each shop day), Ronnie and Chris (Dec 21, 23, 30) | within a day | comments on issue 455 |

## Orders: what this schedule needs, and when

The full list is [`order-now.md`](order-now.md). For this schedule:

- **Thu Dec 17:**
  - The "order now" group and the "order soon" rows due Dec 17.
  - The 80/20 lengths, cut only.
  - The shop stock from McMaster ([`order-now.md` section 6](order-now.md#6-stock-for-the-pieces-made-in-the-shop)).
  - The outside-cut pieces at OSH Cut and SendCutSend.
  - The Zaber stages, through a requisition (over the P-card's $3,500 limit).
- **Can't arrive before Jan 6:**
  - G10b, the cylinder stand. S22's wall brackets stand in until it comes.
  - MON1, the HQ camera, and MON2's LED.
  - M1e's cordset.
  - S1's IDEC FB3W-413Z box: 27 weeks from the factory. Any in-stock 4-hole box for 22 mm operators takes the same
    switches, and the plan assumes one by Jan 4. The tower light ships in about 15 days. It is needed for full power,
    not for proving the interlocks.
  - MON4's XY mount and SM1T2: 3-4 weeks from Thorlabs' overseas stock. S1's optics go together without the coaxial
    branch, and MON4 is fitted after S1's checks.
  - G1b, the argon regulator, arrives just after the break, before FT-1 needs it.
- **No date given:** L8b's window and L9's dump. The in-stock fallbacks are in `order-now.md` section 1a.

## Critical path to first tracks and first coupons

Inside the team's control, the path runs:

1. the Dec 17 orders;
2. the 80/20 frame;
3. S1's assembly;
4. S1's checks, which need the PC;
5. S2 at full power.

Outside the team's control are the LSO's registration and SOP, the 208/240 V circuit, the chilled-water tie-in and
EHS's review. As [`../flat/README.md`](../flat/README.md) found, the critical path runs from the LSO registration and
SOP through S1, S2 and FT-0 to FT-1's powder layers, which is 14 working days at its shortest. The shop pieces finish
with days to spare in scenario A.

| Step | Earliest | Waits on |
|---|---|---|
| Orders placed | Thu Dec 17 | Sterling (ME Orders) |
| S1's shop pieces | Mon Dec 28 | stock on Dec 21; the SendCutSend pieces on Dec 28 |
| 80/20 frame lengths in | about Mon Jan 4 (Dec 28 to Jan 6) | ordered cut only on Dec 17 |
| S1: bench, frame and fiber mast | Mon Jan 4 | the frame lengths and the bench (B1) |
| S1: laser, cabinet and optics on the bench | Tue Jan 5 | the laser (Dec 28-30), head, lens and card; the cabinet (C6) |
| S1: guide-laser and scanner checks (2 days) | Jan 7-8 with a spare PC; about Jan 11-12 with a new one | **a PC with a free PCIe slot (C1); the LSO's word on guide-laser work** |
| S2: box fitted, interlocks wired and proven | Thu Jan 7 (2 person-hours left on Jan 6) | the box (E1: no date shown; assumed Jan 4); an in-stock 4-hole box in place of IDEC's FB3W-413Z (27 weeks) |
| S2: full power into the dump | about Tue Jan 12 | **the LSO's registration and SOP; the 208/240 V circuit; the chilled-water loop (L10w)**; the PATLITE tower light (about 15 days). The coaxial photodiode (MON4) can follow.  L10w takes 12-13 business days from its order, so about Jan 11 if ordered Dec 17. With the in-stock ASCO 8210G002 in place of the Bürkert valve it takes days, if the tap gives 0.35 bar or more ([`../cooling/README.md`](../cooling/README.md)) |
| FT-0: in the box, then purge and heat | Fri Jan 8 and Mon Jan 11 | S2's box; argon (G2, a call); the O2 analyzer (G5) |
| **FT-0: first tracks** | **about Wed Jan 13** | S2 at full power; **EHS's review of the aluminum powder work** |
| FT-1: upgrade, re-commission, powder layers (3 days), coupons (2 days) | **about Mon Jan 25** for first coupons | about 7 working days after first tracks; MLK Day (Jan 18) is a BYU holiday |

The dates after Jan 6 assume full days, like the break's, once classes start. With classes on, expect them later.
The step lengths are [`../flat/out/schedule_flat.md`](../flat/out/schedule_flat.md)'s.

## If 117 EB is closed over the break

This is scenario B: 117 EB closed from Sat Dec 19 until Mon Jan 4.

| | Scenario A (open) | Scenario B (closed Dec 19 - Jan 3) |
|---|---|---|
| S1's pieces | Mon Dec 28 | Mon Jan 4 |
| S2's pieces | Mon Jan 4 (the box) | Tue Jan 5 |
| FT-0's pieces | Wed Dec 30 | about 7 h left on Jan 6 |
| FT-1's pieces | Tue Jan 5 | about 4 h left on Jan 6 |
| Assembly by Jan 6 | S1's frame and optics | none: Jan 4-6 go to the machines |

**What slips:**

- The shop pieces slip by about a week.
- The assembly slips by about three working days: S1's frame and optics move to about Jan 7-8, and the box and
  interlocks to about Jan 11.
- First tracks slip by less, perhaps a day or two, if the chilled-water loop and the approvals are what holds them up.
  If those clear early, the closure costs about three working days.

**Ways around a closure:**

- Ask the lab's supervisor, Dave Laws or Michael Keyes for after-hours access on the break's working days.
- Send more pieces out. OSH Cut and SendCutSend run through the break (2-7 business days). Xometry's holiday dates for
  CNC have passed.
- Use 101 CTB's manual machines with a TA, for the people who have MFGEN 220 or ME EN 382.
- Do the no-shop work first: CAM, prints, cabinet wiring and the 80/20 frame.

## Scenarios

When each state's shop pieces are done, and how far the assembly gets by Jan 6. This is a copy of
[`out/break-scenarios.md`](out/break-scenarios.md).

<!-- scenarios:start (break_plan.py fills this in) -->
| Lab | People | Hours | S1 | S2 | FT-0 | FT-1 | Assembly done by Jan 6 |
|---|---|---|---|---|---|---|---|
| A | Chris + Josh | low | Mon Dec 28 | Mon Jan 4 | Mon Jan 4 | Tue Jan 5 | S1 frame Tue Jan 5; S1 optics Wed Jan 6 |
| A | Chris + Josh | expected | Mon Dec 28 | Mon Jan 4 | after Jan 6 (8 h left) | after Jan 6 (9 h left) | none |
| A | Chris + Josh | high | Mon Dec 28 | Tue Jan 5 | after Jan 6 (59 h left) | after Jan 6 (12 h left) | none |
| A | + Audrey (the plan) | low | Mon Dec 28 | Mon Jan 4 | Mon Dec 28 | Mon Dec 28 | S1 frame Mon Jan 4; S1 optics Tue Jan 5; S2 box and interlocks Wed Jan 6 |
| A | + Audrey (the plan) | expected | Mon Dec 28 | Mon Jan 4 | Wed Dec 30 | Tue Jan 5 | S1 frame Mon Jan 4; S1 optics Tue Jan 5 |
| A | + Audrey (the plan) | high | Mon Dec 28 | Mon Jan 4 | Wed Jan 6 | after Jan 6 (12 h left) | none |
| A | + Audrey + one more | low | Mon Dec 28 | Mon Jan 4 | Mon Dec 28 | Mon Dec 28 | S1 frame Mon Jan 4; S1 optics Tue Jan 5; S2 box and interlocks Wed Jan 6 |
| A | + Audrey + one more | expected | Mon Dec 28 | Mon Jan 4 | Mon Dec 28 | Mon Dec 28 | S1 frame Mon Jan 4; S1 optics Tue Jan 5; S2 box and interlocks Wed Jan 6 |
| A | + Audrey + one more | high | Mon Dec 28 | Mon Jan 4 | Wed Dec 30 | Mon Jan 4 | S1 frame Mon Jan 4; S1 optics Tue Jan 5 |
| B | Chris + Josh | low | Mon Jan 4 | Mon Jan 4 | after Jan 6 (<1 h left) | after Jan 6 (2 h left) | none |
| B | Chris + Josh | expected | Mon Jan 4 | Wed Jan 6 | after Jan 6 (14 h left) | after Jan 6 (4 h left) | none |
| B | Chris + Josh | high | Tue Jan 5 | after Jan 6 (3 h left) | after Jan 6 (56 h left) | after Jan 6 (12 h left) | none |
| B | + Audrey (the plan) | low | Mon Jan 4 | Mon Jan 4 | Tue Jan 5 | Tue Jan 5 | S1 frame Tue Jan 5; S1 optics Wed Jan 6 |
| B | + Audrey (the plan) | expected | Mon Jan 4 | Tue Jan 5 | after Jan 6 (7 h left) | after Jan 6 (4 h left) | none |
| B | + Audrey (the plan) | high | Tue Jan 5 | Wed Jan 6 | after Jan 6 (26 h left) | after Jan 6 (6 h left) | none |
| B | + Audrey + one more | low | Mon Jan 4 | Mon Jan 4 | Tue Jan 5 | Tue Jan 5 | S1 frame Tue Jan 5; S1 optics Wed Jan 6 |
| B | + Audrey + one more | expected | Mon Jan 4 | Tue Jan 5 | Wed Jan 6 | after Jan 6 (<1 h left) | S1 frame Tue Jan 5 |
| B | + Audrey + one more | high | Tue Jan 5 | Wed Jan 6 | after Jan 6 (22 h left) | after Jan 6 (6 h left) | none |
<!-- scenarios:end -->

## Open questions, short enough to paste into Slack

- **Chris:**
  - Can you book the ST-25Y, DM-1 and VF-4 for Dec 21-23, Dec 28-30 and Jan 4-6 tomorrow, and ask 117 EB for its
    break hours?
  - Who can sign Josh and Audrey off on the Haas machines over the break?
  - Are Jan 4-6 full days for you?
- **Josh:**
  - Are you free on Thu Dec 17?
  - Can you do about 7 h a day on Dec 21-23, Dec 28-30 and Jan 4-5?
  - Which 117 EB machines are you signed off on?
- **Audrey:**
  - Which days and hours can you be in from Dec 19? The plan assumes 7 h on each BYU working day from Dec 21 to Jan 5,
    and half of Jan 6.
  - Which 117 EB machines are you signed off on? Do you have MFGEN 220 or ME EN 382, for 101 CTB's manual machines?
  - On Dec 19-20, can you get into CB 154, or should those days stay remote (drawings and programs)?
- **Brandon:**
  - Can you check `order-now.md` on Sat Dec 19, and Monday's CAM and programs on Sun Dec 20?
  - From Dec 22, what time of day suits you for reviewing each shop day's video?
- **Ronnie:**
  - Is there any day between Dec 28 and Jan 5 when you could be in person?
  - Do the video reviews on Dec 21, 23 and 30 work for you?
- **Michael Keyes:**
  - Is 117 EB open on Dec 21-23, Dec 28-30 and Jan 4-5, and what are its hours?
  - Can you or another lab assistant run or sign off the Haas sessions on those days?
- **Jacob, Carl and Gage:**
  - Can any of you be in between Dec 21 and Jan 6? Which days?
  - Carl: what did 101 CTB say, and can a staff member meet us there?
- **Sterling:**
  - Can the "order now" group and the Dec 17 rows go to ME Orders tomorrow?
  - Is there a spare Windows PC with a free PCIe slot in the lab, for the RTC4 card?
  - Are there any dates yet from the LSO (registration and SOP), EHS (powder review) and Facilities (the circuit and
    the chilled-water tie-in)?
  - Is CB 154 open for bench work and assembly over the break?

## Method and assumptions

- **Days:** BYU working days only.
  - BYU's HR holiday schedule closes Dec 24-25 and Dec 31 - Jan 1.
  - Winter classes start Wed Jan 6, 2027 (BYU's academic calendar), so Jan 6 counts as a half day.
  - Weekends are remote work only.
- **Hours:** from PR 466's recommended mix ([`route.py`](route.py)), in low, expected and high. The box (E1) adds VF-4
  4 h and bench 2 h. The assembly steps are this plan's estimates, about a working day of two people each.
- **People:**
  - Only the windows given on issue 455 carry work: Chris and Josh, plus Audrey and Brandon from the follow-up of
    Dec 16.
  - Audrey's 7 h days are an assumption until she confirms.
  - Jacob, Carl and Gage are the open slot. Ronnie and Chris review videos remotely.
- **Machines:** one person per machine at a time. 117 EB's semester hours are assumed in scenario A.
- **Parts:** an order placed Dec 17 arrives in the middle of today's lead time ([`order-now.md`](order-now.md)). A row
  whose page gives no lead time is assumed in by Jan 4.
- **Not modeled:**
  - ME Orders' own turnaround: allow a working day before each order-by date.
  - Machine sign-off and training time.
  - Travel between 117 EB and CB 154.
  - The approvals' own dates.
