# Copper DED: the options by subsystem

For [issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469), 2026-12-16. These are the
per-subsystem option tables behind the copper DED fast track and its Pareto study
([`../fast-track/README.md`](../fast-track/README.md)), one table per subsystem, like the children of
[PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)'s LPBF study (issues 386-394). Nothing here
has been bought, built, quoted by a person, or reviewed by the LSO, EHS or the Fire Marshal.

- [`options.csv`](options.csv) is a copy of [`../fast-track/options.csv`](../fast-track/options.csv), written by
  [`../fast-track/inputs.py`](../fast-track/inputs.py). Every row has its source URL (or the other worker's file it
  came from), its read time and a `status` saying which numbers are listings and which are estimates.
- The tables between the `BEGIN`/`END` markers are written by [`../fast-track/pareto.py`](../fast-track/pareto.py)
  from its last run. The notes above each table are written by hand and say which options win and why.

How to read the tables:

- **Cost** is the option's own line, expected (low-high). Prices over $1,000 are rounded to the nearest $500 here;
  `options.csv` keeps the exact list prices with their sources.
- **Lead** is the expected weeks from order to arrival; **build h** the student hours to put it into the machine;
  **wall kW** its draw at the wall (heat sources at 208 V, auxiliaries at 120 V).
- **Safe configs** counts the full configurations with this option that pass the safety gate. **On fronts** counts
  its configurations on each goal's Pareto front (goal 1: any dense Cu-alloy wall; goal 2: a dense pure-Cu wall;
  goal 3: powder-fed with two or more feeders, for gradients).
- **Best density** and **least risk** are the best values among its safe configurations. **Cheapest dense config**
  is the expected all-in cost of the cheapest configuration with this option that reaches 99 % expected density for
  that goal ("-" if none does).

## Heat source

