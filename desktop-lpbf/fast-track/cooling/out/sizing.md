# Fast-track cooling: sizing (cooling.py)

Written by `cooling.py`; every input is in the script with its source or marked as an estimate. Building-water figures are assumptions until Facilities answers [`../../day0/chilled-water-questions.md`](../../day0/chilled-water-questions.md).

## 1. Heat loads by configuration

| Configuration | Laser | Needs water | Occasional (power checks) | Heat to water, W (typ / high) | Peak with the dump, W | Flow, L/min (peak) | Tightest inlet window, °C | Lowest pressure limit, bar | Laser heat to the room, W |
|---|---|---|---|---|---|---|---|---|---|
| FT-0 | IPG YLR-400-SM-EOS (400 W, L1 and L1d; 6U, water in/out on the back) | IPG YLR-400-SM-EOS, SCANLAB hurrySCAN 25 | Beam dump for the power check | 1,060 / 1,790 | 2,290 | 8.5 (10.5) | 21–25 | 3.5 | 0 |
| FT-1 | IPG YLR-400-SM-EOS (400 W, L1 and L1d; 6U, water in/out on the back) | IPG YLR-400-SM-EOS, SCANLAB hurrySCAN 25 | Beam dump for the power check | 1,060 / 1,790 | 2,290 | 8.5 (10.5) | 21–25 | 3.5 | 0 |
| FT-1T3 | IPG YLR-400-SM-EOS (400 W, L1 and L1d; 6U, water in/out on the back) | IPG YLR-400-SM-EOS, SCANLAB hurrySCAN 25 | Beam dump for the power check | 1,060 / 1,790 | 2,290 | 8.5 (10.5) | 21–25 | 3.5 | 0 |
| FT-1V | IPG YLR-400-SM-EOS (400 W, L1 and L1d; 6U, water in/out on the back) | IPG YLR-400-SM-EOS, SCANLAB hurrySCAN 25 | Beam dump for the power check | 1,060 / 1,790 | 2,290 | 8.5 (10.5) | 21–25 | 3.5 | 0 |
| 120 V option (L1v1) | IPG YLR-300-AC (300 W, air-cooled; the 120 V option L1v1) | SCANLAB hurrySCAN 25 | Beam dump for the power check | 60 / 190 | 690 | 5 (7) | 15–35 | 4 | 700 |
| 400-500 W water-cooled | IPG YLR-500-WC (500 W, water-cooled) | IPG YLR-500-WC, SCANLAB hurrySCAN 25 | Beam dump for the power check | 1,260 / 1,390 | 1,890 | 8.5 (10.5) | 21–25 | 3.5 | 0 |

