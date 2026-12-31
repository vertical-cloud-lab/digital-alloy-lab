# Dec 30 re-check: parts named for 21 lines (picks B)

Each line's item, waits_on and change notes in `shop/out/jan4-final.csv` were read against the audit or PR text it came from, then one part was read live, mostly through the lab's browser rig (McMaster-Carr, Bolt Depot, Fastenal, MSC, DwyerOmega) and the Mouser and Digi-Key APIs. All times are UTC on 2026-12-30. Prices are catalog prices from public pages.

The rows are in `ops-picks-b.csv` (proposed ops rows) and `shop/jan4-final/reads/dec30-picks-b.csv` (the reads). F13-LOWHEAD is the audits 1-2 re-check's new line for the stage's low-head screws. It has no row in the reads file because the line exists only after `merge_ops.py` has run, and a read for a missing line stops `jan4_final.py`. Its read is in its ops row's note and below.

A dry run in a copy of the tree (`merge_ops.py`, then `jan4_final.py`) built with no stale reads from this file. Totals: 12 lines BUY ($834.28 in all, including L404's unchanged $14.30), 8 HOLD, 1 ONLY IF.

## L280

| | |
|---|---|
| Need | M3 x 25 socket head, stainless, 8 used (audit 2 F-03b; B0183) |
| Part chosen | Bolt Depot 22474, qty 10 |
| Why it fits | Read on its page: 316 (A4), M3 x 0.5 x 25, DIN 912. Replaces the M3 x 35 (22476) the line still carried. |
| Price | $0.18 each (qty 10) |
| Stock | no count shown; an each-price row with a quantity box |
| Lead | not shown |
| Link | [link](https://boltdepot.com/Product-Details?product=22474) |
| Read | 2026-12-30T19:15Z, the seller's page (browser rig) |
| Status | BUY |

Bolt Depot 22474: metric socket cap, stainless 316 (A-4), 3 mm x 0.5 mm x 25 mm, DIN 912/ISO 4762; $0.18 each, $13.97 per 100, $129.00 per 1,000.

Audit 2 F-03b's M3 x 25. The line still carried 22476, Bolt Depot's M3 x 35 (read on the same site: the 316 series runs 22468 to 22476). 22474 read on its own page through the rig: 316, 25 mm, DIN 912. B0183 needs 8; 10 kept.

## L108

| | |
|---|---|
| Need | M5 x 20 socket head, 316, 4 used (audit 2 F-08; B0195), but MK-07 is not made |
| Part chosen | Bolt Depot 22502, qty 6 |
| Why it fits | 316, M5 x 0.8 x 20, DIN 912. McMaster's numbers next to 92290A252 are other lengths. Named only in case the hold lifts. |
| Price | $0.33 each (qty 6) |
| Stock | no count shown; an each-price row with a quantity box |
| Lead | not shown |
| Link | [link](https://boltdepot.com/Product-Details?product=22502) |
| Read | 2026-12-30T19:15Z, the seller's page (browser rig) |
| Status | HOLD: Port plate S drawn (line L091): its drawing sets these screws' size and length. MK-07, which they were for, is not made (line L240). Port plate S's M5 socket screws are already in line A8-A42-PR-562, so this line may be a duplicate to drop. |

Bolt Depot 22502: metric socket cap, stainless 316 (A-4), 5 mm x 0.8 mm x 20 mm, DIN 912/ISO 4762; $0.33 each, $25.08 per 100.

McMaster's 92290A family has no M5 x 20 at the numbers next to 92290A252 (92290A249 and 92290A250 read: other lengths), so the part is named at Bolt Depot instead. Status stays HOLD as the audits 1-2 re-check set it (MK-07 not made); this row only names the part in case the hold lifts. 4 used (B0195) plus 2 spares.

## L404

| | |
|---|---|
| Need | M3 x 8 standard socket head for the 6 non-stage uses (B0486 less F-13's 8) |
| Part chosen | McMaster-Carr 92290A113, qty 1 |
| Why it fits | 316 M3 x 8, the standard head the audits 1-2 re-check put back for the 6 non-stage screws. No change, read only. |
| Price | $14.30 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/92290A113/) |
| Read | 2026-12-30T19:48Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 92290A113: 316 stainless socket head screw, M3 x 0.5 mm, 8 mm long, standard head; $14.30 per pack of 50.

Read only: the line keeps 92290A113, which is the right part for the 6 standard-head uses the audits 1-2 re-check left here (stage shield foot 3, Ø25 sleeve flange 3). The 8 low-head screws for the X-LSM150A's base slots are named on F13-LOWHEAD (next row), not here: naming the low head on L404 as asked would undo that split and leave the 6 standard screws with no line.

## F13-LOWHEAD

| | |
|---|---|
| Need | DIN 7984 low-head M3 x 8, 8 for the X-LSM150A's base slots, no washers (audit 2 F-13) |
| Part chosen | McMaster-Carr 92855A309, qty 1 |
| Why it fits | DIN 7984, head 5.5 x 2.0 mm, fits the Ø6.0 x 2.2 mm counterbore with 0.2 mm to spare. 18-8, as F13-LOWHEAD asks. 2 mm hex key. |
| Price | $7.55 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/92855A309/) |
| Read | 2026-12-30T19:15Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 92855A309: 18-8 stainless low-profile socket head screw, M3 x 0.5 mm x 8 mm, DIN 7984, head 5.5 mm across x 2 mm high, 2 mm hex drive, fully threaded; $7.55 per pack of 25.

Audit 2 F-13: the X-LSM150A's base slots (counterbore Ø6.0 x 2.2 mm, carriage 3.5 mm above its floor) need a 2.0 mm head; 8 used, no washers. 92855A309's head is 5.5 x 2.0 mm, inside the Ø6.0 counterbore, so it sits 0.2 mm below the floor. Takes a 2 mm hex key (not the 2.5 mm of a standard M3). One pack of 25 covers the 8.

## L305

| | |
|---|---|
| Need | Snap hooks for 3/16 in. chain, 2 per cylinder (B0254) |
| Part chosen | Fastenal 0543158, qty 4 |
| Why it fits | 1/4 in. opening takes the chain's 0.21 in. wire; 120 lb working load. |
| Price | $6.71 each (qty 4) |
| Stock | Available Inventory |
| Lead | ships from the manufacturer within 9 days |
| Link | [link](https://www.fastenal.com/product/details/0543158) |
| Read | 2026-12-30T19:37Z, the seller's page (browser rig) |
| Status | BUY |

Fastenal 0543158: 2 in. OAL x 3/16 in. OAW stainless snap hook, 1/4 in. opening, 120 lb WLL; online price $6.71 each.

B0254: 2 hooks per cylinder. Stainless in place of the item's zinc-plated steel, 2 in. in place of about 2-1/2 in. The 1/4 in. opening takes the 0.21 in. wire of L306's chain. It ships from the maker within 9 days, so order by about Jan 12 for Jan 27. Only one cylinder is bought now (L243), so 2 would do until the second arrives. Possibly a duplicate of L320 (Uline H-10677 bracket, sold with straps): see the notes.

## L306

| | |
|---|---|
| Need | 3/16 in. grade 30 chain, 3 ft per cylinder, 6 ft (B0255) |
| Part chosen | McMaster-Carr 3592T31, qty 10 |
| Why it fits | Grade 30, 3/16 in., 800 lb. McMaster sells set lengths: 10 ft covers 6. |
| Price | $2.67 each (qty 10) |
| Stock | no delivery line captured on this page |
| Lead | not captured |
| Link | [link](https://www.mcmaster.com/3592T31/) |
| Read | 2026-12-30T19:23Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 3592T31: straight-link chain, grade 30, zinc-plated steel, 3/16 in. trade size, 0.21 in. wire, 800 lb; $2.67 per ft, sold in 5, 10, 25, 50 ft and longer lengths.

B0255: 3 ft per cylinder, 2 cylinders. McMaster cuts only set lengths, so 10 ft is the smallest that covers 6 ft ($26.70). The page read gave no delivery line; McMaster's other pages read the same hour say Delivers tomorrow. Possibly a duplicate of L320 (see notes).

## A8-A51-PR-506

| | |
|---|---|
| Need | 40 psig relief after the regulator, ASME, inert gas, threaded outlet, at least 950 std L/min of argon (PR 506 GAS.md; audit 5 F4) |
| Part chosen | McMaster-Carr 4673K71, qty 1 |
| Why it fits | ASME VIII pop safety valve for air and inert gas, set 40 psi, threaded 3/4 NPT outlet. The only 40 psi McMaster valve with a pipeable outlet; no 1/4 NPT one exists. |
| Price | $168.99 each |
| Stock | no delivery line until a set pressure is chosen |
| Lead | not shown |
| Link | [link](https://www.mcmaster.com/4673K71/) |
| Read | 2026-12-30T19:22Z, the seller's page (browser rig) |
| Status | HOLD: Its rated flow at 40 psig (needs 34 SCFM argon, about 37 SCFM air or more; McMaster's page gives no flow), a 1/2 NPT branch at the regulator's outlet (no line carries that tee or adapter), and where the 3/4 NPT outlet goes (Facilities and EHS). |

McMaster 4673K71: remote-discharge ASME-code pop safety valve for air and inert gas, 1/2 NPT male bottom inlet x 3/4 NPT female side relief port, bronze body, brass seal, set pressure 40 psi among those offered, no test lever; $168.99.

McMaster has no 1/4 NPT ASME pop-safety valve with a threaded outlet: its 1/4 in. ones at 40 psi (9889K19 $32.79, 48435K72 $6.67) vent from an open side port. So the item's '1/4 NPT' cannot be met with a pipeable outlet; this is the smallest. No flow is published on the page. A search snippet (not read) gives 50 SCFM at a 10 psi set for Kunkle's 6010 bronze 1/2 x 3/4 valve; scaled by absolute pressure that is about 100 SCFM at 40 psi, comfortably over 37, but McMaster does not name the maker. HOLD until the flow is confirmed.

## C3-PTEST

| | |
|---|---|
| Need | Pressure test of the laser's water circuit before the 30-day return |
| Part chosen | McMaster-Carr 50785K72, qty 1 |
| Why it fits | Reuses L201's gauge and L154's port adapters, so only a tee, a Schrader valve and a pump are new. |
| Price | $38.60 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/50785K72/) |
| Read | 2026-12-30T19:39Z, the seller's page (browser rig) |
| Status | HOLD: The laser's water ports read (measuring sheet, row L7), which names line L154's adapters; a Schrader valve and a floor pump still to be named or borrowed (not read). |

McMaster 50785K72: brass pipe fitting, tee, 1/4 NPT female all ports; $8.60. Bundle price 38.60 = tee 8.60 (read) + Schrader valve about 5 and floor pump about 25 (estimates, not read).

The gauge is L201's (reused), and the port fittings duplicate L154 (same parts: the laser's two water ports to 3/8 in. hose), so neither is bought here. If the shop has a bike floor pump, the price drops to about 14.

## L045

| | |
|---|---|
| Need | 1/4 in. 6061-T651 plate, at least 16 x 19 in. |
| Part chosen | McMaster-Carr 1651T43, qty 1 |
| Why it fits | 6061-T651, 1/4 in. ±0.012 in., 24 x 24 in., ASTM B209. |
| Price | $255.60 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/1651T43/) |
| Read | 2026-12-30T19:42Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 1651T43: polished multipurpose 6061 aluminum, brushed, 1/4 in. thick, 24 x 24 in., T651, ASTM B209, thickness ±0.012 in.; $255.60 each.

$105 over the list's $150. A mill-finish 6061 plate in 20 x 20 or 24 x 24 would likely be cheaper (a local metals supplier or a cut-to-size seller), but none was read; McMaster's family page for plain multipurpose 6061 did not render through the rig.

## L210

| | |
|---|---|
| Need | Flow switch that opens before the dump's tap water falls under 0.75 gpm (2.84 L/min) |
| Part chosen | McMaster-Carr 42015K23, qty 1 |
| Why it fits | 1 gpm rising set point resets about 0.2 gpm lower, near 0.8 gpm, above the Kentek's 0.75. 3/8 NPT male; 2 x 126HBL-6-6 to the 3/8 in. hose. |
| Price | $95.83 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/42015K23/) |
| Read | 2026-12-30T19:23Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 42015K23: fixed-set-point flow switch, straight, polypropylene, 3/8 NPT male, 1 gpm set point, about 0.2 gpm set-to-reset, ±20%, 125 psi at 70 F, 300 mA at 30 VDC; $82.55. Bundle 95.83 = 82.55 + 2 x MSC 01045608 (Parker 126HBL-6-6) at $6.64, In Stock, read 19:39.

The 0.75 gpm set point in waits_on would trip low: a fixed set point is on rising flow and the switch only opens at its reset, about 0.2 gpm lower, so a 0.75 gpm switch would not open until about 0.55 gpm, under the Kentek's 0.75 gpm (2.84 L/min). A 1 gpm switch resets near 0.8 gpm. With ±20% the tap must give more than 1.2 gpm (4.5 L/min) for it to close at all; check its trip against the FT-110 at S2. Madison FS-series 0.75 gpm switches read at $79 to $139 all ship in 15 business days, too late for Jan 21. The 2 barbs (MSC) could ride on L270, the same part. The input is the wiring thread's spare MCC 128 channel (audit 7).

## C1-EXTRAS

| | |
|---|---|
| Need | Ball valve, push button, 3/8 in. check valve, compound gauge tee, strainer or filter after the booster (audit 6 C1, C2, C9, C10) |
| Part chosen | McMaster-Carr 7775K53, qty 1 |
| Why it fits | Each part to C1/C2/C9's sizes: 3/8 NPT valve and check, 1/4 NPT gauge on a 1/4 NPT tee with 3/8 in. barbs. |
| Price | $141.25 each |
| Stock | Delivers tomorrow (McMaster parts); Mouser 11 in stock |
| Lead | Delivers tomorrow; Mouser 17 days for more |
| Link | [link](https://www.mcmaster.com/7775K53/) |
| Read | 2026-12-30T19:41Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 7775K53: 3/8 NPTF female x female brass spring check valve, 0.3 psi crack, 1000 psi; $31.20, read 19:41. Others: 4912K93 $11.87 (19:37); 38545K163 $42.46 (19:34); 50785K72 $8.60 (19:39); Mouser 996-XB7NA31 $14.15, stock 11 (API, 19:50); MSC 125HBL-6-4 01045442 2 x $7.06 (Dec 29 read, not read today); DirectMaterial VYSS1-038-100mc $18.85 (Dec 29 read for L145, not read today). Sum 141.25.

Four sellers in one line: the push button belongs in the Mouser cart, the barbs in MSC's, the strainer in DirectMaterial's. Flags: the ball valve is rated 200 psi at 100 F, under the booster's 17 bar (about 250 psi) dead-head, but it is closed only while the relief is set; audit 6 C10 asks for a filter after the pump (carbon fines), and a 100 um strainer won't catch fines: the strainer here is a placeholder for that decision; the check valve's own joints (two nipples or barbs and two tees, cooling-joints.md) are not in this line; the push button needs a hole in a box.

## G10-CROSSING

| | |
|---|---|
| Need | Sealed crossing for 9 leads (8 PTFE Ø1.88 mm, 1 TT-K-24 duplex) at the box's back wall (audit 4 G-10) |
| Part chosen | Mouser 53320920, qty 1 |
| Why it fits | 9 holes for 2 mm leads in an M20 SKINTOP gland: the only multi-hole insert read that matches nine Ø1.88 mm leads. |
| Price | $7.39 each |
| Stock | 0 |
| Lead | not given (Mouser shows 0 days) |
| Link | [link](https://www.mouser.com/en/ProductDetail/LAPP/53320920) |
| Read | 2026-12-30T19:50Z, Mouser API |
| Status | HOLD: The insert in stock (Mouser 0; Digi-Key 0, 5-week lead, 100-piece minimum) or another sealed crossing chosen (audit 4 G-10's sheathed-cable option), and the TT-K-24 duplex lead checked in a 2 mm round hole. |

Mouser 58-53320920: Lapp SKINTOP DIX-M 20920, $3.55, stock 0. Gland Mouser 58-53111020 (SKINTOP ST-M 20x1.5) $3.84, stock 210, read 19:50. Digi-Key 2181-53320920-ND $2.64, stock 0, lead 5 weeks, minimum 100 (API, 19:51). Sum 7.39 at Mouser.

Audit 4 G-10: eight PTFE leads of Ø1.88 mm and one TT-K-24 duplex (flat). Lapp's DIX inserts fit SKINTOP glands, not the HUMMEL HSK-K the box drawing names, so the gland changes with it. No US seller had the insert in stock. McMaster's multi-cord grips (7807K45: 3 cords of 0.24 to 0.28 in.) are far too coarse.

## F5-RELIEF2

| | |
|---|---|
| Need | 1/2 in. check valve cracking at 1/3 to 1/2 psi, with flow at 60 mbar (audit 5 F5), only if the lid is tight |
| Part chosen | McMaster-Carr 7775K54, qty 1 |
| Why it fits | 1/2 NPT, cracks at 0.3 psi (21 mbar), Cv 5.2. |
| Price | $40.82 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/7775K54/) |
| Read | 2026-12-30T19:44Z, the seller's page (browser rig) |
| Status | ONLY IF: Measuring-sheet row B6: only if the clamped lid proves tight at 60 mbar. The maker's flow at 60 mbar is not published (McMaster gives the crack and Cv only). |

McMaster 7775K54: 1/2 NPTF female x female brass spring check valve, 0.3 psi cracking pressure, Cv 5.2; $40.82.

Cracks at 0.3 psi, a little under the 1/3 to 1/2 psi asked (opens sooner). If it were fully open at 60 mbar, Cv 5.2 would pass about 440 std L/min of argon, but how far it opens at 60 mbar is not given.

## L126

| | |
|---|---|
| Need | The chiller loop's joining parts (cooling-joints.md, CW-6000) |
| Part chosen | McMaster-Carr 1786N258, qty 1 |
| Why it fits | The joint table's counts, with McMaster's BSPT-to-NPT adapter for the Rp 1/2 ports. |
| Price | $336.47 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/1786N258/) |
| Read | 2026-12-30T19:34Z, the seller's page (browser rig) |
| Status | HOLD: Decision: the chiller (the CW-6000's ports are Rp 1/2; the CW-5200's are 8 or 10 mm barbs). The BSPT adapters and the 125HBL-6-8 apply to the CW-6000 only. |

McMaster 1786N258: brass adapter, 3/8 NPT female x 1/2 BSPT male; $25.85. Read today: 7833K76 $41.68 (19:39); 50785K72 $8.60 (19:39); MSC 126HBL-6-6 01045608 $6.64 (19:39); Mouser 686-17507A10B1 $13.53, stock 104 (API, 19:50). From Dec 29: 125HBL-6-4 and 126HBL-6-4 at $7.06. Estimates, not read: 125HBL-6-6 and -6-8 at $7.06, nipples $5, tee $8, street elbow $6, barbed tees $5, 97HC-6 clamps $1.50, spinner $30, push-to-connects 2 x $8. Sum 336.47.

The item's 'about 20 ft of 3/8 in. Push-Lok' duplicates line L226 (the same hose, 19 ft), so it is taken out of this line and the sum. Parts and counts are cooling-joints.md's (audit 6). The 1/2 BSPT male adapter threads into the Rp 1/2 (parallel) port the usual way (taper into parallel); a bonded seal or PTFE tape still applies.

## L226

| | |
|---|---|
| Need | 3/8 in. ID hose, 13 to 18 mm OD, by the foot |
| Part chosen | McMaster-Carr 54075K443, qty 19 |
| Why it fits | 3/8 x 5/8 in. (16 mm) fits the M25 glands; 300 psi at 72 F, over the 17 bar dead-head. |
| Price | $1.21 each (qty 19) |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/54075K443/) |
| Read | 2026-12-30T19:37Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 54075K443: lightweight air hose, PVC, 3/8 in. ID x 5/8 in. OD, yarn reinforced, 300 psi at 72 F, 25 to 150 F, for barbed fittings; $1.21 per ft (1 to 99 ft).

No seller page for Parker 801-6 could be read (MFCP 404, Hope Direct 503). Flags: the item said 300 psi, but 801-6 is rated 350 psi; this PVC hose is 300 psi, still over the 17 bar dead-head. McMaster lists it for air; PVC hose is common on chilled water at these temperatures. The item's 'the reducers to the tees, the flowmeter' text is from the old dump line (B0307's reducers were dropped). This line and L126's 'about 20 ft of Push-Lok' are the same hose: keep it here only. $22.99 for 19 ft.

## O-AIR

| | |
|---|---|
| Need | 20 L/min of oil-free air under 2 bar to the scan head's mirrors (audit 3 F13) |
| Part chosen | McMaster-Carr 7465K117, qty 1 |
| Why it fits | Coalescing filter (0.05 ppm oil), 0-30 psi relieving regulator, 3-25 L/min flowmeter with valve. |
| Price | $239.13 each |
| Stock | McMaster: from the catalog table (no delivery line); DwyerOmega: 39 in stock |
| Lead | DwyerOmega: additional stock ships in 3 weeks |
| Link | [link](https://www.mcmaster.com/7465K117/) |
| Read | 2026-12-30T19:43Z, the seller's page (browser rig) |
| Status | HOLD: Only the two end fittings: the room line's fitting (message to Facilities) and the head's push-in size (measuring sheet row H6). The filter, regulator and flowmeter are named. |

McMaster 7465K117 from the ARO 1000 table: 1/4 in. ports, 49 scfm at 100 psi, 0.3 um, 0.05 ppm; $77.72 (product page not read). 6746K48 $61.11 (19:37; options 0-30, 0-60, 0-125 psi). Dwyer VFA-25-SSV $100.30, 39 in stock (DwyerOmega, 19:38). Sum 239.13 before the end fittings.

Audit 3 F13 asks for 20 L/min of clean air at under 2 bar: the VFA-25's 25 L/min top covers it (the item's 'about 30 L/min' is over what F13 asks). Two sellers: the flowmeter is DwyerOmega's (https://www.dwyeromega.com/en-us/acrylic-flowmeters-for-gas-liquid-2-4-scales-nist-options/Series-VF/p/VFA-25-SSV). A coalescing filter usually wants a general-purpose prefilter ahead of it on a dirty line.

## G-PSW

| | |
|---|---|
| Need | Argon-present pressure switch on the regulator's outlet (locked at 30 psig) |
| Part chosen | McMaster-Carr 3454K84, qty 1 |
| Why it fits | Drops at about 21 psi, below the 30 psig lock but where the orifice still feeds the T3. |
| Price | $69.36 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/3454K84/) |
| Read | 2026-12-30T19:37Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 3454K84: fixed set point pressure switch, 25 psi, reset about 21 psi, 1/4 NPT male, brass, 10 A at 125 VAC, 5 A at 30 VDC, for air, diesel, hydraulic fluid, water; $69.36.

