# Mock orders and arrivals (`mock_orders.py`)

A mock, not a plan anyone has approved: every order goes out from one order day, **Mon Dec 14, 2026** (the repo names no date, so this is the Monday after the branch, 2026-12-10), and each box arrives on its vendor's own lead time plus transit. Chart: [`gantt.png`](gantt.png) ([svg](gantt.svg)). Data: [`orders.csv`](orders.csv) (one row a line), [`boxes.csv`](boxes.csv) (one row a box, with the running total), [`stages.csv`](stages.csv).

![Mock orders and arrivals](gantt.png)

## Stages

| Stage | Its last line in | Start waits on | Start | Finish (late case) | Milestone | Bought through the stage | Arrived by its finish |
|---|---|---|---|---|---|---|---|
| S1 | E4 (80/20 Inc.), in 2026-12-21 | S1's bought parts in | 2026-12-21 | 2026-12-28 (2027-01-14) | S1 guide-laser and scanner checks: 2026-12-28 (2027-01-14) | $9,000-12,500 | $31,000-48,000 |
| S2 | L9 (EKSMA Optics), in 2027-01-06 | window stack and beam tube made | 2026-12-22 | 2027-01-07 (2027-01-28) | S2 FULL POWER INTO THE DUMP: 2027-01-07 (2027-01-28) | $17,500-24,000 | $44,500-67,500 |
| FT-0 | P1 (Cleatech), in 2027-01-06 | FT-0's bought parts in | 2027-01-04 | 2027-01-12 (2027-02-15) | FT-0 FIRST TRACKS: 2027-01-08 (2027-02-09) | $33,500-52,500 | $48,000-71,500 |
| FT-1 | M1d (Zaber), in 2027-01-05 | FT-0 purge and heat (O2 log) | 2027-01-06 | 2027-01-15 (2027-03-02) | FT-1 FIRST COUPONS: 2027-01-15 (2027-03-02) | $40,500-60,500 | $48,000-71,500 |
| FT-1T3 | G3b (McMaster), in 2027-01-04 | FT-1 FIRST COUPONS | 2027-01-15 | 2027-01-20 (2027-03-15) | FT-1 FIRST BARS: 2027-01-20 (2027-03-15) | $43,000-65,000 | $48,000-71,500 |
| FT-1V | E2 (Ideal Vacuum), in 2027-01-22 | cube plates machined | 2027-01-29 | 2027-02-05 (2027-04-05) | FT-1V FIRST COUPONS (< 100 ppm): 2027-02-05 (2027-04-05) | $58,000-82,000 | $58,000-82,000 |

**Everything bought, S1 to FT-1V: $58,000-82,000** (purchases; BYU shop time is extra: parts.csv F2a-F2d, in `stages.csv`).

## Boxes, in the order they arrive

