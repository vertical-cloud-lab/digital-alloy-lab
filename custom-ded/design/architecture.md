# CuDED-1: architecture, BOM, and power, cooling and gas budgets for the lab's copper DED

Issue 469, 2026-12-16, design worker of the copper DED study. The question is what the lab's own blown-powder laser
DED for the Cu-Ni-Al-Fe-Mn naval alloys (CuNi 90/10, CuNi 70/30, NAB) should be, what it costs, and whether CB 154 can
power and cool it. **Nothing here has been bought, built, quoted by a person, or reviewed by BYU's LSO, EHS or
Facilities.** Every number has a source link, comes from a script in this folder, or is labeled an estimate. Prices
over $1,000 are rounded to the nearest $500 in the text; [`bom.csv`](bom.csv) keeps exact prices with their URLs and
read times.

| File | What it is |
|---|---|
| [`architecture.md`](architecture.md) | this file |
| [`bom.csv`](bom.csv), [`bom.py`](bom.py) → [`out/bom-totals.md`](out/bom-totals.md) | 75-line BOM with low / expected / high per line; the script writes the CSV and the totals |
| [`used-market.csv`](used-market.csv) | 40 used and marketplace listings for the big items, with dates |
| [`power_budget.py`](power_budget.py) → [`out/power-budget.md`](out/power-budget.md) | wall power of every load; which laser fits which CB 154 power scenario |
| [`cooling.md`](cooling.md), [`cooling.py`](cooling.py) → [`out/cooling-sizing.md`](out/cooling-sizing.md) | heat loads, heat exchanger, flows, approach on building chilled water |
| [`gas_budget.py`](gas_budget.py) → [`out/gas-budget.md`](out/gas-budget.md) | purge times to 500 and 100 ppm, process flow, cylinders |
| [`parts-for-cad.md`](parts-for-cad.md) | bought parts' outlines and the layout rules for the CAD worker (`custom-ded/cad/`) |

## Answer first

- **Configuration: CuDED-1, a 1 kW, 1,080 nm CW fiber laser with a QBH output, a water-cooled coaxial 4-jet powder
  head, two disc powder feeders on argon (room for four, plus a lab-built small-lot feeder for the atomizer's 0.5 kg
  lots), a 300 x 300 mm XY ball-screw table that moves the bed and a 200 mm Z that moves the head from outside the
  chamber, all inside a steel Class 1 enclosure that is also a 0.38 m3 argon flow-purged chamber.** A 400 °C substrate
  heater, a ppm O2 analyzer, a room O2 monitor and LinuxCNC on a Mesa 7I96S run it. Cooling is CB 154's building
  chilled water through a 60-plate brazed-plate exchanger into a closed loop at 25 °C: no chiller.
- **Cost (BOM, first month of gas, powder and substrates included, 10 % contingency): about $26,000 low, $53,000
  expected, $171,500 high**, or $28,000 / $58,500 / $184,500 with Facilities' work (chilled-water tie-in, a circuit,
  the exhaust duct). The expected machine costs less than the desktop LPBF's Pareto pick ($75,500 all-in) and falls inside its FT-1
  range ($48,500-78,000), and a quarter or less of a commercial compact DED ($200-400k, PR 245 survey,
  `equipment/printer-survey/ded-options.md`). Low and high bound each line independently: high is a Western head, a
  new protected laser, Powder Motion Labs feeders and Zaber stages together. **54 of 75 lines are estimates** in `bom.csv` (34 after the price audit in
  [`audit/`](audit/README.md)): the shared web-search budget was spent before this run started, Made-in-China, Alibaba and most shop sites blocked the
  runner, and McMaster-Carr showed a bot check through the lab Pi. The three largest expected lines are a laser read
  live and two estimates (the head and the feeders); see section 11.
