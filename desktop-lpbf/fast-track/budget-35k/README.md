# FT-1 on a $35,000 hardware budget (issue 544)

Sterling has **$35,000 for hardware now, labor excluded**. FT-1's full bill of materials (PR 473) comes to about
$61,500 of hardware as the order rows stand. This is the cut plan that gets the first working FT-1, on the Ø40 bed,
under $35,000, and the list of everything that waits, with when each item would be bought.

Numbers come from [`budget.py`](budget.py), which reads the order rows for one FT-1
([`../bom-full/order-rows.csv`](../bom-full/order-rows.csv): every row Sterling would order, with PR 466's mix of
made pieces bought outside over the break), applies [`decisions.csv`](decisions.csv) and adds
[`adds.csv`](adds.csv) (the lines bought in place of cut ones). Prose rounds prices over $1,000 to the nearest $500;
the tables give each sum to the dollar.

## The answer

- **Now: about $32,000 of hardware, with tax and shipping where known.** That leaves about $3,000 under the cap.
  It buys a working FT-1 on the Ø40 bed: the used laser, scan head and lens, the sealed Class 1 box and its
  interlocks, eyewear, the room O₂ monitor, the beam dump, FT-0's 27 L/min gas line, the heated Ø40 bed, the control
  cabinet, a used Zaber recoater and a BYU-built screw piston. The scan path is our own XY2-100 controller, with the
  RTC4 card as its fallback (next bullet).
- **Scan path without Windows (issue 549, [`../control/xy2-100/`](../control/xy2-100/README.md)):**
  - **Controller:** a Raspberry Pi Pico 2 driving the scan head over XY2-100 from the Pi 5, isolated from the head and
    the laser, $187 with spare chips and its bench tools, as one Digi-Key order plus a logic analyzer. It is on the now
    list (`parts.csv` L5p, `bom-full` B0579-B0603).
  - **RTC4 card:** stays on the now list as the returnable fallback. Its price is $340 with free shipping since
    Dec 17, down from $400 + $8.80.
  - **Windows PC (C1):** moves to later. The refurbished OptiPlex ($415) or CAEDM's PC ($0) is bought only if the
    controller misses its Jan 12 bench gate.
  - **Effect:** now falls by about $313, and later rises by $415.
- **Later: about $27,500 more**, for about $58,500 of hardware in the eventual machine. That's the monitoring, the T3
  and Ø25 beds, the chilled-water loop, the two new Zaber stages, a glovebox and the safety items EHS hasn't asked
  for yet. About $5,000 more is needed only if an owned item fails its check (the vacuum above all).
  - **That one still reaches the cap:** if the Nilfisk fails, buying the vacuum ($3,190) puts the now total about
    $6 over. Before issue 549 took the PC off the now list it was $350 over. The offset, not checked: an existing lab
    bench in place of the new workbench ($769). If every owned item failed, the total would be about $1,500 over.
- **Before: about $61,500** of hardware in the order rows, or $59,000 in `bom-full`'s shop route, which the issue
  quotes. **Shop time and services, about $10,500, are labor and sit outside the cap** in every figure here.
