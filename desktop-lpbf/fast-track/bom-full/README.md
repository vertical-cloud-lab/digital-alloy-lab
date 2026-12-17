# FT-1's full bill of materials, down to the screw

**Hardware cap: $35,000 now, labor excluded (issue 544).** The first working FT-1, with the Ø40 and T3 beds (three sub-size E8 bars), buys about $35,000 of hardware with tax and shipping where known ($34,987). About $32,000 more waits for a later budget: the monitoring, the chilled-water loop, the Zaber upgrades and the safety items EHS hasn't asked for. BYU's own shop time stays outside the cap; bought services, such as an outside shop's EDM, count against it. Each row's `phase` column in [`bom-full.csv`](bom-full.csv) says now or later; the plan is in [`../budget-35k/README.md`](../budget-35k/README.md), and `check.py` fails if the now total passes $35,000.

**FT-1, with all three of its beds: 466 unique orderable parts, 1,967 pieces (2,260 with spares) and 61 parts bought by length. They cost $82,000 if the lab makes the made parts (the shop route, as parts.csv prices it), or $75,500 if they are ordered finished (the outside route). parts.csv gives $56,500-$92,500 for FT-1.** PR 466's shop plan mixes the two piece by piece (25 made pieces made here, 38 bought outside): **$81,500** as [`order-rows.md`](order-rows.md) lists it, grouped by when each order goes in.

| | FT-1 | FT-0 | FT-1V |
|---|---|---|---|
| unique orderable parts | 466 | 398 | 451 |
| pieces (parts sold by the piece, pair or set) | 1,967 | 1,803 | 1,946 |
| pieces with spares | 2,260 | 2,054 | 2,235 |
| parts bought by length (extrusion, tube, wire, stock) | 61 | 53 | 60 |
| services and charges (shop time, outside EDM, 80/20 cuts and taps) | 7 | 5 | 5 |
| **cost, shop route** | **$81,988** | $62,610 | $86,217 |
| cost, outside route | $75,375 | $59,028 | $80,586 |
| cost, the shop plan's mix ([`order-rows.md`](order-rows.md)) | $81,463 | | |
| parts.csv, low-high | $56,404-$92,542 | $40,389-$68,616 | $60,777-$93,746 |

On the outside route FT-1 has 489 unique parts and 2,008 pieces: the raw stock and shop time drop out, and the made parts come in as ordered pieces. Costs include spares (10 %, at least 2, on small hardware) and whole packs, but not tax or shipping. Prices over $1,000 are rounded to the nearest $500 in prose; the tables give exact sums.

Built for [the request on PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7786691386) and [its follow-up on PR 473](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/473), on the model as of this branch's base (`claude/desktop-lpbf-fast-track`, merged in on 2026-12-17 with PR 466's shop plan and order list and PR 477's every-step video).

## The 10 parts with the most pieces (FT-1)

