# Messages for Sterling to send: Facilities, EHS, the Laser Safety Officer, the laser's seller, the students

**Drafts only. Nothing here has been sent, and nobody has been contacted.** Facilities, EHS and the Laser Safety
Officer are Sterling's to contact. Each draft is short enough to paste into an e-mail; the table under it says what
each line rests on and what waits for the answer. Square brackets are for Sterling to fill in or strike.
Re-checked against the eight audits on Dec 30 ([`pages-recheck.md`](../recheck/pages-recheck.md)).

These replace the drafts for the same three offices in [`day0/README.md`](../../day0/README.md) (sections 1 to 3),
which were written for the 300 W laser and the Saginaw box and are not yet rebuilt (audit 5, F3: 23 of that packet's
116 claims no longer match the design). Don't attach `day0/README.md`, `day0/safety-equipment.md` or
`pareto/safety/day0/requests.md` to anything until they are.

**Send them all today, Wed Dec 30.** BYU is closed Dec 31 and Jan 1, so today is the last working day before the
Jan 4 order, and the questions whose worst answer costs weeks (EHS's question 6, the officer's questions 4 and 5)
are the ones money can't shorten (audit 8, B7, B17, B20).

| Order | To | Why this order | Send by |
|---|---|---|---|
| 1 | Facilities | The cord, the exhaust tube and its fittings are on the Jan 4 order; the 208 V circuit sets first tracks more often than anything else in audit 8's model; the laser's return window closes about Jan 27 | Dec 30 |
| 2 | EHS | Their answers hold the two-cylinder header and the powder; the fit tests take weeks to book; a field evaluation or a dust hazard analysis would be weeks | Dec 30 |
| 3 | Laser Safety Officer | Three answers block the first emission (S2: the box Jan 22, full power about Jan 25 on the list's dates); a barrier, if asked for, is about 4.6 weeks | Dec 30. The draft states decisions 4 and 11 as recommended; edit questions 1 and 3 if you choose otherwise. Decision 12 waits on its answer |
| 4 | The laser's seller | The 30-day guarantee runs from delivery (Dec 28 to 31); on the current dates its power is first measured within days of the end | Dec 30 |
| 5 | The four students | Their hours set the dates, and short hours change what is bought rather than made | Dec 30; answers by Jan 4 |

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
>    under 2 bar, and the box's after-build vent about 1 L/min through a needle valve.

| Line | What it rests on | What waits for the answer |
|---|---|---|
| 1 | The files give the request two ways: 15 A two-pole in PR 294's I/O list and room sheet, and "208 V, 20 A two-pole, L6-20R suggested" from the Dec 17 walkthrough in PR 500 and PR 506. Cord sets with a C13 stop at 14 AWG and 15 A. Audit 6 (E6) finds a 20 A breaker does protect a 14 AWG cord (57,200 A²s withstand against at most 33,000 A²s let through at 2 kA; NEC 240.5(B) treats a listed cord set as protected), and leaves a used laser with no listing mark to the electrician; audit 1 (E-02) notes the 15 A cord behind a 20 A breaker. Read the inlet and its fuse first: row L6 of the [measuring sheet](measuring-sheet.md) | The laser's cord: `L022` is on hold, and `E6-CORD-L615` is the L6-15P alternate. Audit 6 would buy both for about $32 more; decision 14 |
| 2 | The seller's 30 days end about Jan 27 to 30 (audit 1: about Jan 27). With the circuit after about Jan 15, the fallback is an hour's no-emission check on another 208 or 240 V receptacle on campus (audits 6 and 8). The run's length: a breaker would fail to protect the cord only with a stiff panel within about 25 ft; PR 500 gives 100 ft, so this is far off, but it is Facilities' number (audit 6 E6) | Where the no-emission check runs if the circuit is late |
| 3 | 15.1 A with a 110 V CW-6000 and the booster's 5.0 A (audit 6 C7); the duplex receptacle is audit 6 C11 | The chiller's and the booster's set-up, about Jan 12 |
| 4 | [`day0/cb154-facility.md`](../../day0/cb154-facility.md) line 25 gives the flow but not its source; a plug-in dehumidifier normally returns the room's own air (audit 4 G-1, audit 5 F4) | Everything in the EHS message's line 2 |
| 5 | No duct is drawn or bought on any branch; the execution plan lists "Exhaust connection" as an approval still to get. 27 L/min on the Ø40 bed and 86 L/min on the three-bar bed are 1.0 and 3.0 CFM | The tube and fittings (`G-DUCT` on the list, on hold, is a placeholder until the size is known); the first aluminum build |
| 6 | Audit 3 F13: the head's mirrors need clean, dry air; the room has an air line for the vacuum, and its fitting is not in the files. The vent: audit 4 G-2 (nothing brings air into the box after a build; start near 1 L/min) | The filter, regulator and flowmeter on the list (`O-AIR`); the vent's air mover or needle valve (`G-VENT`) |

## 2. EHS (Risk Management and Safety)

> **Subject:** CB 154 metal printer (FT-1): argon in the powder enclosure, where powder is kept, fit tests, and approvals that take time
>
> We are building a small laser powder bed printer in CB 154's powder enclosure, beside the atomizer. The full set
> of draft procedures and questions will follow in January. Six things can't wait for it:
>
> 1. **Argon cylinders.** The printer needs its own argon cylinder. With the atomizer's two, that is a third in the
>    booth, where your October guidance was two. May it stand in the enclosure, and where should it and its relief
>    valve go? A later, longer build uses two and a half cylinders: may a second be connected for it, and does that
>    need the College's industrial hygienist?
> 2. **Argon in the room during a build.** A build sends 27 L/min of argon into the enclosure (86 L/min on the
>    larger bed, whose builds fill a 10 to 12 hour day). With no outside air, that reaches
>    the 19.5 % oxygen alarm in about 95 minutes (30 minutes at 86 L/min). Holding 19.5 % takes about 14 CFM of
>    outside air (43 CFM at 86 L/min); with the atomizer's own argon, which also vents into the room, about 50 CFM
>    on average at 86 L/min, and 92 CFM while the atomizer purges. A regulator that fails open would take the enclosure under 19.5 % in about
>    2.5 minutes. I have asked Facilities whether the enclosure's supply is outside air, and where the box's
>    filtered exhaust (1 to 3 CFM) can join the building exhaust: where would you want it to end? Until one of those
>    is settled we will run only short tests. Is that acceptable, and do you want a horn and light at the
>    enclosure's door?
> 3. **Powder storage.** Where may 10 kg (22 lb) of AlSi10Mg powder, in two sealed 5 kg containers, be received
>    and kept?
> 4. **Respirators.** [Names] need medical clearance and fit tests for [mask model]. How do we book them?
> 5. **Loans.** Could you lend a handheld oxygen meter for opening the box after a build, and test gas for the
>    room's oxygen monitor (or do you test room monitors yourselves)?
> 6. **Approvals that take time.** Before any powder work, does FT-1 need a field evaluation, a hot-work permit for
>    the laser, or a dust hazard analysis for the aluminum powder? If so, who does each (EHS, the Fire Marshal's
>    office or someone else), and how long does it take?
>
> A correction to a number you may have seen in our drafts: a whole cylinder released into the closed enclosure
> would take it to about 15.5 to 16 %, not 17 % (Provo's air pressure). A room oxygen monitor that closes the
> printer's argon valves is part of the build.

| Line | What it rests on | What waits for the answer |
|---|---|---|
| 1 | PR 517's budget notes record the October rule as two cylinders in the booth, "pending EHS" since Dec 17 (audit 4 G-3; audit 5, top risk from PR 561). A three-bar build takes 22 to 24 std m³, 2.5 to 2.7 usable cylinders. PR 505's question EHS-O5 names the industrial hygienist for the second cylinder | The first cylinder's place (`L243`); the two-cylinder header (`L322`, `L329` to `L333`: on hold on the list, about $500) and a second cylinder, which is not on the list |
| 2 | Audit 4 G-1 (`room_o2_release.py` on audit 4's branch: 93 and 29 min, 14 and 43 CFM, 50 and 92 CFM at 86 L/min with the atomizer's 15 L/min average and 100 L/min purge; the failed-open regulator, 2.5 min) and audit 5 F4 (95 and 30 min, 42 CFM), counted separately and agreeing. Build length: audit 4 T-1 (a three-bar build is about 6 to 10 h of layers as the supervisor runs it, a 10 to 12 hour day; the old draft's 5 to 6 h needs the block run 20 K low, which nobody has set). Until answered, audit 4's limit: first tracks and runs under about an hour at 27 L/min, not while the atomizer runs, no three-bar flow, none back to back or unattended. The exhaust's end: audit 5 (the EHS draft must ask it). The horn: audit 5 F4 item 8 (the monitor's buzzer is the only sound, and nothing shows outside the door) | The first aluminum build; any three-bar flow; `G-DUCT`; `G-NC-VALVE`; `S-HORN` on the list (only if EHS asks) |
| 3 | PR 517 holds the powder "on one decision"; audit 8 adds it to the list on hold (`A8-P2-powder`, `P2-FREIGHT`), in stock and sent as two 5 kg containers; the lot is over the 5 lb notice threshold PR 505 cites (audit 4 L-14) | The powder order (in stock: a week or less once released, audit 8 B4) |
| 4 | Audit 4 D-1: a fit test holds for one mask model, the inventory has full-face masks with P3 filters, and the parts list names a half mask with P100 filters. Sterling names the operators and picks the mask | The first powder handled |
| 5 | The procedure's lid-opening step depends on a meter "borrowed from EHS"; audit 5 would rather the machine had its own (`S-O2-METER`, $100 to $300, on the list as "only if"). The monitor's maker asks for a test with gas; PR 505's EHS-O1 already asks | The first build under argon (decision 5) |
| 6 | Audit 8 B17: the drafted request already asks about a UL 2011 field evaluation and a hot-work permit; the assumptions audit sizes a yes as "weeks and unknown cost; FT-1 cannot run powder until it passes" (EHS-33), and a dust hazard analysis as weeks (EHS-17). The Fire Marshal's office has no recorded contact | All powder work; in audit 8's model, powder three weeks later moves first tracks 8 working days, six weeks later 22 |
| Last paragraph | PR 505's EHS-O6 says "about 17 %"; at Provo's 85.6 kPa the same gas fills about 20 % more room (11.4 m³ for 9.5): 15.3 to 16.0 % (audit 4 G-1, which suggests "about 15.5-16 %"), 15.4 % (audit 5 F4). The correction belongs in PR 505's question list before the packet goes ([`fixes.md`](fixes.md)) | Nothing; it keeps the packet consistent |

**Not in this message, and why.** PR 505's 81 questions go with the procedure drafts, in one message, after the
drafts are corrected (audit 5 found 8 of 100 claims in them contradicted by the design: the exhaust "to the building
exhaust", the 10 L/min vent that nothing drives, the chiller's model, "leaks stop the laser"). Eight of those
questions hold the first weeks of building, and should be marked when the packet goes: the vacuum (EHS-P5), drying
(EHS-P7), oil for passivating (EHS-W1), the timed vent (EHS-O4), and four on the filter change (EHS-H1, H2, H3, H5).
Audit 4 (D-1) would send those eight now, before the Jan 4 order is approved; they hold the procedures, not the
order. Read the vacuum's nameplate and write to its maker now (section 4).

## 3. The Laser Safety Officer

The officer wrote on Dec 16 asking for written alignment procedures, alignment training and its records, an emission
light and signs, and lockout (PR 505 answers each in draft). The files show no reply.

> **Subject:** FT-1 (CB 154): corrected hazard numbers, and five questions before first light
>
> Thank you for your Dec 16 note. The alignment procedure, training record, emission light and lockout drafts will
> come to you together in January. Ahead of them, the attached one-page sheet corrects the numbers in our earlier
> drafts, and five questions decide what we build this month.
>
> **Corrections (attached sheet).** The laser is a 400 W, 1070 nm single-mode fiber laser. An interlock opening
> stops the beam in up to 515 ms by the makers' upper bounds (206 J on a stationary spot), and up to about 1 s if
> one of the laser's two channels has failed; we will time it on this laser, in the closed box, as the first step
> of the first power test, before any emission. The nominal hazard distances are 229 m from the focus and 15.0 km
> for the collimated beam. The scan controller's fast gate is firmware, not a safety function. Not on the sheet: our
> own estimate of the interlock's performance level is PL c for the lid, the beam tube and the E-stop, and PL b for
> the key switch.
>
> **Questions.**
> 1. **Guard fastening.** The beam tube's covers come off before each lid opening. They have interlock switches
>    but no guard locking, so we plan a fastening that takes longer to undo than the laser takes to stop (a
>    slow-release knob), and to time both. Is that acceptable, or do you want a guard-locking switch?
> 2. **What level do you require** for the interlock, and for the key switch?
> 3. **Before first light** we need your answers on three points in the alignment draft: a reset button for the
>    beam permit at the operator's station, how the beam's gate is permitted for the first tests before the gas
>    system exists, and who may align before anyone holds the alignment sign-off.
> 4. **Class 1 in use.** Will the closed process box be accepted as Class 1 in use, with no barrier or curtain
>    around it?
> 5. **A witness.** Can you, or someone you name, witness the interlock chain's proof test and the first power
>    ramp into the beam dump? On our current dates that is about Jan 22 to 25.
>
> Also: do you want a lit sign at the door, and labels in the ANSI Z535.4 format?

| Line | What it rests on | What waits for the answer |
|---|---|---|
| Corrections | [`day0/lso-numbers.md`](../../day0/lso-numbers.md), regenerated in this PR: the old sheet said 20 ms (the relay into the loop), 162 m and 10.6 km (the 1/e² angle in a formula that takes the 1/e one) (audit 1 E-01, C-30a; audit 5 F1, F3). "PL d" was in the old request (`pareto/safety/day0/requests.md` line 66) and `control/README.md`, not on the sheet; PL c and PL b are PR 500's (`install/safety-pl.md`) and are not on the sheet either. IPG's 500 ms (1,000 ms with a channel failed) is the 2012 guide's bound ("< 500ms") for a 24-pin interface this unit does not have (audit 7), and this 2015 unit has not been timed: row S1 of the measuring sheet | The sheet is the only attachment. Read the wavelength and the collimator's beam diameter off the laser first (row L1): every number assumes a 5 mm beam; at 7.5 mm both distances change (about 22.6 km collimated, 153 m from the focus) |
| 1 | Audit 5 F1: about 75 ms from a switch opening to a hand reaching the beam (150 mm at ISO 13855's 2.0 m/s), against up to 515 ms for the laser to stop; ISO 14119 wants the access time longer than the stopping time | Decision 4; the latches or guard-locking switches are ordered by Jan 8, and the tube (MK-10a) is cut from Jan 13 |
| 2 | PR 500 computes PL c and PL b and says the required level may be e; its line 131 leaves the key's level to the officer (audit 5 F3 row 3, F9) | The key switch's contact blocks (decision 12, `L252`, ordered by Jan 14); PR 500's upgrade ($150 to $350, not on the list) |
| 3 | PR 505's questions LSO-L5, LSO-L4 and LSO-L7, which its own header says block S2's first emission. The reset button is on the list (`R6-RESET`, decision 11) | First emission (S2, about Jan 22 to 25) |
| 4 | Audit 8 B17: not yet put to the officer; a curtain is $2,000 to $3,000 with no delay, a barrier $3,720 to $4,500 and about 4.6 weeks (the assumptions audit's EHS-01, EHS-12); a barrier before first light moves first tracks about 17 working days in audit 8's model | First light |
| 5 | Audit 8 B17: the Dec 19 review's S2 table has the chain's proof test "witnessed by the LSO" and the power ramp with the officer present, and no day is booked | S2's schedule |
| Also | Audit 7 C-14: a lit sign takes an input the Pi no longer has free unless it is planned now (fallback: a spare MCC 128 channel through a divider); the answer will likely come after the Pi's input board is built (Jan 5 to 7). Audit 8: the IEC-format label was found at Clarion | The Pi's input board; the labels on the list |

**What the full packet must say when it is rebuilt** (audit 5 F2, F3, the enclosure section; each is a correction to
a sentence in the old drafts, listed in [`fixes.md`](fixes.md)): three interlock switches (the lid and each
half-shell), not two; three more Ø28 ports are drawn on the box, each closed by a metal blank unless its filter is
fitted, never a bare window; the beam-catch strip is not in the build, and what holds a stalled beam is the aluminum
deck (MK-01, 3/8 in. plate), blasted matte, with the gate's reach table and the case of a deck that reflects like a
mirror; the scan controller stops the list in firmware, not "in hardware"; the eyewear (LG1) is OD 7+ only to
1080 nm; a light survey at every seam on the dump and again at the first scan on powder at each power, done in a way
the officer approves, with the box treated as Class 4 until each passes (and for any scan with the pallet propped);
the stop-time test with two pass marks (both loops, one loop).

## 4. Makers, sellers and others (short questions only Sterling can send)

No message is drafted for most of these; one or two lines each is enough. None may be skipped for the Jan 4 order
except where "holds" says so.

| To | Ask | Holds | Needed by |
|---|---|---|---|
| The laser's seller | In writing: please count the 30-day guarantee from the laser's first power-up, not its delivery, or extend it to the end of February; the return window's last day and what counts as a return reason; and does the laser turn its guide beam on with no cooling water and with its interlock loop open? | Where and when the acceptance test runs; whether S1's guide-beam checks wait for the cooling loop | Dec 30 (audit 8 B7) |
| IPG | With the laser's serial number: the back-reflection limit and whether the head must be tilted; the interlock response time and loop current of this unit's own INTERLOCK connector (the guides describe a 24-pin one it doesn't have); the gate input's levels and impedance; the status-bit table; the cooling water's flow, temperature and pressure limits, and whether water must flow whenever it is powered | The 30 mm, 50 W rule and the tilt (decision 2); the stop time on the officer's sheet; the board's J3 lead (row L2); steps above 300 W (decision 16) | Now (audit 1); before S2's power steps (about Jan 25) |
| The department's Finance Business Partner | Does the card have room for this week's orders (about $1,000 to $2,250: round 6, the ±15 V supplies, the window, the power check's thermocouples), or can the custodian's card place them? | Decisions 7, 13 and 21 | Dec 30 (audit 8) |
| Edmund | The ship date for #29-606 | Decision 21 | Dec 30 |
| The chiller's seller | For both the CW-6000 and the CW-5200: the 110 V version (DH or DI), the full-load current, which pump, and stock | `L156`, and the fallback `L014` (decision 6) | Jan 4 |
| The analyzer's maker | The drafted answers on the PMP-24 pump (target oxygen, sample pressure) | `A8-G8` (order-by Jan 7) | Dec 30 (audit 8 B18) |
| The 117 EB shop lead | A blast cabinet with glass beads the lab may use, and which gauges the shop has (thread plug gauges, a 40 mm bore gauge, a roughness comparator, a 1 µm indicator, a force gauge); can a lab assistant sign students off on the Haas machines Jan 6 to 8? | The gauge and blast-cabinet lines (`A8-K*-tool`, `A8-tool-new`, ONLY IF); the sign-offs | Dec 30 (audit 8 B20, B21) |
| Kentek | Whether the dump's 150 W/cm² is a peak or an average, on the beam's section or on the cone's surface; the settings behind its 500 W/cm² with a chiller; its drawing of the ABD-2CNP | The dump's stand height and the dump lens (on hold; decision 16) | Jan 6 |
| SCANLAB | With the head's serial number: allowed ripple on the ±15 V supply, the current each rail draws, and whether the supply's 0 V should be bonded to earth | Plugging the head in (row P2) | Now; before the head is first powered (about Jan 15 to 20) |
| LINOS (Excelitas) | For the 4401-288-000-20: the allowable input power, absorption, thermal focus shift and coating damage threshold. Nobody has asked (audit 3 F4) | Nothing before S2; S2's hot-against-cold ladder measures the shift anyway | Before S2 |
| Macurco | Whether the OX-6 room monitor reads correctly, and its relay acts, in dry air that falls to 0 % oxygen; when its t01 and t100 trouble codes occur | Decision 5 | Before the transmitter's order-by, Jan 7 (audit 7) |
| The vacuum's maker | Whether the room's explosion-proof vacuum is accepted for AlSi10Mg powder, in writing; read its nameplate first (Class II, Division 1, Group E) | Any vacuuming of powder; audit 8 puts a replacement at about $3,190 | Now (audits 4, 8) |
| 80/20 | The per-piece cut lengths, sent with the order ([`fixes.md`](fixes.md) has the list) | The frame | Jan 4 |
| The machining vendor for the MK-05 discs | That the Dec 19 STEP (Ø39.80, with the countersinks) is what is being cut, and who blasts the top face | The first plates, Jan 6 to 7 | Now |

## 5. The four students on the build

> **Subject:** FT-1: your hours this term, and your 117 EB sign-offs
>
> The FT-1 plan assumes each of you can give about 4 hours on class days from Jan 6 to Feb 12. Could you each tell
> me how many hours a week you can actually give over that time, and which of 117 EB's machines (the Haas mills and
> lathe in particular) you are signed off on? If you aren't, I'd like to book sign-offs for Jan 6 to 8. Please
> answer by Monday, Jan 4.

| Line | What it rests on | What waits for the answer |
|---|---|---|
| Hours | Audit 8 B20: 163 person-hours to first tracks, about 140 of them after Jan 12. Four people at 4 h give first tracks about Tue Jan 26; three, Jan 28; two, about Fri Feb 5 (nine working days later) | Under about 12 person-hours a day, decide before the list goes in which of T3's pieces to buy rather than make (66 of the shop's 144 hours) |
| Sign-offs | Audit 8 B20: done by Jan 11 they cost nothing; done Jan 15 they cost first tracks 3 working days, Jan 22 seven | The shop's first pieces from Jan 6 |
