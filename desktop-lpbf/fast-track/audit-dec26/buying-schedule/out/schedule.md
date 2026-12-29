## Base case (assumptions in BASE; every date is a working day)

| step | starts | done | what sets its start (latest first) |
|---|---|---|---|
| S1a S1 frame: bench, 80/20 frame, fiber mast | Thu Jan 14 | Thu Jan 14 | Thu Jan 14: 80/20 frame (B2, B9, B10, E4, L12, C6 uprights): placed Jan 4, lead 8 wd; Thu Jan 14: Unistrut B5 and the boom's hardware: placed Jan 4, lead 8 wd; Wed Jan 13: workbench B1 (freight to the dock): placed Jan 4, lead 5 wd + 2 at the dock |
| S1r cabinet rails loaded on the bench | Wed Jan 6 | Wed Jan 6 | Wed Jan 6: AutomationDirect: DIN rails, terminals (C6 rails): placed Jan 4, lead 2 wd; Mon Dec 28: today |
| S1w cabinet wired and checked | Thu Jan 14 | Thu Jan 14 | Thu Jan 14: C6b cabinet feet hardware on the 80/20 order: placed Jan 4, lead 8 wd; Mon Jan 11: Pi node: Pi 5, DIN plate, HDR-60-5, SD card (C2): placed Jan 4, lead 5 wd; Thu Jan 7: after S1r |
| F0g gas panel built, ready to leak-check | Tue Jan 19 | Tue Jan 19 | Tue Jan 19: S1's shop pieces (stock in Jan 12); Fri Jan 15: 86 L/min regulator and RMC-104 (G1b): placed Jan 4, lead 9 wd; Wed Jan 13: gas panel fittings and valves (G3, G7, G10, G10c): placed Jan 4, lead 7 wd |
| S1b S1 optics: laser, head, lens on the frame; cabinet connected | Tue Jan 19 | Tue Jan 19 | Tue Jan 19: S1's shop pieces (stock in Jan 12); Fri Jan 15: after S1a; Fri Jan 15: after S1w |
| S1c S1 checks: guide beam and scanner | Wed Jan 20 | Wed Jan 20 | Wed Jan 20: after S1b; Wed Jan 20: GATE-board: round 6 ordered Jan 4, in hand Jan 15, bench list done; Tue Jan 19: S1's shop pieces (stock in Jan 12) |
| S2a S2: box fitted, interlocks wired and proven | Wed Jan 20 | Wed Jan 20 | Wed Jan 20: after S1b; Tue Jan 19: S2's shop pieces (stock in Jan 12); Thu Jan 14: C6b cabinet feet hardware on the 80/20 order: placed Jan 4, lead 8 wd |
| S2b S2: full power into the dump | Thu Jan 21 | Thu Jan 21 | Thu Jan 21: after S1c; Thu Jan 21: after S2a; Tue Jan 19: S2's shop pieces (stock in Jan 12) |
| F0a FT-0 assembled in the box | Thu Jan 21 | Thu Jan 21 | Thu Jan 21: after S2a; Tue Jan 19: FT-0's shop pieces (stock in Jan 12); Wed Jan 13: Xometry's five (window ring and flange, Ø40 bed): released Jan 4 |
| F0b FT-0 purge and heat, with the O2 log | Fri Jan 22 | Fri Jan 22 | Fri Jan 22: after F0a; Wed Jan 20: after F0g; Tue Jan 19: FT-0's shop pieces (stock in Jan 12) |
| F0c FT-0 first tracks | Mon Jan 25 | Mon Jan 25 | Mon Jan 25: after F0b; Fri Jan 22: after S2b; Tue Jan 19: FT-0's shop pieces (stock in Jan 12) |
| first tracks | | **Mon Jan 25** | |
| FT-1 first coupons | | **Wed Feb 3** | 7 wd after first tracks (Mon Jan 25) |
| first tensile bars (T3 bed) | | **Wed Feb 10** | 3 wd after T3's shop pieces (Fri Feb 5) |

