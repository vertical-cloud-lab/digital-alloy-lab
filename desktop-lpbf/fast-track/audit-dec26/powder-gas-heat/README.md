# FT-1 audit, Dec 26 (4 of 8): powder, gas and heat

Issue [663](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/663). Report only: no design file, order
or other PR was changed. Written 2026-12-28; "today" below means Dec 28, and clock times are UTC (the run
crossed midnight UTC).

**Status: complete.** The cold findings were written and pushed first (commit `26fa3fc7`); the four earlier reviews
were opened only after that, and every finding now carries a label from that comparison (last column of the table,
and the section "Compared with the earlier reviews"). A second pass then ran the supervisors' own simulators against
the findings that are claims about code (O-1, G-2, P-1, H-2 and part of G-3) and read the makers' manuals for the
analyzer, the limit controller, the room monitor, the stage's protocol and the filter housing; what it added is
marked "second pass" where it sits. A last pass read each open PR's own "not done" list against the labels, wrote
checks for the purge time and the hopper's parks, and tested my own fixes against the geometry (one, P-2's, was
wrong and is corrected); its additions are marked "last pass".

**Retry (Dec 29, from 01:57 UTC).** The first run stopped when its allowance ran out, in its last pass. A retry on
another model took over from its pushed branch: it committed two checks the first run had left unpushed
(`checks/gas_checks.py` §9-10), re-checked every branch head at 02:01 UTC (none had moved), read the analyzer's
manual again from a fresh copy (O-2's power and range points hold word for word), worked G-1 a third way with a
stepped model of its own ([`checks/room_o2_release.py`](checks/room_o2_release.py)), which also covers the releases
the room alarm cannot stop, finished the numbers cross-check (see Method), and re-ranked the five below without
changing a rating. A last sweep by a fresh helper (02:20-02:55) looked for anything every pass had missed and came
back with three candidates; checked on the files, all three hold: G-10 (the well block's leads in a one-hole gland,
should-fix), a supply hose on the floor upstream of the solenoids (added to G-1), and a chain row on the Jan 4 list
whose part number is a 1,500 ft drum (L-16). What the retry added is marked "retry".

## The answer

**Ready after named changes** for the Jan 4 orders and machining, for the Ø40 bed's first tracks and coupons: the
changes are the five below, the four machining items under them, and the by-date list that follows. **Not ready**
for a three-bar T3 build.

The five that matter most. The retry re-ranked them on Dec 29 and changed no rating: the analyzer moves up
because it was due Dec 28 and one wrong connection can hurt someone, and the Jan 4 list gets an item of its own
because it is the next deadline.

1. **The argon has nowhere to go, and the room alarm is the only barrier.** The exhaust ends at the filter's open
   port, in the room; no duct is drawn or bought. At the T3's 86 L/min the powder enclosure would reach 19.5 % oxygen
   in about half an hour if its air isn't fresh. A few layers of first tracks are not the danger (about 20.4 % at
   worst), but one full Ø40 coupon build would already end at 18.9-19.5 % with no fresh air, and the T3, a faulted
   build left flowing and the atomizer's own argon are worse. The room oxygen monitor, the one thing that stops it,
   is not yet ordered, and nothing yet proves the whole shut-off (monitor, relay K4, both argon valves) on the
   machine before the first argon. That shut-off cannot stop a release upstream of the two solenoids: a whole
   cylinder takes the enclosure to 15.3-16.0 % (the question drafted for EHS says "about 17 %"), and a regulator
   that fails open takes it under 19.5 % in 2.5 min. FT-1's own cylinder is still "pending EHS" as a third in the
   booth. Prove the shut-off before the first argon, correct the EHS question and ask it, and draw the duct or get
   EHS's written OK before the first aluminum build (G-1, must-fix).
2. **Nothing lets air in gently after a build, and the filter sits open to the room.** The vent valve opens onto a
   breather with no pump or air line behind it, so the box never reaches 19.5 % and the lid opens on argon and
   fresh soot. Run on the design's own simulator with the air the breather can pass, one supervisor times out
   after 3 h at 6.7 % and the other says "safe to open" at 1.3 %. The filter's two shut-off valves are not bought.
   Buy an air source, a needle valve and the two valves on Jan 4, and start the first vents slowly (G-2, must-fix
   before the first aluminum build).
3. **As bought, the machine cannot start, let alone finish a purge.** Two deferred buys stop every copy of the
   supervisor at time zero, and both were run on the design's own simulators. One is the percent oxygen sensor:
   the branch that drives the bought stages waits for it, and the branch that runs without it can't drive the
   bought stages. The other is the Pi's four thermocouples (window ring, beam tube, box air, stage), cut from the
   budget as extras; the box-air one carries the only software limit on the stages' 50 °C rating. One software
   branch for the bought set, and the thermocouples (about $290) on the Jan 4 order, close it (O-1 must-fix; H-2).
4. **The trace analyzer, due Dec 28: keep its two valves shut, and power it from its own AC cord.** The Dec 19
   review's "read room air" step is wrong for a trace cell. The wiring feeds 24 V to the terminals the maker labels
   BAT+ and BAT−, and the maker warns that a unit with its battery option "may cause the batteries to explode" on a
   separate DC source, so check for a pack before the 24 V goes on. A used unit also starts from its last owner's
   stored alarm settings. Then: its sample point is drawn in three places, it has no pump, its 4-20 mA changes scale
   with its range, the cell is opened above its range at every start, and nothing checks its reading before the
   first builds, because the span gas is `later` (O-2: should-fix; its power a must-fix if a pack is fitted).
5. **The Jan 4 list can't build the gas panel, and it buys for a T3 bed that isn't ready.** Eight gas-panel parts
   that PR 506 designed are missing: the flow-cap orifice, the 40 psig line relief, the box pressure gauge and its
   tap, the main needle valve and its nipple, the purge branch's valve, and stock for the pallet relief (about $270;
   G-9). So are a second plate thermocouple for each bed (H-1), a switch at the hopper's park, without which a
   stall lets three to five scans fire onto the hopper (P-1), and a sealed crossing for the well block's nine leads
   at the box's back wall, which as drawn fails the box's decay test (G-10, retry). The list still orders the Ø40 hopper with 35 mm walls
   (P-5), and a second cylinder and a two-cylinder header (about $680) that EHS's rule does not allow yet, for a
   T3 build that takes 2.5-2.9 cylinders and 8-10 hours of layers, runs its exhaust at 20-22 mbar against an
   18.5 mbar relief, and outlasts one hopper fill (G-3, G-4, P-2, T-1).

**Before machining starts (Jan 4-6):** port plate S, which seals the box floor round the Ø40 bed's rod, is still not
drawn; its own date for the drawing was Dec 28, and without it the box has a Ø57 hole in its floor and cannot purge
(E-1; the Dec 19 review found it, and the cold pass did not). MK-25 needs a second thermocouple hole before its
program runs (H-1), the cord clamp needs slots (P-4), and no hole goes into the Wiegmann box from the Saginaw's
programs (G-8).

## What to do, by date

The same findings, sorted by when they bite. Each line names its finding below.

**As each part arrives**

- **Oxygen analyzer (due Dec 28):** both valves stay shut, no room air through it, first power-up on its own AC
  cord. Read the model code, the ranges, the cell's date, the options (a battery pack above all), the SW6 switches
  and the stored alarm settings (O-2).
- **Used stage (due Dec 28):** its firmware version (7.25 or later is needed) and its stall force at the current
  cap (P-1, L-3).
- **Limit controller (bought Dec 18):** its label: °C or °F, and the 24 V model (H-1).
- **Wiegmann box (about Dec 30):** measure the wall, the clear opening and the studs; proof-test the door before
  anything is drilled; lay out every hole again on this box, with the vent, the relief, the gauge's tap and the
  analyzer's port added. The six hole programs on PR 504 are for the Saginaw (G-8, E-1).

**Before the Jan 4 order is approved**

- **Add first, because the panel can't be built without them:** PR 506's eight gas-panel rows, which are on its
  branch and not on the list: the flow-cap orifice, the 40 psig line relief, the box pressure gauge with its tap
  and line, the main needle valve and its nipple, the purge branch's tee and ball valve, and stock for the pallet
  relief in place of the list's "relief valve or oil bubbler" line (G-9).
- **Add:** the exhaust duct's tube and fittings, once Facilities says where it goes (G-1); an air source for the vent,
  two ball valves, and a way to read the filter housing's temperature during the vent (G-2); for the analyzer a sample
  pump, a 0.1-1 L/min rotameter, an in-line filter and its own port fitting, and the span gas with its regulator and
  port unless the first builds are to run on an unchecked reading (O-2); a pressure switch for the regulator's outlet
  (G-3); a switch or inductive sensor for the hopper's park (P-1); a second plate thermocouple for each bed (H-1); the
  Pi's monitoring thermocouples, MON6 and C7, and one for the stage's body (H-2); the narrow tools, tray, gland cap,
  hose, oil and a spare filter element (D-1); a multi-hole seal insert, or another sealed crossing, for the well
  block's nine leads at the back wall (G-10).
- **Change:** the Ø40 hopper's walls to 60 mm (P-5); the screw and rails, if the piston is to take the tall module
  (M-1); for the T3, a low-crack check valve or a housing with 3/4 in. ports (G-4); the chain row, whose part
  number is a 1,500 ft drum, to 6 ft cut or a per-foot part (L-16).
- **Hold:** the second argon cylinder and the two-cylinder header until EHS answers (G-3); MK-28 and MK-30 as drawn
  (P-2); everything for the tall module (M-1).
- **Ask** (Sterling; this audit contacted no one): Facilities and EHS, where the exhaust goes and how much outside
  air the enclosure gets (G-1); EHS, whether FT-1's own cylinder may stand in the booth at all, since it would be a
  third where the Oct 8 rule allows two "or ask first" (PR 517 4395741 `budget-35k/decisions.csv:43`, "pending EHS"
  since Dec 17), with EHS-O6's "about 17 %" corrected to about 15.5-16 % before it goes (G-1, retry); how many
  cylinders a T3 build may bring in (G-3); and where 10 kg of aluminum powder may be kept, which is what its order
  waits on (L-14); medical clearance and respirator fit tests, and PR 505's questions on the vacuum, drying, oil, the
  vent and the filter change, which the procedures' own rules wait on (D-1).
- **The cap:** most of the adds are tens of dollars each. The larger ones, by the design's own estimates, are G-9
  (about $270), H-2 (about $290), the span gas (about $530) and D-1's kit ($400-700, my estimate). The base budget has
  under $800 of room, and three open PRs have each counted that room for themselves ("For the other audits", Orders),
  so they will not all fit as the budget stands. Holding the second cylinder and header gives back about $680 (the
  list's second cylinder and the header's six rows; PR 517 has the same figure). If only some can be bought, G-9 and
  H-2 come first: the gas panel can't be built without the one, and the supervisor won't start without the other.

**Before machining starts (Jan 4-6)**

- Port plate S drawn (E-1).
- A second Ø2 thermocouple hole in MK-25 before its program runs, and in the bought MK-04 by hand (H-1).
- Slots in the cord clamp (P-4).
- MK-28 and MK-30's cup resized (MK-28 has only about 25 mm of height to gain under the cover-slide holder), or the
  T3 planned as one bar a build (P-2).
- Two tapped holes in the T3 block's end face for a shelf under the lasing park (P-3).
- No box hole cut from the Saginaw's programs (G-8), and the back wall's crossing for the well block's leads
  settled before its hole is cut (G-10).

**Before the first purge**

- One supervisor branch that runs the bought set end to end (O-1), with the analyzer's range locked and its scale
  set (O-2), a safe stop that drops to the idle flow and a hold when the supply is lost (G-3).
- The two hand valves in the operating procedure (G-5).
- The limit controller's settings proven by a trip test (H-1; PR 508's check 12).
- The room monitor spanned in clean air, its relay set, and its shut-off proven by pulling its plug (G-1, L-2).
- EHS's answer on FT-1's own cylinder in the booth, and its place there settled (G-1, G-3), with the supply hose
  run up off the floor, clear of the cylinder cart's path (G-1).
- The decay test passed, with the back wall's lead crossing sealed (G-10).