| # | Arrives (late case) | Vendor | Channel | Goes out | Lines | For | Cost | Total so far |
|---:|---|---|---|---|---|---|---:|---:|
| 1 | 2026-12-14 (2026-12-28) | Lab PC | internal | 2026-12-14 | C1 | S1 | up to $1,000 | up to $1,000 |
| 2 | 2026-12-14 (2026-12-17) | Woodcraft | PCard | 2026-12-14 | B8 | FT-0 | under $250 | up to $1,000 |
| 3 | 2026-12-15 (2026-12-16) | McMaster | PCard | 2026-12-14 | F1 | S1 | $500 | $500-1,500 |
| 4 | 2026-12-15 (2026-12-18) | eBay: f-theta lens | eBay | 2026-12-14 | L4 | S1 | up to $500 | $500-2,000 |
| 5 | 2026-12-15 (2027-01-06) | Building-loop parts | PCard | 2026-12-14 | L10w | S2 | $3,500-5,500 | $4,000-7,500 |
| 6 | 2026-12-15 (2026-12-16) | McMaster (dust vacuum) | PCard | 2026-12-14 | S20 | FT-0 | up to $3,000 | $4,000-11,000 |
| 7 | 2026-12-15 (2026-12-18) | Uline | PCard | 2026-12-14 | S11 S13 S14 S16 S21 S22 S24 S26 S27 S28 | FT-0 | $1,500-2,000 | $5,500-13,000 |
| 8 | 2026-12-16 (2026-12-21) | Digi-Key | PCard | 2026-12-14 | L7 L11 C4 E7 S1 S5 S6 | S1 S2 FT-1 | $1,500 | $6,500-14,500 |
| 9 | 2026-12-16 (2026-12-21) | TRC Electronics | PCard | 2026-12-14 | L6 H2b | S1 FT-1T3 | up to $500 | $7,000-14,500 |
| 10 | 2026-12-16 (2026-12-21) | Thorlabs | PCard | 2026-12-14 | S2 MON4 | S1 | $2,500 | $9,500-17,000 |
| 11 | 2026-12-16 (2026-12-21) | Adafruit | PCard | 2026-12-14 | C2 | S2 | under $250 | $9,500-17,500 |
| 12 | 2026-12-16 (2026-12-18) | Digilent | PCard | 2026-12-14 | C3 | S2 | $1,000 | $10,500-18,500 |
| 13 | 2026-12-16 (2026-12-21) | Edmund Optics | PCard | 2026-12-14 | L8b | S2 | $1,000 | $11,500-19,500 |
| 14 | 2026-12-16 (2026-12-21) | AutomationDirect | PCard | 2026-12-14 | H2 H5 | FT-0 FT-1 | $500-1,000 | $12,000-20,500 |
| 15 | 2026-12-16 (2026-12-21) | Local gas supplier | PCard | 2026-12-14 | G2 G2b | FT-0 FT-1T3 | $500-1,000 | $12,500-21,500 |
| 16 | 2026-12-16 (2026-12-18) | LulzBot | PCard | 2026-12-14 | H1 | FT-0 | $500 | $12,500-22,000 |
| 17 | 2026-12-16 (2026-12-18) | Pico Technology | PCard | 2026-12-14 | MON8 | FT-0 | $3,000 | $15,500-25,000 |
| 18 | 2026-12-16 (2026-12-22) | eBay: O2 analyzer | eBay | 2026-12-14 | G5 | FT-0 | $500-1,000 | $16,500-25,500 |
| 19 | 2026-12-17 (2026-12-28) | Solutions Direct | PCard | 2026-12-14 | C6 E1 | S1 S2 | $1,500-2,500 | $18,000-28,000 |
| 20 | 2026-12-17 (2026-12-23) | eBay: RTC4 card | eBay | 2026-12-14 | L5b | S1 | $500 | $18,500-28,500 |
| 21 | 2026-12-17 (2026-12-28) | eBay: laser (LTL) | eBay | 2026-12-14 | L1 | S1 | $2,500 | $21,000-31,500 |
| 22 | 2026-12-17 (2026-12-21) | eBay: scan head | eBay | 2026-12-14 | L3 | S1 | $1,500 | $22,000-32,500 |
| 23 | 2026-12-17 (2026-12-30) | Global Industrial | PCard | 2026-12-14 | S15 S17 B1 | FT-0 | $1,500 | $23,500-34,000 |
| 24 | 2026-12-17 (2026-12-30) | JMAC Supply | PCard | 2026-12-14 | S23 | FT-0 | $500 | $24,000-34,500 |
| 25 | 2026-12-17 (2026-12-29) | Kele | PCard | 2026-12-14 | G6 S4 | FT-0 | $1,000-2,000 | $25,500-36,500 |
| 26 | 2026-12-17 (2026-12-18) | OSH Cut (fixturing plates) | PCard | 2026-12-14 | B2 B5 B9 | FT-0 | $500-1,000 | $25,500-37,500 |
| 27 | 2026-12-17 (2026-12-30) | PartsSource | PCard | 2026-12-14 | S18 | FT-0 | $500 | $26,000-37,500 |
| 28 | 2026-12-17 (2026-12-30) | Safety Emporium | PCard | 2026-12-14 | S19 | FT-0 | $1,000 | $27,000-38,500 |
| 29 | 2026-12-17 (2026-12-28) | Safety sign seller | PCard | 2026-12-14 | S25 | FT-0 | under $250 | $27,000-38,500 |
| 30 | 2026-12-17 (2026-12-22) | Machine Vision Direct | PCard | 2026-12-14 | MON1b | FT-1T3 | up to $500 | $27,000-39,000 |
| 31 | 2026-12-17 (2026-12-22) | Speedy Metals | PCard | 2026-12-14 | F1t | FT-1T3 | $500 | $27,500-39,500 |
| 32 | 2026-12-21 (2026-12-29) | 80/20 Inc. | PCard | 2026-12-14 | L12 C6b E4 B10 | S1 FT-0 | $1,500-2,500 | $29,000-42,000 |
| 33 | 2026-12-21 (2026-12-30) | Labfacility | PCard | 2026-12-14 | C7 MON6 | S2 FT-0 | $500 | $29,500-42,500 |
| 34 | 2026-12-21 (2027-01-04) | Alpha Omega | PCard | 2026-12-14 | G8 | FT-0 | up to $1,000 | $29,500-43,000 |
| 35 | 2026-12-21 (2026-12-28) | SendCutSend | PCard | 2026-12-14 | M3 H2c | FT-0 FT-1 | up to $500 | $29,500-44,000 |
| 36 | 2026-12-21 (2026-12-28) | Tameson | PCard | 2026-12-14 | M1e | FT-1 | under $250 | $29,500-44,000 |
| 37 | 2026-12-21 (2026-12-30) | Global Test Supply | PCard | 2026-12-14 | G1b | FT-1T3 | $500 | $30,000-44,500 |
| 38 | 2026-12-23 (2026-12-30) | Thorlabs | PCard | 2026-12-21 | S10 MON2 | FT-0 | $500-1,500 | $30,500-46,000 |
| 39 | 2026-12-23 (2027-01-04) | Digi-Key Marketplace | PCard | 2026-12-14 | C5 | FT-1 | up to $500 | $30,500-46,500 |
| 40 | 2026-12-23 (2027-01-06) | eBay: AE sensor | eBay | 2026-12-14 | MON5 | FT-1 | $500-1,000 | $31,000-48,000 |
| 41 | 2026-12-29 (2027-01-22) | Wire-EDM shop | PCard | 2026-12-18 | F1e | FT-1T3 | $500-1,500 | $31,500-49,000 |
| 42 | 2026-12-30 (2027-01-05) | Digi-Key (backorder) | PCard | 2026-12-14 | MON1 | FT-0 | $500 | $32,000-49,500 |
| 43 | 2027-01-04 (2027-01-11) | McMaster | PO | 2026-12-30 | M4 E8 H3 H4 G1 G3 G4 G7 G9 G10 G10b G10d E6 S3 MON8b B3 B4 B6 B7 | FT-0 | $4,000-5,000 | $35,500-54,500 |
| 44 | 2027-01-04 (2027-01-05) | McMaster | PCard | 2026-12-30 | H4b G3b G10c | FT-1 FT-1T3 | $1,000 | $36,500-55,500 |
| 45 | 2027-01-05 (2027-01-20) | Zaber | PO | 2026-12-30 | M1d M2 | FT-1 | $6,000 | $42,500-62,000 |
| 46 | 2027-01-06 (2027-01-26) | EKSMA Optics | PCard | 2026-12-14 | L9 | S2 | $500 | $43,000-62,500 |
| 47 | 2027-01-06 (2027-01-25) | Cleatech | PCard | 2026-12-14 | P1 | FT-0 | up to $2,500 | $43,000-65,000 |
| 48 | 2027-01-07 (2027-02-09) | McMaster | PCard | 2027-01-06 | E3 | FT-1V | $1,500-2,500 | $44,500-67,500 |
| 49 | 2027-01-08 (2027-02-12) | Edmund Optics | PCard | 2027-01-06 | L8 | FT-1V | $500 | $45,000-68,000 |
| 50 | 2027-01-08 (2027-02-17) | Zaber | PCard | 2027-01-06 | M1c | FT-1V | $3,000 | $48,000-71,000 |
| 51 | 2027-01-12 (2027-02-17) | Kurt J. Lesker | PCard | 2027-01-06 | E5 | FT-1V | $500 | $48,000-71,500 |
| 52 | 2027-01-22 (2027-03-02) | Ideal Vacuum | PO | 2027-01-21 | E2 | FT-1V | $9,000-9,500 | $57,000-81,000 |
| 53 | 2027-01-27 (2027-03-29) | Doser line parts | PCard | 2027-01-22 | M5 | FT-1T3 | $500-1,000 | $58,000-82,000 |