Per device (the sources are in `cooling.py`'s `DEVICES` and in README.md §1):

| Device | Heat to water, W (typ / high) | Flow, L/min | Inlet, °C (min / typ / max) | Pressure, bar | Water |
|---|---|---|---|---|---|
| IPG YLR-500-WC (500 W, water-cooled) | 1,200 / 1,200 | 3.5 | 21 / 22 / 25 | 1.5–3.5 | tap or DI water; inlet always above the dew point |
| IPG YLR-400-WC (400 W, water-cooled; three on eBay, L1h; a new one, L1i) | 1,200 / 1,200 | 3.5 | 21 / 22 / 25 | 1.5–3.5 | as the YLR-500-WC (no sheet of its own found) |
| IPG YLR-400-SM-EOS (400 W, L1 and L1d; 6U, water in/out on the back) | 1,000 / 1,600 | 3.5 | 21 / 22 / 25 | 1.5–3.5 | not published for this model: plan for the YLR-500-WC's (tap or DI) |
| SPI redPOWER R4 / HS 400 W (water-cooled; L1j, L1f) | 1,300 / 1,600 | 4 | 15 / 22 / 35 | 1–4 | SPI's R4 manual was not read; a summary of SPI's PRISM manual says DI water is not permitted (unverified): use distilled water with an inhibitor |
| Raycus RFL-C500 (PRC; 500 W, water-cooled; for scale only, decisions.md item 3) | 2,000 / 2,000 | 8 | 24.5 / 25 / 29.5 | 1–7 | purified water with about 10 % alcohol, filtered; its QBH head: 0.5 L/min, < 2 bar, deionized water |
| IPG YLR-300-AC (300 W, air-cooled; the 120 V option L1v1) | 0 / 0 | 0 | – | – | none (air-cooled) |
| SCANLAB hurrySCAN 25 (L3): entrance aperture, electronics and galvos | 60 / 190 | 5 | 15 / 22 / 35 | 0–4 | not published (SCANLAB) |
| Beam dump for the power check (L9: EKSMA 990-0820 = Standa 10BDWC01-2) | 400 / 500 | 2 | 5 / 22 / 35 | 0–4 | not published |
| Water-cooled deck (option only; README section 3.5) | 150 / 200 | 1.5 | 15 / 22 / 35 | 0–4 | any (our part) |

## 2. Dew point (Magnus formula)

| Room, °C | 20 % RH | 30 % RH | 40 % RH | 50 % RH | 60 % RH | 70 % RH |
|---|---|---|---|---|---|---|
| 20 | -3.7 | 1.9 | 6.0 | 9.3 | 12.0 | 14.4 |
| 22 | -2.0 | 3.6 | 7.8 | 11.1 | 13.9 | 16.3 |
| 24 | -0.3 | 5.4 | 9.6 | 12.9 | 15.8 | 18.2 |
| 26 | 1.3 | 7.1 | 11.4 | 14.8 | 17.6 | 20.1 |

The loop's set point is 22 °C with a low trip at 20.5 °C. At the atomizer maker's 70 % RH limit the dew point is 16.3 °C at 22 °C and 20.1 °C at 26 °C, so the loop's water stays 0.4 K or more above it even at its trip. The building side (5.5–10 °C) is below the dew point above about 30–45 % RH, so it is insulated (§6).

## 3. Brazed-plate heat exchanger and the building water it draws

Duda Energy B3-12A, Kumar's chevron correlations (β = 60°), counterflow ε-NTU. The loop's supply is held at 22 °C. 'Half U' is the same with the heat-transfer coefficient halved, as a check on the correlations. The design uses 40 plates; 20 are shown for comparison (all of 20, 30, 40 and 50 are in `out/bphe.csv`).

| Case | Load, W | Loop flow, L/min | Plates | Building supply, °C | Building flow, L/min | … with half U | Building return, °C | Loop return, °C | U, W/m²K | ΔP loop side, bar |
|---|---|---|---|---|---|---|---|---|---|---|
| water-cooled laser, design | 2,500 | 11 | 20 | 7 | 4.17 | 19.35 | 15.6 | 25.3 | 952 | 0.010 |
| water-cooled laser, design | 2,500 | 11 | 40 | 5.5 | 2.50 | 5.96 | 19.8 | 25.3 | 548 | 0.007 |
| water-cooled laser, design | 2,500 | 11 | 40 | 7 | 2.82 | 7.29 | 19.7 | 25.3 | 575 | 0.007 |
| water-cooled laser, design | 2,500 | 11 | 40 | 10 | 3.78 | 12.48 | 19.5 | 25.3 | 643 | 0.007 |
| water-cooled laser, steady build | 1,400 | 8.5 | 20 | 7 | 1.72 | 4.71 | 18.6 | 24.4 | 671 | 0.006 |
| water-cooled laser, steady build | 1,400 | 8.5 | 40 | 5.5 | 1.23 | 2.06 | 21.7 | 24.4 | 407 | 0.004 |
| water-cooled laser, steady build | 1,400 | 8.5 | 40 | 7 | 1.37 | 2.40 | 21.6 | 24.4 | 427 | 0.004 |
| water-cooled laser, steady build | 1,400 | 8.5 | 40 | 10 | 1.76 | 3.52 | 21.4 | 24.4 | 475 | 0.004 |
| air-cooled laser: head + dump | 600 | 7 | 20 | 7 | 0.60 | 0.94 | 21.3 | 23.2 | 439 | 0.004 |
| air-cooled laser: head + dump | 600 | 7 | 40 | 5.5 | 0.49 | 0.59 | 22.9 | 23.2 | 314 | 0.003 |
| air-cooled laser: head + dump | 600 | 7 | 40 | 7 | 0.54 | 0.67 | 22.8 | 23.2 | 322 | 0.003 |
| air-cooled laser: head + dump | 600 | 7 | 40 | 10 | 0.68 | 0.92 | 22.6 | 23.2 | 342 | 0.003 |
| air-cooled laser: head only | 190 | 5 | 20 | 7 | 0.18 | 0.19 | 22.5 | 22.5 | 303 | 0.002 |
| air-cooled laser: head only | 190 | 5 | 40 | 5.5 | 0.16 | 0.16 | 22.5 | 22.5 | 227 | 0.002 |
| air-cooled laser: head only | 190 | 5 | 40 | 7 | 0.17 | 0.18 | 22.5 | 22.5 | 233 | 0.002 |
| air-cooled laser: head only | 190 | 5 | 40 | 10 | 0.22 | 0.22 | 22.5 | 22.5 | 248 | 0.002 |

A dash means that plate count can't hold the set point within 30 L/min of building water.

The warmest building supply that still holds 22 °C (40 plates):

| Case | Load, W | Building flow allowed, L/min | Warmest supply, °C | … with half U |
|---|---|---|---|---|
| water-cooled laser, design | 2,500 | 4 | 10.5 | 1.6 |
| water-cooled laser, design | 2,500 | 8 | 14.7 | 7.6 |
| water-cooled laser, steady build | 1,400 | 4 | 15.7 | 10.8 |
| water-cooled laser, steady build | 1,400 | 8 | 18.0 | 13.9 |
| air-cooled laser: head + dump | 600 | 4 | 19.4 | 17.2 |
| air-cooled laser: head + dump | 600 | 8 | 20.3 | 18.5 |
| air-cooled laser: head only | 190 | 4 | 21.2 | 20.5 |
| air-cooled laser: head only | 190 | 8 | 21.5 | 20.9 |

## 4. The building side: control valve, lines and the atomizer

Route from the atomizer's chilled-water valves to the skid: 8.7 m each way (cad/out/cooling-route.json). Design duty 2,500 W at a 7 °C supply: 2.82 L/min of building water (7.29 L/min with half U), returning at 19.7 °C. Parts in series with the control valve are taken as Kv values (strainer 7, solenoid 3.5, globe 2.5, rotameter 3, check 6, balls 20; estimates for their class). The control valve is the Belimo B209 (1/2 in., Cv 0.8), Kv 0.69.

| Case | Supply − return at the tap, bar | Building flow, L/min | Line (both ways), m | Line ΔP, bar | Heat exchanger ΔP, bar | Other parts ΔP, bar | Left for the valve, bar | Kv needed | Valve opening (share of its Kv) | Lowest tap ΔP that works, bar |
|---|---|---|---|---|---|---|---|---|---|---|
| correlation U | 0.3 | 2.82 | 17.3 | 0.017 | 0.001 | 0.012 | 0.271 | 0.33 | 47 % | 0.089 |
| correlation U | 0.7 | 2.82 | 17.3 | 0.017 | 0.001 | 0.012 | 0.671 | 0.21 | 30 % | 0.089 |
| correlation U | 1.5 | 2.82 | 17.3 | 0.017 | 0.001 | 0.012 | 1.471 | 0.14 | 20 % | 0.089 |
| half U | 0.3 | 7.29 | 17.3 | 0.091 | 0.003 | 0.077 | 0.128 | 1.22 | 176 % | 0.571 |
| half U | 0.7 | 7.29 | 17.3 | 0.091 | 0.003 | 0.077 | 0.528 | 0.60 | 87 % | 0.571 |
| half U | 1.5 | 7.29 | 17.3 | 0.091 | 0.003 | 0.077 | 1.328 | 0.38 | 55 % | 0.571 |

With the in-stock ASCO 8210G002 in place of the Burkert solenoid, which needs 0.34 bar (5 psi) across itself (ASCO's catalog), the lowest tap ΔP that works is 0.43 bar (0.90 bar with half U).

The atomizer takes 15 L/min for 10 kW (a 9.5 K rise). At the design duty the fast track adds 2.82 L/min, 19 % of the atomizer's flow and 25 % of its heat. If both come off the same branch, the branch's own friction loss rises by about 41 % while both run (flow squared). A globe valve on our supply, set once against the rotameter, caps our draw so the atomizer always gets its share.

## 5. The loop side: pump and pressures

**Water-cooled laser (Procon with a bypass valve; a relief valve as the backstop):**

| Item | Value |
|---|---|
| Branch flows | laser 4.5, head 5, dump 2 L/min (total 11.5) |
| Laser inlet held at | 2 bar (IPG: 1.5–3.5) |
| Manifold | 2.06 bar |
| Filter, heat exchanger, skid hose | 0.1 + 0.008 + 0.115 bar |
| Pump outlet | 2.28 bar; relief set at 3.1 bar (under IPG's 3.5 bar and SCANLAB's 4 bar) |
| Pump | Procon 115B190F31XX rotary-vane pump (190 gph) on a 1/4 hp 115 V motor (Procon 803) |
| Pump flow at that pressure | 12.2 L/min; 0.7 L/min goes back through the bypass (2.7 with the dump valved off) |
| Hydraulic power; shaft power | 46 W; 0.13 bhp from the catalog |
| Motor | 0.25 hp, 250–400 W in (estimate), 3.5–5 A at 115 V |

**Air-cooled laser (head and dump only): could a 24 V D5 do it?**

| Item | Value |
|---|---|
| Flow | 7 L/min (head 5, dump 2) |
| Head branch; dump branch | 0.236; 0.483 bar |
| Filter, heat exchanger, skid hose | 0.1 + 0.003 + 0.045 bar |
| The pump must give | 0.631 bar; a D5 gives 0.32 bar at 7 L/min (not enough) |
| Head only (no dump) | needs 0.356 bar; the D5 gives 0.353 at 5 L/min |

So the loop uses the Procon in every configuration.

## 6. Riding through a loss of building water; insulation

Loop water 16.62 L. With no building water the loop warms from 22 °C to the 25.5 °C trip in:

| Load | K/min | Minutes to the trip |
|---|---|---|
| design 2.5 kW | 2.16 | 1.6 |
| steady build 1.4 kW | 1.21 | 2.9 |
| air-cooled laser 0.2 kW | 0.16 | 21.3 |

Outer surface of a 3/4 in. PEX line at 5.5 °C in a 24 °C room (elastomeric foam, k 0.036 W/m K, h 7 W/m²K):

| Insulation wall, mm | Surface, °C | Dry at 60 % RH (dew point 15.8 °C) | Dry at 70 % RH (18.2 °C) |
|---|---|---|---|
| 0 | 5.5 | no | no |
| 6 | 16.4 | yes | no |
| 10 | 18.9 | yes | yes |
| 13 | 20.0 | yes | yes |
| 19 | 21.3 | yes | yes |
| 25 | 22.0 | yes | yes |

## 7. Heat into the room

Chiller: load × (1 + 1/COP), COP 2.5 (estimate). Building loop: the pump's input. 'Enclosure rise' is the air temperature rise if all of it went into the dehumidifier's 337 CFM stream (a worst case; the room's HVAC takes it in practice).

| Configuration | Laser to the air, W | Water load, W | Building loop, W | Chiller, W (peak) | Radiator cooler, W | Enclosure rise: building / chiller, K |
|---|---|---|---|---|---|---|
| FT-0 | 0 | 1,790 | 325 | 2,506 (3,206) | – | 2 / 15.7 |
| FT-1 | 0 | 1,790 | 325 | 2,506 (3,206) | – | 2 / 15.7 |
| FT-1T3 | 0 | 1,790 | 325 | 2,506 (3,206) | – | 2 / 15.7 |
| FT-1V | 0 | 1,790 | 325 | 2,506 (3,206) | – | 2 / 15.7 |
| 120 V option (L1v1) | 700 | 190 | 1,025 | 966 (1,666) | 950 | 6.4 / 6 |
| 400-500 W water-cooled | 0 | 1,390 | 325 | 1,946 (2,646) | – | 2 / 12.2 |

## 8. Against buying a chiller

The loop's parts come to $3,472 (34 lines of `parts-loop.csv`, about $3,500), plus Facilities' tie-in at $500-2,000 (estimate). A chiller that needs its own circuit carries $500-2,000 for it (estimate). Costs are rounded to the nearest $500. 'Room, W' is the heat into the room: the laser's own share if it's air-cooled, plus the water load times (1 + 1/COP) for a chiller (COP 2.5), or the pump's input for the building loop.

**FT-0**

| Option | Covers it? | Cost, $ | Circuit | Room, W | Lead time |
|---|---|---|---|---|---|
| building loop (this design) | yes: holds 22 C up to a 10.5 C building supply at 4 L/min | 4,000-5,500 | none new: the pump (5 A) on any 120 V outlet; valve, solenoid and controller on the 24 V supply | 325 | parts in stock except the Burkert solenoid (made to order); Facilities' approval and tie-in unknown |
| TEYU CW-3000DG (radiator and fan, no compressor) | no: water at 60 C in a 24 C room, over the 25 C limit; 70 C with the dump running (short power checks only); pump 1 bar < 1.5 bar minimum; 6 L/min < 8.5 L/min | under 500 | any 120 V outlet | 1,850 | Sign-In Global: US or China warehouse, no quantity shown |
| TEYU CW-5000DI (compressor, 110 V) | no: 750 W < 1,790 W | 500 | any 120 V outlet with 6 A spare (inrush 10-15 A) | 2,506 | '3-5 days stock up time' |
| TEYU CW-5200DHTY (compressor, 110 V) | no: 1,430 W < 1,790 W; pump 1.2 bar < 1.5 bar minimum; 8 L/min < 8.5 L/min | 500 | a 120 V outlet with 9 A spare; best its own 15 A circuit | 2,506 | US warehouse, ships in 24 h |
| TEYU CW-6000DN (compressor, 110 V) | yes: covers it | 2,000-4,500 | a dedicated 120 V 20 A circuit (or larger, by its nameplate) | 2,506 | not read (the 220 V unit is stocked in the US) |
| TEYU CWFL-500BN (two loops, 220-240 V 60 Hz) | yes: under the 2,290 W peak with the dump (short checks only) | 2,000-3,500 | a 240 V circuit; panel 1PA is most likely 208 V, under its range | 2,506 | add-to-cart shown, no quantity |
| TEYU CWFL-500DN (two loops, 110 V) | yes: under the 2,290 W peak with the dump (short checks only) | 2,000-3,500 | a dedicated 120 V 30 A circuit (25.1 A) | 2,506 | not read |
| Thermo ThermoFlex 1400, used (P1 pump) | no: 1,400 W < 1,790 W; 8 L/min < 8.5 L/min | 2,000-4,000 | a dedicated 120 V 20 A circuit (14.6 A) | 2,506 | used one-offs |

**FT-1**

| Option | Covers it? | Cost, $ | Circuit | Room, W | Lead time |
|---|---|---|---|---|---|
| building loop (this design) | yes: holds 22 C up to a 10.5 C building supply at 4 L/min | 4,000-5,500 | none new: the pump (5 A) on any 120 V outlet; valve, solenoid and controller on the 24 V supply | 325 | parts in stock except the Burkert solenoid (made to order); Facilities' approval and tie-in unknown |
| TEYU CW-3000DG (radiator and fan, no compressor) | no: water at 60 C in a 24 C room, over the 25 C limit; 70 C with the dump running (short power checks only); pump 1 bar < 1.5 bar minimum; 6 L/min < 8.5 L/min | under 500 | any 120 V outlet | 1,850 | Sign-In Global: US or China warehouse, no quantity shown |
| TEYU CW-5000DI (compressor, 110 V) | no: 750 W < 1,790 W | 500 | any 120 V outlet with 6 A spare (inrush 10-15 A) | 2,506 | '3-5 days stock up time' |
| TEYU CW-5200DHTY (compressor, 110 V) | no: 1,430 W < 1,790 W; pump 1.2 bar < 1.5 bar minimum; 8 L/min < 8.5 L/min | 500 | a 120 V outlet with 9 A spare; best its own 15 A circuit | 2,506 | US warehouse, ships in 24 h |
| TEYU CW-6000DN (compressor, 110 V) | yes: covers it | 2,000-4,500 | a dedicated 120 V 20 A circuit (or larger, by its nameplate) | 2,506 | not read (the 220 V unit is stocked in the US) |
| TEYU CWFL-500BN (two loops, 220-240 V 60 Hz) | yes: under the 2,290 W peak with the dump (short checks only) | 2,000-3,500 | a 240 V circuit; panel 1PA is most likely 208 V, under its range | 2,506 | add-to-cart shown, no quantity |
| TEYU CWFL-500DN (two loops, 110 V) | yes: under the 2,290 W peak with the dump (short checks only) | 2,000-3,500 | a dedicated 120 V 30 A circuit (25.1 A) | 2,506 | not read |
| Thermo ThermoFlex 1400, used (P1 pump) | no: 1,400 W < 1,790 W; 8 L/min < 8.5 L/min | 2,000-4,000 | a dedicated 120 V 20 A circuit (14.6 A) | 2,506 | used one-offs |

**FT-1T3**

| Option | Covers it? | Cost, $ | Circuit | Room, W | Lead time |
|---|---|---|---|---|---|
| building loop (this design) | yes: holds 22 C up to a 10.5 C building supply at 4 L/min | 4,000-5,500 | none new: the pump (5 A) on any 120 V outlet; valve, solenoid and controller on the 24 V supply | 325 | parts in stock except the Burkert solenoid (made to order); Facilities' approval and tie-in unknown |
| TEYU CW-3000DG (radiator and fan, no compressor) | no: water at 60 C in a 24 C room, over the 25 C limit; 70 C with the dump running (short power checks only); pump 1 bar < 1.5 bar minimum; 6 L/min < 8.5 L/min | under 500 | any 120 V outlet | 1,850 | Sign-In Global: US or China warehouse, no quantity shown |
| TEYU CW-5000DI (compressor, 110 V) | no: 750 W < 1,790 W | 500 | any 120 V outlet with 6 A spare (inrush 10-15 A) | 2,506 | '3-5 days stock up time' |
| TEYU CW-5200DHTY (compressor, 110 V) | no: 1,430 W < 1,790 W; pump 1.2 bar < 1.5 bar minimum; 8 L/min < 8.5 L/min | 500 | a 120 V outlet with 9 A spare; best its own 15 A circuit | 2,506 | US warehouse, ships in 24 h |
| TEYU CW-6000DN (compressor, 110 V) | yes: covers it | 2,000-4,500 | a dedicated 120 V 20 A circuit (or larger, by its nameplate) | 2,506 | not read (the 220 V unit is stocked in the US) |
| TEYU CWFL-500BN (two loops, 220-240 V 60 Hz) | yes: under the 2,290 W peak with the dump (short checks only) | 2,000-3,500 | a 240 V circuit; panel 1PA is most likely 208 V, under its range | 2,506 | add-to-cart shown, no quantity |
| TEYU CWFL-500DN (two loops, 110 V) | yes: under the 2,290 W peak with the dump (short checks only) | 2,000-3,500 | a dedicated 120 V 30 A circuit (25.1 A) | 2,506 | not read |
| Thermo ThermoFlex 1400, used (P1 pump) | no: 1,400 W < 1,790 W; 8 L/min < 8.5 L/min | 2,000-4,000 | a dedicated 120 V 20 A circuit (14.6 A) | 2,506 | used one-offs |

**FT-1V**

| Option | Covers it? | Cost, $ | Circuit | Room, W | Lead time |
|---|---|---|---|---|---|
| building loop (this design) | yes: holds 22 C up to a 10.5 C building supply at 4 L/min | 4,000-5,500 | none new: the pump (5 A) on any 120 V outlet; valve, solenoid and controller on the 24 V supply | 325 | parts in stock except the Burkert solenoid (made to order); Facilities' approval and tie-in unknown |
| TEYU CW-3000DG (radiator and fan, no compressor) | no: water at 60 C in a 24 C room, over the 25 C limit; 70 C with the dump running (short power checks only); pump 1 bar < 1.5 bar minimum; 6 L/min < 8.5 L/min | under 500 | any 120 V outlet | 1,850 | Sign-In Global: US or China warehouse, no quantity shown |
| TEYU CW-5000DI (compressor, 110 V) | no: 750 W < 1,790 W | 500 | any 120 V outlet with 6 A spare (inrush 10-15 A) | 2,506 | '3-5 days stock up time' |
| TEYU CW-5200DHTY (compressor, 110 V) | no: 1,430 W < 1,790 W; pump 1.2 bar < 1.5 bar minimum; 8 L/min < 8.5 L/min | 500 | a 120 V outlet with 9 A spare; best its own 15 A circuit | 2,506 | US warehouse, ships in 24 h |
| TEYU CW-6000DN (compressor, 110 V) | yes: covers it | 2,000-4,500 | a dedicated 120 V 20 A circuit (or larger, by its nameplate) | 2,506 | not read (the 220 V unit is stocked in the US) |
| TEYU CWFL-500BN (two loops, 220-240 V 60 Hz) | yes: under the 2,290 W peak with the dump (short checks only) | 2,000-3,500 | a 240 V circuit; panel 1PA is most likely 208 V, under its range | 2,506 | add-to-cart shown, no quantity |
| TEYU CWFL-500DN (two loops, 110 V) | yes: under the 2,290 W peak with the dump (short checks only) | 2,000-3,500 | a dedicated 120 V 30 A circuit (25.1 A) | 2,506 | not read |
| Thermo ThermoFlex 1400, used (P1 pump) | no: 1,400 W < 1,790 W; 8 L/min < 8.5 L/min | 2,000-4,000 | a dedicated 120 V 20 A circuit (14.6 A) | 2,506 | used one-offs |

**120 V option (L1v1)**

| Option | Covers it? | Cost, $ | Circuit | Room, W | Lead time |
|---|---|---|---|---|---|
| building loop (this design) | yes: holds 22 C up to a 19.4 C building supply at 4 L/min | 4,000-5,500 | none new: the pump (5 A) on any 120 V outlet; valve, solenoid and controller on the 24 V supply | 1,025 | parts in stock except the Burkert solenoid (made to order); Facilities' approval and tie-in unknown |
| TEYU CW-3000DG (radiator and fan, no compressor) | yes: 38 C with the dump running (short power checks only) | under 500 | any 120 V outlet | 950 | Sign-In Global: US or China warehouse, no quantity shown |
| TEYU CW-5000DI (compressor, 110 V) | yes: covers it | 500 | any 120 V outlet with 6 A spare (inrush 10-15 A) | 966 | '3-5 days stock up time' |
| TEYU CW-5200DHTY (compressor, 110 V) | yes: covers it | 500 | a 120 V outlet with 9 A spare; best its own 15 A circuit | 966 | US warehouse, ships in 24 h |
| TEYU CW-6000DN (compressor, 110 V) | yes: covers it | 2,000-4,500 | a dedicated 120 V 20 A circuit (or larger, by its nameplate) | 966 | not read (the 220 V unit is stocked in the US) |
| TEYU CWFL-500BN (two loops, 220-240 V 60 Hz) | yes: covers it | 2,000-3,500 | a 240 V circuit; panel 1PA is most likely 208 V, under its range | 966 | add-to-cart shown, no quantity |
| TEYU CWFL-500DN (two loops, 110 V) | yes: covers it | 2,000-3,500 | a dedicated 120 V 30 A circuit (25.1 A) | 966 | not read |
| Thermo ThermoFlex 1400, used (P1 pump) | yes: covers it | 2,000-4,000 | a dedicated 120 V 20 A circuit (14.6 A) | 966 | used one-offs |

**400-500 W water-cooled**

| Option | Covers it? | Cost, $ | Circuit | Room, W | Lead time |
|---|---|---|---|---|---|
| building loop (this design) | yes: holds 22 C up to a 10.5 C building supply at 4 L/min | 4,000-5,500 | none new: the pump (5 A) on any 120 V outlet; valve, solenoid and controller on the 24 V supply | 325 | parts in stock except the Burkert solenoid (made to order); Facilities' approval and tie-in unknown |
| TEYU CW-3000DG (radiator and fan, no compressor) | no: water at 52 C in a 24 C room, over the 25 C limit; 62 C with the dump running (short power checks only); pump 1 bar < 1.5 bar minimum; 6 L/min < 8.5 L/min | under 500 | any 120 V outlet | 1,450 | Sign-In Global: US or China warehouse, no quantity shown |
| TEYU CW-5000DI (compressor, 110 V) | no: 750 W < 1,390 W | 500 | any 120 V outlet with 6 A spare (inrush 10-15 A) | 1,946 | '3-5 days stock up time' |
| TEYU CW-5200DHTY (compressor, 110 V) | no: under the 1,890 W peak with the dump (short checks only); pump 1.2 bar < 1.5 bar minimum; 8 L/min < 8.5 L/min | 500 | a 120 V outlet with 9 A spare; best its own 15 A circuit | 1,946 | US warehouse, ships in 24 h |
| TEYU CW-6000DN (compressor, 110 V) | yes: covers it | 2,000-4,500 | a dedicated 120 V 20 A circuit (or larger, by its nameplate) | 1,946 | not read (the 220 V unit is stocked in the US) |
| TEYU CWFL-500BN (two loops, 220-240 V 60 Hz) | yes: under the 1,890 W peak with the dump (short checks only) | 2,000-3,500 | a 240 V circuit; panel 1PA is most likely 208 V, under its range | 1,946 | add-to-cart shown, no quantity |
| TEYU CWFL-500DN (two loops, 110 V) | yes: under the 1,890 W peak with the dump (short checks only) | 2,000-3,500 | a dedicated 120 V 30 A circuit (25.1 A) | 1,946 | not read |
| Thermo ThermoFlex 1400, used (P1 pump) | no: under the 1,890 W peak with the dump (short checks only); 8 L/min < 8.5 L/min | 2,000-4,000 | a dedicated 120 V 20 A circuit (14.6 A) | 1,946 | used one-offs |