**Before the first powder layer under the laser:** the park switch read before every scan (P-1); the cord set with
the bed at 200 °C (P-4); the cold blow test of the cross-flow over a spread layer (G-7; PR 508's check 10).

**Before the first aluminum build:** the duct, or EHS's written OK (G-1); air for the vent and the filter's two
valves (G-2); the between-build kit and the fit tests (D-1).

## Findings

Ratings follow the issue: **must-fix** could hurt someone, damage the laser or head, or the machine can't work;
**should-fix** would cost a week or about $500; everything else is **later**. Every must-fix and should-fix was
confirmed a second way, named in its "how I know" line. The last column is the label against the four earlier
reviews (details in "Compared with the earlier reviews"): **new**, **known, open** (an earlier review had it and it is
still open at today's branch heads), or **differs** (an earlier conclusion I think is wrong). Nothing was found
"known and fixed".

| ID | Rating | What | Who | By | Earlier reviews |
|---|---|---|---|---|---|
| G-1 | must-fix | The exhaust ends in the room; no duct is drawn or bought; the room monitor, the one barrier, has a bench test (PR 506) but no test of the whole shut-off on the machine before the first argon; it cannot stop a release upstream of the solenoids, and the EHS question gives 17 % where the figure is 15.5-16 % (retry) | gas thread, Facilities, EHS | monitor proven before the first argon (about Jan 12); duct before the first aluminum build and any T3 flow | new; they assumed a duct (differs) |
| G-2 | must-fix | End of build: the vent has no air source; the filter is open to the room and has no shut-off valves | gas thread | Jan 4 order; before the first aluminum build | new |
| O-1 | must-fix | No supervisor branch can run a purge or a vent on the machine as bought | supervisor thread | before the first purge | known, open |
| O-2 | should-fix (its power: must-fix if a battery pack is fitted) | The analyzer: range and scale, three sample points, no pump, no in-line filter, outlet valve by hand, relay setting, arrival handling, a cell opened above its range at every start, 24 V on its battery terminals, and no span gas before the first builds | whoever unpacks it; gas thread | today (label, valves shut); Jan 4 order | part known, open; part new; two earlier conclusions differ |
| G-3 | should-fix | Argon per build against one cylinder; nothing detects the cylinder running out; the Jan 4 list orders a second cylinder and a header | Sterling with EHS; supervisor thread | before the Jan 4 order is approved; before any T3 build | known, open; my count is higher |
| G-4 | should-fix | T3 exhaust as listed: 20-22 mbar at 86 L/min against an 18.5 mbar relief | gas thread | Jan 4 order | known, open |
| G-5 | should-fix | Two hand valves nothing checks; the operating procedure has no step for them | procedures and gas threads | before the first build | new |
| G-6 | later (was should-fix) | A single-stage regulator "locked" at 30 psig under a 40 psig relief | gas thread | when G1b is ordered | new |
| G-7 | later (was should-fix) | The cross-flow's shear sits inside the powder pick-up band. The design already plans the test (PR 508's check 10); my "no test" was wrong | commissioning | first week with powder | known, open, also inside the design |
| G-8 | should-fix | Wiegmann box: the relief setting, door clamps and port places came from the Saginaw | whoever receives it (Dec 30) | before any door or wall is drilled | new (the box changed after them) |
| G-9 | should-fix | Eight gas-panel rows on PR 506 are not on the Jan 4 list: the flow cap, the line relief, the box pressure gauge and its tap, the main needle valve and its nipple, the purge branch's valve, the pallet relief's stock | whoever keeps the Jan 4 list; gas thread | before the Jan 4 order is approved | new (second pass) |
| G-10 | should-fix | The well block's eight heater wires and its thermocouple lead cross the box's back wall loose, in a one-hole M20 gland: the gaps between the wires leak 2-10 times the decay test's pass mark | gas and wiring threads | Jan 4 order; before the back wall is drilled | new (retry) |
| P-1 | should-fix | Nothing confirms the hopper is at its park before a scan (stage without encoder) | supervisor thread; one sensor | before the first powder layer under the laser | cause known, open; consequence and fix new |
| P-2 | should-fix | T3: one hopper fill is 1.0-1.1 times what the bed keeps; the overflow can't be emptied | hopper and fab threads | before MK-28 and MK-30 are ordered | known, open |
| P-3 | should-fix | T3 lasing park puts the slit 8.5 mm past the end of the block | fab thread | before the T3 hopper is used; holes before machining | new |
| P-4 | should-fix | Blade and lips are set cold and run 0.17 mm closer hot; the clamp has no adjustment | fab thread; commissioning | Jan 4 (slots); first hot spread | new; an earlier thrust margin differs |
| P-5 | should-fix | The Jan 4 list orders the Ø40 hopper with 35 mm walls; PR 511's 60 mm are not on it | fab thread | Jan 4 | known, open |
| H-1 | should-fix | The heater plates have one thermocouple hole, and the order one plate probe, for two thermocouples | fab thread | before MK-25 is machined; MK-04 by hand | new |
| H-2 | should-fix | The Pi's four thermocouples (window ring, beam tube, box air, stage) are deferred, and every copy of the supervisor stops at time zero without them; the box-air limit that protects the stages has no sensor | Sterling (order); supervisor thread | Jan 4 order; before the supervisor first runs on the machine | in none of the four; known inside the design (PR 505's finding 13), still open |
| D-1 | should-fix | Between builds: tools and parts the procedures call for that are not bought, don't fit, or need lead time | Sterling; procedures thread | Jan 4 order; fit tests booked now | two parts known, open; rest new |
| M-1 | should-fix | The tall Ø40 module (PR 562): hopper, cup and guard not drawn, its powder doesn't close, and the Jan 4 list has the short screw | CAD and fab threads | before its parts are ordered or drawn for the shop | new |
| E-1 | should-fix | Port plate S (the floor seal round the Ø40 rod) is not drawn; first tracks need it | CAD thread, then 117 EB | drawing now; made Jan 6-8 | from the Dec 19 review; known, open; **not found cold** |
| T-1 | later | T3 build time: 4.7 h without dwell on the bought stage, about 8-10 h of layers as the supervisor is set, a 10-12 hour day | - | - | known, open; one earlier number differs |
| L-1 to L-16 | later | See "Later" | - | - | four known, open (L-14, the build powder, is the design's own gap and AA's POW-15); rest new (L-13 is the design's own deferral) |

### G-1. The exhaust ends in the room (must-fix)

- **Place:** PR 517 4395741 `cad/vendor/gas-vacuum/PID.md:31` (tee → CB75 → HEPA → "G-06 … at the discharge"); PR 505
  59cf1d8 `procedures/08a-hepa-change.md:51-55` ("with no duct to the building exhaust drawn … the element's outlet
  side is open to the room"), `08b-dust-hazard-analysis.md:230`, recommendation 8 ("Settle the exhaust's order and
  draw its duct … the first build"); PR 294 499a3a4 `README.md:946-947` says "to the building exhaust";
  `day0/cb154-facility.md:25-27` (the enclosure is about 1,300 ft³; its air comes from a dehumidifier at 337-391 CFM;
  exhaust is "close by but needing to be run to each machine"); `execution-plan.md:502-503, 525` (the plan's own table
  has "O₂ deficiency and room ventilation" and the "Exhaust connection" as items for Facilities and EHS, the second
  with a mechanical permit).
- **What goes wrong:** every liter of argon ends up in the powder enclosure. At the T3's 86 L/min, with no fresh air,
  the enclosure reaches 19.5 % O₂ in 29 min and 18 % in 63 min; the Ø40's 27 L/min takes 93 min. It takes 43 CFM of
  outside air to hold 19.5 % at 86 L/min. The files don't say whether the dehumidifier's air is outside air (a
  dehumidifier normally returns the room's own air). The atomizer vents its argon into the same room, 15 L/min on
  average and up to 100 L/min while purging, "with no exhaust hookup" (`day0/cb154-facility.md`, "Argon"), so the two
  together need about 50 CFM on average and 92 CFM during an atomizer purge. A few layers of first tracks are not the
  danger: the supervisor's simulated run on the Ø40 (3 layers) uses about 0.7 m³ of argon in 83 min, which takes the
  enclosure to 20.4-20.5 % even with no fresh air at all. One full Ø40 coupon build is at the edge (corrected in the
  last pass: I had written the simulated run as 30 layers and let it stand for a build): its 2.2-3.1 std m³ (G-3)
  would end at 18.9-19.5 % with no fresh air, or 19.5-20.0 % with the low flow between scans, so even the Ø40 needs
  its 14 CFM of outside air. The T3, runs back to back, a faulted build left flowing (G-3) and the atomizer's argon
  are worse. The room O₂ monitor (G-07, through K4) shuts both argon valves, so the likely result is a build that
  stops, but it is the only barrier. The questions drafted for EHS ask about one cylinder released at once (PR 505
  `procedures/questions-ehs-lso.md`, EHS-O6: "about 17 %"); a T3 build with no duct puts two and a half cylinders'
  worth into the same space, and no question asks where the running exhaust goes.
- **The one barrier is proven on the bench and not on the machine (added in the second pass; corrected after a
  helper tested my "nothing does" statements).** The monitor is still to be ordered (PR 294 499a3a4
  `shop/out/jan4.csv:308`) and its test-gas kit is `later` (`budget-35k/decisions.csv:23`: "the OX-6 runs on its
  factory calibration until the first test"). Its maker ships the alarm relay normally open ("The default Alarm
  Relay Configuration is Normally Open"), and the I/O list needs it normally closed in K4's coil circuit
  (`control/io-list.csv`, G-07). I first wrote that no wiring note says to change the setting. That was wrong: PR
  506 2837a3a has a bench test for exactly this, to be run "on the bench, before fitting"
  (`wiring/BENCH-TESTS.md:3, 94-107`): set the relay to N.C., pull the monitor's power ("Pass: ALARM A-B opens"),
  then "Breathe on the sensor, or use a test gas under 19.5%. Pass: the alarm trips and ALARM A-B opens." It also
  notes what I read in the maker's instructions, that they don't say what the contact does unpowered. The
  operating procedure's daily check has "The room O₂ monitor reads about 20.9 % and its self-test passes. If not,
  no argon" (PR 505 59cf1d8 `procedures/06a-operating-sop.md:61`). And the design plans a monthly bump test whose
  pass mark is that "the monitor's relay (ROOM_O2_OK, K4) opens" (PR 510 bda5bdc
  `control/ftctl/commission.py:257-261`), the first one "within the first month" on borrowed gas (PR 505 59cf1d8
  `procedures/01-receiving.md:179-181`). What is still missing is the last link: no file has a test on the
  machine, before the first argon, that the monitor's contact drops K4 and that both argon valves shut (none in PR
  506's wiring files, PR 508's commissioning checks or PR 500's install files), and the bench test sits on a branch
  that is not merged. The monitor runs on FT-1's own cabinet supply, so it is dark during a lockout while the
  atomizer's argon is not (PR 505 59cf1d8 `procedures/questions-ehs-lso.md`, its own question EHS-O8). The
  operating procedure's hazard table still reads "the box's exhaust to the building exhaust"
  (`06a-operating-sop.md:50`).
- **What the alarm cannot stop, and a number to correct before the questions go to EHS (retry; known in the
  assumptions audit, still open).** The room monitor's relay shuts the two argon solenoids. Anything upstream of
  them, the cylinder valve, the regulator and the line to the panel, it cannot shut. PR 505's question to EHS on a
  whole cylinder released says the enclosure "would fall to about 17 % (*model*: 20.9 % × 37 / (37 + 9.5))"
  (`procedures/questions-ehs-lso.md:68`, EHS-O6). That sum puts 9.5 m³ of argon at 1 atm and 70 °F into a room at
  Provo's 85.6 kPa: there the same gas takes 11.4 m³, and the enclosure falls to 15.3-16.0 % (16.0 if it mixes and
  then spills, 15.3 if it spills while mixing; 15.7-16.2 on the usable contents). The assumptions audit had the same
  size of number, 15.5-16.3 % (PR 561 7df1093a `recompute/R12-room-o2/result.md:15`; EHS-23,
  `assumptions.csv:195`), and a broken line under 19.5 % in 10-40 s (`result.md:21`; GAS-32, `assumptions.csv:270`);
  the question was not corrected. PR 506 adds a third release: a regulator that
  fails open passes "about 950 std L/min" through the 40 psig line relief (`wiring/GAS.md:85-87`). In that case my
  stepped model gives the enclosure under 19.5 % in 2.5 min, under 18 % in 7 and a low of 15.3 % with no outside air
  (16.6 % with 14 CFM). A faulted T3 build left flowing with the monitor not working ends at 15.7 % when its
  cylinder runs out after two hours. The line to the panel is also where a cut is most likely: PR 294's supply hose
  (G10c, 12-1/2 ft of 1/4 in. EPDM) "lies on the floor in front of the stand and comes up behind the gas panel"
  (`parts.csv`, G10c's notes; that is as drawn with the stand, and with S22's wall brackets in its place for now the
  route is set at installation), where the cylinder cart runs at every change, and it sits after the 40 psig line
  relief and ahead of the flow cap and both solenoids (PR 506 `wiring/GAS.md:28-30`). Cut there, the line passes
  whatever the regulator's seat passes once it opens wide, the same order as the failed regulator (retry, from the
  last sweep). None of these is a rating change, since G-1 is already must-fix; they say that
  the alarm's job, for a release upstream of the solenoids, is to make people leave, and that the question EHS will
  answer should carry the right figure.
- **How I know:** read on the files (four places, quoted above), and calculated two ways
  ([`checks/gas_checks.py`](checks/gas_checks.py) §1; the gas helper's separate count gave 30 min and 42 CFM), and a
  third by the retry, stepping the enclosure's oxygen in time with outside air in the same model
  ([`checks/room_o2_release.py`](checks/room_o2_release.py) §1: 93 and 29 min to 19.5 %, 14 and 43 CFM to hold it,
  50 CFM with the atomizer's average and 92 CFM while it purges).
  A search of all thirteen branches for a duct found none: the only "exhaust hose" parts run from the collector to
  the filter, and the design's own gap list has the row "Where the exhaust goes | Open with Facilities: the exhaust
  into building exhaust" (PR 294 499a3a4 `video/every-step/GAPS.md:160`). The design's own pressure budget ends
  the same way: its last row is "HEPA outlet into the room" (`cad/vendor/gas-vacuum/FLOW.md:67`), so no duct's
  drop is in the numbers the relief was set on. The monitor's defaults are from its maker's user instructions
  (Macurco OX-6, read today from a distributor's copy).
- **Smallest fix:** a tube from the HEPA's outlet to the room's exhaust point, with its drop added to the box's
  pressure budget (G-4). Until then: first tracks and short runs only (under about an hour of flow at the Ø40's 27
  L/min, and not while the atomizer runs), no T3 flow, no runs back to back and no build left unattended, unless EHS
  confirms the enclosure's outside-air rate in writing (14 CFM holds 19.5 % at the Ø40's flow and 43 CFM at the T3's,
  before the atomizer's share). The dust hazard analysis has a caution that belongs with the duct: past a torn element
  it would carry fines to "where nobody cleans or watches" (`08b-dust-hazard-analysis.md:215`), so the duct needs the
  filter's pressure-drop gauge (PR 517's G4b) and an owner. On the monitor's first day: span it in clean air (the
  maker's "SPn" step, under three minutes; L-2) and run PR 506's bench test (relay to N.C., the maker's menu item
  "Arc"). Once it is wired, prove the rest of the chain before any argon flows: pull the monitor's plug and see K4
  drop and both valves shut, then lower the reading at its sensor (EHS's test gas, or a hose of argon held at it) and
  see the same. Before PR 505's questions go to EHS (retry): change EHS-O6's "about 17 %" to about 15.5-16 %, add
  the failed-open regulator as a second case, and ask whether the cylinder may stand in the enclosure at all, since
  in the open room a whole cylinder leaves it near 20 % (the assumptions audit's EHS-23).
- **Who, when:** the gas thread draws it; Sterling asks Facilities and EHS. The tube and fittings go on the Jan 4
  order. The monitor's proof before the first argon; the duct, or EHS's written OK, before the first aluminum build
  and before any T3 flow.

### G-2. After a build nothing brings air in, and the filter is open to the room (must-fix before the first aluminum build)

- **Place:** PR 517 4395741 `PID.md:20` and `bom-full/lines/gas-water.csv:32` (G-03's inlet is a sintered bronze
  breather); PR 510 bda5bdc `control/ftctl/supervisor.py:1638-1647` (argon off, VENT on, wait up to 3 h for 19.5 %);
  PR 562 85ab455 `control/ftctl/config.py:103-107` (`timed_vent_s()`: "for air coming in at vent_flow_Lpm"); PR 505
  59cf1d8 `06a-operating-sop.md:200-205` and `08a-hepa-change.md:51-63, 103, 107-108` (isolation valves "not in the
  design", phase `later`).
- **What goes wrong:** the vent valve opens the feed line to room air through a breather. No pump or air line pushes
  air in, and the exhaust check valve needs +6.9 mbar forward. So no air flows: with a percent sensor the vent times
  out after 3 h, and on PR 562's timed vent the screen says safe to open with the box still full of argon. The first
  air the soot on the walls, the slide and the filter meets is then all at once, when the lid opens or when air
  drifts back up the filter's open outlet. The slow first exposure the design intends (NIST's rule, the dust hazard
  analysis) does not happen. The procedure's fallback, "set the vent's flowmeter to at least" 10 L/min
  (`06a-operating-sop.md:205-206`), names a flowmeter the vent path doesn't have: the air joins after the RMC-104.
- **How I know:** read on the files (P&ID, BOM line, supervisor); calculated: the most a 0.2 m argon column can
  drive through the feed tube is 0.13 L/min, and only with the door-top vent open as a second opening; with it shut,
  diffusion brings 0.008 cm³/min of O₂ ([`checks/gas_checks.py`](checks/gas_checks.py) §2). The gas helper reached
  the same conclusion from the same parts independently. The 10 L/min is an input, not a result: the I/O list has
  G-03 as "air through the inlet filter, ~10 L/min" and both supervisors carry `vent_flow_Lpm = 10.0` marked
  "(estimate)" (PR 510 bda5bdc `control/ftctl/config.py:42`; PR 562 85ab455 `config.py:55`), and the simulator lets
  that much air in whenever the valve is open. Run with 0.13 L/min instead
  ([`checks/supervisor_as_bought.py`](checks/supervisor_as_bought.py) §5), PR 510's supervisor ends in `O2_TIMEOUT`
  after 3 h with the box at 6.7 %, and PR 562's timed vent goes to `SAFE_TO_OPEN` after 28 min with the box at
  1.3 %.
- **Smallest fix:** (1) an air source on G-03's inlet: filtered, regulated shop air through a needle valve (the
  enclosure has an air line), or a small diaphragm pump, with the exhaust and its filter as the way out (the door-top
  vent is unfiltered); (2) the two 1/2 in. ball valves on the HEPA housing that P-08a already asks for, bought now and
  not `later`; (3) a reading of the housing's temperature during the vent: the tool list's infrared thermometer, meant
  for "the HEPA housing read before it is lifted" (PR 505 59cf1d8 `procedures/tools-and-supplies.csv:20`, to be
  borrowed), will do if it is in hand, or a thermocouple taped to the housing.
- **Start the first vents well under 10 L/min (added in the last pass; suspected, not measured).** The 10 L/min is
  the design's estimate of "slowly", with no basis given. At that flow the gas reaching the filter passes 1 % O₂ in
  7 s and 5 % in 38 s. The oxygen a fresh layer of soot can take up is small by my estimate (0.06-0.6 L for a T3
  build's fume, 2-24 kJ of heat), so all of it is there within the first minute and the rate is set by the soot,
  not by the supply. At 1 L/min the same ramp takes ten times as long
  ([`checks/purge_time.py`](checks/purge_time.py) §4). The design's own figure for a controlled first oxidation is
  air at "no more than about 0.3 L/min into a sealed container", or steps of 0.1, 1, 5 and 21 % O₂ "pausing at each
  step until it cools" (PR 505 59cf1d8 `procedures/07h-fines-waste.md:25-27`), and its dust hazard analysis lists
  "how far the vent passivates the HEPA" as a gap (`08b-dust-hazard-analysis.md:124`). So fit the needle valve,
  start near 1 L/min with the housing's temperature watched, and raise the flow only while it stays cool.
- **Who, when:** the gas thread; parts on the Jan 4 order; working before the first aluminum build (dry runs and
  bare-plate tracks don't need it).

### O-1. As bought, no supervisor branch can run a purge or a vent (must-fix: the machine can't work)

- **Place:** PR 294 499a3a4 `budget-35k/decisions.csv` (G6 percent sensor and G8 sample pump are `later`); PR 510
  bda5bdc `control/ftctl/supervisor.py:729` (the trace cell opens only on `o2_pct`), `:349` (a missing `o2_pct` is
  an O2_HIGH fault), `:1646` (the vent waits on `o2_pct`), `config.py:595` (`now_set()`, the bought stages);
  PR 562 85ab455 `control/ftctl/config.py:50, 92-107` (`pct_fitted`, timed cell opening and timed vent, but no
  `now_set()`, no X-LSM150A, and a "byu-screw" drive option with no driver behind it: PR 510's `hw/stepdir.py`
  is not on this branch); PR 556 6b4855a (the scan driver only).
- **What goes wrong:** the branch that drives the bought stages (510) faults at start-up without the sensor that
  wasn't bought; the branch that runs without the sensor (562) can't drive the bought stages. The three branches
  left the same commit 59, 39 and 17 commits ago and have not been merged. PR 562's timed cell opening also admits
  the cell first sees 5-13 % O₂ ("the cell saturates for a few minutes"), and its timed vent assumes the air flow
  G-2 shows isn't there.
- **How I know:** read on the three branches' code; PR 562's own text says "FT-1 as bought could not have started a
  build" (`build-modules/README.md:505-508`); and PR 505's procedure records the gap (`06a-operating-sop.md:124-126`,
  "README §4 finding 20"; the findings are `procedures/README.md:151-158`, finding 10, and finding 20). The modules
  helper found the same independently. Then by running each branch's own simulator with the percent input left empty,
  as it is on the machine as bought ([`checks/supervisor_as_bought.py`](checks/supervisor_as_bought.py)): PR 510 with
  `now_set()` and PR 556 both stop at time zero with `O2_HIGH`, "o2_pct signal lost (4-20 mA loop below 3.6 mA)",
  having used no argon; PR 562 with `pct_fitted = False` runs a build through, and has no `now_set()`. The repo's own
  `simulate --now` passes only because the simulator supplies the sensor that was not bought. PR 510 also says of
  itself "No command runs a build on the machine yet": a `run` command that builds the supervisor from the real
  backends "is still to write" (`control/README.md:1159-1161`).
- **Smallest fix:** one branch with `now_set()`, `pct_fitted = False` and the scan driver together, run end to end
  on the simulator with the bought set; or buy the percent sensor (G6) on Jan 4. The software route is the quicker
  one: G6 is a second room monitor, a diffusion sensor, and on the exhaust it "needs a flow cap or a hood over the
  HEPA's discharge, not identified yet" (PR 517 4395741 `parts.csv`, row G6; the assumptions audit's GAS-27 says
  the same), and once the exhaust is ducted (G-1) it has to sit in that duct.
- **Who, when:** the supervisor thread; before the first purge. Passed to the firmware and supervisor audits too.
- **A second thing stops every copy at time zero (found in the second pass):** the Pi's four thermocouples are
  deferred, and the supervisor faults on an open one. See H-2.

### O-2. The trace analyzer as plumbed and scaled (should-fix; every part of it is cheap)

- **Place:** PR 517 4395741 `PID.md:32` (sample from the CB75's tap), `parts.csv` G5 and G9 ("The analyzer samples
  the vent line"); PR 506 2837a3a `wiring/GAS.md:171-172` ("Its tee goes between the ball valve and the stub. This
  run doesn't move G-04"); PR 510 bda5bdc `control/ftctl/hw/pinode.py` (`"o2_ppm": (0, 0.0, 10_000.0)`),
  `config.py:36`; PR 294 `cad/vendor/gas-vacuum/FLOW.md:9`.
- **What goes wrong:**
  1. **Scale.** The maker's manual: a three-range unit ships on Auto and sends full scale of whichever range is
     active; "Without use of the TTL signals, the interface device cannot distinguish which range is in use." On a
     0-100/1,000/10,000 unit a true 900 ppm reads as 9,000 ppm in `ftctl`, so the purge never ends or the build
     trips. A unit whose top range is 1,000 ppm cannot show the 1,500 ppm trip. The repo doesn't record the bought
     unit's range code.
  2. **Sample point.** Three documents give three places. The CB75's tap is a dead leg during the purge (the check
     valve is shut below 6.9 mbar) and draws from the collector at the floor, where the argon arrives first. A tee
     on the room side of the vent's ball valve is at room pressure and breathes room air once the valve shuts.
  3. **Sample flow.** The maker asks for 0.5-1.0 L/min at 0.1-1.5 psig. The box gives 1-2 mbar in the purge
     (about 0.1 L/min, and a 2-3 min lag) and 6.9 mbar in dwells. The pump (G8) is `later`. PR 508 c7437d4's
     commissioning check 9 measures this flow, with a pass mark of 0.5-1.0 L/min "at the box's +5 mbar", and
     says of the pump "expect to need it" (`commissioning/README.md:35, 464, 475`). So the design expects
     the result; the test comes after the Jan 4 order, and it is taken at the build's pressure, not the purge's.
  4. **Dust and air.** The tap is ahead of the HEPA; the maker wants an in-line filter above 3 mg/ft³, and my
     estimate is 0.3-2.8. Only the inlet has a solenoid; the maker's outlet valve is closed by hand, or the cell
     sits in room air between builds.
  5. **Arrival (added after the comparison).** The Dec 19 review's receiving table says "power it and read room air
     (20.9 %)" (PR 294 499a3a4 `shop/rubber-duck-dec18.md:1815`, `:1890`). A trace analyzer cannot show 20.9 %: its
     largest range is 10,000 ppm. And the maker ships it with both valves shut: "Do not open these valves until ready
     to process the sample gas through the sensor housing. When the instrument is not in use, keep the sensor housing
     inerted" (manual §5.1.2); a cell that has sat in air takes about an hour on gas to settle (§7.1). PR 505's
     receiving draft has the right check: flow argon and watch the reading fall (`procedures/01-receiving.md:128`),
     and so does PR 517 4395741 (`gas-monitoring/README.md:360-361`: "check on arrival that its cell responds, without
     opening it to air"). That check needs 0.5-1.0 L/min of argon at under 1.5 psig, and the regulator and flowmeter
     that could give it (G1b) are not bought yet, while the return window closes between Jan 22 and 29 (RD `:1815`).
  6. **The alarm relay that feeds the scan controller's oxygen permit (added after the comparison).** The system
     review left open "which relay, which contact and which set point" (PR 653 43c39a4e
     `review/system/1-interfaces.md:93`). The maker's manual answers the contact: the relays ship non-fail-safe
     (SW6 switches 1-4 off, §3.3.1), and its Table 1.0 gives the pair that is shorted in alarm as NO-COM with
     fail-safe off and NC-COM with it on. So as shipped, the contact that is closed for "no alarm" (28-26 on
     alarm 1) is also closed with the analyzer unplugged. With the switch on, wire the permit through 27-26:
     closed only when the analyzer is powered and under its set point. Switch 6 of the same block chooses
     whether an alarm clears by itself or waits for a button. One catch on a used unit: switch 8 ships on, and
     then "the analyzer will ignore the switch settings altogether" and start from its stored configuration
     (§3.3), which is its last owner's. Read the stored set points and relay modes at the front panel before
     anything is wired to them, and put switch 8 off if the switches are to rule.
  7. **The cell is opened above its range at every start (found in the second pass; in none of the four reviews,
     though the design's own branches disagree about it).** The maker: exposure to
     "excessive levels … concentrations beyond the highest range of the analyzer" "must be avoided to help
     preserve the longevity of the sensor", and its own protection option shuts the cell at 20 % of the top range,
     2,000 ppm on a 10,000 ppm unit (manual, Addendum 1). PR 517 4395741 reads the manual the same way: keep the
     valve shut "until the box is below 10,000 ppm", and the supervisor's 1.5 % "is also above the cell's top
     range" (`gas-monitoring/README.md:368-372`). The supervisor branches did not take that limit. PR 562 85ab455
     opens the cell on a timer, 103 s into the purge (`control/ftctl/config.py:92-101`), so that it reads high
     and then falls, and accepts that "the cell saturates for a few minutes, which costs it a little life"; on
     the design's own three mixing cases the box is then at 1.0 %, 4.9 % or 12.9 %, and the cell sits above its
     top range for 0, 1.9 or 9.0 min. The 1.0 % case is the CFD's purge through the diffuser alone, and that is
     not the purge as bought: with the purge valve open 8 of the 20 L/min enter through the nozzle, "so its
     3.1 / 4.9 min is not the case as bought" (PR 506 2837a3a `wiring/GAS.md:189-192`). The machine will sit
     nearer the middle case. With a percent sensor PR 510 bda5bdc opens it at 1.5 % (`config.py:37`),
     still 1.5 times the top range. The manual gives no recovery time after such an exposure, only that the time
     to a true reading grows with it (§7.1), so on the as-bought machine the purge's end waits on a cell that has
     just been over-ranged, with 20 L/min running. And no timer setting avoids it while the sample is taken at the
     check valve's tap: the exhaust line does not flow during the purge, so the first 0.24 L the cell draws is
     that line's own content, air on a machine that stood open, for 1.8-2.8 min at the purge's sample flow
     ([`checks/purge_time.py`](checks/purge_time.py) §3).
  8. **Its power (new; found in the second pass; check before it is first powered from the cabinet).** The
     wiring feeds the analyzer 24 V DC on terminals 29 and 30 (PR 506 2837a3a `wiring/make_wiring.py:205, 720`;
     `control/io-list.csv:60`). The maker labels those terminals BAT+ and BAT− (§2.2.1) and sells a built-in NiMH
     pack as an option (§1.4.11), with this warning: "The battery option should never be used when the analyzer
     is powered from a separate DC source. This will cause the batteries to overcharge which may cause the
     batteries to explode" (manual p. 19). The repo doesn't record whether the used unit has the pack. If it
     does, run it from its own AC cord (its line-voltage jumper ships at 115 VAC, §5.1.1) or have the pack taken
     out, and never connect the 24 V. This point alone is a must-fix if a pack is fitted.
  9. **Nothing checks the reading's accuracy before the first builds (found in the second pass).** The span
     gas is `later`: "before G5's first scheduled span check, 2-3 months after it arrives" (PR 517 4395741
     `parts.csv` G5b; `gas-monitoring/README.md:42`), and PR 517 says of its arrival checks that neither "gives
     the reading's accuracy: that is G5b's job" (`:373-374`). PR 508 c7437d4's check 9 needs that gas and a span
     port at commissioning (`commissioning/README.md:441-450`), the assumptions audit counts on check 9 for day 0
     (PR 561 7df1093a `areas/CTL-notes.md:90`), and the Jan 4 list has no span gas. The span port "isn't chosen"
     either (the same `parts.csv` row), and PR 506's gas documents name none. So the 1,000 ppm start rests on a
     used cell of unknown age, and so does the first build's own decision rule: "O₂ under 1000 ppm throughout:
     the process set is off … O₂ high or wandering: the vacuum cube (FT-1V) is the next step" (PR 508
     `commissioning/README.md:907-909`). A cell near the end of its life reads low (how electrochemical oxygen
     cells generally fail; this maker's manual does not say). One caution on the arrival check itself (my
     reasoning, not the maker's text): a spent cell and a good one both read near zero on pure argon, so the
     check only means something if the reading is seen to move, as it will when the line's own air passes the
     cell in the first seconds.
- **How I know:** maker's manual (rev 4.0619, §1.2, §1.4.11, §2.2.1, §2.2.3, §3.3, §3.3.1, §5.1.1, §5.1.2, §5.2.6,
  §5.2.7, §5.2.9, §7.1, p. 19 and Addendum 1, read today; the retry read the same revision again from a fresh copy,
  and §2.2.1's "If the primary power to the instrument is direct current (DC), wire to terminals 29 (BAT+) and 30
  (BAT-)", p. 19's warning, §5.2.6's range sentence, §3.3's switch 8 and §3.3.1's fail-safe default all match the
  quotations here), the files quoted, and calculated
  ([`checks/gas_checks.py`](checks/gas_checks.py) §3, §4, §7; point 7's times are from PR 562's own `Gas` settings,
  worked by hand: time constants 0.56, 1.18 and 3.5 min).
- **Smallest fix:** on arrival read the model code, ranges, cell date, options (a battery pack above all) and the SW6
  switches, with the two valves left shut. First power-up on its AC cord. Borrow a low-pressure argon source (a 0-1
  L/min rotameter and a needle valve off any argon regulator) and do PR 505's argon check inside the return window.
  Lock the range by hand on the top range (A1 + A3 keys) and set `analyzer_range_ppm` to it. Give the analyzer its own
  port high on the box or on the vent line ahead of the ball valve, with an in-line filter, and a small pump with a
  0.1-1 L/min rotameter on its outlet. Set SW6-1 on and wire the permit through 27-26. Span it at Provo's pressure.
  Open the cell no earlier than the slow-mixing time to its top range (11 min at 20 L/min), which helps only once the
  port is off the exhaust line (point 7), and let the rotameter on its outlet, not a high first reading, prove that
  it is sampling; or buy the percent sensor (G6) and open at 1 % or
  less (O-1 says what G6 still needs). Decide the span gas before Jan 4: buy it with its regulator and a span port now
  (about $530 by PR 517's figures, and its regulator "Typically ships in 2 weeks"), or write down that the first
  builds' oxygen numbers are unchecked and take the span steps out of check 9.
- **Who, when:** whoever unpacks it, today; the gas thread for the parts on Jan 4; the supervisor thread for the
  scale; the wiring thread for the relay contact.

### G-3. Argon per build against FT-1's one cylinder (should-fix; blocks T3, not the Ø40)

- **Place:** PR 294 499a3a4 `fast_track.py` `argon_t3()`, `out/summary.md`, `budget-35k/t3.md` ("EHS's cylinder
  rule": two cylinders in the booth, not manifolded, and they are the atomizer's); PR 517 4395741
  `gas-monitoring/README.md:39, 45-49` (one cylinder for FT-1, changeover and cylinder gauges `later`); PR 510 bda5bdc
  `control/ftctl/config.py:571` (`argon_low_between_scans: bool = False`), `faults.py:137` (GAS_FLOW_LOST is
  "recirculating loop only"); PR 562 85ab455 `build-modules/README.md` (its build table).
- **What goes wrong:** the repo's "about 15 std m³, 1.6 size-300 cylinders" for a three-bar build
  (`README.md:441-442`) assumes low flow whenever the laser is off, no heat-up, and nameplate contents. As the
  supervisor runs by default, on the bought 26 mm/s stage, it is **22-24 std m³, 2.5-2.7 usable cylinders** (up to 2.9
  when the supervisor's dwell rule stretches the build to 10-13 h; 2.0-2.2 with the low-flow switch on, which is off
  by default and has been tried only in the simulator). One cylinder lasts 2.0 h at 86 L/min, so a build needs two
  swaps, with a hold that exists only on PR 510 and has been tried only in its simulator
  (`control/tests/test_hold.py`). (The count puts the 15-30 min heat-up at the build flow, as the supervisor's
  sequence leaves the main valve open; if the needle valve stays at the purge setting until arming it is 0.8-1.7 std
  m³ less.) PR 562's figures for the tall Ø40 and the one-bar T3 (0.6 and 0.6-0.7 of a cylinder,
  `build-modules/README.md:650-651`) hold only with that switch on, as it says itself for the tall Ø40 ("or 1.56
  without it"), and not with the procedure's 30 % margin. The shallow Ø40 build fits easily (0.25-0.35 of a cylinder).
  When a cylinder runs out nothing notices: the cross-flow stops with the laser on, the box pressure falls, the
  analyzer loses its sample flow and reads the last gas it saw. The window thermocouple is the backstop, once it is
  fitted (H-2). The design's own detection is planned and `later`: cylinder transducers with an "Enough argon" check
  before a build and a "Low cylinder" warning, (the gap list's "Not in the design yet: transducers on the manifold and
  an automatic changeover", PR 294 `video/every-step/GAPS.md:306`), and a box-pressure transmitter with a "Box under
  room" warning (PR 517 4395741 `gas-monitoring/README.md:36-41, 241-253`; they are proposals, "`ftctl` isn't changed
  here"). Until then the stand-in is that "the operator reads the 25GX regulator's inlet gauge before each build"
  (`:39`), which covers a build that fits in one cylinder and not one that needs two swaps. Two smaller things in the
  same budget: the Jan 4 list orders two cylinders (`shop/out/jan4.csv:243`) and a two-cylinder header (`:332`, Harris
  9103310, needed "by first tracks"; the second cylinder and the header's six rows come to about $680 at the list's prices), while
  `budget-35k/t3.md` says to ask EHS before a second one is bought, EHS's rule says "not manifolded", and PR 562
  85ab455 puts both `later`, "after the industrial hygienist's OK" (`build-modules/README.md:775`), as does PR 517
  4395741, which adds that FT-1's first cylinder "is already a third in CB 154, pending EHS"
  (`budget-35k/decisions.csv:43`). The base budget's fallback is one swap "at about 60 % of the build"
  (`budget-35k/t3.md:138-139`) where the count gives two; and each glove-bag purge for a hopper fill or a filter
  change takes up to 0.84 std m³ from the same cylinder (PR 505 `procedures/07a-hopper-fill.md:44-46`). With up to
  three bag sessions a build (fill, unload, sieve) that is as much argon as a shallow Ø40 build itself, so the
  README's "about 2–4 builds per size-300 cylinder" (`:951`) becomes about two.
- **How I know:** calculated ([`checks/argon_per_build.py`](checks/argon_per_build.py); with the supervisor's dwell
  rule, [`checks/dwell_time.py`](checks/dwell_time.py) §5 gives 20.8-21.9 std m³ for the layers alone); two helpers'
  separate counts gave 19.9-22.3 and 21.2 std m³ (2.3-2.5 cylinders) for the same case; PR 562's own table gives
  20.7-21.2 std m³ for main flow throughout before heat-up is added. The base branch's control notes have the same
  size of number for an earlier T3 flow, "20.2-20.7 against 23.3-23.8" std m³ with and without the low-flow switch at
  110 L/min (PR 294 499a3a4 `control/README.md:293-297`), while the top README, the budget and the cylinder plan still
  carry 15 and 1.6. Read after the cold set: the supervisor's own simulator gave 26.6 m³ in the box, about 22.4 std m³
  (PR 564 1edb6501 `ablation/results/recoat_control/README.md:26`), and the assumptions audit's recompute expected
  23.7 std m³ (PR 561 7df1093a `recompute/COMPARISON.md:36`). The supervisor's own simulated heat-up is shorter than
  the 15-30 min I allowed (9.5 min on the T3, 13.6 min on the Ø40;
  [`checks/supervisor_as_bought.py`](checks/supervisor_as_bought.py) §1 and §6), which puts the total at the low end
  of my range. That nothing notices an empty cylinder was then run: in PR 510's own simulator, with every argon flow
  set to zero from one layer on and the supervisor not told, the build goes on scanning in still gas for 5 min (T3) to
  15 min (Ø40) until the simulated oxygen passes the 1,000 ppm start gate, holds for 10 min and ends in `O2_TIMEOUT`
  ([`checks/cylinder_empty_sim.py`](checks/cylinder_empty_sim.py)). The oxygen reading is the only thing that reacts,
  and on the machine that reading needs the box's pressure to push its sample (O-2), so the real delay is longer. The
  gas-flow and box-pressure checks exist only for the recirculating loop (`control/ftctl/supervisor.py:233-307`). The
  same run shows what a fault leaves behind: after a safe stop the once-through valves "stay as they are"
  (`supervisor.py:1661-1663`), so the main valve stays open at the build flow, 27 or 86 L/min, until someone shuts it
  at the panel. PR 505's procedures know this one: "Its safe stop ends in STOPPED with the argon flowing and the
  heaters off" (`procedures/README.md:124-127`, finding 2), and the operating procedure vents by hand until a command
  exists. A faulted T3 build empties a full cylinder in two hours, into the room (G-1).
- **Smallest fix:** take the second cylinder and the header off the Jan 4 list until EHS answers, and ask EHS now
  for what a T3 build really takes (three cylinders' worth with swaps, or a changeover and a spare). Put a pressure
  switch on the regulator's outlet, wired to a hold (about $50). Bench-test the low-flow-between-scans switch. Leave
  the needle valve at the purge setting through the heat-up. Make the safe stop drop to the idle flow once the
  laser is off, as the cool-down already does.
- **Who, when:** Sterling with EHS, before the Jan 4 list is approved; the supervisor thread; switch on the Jan 4
  order; before any T3 build.

### G-4. The T3 exhaust as listed leaves no room under the relief (should-fix; the Ø40 is fine)

- **Place:** PR 517 4395741 `bom-full/lines/gas-water.csv:50-53` and `parts.csv` G4 (the 5169K72 housing with 1/2 in.
  ports on a 3/4 × 1/2 nipple; the CB75); PR 294 499a3a4 `fast_track.py:262-267` (the "bigger bores" case assumes
  "a 1 in. bore … and a HEPA housing with 3/4 NPT ports"), `cad/vendor/gas-vacuum/FLOW.md` ("+21.3 mbar while
  lasing … no room for the relief"); PR 506 2837a3a `wiring/GAS.md:98-102` (relief set at 18.5 mbar on the 14.9 mbar
  case).
- **What goes wrong:** the relief's 18.5 mbar setting stands on an exhaust that isn't the one on the list. With the
  listed parts the box runs at 20-22 mbar at 86 L/min with a clean filter, so the relief lifts and vents unfiltered
  fume from the door top, or the filter has no room to load before it does. How fast it loads has not been measured,
  as the design says itself: PR 517 4395741 sets the change point by pressure and leaves any cap by mass or by builds
  to the procedures (`gas-monitoring/README.md:340-342`); the filter procedure sets a first cap of "10 builds the
  first time (*estimate*)" and notes that "How many grams a build leaves there hasn't been weighed" (PR 505 59cf1d8
  `procedures/08a-hepa-change.md:57-58, 78-81`), and the dust hazard analysis has "grams of condensate a build
  (*estimate*)" (`procedures/08b-dust-hazard-analysis.md:142`). (I first wrote that no file had a cap by builds; a
  helper found this one.) My estimate, added in the second pass, uses the design's own figure for the media, 300-800
  cm² (`fast_track.py:268`): at 86 L/min the rise is about 2 mbar per gram of fume in the best case, 18 in the middle
  one and over 200 in the worst, so one three-bar build (0.24-2.4 g) uses from a third of the 1.5 mbar that PR 517
  allows on the T3 to many times it ([`checks/filter_loading.py`](checks/filter_loading.py): a cake of 20-100 nm
  condensate; suspected, not measured, and the spread is two orders of magnitude). On the Ø40 it is 0.65 mbar per gram
  in the best case, 5.7 in the middle one and 74 in the worst, against 7.5 mbar allowed and 0.02-0.4 g a coupon build:
  from less than one coupon build at the worst corner to a few hundred at the best. So the T3 probably needs several times the filter area as well as bigger
  ports.
- **How I know:** read on the files (the repo's own FLOW.md says so; PR 505's P-08a calls it "don't run"), and
  calculated from the listed bores ([`checks/gas_checks.py`](checks/gas_checks.py) §5: 20.3-21.7 mbar; the gas
  helper's rebuild gave 15.3-18.3 mbar, still without room). At 27 L/min the Ø40 sits near 8.5 mbar.
- **Smallest fix:** a low-crack check valve (2 mbar or less; then the analyzer needs its pump, O-2) or a housing with
  3/4 in. ports. PR 506 already allows for the first: "If a ~0.03 psi check valve replaces the CB75, re-trim it to 15
  mbar" (`wiring/GAS.md:19, 150-153`). Then measure the clean element at 86 L/min on the bench; and re-set the relief
  after the Wiegmann door's proof test (G-8). Add the duct's drop (G-1). On the first builds, write down the box gauge
  at the build flow every half hour: that is the element's loading rate, and it decides whether one element or two in
  parallel (the parts list's own fallback, `parts.csv` G4) serves the T3. Measure the listed check valve's cracking
  pressure on the bench when it arrives: the 6.9 mbar (0.1 psi) is a reseller's listing (`FLOW.md:63`; I read the same
  figure on that listing today), the maker's catalog table gives none, and it is a third of the T3's budget and most
  of the Ø40's. It is a compressor check valve with a spring, so a higher figure would not be a surprise, and its flow
  coefficient is assumed. Settle the order at the same time: as drawn the check valve is ahead of the filter, where
  soot reaches its seat, and the procedures already ask which order is meant (PR 505 59cf1d8
  `08a-hepa-change.md:51-54`).
- **Who, when:** the gas thread; the housing and check valve are on the Jan 4 list, so decide before then.

### G-5. Two hand valves that nothing checks (should-fix)

- **Place:** PR 506 2837a3a `wiring/GAS.md:167-168` (door-top vent: "It is shut for every build"), `:193-195`
  (purge branch: "Left open during a build, the valve sends 49 of the 86 L/min to the diffuser … The meter still
  reads the full 86, so nothing flags it. The written procedure checks the valve is shut before ARM");
  PR 505 59cf1d8 `06a-operating-sop.md` (no step names either valve).
- **What goes wrong:** vent left open on the Ø40 bed: the box sits at 3.5 mbar, under the check valve's crack, so
  all the process gas and fume leaves unfiltered through the door top. On the T3 about half does. Purge valve left
  open: the nozzle gets 37 of 86 L/min and the bed loses its sheet. The procedure also never says when the flow is
  taken from the purge's 20 L/min to the build's 27 or 86.
- **How I know:** calculated ([`checks/vent_left_open.py`](checks/vent_left_open.py)); the gas helper's count gave
  52-53 of 86 L/min out of the vent; the purge-valve split is PR 506's own model; the SOP was searched for both.
- **Smallest fix:** pipe the vent's stub into the exhaust ahead of the HEPA; add both valves to the SOP's start-up
  with a check that the box gauge reads its usual pressure at build flow before arming.
- **Who, when:** procedures and gas threads; before the first build.

### G-6. A single-stage regulator locked at 30 psig with a 40 psig relief behind it (later; was should-fix)

- **Place:** PR 506 2837a3a `wiring/GAS.md:18`; PR 517 4395741 `parts.csv` G1b (Harris 25GX 3000540, not bought yet).
- **What goes wrong:** the 25GX is a single-stage regulator, so its outlet rises as the cylinder empties. At a
  typical 1 psi per 100 psi the relief opens with about 1,600 psig still in the cylinder and vents argon into the
  room; below about 0.4 it doesn't open, but the build flow, set by a choked needle valve after it, still drifts up
  over a cylinder: by about 12 % at 0.2 psi per 100 psi, 17 % at 0.3, and 24 % from 0.4 up, where the relief caps
  it (86 becomes 96 to 106 L/min), toward G-4's pressure limit and G-7's pick-up band.
- **How I know:** the maker's catalog sheet heads the 25GX "single stage regulator" and gives no number for the
  effect ("Excellent pressure regulation from full to empty cylinder"; Harris/Lincoln Electric sheet, read today);
  calculated over supply-pressure effects of 0.2-1.5 psi per 100 psi, about 1 being typical of a single-stage regulator
  ([`checks/gas_checks.py`](checks/gas_checks.py) §6). One search result gave 0.2 psi per 100 psi for this model, but
  no page I could open showed it. The size of the effect is therefore suspected, not measured.
- **Why it is rated down:** a Ø40 build uses a quarter to a third of a cylinder, so the drift within one build is a few
  percent and the operator sets the flow on the meter at each start. It matters only for T3, where a cylinder
  empties in two hours. The cost of getting it wrong is one regulator (about $150).
- **Smallest fix:** on the first cylinder, log the delivery gauge against the cylinder gauge; if it climbs more than
  about 4 psi, fit a two-stage regulator or a small line regulator before any T3 build.
- **Who, when:** the gas thread; when G1b is ordered and at the first purge.

### G-7. The cross-flow sits inside the pick-up band (later; was should-fix: the design already plans the test)

- **A correction first.** My cold finding said that nothing tests this, and that the CFD was held against the top
  of the band only. Both were wrong. The base branch's coupled model has the whole band and says "a 10-minute blow
  test settles it" (PR 294 499a3a4 `analysis/coupled/README.md:35`; `README.md:1517-1519`), and PR 508 c7437d4
  writes the test out with its pass mark: a velocity survey, then a 10-minute blow over one spread layer,
  photographed under raking light (`commissioning/README.md:481-531`, check 10). I had skimmed PR 508 as laser
  checks and read it in full only in the second pass. This is the design's own open question with a planned test,
  so the rating drops to later.
- **Place:** PR 294 499a3a4 `README.md` §3.4 (0.053 Pa threshold for the Ø40) and §FT-1T3 (0.118 Pa for the T3),
  `analysis/out/cfd/ft1t3.md`, `analysis/coupled/README.md:35`; PR 508 c7437d4 `commissioning/README.md:481-531`;
  PR 510 bda5bdc `control/ftctl/commission.py` (the branch that drives the bought stages has no such routine).
- **What can go wrong:** the two thresholds are the two ends of one uncertain number (the powder's cohesion in Shao
  and Lu's formula). On the T3 the design's CFD has a mean of 0.056 Pa (the coupled model) with peaks of 0.10 Pa
  over the bars and 0.145-0.155 Pa on the plate (`analysis/out/cfd/ft1t3.md:151`): the mean sits at the bottom of
  the band and the peaks at its top. The Ø40's 0.055 Pa mean is at the bottom too. If the sheet lifts powder, bars
  near the nozzle lose their layer.
- **How I know:** calculated ([`checks/crossflow_pickup.py`](checks/crossflow_pickup.py): flat-plate shear
  0.04-0.12 Pa over the plate at 86 L/min, thresholds 0.053-0.118 Pa); the gas helper's separate estimate gave the
  same band; the design's coupled model and the assumptions audit's recompute reach the same place by CFD.
- **What is still open:**
  1. The test's scoring (`crossflow_check`) is on PR 508's copy of the supervisor, a fourth copy (O-1).
  2. Its fallback is to "lower the flow in 10 % steps until it doesn't" move powder. On the T3 that trades against
     catching the fume; the assumptions audit's recompute puts the onset at 66 L/min and the best flow at 60-70.
  3. Raising the flow to 102 L/min for the far bar, as the README suggests, goes further into the band.
  4. By default the full sheet stays on while the hopper doses and spreads (PR 510 bda5bdc `config.py:571`,
     `argon_low_between_scans = False`), when the fresh layer is at its loosest (the assumptions audit's point);
     the low flow through the recoat that would save argon (G-3) would also help here.
  5. The survey half of check 10 needs a total-pressure tube with a 0.1 Pa micromanometer, or a thermal
     anemometer calibrated for argon; PR 508 lists it "not priced" (`commissioning/README.md:935`) and it is on
     no order. The blow test itself needs only a light and a camera.
- **Smallest fix:** run PR 508's check 10 on the Ø40 in the first week with powder, and on the T3 before its flow
  is taken as fixed.
- **Who, when:** commissioning; first week with powder.

### G-8. What the gas design took from the Saginaw box (should-fix: a week if the door is drilled from the old layout)

- **Place:** PR 294 499a3a4 `analysis/out/fea/struct.md:35-38` ("Between one latch and two hinges", the door's "line
  starts to open at about +22 mbar"); PR 506 2837a3a `wiring/GAS.md` §3-§4 (relief at 18.5 mbar under a 20 mbar
  ceiling; vent and relief places on the door); `parts.csv` E6 (two toggle clamps).
- **What the maker's sheet says** (Wiegmann SSN4 series, read today): "Fabricated from 14-gauge type 304", "Rolled
  lip on three sides of door and all sides of enclosure opening", "Doors are sealed with poured-in-place
  polyurethane gasket", "Collar studs provided for mounting optional subpanels", four screw clamps, a continuous
  hinge.
- **What follows:** the wall is 1.9 mm nominal (measure it). The door is held on all four sides, so its lift pressure
  is probably well above 22 mbar, which would give G-4 its room, but nobody has computed or tested it. The vent's and
  relief's places were laid out on the other door (PR 506 2837a3a `wiring/drawings/README.md:319-328`: "material: the
  Saginaw door, 0.075 in. 304", with the note "check both against the CAD before cutting") and have to clear the lip,
  clamps and hasp. The gasket is poured in, so "swap the gasket first" is no longer a quick fix for a slow purge.
- **The shop programs are for the old box (added in the second pass).** PR 504 cf54bf0 holds six mill programs
  for the box's 41 holes, placed from the Saginaw's solids: "The box (parts.csv E1) is Saginaw's
  SCE-16EL1208SSLP, bought" (`shop/programs/box_holes.py:5`; the table is `shop/programs/out/box.md`). They
  include two cut-outs for the Saginaw's latches and the Ø20 rod hole for the old gland (E-1). The gas panel's
  own holes are in none of them: "Not programmed, because nothing defines them yet: … G9's door vent (not
  designed), and the box's relief valve and pressure transmitter (not chosen)" (`box_holes.py:25-27`), although
  PR 506 designs the vent and the relief and PR 517 picks the transmitter. So every hole in the Wiegmann has to
  be laid out again, and the vent, the relief, the gauge's tap and the analyzer's port (O-2) are in no program
  for either box.
- **How I know:** maker's sheet (read by me and, separately, by the gas helper from the cut sheet and drawing);
  PR 504's program header and hole table, read today.
- **Smallest fix:** when it arrives, measure the wall, the clear opening and the stud pattern; proof-test the door at
  1.5 times the relief with the decay test before drilling anything; then set the relief. Re-run the hole map on
  the Wiegmann's measured faces with the gas panel's holes added, and hold the six programs until then.
- **Who, when:** whoever receives it about Dec 30; before door or wall drawings are released.

### G-9. Eight gas-panel rows are on PR 506 and not on the Jan 4 list (should-fix; found in the second pass)

- **Place:** PR 506 2837a3a `wiring/out/bom-rows.csv:12-16, 30, 39-40` (rows W11-W15, W29, W38 and W39, all
  `now`; their budget rows A50-A54 and A64-A66 are in that branch's `budget-35k/adds.csv`); PR 294 499a3a4
  `shop/out/jan4.csv` and `shop/jan4_list.py:3-8, 37` (the list is built from the base branch's plan rows, order
  rows and `adds.csv`, then merges change files from three reviewers: "optics", "power", "cooling").
- **What goes wrong:** the gas panel PR 506 designed can't be built from the list that will be ordered. The Jan 4
  list has the regulator, the rotameter, the solenoid valves, the check valve and the filter. It does not have:
  - **the flow cap** (an O'Keefe No. 81 orifice, W11) and **the 40 psig line relief** (W12). Together they bound
    the argon at 96.7 and 119 std L/min. The box relief is sized on that cap (the list's own relief line says
    "passes 119 L/min", `shop/out/jan4.csv:288`), and the cap is the most a stuck-open valve can send into the
    room (G-1);
  - **the box pressure gauge** (a Dwyer Magnehelic 2010, W13) and its tap and line (W14). As bought it is the only
    reading of the box's pressure. The relief's proof test reads it (PR 506 `wiring/GAS.md:143-147`); the filter's
    change point is read on it until the filter has a gauge of its own (PR 505 59cf1d8
    `procedures/08a-hepa-change.md:86`; PR 517 4395741 `gas-monitoring/README.md:324-326`); PR 517 puts the pressure
    transmitter off because of it, and notes in passing that "the gauge isn't in this BOM" (`:40`); the design's gap
    list had asked for it ("Not in the BOM: a box pressure gauge", PR 294 `video/every-step/GAPS.md:241`), PR 506
    answered, and the answer did not reach the list; and three fixes in this report lean on it (G-4, G-5, G-8);
  - **the main needle valve** (W38, a second 7833K76; the list has one, `:302`, for the low-flow branch) and its
    nipple (W39). PR 506's fallback without it is to set the flow on the regulator through the orifice
    (`wiring/GAS.md:51-54`), but the orifice is not on the list either. With neither, the only adjustment for the
    20, 27 or 86 L/min is the knob of a 0-145 psig regulator into an open line; the rotameter on the list is the
    one without a valve (`parts.csv` G1b);
  - **the purge branch's tee and ball valve** (W15);
  - **stock for the BYU-built pallet relief** (W29). The list still carries the line it replaces, a "relief valve
    or oil bubbler" with no maker and no part number (`:288`).

  The cause is in how the list is made. The base branch's `adds.csv` stops at A41 (plus A70), and PR 506's added lines
  run A40-A66 on its own branch. The ids themselves collide: PR 506's A40 and A41 are two control cables where the
  base's A40 and A41 are a flow switch and loop fittings, and PR 562 has its own A40-A53 for the build modules (a
  helper found this; I had written "A42-A66"). So the branches have to be merged by part, not by id. The Dec 19
  review's power reviewer brought a little of PR 506 across by hand (one price filled from PR 506's `adds.csv`,
  `shop/jan4_list.py:338-340`, and two of the 26 lines in `shop/jan4-changes/power.csv` name PR 506); there was no gas
  reviewer (`:37`).
- **How I know:** measured on the files, two ways. I searched the list for each part by name and by number: no
  orifice, no pop or safety valve, no Magnehelic or manometer, one 7833K76, and one ball valve among the gas rows (the
  door vent's). And I compared the two branches' `adds.csv` files: the eight gas rows (A50-A54, A64-A66 as PR 506
  numbers them) are on PR 506 only.
- **Smallest fix:** add the eight rows to the Jan 4 list and put W29's stock in place of line 288. Pick the four that
  PR 506 left "not chosen" (the line relief, the box tap, the purge branch's tee and valve, and the nipple). Confirm
  the orifice's part number and lead time on the maker's sheet: PR 506 marks the number "inferred", because the
  maker's site did not answer its run. By PR 506's own estimates the eight come to about $270. The cost of missing
  them is the gas panel waiting on an orifice and a gauge in the week it is due, Jan 19. Count the tube fittings at
  the same time: PR 506 says the re-plumbed panel's fittings "haven't been counted against G7's and G10's rows"
  (`wiring/GAS.md:292-294`).
- **Who, when:** whoever keeps the Jan 4 list (Sterling), with the gas thread; before the list is approved.

### G-10. The well block's leads cross the back wall loose, in a one-hole gland (should-fix; retry)

- **Place:** PR 294 499a3a4 `cad/vendor/motion-powder/mp_leads.py:11, 19-21` (eight PTFE heater wires, Ø1.88, run
  "from the splices to the back wall's M20 gland", laid "as a ring of eight wires round the thermocouple", with the
  probe's TT-K-24 duplex lead in the middle; "the M20 gland holds the bundle at the wall"); `cad/ft_model.py:304-307`
  (the leads "run along x -95 to their M20 gland in the back wall"); `bom-full/lines/electrical.csv:57` (the box's
  back-wall gland for the well-block leads, H3, FT-0 and FT-1: a HUMMEL HSK-K M20, clamping 6-12 mm, one hole; the
  substitute a Bimed BM-ENX-22-W). No branch has a multi-hole insert, a connector or a sheathed cable at that wall
  (searched PRs 294, 506, 517 and 562).
- **What goes wrong:** a one-hole gland seals on one round cable. Round nine loose conductors its insert closes on
  the outside of the bundle, and the gaps between the wires stay open along its whole length. Counting only those
  gaps, in the tightest pack there can be (every wire touching its neighbors, the insert filling every outer cusp),
  the leak is 0.2-1.0 L/min at +10 mbar, two to ten times the decay test's pass mark of 0.1 L/min (PR 506 2837a3a
  `wiring/GAS.md:23, 228-236`). Real gaps are larger, and the flow goes as the fourth power of a gap's size. So the
  box fails its decay test as drawn, at the first commissioning step and for FT-0 as well. The design's own leak hunt
  names "the glands of the box's back wall" (`GAS.md:253`), so the hunt finds it within the hour; the fix then
  waits on a part. In service the same gaps pass 0.04-0.7 L/min at the +2 to +7 mbar dwell, against a 2 L/min dwell
  flow, and they let air in whenever the box falls below the room, as in a power cut's cool-down (PR 505 59cf1d8
  `procedures/08c-incident-plan.md`, row 11).
- **How I know:** read on the files (the places above), and calculated
  ([`checks/gland_bundle_leak.py`](checks/gland_bundle_leak.py): a gap between three touching Ø1.88 wires is
  0.142 mm², 0.193 mm across hydraulically; laminar, Re 100-150; six to nine such gaps). A second way: the gland
  makers sell single-entry glands for one cable and multi-entry glands or multi-hole inserts for several loose wires
  (Lapp: multi-entries "are designed for inserting multiple cables or wires", single-entries are for feeding in "only
  1 cable or 1 wire", [lapp.com](https://www.lapp.com/en/de/products/cable-glands/multi-entry-systems/c/113985);
  and M20 inserts with several holes are stock items, for example Lapp 53320340, which element14 lists as "insert
  gland M20 3x4"). The sweep helper's own estimate was 0.1-0.3 L/min.
- **Smallest fix:** a sealed crossing for the nine conductors in the drawn M20 hole: a multi-hole seal insert with a
  hole sized to each wire, or two glands with four- and five-hole inserts, or a short sheathed multicore at the wall
  spliced inside the box. Tens of dollars, on the Jan 4 order. If it takes a second hole, put it in the Wiegmann's
  new hole layout (G-8). Then run the decay test as planned.
- **Who, when:** the gas and wiring threads; on the Jan 4 order, settled before the back wall is drilled. Rated
  should-fix because a failed decay test and a wait for the part would cost about a week at commissioning, against
  tens of dollars now. It is a borderline rating: silicone worked round the wires inside the insert might pass the
  test the same day, but silicone does not bond to PTFE and the box already counts its RTV as a source of film on
  the cover slide, so I would treat that as a stopgap.

### P-1. Nothing confirms the hopper is at its park before a scan (should-fix)

- **Place:** PR 510 bda5bdc `control/ftctl/supervisor.py:1131-1167` (the layer loop: spread, then straight to
  `S.SCAN`), `:527-567` (the drift check: every 5 layers, after the return stroke), `config.py:537-553`,
  `control/io-list.csv:96` ("no encoder: no following error, no stall flag").
- **What goes wrong:** the bought X-LSM150A is an open-loop stepper. If the blade or lips catch during the spread it
  loses steps, the controller still reports the right park, and the laser fires with the hopper over the bed: into its
  powder, its silicone cord and its motor cable, with stray reflections up toward the window. The drift check sees the
  lost steps only after the next return stroke, up to five layers later, and with stage firmware older than 7.07 it
  only warns. P-4 makes a stall on the first hot stroke likely enough to plan for. The parks leave little room for
  one: the CAD sets them 3 mm outside the scanned envelope at the hopper's top, where the envelope is narrowest (PR
  511 cc3a034 `cad/ft_checks.py:478-484`). At bed height that puts the Ø40 hopper's lips and cord 6-7 mm outside the
  Ø30 build area's beam, and 1-2 mm outside the whole field's, at the supervisor's parks (PR 510 bda5bdc
  `control/ftctl/config.py:193`; [`checks/park_margin.py`](checks/park_margin.py), which reproduces the CAD's own
  18.61 mm envelope and −31.6 mm park). So a carriage 6-7 mm or more short of its park is in the path of the outermost
  vectors. The T3 is worse placed: its lasing park has the same 6 mm, and its other park is inside the scanned
  rectangle by design ("the hopper overhangs the plate's end there, with the laser off", `cad/ft_checks.py:462-466`),
  so a spreading stroke that stalls anywhere in its first 134 mm of 140.5 leaves the hopper or its cord over the bars.
- **How I know:** maker's page (no encoder; read earlier today) and read on the code (nothing between `spread()`
  and `S.SCAN` reads a position sensor); the powder helper found the same independently. Then by running PR 510's
  supervisor in its own simulator with the carriage made to stop 30 mm short in one spreading stroke
  ([`checks/hopper_stall_sim.py`](checks/hopper_stall_sim.py)): as configured, three to five scans fire with the
  hopper over the bed before the drift check stops the build; with the check every layer, one still does, the scan
  of the layer that stalled.
- **Smallest fix:** a switch or inductive sensor at the right park, read before every scan (better: in the laser's
  enable chain). `every_layers = 1` shortens the exposure to one scan but does not close it, so it is not a
  substitute. Check the stage's firmware at acceptance.
- **Who, when:** the supervisor thread and one sensor on the Jan 4 order; before the first powder layer under the
  laser. Whether the reflection can reach the lens is for the optics audit; if it can, this is a must-fix.
  What I can say from the CAD source: the hopper is an open V of sheet metal with no lid (PR 294 499a3a4
  `cad/ft_model.py:1752-1761`), and its arm and vibration motor sit beside the bed, outside the hopper's width
  (`:1743`, `:1775`). So a stalled hopper shows the beam sloped walls and powder, which scatter and absorb, and
  not a flat face that would send it straight back. That is why I hold this at should-fix.

### P-2. One T3 hopper fill does not last a three-bar build (should-fix; known to the procedures)

- **Place:** PR 294 499a3a4 `cad/ft_model.py:215-262` (bore, blanks, hopper "~125 cm3"), `README.md:850-851`
  ("without a refill"), `shop/out/jan4.csv` (MK-28a-e and MK-30 as drawn); PR 505 59cf1d8
  `procedures/07c-cup-overflow-refill.md:26-44, 116-134` (the cup "can't come out without lifting the T3 block";
  "nobody opens FT-1 during a build to refill"; "a T3 build isn't started until …"); PR 562 85ab455
  `control/ftctl/modules.py` (its pre-build check passes this build).
- **What goes wrong:** the bars cover 71 % of the bore, and powder that melts becomes solid, so a layer keeps
  0.39 g, 1.6-1.75 times a bare layer. Over 367 layers the bed keeps 143-146 g; one fill holds 143-159 g to 5 mm
  under the rim (about 175 g brimful on the CAD's own "~125 cm3"), 1.0-1.1 times that (1.2 brimful on that note). Any real over-dose runs the
  hopper dry before the last layer or fills the overflow (20.5 cm³ with its cup, by PR 505's count): at the
  modeled 0.60 g a stroke the hopper is empty by layer 240-265, the slot backs up by layer 71-82, and slot and cup
  together are full by about layer 125-145.
- **How I know:** calculated from the CAD numbers ([`checks/powder_balance.py`](checks/powder_balance.py)); the
  powder helper's separate script gave the same; PR 505's P-07c reaches the same balance.
- **Smallest fix:** before the flat pieces are ordered, give MK-28 more volume, make the cup larger and removable,
  and correct the pre-build check to count the melted area. Or plan T3 as one bar a build.
- **A correction to my own fix (last pass).** I first wrote "raise MK-28's walls (about 220-250 cm³)". Height alone
  cannot give that. The hopper's top is at 95 mm, and it crosses the plate under the cover-slide holder, whose
  lowest face is 125.5 mm over the bed (PR 294 499a3a4 `cad/ft_model.py:156, 260, 1547`), so a straight raise
  has about 25 mm to use. That is enough (a rim at 115 mm) only if the dose is held near twice a bare layer; at the
  modeled 0.60 g a stroke the rim would have to be at 134-147 mm, and at the configured pulse higher still
  ([`checks/powder_balance.py`](checks/powder_balance.py)). Beyond 25 mm the volume has to come from a longer or
  flared top, checked against the beam at the lasing park (P-1), or the dose has to come down.
- **Who, when:** hopper and fab threads; before MK-28 and MK-30 go on an order.

### P-3. The T3's lasing park puts the slit past the end of the block (should-fix)

- **Place:** PR 294 499a3a4 `cad/ft_model.py:219` (`well=(136.0, …)`, the block ends at x 68), `:262`
  (`park=(-64.0, 76.5)`); `analysis/out/configurations/configurations_long.csv:9330` ("A free-flowing lot … does
  not arch: motor off, it leaks at 40 mg/mm/s").
- **What goes wrong:** through every scan the slit hangs 8.5 mm past the block with nothing under it, so only the
  powder's own arch holds the hopper's contents. A freer lot, or the stage's vibration, lets it run: 40 mg/mm/s
  over 57 mm is 2.3 g/s onto the deck beside an unsealed stage. Over the block the heap chokes the slit; here
  nothing does. The Ø40's parks are both over its block.
- **How I know:** measured on the CAD source, twice: the park and the block's length (`:219`, `:262`), and the
  hopper's own geometry (`:1752-1765`: the V closes on the hopper's center line, the cord sits 17 mm to its left,
  which is what puts the blade "1.5 mm into the slot" at this park). No part in the CAD source sits under the slit
  there (searched for a shelf, tray, apron or catch). The leak rate is the repo's own DEM row; the powder helper's
  Beverloo estimate gave about 13 g/s for free flow. Checked a second way on files that are not the CAD source:
  the supervisor's own table has the same parks (PR 510 bda5bdc `control/ftctl/config.py:193`,
  `"t3": (-64.0, 76.5)`), the CAD's check output has the hopper "at the right park (hx 76.5)"
  (`cad/out/checks.md:499`), and the block's 136 mm is in `cad/README.md:423`. The design's own answer to a lot
  that runs free, a spring-closed gate in the V, is drawn for the Ø40 hopper only, as a backup at quantity 0
  (`cad/README.md:161-176`).
- **Smallest fix:** a shelf at block-top height under the lasing park (two tapped holes in the block's end face, or
  a bracket off the deck).
- **Who, when:** fab thread; the block is already made, so the holes are a BYU job before the T3 hopper is used.

### P-4. The blade and lips are set cold and run hot, with no adjustment (should-fix)

- **Place:** PR 294 499a3a4 `cad/ft_model.py:107-114` (lips 1.0 mm over the plane, a Ø3 silicone cord),
  `fab/parts.py` (cord clamp: Ø2.4 holes for M2 screws); PR 505 59cf1d8 `07c` (dose calibration "In air, cold, with
  the lid open"; hot against cold "is not known"); PR 500 7fdcf98 `install/recoater.md` (a 10 N force cap, written
  for the X-LSM150B); PR 510 bda5bdc `config.py` (`run_current = 0.6`).
- **What goes wrong:** the 40 mm block grows 0.165 mm from room temperature to 200 °C while the hopper, on the
  stage, does not. A cord set to touch cold is squeezed 0.17 mm hot: 7-15 N of normal force over 57 mm, so several
  newtons of drag against a thrust capped near 10 N (PR 500's note). The lips' gap, which sets the dose, closes by 17 %. The
  clamp's holes allow ±0.2 mm and nothing finer.
- **How I know:** calculated ([`checks/heat_checks.py`](checks/heat_checks.py) §4 and §5: Lindley's O-ring formula gives
  0.12-0.27 N/mm for the cord); the powder helper's separate estimate gave 9-17 N.
- **Smallest fix:** slot the clamp's holes; set the cord with the bed at 200 °C; weigh the dose hot at commissioning;
  measure the stage's stall force at acceptance and record the cap. PR 510 bda5bdc plans to set that cap from spread
  strokes, "the lowest current at which 50 spread strokes lose nothing, plus margin" (`control/README.md:1250-1253`):
  run those strokes with the bed at 200 °C, or the cap is set below the hot drag.
- **Who, when:** fab thread for the slots (Jan 4); commissioning for the rest.

### P-5. The Ø40 hopper on the Jan 4 list has the 35 mm walls (should-fix, small)

- **Place:** PR 294 499a3a4 `shop/out/jan4.csv` (MK-08a, MK-08b), `cad/ft_model.py:107`; PR 511 cc3a034
  `process/out/powder_budget.md` ("As drawn (35 mm) it … lasted 275 strokes: not a 15 mm build, nor a 10 mm one");
  PR 562 85ab455 `control/ftctl/modules.py` (`hopper_g` 40).
- **What goes wrong:** three branches give the same hopper 27-31 g, 40 g and 59 g. The 5 mm first coupons fit any of
  them; the 10 and 15 mm builds need PR 511's 60 mm walls, which are not what the list orders.
- **How I know:** read on the three files; calculated ([`checks/powder_balance.py`](checks/powder_balance.py):
  7.8 mm of build on the 35 mm walls, 15 mm on the 60 mm).
- **Smallest fix:** order MK-08a and MK-08b at 60 mm and set `hopper_g` from the drawing.
- **One caution with the taller walls (second pass).** PR 511's own model puts the full 60 mm hopper's first mode
  at 172 Hz, beside the motor's 159-170 Hz (PR 511 cc3a034 `process/out/hopper_modes.md:11, 13`). Its dosing pulse
  then shakes the slit 40 % harder than the short hopper's when full (9.2 against 6.6 g rms) and a fifth less by
  half fill (7.2 g; `:22, 25-26`). The file gives the numbers and draws no conclusion, and the 20-stroke dose test runs
  at one fill. Weigh the dose with the hopper full and half full before the first long build.
- **Its clearance check has no result on the branch (found in the last pass).** PR 511 links three times to the
  output of its check of the taller hopper "against the CAD: clashes over the travel, the beam, the camera's and
  lights' sight lines" (`process/README.md:26, 336`; `process/out/powder_budget.md:11`), and the file,
  `process/out/hopper_rim_checks.md`, is not committed: the branch's file list has the script and no output. From
  the CAD source the taller rim does clear what is above it: its top is at z 60 and the cover-slide holder's
  lowest face at z 125.5 over the bed (PR 511 cc3a034 `cad/ft_model.py:109, 161, 1553`), and the parks are worked
  out with the rim at 60 (`cad/ft_checks.py:478-484`). I did not run the script (it builds the whole CAD model).
  Run it once and commit its output before MK-08 is ordered at 60 mm.
- **Who, when:** fab thread; Jan 4.

### H-1. One thermocouple hole, and one probe on the order, for two thermocouples (should-fix)

- **Place:** PR 294 499a3a4 `cad/ft_model.py` T3 `hp_tc=(0.0, 13.0)` (one hole), `control/io-list.csv` T-05 ("TC-P
  plate (PID), TC-L plate (limit) … down the rod") and T-06 (CN708, 240 °C, latching); PR 506 2837a3a
  `wiring/make_wiring.py:344-347` (TC-L "straight to the CN708"); PR 504 cf54bf0 `fab/out/setup-sheets.md:1288, 1300`
  (program MK-25_A: "Drill 1 x 2.00"). `cad/README.md:790-792` already says the plate "needs a second hole and probe".
  The order follows the drawing, not the wiring: the Jan 4 list and the full bill of materials carry two type K
  probes, one for "the heater plate" and one for the well block (PR 294 499a3a4 `shop/out/jan4.csv:290, 303`;
  `bom-full/order-rows.csv:109, 279`), where the I/O list names three and `parts.csv` H3 says "type K, 3". The limit
  controller itself was bought on Dec 18.
- **What goes wrong:** the wiring needs two probes in the plate, the drawing gives one hole and the order one
  probe: two probes in all for three inputs. Fitted where the order's rows say (the plate's loop and the block's),
  the limit controller gets none: it shows a break, its relay stays dropped and K2 never lets the heaters on,
  until someone shares the loop's probe with it. With both junctions
  in one hole or one sheath, a probe that backs out makes the loop and the limit read low together. Then the plate
  heats at full power and the limit never trips: the bed settles near 380 °C (plate) and 320 °C (block), past the
  silicone cord, the rope and the seals. With the limit's probe in its own hole it trips at 240 °C in every heater
  fault I ran (a shorted block relay overshoots the block to 270 °C first).
- **How I know:** measured on the CAD source, the I/O list and the shop program (three files agree there is one
  hole); simulated with a two-mass model ([`checks/heat_checks.py`](checks/heat_checks.py) §1). The ablation
  study's fault injection agrees on the good case: with the loop's thermocouple gone "the CN708 limit controller
  catches a hot plate at 241 °C" (PR 564 1edb6501 `ablation/README.md:238`). That holds only while the limit's
  probe is a separate one.
- **Smallest fix:** a second Ø2 hole in MK-25 before it is machined; the same in MK-04, which is already bought, by
  hand; and a second plate probe for each bed on the Jan 4 order (each plate's leads are potted in its own rod, so
  the two beds do not share), ungrounded like the others: the maker's sheet for the 24 V model says "Use ungrounded
  thermocouples only". A two-element probe in the one hole is the fallback, and weaker.
- **The plug is a third place that comes up one short (the design's own gap; added in the second pass).** The T3
  bed's leads end in a 10-way terminal block on the rod-end block (PR 294 499a3a4 `bom-full/lines/electrical.csv:96`,
  "exact part number needed … not chosen"): eight heater wires and one thermocouple pair. The design's gap list
  says so itself: "Open: the T3 plate's limit thermocouple" (`video/every-step/GAPS.md:155`; the storyboard's
  words are "Which one the limit reads on T3 has to be settled", `video/every-step/ch4/STORYBOARD.md:54`). PR 562
  85ab455 replaces that block with a module plug that has two type K connectors
  (`build-modules/README.md:411-415`) and gives each module "a thermocouple for each zone" (`:70`); it does not say
  which connector is the limit's. So the second probe needs a third thermocouple pair at the plug as well as a
  second hole, on whichever plug is built.
- **The limit's proof test exists, and needs the probe the order lacks (corrected in the second pass).** I first
  wrote that no file tests the trip. That was wrong: PR 508 c7437d4 `commissioning/README.md:38, 579-616` (check 12)
  proves the cut-out at a lowered set point, "CN708 set to 100 °C trips K2 at 100 ± 5 °C on its own probe", with
  the latch and the manual reset, and has the operator photograph "setpoint, the latch, the sensor type"; its
  check 11 asks that "the plate, block and limit probes agree within ±5 K" at 200 °C (`:566-568`). Both assume
  the third probe and the second hole. The base branch's own monthly check only reads the display by hand
  (PR 510 bda5bdc `control/ftctl/commission.py:377-381`), and PR 508's `heater_cutout_test` sits on its own copy
  of the supervisor (O-1). What the maker's sheet adds (Bulletin E-90-CN700, read today) is the list for that
  photograph: `d0` Hi, `r3` hoL, `c2` Off (relay off on an open probe), `c3` No (relay off in alarm and with
  power off), and `P5` tch for type K. `P5` matters most: left on type J, a type K probe at a true 240 °C reads
  about 185 °C and the trip comes near 315 °C (from the two types' tables: 9.75 mV and 13.0 mV at 240 °C, with
  the cold junction at room temperature). The sheet gives ±1 % of full scale, so 240 means 230-250 °C. The
  model comes in °C and °F versions: read the label.
- **Who, when:** fab thread; before MK-25's program runs (machining starts Jan 4-6).

### H-2. The four thermocouples the supervisor reads on the Pi are not bought (should-fix; known to the procedures, still open)

- **Place:** PR 294 499a3a4 `control/io-list.csv:70` (row P-02, the Pi's thermocouple board: "window ring (ch 0),
  beam tube (1), box air (2), stage body (3)"); `budget-35k/README.md:262, 290` and `decisions.csv:8, 10` (MON6
  and C7 deferred until "after first coupons": "No extra box-air and plate-surface thermocouples (C3 still reads
  the bed's own)"); `parts.csv` MON6 and C7 (`later`); `shop/out/jan4.csv:166` (the board itself is on the list,
  and no thermocouple for it). PR 510 bda5bdc `control/ftctl/hw/pinode.py:57, 65, 280` (an input with no probe
  reads −9999 and becomes NaN), `supervisor.py:355-357` (`TC_OPEN` on a NaN in any of six), `config.py:109-114`
  (the limits the four feed), `:595-605` (`now_set()` switches off the camera, the recorder, the room sensor, the
  contact monitors and the UPS, and not these). The same check is in every copy: PR 556 6b4855a
  `supervisor.py:297-299`, PR 562 85ab455 `:298-300`, PR 508 c7437d4 `:295-297`.
- **The design already knows this, and it is still open (corrected: I first called it new).** PR 505 59cf1d8
  lists it among its findings for other threads: "`ftctl` expects the thermocouples the $35,000 plan defers …
  so as written it won't run without them. The stage body's (channel 3) has no `bom-full/` row at all"
  (`procedures/README.md:167-177`, finding 13, written Dec 17-18). It gives the same two ways out, a setting for
  the missing channels or the parts back in `now`, and one fact I did not have: "The patches' maker quotes 14
  weeks (Digi-Key, read 2026-12-17), so `later` means months" (not re-read by me: the Digi-Key API refused this
  run's credentials). The design's gap list has "Not routed: the box-air and stage-body thermocouples"
  (`video/every-step/GAPS.md:158`), and PR 506 2837a3a has since routed both cables and their glands, as `later`
  (`wiring/out/field-cables.csv:29-30`; it places the fourth "on the vertical stage (est.)", and that patch has no
  part). Nothing has been done about it on any branch head: MON6 and C7 are still `later`, and no copy of the
  supervisor has the setting. PR 508 c7437d4's first-heat check needs the readings too: "box air under 45 °C;
  window ring under 55 °C" at each step (`commissioning/README.md:634`). What this audit adds is the run, the
  count of copies, and the stage's own heat below. None of the four earlier reviews has it.
- **What goes wrong:** the budget cut these as extras beside "the bed's own". They are not extras. The bed's own
  thermocouples go to the two PID controllers and the limit controller; the Pi's board reads only these four.
  With nothing on its inputs every one reads open, and every copy of the supervisor stops at time zero with
  `TC_OPEN`. The four also carry three limits that nothing else carries in software: the box air, which protects
  the stages (hold at 45 °C, fault at 50 °C, against a 0-50 °C rating); the window ring (fault at 65 °C, the
  first sign of a fouled cover slide); and the beam tube (60 °C, a stray beam). Bimetal switches at 75 °C in the
  interlock chain back up the last two (`shop/out/jan4.csv:250`). Nothing backs up the box air. MON6 covers three
  of the four (two stick-on patches and a box-air probe); the fourth, "stage body", has no part on any list, no
  limit in the supervisor (it is only logged), and no file says which stage it is for. The recoater stage in the
  box is the one that needs it: the design's FE has that stage take "the box air's temperature"
  (`analysis/out/fea/thermal.md:24`) and does not mention the motor's own heat, and still argon carries about
  30 % less heat off a warm body by natural convection than air does
  ([`checks/argon_vs_air_convection.py`](checks/argon_vs_air_convection.py)), so the body will sit some kelvin
  above the air (suspected: I have no figure for this stage's dissipation).
- **How I know:** read on the files (I/O list, budget, parts list, order list and the code); then run. PR 510's
  supervisor with `now_set()` and PR 562's with `pct_fitted = False`, each in its own simulator with the four
  inputs open, stop at time zero with "thermocouple 'window' open", and do the same with any one of the four
  open alone ([`checks/monitor_tcs_as_bought.py`](checks/monitor_tcs_as_bought.py)). The simulator supplies all
  six thermocouples by default, which is why the repo's own runs pass.
- **Why should-fix and not must-fix:** the machine cannot start without them, but it stops loudly at the first
  start and the fix is small. It would become a hazard to the used stage if the four were made optional in
  software to get going: the box runs at 37-54 °C with no dwell by my estimate (T-1), around the stage's limit.
- **Smallest fix:** put the box-air probe and its union on the Jan 4 order whatever else is decided, since nothing
  else watches the stages' 50 °C. For the window ring and the beam tube, either buy the two patches now (about
  $290 for all of MON6 and C7 by the budget's own figure) or, if their lead really is 14 weeks, any stocked type K
  surface thermocouple rated for 100 °C or more will do for the first builds. For the fourth input have the
  supervisor read the recoater stage's own driver temperature (the stage reports it; see "In the earlier reviews"
  below), or add one more surface thermocouple on that stage's body.
- **Who, when:** Sterling for the order (Jan 4); the supervisor thread for the fourth input; before the
  supervisor is first run on the machine.

### D-1. Between builds: what the procedures need that isn't bought, doesn't fit, or takes time (should-fix)

- **Place:** PR 505 59cf1d8 `procedures/07a-hopper-fill.md:42-46, 129-132`, `07e-depowder.md:53-64, 88-94, 106-114`,
  `08a-hepa-change.md:66-110`, `tools-and-supplies.csv`; PR 294 499a3a4 `day0/safety-equipment.md:155-159`,
  `budget-35k/README.md:139-140`.
- **What goes wrong:** the procedures are careful and list their own gaps, but several gaps are parts or bookings
  with lead time, and the first aluminum build would stop at each:
  1. **The lid opens 25°, its front edge 12 cm up.** Everything between builds is done through that slot. The listed
     bronze dustpan is 9 in. wide and 12 in. long and the scoop is 3 × 8 in. against an 80 mm block, a 20 × 46 mm
     hopper mouth and a 7 mm overflow slot. The tool list does have a narrow funnel for the hopper (12 mm stem, to be
     borrowed, `tools-and-supplies.csv:6`) and the Jan 4 list a stiff spatula (`shop/out/jan4.csv:370`); what is still
     missing is a pan and a scoop narrow enough for the block, the slot and the deck. The design's gap list says why
     nobody has caught this: "Not run on FT-1: the hand-operations and interference check" (PR 294 499a3a4
     `video/every-step/GAPS.md:85`).
  2. **Not in the kit:** a closed tray long enough for the T3 plate on its rod; a cap for the gland, which is "an open
     hole to the piston below" once the T3 rod is out; and an argon hose from a cylinder to the glove bag. **Listed
     and not bought:** the pint of mineral oil for wipes (`tools-and-supplies.csv:14`, to come from the lab's stock,
     where "none is on record") and a spare filter element (two are in PR 517's G4b, `later`); neither is on the Jan 4
     list (the valves are in G-2). **One glove bag for every session:** the plan buys one bag and calls it "single
     use", and the procedures use it for weighing out, depowdering, sieving, passivating and the filter change; PR 505
     says so itself ("The glove bag may not last", `procedures/README.md:201-206`, finding 17). Buy two or three more
     on Jan 4. **The balance is a loose end, not a missing part (corrected: I first listed it as not bought).** PR 517
     4395741 counts on one "already in the lab", and would buy one only "if the lab's balance doesn't read 0.01 g with
     200 g on it" (`parts.csv` P4; `budget-35k/decisions.csv:53`). PR 508 c7437d4's check 16 asks for more: "Needed:
     yes, one that reads 1 mg" (`commissioning/README.md:795`), and PR 505's tool list names a third model while its
     README repeats PR 517's 0.01 g test (`procedures/README.md:104-108`). By PR 517's own arithmetic ten strokes of
     the Ø40's dose read to 0.2 % at 1 mg, so to 2 % at 0.01 g. No file says which balance the lab's is or what it
     reads. Find it, check it with a weight, and settle which mark applies.
  3. **Respirators.** The procedure wants NIOSH P100 on masks each wearer is fit-tested for; the fit test needs
     medical clearance and training first. The budget counts on the lab's own masks and on FT-1's operators
     being among "the two fit-tested on the lab's masks" (PR 517 4395741 `budget-35k/decisions.csv:20`). No file
     names the operators. The inventory line it cites has full-face masks with P3 filters, while the parts row
     names a 3M half mask with P100 filters (`parts.csv` S13, S14); a fit test holds for one mask model.
  4. **The vacuum.** It may only be used after its nameplate shows Class II Division 1 Group E and its maker accepts
     AlSi10Mg in writing; neither has been done, it is a dry collector, and it has cleaned up after the atomizer.
     Plan January as brush only.
  5. **Drying.** The design's own rule is "2 h at ~200 °C under vacuum" and loading dry (PR 511 cc3a034
     `process/README.md:356`). The oven is `later`, to be bought "before reused powder is loaded, or if the
     first coupons show hydrogen porosity" (PR 517 `budget-35k/decisions.csv:52`), and
     whether a general-purpose one may dry aluminum powder at all is an open question to EHS (EHS-P7;
     `07a-hopper-fill.md:23-31`). The sieve is to be the atomizer lab's own 63 µm one (PR 517 4395741
     `parts.csv` P5, "already in the lab"), which last sieved bronze and has not been checked, and until it is
     the procedure's rule is "No sieve, no reuse" (`07f-powder-reuse.md:35-44`). So first builds run on powder
     straight from the sealed container, and recovered powder is kept and not re-used.
  6. **The answers these steps wait on (the design's own rule; added in the last pass).** PR 505 59cf1d8 holds 81
     questions for EHS and the laser safety officer, to be sent "with the drafts, in one message per office"
     (`procedures/questions-ehs-lso.md:4`); the repo does not record whether they have gone. In this topic the ones
     that gate a step are the vacuum (EHS-P5), drying (EHS-P7), oil as the way to passivate (EHS-W1), the timed vent's
     length (EHS-O4), and four on the filter change: the glove bag itself, whose film isn't static-dissipative
     while "filter fines ignite below 3 mJ, condensate below 1 mJ" (EHS-H2), whether EHS wants to be at the first
     change (H1), any route before the valves are fitted (H3), and where the bag's argon comes from while FT-1's
     one cylinder is locked out (H5). The procedure's own rule is "Until EHS-H1, H2, H3 and H5 are answered, no
     HEPA change after an aluminum build", and builds stop when the element reaches its change point
     (`08a-hepa-change.md:268-269`), first set at ten builds (G-4). So those four answers are needed within the
     first weeks of building, and an office's turnaround is nobody's to set here.
- **How I know:** read on the procedures (quoted lines checked by me). The scoop's size is on the parts list's own
  row (PR 517 4395741 `parts.csv` S18, "scoop 3 x 8 in."); the dustpan's is from sellers' listings for the listed
  model (S19), found by the depowdering helper and again by my own search. The vacuum's rating is the helper's
  reading of its maker's sheet, not re-read by me.
- **Smallest fix:** add a narrow pan and scoop, the tray, gland cap, hose, oil, a spare element and two or three more
  glove bags to the Jan 4 order (about $400-700; the cap has well under $1,000 of headroom, so it is Sterling's call);
  book medical clearance and fit tests this week; read the vacuum's nameplate and write to its maker now; send
  PR 505's questions to EHS with the drafts, marking the eight above as the ones the first weeks wait on.
- **Who, when:** Sterling and the procedures thread; Jan 4 for the order, before the first powder is handled for
  the rest.

### M-1. The tall Ø40 module is not ready to buy or machine against (should-fix)

- **Place:** PR 562 85ab455 `build-modules/README.md:776-790` ("Not done yet": MK-40's own overflow slot and cup,
  the tube's guard A53, port plate T's relieved bore; "The MK-41 hopper isn't drawn"), `:403-410`, `:495-498`, `:612`,
  `budget-35k/adds.csv` A07 ("the 200 mm read here is too short for the tall build module's 120 mm stroke");
  PR 294 499a3a4 `shop/out/jan4.csv:374-375` (the 200 mm screw and 150 mm rails).
- **What goes wrong:**
  1. **Powder.** 3,567 layers keep about 224 g in the bed and take about 360 g at the supervisor's dose. The hopper
     that is to hold "370 g" isn't drawn, and 100-135 g of overflow has no cup drawn and about 34 cm³ of room.
     Refilling or emptying during a build is not allowed (P-2). Two things to check when MK-41 is drawn (last pass):
     it crosses the plate under the cover-slide holder, 125.5 mm over the bed, and by a hand estimate (no script models MK-41) its "about 275 cm3"
     on a 40 × 46 mm foot (`budget-35k/adds.csv`, A51) needs the top widened to roughly 65-95 mm, depending on
     how deep its V is, and run up to within 10-25 mm of the holder; and 370 g on the same arm will not have the short hopper's 172 Hz first mode (P-5),
     so its dose has to be measured, not carried over.
  2. **A hot tube in reach.** The tube under the box runs at 168-195 °C; its guard is a cost line, not a drawing.
  3. **The ring can grip the tube.** As the CAD draws port plate T (Ø52.1 over its whole length), the lands close on
     the tube at about 120 °C and are 0.08 mm tight at temperature. PR 562 relieves the bore only between the
     O-ring grooves.
  4. **Seals at their limit.** The FKM seals run at 167-197 °C against a 204 °C rating, while the limit controller
     stays at 240 °C and the software limit at 225 °C.
  5. **The Jan 4 list** still has the 200 mm screw and 150 mm rails that PR 562 replaces, and none of its tall
     lines.
- **How I know:** read on PR 562's own files (it lists items 1-3 as not done); calculated twice, by the modules helper
  and by me ([`checks/powder_balance.py`](checks/powder_balance.py): 224 g kept, about 360 g dosed, 100-135 g over);
  for the fit, 52 mm of 6061 grows 0.18 mm over 144 K against 0.1 mm of clearance. The seal temperatures are PR 562's
  own and the helper's fin estimate; the 204 °C is Parker's handbook figure for FKM, read by the helper.
- **Smallest fix:** decide before Jan 4 whether the piston is built for the tall module (the 250 mm screw and
  200 mm rails cost about $10 more); draw MK-41, the cup, the guard and the relieved lands before anything for the
  tall module goes to the shop; set the limit controller near 210 °C when it is fitted.
- **Who, when:** CAD and fab threads; the screw decision by Jan 4, the rest before the tall module is released.
  The guard is a must before that module is first heated.

### E-1. Port plate S is not drawn (should-fix; from the Dec 19 review, not found cold)

- **Place:** PR 294 499a3a4 `shop/rubber-duck-dec18.md:741-748` ("Port plate S isn't drawn … First tracks need it.
  The shallow Ø40 module's rod passes the box floor through port plate S. Without it the floor has an open hole and
  the box can't purge to 1,000 ppm O₂"), `shop/out/jan4.csv:91` ("not yet drawn … Owner and drawing needed by
  Dec 28"), `:240` ("don't order MK-07 as drawn (it can't seal PR 562's Ø57 port)"), `:119` (the deck's DXF still
  needs the Ø57 port added "before ordering"); PR 562 85ab455 `build-modules/README.md:781` ("Not done yet: … port
  plate S's boss").
- **What goes wrong:** the Ø40 bed's rod enters through a Ø57 port in the deck and the box floor. The piece that
  seals that port has no drawing on any open branch (searched all thirteen today), and the shop programs on PR 504
  cf54bf0 still cut the old MK-07, which cannot seal it. The date the Dec 19 review set for the drawing was Dec 28.
  The box has also changed since (G-8), so the port's place in the floor has to be laid out on the Wiegmann.
- **How I know:** read on the three files; searched the open branches for the piece (PR 562 and the Dec 19 review's
  own files are the only places that name it). I missed it in the cold pass: my reading of PR 562 stayed on the
  tall module.
- **Smallest fix:** draw it now (a Ø100 flange, face O-ring, two rod seals, the boss that keeps the overflow cup's
  floor), and book its 6 hours in 117 EB for Jan 6-8 as the Dec 19 review planned.
- **Who, when:** the CAD thread this week; the shop Jan 6-8. Passed to the mechanical and shop audits too.

### T-1. Time per build (later)

A three-bar T3 build is 4.7 h without dwell on the bought 26 mm/s stage (4.1 h in the repo, for the faster stage). The
README's 5.5-11 h is for a +10 K band on the bars' mean. The supervisor as configured waits for the plate thermocouple
to come back within +5 K with the block at the plate's set point (PR 510 bda5bdc `control/ftctl/config.py:103-105`);
my two-mass model gives **5.9 / 8.3 / 10.4 h of layers at absorptivity 0.30 / 0.45 / 0.60**, and 6-13 h if the plate
loses less heat in the dwells, when the cross-flow drops to 5 L/min ([`checks/dwell_time.py`](checks/dwell_time.py)).
With purge, heat-up, cool-down and vent that is a 10-12 hour day with two cylinder swaps in it. The fixed part of any
build, from the supervisor's own simulated run, is about 1.3 h: 13-17 min to ready, 43-46 min of cooling to 60 °C at
the idle flow, and a 19 min vent if the vent had air (G-2)
([`checks/supervisor_as_bought.py`](checks/supervisor_as_bought.py) §1 and §6 print the supervisor's own phase times
for both beds); my own one-lump estimate of the cooling, 60-86 min at the idle flow with the box at 35-50 °C, is
longer ([`checks/heat_checks.py`](checks/heat_checks.py) §7). Running the block 20 K under the plate brings the layers
back to 4.7-6.1 h, as the FE and the assumptions audit both say; nobody has set it (`block_offset_K = 0.0`). The
assumptions audit's "18.5 h" is too long, for a reason given in the comparison below.

With the laser's light counted and no dwell, the box runs 37-42 °C if the fan
cools every face as the repo assumes and 45-54 °C if it cools about half as well; the supervisor holds layers above
45 °C, so a weak fan would stretch builds further ([`checks/heat_checks.py`](checks/heat_checks.py) §3). One
thermocouple on the first heat-up settles it, and the repo already lists that test.

### Later

- **L-1. No vacuum breaker.** If the argon shuts (room alarm, E-stop) while the box is warm and tight, cooling pulls
  it 50-90 mbar under the room. The box leaks enough that this is unlikely to hold; note it for the proof test.
- **L-2. Room O₂ monitor at altitude.** If the OX-6's cell reads partial pressure and was spanned at sea level, it
  shows about 17.7 % in Provo and holds the argon off (suspected: the maker's instructions say nothing about
  altitude). They do give a clean-air span ("SPn", at most 165 s, ending on 20.9); do it the day the monitor arrives.
  Two more from the same instructions: two years after it is installed the cell's warranty timer raises error t200,
  and an error sets the alarm relay, so the argon will shut then until the cell is replaced or the timer reset; and
  every power-up holds the alarm relay on for 10 s of a one-minute self-test. PR 506's bench test has this last one,
  and asks the supervisor to ignore the input for the first 70 s (`wiring/BENCH-TESTS.md:105-106`).
- **L-3. Crash loads were worked for the other stage.** PR 500 7fdcf98 `install/recoater.md` uses 25 N; the bought
  X-LSM150A peaks at 55 N on the maker's page, which at the 97.5 mm arm is over the 4 N·m rating. The current cap
  covers it if thrust follows current: measure the stall force at acceptance.
- **L-4. Vibration motor.** Its maker's sheet gives −20 to 60 °C; it rides a hopper over a 200 °C bed, and the Jan 4
  list names its maker as the vendor with an assumed lead time (`parts.csv` M3: "seller not read"). Buy three and
  put a thermocouple on it in the first hot run.
- **L-5. No way to see a layer.** The camera is `later` and the box has no viewing window (the design's own gap). On
  a first-of-its-kind doser this will cost time; any fixed camera through a port would do.
- **L-6. Cartridges.** 13.3 W/cm² in a Ø6.1 hole: about 250 K across the gap at full power, 100 K at the holding
  duty. Acceptable; ream for a closer fit if any fail early.
- **L-7. Hopper powder as an oxygen source.** Air in a full hopper's powder diffuses out with time constants of 2.5-8 min, adding tens
  of ppm early in the heat-up ([`checks/gas_checks.py`](checks/gas_checks.py) §8). Harmless at the 1,000 ppm start.
- **L-8. Plate in its bore.** The 0.1 mm a side closes when the plate runs 76 K over the block; the no-dwell T3 case
  reaches +59 K. The dwell rule covers it as long as it is on from the first T3 build.
- **L-9. Document mismatches.** Dwell flow 2 L/min in `fast_track.py`, 5 in `config.py`. A T3 build is "about 15"
  std m³ in three places of the README and "about 19" in a fourth. "1.6 cylinders" uses nameplate contents.
- **L-10. Powder past the rope.** The plate's 0.1 mm gap and rope let some powder down onto the floor round the rod,
  above a greased O-ring gland; the procedure only brushes "the piston gap". A catch collar on the rod and a look
  with a mirror each build would do (suspected; geometry read on PR 294 `cad/ft_model.py`).
- **L-11. The maintenance plan and the procedures disagree:** "Wipe the box down wet" against oil-damp, not water;
  "Vacuum the gap" against brushing only; swept bed powder recovered in one place and waste in another. Bring the
  maintenance plan to the procedures (the depowdering helper's reading of PR 505's files).
- **L-12. Hot exhaust lines.** The gas leaves the collector at about 97 °C and reaches the filter near 60 °C, so the
  first half-meter of exhaust tube outside the box is hot to touch. Mark or sleeve it.
- **L-13. The slot over the recoater stage stays open (the design's own deferral; second pass).** PR 500 7fdcf98
  says of the stage "What harms it is powder": its lead screw and guide sit under the MK-12 shield, "whose 12 mm
  slot is open along all 196 mm of travel", and the chosen fix, a strip brush across the slot at about $20-40,
  waits "for a later budget" with the breakaway cord flap (`install/recoater.md:14-16, 36-37, 132`). Until
  then the slot is cleaned at each turnaround (`:26`). On the T3, P-3's spill lands beside that slot. I would put the
  brush on the Jan 4 order: a jammed used stage is a week or more to replace (suspected). None of the four
  reviews has it.
- **L-14. The build powder is on no list that will be ordered from (the design's own gap; second pass).** The
  design's gap list has the row "Not on any order list: the build powder" (PR 294 499a3a4
  `video/every-step/GAPS.md:41`). PR 517 4395741 answers it on its own branch: 10 kg of AlSi10Mg, 20-63 µm, `now`
  (`parts.csv` P2), held in its order list's "wait" group "on one decision: where EHS lets 22 lb of aluminum powder
  be kept" (`supply/README.md:31-32`; `bom-full/order-rows.csv:347`). The base branch has no powder row, and the
  Jan 4 list has none (0 rows for the powder, its maker or its seller, though the glove bag, the scoop and the
  extinguisher are on it). The assumptions audit has the same gap: "P2 exists only on PR 517's branch … no powder,
  no first coupons" (AA `assumptions.csv:158`, POW-15). PR 517 read the powder as in stock and "in hand about a
  week after it is ordered" (`supply/README.md:112-113`), so a late order costs little by itself. What takes time
  is EHS's answer: 10 kg is over the 5 lb at which, as PR 517 cites the dust standard, a notice to the emergency
  response agency and a written emergency plan are due (`:109-110`). Rated later for that reason. Smallest fix:
  send EHS the storage question with the others (Sterling; this audit contacted no one), and put the powder on the
  list as a held row so that it is not forgotten.
- **L-15. A 10 A relay contact switching 5 mA (retry; suspected).** The scan controller's oxygen permit is a 24 V
  input through 4.7 kΩ, about 5 mA (PR 653 43c39a4e `review/system/1-interfaces.md:93`), switched by one of the
  analyzer's alarm relays, which its maker rates "10 amps at 115/230 VAC and 30 VDC" (manual §1.1) and gives no
  minimum load for. Contacts built for amperes often need tens of milliamperes to stay clean; with less, an oxide
  film can make the contact read open now and then. That fails safe (the permit drops and the build stops), so it
  costs builds, not safety. A resistor across the input (about 1.2 kΩ, 1 W, for 20 mA) or a small signal relay
  closes it; decide when the permit is wired. None of the four reviews has it.
- **L-16. The chain row on the Jan 4 list is a drum (retry, from the last sweep).** Row B6 (B0255) orders "Fastenal
  SKU 44989", quantity 6 at $2.08, for 6 ft of 3/16 in. chain "cut to length" (PR 294 499a3a4 `shop/out/jan4.csv:306`).
  The page that part number reads is titled "3/16" 800lb-WLL Grade 30 Proof Coil Chain Drum" and is headed $3,120,
  for 1,500 ft; the $2.08 is its per-foot figure (`bom-full/reads.csv:809`, `bom-full/out/pass2-proposals.csv:62`),
  and the row's own note says so. Ordered as written, the cart may hold six drums. The chain is each cylinder's second
  restraint from the stand, and the stand itself is `later` (`parts.csv` G10b; S22's wall brackets strap each
  cylinder at two heights on their own). Buy 6 ft cut at a branch counter, or a per-foot chain, or drop the row while
  the stand waits. For the orders audit.

## Checked and found sound

- **Heat balance of the T3 bed.** My flat-plate estimate of the loss from the plate's top face (20-23 W: 17.5 W by the
  sheet, the rest radiation) and of the gap's conductance (2.5 W/K for an even 0.1 mm of argon) against the FE's 23 W
  and 2.0 W/K; heat capacities 409 and 614 J/K against 404 and 616; 8.3 kJ a layer
  ([`checks/heat_checks.py`](checks/heat_checks.py), top and §6; the 8.3 kJ is the FE's figure, as
  [`checks/dwell_time.py`](checks/dwell_time.py) prints it).
- **Heater supply.** Eight 50 W cartridges on the 600 W supply; holding duty 16 % (plate) and 39 % (block).
- **The limit chain.** With its probe in the plate, the CN708 trips K2 in every single-relay fault (H-1's model).
- **Purge time to the oxygen target.** At 20 L/min the box reaches 1,000 ppm somewhere between one volume of argon
  (1.2 min, pure displacement) and 5.3 volumes (6.2-6.5 min, perfect mixing). The design's CFD gives 2.6-3.1 min
  with all the flow through the low diffuser. As bought 8 of the 20 L/min enter through the nozzle, and the CFD's
  nearest case to that came out at the well-mixed time, so expect 6-7 min. A slow pocket cannot stretch it far: at
  its worst exchange rate half a liter adds half a minute, and the early 13-31 min allowance would need 2.8-7.7 L of
  pocket, which this box does not have (the block stands on standoffs, so the bore under the platen is open to
  the box). A purge costs 1-2 % of a cylinder. So the time is not the problem; knowing that it is done is (O-2)
  ([`checks/purge_time.py`](checks/purge_time.py)).
- **Altitude.** 85.6 kPa is used throughout; 86 L/min in the box is 73 std L/min.
- **Flow cap and feed line.** The No. 81 orifice's 96.7 std L/min reproduces from the bore and the maker's chart (ideal choked flow 103.5, discharge coefficient 0.93), and so do the RMC-104's readings (184 and 45 SCFH) on the design's Ø7 feed bore; on the 7.75 mm bore of the tube that is listed the meter reads 2-3 % higher at the same flow, which is inside its accuracy ([`checks/gas_checks.py`](checks/gas_checks.py) §9). (The orifice itself is not on the Jan 4 list: G-9.)
- **Blocked exhaust.** The design's 52 mbar/s rise at 86 L/min reproduces (53-54 by my sum, and up to 90 if the gas has no time to give up its heat), and so do the pallet relief's 161 g, 8.7 g per mbar and 0.62 mm lift at the cap ([`checks/gas_checks.py`](checks/gas_checks.py) §10).
- **Ø40 powder budget (PR 511)** reproduces, and both Ø40 parks are over the block.
- **Ø40 at 27 L/min:** the box near 8.5 mbar, 8 mbar of room for the filter, and a build is a quarter to a third of a cylinder.
- **Rod seals on the two short modules.** The design's FE has the T3's gland O-rings at 41-50 °C with the fan
  and 54-64 °C in still air (`analysis/out/fea/thermal_t3.md:233-234`), and the Ø40's a degree higher
  (`thermal.md:26-27`). The rod carries 2.5 W by the FE (my own count from its 0.015-0.018 W/K over 175 K,
  `thermal.md:142`, is about 3 W) into a gland that sits in the floor, so I have no reason to doubt it. The tall
  module is the exception (M-1).
- **Oxygen thresholds** agree across config, control README, procedure and gas monitoring (start 1,000 ppm, trip
  1,500 ppm, heaters under 1 %, lid at 19.5 %).

## Could not check

- The delivered analyzer: its range code, options and cell age.
- The Harris 25GX's supply-pressure effect (its catalog sheet gives no number).
- The exhaust check valve's cracking pressure and flow coefficient on its maker's own sheet (a reseller gives
  0.1 psi), and which side its 1/8 in. port is on. As a compressor's unloader port it should be on the inlet side,
  which is the box side here; not confirmed on a drawing.
- McMaster's pages for the HEPA housing and element (login), so the element's material is PR 517's reading.
- Whether the enclosure's 337-391 CFM is outside air.
- The Wiegmann's clear opening and stud pattern (the drawing's dimensions aren't labeled as such).
- The CFD was not re-run; no CAD binaries were opened; nothing was tested on hardware.
- The fume mass per build is an estimate from typical losses, not a measurement.
- The retry did not re-run the four checks that drive a branch's supervisor (their saved outputs were used), found
  no maker's figure for the exhaust check valve's cracking pressure either (distributors give 0.1 psi, one says
  under 3), and could not learn from the repo whether the analyzer, laser and stage arrived on Dec 28.
- For G-10: whether a multi-hole insert for the M20 gland comes with nine holes sized to these wires (eight at
  Ø1.88 and the thermocouple's flat duplex lead); if none does, the fix is two glands or a sheathed multicore at the
  wall. The leak itself is a calculation; the decay test will measure it.

## For the other audits

- **Firmware and supervisor:** O-1 (no branch runs the bought machine); the analyzer's scale (O-2); a hold for a
  cylinder swap exists only on PR 510 and is off by default; the stage's firmware has to be 7.07 or later for the
  drift check and 7.25 or later to accept the supervisor's moves at all (the Dec 19 review, `:1425-1441`); the dwell
  rule and block offset as configured make a T3 build 8-10 h of layers (T-1); the software leak test takes its pressure from a
  handheld manometer that is `later` (PR 510 bda5bdc `control/ftctl/commission.py:333-338`,
  `control/bom-rows-490.csv:20`), and its pass mark is seven times tighter than the gas panel's; a safe stop in
  once-through mode leaves the main argon valve open at the build flow (G-3); the room monitor's trouble signal, 24
  mA, reads as 25.8 % O₂ on the analog input (PR 510 bda5bdc `control/ftctl/hw/pinode.py:68-73` clamps at 20.5 mA), so
  its relay stops the build with a message that shows a healthy reading.
- **Orders:** the Jan 4 list against PR 562's substitutions (the 250 mm screw, 200 mm rails, the tall module's own
  lines, 15 cartridges against 20 for three modules); two argon cylinders and a two-cylinder header against EHS's
  rule (G-3); the Ø40 hopper's 35 mm walls (P-5); the deck's DXF still without the Ø57 port (`jan4.csv:119`); the
  hopper arm and carriage bracket rows name the X-LSM150B and X-LSM100B, not the bought X-LSM150A (`:347`, `:391`);
  the chain row's part number is a 1,500 ft drum at $3,120, listed at its per-foot price with quantity 6 (L-16,
  `:306`).
  **The list does not take in the open PRs' `now` rows (G-9).** I checked PR 506's eight gas rows by hand: seven
  are not on the list at all, and the eighth, the needle valve, is there once where two are needed. By a rough
  match on budget row and part number, 15 more of PR 506's 31 `now` rows (cable,
  glands, terminal blocks, DIN rail, the operator station's parts, the door switches, the Pi input board) are
  not on it under those ids either; I did not check those by hand, and the power reviewer's change file may
  carry some under other names. The same question applies to every open PR that adds rows; the build powder on
  PR 517 is one (L-14). **Each open PR also counts the $35,000 cap alone.** The base budget leaves under $800
  under it (PR 294 499a3a4 `budget-35k/README.md:20, 140`, two figures that differ a little); PR 506's own copy
  (2837a3a `budget-35k/README.md:16`), PR 517's (4395741, `:16`) and PR 500's (7fdcf98, `:16`) each leave under
  $100, each with its own adds on its own branch. I did not reconcile them. Merged together they may not fit, and
  every add this report asks for needs room under the same cap.
- **Safety functions:** PR 500 7fdcf98 `install/safety-pl.md` rates the laser's interlock chain (its five
  functions, `:76-84`). The room-oxygen shut-off that G-1 leans on (the room monitor's relay, K4 and the two argon
  valves) is not among them. I did not find one elsewhere: a search of the design branches for the standard's
  number turns up laser-interlock documents.
- **Shop:** the BYU-built pallet relief is drawn on PR 506 (`wiring/drawings/README.md:289-304`: a turned body
  and a pallet, through a Ø36.5 hole in the door), and neither it nor the fan bracket's feet (E7) appears in the
  base branch's shop queue or routes (`shop/out/queue.md`, `routes.csv`) or in PR 504's programs, which say the
  feet and the door vent are not programmed (`shop/programs/README.md:53-54`). See G-8.
- **Optics:** P-1's reflection off a stalled hopper toward the window and lens; silicone cord and RTV at 200 °C in a
  sealed box as a source of film on the cover slide. And (retry) an empty cylinder leaves the laser scanning for 5-15
  min with no cross-flow (G-3), so the plume rises to the cover slide, while the window ring's thermocouple, which
  the design names as the backstop, is one of H-2's four deferred probes.
- **Mechanical and shop:** port plate S (E-1); the Wiegmann's collar studs and clear opening against the 306 × 245 mm
  deck; its continuous hinge, where the Saginaw's door hung on two concealed hinges with L-pins
  (`cad/out/progression.md:55`); the place of the floor port and the window ring on the new box; the T3 block lift
  needed to empty the cup.
- **Wiring and power:** the well block's nine leads in one one-hole gland at the back wall (G-10); the heater block has no limit thermocouple of its own (the plate's covers it, with the block
  overshooting to about 270 °C); a spare input is needed for the park sensor and the argon pressure switch; the
  analyzer's alarm contact and fail-safe switch (O-2 point 6), the 5 mA its 10 A contact would switch into the scan
  controller's permit (L-15), and its supply (O-2 point 8: 24 V on the battery terminals); whether its 4-20 mA return (terminal 13, "AGND") is isolated from its supply's 0 V; the assumptions
  audit's THM-18 (the heater fuse at 111 % and 12 AWG wire, fixed only on PR 500).
- **Procedures and safety:** the operating procedure doesn't name the two hand valves (G-5); the timed vent it
  falls back on has no air (G-2); the first 10 kg lot crosses the 5 lb notice threshold P-08b cites; T3 unloading
  puts hands under the box beside the piston's drive (P-07e's own gap).
- **Optics again:** two cover slides are on the Jan 4 list (`shop/out/jan4.csv:228`) and every build needs a clean
  one; the README asks for a coated slide and the parts list buys uncoated (the depowdering helper's reading).

## Compared with the earlier reviews

The four earlier reviews were opened only after the cold findings were pushed (commit `26fa3fc7`, 23:11 UTC):
the Dec 19 review of the buys (PR 294 499a3a4 `shop/rubber-duck-dec18.md`, "RD" below), the assumptions audit
(PR 561 7df1093a `assumptions-audit/`, "AA"), the ablation study (PR 564 1edb6501 `ablation/`, "ABL") and the system
review of the scan controller (PR 653 43c39a4e `control/scan-controller/study-rev-a1/review/system/`, "SYS"). I read
AA's gas, powder, thermal and EHS notes and registers, its recomputes R07, R08, R09, R12 and R14 and its comparison
table, ABL's README and its gas and recoat-control results, SYS's items on the analyzer and the oxygen permit, and
RD's sections on the stage and on receiving. Two helpers read all four in full and returned line references; every
line quoted below I then read myself. RD and SYS are not powder or gas reviews, so most of what follows is against
AA and ABL.

**Nothing is "known and fixed":** no finding below was closed by a commit on any branch head as of 02:01 UTC on Dec 29,
when the heads were last checked.

### Earlier conclusions I think are wrong

1. **"Read the O₂ analyzer on room air the day it lands"** (RD `:1815`, `:1890`). Wrong for a trace cell: it cannot
   show 20.9 %, and the maker says to keep the cell's valves shut until sample gas is ready (O-2 point 5). SYS noticed
   the conflict and left it "for the receiving sheet's owner" (`7-changes.md:233`); PR 505's receiving draft has the
   right check. This one matters now, because the analyzer was due on Dec 28.
2. **The exhaust goes to the building exhaust.** AA's recomputes were briefed that way (R07 `result.md:29`: "The
   86 L/min is exhausted through the HEPA to the building"; R12 `result.md:109`: "The machine exhaust goes to
   building exhaust"), and ABL's safety list and its check-valve case assume it (`candidates.csv`, rows X6 and G3:
   "the box sits at the building exhaust's pressure"). No duct is drawn or bought (G-1). AA did the arithmetic for
   the same flow as a *leak*: 26 min to 19.5 % and 2.2 air changes an hour (48 CFM) to hold it (R12
   `result.md:19, 29`), which agrees with my 29 min and 43 CFM. What is new is that this is the machine's normal
   running state, not a fault.
3. **"A three-bar build takes 18.5 h unless the block runs below the plate's set point"** (AA `README.md:80`, from
   R14). R14's model lets the plate lose heat only to the block. The plate also loses about 31 W to the gas and the
   rod (the FE's figure, 23 W of it from the top and edges; my own estimate for the top face is 20-23 W), which is
   free cooling once the laser is heating it. With that loss counted my model gives 8.3 h at the default absorptivity
   (§1 of [`checks/dwell_time.py`](checks/dwell_time.py), with the supervisor's 2.0 W/K across the gap; 7.8 h at R14's
   2.5 W/K). With the loss taken out and R14's 2.5 W/K it gives 18.6 h, which is R14's 18.5 h (§3). The supervisor's
   own simulator gave 8.35 h (ABL `results/recoat_control/README.md:24`) and the design's coupled model 8.3-10.5 h (AA
   `assumptions.csv:47`). R14's advice still holds: the block 20 K low is the way back to a 5-6 h build.
4. **"Monitoring with no decision behind it … the exhaust percent-O₂ transmitter (M4) and the sample pump (M6)"**
   (ABL `README.md:210-211`, and "remove" at `:124`, `:126`). On the supervisor that drives the bought stages, three
   decisions read the percent sensor: opening the trace cell, the start-up check and the vent (O-1). This conclusion
   is where O-1 comes from. PR 562's timed purge and timed vent were written to answer it, and the timed vent
   assumes an air flow that isn't there (G-2).
5. **"Let the box's +5 mbar push the sample through the analyzer"** (ABL `candidates.csv`, row M6). True in a build
   on the Ø40 (about 8.5 mbar). Not in the purge, where the reading decides when the laser may start: with the
   door-top vent open the box sits at 1-2 mbar, and two of the three drawn sample points are then a dead leg or at
   room pressure (O-2 points 2 and 3). AA had this right (GAS-26: "at +5 mbar there is no sample unless the pump is
   fitted").
6. **Drop the exhaust check valve "once the door seam passes a leak test"** (ABL `README.md:217-219`, `:262`). It
   would give the T3 its room under the relief (G-4). But the case behind it has a building exhaust pulling 2 mbar.
   With no duct, a box without the check valve is open to the room through the filter whenever the argon is off, and
   the analyzer loses the little pressure it samples with. Settle G-1 and O-2 first.
7. **"Leave `BOX_P_OK` on the loop only, as it is today"** (ABL `README.md:283`). With no percent sensor, no cylinder
   reading in software and two hand valves, a box-pressure switch read in once-through mode is the cheapest thing that
   would notice an empty cylinder (G-3) or a vent left open (G-5: 3.5 mbar where about 8 is normal).
8. **"25 N continuous thrust vs the stroke's ~1.9 N … holds at any speed"** (AA `assumptions.csv:139`, STR-22).
   The comparison leaves out two things: the stage's current is to be capped so a crash stays under 20 N (RD
   `:1557-1560`, "stalls between 5 and 20 N"), and the cord is squeezed 0.17 mm when the block is hot (P-4: 2-15 N
   of drag). AA's own POW-27 notes that the cord's thermal expansion "is not modeled" (`assumptions.csv:170`).
   The crash-moment row beside it (STR-23, `:140`) is for the other stage's 25 N; RD's cap covers the bought one.

Two smaller differences, where the earlier number was right when written and the bought parts moved it: AA's argon
"as `ftctl` runs it", 18.4-18.8 std m³ (`areas/GAS-notes.md:5`), is for the faster stage, and is 22-24 on the bought
one; and AA, ABL and RD all describe the Saginaw box (G-8).

### Known and still open

| Finding | Where the earlier reviews have it | What this audit adds |
|---|---|---|
| O-1 | SYS S8 (`README.md:69`, "The percent-O2 sensor is deferred and the program cannot run without it"; `5-software.md:217-220`, the three copies of the supervisor); AA GAS-27; RD `:1436-1437` (the base branch refuses the used stage) | SYS rated it should-fix. I keep must-fix: as bought the machine cannot purge. The timed vent has no air behind it (G-2) |
| O-2 | AA GAS-24 (range unknown, "the listing's range was not read"), GAS-26 (sample pressure); SYS `1-interfaces.md:93` (relay, contact, set point and fail-safe open; the fault relay not wired), `5-software.md:128-133` (relay and supervisor both at 1,500 ppm) | the Auto range and the analog scale; three sample points; in-line filter; outlet valve by hand; the maker's contact table |
| G-3 | AA `README.md:18` ("a three-bar T3 build needs 1.6-3 cylinders"; FT-1's cylinder is a third), GAS-18 to GAS-20, EHS-19; R07 expects 23.7 std m³ | 22-24 std m³ on the bought stage; two swaps; nothing in software detects an empty cylinder; the Jan 4 list orders the header |
| G-4 | AA GAS-23 ("the relief window is +15 to +20 mbar … measure the element before the first build") | the listed parts give 20-22 mbar before the element loads; the relief was set on the "bigger bores" case |
| G-7 | AA `README.md:58` ("A cross-flow of 86 L/min is above the lift onset for AlSi10Mg"), GAS-14, R08 (onset 66 L/min, 52-83; best 60-70); and inside the design: the coupled model's Q3 and PR 508's check 10 | agrees, by a different route (flat-plate shear against the same threshold law). My cold "no test looks" was wrong; rated down to later |
| P-1 | RD `:1391` ("none: a stall loses steps with no flag"), `:1435` (the drift check "is FT-1's only stand-in for the missing encoder") | the scan starts with no check at all for up to five layers; one switch closes it |
| P-2 | AA `README.md:72` ("The T3 hopper is short"), POW-11, R09 (198 g fed against about 175 g; overflow 54 g, about 39 cm³) | R09's remedy, "plan a mid-build refill", is what PR 505's procedure rules out; the cup cannot come out |
| P-5 | AA POW-05 (`assumptions.csv:148`: 27.5 g usable against 33 or 50 g; "the 60 mm rim fixes it") | the Jan 4 list still orders the 35 mm walls |
| D-1 (vacuum, fit tests) | AA EHS-26 (the vacuum's Group E approval; "$3,190 if it fails" is AA `README.md:64`), EHS-27 ("a fit-test queue is the schedule risk"), POW-22 (drying) | the tools that don't fit the 12 cm opening, the T3 tray, gland cap, hose, oil, spare element |
| E-1 | RD `:741-748`, `jan4.csv:91, 240` | still not drawn on its own due date |
| T-1 | AA PW-15 (`assumptions.csv:47`), THM-25; RD `:1395-1398` (5.9 s more a layer) | the supervisor's rule gives 8-10 h; see "wrong" item 3 |
| L-2 | AA R12 `result.md:83-85` (an electrochemical cell spanned at sea level "would read about 17.9 % in fresh air at Provo") | the maker's instructions have a clean-air span and say nothing on altitude |
| L-3 | RD `:1557-1560` (the current cap, a bench acceptance step: "stalls between 5 and 20 N") | none |
| L-5 | ABL `README.md:67` (keep the camera in the `later` plan: "without it, lost builds go up 3.2 a year") | none |
| L-7, L-8 | AA R07 `result.md:61` (powder releases gas for hours), R14 `result.md:51` (the plate's growth closes the gap) | numbers |
| L-14 | AA POW-15 (`assumptions.csv:158`: "P2 exists only on PR 517's branch"); the design's own gap list (`video/every-step/GAPS.md:41`) | the Jan 4 list has no powder row either; the order waits on a storage answer from EHS |

### New (in none of the four)

G-1 as the normal running state, G-2, G-5, G-6, G-8, G-10 (the retry's last sweep), P-3, P-4, H-1, M-1, most of D-1,
and L-1, L-4, L-6, L-9 to L-13, L-15 and L-16 (the retry's). Where G-1's supply hose lies is new too (the last
sweep): the assumptions audit has the break itself, a line broken ahead of the flow cap (GAS-32, and GAS-31's note
that "a cylinder hose rupture can pass more than the cap before the orifice", PR 561 7df1093a `assumptions.csv:86`),
though GAS-31's own scenario, "a supply hose off ... with the flow cap in place", puts the hose behind the cap, where
PR 506's line order does not. I searched the four reviews for the hose's route, the back-wall gland and the chain
row, and found none of the three.
Several of these are known inside the design's own files, though not in the reviews: PR 505's procedures say the
exhaust has no duct and that the filter's valves are "not in the design" (G-1, G-2); `cad/README.md:790-792` says the
plate "needs a second hole and probe" (H-1); PR 562's README lists its own undrawn parts (M-1); PR 506 leaves "the
purge ball valve's handle switch" to the supervisor thread (G-5; `wiring/GAS.md:267`) and chose a relief with no
vacuum side on purpose, so that it "takes no air in" (L-1; `wiring/GAS.md:105-106, 138-140`); and PR 505's findings
for other threads (`procedures/README.md` §4) have the deferred thermocouples (H-2; finding 13), the safe stop that
leaves the argon flowing (G-3; finding 2) and the single glove bag (D-1; finding 17). I first counted three; a
helper's test of my "nothing does" statements found the rest.

The second pass (after the comparison) added these, and I searched the four reviews for each before calling it new
(new against the four reviews; where the design's own files already have one, it says so): the analyzer's cell opened
above its range and the 24 V on its battery terminals (O-2 points 7 and 8; PR 517 and PR 562 know the first, no file
has the second); a safe stop that leaves the main argon valve open (which PR 505's finding 2 already has), and an
empty cylinder that nothing in software notices for 5-15 min (G-3, both run on PR 510's simulator); the check valve's
cracking pressure resting on a reseller's listing (G-4; the ablation study's parts row repeats the same 0.1 psi); the
order carrying one plate probe (H-1; the assumptions audit's CTL-19 takes the limit to be "on its own thermocouple");
the room monitor's relay default and the missing test of the whole shut-off on the machine before the first argon
(G-1; PR 506 has the relay's bench test; the assumptions audit read the same instructions for the set point and the
mounting height, GAS-28 and GAS-29); the box-hole programs being for the Saginaw, with the gas panel's holes in none
of them (G-8); and the gas panel's eight rows that are on PR 506 and not on the Jan 4 list (G-9; the Dec 19 review
knew that PR 506 numbers added lines of its own, `shop/rubber-duck-dec18.md:758`, and the assumptions audit's GAS-23
compares the flow cap's two values, but neither says the parts are missing from the order); the Pi's four
thermocouples being deferred while every copy of the supervisor stops on an open one (H-2; PR 505's finding 13 already
has it, and the ablation study lists what each of those channels decides and takes the sensors as fitted, PR 564
1edb6501 `ablation/results/recoat_control/README.md:40`); and the span gas being `later` while PR 508's check 9 needs
it (O-2 point 9; the assumptions audit counts on check 9 for day 0).

Last, I read the design's own gap list against the findings (PR 294 499a3a4 `video/every-step/GAPS.md`: every
"gap" banner of the build video, by chapter). The open PRs answer most of its rows on gas, powder and heat by
beat number: PR 505's procedures, PR 508's checks, PR 517's supply rows and PR 500's heater fuse. Three of its
rows were not in this report and now are: the build powder on no order list (L-14, which AA's POW-15 also has),
the T3 plug that passes one thermocouple where the plate needs two (added to H-1), and the box-air and
stage-body thermocouples with no cable, gland or, for the stage, part (added to H-2, which it knew in part).

**Two of my own cold statements were wrong, and the second pass found it.** PR 508 c7437d4's commissioning marks,
which I had skimmed as laser checks, hold four checks in this topic: the analyzer's sample flow (check 9), the
cross-flow survey and blow test (check 10), the thermocouples (check 11) and the limit controller's trip test
(check 12). So "nothing tests the cross-flow" (G-7, now rated later) and "no file tests the limit's trip" (H-1,
corrected in place) did not hold. Both tests are the design's own plan, on a branch that is not merged. The
cross-flow test is in none of the four reviews (AA proposes a blow test of its own, `README.md:61`). The trip
test is named in one: AA's CTL-19 has "PR 508 check 12 proves the 240 C cutout" (`assumptions.csv:251`), a row I
cite above for another point and had read past.
One earlier result makes P-3 worse: AA's recompute finds the DEM's cohesion 5-10 times too high, so its "stops when
the vibrator stops" leans optimistic (`recompute/COMPARISON.md:59-60`), and P-3 is the one place where nothing but
that arch holds the powder.

### In the earlier reviews, in this topic, and not in my cold list

Each was checked against today's branch heads.

- **Port plate S** (RD): now E-1 above. The one I should have found.
- **A whole cylinder, or a broken line, in the enclosure** (AA EHS-23 and GAS-32, `assumptions.csv:195, 270`; R12
  `result.md:15, 21`: 15.5-16.3 % after one cylinder with no exchange, under 19.5 % in 10-40 s after a line break, "No
  alarm response time matters at that speed"). Found by the retry, not by the first run's cold pass. Still open:
  where the cylinder stands is not decided, and PR 505's question to EHS (EHS-O6) still says "about 17 %", from a sum
  that leaves out the argon's expansion at Provo's pressure. Folded into G-1, with PR 506's failed-open regulator
  as a third release ([`checks/room_o2_release.py`](checks/room_o2_release.py) §2-4).
- **Does the bought lot flow through a 1.5 mm slit at all?** (AA POW-14, `areas/POW-notes.md:42`: a published
  commercial 20-63 µm AlSi10Mg gave no flow in Hall or Carney funnels.) Still open; AA's day-0 funnel test is the
  check, and the design's own lot record asks for the same on arrival (PR 517 4395741 `supply/powder-lot-record.md:24,
  32-35`: "Hall or Carney flow … in the glove bag"). The helper found no such funnel on any list. It decides whether
  the slit is re-cut before the first dose calibration.
- **The powder makes a layer of about 60 µm, not 30** (AA `README.md:49`, R18). Open. Passed to the process audit.
- **Full flow during the recoat** (AA R08 `result.md:115-117`): folded into G-7.
- **Two leak-test pass marks, a factor of seven apart** (AA GAS-09): PR 506 2837a3a `wiring/GAS.md:23` (83 s from 5.0
  to 3.0 in. w.c., about 0.1 L/min) against PR 510 bda5bdc `control/ftctl/commission.py:200` (5 mbar in 10 min). Still
  so. The software's test takes its reading from a handheld manometer that is `later` (PR 510 bda5bdc
  `control/bom-rows-490.csv:20`), and the box gauge it could use instead is on no order (G-9). Later.
- **The room monitor's height** (AA GAS-29: 5 ft by its maker, 12-18 in. for argon). Open, and it matters more with
  G-1, since that monitor is the only barrier.
- **The 1,000 ppm start is not a published threshold; R07 advises 500 ppm for AlSi10Mg** (AA GAS-06). Open; a
  process choice.
- **The flowmeter** (AA GAS-22): ±3.7 L/min is 18 % of the 20 L/min purge, and the dwell flow is under its scale.
  Open. It bears on G-5: nothing reads the low flow at all.
- **The analyzer's relay** (SYS `1-interfaces.md:93, 99-104`; `4-safety-split.md:68-75`): the fault relay is not
  wired in series, the permit reads "OK" from the moment the valve opens, and the oxygen limit rests on unrated
  parts, which SYS passes to the LSO and EHS as a decision. Open. O-2 point 6 adds the contact.
- **The recoater stage in still air: 64-67 °C against its 50 °C rating; its thermocouple is logged and never
  compared** (ABL `README.md:85-87`). Open; ABL's fix is a trip at 50 °C. T-1's box temperature is the same concern:
  my own lumped box gives 52-82 °C in still air and 33-42 °C with the fan across all six cases
  ([`checks/heat_checks.py`](checks/heat_checks.py) §3), which brackets ABL's figure, and the design's README has 39
  °C and 71 °C (`README.md:445`). The fan is on the Jan 4 list, and a stopped fan is caught by the box-air limit (hold
  at 45 °C, fault at 50 °C), once its thermocouple is bought (H-2). A trip on the stage itself needs no thermocouple:
  the stage reports its own driver temperature (`driver.temperature`, read-only, with the warning flag WT; maker's
  protocol manual, read today; its rating of 0 to 50 °C is on the maker's page). Later.
- **Stage firmware** (RD `:1425-1441`): under 7.25 the stage rejects every move the supervisor sends, under 7.07
  there is no drift check. Unknown until the stage is powered. Passed to the supervisor audit.
- **Spreading at 26 mm/s is untested** (RD `:1397-1398`; the studies used 40 mm/s). Open; AA's recompute puts
  26 mm/s on the slow, safe side.
- **The Saginaw door's latch cutout as a purge leak path** (RD `:557-558`): moot with the Wiegmann, whose door has
  to be laid out again (G-8).

### Where they found the design sound, and so did I

Heater current, hold power and warm-up (AA C20-C22); the purge arithmetic (AA R07: 6.3 min to 1,000 ppm at perfect
mixing; ABL's CFD: 2.4 min with the door-top vent and the diffuser, and 35 min without the vent, so that vent is
not optional); the 19.5 % alarm point (AA C46); the argon needed for a Ø40 build.

## Branch heads read

All matched the commits the issue lists: PR 294 499a3a4, 506 2837a3a, 500 7fdcf98, 556 6b4855a, 510 bda5bdc,
505 59cf1d8, 504 cf54bf0, 562 85ab455, 517 4395741, 498 fe653cc, 508 c7437d4, 511 cc3a034, 649 24ce205. The issue
gives no commit for PR 653; it was at 43c39a4e, and the two review branches were at 7df1093a (PR 561) and
1edb6501 (PR 564). All sixteen were checked at the start, at 23:37 UTC and at 00:42 UTC on Dec 29, and none moved.
The retry checked the fourteen PR heads again at 02:01 UTC on Dec 29 (PR 653 still at 43c39a4): none had moved.

## Method

- **Cold first.** Every finding except E-1 was written from the design's own files, makers' sheets and my own
  arithmetic, and pushed (commit `26fa3fc7`) before any earlier review was opened. Two branches were read too
  thinly in that pass and in full only in the second: PR 508's commissioning marks and PR 504's shop programs;
  what that changed is marked at G-7, H-1, G-8 and O-2. What the comparison added is
  marked "added after the comparison" where it sits, and is collected in "Compared with the earlier reviews".
- **Own checks.** The scripts in [`checks/`](checks/) import nothing from the repo, with four exceptions. Each prints
  its inputs and where they were read. The exceptions, `supervisor_as_bought.py`, `hopper_stall_sim.py`,
  `cylinder_empty_sim.py` and `monitor_tcs_as_bought.py`, run a branch's own supervisor in its own simulator,
  because O-1, G-2, P-1, H-2 and part of G-3 are claims about what that code does; the inputs changed (no percent
  sensor, the air the breather can pass, a stalled carriage, an empty cylinder, four thermocouple inputs with
  no probe) are mine.
- **A second way.** Helper agents audited the powder side and the gas side separately and cold, and then
  depowdering and the build modules, two at a time. Where their
  result and mine agree it is named as the second confirmation; where only one of us found something I re-read the
  files or the maker's sheet myself before listing it. Their ratings were not taken over: several "must-fix"
  proposals are should-fix here.
- **Helpers, and one slip against the limit.** The issue allows two helpers at once, and two ran at a time through
  the cold pass, the comparison and the start of the second pass. Then one second-pass helper, the one testing
  this report's "nothing does X" statements, split its own job among four sub-agents, so six were running from
  about 00:33 to 00:36 UTC on Dec 29. My brief to it had not said "work alone". I stopped the four as soon as I
  saw them, told both helpers not to delegate, and used nothing from the four.
- **References checked.** In the second pass a helper checked every file-and-line reference (210) and every
  quotation from a repo file (about 165) against the branches. It found 14 line-number slips, one cited line
  whose values differed (the rod seals' temperatures), 7 quotations that were not the file's exact words, one
  quoted file that is not on disk (the MK-25 program; its setup sheet is cited now) and 3 plain claims that did
  not hold as written; it marked nine more places unsure. All are corrected above, and I re-read each one that
  changes meaning: O-1's "no screw piston" (PR 562 has the option and no driver), G-9's count of parts not yet
  chosen (four, not two), and the comparison's "neither test is in the four reviews" (the assumptions audit
  names PR 508's check 12). Makers' manuals, the arithmetic and the simulator results were outside its job.
- **"Nothing does X" statements tested.** A second helper took every statement of absence in the report (no part,
  no file, no test, not bought, not drawn) and tried to disprove it on the thirteen branches. Of 77 it tested,
  61 held, 3 were wrong as worded and 13 were partly true; I checked each of the 16 on the files before changing
  anything. The three: PR 506 does have a note and a bench test for the room monitor's relay setting (G-1,
  rewritten); the software leak test reads a handheld manometer, not a transmitter (corrected in two places); and
  PR 506's added budget rows run A40-A66, with ids that collide across branches (G-9). The partly true ones that
  matter: H-2 is already in PR 505's findings for other threads (my "new" was wrong, and that file gave the
  patches' 14-week lead); the safe stop that leaves the argon on is in the same list; G-5 and L-1 are known to PR
  506; the filter does have a first cap by builds; the oil, the funnel, the spare elements and the infrared
  thermometer are listed, though not bought; the stage driver does clamp the return speed (a pass-on item,
  removed); the low-flow switch and the hold have simulator tests. No rating changed. It also named ten documents
  in this topic that the report did not cite; the ones that bear on a finding are cited now (PR 506's bench
  tests, PR 505's findings, PR 510's list of test instruments, PR 517's lot record, the base branch's control
  notes and execution plan).
- **The comparison.** Two more helpers read the four earlier reviews end to end and returned a label and a line
  reference for each finding. I read the assumptions audit's notes, registers and recomputes, the ablation's
  results and the system review's analyzer items myself, and re-read every line that is quoted.
- **Last sweep (retry).** A fresh helper, given the topic and the report but not my reasoning, read the branches for
  anything every pass had missed. It returned three candidates and five things it found sound (the substitute
  solenoid's 0 psi minimum, the heater relays, the Pi's watchdog, the argon valves being normally closed and the
  hose's permeation; its reading, not re-checked by me). I checked each candidate
  on the files before writing it up (G-10, G-1's hose, L-16), and wrote G-10's check myself.
- **Numbers checked (retry).** A helper reran the eleven scripts that need no simulator: every output is byte for
  byte the saved one in `checks/out/`. It then held every number the report credits to a check against that
  output, and every quantity stated in more than one place against its other mentions. Twelve slips, none of
  which changes a rating, were checked on the files by the retry and corrected: first tracks at 20.4 % at worst,
  not 20.5; one T3 fill 1.0-1.1 times the need, not 1.0-1.2; the G-9 row's eighth part (the nipple); a thrust cap
  of 10 N, not 10-15; MK-41's widened top marked as a hand estimate; the 8.3 kJ credited to its source; 92 CFM,
  not 90; the box temperatures labeled by case; "about 8 mbar" as normal in G-5's comparison; T3 hours as hours
  of layers; the second cylinder and header at about $680 (the list's six header rows and the cylinder, which is
  also PR 517's figure; the report had $650 in one place and $650-680 in another); and H-2 among the findings run
  on the simulators. It also showed that at the worst corner of the filter estimate an element does not last one
  Ø40 coupon build, so G-4 now says so.
- **Makers' sheets read today:** Alpha Omega Series 3000 manual (rev 4.0619) and datasheet; Wiegmann SSN4 series
  spec page and the SSN4161208 cut sheet; Zaber's X-LSM150A page; the Harris 25GX catalog sheet (Lincoln Electric)
  and distributors' listings; the vibration motor's spec; Zaber's ASCII protocol manual (the temperature settings
  and warning flags); DwyerOmega's sheet for the CN700 limit controllers (Bulletin E-90-CN700); a reseller's
  listing for the exhaust check valve; Macurco's OX-6 user instructions (a distributor's copy); Solberg's
  installation and maintenance manual for its inlet vacuum filters, the type of the HEPA housing (it added
  nothing to PR 517's own reading).

| Check | What it settles |
|---|---|
| [`checks/argon_per_build.py`](checks/argon_per_build.py) | argon per build for four builds, both flow modes, against one usable cylinder |
| [`checks/gas_checks.py`](checks/gas_checks.py) | room oxygen, the vent's air, the analyzer's scale and sample flow, the T3 exhaust, the regulator, fume |
| [`checks/vent_left_open.py`](checks/vent_left_open.py) | where the gas goes with the door-top vent left open |
| [`checks/crossflow_pickup.py`](checks/crossflow_pickup.py) | wall shear under the sheet against Shao and Lu's threshold band |
| [`checks/heat_checks.py`](checks/heat_checks.py) | heater faults against the limit, cartridge gap, box temperature, growth at the blade |
| [`checks/dwell_time.py`](checks/dwell_time.py) | T3 build time under the supervisor's dwell rule, and why the earlier 18.5 h is too long |
| [`checks/powder_balance.py`](checks/powder_balance.py) | one hopper fill against a T3 and a Ø40 build |
| [`checks/filter_loading.py`](checks/filter_loading.py) | how fast fume uses up the filter element's allowed rise (an estimate with a wide spread) |
| [`checks/supervisor_as_bought.py`](checks/supervisor_as_bought.py) | runs the supervisors of PR 510, 556 and 562 with no percent sensor, and their vents with the air the breather can pass |
| [`checks/hopper_stall_sim.py`](checks/hopper_stall_sim.py) | runs PR 510's supervisor with the bought stage stalled in a spreading stroke: how many scans fire before it notices |
| [`checks/cylinder_empty_sim.py`](checks/cylinder_empty_sim.py) | runs PR 510's supervisor with the argon gone mid-build: what notices, and when; and which argon valve a safe stop leaves open |
| [`checks/monitor_tcs_as_bought.py`](checks/monitor_tcs_as_bought.py) | runs the supervisors of PR 510 and PR 562 with the Pi's four thermocouple inputs open, as they are with MON6 deferred |
| [`checks/argon_vs_air_convection.py`](checks/argon_vs_air_convection.py) | natural convection off the same warm body in still argon against still air (0.70), for the stage's body in H-2 |
| [`checks/purge_time.py`](checks/purge_time.py) | the purge's two ends (displacement, perfect mixing), the most a slow pocket can add, when the analyzer can show it, and the argon it costs; and the vent, the same sum backwards: how fast oxygen returns at the filter (G-2) |
| [`checks/park_margin.py`](checks/park_margin.py) | how far short of its park the hopper can stop before it is in the beam's path (6-7 mm on the Ø40; on the T3 any stop in the first 134 mm of the stroke), for P-1 |
| [`checks/room_o2_release.py`](checks/room_o2_release.py) | (retry) the enclosure's oxygen stepped in time with outside air in the same model, for G-1; a whole cylinder released (EHS-O6's sum corrected for Provo's pressure), a failed-open regulator, and a faulted T3 build left flowing |
| [`checks/gland_bundle_leak.py`](checks/gland_bundle_leak.py) | (retry) the leak past nine loose conductors in a one-hole gland, counting only the gaps between touching wires, against the decay test's pass mark, for G-10 |

Each script's printed output, as run for this report, is in [`checks/out/`](checks/out/) under the script's name
(`gas_checks.py` → `out/gas_checks.txt`). The four that run a branch's supervisor take the path of that branch's
`control/` folder as their argument and need numpy and h5py; the others need nothing but Python
(`python3 checks/<name>.py`).
