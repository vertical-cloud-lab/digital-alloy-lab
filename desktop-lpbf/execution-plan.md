# Execution plan: the fastest way to a first version that prints (PR 266)

Sterling asked on PR 266 (2026-12-11) for the fastest way to get a first version of this machine printing, whoever builds
it and wherever it is housed. The build is in Utah, and calendar time is the constraint, not money. This note answers his
five points: the first version, the long-lead items, machining, the schedule, and the site and its approvals.

How this was made:
- **Public sources only.** Every lead time is a vendor's or shop's own published words, read on 2026-12-11 and cited,
  or "quote needed" where nothing is published.
- **Nobody was contacted:** no vendor, shop or office. No quote was asked for, and no account was used.
- **Lasers, optics and control electronics:** none made in the PRC ([`decisions.md`](decisions.md) item 3 and D8).
- **Names:** no people are named. Companies appear only as vendors and shops.
- **What this plan covers:** this machine (PR 266) only. FT-1 ([PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)), the
  fast-track machine that [`decisions.md`](decisions.md) item 1 builds first, has its own plan.

*Sections 2, 4 and 5 and the short answer are being filled in; this commit has section 1 (the first version) and section 3's
work packages.*

## 1. The first version (v1)

### 1.1 What v1 is

**v1 is today's default model with B3 as its only build module, worked by hand.** That is the smallest configuration that
prints all three things asked for:

- **Single tracks and cubes** go on B3's 112 × 51 mm plate. A cube build needs at least 187 g of powder, B3's smallest load
  ([`tensile-bars.md`](tensile-bars.md) §10.6).
- **Three sub-size E8 flat bars a build:** 152 g dosed, about 2.9 h ([`tensile-bars.md`](tensile-bars.md) §10.3). B3's
  gas, scan field and recoater were checked with the model as it stands, and B3 is drawn (15 sheets).

**Why B3, of the two bar modules you listed as deferrable.** v1 can't defer both B3 and the M50C. No round module makes a
sub-size bar: the L75's Ø75.8 plate is shorter than the 104 mm blank, and the round modules' 40 mm stroke is shorter than an
upright bar's 107 mm ([`tensile-bars.md`](tensile-bars.md), short answer). B3 is the faster of the two:

- **Its bore is cut by wire EDM** in a 316L block. That skips the M50's honing loop: turning, welding, boring, honing outside
  and shipping both ways. That loop is 3–6 weeks that no shop has quoted, and it sets the date in most of
  [`manufacturing-route.md`](robot-build/manufacturing-route.md)'s routes.
- **It needs no R2.** The M50C needs a side reservoir, which isn't designed, or about five refills a build
  ([`tensile-bars.md`](tensile-bars.md) §10.4).
- **The M50C's 110 mm bore would be honed too.**

**What v1 keeps from the default model:**

| Area | Kept | Notes |
|---|---|---|
| Chamber | frame, floor (119 × 100 port), lid (Ø88 bore), door with its balance, cover-slide drawer, window (Edmund 29-631) and Ø100 slides, gas knife, liners | as drawn, with the lid's drawer slot fixed (§1.3) |
| Gas | pump-down and backfill, recirculation at 200 + 40 L/min, filter, O₂ analyzer, dew-point sensor, relief, sonic orifice | G1–G9. The blower (G4) is still open (§2) |
| Laser chain | laser, collimator, shutter and dump, galvo, f = 160 f-theta, scan card | L1–L7, C1 |
| Motion and powder | recoater (blade or brush), Z (KR2602A-0160), metering base, the L reservoir with B3's 70 mm outlet insert, overflow bin with its cams | M1–M5, R1 (L only) |
| Build module | B3, four plates, its heater stack, the two zero-point clamps with release air | B1 (B3 only), H1 (B3's stack), B3 (2 pins), B4 |
| Controls and safety | ClearCore, PLC, safety controller, guard lock and guard-position switch, E-stops, key, emission lights, guard and sliding door, UPS, PB1 | C1–C6, S1–S9, E1–E5, D2 |
| Monitoring | step 0 (ports cut; the left-wall port and the lid's LP port blanked; the guard's vents and bulkhead) and step 3 (layer camera and its lights); T1 power head, T3 calibration tools | T2's photodiode is optional: it doesn't gate a print |
| Powder | bought AlSi10Mg, 20–63 µm (item 18's cut), loaded into the L reservoir by hand in the glovebox | P1, P2 |

**v1 by hand.** A person changes B3's plate with the plate lifter, swaps cover slides, empties the bin and fills the
reservoir in the glovebox. With the release air on, a person also swaps B3 itself, following [`modules.md`](modules.md)
§2.1's procedure for a swap without the robot. The robot route (D8) and the powder station (item 17) come later. v1 doesn't
need item 17's robot station: its first powder is bought, not taken from the atomizer.

**Four places where v1 departs from a decision, so they need Sterling's agreement:**

| Decision | What v1 does |
|---|---|
| Item 17: a robot moves the powder | uses the hand fallback, with bought powder |
| Item 16: buy monitoring steps 0–6 | buys steps 0 and 3 now and steps 1, 2 and 4–6 after the first prints; the ports are cut either way |
| Item 4: B3 and the M50C both now | B3 now, the M50C in the second pass |
| Item 2: a new IPG laser for this machine | the same, unless a second used single-mode laser is bought for v1 (§2) |

### 1.2 What's deferred, and what it saves

The parts and hours come from [`v1_parts.csv`](analysis/out/execution/v1_parts.csv), made by
[`v1_packages.py`](analysis/execution/v1_packages.py) from `hours.py`'s table. The dollars are the BOM lines' own ranges.
Where only part of a line is deferred, the split is my estimate.

| Deferred to the second pass | Made parts and machining | BOM, saved (est.) | Unfinished design work it takes off v1's path |
|---|---|---|---|
| **Every module but B3, and the port insert:** S25, M50, L75, M50C (the M50 first, in v1.1) | the M50's 15 parts, 78.7 h; S25, L75 and the M50C have 29 more sheets, never in the hours (the L reservoir's lid and pull tab, drawn with L75, stay in v1) | about $7,800–13,700: B1 less B3 ($3,300–7,300), H1's three other stacks ($3,750–4,270), the S and M reservoirs (~$300–900), 8 of the 10 SPC-HT pins ($480–1,200 at the line's $60–150 a pin) | the M50's honing, which no shop has quoted; the 110 mm honed bore; changing between round modules and B3, which still needs a person for the port insert |
| **R2, the M50C's side reservoir with an auger** | not designed | $1,000–2,500 | all of it: R2 isn't designed |
| **Robot handling:** A3's door drive, the robot-only parts, the robot tooling, D1's dock | 6 parts, 21.6 h (AprilTag plates, the guard-door handle, the door drive bracket, two grip fins, the bin's sensor bracket); robot tooling not in the hours | A3 $1,140–1,290; D1 $540–5,630, less the argon and exhaust lines that v1 still needs | commissioning the 29 robot jobs, the B3 plate fingers, the dock (PR 318's choice) and the powder station (P3: no part numbers, no quotes) |
| **Monitoring steps 1, 2 and 4–6 (T4), steps 7–8 (T5), closed-loop control and its FPGA box (T6)** | none: the ports are cut in v1 | about $6,400–9,000 of T4's $9,620–13,650 (steps 0 and 3 stay, $3,200–4,600); T5 and T6 are at qty 0 | the export-control question for closed loop (item 14; drafted, not sent), the AE sensor's quote, the FPGA box's design |
| **A1's fiber-optic sensor, NFC tags and load cell** | none | about $500–1,000 of A1's $1,570–2,060 (est.) | takes the Omron E3NX-FA41, with its 33-week lead, off the order |
| **Total** | **21 parts, 100.3 h off the default model's 370.5 h** | **about $17,000–33,000** off the BOM's $123,500–196,200 | |