- **BYU-built** (Sterling's follow-up of 06:35 UTC, [below](#byu-built-options)): nothing on the now list changes.
  Building the glovebox, the cylinder stand and the lights later takes about $3,500-4,000 off the later list, for
  17-34 hours of BYU labor. The bench, the beam dump and the machine's sealed box stay bought. The control cabinet's
  enclosure (about $200) and an existing bench ($769) are now-list options if headroom is needed.
- **Nothing a safety review requires is cut** ([below](#kept-what-a-safety-review-requires)). The Class D stays: it's
  the room's own Amerex B570.
- **What gets it there,** in dollars (ranked by dollars per unit of risk [below](#the-cut-plan-ranked-by-dollars-saved-per-unit-of-risk)):
  - in-situ monitoring waits for after first coupons: about $9,000 (the PicoScope alone is $3,000), and the trace
    analyzer's sample pump and the exhaust O₂ transmitter another $1,500;
  - the lab already has the NFPA 484 vacuum, the Class D extinguisher and the respirators: about $4,000;
  - the two Zaber stages become a used Zaber recoater and a BYU-built screw piston: about $4,500;
  - the T3 and Ø25 beds' parts wait, and the Ø40 bed runs on FT-0's smaller gas line: about $2,500;
  - a glove bag in place of the glovebox: about $2,500;
  - a chiller in place of the chilled-water loop: about $2,500;
  - the rest (PSC's wire, a refurbished PC, the cylinder stand, the bump-test kit, eyewash and first aid, and the
    atomizer's powder storage in place of a new cabinet): about $3,500.

<!-- BEGIN summary -->
| | hardware | shop time and services (labor, outside the cap) |
|---|---:|---:|
| **Before:** the order rows as they stood (`bom-full/order-rows.csv`, PR 466's mix) | $61,381 | $10,261 |
| Before, with the Dec 17 reads (McMaster, Digi-Key, in-stock distributors) | $61,539 | |
| **Now:** bought for the first working FT-1 (Ø40 bed) | **$30,891** | |
| + shipping known but not in the prices | $421 | |
| + Utah sales tax, 7.45 %, on card and eBay buys ($7,186; ME Orders and POs are exempt) | $535 | |
| **Now, total against the $35,000 cap** | **$31,848** | |
| Headroom under the cap | $3,152 | |
| Now, if tax were charged on everything | $33,614 | |
| **Later:** deferred and upgrade rows (with when each is bought, [below](#later-what-waits-and-when)) | **$27,698** | |
| Later, only if an owned item fails its check (the Nilfisk vacuum, the Class D, the respirators, the powder cabinet) | $4,906 | |
| Later, if the glovebox, the cylinder stand and the lights are BYU-built ([below](#byu-built-options); estimates) | $23,607-24,097 | |
| **Full machine, now + later** | **$58,590** | |
<!-- END summary -->

The order list has its own re-mark in [`../shop/order-now.md`](../shop/order-now.md#under-the-35000-cap-issue-544):
**order now about $13,500, order soon about $12,000, wait about $2,500** (each row's status there), plus about
$3,000 of made pieces bought outside and build consumables that sit in its sections 5 and 5b.

## The cut plan, ranked by dollars saved per unit of risk

Risk is scored 1 to 5:

- **1:** nothing first coupons need, and easy to add later;
- **2:** needs a check, a workaround or a decision someone else makes (EHS, Facilities);
- **3:** used or new-built hardware that can cost commissioning time;
- **4-5:** not used. Anything a safety review requires is kept, whatever it costs.

Categories, as the issue asked: **defer** (buy after first coupons, from a later budget), **substitute** (cheaper, used
or BYU-built), **already in the lab**, **from PSC stock**, **drop**. Nothing is dropped outright: every cut row stays
in the BOM, marked with its phase.

<!-- BEGIN cuts -->
| rank | cut | category | saved now | risk (1-5) | saved per unit of risk | bought later, if at all |
|---:|---|---|---:|---:|---:|---|
| 1 | PicoScope 4824A digitizer (MON8, MON8b) | defer | $3,057 | 1 | $3,057 | after first coupons |
| 2 | T3 and Ø25 beds' parts; the Ø40 bed on FT-0's 27 L/min gas line | defer, substitute | $2,556 | 1 | $2,556 | with the T3 bed; with the T3 bed (its second cylinder); with the T3 and Ø25 beds (7 more); with the Ø25 set |
| 3 | Coaxial photodiode branch (MON4, MK-22) | defer | $1,916 | 1 | $1,916 | after first coupons |
| 4 | NFPA 484 vacuum (S20): the lab's Nilfisk CFM 118EXP | already in the lab | $3,190 | 2 | $1,595 | if the lab's Nilfisk fails either check, buy S20 (McMaster 5572N116, $3,189.78 read Dec 17) |
| 5 | Raking lights (MON2, MK-21) | defer | $1,440 | 1 | $1,440 | after first coupons |
| 6 | Glovebox (P1): a glove bag | substitute | $2,600 | 2 | $1,300 | next budget (if EHS or the first loads call for a glovebox) |
| 7 | Chilled-water loop (L10w): a TEYU CW-6000DN chiller | substitute | $2,273 | 2 | $1,137 | if Facilities approves the tie-in and a later budget pays for it |
| 8 | Acoustic emission (MON5) | defer | $1,015 | 1 | $1,015 | after first coupons |
| 9 | Class D extinguisher (S3): the room's Amerex B570 | already in the lab | $920 | 1 | $920 | never (unless EHS wants a second unit at the bench) |
| 10 | Zaber X-VSR20A piston (M2): the BYU-built screw piston | substitute | $2,681 | 3 | $894 | upgrade, and with the T3 bed (100 N for its two O-rings) |
| 11 | Bulk hookup wire (C6, H2b): PSC stock | from PSC stock | $893 | 1 | $893 |  |
| 12 | Layer camera and its port windows (MON1, MK-19, MK-20) | defer | $1,395 | 2 | $697 | after first coupons |
| 13 | Zaber X-LSM150B recoater (M1d): the used X-LSM150A on eBay | substitute | $1,686 | 3 | $562 | upgrade (encoder, 104 mm/s) |
| 14 | Windows PC for the RTC4 (C1): none now; the Pico 2 XY2-100 controller drives the head from the Pi (issue 549) | defer | $1,010 | 2 | $505 | only if the XY2-100 controller misses its Jan 12 bench gate: the refurbished OptiPlex 7060 (Reebelo, $414.99, read Dec 17 06:14 UTC) or CAEDM's PC at $0 with local admin and paused updates |
| 15 | Eyewash and first-aid kits (S28, S27) | defer | $461 | 1 | $461 | if EHS asks |
| 16 | Trace analyzer sample pump (G8) | defer | $791 | 2 | $396 | at commissioning, only if the box can't push the trace analyzer's sample |
| 17 | O2 monitor bump-test kit (S23) | defer | $670 | 2 | $335 | before the room O2 monitor's first scheduled bump test (within the first month) |
| 18 | Powder cabinet (S21): the atomizer's storage | already in the lab | $665 | 2 | $332 | if EHS asks for a cabinet of the machine's own |
| 19 | Extra thermocouples (MON6, C7) | defer | $289 | 1 | $289 | after first coupons |
| 20 | Exhaust percent-O2 transmitter (G6) | defer | $569 | 2 | $285 | after first coupons |
| 21 | Cylinder stand (G10b): S22's wall bracket and two wall rails | substitute | $440 | 2 | $220 | if a second cylinder or the T3 header comes |
| 22 | Respirators and P100 filters (S13, S14): the lab's | already in the lab | $131 | 1 | $131 | if an LPBF operator isn't one of the two fit-tested on the lab's masks; with S13 |
| | **all cuts** | | **$30,648** | | | |
<!-- END cuts -->

What each cut gives up:

<!-- BEGIN gives-up -->
1. **PicoScope 4824A digitizer (MON8, MON8b)** ($3,057, risk 1): No 8-channel digitizer for the photodiode, AE and thermocouple traces; the interlock drop-timing fallback borrows a department scope. The PicoScope's USB cable.
2. **T3 and Ø25 beds' parts; the Ø40 bed on FT-0's 27 L/min gas line** ($2,556, risk 1): The T3 bed's 3/8-3/4 in. plumbing: the Ø40 bed uses G3's 1/4 in. line. The second cylinder and the two-cylinder header (which EHS's Oct 8 ruling would also have to clear: no manifold without asking). One size-300 cylinder (rental and first fill) instead of two. The T3 bed's stock and hardware. The T3 plate's 8 mm lens. 8 cartridges (the Ø40 bed's 6 and 2 spares) instead of 15. The T3 hopper and carriage bracket. The 86 L/min regulator and rotameter: the Ø40 bed runs on FT-0's 27 L/min line (G1). The RMC-104's hose and adapters.
3. **Coaxial photodiode branch (MON4, MK-22)** ($1,916, risk 1): No coaxial melt-pool photodiode; leave room behind the scan head's input mirror. The coaxial branch plate and its standoffs.
4. **NFPA 484 vacuum (S20): the lab's Nilfisk CFM 118EXP** ($3,190, risk 2): Nothing if the Nilfisk passes: its nameplate must show Class II Div 1 Group E and Nilfisk must accept AlSi10Mg in writing.
5. **Raking lights (MON2, MK-21)** ($1,440, risk 1): No raking lights for layer images. The light port block's hardware.
6. **Glovebox (P1): a glove bag** ($2,600, risk 2): Powder is loaded in an argon-flushed two-hand glove bag, not a rigid glovebox; slower, single use.
7. **Chilled-water loop (L10w): a TEYU CW-6000DN chiller** ($2,273, risk 2): A TEYU CW-6000DN chiller on a dedicated 20 A circuit (Facilities' work, kept apart) puts 1.9-2.5 kW into the room, where the loop puts 0.3 kW.
8. **Acoustic emission (MON5)** ($1,015, risk 1): No acoustic emission; MK-15c keeps its AE face.
9. **Class D extinguisher (S3): the room's Amerex B570** ($920, risk 1): Nothing: the room's Amerex B570 Class D covers the bench if it is wall-mounted within 75 ft of travel (NFPA 10).
10. **Zaber X-VSR20A piston (M2): the BYU-built screw piston** ($2,681, risk 3): A BYU-built SFU1204 ball-screw piston with a closed-loop NEMA 17 (issue 435) in place of the Zaber X-VSR20A: new build, new ftctl backend, commissioning time.
11. **Bulk hookup wire (C6, H2b): PSC stock** ($893, risk 1): Nothing: 12 AWG MTW black. Nothing: 12 AWG MTW red. Nothing: 14 AWG MTW green/yellow. Nothing: 14 AWG MTW black. Nothing: 14 AWG MTW white. Nothing: 16 AWG MTW black from the PSC's spools. Nothing: 16 AWG MTW red. Nothing: 18 AWG MTW white/blue. Nothing: 18 AWG MTW blue. Nothing: 22 AWG hook-up wire in several colors.
12. **Layer camera and its port windows (MON1, MK-19, MK-20)** ($1,395, risk 2): The camera and light port windows and seals (the port places stay clear). No layer camera: spreading is judged by eye through the door after each test layer, not logged.
13. **Zaber X-LSM150B recoater (M1d): the used X-LSM150A on eBay** ($1,686, risk 3): A used Zaber X-LSM150A from eBay (issue 483's option H): no encoder (re-home on its Hall sensor every few layers), 26 mm/s top speed against the 40 mm/s the powder studies spread at, last unit, 30-day returns.
14. **Windows PC for the RTC4 (C1): none now; the Pico 2 XY2-100 controller drives the head from the Pi (issue 549)** ($1,010, risk 2): No Windows PC on hand to run the RTC4 card; borrow one for the card's one-day check inside its 30-day return window.
15. **Eyewash and first-aid kits (S28, S27)** ($461, risk 1): No self-contained eyewash at the bench (AlSi10Mg isn't a corrosive; the building's plumbed eyewash applies). The building's first-aid kits serve the room.
16. **Trace analyzer sample pump (G8)** ($791, risk 2): If the box's 5-10 mbar can't push the sample, the analyzer reads late until the pump is bought (1-5 days).
17. **O2 monitor bump-test kit (S23)** ($670, risk 2): The OX-6 runs on its factory calibration until the first test; borrow EHS's test gas if it has one.
18. **Powder cabinet (S21): the atomizer's storage** ($665, risk 2): The 1 kg bottle stays sealed in the atomizer's powder storage in CB 154; the steel cans (B0500) are still bought for spent powder.
19. **Extra thermocouples (MON6, C7)** ($289, risk 1): No extra box-air and plate-surface thermocouples (C3 still reads the bed's own). Extension cable and sockets for MON6.
20. **Exhaust percent-O2 transmitter (G6)** ($569, risk 2): No percent-range O2 reading on the exhaust; the lid opens after a timed air purge, and the room O2 monitor (S4) still guards people.
21. **Cylinder stand (G10b): S22's wall bracket and two wall rails** ($440, risk 2): The cylinder stands in S22's wall bracket and the gas panel plate goes on two wall rails, not on Justrite's stand.
22. **Respirators and P100 filters (S13, S14): the lab's** ($131, risk 1): Nothing if the operators are fit-tested on the lab's full-face P3 respirators. Nothing: the spare P3 filter set.
<!-- END gives-up -->

## Kept: what a safety review requires

- **What the laser safety officer asked for** (his email of Dec 16): an emission light, signage, and written alignment
  and maintenance procedures.
  - The emission light is S1's PATLITE LR4 stack light and its red EMISSION ON pilot light: kept.
  - The signage is S10's NOTICE sign, S25's Class 4 and "when open" labels and S11's holder for the procedures: kept.
  - The procedures are documents (issue 491), not hardware.
- **What the issue names:**
  - the interlocks: S1's safety relay, key switch, E-stop and RESET, S5's door switches and S6's thermostats, kept;
  - the Class 1 enclosure: the box (E1), its window stack (L8b), the door clamps (E6) and the beam tube, kept;
  - eyewear: S2's three pairs of OD 7+ glasses, kept;
  - the room O₂ monitor (S4), kept;
  - Class D: the room's Amerex B570 (issue 126, in CB 154 since February 2026) covers the bench if it hangs within 75 ft
    of travel (NFPA 10). S19's Met-L-X pail, non-sparking dustpan and pails are kept.
- **Also kept:** the beam dump (L9) for alignment and power checks, the FR lab coats (S15), grounding cables (S17),
  non-sparking scoop and spatula (S18), the cylinder wall bracket (S22), lockout/tagout (S26), gloves (S16, S24),
  the trace O₂ analyzer (G5) that tells the box is inert before the laser fires, and the sealed steel cans for spent
  powder (S21's cans).
- **The booth's cylinder rule** (the College of Engineering's industrial hygienist, Oct 8, issue 190): at most two argon
  or nitrogen cylinders in the inert-gas booth, not manifolded, and no dewar, or ask first. The plan rents one
  cylinder and moves the two-cylinder header (G2b) to the T3 bed's later list. If FT-1's cylinder stands in the booth,
  it counts toward the atomizer's two.
- **Deferred safety items are ones nobody has required.** The bump-test kit (S23), eyewash (S28), first-aid kits (S27)
  and the powder cabinet (S21's cabinet) were asked about (parts.csv notes, R4939's record) with no requirement on
  record. Each comes back the day EHS asks.

## Motion: a used Zaber recoater and a BYU-built screw piston

Sterling's follow-up of Dec 17 (05:51 UTC) settled this: eBay is allowed, and the `now` plan builds the piston.

- **Recoater: the used Zaber X-LSM150A** on eBay ([257294464067](https://www.ebay.com/itm/257294464067)), issue
  483's option H. $999 or best offer, $199 expedited shipping from Israel, and an import fee due at delivery (no amount
  shown; $120 assumed). The seller is a business with 4,098 feedback at 99.9 %; 30-day returns, buyer pays the return
  shipping; it's the last unit. PR 484 found its STEP envelope the same as the drawn X-LSM150B-E03, so the deck and
  brackets stand. What it gives up: no encoder (ftctl re-homes it on its Hall sensor every few layers and after any
  fault), and 26 mm/s at most against the 40 mm/s the powder studies spread at.
- **Piston: the BYU-built screw stage** from issue 435 ([`../../pareto/byu-built/checks.md`](../../pareto/byu-built/checks.md)):
  an SFU1204 C7 ball screw with BK10/BF10 supports, two MGN12H rails, a closed-loop NEMA 17 with a 1000-line encoder,
  inductive home and over-travel switches, and a magnetic linear scale (AS5311 on a 1 mm strip) for step-to-step
  checks. About $350 in parts. The Dec 17 re-read ([`reads-2026-12-17.csv`](reads-2026-12-17.csv)) found the motor
  kit, motor cable, switches, sensor cables and screw kit in stock at the Dec 14 prices (the screw kit arrives about
  Jan 7). Amazon refused the rails' re-read, so their $22.79 is Dec 14's; Sterling can confirm it at checkout.
  - Its closed-loop motor on the 4 mm lead gives about 294 N of usable thrust, 4.8 times the worst T3 load with two
    O-rings, so it also serves the T3 bed later.
  - Its encoder reads 1 µm and alarms on a lost step; C7's lead error is 0.005 µm over a 30 µm layer.
  - The pieces (base plate, nut-to-platen carrier, motor bracket, rail base) are made at BYU in January, and ftctl
    needs a step/direction backend. Both are labor.
  - Flexures are out: they give a few mm of travel, against 20 mm for the Ø40 bed and about 85 mm for T3.
- **Later:** the new X-VSR20A-E01 piston ($3,025) and the X-LSM150B-E03 recoater ($3,004), as upgrades.

## Cooling: a chiller now, the loop later, and not once-through

- **Once-through is not recommended.** Running the building's chilled water straight through the laser would save
  about $3,500, but campus chilled water is 5.5-10 °C ([`../cooling/README.md`](../cooling/README.md)), and IPG wants
  21-25 °C at the inlet, "always above dew point". Water under the dew point condenses inside the laser, and this
  laser is used, with a 30-day guarantee. Raising the water's temperature takes a heat exchanger and a pump, which is
  the loop again.
- **The chiller, about $1,000 with freight**, is the `now` choice. Cloudray lists the S&A (TEYU) CW-6000DN, 110 V
  60 Hz, at $999 (read Dec 17 06:14 UTC), but the listing says it's not in stock and to ask before buying; freight
  isn't shown, so $200 is assumed. If it can't ship by mid-January, other dealers ran about $1,500-2,500 (eBay
  snippets in `bom-full`), which still fits under the cap. It needs a dedicated 120 V 20 A circuit, which is
  Facilities' work and sits outside the cap, and it puts 1.9-2.5 kW into the room, where the loop puts 0.3 kW.
- **The chilled-water loop (L10w, about $3,500)** moves to the later list, for when Facilities approves the tie-in.

## BYU-built options

Sterling's follow-up (Dec 17, 06:35 UTC) asked for eight more items to be checked as BYU-built, like the screw piston:
the parts cost, the build hours (labor, kept out of the cap), the risk, and whether a safety review needs the bought
version. Bought prices are the BOM's. BYU-built parts were read live where a page allowed it (Waveshare, LEDSupply,
Thorlabs and Cleatech, Dec 17) and are estimated elsewhere; [`byu-built.csv`](byu-built.csv) says which. Kept
bought, by Sterling's rule: the safety relay, the interlock switches and anything certified; the laser, scan head,
lens and window; the O₂ monitors.

<!-- BEGIN byu -->
| option | BOM rows | bought | BYU-built | parts | build hours (labor, outside the cap) | risk (1-5) | does a safety review need the bought one? | verdict |
|---|---|---:|---|---:|---:|---:|---|---|
| Glovebox for powder loading | B0508 (P1) | $2,730 | static-dissipative acrylic or polycarbonate box, two 8 in. glove ports, butyl gloves, argon in and out through a check valve; O2 read by moving the trace analyzer's (G5) sample line to it | $700-1,100 | 12-24 | 2 | No. EHS hasn't asked for a glovebox. Fine aluminum powder and static don't mix (NFPA 484): use static-dissipative sheet, ground the box, and show EHS the design | **later: build it in place of the Cleatech** |
| Gas-cylinder stand | B0246 (G10b) | $522 | Unistrut frame anchored to the floor and the wall, two chain restraints a cylinder | $250-300 | 3-6 | 2 | Only if EHS accepts a shop-built restraint (BYU's cylinder rules: each cylinder chained to a rigid support). Fixturing's anchor check, which needs the 3-1/4 in. embedment, applies to it too | **later: build it if EHS accepts it** |
| Workbench: an existing lab bench | B0004 (B1) | $769 | a free bench at least 72 x 36 in. with a flat, level top, moved to the machine's place and anchored | $0 | 2-4 | 3 | Redo two checks done on the bought bench: the tilt, push and seismic anchoring (IEC 61010-1, ASCE 7; fixturing §1), and a tap test before the frame goes on | **option: only if such a bench is free; saves $769 now** |
| Workbench: a BYU frame under a bought maple top | B0004 (B1) | $769 | 80/20 or welded steel-tube frame under the same 72 x 36 x 1-3/4 in. maple top | $470-700 | 8-24 | 2 | Same as above: the anchoring checks move to the new frame | **no: saves at most $300 for 8-24 h** |
| Beam dump for the calorimetric power check | B0318 (L9) | $376 | copper cone dump, blackened (cupric oxide), with a water jacket on the chiller's dump branch, using L9's flowmeter and thermocouple tees | $140-230 | 8-14 | 3 | In effect yes. The LSO asked for written alignment and maintenance procedures, and the power check names the dump: a rated one comes with a data sheet, and a shop-built one needs his OK and a low-power test before 400 W | **keep the EKSMA; build the cone only if EKSMA can't give a ship date by Dec 22** |
| Illumination: LED, driver and filter | B0470 B0446 (MON2); B0469 (MON1) | $1,942 | two white power LEDs on stars, two LEDSupply BuckPuck 3021 constant-current drivers on the cabinet's 24 V, and a Thorlabs FGS900-A KG3 filter in front of the HQ camera, which keeps its own IR-cut filter | $153-193 | 2-4 | 1 | No | **later, with the layer camera: in place of the Thorlabs LED, driver and filter** |
| PicoScope and acoustic emission | B0451 (MON8); B0495 (MON5) | $3,808 | Waveshare ADS1256 AD/DA board on the Pi (24-bit, 30 kSPS): thermocouples, the O2 4-20 mA signals and the interlock drop timing | $35-60 | 4-8 | 1 | No. The interlock drop-timing check (tens of ms) runs fine at 30 kSPS | **optional now at about $35; the PicoScope stays on the later list for the fast signals** |
| Wall-mount box: the machine's sealed box (Class 1 enclosure and argon box) | B0093 (E1) | $694 | laser-cut and bent 304 sheet (SendCutSend), TIG-welded seams, gasketed door with hinges and quarter-turn latches | $250-400 | 10-20 | 4 | Yes, in practice. It is the Class 1 enclosure the issue keeps, and the LSO would review a shop-built one | **keep bought** |
| Wall-mount box: the control cabinet's enclosure | B0374 (C6) | $472 | 16 ga steel from SendCutSend, two bent halves riveted, a door on a piano hinge with a latch and gasket, bonded to ground | $180-300 | 6-10 | 2 | Not strictly. NFPA 79 asks for a closed, grounded enclosure, not a listed one, but a listed box answers the inspector's first question | **option: saves about $170-290 now for 6-10 h** |
| Rated safety items: flammables cabinet, Class D, NFPA 484 vacuum | B0501 (S21); B0518 (S3); B0519 (S19); B0526 (S20) | $5,259 | not BYU-built (Sterling's rule): shared where CB 154 has them | n/a | n/a | n/a | Yes: rated items are bought or shared | **already shared, except the Met-L-X pail** |

Building the glovebox, the cylinder stand and the lights later takes **$3,601-4,091 off the later list** for 17-34 hours of BYU labor, which doesn't count against the cap. Nothing on the now list changes. If the now list needs headroom (the vacuum check, say), the options are an existing bench ($769); the copper cone dump, if EKSMA can't ship ($146-236); the control cabinet's enclosure ($172-292).
<!-- END byu -->

## Later: what waits and when

<!-- BEGIN later -->
| decision | rows | cost later | when |
|---|---:|---:|---|
| L10w | 33 | $3,472 | if Facilities approves the tie-in and a later budget pays for it |
| B0176 | 1 | $3,025 | upgrade, and with the T3 bed (100 N for its two O-rings) |
| B0227 | 1 | $3,004 | upgrade (encoder, 104 mm/s) |
| MON8 | 1 | $2,999 | after first coupons |
| P1 | 1 | $2,730 | next budget (if EHS or the first loads call for a glovebox) |
| MON4 | 10 | $1,872 | after first coupons |
| MON2 | 4 | $1,428 | after first coupons |
| G3b | 11 | $1,289 | with the T3 bed |
| MON5 | 5 | $1,015 | after first coupons |
| C1 | 1 | $415 | only if the XY2-100 controller misses its Jan 12 bench gate: the refurbished OptiPlex 7060 (Reebelo, $414.99, read Dec 17 06:14 UTC) or CAEDM's PC at $0 with local admin and paused updates |
| MON1 | 7 | $819 | after first coupons |
| G8 | 1 | $791 | at commissioning, only if the box can't push the trace analyzer's sample |
| S23 | 1 | $670 | before the room O2 monitor's first scheduled bump test (within the first month) |
| MK-19 | 3 | $575 | after first coupons |
| G6 | 3 | $569 | after first coupons |
| G10b | 1 | $522 | if a second cylinder or the T3 header comes |
| G2b | 6 | $480 | with the T3 bed |
| B0247 | 1 | $200 | with the T3 bed (its second cylinder) |
| G1b | 4 | $362 | with the T3 bed |
| B0149 | 1 | $140 | with the T3 and Ø25 beds (7 more) |
| S28 | 1 | $250 | if EHS asks |
| MON6 | 4 | $236 | after first coupons |
| S27 | 2 | $211 | if EHS asks |
| F1t | 12 | $187 | with the T3 bed |
| MON1b | 2 | $176 | with the T3 bed |
| MK-28 | 5 | $59 | with the T3 bed |
| MON8b | 1 | $58 | after first coupons |
| C7 | 2 | $53 | after first coupons |
| MK-22 | 3 | $44 | after first coupons |
| G10c | 3 | $35 | with the T3 bed |
| MK-21 | 3 | $13 | after first coupons |
| MK-20 | 1 | $0 | after first coupons |
<!-- END later -->

Owned items with a check (bought only if the check fails): the Nilfisk vacuum ($3,190 if not), the Class D ($920),
the respirators and filters ($131) and the powder cabinet ($665).

## By sub-assembly

<!-- BEGIN areas -->
| sub-assembly | before | now | later |
|---|---:|---:|---:|
| Lab safety equipment | $12,386 | $3,619 | $3,861 |
| Monitoring | $11,312 | $666 | $10,647 |
| Control cabinet and wiring | $6,076 | $4,315 | $415 |
| Laser and beam path | $5,655 | $5,655 | $0 |
| Bed and piston drive | $5,563 | $2,233 | $3,187 |
| Beam dump and cooling water | $4,355 | $883 | $3,472 |
| Recoater | $3,343 | $281 | $3,063 |
| Gas panel and argon supply | $2,971 | $1,123 | $1,848 |
| Box enclosure | $2,382 | $2,382 | $0 |
| Bench and base frame | $1,711 | $1,711 | $0 |
| Gas nozzle and exhaust | $1,661 | $574 | $1,087 |
| Scan-head frame | $1,454 | $1,454 | $0 |
| Safety chain | $1,221 | $1,221 | $0 |
| Raw stock for made parts | $865 | $745 | $119 |
| Build consumables | $398 | $398 | $0 |
| XY2-100 scan controller | $187 | $187 | $0 |
| Added lines (substitutes) | $0 | $3,445 | $0 |
| **total** | **$61,539** | **$30,891** | **$27,698** |
<!-- END areas -->

## From PSC stock: the wire to pull

Sterling's follow-up (Dec 17, 05:48 UTC): the Project Support Center has spools. These rows stay in the BOM, marked
"from PSC stock", at $0:

<!-- BEGIN psc -->
| row | wire | length in the BOM | pull from PSC (with 20 % extra) |
|---|---|---:|---:|
| B0207 | Hook-up wire 16 AWG (1.3 mm2), stranded, 600 V, 105 C (UL 1015 / MTW), black (he | 10.3 m | 12.4 m |
| B0208 | Hook-up wire 16 AWG (1.3 mm2), stranded, 600 V, 105 C (UL 1015 / MTW), red (heat | 10.3 m | 12.4 m |
| B0415 | Hook-up wire 22 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), multicolor kit (cab | 10 m | 12.0 m |
| B0416 | Hook-up wire 12 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), black (cabinet wiri | 3 m | 3.6 m |
| B0417 | Hook-up wire 12 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), red (cabinet wiring | 3 m | 3.6 m |
| B0418 | Hook-up wire 14 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), black (cabinet wiri | 6 m | 7.2 m |
| B0419 | Hook-up wire 14 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), green/yellow (cabin | 4 m | 4.8 m |
| B0420 | Hook-up wire 14 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), white (cabinet wiri | 5 m | 6.0 m |
| B0421 | Hook-up wire 18 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), blue (cabinet wirin | 30 m | 36.0 m |
| B0422 | Hook-up wire 18 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), white/blue (cabinet | 20 m | 24.0 m |
<!-- END psc -->

## Prices read on Dec 17

- **McMaster**, read live on Sterling's machine (05:46-05:48 UTC, BYU network): 21 rows in
  [`mcmaster-2026-12-17.csv`](mcmaster-2026-12-17.csv). Two changed: the brass bushing B0241 ($9.00 estimated, $2.97
  read) and the CGA 022 adapter B0243 ($9.00, $7.94). The three sold by length keep their per-foot prices.
- **Digi-Key**, read live on Sterling's machine (05:55-06:00 UTC): 9 rows in
  [`digikey-2026-12-17.csv`](digikey-2026-12-17.csv). The Weidmüller SSR (B0398) is $35.79 at quantity 1, against
  $15.84 in the BOM, so eight of them cost $160 more. Two interlock parts show long leads at Digi-Key with no stock
  figure: the Omron G9SE-201 safety relay (17 weeks) and the IDEC FB3W-413Z control box (27 weeks).
- **Digi-Key's API** (Sterling's follow-up, about 06:30 UTC; Digi-Key is the data source): 11 rows, now also in
  `digikey-2026-12-17.csv`. Every price matches the BOM's.
  - **The G9SE-201 has 215 in stock.** The 17 weeks is the maker's lead, so the relay stays on the Digi-Key order at
    $275.29.
  - **The FB3W-413Z has none** (27 weeks), so it comes from RS (below) or another in-stock 4-hole 22 mm box.
  - **The Omega CN708 limit controller has only 6** (12 weeks after that): order it in the first Digi-Key batch.
  - **The Raspberry Pi HQ camera has none** (26 weeks). It's in the deferred layer-camera set, so it doesn't hold up
    FT-1; find stock or a substitute when that set is bought.
- **Second pass, through the lab Pi rig** (06:08-06:14 UTC, [`reads-2026-12-17.csv`](reads-2026-12-17.csv)):
  - **Both interlock parts are in stock away from Digi-Key** (Findchips, which lists authorized distributors' stock).
    The G9SE-201: 30 at Onlinecomponents.com / Master Electronics ($217.00), 924 at Newark ($300.36), 12 at Heilind
    ($252.00) and 17 at RS ($280.80); since Digi-Key has 215, the plan keeps it there. The FB3W-413Z: 17 at RS,
    formerly Allied ($54.61), and none at Newark, Mouser, Sager or Master; the plan buys it from RS at $54.61. The
    distributors' own pages refused the rig, so confirm the count at checkout. Every listing calls the FB3W-413Z a 4-hole box, which fits the station's four
    operators (E-stop, key switch, RESET, EMISSION lamp). `bom-full` row B0426 said 3 holes; its text now says 4.
  - **The chiller:** $999 at Cloudray (above), against the $2,000 estimate.
  - **The piston and the PC:** StepperOnline, AutomationDirect and Reebelo confirmed their prices and stock.
  - **Blocked, not retried:** eBay answered with a 403 error page (Sterling's read of the used Zaber stands), and
    Amazon answered the second page with a notice that access by an unauthorized AI agent violates its Conditions of
    Use, so this pass read no more Amazon pages. Newark, RS and Onlinecomponents.com returned 403.
- **"Re-read pending":** a row from a vendor that blocks the runner (McMaster, Digi-Key, Mouser, Galco, Newark,
  Phoenix Contact, Wolf Automation) that none of these reads covered keeps its earlier price, and says so in
  `out/plan-rows.csv`, `parts.csv` and `bom-full.csv`. After the reads above, only one `now` row is left: Phoenix
  Contact's UM 72 module carrier (B0373, $20). Once PR 546 is merged, runs can read Digi-Key's API themselves;
  Mouser's key comes next.
- **Tax:** BYU's Utah sales-tax exemption covers ME Orders and purchase orders. Card and eBay buys are taxed here at
  Provo's 7.45 % (eBay collects Utah's tax); the summary also shows the total if tax were charged on everything.
- **Shipping:** counted where a page showed it (the laser's freight at the high end of OCO's $300-600, the scan head,
  the O₂ analyzer, the used Zaber; the RTC4 card's is free since Dec 17), plus $30 estimated for the XY2-100
  controller's four small orders. Elsewhere the listing's price stands.

## Files

| file | what |
|---|---|
| [`budget.py`](budget.py) | the plan: reads the order rows, applies the decisions and the added lines, writes `out/`, the tables here and the cap section of [`../shop/order-now.md`](../shop/order-now.md); `--check` exits 1 over $35,000; `--mark` writes the `phase`, `phase_when`, `phase_note` and `price_status` columns into `parts.csv` and `bom-full.csv` (rerun it after `bom_full.py` and `orders.py`) |
| [`decisions.csv`](decisions.csv) | one row a decision: key, action (later, lab, psc, qty, sub), category, risk, when it's bought later, what it gives up, evidence |
| [`adds.csv`](adds.csv) | the 21 lines bought now in place of cut ones, with vendor, part number, price basis, read time and returns |
| [`mcmaster-2026-12-17.csv`](mcmaster-2026-12-17.csv), [`digikey-2026-12-17.csv`](digikey-2026-12-17.csv) | the Dec 17 live reads from Sterling's machine, and Digi-Key's API reads from his follow-up (Digi-Key is the data source) |
| [`byu-built.csv`](byu-built.csv) | the BYU-built options (Sterling's follow-up of 06:35 UTC): bought price, BYU-built parts and their basis, build hours, risk, whether a safety review needs the bought one, verdict |
| [`reads-2026-12-17.csv`](reads-2026-12-17.csv) | this run's second pass through the lab Pi rig: in-stock distributors, the chiller, the piston parts, and the pages that refused |
| [`out/plan-rows.csv`](out/plan-rows.csv) | every order row and added line with its phase (now, later, dropped), source, cost now and later, and price status |
| [`out/cuts.csv`](out/cuts.csv) | every decision with dollars saved, risk and dollars per unit of risk |
| [`out/later.csv`](out/later.csv) | what waits, with when |
| [`out/order-now-cap.csv`](out/order-now-cap.csv) | each row of the order list with its status under the cap |
| [`out/summary.json`](out/summary.json) | the totals |

The cap is also checked in [`../bom-full/check.py`](../bom-full/check.py), which fails if the `now` total is over
$35,000 and reports the `later` total and shop time and services apart.
