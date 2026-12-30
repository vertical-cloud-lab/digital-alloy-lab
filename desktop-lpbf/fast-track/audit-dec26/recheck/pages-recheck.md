# Re-check of Sterling's three action pages (Dec 30, 2026)

The pages: [`decisions.md`](../fixes/decisions.md) ([PDF](../fixes/decisions.pdf)),
[`messages.md`](../fixes/messages.md) and [`measuring-sheet.md`](../fixes/measuring-sheet.md)
([PDF](../fixes/measuring-sheet.pdf)). Each was checked against the sources, not against this PR's summaries. The
sources were:

- the eight audits, read in full from `origin/claude/audit-ft1-dec26-*`, one reader per audit;
- `day0/lso_numbers.py`, re-run, and the old `lso-numbers.md` at `4de8afe2`;
- `shop/out/jan4-final.csv` and `jan4-carts.md` (as of commit `0a7d1805`);
- `budget-35k/bought.csv` and `received/`;
- `shop/cut-order.md`;
- PR 562's `build-modules/cad/README.md` (`origin/pr-562`).

The PDFs were regenerated with `make_sheet.py`. Each is still one page.

**Short answer.** The hazard numbers all recompute: 515 and 1,015 ms, 206 and 406 J, 229 m and 15.0 km, the old
162 m and 10.6 km, and 75 ms at 2.0 m/s. Most other figures trace to an audit. Five kinds of change were needed:

- **Wrong:** about 15 statements were wrong or misattributed.
- **Late:** about 10 dates came after the order or audit date they gate. Among them, every send date on the messages
  page was a day or more after audit 8's Dec 30, and Dec 31 is a BYU closure.
- **Missing decisions:** two, both dated this week (the chamber window today, and three lines on Jan 5), plus several
  smaller ones. They are now added as rows 21 and 22 or folded into existing rows.
- **Missing messages:** the field evaluation, the Class 1 and witness questions, the guarantee from first power-up and
  the students' hours had been left as "add to" notes. They are now inside the drafts, each dated. Six short asks the
  audits name were added.
- **Missing measurements:** about 12 that a held line or an audit waits on had no row. Those that fit on the page were
  added.

No leaks: the three pages name no partner or national-lab staff and give no personal contacts or partner quotes.
The prices are public catalog prices; R4939 is a Facilities work order already public in `day0/`.

Decision 1's dollar figures and decision 20's text are unchanged. Issues with them are in the last section.

## decisions.md