The regulator is locked at 30 psig (PR 506 GAS.md); the switch drops at about 21 psi, where the No. 81 orifice still passes well over the T3's flow, so it warns before the gas runs short. McMaster lists it for air and other media, not argon by name (argon is inert). Its contacts are rated 5 A at 30 VDC; a PLC input's few mA is a light load for silver contacts. The input is the wiring thread's to pick. 3454K82 (15 psi, reset 12) is the same price if a lower trip is wanted.

## G-VENT

| | |
|---|---|
| Need | Air mover that stalls under 0.5 bar, needle valve and 0.5-15 L/min indicator, two 1/2 in. ball valves at the HEPA (audits 4 G-2, 5 F11) |
| Part chosen | DwyerOmega VFA-24-SSV, qty 1 |
| Why it fits | 1-10 L/min with its own valve, which is the needle valve; 1/2 NPT ball valves to the housing's 1/2 NPSC ports; an aquarium pump stalls at a fraction of a bar. |
| Price | $149.62 each |
| Stock | Available to Order |
| Lead | Lead Time: 5 Days |
| Link | [link](https://www.dwyeromega.com/en-us/acrylic-flowmeters-for-gas-liquid-2-4-scales-nist-options/Series-VF/p/VFA-24-SSV) |
| Read | 2026-12-30T19:38Z, the seller's page (browser rig) |
| Status | HOLD: The vent branch drawn on the gas panel (audit 4 G-2): the tube and the fittings to the flowmeter's 1/8 NPT ports. The pump is a local buy (not read). |

Dwyer VFA-24-SSV 1-10 LPM air, $100.30, 'Available to Order, Lead Time: 5 Days' (DwyerOmega). McMaster 4912K94 2 x $14.66, Delivers tomorrow (19:37). Aquarium pump about $20 (estimate; Chewy's page refused the rig with 429). Sum 149.62.

Audits 4 G-2 and 5 F11 both rewrote this line (merged in ops-lead): a pump that stalls under 0.5 bar is preferred to shop air, a start near 1 L/min, and a thermocouple or the infrared thermometer on the housing. The VFA-24's valve is the needle valve. A read alternative pump is SparkFun ROB-10398 (12 V diaphragm, Mouser $26.85, 59 in stock) but its stall pressure is not published. A type K thermocouple for the housing is not in this sum.

## L264

| | |
|---|---|
| Need | Tap-water kit for the dump from CB 154's faucet |
| Part chosen | McMaster-Carr 2706N5, qty 1 |
| Why it fits | 3/4 GHT to 3/8 in. barb; the rest are hardware-store parts once the faucet is seen. |
| Price | $68.10 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/2706N5/) |
| Read | 2026-12-30T19:34Z, the seller's page (browser rig) |
| Status | HOLD: A look at the CB 154 faucet (its thread), then the local parts. |

McMaster 2706N5: garden hose fitting, 3/4 GHT female swivel x barb for 3/8 in. hose ID; $7.10. Bundle 68.10 = 7.10 + local estimates (vacuum breaker 10, hose regulator with gauge 25, ball valve 8, faucet adapter 8, hose 10), not read.

McMaster's own GHT regulator with a 0-60 gauge (4000T31, 10-60 psi) reads $290.81, far over a hardware store's; buy that one locally. The 3/8 in. barb matches L210's 126HBL-6-6 hose size.

## L360

| | |
|---|---|
| Need | Nonsparking dustpan, aluminum bronze |
| Part chosen | McMaster-Carr 6535A2, qty 1 |
| Why it fits | The same alloy as the D-50 (aluminum bronze), 9 in., in stock; the D-50 is sold out. |
| Price | $166.28 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/6535A2/) |
| Read | 2026-12-30T19:28Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 6535A2: nonsparking dust pan, aluminum bronze, 9 in. wide, 7-1/2 in. deep, 1-1/2 in. high; $166.28.

