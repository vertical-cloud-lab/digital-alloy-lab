<!-- answer -->
- **Cheapest dense Cu-alloy wall (goal 1):** pulsed MIG, machine MIG torch, ballscrew XYZ linear-module kit, welding-curtain booth + fume arm with HEPA + local shielding, arc safety kit (`MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE`). About $36,000 expected ($15,500-$80,500), of which $23,000 is the machine with 10 % contingency and $13,000 facility work and approvals; first wall in 11.5 weeks (7.5-24.5); expected density 99.5 %; risk 0.23. Needs a new 208 V circuit: the welder's nameplate input (about 25 A at 208 V, NEC 630.11) is over 1PA-3,5's 16 A continuous.
  - Lowest-risk dense option within $10,000 of it: `MIGP/MIGWIRE/MIG/LINKIT/DIYBOX/NONE/ARC/HEAT400`. About $40,500 expected ($17,500-$85,000), of which $25,500 is the machine with 10 % contingency and $15,000 facility work and approvals; first wall in 14.8 weeks (9.9-29.5); expected density 99.6 %; risk 0.14.
  - If Facilities sizes a welder's circuit by its draw at the arc setting the alloy needs (not its nameplate): `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE`. About $32,500 expected ($14,000-$73,500), of which $23,000 is the machine with 10 % contingency and $9,500 facility work and approvals; first wall in 11.5 weeks (7.5-24.5); expected density 99.5 %; risk 0.20. Runs on circuit 1PA-3,5 (2.5 kW of its 3.3 kW), with a receptacle change.
  - With two students (40 h/week): first wall in 11.5 weeks (5.5-24.0).
- **Cheapest dense pure-Cu wall (goal 2):** Fronius TPS 4000 CMT TransPuls Synergic, mount for the CMT torch and drive, ballscrew XYZ linear-module kit, DIY Class 1 steel box with argon flow purge, closed-loop torch cooler with air radiator, arc safety kit (`CMT-USED/MIGWIRE/CMT/LINKIT/DIYBOX/RAD/ARC/NONE`). About $44,000 expected ($21,500-$94,000), of which $29,000 is the machine with 10 % contingency and $15,000 facility work and approvals; first wall in 15.8 weeks (10.6-31.4); expected density 99.8 %; risk 0.24. Needs a new three-phase circuit (the source is three-phase).
  - With two students (40 h/week): first wall in 12.5 weeks (6.8-26.0).
- **Cheapest powder-fed machine that can print gradients (goal 3):** IR fiber laser 1.5 kW CW, lab-built 2-hopper powder feeder, Chinese coaxial powder cladding head with optics, ballscrew XYZ linear-module kit, DIY Class 1 steel box with argon flow purge, brazed-plate heat-exchanger loop on building chilled water, Class 1 laser kit (`IR1500/POW2LAB/CNCOAX/LINKIT/DIYBOX/PHX/LASER/NONE`). About $67,000 expected ($34,500-$144,500), of which $51,000 is the machine with 10 % contingency and $16,000 facility work and approvals; first wall in 27.9 weeks (18.7-48.4); expected density 99.5 %; risk 0.38. Needs a new 208 V circuit: 5.0 kW at the wall is over 1PA-3,5's 3.3 kW.
  - Lowest-risk dense option within $10,000 of it: `IR1500/POW2/CNCOAX/LINKIT/DIYBOX/PHX/LASER/NONE`. About $77,000 expected ($40,000-$160,000), of which $61,000 is the machine with 10 % contingency and $16,000 facility work and approvals; first wall in 21.7 weeks (14.3-38.5); expected density 99.6 %; risk 0.29.
  - With two students (40 h/week): first wall in 18.6 weeks (11.6-34.8).

<!-- plan-goal1_cu_alloy -->
| Line | Item | Cost, expected (low-high) | Lead, weeks | Build h | Status |
|---|---|---|---|---|---|
| H-MIGP | Pulsed MIG, 200-250 A class, single-phase 208/240 V | $4,500 ($1,500-$5,000) | 1 | 8 | listing |
| D-MIG | Machine MIG torch, straight neck, with its mount (pulsed MIG) | $700 ($300-$1,500) | 1 | 8 | estimate |
| M-LINKIT | Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + controller | $2,500 ($1,500-$5,000) | 3 | 60 | estimate |
| E-BOOTH | Welding-curtain booth + fume arm with HEPA + local shielding (arc only) | $5,500 ($3,000-$12,500) | 2 | 16 | estimate |
| S-ARC | Arc basics: helmets, FR gear, arc interlock, O2 monitor with argon cut-off, cylinder restraints, P100 masks | $5,000 ($3,000-$7,000) | 2 | 12 | estimate + listing |
| X-CONTROLS | PC, I/O and wiring between motion, source, feeder and interlocks | $1,000 ($500-$2,500) | 1 | 30 | estimate |
| X-GAS | Argon regulators, flowmeters, manifold and hoses | $700 ($300-$1,500) | 1 | 6 | estimate |
| X-CONS-WIRE | Consumables to the first wall, wire routes (Cu-alloy wire spools, argon, substrates) | $800 ($300-$1,500) | 1 | 0 | estimate |
| FW-NEW208 | New 208 V single-phase circuit, 30-50 A, with lockable disconnect | $4,000 ($2,000-$8,000) | 8 | 0 | estimate |
| FW-EXHAUST | Exhaust connection: chamber vent and fume exhaust ducted to the building exhaust | $6,000 ($3,000-$12,000) | 4 | 0 | estimate |
| AP-FIELDEVAL | Field evaluation of a lab-built AM machine (IFC 2024 section 319 / UL 2011) | $6,000 ($2,500-$20,000) | 3 | 0 | estimate |