| Row | What was wrong | Source | Changed |
|---|---|---|---|
| 2 | It didn't say that the flat-or-machined choice for the head plates is Sterling's, due before Jan 4. Nor did it say that `L052` (screws) and `L069` (holder base, order-by Jan 4) wait on this row. It also didn't say the software's keep-out is still 15 mm | audit 2 M-18 (README l.651-654); `L052`, `L069` waits_on; audit 1 C-22 | Added all three. The dates stand: L066-L068 are Jan 4, L114-L116 Jan 7, MK-10c from Jan 6 |
| 3 | "Hanging 113 mm below it" read as if the audits disagreed. PR 562 gives 157 mm under the bench top and 113 mm under its underside. Also missing: a 160 mm rod needs a 184 mm lift past the slide holder; port plate S (`L091`, order-by Jan 4, no drawing or owner) is the rod's seal | PR 562 `build-modules/cad/README.md` l.11, 17; audit 2 M-07 (l.335, 349-351); audit 1 C-13 (l.556); audit 8 (l.301) | Both depths given. Rod note added. Port plate S added, with Jan 4 for its owner |
| 4 | "Jan 4 to 6, before the tube's holes are drilled": MK-10a can't be cut before Jan 13 (its tube). The binding dates are the list's Jan 4 and the latches' or guard-lock switches' Jan 8 order-by. "A hand reaches the beam in 75 ms" was missing "after a switch opens" | `shop/cut-order.md` row 4; `S5-SHELL-SW`, `L105`, `S5-GUARDLOCK`; audit 5 F1 (l.353) | Dates and wording fixed |
| 5 | **Its date fell after the order it gates.** "The transmitter after (c)" needs the room monitor `L308` in hand, which the list dates Jan 19. `A8-G6` is order-by Jan 7. Option (b) left out that without the air mover the 28-min timer ends with the box at 1.3 % O2 | `L308`, `A8-G6`; audits 1, 4, 7 and 8 all flag the dates; audit 4 G-2 (l.313-315) | Order `L308` Jan 4 (it is BUY and in stock); `A8-G6` decided by Jan 7. `G-VENT` named in (b) |
| 5 | "Jan 4 for the thermocouples" agrees with audit 4 (the box-air probe on Jan 4 "whatever else is decided"). The list has `MON6-TC` at Jan 21 | audit 4 H-2 (l.989-992) | Kept Jan 4. List issue flagged below |
| 7 | "This week" was later than audit 8's Dec 30 card order (BYU is shut Dec 31 and Jan 1). The row didn't say that `L011` (±15 V supplies) and `L224` (power-check thermocouples) go on the same card. The fallback chips are dated Jan 13, though audit 7 wanted them on the Jan 4 list | audit 8 B8, B19 and its by-date table (l.1895-1902); audit 7 C-23 | Dec 30; `L011`, `L224` added; chips to Jan 4 |
| 8 | "Gantry posts 25 mm long" reads as a 25 mm post. Audit 2's "cut ... about 25 mm long" means 25 mm longer than modeled (753.2 and 561.0 to 778.2 and 586.0). `L160` (M6 sealing washers, on hold) waits on this choice | audit 2 M-15 (l.540); `L082` item; `L160` waits_on | "25 mm longer"; `L160` added |
| 10 | It didn't say audit 1 recommends the opposite: leave the camera and light ports uncut | audit 1 C-20 (l.485-487) | Shown as the other option, with its source |
| 11 | `R6-RESET` buys only the button. The optocoupler and cable for the station option are on no line | `R6-RESET` item; audit 6 S4 | Noted |
| 12 | The officer sets the required level, and the messages page waited on this decision before writing to the officer: a circle | messages section 3, question 2 | "(message 3 asks)"; the message no longer waits on it |
| 13 | Jan 4 was later than audit 8's Dec 30 card order for the ±15 V supply | audit 8 B8 | Dec 30; Jan 4 at the latest |
| 15 | "C-38" had no audit number; audit 1 and audit 7 both use C-38. The contactor is not on the list | coverage-check notes; audit 7 C-38 | "audit 7 C-38"; "(not on the list)" |
| 16 | "200 mm/s" is audit 1's, not audit 3's (about 300 mm/s, to spare the lens). "Only a −12 mm lens in the window's seat keeps the dump under its limit" misreads audit 3: −12 mm is right only from the seat. There the 3.3 mm beam is too wide for `L267`'s Ø6 lens, `L019` (−13.5 mm) holds to about 340 W, and audit 3's pick (Ø8 or Ø9 x −12 mm) is not on the list. The stand for the Kentek dump (audit 1 C-32: "Sterling says which", drawn Jan 6) had no row | audit 1 C-08 (l.198-219); audit 3 F5 (l.460-527) | Rewritten; stand added; Jan 6 for the stand and holder, Jan 13 for the lens |
| 17 | It left out audit 3's own fix: keep the slides uncoated and divide recipe power by 0.93 | audit 3 F6 | Added as an option |
| 18 | "28 to 40 Hz" is on a rigid top. On the bench the diagonals take the side-to-side mode from 26 to 31.6 Hz, and the fore-aft mode stays at 21 Hz | audit 2 M-14 (l.487-499) | Both given |
| 19 | "Rebuild first" conflicted with audit 8 B17 (send what doesn't depend on the stop time now) and with messages section 3, which sends a short note now | audit 8 B17 (l.621-626) | Both: the note Dec 30, the packet once rebuilt |
| new 21 | **Missing:** the chamber window. `L227` (#29-606) shows no stock or date. Audit 8 says buy #29-608 by Dec 30 once its coat is confirmed at 1,070 nm CW; audit 3 calls #29-605 good enough; the uncoated #17-561 must stay under about 100 W | audit 8 B16 (l.597-602); audit 3 (l.73-74, 1140-1146, F8); `L227`, `L020`, `L021` | Row added, Dec 30 |
| new 22 | **Missing:** three ONLY IF lines dated Jan 5 that wait only on Sterling. `C15-MODBUS` (or `--no-di`, audit 7 C-15); `G6B-PRESSURE` (its waits_on says decision 1, which doesn't name it; audit 5 would buy it); `F5-RELIEF2`, whose condition (row B6) can't be met before a wall fitting is in | `jan4-final.csv`; coverage-check | Row added |
| Standing | Missing: the tall Ø40 module's held lines point to a "decision sheet: the tall module" row that doesn't exist; audit 7 prefers the M20 gland to a thinner cable; audit 4 gives span gas a second option (readings unchecked) | `A8-A50-PR-562` to `A8-A53-PR-562`, `M-TALL-HEATERS`; audit 7 C-16a; audit 4 O-2 | Added in one line each |

## messages.md

| Where | What was wrong | Source | Changed |
|---|---|---|---|
| Send-by table | Facilities and EHS were set for Dec 31, a BYU closure. The officer was Jan 4. Audit 8 dates all three Dec 30, the last working day before the list. The officer's message waited on decision 12, which waits on the officer | audit 8 by-date table (l.1895-1904), B17 | All Dec 30. The draft states decisions 4 and 11 as recommended; decision 12 waits on the reply. Students and the laser's seller added |
| Section 5 (old) | The weeks-long questions sat as "add to section N" notes, not in the drafts: field evaluation, hot work, dust analysis; Class 1 and the S2 witness; the guarantee from first power-up; the students | audit 8 B7, B17, B20 | Put into the EHS draft (question 6), the officer's draft (questions 4, 5), the seller's row and a students' draft, each with its table line |
| Facilities, line 1 | Wrong attribution: "PR 500 rules out a 15 A cord behind a 20 A breaker (audit 1 E-02, audit 6 E6)". Audit 6 E6 finds the opposite: the breaker protects a listed 14 AWG cord, and acceptance is the electrician's call | audit 6 `electrical-cold.md` E6 (l.325-333) | Corrected; "$30" changed to $32 |
| Facilities, line 2 | The 25 ft case left out "PR 500 gives 100 ft, so this is far off". The campus-receptacle fallback was missing | audit 6 E6 (l.350-353), audit 8 B7 | Added |
| Facilities, line 3 | It cited C11 for 15.1 A; the figure is in C7 | audit 6 `cooling-cold.md` C7 (l.395-397) | C7, with C11 for the duplex |
| Facilities, Q6 | It didn't ask about the air line as the after-build vent's supply | audit 4 G-2 (l.316-317) | Added |
| EHS, Q2 | It said "5 to 6 hours", which is not audit 4's figure: a three-bar build is 6 to 10 h of layers, a 10 to 12 hour day. It left out the atomizer's argon (50 CFM average, 92 CFM while it purges, at 86 L/min) and the failed-open regulator (under 19.5 % in about 2.5 min). Facilities Q5 says "I am asking EHS the same question" about the exhaust, but EHS was never asked | audit 4 G-1 (l.208-211, 284-286), T-1 (l.1117-1124); audit 5 (l.864-865) | All added |
| EHS, line 3 | "Powder (2 to 3 weeks' lead)" is wrong: it is in stock, a week or less, and the storage answer is what holds it | audit 8 B4 (l.284-288); audit 4 L-14 | Corrected |
| EHS, last paragraph | "Fills 18 % more room": audit 4's figure is 11.4 m³ for 9.5, about 20 % (18 % is pressure alone). "About 15.5 %" changed to audit 4's suggested "about 15.5 to 16 %" | audit 4 G-1 (l.247-248, 285) | Corrected |
| EHS, "not in this message" | It didn't say that audit 4 would send PR 505's eight blocking questions now | audit 4 D-1 (l.1059-1060) | Noted. They hold procedures, not the order, so they stay deferred |
| Officer, corrections | "IPG's 500 ms is a typical figure, not a maximum" contradicts the attached sheet ("makers' upper bounds"). The guide reads "< 500ms", for a 24-pin interface this unit lacks. "PL d" was in `pareto/safety/day0/requests.md` l.66 and `control/README.md`, not on the old sheet (no PL row at `4de8afe2`). PL c and PL b sat under "attached sheet" but aren't on it. "15 km" changed to 15.0 km. "At 7.5 mm the collimated distance changes": both change (recomputed: 22.6 km and 153 m). "Before any open-beam work" was looser than audit 5's "first step at S2, before the first emission" | `lso_numbers.py`; old sheet `4de8afe2`; audit 7 `CLAIMS.md` (l.190-195); audit 5 F1 (l.287, 336-337) | All corrected |
| Officer, line 1 | "The half-shells open in about 75 ms" misreads the audit: 75 ms is from a switch opening to a hand reaching the beam (150 mm at 2.0 m/s). It also said "drilled Jan 4 to 6" | audit 5 F1 (l.353); cut-order row 4 | Corrected |
| Officer, line 3 | "First emission, about Jan 13" is from an older plan. The list has S2's box Jan 22 and full power Jan 25 | `jan4-summary.md` need-bys; audit 8 (l.344) | Corrected |
| Officer, "Also" | It didn't say the lit-sign answer will likely come after the input board is built (Jan 5 to 7), or give audit 7's fallback. "The label found locally" was found at Clarion | audit 7 C-14; audit 8 (l.1656) | Added |
| Full packet list | "The 10 mm aluminum deck": the MK-01 being bought is rolled 3/8 in. plate (9.53 ±0.43 mm). Missing: the gate's reach table and mirror-deck case, the officer approving the survey method, and Class 4 for propped-pallet scans | audit 2 (l.632); audit 5 F2 (l.715-720), l.1270-1279 | Added |
| Section 4 | Laser's seller: Jan 4 changed to Dec 30, with the guarantee request ("in writing, or extend to end of February") and the guide beam with no water. IPG: "Sent by Jan 4" changed to now (audit 1), with "this unit's INTERLOCK connector", loop current, status bits and water-when-powered; "about Jan 20" changed to S2's power steps. Chiller seller: ask both chillers for voltage, current and pump. SCANLAB: "Jan 8 to 12" changed to about Jan 15 to 20. Macurco: before Jan 7, plus dry gas and trouble codes. Vacuum maker: "before the first powder" changed to now. Kentek: its 500 W/cm² settings and drawing | audit 8 B7 (l.359-363); audit 1 (l.98); audits 5, 6, 7; audit 6 C7 (l.411); audit 3 F5 | All changed |
| Section 4, missing | The Finance Business Partner (card room), Edmund (#29-606 date), the analyzer's maker (PMP-24 answers), the 117 EB shop lead (blast cabinet, gauges, sign-offs), LINOS (thermal-lens data nobody has asked for) | audit 8 by-date table (l.1900-1907); audit 3 F4 (l.312-314) | Rows added |

## measuring-sheet.md

| Row | What was wrong or missing | Source | Changed |
|---|---|---|---|
| Header | "About Jan 22 expected" for all four eBay returns. The lens and analyzer are about Jan 22, the head about Jan 23, and the stage between Jan 23 (audit 1) and Jan 27-29 (audit 8; `bought.csv` says about Jan 29) | audit 1 (l.97, 654); audit 8 (l.1327-1332); `bought.csv` | Per item |
| L1 | Missing: inspect the fiber for kinks, keep bends over 200 mm radius | audit 5, "When the laser arrives" | Added |
| L2 | No pass mark | audit 1 C-27 (l.338) | Over 500 Ω fine; about 50 Ω or 5 V means the divider first |
| L3 | Missing PS Active | audit 7 (l.182) | Added |
| **L4** | **"Loop voltage and current, laser on":** measuring the current closes an interlock loop on the bench through the meter. Audit 5 says read the current and response time from the unit's manual, and leave the loops open with no jumpers until the box and chain exist | audit 5 (l.75-78, 1228-1235) | Voltage only (key off); current and time from the manual |
| L5 | "15 V on its signal pins": the hazard is +15 V on signal ground (pin 5) | audit 6 L9; audit 1 (l.1124-1128) | Corrected |
| L6 | Missing: are both lines fused? | audit 6 E6 | Added |
| L7 | Missing: the cooling relief set on a dummy loop, with the laser connected only if the dead-head pressure reads under 3.3 bar (a must-fix) | audit 6 C1; `C1-RELIEF2` | Added |
| H5 | It dropped the 7.5 mm case | audit 3 F1 | "beam-sized" |
| F1 | Missing: the lens's Ø119.8 ring, which MK-10c's Ø121.2 bore waits on ("no row on the sheet") | `shop/cut-order.md` row 3 | Added |
| F2 | Missing: each axis on its own | audit 3 F12; audit 7 | Added |
| **K1 (new)** | **The Kentek dump arrived or is due (Dec 28 to 31) and had no row.** `L267`, `L019` and the stand drawn by Jan 6 wait on its real body | `bought.csv` L9; audit 3 F5 (l.393-403, 1219) | Row added |
| O1 | Missing: the pump and flowmeter options (3PMP, 3FLM), and taking it off Auto onto the top range | audit 8 B18; audit 1 (l.96); audit 4 O-2 | Added |
| O2 | "Later, on the box", but `A8-G8` (the pump it decides) is order-by Jan 7. The threshold differs from the list: the sheet's 0.5 L/min is audit 4's and the maker's minimum; `A8-G8` says 0.2 at 5 to 10 mbar | audit 4 O-2 (l.382-386); audit 8 (l.677-679) | By Jan 7, on O4's set-up; both thresholds shown |
| P2 | Missing: the −15 V capacitors' polarity, and ripple with the head plugged in. The set point is audit 6's 15.90 V (with capacitors); audit 1 said 15.0 to 15.5 V, before audit 6's model | audit 6 (l.128, 167); audit 1 (l.696) | Added; 15.90 V kept |
| B1, B3 | Missing: the lid's inside finish, the ground stud, whether the clamps need a tool and one timed opening, the key bracket 200 mm or more from the hinge, a lid stay | audit 5, "When the box arrives" | Added |
| B4 | It was inconsistent: MK-02e is "26.6 mm less 1 mm for each mm lower", but 26.6 is set against 226.5 mm and the expected lid is 225.7. At the expected height it is 25.8 mm, audit 1's figure | audit 1 (l.401); audit 3 (l.651) | Baseline stated |
| B5 | Missing `L160` | `L160` waits_on | Added |
| B6 | "Pass: tight at 28 mbar" isn't audit 5's mark. Audit 5 says note where it first leaks, or "tight at 60", and tight at 60 calls for a second relief (`F5-RELIEF2`). It also needs one gas fitting in a wall, so it can't come "before any hole is cut" | audit 5 (l.1158-1199, 919) | Reworded: leaks under 28 mbar call for clamps, tight at 60 for the relief |
| A1 | Missing: the relay set to N.C. ("Arc"), the 4-20 mA output on, and a low-reading trip before the first argon | audit 5 (l.1237-1243); audit 4 G-1 | Added |
| S1 | It had no two pass marks and no one-loop method (a series test switch, never a jumper). Its "what waits: how the covers lock" inverted the order: the fastening is decided first | audit 5 F1 (l.335-350) | Rewritten |
| Also | Missing, though held lines or audits wait on them: CB 154's bench (`L102`, "check before Jan 4"), the vacuum's nameplate (audit 8: a $3,190 risk, Jan 3), the faucet (`L264`), the lab balance (`P4-BALANCE`) | `L102`, `L264`, `P4-BALANCE` waits_on; PR 562 bench checks; audit 8 | Added |

Each HOLD line whose waits_on names a reading now has a row: L209 to H6, L058 and L119 to B2, L221 to L4, L263 to
L2-L4, L267 and L019 to L1 and K1, L160 to B5, L102 to "Also", L022 and E6-CORD-L615 to L6, L154 to L7, L114 to
L116 and L066 to L068 to H1-H4, L118 to B4, L214 to B3, and L212 to L1. Every row asks only for parts that have
arrived or are due. The Wiegmann box was ordered Dec 23 and is due about Dec 30 (it is not yet in `bought.csv`). The
room monitor, check valve and ±15 V supplies are read "when" they come.

## For the lead: not changed here

**Decision 1** (figures and text left as they are):

- **What audit 8 bundles in it but row 1 leaves out:** the vacuum ($3,190 if its nameplate fails), PR 517's two carton
  swaps, and which open PRs' picks stand. All are due Jan 3 (audit 8, l.485-487 and 1912).
- **The bench cut:** row 1 takes it, but audit 8 calls it "not real" until a free bench is found, because the lab
  inventory says the benches are in use (l.307, 1749-1750).
- **The header and the tall module:** row 1 defers both, but audit 8 says the $680 cut behind them is counted twice
  (l.260, 1751).
- **No audit offers it:** putting powder, argon and safety supplies outside the hardware cap.
- **Not named:** `G6B-PRESSURE` ($370) waits on decision 1 but isn't named in it.

**Decision 20:** it cites "C-38" with no audit number. It means audit 7's; audit 1's C-38 is the beam-tube switch
bracket.

**The order list (`jan4-final.csv`):**

- `L308` is dated Jan 19, but decision 5's test needs it before Jan 7.
- `MON6-TC` is dated Jan 21. Audit 4 wants the box-air probe on Jan 4, and PR 505 cites a 14-week lead for the patch
  thermocouples.
- `C14-RS422` is dated Jan 13; audit 7 C-23 wanted it in the Jan 4 cart.
- L066 to L068 are dated Jan 4 but "ordered as one set" with L114 to L116, which are dated Jan 7.
- `L022` has need_by Dec 31, before its order_by of Jan 4.
- `A8-G8`'s 0.2 L/min at 5 to 10 mbar is not audit 4's threshold (0.5 L/min, read at purge pressure).
- `F5-RELIEF2`'s Jan 5 comes before row B6 can be run.
- `L020`'s note says "buy it before Jan 4", but its order_by is Jan 15.
- These are on no line: audit 3's Ø8 or Ø9 x −12 mm dump lens, the station's optocoupler and cable for PERMIT RESET,
  and the 48 V contactor.
- `L044`, the rod tube cut to length, is ordered Jan 4, but its length follows decision 3 (84.6 mm or about 160 mm
  rod).

**Elsewhere:**

- `fixes/README.md` says the decisions page has 20 rows; it now has 22.
- `bought.csv` still has "full power at S2 about Jan 13".

**Decisions the audits ask of Sterling that are still not on the page** (no room left on one page; none has an
order-by before Jan 4 that isn't already covered):

- which open PRs' picks stand, and owners for the uncounted work (audit 8, Jan 3 and Jan 4);
- audit 4's D-1 kit ($400 to $700);
- the T3 items: G-4's check valve, P-2's hopper and audit 1 C-07's larger exhaust parts;
- the normally-closed hose valve (`G-NC-VALVE`, held for EHS; audit 5 F4 would buy it);
- approving the loop R page before Jan 4 (audit 6 C4);
- the `E-D6` breaker hedge;
- PR 500's performance-level upgrade (audit 5 F9);
- the idle argon flow (audit 1, later);
- moving PR 506's beam-tube switch bracket off the lid's sweep (audit 2 M-23, for the CAD owner).

Row 11's "PR 505's drafts hold every emission until it is wired" is not in audit 7. It is left as written; it is
likely PR 505's LSO-L5 header.

**Bring-up checks the audits list that belong in commissioning (PR 508), not on an arrival sheet:**

- audit 6: booster start in both power-up orders, chiller mode and alarm, suction gauge, lamp test, thermocouple
  hand-warm, the room monitor's 17.4 mA loop, frame bonds, the Wiegmann's ground studs;
- audit 7: STA bit 6, RS-232 baud, the piston driver's DIP switches (1,600 against 4,000 pulses a turn), round 6's TP43
  and +12V_L, the CN708's r3, c3 and c2;
- audit 5: the deck pointer test and flatness after blasting, the seam light survey, the vent timed at FT-0;
- audit 2: the lid's offsets, MK-04's socket floor, the rail dial-indicator test, the bench tap test.