An equal, not the D-50: the line's D-50 at $211.66 was sold out. Same alloy (aluminum bronze), $45 less.

## L377

| | |
|---|---|
| Need | 4 x 8 mm m6 dowel pins, stainless, 4 used (B0178) |
| Part chosen | McMaster-Carr 93600A419, qty 1 |
| Why it fits | 316, 4 x 8 mm, ISO 2338 m6; B0178 asks for stainless, not hardened. |
| Price | $5.78 each |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/93600A419/) |
| Read | 2026-12-30T19:23Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 93600A419: 316 stainless dowel pin, 4 mm dia., 8 mm long, +0.004 to +0.012 mm, ISO 2338-m6; $5.78 per pack of 10.

The item said 'hardened stainless', but its row B0178 says only 'm6, stainless'. McMaster has no hardened stainless 4 x 8 mm m6 pin; its hardened one is alloy steel (91595A150), which would rust on a hot plate. 316 is what B0178 asks.

## Spec problems and duplicates found

1. **L404 vs F13-LOWHEAD.** I was asked to put the DIN 7984 low head on L404. But the audits 1-2 re-check (`ops-audits-1-2.csv`) has already split B0486. L404 goes back to the 6 standard-head screws (92290A113, the right part for those, read again). The 8 low-head screws for the stage's base slots get a new line, F13-LOWHEAD. I named the low head there, so the 6 standard screws keep their line. L404's old item, "carriage", was wrong: per F-13 these screws go in the base slots into the deck.
2. **L108 is held and probably a duplicate.** The audits 1-2 re-check holds it because MK-07 is not made. Port plate S's M5 socket screws are already in A8-A42-PR-562. The part is named here only in case the hold lifts.
3. **A8-A51-PR-506: "1/4 NPT" can't be met with a pipeable outlet.** McMaster's 40 psi ASME valves in 1/4 NPT (9889K19, 48435K72) vent from an open side port. The smallest remote-discharge valve is 1/2 NPT in and 3/4 NPT out. No line carries a 1/2 NPT branch at the regulator. No flow rating is published.
4. **L210: the 0.75 gpm set point in waits_on is the wrong way round.** A fixed set point is on rising flow, and the switch opens only at its reset, about 0.2 gpm lower. A 0.75 gpm switch would let the flow fall to about 0.55 gpm. The item's "about 3 L/min (0.8 gpm)" is closer. A 1 gpm switch resets near 0.8 gpm, but it needs more than 4.5 L/min from the tap to close (±20%).
5. **L226: wrong rating, stale wording, and a duplicate of L126.** The item says 300 psi; Parker 801-6 is 350 psi. Its "reducers to the tees, the flowmeter" wording is the old dump line's. L126's "about 20 ft of 3/8 in. Push-Lok" is the same hose, so it is taken out of L126 here.
6. **L377: "hardened" is not in its source.** The item says hardened stainless; B0178 says "m6, stainless". No hardened stainless 4 x 8 m6 pin was found; 316 was named.
7. **C1-EXTRAS: the strainer, the ball valve's rating, and missing joints.** Audit 6 C10 asks for a *filter* after the pump for carbon fines, and a 100 um strainer is not one; the strainer named is a placeholder. The spare ball valve is rated 200 psi, under the 17 bar dead-head (it is closed only while the relief is set). The check valve's joints are not in any line.
8. **C3-PTEST duplicates L154 and L201.** Its port fittings are L154's two adapters, and its gauge can be one of L201's two.
9. **L305 and L306 may duplicate L320.** L320 is a Uline 2-cylinder wall bracket sold with straps, for the same cylinders. Chain and hooks add a second restraint. Also, only one cylinder is bought now (L243).
10. **G10-CROSSING has no stock.** Lapp's 9-hole M20 insert has no US stock. It also needs a SKINTOP gland, not the HUMMEL HSK-K drawn. The flat TT-K-24 duplex in a 2 mm round hole needs checking.
11. **O-AIR asks for more flow than audit 3 F13.** The item asks for about 30 L/min; F13 asks for 20 L/min. The 25 L/min meter covers it.
12. **F5-RELIEF2 cracks a little low.** 7775K54 cracks at 0.3 psi, under the 1/3 psi asked. No maker gives flow at 60 mbar.
13. **The merge order overrides G-VENT.** `ops-lead.csv` comes after `ops-picks-b.csv` in `merge_ops.py`, so its G-VENT row replaces this row's item text. Its price is replaced in turn by this file's read, so the line ends with ops-lead's spec, this part and this price.

## Not read (estimates)

- L126: 125HBL-6-6 and -6-8, nipples, tee, street elbow, barbed tees, 97HC-6 clamps, the spinner and the head's push-to-connects. The 125HBL-6-4 and 126HBL-6-4 prices are from Dec 29.
- C1-EXTRAS: MSC 125HBL-6-4 and the DirectMaterial strainer prices are from Dec 29.
- C3-PTEST: the Schrader valve and the floor pump.
- G-VENT: the aquarium pump. Chewy answered 429.
- L264: everything but 2706N5 (local).
- O-AIR: 7465K117's price is from McMaster's catalog table, not its product page.
- Parker 801-6 had no readable seller page (MFCP 404, Hope Direct 503).