## The chain that sets first tracks (base case)

- S1b: Tue Jan 19 to Tue Jan 19; start set by: S1's shop pieces (stock in Jan 12)
- S2a: Wed Jan 20 to Wed Jan 20; start set by: after S1b
- F0a: Thu Jan 21 to Thu Jan 21; start set by: after S2a
- F0b: Fri Jan 22 to Fri Jan 22; start set by: after F0a
- F0c: Mon Jan 25 to Mon Jan 25; start set by: after F0b

## Float: working days each input can slip before first tracks moves (base case)

| input | assumed | float (working days) |
|---|---|---|
| GATE-LSO-guide | Mon Jan 11 | 7 |
| GATE-LSO-power | Wed Jan 13 | 6 |
| GATE-EHS | Thu Jan 14 | 6 |
| FAC-208V | Mon Jan 11 | 5 |
| round 6 order date | Mon Jan 4 | 1 |
| Xometry release date | Mon Jan 4 | 5 |

## Arrivals (base case)

- Wed Dec 23: in hand (Sterling)
- Mon Dec 28: due Mon Dec 28 (Sterling)
- Mon Dec 28: due Mon Dec 28 (Sterling)
- Mon Dec 28: due Mon Dec 28 (Sterling)
- Mon Dec 28: due Mon Dec 28 (Sterling)
- Mon Dec 28: HRP-600-24 and CN708 shipped Dec 18-21 (bought.csv)
- Wed Dec 30: Kentek shipped Dec 22, about Dec 28-31 (bought.csv)
- Wed Dec 30: Wiegmann SSN4161208, due about Dec 30 (Sterling)
- Mon Jan 4: PS14S and X-USBDC, Dec 28 - Jan 4 (bought.csv)
- Wed Jan 6: AutomationDirect: DIN rails, terminals (C6 rails): placed Jan 4, lead 2 wd
- Wed Jan 6: AutomationDirect: enclosure, breakers, wire, glands (C6): placed Jan 4, lead 2 wd
- Wed Jan 6: eletechsup board, vendor estimate Dec 29 - Jan 6 (bought.csv)
- Thu Jan 7: Digi-Key relays, MICROOPTO, DAQ HATs (C3, C4): placed Jan 4, lead 3 wd
- Thu Jan 7: 24 V SDR-240-24 and DDR-30G-12 (C5): placed Jan 4, lead 3 wd
- Thu Jan 7: the laser's cord (L1 new): placed Jan 4, lead 3 wd
- Thu Jan 7: three LG1 laser eyewear (S2): placed Jan 4, lead 3 wd
- Thu Jan 7: scan controller enclosure (A31): placed Jan 4, lead 3 wd
- Thu Jan 7: bed heat: SOLO, SSR, contactor, breaker (H2b): placed Jan 4, lead 3 wd
- Fri Jan 8: two HDR-150-15 (the head's +-15 V), cable, diodes (L6): placed Jan 4, lead 4 wd
- Fri Jan 8: XY2-100 cable, D-subs, hoods (L7): placed Jan 4, lead 4 wd
- Fri Jan 8: room O2 monitor OX-6 and cylinder bracket (S4, S22): placed Jan 4, lead 4 wd
- Fri Jan 8: Xometry MK-24-S, Jan 4-8 (bought.csv)
- Mon Jan 11: B7/B8 anchors, inserts, bench hardware: placed Jan 4, lead 5 wd
- Mon Jan 11: Pi node: Pi 5, DIN plate, HDR-60-5, SD card (C2): placed Jan 4, lead 5 wd
- Mon Jan 11: chamber window and cover slides (L8b): placed Jan 4, lead 5 wd
- Mon Jan 11: heaters, leads, HEPA, relief, clamps (H1, H3, G4, E6, H4): placed Jan 4, lead 5 wd
- Mon Jan 11: build powder P2 (NOT on the Jan 4 list; PR 517): placed Jan 4, lead 5 wd
- Tue Jan 12: interlock station, safety relay, door switches, tower (S1, S5, S6): placed Jan 4, lead 6 wd
- Tue Jan 12: 117 EB's stock (Speedy Metals, Bolt Depot, MSC, McMaster): placed Jan 4, lead 6 wd
- Tue Jan 12: flat pieces (SendCutSend, OSH Cut): placed Jan 4, lead 6 wd
- Wed Jan 13: workbench B1 (freight to the dock): placed Jan 4, lead 5 wd + 2 at the dock
- Wed Jan 13: dump lens and fittings (A33-A35, L9): placed Jan 4, lead 7 wd
- Wed Jan 13: the power check's flow sensor and two thermocouples (L9, lines 223-224): placed Jan 4, lead 7 wd
- Wed Jan 13: chiller (freight) and booster loop (A06, A21, A36-A41): placed Jan 4, lead 5 wd + 2 at the dock
- Wed Jan 13: gas panel fittings and valves (G3, G7, G10, G10c): placed Jan 4, lead 7 wd
- Wed Jan 13: argon cylinder(s) (G2): placed Jan 4, lead 7 wd
- Wed Jan 13: bulkheads, vent valve, diffuser (G9): placed Jan 4, lead 7 wd
- Wed Jan 13: powder safety kit (S15-S24, A01): placed Jan 4, lead 7 wd
- Wed Jan 13: FT-1's other parts (G3b, E7, M3, F1t, M1e): placed Jan 4, lead 7 wd
- Wed Jan 13: Xometry's five (window ring and flange, Ø40 bed): released Jan 4
- Thu Jan 14: 80/20 frame (B2, B9, B10, E4, L12, C6 uprights): placed Jan 4, lead 8 wd
- Thu Jan 14: Unistrut B5 and the boom's hardware: placed Jan 4, lead 8 wd
- Thu Jan 14: C6b cabinet feet hardware on the 80/20 order: placed Jan 4, lead 8 wd
- Fri Jan 15: 86 L/min regulator and RMC-104 (G1b): placed Jan 4, lead 9 wd
- Tue Jan 19: BYU-built piston kit (A07-A16; A09/A14 from StepperOnline): placed Jan 4, lead 10 wd
- shop pieces done: S1 Tue Jan 19, S2 Tue Jan 19, FT-0 Tue Jan 19, FT-1 Mon Jan 25

## What-ifs: one change each, against the base case (working days; + is later)

| change | first tracks | first coupons | first tensile bars |
|---|---|---|---|
| base: everything placed Mon Jan 4, middle leads, 16 person-hours a day, approvals on the repo's dates | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| low leads and hours | Wed Jan 20 (-3) | Wed Jan 27 (-5) | Fri Jan 29 (-8) |
| high leads and hours | Mon Feb 1 (+5) | Tue Feb 16 (+8) | Mon Mar 1 (+12) |
| office places 25 vendor orders a day, in the list's order (66 named vendors) | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| office places 12 vendor orders a day | Mon Jan 25 (+0) | Fri Feb 5 (+2) | Wed Feb 10 (+0) |
| office places 12 a day, high leads | Mon Feb 1 (+5) | Tue Feb 16 (+8) | Mon Mar 1 (+12) |
| first ordering day slips to Tue Jan 5 | Tue Jan 26 (+1) | Thu Feb 4 (+1) | Thu Feb 11 (+1) |
| 8 person-hours a day on assembly (two people at 4 h) | Thu Jan 28 (+3) | Mon Feb 8 (+3) | Thu Feb 11 (+1) |
| 8 person-hours a day, high leads and hours | Fri Feb 5 (+9) | Mon Feb 22 (+12) | Mon Mar 1 (+12) |
| round 6 board ordered on a card Tue Dec 29 | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| round 6 board ordered Mon Jan 11 (a week late) | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| round 6 board ordered Jan 4, high lead and bench time | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| round 6 ordered Jan 4, and JLCPCB's notice of Dec 18 applies to it (standard multilayer orders 2 days longer) | Tue Jan 26 (+1) | Thu Feb 4 (+1) | Wed Feb 10 (+0) |
| round 6 on a card Dec 29, with the same 2 days | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| round 6 (ordered Jan 4) fails its bench list once and is re-ordered three working days later | Thu Feb 11 (+13) | Tue Feb 23 (+13) | Fri Feb 26 (+11) |
| round 6 on a card Dec 29 fails once and is re-ordered three working days later | Tue Feb 9 (+11) | Fri Feb 19 (+11) | Wed Feb 24 (+9) |
| round 6 ordered Jan 11 (a week late) fails once: the re-spin meets the factory's new-year stop | Tue Feb 23 (+20) | Thu Mar 4 (+20) | Tue Mar 9 (+18) |
| round 6 (ordered Jan 4) fails once, and the re-spin needs a part on pre-order | Fri Mar 5 (+28) | Tue Mar 16 (+28) | Fri Mar 19 (+26) |
| round 6 fails its bench list once and the cap plan's fallback is taken in place of a re-spin: a used RTC4 card ordered the next working day (5-10 working days to find and ship, 2 to fit; assumed, no listing read) | Fri Feb 5 (+9) | Wed Feb 17 (+9) | Mon Feb 22 (+7) |
| round 6 on a card Dec 29 fails once, and the re-spin needs a part on pre-order | Fri Mar 5 (+28) | Tue Mar 16 (+28) | Fri Mar 19 (+26) |
| 80/20 and Unistrut on a card Tue Dec 29 | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| 80/20, bench, cabinet (AutomationDirect, C2-C5) on a card Tue Dec 29 | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| those, plus round 6, on a card Tue Dec 29 | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| safety chain ordered as the list has it (IDEC key switch and E-stop: 27 weeks = 135 wd) | Mon Jul 19 (+124) | Wed Jul 28 (+124) | Mon Aug 2 (+122) |
| LSO's two gates each 5 working days later than assumed | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| LSO's two gates each 10 working days later | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| EHS's powder review 10 working days later (Jan 29) | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| Facilities' 208 V receptacle Mon Jan 25 | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| Facilities' 208 V receptacle Mon Feb 8 | Fri Feb 12 (+14) | Wed Feb 24 (+14) | Mon Mar 1 (+12) |
| Xometry's five still on hold until Mon Jan 11 | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| Xometry's five still on hold until Mon Jan 18 (released Tue Jan 19) | Mon Feb 1 (+5) | Wed Feb 10 (+5) | Tue Feb 16 (+3) |
| Xometry's five released Tue Dec 29 | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| build powder never added to the list (found at the readiness check) | Tue Feb 2 (+6) | Thu Feb 11 (+6) | Wed Feb 17 (+4) |
| the students' sign-offs on 117 EB's CNC machines are done by Mon Jan 11 (the first week of classes) | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| the same sign-offs not until Fri Jan 15 | Thu Jan 28 (+3) | Mon Feb 8 (+3) | Tue Feb 16 (+3) |
| the same sign-offs not until Fri Jan 22 | Wed Feb 3 (+7) | Fri Feb 12 (+7) | Mon Feb 22 (+7) |
| the substrate discs' bead blast is found missing when FT-0 goes into the box (a cabinet ordered the next working day, 2-5 working days, assumed) | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| the same, found at first tracks' readiness check | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| the trace analyzer's sample pump is found necessary at the first purge; a pump from stock (1-5 working days, the cap plan's figure) | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| the same, with the maker's pump at the one seller's 'Usually ships in 6-8 weeks' (read Dec 29) | Wed Mar 17 (+36) | Fri Mar 26 (+36) | Wed Mar 31 (+34) |
| shop stock and flat pieces on a card Tue Dec 29 | Fri Jan 22 (-1) | Tue Feb 2 (-1) | Mon Feb 8 (-2) |
| stock, flat pieces, 80/20, Unistrut and round 6 on a card Tue Dec 29 | Thu Jan 21 (-2) | Tue Feb 2 (-1) | Mon Feb 8 (-2) |
| the whole Dec 29 card basket: stock, flat pieces, frame, cabinet, +-15 V supplies, cables, round 6 | Thu Jan 21 (-2) | Tue Feb 2 (-1) | Mon Feb 8 (-2) |
| that basket, and Facilities' 208 V receptacle not until Mon Jan 25 | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| the safety contactors K1 and K2 wait for AutomationDirect's backorder (read Dec 28: earliest Jan 29) | Mon Feb 1 (+5) | Wed Feb 10 (+5) | Tue Feb 16 (+3) |
| AutomationDirect's backordered cabinet lines (cord, wire ferrules, glands: earliest Jan 20-29) hold the cabinet | Fri Feb 5 (+9) | Wed Feb 17 (+9) | Mon Feb 22 (+7) |
| T3 bars wait for the two-cylinder header: the industrial hygienist answers Mon Feb 1, header ordered next day | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 17 (+4) |
| T3 bars wait for the header: the hygienist answers Mon Jan 11 | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| FT-1's own cylinder (a third in the booth) waits for the industrial hygienist: OK on Tue Jan 19 | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| the same OK on Mon Jan 25 | Thu Jan 28 (+3) | Mon Feb 8 (+3) | Thu Feb 11 (+1) |
| the same OK on Mon Feb 1 | Thu Feb 4 (+8) | Tue Feb 16 (+8) | Fri Feb 19 (+6) |
| the Laser Safety Officer answers both requests on Mon Feb 1 (four weeks after a request sent Jan 4) | Wed Feb 3 (+7) | Fri Feb 12 (+7) | Thu Feb 18 (+5) |
| the Laser Safety Officer and EHS all answer on Mon Feb 1 | Wed Feb 3 (+7) | Fri Feb 12 (+7) | Thu Feb 18 (+5) |
| EHS or the Fire Marshal asks for a field evaluation or a dust hazard analysis before any powder work (the assumptions audit: 'weeks'): powder work allowed three weeks after the assumed date (Thu Feb 4) | Thu Feb 4 (+8) | Tue Feb 16 (+8) | Fri Feb 19 (+6) |
| the same, six weeks after the assumed date (Thu Feb 25) | Thu Feb 25 (+22) | Mon Mar 8 (+22) | Thu Mar 11 (+20) |
| the Laser Safety Officer asks for a barrier before first light (the assumptions audit: 4.6 weeks for the barrier, 23 working days after the assumed dates) | Thu Feb 18 (+17) | Mon Mar 1 (+17) | Thu Mar 4 (+15) |
| the chamber window is ordered with no ship date and lands Mon Feb 8 (Edmund #29-606 showed no stock Dec 28) | Tue Feb 9 (+11) | Fri Feb 19 (+11) | Wed Feb 24 (+9) |
| the interlock station's parts are caught a week late and re-ordered Mon Jan 11 | Mon Jan 25 (+0) | Wed Feb 3 (+0) | Wed Feb 10 (+0) |
| the power check's thermocouples come at their maker's lead (made to order, 4 weeks: ordered Jan 4-5, in hand about Thu Feb 4) and full power waits for them | Fri Feb 5 (+9) | Wed Feb 17 (+9) | Mon Feb 22 (+7) |
| the thermocouples are swapped for stocked ones but the flow sensor comes at its maker's 20 days, counted as calendar days (in hand about Thu Jan 28), and full power waits for it | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| the same thermocouples ordered on a card Tue Dec 29 (4 weeks: in hand about Thu Jan 28) | Fri Jan 29 (+4) | Tue Feb 9 (+4) | Fri Feb 12 (+2) |
| nothing changes before Jan 4: station parts re-ordered Jan 11, contactors Jan 29, the power check's thermocouples Feb 4, powder found missing, Facilities Jan 25, 12 vendor orders a day | Tue Feb 16 (+15) | Thu Feb 25 (+15) | Tue Mar 2 (+13) |
| the same without the thermocouples' wait (as the first full report had it) | Tue Feb 9 (+11) | Fri Feb 19 (+11) | Wed Feb 24 (+9) |
| nothing changes, and the approvals (Laser Safety Officer, EHS, the third cylinder) all come on Mon Feb 1 | Tue Feb 16 (+15) | Thu Feb 25 (+15) | Tue Mar 2 (+13) |

## Float of each purchase (working days its arrival can slip before first tracks moves; base case)

| purchase | placed | in hand | float (wd) |
|---|---|---|---|
| 117 EB's stock (Speedy Metals, Bolt Depot, MSC, McMaster) | Mon Jan 4 | Tue Jan 12 | 0 |
| 80/20 frame (B2, B9, B10, E4, L12, C6 uprights) | Mon Jan 4 | Thu Jan 14 | 1 |
| C6b cabinet feet hardware on the 80/20 order | Mon Jan 4 | Thu Jan 14 | 1 |
| Unistrut B5 and the boom's hardware | Mon Jan 4 | Thu Jan 14 | 1 |
| workbench B1 (freight to the dock) | Mon Jan 4 | Wed Jan 13 | 2 |
| 86 L/min regulator and RMC-104 (G1b) | Mon Jan 4 | Fri Jan 15 | 3 |
| B7/B8 anchors, inserts, bench hardware | Mon Jan 4 | Mon Jan 11 | 4 |
| Pi node: Pi 5, DIN plate, HDR-60-5, SD card (C2) | Mon Jan 4 | Mon Jan 11 | 4 |
| flat pieces (SendCutSend, OSH Cut) | Mon Jan 4 | Tue Jan 12 | 4 |
| gas panel fittings and valves (G3, G7, G10, G10c) | Mon Jan 4 | Wed Jan 13 | 5 |
| interlock station, safety relay, door switches, tower (S1, S5, S6) | Mon Jan 4 | Tue Jan 12 | 5 |
| AutomationDirect: DIN rails, terminals (C6 rails) | Mon Jan 4 | Wed Jan 6 | 6 |
| argon cylinder(s) (G2) | Mon Jan 4 | Wed Jan 13 | 6 |
| Digi-Key relays, MICROOPTO, DAQ HATs (C3, C4) | Mon Jan 4 | Thu Jan 7 | 6 |
| 24 V SDR-240-24 and DDR-30G-12 (C5) | Mon Jan 4 | Thu Jan 7 | 6 |
| chiller (freight) and booster loop (A06, A21, A36-A41) | Mon Jan 4 | Wed Jan 13 | 6 |
| dump lens and fittings (A33-A35, L9) | Mon Jan 4 | Wed Jan 13 | 6 |
| bulkheads, vent valve, diffuser (G9) | Mon Jan 4 | Wed Jan 13 | 6 |
| two HDR-150-15 (the head's +-15 V), cable, diodes (L6) | Mon Jan 4 | Fri Jan 8 | 6 |
| XY2-100 cable, D-subs, hoods (L7) | Mon Jan 4 | Fri Jan 8 | 6 |
| the power check's flow sensor and two thermocouples (L9, lines 223-224) | Mon Jan 4 | Wed Jan 13 | 6 |
| AutomationDirect: enclosure, breakers, wire, glands (C6) | Mon Jan 4 | Wed Jan 6 | 7 |
| the laser's cord (L1 new) | Mon Jan 4 | Thu Jan 7 | 7 |
| heaters, leads, HEPA, relief, clamps (H1, H3, G4, E6, H4) | Mon Jan 4 | Mon Jan 11 | 7 |
| powder safety kit (S15-S24, A01) | Mon Jan 4 | Wed Jan 13 | 7 |
| chamber window and cover slides (L8b) | Mon Jan 4 | Mon Jan 11 | 8 |
| scan controller enclosure (A31) | Mon Jan 4 | Thu Jan 7 | 9 |
| three LG1 laser eyewear (S2) | Mon Jan 4 | Thu Jan 7 | 9 |
| room O2 monitor OX-6 and cylinder bracket (S4, S22) | Mon Jan 4 | Fri Jan 8 | 9 |
| build powder P2 (NOT on the Jan 4 list; PR 517) | Mon Jan 4 | Mon Jan 11 | 9 |
| bed heat: SOLO, SSR, contactor, breaker (H2b) | Mon Jan 4 | Thu Jan 7 | 10 |
| FT-1's other parts (G3b, E7, M3, F1t, M1e) | Mon Jan 4 | Wed Jan 13 | 40+ |
| BYU-built piston kit (A07-A16; A09/A14 from StepperOnline) | Mon Jan 4 | Tue Jan 19 | 40+ |

## Return and guarantee windows against the first real test of each used part

| window | closes | first test | base | high case | round 6 on a card Dec 29 | Dec 29 card basket | third-cylinder OK on Feb 1 | Facilities on Jan 25 | the power check's thermocouples at 4 weeks |
|---|---|---|---|---|---|---|---|---|---|
| scan head: eBay's 30-day return. The list has 'closes Jan 21-25' (from the Dec 24 delivery estimate); from a Dec 28 delivery (Sterling's note) it would be about Jan 27 | Thu Jan 21 | the head driven by the board on the bench (board through its bench list, supplies and cable in hand) | Wed Jan 20 (+1 wd) | Wed Jan 27 (-4 wd) | Fri Jan 15 (+3 wd) | Fri Jan 15 (+3 wd) | Wed Jan 20 (+1 wd) | Wed Jan 20 (+1 wd) | Wed Jan 20 (+1 wd) |
| f-theta lens: eBay's 30-day return (in hand Dec 23) | Fri Jan 22 | the scan field checked with the guide beam, in the frame (S1 checks done) | Wed Jan 20 (+2 wd) | Thu Jan 28 (-4 wd) | Wed Jan 20 (+2 wd) | Fri Jan 15 (+4 wd) | Wed Jan 20 (+2 wd) | Tue Jan 26 (-2 wd) | Wed Jan 20 (+2 wd) |
| laser: the seller's 30-day guarantee from delivery (Dec 28 + 30 days): first power-up | Wed Jan 27 | the laser on its 208 V circuit and its water, guide beam on (S1 optics done) | Tue Jan 19 (+6 wd) | Fri Jan 22 (+3 wd) | Tue Jan 19 (+6 wd) | Thu Jan 14 (+8 wd) | Tue Jan 19 (+6 wd) | Mon Jan 25 (+2 wd) | Tue Jan 19 (+6 wd) |
| laser: the same guarantee: full power | Wed Jan 27 | full power into the dump (S2b done) | Thu Jan 21 (+4 wd) | Fri Jan 29 (-2 wd) | Thu Jan 21 (+4 wd) | Tue Jan 19 (+6 wd) | Thu Jan 21 (+4 wd) | Wed Jan 27 (+0 wd) | Thu Feb 4 (-6 wd) |
| trace O2 analyzer: eBay's 30-day return (due Dec 28) | Wed Jan 27 | its reading on argon: box closed, gas panel built, a cylinder in the room | Fri Jan 22 (+3 wd) | Thu Jan 28 (-1 wd) | Fri Jan 22 (+3 wd) | Wed Jan 20 (+5 wd) | Wed Feb 3 (-5 wd) | Thu Jan 28 (-1 wd) | Fri Jan 22 (+3 wd) |
