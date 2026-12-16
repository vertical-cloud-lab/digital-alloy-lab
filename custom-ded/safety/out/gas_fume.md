# Argon and fume screening for the copper DED routes

Written by `custom-ded/safety/gas_fume.py`. Room: CB 154 taken as 7 x 9 x 3.5 m = 206 m³ (estimate). Inputs and sources are in the script's header.

## A1. Instant release into the room (no ventilation)

| Release | Gas | Space | O2 mixed | O2 if unmixed air is pushed out |
|---|---|---|---|---|
| size-300 argon cylinder (~336 ft3) | 9.5 m³ | CB 154 (206 m3) | 20.0 % | 19.9 % |
| size-300 argon cylinder (~336 ft3) | 9.5 m³ | containment enclosure (37 m3) | 16.6 % | 15.5 % |
| two size-300 cylinders on a manifold | 19.0 m³ | CB 154 (206 m3) | 19.1 % | 19.0 % |
| two size-300 cylinders on a manifold | 19.0 m³ | containment enclosure (37 m3) | 13.8 % | 10.1 % |
| 180 L liquid argon cylinder (~5,048 ft3 gas) | 142.9 m³ | CB 154 (206 m3) | 12.3 % | 6.4 % |
| 180 L liquid argon cylinder (~5,048 ft3 gas) | 142.9 m³ | containment enclosure (37 m3) | 4.3 % | 0.0 % |
| 1 m3 argon-filled chamber opened | 1.0 m³ | CB 154 (206 m3) | 20.8 % | 20.8 % |
| 1 m3 argon-filled chamber opened | 1.0 m³ | containment enclosure (37 m3) | 20.3 % | 20.3 % |

A failed regulator lets a size-300 cylinder out at ~3,600 L/min, so it empties in 2.6 min and counts as an instant release. In the room one cylinder can't make the air deficient, but a liquid cylinder can; in the containment enclosure one cylinder can. The room falls below 19.5 % once more than 14 m³ escapes. Argon is 1.38 times as dense as air, so it pools low before it mixes; the numbers above are room averages, and a pit, a floor trench or the inside of a chamber can be far lower.

## A2. Continuous argon into the room

| Flow | ACH | O2 steady state | Time to 19.5 % | Time to 18 % | O2 after 8 h |
|---|---|---|---|---|---|
| laser DED nozzle (carrier + shield), estimate: 20 L/min | 0 | falls toward 0 (no fresh air) | 11.9 h | 25.7 h | 20.0 % |
| laser DED nozzle (carrier + shield), estimate: 20 L/min | 2 | 20.84 % | never | never | 20.8 % |
| laser DED nozzle (carrier + shield), estimate: 20 L/min | 6 | 20.88 % | never | never | 20.9 % |
| arc DED shielding + trailing shield, estimate: 30 L/min | 0 | falls toward 0 (no fresh air) | 8.0 h | 17.1 h | 19.5 % |
| arc DED shielding + trailing shield, estimate: 30 L/min | 2 | 20.81 % | never | never | 20.8 % |
| arc DED shielding + trailing shield, estimate: 30 L/min | 6 | 20.87 % | never | never | 20.9 % |
| atomizer purge (up to 100 L/min per the LPBF safety kit notes): 100 L/min | 0 | falls toward 0 (no fresh air) | 2.4 h | 5.1 h | 16.6 % |
| atomizer purge (up to 100 L/min per the LPBF safety kit notes): 100 L/min | 2 | 20.60 % | never | never | 20.6 % |
| atomizer purge (up to 100 L/min per the LPBF safety kit notes): 100 L/min | 6 | 20.80 % | never | never | 20.8 % |
| DED glovebox flow purge, estimate: 200 L/min | 0 | falls toward 0 (no fresh air) | 72 min | 2.6 h | 13.1 % |
| DED glovebox flow purge, estimate: 200 L/min | 2 | 20.31 % | never | never | 20.3 % |
| DED glovebox flow purge, estimate: 200 L/min | 6 | 20.70 % | never | never | 20.7 % |

With the room ventilated (2-6 ACH) no process flow takes the room average below 19.5 %. With the HVAC off (nights, setbacks, a fan failure), a 200 L/min chamber purge vented into the room gets there in about an hour and the atomizer's 100 L/min purge in about 2.5 h, so the purge and exhaust go to the building exhaust, not the room, and an O2 monitor closes the argon supply.

## A3. Argon to purge a chamber (flow purge, perfect mixing x 1.5)

| Chamber | to 1000 ppm O2 | to 100 ppm O2 | to 10 ppm O2 |
|---|---|---|---|
| 0.25 m³ glovebox | 2.0 m³ | 2.9 m³ | 3.7 m³ |
| 1 m³ glovebox | 8.0 m³ | 11.5 m³ | 14.9 m³ |
| 8 m³ walk-in cobot cell (2x2x2 m) | 64.1 m³ | 91.7 m³ | 119.4 m³ |

A size-300 cylinder holds 9.5 m³, so one cylinder purges a 1 m³ glovebox about once (to 100 ppm). Purging a walk-in cell is neither practical nor safe: a person must never enter an argon-filled enclosure, so a cobot cell uses local shielding (nozzle, trailing shield, a small tent) and not a purged room.

## A4. Argon per working day (6 h of deposition and one purge, estimate)