| Week | What happens |
|---|---|
| 0 | Order everything in the order list; Facilities requests for FW-NEW208, FW-EXHAUST; first contacts with the LSO (if laser), EHS and the Fire Marshal. |
| 1 | X-GAS (6 h, done); D-MIG (8 h, done); H-MIGP (6 h) |
| 2 | H-MIGP (2 h, done); X-CONTROLS (18 h) |
| 3 | X-CONTROLS (12 h, done); S-ARC (8 h) |
| 4 | S-ARC (4 h, done); E-BOOTH (16 h, done) |
| 5 | M-LINKIT (20 h) |
| 6 | M-LINKIT (20 h) |
| 7 | M-LINKIT (20 h, done) |
| 9-10 | Commissioning: dry runs, gas and interlock checks, bead-on-plate on steel, single tracks over a power-speed grid, then 3-5 layer walls; density by Archimedes and a polished section |
| 11-12 | Approvals after the build (EHS review; field evaluation if the Fire Marshal asks); first test wall for the record |

<!-- plan-goal2_pure_cu -->
| Line | Item | Cost, expected (low-high) | Lead, weeks | Build h | Status |
|---|---|---|---|---|---|
| H-CMT-USED | Fronius TPS 4000 CMT TransPuls Synergic, refurbished, with a used CMT drive and torch (3-phase) | $9,000 ($5,500-$15,000) | 3 | 16 | used listing (low); estimate (expected, high) |
| D-CMT | Mount for the CMT torch and drive (the torch comes with the CMT source) | $300 ($100-$800) | 1 | 8 | estimate |
| M-LINKIT | Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + controller | $2,500 ($1,500-$5,000) | 3 | 60 | estimate |
| E-DIYBOX | DIY Class 1 steel box with argon flow purge (beam enclosed, window, HEPA vent) | $6,500 ($4,000-$11,000) | 3 | 70 | estimate |
| C-RAD | Closed-loop torch cooler with air radiator (no compressor) | $600 ($449-$1,000) | 1 | 4 | listing |
| S-ARC | Arc basics: helmets, FR gear, arc interlock, O2 monitor with argon cut-off, cylinder restraints, P100 masks | $5,000 ($3,000-$7,000) | 2 | 12 | estimate + listing |
| X-CONTROLS | PC, I/O and wiring between motion, source, feeder and interlocks | $1,000 ($500-$2,500) | 1 | 30 | estimate |
| X-GAS | Argon regulators, flowmeters, manifold and hoses | $700 ($300-$1,500) | 1 | 6 | estimate |
| X-CONS-WIRE | Consumables to the first wall, wire routes (Cu-alloy wire spools, argon, substrates) | $800 ($300-$1,500) | 1 | 0 | estimate |
| FW-NEW3PH | New 3-phase circuit with disconnect (3-phase sources or over 8.3 kVA) | $6,000 ($3,000-$12,000) | 8 | 0 | estimate |
| FW-EXHAUST | Exhaust connection: chamber vent and fume exhaust ducted to the building exhaust | $6,000 ($3,000-$12,000) | 4 | 0 | estimate |
| AP-FIELDEVAL | Field evaluation of a lab-built AM machine (IFC 2024 section 319 / UL 2011) | $6,000 ($2,500-$20,000) | 3 | 0 | estimate |