- **Power decides the laser, and CB 154 has no circuit for a 1 kW DED today** ([`out/power-budget.md`](out/power-budget.md)):
  - (a) the existing two-pole 20 A outlet 1PA-3,5 at 208 V carries **no** 1 kW, 750 W or even 500 W laser with the
    rest of the machine (16 A continuous = 3.3 kVA; the machine without its laser is 3.0 kW at most). With the heater
    held at its 485 W hold power while lasing, it carries a **300-400 W** laser: too little for these alloys.
  - (b) a new circuit: a **208 V 40 A two-pole circuit (b')** carries a **1 kW** laser with everything at full
    power (1.05 kW strict, 1.35 kW with heater management); a 208 V 30 A two-pole circuit (b) only 850 W-1 kW
    managed; a 208Y/120 V three-phase 30 A circuit (b'') 1.2 kW.
  - (c) a panel on the atomizer's 30 kVA transformer (400Y/231 V) with the atomizer at full power leaves ~11 A per
    phase: an **800 W** laser at most (950 W at IPG-class efficiency). Interlocked so the DED and the atomizer never
    run together, the same panel carries **2.5 kW**; a 45 kVA transformer, about 1.9 kW with both running (the 80 % rule, as in (c')).
  - **The laser's wall draw, not its rating, is what has to fit**: about 1.0 kW of laser draw on (a), 2.4 kW on (c),
    2.6 kW on (b), 3.7 kW on (b''), 4.15 kW on (b') and 7.3-7.6 kW on (c') and (c''), with the heater managed. So
    **a 1 kW laser (3.0 kW at most for JPT's; about 2.5 kW for IPG's, estimate) fits (b'), (b''), (c') and the 45 kVA
    case, and (b) only at IPG-class efficiency. None of the 750-800 W data sheets read today fits (b) or (c)**: they
    draw 2.8 kW (JPT, air-cooled) and 3.75 kW (Raycus's older single-mode series); an efficient 750-800 W laser
    drawing under 2.4 kW would fit (c). **1.5 kW fits (c') and the 45 kVA case, and (b') only as JPT's 4.0 kW
    air-cooled model with the heater managed.** The 1.5 kW lasers cost no more than the 1 kW ones (a new Raycus 1.5 kW
    module is about $3,000 on eBay against about $4,000 for the 1 kW), so the circuit sets the choice, not the price.
- **Cooling** ([`cooling.md`](cooling.md)): 2.5 kW to water while depositing, 4.25 kW design, 4.75 kW during a
  power check. A 60-plate exchanger holds 25 °C on **3.8 L/min of 7 °C building water** at the design duty (9.3 L/min
  if the exchanger does half as well), 2.0 L/min typical, **18 K approach**; the building return is about 23 °C. A
  typical build takes 13 % of the atomizer's chilled-water flow.
- **Gas** ([`out/gas-budget.md`](out/gas-budget.md)): from air to **500 ppm O2 in 19 min and to 100 ppm in 24 min at
  100 L/min** (well-mixed, conservative; 2.4 std m3); 25 L/min while depositing; **one size-300 cylinder per
  four-hour build day, about 10 a month**, or one 180 L liquid cylinder a month if EHS allows it.
- **Where this changes the provisional architecture**: (1) the Z drive sits on the chamber roof and the head passes
  through a fabric bellows, which keeps the fiber, QBH, hoses and Z screw out of the argon and powder and lets the
  chamber be 600 mm tall (0.38 m3) instead of about 1 m; (2) the 1 kW laser needs a new circuit or a panel on the
  atomizer's transformer, so the power decision goes to the PI first (section 9); (3) the heater is power-managed
  (held at 485 W while lasing); (4) the cooling uses 60 plates, not the LPBF's 40, and gives the QBH its own DI-water
  branch under 2 bar; (5) a Raycus laser (230 V ±10 %) on a 208 V circuit gets a buck-boost transformer, or the lab
  buys a 200-240 V laser (IPG, nLIGHT); (6) the feeders are two bought disc feeders plus one lab-built small-lot
  feeder, because no bought feeder publishes its minimum charge.

## 1. The machine at a glance

```
            +-------------------- hood (bolt-on) ---------------------+
            |   Z module (200 mm) on the roof   QBH + collimator      |   fiber to the laser
            |   head arm ------------------------[head]               |
            +============== roof plate ======== bellows ==============+  <- Ar outlet (top right) -> HEPA -> building exhaust
            |                                    |nozzle              |
  door with |   inert chamber 850 x 750 x 600    v                    |
  window,   |        [substrate on 400 C heater]                      |
  2 glove   |        [XY ball-screw cross table, 300 x 300]           |
  ports     |  <- Ar diffuser (low, back wall)                        |
            +============== floor plate (Z = 850 mm) ==================+
            | lower bay: laser (19 in. rack box) | cabinet: PC, Mesa,  |
            | gas panel, O2 analyzer             | drives, safety      |
            | cooling skid on a drip tray        | relays, contactors  |
            +---------------------------------------------------------+
              1000 W x 850 D x 1600 H frame (2000 mm with the hood)
```

Dimensions, bought-part outlines and mounting are in [`parts-for-cad.md`](parts-for-cad.md) (shared with the CAD
worker as `/tmp/notes/parts-for-cad.md`).

## 2. Laser source

**Pick: a 1 kW multimode CW fiber laser, 1,080 nm, QBH, 50 µm core, water-cooled, single phase 200-240 V.**
Expected: Raycus RFL-C1000, new, about $4,000 + $400 delivery from China (eBay, read 2026-12-16 21:24 UTC), plus an
estimated 25 % duty allowance and a 208 → 230 V buck-boost transformer.

| Class | Model (source) | Max wall draw | Cooling | Price seen today |
|---|---|---|---|---|
| 750-800 W | JPT YDFLC-800-L-A ([JPT](https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-air-cooled-800-2000w)) | 2.8 kW | air | no listing read |
| 750 W | Raycus RFL-C750, older single-mode series ([guide](https://lenlasers.ru/upload/iblock/044/100W_750W-CW-fiber-laser-User-Guide.pdf)) | 3.75 kW | water, >3.0 kW, 8 L/min | no listing read |
| 1 kW | JPT YDFLC-1000-L2-W ([JPT](https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-rack-500-6000w)) | 3.0 kW | water | no listing read |
| 1 kW | MAX MFSC-1000, new | not read (MAX's site refused the runner) | water | about $3,000 + $200 ([eBay](https://www.ebay.com/itm/365806241736)) |
| 1 kW | Raycus RFL-C1000, new | not read; family sheet 230 V ±10 % | water | about $4,000 + $400 ([eBay](https://www.ebay.com/itm/365783905821)) |
| 1 kW | IPG YLR-1000-MM-WC, used ([IPG sheet](https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf): 200-240 V, under 50 kg) | about 2.5 kW (estimate from IPG's ">40 %") | water | about $5,500 + $500 to $9,500 ([`used-market.csv`](used-market.csv)) |
| 1-1.5 kW | nLIGHT AFX-1000/1500, new ([sheet](https://www.nlight.net/s/nLIGHT_AFX_Series_Product_Sheet.pdf)) | not stated | water | quote only |
| 1.5 kW | JPT YDFLC-1500-L-A (JPT, air) | 4.0 kW | air | no listing read |
| 1.5 kW | Raycus 1.5 kW single module, new | Raycus RFL-C020H: "<5,400 W" ([Raycus](https://en.raycuslaser.com/view/2057.html)) | water | about $3,000 ([eBay](https://www.ebay.com/itm/205870524010)); Cloudray (US) about $4,500 |

- **Why 1 kW.** PR 245's survey puts sound NAB at 0.6-1.2 kW (wire) and calls dense CuNi/NAB at 500 W or less
  plausible but unpublished; the lab's outside machines are a 500 W MX-Lab (treated as power-capped) and a 1 kW
  FormAlloy X2. 1 kW matches the X2, so recipes transfer, and it is the most the realistic CB 154 circuits carry.
  Pure Cu (IR at 2 kW or more, or blue) is out of scope for this machine.
- **Back reflection.** Copper alloys reflect much of 1,070 nm light back up the beam path; the LPBF's back-reflection
  study (#451) found the documented laser damage cases are copper LPBF and copper or brass welding. **Only nLIGHT's
  AFX sheet claims hardware back-reflection protection** ("allows processing of even the most reflective metals with no
  build interruptions or damage to the laser"); IPG's claim is generic; Raycus, JPT, RECI and BWT pages claim nothing
  (research helper, 2026-12-16). The premium could not be measured (quote only). Mitigations that cost nothing: a
  defocused 1-2 mm spot (the pool is not imaged onto the fiber core as it would be at focus), bead-blasted substrates
  (as the LPBF chose), no dwell with the beam on, and a return-light photodiode on the QBH branch later. **Ask nLIGHT,
  IPG and Raycus for a quote and a written returned-power limit** before buying; until then the BOM's high case is
  the protected laser (estimate $20,000).
- **Voltage.** Raycus's guide asks for 230 VAC ±10 % (207-253 V). CB 154's panel 1PA is most likely 208Y/120 V, so a
  Raycus on a 208 V circuit sits 0.5 % above its floor: add a 1.5 kVA buck-boost (BOM C08) or put it on the atomizer
  transformer's 231 V. IPG and nLIGHT take 200-240 V.
- **Rejected:** a handheld 1.5 kW laser welder as a cheap laser-plus-chiller (about $3,000-3,500 new in the US): Raycus
  welder modules use an IQB connector and a 25 µm core, not QBH (research helper, Raycus pages), its chiller is the
  chiller CB 154 doesn't want, and its nameplate needs a bigger circuit. Air-cooled lasers: no water for the laser,
  but 1.6-2.0 kW into the containment enclosure (`out/power-budget.md` §4); kept as the fallback if Facilities refuses
  the tie-in. Used IPG units are good value at 200-240 V but come from overseas without warranty.

## 3. Head and nozzle

**Pick: a Chinese coaxial powder cladding head with a QBH receiver, collimator f = 100 mm, focus f = 200-300 mm, a
protective-window drawer, a water-cooled 4-jet copper nozzle, 12-16 mm stand-off, about 4 kg** (estimate $4,500; no
price could be read). Western heads (Precitec VarioCladder YC52: up to 6 kW, 12-14 mm working distance, powder focus 1-3
mm; Laser Mechanisms FiberWELD: up to 12 kW, QBH, about 4 kg; Fraunhofer ILT COAX nozzles) are quote only; the BOM's
high case uses $30,000 (estimate).

- Spot: 1-2 mm at the work plane by defocus, from a 50 µm core with f 100/200 optics (2 x magnification gives a
  100 µm focus; the head runs out of focus). At 1 kW that is 300-1,300 W/mm2 (estimate), the range the PR 245
  survey's IR NAB and CuNi work used.
- Four discrete jets over an annular nozzle: easier to clean between alloys, and the powder focus can be matched to a
  1-2 mm spot; annular nozzles give a finer powder focus but trap powder of the previous alloy.
- The nozzle is the part copper alloys load hardest (cooling.md §2): spares are in the BOM (H02), and the nozzle branch
  has its own flow switch.

## 4. Powder feeding

**Pick: two disc feeders with 0.5-1 L hoppers on argon carrier (estimate $2,500 each), a 1-to-4 splitter with a Y
mixer before the nozzle, and one lab-built small-lot feeder (5 kg load cell, NAU7802, NEMA 17, 150 mL hopper,
about $450 of parts) for the atomizer's lots.**

- **The 0.5 kg lot sets the design.** CuNi and NAB powder packs at about 4.2-4.5 g/cm3 apparent density (PR 245
  survey's vendor questions), so 0.5 kg is only 110-120 mL. A 1 L disc-feeder hopper can hold it, but no maker
  publishes the heel (powder that stays behind); the survey ranks this the top question for vendors. The lab-built
  feeder weighs the hopper continuously, so the feed rate is measured, not inferred, and the heel is known.
- **Expandable to four:** the splitter has four inlets, the gas panel has room for two more carrier MFCs, and the I/O
  list keeps two spare feeder channels.
- **Rejected or deferred:** Powder Motion Labs X3E (200/500 mL hopper, 0.01-15 g/min, 24 VDC) is the best bought
  match for small lots but quote only (BOM high case, estimate $12,000 each); the X3W (0.5-30 g/min) likewise. A used
  Sulzer Metco 9MP (about $8,500, eBay) is a thermal-spray feeder with a large hopper.

## 5. Motion

**Pick: a cross table of two 300 mm ball-screw modules (bed moves in X and Y) and a 200 mm ball-screw Z on the chamber
roof that moves the head, all on NEMA 23 closed-loop steppers (Z with a 24 V brake).**

- DED needs 5-20 mm/s and ±0.05 mm, which ball-screw modules give (estimate). The bed carries about 25 kg (heater
  stack, substrate, part, upper module): modules of the FUYU FSL120 class, not light 3D-printer stages.
- **Head fixed in X and Y**: the fiber, four powder hoses, three water lines and the gas line only move 200 mm in Z,
  inside the bellows. A gantry that moves the head in XY would flex all of them inside the chamber.
- **Z outside the chamber**: the head's QBH and fiber bend need about 400 mm above the nozzle; inside the chamber that
  would make it about 1 m tall (0.6 m3). On the roof, the screw also stays out of the powder.
- **Rejected:** the lab's UR12e arms on MiR250 bases (12 kg payload, 1300 mm reach): a robot cell needs a much larger
  Class 1 enclosure and inert volume; a later option for large parts with local shielding, not for alloy screening.
  Zaber LRQ XY stages (from about $6,500 list at short travel) are the high case.

## 6. Chamber, enclosure and gas

**Pick: a welded 40 x 40 mm steel frame with 2-3 mm steel skins, an inert chamber 850 x 750 x 600 mm inside (0.38 m3;
0.37 m3 of gas with the bellows and parts), a side-hinged front door with a laser-safety window that must be rated OD 8+ at 1,080 nm (the listed P5P21 is rated OD 8+ only to 1,075 nm; confirm or replace) and two
optional 8 in. glove ports, an argon diffuser low on the back wall and the outlet high on the right wall through a
HEPA housing to the building exhaust, and an overpressure relief at 10-20 mbar.**

- **Class 1 in operation:** the beam is enclosed from the laser to the part: fiber, QBH, head, then the steel chamber
  (the beam can only point down). Interlocked door, key switch, e-stops (section 10). The LSO must review it.
- **Gas budget** (`gas_budget.py`, well-mixed purge, conservative):

  | Target O2 | Volume changes | 50 L/min | 100 L/min | 200 L/min | Argon per purge |
  |---|---|---|---|---|---|
  | 500 ppm | 6.05 | 38 min | 19 min | 10 min | 1.9 std m3 |
  | 100 ppm | 7.70 | 49 min | 24 min | 12 min | 2.4 std m3 |

  While depositing, 25 L/min (two carriers at 4, center gas 10, chamber sweep 7; estimates). Holding 100 ppm then
  allows at most 12 mL/min of air in-leak (500 ppm: 60 mL/min), so the chamber runs a few pascals above the room (at least +3 Pa at the top, [`../sim/stream-gas/`](../sim/stream-gas/README.md)) and gets
  a pressure-decay check before each purge. **A four-hour build day takes 8.4 std m3, one size-300 cylinder; a month
  of 10 build days about 10 cylinders**, or one 180 L liquid cylinder (141 std m3) if EHS allows it in CB 154.
- **Process gas targets (estimates for commissioning):** CuNi 90/10 and 70/30 under 500 ppm O2; NAB (9-11 % Al)
  under 100 ppm, since Al oxide films hurt layer bonding. The ppm analyzer gates the laser in software (section 10).
- **Room safety:** the exhaust must be ducted; argon released into the 37 m3 containment enclosure is the hazard the
  LPBF's safety gate found (one size-300 cylinder released leaves 16.1 % O2). A room O2 monitor at 19.5 % closes the
  argon supply.
- **Rejected:** a commercial glovebox as the chamber (used 4-port inert boxes $4,500-29,500, [`used-market.csv`](used-market.csv)):
  too small for a 300 x 300 mm table with the head and not a laser enclosure; a vacuum-purged chamber (faster and to
  under 10 ppm, but a vacuum-rated chamber and pump cost more and the alloys don't need it).

## 7. Substrate heater

**Pick: a 200 x 200 x 25 mm steel plate with six 250 W cartridge heaters (1.5 kW), calcium-silicate insulation and a
water-cooled base plate, run by a PID with an SSR and an independent over-temperature thermocouple.**
[`power_budget.py`](power_budget.py)'s model: holding 400 °C takes 485 W (radiation 302, convection 135, conduction
48); warm-up from 25 °C takes about 25 min. **The controller holds the heater at hold power while the laser is on**,
which is what lets a 1 kW laser fit a 40 A circuit with margin.

## 8. Cooling (summary of [`cooling.md`](cooling.md))

| | Value |
|---|---|
| Heat to water | 2.45 kW typical, 4.25 kW design, 4.75 kW power check |
| Exchanger | brazed plate, B3-12A size, 60 plates |
| Building water (7 °C) | 2.0 L/min typical, 3.8 L/min design (9.3 if the exchanger does half as well) |
| Building return | about 23 °C at design |
| Approach (loop supply − building supply) | 18 K at 7 °C supply |
| Loop | 25 °C, 15.3 L/min + 3 L/min for the meter; QBH branch under 2 bar, DI water |
| Warmest building supply that still holds 25 °C (draw capped at 8 L/min) | 14.6 °C |
| Cost | about $4,000 of parts + the Facilities tie-in |

## 9. Power: what to ask the PI and Facilities

| Scenario | Limit | Laser wall draw that fits (strict / heater managed) | Largest laser, managed (JPT-class 3.0 W per W; IPG-class 2.5) | CuDED-1 at 1 kW? |
|---|---|---|---|---|
| (a) existing two-pole 20 A at 208 V (1PA-3,5, if free) | 16 A | 0.1 / 1.0 kW | 300 W (400 W) | no |
| (a') the same at 230-240 V | 16 A | 0.45 / 1.35 kW | 450 W (500 W) | no |
| (b) new 208 V 30 A two-pole | 24 A | 1.7 / 2.6 kW | 850 W (1,000 W) | only an IPG-class laser, heater managed |
| (b') new 208 V 40 A two-pole | 32 A | 3.25 / 4.15 kW | 1,350 W (1,650 W) | **yes**, even with every load at full power |
| (b'') new 208Y/120 V three-phase 30 A | 24 A per line | 3.7 / 3.7 kW | 1,200 W (1,450 W) | yes |
| (c) panel on the atomizer's 30 kVA transformer, atomizer running | 11 A per phase at 231 V | 2.4 / 2.4 kW | 800 W (950 W) | no |
| (c') same, DED and atomizer interlocked never to run together | 34.6 A per phase | 7.6 / 7.6 kW | 2,500 W (3,000 W) | yes; 1.5 kW too |
| (c'') 45 kVA transformer (the maker's recommendation), both running | 33 A per phase | 7.25 / 7.25 kW | 2,400 W (2,900 W) | yes |

Loads (max / typical): laser 2.5-5.4 kW by model; heater 1.5 kW / 485 W; motion 400 / 120 W; two feeders 240 / 60 W;
controls 200 / 120 W; cooling pump 400 / 300 W; HEPA extractor 250 W. Everything but the laser: 3.0 kW max, 1.3 kW
typical. Continuous loads use 80 % of the breaker (NEC 210.19/210.20); "managed" counts the heater at its hold power
plus 15 % while the laser is on (an energy-management system, NEC 750.30). Facilities would have to confirm breaker
space in panel 1PA, the size of 1PA-3,5's breaker (not on sheet E1.0), and whether a panel may go on the transformer's
secondary. **Decision for the PI: a new 208 V 40 A circuit (BOM F02, estimate $1,000-8,000 with the transformer
option), or the atomizer-transformer panel with a "not both at once" interlock, or start at 750-800 W on the
transformer with the atomizer free to run.**

## 10. Controls, I/O list and interlock chain

LinuxCNC on an x86 mini PC with a Mesa 7I96S (5 step/dir channels, 11 isolated inputs, 6 outputs, one isolated
0-10 V output for laser power) and a smart-serial I/O card for the rest. The Auber PID runs the heater on its own;
the cooling PID runs the building valve on its own; both report alarms by contact.

- **Why LinuxCNC over a Duet 3:** the permissives below (O2, flows, feeder weight loss, dew point) are a few lines of
  HAL logic in LinuxCNC, and the Mesa card's isolated analog output gives the laser its 0-10 V command directly. A
  Duet 3 (the 6XD board drives external closed-loop drivers; RepRapFirmware has a laser mode) would need the
  permissives as firmware macros and a PWM-to-0-10 V stage for the laser. It stays the fallback if no one in the lab
  wants to run LinuxCNC; the hardware interlock chain below is the same either way.

**Outputs**

| Signal | To | Type |
|---|---|---|
| X, Y, Z step/dir; Z brake release | drives | 3 x step/dir, 1 digital |
| Laser power command | laser DB25 analog in | 0-10 V (7I96S isolated output) |
| Laser emission enable / modulation; guide laser on | laser DB25 | digital |
| Feeder 1-2 speed (3-4 spare) | feeders | PWM → 0-10 V, or step/dir for the lab-built feeder |
| Carrier MFC 1-2 and shield MFC set points | MFCs | PWM → 0-10 V |
| Argon main, purge, carrier, shield solenoids | gas panel | 4 digital (24 V) |
| Heater enable (PID run contact) | heater PID | digital |
| Extractor on; stack light; "laser in use" sign | room and machine | 3 digital |

**Inputs**

| Signal | From | Type |
|---|---|---|
| X, Y, Z home and limits | switches | 6 digital |
| Door closed, key on, e-stop OK, safety relays 1-2 status | aux contacts | 5 digital |
| Laser ready, laser fault, emission on | laser DB25 | 3 digital |
| Cooling OK (K5) and each flow switch, level, leak | cooling skid | 6 digital |
| Chamber O2 (ppm) and its two alarm relays (below 500 ppm, below set point) | O2 analyzer | 4-20 mA or Modbus + 2 digital |
| Chamber overpressure OK (differential switch set at a few Pa; the 25 L/min flow holds only +5 to +80 Pa, [`../sim/stream-gas/`](../sim/stream-gas/README.md)) | pressure switch | digital |
| Argon supply pressure OK | manifold switch | digital |
| Room O2 alarm | room monitor relay | digital |
| Heater at temperature; heater over-temperature trip | PIDs | 2 digital |
| Feeder alarms; lab-built feeder weight | feeders | 2 digital + serial |
| Dew point (room temperature and humidity) | SHT45 | I2C via the PC |

**Interlock chain (hardware)**

1. **Laser chain, safety relay 1 (Omron G9SE-201, two channels):** e-stop 1 and 2 → door switch A (channel 1) and
   door switch B (channel 2) → laser key switch → cooling relay K5 (two NO contacts, one per channel: flow switches,
   level, high/low temperature, leak) → room O2 relay (through a force-guided interposing relay). Outputs: the laser's
   hardware interlock input (and the QBH interlock loop) and the laser's mains contactor. Any break stops emission in
   hardware; reset is manual.
2. **Motion chain, safety relay 2:** e-stops → the 48 V drive supply contactor; the Z brake engages when power drops.
3. **Software permissives (LinuxCNC HAL, not safety-rated), all needed before emission:** chamber O2 below the alloy's
   set point for 60 s (500 ppm CuNi, 100 ppm NAB), chamber overpressure OK, argon supply OK, carrier and shield flows
   within ±10 % of set point, feeders running and the lab-built feeder's weight loss within ±10 %, heater at
   temperature, laser ready and no fault, dew point more than 2 K below the loop supply. Losing one during a build
   is a controlled stop: laser to 0 V and disabled, feeders off after 2 s, gas left flowing.
4. **With the door open** only the guide laser and hold-to-run jogging at low speed are allowed.

## 11. Cost

Generated by `bom.py`; amounts over $1,000 are rounded to the nearest $500 here, and the exact sums are in
[`out/bom-totals.md`](out/bom-totals.md).

<!-- BEGIN bom-totals -->
| Subsystem | Low | Expected | High |
|---|---|---|---|
| Laser (source, duty allowance, power meter, windows) | $3,500 | $9,500 | $28,000 |
| Head and powder | $4,500 | $10,500 | $57,000 |
| Motion | $1,000 | $2,000 | $13,000 |
| Controls | $1,500 | $2,500 | $5,000 |
| Safety | $2,000 | $4,500 | $9,000 |
| Return monitor | $393 | $551 | $2,000 |
| Enclosure (made: material and outside work) | $2,500 | $5,500 | $13,500 |
| Heater | $362 | $480 | $1,500 |
| Gas | $2,000 | $5,000 | $16,000 |
| Cooling | $3,000 | $4,000 | $5,000 |
| First month (argon, powders, substrates) | $3,000 | $4,500 | $8,000 |
| **Machine, first month included** | **$24,000** | **$49,000** | **$158,000** |
| **With 10 % contingency** | **$26,500** | **$54,000** | **$174,000** |
| Facility work (apart) | $2,000 | $5,000 | $13,000 |
| **With contingency and facility work** | **$28,500** | **$59,000** | **$187,000** |
<!-- END bom-totals -->

Largest expected lines: two disc feeders ($5,000, estimate), the head ($4,500, estimate), the laser (about $4,500 delivered,
eBay listing read 21:24 UTC), the power meter ($3,500, estimate), the new circuit ($2,500, estimate, facility). Labor
(the BYU shop and students) is not costed; the frame, chamber, Z tower and heater plate are made at BYU from the
material lines.

## 12. Not done, or uncertain

- **54 of 75 BOM lines are estimates** (34 after the price audit in [`audit/`](audit/README.md)), including the head, the feeders, the power meter, the motion modules and the
  MFCs: the web-search budget was spent before the run, Made-in-China, Alibaba, StepperOnline, Duda Diesel and others
  refused the runner, eBay began returning error pages after nine searches through the lab Pi (and a 403 on its
  home page when retried at 21:55 UTC), and McMaster-Carr showed a bot check (one screenshot each, no retry).
  Re-read them with `bom.py`'s URLs or new searches.
- **Not in the BOM yet** (added 2026-12-17 at integration; all estimates). Together these are about $6,000-8,000:
  - the return-light photodiode with filter, amplifier and interlock wiring that the safety study asks for:
    $500-1,500 (`../safety/controls-cost.csv`, LZ-08);
  - a 3-6° tilt mount for the head: about $100-300, made at BYU;
  - for the rack variant (`../cad/README.md`, section 8), a 24U cabinet with shelves, rack cases for the controls,
    and 3 m runs of water hose and cable: about $1,500-2,000;
  - freight, and about $4,000 of duty on the Chinese parts (`audit/README.md`).
- **No maker gave a returned-power limit**; only nLIGHT claims hardware protection. Ask before buying.
- **The 1 kW Raycus's own data sheet was not read** (its Chinese site timed out); the power budget uses JPT's 1 kW
  draw (3.0 kW) and the Raycus 750 W guide's water rules.
- **Facility facts are assumptions:** the breaker on 1PA-3,5, panel 1PA's voltage and spare space, the atomizer's
  real draw (~22 kVA), the chilled-water supply temperature and spare flow, door sizes.
- **Nozzle heat load** (400 W design) is an estimate; measure it in the first week.
- **Gas numbers** assume a well-mixed purge and a tight chamber; check with the O2 analyzer and a pressure-decay test.
- Not done here: CAD (the CAD worker, `custom-ded/cad/`), melt-pool and powder-stream models, the safety review.

## How to re-run

```bash
python custom-ded/design/power_budget.py   # < 1 s, standard library -> out/power-budget.{md,csv,json}
python custom-ded/design/cooling.py        # < 1 s -> out/cooling-sizing.{md,json}
python custom-ded/design/gas_budget.py     # < 1 s -> out/gas-budget.{md,json}
python custom-ded/design/bom.py            # < 1 s -> bom.csv, out/bom-totals.md
```
