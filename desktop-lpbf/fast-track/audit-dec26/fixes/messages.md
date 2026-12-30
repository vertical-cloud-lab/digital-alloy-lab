# Messages for Sterling to send: Facilities, EHS and the Laser Safety Officer

**Drafts only. Nothing here has been sent, and nobody has been contacted.** Facilities, EHS and the Laser Safety
Officer are Sterling's to contact. Each draft is short enough to paste into an e-mail; the table under it says what
each line rests on and what waits for the answer. Square brackets are for Sterling to fill in or strike.

These replace the drafts for the same three offices in [`day0/README.md`](../../day0/README.md) (sections 1 to 3),
which were written for the 300 W laser and the Saginaw box and are not yet rebuilt (audit 5, F3: 23 of that packet's
116 claims no longer match the design). Don't attach `day0/README.md`, `day0/safety-equipment.md` or
`pareto/safety/day0/requests.md` to anything until they are.

| Order | To | Why this order | Send by |
|---|---|---|---|
| 1 | Facilities | The cord, the exhaust tube and its fittings are on the Jan 4 order, and the laser's return window closes late in January | Dec 31 |
| 2 | EHS | Their answers hold the two-cylinder header and the powder, and the fit tests take weeks to book | Dec 31 |
| 3 | Laser Safety Officer | Three answers block the first emission (about Jan 13); the covers' fastening is drilled Jan 4 to 6 | Jan 4, after decisions 4, 11 and 12 in [`decisions.md`](decisions.md) |

## 1. Facilities

> **Subject:** CB 154 (work order R4939): the laser's 208 V circuit, one duplex outlet, and exhaust for the metal printer
>
> Following the Dec 17 walkthrough, six questions before we order cords and tubing on Monday, Jan 4:
>
> 1. **The laser's circuit (208 V, single phase).** The laser's label reads 200–240 VAC, 10 A, and its inlet takes
>    a 15 A cord set (IEC C13) [confirm on the laser first]. Could this circuit have a 15 A two-pole breaker and an
>    L6-15R receptacle? If it stays at 20 A with an L6-20R, would your electrician accept a listed 15 A cord set on
>    it, in writing?
> 2. **When will that circuit be live,** and about how long is the run from the panel? We need it by about Jan 11
>    to check the laser inside the seller's return window.
> 3. **The chiller's 120 V, 20 A circuit:** could it end in a duplex receptacle? The chiller and a booster pump's
>    relay each have a plug (about 15 A together).
> 4. **The powder enclosure's air.** Is the dehumidifier's 337–391 CFM outside or building air, or the room's own
>    air recirculated?
> 5. **Exhaust.** The machine sends 1 to 3 CFM of filtered argon out of its box. Where can that tie into the
>    building exhaust, with what size of fitting, and does it need a permit? I am asking EHS the same question.
> 6. **Compressed air.** What fitting is on the room's air line? The scan head takes about 20 L/min (0.7 CFM) at
>    under 2 bar.

| Line | What it rests on | What waits for the answer |
|---|---|---|
| 1 | The files give the request two ways: 15 A two-pole in PR 294's I/O list and room sheet, and "208 V, 20 A two-pole, L6-20R suggested" from the Dec 17 walkthrough in PR 500 and PR 506. Cord sets with a C13 stop at 14 AWG and 15 A, and PR 500 rules out a 15 A cord behind a 20 A breaker (audit 1 E-02, audit 6 E6). Read the inlet and its fuse first: row L6 of the [measuring sheet](measuring-sheet.md) | The laser's cord: `L022` is on hold, and `E6-CORD-L615` is the L6-15P alternate. Audit 6 would buy both for about $30 more; decision 14 |
| 2 | The seller's 30 days end about Jan 27 to 30. Audit 6: with a stiff panel within about 25 ft the cord sees more fault current than it withstands, so the run's length is Facilities' number | Where the no-emission check runs if the circuit is late |
| 3 | 15.1 A with a 110 V CW-6000 and the booster (audit 6 C11) | The chiller's and the booster's set-up, about Jan 12 |
| 4 | [`day0/cb154-facility.md`](../../day0/cb154-facility.md) line 25 gives the flow but not its source; a plug-in dehumidifier normally returns the room's own air (audit 4 G-1, audit 5 F4) | Everything in the EHS message's line 2 |
| 5 | No duct is drawn or bought on any branch; the execution plan lists "Exhaust connection" as an approval still to get. 27 L/min on the Ø40 bed and 86 L/min on the three-bar bed are 1.0 and 3.0 CFM | The tube and fittings (`G-DUCT` on the list, on hold, is a placeholder until the size is known); the first aluminum build |
| 6 | Audit 3 F13: the head's mirrors need clean, dry air; the room has an air line for the vacuum, and its fitting is not in the files | The filter, regulator and flowmeter on the list (`O-AIR`) |