| Week | What happens |
|---|---|
| 0 | Order everything in the order list; Facilities requests for FW-NEW3PH, FW-EXHAUST; first contacts with the LSO (if laser), EHS and the Fire Marshal. |
| 1 | C-RAD (4 h, done); X-GAS (6 h, done); D-CMT (8 h, done); X-CONTROLS (2 h) |
| 2 | X-CONTROLS (20 h) |
| 3 | X-CONTROLS (8 h, done); S-ARC (12 h, done) |
| 4 | H-CMT-USED (16 h, done); M-LINKIT (4 h) |
| 5 | M-LINKIT (20 h) |
| 6 | M-LINKIT (20 h) |
| 7 | M-LINKIT (16 h, done); E-DIYBOX (4 h) |
| 8 | E-DIYBOX (20 h) |
| 9 | E-DIYBOX (20 h) |
| 10 | E-DIYBOX (20 h) |
| 11 | E-DIYBOX (6 h, done) |
| 12-14 | Commissioning: dry runs, gas and interlock checks, bead-on-plate on steel, single tracks over a power-speed grid, then 3-5 layer walls; density by Archimedes and a polished section |
| 15-16 | Approvals after the build (EHS review; field evaluation if the Fire Marshal asks); first test wall for the record |

<!-- plan-goal3_powder_gradient -->
| Line | Item | Cost, expected (low-high) | Lead, weeks | Build h | Status |
|---|---|---|---|---|---|
| H-IR1500 | IR fiber laser 1.5 kW CW, new Chinese (Raycus/MAX class), water-cooled | $4,000 ($1,500-$5,500) | 3 | 6 | listing |
| F-POW2LAB | Lab-built 2-hopper powder feeder (stepper disc or auger, 50-200 mL hoppers for 0.5 kg atomizer lots) | $3,000 ($1,500-$6,000) | 3 | 120 | estimate |
| D-CNCOAX | Chinese coaxial powder cladding head with optics (QBH, collimator, focus lens, window drawer, 4-jet nozzle) | $5,000 ($3,000-$15,000) | 5 | 24 | listing (expected); range |
| M-LINKIT | Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + controller | $2,500 ($1,500-$5,000) | 3 | 60 | estimate |
| E-DIYBOX | DIY Class 1 steel box with argon flow purge (beam enclosed, window, HEPA vent) | $6,500 ($4,000-$11,000) | 3 | 70 | estimate |
| C-PHX | Brazed-plate heat-exchanger loop on building chilled water (no chiller) | $5,000 ($4,000-$5,500) | 4 | 24 | estimate (PR 294) |
| S-LASER | Laser Class 1 kit: interlock chain, key, lit sign, OD 7+ eyewear, camera window, back-reflection photodiode, beam dump, thermal switches, O2 monitor; LSO SOP | $11,000 ($6,500-$15,000) | 2 | 30 | estimate + listing |
| X-CONTROLS | PC, I/O and wiring between motion, source, feeder and interlocks | $1,000 ($500-$2,500) | 1 | 30 | estimate |
| X-GAS | Argon regulators, flowmeters, manifold and hoses | $700 ($300-$1,500) | 1 | 6 | estimate |
| X-CONS-POWDER | Consumables to the first wall, powder routes (5-10 kg gas-atomized Cu-alloy or Cu powder, argon, substrates) | $1,500 ($800-$3,000) | 2 | 0 | estimate |
| X-POWDER | Powder handling set (powder-fed only): PAPR, grounding and bonding, sealed storage, combustible-dust vacuum and Class D extinguisher if the room's can't be shared | $6,500 ($3,500-$24,500) | 2 | 8 | estimate + listing |
| FW-NEW208 | New 208 V single-phase circuit, 30-50 A, with lockable disconnect | $4,000 ($2,000-$8,000) | 8 | 0 | estimate |
| FW-EXHAUST | Exhaust connection: chamber vent and fume exhaust ducted to the building exhaust | $6,000 ($3,000-$12,000) | 4 | 0 | estimate |
| AP-FIELDEVAL | Field evaluation of a lab-built AM machine (IFC 2024 section 319 / UL 2011) | $6,000 ($2,500-$20,000) | 3 | 0 | estimate |

| Week | What happens |
|---|---|
| 0 | Order everything in the order list; Facilities requests for FW-NEW208, FW-EXHAUST; first contacts with the LSO (if laser), EHS and the Fire Marshal. |
| 1 | X-GAS (6 h, done); X-CONTROLS (14 h) |
| 2 | X-CONTROLS (16 h, done); X-POWDER (4 h) |
| 3 | X-POWDER (4 h, done); S-LASER (16 h) |
| 4 | S-LASER (14 h, done); H-IR1500 (6 h, done) |
| 5 | M-LINKIT (20 h) |
| 6 | M-LINKIT (20 h) |
| 7 | M-LINKIT (20 h, done) |
| 8 | E-DIYBOX (20 h) |
| 9 | E-DIYBOX (20 h) |
| 10 | E-DIYBOX (20 h) |
| 11 | E-DIYBOX (10 h, done); F-POW2LAB (10 h) |
| 12 | F-POW2LAB (20 h) |
| 13 | F-POW2LAB (20 h) |
| 14 | F-POW2LAB (20 h) |
| 15 | F-POW2LAB (20 h) |
| 16 | F-POW2LAB (20 h) |
| 17 | F-POW2LAB (10 h, done); C-PHX (10 h) |
| 18 | C-PHX (14 h, done); D-CNCOAX (6 h) |
| 19 | D-CNCOAX (18 h, done) |
| 20-24 | Commissioning: dry runs, gas and interlock checks, bead-on-plate on steel, single tracks over a power-speed grid, then 3-5 layer walls; density by Archimedes and a polished section |
| 25-27 | Approvals after the build (LSO review, field evaluation); first test wall for the record |

