# Desktop LPBF built mostly at BYU: the details

The short answer is in [`README.md`](README.md). This file has the whole study: the numbers behind the answer,
the owned equipment, BYU's shops, the make, buy or outsource calls, the checks, the method and the two code
reviews.

[Issue 435](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/435). The Pareto front
([`../front/`](../front/), PR 396; synthesis PR 423) assumed BYU only assembles the machine. Its knee costs about
$75,000 all-in, and nothing safe came in under $35,000. This study asks what changes when:

- BYU students do the labor and most of the machining;
- the lab's own equipment counts at $0;
- only purchases count against the $35,000.

The safety gate ([`../safety/`](../safety/)) is used unchanged, through the front's `gatelink.py`, and it runs on
every design.

![Function and weeks to first print against expected purchases, with the $35,000 line](front.png)

## Answer

Prices in prose are rounded to the nearest $500. Purchases are expected values, with low and high ends in brackets.
CB 154's facility work is kept apart: circuits, the exhaust run, the field evaluation and the chiller's circuit.
Labor counts in hours and weeks, not dollars.

1. **The front's knee machine, built this way, drops from about $54,000 to about $38,500 of purchases.** The front
   priced it at $75,000 all-in; as purchases only that is $54,000. Five things save the most (table below):
   - the lab's owned equipment;
   - BYU's sales-tax exemption;
   - the recoater and piston stages built at BYU;
   - the made pieces made at BYU;
   - leaner listed controls.

   The cost is about 180 more student-hours. The used YLR-400 that machine was drawn around is no longer listed.

