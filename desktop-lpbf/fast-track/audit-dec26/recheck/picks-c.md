# Dec 30 re-check: parts named for 26 lines (picks C)

Each line's item, waits_on and change notes in `shop/out/jan4-final.csv` (the 20:05 UTC build) were read against the audit or PR text they cite (PR 506 `wiring/README.md` §2.2 and `wiring/GAS.md`, the scan controller's `enclosure_bom.csv`, audits 2 to 7 as quoted in the lines). Then one part was read live: Digi-Key and Mouser through their APIs, Brennan Industries' and AutomationDirect's pages and APIs with a plain client, and McMaster-Carr, Bolt Depot and DwyerOmega through the lab's browser rig (exit AS6510 Brigham Young University; pages read only, nothing signed in to, nothing added to a cart). All times are UTC on 2026-12-30, 20:05 to 20:45. Prices are public catalog prices.

The rows are in `ops-picks-c.csv` (26 proposed ops rows, `op` blank) and `shop/jan4-final/reads/dec30-picks-c.csv` (25 reads: 20 for these lines, 5 for the KMTSS-062U-6 stock question). Lines with no read row: S1-DECK-CLAMPS (8020.net answered 403; the list's Dec 29 prices are used and said so), L229 (made ONLY IF, no part), and the four lines left PICK.

**Dry run.** The tree was copied to `/tmp`, the 26 rows appended to its `ops.csv` as ops 380 to 405, the reads file added, and `python3 shop/jan4_final.py` run. It built: 565 lines, BUY 377, ONLY IF 42, HOLD 93, PICK 4, and "BUY lines with no seller 0" (was 8). Every read in `dec30-picks-c.csv` names the part its line ends with (checked line by line; none stale). Note that `jan4_final.py` collects stale reads but never prints them (lines 242 to 253): it reports 15 stale reads from other files in this build, none from this one; the lead may want it to print them.

**Effect on the sums (from the dry run):** 7 PICK lines become BUY ($145 of estimates become $231.57), 7 PICK lines become HOLD ($270 become $449.98), the 7 BUY lines with no seller now have one ($99 become $295.01, mostly A8-A54-PR-506's stainless fittings), L229 goes from BUY to ONLY IF ($1.80), and 4 lines stay PICK ($274). New BUY total on these lines: $526.58.

| id | status | cart | part | qty | ext | stock (read today) |
|---|---|---|---|---:|---:|---|
| A8-A63-PR-506 | BUY | Digi-Key | 160-1370-5-ND (Lite-On LTV-847) and parts | 1 | $32.43 | all in stock: LTV-847 19,620; 1N4148 338,789; LEDs 65,465; S |
| L402 | PICK | LJ Device | (none; old LJ Device number kept) | 3 | $18.00 | not read |
| O2-SAMPLE | HOLD | DwyerOmega | VFA-22-SSV | 1 | $150.30 | not shown as in stock |
| E3-CAPBOX | BUY | Digi-Key | HM104-ND (Hammond 1591CSBK) and parts | 1 | $25.20 | Digi-Key: 1591CSBK 188, Curtis 1506 751; AutomationDirect BM |
| R-FIT-GAS-SMALL | BUY | Brennan Industries | 5406-HP-08-B | 1 | $11.25 | the page gives no stock flag |
| R-FIT-REG-END | PICK | No seller named yet | (none) | 1 | $90.00 | not read |
| S1-DECK-CLAMPS | HOLD | 80/20 Inc. | 30-3030 (300 mm) + 2 x 30-4302 + 4 x 75-3595 | 1 | $26.49 | not read |
| R-FIT-FER20 | BUY | Digi-Key | 3200014 (Phoenix Contact; Digi-Key 277-2185-ND) | 300 | $54.00 | 212,039 |
| R-FIT-R6-SCREWS | BUY | Bolt Depot | 7212 | 1 | $2.19 | no count shown; each-price rows |
| R-FIT-TWIN | BUY | Digi-Key | 3200810 (Phoenix Contact; Digi-Key 277-2217-ND) and 3200836 (277-2221-ND) | 1 | $10.70 | 3200810 19,862; 3200836 34,480 |
| M04-RIVETNUTS | HOLD | McMaster-Carr | 93388A110 | 1 | $9.51 | Delivers tomorrow |
| M13-LIDSTOP | HOLD | McMaster-Carr | 1800A12 | 1 | $45.00 | price from McMaster's family table; no delivery line on that |
| D1-KIT | PICK | No seller named yet | (none) | 1 | $150.00 | not read |
| F5-ELBOWS | PICK | No seller named yet | (none) | 2 | $16.00 | not read |
| L13-BRUSH | HOLD | McMaster-Carr | 74405T5 | 1 | $13.55 | no delivery line until a length is chosen |
| G5-VENT-LINE | HOLD | Brennan Industries | N2603-08-08-08-SS | 1 | $199.19 | the page gives no stock flag |
| M10-SHIMS | BUY | McMaster-Carr | 9301K6 | 1 | $95.80 | Delivers tomorrow |
| M12-GLAND | HOLD | Mouser | 53111010 (LAPP SKINTOP ST-M 16x1.5) + 53316230 (DIX-M 16230 insert) | 1 | $5.94 | 53111010: 840; 53316230: 61 |
| A8-A494-4-PR-500 | BUY | McMaster-Carr | 9874T15 | 20 | $17.00 | no delivery line until color and length are chosen |
| A8-A53-PR-506 | BUY | McMaster-Carr | 5346K442 | 1 | $29.61 | Delivers tomorrow |
| A8-A54-PR-506 | BUY | Brennan Industries | N2603-06-06-06-SS | 1 | $190.01 | the page gives no stock flag |
| A8-A66-PR-506 | BUY | Brennan Industries | 5404-04-04-B | 1 | $10.49 | the page gives no stock flag |
| S-LEAK | BUY | McMaster-Carr | 5233K44 | 1 | $26.00 | no delivery line until a length is chosen |
| L229 | ONLY IF | No seller named yet | (none) | 6 | $1.80 | not read |
| R6-BEAT-PAIR | BUY | Digi-Key | 2466C SL013 (Alpha Wire; Digi-Key 216-2466CSL013-DS-ND) | 7 | $9.49 | 15,849 ft |
| E8-BOND | BUY | McMaster-Carr | 69925K32 | 1 | $12.41 | Delivers tomorrow |

## A8-A63-PR-506

| | |
|---|---|
| Need | 12-input opto board for the Pi's ten 24 V inputs, bill as PR 506 W28 and the item |
| Part chosen | Digi-Key 160-1370-5-ND (Lite-On LTV-847) and parts, qty 1 |
| Why it fits | Every part of the bill named at Digi-Key and read at the quantity bought. LTV-847 is DIP-16, 4 channels; 1/2 W input resistors; 11 x 3-way 5.08 mm terminals give 33 positions (24 in, 8 out, 1 spare). |
| Price | $32.43 each (ext $32.43) |
| Stock | all in stock: LTV-847 19,620; 1N4148 338,789; LEDs 65,465; S9175 54,275; Adafruit 1988 3,218; 282837-3 161,945; Perma-Proto 1609 72 |
| Lead | in stock |
| Link | [link](https://www.digikey.com/en/products/detail/liteon/LTV-847/385840) |
| Read | 2026-12-30T20:37Z, Digi-Key API |
| Status | BUY |

Digi-Key at the quantities bought: 3 x 160-1370-5-ND $1.80; 10 x CF12JT4K70CT-ND $0.037; 2 x CF12JT2K20CT-ND $0.10; 12 x 1N4148FS-ND $0.06; 12 x 732-5008-ND $0.16; 12 x CF14JT4K70CT-ND $0.027; 10 x CF14JT10K0CT-ND $0.027; S9175-ND $0.66; 1528-2235-ND $2.95; 11 x A113321-ND $0.965; 2 x 1528-1195-ND $4.50. Sum 32.43.

Every part read on Digi-Key's API at the quantity bought; sum $32.43 against the $35 estimate. Fit: the LED's resistor assumes the LED is on its own branch across the 24 V input (about 4.7 mA, 0.10 W in a 1/4 W part); if it is wired in series with the opto's LED, as PR 506's 'a 4.7 kohm resistor, a 1N4148 and an LED per channel' can be read, the 12 x 4.7 kohm 1/4 W are not needed and the input resistor sets about 4.4 mA (2.2 kohm: about 9.5 mA, 0.2 W in a 1/2 W part). PR 506 names no LED or terminal part: these are this re-check's picks. Perma-Proto 1609 has 72 in stock; a 3-pack (Adafruit 571, 1528-1143-ND, $12.50, 858 in stock) is the fallback. The Adafruit 1988 cable's length was not read.

## L402

| | |
|---|---|
| Need | 12 V vibration motor, 130-size can Ø20.4 with flats (hopper doser) |
| Part chosen | LJ Device QFF-130DHVZ-12290, qty 3 |
| Why it fits | None: no US seller of a 12 V 130-size vibration motor found again. |
| Price | $6.00 each (ext $18.00) |
| Stock | not read |
| Lead | not read |
| Link | none |
| Read | no read row (see the note) |
| Status | PICK: A seller for a 130-size 12 V vibration motor, or a plain 130-size 12 V DC motor plus the R9 x 7.2 weight made here. None found again Dec 30 (picks C): Digi-Key and Mouser keyword searches for 12 V vibration and 130-size motors give only 3 V coin and ERM motors and a TDK piezo; the web gives eBay and Walmart listings only. |

Tried once more: Digi-Key 'vibration motor 12V' (TDK PHUA3015 piezo, $24.87, not a motor), Mouser 'vibration motor 12V' (3 V PUI Audio and OSEPP coin motors), Digi-Key '130 size 12V DC motor' (nothing); a web search finds Abra's MOT-V-130 (12 V, 6000 rpm, 24 mm RF-370 body, too big for the Ø20.4 x 25 saddle, as picks-a found) and eBay listings of 3 to 5 V 'mini 130' motors from China. No part named; stays PICK. The likely way out is a marketplace listing Sterling picks, or a 130-size motor at 12 V from a hobby seller with the weight made here.

## O2-SAMPLE

| | |
|---|---|
| Need | 0.1-1 L/min rotameter with needle valve, ~2 um filter, 1/8 in. port, tube (audit 4 O-2) |
| Part chosen | DwyerOmega VFA-22-SSV, qty 1 |
| Why it fits | VFA-22-SSV is 0.15-1 L/min air with its own valve; 3-week lead. VFA-21-SSV (0.06-0.5) is in stock. |
| Price | $150.30 each (ext $150.30) |
| Stock | not shown as in stock |
| Lead | Lead Time: 3 weeks |
| Link | [link](https://www.dwyeromega.com/en-us/acrylic-flowmeters-for-gas-liquid-2-4-scales-nist-options/Series-VF/p/VFA-22-SSV) |
| Read | 2026-12-30T20:36Z, the seller's page (browser rig) |
| Status | HOLD: The analyzer's port size and sample flow, read on arrival (O1): they set the fitting and confirm the range. The VFA-22-SSV shows a 3-week lead (in about Jan 21, after Jan 12): if the analyzer samples at 0.4 L/min of argon or less, the VFA-21-SSV (0.06-0.5 L/min air, $100.30, 15 in stock) arrives in time. |

DwyerOmega VFA-22-SSV 0.15-1 LPM air, $100.30 each, 'Lead Time: 3 weeks'. VFA-21-SSV 0.06-0.5 LPM air, $100.30, 15 In Stock (read 20:38). Bundle 150.30 with the filter and fittings estimated.

VFA-22 is the Series VF range that covers 0.1-1 L/min. On argon an air-scale rotameter reads high: true flow is about 0.85 x the reading (density ratio), so the VFA-21's 0.5 top is about 0.43 L/min of argon. Bundle 150.30 = 100.30 (read) + a 2 um in-line filter about 30 and the 1/8 in. fittings and tube about 20 (estimates, not read; Swagelok's and McMaster's filter pages were not read).

## E3-CAPBOX

| | |
|---|---|
| Need | Box ~100 x 50 x 30 mm for four 2,200 uF caps, 6-way strip, two M20 glands (audit 6 E3) |
| Part chosen | Digi-Key HM104-ND (Hammond 1591CSBK) and parts, qty 1 |
| Why it fits | 1591CSBK is 120 x 65 x 39.8 mm, a little larger than asked so the M20 glands fit the end walls; Curtis 1506 is a 6-circuit barrier strip; BMSPX-23-W is the cable's 10-14 mm M20 gland. |
| Price | $25.20 each (ext $25.20) |
| Stock | Digi-Key: 1591CSBK 188, Curtis 1506 751; AutomationDirect BMSPX-23-W in stock |
| Lead | in stock; AutomationDirect usually ships same day |
| Link | [link](https://www.digikey.com/en/products/result?keywords=HM104-ND) |
| Read | 2026-12-30T20:39Z, Digi-Key API |
| Status | BUY |

Digi-Key HM104-ND (1591CSBK, 120 x 65 x 39.8 mm ABS) $7.32; 364-1350-ND (Curtis 1506) $6.38; AutomationDirect BMSPX-23-W 5-pack $11.50 (products API, 20:33). Sum 25.20.

Two sellers: the glands are AutomationDirect's ($11.50 for 5, 3 spare). Fit to check on arrival: an M20 gland's locknut (about 24 mm across flats) on the 65 mm end wall of a 39.8 mm box leaves only a few mm to the floor and the lid's lip; the Nichicon UHE1E222MHD's can (2,200 uF 25 V, about 16 x 25 mm) fits inside the 120 x 65 mm. The 1591DSBK (150 x 80 mm, $9.83, 249 in stock) is the next size up if the glands crowd the wall.

## R-FIT-GAS-SMALL

| | |
|---|---|
| Need | 1/2 NPT brass plug for the HEPA outlet, 3 x #6-32 x 1/2 stainless (Magnehelic) |
| Part chosen | Brennan Industries 5406-HP-08-B, qty 1 |
| Why it fits | 1/2 NPTF brass plug; #6-32 x 1/2 18-8 pan head as GAS.md:207. |
| Price | $11.25 each (ext $11.25) |
| Stock | the page gives no stock flag |
| Lead | not shown |
| Link | [link](https://brennaninc.com/5406-hp-08-b/) |
| Read | 2026-12-30T20:24Z, the seller's page (structured data) |
| Status | BUY |

Brennan 5406-HP-08-B: brass SAE J531 pipe hollow hex plug, 1/2 in. male NPTF, $11.07. Bolt Depot 1336 (#6-32 x 1/2 in. Phillips pan, 18-8) $0.06 each, read 20:26 through the rig. Sum 11.25.

Two sellers: the screws ride on the Bolt Depot order ($0.06 each). An NPT male plug in the housing's NPSC (straight) female port seals with the joint's sealant (line L335), the usual way. The hollow hex plug takes an Allen key and costs less than the hex head 5406-P-08-B ($17.16).

## R-FIT-REG-END

| | |
|---|---|
| Need | Hose ends and the regulator-end block (fit check chain A), layout depends on the orifice's place |
| Part chosen | none |
| Why it fits | None yet: waits on the decision; McMaster's CGA x NPT adapter rows did not render. |
| Price | the list's estimate, $90 (ext $90.00) |
| Stock | not read |
| Lead | not read |
| Link | none |
| Read | no read row (see the note) |
| Status | PICK: Where the orifice goes: right after the regulator (A50, audit 5 safety README 864-866) or at the panel's inlet (GAS.md:29, bracket B1). Then name the adapters from McMaster's 79215A brass gas adapters (the family of line L297's 79215A713): 'UN/UNF (CGA) female x NPT male' and 'female x NPT female' in CGA 022. |

Not named (picks C): McMaster's welding-hose-fittings page read through the rig at 20:39Z lists brass 'UN/UNF (CGA) Female Thread x NPT Male Thread' and 'Female x NPT Female' adapters, which are the two halves this line lacks, but their rows did not render, so no number or price was read. Stays PICK until the orifice's place is decided; the tee for the relief and G-PSW is 1/4 NPT female brass (McMaster 50785K72, read by picks B today at $8.60) in either layout.

## S1-DECK-CLAMPS

| | |
|---|---|
| Need | Hold the 2 kg deck on the support rails in S1 (audit 2) |
| Part chosen | 80/20 Inc. 30-3030 (300 mm) + 2 x 30-4302 + 4 x 75-3595, qty 1 |
| Why it fits | The bar option: 30-3030 across the deck on two 30-4302 brackets, all parts already on the 80/20 order. |
| Price | $26.49 each (ext $26.49) |
| Stock | not read |
| Lead | not read |
| Link | [link](https://8020.net/30-3030.html) |
| Read | no read row (see the note) |
| Status | HOLD: A choice of clamp or bar (the bar is named here). Check the bar's height over the deck clears the recoater and stage in S1. |

Prices are the list's own Dec 29 reads (lines L079, L080, L077, L086): 300 mm x $0.0181 = 5.43, cut 3.00, 2 x 5.25, 4 x 1.89; sum 26.49. 8020.net answered 403 (a 'Just a moment' check) to a plain read at 20:37Z today, so nothing was re-read and no read row is written. Two T-slot toe clamps were not looked for.

## R-FIT-FER20

| | |
|---|---|
| Need | ~300 insulated ferrules for 0.5 mm2 (20 AWG) cores |
| Part chosen | Digi-Key 3200014 (Phoenix Contact; Digi-Key 277-2185-ND), qty 300 |
| Why it fits | Phoenix AI 0,5-8 WH as the item names: 0.5 mm2, 8 mm pin. |
| Price | $0.18 each (ext $54.00) |
| Stock | 212,039 |
| Lead | in stock |
| Link | [link](https://www.digikey.com/en/products/detail/phoenix-contact/3200014/349905) |
| Read | 2026-12-30T20:39Z, Digi-Key API |
| Status | BUY |

Digi-Key 277-2185-ND: Phoenix Contact 3200014, ferrule DIN 20 AWG white, $0.18 at qty 300.

$54.00 for 300 against the $25 estimate: Digi-Key sells them singly at $0.18 with no lower break at 300. Weidmüller's 0.5 mm2 ferrules on Digi-Key come up as 22 and 24 AWG (9025740000 to 9025790000, about $0.08), not 20 AWG, so they were not swapped in.

## R-FIT-R6-SCREWS

| | |
|---|---|
| Need | Scan controller box screws per enclosure_bom.csv |
| Part chosen | Bolt Depot 7212, qty 1 |
| Why it fits | ISO 10642 flat socket, ISO 7045 Phillips pan, external tooth washers and M4 pan + washers, all A2, two spares each. |
| Price | $2.19 each (ext $2.19) |
| Stock | no count shown; each-price rows |
| Lead | not shown |
| Link | [link](https://boltdepot.com/Product-Details?product=7212) |
| Read | 2026-12-30T20:30Z, the seller's page (browser rig) |
| Status | BUY |

Bolt Depot catalog pages: 7212 M3 x 6 socket flat 18-8 $0.06; 6830 M3 x 6 Phillips pan 18-8 $0.05; 7119 M3 external tooth 18-8 $0.06; 5168 M4 x 12 Phillips pan 18-8 $0.09; 4514 M4 flat 18-8 $0.05. Sum 2.19.

control/scan-controller/enclosure/out/enclosure_bom.csv rows. Bolt Depot sells singly.

## R-FIT-TWIN

| | |
|---|---|
| Need | Twin ferrules 2 x 1.0 mm2 and 2 x 2.5 mm2 (PR 506 wiring/README.md:118-128) |
| Part chosen | Digi-Key 3200810 (Phoenix Contact; Digi-Key 277-2217-ND) and 3200836 (277-2221-ND), qty 1 |
| Why it fits | Phoenix AI-TWIN 2 x 1.0 (red) and 2 x 2.5 (blue), sold singly. |
| Price | $10.70 each (ext $10.70) |
| Stock | 3200810 19,862; 3200836 34,480 |
| Lead | in stock |
| Link | [link](https://www.digikey.com/en/products/result?keywords=277-2217-ND) |
| Read | 2026-12-30T20:39Z, Digi-Key API |
| Status | BUY |

Digi-Key 277-2217-ND (3200810, two x 18 AWG / 1.00 mm2, red) 20 x $0.35; 277-2221-ND (3200836, two x 14 AWG / 2.50 mm2, blue) 10 x $0.37. Sum 10.70.

PR 506 wiring/README.md:118-128 gives the terminals but not the count of X2 bridges, so 20 and 10 are generous. Check the crimp tool takes twin ferrules up to 2 x 2.5 mm2. Phoenix's 3200823 is 2 x 1.5 mm2 (black), not 2 x 1.0: read on Digi-Key and passed over.

## M04-RIVETNUTS

| | |
|---|---|
| Need | Closed-end M4 stainless rivet nuts, Ø6 hole, 0.5-3 mm grip (audit 2 M-04, M-12) |
| Part chosen | McMaster-Carr 93388A110, qty 1 |
| Why it fits | Open-end only: M4 x 0.7, 18-8, 6 mm drill, 0.5-2 mm grip. No closed-end M4 stainless at McMaster. |
| Price | $9.51 each (ext $9.51) |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/93388A110/) |
| Read | 2026-12-30T20:35Z, the seller's page (browser rig) |
| Status | HOLD: The switch's new place on the Wiegmann (about 10 mm along the wall, clear of the clamp bracket, audit 2 M-04), the wall's thickness (0.5 to 2 mm for this nut), whether 117 EB has an M4 rivet-nut setter, and a choice: this open-end nut with sealed threads, or a closed-end M4 from another seller. |

McMaster 93388A110: 18-8 stainless rivet nut, M4 x 0.7, 11 mm long, drill 6 mm, for 0.5 to 2 mm material, body 6 mm, flange 9 mm; $9.51 per pack of 10.

McMaster has no closed-end M4 stainless rivet nut: its closed-end sealing family (read 20:10Z) starts at M5 (92599A170, 8.2 mm drill, 0.5 to 1.5 mm grip, $10.56 for 5), and its M4 sealing nut 93484A301 is open-end aluminum with a foam seal under the flange (6.8 mm drill, 2 to 3.3 mm grip). PR 506's Ø6 holes match this nut's 6 mm drill.

## M13-LIDSTOP

| | |
|---|---|
| Need | Hold the lid open at 20 to 25 degrees, short of the lens collar (audit 5 F12) |
| Part chosen | McMaster-Carr 1800A12, qty 1 |
| Why it fits | Friction support, top mount opens up, holds at any angle 0-70 degrees; size by the lid's torque. |
| Price | $45.00 each (ext $45.00) |
| Stock | price from McMaster's family table; no delivery line on that page |
| Lead | not shown |
| Link | [link](https://www.mcmaster.com/1800A12/) |
| Read | 2026-12-30T20:18Z, the seller's page (browser rig) |
| Status | HOLD: Measuring-sheet row B3 (the hinge side, how far the lid swings) and the lid's torque (lid weight x half its depth, in in-lbf: one support takes 22 to 31, two take 43 to 63), then left or right and one or two. Drill for it while the door is on the mill (Jan 4 to 6). |

McMaster folding-lid-supports page, Friction Lid Supports, Top Mount, Opens Up: 1800A12 left side, 1800A11 right side, 430 stainless, 0 to 70 degrees, 22 to 31 in-lbf one support, 43 to 63 two, holds lid closed, M4 screws x 4 not included; $45.00 each.

A chain, the item's other option, only stops the lid opening further; at 20 to 25 degrees the lid's weight closes it, so a chain does not hold it up. McMaster's locking supports are gas springs from $98 and its soft-close supports work at 70 to 105 degrees, so a friction support is the fit. Its mounting needs 2.32 in. of depth and 6.5 in. of clearance (McMaster's A and B): check against the box's flange and the lens collar. Hold-open is by friction, not a lock: a person can still push it shut.

## D1-KIT

| | |
|---|---|
| Need | Nonsparking pan < 70 mm, scoop < 18 mm, argon hose, mineral oil (audit 4 D-1) |
| Part chosen | none |
| Why it fits | None: McMaster's nonsparking range is far wider than the openings. |
| Price | the list's estimate, $150 (ext $150.00) |
| Stock | not read |
| Lead | not read |
| Link | none |
| Read | no read row (see the note) |
| Status | PICK: Named parts. Nonsparking tools this narrow are not in McMaster's range (read Dec 30): a small brass or aluminum lab spatula and dish, or shop-made ones from aluminum-bronze or brass stock, are the likely way; plus an argon hose and a pint of mineral oil. |

Tried (picks C): McMaster's nonsparking scoops and dust pans read through the rig at 20:20Z: the narrowest pan is 6535A1 (4 in. = 102 mm wide, $130.70) and the smallest scoop 6535A3 (3 in. bowl, $276.54); none is under 70 mm (pan) or 18 mm (scoop). Nothing named; stays PICK.

## F5-ELBOWS

| | |
|---|---|
| Need | Two 10 mm push-in elbows for the Kentek dump's G 1/4 (BSPP) ports (audit 3 F5) |
| Part chosen | (vendor to choose) (to name: elbow, G 1/4 BSPP male x 10 mm push-in), qty 2 |
| Why it fits | None: no BSPP elbow page rendered. |
| Price | $8 each (ext $16.00) |
| Stock | not read |
| Lead | not read |
| Link | none |
| Read | no read row (see the note) |
| Status | PICK: The dump in hand: port thread checked, and the height the elbows add. Then a 10 mm push-in elbow with a G 1/4 (BSPP) male thread and its sealing washer, named from a page that loads (McMaster's BSPP push-to-connect pages did not render their tables; Zoro refused the rig). |

Tried (picks C): McMaster's /products/bspp-push-to-connect-fittings/ and /products/push-to-connect-tube-fittings/thread-type~bspp/ through the rig (20:24Z and 20:40Z): category text only, no rows; Zoro's Legris 3609 10 13 page answered 403. Nothing named; stays PICK. Note that BSPT (R 1/4, taper) elbows are common and are not the right thread for a BSPP port: the elbow must be G 1/4 with a bonded or O-ring seal.

## L13-BRUSH

| | |
|---|---|
| Need | ~250 mm anti-static strip brush with holder over MK-12's 12 mm slot (audit 4 L-13) |
| Part chosen | McMaster-Carr 74405T5, qty 1 |
| Why it fits | 1 ft nylon strip brush (1 in. high) in a 1 ft aluminum holder. Plain nylon, not static-control. |
| Price | $13.55 each (ext $13.55) |
| Stock | no delivery line until a length is chosen |
| Lead | not shown |
| Link | [link](https://www.mcmaster.com/74405T5/) |
| Read | 2026-12-30T20:35Z, the seller's page (browser rig) |
| Status | HOLD: Two holes in MK-12 for the holder, and whether static-control bristles are wanted (the item asks for anti-static; 74405T5 is plain nylon; McMaster's static-control strip brush rows did not render). |

McMaster 74405T5: tight-seal strip brush, nylon bristles, 3/16 in. wide x 7/32 in. high galvanized backing, 1 in. overall, $3.15 per ft. 8813T41: holder, bolt on, aluminum, 1 in. wide x 3/8 in. high, style A, for 3/16 in. backing, $10.40 for 1 ft (family table, 20:23Z). Sum 13.55.

1 ft (305 mm) covers the 196 mm travel plus ends. If static control is needed, McMaster lists a 'Static-Control Tight-Seal Conveyor Strip Brushes' family (rows not read). The holder is bolt-on, so MK-12 needs two tapped or through holes along the slot.

## G5-VENT-LINE

| | |
|---|---|
| Need | 3/8 in. line from the door-top vent valve into the exhaust ahead of the HEPA (audit 4 G-5) |
| Part chosen | Brennan Industries N2603-08-08-08-SS, qty 1 |
| Why it fits | 1/2 in. stainless union tee and a 3/8 to 1/2 reducer, stainless to match the exhaust tube. |
| Price | $199.19 each (ext $199.19) |
| Stock | the page gives no stock flag |
| Lead | not shown |
| Link | [link](https://brennaninc.com/n2603-08-08-08-ss/) |
| Read | 2026-12-30T20:36Z, the seller's page (structured data) |
| Status | HOLD: The gas thread places the tee and fixes its size (a 1/2 in. exhaust run is assumed here; a tee on the 3/4 in. run or at the HEPA housing's NPT port would change it) and the flexible tube. |

Brennan N2603-08-08-08-SS union tee, 1/2 in. tube OD, stainless, $154.22; N2406-06-08-SS reducer, 3/8 in. tube OD x 1/2 in. tube stub, $29.97; tube about 15 (estimate). Sum 199.19.

Stainless because the exhaust lines are 304 stainless tube (line L358) and brass two-ferrule fittings should not be made up on stainless tube; the brass tee (N2603-08-08-08-B, $96.64) would suit only a brass or copper run. $199 against the $40 estimate. Bundle 199.19 = 154.22 + 29.97 (read) + tube about 15 (estimate, not read).

## M10-SHIMS

| | |
|---|---|
| Need | Stainless shim leaves 0.001 to 0.004 in. to level the plate (audit 2 M-10) |
| Part chosen | McMaster-Carr 9301K6, qty 1 |
| Why it fits | 18-8 sheet set with one sheet each from 0.001 to 0.020 in., 8 x 12 in. |
| Price | $95.80 each (ext $95.80) |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/9301K6/) |
| Read | 2026-12-30T20:35Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 9301K6: 18-8 stainless shim stock sheet set, 10 pieces, 8 x 12 in., 0.001 (±0.0001) to 0.020 in.; $95.80 each.

$95.80 against the $20 estimate: McMaster sells no stainless shim set with only the thin gauges. If the plate's screws can carry shims, an 18-8 ring-shim assortment (97235K217: 13 pieces, 0.001 to 0.125 in., 1/4 in. ID x 5/16 in. OD, $25.49; read 20:10Z, family table) is the cheaper way; slotted or sheet leaves under the plate need the set.

## M12-GLAND

| | |
|---|---|
| Need | M16 gland with a two-hole insert for the M8 cordset and the motor's 2.59 mm cable (audit 2 M-12) |
| Part chosen | Mouser 53111010 (LAPP SKINTOP ST-M 16x1.5) + 53316230 (DIX-M 16230 insert), qty 1 |
| Why it fits | Lapp ST-M 16x1.5 with a DIX-M 16 two-hole insert; the holes (about 3 mm) fit the motor cable, maybe not the cordset. |
| Price | $5.94 each (ext $5.94) |
| Stock | 53111010: 840; 53316230: 61 |
| Lead | in stock (factory lead 73 and 45 days) |
| Link | [link](https://www.mouser.com/en/ProductDetail/LAPP/53316230) |
| Read | 2026-12-30T20:39Z, Mouser API |
| Status | HOLD: The M8 cordset's outer diameter (L400). DIX-M 16230's holes are taken here as about 3 mm (from Lapp's numbering, as 53320920 is 9 x 2 mm; not read from a data sheet): right for L401's 2.59 mm cable, too small for a 4 to 5 mm cordset. DIX-M 16240 (2 x 4 mm) has no stock at Mouser or Digi-Key (Digi-Key: 5 weeks, 100 minimum). |

Mouser 58-53111010 SKINTOP ST-M 16X1.5 RAL 7001 $2.60, stock 840; 58-53316230 SKINTOP DIX-M 16230 $3.34, stock 61. Sum 5.94.

Same family as picks B's G10-CROSSING insert. If the cordset is near 5 mm, an M20 hole with SKINTOP DIX-M 20250 (2 x 5 mm, 920 in stock at Mouser, $3.55) is the in-stock answer, but that changes the box program's Ø16 hole to Ø20.5. Mouser lists the gland's factory lead at 73 days, but 840 are in stock.

## A8-A494-4-PR-500

| | |
|---|---|
| Need | 10 AWG red and black, ~1 m each, HRP-600-24 to F1 (PR 500) |
| Part chosen | McMaster-Carr 9874T15, qty 20 |
| Why it fits | 10 AWG MTW, 600 V; McMaster's 10 ft minimum per color. |
| Price | $0.85 each (ext $17.00) |
| Stock | no delivery line until color and length are chosen |
| Lead | not shown |
| Link | [link](https://www.mcmaster.com/9874T15/) |
| Read | 2026-12-30T20:34Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 9874T15: 10 gauge machine tool wire, 600 V AC, stranded 105/30, MTW, colors include black and red, lengths 10, 25, 50, 100, 250 ft; $0.85 per ft.

Still from PSC stock first if PSC has 10 AWG (../install/power.md section 1). Digi-Key's 10 AWG options read today were 25 ft Remington UL3173 spools at $82.37 each (marketplace) and Lapp's 6 mm2 Multi-Standard in red and black at 0 stock, so McMaster's per-foot wire is the cheapest in-stock buy ($17.00 for both colors).

## A8-A53-PR-506

| | |
|---|---|
| Need | Box tap with a 3/16 in. barb, 5 ft of 3/16 in. ID tube to the Magnehelic (PR 506 GAS.md §6) |
| Part chosen | McMaster-Carr 5346K442, qty 1 |
| Why it fits | Through-wall barb-to-barb connector for 3/16 in. hose in a 5/16 in. hole; 3/16 in. ID PVC tube. |
| Price | $29.61 each (ext $29.61) |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/5346K442/) |
| Read | 2026-12-30T20:34Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 5346K442: brass barbed hose fitting, through-wall straight connector for 3/16 in. hose ID, $16.11 per pack of 1. 5233K54: soft clear PVC tubing, 3/16 in. ID x 3/8 in. OD, $0.54 per ft, lengths from 25 ft (20:35). Sum 29.61.

Not the '1/8 NPT bulkhead with a 3/16 in. barb' of GAS.md: McMaster's through-wall connector is barb to barb, and needs a 5/16 in. (7.9 mm) hole, which the back-wall program must cut where GAS.md §8 leaves the tap's place open. The inner barb is simply open to the box, which is all a pressure tap needs. Bundle 29.61 = 16.11 + 25 x 0.54.

## A8-A54-PR-506

| | |
|---|---|
| Need | 3/8 in. union tee and 3/8 in. ball valve for the purge branch (PR 506 GAS.md §5) |
| Part chosen | Brennan Industries N2603-06-06-06-SS, qty 1 |
| Why it fits | Stainless two-ferrule tee and connectors to match the panel's 304 tube; chrome-brass 3/8 NPT valve between them. |
| Price | $190.01 each (ext $190.01) |
| Stock | the page gives no stock flag |
| Lead | not shown |
| Link | [link](https://brennaninc.com/n2603-06-06-06-ss/) |
| Read | 2026-12-30T20:41Z, the seller's page (structured data) |
| Status | BUY |

Brennan N2603-06-06-06-SS union tee, 3/8 in. tube OD, stainless, $85.36 (20:24); N2404-06-06-SS male connector 3/8 in. tube x 3/8 male NPT $38.37; N2405-06-06-SS female connector 3/8 in. tube x 3/8 female NPT $54.41 (20:41); McMaster 4912K93 $11.87 (picks B, 19:37). Sum 190.01.

Stainless, not the brass of GAS.md: the panel's 3/8 in. runs are 304 stainless tube (line L357), and brass two-ferrule fittings should not be made up on stainless tube. $190 against the $30 estimate (the brass set would be $143.83). Possibly a duplicate in part: GAS.md draws tees A, B, 3 and P plus this one, while line L235 buys three SS-600-3 union tees; count the tees on the panel drawing before ordering. Bundle 190.01 = 85.36 + 38.37 + 54.41 (Brennan, read) + 11.87 (McMaster 4912K93, picks B's read at 19:37 today).

## A8-A66-PR-506

| | |
|---|---|
| Need | 1/4 NPT male x male brass hex nipple, G-01 to the main needle valve (PR 506 GAS.md §1) |
| Part chosen | Brennan Industries 5404-04-04-B, qty 1 |
| Why it fits | Brass 1/4 NPTF male x male nipple. |
| Price | $10.49 each (ext $10.49) |
| Stock | the page gives no stock flag |
| Lead | not shown |
| Link | [link](https://brennaninc.com/5404-04-04-b/) |
| Read | 2026-12-30T20:24Z, the seller's page (structured data) |
| Status | BUY |

Brennan 5404-04-04-B: brass SAE J514 pipe nipple, 1/4 in. male NPTF x 1/4 in. male NPTF; $10.49.

On the Brennan order with the panel's other fittings. Both ends are pipe thread into the valves' female ports (GAS.md section 1), so brass is fine here. $10.49 against the $4 estimate; McMaster's brass hex nipple would likely be cheaper but its page was not read.

## S-LEAK

| | |
|---|---|
| Need | Small aquarium pump and 2 m of clear tube, 10 mm bore or more (audit 5 F5) |
| Part chosen | McMaster-Carr 5233K44, qty 1 |
| Why it fits | 7/16 in. (11.1 mm) bore clear PVC; the pump is a local buy (not read). |
| Price | $26.00 each (ext $26.00) |
| Stock | no delivery line until a length is chosen |
| Lead | not shown |
| Link | [link](https://www.mcmaster.com/5233K44/) |
| Read | 2026-12-30T20:35Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 5233K44: soft Masterkleer PVC tubing, 7/16 in. ID x 5/8 in. OD, $1.10 per ft, lengths from 10 ft. Bundle 26.00 with a local aquarium pump about 15 (estimate).

The pump is the point of the line: an aquarium pump stalls at a fraction of a bar, so the test cannot overshoot far. Digi-Key's only small pump, Adafruit 4699 (4.5 V, $7.95, 434 in stock), stalls at 55 kPa (550 mbar, Adafruit's page), nine times the 60 mbar the test stops at, so it was not named. Bundle 26.00 = 11.00 (read) + pump about 15 (estimate).

## L229

| | |
|---|---|
| Need | Screws holding the RMC-104 to the panel's face |
| Part chosen | none |
| Why it fits | None: Dwyer's bulletin has the RMC held by its own clamps and clamp bolts. |
| Price | the list's estimate, $0.30000 (ext $1.80) |
| Stock | not read |
| Lead | not read |
| Link | none |
| Read | no read row (see the note) |
| Status | ONLY IF: Only if the RMC-104 arrives without its mounting clamps and clamp bolts. Dwyer's RM series bulletin (read Dec 30) has the RMC put in from the front with clamps and clamp bolts installed from the rear (surface mounting: 13/32 in. bolt holes), and audit 8's snippet says all mounting hardware is included; if they are missing, read the thread off the meter and buy from Bolt Depot. |

No part named: the thread is not given anywhere read (the bulletin's table gives only the 13/32 in. hole for the RMC). The line's 6 screws also do not match the bulletin's clamp bolts. From BUY to ONLY IF: $1.80 out of the totals.

## R6-BEAT-PAIR

| | |
|---|---|
| Need | 2 m of 22-24 AWG twisted pair, Pico GP15 to the scan controller's IN4 (audit 7) |
| Part chosen | Digi-Key 2466C SL013 (Alpha Wire; Digi-Key 216-2466CSL013-DS-ND), qty 7 |
| Why it fits | Alpha Wire 2466C, two twisted pairs, 22 AWG, by the foot. |
| Price | $1.356 each (ext $9.49) |
| Stock | 15,849 ft |
| Lead | in stock |
| Link | [link](https://www.digikey.com/en/products/result?keywords=216-2466CSL013-DS-ND) |
| Read | 2026-12-30T20:39Z, Digi-Key API |
| Status | BUY |

Digi-Key 216-2466CSL013-DS-ND: Alpha Wire 2466C SL013, 4 (2 pair twisted) conductor 22 AWG foil, slate, by the foot; $1.52 each, $1.356 from 5 ft.

Named because the line had no part and no price. From GP15 of the heartbeat Pico to J4 pin 4, return on pin 5 (audit 7). If a pair is on hand, the line can go to STOCK. $9.49.

## E8-BOND

| | |
|---|---|
| Need | Bond bolt on the Wiegmann shell and a braid across the door's hinge (audit 6 E8) |
| Part chosen | McMaster-Carr 69925K32, qty 1 |
| Why it fits | 9 in. tinned-copper braid with 3/8 in. lugs, M8 A2 screws, nuts and tooth washers. |
| Price | $12.41 each (ext $12.41) |
| Stock | Delivers tomorrow |
| Lead | Delivers tomorrow |
| Link | [link](https://www.mcmaster.com/69925K32/) |
| Read | 2026-12-30T20:35Z, the seller's page (browser rig) |
| Status | BUY |

McMaster 69925K32: flexible braided grounding strap with lug connection, noninsulated, 9 in. long, 4 AWG equivalent, 3/8 in. hole, 7/8 in. wide, tin-plated copper; $10.73 each. Bolt Depot 6434 M8 x 20 socket cap 18-8 $0.47, 4778 M8 hex nut 18-8 $0.17, 7123 M8 external tooth 18-8 $0.10 (rig, 20:30). Sum 12.41.

Two sellers: the hardware rides on the Bolt Depot order. Scrape the paint under each tooth washer. The strap's 3/8 in. (9.5 mm) holes fit M8; drill Ø8.5 in the door and shell. 4 AWG is more than the bond needs, but it was the shortest lug strap in the family read. Bundle 12.41 = 10.73 + 2 x 0.47 + 2 x 0.17 + 4 x 0.10.

## Spec problems and duplicates found

1. **A8-A54-PR-506 (and GAS.md W15): brass fittings on stainless tube.** GAS.md calls for a 3/8 in. brass union tee and brass ball valve, but the panel's 3/8 in. runs are 304 stainless tube (line L357). Brass two-ferrule fittings should not be made up on stainless tube: the ferrules are softer than the tube. Named in 316 stainless (Brennan N2603-06-06-06-SS tee, N2404-06-06-SS and N2405-06-06-SS connectors) around a chrome-brass 3/8 NPT valve (McMaster 4912K93). That is $190.01 against the $30 estimate; the brass set would be $143.83. The same rule applies to G5-VENT-LINE (stainless exhaust tube, line L358), named in stainless at $199.19 against $40.
2. **A8-A54-PR-506 may duplicate L235 in part.** GAS.md §1 draws tees A, B, 3 and P, and §5 adds this purge tee. L235 buys three SS-600-3 union tees. Count the tees on the panel drawing before ordering either.
3. **M13-LIDSTOP: a chain does not hold a lid open at 20 to 25 degrees.** A chain only stops the lid opening further. At that angle the lid's weight closes it, so hands under it are not protected. A friction support (McMaster 1800A12 or 1800A11, 0 to 70 degrees) holds it at any angle, if the lid's torque falls in its range (22 to 31 in-lbf for one support). It holds by friction, not a lock. McMaster's locking supports are gas springs from $98 that lock only at full extension.
4. **M04-RIVETNUTS: no closed-end M4 stainless rivet nut at McMaster.** Its closed-end sealing family starts at M5 (92599A170, 8.2 mm drill). Named the open-end 18-8 M4 (93388A110, 6 mm drill as PR 506 draws, 0.5 to 2 mm grip). The switch's screws then need thread sealant, or a closed-end M4 has to come from another seller. The Wiegmann wall must be 2 mm or thinner for this nut.
5. **O2-SAMPLE: the rotameter that fits the range misses Jan 12.** The VFA-22-SSV (0.15-1 L/min air) shows a 3-week lead. The VFA-21-SSV is in stock (15), but it tops out at 0.5 L/min air, which is about 0.43 L/min of argon. Choose by the analyzer's sample flow. Row O4's argon check already counts on a borrowed rotameter.
6. **L229 is probably not needed.** Dwyer's RM bulletin has the RMC held by its own mounting clamps and clamp bolts, put in from the rear (13/32 in. bolt holes for surface mounting). Audit 8's snippet says the hardware is included. Made ONLY IF the meter arrives without them. The bulletin gives no thread, so no part could be named.
7. **M12-GLAND: the in-stock insert may not take the M8 cordset.** Lapp's DIX-M 16230 has two holes of about 3 mm (inferred from Lapp's numbering, not read from a data sheet). That suits L401's 2.59 mm cable, but probably not L400's cordset (its outside diameter was not read). The 2 x 4 mm insert (16240) has no stock. The in-stock 2 x 5 mm insert is M20 (53320250), which would change the box program's Ø16 hole to Ø20.5.
8. **A8-A53-PR-506: no '1/8 NPT bulkhead with a 3/16 in. barb' was found.** McMaster's through-wall connector for 3/16 in. hose is barb to barb in a 5/16 in. hole, which works as a pressure tap. The box's back-wall program must cut that hole, and GAS.md §8 still leaves the tap's place open.
9. **E3-CAPBOX: the M20 glands are tight on the box.** The item's 100 x 50 x 30 mm box is too small for two M20 glands. The named 1591CSBK is 120 x 65 x 39.8 mm. Even so, an M20 locknut (about 24 mm across flats) leaves only a few millimeters to the floor and lid on its end walls. Check this on arrival; 1591DSBK (150 x 80 mm, $9.83) is the next size.
10. **A8-A63-PR-506: the LED's resistor depends on the wiring.** The item says 'LEDs with series resistors', while PR 506 lists 'a 4.7 kohm resistor, a 1N4148 and an LED per channel', which reads as the LED in series with the opto. The 12 x 4.7 kohm 1/4 W ($0.32) are needed only if the LED is on its own branch.
11. **Prices well over the estimates:** M10-SHIMS $95.80 against $20 (no stainless set with only thin gauges; a ring-shim set, 97235K217 at $25.49, works if the plate's screws can carry shims). R-FIT-FER20 $54 against $25 (300 at $0.18, sold singly). A8-A66-PR-506 $10.49 against $4. A8-A54 and G5-VENT-LINE as in 1.
12. **L13-BRUSH is plain nylon.** The item asks for anti-static bristle. McMaster's static-control strip brush rows did not render, so no number was read for them.
13. **S-LEAK: Digi-Key's small pump is too strong for the test.** Adafruit 4699 stalls at 55 kPa (550 mbar), nine times the 60 mbar the test stops at. An aquarium pump stalls far lower, which is why the line asks for one. It is a local buy, not read.
14. **A8-A494-4-PR-500:** McMaster's shortest cut is 10 ft a color (20 ft for 2 m of use). Digi-Key's 10 AWG spools were $82 each (Remington UL3173, marketplace) or out of stock (Lapp 6 mm2 red and black).

## Stock: Omega KMTSS-062U-6

Read at 20:38Z through the rig on DwyerOmega's page: **$74.10, '5 In Stock', 'Additional stock ships in 4 weeks'** (the same 5 as on Dec 29). The BUY lines take 4: L290 1, L303 2, MON6-PROBE 1. **They are covered, with one to spare, if they go in one order before anyone else takes the stock.** The HOLD lines' 4 (M-TALL-PROBES 2, H1-T3-PROBES 2) would get the 1 spare and wait about 4 weeks for the other 3. Read rows are written for all five lines. In the dry run L303 still shows its Dec 29 read: `pages.csv` and `rig.csv` sort after `dec30-picks-c.csv`, so their older read of the same part is applied last and wins. The figures agree, so this changes nothing but the read date.

## What was not read, and why

- **L402** (stays PICK): no 12 V 130-size vibration motor at Digi-Key or Mouser (keyword searches), and the web gave only Abra's 24 mm MOT-V-130 and eBay/Walmart listings. Nothing named.
- **R-FIT-REG-END** (stays PICK): waits on the orifice's place. McMaster's welding-hose-fittings page lists the brass CGA female x NPT male and female x NPT female adapters it needs, but their rows did not render.
- **D1-KIT** (stays PICK): McMaster's nonsparking pans and scoops were read; the narrowest is 102 mm and the smallest scoop has a 3 in. bowl. No narrow nonsparking tool, argon hose or mineral oil was named.
- **F5-ELBOWS** (stays PICK): McMaster's BSPP push-to-connect pages rendered no rows, and Zoro's page answered 403 to the rig.
- **S1-DECK-CLAMPS**: 8020.net answered 403 ('Just a moment') to a plain read today. The bar's parts and prices are the list's own Dec 29 reads; toe clamps were not looked for.
- **Estimates inside bundles, not read:** O2-SAMPLE's filter and fittings ($50), G5-VENT-LINE's flexible tube ($15), S-LEAK's aquarium pump ($15). A8-A54-PR-506's 4912K93 valve is picks B's read of 19:37, not this helper's.
- **Not verified:** the Adafruit 1988 ribbon's length, the M8 cordset's diameter, the Wiegmann's wall thickness and lid weight, and the Lapp DIX-M 16230's hole size. Brennan's pages give no stock flag. McMaster's per-foot and per-length pages (wire, tube, brush, holder) give no delivery line until a length is chosen.