| Route | Process flow | Purge | Argon a day | Size-300 cylinders a day |
|---|---|---|---|---|
| laser powder DED, 0.25 m³ chamber | 20 L/min | 2.9 m³ to 100 ppm | 10.1 m³ | 1.1 |
| laser powder DED, 1 m³ glovebox | 20 L/min | 11.5 m³ to 100 ppm | 18.7 m³ | 2.0 |
| arc wire DED, local shielding only | 30 L/min | 0.0 m³ to 100 ppm | 10.8 m³ | 1.1 |

A liquid cylinder (143 m³) would last 8-14 such days, which is why labs choose it, and why its place (outside the room, or on the O2 monitor's shutoff) matters.

## B1. Fume: how much must be captured

Allowed escape into the room = limit x fresh air / K, with K = 5 (estimate) for imperfect mixing. Fume composition = alloy composition, with Mn enriched x3 (estimate).

| Route (fume rate, high) | CuNi 70/30: Cu vs OSHA PEL | CuNi 70/30: Ni vs NIOSH REL | CuNi 70/30: Mn vs ACGIH TLV | NAB: Cu vs OSHA PEL | NAB: Ni vs NIOSH REL | NAB: Mn vs ACGIH TLV |
|---|---|---|---|---|---|---|
| laser powder DED, 1-2 kW (0.3 g/min) | 99.8 % (207.0 mg/min in, 0.41 allowed) | 99.9 % (90.0 mg/min in, 0.06 allowed) | 98.7 % (6.3 mg/min in, 0.08 allowed) | 99.8 % (243.0 mg/min in, 0.41 allowed) | 99.5 % (13.5 mg/min in, 0.06 allowed) | 99.3 % (11.7 mg/min in, 0.08 allowed) |
| GTAW (0.05 g/min) | 98.8 % (34.5 mg/min in, 0.41 allowed) | 99.6 % (15.0 mg/min in, 0.06 allowed) | 92.1 % (1.1 mg/min in, 0.08 allowed) | 99.0 % (40.5 mg/min in, 0.41 allowed) | 97.2 % (2.2 mg/min in, 0.06 allowed) | 95.8 % (1.9 mg/min in, 0.08 allowed) |
| PTA powder/wire DED, 100-200 A (0.1 g/min) | 99.4 % (69.0 mg/min in, 0.41 allowed) | 99.8 % (30.0 mg/min in, 0.06 allowed) | 96.1 % (2.1 mg/min in, 0.08 allowed) | 99.5 % (81.0 mg/min in, 0.41 allowed) | 98.6 % (4.5 mg/min in, 0.06 allowed) | 97.9 % (3.9 mg/min in, 0.08 allowed) |
| pulsed GMAW / CMT wire DED, 120-200 A (0.27 g/min) | 99.8 % (186.3 mg/min in, 0.41 allowed) | 99.9 % (81.0 mg/min in, 0.06 allowed) | 98.5 % (5.7 mg/min in, 0.08 allowed) | 99.8 % (218.7 mg/min in, 0.41 allowed) | 99.5 % (12.2 mg/min in, 0.06 allowed) | 99.2 % (10.5 mg/min in, 0.08 allowed) |

Every route needs the fume captured at the source (or the process sealed in a chamber) with well over 99 % efficiency for Ni-bearing alloys against the NIOSH REL; general room ventilation alone can't do it. A sealed laser-DED chamber exhausted through a HEPA filter to the building exhaust meets it; an open arc on a cobot needs an extracting torch plus a hood or a ventilated enclosure.

**OSHA 1910.252(c)(2) for the arc routes.** Mechanical ventilation is required when welding in a space of less than 10,000 ft³ per welder or under a ceiling lower than 16 ft. CB 154 is about 7,291 ft³ with a ~9 ft ceiling, so both triggers apply: 2,000 CFM of general ventilation per welder, unless local exhaust hoods or booths per (c)(3) (100 fpm toward the hood at the arc) or airline respirators are used. The local-exhaust route is the practical one.

## B2. Capture hood and enclosure airflow

| Case | Airflow |
|---|---|
| flanged hood, 300 cm² face, arc at 15 cm, 100 fpm | 207 CFM (351 m³/h) |
| flanged hood, 600 cm² face, arc at 15 cm, 100 fpm | 231 CFM (392 m³/h) |
| flanged hood, 300 cm² face, arc at 30 cm, 100 fpm | 754 CFM (1281 m³/h) |
| flanged hood, 600 cm² face, arc at 30 cm, 100 fpm | 778 CFM (1322 m³/h) |
| OSHA 1910.252(c)(3)(i) table: hood 4-6 in from the arc, 3 in duct | 150 CFM |
| OSHA 1910.252(c)(3)(i) table: hood 6-8 in from the arc, 3.5 in duct | 275 CFM |
| OSHA 1910.252(c)(3)(i) table: hood 8-10 in from the arc, 4.5 in duct | 425 CFM |
| OSHA 1910.252(c)(3)(i) table: hood 10-12 in from the arc, 5.5 in duct | 600 CFM |
| ventilated arc enclosure, 0.05 m² of openings at 100 fpm inflow | 54 CFM |
| ventilated arc enclosure, 0.2 m² of openings at 100 fpm inflow | 216 CFM |
| sealed argon chamber exhaust = purge flow 20 L/min | 0.7 CFM |
| sealed argon chamber exhaust = purge flow 200 L/min | 7.1 CFM |

HEPA (99.97 % at 0.3 µm, higher for the ultrafine fume) after a spark arrestor and pre-filter cuts each element's escape by a factor of about 3,000, which puts every case in B1 under its allowed escape (per element, out/gas_fume.csv) if the hood or enclosure catches the fume in the first place. Ducting the exhaust out of the building is still the better choice, because the same duct carries the argon.

