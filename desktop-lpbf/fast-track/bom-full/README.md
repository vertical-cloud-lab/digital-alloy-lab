# FT-1's full bill of materials, down to the screw

**FT-1, with all three of its beds: 417 unique orderable parts, 1,914 pieces (2,213 with spares) and 59 parts bought by length. They cost $68,500 if the lab makes the made parts (the shop route, as parts.csv prices it), or $61,500 if they are ordered finished (the outside route). parts.csv gives $48,500-$78,000 for FT-1.**

| | FT-1 | FT-0 | FT-1V |
|---|---|---|---|
| unique orderable parts | 417 | 355 | 407 |
| pieces (parts sold by the piece, pair or set) | 1,914 | 1,759 | 1,897 |
| pieces with spares | 2,213 | 2,016 | 2,192 |
| parts bought by length (extrusion, tube, wire, stock) | 59 | 51 | 58 |
| services and charges (shop time, outside EDM, 80/20 cuts and taps) | 7 | 5 | 5 |
| **cost, shop route** | **$68,334** | $53,473 | $75,038 |
| cost, outside route | $61,729 | $49,899 | $69,416 |
| parts.csv, low-high | $48,305-$77,851 | $34,814-$57,538 | $54,630-$82,069 |

On the outside route FT-1 has 440 unique parts and 1,955 pieces: the raw stock and shop time drop out, and the made parts come in as ordered pieces. Costs include spares (10 %, at least 2, on small hardware) and whole packs, but not tax or shipping. Prices over $1,000 are rounded to the nearest $500 in prose; the tables give exact sums.

Built for [the request on PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294), on the model as of this branch's base (`claude/desktop-lpbf-fast-track`, 2026-12-16).

## The 10 parts with the most pieces (FT-1)