<!-- front-goal1_cu_alloy -->
20 configurations on the front, all shown, cheapest first (also in [`out/front_goal1_cu_alloy.csv`](out/front_goal1_cu_alloy.csv)).

| # | Configuration (heat source / feed / head / motion / enclosure / cooling / safety / preheat) | Cost, expected (low-high) | Machine / facility + approvals, expected | Weeks, expected (low-high) | Density, % | Risk | Circuit | Powder / feeders |
|---|---|---|---|---|---|---|---|---|
| 1 | `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE` | $36,000 ($15,500-$80,500) | $23,000 / $13,000 | 11.5 (7.5-24.5) | 99.5 | 0.23 | NEW208 | no (wire) |
| 2 | `MIGP/MIGWIRE/MIG/LINKIT/DIYBOX/NONE/ARC/NONE` | $37,000 ($16,000-$78,500) | $24,000 / $13,000 | 14.2 (9.5-28.6) | 99.6 | 0.18 | NEW208 | no (wire) |
| 3 | `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/HEAT400` | $39,500 ($17,000-$86,500) | $24,500 / $15,000 | 12.1 (7.9-25.4) | 99.5 | 0.18 | NEW208 | no (wire) |
| 4 | `MIGP/MIGWIRE/MIG/LINKIT/DIYBOX/NONE/ARC/HEAT400` | $40,500 ($17,500-$85,000) | $25,500 / $15,000 | 14.8 (9.9-29.5) | 99.6 | 0.14 | NEW208 | no (wire) |
| 5 | `MIGP/MIGWIRE/MIG/LINKIT/SSGLOVEBOX/NONE/ARC/NONE` | $40,500 ($20,000-$81,500) | $27,500 / $13,000 | 13.2 (8.7-27.1) | 99.7 | 0.20 | NEW208 | no (wire) |
| 6 | `MIGP/MIGWIRE/MIG/LINKIT/SSGLOVEBOX/NONE/ARC/HEAT400` | $44,000 ($21,000-$88,000) | $29,000 / $15,000 | 13.8 (9.2-28.0) | 99.7 | 0.16 | NEW208 | no (wire) |
| 7 | `MIGP/MIGWIRE/MIG/PRECSTAGE/BOOTH/NONE/ARC/NONE` | $46,000 ($23,500-$104,000) | $33,000 / $13,000 | 11.5 (6.3-24.0) | 99.5 | 0.22 | NEW208 | no (wire) |
| 8 | `MIGP/MIGWIRE/MIG/PRECSTAGE/DIYBOX/NONE/ARC/NONE` | $47,000 ($24,000-$102,000) | $34,000 / $13,000 | 12.7 (8.3-26.3) | 99.6 | 0.19 | NEW208 | no (wire) |
| 9 | `MIGP/MIGWIRE/MIG/PRECSTAGE/BOOTH/NONE/ARC/HEAT400` | $49,500 ($24,500-$110,500) | $34,500 / $15,000 | 11.5 (6.8-24.0) | 99.5 | 0.18 | NEW208 | no (wire) |
| 10 | `MIGP/MIGWIRE/MIG/PRECSTAGE/DIYBOX/NONE/ARC/HEAT400` | $50,500 ($25,000-$108,500) | $35,500 / $15,000 | 13.3 (8.8-27.2) | 99.6 | 0.14 | NEW208 | no (wire) |
| 11 | `MIGP/MIGWIRE/MIG/PRECSTAGE/SSGLOVEBOX/NONE/ARC/NONE` | $51,000 ($28,000-$105,500) | $38,000 / $13,000 | 11.7 (7.6-24.8) | 99.7 | 0.21 | NEW208 | no (wire) |
| 12 | `MIGP/MIGWIRE/MIG/PRECSTAGE/SSGLOVEBOX/NONE/ARC/HEAT400` | $54,500 ($29,000-$111,500) | $39,500 / $15,000 | 12.3 (8.1-25.7) | 99.7 | 0.17 | NEW208 | no (wire) |
| 13 | `MIGP/MIGWIRE/MIG/PRECSTAGE/SSGLOVEBOX/RAD/ARC/HEAT400` | $55,000 ($29,500-$113,000) | $40,000 / $15,000 | 12.5 (8.1-26.0) | 99.7 | 0.16 | NEW208 | no (wire) |
| 14 | `CMT-NEW/MIGWIRE/CMT/LINKIT/BOOTH/RAD/ARC/NONE` | $63,000 ($40,000-$113,500) | $46,000 / $17,000 | 11.3 (7.8-23.9) | 99.4 | 0.27 | NEW3PH | no (wire) |
| 15 | `MIGP/MIGWIRE/MIG/LINKIT/GLOVEBOX/NONE/ARC/NONE` | $68,000 ($36,000-$132,500) | $55,000 / $13,000 | 13.5 (8.3-29.0) | 99.8 | 0.20 | NEW208 | no (wire) |
| 16 | `MIGP/MIGWIRE/MIG/LINKIT/GLOVEBOX/NONE/ARC/HEAT400` | $71,500 ($37,000-$138,500) | $56,500 / $15,000 | 13.5 (8.8-29.0) | 99.8 | 0.16 | NEW208 | no (wire) |
| 17 | `CMT-NEW/MIGWIRE/CMT/PRECSTAGE/BOOTH/RAD/ARC/NONE` | $73,000 ($47,500-$137,000) | $56,000 / $17,000 | 11.0 (6.7-23.0) | 99.4 | 0.27 | NEW3PH | no (wire) |
| 18 | `CMT-NEW/MIGWIRE/CMT/PRECSTAGE/SSGLOVEBOX/RAD/ARC/NONE` | $76,000 ($51,500-$134,500) | $61,000 / $15,000 | 11.5 (8.0-24.2) | 99.6 | 0.23 | NEW3PH | no (wire) |
| 19 | `MIGP/MIGWIRE/MIG/LINKIT/GLOVEBOX/NONE/ARC-ROBOT/HEAT400` | $76,500 ($40,000-$145,500) | $61,500 / $15,000 | 13.9 (9.2-29.0) | 99.8 | 0.15 | NEW208 | no (wire) |
| 20 | `MIGP/MIGWIRE/MIG/PRECSTAGE/GLOVEBOX/PHX/ARC-ROBOT/HEAT400` | $92,000 ($52,000-$175,000) | $77,000 / $15,000 | 13.6 (9.0-29.0) | 99.8 | 0.15 | NEW208 | no (wire) |