2. **Under $35,000 there is a machine, but it prints Ø40 coupons, not E8 bars.**

   | | Best under $35,000 (B) | Knee under $35,000 (K) | Cheapest that prints E8 bars (C) |
   |---|---|---|---|
   | Laser | used YLR-300-AC, imported as-is (air-cooled) | refurbished YLR-200-SM-EOS with a TEYU CW-6000DN chiller | refurbished YLR-200-SM-EOS with a TEYU CW-6000DN chiller |
   | Bed and gas | Ø40 coupons, recipe-47 gas | Ø40 coupons, recipe-47 gas | Ø40 coupons, then the T3 bed (BO gas case) |
   | Frame, window | braced gantry (g4b), Ø50.8 window | gantry as drawn (g3), Ø50.8 window | gantry as drawn (g3), Ø100 window |
   | **Purchases** | **about $35,000** ($150 under; $28,000 to $45,500) | **about $34,000** ($27,500 to $44,500) | **about $37,000** ($30,000 to $48,000) |
   | Chance of $35,000 or less | 53-57 % | 65-88 % | under 1 % to 23 % |
   | Budget for a 90 % chance | $36,000-37,500 | $35,000-36,500 | $38,000-40,000 |
   | Facility work, apart | about $7,500 ($3,000 to $23,000) | about $8,500 ($3,500 to $25,000) | about $8,500 ($3,500 to $25,000) |
   | Function score (the front's) | 0.780 | 0.695 | 0.844 |
   | Student hours | 632 (365 to 1,129) | 626 (361 to 1,116) | 735 (420 to 1,313) |
   | **Weeks to first print**, two students | **17.7** (7.4 to 43.3) | **17.4** (7.4 to 43.3) | **19.7** (8.1 to 48.9) |
   | First print, expected | first coupons, 2027-04-23 | first coupons, 2027-04-22 | first E8 bars, 2027-05-07 |
   | Safety gate | pass (strict and optimistic) | pass | pass |
   | Bill | [`bom/byu-L1v2-…`](bom/byu-L1v2-loop-box-d40-recipe47-g4b-d508-byu_belt-byu_screw-pinode-byu_shop-C.md) | [`bom/byu-L1b-…-d40-…`](bom/byu-L1b-chiller-box-d40-recipe47-g3-d508-byu_belt-byu_screw-pinode-byu_shop-C.md) | [`bom/byu-L1b-…-d40_then_t3-…`](bom/byu-L1b-chiller-box-d40_then_t3-byu_shop-bo-g3-d100-byu_belt-byu_screw-opta-byu_shop-C.md) |

   All three build the recoater and piston stages at BYU, have students and the ME Prototyping Lab make the machined
   pieces (18 of C's 21, 9 of B's and K's 12; the flat pieces go to laser cutters), and keep the vacuum pump.

   - **B** is the highest function under $35,000. Its twin with the Opta I/O node is $500 cheaper and 0.6 weeks
     slower. The next design up in function (0.789, a steel portal frame) is about $350 over. B rests on the as-is
     import, so there is a one-in-four chance (the front's estimate) that the laser is dead and its $4,500 is lost.
     It probably ships from Seoul, and its import fees are priced at $0-500, $250 expected (the 120 V lasers note).
     Any duty depends on where the laser was made, which its label will show. Fees above about $400 would push B
     over by themselves.
   - **K** is the front's knee rule applied under $35,000: nearest the ideal on function, weeks and purchases after
     scaling. Its laser comes with returns.
   - **C** prints E8 bars, but its expected purchases are about $2,000 over. It fits only if prices land near
     their low end. With no sales tax at all it is still about $36,000. It reaches about $34,500 only if the lab
     also frees up a workbench and a PC for the RTC4, so B1 ($769) and C1 ($507) aren't bought. The inventory found
     neither spare. The levers outside the model don't close it:
     - the chiller can't get cheaper: PR 417's cooling study found these lasers need 1.1-1.8 kW at IPG's 1.5 bar
       minimum, which rules out TEYU's smaller units;
     - the T3 bed needs the Ø100 window and its own hopper, so it can't drop the Ø40 stage or the window;
     - its other large lines are either safety items, which are never traded, or the scan head, cabinet, frame
       and box, kept as bought for the reasons under "Make, buy or outsource" below.

   The chances come from a Monte Carlo that draws each price over its range, with its mean on the expected price
   (a split uniform: some expected prices aren't their range's midpoint). The first figure treats every price as
   independent; the second lets half of each price move together. The 90 % budget is the 90th percentile of the
   same draws, in the same two cases.

   **Designs that fit with 80 % confidence** (`robust.py`, over the 256 safe designs whose expected purchases are
   under $36,000):
   - with every price independent: B's machine with the gantry as drawn (g3) and the Opta, function 0.747, about
     $34,000 expected, 18.3 weeks, 88 % under $35,000;
   - with half of each price shared: K's laser and chiller with the drawn MK-11 nozzle at 32 L/min and the Opta,
     function 0.611, about $33,000 expected, 18.0 weeks, 85 % under.

   Neither prints E8 bars.

3. **What pushes each over $35,000.** B has about $150 of room and K about $1,000. Any one of these pushes them
   over, except a dead refurbished laser, which is refunded:

   | If | B | K | C |
   |---|---:|---:|---:|
   | As picked | $34,847 | $34,034 | $36,947 |
   | Sales tax paid on everything (the front's rule) | $36,121 | $35,402 | $38,516 |
   | An owned item fails its check (the vacuum's nameplate or Nilfisk's approval for AlSi10Mg, the masks' fit test, the spare regulator) | $38,502 | $37,688 | $40,602 |
   | The Prototyping Lab won't take the CNC batch, so the made parts go outside | $36,610 | $35,796 | $39,081 |
   | PF's machinists make the pieces at $65/h | $37,147 | $36,334 | $43,325 |
   | A 10 % contingency held inside the $35,000 | $38,332 | $37,437 | $40,642 |
   | The field evaluation ($2,500 / $6,000 / $20,000, gate POW-11) paid from the $35,000 | $40,847 | $40,034 | $42,947 |
   | All of CB 154's facility work paid from the $35,000 | $42,247 | $42,684 | $45,597 |
   | The used laser is dead on arrival (B: price lost, p = 0.25; K and C: refunded, time lost, p = 0.15) | $39,363 | $34,434 | $37,347 |
   | Every price at the high end of its range | $45,387 | $44,510 | $47,949 |
   | A budget bench set bought for the laser's arrival checks (scope, generator, ±15 V supply, clamp meter: about $3,500, [PR 345](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/345); in no bill here) | $38,347 | $37,534 | $40,447 |

   Each pick's bill lists all of its changes, one at a time.

4. **Weeks to first print with student hours.** The schedule uses the front's order network. Two students do the
   hands-on work:

   | Period | Expected | Low end | High end |
   |---|---|---|---|
   | Semester (BYU's student caps: 20 h a week undergraduate, 28 h graduate) | 20 h a week each | 28 h and 20 h | 15 h each |
   | Break, Dec 19 to Jan 5 (no student shop machining) | 3 h a working day | full days | nothing |

   - A first-timer's assembly and wiring take 1.15-1.7 times a trained person's.
   - Each task's hours are one person's. A second person on an assembly task works at the front's crew rate: two
     finish in 0.65 of the time and spend 1.3 times the hours. Machining, shop training and the cabinet split
     between two people with no loss.
   - The Prototyping Lab's assistants run its CNC at about 2 h of the lab's jobs a working day.

   Orders, approvals and the field evaluation run on the calendar as the front times them. Expected first prints
   land in late April to early May 2027:

   - **17.4-19.7 weeks expected**, against 6-8 weeks in the front's model with full-time crews and parts made
     outside;
   - **7.4-8.1 weeks** at the low end: a graduate student, full days over the break;
   - **43-49 weeks** at the high end: 15 h a week, nothing in the break, the used laser's risk weeks.

   **The students' hours set the pace, not any one part.** Until first print the two students are busy for 97-100 %
   of their hours, so the weeks follow the total hours. In the semester the pair works about 40 h a week, so every
   40 h that BYU's choices add costs about a week. Weeks to first print (expected) by crew and each student's hours
   a week in the semester:

   | Crew | 10 h | 15 h | 20 h (as picked) | 28 h |
   |---|---:|---:|---:|---:|
   | B, two students | 31.3 | 22.2 | 17.7 | 13.8 |
   | B, three students | 24.4 | 17.5 | 14.6 | 12.0 |
   | C, two students | 35.9 | 25.1 | 19.7 | 15.1 |
   | C, three students | 27.3 | 19.8 | 15.8 | 13.1 |

   Two people full time from the start take B to 10.5 weeks and C to 11.2. The model has no April finals and no
   spring or summer term: every working day after January 6 counts as semester. A finals week at half hours would
   add about half a week to a build that runs through it. Summer hours, if the students work more then, would
   shorten the slow cases.

   Sending the made parts outside saves 2-2.5 weeks for about $2,000.

5. **Where the savings come from**, applied one at a time to the front's knee. The last two rows change the
   design: the laser and the frame. This is `report.py`'s waterfall.

   | Step | Purchases (expected) | Saves | Function | Weeks | Student hours |
   |---|---:|---:|---:|---:|---:|
   | The front's knee, purchases only (tax paid, nothing owned, everything bought or sent out) | $53,958 | | 0.952 | 15.5 | 570 |
   | Owned equipment at $0 (with its checks) | $50,736 | $3,222 | 0.952 | 15.5 | 570 |
   | BYU's tax exemption (orders of $1,000 or more and purchase orders) | $48,269 | $2,468 | 0.952 | 15.5 | 570 |
   | Recoater stage built at BYU (GT2 belt on an MGN12 rail) | $45,271 | $2,998 | 0.952 | 16.2 | 596 |
   | Piston stage built at BYU (SFU1204 ball screw on two MGN12H) | $43,840 | $1,430 | 0.952 | 16.6 | 613 |
   | Made pieces by students and the Prototyping Lab | $42,066 | $1,774 | 0.952 | 18.8 | 701 |
   | The T3 pieces at BYU too | $40,999 | $1,067 | 0.952 | 19.5 | 728 |
   | Lean listed controls (the controls run's cheaper picks) | $40,224 | $775 | 0.952 | 19.5 | 728 |
   | Generic heater cartridges | $39,944 | $280 | 0.952 | 19.5 | 728 |
   | Arduino Opta as the I/O node | $39,405 | $539 | 0.952 | 20.1 | 752 |
   | One heater zone (the well left unheated) | $39,112 | $294 | 0.952 | 20.1 | 753 |
   | The T3 bore on PF's wire EDM | $38,731 | $381 | 0.952 | 20.1 | 753 |
   | Refurbished YLR-200-SM-EOS with a chiller (the YLR-400 listing has ended) | $37,222 | $1,508 | 0.881 | 19.8 | 740 |
   | The gantry as drawn (g3) | $36,947 | $275 | 0.844 | 19.7 | 735 |

6. **Of the lasers now planned, only the two cheap used ones fit.**
   - A new YLR-300-AC adds about $13,000; the cheapest design with one is about $46,500.
   - The SPI QUBE AC 300 adds about $17,000; the cheapest design with one is about $50,500.
   - The used YLR-300-AC import gives the most function under $35,000, but it is sold as-is.
   - The refurbished YLR-200-SM-EOS has returns, but at 200 W it scores lower (the front's build-rate term).

## The lab's owned equipment ([`inventory.csv`](inventory.csv))

The inventory has 53 rows from DAL and byu-vcl, each with a source link: 25 owned, 3 ordered, 25 not found.

**Counted at $0.**

| Item | Bill line | Check before it counts |
|---|---|---|
| Class D extinguisher, Amerex B570 (30 lb) | S3 | Mount it on the wall within 75 ft of travel; it is shared with the atomizer. Amerex's [Class D sheet](https://amerex-fire.com/upl/downloads/library/class-d-extinguishers.pdf) says its sodium chloride agent controls powdered aluminum fires |
| The lab's Bambu H2D | MK-17b, MK-18a | Already $0 in the front |
| Explosion-proof vacuum, Nilfisk CFM 118EXP | S20 ($3,190 if bought) | The nameplate must list Class II, Division 1, Group E, and Nilfisk must approve AlSi10Mg: its [spec sheet](https://www.zoro.com/static/cms/enhanced_pdf/ZKUaRZXMe0smXdeZTPeBmlaUnMFEXghyBgaUZEWnNeQTf.PDF) lists Groups "E \*, F, and G", where "\* Collection of commercial alloys is subject to individual approval by our application engineer" |
| Full-face respirators with P3 filters | S13, S14 ($131) | Each operator fit-tested on them; a NIOSH P100 label |
| Spare argon regulator | G1 ($330) | A CGA-580 flowmeter regulator to at least 70 scfh |

The checks are owned=`checked`. If they all fail, the extra purchases (about $3,500 at their high prices) go into
each design's high end.

**Owned but not counted**, because they are in the atomizer's use or not to spec:

- powder storage cabinets and glass jars, not a double-wall cabinet (S21);
- 1.5 kg of Class D powder, against a 50 lb pail (S19);
- steel pails (S19);
- anti-static coats, which are not flame-resistant (S15);
- ESD straps (S17);
- argon cylinders and the atomizer's Harris regulator (G1, G2);
- the atomizer's heat exchanger and building-water loop (L10w);
- the CB 154 workbench and tables (B1);
- Raspberry Pi 5 boards, all in use (C2);
- the atomizer's oil pump (G8);
- heat-resistant gloves of unrecorded rating (S24);
- nitrile gloves (S16);
- AlSi10Mg powder: about 250 g was counted, against 451-896 g for commissioning and the first build.

Ordered: the argon cylinder racks from the renovation (work order R4939), a multimeter and a cordless drill.

**Not found**, so bought:

- the laser eyewear, the room O2 monitor and its bump-test kit;
- the trace and percent O2 analyzers and the exhaust HEPA housing;
- a glovebox (never bought);
- the non-sparking powder tools, lockout/tagout, first aid and eyewash;
- a lab PC for the RTC4;
- the cabinet parts, the safety relay and switches, and the chamber box;
- the lasers, optics, beam dump and stages, and stock;
- any machine tool beyond the H2D and two A1 minis; the BYU shops stand in for those.

## BYU's shops ([`research/shops.csv`](research/shops.csv), [`research/shops_notes.md`](research/shops_notes.md))

- **ME Prototyping Lab (EB 117).**
  - Charges for stock only, with no labor or machine fee.
  - Its assistants program and run the Haas VF-4, DM1 and ST-25Y from a STEP file, at least two appointments a
    part.
  - Students run the manual mill and lathe after a one-on-one training. Open Monday to Friday, 8 to 5.
  - Not known: whether the assistants will take a research batch: 4 pieces and about 24 h for B or K, 9 pieces
    and about 56 h for C. If they won't, the pieces go outside (table above).
- **PF Manufacturing Shop (CTB 108).** Staff machinists, wire EDM and TIG, by work order. It last published $65/h
  for academic departments (2021); its current page asks for a work order instead. Its CNC route
  (`shop=pf`) costs more than sending the pieces outside and isn't faster, so the search leaves it out. Its wire EDM
  is used for the T3 bore.
- **MFGEN lab (CTB 101).** Manual machines only after MFGEN 220 or ME EN 382. Its TAs run the wire EDM, surface
  grinder and waterjet (the waterjet for a fee).
- **No BYU shop lists honing, lapping or a CMM.** Sealing faces and H7 bores go outside.

## Make, buy or outsource ([`make_buy.csv`](make_buy.csv))

The table has 79 made pieces and 16 rows of bought lines (some rows group several, and one row is the owned items).
Each row carries:

- the BYU route and its CAM, setup, machine and deburr hours;
- a learning penalty: 1.4-2.8 times for students in a shop;
- the stock;
- the best outside quote (PR 404);
- the call, and why.

The main calls, for the pieces of the front's knee and C (both beds; B and K skip the T3 bed's 15 pieces):

- **Made at BYU by students: 9 pieces, about 72 h.** These are the piston rods, beam-tube parts, lens collar, angle
  brackets, the two sets of Macor standoffs and the T3 gas base plates.
- **Made by the Prototyping Lab's assistants on its CNC: 9 pieces.** Students spend about 1.5 h on each and the
  assistants about 56 h in all. The pieces are the heater plates, substrate discs and T3 substrates, rod-end block,
  collimator adapter, T3 nozzle and collector bodies, and the T3 well block, whose bore goes on PF's wire EDM. These
  hold ±0.0005 in.
- **Outsourced: 3 pieces, about $300.** These are the window seat (MK-02a), the Ø40 H7 well block (MK-03) and the
  rod-seal gland (MK-07). BYU can't hone or lap their sealing faces and sliding fits.
- **Flat pieces to laser cutters (OSH Cut, SendCutSend): 27 pieces, about $1,000**, plus about 56 h of student
  tapping and deburring. The price is mostly the plate.
- **Printed on the lab's H2D: 2 pieces.**
- **Built at BYU in place of bought:**
  - the recoater stage, in place of the Zaber X-LSM150B: about $3,000 saved for 16-40 h;
  - the piston stage, in place of the Thorlabs KMTS50E/M: about $1,500 saved for 18-45 h;
  - the T3 bore on PF's wire EDM, in place of an outside shop: about $400 with the outside order's tax and
    shipping.
- **Dropped:** H5, the second heater zone. The well is left unheated, as the bed-recoater run's cheaper picks do.
- **Bought cheaper:**
  - generic heater cartridges with half again as spares;
  - the controls run's cheaper listed safety parts (Dold LG5925 relay, IDEM INCH switches, Macurco OX-6, a used
    Delta F analyzer);
  - an Arduino Opta in place of the Pi I/O node, as an option.
- **Kept as bought, with the reason:**
  - **frame:** 80/20 cuts it. Uncut sticks ship oversize, and their freight cancels the cutting charge.
  - **bench:** a 72 x 36 in. maple top alone is $412-560, so a BYU frame under it saves at most $200-300. The
    fixturing FE and anchors were drawn on the bought bench.
  - **chamber box and control-cabinet enclosure:** a listed enclosure is what the field evaluation expects; BYU
    wires the cabinet, as the front had it.
  - **scan head:** a used hurrySCAN 25 at about $1,500 costs less than a galvo set rated for 300 W.
  - **scan controller:** the cheaper controllers fail the process run's needs.
  - **optics, sensors and the safety kit:** safety is never traded.
  - **chiller:** for the water-cooled YLR-200-SM-EOS, the chiller is cheaper than the BYU-plumbed loop with its
    Facilities tie-in. No used CW-6000 was listed (2026-12-14).

**Redraws the BYU stages need before ordering:** the deck plate (MK-01), stage shield (MK-12), hopper arms and
carriage brackets (MK-08d/e, MK-28d/e) are drawn for the X-LSM150B. The piston brackets (MK-15a/b) are drawn for the
KMTS50E. The hours are inside the stages' 16-45 h.

## Checks of what BYU builds ([`checks.md`](checks.md), `checks.py`)

No new FE case was needed. Each BYU-built part carries the loads the bought part it replaces carried, as the
bed-recoater run computed them with CalculiX and the DEM. So each check is that load against the new part's rating.

- **Piston stage.** The worst T3 load is 33.1 N with one O-ring at 10 % squeeze, and 61.8 N with FT-1's two O-rings
  at 15 %. The BYU stage's margin is:

  | Seal | BYU stage, closed-loop motor (high end) | BYU stage, geared motor (low end) | Thorlabs stage |
  |---|---:|---:|---:|
  | One O-ring at 10 % | 8.9 | 25.5 | 1.33 |
  | Two O-rings at 15 % | 4.8 | 13.7 | 0.71 |

  The gate is 1.25, so **the seal can go to the 15-25 % squeeze the sealing literature recommends**.
  - The rolled C7 screw errs 0.005 µm on a 30 µm layer.
  - The load keeps the nut on one flank, so backlash doesn't show.
  - A recoater crash at 20 N puts 2.5 N·m on a block rated 36 N·m. Before, the X-VSR's 3 N·m was the limit.
- **Recoater stage.**
  - Set its run current to about 0.43 A for 20 N of thrust: 10 times what the stroke needs.
  - 104 mm/s is 156 rpm.
  - The blade lifts 1-7 µm under the DEM's drag, as on the Zaber.
  - An unclassed MGN12 rail must be indicated and shimmed to 10 µm over the bed, or the H-class rail bought (the
    high end).
- **Heaters, one zone, wire EDM, controls.**
  - The generic cartridges are the same size and rating, so the thermal FE holds; the cut-outs stay.
  - With the well unheated the plate takes 121.5 W of laser heat against 45.5 W. The first three E8 bars take
    4.1 h against 8.4 h. **The T3 bore must be drawn 0.12 mm longer before it is cut.**
  - The controls run gated its cheaper picks (gate 1.15), and all pass.
- **The gate.**
  - Each pick passes, strict and optimistic.
  - So does each pick with each BYU choice switched back to the front's, one at a time.
  - Phase 1 gated all 36,000 designs and 18,000 pass. All 18,000 that fail lack the vacuum pump. BYU's choices
    change nothing the gate reads; it reads the laser, cooling, chamber, circuits, field evaluation, site, pump,
    handling and the safety kit. Owned items stay in the bill at $0, so the gate sees the same kit.

## Questions to settle with BYU before ordering

The answer leans on these, and each moves a design across the line:

1. **ME Prototyping Lab.**
   - Will its assistants program and cut a research lab's batch with no fee: 4 pieces and about 24 h of CNC time
     for B or K, 9 pieces and about 56 h for C?
   - How long is the queue in January?
   - If they won't, the made pieces go outside: about $2,000 more, 2-2.5 weeks sooner.
2. **PF Manufacturing Shop.**
   - Its current academic rate, and the queue for a wire-EDM job: the T3 bore, 112.2 x 51.2 mm with R5 corners
     through 40 mm, to ±0.0005 in., with a 5 mm overflow slot beside a 1.9 mm wall.
   - The MFGEN lab's TA-run wire EDM is the other place to ask.
3. **Financial Services.** Whether small card orders can go tax-free. With a seller contract or a purchase order
   they can, and that is about $1,000 on these bills.
4. **The owned items' checks.**
   - The Nilfisk vacuum's nameplate (Class II, Division 1, Group E), and Nilfisk's written approval to collect
     AlSi10Mg with it. Its spec sheet makes Group E alloys a case-by-case approval by its application engineer.
   - Fit tests on the atomizer's full-face masks.
   - The spare regulator's fitting and range.
   - Together they are worth about $3,500.
5. **Whether the field evaluation and Facilities' work come out of the $35,000.** They are kept apart here. The
   field evaluation alone is $2,500-20,000, with $6,000 expected, and gate POW-11 requires it.

## Related work

- **Fabrication gaps** ([issue 344](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/344),
  [PR 345](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/345), `desktop-lpbf/fabrication-gaps.md` on
  that PR's branch). It agrees with the calls here:
  - a desktop CNC doesn't pay;
  - sheet parts stay at SendCutSend, because BYU's laser cutters are for acrylic;
  - EB 117's or CTB 108's waterjet is the in-house fallback.

  One of its gaps isn't in any bill here: "FT-1's own arrival checks already assume a scope, a function generator,
  a ±15 V bench supply and a peak-hold clamp meter, and the lab owns none of them". The inventory agrees: no
  oscilloscope was found. PR 345 puts a budget set at about $3,500, on FT-1's day-0 order, so the used laser's step
  response can be measured inside its return window. Bought from the $35,000, it pushes B and K over (table in
  point 3). Borrowing a set from a BYU teaching lab would keep it out.
- **120 V lasers** ([`fast-track/sourcing/2026-12-11-120v-lasers.md`](../../fast-track/sourcing/2026-12-11-120v-lasers.md)).
  The source of the YLR-300-AC rows, new (L1v1) and used (L1v2); IPG lists the model for 100-240 V.
- **Outsourced parts** ([PR 404](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/404),
  [`../outsourced-parts/`](../outsourced-parts/)). Every made piece's best outside quote, which `make_buy.csv`
  weighs against BYU's hours.

## Method

- **Purchases.** Counted:
  - the bought lines at listing prices, with their freight, and a shipping allowance per vendor;
  - made parts sent outside (make_buy.csv's quotes), shop charges (PF) and tooling for BYU's machining;
  - filament, argon, AlSi10Mg powder and its hazmat freight for commissioning and **one** build;
  - the safety gate's fixes and bag-out kit;
  - sales tax as BYU pays it.

  Kept apart:
  - CB 154's facility work: circuits, the exhaust run, the field evaluation and the chiller's circuit. The figures
    here are those rows as they add up; the front's facility figure also carried its 10 % contingency;
  - the 10 % contingency, on the purchases and the facility work;
  - the used-laser risk allowance;
  - labor in dollars.
- **Sales tax.** BYU has a Utah exemption certificate (TC-721; a charitable exemption). Purchases under $1,000 also
  need a seller contract, so they are taxed at 7.45 % here unless they go on a purchase order. Argon, powder,
  filament and consumables are taxed too. The source is BYU Financial Services'
  [sales tax FAQ](https://finserve.byu.edu/sales-tax-faqs), read as a search snippet because the site refuses
  automated fetches.
- **Student hours.** The caps come from BYU's
  [student employment pages](https://finserve.byu.edu/2024/when-and-how-many-hours-can-i-work), also read as search
  snippets: undergraduates 20 h a week and graduate students 28 h in the semester, more in breaks with approval,
  international students strictly 20 h.
- **The new levels** (`byu.py`, added to the front's space):

  | Variable | Levels |
  |---|---|
  | `recoater` | Zaber, BYU belt, MISUMI LX; also BYU screw, priced but not searched (it costs more than the belt stage and takes more hours, and the front's score doesn't count its finer steps) |
  | `piston` (added levels) | BYU screw, MISUMI LX |
  | `frame_src` | cut by 80/20, cut at BYU |
  | `heater` | LulzBot, generic |
  | `cab` | as drawn, lean |
  | `io` | Pi node, Opta |
  | `shop` | students, PF |
  | `owned` | none, fits, checked |
  | `tax` | paid, BYU, exempt |
  | `well` | heated, cold |
  | `edm` | outside, PF |
  | `laser` (added level) | the SPI QUBE AC 300 |

  Each level carries its prices, hours and sources. The stage prices are in
  [`research/stage_parts.csv`](research/stage_parts.csv): 97 rows, read 2026-12-14.
- **Search** (`run_byu.py`, three workers).
  - Phase 1 screens 36,000 designs on purchases, function and the gate, with the cheapest BYU levels:
    - the four planned lasers;
    - every bed, gas, powder, frame, window and circuit level;
    - both handling levels, with and without the pump.
  - Phase 2 takes 55 skeletons and schedules every searched choice of recoater (Zaber, BYU belt, MISUMI LX),
    piston (Thorlabs, BYU screw, MISUMI LX), I/O node, made-parts route and T3 route on student hours: 3,060
    designs. The skeletons are the phase-1 front, the 10 cheapest E8 designs, and
    each laser's best and cheapest.
  - The picks:
    - **best**: highest function at or under $35,000, ties to fewer weeks;
    - **cheapest E8**: lowest purchases that prints E8 bars, ties to higher function;
    - **knee**: the front's rule on (function, weeks, purchases) under $35,000.
- **Schedule** (`byu.py` `student_schedule`). The front's order network, with each task that needs hands given to a
  crew of two students:
  - each task's hours are one person's;
  - a free student joins the ready task with the longest path still behind it, at most two on a task;
  - machining runs only while the shops are open.

  Time moves from one task's end to the next, or to the next day, so nothing rounds up to a time step.
- **Monte Carlo** (`report.py` `mc`, `robust.py`). 40,000 draws for each pick and 20,000 for each of the 256 designs
  in `robust.py`. Each bought line and each purchase row is a split uniform over its range, with its mean on its
  expected price.
- **An independent review** of `byu.py` and `report.py` (2026-12-14) found eight errors, all small, and they are
  fixed in the numbers here:
  - the T3 pieces' share of two vendor orders was dropped ($123);
  - the Ø25 sleeve's and the cube's pieces were left out of the students' route;
  - two-person tasks were counted at 1.3 times one person's hours;
  - 0.125-day steps added about a quarter week;
  - three tax slips: the DIN-rail supplies and the tooling went untaxed, one order sat exactly on the $1,000 line,
    and PF's internal charge was taxed under the front's rule;
  - the Monte Carlo's mean sat $70 above the expected purchases;
  - PF's queue was put on outside deliveries;
  - the T3 block's Macor standoffs (MK-24s) were outside the T3 group.

  None changed a pick or the gate. The weeks fell by about 1-1.5 and the hours by about 45; the purchases rose by
  $40-100.

  A second review, of the fixes themselves, found no material bugs. Its minor points are fixed too:
  - PF's on-campus EDM no longer carries a shipping allowance (C $25 less);
  - a rush premium no longer stays behind when the students make the pieces;
  - "no tax at all" takes the tax out of the gate's fixes row too;
  - outside-route orders are priced and tax-tested at the front's F1 price, at each end;
  - the Monte Carlo keeps a tax row's expected value inside its range;
  - the cube's pieces replace the front's cube task and wait on its purchase order.

  The same pass added three things neither review asked for:
  - the outside pieces' arrival dates, as dependencies of whatever waits on a stage's parts;
  - the stock each made-parts task waited on in the front;
  - the T3 block's CNC before its wire EDM.

  None moved B or K.

  A last rerun found that the schedule broke ties between tasks of equal priority in an order that changed from
  run to run (a Python set's). It now keeps the network's own order, so every rerun gives the same numbers. The
  fix moved low-end weeks or hours in 47 of the 3,060 designs, by at most 0.1 week and 2 h, and none of the picks'
  or robust designs' numbers.
- **Left out, with the reason:**
  - the used YLR-400 (its listing ended), the new YLR-400 and the other lasers outside the four now planned;
  - the room's own O2 monitor (`site=cb154`): there isn't one;
  - the lab glovebox: never bought;
  - a lab PC for the RTC4: none spare;
  - PF's machinists for the CNC work: dominated by outside quotes.
- **Not modeled:**
  - a welded frame made at BYU;
  - a used chiller (none listed);
  - prices that move together beyond the Monte Carlo's half-shared case;
  - the Prototyping Lab's queue in a busy month;
  - BYU's April finals and its spring and summer terms (every day after January 6 counts as semester).

## Files

| File | What it is |
|---|---|
| [`README.md`](README.md), [`details.md`](details.md) | The short answer, and this file |
| [`inventory.csv`](inventory.csv), [`research/inventory_notes.md`](research/inventory_notes.md) | What the lab owns or has ordered, with sources |
| [`make_buy.csv`](make_buy.csv), `make_buy.py` | Make, buy or outsource for every made piece and the bought lines that could be made |
| [`research/`](research/) | BYU's shops, the stage parts' prices, the inventory notes |
| `byu.py` | The purchases-only evaluator, the new levels and the student-hour schedule |
| `run_byu.py`, [`out/`](out/) | The search: `phase1.csv.gz`, `phase2.csv`, `phase2_safe.json`, `picks.json` |
| `report.py`, [`bom/`](bom/), `front.png`, `out/report.json` | The three bills, their one-at-a-time changes, the Monte Carlo, the waterfall and the plot |
| `checks.py`, [`checks.md`](checks.md), `out/checks.json` | Checks against the FE and DEM loads, and the gate on each pick |
| `robust.py`, `out/robust.csv`, `out/robust.json` | The chance of $35,000 or less for every safe design under $36,000, and the best at 80 % |

To rerun (numpy, pandas, matplotlib; about 3 minutes on three workers):

```bash
python make_buy.py && python run_byu.py && python checks.py && python report.py && python robust.py
```

## Done and not done

Done:

- the inventory: 53 rows with sources;
- the shops;
- the make, buy or outsource table;
- build-at-BYU levels for the recoater, piston, frame cutting, heaters, one heater zone, wire EDM, controls and I/O,
  each checked against the bed-recoater FE and DEM loads and gated;
- the search over the planned lasers on purchases, function, safety and student-hour weeks;
- the three designs with bills, what pushes each over $35,000, the waterfall and the plot;
- the chance each design fits, and the designs that fit with 80 % confidence;
- two independent reviews of the model: eight findings in the first and minor points in the second, all fixed,
  and everything rerun;
- a third, read-only check of every number in this file and the README against the outputs. It found no model
  error, and its wording and count fixes are in.

Not done:

- No new FE, CFD or DEM case. Every BYU-built part carries the same load as the part it replaces, so the checks
  are arithmetic on the existing results. A bench check of the recoater's thrust at the set current is still owed.
- Not confirmed with BYU:
  - the Prototyping Lab's willingness to take a 24-56 h research batch;
  - PF's current rate and queue;
  - BYU's tax treatment of small card orders.
- No owned item has been checked yet: the vacuum's nameplate and Nilfisk's approval for AlSi10Mg, the masks' fit
  tests, the spare regulator.
- No redrawn parts for the BYU stages, and no drawing of the longer T3 bore.