- **Pulsed MIG (H-MIGP) wins goal 1.** It is the cheapest source with a fully dense nickel-aluminum bronze wall in
  the record (pulsed GMAW, survey rows W08 and W17) and runs on single-phase 208/240 V. Its nameplate input (about
  25 A at 208 V, estimate) is over 1PA-3,5's 16 A continuous, so under NEC 630.11 it needs a new circuit unless
  Facilities accepts sizing by the draw at the arc setting (the fast track's `--arc-rule process` run).
- **TIG 200 A (H-TIG200) with cold 99.99 % Cu wire in an argon tent or box wins pure copper.** Williams et al.
  (RAPDASA 2019, via the routes worker) made pure-Cu walls at 125-150 A in an argon tent below 800 ppm O2 with 102 %
  IACS and no visible pores; under a local torch shield the same wire was porous. TIG is on no Cu-alloy front,
  because there is no density number for a GTAW wall of NAB or Cu-Ni (only welding practice): 99.0 ± 0.8 % in the
  model, against pulsed MIG's 99.5 ± 0.4 %.
- **CMT (H-CMT-USED, H-CMT-NEW) gives the least risky dense copper walls**, about 99.5-99.7 % in the record (survey row
  W01) and 99.8-99.9 % in an argon box in the model, but with ERCu-type or Cu1897 welding wire (98-99 % Cu), not
  99.99 % Cu. Both are three-phase: a new three-phase circuit, or the atomizer-transformer panel, which is 400 V. The
  used Fronius set is about a third of the new one's price.
- **PTA (H-PTA)** is the cheapest powder-fed arc, but the record has no density for a PTA copper-alloy wall, it is
  three-phase, and it wants coarse powder (50-150 µm, routes worker). It is on the goal 3 front only at high risk.
- **IR fiber lasers of 800 W-2 kW are the powder-fed workhorses.** For Cu alloys, 700-1,300 W gives 99.5 % in the
  record. The air-cooled 800 W source (H-IR800AC) needs no chiller, and its 2.8 kW input alone would fit 1PA-3,5, but
  with the rest of the machine on the same circuit it needs a new 208 V circuit, as the 1 kW sources do. The 1.5 kW
  and 2 kW sources need the chilled-water loop and, with the rest of the machine, more than a new 40 A circuit gives
  (6.66 kW): the atomizer-transformer panel or a three-phase circuit. The goal 3 pick takes the 800 W air-cooled
  source on a 400 C plate: with the plate it clears the model's process margin on an NAB wall, as the 1 kW source
  does, and it needs only a torch radiator. Pure copper from powder needs 1.9 kW or more.
- **Blue and green sources** couple best into pure copper, but cost $50,000-250,000 or more, are quote-only from one
  or two makers, and are on no front. **Used IPG sources** cost more than new Chinese ones of the same power, and the
  500 W air-cooled YLR is too weak to fuse an NAB wall (melt-pool margin below 1).

<!-- BEGIN area-heat_source -->
| Option | Cost, expected (low-high) | Lead, weeks | Build h | Wall kW | Status | Safe configs | On fronts, goal 1 / 2 / 3 | Best density, goal 1 / 2 | Least risk, goal 1 / 2 / 3 | Cheapest dense config, goal 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| **H-TIG200** AC/DC pulse TIG, 200 A class, single-phase 208/240 V | $4,000 ($1,500-$7,000) | 1 | 8 | 4.6 (nameplate) | listing | 72 | 0 / 5 / 0 | 99.3 / 99.5 | 0.46 / 0.30 / - | $38,000 / $39,000 / - |
| **H-MIGP** Pulsed MIG, 200-250 A class, single-phase 208/240 V | $4,500 ($1,500-$5,000) | 1 | 8 | 5.2 (nameplate) | listing | 108 | 26 / 12 / 0 | 99.8 / 99.5 | 0.14 / 0.39 / - | $36,000 / $36,000 / - |
| **H-CMT-NEW** Fronius TPS 320i with CMT package, new (3-phase) | $25,000 ($24,000-$27,500) | 2 | 10 | 3-phase | catalog (low, expected); estimate (high) | 72 | 2 / 19 / 0 | 99.7 / 99.9 | 0.20 / 0.17 / - | $60,000 / $60,000 / - |
| **H-CMT-USED** Fronius TPS 4000 CMT TransPuls Synergic, refurbished, with a used CMT drive and torch (3-phase) | $9,000 ($5,500-$15,000) | 3 | 16 | 3-phase | used listing (low); estimate (expected, high) | 72 | 0 / 14 / 0 | 99.7 / 99.9 | 0.27 / 0.24 / - | $42,000 / $42,000 / - |
| **H-PTA** Plasma transferred arc (PTA) for powder: console + plasma and pilot supply + torch, 200-300 A (3-phase) | $15,000 ($9,500-$35,000) | 4 | 24 | 3-phase | listing (low); estimate | 360 | 0 / 0 / 11 | 99.1 / 97.5 | 0.57 / 0.82 / 0.57 | $73,500 / - / $73,500 |
| **H-IR500** IR fiber laser 500 W CW, new Chinese (Raycus/MAX class), water-cooled | $3,000 ($2,000-$4,500) | 3 | 6 | 1.8 | estimate; + import duty (estimate) | 352 | 0 / 0 / 0 | 98.5 / 94.4 | 0.81 / 0.98 / 0.81 | - / - / - |
| **H-IR1000** IR fiber laser 1 kW CW, new Chinese (Raycus RFL-C1000 class), water-cooled | $5,000 ($3,500-$5,500) | 3 | 6 | 3 | listing; + import duty (estimate) | 352 | 0 / 0 / 0 | 99.7 / 95.4 | 0.33 / 0.95 / 0.33 | $56,500 / - / $65,000 |
| **H-IR1000AHR** IR fiber laser 1 kW CW, anti-high-reflection version, new Chinese | $6,000 ($4,000-$9,000) | 4 | 6 | 3.2 | estimate; + import duty (estimate) | 352 | 0 / 0 / 0 | 99.7 / 95.4 | 0.32 / 0.95 / 0.32 | $58,000 / - / $66,500 |
| **H-IR800AC** IR fiber laser 800 W CW, air-cooled, new Chinese (JPT YDFLC-800-L-A class), no chiller | $4,000 ($2,500-$5,000) | 3 | 6 | 2.7 | estimate (price); data sheet (input); + import duty (estimate) | 704 | 0 / 0 / 17 | 99.7 / 95.4 | 0.33 / 0.95 / 0.33 | $59,500 / - / $59,500 |
| **H-IR1500** IR fiber laser 1.5 kW CW, new Chinese (Raycus/MAX class), water-cooled | $5,000 ($1,500-$7,000) | 3 | 6 | 5.4 | listing; + import duty (estimate) | 352 | 0 / 0 / 25 | 99.8 / 97.6 | 0.25 / 0.89 / 0.25 | $57,500 / - / $66,000 |
| **H-IR2000** IR fiber laser 2 kW CW, new Chinese (Raycus/MAX/Reci class), water-cooled | $9,500 ($5,500-$11,000) | 3 | 6 | 6.5 | listing; + import duty (estimate) | 352 | 0 / 0 / 16 | 99.8 / 99.9 | 0.25 / 0.41 / 0.25 | $63,000 / $72,500 / $71,000 |
| **H-IPG500AC** IPG YLR-500-AC, used, air-cooled (500 W single-mode) | $10,500 ($7,000-$14,000) | 2 | 6 | 1.6 | used listing | 704 | 0 / 0 / 0 | 98.5 / 94.4 | 0.82 / 0.98 / 0.82 | - / - / - |
| **H-IPG1000** IPG YLR-1000, used, water-cooled | $10,000 ($8,000-$13,000) | 3 | 6 | 3.5 | used listing (expected); estimate (low, high) | 352 | 0 / 0 / 0 | 99.7 / 95.4 | 0.39 / 0.96 / 0.39 | $62,000 / - / $70,500 |
| **H-IPG2000** IPG YLR-2000, used, water-cooled | $12,000 ($8,000-$18,000) | 4 | 6 | 6.5 | estimate | 352 | 0 / 0 / 0 | 99.8 / 99.9 | 0.31 / 0.45 / 0.31 | $65,500 / $75,500 / $74,000 |
| **H-BLUE200** Blue 445 nm fiber-coupled diode laser, 200 W (RPMC RPK445 R6 class) | $20,500 ($15,500-$30,000) | 8 | 6 | 1 | listing (low, expected); estimate (high) | 352 | 0 / 0 / 0 | 98.3 / 95.8 | 0.82 / 0.97 / 0.82 | - / - / - |
| **H-BLUE500** Blue 430-470 nm fiber-coupled diode laser, 500 W (Raycus RFL-B500D, air-cooled) | $50,000 ($35,000-$80,000) | 12 | 6 | 2.5 | estimate (quote only) | 704 | 0 / 0 / 0 | 99.5 / 98.9 | 0.49 / 0.69 / 0.49 | $110,500 / - / $110,500 |
| **H-BLUE1000** Blue 445-450 nm fiber-coupled diode laser, 1 kW | $100,000 ($60,000-$150,000) | 14 | 6 | 5 | estimate (quote only) | 352 | 0 / 0 / 0 | 99.8 / 99.7 | 0.34 / 0.47 / 0.49 | $162,000 / $170,500 / $170,500 |
| **H-GREEN1000** Green 515 nm laser, 1 kW (TRUMPF TruDisk 1020 class) | $250,000 ($150,000-$400,000) | 20 | 8 | 8 | estimate (quote only) | 352 | 0 / 0 / 0 | 99.2 / 97.9 | 0.65 / 0.83 / 0.65 | $329,000 / - / $344,500 |
<!-- END area-heat_source -->

## Feed

- **MIG/CMT wire comes with the welding package** (F-MIGWIRE, no extra cost) and is on every arc front point.
- **Two Chinese disc feeders win goal 3.** Two single-hopper disc feeders (F-POW2CN, about $6,500 for the two: the design
  worker's audited listing, the feeders of CuDED-1) feed the goal 3 pick and are on 62 of its 69 front points. The
  dual-hopper commercial unit (F-POW2, $12,000 expected, estimate) is on none. The lab-built two-hopper feeder
  (F-POW2LAB, 50-200 mL hoppers for the atomizer's 0.5 kg lots) is cheaper and suits small lots, but adds about 100
  build hours and costs risk (x0.90, estimate); it is on 7. A one-hopper feeder can't grade, and a four-hopper feeder
  costs more with no credit in the model (two pre-alloyed powders are enough for a binary gradient).
- **Cold wire** (F-COLDWIRE) feeds the TIG pick for pure copper; with the off-axis laser wire head it is on no front.

<!-- BEGIN area-feed -->
| Option | Cost, expected (low-high) | Lead, weeks | Build h | Wall kW | Status | Safe configs | On fronts, goal 1 / 2 / 3 | Best density, goal 1 / 2 | Least risk, goal 1 / 2 / 3 | Cheapest dense config, goal 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| **F-COLDWIRE** Cold-wire feeder (TIG wire or off-axis laser wire) | $1,500 ($618-$4,000) | 2 | 8 | 0.1 | listing | 424 | 0 / 5 / 0 | 99.8 / 99.5 | 0.34 / 0.30 / - | $38,000 / $39,000 / - |
| **F-MIGWIRE** MIG/CMT wire feeder, part of the welding package | $0 ($0-$0) | 0 | 0 | 0 | included | 252 | 28 / 45 / 0 | 99.8 / 99.9 | 0.14 / 0.17 / - | $36,000 / $36,000 / - |
| **F-POW1** 1 commercial powder feeder (Chinese disc or scraper type) | $8,000 ($5,000-$15,000) | 5 | 12 | 0.15 | estimate from a range | 1128 | 0 / 0 / 0 | 99.8 / 99.9 | 0.25 / 0.41 / - | $65,000 / $78,000 / - |
| **F-POW2** 2 commercial powder feeders (one dual-hopper unit, Greenstone GST-SF2 class) | $12,000 ($7,000-$20,000) | 5 | 16 | 0.2 | estimate (quote only) | 1128 | 0 / 0 / 0 | 99.8 / 99.9 | 0.25 / 0.41 / 0.25 | $69,500 / $82,500 / $69,500 |
| **F-POW2CN** 2 Chinese single-hopper disc feeders (0.5-1 L hoppers, Ar carrier, 0-10 V speed input) | $6,500 ($6,500-$12,000) | 4 | 16 | 0.2 | listing (expected); high estimate | 1128 | 0 / 0 / 62 | 99.8 / 99.9 | 0.25 / 0.41 / 0.25 | $63,500 / $76,500 / $63,500 |
| **F-POW4** 4 commercial powder feeders (two dual-hopper units) | $24,000 ($14,000-$40,000) | 6 | 24 | 0.4 | estimate | 1128 | 0 / 0 / 0 | 99.8 / 99.9 | 0.25 / 0.41 / 0.25 | $82,500 / $95,500 / $82,500 |
| **F-POW2LAB** Lab-built 2-hopper powder feeder (stepper disc or auger, 50-200 mL hoppers for 0.5 kg atomizer lots) | $3,000 ($1,500-$6,000) | 3 | 120 | 0.2 | estimate | 1128 | 0 / 0 / 7 | 99.7 / 99.8 | 0.34 / 0.48 / 0.34 | $59,500 / $72,500 / $59,500 |
<!-- END area-feed -->

## Head

- **The arc torches** are cheap: a machine MIG torch for pulsed MIG, a mount for the CMT torch that comes with the CMT
  source, a mount and hoses for the PTA torch that comes with its console.
- **The Chinese coaxial powder head (D-CNCOAX) wins goal 3.** It carries a 6 kW rating, optics and a four-jet nozzle
  for about $5,000. The Western coaxial head (D-WCOAX) costs about seven times as much and adds little in the model;
  the lab-made nozzle (D-LABNOZ) is cheaper but costs density (-0.2 points) and risk (x0.85, estimate).
- **The off-axis wire head** for lasers is on no front: the record has less for laser-wire copper walls.

<!-- BEGIN area-head -->
| Option | Cost, expected (low-high) | Lead, weeks | Build h | Wall kW | Status | Safe configs | On fronts, goal 1 / 2 / 3 | Best density, goal 1 / 2 | Least risk, goal 1 / 2 / 3 | Cheapest dense config, goal 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| **D-TIG** Machine TIG torch (water-cooled) + wire guide and mount | $600 ($250-$1,500) | 1 | 12 | 0 | listing + estimate | 72 | 0 / 5 / 0 | 99.3 / 99.5 | 0.46 / 0.30 / - | $38,000 / $39,000 / - |
| **D-MIG** Machine MIG torch, straight neck, with its mount (pulsed MIG) | $700 ($300-$1,500) | 1 | 8 | 0 | estimate | 108 | 26 / 12 / 0 | 99.8 / 99.5 | 0.14 / 0.39 / - | $36,000 / $36,000 / - |
| **D-CMT** Mount for the CMT torch and drive (the torch comes with the CMT source) | $300 ($100-$800) | 1 | 8 | 0 | estimate | 144 | 2 / 33 / 0 | 99.7 / 99.9 | 0.20 / 0.17 / - | $42,000 / $42,000 / - |
| **D-PTA** PTA powder torch mount, powder hoses and splitter (torch priced with the console) | $800 ($300-$2,000) | 2 | 12 | 0 | estimate | 360 | 0 / 0 / 11 | 99.1 / 97.5 | 0.57 / 0.82 / 0.57 | $73,500 / - / $73,500 |
| **D-CNCOAX** Chinese coaxial powder cladding head with optics (QBH, collimator, focus lens, window drawer, 4-jet nozzle) | $5,000 ($3,000-$15,000) | 5 | 24 | 0 | listing (expected); range | 1760 | 0 / 0 / 47 | 99.8 / 99.9 | 0.25 / 0.41 / 0.25 | $63,000 / $76,000 / $63,000 |
| **D-WCOAX** Western coaxial powder head (Fraunhofer ILT COAX / Precitec YC52 class) | $35,000 ($20,000-$60,000) | 10 | 16 | 0 | estimate (quote only) | 1760 | 0 / 0 / 7 | 99.8 / 99.9 | 0.25 / 0.41 / 0.25 | $96,000 / $109,000 / $96,000 |
| **D-LABNOZ** Lab-made coaxial nozzle + bought optics (QBH collimator and focus module) | $2,000 ($1,000-$4,000) | 3 | 100 | 0 | estimate | 1760 | 0 / 0 / 4 | 99.6 / 99.7 | 0.39 / 0.52 / 0.39 | $59,500 / $72,500 / $59,500 |
| **D-OFFAXWIRE** Off-axis wire nozzle + laser optics (QBH welding head) | $3,000 ($1,500-$6,000) | 4 | 40 | 0 | estimate | 352 | 0 / 0 / 0 | 99.8 / 98.4 | 0.34 / 0.75 / - | $56,500 / - / - |
<!-- END area-head -->

## Motion

- **The ballscrew XYZ kit (M-LINKIT) is the cheapest motion** and holds about half of each front's points (13 of 28,
  24 of 50 and 38 of 69), including the cheapest point of each.
- **Precision stages (M-PRECSTAGE, Zaber or Newport class)** cost about $9,500 more than the kit but take half its
  build hours (30 against 60), so they hold the fast end of the fronts. A head over 3 kg on them (the coaxial powder
  heads) costs risk (x0.95, estimate).
- **A converted benchtop CNC** (M-CNCCONV) is on no front: no used unit was found, and powder and spatter get into its
  ways.
- **The UR12e** is on no front. The lab-fit worker rules out depositing from its MiR250 (docking error 4-26 mm at
  the nozzle), so the model moves it onto a pedestal; the robot guarding, the sharing with other projects and the
  booth or robot cell it needs still cost more than a ballscrew kit.

<!-- BEGIN area-motion -->
| Option | Cost, expected (low-high) | Lead, weeks | Build h | Wall kW | Status | Safe configs | On fronts, goal 1 / 2 / 3 | Best density, goal 1 / 2 | Least risk, goal 1 / 2 / 3 | Cheapest dense config, goal 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| **M-UR12E** The lab's UR12e moved off its MiR250 onto a fixed, dowel-pinned pedestal, carrying the head (shared with other projects) | $2,500 ($1,000-$5,000) | 2 | 60 | 0.5 | estimate | 588 | 0 / 0 / 0 | 99.6 / 99.8 | 0.23 / 0.26 / 0.47 | $41,000 / $41,000 / $84,000 |
| **M-CNCCONV** Used benchtop CNC mill converted (head on the spindle mount) | $7,000 ($4,000-$11,000) | 3 | 100 | 0.4 | estimate; listing (high) | 1176 | 0 / 0 / 0 | 99.7 / 99.9 | 0.18 / 0.22 / 0.29 | $41,000 / $41,000 / $64,500 |
| **M-LINKIT** Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + controller | $2,500 ($1,500-$5,000) | 3 | 60 | 0.4 | estimate | 2276 | 13 / 24 / 38 | 99.8 / 99.9 | 0.14 / 0.17 / 0.25 | $36,000 / $36,000 / $59,500 |
| **M-PRECSTAGE** Precision motorized stages, XYZ (Zaber/Newport class) | $12,000 ($9,500-$26,500) | 4 | 30 | 0.3 | listing | 2276 | 15 / 26 / 31 | 99.8 / 99.9 | 0.14 / 0.17 / 0.29 | $46,000 / $46,000 / $70,000 |
<!-- END area-motion -->

## Enclosure and atmosphere

- **The welding-curtain booth (E-BOOTH)** with a HEPA fume arm is the cheapest arc enclosure and is enough for Cu-alloy
  walls under local shielding. It is not Class 1, so the gate keeps lasers out of it.
- **The booth with a flexible argon tent around the work (E-TENT)** adds an inert atmosphere for about $2,000 (the
  routes worker's $1,000-3,000, estimate) and is on more arc front points than any other enclosure.
- **The lab-built Class 1 purge box (E-DIYBOX)** is the cheapest laser enclosure and the cheapest inert box for a
  pure-Cu arc wall. It has no glove ports.
- **Glove-port enclosures** (the stainless purge glovebox E-SSGLOVEBOX, the lab-built sealed chamber E-DIYCHAMBER and
  the commercial inert glovebox E-GLOVEBOX) give a better atmosphere, but gloves are not laser barriers and sit near
  the arc's spatter, UV and heat, so each costs risk (x0.95, estimate). The commercial glovebox (under 10 ppm O2) is
  the best atmosphere and costs about $35,000.
- **The robot cell (E-ROBOTCELL)** is needed only for a robot carrying a laser, and is on no front.

<!-- BEGIN area-enclosure -->
| Option | Cost, expected (low-high) | Lead, weeks | Build h | Wall kW | Status | Safe configs | On fronts, goal 1 / 2 / 3 | Best density, goal 1 / 2 | Least risk, goal 1 / 2 / 3 | Cheapest dense config, goal 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| **E-BOOTH** Welding-curtain booth + fume arm with HEPA + local shielding (arc only) | $5,500 ($3,000-$12,500) | 2 | 16 | 1.1 | estimate | 152 | 7 / 12 / 3 | 99.5 / 99.5 | 0.18 / 0.27 / 0.65 | $36,000 / $36,000 / - |
| **E-TENT** Welding-curtain booth + fume arm + flexible argon tent around the work (arc only) | $7,500 ($4,000-$15,500) | 2 | 24 | 1.1 | estimate | 152 | 11 / 19 / 2 | 99.6 / 99.8 | 0.14 / 0.17 / 0.62 | $38,000 / $38,000 / - |
| **E-DIYBOX** DIY Class 1 steel box with argon flow purge (beam enclosed, window, HEPA vent) | $6,500 ($4,000-$11,000) | 3 | 70 | 0.3 | estimate | 1650 | 2 / 7 / 23 | 99.6 / 99.8 | 0.14 / 0.17 / 0.25 | $37,000 / $37,000 / $59,500 |
| **E-DIYCHAMBER** DIY sealed chamber with glove ports and a ppm O2 analyzer | $11,500 ($8,000-$16,000) | 4 | 120 | 0.3 | estimate + listing | 1650 | 0 / 0 / 0 | 99.7 / 99.9 | 0.16 / 0.20 / 0.27 | $42,500 / $42,500 / $65,000 |
| **E-SSGLOVEBOX** Stainless purge glovebox, no purifier (Cleatech 2800-2-B class, 30 x 24 x 26 in) + purge controller + O2 monitor, laser-window retrofit, interlocked glove-port caps | $10,000 ($7,500-$14,000) | 4 | 50 | 0.3 | listing + estimate | 1100 | 5 / 12 / 18 | 99.7 / 99.9 | 0.16 / 0.20 / 0.27 | $40,500 / $40,500 / $63,500 |
| **E-GLOVEBOX** Commercial inert glovebox with purifier (< 10 ppm O2), laser-window retrofit | $35,000 ($23,500-$60,000) | 8 | 40 | 0.5 | listing (low); estimate | 1100 | 3 / 0 / 23 | 99.8 / 99.9 | 0.15 / 0.20 / 0.25 | $68,000 / $68,000 / $91,000 |
| **E-ROBOTCELL** Class 1 walk-in robot cell (laser-rated walls, roof, interlocked door) | $20,000 ($11,500-$40,000) | 4 | 50 | 0.3 | listing (low); estimate | 512 | 0 / 0 / 0 | 99.3 / 98.7 | 0.47 / 0.82 / 0.47 | $76,500 / - / $84,000 |
<!-- END area-enclosure -->

## Cooling

- **None** for pulsed MIG with an air-cooled torch.
- **The closed-loop torch radiator (C-RAD)**, about $600 with no compressor, cools a TIG or CMT torch or a laser
  head's nozzle and optics, and goes with the air-cooled 800 W laser.
- **The plate-heat-exchanger loop on building chilled water (C-PHX)**, from PR 294's cooling study, cools the
  water-cooled 1.5-2 kW lasers with no chiller, up to about 5.6 kW of heat (estimate); a heavier load costs risk.

<!-- BEGIN area-cooling -->
| Option | Cost, expected (low-high) | Lead, weeks | Build h | Wall kW | Status | Safe configs | On fronts, goal 1 / 2 / 3 | Best density, goal 1 / 2 | Least risk, goal 1 / 2 / 3 | Cheapest dense config, goal 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| **C-NONE** None / air | $0 ($0-$0) | 0 | 0 | 0 | nan | 36 | 21 / 11 / 0 | 99.8 / 99.5 | 0.14 / 0.40 / - | $36,000 / $36,000 / - |
| **C-PHX** Brazed-plate heat-exchanger loop on building chilled water (no chiller) | $5,000 ($4,000-$5,500) | 4 | 24 | 0.4 | estimate (PR 294) | 4900 | 1 / 2 / 41 | 99.8 / 99.9 | 0.14 / 0.17 / 0.25 | $41,000 / $41,000 / $64,000 |
| **C-RAD** Closed-loop torch cooler with air radiator (no compressor) | $600 ($449-$1,000) | 1 | 4 | 0.3 | listing | 1380 | 6 / 37 / 28 | 99.8 / 99.9 | 0.14 / 0.17 / 0.33 | $36,500 / $36,500 / $59,500 |
<!-- END area-cooling -->

## Safety and controls

The gate requires one of these in every configuration: the arc kit (helmets, FR gear, arc interlock, O2 monitor with
argon cut-off) for an arc, the Class 1 laser kit (interlock chain, key, lit sign, eyewear, back-reflection
photodiode, beam dump, O2 monitor and the LSO's SOP) for a laser, and their robot variants (guarding and an
interlocked cell) for the UR12e. Costs are from the safety worker's `custom-ded/safety/controls-cost.csv`.

<!-- BEGIN area-safety -->
| Option | Cost, expected (low-high) | Lead, weeks | Build h | Wall kW | Status | Safe configs | On fronts, goal 1 / 2 / 3 | Best density, goal 1 / 2 | Least risk, goal 1 / 2 / 3 | Cheapest dense config, goal 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| **S-NONE** No safety package (shown so the gate's failure is on record) | $0 ($0-$0) | 0 | 0 | 0 | nan | 0 | 0 / 0 / 0 | - / - | - / - / - | - / - / - |
| **S-ARC** Arc basics: helmets, FR gear, arc interlock, O2 monitor with argon cut-off, cylinder restraints, P100 masks | $5,000 ($3,000-$7,000) | 2 | 12 | 0 | estimate + listing | 608 | 28 / 50 / 11 | 99.8 / 99.9 | 0.14 / 0.17 / 0.57 | $36,000 / $36,000 / $73,500 |
| **S-LASER** Laser Class 1 kit: interlock chain, key, lit sign, OD 7+ eyewear, camera window, back-reflection photodiode, beam dump, thermal switches, O2 monitor; LSO SOP | $11,000 ($6,500-$15,000) | 2 | 30 | 0 | estimate + listing | 5120 | 0 / 0 / 58 | 99.8 / 99.9 | 0.25 / 0.41 / 0.25 | $56,500 / $72,500 / $59,500 |
| **S-ARC-ROBOT** Arc basics + robot guarding (safety scanner tied to the UR12e and the arc stop) | $9,500 ($6,000-$13,000) | 2 | 24 | 0 | estimate + listing | 76 | 0 / 0 / 0 | 99.6 / 99.8 | 0.23 / 0.26 / 0.67 | $41,000 / $41,000 / - |
| **S-LASER-ROBOT** Laser Class 1 kit + robot guarding | $15,500 ($9,500-$21,000) | 2 | 42 | 0 | estimate + listing | 512 | 0 / 0 / 0 | 99.3 / 98.7 | 0.47 / 0.82 / 0.47 | $76,500 / - / $84,000 |
<!-- END area-safety -->

## Preheat

- **The 400 °C heater plate (P-HEAT400)** raises the melt-pool margin on a thick plate, so sources that can't fuse a
  cold plate don't have to start on steel, and it lowers risk; it is on about a third of the front points.

<!-- BEGIN area-preheat -->
| Option | Cost, expected (low-high) | Lead, weeks | Build h | Wall kW | Status | Safe configs | On fronts, goal 1 / 2 / 3 | Best density, goal 1 / 2 | Least risk, goal 1 / 2 / 3 | Cheapest dense config, goal 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| **P-NONE** No substrate preheat | $0 ($0-$0) | 0 | 0 | 0 | nan | 3158 | 13 / 37 / 49 | 99.8 / 99.9 | 0.18 / 0.17 / 0.25 | $36,000 / $36,000 / $59,500 |
| **P-HEAT400** 400 C heater plate (cartridge heaters, steel plate, PID, insulation) | $1,500 ($400-$2,000) | 2 | 12 | 1.2 | listing + estimate | 3158 | 15 / 13 / 20 | 99.8 / 99.9 | 0.14 / 0.17 / 0.25 | $38,500 / $38,500 / $61,000 |
<!-- END area-preheat -->