## Assumptions

- **Order day** 2026-12-14 (a Monday). Everything S1 to FT-1T3 needs is ordered that day (README §3.10). FT-1V's lines (the cube, its pump and feedthroughs, the X-LSM100B, the Ø50.8 window) are ordered when FT-0's O2 log is in, as in `ft_progression.py`'s scenario C, which also puts both Zaber stages on one PO, as parts.csv does (M2 is the X-VSR20A). The doser line on its fixed bridge (M5, #354; about $1,000) is FT-1's planned upgrade, bought later: ordered the second working day after FT-1T3's first bars (a bench day proves the line tube first), in its own box, with no stage bar of its own; it counts in what is bought once it is ordered.
- **Channels.** eBay listings are their own boxes (whether a BYU card may pay eBay is day0/ §4's open question). A box of $3,500 or more at the high price is a PO (BYU's card limit, fast_track.py), which waits 10-14 working days before it goes out (capstone.byu.edu's '10-14 days', as fast_track.py counts them). A vendor over the limit only because several stages' lines add up (McMaster, Thorlabs) orders a stage at a time, a week apart (S1 and S2 on day 0, FT-0 on day 5, FT-1 and FT-1T3 on day 10), as README §3 suggests for McMaster. A stage's order still over the limit (McMaster's FT-0 lines, at the high prices) goes on a PO requested on day 0, or on BYU's McMaster account if it has one (not checked), which would bring it in a week sooner. Everything else goes on a card on day 0.
- **Lines bought for a stage** follow `ft_progression.FIRST_STATE`, with FT-1T3's lines (H2b, H4b, G1b, G2b, G3b, F1t, F1e, MON1b) split out of FT-1's. H2b and G3b add to FT-0's H2 and G3, so only the difference is bought. Quantities are the most any state uses. Options with no quantity (L1b, L2, L5, L9b, M1, M1b, M2b, G1c, MON10) are not ordered.
- **What a box holds up.** A line holds its stage's first task (S1: the optics bench assembled; S2: the box cut and fitted; FT-0: assembled in the box; FT-1: the upgrade; FT-1T3: the bed in; FT-1V: the transfer), except: the laser chain, RTC4, McMaster stock, safety parts, window, enclosure, O2 analyzers, argon, stages, T3 argon, cube and pump hold the tasks `ft_progression.py` already gives them; the beam dump (L9) and the building-water loop (L10w; #493: the chiller L10 until 2026-12-16) hold S2's full-power test; the glovebox (P1) holds FT-0's powder step; monitoring lines hold their stage's milestone, since they are fitted while it commissions.
- **Stages overlap where `ft_progression.py` lets them:** FT-1's upgrade starts once FT-0's O2 log is in and the stages are here, so it runs alongside FT-0's first tracks and hand-spread pads; FT-1's powder layers wait for FT-0's first tracks.
- **Build durations** are `ft_progression.py`'s: shop days from `fab/out/hours.json` at 8 (early) to 5 (late) shop hours a working day, and its assembly and commissioning estimates. Approvals (LSO, EHS) and the laser's circuit start on day 0, as there.
- **Working days:** weekends, Dec 24-25, Dec 31-Jan 1 and Jan 18 (MLK Day) are off for vendors, carriers and BYU alike. Zaber says its lead times 'may be longer than advertised until Jan 4, 2027'; the late case's 5-day lead is the only allowance for that.
- **Early and late:** each date is the early case (low lead and transit, 8 shop hours a day); the late case (high ends, 5 shop hours a day) is in brackets.