## 2. EHS (Risk Management and Safety)

> **Subject:** CB 154 metal printer (FT-1): argon in the powder enclosure, where powder is kept, and fit tests
>
> We are building a small laser powder bed printer in CB 154's powder enclosure, beside the atomizer. The full set
> of draft procedures and questions will follow in January. Five things can't wait for it:
>
> 1. **Argon cylinders.** The printer needs its own argon cylinder. With the atomizer's two, that is a third in the
>    booth, where your October guidance was two. May it stand in the enclosure, and where should it and its relief
>    valve go? A later, longer build uses two and a half cylinders: may a second be connected for it, and does that
>    need the College's industrial hygienist?
> 2. **Argon in the room during a build.** A build sends 27 L/min of argon (86 L/min on the larger bed) into the
>    enclosure for 5 to 6 hours. With no outside air, that reaches the 19.5 % oxygen alarm in about 95 minutes (30
>    minutes on the larger bed). Holding 19.5 % takes about 14 CFM of outside air (43 CFM). I have asked Facilities
>    whether the enclosure's supply is outside air, and for an exhaust connection. Until one of those is settled we
>    will run only short tests. Is that acceptable, and do you want a horn and light at the enclosure's door?
> 3. **Powder storage.** Where may 10 kg (22 lb) of AlSi10Mg powder, in two sealed 5 kg containers, be received
>    and kept?
> 4. **Respirators.** [Names] need medical clearance and fit tests for [mask model]. How do we book them?
> 5. **Loans.** Could you lend a handheld oxygen meter for opening the box after a build, and test gas for the
>    room's oxygen monitor (or do you test room monitors yourselves)?
>
> A correction to a number you may have seen in our drafts: a whole cylinder released into the closed enclosure
> would take it to about 15.5 %, not 17 % (Provo's air pressure). A room oxygen monitor that closes the printer's
> argon valves is part of the build.

| Line | What it rests on | What waits for the answer |
|---|---|---|
| 1 | PR 517's budget notes record the October rule as two cylinders in the booth, "pending EHS" since Dec 17 (audit 4 G-3; audit 5, top risk from PR 561). A three-bar build takes 22 to 24 std m³, 2.5 to 2.7 usable cylinders. PR 505's question EHS-O5 names the industrial hygienist for the second cylinder | The first cylinder's place (`L243`); the two-cylinder header (`L322`, `L329` to `L333`: on hold on the list, about $500) and a second cylinder, which is not on the list |
| 2 | Audit 4 G-1 (`checks/room_o2_release.py`: 93 and 29 min, 14 and 43 CFM) and audit 5 F4 (95 and 30 min, 42 CFM), counted separately and agreeing; I re-ran audit 4's script. Until answered, audit 4's limit: first tracks and runs under about an hour at 27 L/min, not while the atomizer runs, no three-bar flow, none back to back or unattended. The horn: audit 5 F4 item 8 (the monitor's buzzer is the only sound, and nothing shows outside the door) | The first aluminum build; any three-bar flow; `S-HORN` on the list (only if EHS asks) |
| 3 | PR 517 holds the powder "on one decision"; audit 8 adds it to the list on hold (`A8-P2-powder`, `P2-FREIGHT`); the lot is over the 5 lb notice threshold PR 505 cites (audit 4 L-14) | The powder order (2 to 3 weeks' lead) |
| 4 | Audit 4 D-1: a fit test holds for one mask model, the inventory has full-face masks with P3 filters, and the parts list names a half mask with P100 filters. Sterling names the operators and picks the mask | The first powder handled |
| 5 | The procedure's lid-opening step depends on a meter "borrowed from EHS"; audit 5 would rather the machine had its own (`S-O2-METER`, $100 to $300, on the list as "only if"). The monitor's maker asks for a test with gas; PR 505's EHS-O1 already asks | The first build under argon (decision 5) |
| Last paragraph | PR 505's EHS-O6 says "about 17 %"; at Provo's 85.6 kPa the same gas fills 18 % more room: 15.3 to 16.0 % (audit 4 G-1), 15.4 % (audit 5 F4). The correction belongs in PR 505's question list before the packet goes ([`fixes.md`](fixes.md)) | Nothing; it keeps the packet consistent |

**Not in this message, and why.** PR 505's 81 questions go with the procedure drafts, in one message, after the
drafts are corrected (audit 5 found 8 of 100 claims in them contradicted by the design: the exhaust "to the building
exhaust", the 10 L/min vent that nothing drives, the chiller's model, "leaks stop the laser"). Eight of those
questions hold the first weeks of building, and should be marked when the packet goes: the vacuum (EHS-P5), drying
(EHS-P7), oil for passivating (EHS-W1), the timed vent (EHS-O4), and four on the filter change (EHS-H1, H2, H3, H5).
Read the vacuum's nameplate and write to its maker now (table at the end).

## 3. The Laser Safety Officer

The officer wrote on Dec 16 asking for written alignment procedures, alignment training and its records, an emission
light and signs, and lockout (PR 505 answers each in draft). The files show no reply.

> **Subject:** FT-1 (CB 154): corrected hazard numbers, and three questions before first light
>
> Thank you for your Dec 16 note. The alignment procedure, training record, emission light and lockout drafts will
> come to you together in January. Ahead of them, the attached one-page sheet corrects the numbers in our earlier
> drafts, and three questions decide what we build this month.
>
> **Corrections (attached sheet).** The laser is a 400 W, 1070 nm single-mode fiber laser. An interlock opening
> stops the beam in up to 515 ms by the makers' figures (206 J on a stationary spot), and up to about 1 s if one of
> the laser's two channels has failed; we will time it on this laser, in the closed box, before any open-beam work.
> The nominal hazard distances are 229 m from the focus and 15 km for the collimated beam. Our own estimate of the
> interlock's performance level is PL c for the lid, the beam tube and the E-stop, and PL b for the key switch.
>
> **Questions.**
> 1. **Guard fastening.** The beam tube's covers come off before each lid opening. They have interlock switches
>    but no guard locking, so we plan a fastening that takes longer to undo than the laser takes to stop (a
>    slow-release knob), and to time both. Is that acceptable, or do you want a guard-locking switch?
> 2. **What level do you require** for the interlock, and for the key switch?
> 3. **Before first light** we need your answers on three points in the alignment draft: a reset button for the
>    beam permit at the operator's station, how the beam's gate is permitted for the first tests before the gas
>    system exists, and who may align before anyone holds the alignment sign-off.
>
> Also: do you want a lit sign at the door, and labels in the ANSI Z535.4 format?

| Line | What it rests on | What waits for the answer |
|---|---|---|
| Corrections | [`day0/lso-numbers.md`](../../day0/lso-numbers.md), regenerated in this PR: the old sheet said 20 ms (the relay alone), 162 m and 10.6 km (the 1/e² angle in a formula that takes the 1/e one), and "PL d" (audit 1 E-01, C-30a; audit 5 F1, F3; PR 500's `install/safety-pl.md`). IPG's 500 ms is a typical figure for the 24-pin interface, not a maximum, and this 2015 unit has not been timed: row S1 of the measuring sheet | The sheet is the only attachment. Read the wavelength and the collimator's beam diameter off the laser first (row L1): every number assumes a 5 mm beam, and at 7.5 mm the collimated distance changes |
| 1 | Audit 5 F1: the half-shells open in about 75 ms on two toggle clamps, the laser may take 515 ms, and ISO 14119 clause 4.2 wants the access time longer than the stopping time | Decision 4; the covers are drilled Jan 4 to 6 |
| 2 | PR 500 computes PL c and PL b and says the required level may be e; its line 131 leaves the key's level to the officer (audit 5 F3 row 3, F9) | The key switch's contact blocks (decision 12, `L252`); PR 500's upgrade ($150 to $350, not on the list) |
| 3 | PR 505's questions LSO-L5, LSO-L4 and LSO-L7, which its own header says block S2's first emission. The reset button is on the list (`R6-RESET`, decision 11) | First emission, about Jan 13 |
| Also | Audit 7 C-14: a lit sign takes an input the Pi no longer has free unless it is planned now. Audit 8: the label found locally is in the IEC format | The Pi's input board (built Jan 5 to 7); the labels on the list |

**What the full packet must say when it is rebuilt** (audit 5 F2, F3, the enclosure section; each is a correction to
a sentence in the old drafts, listed in [`fixes.md`](fixes.md)): three interlock switches (the lid and each
half-shell), not two; three more Ø28 ports are drawn on the box, each closed by a metal blank unless its filter is
fitted, never a bare window; the beam-catch strip is not in the build, and what holds a stalled beam is the 10 mm
aluminum deck, blasted matte; the scan controller stops the list in firmware, not "in hardware"; the eyewear (LG1) is
OD 7+ only to 1080 nm; a light survey at every seam on the dump and again at the first scan on powder at each power,
with the box treated as Class 4 until each passes; the stop-time test with two pass marks (both loops, one loop).

## 4. Makers and sellers (short questions only Sterling can send)

No message is drafted for these; one or two lines each is enough. None may be skipped for the Jan 4 order except
where "holds" says so.

| To | Ask | Holds | Needed by |
|---|---|---|---|
| IPG | With the laser's serial number: the back-reflection limit and whether the head must be tilted; the 24-pin interface's interlock response time (typical and maximum); the gate input's levels and impedance; the cooling water's flow, temperature and pressure limits | The 30 mm, 50 W rule and the tilt (decision 2); the stop time on the officer's sheet; the board's J3 lead (row L2) | Sent by Jan 4; before any track above 50 W (about Jan 20) |
| The laser's seller | The return window's last day, in writing, and what counts as a return reason | Where and when the acceptance test runs | Jan 4 |
| The chiller's seller | Whether the CW-6000 on the list ships as the 110 V model, its running current, pump curve and stock | `L156`, and the fallback `L014` (decision 6) | Jan 4 |
| Kentek | Whether the dump's 150 W/cm² is a peak or an average, on the beam's section or on the cone's surface | The dump's stand height and the dump lens (on hold) | Jan 6 |
| SCANLAB | With the head's serial number: allowed ripple on the ±15 V supply, and the current each rail draws | Decision 13 | Before the head's first power-up (Jan 8 to 12) |
| Macurco | Whether the OX-6 room monitor reads correctly, and its relay acts, in air that falls to 0 % oxygen | Decision 5 | Before it is used as the box's percent reading |
| The vacuum's maker | Whether the room's explosion-proof vacuum is accepted for AlSi10Mg powder, in writing; read its nameplate first (Class II, Division 1, Group E) | Any vacuuming of powder | Before the first powder |
| 80/20 | The per-piece cut lengths, sent with the order ([`fixes.md`](fixes.md) has the list) | The frame | Jan 4 |
| The machining vendor for the MK-05 discs | That the Dec 19 STEP (Ø39.80, with the countersinks) is what is being cut, and who blasts the top face | The first plates, Jan 6 to 7 | Now |

## 5. Added Dec 30: audit 8's questions whose worst answer costs weeks

Audit 8 found these are the only questions on the path to first tracks whose worst answer is weeks, not days, and
that the January packet would ask them too late. Short enough to go with the messages above:

- **To EHS (add to section 2):** Before any powder work, does FT-1 need a field evaluation, a hot-work permit for
  the laser, or a dust hazard analysis for the aluminum powder? If so, who does each and how long does it take?
- **To the Laser Safety Officer (add to section 3):** Will the closed process box be accepted as Class 1 in use, with
  no barrier around it? And can you, or someone you name, give us a day to witness the first full-power step (S2)?
- **To the laser's seller (add to section 4):** Please count the 30-day guarantee from the laser's first power-up,
  not its delivery. On the current dates its power is first measured within days of the guarantee's end at best.
- **To the four students on the build:** Can you each give about 4 hours on class days from Jan 6 to Feb 12, and
  which of 117 EB's machines are you signed off on? (The plan assumes four students and sign-offs in the first
  week; with two, first tracks moves about nine working days, to about Feb 5.)
