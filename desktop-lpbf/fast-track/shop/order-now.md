# Order list for the winter break: order now, order soon, wait

<!-- BEGIN budget-35k -->
## Under the $35,000 cap (issue 544)

**Re-marked Thu Dec 17 for Sterling's $35,000 hardware budget (labor excluded).** Every row keeps its line below, and
the table here says whether it's still bought, bought in part, substituted, already in the lab, or waits for a later
budget. The plan and its reasons are in [`../budget-35k/README.md`](../budget-35k/README.md); costs here are the BOM's
order rows ([`../bom-full/order-rows.csv`](../bom-full/order-rows.csv)), so they include packs and spares and can differ
a little from the single prices in the sections below. Prose rounds to the nearest $500.

- **New order-now total: about $15,500** (the Dec 16 list said about $21,500).
  Order soon: about $12,500 (was about $20,500). Wait: about
  $3,000 (was about $22,500).
- **Also bought now, outside these rows:** about $3,000 of made pieces bought outside
  (sections 5 and 5b) and build consumables.
- **All of it: $34,007 of hardware, $34,957 with known shipping and the tax on card and
  eBay buys, against $35,000.** The rest of FT-1's hardware, $32,367, waits for a later budget.
- **Thursday morning changes** (section 0):
  - **Don't send the Zaber requisition.** The recoater is the used X-LSM150A on eBay (257294464067, $999 + $199
    shipping + an import fee; last unit, 30-day returns): buy it first. Zaber's 48 V supply and X-USBDC (C5, M1e) are
    still needed for it. The piston is the BYU-built screw stage (issue 435): its parts are on the card (Amazon,
    StepperOnline) and through ME Orders (AutomationDirect, Digi-Key). The X-VSR20A and X-LSM150B-E03 wait.
  - **Still order now:** the five used one-offs (L1, L3, L4, L5b, G5). Their backups (section 1a, about $5,500) are
    not under the cap.
  - **Don't order now; these wait** (the table says until when): MON1, MON2, MON4 from "now"; C3b, C7, G2d, G4b, G5b, G5c, G6, G6b, MON6, MON8, MON8b, S23 from
    "soon". Most are the in-situ monitoring.
  - **Already in the lab, don't order:** P4, P5, P6, S13, S14, S20, S3. Each has a check first (the Nilfisk's nameplate and Nilfisk's
    written OK for AlSi10Mg; the Amerex B570 on the wall within 75 ft; the operators' fit tests). In S21, buy
    only what the lab doesn't have (S21: six steel cans, McMaster 4084T66 in place of Uline's carton of 34, and not the
    cabinet).
  - **Substituted:** F1e, G10b, L10w, M1d, M2, P1: see the table.
  - **The T3 bed (three sub-size E8 bars) is in the now build, with the Ø40 bed** ([`../budget-35k/t3.md`](../budget-35k/t3.md),
    Sterling's question of 07:52 UTC). It adds about $800 to the now list ($776, with G2b waiting):
    - **Order now:** G1b and G10c (the 86 L/min regulator, the RMC-104 flowmeter and its hose) in place of FT-0's G1
      and G10d. They serve both beds, for about $25 more. And G3b, the box's gas line, moves up from "wait": its argon
      main valve (G-01), feed and exhaust bulkheads, tee, reducers and check valve are FT-0's purge path on Jan 12,
      not only the T3 bed's.
    - **Order soon:** F1t (the T3 pieces' stock and hardware, for BYU's January shop time) and F1e, which is now
      Xometry's whole MK-24-S block with the bore (A22, $256.99 on quote Q23-3973-3309 of Dec 12; re-quote before
      ordering) in place of an outside shop's wire EDM ($800). Order it through ME Orders by Fri Dec 18, or on the
      card by Jan 4. The T3 hopper set (MK-28, $58.64) joins the outside pieces.
    - **Later:** G2b (the two-cylinder header) and G2's second cylinder ($680), the build powder's matching cut
      (issue 495). FT-1's one cylinder is already a third in CB 154, pending EHS, so a second on a manifold waits for
      the College industrial hygienist (issue 190, Oct 8: at most two cylinders in the booth, not manifolded). Until
      then a T3 build changes cylinders partway. If the Nilfisk check fails, the T3 lines move to later and the now
      build is the Ø40 bed alone (variant (c) in t3.md, now about $34,000).
  - **Bulk hookup wire** in C6 and H2b comes from PSC stock (the pull list is in the budget README).
  - **Interlock parts:** the Omron G9SE-201 safety relay stays on the Digi-Key order: Digi-Key's API shows 215 in
    stock (Sterling's follow-up, ~06:30 UTC; the 17 weeks is the maker's lead). Master Electronics /
    Onlinecomponents.com has 30 at $217.00 if the lower price matters. The IDEC FB3W-413Z control box has none at
    Digi-Key (27 weeks): buy it from RS, formerly Allied (17 in stock, $54.61, Findchips, Dec 17 06:12 UTC), or
    another in-stock 4-hole 22 mm box. Confirm RS's count at checkout: its page refused the rig.
  - **Low stock:** the Omega CN708 limit controller (H2b) has only 6 at Digi-Key (12 weeks after that), so order it
    in the first Digi-Key batch.
  - **BYU-built options** (Sterling's follow-up of 06:35 UTC): nothing on this list changes. The workbench, the beam
    dump and both boxes stay bought. The glovebox, the cylinder stand and the lights get built later, and the copper
    cone dump is the fallback if EKSMA gives no ship date by Dec 22 (the budget README's BYU-built table).
  - **Chiller (L10, wait):** Cloudray lists the S&A (TEYU) CW-6000DN, 110 V 60 Hz, at $999 but says to ask before
    buying (not in stock); with about $200 of freight estimated, it carries about $1,000 of the wait total.

| group | rows | before (order rows) | under the cap, bought now |
|---|---:|---:|---:|
| now | 23 | $22,766 | $14,987 |
| soon | 67 | $22,161 | $12,251 |
| wait | 21 | $23,955 | $2,963 |
| dropped | 1 | $0 | $0 |
| **total** | **112** | **$68,882** | **$30,201** |

| id | item | Dec 16 group | under the cap | now | later | when |
|---|---|---|---|---:|---:|---|
| C5 | Power supplies | now | buy now | $252 | $0 |  |
| E1 | 304 stainless NEMA 4X box, 16 x 12 x 8 in, 0.075 in, quarter | now | buy now | $722 | $0 |  |
| G10b | Gas-cylinder process stand, 2 cylinders, 11-gauge steel, con | now | substitute now: Unistrut P1000 strut channel, 10 ft, cut into tw; this row later | $82 | $522 | if EHS wants the two cylinders on a stand rather than in S22's wall brackets |
| G1b | Argon regulator and flowmeter for 86 L/min | now | buy now | $362 | $0 |  |
| G5 | Trace O2 analyzer | now | buy now | $650 | $0 |  |
| H2 | Heater control | now | not ordered for FT-1: FT-0's heater supply; FT-1 uses H2b | $0 | $0 |  |
| H2b | Heater control for FT-1 and FT-1V | now | buy now (bulk wire from PSC stock) | $1,297 | $0 |  |
| H5 | Second heater zone (plate and well block controlled apart) | now | not ordered for FT-1: counted in H2b's rows (the second zone's controller, SSR and heat sink) | $0 | $0 |  |
| L1 | 400 W single-mode CW fiber laser, 1070 nm | now | buy now | $2,400 | $0 |  |
| L3 | 2-axis scan head, 25 mm aperture, 1064 nm, rated to 1500 W,  | now | buy now | $1,286 | $0 |  |
| L4 | f-theta lens, f = 254 mm, 1064 nm | now | buy now | $540 | $0 |  |
| L5b | Scan controller card, RTC4 PCIe (drives XY2-100 heads native | now | buy now | $400 | $0 |  |
| L8b | Chamber window for the box | now | buy now | $1,150 | $0 |  |
| L9 | Calorimetric power check | now | buy now | $822 | $0 |  |
| M1d | Recoater stage | now | substitute now: Used Zaber X-LSM150A linear stage, 152.4 mm, bui; eBay 257294464067; this row later | $1,332 | $3,004 | upgrade (encoder, 104 mm/s) |
| M1e | Recoater chain cabling | now | buy now | $61 | $0 |  |
| M2 | Piston stage | now | substitute now: BYU-built piston; this row later | $348 | $3,025 | upgrade only: the screw piston carries both beds (about 294 N usable against the T3 bed's 61.8 N with two O-rings) |
| MON1 | Layer camera | now | later | $0 | $819 | after first coupons |
| MON2 | Raking lights (2, from -x at 15 deg and -y at 30 deg) | now | later | $0 | $1,428 | after first coupons |
| MON4 | Coaxial photodiode | now | later | $0 | $1,872 | after first coupons |
| S1 | Safety relay (Omron G9SE-201), interlock station (IDEC box,  | now | buy now | $976 | $0 |  |
| S17 | Grounding and bonding | now | buy now | $222 | $0 |  |
| S19 | Powder spill kit | now | buy now | $796 | $0 |  |
| B1 | Workbench | soon | buy now | $769 | $0 |  |
| B10 | Base-frame knee braces | soon | buy now | $272 | $0 |  |
| B2 | Front-post foot plates | soon | buy now | $74 | $0 |  |
| B3 | Base-frame hold-downs | soon | buy now | $5 | $0 |  |
| B4 | Laser chocks | soon | buy now | $32 | $0 |  |
| B5 | Fiber mast base and wall tie | soon | buy now | $222 | $0 |  |
| B6 | Argon stand anchoring | soon | buy now | $92 | $0 |  |
| B7 | Bench floor anchors | soon | buy now | $29 | $0 |  |
| B8 | Threaded inserts for the maple top | soon | buy now | $32 | $0 |  |
| B9 | Cabinet stand and table base plates | soon | buy now | $45 | $0 |  |
| C2 | Raspberry Pi 5, SD card, Winford DIN plate and a DIN 5 V sup | soon | buy now | $192 | $0 |  |
| C3 | Pi I/O node | soon | buy now | $691 | $0 |  |
| C3b | MCC 118 analog HAT (8 inputs, +/-10 V, 12-bit) for the cylin | soon | later | $0 | $102 | with G2d |
| C4 | K3, K4 | soon | buy now | $200 | $0 |  |
| C6 | Control cabinet | soon | buy now (bulk wire from PSC stock) | $2,351 | $0 |  |
| C6b | Cabinet fixes (#408) | soon | buy now | $3 | $0 |  |
| C7 | Thermocouple extensions | soon | later | $0 | $53 | after first coupons |
| E4 | Scan-head frame, 80/20 | soon | buy now | $448 | $0 |  |
| E6 | Door hold-down and relief | soon | buy now | $138 | $0 |  |
| E7 | 120 mm box fan | soon | buy now | $79 | $0 |  |
| E8 | Dump water-line glands | soon | buy now | $24 | $0 |  |
| F1 | 6061 deck plate, well block, plates, rod tube, seals, fasten | soon | buy now, trimmed (rest later) | $1,083 | $650 | after first coupons |
| G1 | Argon regulator / flowmeter (0-70 scfh) | soon | not ordered for FT-1: G1b (the 86 L/min regulator and RMC-104 flowmeter) serves the Ø40 bed too, so FT-0's 27 L/min line isn't bought again for FT-1 (t3.md) | $0 | $0 |  |
| G10 | Gas panel hardware | soon | buy now | $344 | $0 |  |
| G10c | FT-1's supply hose and the RMC-104's inlet adapters | soon | buy now | $35 | $0 |  |
| G10d | FT-0's and FT-1V's panel inlet adapter | soon | not ordered for FT-1: G10c (the RMC-104's hose and CGA 022 adapter) replaces it (t3.md) | $0 | $0 |  |
| G2 | Argon cylinder rental and first fill (UHP, size 300) | soon | buy now, trimmed (rest later) | $200 | $200 | with G2b's header |
| G2d | Cylinder pressure transducers, one a cylinder at the changeo | soon | later | $0 | $381 | after first coupons |
| G3 | Solenoid valve, bulkheads, 1/4 in. tube and fittings, slot n | soon | buy now | $83 | $0 |  |
| G4 | Exhaust HEPA housing and element | soon | buy now | $179 | $0 |  |
| G4b | HEPA pressure-drop transmitter with LCD across the exhaust H | soon | later | $0 | $300 | after first coupons |
| G5b | Certified span gas for the trace O2 analyzer | soon | later | $0 | $531 | before G5's first scheduled span check, 2-3 months after it arrives (the analyzer's manual) |
| G5c | Spare trace O2 cell for the Alpha Omega Series 3000 | soon | later | $0 | $572 | when the span checks show a weak cell (return G5 within its 30 days if the cell is dead on arrival) |
| G6 | Percent-range O2 transmitter on the exhaust (4-20 mA) | soon | later | $0 | $569 | after first coupons |
| G6b | Box pressure transmitter with LCD, bidirectional +/-15 in. w | soon | later | $0 | $255 | after first coupons |
| G7 | 3 x 24 VDC NC solenoid valves (argon low flow in dwells, slo | soon | buy now | $660 | $0 |  |
| G9 | Purge diffuser low on one wall and a vent with a ball valve  | soon | buy now | $237 | $0 |  |
| H1 | Cartridge heaters, 24 V 50 W, Ø6 x 20 mm (Ø40 bed | soon | buy now | $300 | $0 |  |
| H2c | LRS-350-24 shelf (#408) | soon | not ordered for FT-1: FT-0's shelf for H2 | $0 | $0 |  |
| H3 | Thermocouples (type K, 3), IP68 cable glands (6), high-tempe | soon | buy now | $186 | $0 |  |
| H4 | Thermal break and wiper | soon | buy now | $72 | $0 |  |
| L11 | Water-flow switch for the scan head's aperture cooling (COOL | soon | buy now | $60 | $0 |  |
| L12 | Process fiber supports | soon | buy now | $157 | $0 |  |
| L6 | +-15 V supply for the scan head | soon | buy now | $142 | $0 |  |
| L7 | XY2-100 cable, RTC4 laser-connector breakout and DB25 cable  | soon | buy now | $151 | $0 |  |
| M4 | FT-0 spreader bar | soon | not ordered for FT-1: FT-0's spreader bar | $0 | $0 |  |
| MON6 | Extra thermocouples | soon | later | $0 | $236 | after first coupons |
| MON8 | Digitizer | soon | later | $0 | $2,999 | after first coupons |
| MON8b | PicoScope USB 3.0 cable | soon | later | $0 | $58 | after first coupons |
| P4 | Milligram balance for weighing out each build's powder and f | soon | already in the lab | $0 | $0 | if the lab's balance doesn't read 0.01 g with 200 g on it |
| P5 | Sieve for recovered powder | soon | already in the lab | $0 | $0 | if the lab's 63 µm sieve isn't stainless, or can't be kept for AlSi10Mg |
| S10 | NOTICE sign (ANSI Z535, 10 x 14 in.) at the strip doors | soon | buy now | $30 | $0 |  |
| S11 | Posted procedures and authorized-user list | soon | buy now | $43 | $0 |  |
| S13 | Half-facepiece respirator, 3M 6502QL (medium; size at the fi | soon | already in the lab | $0 | $0 | if an LPBF operator isn't one of the two fit-tested on the lab's masks |
| S14 | P100 particulate filters, 3M 2091, 2 per pack | soon | already in the lab | $0 | $0 | with S13 |
| S15 | Flame-resistant lab coat, Bulwark KNL2 (Nomex IIIA, NFPA 211 | soon | buy now | $260 | $0 |  |
| S16 | Nitrile gloves, powder-free, 6 mil, blue (carton) | soon | buy now | $34 | $0 |  |
| S18 | Non-sparking powder tools | soon | buy now | $387 | $0 |  |
| S2 | Laser safety glasses, Universal frame (fits over prescriptio | soon | buy now | $652 | $0 |  |
| S21 | Sealed powder storage | soon | buy now, trimmed (part in the lab) + Steel paint cans with lids, 1 gal, tin-plated (u | $52 | $0 | if EHS asks for a cabinet of the machine's own |
| S22 | Argon cylinder restraint | soon | buy now | $134 | $0 |  |
| S23 | O2 monitor bump-test kit | soon | later | $0 | $670 | before the room O2 monitor's first scheduled bump test (within the first month) |
| S24 | Heat | soon | buy now | $56 | $0 |  |
| S25 | Laser warning labels for the machine | soon | buy now | $40 | $0 |  |
| S26 | Lockout/tagout | soon | buy now | $255 | $0 |  |
| S5 | Direct-opening tongue switches, 2NC/1NO, with operation keys | soon | buy now | $242 | $0 |  |
| S6 | Bimetal NC temperature switches, ~75 C (4) | soon | buy now | $33 | $0 |  |
| C1 | PC with a free PCIe slot (Windows) for the RTC4 | wait | later | $0 | $415 | only if the XY2-100 controller misses its Jan 12 bench gate: the refurbished OptiPlex 7060 (Reebelo, $414.99, read Dec 17 06:14 UTC) or CAEDM's PC at $0 with local admin and paused updates |
| F1e | Wire EDM of the T3 block's 112.2 x 51.2 mm R5 bore and its 5 | wait | substitute now: T3 well block MK-24-S from Xometry, 6061, bore 1; this row dropped | $257 | $0 | never, if Xometry's re-quote holds with the bore; otherwise BYU's own wire EDM (PF Manufacturing Shop, CTB 108, or the MFGEN lab, CTB 101), then an outside shop's quote |
| F1t | FT-1T3 stock | wait | buy now | $187 | $0 |  |
| G2b | Second size-300 argon cylinder (rental and fill) and a two-c | wait | later | $0 | $480 | the day EHS allows a second FT-1 cylinder on a manifold (FT-1's first is already a third cylinder in CB 154, pending EHS) |
| G2c | Automatic changeover for two size-300 argon cylinders (semi- | wait | later | $0 | $1,974 | with G2b, and only if EHS allows two FT-1 cylinders on a manifold |
| G3b | FT-1T3's gas plumbing | wait | buy now | $1,289 | $0 |  |
| G8 | Sample pump for the trace analyzer, if the box's +5-10 mbar  | wait | later | $0 | $791 | at commissioning, only if the box can't push the trace analyzer's sample |
| H4b | Four more ceramic standoffs under the T3 block | wait | not ordered for FT-1: covered by H4's rod: one 5/16 x 6 in. Macor rod makes both blocks' standoffs (bom-full B0181) | $0 | $0 |  |
| L10w | Building chilled-water loop in place of L10 for a water-cool | wait | substitute now (see the added lines); this row later | $0 | $3,472 | if Facilities approves the tie-in and a later budget pays for it |
| M3 | Moving hopper and blade | wait | buy now | $151 | $0 |  |
| MON1b | 8 mm C-mount lens for the layer camera on FT-1's 112 x 51 pl | wait | later | $0 | $176 | after first coupons |
| MON5 | Acoustic emission | wait | later | $0 | $1,015 | after first coupons |
| P1 | Inert glovebox for powder loading (if the lab has none free) | wait | substitute now: Glove bag, two hands, zipper lock, 39 x 48 x 15 ; this row later | $130 | $2,730 | next budget (if EHS or the first loads call for a glovebox) |
| P2 | Build powder for the first builds | wait | buy now | $930 | $0 |  |
| P3 | Vacuum drying oven for the powder (25 L, to 200 C, KF25 port | wait | later | $0 | $2,598 | before reused powder is loaded, or if the first coupons show hydrogen porosity |
| P6 | Glass-bead blast cabinet for the substrate discs and plates  | wait | already in the lab | $0 | $0 | if neither 117 EB nor the PSC has a glass-bead cabinet free for aluminum |
| S20 | Vacuum listed for combustible metal dust (Class II Div 1 Gro | wait | already in the lab | $0 | $0 | if the lab's Nilfisk fails either check, buy S20 (McMaster 5572N116, $3,189.78 read Dec 17) |
| S27 | First aid | wait | later | $0 | $211 | if EHS asks |
| S28 | Eyewash | wait | later | $0 | $250 | if EHS asks |
| S3 | Class D extinguisher | wait | already in the lab | $0 | $0 | never (unless EHS wants a second unit at the bench) |
| S4 | Room O2-deficiency monitor | wait | buy now | $554 | $0 |  |
| L10 | Recirculating chiller for the water-cooled YLR-400-SM (L1) a | dropped | back in, as the substitute for L10w | $1,199 | $0 |  |
<!-- END budget-35k -->

Issue 455, from Sterling's follow-ups of 2026-12-16 and his comment of 2026-12-17 00:22 UTC, which adds BYU's own
ordering lag to every date. The rows were read live on Wed Dec 16, 2026, between 22:00 and 23:05 UTC (3:00-4:05 pm
Mountain), through a lab Pi on BYU's network, and each read was checked by hand against the page. Some rows were read
only in part; section 9 lists them. The critical-path pages that could be read without the Pi were read again at
00:56-02:07 UTC on Dec 17 (5:56-7:07 pm Mountain on Wed Dec 16): 52 lines of
32 rows. No lead time read on Dec 16 changed, but C3's opto input board, read for the first time, ships in
6-10 days (section 9). The rows that blocked the runner then were read through the lab Pi at 03:14-04:48 UTC
(8:14-9:48 pm Mountain on Wed Dec 16): 36 lines of L1, L3, L4, L5b, G5, B1, C1, G2c, G2d, G4b, G5b, G5c, P2, P3, P4, P5, P6, STOCK. **Every first
choice is still listed, at Dec 16's price and delivery**; McMaster refused the Pi, so its Dec 16 reads stand (section 9).
**Nothing has been ordered. ME Orders and approvals are Sterling's.** The tables give each page's own price; the prose
rounds anything over $1,000 to the nearest $500.

- Files: [`out/order-now.csv`](out/order-now.csv) has one line per `parts.csv` row, with its route, approve-by,
  placement and in-hand dates. [`out/live-reads-2026-12-16.csv`](out/live-reads-2026-12-16.csv) has every page read,
  with the quote, price, lead time and read time, and
  [`out/live-reads-2026-12-17.csv`](out/live-reads-2026-12-17.csv) the critical-path lines read again on Dec 17, and
  [`out/live-reads-2026-12-17-pi.csv`](out/live-reads-2026-12-17-pi.csv) the one-offs, B1 and C1 read through the Pi.
  [`order_list.py`](order_list.py) writes the order CSV and this file;
  [`byu_orders.py`](byu_orders.py) holds the ordering lag.
- The need dates come from the break schedule, [`break-plan.md`](break-plan.md).
- **How to read the dates:**
  - "via" is the route: ME Orders, a quote or PO, or Sterling's card.
  - "Placed" is the day the ME office places the order. The vendor's clock starts then, not at approval.
  - "bd" means business days from that day to delivery at BYU.
  - "In hand" is at 350 EB, for an approval on Thu Dec 17, from the low to the high end of the vendor's lead. The date
    in brackets is the in-hand date if 350 EB takes in no packages from Dec 19 to Jan 3.
  - "Approve by" is the last day Sterling can approve the row and still have it by the day the schedule first needs it.

## Short answer

- **BYU's ordering lag moves every date** ([`byu_orders.py`](byu_orders.py), section 9).
  - Sterling approves on Thu Dec 17, and the ME office places most orders on Fri Dec 18. The vendor's clock starts
    then.
  - In-stock orders from US vendors are in hand Mon Dec 21 - Mon Dec 28, if 350 EB takes in packages over the
    break. If it doesn't, they are in hand on Mon Jan 4.
  - Anything approved after Fri Dec 18 may not be placed until Mon Jan 4, when the office also has the break's queue.
    **So approve every row in sections 1 and 2 on Thursday**, including those whose approve-by date is later.
- **Thursday morning, in this order** (section 0):
  1. Send the ME office one line about its break staffing and Thursday's and Friday's order cut-off.
  2. Start the slowest orders to place: the quotes, requisitions and POs. The Zaber requisition (M1d, M2 and C5's 48 V
     supply, about $6,000) reaches Zaber about Thu Jan 14 (Mon Dec 28 at best). The stages
     are then in hand about Wed Jan 20 - Fri Jan 29, after FT-1's Jan 11, so FT-1 waits for them.
  3. Use the card where it helps (section 0a):
     - SendCutSend's CNC pieces, by 1 pm Mountain;
     - the used one-offs;
     - 101 CTB's stock, only if that session happens.

     Xometry's six pieces don't need the card any more: the Dec 17 re-quote (Q45-2968-7519) has each one's cheapest
     tier in time through the office too, at the same price (section 0a).
  4. Approve everything else through ME Orders: 82 rows, about $30,500.
- **What moved since the Dec 16 list,** which counted each lead time from approval:
  - **In-stock US orders:** in hand Mon Dec 21 to Mon Dec 28, where the Dec 16 list had Fri Dec 18 to Wed Dec 23.
  - **SendCutSend's CNC pieces:** in hand Wed Dec 23 through ME Orders (Mon Dec 28 if the office misses Friday's
    cut-off), or Tue Dec 22 on the card.
  - **The 80/20 lengths:** in hand Tue Dec 29 - Thu Jan 7.
  - **The laser (L1):** in hand Mon Dec 28 - Tue Jan 5. It is 100 lb on LTL freight, so it goes to BYU's
    freight dock at the ELLB (2350 N Freedom Blvd) first.
  - **The Zaber stages:** in hand about Wed Jan 20 - Fri Jan 29, or about Fri Feb 5 if the
    requisition takes 3 weeks to reach Zaber.
  - **Approve-by dates:** the dates after Thursday (Wed Dec 30, Mon Jan 4) assume the office
    places orders again from Jan 4. Approving on Thursday costs nothing and removes that risk.
- **Order now: 23 rows, about $21,500.**
  - The five used one-offs (L1, L3, L4, L5b, G5), about $5,000 in all. All five were still listed on Dec 16. None could be
    read again on Dec 17 without the Pi, so check each one is still for sale as you pay.
    The execution plan (section 1.4) also buys a backup of each on day 0, which costs about $5,500 more (section 1a).
  - The eight rows flagged on Dec 11-13 (MON1, L9, S19, G1b, L8b, M1d, M2, S17).
  - Ten rows the Dec 16 reads added: C5, E1, H2, H2b, H5, M1e, MON2, G10b, S1 and MON4 (section 1 says why).
- **Order soon: 67 rows, about $20,500,** each by the date in section 2:
  - **Thu Dec 17:** B1, B10, B2, B3, B4, B5, B7, B8, B9, C6, E4, L11, L12, L6, L7, S2, C2, C3, C4, C6b, E8, MON6, S10, S11, S25, S26, S5, S6, B6, C7, E6, G1, G10, G10d, G2, G3, G4b, G5b, G6, G6b, G7, G9, H1, H2c, H3, M4, MON8, MON8b, P4, P5, S13, S14, S15, S16, S18, S21, S22, S23, S24, G10c, G2d
  - **Wed Dec 30:** G5c
  - **Mon Jan 4:** F1, G4, H4, C3b, E7
- **Wait: 21 rows, about $22,500,** each on one decision (section 3). The biggest
  decisions are Facilities' answers on the chilled-water tie-in (L10w, about $3,500 of parts) and the T3 bed. When
  they're made after Fri Dec 18, the card is the only way to place them before Jan 4.
- **Dropped:** L10, the chiller. The laser is cooled from the building's chilled water, so L10w replaces it.
- **Outside-cut pieces:** $803.45 at OSH Cut and SendCutSend for the S1-to-FT-1 pieces, approved Dec 17
  (section 5). Another $150.19 waits on the feed-piston study (issue 422), MON5 and the T3 bed.
- **CNC pieces bought outside, since the shops are closed Dec 18 - Jan 5** (section 5b):
  - MK-09c, MK-09g from SendCutSend ($627.36): in hand Dec 23 if the office places it by 12:00 PM PT (1 pm Mountain) Friday, or Tue Dec 22 on the card by 1 pm Mountain Thursday.
  - MK-02a, MK-02b, MK-04, MK-05, MK-07, MK-03 from Xometry, quote Q45-2968-7519 (Dec 17): about $1,500 on the cheapest tier, economy (made outside the US), in hand about Jan 5 through the office or a day sooner on the card, at the same price. Set MK-05's quantity to 10 on the quote before checkout.
  - The shop keeps MK-22b, MK-10a, MK-10c, MK-06a, MK-03s, MK-19b, MK-21a, MK-15c for January.
- **Can't be in hand by Wed Jan 6, even if approved on Dec 17:**
  - **B10** (80/20 knee braces): in hand about Thu Jan 7 at the high end of the lead, against S1's Mon Dec 28.
  - **B2** (the front-post foot plates): in hand about Thu Jan 7 at the high end of the lead, against S1's Mon Dec 28.
  - **B5** (the fiber mast base): in hand about Thu Jan 7 at the high end of the lead, against S1's Mon Dec 28.
  - **B9** (the cabinet stand's base plates): in hand about Thu Jan 7 at the high end of the lead, against S1's Mon Dec 28.
  - **E4** (the scan-head frame's 80/20): in hand about Thu Jan 7 at the high end of the lead, against S1's Mon Dec 28. 80/20 cuts to length in 2-5 processing days, plus ground shipping. Order it cut only; tap the ends by hand.
  - **L12** (the fiber mast's 80/20): in hand about Thu Jan 7 at the high end of the lead, against S1's Mon Dec 28.
  - **MON4** (the coaxial photodiode): in hand about Fri Jan 29 at the high end of the lead, against S1's Mon Dec 28. The XY mount (ST1XY-S) and SM1T2 ship from Thorlabs' overseas stock, 3-4 weeks, and the photodiode (PDA36A2) is on lead time with no date shown. The rest is in stock. Fit the coaxial branch after S1's checks, and ask Thorlabs for dates.
  - **C3** (Pi I/O node: MCC 134 thermocouple HAT, MCC 128 ana): in hand about Thu Jan 7 at the high end of the lead, against S2's Mon Jan 4. Its 16-channel opto input board (eletechsup 24DIA16) comes from eletechsup's own store, whose banner says 'Ready Stock to Worldwide 6-10 days'. The rest of the row is in stock and comes about Dec 23 (Waveshare's adapter shows no ship time). The cabinet wiring (Jan 5) can go ahead without the board, and S2's interlocks (Jan 11) need it.
  - **C6b** (the cabinet table's 80/20): in hand about Thu Jan 7 at the high end of the lead, against S2's Mon Jan 4.
  - **MON6** (extra thermocouples): in hand about Thu Jan 7 at the high end of the lead, against S2's Mon Jan 4. From the UK (Labfacility), 5-10 business days.
  - **C7** (thermocouple extensions): in hand about Thu Jan 7 at the high end of the lead, against FT-0's Thu Jan 7. From the UK, as MON6.
  - **G10b** (the gas-cylinder process stand): in hand about Tue Mar 30 at the high end of the lead, against FT-0's Thu Jan 7. Justrite says 'Usually ships in 60 business days'. Until it comes, S22's wall brackets (or a plain McMaster stand) hold the cylinders and the gas panel goes on the wall.
  - **G5b** (the O2 analyzer's span gas): in hand about Tue Jan 12 at the high end of the lead, against FT-0's Thu Jan 7. Darley says the GASCO regulator 'Typically ships in 2 weeks'. Ask Darley or another GASCO distributor for one in stock: the cylinder is no use without it.
  - **MON1** (the layer camera): in hand about Mon Jan 11 at the high end of the lead, against FT-0's Thu Jan 7. Digi-Key has 0 and expects 90 on Dec 28. If it hasn't come by FT-0, photograph the tracks off the machine.
  - **MON2** (the raking lights): in hand about Fri Jan 29 at the high end of the lead, against FT-0's Thu Jan 7. The LED (MCWHL7) is on lead time and SM1T2 ships from overseas. If they haven't come by FT-0, a bench lamp can stand in for the raking light.
  - **G1b** (FT-1's argon regulator and flowmeter): in hand about Mon Jan 11 at the high end of the lead, against FT-1's Mon Jan 11. Not late for FT-1 (Jan 11), but it lands after the break.
  - **G2d** (the cylinder pressure transducers): in hand about Fri Jan 8 at the high end of the lead, against FT-1's Mon Jan 11. AutomationDirect shows the transducer 'Backordered', with 45 more by Dec 30. Not late for FT-1 (Jan 11).
  - **M1d** (the recoater stage): in hand about Fri Jan 29 at the high end of the lead, against FT-1's Mon Jan 11. A requisition (with M2 and C5's 48 V supply, about $6,000): Zaber has it about Jan 14, then 3-10 business days with customs. FT-1 waits for it.
  - **M1e** (the recoater chain's cordsets): in hand about Fri Jan 22 at the high end of the lead, against FT-1's Mon Jan 11. One cordset (7000-08101) is out until Jan 18. Ask Digi-Key for another length or maker.
  - **M2** (the piston stage): in hand about Fri Jan 29 at the high end of the lead, against FT-1's Mon Jan 11. As M1d.
  - Rows whose pages showed no lead time, or that have no part chosen yet (B3, L11, E1, S11, S25, G10, G2, G6b, G7, P4, P5, S17, S23), are assumed at 3-10 business days, so in hand Thu Jan 7 at worst. Choose the parts on Thursday and the dates firm up.
  - The 80/20 cut lengths, and the brackets that ship with them, are the slowest of S1's parts. Order them cut only,
    and tap the ends by hand at the bench (no shop until Jan 6). The schedule assembles the bench and frame as the
    parts land.
  - L8b's window (#29-606) and L9's dump (EKSMA): neither page gives a date. Ask both, or buy the in-stock
    alternatives in section 1a.
- **In hand by Jan 6, but after the date the schedule first wants them** (marked late in sections 1 and 2; dates are
  the high end of the lead):
  - S1 (Mon Dec 28): L5b (Tue Dec 29), B8 (Wed Dec 30), B7 (Mon Jan 4), L1 (Tue Jan 5), B1 (Wed Jan 6)
  - S2 (Mon Jan 4): L9 (Wed Jan 6)
  - FT-1 (Mon Jan 11): C5 (Wed Jan 6; the cabinet wiring wants it Tue Jan 5)
- **Paying:**
  - A BYU P-card covers up to $3,500 per transaction. The laser fits on one at about $2,000, plus $300-600 of freight.
  - The Zaber order is about $6,000, over that limit, and BYU Purchasing says a request to raise the limit "will not
    be approved". So it is a requisition (a Workday PO), and over the break that makes the stages the slowest part of
    FT-1: start it on Thursday. It is also past the $5,000 at which Purchasing recommends competitive bids, and Zaber
    may need setting up as a vendor; ask the office about both.
  - Don't split one purchase to fit under the limit: "Do not split a single purchase into multiple transactions to
    bypass spending limits" (BYU Purchasing).
  - eBay (L3, L4, L5b, G5): through ME Orders, "special purchasing requirements will apply" to eBay or a private
    seller (BYU engineering's Capstone office). No BYU rule found bars eBay on the card; ask the office which it
    prefers.

## 0. Thursday morning, Dec 17: in this order

1. **First, send the ME office one line:**

   > Over the winter break, will the ME office place orders and receive packages on Dec 21-23 and Dec 28-30? And what is the latest time on Thu Dec 17 and Fri Dec 18 for an approved order to be placed the same day?

   Until it answers, this list assumes the office places orders on Dec 17-18 and again from Jan 4, and that 350 EB
   takes in packages on Dec 21-23 and Dec 28-30. The bracketed dates in the tables are the in-hand dates if it
   doesn't.
2. **Start the slowest to place: quotes, requisitions and POs.** Each takes 1-3 weeks (5-15 office days) before the
   vendor has the order, and longer over the break. The office's last PO, sent Dec 8, was still going back and forth on
   Dec 16.

| id | item | group | why a quote or PO | price | the vendor has it | in hand | first needed |
|---|---|---|---|---|---|---|---|
| M1d | Recoater stage: 152.4 mm, integrated controller, 104 mm/s, 2 | now | over $3,500 (with M2 and C5's 48 V supply); don't split it | $3,004 | about Thu Jan 14 (Mon Dec 28 at best, Fri Jan 22 if it takes 3 weeks) | Wed Jan 20 - Fri Jan 29 (Feb 5 if the requisition takes 3 weeks) | FT-1, Mon Jan 11 |
| M2 | Piston stage: 20 mm vertical lift, 0.095 um microstep, 100 N | now | as M1d | $3,025 | about Thu Jan 14 (Mon Dec 28 at best, Fri Jan 22 if it takes 3 weeks) | Wed Jan 20 - Fri Jan 29 (Feb 5 if the requisition takes 3 weeks) | FT-1, Mon Jan 11 |
| F1e | Wire EDM of the T3 block's 112.2 x 51.2 mm R5 bore and its 5 | wait | a wire-EDM quote | $350.00 | about Thu Jan 14 (Mon Dec 28 at best, Fri Jan 22 if it takes 3 weeks) | Wed Jan 20 - Fri Jan 29 (Feb 5 if the requisition takes 3 weeks; lead assumed) | FT-1, Mon Jan 11 |

   For the Zaber stages, request Zaber's quote online first thing (the "Buy / Quote" button on each stage's page).
   A requisition needs a written quote anyway, and Zaber's holiday banner says it "will continue to provide accurate
   lead times on RFQs and order confirmations". Zaber is closed Dec 25, Dec 28 and Jan 1, with limited service from
   Dec 24 to Jan 1.

3. **Use Sterling's card where it changes something** (section 0a). The card is the only route that skips the
   office's queue, and it has the same $3,500 per-transaction limit.
4. **Everything else goes through ME Orders today: 82 rows, about $30,500.**
   That is sections 1 and 2, less the quotes above and the card rows in 0a. The office places them Friday (Thursday at
   best).

### 0a. Card candidates

These are the orders on the path to first tracks, compared both ways. In-stock orders through ME Orders come a day
later than on the card, or 3-5 days later across the Christmas weekend. That moves no assembly step much, because the
steps wait for the 80/20, the box or the approvals. The card counts where a cut-off, a one-off, scarce stock or the
office's closure is involved.

| order | rows | price | through ME Orders (placed Fri Dec 18) | on Sterling's card (placed Thu Dec 17) | what the card changes |
|---|---|---:|---|---|---|
| **SendCutSend CNC** | MK-09c, MK-09g | $627.36 | in hand Wed Dec 23 if the office places it by 12:00 PM PT (1 pm Mountain) Friday; Mon Dec 28 after that | in hand Tue Dec 22, if paid by 1 pm Mountain Thursday | 1 day sooner, or 6 if the office misses Friday's cut-off. The S1 frame's brackets and gussets: bench work over the break |
| **Xometry CNC** (quote Q45-2968-7519, Dec 17) | MK-02a, MK-02b, MK-04, MK-05, MK-07, MK-03 | $1,335 | the cheapest tiers still in time: $1,335, in hand Tue Jan 5 | the cheapest tiers in time: $1,335, in hand Mon Jan 4 | A day sooner, at the same price: each piece's cheapest tier (economy, made outside the US; customs not counted) is in time either way. The quote is in Sterling's Xometry account with every callout set; set MK-05's quantity to 10 before checkout (the quote ended at 1) |
| **101 CTB's stock and tooling** (only if TJ opens it on Mon Dec 21) | MK-06a's 304 tube, MK-10a's 6061 tube, and the tools [break-plan.md](break-plan.md#101-ctb-on-mon-dec-21-if-the-favor-session-happens) lists | the tubes are under $100 at McMaster | placed Friday: McMaster delivers Mon Dec 21 at the earliest, after a 7:30 am start | in hand Fri Dec 18, if each tube's page says 'Delivers tomorrow' (neither was read) | The session can only happen with the card. Without it, skip the session: it moves no date |
| AutomationDirect (the whole Thursday order) | C6's rail parts, C6b's rail, and the SOLO controllers of H2, H2b and H5 | about $1,500 | its slowest row on the path in hand Tue Dec 22 | Mon Dec 21 | 1 day sooner: the cabinet rails step's parts in Mon Dec 21, not Tue Dec 22 |
| **The used one-offs and L9** (one seller each) | L1, L3, L4, L5b, L9, G5 | $5,524 in all; each under $3,500 | ME Orders can buy from OCO's own store (L1), a day later; for eBay, 'special purchasing requirements will apply' | on the card Thursday | Holds each one-off a day sooner (each can sell), with no eBay paperwork in the office's queue. L9 is decided by Tue Dec 22, when only the card can place it before Jan 4 |
| **Anything approved after Fri Dec 18** (a missed part, L9's fallback, a broken tool) | - | under $3,500 each | placed Mon Jan 4 at the earliest | placed the day it is approved | About two weeks sooner: over the break the card is the only way to place a new order |

Each row is one vendor's whole order, so nothing is split to fit the limit.

<details><summary>Every critical-path row, through ME Orders and on the card (the high end of each lead)</summary>

| id | item | first step | via | in hand, ME Orders | in hand, card | the card's gain |
|---|---|---|---|---|---|---|
| B1 | Workbench: 72 x 36 in., 1-3/4 in. maple butcher-block top,… | S1 frame | ME Orders | Wed Jan 6 | Tue Jan 5 | 1 day sooner |
| B2 | Front-post foot plates: 2 x 5/8 in. 6061-T651, 150 x 130 (c… | S1 frame | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| B5 | Fiber mast base and wall tie: a 1/2 in. 6061-T651 plate 152… | S1 frame | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| B7 | Bench floor anchors: 4 anchor clips (3 x 3 x 3/8 in. A36 an… | S1 frame | ME Orders | Mon Jan 4 | Wed Dec 30 | 5 days sooner (across a holiday weekend) |
| B8 | Threaded inserts for the maple top: E-Z Lok E-Z Knife 400-4… | S1 frame | ME Orders | Wed Dec 30 | Tue Dec 29 | 1 day sooner |
| B9 | Cabinet stand and table base plates: 4 x 1/2 in. 6061-T651,… | S1 frame | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| B10 | Base-frame knee braces: 8 x 80/20 30-2565 45 degree support… | S1 frame | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| E4 | Scan-head frame, 80/20: 30-3030 5.34 m in 16 pieces (rails,… | S1 frame | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| L12 | Process fiber supports: 80/20 30-3030 mast, boom and drop o… | S1 frame | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| C6 | Control cabinet: 24 x 24 x 8 in steel wall-mount enclosure… | cabinet rails | ME Orders | Tue Dec 22 | Mon Dec 21 | 1 day sooner |
| C2 | Raspberry Pi 5, SD card, Winford DIN plate and a DIN 5 V su… | cabinet wiring | ME Orders | Wed Dec 30 | Tue Dec 29 | 1 day sooner |
| C3 | Pi I/O node: MCC 134 thermocouple HAT, MCC 128 analog HAT,… | cabinet wiring | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| C4 | K3, K4: 24 VDC signal relays (RTC /STOP from the safety cha… | cabinet wiring | ME Orders | Mon Dec 28 | Wed Dec 23 | 5 days sooner (across a holiday weekend) |
| C5 | Power supplies: Zaber PS14S-48V37 (48 V 3.75 A, one for bot… | cabinet wiring | ME Orders | Wed Jan 6 | Tue Jan 5 | 1 day sooner |
| C6b | Cabinet fixes (#408): a braced table under the cabinet (two… | cabinet wiring | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| G10 | Gas panel hardware: 1/4 in. 6061 plate on two angles and va… | gas panel | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| G1 | Argon regulator / flowmeter (0-70 scfh) | gas panel | ME Orders | Tue Dec 22 | Mon Dec 21 | 1 day sooner |
| G3 | Solenoid valve, bulkheads, 1/4 in. tube and fittings, slot… | gas panel | ME Orders | Tue Dec 22 | Mon Dec 21 | 1 day sooner |
| G7 | 3 x 24 VDC NC solenoid valves (argon low flow in dwells, sl… | gas panel | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| G10d | FT-0's and FT-1V's panel inlet adapter: CGA 032 (5/8-18 fem… | gas panel | ME Orders | Tue Dec 22 | Mon Dec 21 | 1 day sooner |
| L1 | 400 W single-mode CW fiber laser, 1070 nm | S1 optics | Sterling's card | - | Tue Jan 5 | already on the card |
| L3 | 2-axis scan head, 25 mm aperture, 1064 nm, rated to 1500 W,… | S1 optics | Sterling's card | - | Tue Dec 22 | already on the card |
| L4 | f-theta lens, f = 254 mm, 1064 nm | S1 optics | Sterling's card | - | Wed Dec 23 | already on the card |
| L5b | Scan controller card, RTC4 PCIe (drives XY2-100 heads nativ… | S1 optics | Sterling's card | - | Tue Dec 29 | already on the card |
| L6 | +-15 V supply for the scan head | S1 optics | ME Orders | Mon Dec 28 | Wed Dec 23 | 5 days sooner (across a holiday weekend) |
| L7 | XY2-100 cable, RTC4 laser-connector breakout and DB25 cable… | S1 optics | ME Orders | Mon Dec 28 | Wed Dec 23 | 5 days sooner (across a holiday weekend) |
| E1 | 304 stainless NEMA 4X box, 16 x 12 x 8 in, 0.075 in, quarte… | S2 box and interlocks | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| S1 | Safety relay (Omron G9SE-201), interlock station (IDEC box,… | S2 box and interlocks | ME Orders | Mon Dec 28 | Wed Dec 23 | 5 days sooner (across a holiday weekend) |
| S5 | Direct-opening tongue switches, 2NC/1NO, with operation key… | S2 box and interlocks | ME Orders | Mon Dec 28 | Wed Dec 23 | 5 days sooner (across a holiday weekend) |
| S6 | Bimetal NC temperature switches, ~75 C (4): stray-beam back… | S2 box and interlocks | ME Orders | Mon Dec 28 | Wed Dec 23 | 5 days sooner (across a holiday weekend) |
| L8b | Chamber window for the box: Ø100 x 5 mm fused silica (Corni… | S2 full power | ME Orders | Wed Dec 30 | Tue Dec 29 | 1 day sooner |
| L9 | Calorimetric power check: 1 kW water-cooled beam dump, flow… | S2 full power | Sterling's card | - | Wed Jan 6 | already on the card |
| H1 | Cartridge heaters, 24 V 50 W, Ø6 x 20 mm (Ø40 bed: 2 in the… | FT-0 in the box | ME Orders | Wed Dec 30 | Tue Dec 29 | 1 day sooner |
| H3 | Thermocouples (type K, 3), IP68 cable glands (6), high-temp… | FT-0 in the box | ME Orders | Tue Dec 22 | Mon Dec 21 | 1 day sooner |
| G4 | Exhaust HEPA housing and element | FT-0 in the box | ME Orders | Tue Dec 22 | Mon Dec 21 | 1 day sooner |
| F1 | 6061 deck plate, well block, plates, rod tube, seals, faste… | FT-0 in the box | ME Orders | Tue Dec 22 | Mon Dec 21 | 1 day sooner |
| M4 | FT-0 spreader bar: 48 x 12 x 30 mm, ground edge, cut from 1… | FT-0 in the box | ME Orders | Tue Dec 22 | Mon Dec 21 | 1 day sooner |
| E6 | Door hold-down and relief: two toggle clamps on the box's f… | FT-0 in the box | ME Orders | Tue Dec 22 | Mon Dec 21 | 1 day sooner |
| G2 | Argon cylinder rental and first fill (UHP, size 300) | FT-0 purge and heat | ME Orders | Thu Jan 7 | Wed Jan 6 | 1 day sooner |
| G5 | Trace O2 analyzer | FT-0 purge and heat | Sterling's card | - | Mon Dec 28 | already on the card |
| H2 | Heater control: PID with thermocouple input, DC SSR, indepe… | FT-0 purge and heat | ME Orders | Mon Dec 28 | Wed Dec 23 | 5 days sooner (across a holiday weekend) |
| G9 | Purge diffuser low on one wall and a vent with a ball valve… | FT-0 purge and heat | ME Orders | Tue Dec 22 | Mon Dec 21 | 1 day sooner |
| S22 | Argon cylinder restraint: two-cylinder wall brackets with a… | FT-0 purge and heat | ME Orders | Mon Dec 28 | Wed Dec 23 | 5 days sooner (across a holiday weekend) |
| M1d | Recoater stage: 152.4 mm, integrated controller, 104 mm/s,… | FT-1 | quote or PO | Fri Jan 29 | - | none: the order is over $3,500, and it can't be split or the limit raised |
| M2 | Piston stage: 20 mm vertical lift, 0.095 um microstep, 100 N | FT-1 | quote or PO | Fri Jan 29 | - | none: the order is over $3,500, and it can't be split or the limit raised |

A row on the card is in hand sooner, but its assembly step moves only when the step's last part does. The table above
gives the steps that move.

</details>

**Stock that is running out.** AutomationDirect had 4 SOLO SL4848-VR-D temperature controllers on Dec 16 and 3 on
Dec 17, and H2, H2b and H5 need all 3. On the card on Thursday, AutomationDirect's whole order (about $1,000: C6's and
C6b's rail parts and the three controllers) is held a day sooner than the office can place it.

## 1. Order now (Thu Dec 17)

Sorted by route: quotes and POs first, then the card, then ME Orders. "Late" means the high end of the lead lands after
the date the schedule first needs the part.

| id | item | via | vendor: part number (link) | qty | price today | stock and lead today (quoted) | lead, bd | approve by | placed | in hand | first needed | why now |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1d | Recoater stage: 152.4 mm, integrated controller, 104 mm/s, 25 N | quote or PO: over $3,500 (with M2 and C5's 48 V supply); don't split it | [Zaber: X-LSM150B-E03](https://www.zaber.com/products/linear-stages/X-LSM-E/details/X-LSM150B-E03) | 1 | $3,004 | 'Starting Price: $3,004'; 'Lead Time: 1-5 Days'; 'Buy / Quote'; banner: 'Due to holidays, Zaber's lead times may be longer than advertised until Jan… | 3-10 | Thu Dec 17 | about Thu Jan 14 (Mon Dec 28 at best, Fri Jan 22 if it takes 3 weeks) | Wed Jan 20 - Fri Jan 29 (Feb 5 if the requisition takes 3 weeks) | FT-1, Mon Jan 11 **late** | Zaber's holiday closures |
| M2 | Piston stage: 20 mm vertical lift, 0.095 um microstep, 100 N | quote or PO: as M1d | [Zaber: X-VSR20A-E01](https://www.zaber.com/products/vertical-stages/X-VSR-E/details/X-VSR20A-E01) | 1 | $3,025 | 'Starting Price: $3,025'; 'Lead Time: 1-5 Days'; 'Buy / Quote'; the same holiday banner | 3-10 | Thu Dec 17 | about Thu Jan 14 (Mon Dec 28 at best, Fri Jan 22 if it takes 3 weeks) | Wed Jan 20 - Fri Jan 29 (Feb 5 if the requisition takes 3 weeks) | FT-1, Mon Jan 11 **late** | Zaber's holiday closures |
| L1 | 400 W single-mode CW fiber laser, 1070 nm | Sterling's card: one in stock at OCO; the card holds it a day sooner (ME Orders can buy from OCO's own store) | [OCO Industrial (own store): IPG YLR-400-SM-EOS, SKU M6860](https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6860) | 1 | $2,100 | $2,099.99; '1 in stock · ready to ship'; 'Used - Good Condition'; 1 phase 220 VAC, 100 lb; 'Ships from El Paso, TX. Most orders head out the same day… | 3-7 | Thu Dec 17 | Thu Dec 17 | Mon Dec 28 - Tue Jan 5 (freight, through the ELLB dock) | S1, Mon Dec 28 **late** | used one-off (OCO has 1) |
| L3 | 2-axis scan head, 25 mm aperture, 1064 nm, rated to 1500 W, with optic | Sterling's card: eBay, a single unit; through ME Orders eBay carries 'special purchasing requirements' | [eBay (Leander TX): SCANLAB hurrySCAN 25, eBay 358291508540](https://www.ebay.com/itm/358291508540) | 1 | $1,340 | US $1,286.29 or Best Offer + US $53.73 UPS Ground; 'Used', 'Removed from a working system'; no quantity shown, so a single unit (Dec 16: 'LAST ONE');… | 1-3 | Thu Dec 17 | Thu Dec 17 | Fri Dec 18 - Tue Dec 22 (Jan 4 if 350 EB is closed) | S1, Mon Dec 28 | used one-off (a single unit) |
| L4 | f-theta lens, f = 254 mm, 1064 nm | Sterling's card: eBay; as L3 | [eBay (Baroda MI): LINOS F-Theta-Ronar 4401-288-000-20 (f = 254 mm, 1064 nm), eBay 298724791756](https://www.ebay.com/itm/298724791756) | 1 | $539.99 | US $539.99 or Best Offer (was $599.99; $514.99 with eBay's DECSAVINGS code, to Dec 31); 'Free delivery - Arrives before Christmas', 'Get it between S… | 2-4 | Thu Dec 17 | Thu Dec 17 | Mon Dec 21 - Wed Dec 23 (Jan 4 if 350 EB is closed) | S1, Mon Dec 28 | used one-off |
| L5b | Scan controller card, RTC4 PCIe (drives XY2-100 heads natively) | Sterling's card: eBay; as L3 | [eBay (Sacramento CA): SCANLAB RTC4 PCIe (2014), eBay 366737163447](https://www.ebay.com/itm/366737163447) | 1 | $340.00 | US $340.00 (was $400 on Dec 11); free FedEx Ground; 'Estimated between Mon, Dec 21 and Tue, Dec 29 to 84602'; used; 30-day returns, buyer pays; '1 pe… | 2-6 | Thu Dec 17 | Thu Dec 17 | Mon Dec 21 - Tue Dec 29 (Jan 4 if 350 EB is closed) | S1, Mon Dec 28 **late** | used one-off |
| L9 | Calorimetric power check: 1 kW water-cooled beam dump, flowmeter, a th | Sterling's card: out of stock: email EKSMA and Standa on Thursday, decide by Tue Dec 22; after Fri Dec 18 only the card places it before Jan 4 | [EKSMA Optics: 990-0820 water-cooled beam dump (1 kW)](https://eksmaoptics.com/optical-systems/beam-dumps/water-cooled-beam-dump-990-0820/) | 1 | $526.00 (est.) | 'Out of stock' (no price shown; $526 is parts.csv's) | not shown | Thu Dec 17 | Thu Dec 17 | Tue Dec 22 - Wed Jan 6 (lead assumed) | S2, Mon Jan 4 **late** | out of stock at EKSMA |
| G5 | Trace O2 analyzer | Sterling's card: eBay, 'LAST ITEM AVAILABLE'; as L3 | [eBay: Alpha Omega Series 3000 trace O2 analyzer, eBay 327057111430](https://www.ebay.com/itm/327057111430) | 1 | $677.65 | US $650.00 or Best Offer ($625.00 with a coupon) + US $27.65 USPS Ground Advantage; 'LAST ITEM AVAILABLE', 'Last one', '1 sold'; used; 'Estimated on… | 2-5 | Thu Dec 17 | Thu Dec 17 | Mon Dec 21 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 | used one-off ('LAST ITEM AVAILABLE') |
| MON4 | Coaxial photodiode: short-pass dichroic in place of the head's 45 deg  | ME Orders | [Thorlabs: DMSP1000](https://www.thorlabs.com/item/DMSP1000)<br>[Thorlabs: FESH1000](https://www.thorlabs.com/item/FESH1000)<br>+6 more | 1 | $1,853 | $331.76; 'Available / Today'<br>$169.26; 'Available / Today'<br>(more lines in the CSV) | 17-25 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Jan 19 - Fri Jan 29 | S1, Mon Dec 28 **late** | ST1XY-S and SM1T2: Thorlabs' overseas stock, 3-4 weeks; PDA36A2 on lead time, no date shown |
| E1 | 304 stainless NEMA 4X box, 16 x 12 x 8 in, 0.075 in, quarter-turn latc | ME Orders: 'In Stock' on Dec 17 but no ship time shown: ask Solutions Direct for a ship date with the order | [Solutions Direct: Saginaw SCE-16EL1208SSLP (16 x 12 x 8 in., 304 SS)](https://www.solutionsdirectonline.com/saginaw-control-engineering-16x12x8-304-stainless-steel-wall-mount-electrical-enclosure-sce-16el1208sslp) | 1 | $694.24 | $694.24 (list $830.73); 'Availability: In Stock'; no ship time shown ('Enclosure Modification in 5 Days' is for cut-outs, not used here) | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | S2, Mon Jan 4 **late** | 'In Stock' (Dec 17) but no ship date shown; the box is cut on the VF-4 Jan 6 |
| L8b | Chamber window for the box: Ø100 x 5 mm fused silica (Corning 7980), N | ME Orders: #29-606 says 'CONTACT US' (no stock): if Edmund gives no date on Thursday, its in-stock #29-605 (NIR I, 1 in stock) or #17-561 (uncoated, 17 in stock); a quote for #29-606 would land about Jan 20-25 | [Edmund Optics: #29-606 (Ø100 x 5 mm, NIR II λ/10 fused silica window)](https://www.edmundoptics.com/p/100mm-dia-5mm-thick-nir-ii-10-fused-silica-window/55525/)<br>[University Wafer: ID 1943 (Ø100 x 1.0 mm fused silica, DSP): the cover slide](https://buy.universitywafer.com/products/fused-silica-substrate-id-1943) | 1 | $972.98 | $905.00; 'Stock #29-606 Contact Us' (no stock shown)<br>$67.98; '482 available' | 3-6 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Wed Dec 30 (Jan 4 if 350 EB is closed) | S2, Mon Jan 4 | Edmund: 'CONTACT US' (not stocked) |
| S1 | Safety relay (Omron G9SE-201), interlock station (IDEC box, E-stop, ke | ME Orders | [Digi-Key: Omron G9SE-201](https://www.digikey.com/en/products/detail/omron-automation-and-safety/G9SE-201/7495167)<br>[Digi-Key: IDEC FB3W-413Z 4-hole control box](https://www.digikey.com/en/products/detail/idec/FB3W-413Z/18704839)<br>+6 more | 1 | $1,000 (est.) | $275.29; 'In-Stock: 215' (read through a page fetcher)<br>'Available To Order', 'Check Lead Time', 'This product is not kept in stock at DigiKey'; 'Manufacturer Standard Lead Time 27 Weeks'<br>(more lines in the CSV)<br>not read today: parts.csv's estimate for the rest, $302.65 | 2-4 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | S2, Mon Jan 4 | IDEC's FB3W-413Z box: 27-week factory lead at Digi-Key (or an in-stock box); the tower light ~15 days |
| G10b | Gas-cylinder process stand, 2 cylinders, 11-gauge steel, control panel | ME Orders | [Justrite: 35306 gas-cylinder process stand](https://www.justrite.com/gas-cylinder-process-stand-2-cylinder-capacity-steel-35306) | 1 | $522.00 | $522.00; 'Usually ships in 60 business days' | 60-65 | Thu Dec 17 | Fri Dec 18 | Tue Mar 23 - Tue Mar 30 (freight, through the ELLB dock) | FT-0, Thu Jan 7 **late** | 60 business days: order now or use a stand-in |
| H2 | Heater control: PID with thermocouple input, DC SSR, independent limit | ME Orders | [Digi-Key: Crydom D1D20](https://www.digikey.com/en/products/detail/sensata-crydom/D1D20/7525)<br>[AutomationDirect: SOLO SL4848-VR-D](https://www.automationdirect.com/pn/SL4848-VR-D)<br>+1 more | 1 | $420.00 (est.) | $93.36; 'In-Stock: 1,265' (read through a page fetcher)<br>$143.00; '3 Available'<br>not read today: parts.csv's estimate for the rest, $183.64 | 2-4 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 | AutomationDirect had 4 SL4848-VR-D on Dec 16 and 3 on Dec 17; H2, H2b and H5 need all 3 |
| MON1 | Layer camera: Raspberry Pi HQ Camera (IMX477), 16 mm C-mount lens, Tho | ME Orders | [Digi-Key: Raspberry Pi HQ Camera SC1220 (C/CS mount)](https://www.digikey.com/en/products/detail/raspberry-pi/SC1220/12339164)<br>[Thorlabs: SM1RR (retaining ring)](https://www.thorlabs.com/item/SM1RR)<br>+4 more | 1 | $318.38 | $50.00; 'In-Stock: 0'; '90 expected in stock on 28-Dec-2026'; 'Manufacturer Standard Lead Time 26 Weeks'<br>$5.21; 'Available / Today'<br>(more lines in the CSV) | 8-12 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Jan 5 - Mon Jan 11 | FT-0, Thu Jan 7 **late** | out of stock: Digi-Key 0 (90 due Dec 28), Adafruit out |
| MON2 | Raking lights (2, from -x at 15 deg and -y at 30 deg): mounted white L | ME Orders | [Thorlabs: MCWHL7 mounted LED](https://www.thorlabs.com/item/MCWHL7)<br>[Thorlabs: SM1T2](https://www.thorlabs.com/item/SM1T2)<br>+2 more | 2 | $1,654 | $252.63; 'Available / Lead Time' (not in stock)<br>$25.29; 'Available / In Stock Overseas' (3-4 weeks)<br>(more lines in the CSV) | 17-25 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Jan 19 - Fri Jan 29 | FT-0, Thu Jan 7 **late** | MCWHL7 on lead time; SM1T2 3-4 weeks |
| S17 | Grounding and bonding: a retracting 10 ft cable with two FM-approved c | ME Orders: DENIOS: 'Ships In: On request' (McMaster's bonding reel, $295, ships in 1-3 days) | [DENIOS: M320076W retracting grounding and bonding cable, 10 ft](https://www.denios-us.com/retracting-grounding-bonding-cable-coil-10-foot-length-includes-2-fm-approved-hand-clamps-m320076w)<br>parts.csv: the rest of the row (not read today) | 1 | $222.12 (est.) | $107.00 'Excl. Tax'; 'Freight charges apply'; 'Ships In: On request'<br>not read today: parts.csv's estimate for the rest, $115.12 | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | FT-0, Thu Jan 7 | DENIOS: 'Ships In: On request' |
| S19 | Powder spill kit: Class D agent (Met-L-X, 50 lb pail), its sign, a bro | ME Orders | [Safety Emporium: 09450 Ansul Met-L-X Class D powder, 50 lb pail](https://safetyemporium.com/09450)<br>[Safety Emporium: 09449 'For Use On Combustible Metals Only' sign](https://safetyemporium.com/09449)<br>+2 more | 1 | $750.91 | $484.25; 'Normal availability: 1-3 business days'; '$20 per container' freight<br>$21.00; 'Normal availability: 1-2 business days'<br>(more lines in the CSV) | 3-8 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Tue Jan 5 | FT-0, Thu Jan 7 | flagged on Dec 12; the agent is in stock today (the sold-out item was the dustpan) |
| C5 | Power supplies: Zaber PS14S-48V37 (48 V 3.75 A, one for both stages),  | ME Orders | [Zaber: PS14S-48V37 (48 V 3.75 A supply)](https://www.zaber.com/products/accessories/PS14S-48V37)<br>[Digi-Key (marketplace: Icomtech): SDR-240-24](https://www.digikey.com/en/products/detail/icomtech-inc/SDR-240-24/18086485) | 1 | $321.00 | 'Price: $112'; 'Lead Time: 1-5 Days'; the holiday banner<br>$209.00; 'In-Stock: 174'; 'MARKETPLACE PRODUCT', 'Will ship in approximately 5 days from ICOMTECH INC.' (read through a page fetcher) | 5-9 | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Wed Jan 6 | FT-1, Tue Jan 5 **late** | the 24 V supply through ME Orders; Zaber's 48 V supply goes on the Zaber requisition with M1d and M2 |
| G1b | Argon regulator and flowmeter for 86 L/min: inert-gas cylinder regulat | ME Orders | [Global Test Supply: Dwyer RMC-104 (40-400 SCFH)](https://www.globaltestsupply.com/product/dwyer-rmc-104-10-inch-scale-flow-meter-40-400-scfh-air)<br>[Baker's Gas & Welding: Harris 25GX regulator, 3000540](https://bakersgas.com/products/harris-3000540) | 1 | $329.85 | Sale $180.54 (regular $200.60); 'Availability 1 to 2 Weeks'<br>Sale price $149.31 (regular $166.65); 'ADD TO CART'; no stock or lead shown | 6-12 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Wed Dec 30 - Mon Jan 11 | FT-1, Mon Jan 11 | 1-2 weeks |
| H2b | Heater control for FT-1 and FT-1V: as H2, with a 600 W 24 V supply (Me | ME Orders | [TRC Electronics: Mean Well HRP-600-24](https://www.trcelectronics.com/products/mean-well-hrp-600-24)<br>[AutomationDirect + Digi-Key: SL4848-VR-D + D1D20](https://www.automationdirect.com/pn/SL4848-VR-D)<br>+1 more | 1 | $538.38 (est.) | $153.19; '143 in stock, ready to ship'<br>as H2: SL4848-VR-D '3 Available' on Dec 17 (4 on Dec 16), D1D20 'In-Stock: 1,265' on Dec 17<br>not read today: parts.csv's estimate for the rest, $148.83 | 2-4 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-1, Mon Jan 11 | as H2 |
| H5 | Second heater zone (plate and well block controlled apart): SOLO SL484 | ME Orders | [AutomationDirect + Digi-Key: SL4848-VR-D + D1D20](https://www.automationdirect.com/pn/SL4848-VR-D) | 1 | $236.36 | as H2: SL4848-VR-D '3 Available' on Dec 17 (4 on Dec 16), D1D20 'In-Stock: 1,265' on Dec 17 | 1-4 | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-1, Mon Jan 11 | as H2 |
| M1e | Recoater chain cabling: right-angle M8 female cordset (PUR 4 x 0.25, 5 | ME Orders | [Digi-Key: Murrelektronik 7000-08611-0000000](https://www.digikey.com/en/products/detail/murrelektronik-inc/7000-08611-0000000/23625670)<br>[Digi-Key: Murrelektronik 7000-08101-6310500](https://www.digikey.com/en/products/detail/murrelektronik-inc/7000-08101-6310500/23624646) | 1 | $84.37 | $41.28; 'In-Stock: 7'<br>$43.09; 'In-Stock: 0'; '1 expected in stock on 18-Jan-2027' | 14-20 | Thu Dec 17 | Fri Dec 18 | Wed Jan 13 - Fri Jan 22 | FT-1, Mon Jan 11 **late** | one cordset: 0 at Digi-Key until Jan 18 |

### 1a. The used one-offs: fallbacks, and what must match

| one-off | first choice (today) | next-best fallback (today) | after that |
|---|---|---|---|
| L1 laser | OCO M6860, $2,099.99, 1 in stock, LTL from El Paso | Houston YLR-200-SM-EOS (eBay 257041174571), $2,450 + freight, a single unit, manufacturer-refurbished, 200 W | Laser Resale YLR-500-AC-Y11, $14,000 (air-cooled); a new IPG is 10-12 weeks. OCO's M6861 ($1,299.99) has a cut fiber |
| L3 scan head | eBay 358291508540, $1,286.29 + $53.73, a single unit, Dec 18-22 | eBay 403846449609, $1,200, free delivery "before Christmas" (Dec 16; eBay refused every read on Dec 17) | eBay 178238338055, $1,571.87 + $71.49, "4 available", Dec 18-21; its 15% sale ends about Sun Dec 20 |
| L4 f-theta lens | eBay 298724791756, $539.99, Dec 19-23, 30-day warranty | eBay 267580930595 (the same LINOS lens), $299.99, "LAST ONE" (Dec 16; not readable on Dec 17) | Edmund #15-182 (new, M85 x 1, f = 254 mm), $856.95, "CLEARANCE 2 In Stock"; Digi-Key's new LINOS, $1,821.92, last-time buy Dec 23, due Jan 13 |
| L5b RTC4 card | eBay 366737163447, now $340, Dec 21-29 | eBay 157071393653, RTC4 V1.1, $605.50, "More than 10 available"; check PCIe before buying (Dec 16; not readable on Dec 17) | eBay 358030746607, RTC5 PCIe, $1,499.99 + $20.56, "Last one"; needs SCANLAB's XY2-100 converter (quote) |
| G5 trace O2 analyzer | eBay 327057111430, $650 + $27.65, "LAST ITEM AVAILABLE", by Dec 26 | eBay 267812014705, Teledyne 3190, $779, "Last one", Dec 21-29 (Dec 16; not readable on Dec 17) | OCO's Teledyne 316RAI20-2, $2,637.45, "1 in stock" (read through the Pi on Dec 17); a new Series 3000, $5,620 |

All five first choices were read again through the lab Pi at 03:14-03:22 UTC on Dec 17 (8:14-8:22 pm Mountain on Dec 16)
and are still listed at Dec 16's prices and delivery dates. None has sold, so no fallback moves up. L3's listing no
longer says "LAST ONE", but it shows no quantity, so it is a single unit. A cell marked "Dec 16" couldn't be read again.

**What must match:**

- **The scan chain: L3, L5b, L7, L6 and C1.**
  - The hurrySCAN 25 (L3) takes XY2-100 commands. The RTC4 PCIe (L5b) drives XY2-100 natively, over L7's DB-25 cable.
  - The head runs on L6's ±15 V.
  - The card needs a Windows PC with a free PCIe slot (C1).
  - The RTC5 fallback has an SL2-100 head port, so it needs SCANLAB's XY2-100 converter. The RTC4 V1.1 fallback may be a
    PCI card, which needs a PCI slot.
  - Buy the head and the card together, and test them as a pair inside both return windows.
- **The lens and the head: L4 and L3.**
  - L4 screws onto the head's M85 x 1 thread, and its f = 254 mm sets the field and the spot.
  - Every fallback listed (the second LINOS, Edmund #15-182 and Thorlabs FTH254-1064) is M85 x 1, f = 254 mm, 1064 nm.
  - Measure the head's own objective with the guide laser first: if it is near 254 mm, the lens is the spare.
- **The laser and its services: L1, L10w and the circuit.**
  - M6860's photos show a collimator on the fiber, and IPG ships its single-mode lasers up to 400 W with a 5 mm one
    fixed to the fiber. The 25 mm head takes that beam. Read the label on arrival.
  - The 200 W backup must come with its own collimator; otherwise IPG's D25 is quote-only, 2-6 weeks.
  - L1 is water-cooled, so it needs the L10w loop, and it needs a 200-240 V circuit. Both are Facilities' work.
  - OCO's 30-day guarantee runs from delivery. If the laser arrives about Mon Dec 28 - Tue Jan 5, it has to
    be fired by about Wed Jan 27 - Thu Feb 4.
- **The O2 analyzer and its pump: G5 and G8.** The PMP-24 (G8) is an Alpha Omega accessory for the Series 3000 (G5).
  With the Teledyne fallback, G8 doesn't apply.

The execution plan (section 1.4) buys the backup of each single point of failure on day 0, since calendar time is the
constraint:

| one-off | backup | price |
|---|---|---|
| L1 | YLR-200-SM-EOS | $2,450 |
| L3 | second head | $1,200 |
| L4 | second lens | $299.99 |
| L5b | second card, once confirmed PCIe | $605.50 |
| G5 | Teledyne 3190 | $779 |

At today's prices that adds about $5,500.

The other rows' fallbacks and alternatives read today:

| for | role | vendor: part number (link) | price | stock and lead today (quoted) | lead, bd | note |
|---|---|---|---|---|---|---|
| L1 | fallback | [OCO Industrial (own store): IPG YLR-400-SM-EOS, SKU M6861](https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6861) | $1,300 | $1,299.99; '2 in stock · ready to ship'; 'Used - Good Condition' | 3-7 | Not a drop-in: the seller's eBay text said 'Laser cable was cut' (cost/used-options.csv); needs IPG to fit a fiber. |
| L1 | fallback | [eBay (Houston TX): IPG YLR-200-SM-EOS, eBay 257041174571](https://www.ebay.com/itm/257041174571) | $2,450 | US $2,450.00; 'Seller refurbished', 'Refurbished by the original Manufacturer'; no quantity shown (Dec 16: 'LAST ONE'); 'Freight - Check the item description or Contact the seller for details', deliv… | not shown | 200 W: half the power; same SM-EOS family. |
| L1 | fallback | [Laser Resale: IPG YLR-500-AC-Y11 (2018), item 7622](https://www.laserresale.com/?fa=app.view&it=7622) | $14,000 | 'Asking price: $14,000'; 'Very good condition'; 'Inquire'; 'Equipment location: San Francisco area' | not shown | Air-cooled, 100-240 V class (no chilled water), at about 6x the price. |
| L3 | fallback | [eBay: SCANLAB hurrySCAN 25, eBay 403846449609](https://www.ebay.com/itm/403846449609) | $1,200 | US $1,200.00 or Best Offer; 'Free delivery - Arrives before Christmas'; 30-day returns, buyer pays | 2-4 |  |
| L3 | fallback | [eBay: SCANLAB hurrySCAN 25 1064 nm, eBay 178238338055](https://www.ebay.com/itm/178238338055) | $1,643 | US $1,571.87 or Best Offer (was $1,849.26, 15% off; 'Sale ends in: 3d 3h') + US $71.49 'delivery in 2-4 days - Arrives before Christmas', 'Get it between Fri, Dec 18 and Mon, Dec 21 to 84602'; '4 ava… | 2-4 | The 15% sale ends about Sun Dec 20. |
| L4 | fallback | [eBay: LINOS F-Theta-Ronar 4401-288-000-20, eBay 267580930595](https://www.ebay.com/itm/267580930595) | $299.99 | US $299.99 or Best Offer; 'LAST ONE'; 'Free delivery - Arrives before Christmas'; 30-day returns, buyer pays | 2-4 |  |
| L4 | fallback | [Edmund Optics: #15-182 (254 mm FL, 1064 nm f-theta)](https://www.edmundoptics.com/p/254mm-fl-1064nm-edmund-optics-f-theta-lens/46916/) | $856.95 | $856.95; 'Stock #15-182 Clearance'; '2 In Stock'; 'Sorry, we cannot accept returns' | 2-4 | New. Check its mounting thread against the hurrySCAN 25's M85 x 1 before buying. Re-read Dec 17 (critical path). |
| L4 | fallback | [Digi-Key: Excelitas (LINOS) 4401-288-000-20, new](https://www.digikey.com/en/products/detail/excelitas-technologies/4401-288-000-20/11698282) | $1,822 | 'Last Time Buy', 'Last Time Buy Date: 12/23/2026'; '1 expected in stock on 13-Jan-2027'; 'EOL 3/SEP/2026'; no price in the page text on Dec 17 (HTTP 403 with part of the page; $1,821.92 is Dec 16's) | not shown | The same lens new; last-time buy closes Dec 23. |
| L4 | fallback | [Thorlabs: FTH254-1064 (f = 254 mm, M85 x 1.0)](https://www.thorlabs.com/item/FTH254-1064) | $1,560 | $1,559.61; 'Available / In Stock Overseas' (transfers 'typically take 3-4 weeks') | 17-25 |  |
| L5b | fallback | [eBay: SCANLAB RTC4 V1.1, eBay 157071393653](https://www.ebay.com/itm/157071393653) | $605.50 | US $605.50 or Best Offer; 'More than 10 available'; free standard shipping, 'Estimated between Mon, Dec 21 and Tue, Dec 29' | 2-6 | PCI or PCIe not confirmed: a PCI card needs a PC with a PCI slot. |
| L5b | fallback | [eBay: SCANLAB RTC5 PCIe with 3D option, eBay 358030746607](https://www.ebay.com/itm/358030746607) | $1,521 | US $1,499.99 or Best Offer + US $20.56 UPS Ground; 'Last one'; 'Estimated between Sat, Dec 19 and Wed, Dec 23' | 2-4 | RTC5 needs SCANLAB's XY2-100 converter for the hurrySCAN 25 and its own software license check. |
| L8b | alternative | [Edmund Optics: #20-159 (Ø100 x 2 mm, uncoated λ/4)](https://www.edmundoptics.com/p/100mm-dia-2mm-thick-uncoatedlambda4-fused-silica-window/47746/) | $455.00 | $455.00; 'Stock #20-159 Contact Us' | not shown | Also not stocked (the page's '8 In Stock' is a lens clamp). 2 mm is thinner than the 5 mm the seat is drawn for. Re-read Dec 17 (critical path). |
| L8b | alternative | [Edmund Optics: #17-561 (Ø100 x 5 mm, uncoated λ/10, Corning 7980)](https://www.edmundoptics.com/p/100mm-dia-5mm-thick-uncoated-lambda10-fused-silica-window/45482/) | $595.00 | $595.00; 'Stock #17-561 17 In Stock' | 2-5 | The fallback for #29-606: same Ø100 x 5 mm and λ/10, fits the same seat. Uncoated, so about 3.5% reflected at each face, as with the cover slides: calibrate power at the bed through it. Re-read Dec 17 (critical path). |
| L8b | alternative | [Edmund Optics: #29-605 (Ø100 x 5 mm, NIR I λ/10)](https://www.edmundoptics.com/p/100mm-dia-5mm-thick-nir-i-10-fused-silica-window/55526/) | $905.00 | $905.00; 'Stock #29-605 1 In Stock' | 2-5 | Not for this laser: its coating stops at 1050 nm and the laser is 1070 nm. Re-read Dec 17 (critical path). |
| L8b | alternative | [Edmund Optics: #22-070 (Ø100 x 5 mm, VIS-NIR λ/10)](https://www.edmundoptics.com/p/100mm-dia-5mm-thick-vis-nir-coated-lambda10-fused-silica-window/48176/) | $920.00 | $920.00; 'Stock #22-070 5 In Stock' | 2-5 | Not for this laser: its coating stops at 1000 nm. Re-read Dec 17 (critical path). |
| L9 | alternative | [eBay search: 'water cooled beam dump' (listings, 2026-12-16)](https://www.ebay.com/sch/i.html?_nkw=water+cooled+beam+dump&_sop=10) | $900.00 | 'Multi kW power Water-Cooled Laser Beam Dump with 2-inch Calcium Fluoride window', Brand New, $850.00 + $50.00, US seller; 'Kentek P/N: ABD-6C TRAP-IT Beam Dump Water Cooled - NEW', $220.00 or Best O… | 2-6 | Item numbers aren't in the page text: search the titles. Any water-cooled dump with a known flow and ΔT does the calorimetric check. |
| L9 | alternative | [MKS Ophir: BD5000W-BB-50 (7Z17206)](https://op.p1.mks.com/en/p/7Z17206) |  | not read (the page failed through the Pi: 'Privacy error'); 5 kW, Ø50 | not shown |  |
| G10b | alternative | [McMaster: gas cylinder stands (table)](https://www.mcmaster.com/products/gas-cylinder-stands/) | $204.33 | table prices $70.60 - $744.76 (no lead in the table) | 1-3 | A plain stand or S22's wall brackets hold the cylinders; the gas panel then goes on the wall. |
| G5 | fallback | [eBay: Teledyne 3190 trace O2 analyzer, eBay 267812014705](https://www.ebay.com/itm/267812014705) | $779.00 | US $779.00 or Best Offer; 'Last one'; free standard shipping, 'Estimated between Mon, Dec 21 and Tue, Dec 29' | 2-6 | Different maker: G8's PMP-24 pump is an Alpha Omega accessory. |
| G5 | fallback | [Process Insights (new): Series 3000 trace O2 analyzer](https://process-insights.myshopify.com/products/series-3000-trace-oxygen-analyzer) | $5,620 | $5,620.00; 'Sold out' (every variant: 'Variant sold out or unavailable') | not shown | New, the same series. Re-read Dec 17 (critical path). |
| G5 | fallback | [OCO Industrial (own store): Teledyne 316RAI20-2 trace O2 analyzer, SKU T233727](https://ocoindustrial.com/search?q=oxygen+analyzer) | $2,637 | $2,637.45; '1 in stock'; 'Ships from El Paso, TX'; used (OCO's search results) | 3-7 | Not an Alpha Omega: G8's PMP-24 pump doesn't apply. 0-10 ppm to 25 %, 4-20 mA (execution plan). OCO's 30-day guarantee. |
| MON1 | alternative | [Adafruit: Raspberry Pi HQ Camera, product 4561](https://www.adafruit.com/product/4561) | $55.00 | $55.00; 'Out of stock' | not shown |  |
| MON1 | alternative | [PiShop.us: Raspberry Pi HQ Camera M12 (search 'HQ camera')](https://www.pishop.us/search.php?search_query=HQ+camera) | $50.00 | 'Raspberry Pi HQ Camera M12 / $50.00 / CHOOSE OPTIONS' (the C/CS-mount version not in the in-stock results) | not shown | The M12-mount version does not take MON1's 16 mm C-mount lens. |
| MON1 | alternative | [Mouser: SC1220 (search)](https://www.mouser.com/c/?q=SC1220) |  | not read: 'Access to this page has been denied' (bot check; not retried) | not shown |  |
| S17 | alternative | [McMaster: bonding reels (table)](https://www.mcmaster.com/products/bonding-reels/) | $294.62 | table price $294.62 (the reel family read; no lead in the table) | 1-3 | If DENIOS can't give a date: a McMaster bonding reel delivers in a day or two. |
| S19 | alternative | [absupply: Brooks 50DPAIL UNIV-DC Class D (sodium chloride), 50 lb](https://absupply.net/brooks-50dpail-univ-dc-class-d-dry-powder-sodium-chloride-50-lbs.aspx) | $605.41 | Price $555.41 + $50.00 shipping for 1 pail; 'In Stock Ready for Shipment' (Arlington TX 15, Elk Grove Village IL 7, Loveland OH 11) | 3-6 |  |
| S19 | alternative | [Safety Emporium: 09530 Brooks/Amerex Super D, 50 lb](https://safetyemporium.com/09530) | $545.00 | $525.00 + $20 freight; 'Normal availability: See note in product description' | not shown |  |
| S19 | alternative | [McMaster: 6535A2 aluminum bronze dustpan, 9 x 7-1/2 in.](https://www.mcmaster.com/products/nonsparking-dustpans/) | $166.28 | table: '6535A2 166.28' (no lead in the table) | 1-3 |  |
| G1b | alternative | [Weldingmart: Harris 25GX-145-580 regulator, 3000540](https://weldingmart.com/products/harris-25gx-145-580-single-stage-argon-helium-nitrogen-regulator-3000540) | $121.15 | $121.15 (was $154.38); 'ADD TO CART'; no stock or lead shown | not shown | The regulator half of G1b (parts.csv: Baker's Gas). |
| G1b | alternative | [Airgas: Harris HCL3000540](https://www.airgas.com/product/Gas-Equipment/Regulators/Specialty-Gas-Regulators/p/HCL3000540) |  | price and availability only with a delivery zip code or an account | not shown | BYU's gas supplier may carry it locally. |

## 2. Order soon

Sorted by approve-by date, then route. "Late" means the high end of the lead lands after the schedule first needs the
part. Approve them all on Thursday: an approval after Fri Dec 18 may not be placed until Mon Jan 4.

| id | item | via | vendor: part number (link) | qty | price today | stock and lead today (quoted) | lead, bd | approve by | placed | in hand | first needed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | Workbench: 72 x 36 in., 1-3/4 in. maple butcher-block top, 2 in. squar | ME Orders | [Global Industrial: 606987BL maple workbench 72 x 36](https://www.globalindustrial.com/p/72-l-x-36-w-production-bench-maple-square-edge-blue-2) | 1 | $769.00 | $769.00; 'Ships within 1 Business Day'; model WB606987BL, 72 x 36 in. adjustable-height maple bench (the first load, at 03:15 UTC, returned HTTP 403) | 3-7 | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Wed Jan 6 (freight, through the ELLB dock) | S1, Mon Dec 28 **late** |
| B10 | Base-frame knee braces: 8 x 80/20 30-2565 45 degree supports, two at e | ME Orders | [80/20: 30-2565 (x 8)](https://8020.net/30-2565.html) | 1 | $217.84 | 8020.net/shipping-information: '2-5 processing days for cut-to-length aluminum extrusion profiles'; '7-10 processing days for cut-to-length aluminum… | 5-10 | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Thu Jan 7 | S1, Mon Dec 28 **late** |
| B2 | Front-post foot plates: 2 x 5/8 in. 6061-T651, 150 x 130 (cut, counter | ME Orders | OSH Cut (plates) + 80/20: 2 x 5/8 in. 6061-T651 plates (outside-cut) + 30-4302, 13129 | 1 | $110.00 | 80/20 30-4302 $5.25 and 13129 $1.19, both 'InStock' in the page's product data; the plates are OSH Cut's (the outside-cut table, quoted Dec 16) | 5-10 | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Thu Jan 7 | S1, Mon Dec 28 **late** |
| B3 | Base-frame hold-downs: 6 x M6 x 60 SHCS up through the bench top, fend | ME Orders | McMaster + 80/20: 13117 | 1 | $15.00 (est.) | not read | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | S1, Mon Dec 28 **late** |
| B4 | Laser chocks: 6061 angle, 80 long, 2 mm off the chassis: 4 x 2 x 2 x 1 | ME Orders | McMaster: (6061 angle stock) | 1 | $40.00 | not read: no part chosen (McMaster stock delivers in a day or two) | not shown | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed; lead assumed) | S1, Mon Dec 28 |
| B5 | Fiber mast base and wall tie: a 1/2 in. 6061-T651 plate 152 x 145 (cut | ME Orders | [Unistrut Ohio: P1000 (10 ft) + P1010](https://unistrutohio.com/products/p1000)<br>[80/20: 2 x 30-4302 brackets + 4 x 13117 T-nuts](https://8020.net/30-4302.html)<br>+1 more | 1 | $150.00 (est.) | P1000, 10 ft pregalvanized, $82.00, and P1010 $3.00; both available (the store's product data; no stock count shown)<br>30-4302 $5.25 and 13117 $1.30, both 'InStock' in the page's product data<br>not read today: parts.csv's estimate for the rest, $49.30 | 5-10 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Thu Jan 7 | S1, Mon Dec 28 **late** |
| B7 | Bench floor anchors: 4 anchor clips (3 x 3 x 3/8 in. A36 angle, 2-1/2  | ME Orders | [Nail Gun Depot: Simpson THD37300H (box of 50)](https://www.nailgundepot.com/simpson-strongtie-thd37300h-titen-hd)<br>parts.csv: the rest of the row (not read today) | 1 | $90.00 (est.) | $65.98; 'In Stock, Subject To Manufacturer Availability'; 'shipped directly from the manufacturer'; 'Orders usually ship within 24 business hours of…<br>not read today: parts.csv's estimate for the rest, $24.02 | 3-7 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Mon Jan 4 | S1, Mon Dec 28 **late** |
| B8 | Threaded inserts for the maple top: E-Z Lok E-Z Knife 400-4 (1/4-20, b | ME Orders | [Woodcraft: E-Z Lok 400-4 (191091)](https://www.woodcraft.com/products/e-z-lok-e-z-knife-1-4-20-brass-threaded-insert-25-piece) | 1 | $16.99 | $16.99; 'In Stock Online' | 3-6 | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Wed Dec 30 (Jan 4 if 350 EB is closed) | S1, Mon Dec 28 **late** |
| B9 | Cabinet stand and table base plates: 4 x 1/2 in. 6061-T651, 129 x 90 ( | ME Orders | OSH Cut (plates) + 80/20: 4 x 1/2 in. 6061-T651 plates (outside-cut) + 30-4302, 30-4336, 13117 | 1 | $200.00 | 80/20 30-4302 $5.25, 30-4336 $11.16 and 13117 $1.30, each 'InStock' in the page's product data; the plates are OSH Cut's (the outside-cut table, quot… | 5-10 | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Thu Jan 7 | S1, Mon Dec 28 **late** |
| C6 | Control cabinet: 24 x 24 x 8 in steel wall-mount enclosure with its ba | ME Orders | [AutomationDirect: Eaton FAZ-C20-2-NA](https://www.automationdirect.com/pn/FAZ-C20-2-NA)<br>[AutomationDirect: DN-R35S1 (DIN rail, 10/pk)](https://www.automationdirect.com/pn/DN-R35S1)<br>+6 more | 1 | $1,000 (est.) | $79.00; '122 Available' (the delivery date is set by a script and was not in the text read)<br>$42.50; '909 Available'<br>(more lines in the CSV)<br>not read today: parts.csv's estimate for the rest, $446.94 | 1-2 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed) | S1, Tue Dec 22 |
| E4 | Scan-head frame, 80/20: 30-3030 5.34 m in 16 pieces (rails, cross memb | ME Orders | [80/20: 30-3030, 45-4545, 30-4302, 13117, 13129, 14014, 30-7059, 75-3595, 30-2565, 13049](https://8020.net/45-4545.html) | 1 | $1,250 | 8020.net/shipping-information: '2-5 processing days for cut-to-length aluminum extrusion profiles'; '7-10 processing days for cut-to-length aluminum… | 5-10 | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Thu Jan 7 | S1, Mon Dec 28 **late** |
| L11 | Water-flow switch for the scan head's aperture cooling (COOLING_FAULT  | ME Orders | Digi-Key / McMaster: (not chosen) water-flow switch for the head's aperture cooling | 1 | $60.00 | not read: no part chosen | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | S1, Mon Dec 28 **late** |
| L12 | Process fiber supports: 80/20 30-3030 mast, boom and drop on the bench | ME Orders | [80/20: 30-3030 (about 2.3 m in 3 pieces) and brackets](https://8020.net/30-3030.html) | 1 | $200.00 | 8020.net/shipping-information: '2-5 processing days for cut-to-length aluminum extrusion profiles'; '7-10 processing days for cut-to-length aluminum… | 5-10 | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Thu Jan 7 | S1, Mon Dec 28 **late** |
| L6 | +-15 V supply for the scan head | ME Orders | [Digi-Key: Mean Well HDR-150-15](https://www.digikey.com/en/products/detail/mean-well-usa-inc/HDR-150-15/9764638) | 1 | $75.20 | $37.60; 'In-Stock: 16' (read through a page fetcher) | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | S1, Mon Dec 28 |
| L7 | XY2-100 cable, RTC4 laser-connector breakout and DB25 cable to the las | ME Orders | Digi-Key / McMaster: XY2-100 DB-25 cable, RTC4 LASER DE-9 breakout, ±15 V cable; HARTING hoods<br>[Digi-Key: HARTING 09670250344 (DB-25 metal hood)](https://www.digikey.com/en/products/detail/harting/09670250344/3181272)<br>+1 more | 1 | $160.92 | not read: cables not chosen beyond the HARTING hoods (third pass reads the hoods)<br>$16.96; 'In-Stock: 32' (read through a page fetcher)<br>(more lines in the CSV) | 2-4 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | S1, Mon Dec 28 |
| S2 | Laser safety glasses, Universal frame (fits over prescription glasses) | ME Orders | [Thorlabs: LG1 laser safety glasses](https://www.thorlabs.com/item/LG1) | 3 | $652.41 | $217.47; 'Available / Today' | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | S1, Mon Dec 28 |
| C2 | Raspberry Pi 5, SD card, Winford DIN plate and a DIN 5 V supply (the P | ME Orders | [Digi-Key: Mean Well HDR-60-5](https://www.digikey.com/en/products/detail/mean-well-usa-inc/HDR-60-5/7703806)<br>[Adafruit: Raspberry Pi 5, 2 GB (product 5813's options)](https://www.adafruit.com/product/5813)<br>+1 more | 1 | $110.90 (est.) | $20.90; 'In-Stock: 535' (read through a page fetcher)<br>options: '1GB RAM Out of stock', '2GB RAM $90.00', '4GB RAM Out of stock', '8GB RAM $200.00', '16GB RAM $385.00'; 8 GB 'In stock', 'Max per customer:…<br>(more lines in the CSV) | 3-6 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Wed Dec 30 (Jan 4 if 350 EB is closed) | S2, Mon Jan 4 |
| C3 | Pi I/O node: MCC 134 thermocouple HAT, MCC 128 analog HAT, 8 Weidmülle | ME Orders | [Digilent: MCC 134](https://digilent.com/shop/mcc-134-thermocouple-measurement-daq-hat-for-raspberry-pi/)<br>[Digi-Key: Weidmüller 8937920000 MOS output module](https://www.digikey.com/en/products/detail/weidmuller/8937920000/2842928)<br>+4 more | 1 | $802.18 | $153.00; in stock (the page's product data: 'InStock')<br>$35.79 each ($31.87 at 10); 'In-Stock: 287' (281-3082-ND)<br>(more lines in the CSV) | 6-10 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Wed Dec 30 - Thu Jan 7 | S2, Mon Jan 4 **late** |
| C4 | K3, K4: 24 VDC signal relays (RTC /STOP from the safety chain; argon c | ME Orders | [Digi-Key: Phoenix Contact 2966171](https://www.digikey.com/en/products/detail/phoenix-contact/2966171/349700) | 2 | $33.22 | $16.61 each; 'In-Stock: 12,183' (277-2365-ND) | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | S2, Mon Jan 4 |
| C6b | Cabinet fixes (#408): a braced table under the cabinet (two 30 mm T-sl | ME Orders | 80/20: 30-3030 cut lengths, corner brackets and T-nuts<br>[AutomationDirect: DN-R35HS1 (DIN rail, slotted, 15 mm)](https://www.automationdirect.com/pn/DN-R35HS1) | 1 | $321.00 (est.) | 80/20 as E4 (cut-only 2-5 processing days); priced from parts.csv's range<br>$71.00; '70 Available' | 5-10 | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Thu Jan 7 | S2, Mon Jan 4 **late** |
| E8 | Dump water-line glands: 2 x M25 x 1.5 IP68 nylon cable glands (13-18 m | ME Orders | McMaster / Digi-Key: (not chosen) 2 x M25 x 1.5 IP68 glands | 1 | $30.00 | not read: no part chosen | not shown | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed; lead assumed) | S2, Mon Jan 4 |
| MON6 | Extra thermocouples: self-adhesive silicone patches, type K (beam tube | ME Orders | [Labfacility (UK): XE-3450-001 (x 2) + IM-K-M (x 2)](https://www.labfacility.com/silicone-patch-thermocouple-with-miniature-plug-type-k-iec-1m) | 1 | $500.00 | 'Lead Time: / In-Stock' | 5-10 | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Thu Jan 7 | S2, Mon Jan 4 **late** |
| S10 | NOTICE sign (ANSI Z535, 10 x 14 in.) at the strip doors: a Class 1 las | ME Orders | [Thorlabs: LSS10N](https://www.thorlabs.com/item/LSS10N) | 1 | $29.92 | $29.92; 'Available / Today' | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | S2, Mon Jan 4 |
| S11 | Posted procedures and authorized-user list: two-pocket acrylic wall ho | ME Orders | (not chosen): two-pocket acrylic holder | 1 | $40.00 | not read: no part chosen | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | S2, Mon Jan 4 **late** |
| S25 | Laser warning labels for the machine: Class 4 DANGER label and 'when o | ME Orders | (not chosen): Class 4 DANGER and aperture labels | 1 | $40.00 | not read: no part chosen | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | S2, Mon Jan 4 **late** |
| S26 | Lockout/tagout: electrical kit (3 keyed-alike padlocks, hasps, 12 tags | ME Orders | [Uline: H-3402 electrical lockout kit](https://www.uline.com/Product/Detail/H-3402) | 1 | $215.00 | $215; 'IN STOCK / SHIPS TODAY' | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | S2, Mon Jan 4 |
| S5 | Direct-opening tongue switches, 2NC/1NO, with operation keys: one on t | ME Orders | [Digi-Key: Omron D4NS-2CF](https://www.digikey.com/en/products/detail/omron-automation-and-safety/D4NS-2CF/4077954)<br>[Digi-Key: Omron D4DS-K1](https://www.digikey.com/en/products/detail/omron-automation-and-safety/D4DS-K1/2750290) | 2 | $221.68 | $96.91; 'In-Stock: 353' (read through a page fetcher)<br>$13.93; 'In-Stock: 54' (read through a page fetcher) | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | S2, Mon Jan 4 |
| S6 | Bimetal NC temperature switches, ~75 C (4): stray-beam backstop on the | ME Orders | [Digi-Key: Sensata-Airpax 67L075](https://www.digikey.com/en/products/detail/sensata-airpax/67L075/1631974) | 1 | $32.44 | $8.11; 'In-Stock: 2,350' (read through a page fetcher) | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | S2, Mon Jan 4 |
| B6 | Argon stand anchoring: 4 x Simpson Titen HD THD37400H (3/8 x 4 in., 3- | ME Orders | [Nail Gun Depot: Simpson THD37400H (box of 50)](https://www.nailgundepot.com/simpson-strongtie-thd37400h-titen-hd)<br>parts.csv: the rest of the row (not read today) | 1 | $100.00 (est.) | $68.92; no stock shown<br>not read today: parts.csv's estimate for the rest, $31.08 | 3-7 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Mon Jan 4 | FT-0, Thu Jan 7 |
| C7 | Thermocouple extensions: a type K miniature in-line socket on each MON | ME Orders | [Labfacility (UK): 2 x IM-K-FS](https://www.labfacility.com/miniature-thermocouple-connector-in-line-socket-im-k-fs-type-k-iec.html) | 1 | $67.50 | 'Lead Time: / In-Stock' | 5-10 | Thu Dec 17 | Fri Dec 18 | Tue Dec 29 - Thu Jan 7 | FT-0, Thu Jan 7 |
| E6 | Door hold-down and relief: two toggle clamps on the box's front wall n | ME Orders | McMaster: (not chosen) toggle clamps, relief | 1 | $130.00 | not read: no part chosen | not shown | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed; lead assumed) | FT-0, Thu Jan 7 |
| G1 | Argon regulator / flowmeter (0-70 scfh) | ME Orders | [McMaster: 78595A5](https://www.mcmaster.com/78595A5/) | 1 | $334.10 | $334.10 each; 'Delivers tomorrow' | 1-2 | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed) | FT-0, Mon Jan 4 |
| G10 | Gas panel hardware: 1/4 in. 6061 plate on two angles and valve bracket | ME Orders | McMaster + Swagelok + local: (not chosen) gas panel hardware | 1 | $600.00 | not read: no part chosen | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | FT-0, Mon Jan 4 **late** |
| G10d | FT-0's and FT-1V's panel inlet adapter: CGA 032 (5/8-18 female) x 1/4  | ME Orders | [McMaster: 7919A26](https://www.mcmaster.com/7919A26/) | 1 | $10.54 | $10.54 each; 'Delivers tomorrow' | 1-2 | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed) | FT-0, Mon Jan 4 |
| G2 | Argon cylinder rental and first fill (UHP, size 300) | ME Orders: a call to the gas supplier the lab's argon already comes from; a new rental agreement would be a quote, 1-3 weeks | local gas supplier: argon cylinder rental and first fill (UHP, size 300) | 1 | $200.00 | not read: a call to the supplier | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | FT-0, Thu Jan 7 |
| G3 | Solenoid valve, bulkheads, 1/4 in. tube and fittings, slot nozzle, exh | ME Orders | [McMaster: 8077K237](https://www.mcmaster.com/8077K237/)<br>parts.csv: the rest of the row (not read today) | 1 | $330.00 (est.) | $173.09 each; 'Delivers tomorrow'<br>not read today: parts.csv's estimate for the rest, $156.91 | 1-2 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed) | FT-0, Mon Jan 4 |
| G4b | HEPA pressure-drop transmitter with LCD across the exhaust HEPA housin | ME Orders | [Kele (Dwyer): MSX-W12-IN-LCD](https://www.kele.com/product/pressure/dry-differential-pressure-transmitter-multi-range/dwyer/msx-w12-in-lcd)<br>[McMaster: 9179K14 (spare HEPA elements)](https://www.mcmaster.com/9179K14/)<br>+1 more | 1 | $382.26 (est.) | $254.80 (list $490.00); '26 IN STOCK'<br>$48.73 each; 'Delivers Friday'<br>(more lines in the CSV) | 2-5 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Tue Dec 29 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| G5b | Certified span gas for the trace O2 analyzer: 500 ppm O2 in N2, 105 L, | ME Orders | [Darley (GASCO): 70-SS-0.5 regulator, fixed 0.5 L/min, C-10](https://shop.darley.com/product/gasco-70-series-stainless-steel-calibration-gas-regulator-fixed-05-lpm-c10-70ss05/01t2E00000QZeXEQA1)<br>[Zoro (GASCO): 105ES-159-500 (500 ppm O2 in N2, 105 L)](https://www.zoro.com/search?q=105ES-159-500) | 1 | $530.94 (est.) | $409.95; 'Typically ships in 2 weeks'<br>a search result, not opened: $120.99 (Zoro's pages are blank through the lab Pi) | 10-13 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Thu Jan 7 - Tue Jan 12 | FT-0, Thu Jan 7 **late** |
| G6 | Percent-range O2 transmitter on the exhaust (4-20 mA): the trace analy | ME Orders | [Kele: Macurco OX-6](https://www.kele.com/product/sku?kid=OX6) | 1 | $747.45 | Today's price $747.45 (list $1,437.41); '3 IN STOCK' | 2-5 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Tue Dec 29 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| G6b | Box pressure transmitter with LCD, bidirectional +/-15 in. w.c. (+/-37 | ME Orders | Kele or DwyerOmega (Dwyer): Dwyer MSX-W24-IN-LCD | 1 | $254.80 (est.) | not read | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | FT-0, Thu Jan 7 |
| G7 | 3 x 24 VDC NC solenoid valves (argon low flow in dwells, slow vent, tr | ME Orders | ASCO class + McMaster: (not chosen) 3 x 24 VDC NC solenoid valves | 1 | $550.00 | not read: no part chosen | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | FT-0, Mon Jan 4 **late** |
| G9 | Purge diffuser low on one wall and a vent with a ball valve through th | ME Orders | McMaster: (not chosen) sintered 316 diffuser, vent ball valve | 1 | $135.00 | not read: no part chosen | not shown | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed; lead assumed) | FT-0, Thu Jan 7 |
| H1 | Cartridge heaters, 24 V 50 W, Ø6 x 20 mm (Ø40 bed: 2 in the plate, 2-4 | ME Orders | [LulzBot: KT-CP0013 (24 V 50 W cartridge)](https://buy.lulzbot.com/products/24v-50w-heater-cartridge-215mm) | 15 | $300.00 | $20.00; available (the store's product data; no stock count shown) | 3-6 | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Wed Dec 30 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| H2c | LRS-350-24 shelf (#408): 2 mm 5052-H32, one bend, 195 mm long; a 97 mm | ME Orders | [SendCutSend: LRS-350-24 shelf (2 mm 5052-H32, one bend)](https://sendcutsend.com/) | 1 | $25.00 | made piece: SendCutSend standard ships in 2-4 business days plus 2-3 days of free shipping (sendcutsend.com, read 21:54-22:02) | 4-7 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 - Mon Jan 4 | FT-0, Thu Jan 7 |
| H3 | Thermocouples (type K, 3), IP68 cable glands (6), high-temperature wir | ME Orders | McMaster: (not chosen) type K thermocouples, glands, high-temperature wire | 1 | $125.00 | not read: no part chosen | not shown | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed; lead assumed) | FT-0, Thu Jan 7 |
| M4 | FT-0 spreader bar: 48 x 12 x 30 mm, ground edge, cut from 1/2 x 1-1/4  | ME Orders | McMaster: (not chosen) ground O1 or 6061 flat stock | 1 | $55.00 | not read: no part chosen | not shown | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed; lead assumed) | FT-0, Thu Jan 7 |
| MON8 | Digitizer: 8 channels on one clock (photodiode, AE, laser gate, layer  | ME Orders | [Pico Technology: PicoScope 4824A](https://www.picotech.com/oscilloscope/4000/picoscope-4000-series) | 1 | $2,999 | series page read; no stock text in it (Dec 11: 'In stock. Available for despatch.', 'Shipped from Texas') | 3-6 | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Wed Dec 30 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| MON8b | PicoScope USB 3.0 cable: straight A to up-angle B, 1 m (the scope's B  | ME Orders | [L-com: CA3A-90UB-1M](https://www.l-com.com/usb-usb-30-right-angle-cable-assembly-up-angle-b-straight-a-connectors-1-meter) | 1 | $57.69 | $57.69; 'Available to Ship / 60' | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| P4 | Milligram balance for weighing out each build's powder and for the dos | ME Orders | [Zoro (Ohaus): Scout STX223 (30253006)](https://www.zoro.com/search?q=30253006) | 1 | $889.99 (est.) | a search result, not opened: $889.99 (Zoro); Transcat's own page shows no price ('Please contact Transcat Customer Service for availability') | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | FT-0, Thu Jan 7 |
| P5 | Sieve for recovered powder: 8 in. all-stainless No. 230 (63 µm) ASTM E | ME Orders | [Gilson: V8SF #230 (8 in. all-stainless, 63 µm)](https://www.globalgilson.com/8-inch-sieve-all-stainless-full-height-number-230)<br>[Gilson: V8SFXPN (8 in. stainless pan)](https://www.globalgilson.com/8-inch-sieve-all-stainless-full-height-number-230)<br>+1 more | 1 | $186.70 | $109.80 ('Compliance (Included)'); stock not shown<br>$50.10; stock not shown<br>(more lines in the CSV) | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | FT-0, Thu Jan 7 |
| S13 | Half-facepiece respirator, 3M 6502QL (medium; size at the fit test) | ME Orders | [Uline: H-9542 (3M 6502QL)](https://www.uline.com/Product/Detail/H-9542) | 2 | $86.00 | $43; 'IN STOCK / SHIPS TODAY' | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| S14 | P100 particulate filters, 3M 2091, 2 per pack | ME Orders | [Uline: S-17120 (3M 2091, pair)](https://www.uline.com/Product/Detail/S-17120) | 3 | $45.00 | $15; 'IN STOCK / SHIPS TODAY' | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| S15 | Flame-resistant lab coat, Bulwark KNL2 (Nomex IIIA, NFPA 2112, EN 1149 | ME Orders | [Global Industrial: Bulwark KNL2 FR lab coat (size per person)](https://www.globalindustrial.com/p/lab-coat-royal-blue-nomexaramid-l) | 2 | $259.90 | $129.95; 'Ships in 2 Business Days' | 4-7 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 - Mon Jan 4 | FT-0, Thu Jan 7 |
| S16 | Nitrile gloves, powder-free, 6 mil, blue (carton) | ME Orders | [Uline: S-9643L nitrile gloves (carton)](https://www.uline.com/Product/Detail/S-9643L) | 2 | $34.00 | $17 (minimum 2 cartons); 'IN STOCK / SHIPS TODAY' | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| S18 | Non-sparking powder tools: scoop 3 x 8 in. and stiff spatula, aluminum | ME Orders | [PartsSource: Ampco S-43 non-sparking scoop](https://www.partssource.com/parts/ampco-safety-tools/s43)<br>[PartsSource: Ampco S-91 non-sparking spatula](https://www.partssource.com/parts/ampco-safety-tools/s91?pspn=ps33atlpwat) | 1 | $387.35 | 'Your price: $262.22 each'; 'Ship date provided after order confirmation'<br>'Your price: $125.13 each'; 'Ships 12/17 - order by 06:30 PM' | 3-6 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Wed Dec 30 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| S21 | Sealed powder storage: steel cabinet (double wall, 17 x 17 x 22 in.) a | ME Orders | [Uline: S-7342 1 gal unlined paint can with lid (carton of 34)](https://www.uline.com/Product/Detail/S-7342)<br>[Uline: H-2569M countertop steel cabinet, 4 gal](https://www.uline.com/Product/ProductDetailRootItem?modelnumber=H-2569M) | 1 | $821.00 | $156 per carton; 'IN STOCK / SHIPS TODAY'<br>page loaded without its price table (Dec 12: $665.00) | 2-4 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| S22 | Argon cylinder restraint: two-cylinder wall brackets with a strap per  | ME Orders | [Uline: H-10677 two-cylinder wall bracket](https://www.uline.com/Product/Detail/H-10677) | 2 | $134.00 | $67 ($62 at 3+); 'IN STOCK SHIPS TODAY' | 2-4 | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| S23 | O2 monitor bump-test kit: 17.0 % O2 cylinder, regulator and test hood  | ME Orders | [JMAC Supply: Macurco OX-FTK bump-test kit](https://www.jmac.com/Macurco_OX_FTK_p/macurco-ox-ftk.htm) | 1 | $670.00 | $670.00 '+ Free Shipping'; no stock shown | not shown | Thu Dec 17 | Fri Dec 18 | Wed Dec 23 - Thu Jan 7 (lead assumed) | FT-0, Thu Jan 7 |
| S24 | Heat: heat-resistant gloves (Showa 8814, to 500 F; 2 pairs) and WARNIN | ME Orders | [Uline: S-13387L Showa 8814 (pair)](https://www.uline.com/Product/Detail/S-13387L)<br>parts.csv: the rest of the row (not read today) | 1 | $56.03 (est.) | $18; 'IN STOCK / SHIPS TODAY'<br>not read today: parts.csv's estimate for the rest, $20.03 | 2-4 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| G10c | FT-1's supply hose and the RMC-104's inlet adapters: welding-gas hose, | ME Orders | [McMaster: 50785K66](https://www.mcmaster.com/50785K66/)<br>[McMaster: 79215A713 (CGA 022 adapter)](https://www.mcmaster.com/79215A713/)<br>+1 more | 1 | $35.49 | $2.97 each; 'Delivers tomorrow'<br>$7.94 each; 'Delivers tomorrow'<br>(more lines in the CSV) | 1-2 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed) | FT-1, Mon Jan 11 |
| G2d | Cylinder pressure transducers, one a cylinder at the changeover's inle | ME Orders | [AutomationDirect: ProSense SPTD25-20-3000H](https://www.automationdirect.com/pn/SPTD25-20-3000H)<br>[AutomationDirect: CD12L-0B-020-A0 (M12 cable, 2 m)](https://www.automationdirect.com/pn/CD12L-0B-020-A0)<br>+1 more | 1 | $381.00 (est.) | $133.00; 'Backordered'; '45 more, earliest 12/30/2026'<br>$12.50; earliest 12/30/2026<br>(more lines in the CSV) | 8-11 (+ a line not shown) | Thu Dec 17 | Fri Dec 18 | Tue Jan 5 - Fri Jan 8 | FT-1, Mon Jan 11 |
| G5c | Spare trace O2 cell for the Alpha Omega Series 3000 | ME Orders | [Instrumart: Alpha Omega 3SEN](https://www.instrumart.com/products/45861/aoi-3sen-replacement-sensor) | 1 | $572.00 | $572.00; '1 in stock' | 2-5 | Wed Dec 30 | Fri Dec 18 | Tue Dec 22 - Tue Dec 29 (Jan 4 if 350 EB is closed) | FT-1, Mon Jan 11 |
| F1 | 6061 deck plate, well block, plates, rod tube, seals, fasteners | ME Orders | McMaster: (various) 6061 deck plate, well block, plates, rod, tube, seals, fasteners | 1 | $475.00 | the stock for the made pieces: see the stock table | 1-2 | Mon Jan 4 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| G4 | Exhaust HEPA housing and element | ME Orders | [McMaster: 5169K72](https://www.mcmaster.com/5169K72/)<br>[McMaster: 9179K14](https://www.mcmaster.com/9179K14/) | 1 | $156.57 | $107.84 each; 'Delivers tomorrow'<br>$48.73 each; 'Delivers tomorrow' | 1-2 | Mon Jan 4 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| H4 | Thermal break and wiper: Macor standoffs, radiation shield, fiberglass | ME Orders | [McMaster: 8489K75 (Macor)](https://www.mcmaster.com/8489K75/) | 1 | $68.59 | $68.59 each; 'Delivers tomorrow' | 1-2 | Mon Jan 4 | Fri Dec 18 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed) | FT-0, Thu Jan 7 |
| C3b | MCC 118 analog HAT (8 inputs, +/-10 V, 12-bit) for the cylinder transd | ME Orders | [Digilent: MCC 118 (SKU 6069-410-000)](https://digilent.com/shop/mcc-118-128-voltage-measurement-daq-hat-for-raspberry-pi/) | 1 | $102.00 | $102.00 for the MCC 118 (SKU 6069-410-000); DigiKey 805, Mouser 477 in stock (pareto/controls/reads.csv, read through the lab Pi rig) | 2-4 | Mon Jan 4 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-1, Mon Jan 11 |
| E7 | 120 mm box fan: ebm-papst 4414 F (24 VDC, 7.4 W, 170 m3/h) with an LZ3 | ME Orders | [Digi-Key: ebm-papst 4414 F (381-2954-ND)](https://www.digikey.com/en/products/detail/ebm-papst-inc/4414F/441379) | 1 | $42.12 | $42.12; 'In-Stock: 182'; 'Manufacturer Standard Lead Time 14 Weeks' | 2-4 | Mon Jan 4 | Fri Dec 18 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) | FT-1, Mon Jan 11 |

## 3. Wait: each row hangs on one decision

| decision | id | item | via | vendor: part number (link) | price today | stock and lead today | lead, bd | first needed | decide by | in hand if approved Dec 17 |
|---|---|---|---|---|---|---|---|---|---|---|
| EHS: where 22 lb of aluminum powder may be kept (NFPA 660's notice and written plan from 5 lb); in stock, ships the next day | P2 | Build powder for the first builds: AlSi10Mg, 20-63 µm, gas-a | ME Orders | [Additive Plus (Carpenter Additive): PowderRange AlSi10Mg 20-63 µm, 10 kg (2 x 5 kg)](https://additiveplus.com/product/aluminum-alloy-powder-alsi10mg-lpbf-compatible-10-kg-22-lbs/)<br>Additive Plus: hazmat ground freight (UN 1309 or UN 1396) | $930.00 (est.) | '$830 per 10 kg ($83.00/kg)'; 'IN STOCK'; 'Order today → ships by Dec 18'; 'COA on request'<br>not read: estimate $50-150 (lean/prices.csv) | 2-5 | FT-0, Thu Jan 7 | Thu Dec 17 | Tue Dec 22 - Tue Dec 29 (Jan 4 if 350 EB is closed) |
| Facilities' answers on the chilled-water tie-in (spare flow, tap point, PEX or copper, backflow) | L10w | Building chilled-water loop in place of L10 for a water-cool | ME Orders: several vendors' parts (cooling/parts-loop.csv), each its own order, once Facilities answers; Facilities' own work order is separate | [various (cooling/parts-loop.csv): 36 lines, 34 bought; slowest read: W13 Bürkert 6213 via Tameson](https://tameson.com/products/267215-solenoid-valve-2-2-way-1-2-inch-brass-nbr-0-10bar-24vdc) | $3,500 | W13 $204.05, 'Ships in 10d', 'Expected delivery in 12-13 business days'; W1 heat exchanger $108.96 'In stock'; W7 Belimo B209 $73.35 'In stock (47 un… | 12-13 | S2, Mon Jan 4 | Thu Dec 17 (too late for the break if bought) | Mon Jan 11 - Tue Jan 12 |
| a blast cabinet in 117 EB already | P6 | Glass-bead blast cabinet for the substrate discs and plates  | ME Orders | [McMaster: 3464K11](https://www.mcmaster.com/3464K11/) | $1,228 | $1,228.45 each; 'Delivers Monday via freight' | 2-3 | FT-0, Thu Jan 7 | Thu Dec 17 | Mon Dec 28 - Tue Dec 29 (Jan 4 if 350 EB is closed; freight, through the ELLB dock) |
| a glovebox free in the lab | P1 | Inert glovebox for powder loading (if the lab has none free) | ME Orders | [Cleatech: 2100-2-E glovebox](https://www.cleatech.com/product/isolation-laboratory-gloveboxes/) | $2,730 | '$2,730.00'; 'To Request A Quote, Choose The Required Options' | not shown | FT-0, Thu Jan 7 | Thu Dec 17 (too late for the break if bought) | Tue Dec 29 - Mon Jan 11 (lead assumed; freight, through the ELLB dock) |
| a spare PC with a free PCIe slot in the lab | C1 | PC with a free PCIe slot (Windows) for the RTC4 | ME Orders: only if the lab has no spare: ME Orders if BYU lets the office buy a PC on the card; through BYU's computer purchasing it would be a requisition, 1-3 weeks more | [Dell: Dell Pro Tower QCT1250](https://www.dell.com/en-us/shop/desktop-computers/spd/dellprotowerqct1250) | $980.00 | Dell Price $980.00 (Core i5-14500, 8 GB, 256 GB SSD, Windows 11 Pro); 'Add to Cart'; 'Get it free by Friday, Jan 8' (to 84601); banner 'Last Chance f… | 12 | S1, Mon Dec 28 | Thu Dec 17 (too late for the break if bought) | Mon Jan 11 |
| a vacuum oven to 200 C in the lab already (MTI shows 1 left) | P3 | Vacuum drying oven for the powder (25 L, to 200 C, KF25 port | ME Orders | [MTI: DZF-6020 vacuum oven (DZF6020V110, 110 V, ETL)](https://mtixtl.com/products/dzf6020ft4)<br>(not chosen): two-stage rotary-vane pump, KF25 hose, oil-mist filter | $2,598 (est.) | $1,798.00; 'Low stock: 1 left'; no ship time shown<br>not read: estimate $600-1,000 | not shown | FT-0, Thu Jan 7 | Thu Dec 17 (too late for the break if bought) | Wed Dec 23 - Thu Jan 7 (lead assumed) |
| acoustic emission: not needed for first coupons | MON5 | Acoustic emission: resonant 150 kHz sensor with integrated p | ME Orders | [eBay: PXR15 acoustic emission sensor, eBay 168624831133](https://www.ebay.com/itm/168624831133)<br>parts.csv: the rest of the row (not read today) | $505.00 (est.) | US $267.30 or Best Offer<br>not read today: parts.csv's estimate for the rest, $237.70 | not shown | FT-1, Mon Jan 11 | Thu Dec 17 (too late for the break if bought) | Wed Dec 23 - Thu Jan 7 (lead assumed) |
| the T3 bed | F1e | Wire EDM of the T3 block's 112.2 x 51.2 mm R5 bore and its 5 | quote or PO: a wire-EDM quote | (not chosen): wire EDM of the T3 block's bore and slot (quote) | $350.00 | not read: a quote | not shown | FT-1, Mon Jan 11 | Thu Dec 17 (too late for the break if bought) | Wed Jan 20 - Fri Jan 29 (Feb 5 if the requisition takes 3 weeks; lead assumed) |
| the T3 bed | F1t | FT-1T3 stock: 6061 for the T3 block (2 x 4 x 6 in.), platen  | ME Orders | [Speedy Metals: 6061 for the T3 block, platen and the rest](https://www.speedymetals.com/) | $420.75 | 'our current estimated lead time is 2-3 business days' | 4-7 | FT-1, Mon Jan 11 | Thu Dec 17 | Mon Dec 28 - Mon Jan 4 |
| the T3 bed | G2b | Second size-300 argon cylinder (rental and fill) and a two-c | ME Orders: as G2 | local gas supplier: second argon cylinder and a two-cylinder manifold (quote) | $260.00 | not read: a call to the supplier | not shown | FT-1, Mon Jan 11 | Thu Dec 17 (too late for the break if bought) | Wed Dec 23 - Thu Jan 7 (lead assumed) |
| the T3 bed | G2c | Automatic changeover for two size-300 argon cylinders (semi- | ME Orders | [Grainger (Harris): Harris gas switchover system, Grainger KH2004 (matches SG 900 BR 1R 1L 580)](https://www.grainger.com/search?searchQuery=KH2004) | $1,974 (est.) | a search result, not opened: $1,973.99 (Grainger KH2004, 'Harris Gas Switchover System, Argon, Helium, Nitrogen'); Grainger's and Zoro's pages were b… | not shown | FT-1, Mon Jan 11 | Thu Dec 17 (too late for the break if bought) | Wed Dec 23 - Thu Jan 7 (lead assumed) |
| the T3 bed | G3b | FT-1T3's gas plumbing: main solenoid (as G3), 3/8 in. 304 fe | ME Orders | [McMaster + Speedy Metals + Raptor Supplies: 8077K237 + Brennan fittings + 3/8 in. 304 tube](https://www.mcmaster.com/8077K237/) | $1,000 | 8077K237 $173.09 'Delivers tomorrow' (read for G3); the Brennan fitting page didn't load | not shown | FT-1, Mon Jan 11 | Thu Dec 17 (too late for the break if bought) | Wed Dec 23 - Thu Jan 7 (lead assumed) |
| the T3 bed | MON1b | 8 mm C-mount lens for the layer camera on FT-1's 112 x 51 pl | ME Orders | [Machine Vision Direct: Computar M0814-MP2](https://machinevisiondirect.com/products/computar-m0814-mp2) | $164.00 | Sale $164.00 (regular $250.00); no stock shown | not shown | FT-1, Mon Jan 11 | Thu Dec 17 (too late for the break if bought) | Wed Dec 23 - Thu Jan 7 (lead assumed) |
| the feed piston (issue 422): a rising piston may replace the hopper | M3 | Moving hopper and blade: bent 304 sheet hopper (MK-08a/b, MK | ME Orders | McMaster / SendCutSend: (made) hopper + LJ Device QFF-130DHVZ-12290 + ties + cable | $80.00 | not read: waits on the feed-piston decision | not shown | FT-1, Mon Jan 11 | Thu Dec 17 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed; lead assumed) |
| the sample-flow test on G5 (box pressure alone may be enough) | G8 | Sample pump for the trace analyzer, if the box's +5-10 mbar  | ME Orders | [Instrumart: Alpha Omega PMP-24 sample pump](https://www.instrumart.com/products/45835/aoi-pmp-24-sample-pump) | $791.00 | $791.00; 'Usually ships in 6-8 weeks' | 30-40 | FT-0, Thu Jan 7 | Thu Dec 17 (too late for the break if bought) | Fri Feb 5 - Fri Feb 19 |
| what CB 154 already has (EHS) | S27 | First aid: ANSI Z308.1 Class B kit (metal case) and a burn k | ME Orders | [Uline: H-6470 first aid kit, Class B](https://www.uline.com/Product/Detail/H-6470) | $217.00 | $217; 'IN STOCK / SHIPS TODAY' | 2-4 | S1, Mon Dec 28 | Thu Dec 17 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) |
| what CB 154 already has (EHS) | S28 | Eyewash: self-contained gravity station, 15 min flow, ANSI Z | ME Orders | [Uline: H-9832 eyewash station](https://www.uline.com/Product/Detail/H-9832) | $250.00 | $250; 'IN STOCK / SHIPS TODAY' | 2-4 | FT-0, Thu Jan 7 | Thu Dec 17 | Tue Dec 22 - Mon Dec 28 (Jan 4 if 350 EB is closed) |
| what CB 154 already has (EHS) | S4 | Room O2-deficiency monitor | ME Orders | [JMAC Supply: Macurco OX-6 (room monitor)](https://jmac.com/Macurco_OX_6_p/macurco-ox-6.htm) | $553.50 | 'Now: $553.50'; '+ Free Shipping'; 'Limited Stock' (no count shown) | 2-5 | FT-0, Thu Jan 7 | Thu Dec 17 | Tue Dec 22 - Tue Dec 29 (Jan 4 if 350 EB is closed) |
| what CB 154 already has (EHS) | S20 | Vacuum listed for combustible metal dust (Class II Div 1 Gro | ME Orders | [McMaster: 5572N116 (NFPA 484, air-powered)](https://www.mcmaster.com/products/hazardous-location-vacuums/) | $3,190 | table: '5572N116 $3,189.78' (no lead in the table) | 1-3 | FT-0, Thu Jan 7 | Wed Dec 30 | Mon Dec 21 - Wed Dec 23 (Jan 4 if 350 EB is closed) |
| what CB 154 already has (EHS) | S3 | Class D extinguisher | ME Orders | [McMaster: 6435T23 Class D extinguisher](https://www.mcmaster.com/6435T23/) | $920.22 | $920.22 each; 'Delivers Friday' | 2-3 | FT-0, Thu Jan 7 | Wed Dec 30 | Tue Dec 22 - Wed Dec 23 (Jan 4 if 350 EB is closed) |
| the T3 bed | H4b | Four more ceramic standoffs under the T3 block: a second 5/1 | ME Orders | [McMaster: 8489K75 (Macor)](https://www.mcmaster.com/8489K75/) | $68.59 | $68.59 each; 'Delivers tomorrow' (read for H4) | 1-2 | FT-1, Mon Jan 11 | Wed Jan 6 | Mon Dec 21 - Tue Dec 22 (Jan 4 if 350 EB is closed) |

The 208/240 V circuit for the laser is still open with Facilities. It isn't an order, but it gates L1's first emission
inside its 30-day guarantee.

## 4. Dropped

- **L10, the recirculating chiller.** The laser is cooled from the building's chilled water (Sterling, 2026-12-16).
  The L10w loop (`cooling/parts-loop.csv`) replaces it and waits on Facilities (section 3).

## 5. Outside-cut pieces

These are the pieces the shop plan (PR 466's recommended mix) sends out. Prices are the standard-lead quotes in
`../../pareto/byu-built/make_buy.csv`. Approve them with the S1 parts on Dec 17; the office places them Friday, and
the shops' clocks start then. OSH Cut is in Spanish Fork, and its will-call pickup saves the shipping days and skips
350 EB. Xometry's holiday dates for CNC and sheet metal (order by 12/9) have passed. Even so, on the Dec 17 re-quote
(section 5b) its standard tier still has the six CNC pieces in by Dec 28, for about $2,500; the plan takes economy,
in by Jan 4.

| piece | state | vendor | price | lead, bd | approve | placed | in hand by | waits on |
|---|---|---|---|---|---|---|---|---|
| MK-01 Box deck plate 306 x 245 (X-LSM150B, both beds, on the  | S1 | OSH Cut | $160.11 | 2-4 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 |  |
| MK-09a Scan-head flange plate (on the head's entrance face, be | S1 | OSH Cut | $110.16 | 2-4 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 |  |
| MK-09d Head-plate top flange on both cross-beams | S1 | OSH Cut | $97.08 | 2-4 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 |  |
| MK-09f Head far-side support plate, between both cross-beams ( | S1 | OSH Cut | $74.52 | 2-4 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 |  |
| MK-09e Head-plate gusset, full triangle (1) | S1 | SendCutSend | $13.87 | 4-7 | Thu Dec 17 | Fri Dec 18 | Mon Jan 4 |  |
| MK-18b Target plate 80 x 80 x 1/8 in., black anodized | S1 | SendCutSend | $17.70 | 4-7 | Thu Dec 17 | Fri Dec 18 | Mon Jan 4 |  |
| MK-22a Coaxial branch plate: SM1 bore and 30 mm cage on the mi | S1 | SendCutSend | $10.89 | 4-7 | Thu Dec 17 | Fri Dec 18 | Mon Jan 4 |  |
| MK-02c Inner clamp ring Ø120 (box) | S2 | OSH Cut | $32.88 | 2-4 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 |  |
| MK-02e Cover-slide holder cover Ø120 (box, 26.6 tall) | S2 | OSH Cut | $43.21 | 2-4 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 |  |
| MK-02d Cover-slide holder base Ø120, Ø92 opening (box; slide p | S2 | SendCutSend | $33.45 | 4-7 | Thu Dec 17 | Fri Dec 18 | Mon Jan 4 |  |
| MK-17 FT-0 rod collar (buy) | FT-0 | Ruland | $6.26 | 2-4 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 (Jan 4 if 350 EB is closed) |  |
| MK-11a Slot nozzle 45 x 4 | FT-0 | SendCutSend | $9.31 | 4-7 | Thu Dec 17 | Fri Dec 18 | Mon Jan 4 |  |
| MK-11b Exhaust collector | FT-0 | SendCutSend | $7.43 | 4-7 | Thu Dec 17 | Fri Dec 18 | Mon Jan 4 |  |
| MK-16 Overflow cup | FT-0 | SendCutSend | $1.23 | 4-7 | Thu Dec 17 | Fri Dec 18 | Mon Jan 4 |  |
| MK-08e Carriage bracket (L: 6 mm foot on the X-LSM100B carriag | FT-1 | OSH Cut | $14.45 | 2-4 | - | - | - | the feed piston (issue 422) |
| MK-12 Stage shield, X-LSM150B (box) (217 long) | FT-1 | OSH Cut | $22.68 | 2-4 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 |  |
| MK-15a Piston-stage bracket plate | FT-1 | OSH Cut | $93.80 | 2-4 | Thu Dec 17 | Fri Dec 18 | Mon Dec 28 |  |
| MK-08a Hopper wall A (with both end walls) | FT-1 | SendCutSend | $3.74 | 4-7 | - | - | - | the feed piston (issue 422) |
| MK-08b Hopper wall B (with rivet flanges) | FT-1 | SendCutSend | $2.59 | 4-7 | - | - | - | the feed piston (issue 422) |
| MK-08c Cord clamp | FT-1 | SendCutSend | $7.32 | 4-7 | - | - | - | the feed piston (issue 422) |
| MK-08d Hopper arm, Ø40 (X-LSM150B, 68 long) | FT-1 | SendCutSend | $4.83 | 4-7 | - | - | - | the feed piston (issue 422) |
| MK-15b Piston-stage riser | FT-1 | SendCutSend | $68.87 | 4-7 | Thu Dec 17 | Fri Dec 18 | Mon Jan 4 |  |
| MK-15d AE sensor hold-down (MON5): bent sheet bridge over the  | FT-1 | SendCutSend | $15.98 | 4-7 | - | - | - | MON5 (acoustic emission) |
| MK-28e T3 carriage bracket (L: 6 mm foot on the X-LSM150B carr | FT-1T3 | OSH Cut | $18.02 | 2-4 | - | - | - | the T3 bed |
| MK-29d Hopper outlet inserts, 30 mm (2 blocks for the Ø40 hopp | FT-1T3 | OSH Cut | $6.88 | 2-4 | - | - | - | the T3 bed |
| MK-28a T3 hopper wall A (with both end walls) | FT-1T3 | SendCutSend | $9.62 | 4-7 | - | - | - | the T3 bed |
| MK-28b T3 hopper wall B (with rivet flanges) | FT-1T3 | SendCutSend | $5.82 | 4-7 | - | - | - | the T3 bed |
| MK-28c T3 cord clamp (4 x 57 x 40.5, screwed to wall A above t | FT-1T3 | SendCutSend | $21.10 | 4-7 | - | - | - | the T3 bed |
| MK-28d T3 hopper arm (54 long) | FT-1T3 | SendCutSend | $4.08 | 4-7 | - | - | - | the T3 bed |
| MK-30 T3 overflow cup (inside 7.4 x 58 x 20.7) | FT-1T3 | SendCutSend | $1.39 | 4-7 | - | - | - | the T3 bed |
| MK-27f Deflector pin, Ø4 x 12 dowel (m6) in the plenum on the  | FT-1T3 | Zoro | $8.99 | 3-7 | - | - | - | the T3 bed |
| MK-12b Stage shield, X-LSM100B (cube) (166 long) | FT-1V | SendCutSend | $25.38 | 4-7 | - | - | - | after the break (FT-1V) |

## 5b. CNC pieces bought outside (follow-up of Dec 16: no shop access Dec 18 - Jan 5)

Josh heard on Dec 16 that neither 101 CTB nor 117 EB will have staff over the break, so the CNC pieces on the path to
FT-1 can't be made before Wed Jan 6. [`cnc_compare.py`](cnc_compare.py) weighs each one three ways
([`out/cnc-compare.md`](out/cnc-compare.md)): SendCutSend CNC ordered now (today's price and date, read live with no
login: [`out/sendcutsend-cnc-2026-12-16.csv`](out/sendcutsend-cnc-2026-12-16.csv)); Xometry ordered now; or made in
117 EB from Jan 6. SendCutSend machines 6061-T6 only, from the model, to ±.005″ overall, and doesn't tap unless asked: it
suits the pieces with no tighter callout.

The six pieces Xometry makes were quoted again at 01:46-01:54 UTC on Dec 17, through the lab's Pi rig, as one quote
(Q45-2968-7519) with each piece's drawing and callouts
([`out/xometry-requote-2026-12-17.csv`](out/xometry-requote-2026-12-17.csv), from
[`../fab/out/xometry/results/10-dec17-requote.json`](../fab/out/xometry/results/10-dec17-requote.json)). For an order
placed Dec 17, Xometry's own estimate is Jan 4 for its economy and domestic economy tiers and Dec 28 for standard. The
table takes those dates, a working day later for the office's Friday order. The cheapest tier, economy, is in time
either way: about $1,500 for all six. It is made outside the US, so allow for customs; US-made domestic economy is
about $2,000 with the same date. The quote is in Sterling's Xometry account with every callout set, and nothing was
ordered. Set MK-05's quantity to 10 before checkout: the quote ended at 1, though its prices at 10 were read. Xometry
showed every price as 30-43 % off a list price ("Save $82.04" on MK-02a's economy). No promo code was entered, so
check the total at checkout. The other pieces keep their Dec 11 quotes.

| piece | state | buy from | qty | price | approve | in hand through ME Orders (placed Fri Dec 18) | on the card (placed Thu Dec 17) | then, at the bench | why |
|---|---|---|---:|---:|---|---|---|---|---|
| MK-09c Angle brackets, plates to the cross-beams… | S1 | SendCutSend | 4 | $531.28 | Thu Dec 17 (the office places it by 12:00 PM PT Friday) | Wed Dec 23 | Tue Dec 22 | deburr and check | holds its tolerances and arrives Wed Dec 23, before Jan 4 (Xometry's economy is $183 but arrives about Jan 7) |
| MK-09g Head-plate gussets over the input stack… | S1 | SendCutSend | 2 | $96.08 | Thu Dec 17 (the office places it by 12:00 PM PT Friday) | Wed Dec 23 | Tue Dec 22 | deburr, tap 3 holes by hand, check | holds its tolerances and arrives Wed Dec 23, before Jan 4 |
| MK-02a Window ring Ø120, Ø100.5 seat (box) | S2 | Xometry, economy | 1 | $195.81 (Dec 17) | Thu Dec 17, on quote Q45-2968-7519 | about Tue Jan 5 | about Mon Jan 4 | deburr and check | economy arrives about Tue Jan 5 for $196; the shop would finish it Thu Jan 7, after Jan 6, for 4.6 h |
| MK-02b Window retaining flange Ø120… | S2 | Xometry, economy | 1 | $194.57 (Dec 17) | Thu Dec 17, on quote Q45-2968-7519 | about Tue Jan 5 | about Mon Jan 4 | deburr and check | economy arrives about Tue Jan 5 for $195; the shop would finish it Thu Jan 7, after Jan 6, for 3.9 h |
| MK-04 Heater plate | FT-0 | Xometry, economy | 1 | $222.23 (Dec 17) | Thu Dec 17, on quote Q45-2968-7519 | about Tue Jan 5 | about Mon Jan 4 | deburr and check | economy arrives about Tue Jan 5 for $222; the shop would finish it Fri Jan 8, after Jan 7, for 7.0 h |
| MK-05 Substrate discs (10) | FT-0 | Xometry, economy | 10 | $268.17 (Dec 17) | Thu Dec 17, on quote Q45-2968-7519 | about Tue Jan 5 | about Mon Jan 4 | deburr and check | economy arrives about Tue Jan 5 for $268; the shop would finish it Fri Jan 8, after Jan 7, for 5.1 h |
| MK-07 Rod gland plate, 2 x AS568-112 rod seals | FT-0 | Xometry, economy | 1 | $203.46 (Dec 17) | Thu Dec 17, on quote Q45-2968-7519 | about Tue Jan 5 | about Mon Jan 4 | deburr and check | economy arrives about Tue Jan 5 for $203; the shop would finish it Fri Jan 8, after Jan 7, for 6.1 h |
| MK-03 Well block, 40.00 H7 bore | FT-0 | Xometry, economy | 1 | $250.57 (Dec 17) | Thu Dec 17, on quote Q45-2968-7519 | about Tue Jan 5 | about Mon Jan 4 | deburr and check | economy arrives about Tue Jan 5 for $251; the shop would finish it Fri Jan 8, after Jan 7, for 5.4 h |

Kept for the shop in January (117 EB from Wed Jan 6):

- **MK-22b** Collimator adapter on the hurrySCAN's input plate: 84 mm… (S1, 5.2 h expected): its bore is cut to the collimator's measured diameter + 0.10 (the drawing), and the collimator comes with the laser (L1, about Dec 30).
- **MK-10a** Beam tube center section, long (box), Ø95 (108.9 long)… (S2, 6.6 h expected): the shop finishes it Thu Jan 7, 1 working day after Jan 6; the cheapest Xometry tier in time costs about $1,000.
- **MK-10c** Lens collar with the tube's upper spigot Ø87 (box) (S2, 5.4 h expected): the shop finishes it Thu Jan 7, 1 working day after Jan 6; the cheapest Xometry tier in time costs $708.
- **MK-06a** Piston rod, box (84.6 long) (FT-0, 6.4 h expected): the shop finishes it Fri Jan 8, 1 working day after Jan 7; the cheapest Xometry tier in time costs $688.
- **MK-03s** Macor standoffs (4) (FT-0, 2.2 h expected): the shop finishes it Fri Jan 8, 1 working day after Jan 7.
- **MK-19b** Camera port block: Ø50 flange, Ø30.5 boss bored Ø23 along… (FT-0, 3.4 h expected): the shop finishes it Fri Jan 8 (anodized after first tracks), 1 working day after Jan 7; the cheapest Xometry tier in time costs about $2,500.
- **MK-21a** Light-port block: 46 x 46 x 6 flange, Ø36 boss bored Ø22… (FT-0, 3.5 h expected): the shop finishes it Mon Jan 11 (anodized after first tracks), 2 working days after Jan 7; the cheapest Xometry tier in time costs about $1,500.
- **MK-15c** Rod-end block: rod clamp, lead pocket, AE face (FT-1, 6.8 h expected): the shop finishes it Mon Jan 11, by Jan 11; Xometry's economy ($244, about Jan 11) is the fallback if January's shop time runs short.

## 6. Stock for the pieces made in the shop

Approve this on Dec 17. The part numbers are Speedy Metals' cut-to-length bars, as `bom-full`'s stock rows have them
and the $35,000 cap counts them; McMaster's, read in the last column, are the fallback and cost more (issue 495,
[`../supply/README.md`](../supply/README.md) §6-7). It is needed by Wed Jan 6, when 117 EB opens. Speedy's lead wasn't
read: check it at checkout, and order McMaster's number for any size that can't make Jan 6. From McMaster, an order the
office places Friday is in hand Mon Dec 21 - Tue Dec 22 (Mon Jan 4 if 350 EB is closed). If 101 CTB's Dec 21 session
happens, MK-06a's 304 tube and MK-10a's 6061 tube must be in hand on Fri Dec 18, and only McMaster on Sterling's card on
Thursday can get them there. Neither tube's delivery date was read, so check that the page says "Delivers tomorrow"
before paying. The pieces now bought outside (section 5b) and those printed on the lab's H2D need no stock. Every
McMaster page that was read on Dec 16 said "Delivers tomorrow". Under the cap, the camera's and the lights' port blocks
(MK-19b, MK-21a) are made later, with the camera and the lights (`../lean/README.md`), so p-2464 waits and p-2467 is
cut 3 in. long now, for MK-29a's sleeve ([`../budget-35k/decisions.csv`](../budget-35k/decisions.csv)).

| stock | part number | pieces | first needed | read today |
|---|---|---|---|---|
| 6061 bar 3-1/2 x 3-1/2 in. (88.9 square) sawn 40 long: 2.4 mm a side over the 84 | Speedy Metals p-2507 (6061-T6511 3-1/2 in. square bar, cut to length;  | MK-22b | S1 | 8975K571: $82.33 each; 'Delivers Friday' |
| 6061 round tube 4 x 1/4 in. wall (101.6 x 6.35; ID 88.9), the OD turned to 95.25 | Speedy Metals p-4630 (6061-T6 round tube 4 in. OD x 0.250 in. wall, cu | MK-10a | S2 | 9056K51: $50.12 for 1/2 ft (McMaster's table; delivery not shown) |
| 1-3/4 in. 6061 plate (44.45), 140 x 140 | Speedy Metals p-2335 (6061-T6511 flat bar 1-3/4 x 5-1/2 in., cut to le | MK-10c | S2 | 89155K974: $75.04 (McMaster's table; its 6 x 12 in. size, 89155K194, $131.09, 'Delivers Friday') |
| 6061 round bar 3-1/2 in. (88.9), the OD as extruded, sawn 31 long | Speedy Metals p-2472 (6061-T6511 round bar 3-1/2 in., cut to length, 2 | MK-31 | S2 | p-2472: $9.43 an inch, cut to length (bom-full/reads.csv, read Dec 16; not re-read today) |
| McMaster 8489K75 Macor rod, 5/16 in. x 6 in. (parts.csv H4) | McMaster 8489K75 | MK-03s | FT-0 | 8489K75 (Macor): $68.59 each; 'Delivers tomorrow' |
| seamless 304 tube, 1/2 in. OD x 0.035 in. wall (12.70 x 0.89), cut 89 long | Speedy Metals pc-4469 (304 tube 1/2 in. OD x 0.035 in. wall, cut to le | MK-06a | FT-0 | 89895K744: $11.88 for 1 ft (McMaster's table; delivery not shown) |
| 6061 round bar 2 in. (50.8), 50 long each | Speedy Metals p-2464 (6061-T6511 round bar 2 in., cut to length; bom-f | MK-19b | FT-0 | 8974K71: $28.13 for 1/2 ft (McMaster's table; delivery not shown) |
| 6061 round bar 2.5 in. (63.5), 50 long each | Speedy Metals p-2467 (6061-T6511 round bar 2.5 in., cut to length; bom | MK-21a | FT-0 | 8974K77: $46.75 for 1/2 ft (McMaster's table; delivery not shown) |
| 6061 bar 1-3/4 x 1-3/4 in. (44.45 square) sawn 70 long (neither Speedy nor McMas | Speedy Metals p-2501 (6061-T6511 1-3/4 in. square bar, cut to length;  | MK-15c | FT-1 | 9008K51: $31.68 for 1/2 ft (McMaster's table; delivery not shown) |

## 7. Gauges for the shop's checks

From `../../tooling-bom.csv`. The thread gauges are needed from the first holes tapped in the shop (117 EB, from
Jan 6), and the bore gauge for MK-03 (FT-0). The first tapped holes of all are MK-09g's three M5 holes, tapped by hand
at the bench on Wed Dec 23. The M5 gauge (K7, McMaster 23585A119, $144.43) is set to 0 in `tooling-bom.csv`, so check
those holes with an M5 screw, or add K7 to the order.

| id | gauge | McMaster | buy | for | first needed | price, stock and lead today |
|---|---|---|---|---|---|---|
| K1 | Dial bore gauge 35-60 mm (Mitutoyo 511-722) | [20685A14](https://www.mcmaster.com/20685A14/) | buy | MK-03's Ø40 H7 bore | FT-0 | $436.04 each; 'Delivers tomorrow' |
| K5 | Thread plug gauge M3x0.5 6H | [23585A111](https://www.mcmaster.com/23585A111/) | buy | M3 tapped holes | S1 | page loaded without product content twice (22:31, 22:38); not read |
| K6 | Thread plug gauge M4x0.7 6H | [23585A115](https://www.mcmaster.com/23585A115/) | buy | M4 tapped holes | S1 | $144.43 each; 'Delivers in 7-8 weeks' |
| K8 | Thread plug gauge M6x1 6H | [23585A121](https://www.mcmaster.com/23585A121/) | buy | M6 tapped holes | S1 | $113.45 each; 'Delivers tomorrow' |
| K11 | Surface roughness comparator plate | [8555T12](https://www.mcmaster.com/8555T12/) | buy | seal faces' Ra (MK-02a) | S2 | $128.13 each; 'Delivers tomorrow' |
| K2 | Outside micrometer set 0-4 in. | [5698N12](https://www.mcmaster.com/5698N12/) | only if 117 EB has none | general | S1 | $592.76 each; 'Delivers Friday' |
| K3 | Telescoping gauge set 5/16-6 in. | [6743A38](https://www.mcmaster.com/6743A38/) | only if 117 EB has none | bores | S2 | $114.02 each; 'Delivers tomorrow' |
| K12 | Test indicator 0.0001 in. (Interapid 313B-3) | [19515A53](https://www.mcmaster.com/19515A53/) | only if 117 EB has none | setups | S1 | $643.16 each (was $543.11 on Nov 20); 'Delivers in up to 7 weeks' |

## 8. Holiday closures and shipping cut-offs

The days that are both BYU workdays and carrier delivery days are Dec 17-18, Dec 21-23, Dec 28-30 and Jan 4-6.

| who | closed | cut-offs and lead times (as the page says) | source (read UTC, Dec 16) |
|---|---|---|---|
| ME office (350 EB) | unknown over the break: the question in section 0 | places approved orders during office hours, often the next business day; packages are picked up there | Sterling's comment of Dec 17 (00:22 UTC) |
| BYU | Dec 24-25 and Dec 31 - Jan 1, and Mon Jan 18 (HR holiday schedule); Mail Services (parcels; Mon-Fri 8:15-5:15) closed the same days; LTL and freight over 70 lb go to the ELLB dock, 2350 N Freedom Blvd | Purchasing: Workday requisitions "approximately 10 days"; P-card "Per-transaction limit: Up to $3,500" | [HR](https://hrs.byu.edu/holiday-schedule), [Purchasing](https://purchasing.byu.edu/encumbrances), [P-cards](https://purchasing.byu.edu/purchasing-cards), [Mail](https://print-mail.byu.edu/mail) (21:53-22:02) |
| OSH Cut (Spanish Fork) | not stated; shop 8 AM-4 PM MT, Mon-Fri | standard "about 3 business days", "as quick as 1 business day"; Priority Rush next day; will-call pickup | [oshcut.com](https://www.oshcut.com/), [FAQ](https://www.oshcut.com/faq) (21:54-22:01) |
| SendCutSend | not stated | "Cutoff time: 12:00 PM PT, Monday-Friday"; Standard ships in 2-4 business days, Fast 1-3, Faster 1-2 + overnight, Fastest within 24 h; free 2-3 day shipping up to 19 lb | [processing](https://sendcutsend.com/sendcutsend-processing-times/), [shipping](https://sendcutsend.com/shipping/) (21:54-22:02) |
| Xometry | not stated | to receive by 12/31: CNC and sheet metal order by 12/9 (passed), metal 3D printing 12/10, sheet cutting 12/16, plastic 3D printing 12/18 | [holiday page](https://www.xometry.com/holiday-promotion/) (21:53) |
| Zaber | Dec 25, Dec 28, Jan 1; "limited service from Dec 24 - Jan 1" | "lead times may be longer than advertised until Jan 4, 2027"; product pages "Lead Time: 1-5 Days" | [zaber.com/products](https://www.zaber.com/products) (21:56; on every Zaber page read at 22:05) |
| Uline | Dec 24 and Dec 25 (the 2026 list) | ships the same day if ordered by 6 PM local branch time, Mon-Fri; "No orders will be shipped or delivered on closed days" | [FAQ 91](https://www.uline.com/CustomerService/ULINE_FAQ_Ans?FAQ_ID=91), [FAQ 18](https://www.uline.com/CustomerService/ULINE_FAQ_Ans?FAQ_ID=18) (21:55-22:01) |
| 80/20 | not stated | cut-to-length 2-5 processing days; 7-10 with end taps, counterbores or other machining; black anodize adds 6-8 | [shipping information](https://8020.net/shipping-information) (third pass, 22:40) |
| UPS | no pickup or delivery Dec 25 and Jan 1; Dec 31 Air delivery only | for delivery by Dec 24: 3 Day Select ship by Dec 21, 2nd Day Air Dec 22, Next Day Air Dec 23; Ground: "check ups.com/ctc" | [year-end schedule (PDF)](https://assets.ups.com/adobe/assets/urn:aaid:aem:e8548535-8096-4fa9-9cef-2b81aef7c26c/original/as/year-end-holiday-schedule-us-en.pdf) (21:56) |
| USPS | Dec 25 and Jan 1 | for delivery before Dec 25: Ground Advantage send by Dec 17, Priority Mail Dec 18, Priority Mail Express Dec 19 | [holiday shipping dates](https://www.usps.com/holiday/holiday-shipping-dates.htm) (21:56) |
| not readable today | FedEx (access denied), Thorlabs, Digi-Key and McMaster (no holiday page found), Global Industrial (403) | | |

## 8b. Receiving and storage (issue 495)

Where each delivery goes and where it waits, from [`../supply/README.md`](../supply/README.md) §8-9 (BYU's receiving
rules: `byu_orders.py`). The receiving procedure itself (packing slips, counts, damage checks, the log) is the
written-procedures run's.

| what | ship to | then store it |
|---|---|---|
| parcels: most rows | Department of Mechanical Engineering, 350 Engineering Building (350 EB), Brigham Young University, Provo, UT 84602; "Attn:" whoever placed the order, and "for CB 154, desktop LPBF". Carriers deliver through BYU Mail Services (closed Dec 24-25 and Dec 31 - Jan 1) | CB 154: optics boxed, with desiccant, away from the powder; electronics in their antistatic bags; fasteners in labeled bags; the used one-offs (L1, L3, L4, L5b, G5) boxed until their 30-day checks pass |
| freight over 70 lb, and LTL: the laser (L1) and the bench (B1) | the ELLB freight dock, 2350 N. Freedom Blvd, Provo, with the same attention line | CB 154 |
| argon (G2) | the gas supplier delivers to CB 154 on the lab's account. FT-1's one cylinder is a third in CB 154, beside the atomizer's two, pending EHS (Sterling, Dec 17); the second (G2b) is `later` | upright on S22's wall bracket, strapped twice, capped whenever no regulator is on, tagged FULL, IN USE or EMPTY |
| build powder (P2): a hazmat parcel, UN 1309 or UN 1396 as its SDS says | ask EHS first: through Mail Services to 350 EB, or straight to CB 154 | sealed, in the atomizer's powder storage in CB 154 (S21's own cabinet is `later`); opened only under argon in the glove bag, bonded to ground; reused powder in S21's steel cans, one lot a can; each opening logged in [`../supply/powder-lot-record.md`](../supply/powder-lot-record.md) |
| metal stock, Macor and the gauges | parcels, as above | 117 EB's stock rack, tagged with the piece ids (section 6) |

Ask EHS, with the day-0 questions: where 22 lb of aluminum powder may be kept (NFPA 660's notice and written plan from
5 lb), whether a hazmat parcel may come through Mail Services, and whether FT-1's cylinder may be CB 154's third.

## 9. Method and caveats

- **How the pages were read.**
  - Through a lab Pi on BYU's network: headed Chrome on the runner, its traffic sent through the Pi, and the page text
    read over DevTools. No account was signed in anywhere, and nothing was bought.
  - The passes until 22:37 UTC typed each URL into the address bar. On McMaster pages that were still loading, the
    address bar sometimes didn't take the keystrokes, and the typed URL went into the page's quantity box instead.
    That put items on McMaster's anonymous order pad 11 times (G1, G4, G10c twice, S1, S5, K2, K5, K8, K12 and a
    stock tube). No account was signed in and checkout was never opened, so nothing was ordered. The reader was
    stopped, McMaster's site data was cleared, and the last two passes (22:38-22:41 and 23:00-23:05 UTC) loaded pages
    over DevTools only, with no typing and no clicks.
  - Mouser's page showed a bot check ("Access to this page has been denied") and Digi-Key showed one once ("Just a
    moment..."). Neither was retried. MKS Ophir's page failed through the Pi ("Privacy error").
- **Read again at 00:56-02:07 UTC on Dec 17 (5:56-7:07 pm Mountain on Dec 16)**
  ([`out/live-reads-2026-12-17.csv`](out/live-reads-2026-12-17.csv)): the critical-path pages that could be read
  without the Pi. The repo keeps the Pi's browser for Onshape and Xometry, and the
  "through the Pi where blocked" of Dec 16 was for that day's reads. The Digi-Key pages, which refuse a plain request
  from the runner, were read through a page fetcher. Each line replaces its Dec 16 line in the tables.
  - **No lead time read on Dec 16 changed.** Zaber still says 1-5 days, with its holiday banner, and 80/20's processing
    times are the same. AutomationDirect still has C6's rail parts and C6b's rail in stock. Digi-Key still has S1's
    relay, S5's and S6's switches, L6's supply, L7's two hoods, C2's 5 V supply, C5's 24 V supply and the solid-state
    relay of H2, H2b and H5 (Crydom D1D20, "In-Stock: 1,265"), and PATLITE's tower light (S1) still ships in about 15
    days. EKSMA's dump (L9) is still out of stock and Edmund's #29-606 (L8b) still says "Contact Us". Edmund's in-stock
    windows are unchanged: #17-561 (17), #22-070 (5) and #29-605 (1). Digilent still has C3's MCC 134, Digi-Key C3's
    Weidmüller modules and the Phoenix relays of C3 and C4 ("In-Stock: 12,183"), LulzBot H1's heater cartridges,
    Unistrut Ohio B5's strut, and 80/20 the brackets and T-nuts of B2, B5 and B9 (their plates are OSH Cut's, quoted Dec
    16).
  - **What changed:**
    - E1's box now reads "Availability: In Stock", still with no ship time, so it stays at the assumed 3-10 business
      days.
    - B7's anchors read "In Stock" and usually ship within 24 business hours.
    - G5's new-unit fallback (Process Insights) is sold out, and SOLO's controller (H2) is down to 3 in stock.
    - The Dec 16 file's links to Edmund's #17-561 and #22-070 were cut short, and its link for S5's D4NS-2CF went to
      the D4DS-K1 page. They are fixed in the Dec 17 file; the D4NS-2CF is still $96.91, "In-Stock: 353".
    - The Dec 16 address for C3's MCC 128 was wrong. Digilent sells it as an option on its MCC 118/128 page: $199.00,
      in stock.
    - C3's 16-channel opto input board (eletechsup 24DIA16), left to `parts.csv`'s estimate on Dec 16, was read for
      the first time: $17.99 with its DIN-rail mount, "1000 in stock", and the store's banner says "Ready Stock to
      Worldwide 6-10 days". Counted as 6-10 working days, C3 is in hand about Dec 30 - Jan 7, not Dec 22-28. No step
      moves: the cabinet wiring (Jan 5) can go ahead without the board, and S2's interlocks need it on Jan 11. C3 is
      now read in full.
  - **Not read again in that pass** (read through the Pi at 03:14-03:33 UTC instead; next bullet). Each was tried
    once from the runner, with a plain request and then a browser, and none was retried:
    - OCO's laser page (L1): HTTP 429, then a "Vercel Security Checkpoint";
    - the eBay listings (L3, L4, L5b, G5): HTTP 403, then eBay's error page;
    - Global Industrial's bench (B1): HTTP 403, then an empty page;
    - McMaster: its stock and delivery text needs the page's scripts, and the browser got "To continue browsing,
      please log in";
    - Dell's PC (C1): its text without scripts gives no delivery date, and shows "Sold Out" and a "technical issue"
      note by the buy buttons, so check it before ordering. The browser got "Access Denied".

    Check each used one-off on Thursday before paying: any of them can sell at any time.
- **Read again through the lab Pi at 03:14-04:48 UTC on Dec 17 (8:14-9:48 pm Mountain on Dec 16)**
  ([`out/live-reads-2026-12-17-pi.csv`](out/live-reads-2026-12-17-pi.csv)), at Sterling's request: the rows that blocked
  the runner. As on Dec 16: headed Chrome on the runner, its traffic through a lab Pi on BYU's network (AS6510), and
  each page loaded over DevTools, with no typing, clicks, sign-in, cart or forms. Each line replaces its earlier one.
  - **Unchanged:**
    - every first choice: OCO's M6860 laser (L1), the hurrySCAN 25 (L3), the LINOS lens (L4), the RTC4 PCIe (L5b),
      the Alpha Omega analyzer (G5), Global Industrial's bench (B1, $769.00, "Ships within 1 Business Day") and Dell's
      PC (C1, $980.00, "Get it free by Friday, Jan 8"), all at Dec 16's prices and dates;
    - the fallbacks that loaded: OCO's M6861 and Laser Resale's YLR-500 (L1), the Houston YLR-200 on eBay (L1),
      Thorlabs' FTH254-1064 (L4, "In Stock Overseas"), and Digi-Key's new LINOS (L4: last-time buy Dec 23, one due
      Jan 13; no price in the page text this time).
  - **What changed:**
    - L3's hurrySCAN and the Houston YLR-200 no longer say "LAST ONE". Neither shows a quantity, so each is a single
      unit, as before.
    - Dell's page, with its scripts, has "Add to Cart" and no "Sold Out". The "Sold Out" in the pass before came from
      the page's text without scripts.
    - The third hurrySCAN (eBay 178238338055) now delivers Dec 18-21, and its 15% sale ends about Sun Dec 20.
    - G5's third fallback, OCO's Teledyne 316RAI20-2, was read for the first time since Dec 12: $2,637.45, "1 in
      stock", unchanged.
  - **Not readable:**
    - McMaster answered "403 - Forbidden: Access is denied" three times in a row at 03:25 UTC, so the reader stopped
      there and didn't retry. The Dec 16 McMaster reads stand.
    - eBay returned its error page ("Something went wrong on our end", HTTP 403) on about half the loads. Five
      fallbacks never loaded, after two to four tries each and one plain page fetch: eBay 403846449609 (L3),
      267580930595 (L4), 157071393653 and 358030746607 (L5b), and the Teledyne 3190, 267812014705 (G5). Their Dec 16
      reads stand. Each matters only if its first choice sells.
    - Global Industrial's first load returned HTTP 403; the second, 13 minutes later, loaded.
- **Every read was checked by hand against the page text.** That check caught four false readings:
  - Thorlabs pages carry a hidden "3-4 weeks" transfer note on every item. LG1 and LSS10N say "Available Today".
  - AutomationDirect's breaker page lists backordered busbars. The breaker itself has "122 Available".
  - Edmund's window page lists an in-stock clamp. The window itself says "CONTACT US".
  - S19's "Sold out" on Dec 12 was the kit's dustpan, not the Class D agent, which is "1-3 business days" today.
- **How lead times are counted** (business days from the day the order is placed to delivery at BYU; BYU receiving days skip
  weekends and Dec 24-25 and Dec 31 - Jan 1):
  - McMaster "Delivers tomorrow" and AutomationDirect's "FREE Delivery Fri, Dec 18": 1-2 bd.
  - In stock at Digi-Key, Thorlabs ("Available Today"), Uline ("SHIPS TODAY"), TRC, L-com or Kele: 2-4 bd.
  - eBay: the page's own delivery window.
  - Zaber: 1-5 days plus customs from Canada and the holiday closures, so 3-10 bd.
  - 80/20: 2-5 processing days for cut-to-length, plus ground shipping, so 5-10 bd. Order the lengths cut only and tap
    the ends by hand at the bench: end taps put an order on the 7-10 day machining schedule.
  - Thorlabs "In Stock Overseas": 17-25 bd.
  - Pages with no stock or lead text: "not shown", and the row is due Dec 17.
- **How BYU's ordering lag is counted** ([`byu_orders.py`](byu_orders.py), from Sterling's comment of Dec 17):
  - **ME Orders:** the office places the order one office day after approval (the same day at best), then the
    vendor's lead runs. Our own orders took about 1-4 business days from approval to in hand when the vendor had
    stock (the argon regulator, the Al rod, the sieves, the filament, the OT-2 camera parts).
  - **Quote or PO:** over $3,500, a vendor not set up, or anything that needs a quote. 5-15 office days before the
    vendor has the order (10 expected, 15 slow), counted only on days the office places orders. The office's last PO,
    sent Dec 8, was still going back and forth on Dec 16. The bracketed "350 EB closed" dates keep the expected 10.
  - **Sterling's card:** placed the day it is approved; the only route that skips the office's queue.
  - **The office's calendar (assumed until it answers):** it places orders on Dec 17-18 and again from Mon Jan 4, and
    350 EB takes in packages on every BYU working day. The bracketed dates assume 350 EB takes in nothing from Dec 19 to
    Jan 3. BYU's holidays: Dec 24-25, Dec 31 - Jan 1, and Mon Jan 18 (Martin Luther King Jr. Day).
  - **Over 70 lb** (L1, B1, G10b, P1): freight goes to BYU's dock at the ELLB (2350 N Freedom Blvd), not to 350 EB:
    two working days more (assumed). Parcels come through BYU Mail Services (open Mon-Fri, closed Dec 24-25 and Dec 31
    - Jan 1).
  - **BYU's rules,** read on Dec 17 (`byu_orders.py` quotes them): the card's $3,500 per-transaction limit can't be
    raised for a purchase; over $3,500 is a Workday PO, with bids recommended from $5,000; Purchasing allows "approximately
    10 days" to source a requisition, and the Capstone office "ten days to two weeks", then shipping.
  - **Made to order** (SendCutSend, OSH Cut, Xometry): the vendor's clock starts when the office places the order.
    SendCutSend's cut-off is 12:00 PM PT (1 pm Mountain), so a Friday placement after that is Monday's batch.
- **Need-by dates are the shop's, not the approvals'.**
  - They are the earliest dates the break plan could use each state's parts: S1 on Mon Dec 28, S2 on Mon Jan 4, FT-0
    on Thu Jan 7 and FT-1 on Mon Jan 11. S1's is kept from the plan before the shops closed, so the frame and bench go
    up as soon as they land. The re-flowed plan puts S1's frame up on Tue Jan 5, so a row marked late against Dec 28
    may still be in time for it.
  - The approvals (the LSO, EHS, and Facilities' circuit and tie-in) will likely set later dates for the laser work.
  - Ordering to the shop's dates keeps parts from being what holds the build up.
- **Rows read only in part (11):** B5, B7, C6, S1, B6, G3, H2, S17, S24, H2b, MON5. The part not read is priced at `parts.csv`'s
  estimate, marked "(est.)", and has no lead time, so these rows are due Dec 17.
- **Rows not read at all (17):** B3, B4, L11, E8, S11, S25, E6, G10, G2, G6b, G7, G9, H3, M4, F1e, G2b, M3. Most have no part chosen yet (B3, B4 and
  M4 are McMaster hardware or stock, which delivers in a day or two). G2 and G2b are calls to the gas supplier, F1e
  is a wire-EDM quote, and M3 waits on the feed-piston decision. Their prices are `parts.csv`'s estimates.