| | part | vendor and part number | pieces |
|---|---|---|---|
| 1 | Insulated wire ferrules, 18 AWG (Z+F), 500/pk | AutomationDirect V30AE000009 | 200 |
| 2 | M6 x 1.0 x 12 mm button head socket cap screw, 18-8 stainless (stand brackets; cabinet fee | Bolt Depot 6644 | 127 |
| 3 | 80/20 13117 30 series M6 standard drop-in T-nut | 80/20 Inc. 13117 | 125 |
| 4 | Cable ties, 8 in., UV-black nylon, 100/pk (the cables along the bench and the stand) |   | 100 |
| 5 | Insulated wire ferrules, 14 AWG |   | 80 |
| 6 | Feed-through terminal block, screw, gray, 24-12 AWG (DINnector), 100/pk | AutomationDirect DN-T12-A | 72 |
| 7 | 80/20 30-4302 30 series 2-hole inside corner bracket (tie bars to the uprights) | 80/20 Inc. 30-4302 | 58 |
| 8 | Insulated wire ferrules, 22 AWG |   | 40 |
| 9 | M8 x 1.25 hex nylon-insert lock nut, class 8 steel, zinc plated (DIN 985) | Bolt Depot 4806 | 24 |
| 10 | M8 x 1.25 x 80 mm hex head bolt, class 8.8 steel, zinc plated (DIN 931, partly threaded) | Bolt Depot  | 24 |

## Files

| file | what |
|---|---|
| [`bom-full.csv`](bom-full.csv) | one row per unique orderable part: vendor, exact part number and link, quantity in FT-1, FT-0 and FT-1V, spares, packs, unit and extended price, sub-assembly, whether the count came from the CAD, and the outside route's quantity and cost |
| [`by-subassembly.md`](by-subassembly.md) ([csv](by-subassembly.csv)) | every line by sub-assembly, before identical parts are merged |
| [`cart-by-vendor.md`](cart-by-vendor.md) ([csv](cart-by-vendor.csv)) | what to order from each vendor, in packs |
| [`reconcile.md`](reconcile.md) ([csv](reconcile.csv)) | parts.csv, row by row and kit by kit, against the lines that replace it |
| [`holes.md`](holes.md) | holes with no fastener and fasteners with no hole |
| [`lines/`](lines/) | the source: one file a work area, one row a line, with how it was counted and priced; `<area>-holes.csv` checks each made piece's hole table against the lines |
| [`reads.csv`](reads.csv) | every vendor page read for this, with the time and what it showed |
| [`out/`](out/) | the collector's tables (every model part, solid, cable and fab hole), the inventory by area, the line audit and the geometric hole check |

## How it was counted

1. **The model, in every state.** `collect.py` builds the fast-track CadQuery model (`cad/ft_model.py`) as S1, S2, FT-0, FT-1 with each of its three beds (T3, Ø40, Ø25) and FT-1V, and records every part (754 distinct names), every solid's oriented box, the cable table (`cad/ft_electrical.py`) and fab/parts.py's 79 made pieces with their hole tables. `sizes.py` sizes the solids of the rest.
2. **Configurations.** `model.py`: FT-1 is S1 + S2 + FT-1 with all three beds (FT-1 orders all three, as parts.csv does: 15 heaters); FT-0 is S1 + S2 + FT-0; FT-1V is S1 + FT-1V plus S2's beam dump. A part in several builds counts once, at its largest count. FT-1 doesn't order FT-0's own parts (its flowmeter regulator, H2's LRS-350 supply, the spreader bar), matching parts.csv's FT1 column.
3. **Lines.** Seven areas (frame and bench; enclosure and optics; bed and recoater; gas and water; electrical; monitoring and safety; raw stock and services) each wrote `lines/<area>.csv`. A line counts from the model by naming model parts and a count per part (its solids, its summed cut length, or a number read off the part's name), from fab/parts.py's piece table, from the cable table, or is a fixed count with its reasoning. `check.py` checks every line and that **every model part is claimed** by a line: either one that orders it or one that says what it comes with (a supply's case and screws come with the supply; made parts come from stock).
4. **Merge.** `bom_full.py` merges identical parts across areas by vendor and part number. Of FT-1's 417 parts, 306 are counted from the CAD entirely, 13 partly, and 98 are estimates: safety items, consumables and undrawn hardware, with the reasoning in `count_basis`.
5. **Spares and packs.** Small hardware (screws, nuts, washers, T-nuts, inserts, pins, standoffs, rivets, seals, terminals, ferrules, ties, anchors) gets 10 % spares, at least 2. Packs are the cheaper of the vendor's two ways to buy (each or bag, length or spool) that covers the quantity and the spares.

## Part numbers and prices

Part numbers and prices come from the repo first (parts.csv and its notes, `cad/fasteners.py`, `mcmaster-parts.csv`, `electrical-bom.csv`, the audit and live-read files, each with its read date), then from 468 vendor pages read through the lab Pi's browser on 2026-12-16 (`vendor_read.py`, logged in [`reads.csv`](reads.csv)):

| site | pages read | with a price |
|---|---|---|
| boltdepot.com | 174 | 88 |
| mscdirect.com | 82 | 0 |
| automationdirect.com | 48 | 0 |
| speedymetals.com | 38 | 0 |
| digikey.com | 29 | 0 |
| 8020.net | 17 | 0 |
| thorlabs.com | 11 | 0 |
| zoro.com | 8 | 0 |
| idealvac.com | 8 | 0 |
| brennaninc.com | 7 | 0 |
|  | 6 | 0 |
| swagelok.com | 5 | 0 |
| uline.com | 5 | 0 |
| machinevisiondirect.com | 3 | 0 |
| trcelectronics.com | 3 | 0 |
| idec.com | 3 | 0 |
| pishop.us | 2 | 0 |
| solutionsdirectonline.com | 2 | 0 |
| mcmaster.com | 1 | 0 |
| safetyemporium.com | 1 | 0 |
| kele.com | 1 | 0 |
| albanycountyfasteners.com | 1 | 0 |
| picotech.com | 1 | 0 |
| tameson.com | 1 | 0 |
| mouser.com | 1 | 0 |
| onlinemetals.com | 1 | 0 |
| galco.com | 1 | 0 |
| homedepot.com | 1 | 0 |
| omega.com | 1 | 0 |
| grainger.com | 1 | 0 |
| gemssensors.com | 1 | 0 |
| cleatech.com | 1 | 0 |
| bambulab.com | 1 | 0 |
| airgas.com | 1 | 0 |
| teyuchiller.com | 1 | 0 |

- **Blocked:** albanycountyfasteners.com, digikey.com, galco.com, mcmaster.com, mouser.com answered the rig with a block page or a bot check. Each was recorded once and not retried. **McMaster-Carr** was blocked from the first read, so new McMaster part numbers could not be priced; McMaster parts the repo had already read keep those prices and dates. New screws, nuts and washers come from **Bolt Depot**, whose product pages carry exact product numbers and each, bag and bulk prices.
- **Gaps:** 146 of FT-1's 417 parts carry an estimated price ($4,500 of the $55,000 spent on parts; shop time, services and charges are the other $13,500); 106 have no exact part number yet ($2,500: 11 wire, 10 screw, 10 raw stock, 9 cable, 6 connector, 6 consumable), and 152 have no link. Each says why in `notes`. Made parts carry their piece ID (and Xometry quote number, where there is one) as the part number, and link to their drawing in `fab/drawings/`.

## Reconciliation with parts.csv

Every parts.csv row with a quantity maps to the BOM lines that replace it ([`reconcile.md`](reconcile.md)): 74 rows map to lines counted from the model; 33 map only to fixed lines, because the model doesn't draw them (safety items, shop time, the glovebox, the chiller); 1 maps to nothing.

| | parts.csv FT-1 | BOM FT-1, shop route | BOM FT-1, outside route |
|---|---|---|---|
| total | $48,305-$77,851 | $68,334 | $61,729 |

Largest differences against parts.csv's midpoint (FT-1, shop route):

| id | parts.csv item | parts.csv | BOM | BOM - midpoint |
|---|---|---|---|---|
| F1 | 6061 deck plate, well block, plates, rod tube, seals, fasteners | $350-$600 | $2,176 | +$1,701 |
| S20 | Vacuum listed for combustible metal dust (Class II Div 1 Group E, NFPA | $0.00-$3,190 | $3,190 | +$1,595 |
| P1 | Inert glovebox for powder loading (if the lab has none free) | $0.00-$2,730 | $2,730 | +$1,365 |
| L10 | Recirculating chiller for the water-cooled YLR-400-SM (L1) and the sca | $1,000-$2,500 | $550 | -$1,200 |
| C6 | Control cabinet: 24 x 24 x 8 in steel wall-mount enclosure with its ba | $1,000-$1,500 | $1,868 | +$618 |
| C1 | PC with a free PCIe slot (Windows) for the RTC4 | $0.00-$1,000 | $1,010 | +$510 |
| MON1 | Layer camera: Raspberry Pi HQ Camera (IMX477), 16 mm C-mount lens, Tho | $320-$340 | $819 | +$489 |
| E4 | Scan-head frame, 80/20: 30-3030 5.34 m in 16 pieces (rails, cross memb | $1,000-$1,500 | $800 | -$450 |
| S4 | Room O2-deficiency monitor | $663-$1,275 | $554 | -$416 |
| G8 | Sample pump for the trace analyzer, if the box's +5-10 mbar can't push | $0.00-$791 | $791 | +$396 |
| F1t | FT-1T3 stock: 6061 for the T3 block (2 x 4 x 6 in.), platen (1 x 2-1/2 | $421-$600 | $119 | -$391 |
| H2b | Heater control for FT-1 and FT-1V: as H2, with a 600 W 24 V supply (Me | $538-$768 | $1,038 | +$384 |

**Priced in parts.csv, not in the BOM:** H4b (Four more ceramic standoffs under the T3 block: a second 5/16 in. x 6 in. glass-).

**In the BOM, not priced in parts.csv:** build consumables: $398 shop route, $423 outside route; made parts, ordered finished: $129 shop route, $7,845 outside route.

## Holes and fasteners

[`holes.md`](holes.md) has both checks. In the assembled FT-1 model (`holes.py`): 1,090 holes, of which 275 hold a fastener, 215 hold another part (a heater, a thermocouple, a tube) and 600 are empty (183 of them in our made parts); 343 fasteners, of which 218 sit in a hole, 55 in a T-slot and 70 in no hole. Against the made pieces' hole tables (`lines/*-holes.csv`): 245 hole and fastener groups, of which 43 don't match.

