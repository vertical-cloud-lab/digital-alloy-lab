# Argon and fume screening for the copper DED routes

Written by `custom-ded/safety/gas_fume.py`. Room: CB 154 taken as 7 x 9 x 3.5 m = 220 m³ (estimate). Inputs and sources are in the script's header.

## A1. Instant release into the room (no ventilation)

| Release | Gas | O2 mixed | O2 if unmixed air is pushed out |
|---|---|---|---|
| size-300 argon cylinder (~336 ft3) | 9.5 m³ | 20.0 % | 20.0 % |
| two size-300 cylinders on a manifold | 19.0 m³ | 19.2 % | 19.1 % |
| 180 L liquid argon cylinder (~5,048 ft3 gas) | 142.9 m³ | 12.7 % | 7.4 % |
| 1 m3 argon-filled chamber opened | 1.0 m³ | 20.8 % | 20.8 % |

A cylinder can't make the whole room deficient, but a liquid cylinder can (below 19.5 % if more than 15 m³ escapes). Argon is 1.38 times as dense as air, so it pools low before it mixes; the numbers above are room averages, and a pit, a floor trench or the inside of a chamber can be far lower.

## A2. Continuous argon into the room

| Flow | ACH | O2 steady state | Time to 19.5 % | Time to 18 % | O2 after 8 h |
|---|---|---|---|---|---|
| laser DED nozzle (carrier + shield), estimate: 20 L/min | 0 | falls toward 0 (no fresh air) | 12.7 h | 27.4 h | 20.0 % |
| laser DED nozzle (carrier + shield), estimate: 20 L/min | 2 | 20.84 % | never | never | 20.8 % |
| laser DED nozzle (carrier + shield), estimate: 20 L/min | 6 | 20.88 % | never | never | 20.9 % |
| arc DED shielding + trailing shield, estimate: 30 L/min | 0 | falls toward 0 (no fresh air) | 8.5 h | 18.3 h | 19.6 % |
| arc DED shielding + trailing shield, estimate: 30 L/min | 2 | 20.82 % | never | never | 20.8 % |
| arc DED shielding + trailing shield, estimate: 30 L/min | 6 | 20.87 % | never | never | 20.9 % |
| atomizer purge (up to 100 L/min per the LPBF safety kit notes): 100 L/min | 0 | falls toward 0 (no fresh air) | 2.5 h | 5.5 h | 16.8 % |
| atomizer purge (up to 100 L/min per the LPBF safety kit notes): 100 L/min | 2 | 20.62 % | never | never | 20.6 % |
| atomizer purge (up to 100 L/min per the LPBF safety kit notes): 100 L/min | 6 | 20.81 % | never | never | 20.8 % |
| DED glovebox flow purge, estimate: 200 L/min | 0 | falls toward 0 (no fresh air) | 76 min | 2.7 h | 13.5 % |
| DED glovebox flow purge, estimate: 200 L/min | 2 | 20.35 % | never | never | 20.3 % |
| DED glovebox flow purge, estimate: 200 L/min | 6 | 20.71 % | never | never | 20.7 % |
| free-flowing cylinder through a failed regulator, estimate: 1000 L/min | 0 | falls toward 0 (no fresh air) | 15 min | 33 min | 2.4 % |
| free-flowing cylinder through a failed regulator, estimate: 1000 L/min | 2 | 18.40 % | 22 min | never | 18.4 % |
| free-flowing cylinder through a failed regulator, estimate: 1000 L/min | 6 | 19.99 % | never | never | 20.0 % |

With the room ventilated (2-6 ACH) no process flow takes the room average below 19.5 %. With the HVAC off (nights, setbacks, a fan failure), a 200 L/min chamber purge vented into the room gets there in about an hour and a free-flowing cylinder in minutes, so the purge and exhaust go to the building exhaust, not the room, and an O2 monitor closes the argon supply.

## A3. Argon to purge a chamber (flow purge, perfect mixing x 1.5)

| Chamber | to 1000 ppm O2 | to 100 ppm O2 | to 10 ppm O2 |
|---|---|---|---|
| 0.25 m³ glovebox | 2.0 m³ | 2.9 m³ | 3.7 m³ |
| 1 m³ glovebox | 8.0 m³ | 11.5 m³ | 14.9 m³ |
| 8 m³ walk-in cobot cell (2x2x2 m) | 64.1 m³ | 91.7 m³ | 119.4 m³ |