**Machining hours barely move: v1 is 70 parts and about 350 h, against 76 parts and 370.5 h.** B3 and the L reservoir add 15
parts and about 79 h, estimated from the M50's matching parts, since `hours.py` reads only the default model. B3 replaces
the M50 almost part for part. What v1 saves is weeks, not hours:
- the honing loop on the M50;
- R2, the robot tooling and the powder station, none of which is designed or chosen;
- the 33-week fiber amplifier.

Hours matter less here anyway: with four shops working in parallel (§3), the calendar is set by the largest package and
its queue, not by the total.

### 1.3 What has to close before the design freeze

These are v1's own open items. The first three are purchases with no catalog part chosen yet. §2 gives the status of each.

1. **G4, the gas-tight recirculation blower.** No catalog part was found on 2026-11-25. If one can't be had within the
   machining window, v1 can run **once-through**: argon in and straight out to an exhaust, at 240 L/min. That is about 42 m³
   a build, from liquid argon (check that the dewar's vaporizer can deliver 240 L/min continuously). §2 and §5 cover what
   that costs the site.
2. **L4, the shutter for 500 W CW or more.** No catalog shutter has a published price or lead time.
3. **S2's guard-position switch.** The IDEC HS6B-12B05 has a 27-week lead time, so a stocked switch has to replace it.
4. **The lid's cover-slide drawer slot is drawn enclosed, so it can't be cut as drawn** (`hours.csv`'s note on the lid):
   open it from below, or plan a sinker EDM. It's the one machined part with a known blocker.
5. **Two parts have no drawing sheet:** the L reservoir's body and B3's outlet insert. Both are in the model
   ([`cad/lpbf_low.py`](cad/lpbf_low.py), the outlet insert at line 1426), but [`drawings/index.csv`](drawings/index.csv)
   has neither.
6. **The SPC-HT mini 20 clamping pin's dimensions.** The model draws it Ø20 × 14 because SCHUNK's page as read had no
   drawing (BOM line B3's TODO). B3's two arms carry these pins.
7. **A machinist's review of the drawings.** No machinist or engineer has checked any of the 182 sheets
   ([`drawings/README.md`](drawings/README.md)). §3.3 lists the parts to review first.
8. **The DC supplies (C4, H2).** Mean Well is made in China, and D8 left open whether its rule covers power supplies. Decide
   before ordering; §2 has stocked alternatives.
9. **The laser for v1** (item 2): wait 12–15 weeks for the new IPG, or also buy a second used single-mode unit (§2).

## 2. Long-lead items

The lead times were read on 2026-12-11 between 02:27 and 02:55 UTC, from the vendors' and distributors' own pages. Every
row, with its URL, read time and exact wording, is in
[`lead-times-2026-12-11.csv`](analysis/out/execution/lead-times-2026-12-11.csv). A few pages wouldn't load for an
automated read: eBay, Langer Engineering, Kele, Digi-Key search and McMaster's part pages. Where one of those mattered,
the table says so and gives the lab's earlier read
([`robot-build/lead-times.md`](robot-build/lead-times.md), 2026-11-25, or `cost/used-options.csv`, 2026-12-05).
"Quote needed" means the page publishes no time. In the "Path?" column, **yes** means the item sets or can set the
critical path (§4).

### 2.1 The laser path

| Line | Item: v1's pick | Published lead time (2026-12-11) | In stock? | Used or alternate (no PRC lasers, optics or control electronics) | Path? |
|---|---|---|---|---|---|
| L1 | Fiber laser: IPG YLR-500-U3-SM-AC | IPG publishes none. The lab's quote of 2026-11-18 says 10–12 weeks after the order, "unlikely to deliver much faster" ([quote](quotes/ipg-ylr-500-u3-sm-ac.md)) | no | **Used:** the YLR-400-SM-EOS in El Paso (eBay 287712672728), $2,099.99 with 30-day returns on 2026-12-05. Today eBay refused the read, but the seller's description still loads ("Most Orders Ship Same Day"). Item 2 gives this unit to FT-1. **New, non-PRC:** nLIGHT CFL-500-SM, TRUMPF TruFiber 50x P compact, Coherent and JK Lasers are all quote only. Langer Engineering's shop shows "Shipping: 2-3 Business Days" in a search snippet, but no single-mode 300–500 W model is confirmed there | **yes** |
| L3 | Collimator: IPG's, fitted to the laser | comes with the laser | – | Agiltron FCHP (up to 1 kW CW, spliced on, not QBH): "Lead time ~ 5 weeks" | with L1 |
| L4 | Shutter ≥ 500 W CW: Haas Laser Technologies SSHP-38-AU-HBC-DDD (gold blade into a water-cooled cone, "2KW+ max.", open and closed sensors) | quote needed ("Request a quotation and lead times") | no | nm Laser LST800 (300 W), Lasermet and Steinmeyer are request-for-quote. Thorlabs' in-stock SHBH1T has no CW rating | **yes** (unknown) |
| L4 | Beam dump: Thorlabs LB2L | "Available: Today", $507.50 | yes | rated 500 W average: enough for a 400 W laser, no margin at 500 W | no |
| L5 | Scan head: SCANLAB basiCube 20 | quote needed | no | **Used SCANLAB hurrySCAN 25** at NextDay Automation, a US dealer: the head alone, $1,200, "We have 1 in stock!", or with a Sill f = 163 mm lens, $1,500, "We have 2 in stock!". "All Non-Freight Items Ship the Same Day"; 30-day returns. **New:** Thorlabs QS20XY-Y1 + GPWR15 + 2 × CBLS3F, all "Available: Today" ($5,894 + $600 + $212; it takes an analog command and has no published CW rating). RAYLASE SUPERSCAN IV and Novanta LIGHTNING II are quote only | no, with the used head |
| C1 | Scan card: SCANLAB RTC6 | quote needed | no | **Used RTC5 PCIe** from US sellers: $1,499.99 (Leander TX) on 2026-12-05, unreadable today. York Scientific: refurbished RTC5, "qty 4 ... in stock", price by quote (its title says PCI). Mesa 7I96S: "Availability: 14", $149 (a DIY route). Avoid cards shipped from China or Hong Kong (D8) | no, with a used RTC5 |
| L6 | F-theta: Thorlabs FTH160-1064 + 2 × FTHW75-1064 | "In Stock Overseas": "Transfers between locations typically take 3-4 weeks" | not in the US | **In stock:** Excelitas LINOS 4401-301-000-21 (160 mm, 1064 nm) at Digi-Key, "In-Stock: 30", $846.44, a "Last Time Buy" item (last-time-buy date 12/23/2026). Edmund 16-769 (Jenoptik, 160 mm, M85 × 1), "6 In Stock", $5,150. Edmund 70-150 (Sill, 163 mm), "2 In Stock", $6,740, which also comes with the used hurrySCAN | no, with a stocked lens |
| L7 | Window: Edmund 29-631 (Ø100 × 8) | – | **"1 In Stock"**, $635 | Edmund 29-608 (Ø100 × 5, YAG-BBAR), 5 in stock, $920 | no: buy it now |
| A2 | Cover slides: Edmund 29-621 (Ø100), 6 | "Contact Us" on the US, UK and Canadian sites: quote needed | no | 29-608 as a stand-in, if the drawer's pocket takes 5 mm; 36-299 (the small ports' slides, 12): "20+ In Stock" | possibly |
| T1 | Power meter: Gentec-EO UP55M-500W-H12-D0 + U-LINK | "CONTACT SALES": quote needed | no | Ophir FL600A-LP2-65 (5–600 W, fan-cooled): "4 Weeks", $3,302, with a Juno interface, "In Stock", $752 | needed at commissioning |
| T2 | Photodiode and optics (optional in v1) | PDA36A2: "Lead Time", no date | DMSP1000, NB1-K14, BTC30, FESH1000 and FESH0950: "Available: Today" | – | no (optional) |
| S5, S6, T3 | Viewing window LW1P1/M, eyewear LG1, grid target Edmund 57-983 | – | LW1P1/M and LG1: "Available: Today"; 57-983: "15 In Stock" | VRC2 card: "In Stock Overseas" (3–4 weeks) | no |
| M6 | Layer camera: Raspberry Pi HQ (C/CS mount) | – | **out of stock** at Adafruit, PiShop.us and CanaKit | the M12-mount HQ (SC0870/SC1221) at PiShop.us: 817 on hand, $50, with an M12 lens; the BOM's lens is still to be matched to the mount | no |

### 2.2 O₂ and gas handling

| Line | Item: v1's pick | Published lead time (2026-12-11) | In stock? | Used or alternate | Path? |
|---|---|---|---|---|---|
| G6 | Trace O₂ analyzer: Ntron Microx | Instrumart: "Usually ships in 6-8 weeks", $2,091 | no | **Panametrics oxy.IQ** at Instrumart: "1 in stock", $4,578 (its lowest range is 0–100 ppm, not 0–10). AII GPR-1500: "Usually ships in 4-6 weeks". Drop the SST OXY-FLEX as the alternate: its range starts at 0.1 % | no, with the oxy.IQ |
| G4 | Recirculation blower, gas-tight: **no part chosen** | AMETEK Rotron **MD101AE23M** (24 V DC, magnetic drive, "Hermetically designed seal-less", made in the USA) at Optimal Distribution: "Not in Stock, but Available for Order", "typically ship within 4-6 weeks", $4,860.92 | no | Rotron **SL2P2 (036000)**: "1 in Stock, Ready to Ship", $5,599.98. AMETEK makes hermetic SL models for gloveboxes, but nothing says this one is: ask before buying. Becker's gas-tight VARIAIR SV is 25 times too big. **The MD101 is about Ø250 × 381 mm, larger than the model's 200 × 180 × 230 mm envelope** | **yes** |
| G2 | Vacuum pump: Edwards nXDS6i (A73501983) | Marshall Scientific: "Typically ships within Same Business Day", $5,977.85 | yes | Ideal Vacuum no longer sells the Agilent IDP-3 | no |
| G7 | Relief valve: Accu-Glass PRV-K40 | "Non-Stocked Lead Time: 4 weeks", $460 | no | the same valve on a CF 2.75 in. flange (Accu-Glass 113150) at Ideal Vacuum: "Available Now 6", $1,063, plus a CF-to-KF adapter | no |
| G7 | Gauges, valves, fittings: McMaster, Vacuum Research 902377 Pirani, KF hardware | McMaster: "98% of items ship from stock, and most orders arrive same or next day" (its part pages wouldn't load) | mostly | Ideal Vacuum: XGC-321 KF-25 Pirani "Available Now 173"; KF-25 bellows hoses in stock | no |
| G9 | Dew-point sensor: Vaisala DMT143 | Selectum: "2 Weeks Factory Lead Time", made to order | no | Shaw AcuDew-M-ZD at Instrumart: "2 in stock", $2,024.62. PhyMetrix PLMa: "Usually ships in 1-2 weeks" | no |
| G3, G5, G8, S8, P1 | Regulator 78595A5, filter 5169K72 + 9179K14, seals, Class D 6435T23, glovebox 4083N14 | McMaster's policy (above); part pages wouldn't load | presumably | glovebox: Cleatech 2100-2, "Ready to Ship within 25 days" | no |
| G3 | Argon, UHP (5.0) cylinders | no Utah supplier publishes a delivery time: quote needed | – | Airgas (Salt Lake City, Ogden), Rocky Mountain Air Solutions (Orem, Salt Lake City, Ogden) | no |
| S7 | Room O₂ monitor: Macurco OX-6; personal monitor | Next Security Corp: "12 in stock, ready to be shipped", $537.96 | yes | Honeywell BW Clip BWC2-X: PK Safety "Ships next business day", $110 | no |
| – | Powder, v1: AlSi10Mg, 20–63 µm | Carpenter PowderRange AlSi10Mg "F 20-63 µm", 5 kg, at the UPM Advanced Solutions shop: "Ships within one week" (ordering needs an account) | yes | Höganäs, Elementum 3D and Equispheres: quote needed. Valimet sells aluminum powders | no |

*§2.3 (motion, controls, safety and electrical) and §2.4 (what sets the path) are being filled in.*

## 3. Machining

### 3.1 Five work packages for parallel shops

v1's 70 machined parts split by machine type, material and tolerance. Sheet parts and weldments are a sixth package, E.
The hours are `hours.py`'s (CAM, setups, cutting, deburring and inspection) for the default model's parts, and my estimates
for B3's and the L reservoir's. An outside shop does its own CAM, so these hours are a measure of size, not of what a shop
will quote. The part-by-part list is in [`v1_parts.csv`](analysis/out/execution/v1_parts.csv).

| Package | What | Parts | Hours | Largest | Kind of shop |
|---|---|---:|---:|---|---|
| **A. Chamber shell and seal parts** | frame, floor plate, lid, door, cover-slide drawer, window flange and ring, camera viewport adapter and ring, LP cap, LW and BW clamp rings, recoater spacer ring and bearing housing, metering base | 15 | 94.1 | frame 16.6 h, floor 9.2 h | 4th axis or 5-axis (the viewport boss is on a compound angle); a 5-1/2 in. 6061-T651 blank; Ra 0.8 µm seal lands, half-dovetail grooves, 123 + 82 holes in the frame and floor |
| **B. B3 module and the zero-point parts** | B3's body (the 316L block), gland plate, rod end with seven weld-in feedthroughs, hollow rod, piston head, four plates, heater block, Macor rings, striker disc, two arms, handle, field-stop insert; the zero-point plates, posts and valve bracket | 15 | 79.3 + 5–8 h of wire EDM | the body, 9 h milling + EDM | wire EDM (112.52 × 51.4 mm bore, R5 corners), TIG welding of 316L, passivation; general CNC for the 6061 parts |
| **C1. Large plates** | two MIC-6 base plates (730 × 480 and 590 × 550), the optics bridge (605 × 370 × 25), its four welded posts (60 × 60 × 511), the chamber legs | 5 | 35.9 | process base plate 8.8 h | at least 30 in. of X travel, or profile-cut (waterjet or laser) and then drilled and tapped |
| **C2. Small 6061 brackets and blocks** | Z flange, bracket, lift arm and sensor bracket; recoater carriage, arm, holder, motor bracket and standoff, sensor clamps; galvo riser, f-theta adapter ring (M85 × 1 internal thread), beam tubes; layer light heat sink, clamp and bracket; door handle, draw-latch brackets, PB1 stand; the L reservoir's lid, pull tab and outlet insert | 22 | 86.5 | layer light heat sink 8.4 h | 3-axis, general tolerance; an instant-quote CNC service |
| **D. Mechanisms** | the overflow bin's cam shafts, lobes, cranks, grips, brackets and front support; the door balance's shaft, cranks, housing and spring seat | 13 | 53.7 | balance shaft 5.9 h | lathe work in 17-4 PH H1025, 303 and acetal, with small milled 6061 parts, at one shop so that the fits match |
| **E. Sheet and weldments** (bought finished; not in the hours) | the overflow bin (316L, welded, Nitronic 60 rails), the three plenums, dose chute, gas knife, liners, the L reservoir's body and shutter, B3's radiation shields, the guard's panels and sliding door, the operator panel box, the guard's light traps and exhaust plenum, the bulkhead plate | about 25 | – | – | laser cutting and bending, then TIG welding of 316L sheet; black anodize for the light traps |

**What sets the machining time.** Package A carries the two largest parts, every seal face and the only 4th- or 5-axis
work, so it is the critical package. Package B is next: its wire EDM, welding and passivation each go to a specialist, in
series. C1, C2, D and E are ordinary work that instant-quote services and job shops turn quickly.

### 3.2 Shops: Utah job shops and online services

Read on 2026-12-11 (02:28–02:41 UTC); the full list, with each shop's own words, URL and read time, is
[`shops.csv`](analysis/out/execution/shops.csv). These rules held for every entry:
- **Only what a shop advertises on its own site** is listed. An entry from a directory or the trade press is marked as such.
- **No shop was contacted.** None has quoted or seen a drawing.
- **No Utah machine shop publishes a production lead time.** The online services and the sheet shops do.

**Utah machine shops** (Wasatch Front and Cache Valley):

| Shop | City | What it advertises that v1 needs | Certifications | Stated turnaround |
|---|---|---|---|---|
| [LeanWerks](https://leanwerks.com/capabilities/cnc-milling/) | Ogden | DMG MORI DMU 50 5-axis, NHX 5000 horizontal, NTX turn-mills; 3/4/5-axis milling in 40 × 20 × 20 in.; "+/-0.0002 in."; CMMs and profilometers (from its indexed pages: the site refused a direct read) | AS9100D, ISO 9001:2015, ITAR | none |
| [JD Machine](https://www.jdmachine.com/) | Ogden | "3-, 4-, and 5-axis milling and turning"; "Precision wire EDM"; sheet forming; CMM, FAIR | AS9100D, ISO 9001:2015, ITAR | "Response to Quote Request within 24 hours" |
| [Brendell Manufacturing](https://www.brendell.com/capabilities/) | North Salt Lake | "Mill up to 10' x 12' with full Rotary axis"; live-Y turning; 4-axis wire EDM; MIG/TIG "with certified welders"; grinding, heat treat, anodize | AS9100 | none ("on-time deliveries") |
| [Petersen](https://peterseninc.com/machining/milling/) | Ogden | 5-axis to a 50 in. cube, large 4-axis machines; 17+ small turning centers; names 6061, 303, 316, 17-4 and acetal; waterjet | ISO 9001:2015, AS9100D, NADCAP | none |
| [Lindon Precision](https://www.lindonprecision.com/) | Lindon | 4- and 5-axis; ".0005 inches"; "Rapid prototyping"; runs 24/7 | none listed | "Guaranteed delivery dates with each order" |
| [Ducworks](https://www.ducworks.com/) | Logan | 5-axis milling, live-tool turning; TIG on "exotic stainless alloys" and aluminum, with certified weld inspectors; sheet; CMM | ISO 9001, AS9100D | none |
| [Mountain West Precision Mfg.](https://mwpm-mfg.pages.dev/) | Ogden | "Multi-axis" milling, turning, CMM | ISO 9001:2015, ITAR | inquiries "within one business day" |
| [Superior Grinding & Swiss Machining](https://www.superiorgrinding.com/) | Salt Lake City | Swiss turning; ID/OD, surface and Blanchard grinding; honing; ".0001" | AS9100D, ISO 9001:2015 | none |
| Innovative Precision ([directory](https://www.iqsdirectory.com/profile/innovative-precision-60251/)) | Ogden | wire and sinker EDM, "prototypes or high-volume parts" | – | – |

**Utah sheet, welding and finishing:**

| Shop | City | What it advertises | Stated turnaround |
|---|---|---|---|
| [OSH Cut](https://www.oshcut.com/faq) | Spanish Fork | online quoting; laser cutting 0.005–1 in.; bending; tapping; will-call pickup; ISO 9001:2015. Thinnest 316: 0.036 in. | "about 3 business days for prototype and short-run laser cutting jobs"; "as quick as 1 business day"; "During peak demand, we can't guarantee a faster lead" |
| [All Metals Fabrication](https://www.allmetalsfab.com/) | Ogden | laser cutting "as thin as 26 GA"; press brakes; TIG with "over 20 certified welders"; ISO 9001 | "less than one week" for simple laser and forming jobs |
| [Winchester Welding](https://sites.google.com/view/winchester-welding-and-fab/home) | American Fork | TIG on stainless and aluminum | none |
| [Pioneer Metal Finishing](https://www.pioneermetal.com/locations/salt-lake-city-ut/) | Salt Lake City | Type II and III anodize; "Stainless Steel Passivation and Electropolish"; NADCAP, AS9100 | none |
| [Industrial Heat Treat](https://www.industrialheattreat.com/services) | Salt Lake City | precipitation hardening, solution treating, stress relieving | "Rapid Turnaround" |

**Online services:**

| Service | Stated lead time | Size and materials that matter |
|---|---|---|
| [Xometry](https://www.xometry.com/capabilities/cnc-machining-service/) | CNC standard "3-7 business days"; "Milled parts as fast as 1 business day"; expedited CNC "3-4 days" and sheet "4-5 days" ([FAQ](https://www.xometry.com/resources/blog/answers-to-most-frequently-asked-questions/)); sheet standard "3 business days" | milling to 80 × 48 × 24 in., 4-axis to 36 in., 5-axis to 26 in.; 6061, 316/316L, 17-4, 303, Delrin; wire EDM; passivation, anodize; thinner sheet on request |
| [Protolabs](https://www.protolabs.com/services/cnc-machining/) | CNC "as fast as 1 day"; sheet "as fast as 1 day" | in-house milling only 95.3 mm deep (the frame is 124 mm); its network to 650 × 650 × 300 mm; turning to Ø3.95 × 9 in. with live tooling |
| [SendCutSend](https://sendcutsend.com/rush-production) | sheet "2-4 days", CNC "2-5 days", bending "+1-2 days", welding "+1-2 days"; rush "Ships within 24 hours" | CNC is 6061 only, up to 7 × 7 × 12 in.; 316 sheet from 0.060 in. |
| [Fictiv](https://www.fictiv.com/cnc-machining-service) | aluminum milling "As fast as 3 days", stainless "As fast as 7 days" | 3/4/5-axis; MIC6, 6061, 316L, 17-4PH, Delrin; passivation |

**Which shops for which package** (from what they advertise; ask each before choosing):

| Package | Utah shops that advertise the work | Online |
|---|---|---|
| A. Chamber shell | LeanWerks (5-axis, profilometers), JD Machine, Lindon Precision, Ducworks, Brendell, Petersen | Xometry (4-axis to 36 in.), Fictiv |
| B. B3 module | JD Machine or Brendell: wire EDM, milling and (Brendell) TIG under one roof. Pioneer passivates | Xometry wire EDM |
| C1. Large plates | Brendell, Petersen (big mills, waterjet). LeanWerks' 40 × 20 in. holds the 730 × 480 plate, not the 590 × 550 | Xometry; or a profile cut, then drilled |
| C2. Small brackets | – | SendCutSend CNC (up to 7 × 7 × 12 in.: all but the recoater motor bracket, 310 mm long), Xometry, Protolabs, Fictiv |
| D. Mechanisms | Superior Grinding & Swiss Machining, LeanWerks, Ducworks; Industrial Heat Treat for 17-4 PH aging | Protolabs turning, Xometry |
| E. Sheet and weldments | OSH Cut (cut and bend, pick up in Spanish Fork), All Metals Fabrication (cut, bend, TIG), Ducworks (TIG with weld inspectors); Pioneer for black anodize | SendCutSend, Xometry |

**Three gaps:**
- **Macor:** no shop or service read advertises it. A search snippet from Goodfellow, a materials supplier, gives "~4
  weeks from confirmed drawing" for machined Macor. Buy Macor rod (BOM H1 already names McMaster 8489K75) and have
  package B's shop cut the rings.
- **0.5 mm 316L for the liners:** OSH Cut's thinnest 316 is 0.036 in., SendCutSend's 0.060 in. Xometry makes thinner
  sheet on request. The liners are flat strips with simple bends, so they can also be sheared and bent by hand from
  0.020 in. shim stock.
- **The wire-EDM bore's tolerance:** none of the EDM shops states one, so ask before choosing.

**University shops.** BYU's indexed pages describe a manufacturing shop (formerly the PML) with a live-tooling lathe,
multi-axis mills, wire EDM, welding and metal AM, serving BYU research "at minimal cost to departments", with no
published turnaround ([pml.byu.edu](https://pml.byu.edu/); the site refused a direct read). The University of Utah's
Health Sciences machine shop states "Our typical turnaround time is 1 to 2 weeks for most projects" and has an off-campus
path ([cores.utah.edu](https://cores.utah.edu/machine-shop/)). A university shop is the cheapest route, but a queue
that nobody publishes is the opposite of what this plan needs. Use it for rework and fitting, not for the first parts.

### 3.3 The parts that most need a machinist's review before release

In order of the risk they carry to the schedule:

1. **The chamber lid:** the cover-slide drawer slot is drawn enclosed and can't be cut. Open it from below, then cut the
   ledges with a 1/4 in. keyseat cutter, or plan a sinker EDM ([`machining.md`](machining.md); `hours.csv`'s note).
2. **The frame (process chamber body):** a through-frame from 5-1/2 in. plate, its four walls cut on a rotary, 123 holes, the
   LW and BW ports, the upper inlet slot and Ra 0.8 µm seal lands. Its CAM is written and simulated for BYU's VF-4 and
   HRT210 ([`machining.md`](machining.md)), but an outside shop will program it again. Review the fixturing and the
   thin walls.
3. **B3's body:** a 112.52 × 51.4 mm bore with R5 corners and 10 mm walls, cut by wire EDM in 316L. The plate keeps a
   54–72 µm hot gap ([`decisions.md`](decisions.md), the B3 bore entry), so the wire's tolerance, the recast layer
   and the finish under the PTFE wiper matter. Ask where the start hole goes, and whether to stress-relieve the block
   first.
4. **The floor plate:** the 119 × 100 R12 port, the 135 × 129 R20 rebate 6 mm deep underneath it, with inserts in the
   rebate's ceiling, the O-ring groove and 82 holes.
5. **The camera viewport adapter and boss:** its bore and boss are on a compound angle. That needs a 5-axis machine or a sine
   plate on a 4th axis, or a redesign as a turned boss on a single-tilt seat.
6. **The door and the cover-slide drawer:** half-dovetail O-ring grooves. Use a dovetail cutter, or change to a plain groove
   with a molded seal.
7. **B3's rod end:** seven weld-in feedthroughs TIG-welded into a 316L block. Check weld distortion and leak tightness, and
   order the feedthroughs early (§2).
8. **The weldments:** the overflow bin, the three plenums and the optics bridge posts. Their flange faces are machined after
   welding, and the posts' tube is closed inside.
9. **The zero-point posts, plates and B3's arms:** their interface to the SPC-HT pin is drawn from an assumed size (§1.3
   item 6).

## 4. Schedule

Week 0 is the design freeze: the drawings go to the shops and every purchase is ordered. Two cases follow, one at the
shops' standard lead times and one paying for speed. Both assume the items in §1.3 are closed before week 0 and the
long-lead orders placed in the weeks before it.

**What the durations rest on.** Purchases use §2's published times. The rest are my estimates, marked "est.":
- **Utah job shops** publish no lead times (§3.2), so their times are estimates until they quote.
- **Assembly and commissioning** times are estimates too. [`robot-build/lead-times.md`](robot-build/lead-times.md) gives
  "about a week" for assembly and the leak check.
- **At BYU, a purchase over $3,500 needs a PO.** BYU's Capstone office says "Allow ten days to two weeks PLUS shipping
  time" for one ([capstone.byu.edu](https://capstone.byu.edu/purchase-orders), read 2026-11-25). A company buying
  on a card skips that.
- **Holidays:** a freeze in mid-December puts weeks 1–3 over Christmas and New Year. Many shops close for part of
  that (est.), so expect a week to slip unless the shops confirm otherwise.

### 4.1 Before the freeze (weeks −2 to 0)

- **Order now, before the freeze.** None of these depends on the drawings:
  - the laser (L1), the shutter (L4) and the blower (G4), whose times are long or unknown;
  - the in-stock items that could sell out: the one 29-631 window, the LINOS lens on its last-time buy, the used
    hurrySCAN and RTC5, and the oxy.IQ.
- **Close §1.3's items:**
  - the blower and the gas module's layout for it (the MD101 is larger than the model's envelope);
  - the lid's drawer slot;
  - the L reservoir's drawings and the SPC-HT pins;
  - the stocked replacement for S2;
  - the power-supply decision.
- **Send every package's drawings to two or three shops** for a design-for-manufacture review and a quote (§3.3), and
  fold the answers in.
- **Start the approvals (§5):**
  - the laser safety officer's review of the classification and the alignment SOP;
  - the fire marshal or fire department on the powder and argon;
  - the electrical safety office on whether the machine needs a field evaluation, so that one can be booked now if it
    does.

### 4.2 Case 1: the shops' standard lead times

| Week | Shops and deliveries | Integration and commissioning | Approvals |
|---|---|---|---|
| 0 | freeze; drawings out (A, B, C1, D to Utah shops; C2 to an online service; E to OSH Cut or SendCutSend) | order everything | LSO and fire review under way |
| 1–2 | C2 online ("3-7 business days" at Xometry) and E's sheet (about 3 business days at OSH Cut) arrive; stocked purchases arrive | wire PB1, the control drawer and the safety controller (2–3 weeks, est.) | SOPs drafted |
| 2–5 | A, B, C1, D at Utah shops (3–5 weeks, est.); E's weldments TIG'd (1 week, est.); B3's body by wire EDM; passivation and anodize | bench tests: PLC I/O, servo moves, heaters on the bench | |
| 5–6 | last packages in; the blower arrives (MD101, 4–6 weeks) and is helium leak tested | mechanical assembly; pump-down and rate-of-rise test; gas loop down to ppm O₂ | |
| 6–8 | – | dry commissioning: recoating and dosing powder, the heated plate at 200 °C, every interlock tested with the laser off | safety walk-through; the LSO's Class 1 review of the guard |
| 8–12 | **waiting for the new laser** | – | – |
| 12–13 | the IPG laser arrives (10–12 weeks after the order, plus freight; est. 1 week) | laser in; alignment under a temporary laser controlled area; power and scan-field calibration (1 week, est.) | the LSO signs off the alignment SOP and the machine's class |
| 13–14 | – | **first single tracks, then cubes, then three bars** (2.9 h a build) | |

- **First prints:** about **week 13–14** with a new IPG laser. At BYU, add the PO's 10–14 days if the laser's order waits
  for the freeze: about week 15–16, which matches `robot-build/lead-times.md`'s 12.9–16.0 weeks.
- **With a used single-mode laser instead,** the shops and the blower set the date: first prints in about **week 8–9**.

### 4.3 Case 2: paying for speed

What it buys:
- rush and overtime at the Utah shops;
- the online services' fastest tiers ("Milled parts as fast as 1 business day" at Xometry, "Ships within 24 hours" at
  SendCutSend, "as quick as 1 business day" at OSH Cut);
- in-stock alternates for every slow purchase (§2);
- a used laser for v1, tested inside its return window, alongside the new IPG on order (§4.4).

| Week | Shops and deliveries | Integration and commissioning | Approvals |
|---|---|---|---|
| 0 | freeze; drawings out with expedite; rush shipping on every order | – | LSO, fire and electrical reviews under way since week −2 |
| 1 | C2 and E's sheet arrive (1–4 days); the used laser, hurrySCAN, RTC5, lens, oxy.IQ, pump and electrical parts arrive | wire PB1, the drawer and the safety controller with two people (est. 1.5 weeks); bench-test the used laser into the dump with the power meter, inside its 30-day return window | temporary laser controlled area approved for the bench test |
| 1–2.5 | A and B at Utah shops on rush (1.5–2.5 weeks, est.); C1 and D (1–1.5 weeks, est.); E's weldments | bench tests | |
| 3 | last packages in | assembly; leak test; motion, recoating, heaters, interlocks | the LSO's Class 1 review |
| 4 | – | dry commissioning done; laser, shutter and scan head in place; alignment and calibration | sign-off |
| **5–7** | **the blower** (MD101: 4–6 weeks, plus the leak test) | gas loop down to ppm O₂ | – |
| 6–8 | – | **first tracks, cubes and bars** | |

- **First prints:** about **week 6–8**, set by the blower.
- **They move to about week 4–5 if the blower is taken off the path.** There are two ways:
  - AMETEK confirms that the in-stock SL2P2 (036000) is a hermetic build, so it arrives in week 1;
  - v1 runs once-through for its first builds (§1.3; its site costs are in §5).

  Either way the shutter has to be in hand by week 4, and it has no published lead time.

### 4.4 The critical path, and the risks to it

**The path:**
- **New laser only:** the laser, at 10–12 weeks after the order. Nothing else comes close.
- **With a used laser:**
  - at standard lead times, the chamber package (A) and the blower;
  - expedited, the blower, then the shutter.

**The risks, roughly in order:**

1. **A used single-mode laser for v1 isn't confirmed.** The one known listing (El Paso, YLR-400-SM-EOS) went to FT-1 in
   item 2, and eBay couldn't be read today. Money isn't the constraint, so:
   - order the new IPG now for the long term;
   - look in a browser for a second used single-mode YLR-300/400/500, or decide to lend FT-1's laser to v1 for its
     commissioning.

   An EOS-variant unit needs its control interface (analog power, TTL gate, interlock), cooling and fiber end
   confirmed before it is counted on.
2. **The gas-tight blower:**
   - **Chosen part:** none yet.
   - **Best fit:** it ships in 4–6 weeks and doesn't fit the model's envelope.
   - **The in-stock one:** not confirmed hermetic.
   - **No published leak rate** for either, so each needs a helium leak test on arrival.
3. **The shutter:**
   - **Published time:** none for a ≥ 500 W CW shutter.
   - **Fallback, if it is late:** the LSO decides whether first light may rely on the laser's own hard-wired interlock
     and the guard lock while the shutter is on order. Don't plan on that.
4. **Package A at an outside shop:**
   - **The frame:** a 5-1/2 in. block cut on a 4th axis, with Ra 0.8 µm seal lands, and the CAM has to be redone.
   - **The lid:** its drawer slot can't be cut as drawn.
   - **What protects the date:** a design-for-manufacture review before the freeze, and two shops quoting.
5. **B3's bore:** no Utah EDM shop states a tolerance. A bore out of tolerance means a second block, a week or two
   (est.).
6. **Approvals:**
   - **The LSO:** has to classify a self-built machine as Class 1. This can't start until the guard and interlocks
     exist.
   - **An electrical field evaluation:** if one is required (§5), it could be the longest item that nobody can buy their
     way out of.
7. **The holidays:** a freeze in mid-December loses about a week (est.).
8. **Small parts that sold out:**
   - the C/CS HQ camera (out of stock today);
   - the Ø100 cover slides ("Contact Us");
   - the last-time-buy LINOS lens.