### Lead time and transit by vendor (working days)

| Vendor | From | Lead | Transit | Basis |
|---|---|---|---|---|
| 80/20 Inc. | Columbia City IN | 2-5 | 3-4 | cut-to-length extrusion (estimate) |
| Adafruit | New York NY | 0-1 | 2-4 | in stock (estimate) |
| Alpha Omega | US | 3-8 | 2-3 | not read (estimate) |
| AutomationDirect | Cumming GA | 0-1 | 2-4 | in stock (estimate) |
| Building-loop parts | US | 0-10 | 1-3 | cooling/parts-loop.csv, several vendors (#493: L10w replaces the chiller L10): in stock but the Burkert 6213 solenoid, 'Ships in 10d' (Tameson, 2026-12-16); the ASCO 8210G002 is the in-stock fallback |
| Cleatech | Orange CA | 10-20 | 3-5 | glovebox, built to order: not read (estimate); freight |
| Digi-Key | Thief River Falls MN | 0-1 | 2-4 | in stock (parts.csv reads); ground |
| Digi-Key (backorder) | Thief River Falls MN | 0-1 | 2-4 | MON1's SC1220 ships when Digi-Key's restock is in (2026-12-28) |
| Digi-Key Marketplace | US | 5-7 | 2-4 | C5's Antaira SDR-240-24: 'ships in about 5 days from the marketplace seller' |
| Digilent | Pullman WA | 0-1 | 2-3 | 'in stock' (MCC 134) |
| Doser line parts | US | 1-3 | 2-5 | M5, #354: a hobby lead-screw slide, two NEMA 11s and a driver, a load cell and NAU7802 from stock sellers; the printed tube and the milled post, cradle and hangers are made in-house (estimate) |
| EKSMA Optics | Vilnius, Lithuania | 10-20 | 3-6 | 990-0820 'Out of stock' (parts.csv L9): restock time not stated (estimate) |
| Edmund Optics | Barrington NJ | 0-2 | 2-3 | #29-606's stock not read (US site blocked); fast_track.py's 2-5 days |
| Global Industrial | US | 1-5 | 2-5 | 'Ships within 1 Business Day' (S15) and 'Ships in 5 Business Days' (S17's wires); ground: estimate |
| Global Test Supply | US | 3-7 | 2-3 | Dwyer RMC-104 '1 to 2 Weeks' (2026-12-09); fast_track.py's 5-10 days for the 86 L/min argon |
| Ideal Vacuum | Albuquerque NM | 0-1 | 1-2 | frame and plates 'Available now' (2026-11-25); LTL (fast_track.py: PO + LTL) |
| JMAC Supply | US | 1-5 | 2-5 | no stock text (parts.csv S23): estimate |
| Kele | Memphis TN | 1-5 | 2-4 | OX-6 lead time not read (fast_track.py: O2 analyzers 4-10 days, estimate) |
| Kurt J. Lesker | Jefferson Hills PA | 2-5 | 2-3 | not read (fast_track.py: pump, KF parts, Pirani 2-7 days) |
| Lab PC | BYU | 0-5 | 0-3 | a lab spare (0 days) or a new PC (estimate) |
| Labfacility | UK | 1-2 | 4-8 | patches in stock; international post (estimate) |
| Local gas supplier | Provo UT | 1-3 | 1-2 | cylinder rental and delivery (fast_track.py's 2-5 days, estimate) |
| LulzBot | Fargo ND | 0-1 | 2-3 | 'add to cart' (2026-12-09) |
| Machine Vision Direct | US | 1-2 | 2-4 | store data: available (estimate) |
| McMaster | Elmhurst IL / LA | 0-0 | 1-2 | McMaster: most orders arrive same or next day (fast_track.py) |
| McMaster (dust vacuum) | Elmhurst IL / LA | 0-0 | 1-2 | McMaster: most orders arrive same or next day (fast_track.py) |
| OSH Cut (fixturing plates) | Spanish Fork UT | 3-4 | 0-0 | OSH Cut Standard ships Thu Dec 17 for a Monday order (lean/oshcut/lean_carts.csv), 3-4 business days; picked up in Spanish Fork on the ship day (no transit) |
| PartsSource | US | 1-5 | 2-5 | no stock text read: estimate |
| Pico Technology | Texas | 0-1 | 2-3 | 'In stock. Available for despatch. Shipped from Texas' |
| Safety Emporium | US | 1-5 | 2-5 | Met-L-X '1-3 business days'; the dustpan 'Usually Ships in 5 Business Days' (parts.csv S19) |
| Safety sign seller | US | 1-3 | 2-5 | not chosen (parts.csv S25): estimate |
| SendCutSend | Reno NV | 3-5 | 2-3 | laser-cut and bent sheet (estimate) |
| Solutions Direct | US distributor | 1-3 | 2-5 | Saginaw box: distributor stock, ground (fast_track.py's 3-8 days, estimate) |
| Speedy Metals | Wisconsin | 1-2 | 2-4 | 'ships in 1-2 business days' (FAQ, 2026-12-09) |
| TRC Electronics | US | 0-1 | 2-4 | '143 in stock, ready to ship' (HRP-600-24, 2026-12-09) |
| Tameson | Europe | 2-2 | 3-6 | 'Ships in 2d' (M1e); international courier (estimate) |
| Thorlabs | Newton NJ | 0-1 | 2-4 | 'Available Today' (parts.csv reads, 2026-12-10); ground |
| Uline | US | 0-1 | 1-3 | 'ships today' (parts.csv S12-S16, S21-S28, read 2026-12-12); ground: estimate |
| Wire-EDM shop | local | 5-15 | 0-1 | not quoted: the schedule's 1-3 weeks (day0/ §4, fast_track.py) |
| Woodcraft | Utah | 0-1 | 0-2 | a stocked pack (parts.csv B8 on #409's branch): estimate |
| Zaber | Vancouver BC | 1-5 | 1-3 | 'Lead Time: 1-5 Days' (2026-12-09; 'may be longer than advertised until Jan 4, 2027'); courier and customs |
| eBay: AE sensor | China | 1-2 | 6-11 | listing: PXR15 'Dec 21-31' when read 2026-12-09 (7-13 working days) |
| eBay: O2 analyzer | US | 1-1 | 1-5 | listing: delivery 'Tue, Dec 1 - Mon, Dec 7' when read 2026-11-27 (2-6 working days) |
| eBay: RTC4 card | Sacramento CA | 1-2 | 2-5 | listing: delivery 'Wed, Dec 2 - Tue, Dec 8' when read Fri 2026-11-27 (3-7 working days) |
| eBay: f-theta lens | US | 0-1 | 1-3 | listing: 'ships today', delivery 1-4 working days after the read (2026-11-27) |
| eBay: laser (LTL) | El Paso TX | 1-2 | 2-6 | seller's handling, then LTL freight (a 100 lb crate); fast_track.py's 3-8 days for the used optics chain |
| eBay: scan head | Leander TX | 1-2 | 2-3 | listing: UPS Ground (2026-12-10) |

### Watch items the mock turns up

- **The beam dump (L9) gates S2's full-power test:** EKSMA's 990-0820 read 'Out of stock', and its restock time is an estimate here. An in-stock dump would take S2's finish back to its other gates.
- **The layer camera (MON1):** Digi-Key showed SC1220 at 0 with 90 due on 2026-12-28; another seller or the HQ camera from the lab's stock avoids the wait.
- **S5's D4DS-K1 key:** Digi-Key showed no stock figure and a 15-week manufacturer lead time; the mock assumes it ships with the rest of the Digi-Key box. Check on day 0.
- **L1, the laser:** its listing ended on 2026-12-06. The mock assumes an equal unit is bought on day 0; until then S1 has no laser.
- **The shop over the winter break:** if BYU's shop closes between semesters, every shop-gated task after S1 slips by the days it is closed.