A size-300 cylinder holds 9.5 m³, so one cylinder purges a 1 m³ glovebox about once (to 100 ppm). Purging a walk-in cell is neither practical nor safe: a person must never enter an argon-filled enclosure, so a cobot cell uses local shielding (nozzle, trailing shield, a small tent) and not a purged room.

## B1. Fume: how much must be captured

Allowed escape into the room = limit x fresh air / K, with K = 5 (estimate) for imperfect mixing. Fume composition = alloy composition, with Mn enriched x3 (estimate).

| Route (fume rate, high) | CuNi 70/30: Cu vs OSHA PEL | CuNi 70/30: Ni vs NIOSH REL | CuNi 70/30: Mn vs ACGIH TLV | NAB: Cu vs OSHA PEL | NAB: Ni vs NIOSH REL | NAB: Mn vs ACGIH TLV |
|---|---|---|---|---|---|---|
| laser powder DED, 1-2 kW (0.3 g/min) | 99.8 % (207.0 mg/min in, 0.44 allowed) | 99.9 % (90.0 mg/min in, 0.07 allowed) | 98.6 % (6.3 mg/min in, 0.09 allowed) | 99.8 % (243.0 mg/min in, 0.44 allowed) | 99.5 % (13.5 mg/min in, 0.07 allowed) | 99.2 % (11.7 mg/min in, 0.09 allowed) |
| GTAW (0.05 g/min) | 98.7 % (34.5 mg/min in, 0.44 allowed) | 99.6 % (15.0 mg/min in, 0.07 allowed) | 91.6 % (1.1 mg/min in, 0.09 allowed) | 98.9 % (40.5 mg/min in, 0.44 allowed) | 97.1 % (2.2 mg/min in, 0.07 allowed) | 95.5 % (1.9 mg/min in, 0.09 allowed) |
| PTA powder/wire DED, 100-200 A (0.1 g/min) | 99.4 % (69.0 mg/min in, 0.44 allowed) | 99.8 % (30.0 mg/min in, 0.07 allowed) | 95.8 % (2.1 mg/min in, 0.09 allowed) | 99.5 % (81.0 mg/min in, 0.44 allowed) | 98.5 % (4.5 mg/min in, 0.07 allowed) | 97.7 % (3.9 mg/min in, 0.09 allowed) |
| pulsed GMAW / CMT wire DED, 120-200 A (0.4 g/min) | 99.8 % (276.0 mg/min in, 0.44 allowed) | 99.9 % (120.0 mg/min in, 0.07 allowed) | 99.0 % (8.4 mg/min in, 0.09 allowed) | 99.9 % (324.0 mg/min in, 0.44 allowed) | 99.6 % (18.0 mg/min in, 0.07 allowed) | 99.4 % (15.6 mg/min in, 0.09 allowed) |

Every route needs the fume captured at the source (or the process sealed in a chamber) with well over 99 % efficiency for Ni-bearing alloys against the NIOSH REL; general room ventilation alone can't do it. A sealed laser-DED chamber exhausted through a HEPA filter to the building exhaust meets it; an open arc on a cobot needs an extracting torch plus a hood or a ventilated enclosure.

## B2. Capture hood and enclosure airflow

| Case | Airflow |
|---|---|
| flanged hood, 300 cm² face, arc at 15 cm, 100 fpm | 207 CFM (351 m³/h) |
| flanged hood, 600 cm² face, arc at 15 cm, 100 fpm | 231 CFM (392 m³/h) |
| flanged hood, 300 cm² face, arc at 30 cm, 100 fpm | 754 CFM (1281 m³/h) |
| flanged hood, 600 cm² face, arc at 30 cm, 100 fpm | 778 CFM (1322 m³/h) |
| ventilated arc enclosure, 0.05 m² of openings at 100 fpm inflow | 54 CFM |
| ventilated arc enclosure, 0.2 m² of openings at 100 fpm inflow | 216 CFM |
| sealed argon chamber exhaust = purge flow 20 L/min | 0.7 CFM |
| sealed argon chamber exhaust = purge flow 200 L/min | 7.1 CFM |

HEPA (99.97 % at 0.3 µm, higher for the ultrafine fume) after a spark arrestor and pre-filter cuts each element's escape by a factor of about 3,000, which puts every case in B1 under its allowed escape (per element, out/gas_fume.csv) if the hood or enclosure catches the fume in the first place. Ducting the exhaust out of the building is still the better choice, because the same duct carries the argon.