<!-- front-goal2_pure_cu -->
23 configurations on the front, all shown, cheapest first (also in [`out/front_goal2_pure_cu.csv`](out/front_goal2_pure_cu.csv)).

| # | Configuration (heat source / feed / head / motion / enclosure / cooling / safety / preheat) | Cost, expected (low-high) | Machine / facility + approvals, expected | Weeks, expected (low-high) | Density, % | Risk | Circuit | Powder / feeders |
|---|---|---|---|---|---|---|---|---|
| 1 | `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE` | $36,000 ($15,500-$80,500) | $23,000 / $13,000 | 11.5 (7.5-24.5) | 99.0 | 0.57 | NEW208 | no (wire) |
| 2 | `MIGP/MIGWIRE/MIG/LINKIT/DIYBOX/NONE/ARC/NONE` | $37,000 ($16,000-$78,500) | $24,000 / $13,000 | 14.2 (9.5-28.6) | 99.3 | 0.44 | NEW208 | no (wire) |
| 3 | `MIGP/MIGWIRE/MIG/LINKIT/SSGLOVEBOX/NONE/ARC/NONE` | $40,500 ($20,000-$81,500) | $27,500 / $13,000 | 13.2 (8.7-27.1) | 99.4 | 0.43 | NEW208 | no (wire) |
| 4 | `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/PHX/ARC/NONE` | $41,000 ($19,500-$86,500) | $28,000 / $13,000 | 12.7 (8.4-26.3) | 99.0 | 0.56 | NEW208 | no (wire) |
| 5 | `CMT-USED/MIGWIRE/CMT/LINKIT/DIYBOX/RAD/ARC/NONE` | $44,000 ($21,500-$94,000) | $29,000 / $15,000 | 15.8 (10.6-31.4) | 99.8 | 0.24 | NEW3PH | no (wire) |
| 6 | `CMT-USED/MIGWIRE/CMT/LINKIT/BOOTH/RAD/ARC/NONE` | $45,500 ($21,500-$99,500) | $28,500 / $17,000 | 13.1 (8.6-27.4) | 99.5 | 0.33 | NEW3PH | no (wire) |
| 7 | `MIGP/MIGWIRE/MIG/PRECSTAGE/BOOTH/NONE/ARC/NONE` | $46,000 ($23,500-$104,000) | $33,000 / $13,000 | 11.5 (6.3-24.0) | 99.0 | 0.56 | NEW208 | no (wire) |
| 8 | `MIGP/MIGWIRE/MIG/PRECSTAGE/DIYBOX/NONE/ARC/NONE` | $47,000 ($24,000-$102,000) | $34,000 / $13,000 | 12.7 (8.3-26.3) | 99.3 | 0.44 | NEW208 | no (wire) |
| 9 | `CMT-USED/MIGWIRE/CMT/LINKIT/BOOTH/PHX/ARC/NONE` | $48,000 ($24,500-$100,500) | $33,000 / $15,000 | 14.1 (9.5-28.9) | 99.5 | 0.32 | NEW3PH | no (wire) |
| 10 | `CMT-USED/MIGWIRE/CMT/LINKIT/SSGLOVEBOX/RAD/ARC/NONE` | $48,000 ($25,500-$97,000) | $33,000 / $15,000 | 14.8 (9.8-29.9) | 99.9 | 0.26 | NEW3PH | no (wire) |
| 11 | `MIGP/MIGWIRE/MIG/PRECSTAGE/SSGLOVEBOX/NONE/ARC/NONE` | $51,000 ($28,000-$105,500) | $38,000 / $13,000 | 11.7 (7.6-24.8) | 99.4 | 0.43 | NEW208 | no (wire) |
| 12 | `CMT-USED/MIGWIRE/CMT/PRECSTAGE/DIYBOX/RAD/ARC/NONE` | $54,500 ($29,500-$117,500) | $39,500 / $15,000 | 14.3 (9.4-29.2) | 99.8 | 0.24 | NEW3PH | no (wire) |
| 13 | `CMT-USED/MIGWIRE/CMT/PRECSTAGE/BOOTH/RAD/ARC/NONE` | $55,500 ($29,500-$123,500) | $38,500 / $17,000 | 12.5 (7.4-26.0) | 99.5 | 0.33 | NEW3PH | no (wire) |
| 14 | `CMT-USED/MIGWIRE/CMT/PRECSTAGE/SSGLOVEBOX/RAD/ARC/NONE` | $58,000 ($33,000-$120,500) | $43,000 / $15,000 | 13.3 (8.7-27.7) | 99.9 | 0.27 | NEW3PH | no (wire) |
| 15 | `CMT-NEW/MIGWIRE/CMT/LINKIT/DIYBOX/RAD/ARC/NONE` | $61,500 ($39,500-$107,500) | $46,500 / $15,000 | 14.0 (9.8-28.0) | 99.8 | 0.17 | NEW3PH | no (wire) |
| 16 | `CMT-NEW/MIGWIRE/CMT/LINKIT/BOOTH/RAD/ARC/NONE` | $63,000 ($40,000-$113,500) | $46,000 / $17,000 | 11.3 (7.8-23.9) | 99.5 | 0.27 | NEW3PH | no (wire) |
| 17 | `CMT-USED/MIGWIRE/CMT/PRECSTAGE/SSGLOVEBOX/PHX/ARC/NONE` | $63,000 ($36,500-$125,500) | $48,000 / $15,000 | 14.3 (9.6-29.2) | 99.9 | 0.26 | NEW3PH | no (wire) |
| 18 | `CMT-NEW/MIGWIRE/CMT/LINKIT/SSGLOVEBOX/RAD/ARC/NONE` | $65,500 ($43,500-$110,500) | $50,500 / $15,000 | 13.0 (9.1-26.5) | 99.9 | 0.20 | NEW3PH | no (wire) |
| 19 | `CMT-NEW/MIGWIRE/CMT/PRECSTAGE/DIYBOX/RAD/ARC/NONE` | $72,000 ($47,500-$131,500) | $57,000 / $15,000 | 12.5 (8.7-25.8) | 99.8 | 0.18 | NEW3PH | no (wire) |
| 20 | `CMT-NEW/MIGWIRE/CMT/PRECSTAGE/BOOTH/RAD/ARC/NONE` | $73,000 ($47,500-$137,000) | $56,000 / $17,000 | 11.0 (6.7-23.0) | 99.5 | 0.27 | NEW3PH | no (wire) |
| 21 | `CMT-NEW/MIGWIRE/CMT/PRECSTAGE/DIYBOX/RAD/ARC/HEAT400` | $75,500 ($48,500-$137,500) | $58,500 / $17,000 | 13.1 (9.2-26.6) | 99.8 | 0.17 | NEW3PH | no (wire) |
| 22 | `CMT-NEW/MIGWIRE/CMT/PRECSTAGE/SSGLOVEBOX/RAD/ARC/NONE` | $76,000 ($51,500-$134,500) | $61,000 / $15,000 | 11.5 (8.0-24.2) | 99.9 | 0.21 | NEW3PH | no (wire) |
| 23 | `CMT-NEW/MIGWIRE/CMT/PRECSTAGE/SSGLOVEBOX/RAD/ARC/HEAT400` | $79,000 ($52,500-$140,500) | $62,000 / $17,000 | 12.1 (8.4-25.1) | 99.9 | 0.20 | NEW3PH | no (wire) |