| | part | vendor and part number | pieces |
|---|---|---|---|
| 1 | Insulated wire ferrules, 18 AWG (Z+F), 500/pk | AutomationDirect V30AE000009 | 200 |
| 2 | M6 x 1.0 x 12 mm button head socket cap screw, 18-8 stainless (stand brackets; cabinet fee | Bolt Depot 6644 | 127 |
| 3 | 80/20 13117 30 series M6 standard drop-in T-nut | 80/20 Inc. 13117 | 125 |
| 4 | Cable ties, 8 in., UV-black nylon, 100/pk (the cables along the bench and the stand) | AutomationDirect L-8-18-0-C | 100 |
| 5 | Insulated wire ferrules, 14 AWG | AutomationDirect V30AE000052 | 80 |
| 6 | Feed-through terminal block, screw, gray, 24-12 AWG (DINnector), 100/pk | AutomationDirect DN-T12-A | 72 |
| 7 | 80/20 30-4302 30 series 2-hole inside corner bracket (tie bars to the uprights) | 80/20 Inc. 30-4302 | 58 |
| 8 | Insulated wire ferrules, 22 AWG [substitute: AutomationDirect V30AE000006 (Z+F), Automatio | AutomationDirect V30AE000006 | 40 |
| 9 | M8 x 1.25 hex nylon-insert lock nut, class 8 steel, zinc plated (DIN 985) | Bolt Depot 4806 | 24 |
| 10 | M8 x 1.25 x 80 mm hex head bolt, class 8.8 steel, zinc plated (DIN 931, partly threaded) | Bolt Depot 6232 | 24 |

## Files

| file | what |
|---|---|
| [`bom-full.csv`](bom-full.csv) | one row per unique orderable part: vendor, exact part number and link, quantity in FT-1, FT-0 and FT-1V, spares, packs, unit and extended price, sub-assembly, whether the count came from the CAD, and the outside route's quantity and cost |
| [`by-subassembly.md`](by-subassembly.md) ([csv](by-subassembly.csv)) | every line by sub-assembly, before identical parts are merged |
| [`cart-by-vendor.md`](cart-by-vendor.md) ([csv](cart-by-vendor.csv)) | what to order from each vendor, in packs |
| [`reconcile.md`](reconcile.md) ([csv](reconcile.csv)) | parts.csv, row by row and kit by kit, against the lines that replace it |
| [`order-rows.md`](order-rows.md) ([csv](order-rows.csv)) | the order rows: every row to order for one FT-1 as PR 466's shop plan routes the made pieces, with the order list's group (now, soon, wait), route and dates |
| [`holes.md`](holes.md) | holes with no fastener and fasteners with no hole |
| [`gaps.md`](gaps.md) | the every-step video's 183 empty holes, hole by hole ([`holes-resolved.csv`](holes-resolved.csv)), its chapter 3 gaps ([`gaps-ch3.csv`](gaps-ch3.csv)), and every screw by thread size for the torque table |
| [`out/recount.md`](out/recount.md) | an independent recount of 94 sampled rows from the raw model tables, and what was done with each finding |
| [`lines/`](lines/) | the source: one file a work area, one row a line, with how it was counted and priced; `<area>-holes.csv` checks each made piece's hole table against the lines |
| [`reads.csv`](reads.csv) | every vendor page read for this, with the time and what it showed |
| [`out/`](out/) | the collector's tables (every model part, solid, cable and fab hole), the inventory by area, the line audit and the geometric hole check |

## How it was counted

1. **The model, in every state.** `collect.py` builds the fast-track CadQuery model (`cad/ft_model.py`) as S1, S2, FT-0, FT-1 with each of its three beds (T3, Ø40, Ø25) and FT-1V, and records every part (754 distinct names), every solid's oriented box, the cable table (`cad/ft_electrical.py`) and fab/parts.py's 79 made pieces with their hole tables. `sizes.py` sizes the solids of the rest.
2. **Configurations.** `model.py`: FT-1 is S1 + S2 + FT-1 with all three beds (FT-1 orders all three, as parts.csv does: 15 heaters); FT-0 is S1 + S2 + FT-0; FT-1V is S1 + FT-1V plus S2's beam dump. A part in several builds counts once, at its largest count. FT-1 doesn't order FT-0's own parts (its flowmeter regulator, H2's LRS-350 supply, the spreader bar), matching parts.csv's FT1 column.
3. **Lines.** Seven areas (frame and bench; enclosure and optics; bed and recoater; gas and water; electrical; monitoring and safety; raw stock and services) each wrote `lines/<area>.csv`. A line counts from the model by naming model parts and a count per part (its solids, its summed cut length, or a number read off the part's name), from fab/parts.py's piece table, from the cable table, or is a fixed count with its reasoning. `check.py` checks every line and that **every model part is claimed** by a line: either one that orders it or one that says what it comes with (a supply's case and screws come with the supply; made parts come from stock).
4. **Merge.** `bom_full.py` merges identical parts across areas by vendor and part number. Of FT-1's 466 parts, 303 are counted from the CAD entirely, 13 partly, and 150 are estimates: safety items, consumables and undrawn hardware, with the reasoning in `count_basis`.
5. **Spares and packs.** Small hardware (screws, nuts, washers, T-nuts, inserts, pins, standoffs, rivets, seals, terminals, ferrules, ties, anchors) gets 10 % spares, at least 2. Packs are the cheaper of the vendor's two ways to buy (each or bag, length or spool) that covers the quantity and the spares.
6. **Checked twice.** `holes.py` and the hole tables in `lines/*-holes.csv` check every hole against a fastener (below), `gaps.py` resolves the every-step video's empty holes one by one, and a second, independent count of 94 sampled rows from the raw tables agreed on 87; the other 7 were fixed or explained (`out/recount.md`).
7. **Decisions since the model.** The order list's 2026-12-16 call to cool the laser from the building's chilled water replaces the chiller (L10) with the cooling loop's 34 bought lines (L10w, `cooling/parts-loop.csv`), counted as estimates because the model doesn't draw them.

## Counted from the model, and estimated

| FT-1 parts | rows | cost |
|---|---|---|
| counted from the CAD entirely | 303 | $38,215 |
| partly from the CAD (a drawn count plus undrawn extras) | 13 | $714 |
| estimated (safety items, consumables, undrawn hardware, the cooling loop) | 150 | $29,731 |
| services and charges (shop time, EDM, 80/20 cuts and taps) | | $13,328 |

Every estimated line says how it was counted in `count_basis`. Of the 183 empty holes the every-step video found in our made parts, the screws for 110 are counted (most from fab's hole tables, since the model doesn't draw them); the other 73 take no screw or are flagged ([`gaps.md`](gaps.md)).

## Part numbers and prices

Part numbers and prices come from the repo first (parts.csv and its notes, `cad/fasteners.py`, `mcmaster-parts.csv`, `electrical-bom.csv`, the audit and live-read files, each with its read date), then from 890 vendor pages read through the lab Pi's browser on 2026-12-16 and 2026-12-17 (`vendor_read.py`, logged in [`reads.csv`](reads.csv)):

| site | pages read | with a price |
|---|---|---|
| automationdirect.com | 190 | 156 |
| boltdepot.com | 185 | 185 |
| mscdirect.com | 139 | 139 |
| speedymetals.com | 84 | 45 |
| fastenal.com | 70 | 70 |
| digikey.com | 29 | 13 |
| 8020.net | 20 | 18 |
| uline.com | 16 | 16 |
| thorlabs.com | 14 | 12 |
| zoro.com | 10 | 0 |
| pishop.us | 9 | 7 |
| idealvac.com | 8 | 8 |
| brennaninc.com | 7 | 7 |
| (refused: not on the allowed list) | 6 | 0 |
| idec.com | 6 | 0 |
| woodcraft.com | 6 | 6 |
| swagelok.com | 5 | 0 |
| tameson.com | 5 | 5 |
| bambulab.com | 5 | 4 |
| winford.com | 5 | 3 |
| metalsdepot.com | 5 | 0 |
| trcelectronics.com | 4 | 3 |
| solutionsdirectonline.com | 4 | 1 |
| safetysign.com | 4 | 2 |
| escooptics.com | 4 | 1 |
| machinevisiondirect.com | 3 | 1 |
| gemssensors.com | 3 | 2 |
| beeplastic.com | 3 | 2 |
| strongtie.com | 3 | 0 |
| ampcosafetytools.com | 3 | 0 |
| homedepot.com | 2 | 0 |
| omega.com | 2 | 0 |
| grainger.com | 2 | 0 |
| harting.com | 2 | 0 |
| sustainablesupply.com | 2 | 1 |
| waveshare.com | 2 | 2 |
| phoenixcontact.com | 2 | 0 |
| mcmaster.com | 1 | 0 |
| safetyemporium.com | 1 | 1 |
| kele.com | 1 | 0 |
| albanycountyfasteners.com | 1 | 0 |
| picotech.com | 1 | 0 |
| mouser.com | 1 | 0 |
| onlinemetals.com | 1 | 0 |
| galco.com | 1 | 0 |
| cleatech.com | 1 | 1 |
| airgas.com | 1 | 0 |
| teyuchiller.com | 1 | 0 |
| wolfautomation.com | 1 | 0 |
| alliedelec.com | 1 | 0 |
| newark.com | 1 | 0 |
| harrisproductsgroup.com | 1 | 0 |
| crydom.com | 1 | 0 |
| labfacility.com | 1 | 0 |
| partssource.com | 1 | 0 |
| dwyeromega.com | 1 | 0 |
| hummel.com | 1 | 0 |
| misumi-ec.com | 1 | 0 |

- **Blocked:** albanycountyfasteners.com, digikey.com, galco.com, mcmaster.com, mouser.com, newark.com, phoenixcontact.com, wolfautomation.com answered the rig with a block page or a bot check. Each was recorded once and not retried. **McMaster-Carr** was blocked from the first read, so new McMaster part numbers could not be priced; McMaster parts the repo had already read keep those prices and dates. New screws, nuts and washers come from **Bolt Depot**, whose product pages carry exact product numbers and each, bag and bulk prices.
- **Gaps:** 72 of FT-1's 466 parts carry an estimated price ($4,500 of the $68,500 spent on parts; shop time, services and charges are the other $13,500); 45 have no exact part number yet ($2,000: 5 connector, 4 made part (outside), 4 valve, 4 sensor, 3 raw stock, 3 screw), and 83 have no link. Each says why in `notes`. Made parts carry their piece ID (and Xometry quote number, where there is one) as the part number, and link to their drawing in `fab/drawings/`.

## Reconciliation with parts.csv

Every parts.csv row with a quantity maps to the BOM lines that replace it ([`reconcile.md`](reconcile.md)): 74 rows map to lines counted from the model; 33 map only to fixed lines, because the model doesn't draw them (safety items, shop time, the glovebox, the cooling loop); 1 maps to nothing.

| | parts.csv FT-1 | BOM FT-1, shop route | BOM FT-1, outside route |
|---|---|---|---|
| total | $56,404-$92,542 | $81,988 | $75,375 |

Largest differences against parts.csv's midpoint (FT-1, shop route):

| id | parts.csv item | parts.csv | BOM | BOM - midpoint |
|---|---|---|---|---|
| L10 | Recirculating chiller for the water-cooled YLR-400-SM (L1) and the sca | $1,000-$2,500 | $0.00 | -$1,750 |
| F1 | 6061 deck plate, well block, plates, rod tube, seals, fasteners | $350-$600 | $2,224 | +$1,749 |
| S20 | Vacuum listed for combustible metal dust (Class II Div 1 Group E, NFPA | $0.00-$3,190 | $3,190 | +$1,595 |
| P1 | Inert glovebox for powder loading (if the lab has none free) | $0.00-$2,730 | $2,730 | +$1,365 |
| C6 | Control cabinet: 24 x 24 x 8 in steel wall-mount enclosure with its ba | $1,000-$1,500 | $2,405 | +$1,155 |
| H2b | Heater control for FT-1 and FT-1V: as H2, with a 600 W 24 V supply (Me | $538-$768 | $1,172 | +$519 |
| C1 | PC with a free PCIe slot (Windows) for the RTC4 | $0.00-$1,000 | $1,010 | +$510 |
| MON1 | Layer camera: Raspberry Pi HQ Camera (IMX477), 16 mm C-mount lens, Tho | $320-$340 | $819 | +$489 |
| S4 | Room O2-deficiency monitor | $663-$1,275 | $554 | -$416 |
| E4 | Scan-head frame, 80/20: 30-3030 5.34 m in 16 pieces (rails, cross memb | $1,000-$1,500 | $848 | -$402 |
| G8 | Sample pump for the trace analyzer, if the box's +5-10 mbar can't push | $0.00-$791 | $791 | +$396 |
| F1t | FT-1T3 stock: 6061 for the T3 block (2 x 4 x 6 in.), platen (1 x 2-1/2 | $421-$600 | $119 | -$391 |

**Priced in parts.csv, not in the BOM:** H4b (Four more ceramic standoffs under the T3 block: a second 5/16 in. x 6 in. glass-).

**In the BOM, not priced in parts.csv:** L10w: $3,472 shop route, $3,472 outside route; build consumables: $398 shop route, $407 outside route; made parts, ordered finished: $129 shop route, $7,845 outside route.

## The order rows

[`order-rows.md`](order-rows.md) ([csv](order-rows.csv), `orders.py`) lists the 497 rows to order for one FT-1, following PR 466's shop plan: of FT-1's 63 made pieces, 25 are made here and 38 are bought outside. Each row takes the order list's group (now, soon or wait), route and approve-by date from its parts.csv row (`../shop/out/order-now.csv`); a made piece's own hardware goes with the stock kit F1 (F1t for the T3 bed), as `reconcile.py` maps it.

| section | rows | cost |
|---|---|---|
| A bought parts | 424 | $67,205 |
| B made pieces bought outside | 41 | $2,990 |
| C stock for pieces made here | 30 | $1,007 |
| D shop time and services | 2 | $10,261 |
| **total** | **497** | **$81,463** |

| order list group | rows | cost |
|---|---|---|
| now | 116 | $25,519 |
| soon | 266 | $21,990 |
| wait | 106 | $24,071 |
| not on the order list | 8 | $422 |
| shop time (not an order) | 1 | $9,461 |

Shop time follows the plan's hours (112.4 h for the pieces made here, 33.1 h of bench work on the bought ones, at $65/h) instead of parts.csv's F2b + F2d ($12,379), which assume every piece is made here. Stock rows that only serve pieces bought outside drop out.

## Holes and fasteners

[`holes.md`](holes.md) has both checks. In the assembled FT-1 model (`holes.py`): 1,090 holes, of which 275 hold a fastener, 215 hold another part (a heater, a thermocouple, a tube) and 600 are empty (183 of them in our made parts); 343 fasteners, of which 218 sit in a hole, 55 in a T-slot and 70 in no hole. Against the made pieces' hole tables (`lines/*-holes.csv`): 245 hole and fastener groups, of which 43 don't match.

## Done

- **Every instance counted from the model.** The fast-track model built in all seven states; every one of its parts is claimed by one of the 763 lines (`check.py`: 0 errors, 0 unclaimed). Where the model doesn't draw a screw, its made piece's hole table counts it.
- **One row per unique orderable part, with its quantity:** [`bom-full.csv`](bom-full.csv), 466 for FT-1 (1,967 pieces, 2,260 with spares), with FT-0 and FT-1V as columns, the spares, packs and prices, the sub-assembly, and whether the count came from the CAD.
- **The cross-check against parts.csv's kits:** [`reconcile.md`](reconcile.md). Every kit row maps to the rows that replace it, with the cost difference; only H4b maps to nothing.
- **The order rows:** [`order-rows.md`](order-rows.md), 497 rows following PR 466's shop plan and order list, checked against the order list's 100 rows.
- **The every-step video's gaps (PR 477, chapter 3):** all 183 empty holes resolved one by one, and its 51 gaps answered ([`gaps.md`](gaps.md)). 4 screws were lengthened (MK-15c's M6 x 40) and 2 added with standoffs (MK-22a); the snug joints get a table of all 493 screws by thread size.
- **An independent recount** of 94 sampled rows agreed on 87; the rest were fixed or explained ([`out/recount.md`](out/recount.md)).
- **A second pass on vendor pages** through the lab Pi (read-only, logged in [`reads.csv`](reads.csv)): 48 exact parts and 39 substitutes found for the 152 rows that still lacked a part number or link, folded into 86 lines (33 marked `[substitute: ...]` in their description). 5 finds were not taken (a wrong size, rating or range, or a pack far past the need), and their lines keep the estimate with the reason in `notes`.
- **The base merged in** (shop plan, order list, every-step video), with the order list's choice to cool the laser from the building's water: the cooling loop's 34 bought lines replace the chiller. Merged again after the feed-piston study (PR 474) landed; nothing in it feeds the BOM.
- **Repeatable:** every output comes out the same on every run (`orders.py` used to break ties between order-list rows in set order, which changes from run to run).

## Not done

- **Part numbers:** 45 of FT-1's parts still have no exact part number ($2,000) and 83 no link; 72 carry an estimated price ($4,500). McMaster-Carr, Digi-Key, Mouser, Galco and Newark block the lab Pi's browser, so their parts keep the prices the repo already had, and new ones from them went to Bolt Depot, AutomationDirect or MSC where those sell the same part.
- **Torque values** for the joints the video shows as snug: [`gaps.md`](gaps.md) has every screw by thread size and where torque matters most, but no values are set.
- **Design questions flagged, not changed in the CAD:** MK-22a's 4 cage-rod holes; MK-04 hole D's set screw stops short of the rod; the B5 plate lacks 2 M6 taps and the B9 plate its taps; the reel disc's DXF lacks its holes; the cube-to-plate joint; banjo-bolt access; the E7 fan bracket's feet on the argon-tight wall; MK-10c/d's M3 taps against the interlock switch's M4 screws; and MK-01 hole F, drawn for #10 studs where the model has 3/8-16.
- **Substitutes to confirm before ordering:** a cup-point set screw for MK-25's dog point, 20 AWG ferrules on the 22 AWG signal wires, Bimed glands for Hummel's, and AutomationDirect's control cables (conductor counts include the ground). From the last batch: inch-size bonded washers (1/4 in. and #10) for the M6 and M5 seals, an M4 x 10 dowel for the T3 plate's 4 x 8 (shorten it 2 mm), an M2 x 4 button head for the cord clamp's x 3, GC Valves solenoids for ASCO's 8262G022 (check Cv and the analyzer valve's seat leakage), commercial loop clamps for the AS21919 ones, and a Cat6a overall-foil cable for the S/FTP one. Each says what differs in its description.
- **Packs much bigger than the need:** 18 rows buy ten times what FT-1 uses or more, $1,500 in all. The largest are 7 AutomationDirect MTW spools (500 ft, the shortest it sells) for 42 m of cabinet wire ($769), 4 Fastenal packages of 10 to 200 for 1 to 6 pieces, a $128 bag of 100 stainless ties for 2, and a 12-bottle case of alcohol for 1. Check the lab's stock or buy these short elsewhere before ordering.
- **Backordered when read:** Cover slide: Esco Optics P140040; Solenoid valve: Tameson Burkert 6213 (267215); Portable cord SJOOW 14/3: AutomationDirect H11131403-1; Pressure transmitter: AutomationDirect SPTD25-20-3000H. Check them against the order list's need-by dates before ordering.
- **Not drawn, so estimated:** the cooling loop, the safety items, consumables, and the screws counted from the hole tables. Each line's `count_basis` says how.
- **Order list gaps:** the build consumables (anti-seize, wipes, thread locker, Kapton tape, alcohol, lens tissue, filament, tapping fluid) aren't on the order list; FT-0's own rows there aren't in FT-1's order rows.