<!-- front-goal3_powder_gradient -->
53 configurations on the front; the 25 cheapest are shown, and all of them are in [`out/front_goal3_powder_gradient.csv`](out/front_goal3_powder_gradient.csv).

| # | Configuration (heat source / feed / head / motion / enclosure / cooling / safety / preheat) | Cost, expected (low-high) | Machine / facility + approvals, expected | Weeks, expected (low-high) | Density, % | Risk | Circuit | Powder / feeders |
|---|---|---|---|---|---|---|---|---|
| 1 | `IR800AC/POW2LAB/LABNOZ/LINKIT/DIYBOX/RAD/LASER/NONE` | $55,500 ($28,500-$119,000) | $42,500 / $12,500 | 32.7 (21.6-56.5) | 99.0 | 0.67 | 1PA35 | yes, 2 |
| 2 | `IR800AC/POW2LAB/CNCOAX/LINKIT/DIYBOX/RAD/LASER/NONE` | $58,500 ($30,500-$131,000) | $46,000 / $12,500 | 26.9 (17.8-46.8) | 99.2 | 0.50 | 1PA35 | yes, 2 |
| 3 | `IR800AC/POW2LAB/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400` | $62,000 ($31,500-$137,500) | $47,500 / $14,500 | 27.5 (18.2-47.8) | 99.4 | 0.41 | 1PA35 | yes, 2 |
| 4 | `IR800AC/POW2LAB/CNCOAX/LINKIT/SSGLOVEBOX/RAD/LASER/NONE` | $62,500 ($34,000-$134,000) | $50,000 / $12,500 | 25.9 (17.0-45.3) | 99.3 | 0.47 | 1PA35 | yes, 2 |
| 5 | `PTA/POW2LAB/PTA/LINKIT/DIYBOX/RAD/ARC/NONE` | $65,500 ($33,500-$152,500) | $47,500 / $18,000 | 25.3 (17.3-44.0) | 98.8 | 0.69 | NEW3PH | yes, 2 |
| 6 | `IR800AC/POW2LAB/CNCOAX/LINKIT/SSGLOVEBOX/RAD/LASER/HEAT400` | $66,000 ($35,500-$140,500) | $51,500 / $14,500 | 26.5 (17.5-46.2) | 99.5 | 0.40 | 1PA35 | yes, 2 |
| 7 | `PTA/POW2LAB/PTA/LINKIT/BOOTH/RAD/ARC/NONE` | $66,500 ($33,500-$158,500) | $46,500 / $20,000 | 22.6 (15.3-39.9) | 98.7 | 0.71 | NEW3PH | yes, 2 |
| 8 | `IR1500/POW2LAB/CNCOAX/LINKIT/DIYBOX/PHX/LASER/NONE` | $67,000 ($34,500-$144,500) | $51,000 / $16,000 | 27.9 (18.7-48.4) | 99.5 | 0.38 | NEW208 | yes, 2 |
| 9 | `IR800AC/POW2/CNCOAX/LINKIT/DIYBOX/RAD/LASER/NONE` | $68,500 ($36,000-$146,500) | $56,000 / $12,500 | 20.7 (13.4-37.0) | 99.3 | 0.38 | 1PA35 | yes, 2 |
| 10 | `IR1500/POW2LAB/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400` | $70,500 ($36,000-$150,500) | $52,500 / $18,000 | 28.5 (19.1-49.2) | 99.5 | 0.35 | NEW208 | yes, 2 |
| 11 | `IR1500/POW2LAB/CNCOAX/LINKIT/SSGLOVEBOX/PHX/LASER/NONE` | $71,000 ($38,500-$147,500) | $55,000 / $16,000 | 26.9 (17.9-46.9) | 99.6 | 0.39 | NEW208 | yes, 2 |
| 12 | `IR2000/POW2LAB/CNCOAX/LINKIT/DIYBOX/PHX/LASER/NONE` | $71,500 ($38,500-$148,000) | $55,500 / $16,000 | 27.9 (18.7-48.4) | 99.5 | 0.35 | NEW208 | yes, 2 |
| 13 | `IR800AC/POW2/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400` | $72,000 ($37,000-$152,500) | $57,500 / $14,500 | 21.3 (13.8-38.0) | 99.5 | 0.30 | 1PA35 | yes, 2 |
| 14 | `IR800AC/POW2/CNCOAX/LINKIT/SSGLOVEBOX/RAD/LASER/NONE` | $72,500 ($39,500-$149,500) | $59,500 / $12,500 | 19.7 (12.6-35.5) | 99.4 | 0.37 | 1PA35 | yes, 2 |
| 15 | `IR1500/POW2LAB/CNCOAX/LINKIT/SSGLOVEBOX/PHX/LASER/HEAT400` | $74,500 ($40,000-$154,000) | $56,500 / $18,000 | 27.5 (18.4-47.8) | 99.6 | 0.36 | NEW208 | yes, 2 |
| 16 | `IR2000/POW2LAB/CNCOAX/LINKIT/SSGLOVEBOX/PHX/LASER/NONE` | $75,000 ($42,000-$151,000) | $59,000 / $16,000 | 26.9 (17.9-46.9) | 99.6 | 0.36 | NEW208 | yes, 2 |
| 17 | `PTA/POW2/PTA/LINKIT/DIYBOX/RAD/ARC/NONE` | $75,500 ($39,000-$168,000) | $57,500 / $18,000 | 19.1 (12.9-34.1) | 98.9 | 0.62 | NEW3PH | yes, 2 |
| 18 | `IR800AC/POW2/CNCOAX/LINKIT/SSGLOVEBOX/RAD/LASER/HEAT400` | $76,000 ($41,000-$156,000) | $61,000 / $14,500 | 20.3 (13.1-36.5) | 99.6 | 0.30 | 1PA35 | yes, 2 |
| 19 | `PTA/POW2/PTA/LINKIT/BOOTH/RAD/ARC/NONE` | $76,500 ($39,000-$173,500) | $56,500 / $20,000 | 16.4 (10.9-30.1) | 98.8 | 0.65 | NEW3PH | yes, 2 |
| 20 | `IR1500/POW2/CNCOAX/LINKIT/DIYBOX/PHX/LASER/NONE` | $77,000 ($40,000-$160,000) | $61,000 / $16,000 | 21.7 (14.3-38.5) | 99.6 | 0.29 | NEW208 | yes, 2 |
| 21 | `IR800AC/POW2/CNCOAX/PRECSTAGE/DIYBOX/RAD/LASER/NONE` | $78,500 ($43,500-$170,000) | $66,000 / $12,500 | 19.2 (12.2-34.8) | 99.3 | 0.42 | 1PA35 | yes, 2 |
| 22 | `PTA/POW2/PTA/LINKIT/SSGLOVEBOX/RAD/ARC/NONE` | $79,500 ($42,500-$171,000) | $61,500 / $18,000 | 18.1 (12.2-32.7) | 99.0 | 0.61 | NEW3PH | yes, 2 |
| 23 | `IR1500/POW2/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400` | $80,500 ($41,500-$166,000) | $62,500 / $18,000 | 22.3 (14.7-39.5) | 99.6 | 0.25 | NEW208 | yes, 2 |
| 24 | `IR1500/POW2/CNCOAX/LINKIT/SSGLOVEBOX/PHX/LASER/NONE` | $81,000 ($44,000-$163,000) | $65,000 / $16,000 | 20.7 (13.5-37.0) | 99.7 | 0.30 | NEW208 | yes, 2 |
| 25 | `IR2000/POW2/CNCOAX/LINKIT/DIYBOX/PHX/LASER/NONE` | $81,000 ($44,000-$163,500) | $65,000 / $16,000 | 21.7 (14.3-38.5) | 99.6 | 0.25 | NEW208 | yes, 2 |

<!-- picks -->
| Goal | Pick (cheapest with expected density >= 99 % and risk <= 0.40) | Cost, expected (low-high) | Weeks, expected (low-high) | Density, % | Risk |
|---|---|---|---|---|---|
| Goal 1: dense Cu-alloy (NAB) wall | `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE` | $36,000 ($15,500-$80,500) | 11.5 (7.5-24.5) | 99.5 | 0.23 |
| Goal 2: dense pure-Cu wall | `CMT-USED/MIGWIRE/CMT/LINKIT/DIYBOX/RAD/ARC/NONE` | $44,000 ($21,500-$94,000) | 15.8 (10.6-31.4) | 99.8 | 0.24 |
| Goal 3: powder-fed, 2+ feeders (gradients) | `IR1500/POW2LAB/CNCOAX/LINKIT/DIYBOX/PHX/LASER/NONE` | $67,000 ($34,500-$144,500) | 27.9 (18.7-48.4) | 99.5 | 0.38 |

<!-- stats -->
622,080 combinations enumerated; 588,330 physically incompatible (feed, head, cooling or motion and enclosure don't fit); 33,750 checked by the safety gate, 24,096 fail it and 9,654 pass. Front sizes: goal 1, 20; goal 2, 23; goal 3, 53.