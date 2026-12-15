# Availability model results

`availability_model.py`, 20,000 simulated years a scenario, seed 448. Working days: 250 a year. Every input is in `model-inputs.csv` with its basis; most are estimates.

| Scenario | Availability P10 | P50 | P90 | Mean | Down, working days a year (mean) | Builds lost to machine causes a year (mean) | The same per 250 days of running |
|---|---:|---:|---:|---:|---:|---:|---:|
| Commercial, university lab | 58 % | 70 % | 81 % | 69 % | 77 | 12.5 | 18.3 |
| Commercial, premium contract | 73 % | 83 % | 89 % | 82 % | 46 | 14.8 | 18.3 |
| FT-1 as designed | 49 % | 59 % | 68 % | 59 % | 103 | 35.4 | 60.9 |
| FT-1 with the changes | 77 % | 85 % | 91 % | 84 % | 39 | 20.0 | 23.8 |

On the maker's own measure (VDI 3423 as in EOS's white paper: only the causes the maker answers for, planned maintenance taken out of the base):

- Commercial, university lab: P10 73 %, P50 85 %, P90 95 %, mean 85 %.
- Commercial, premium contract: P10 92 %, P50 96 %, P90 98 %, mean 95 %.

## Commercial, university lab: downtime by cause

Mean 77 working days a year: hands-on 14, waiting for a service visit 28, waiting for parts 35.

| Rank | Cause | Events a year | Hands-on | Waiting for service | Waiting for parts | Total days | Share |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | G1 Filter loading and changes | 8.5 | 3.3 | 2.2 | 3.4 | 8.9 | 12 % |
| 2 | X3 Planned maintenance and calibration | 1.9 | 3.6 | 2.9 | 0.0 | 6.5 | 8 % |
| 3 | X1 No trained operator free | 1.1 | 0.0 | 5.7 | 0.0 | 5.7 | 7 % |
| 4 | G3 O2 sensor drift or failure | 1.0 | 0.3 | 1.1 | 3.6 | 5.0 | 7 % |
| 5 | L3 Interlock trips and faults | 1.6 | 0.5 | 2.5 | 1.7 | 4.7 | 6 % |
| 6 | H1 Powder handling: sieving, drying, loading | 1.1 | 0.6 | 1.1 | 2.4 | 4.2 | 5 % |
| 7 | G4 Leaks, seals and failed purges | 0.7 | 0.7 | 1.1 | 2.3 | 4.1 | 5 % |
| 8 | S1 Controls, software and sensors | 2.1 | 0.6 | 1.4 | 2.0 | 4.0 | 5 % |
| 9 | O3 Galvo scanner and scan card | 0.2 | 0.2 | 0.8 | 2.8 | 3.9 | 5 % |
| 10 | P1 Piston or platform jam | 0.4 | 0.6 | 1.2 | 2.1 | 3.8 | 5 % |
| 11 | C1 Chiller and cooling water | 0.4 | 0.2 | 1.0 | 2.1 | 3.2 | 4 % |
| 12 | L1 Laser source failure | 0.1 | 0.1 | 0.4 | 2.3 | 2.9 | 4 % |
| 13 | O2 Window or f-theta lens damage | 0.2 | 0.1 | 0.6 | 1.6 | 2.2 | 3 % |
| 14 | O1 Window and cover-slide fouling | 3.7 | 0.5 | 0.4 | 1.0 | 1.9 | 3 % |
| 15 | R3 Crash damages the drive | 0.1 | 0.1 | 0.6 | 1.2 | 1.9 | 3 % |
| 16 | P2 Plate heater or thermocouple | 0.2 | 0.1 | 0.5 | 1.3 | 1.9 | 2 % |
| 17 | S2 Licenses, IT and network | 0.7 | 0.2 | 1.6 | 0.0 | 1.8 | 2 % |
| 18 | G2 Blower or box fan | 0.1 | 0.1 | 0.5 | 1.2 | 1.8 | 2 % |
| 19 | L2 Back reflection, fiber and collimator damage | 0.0 | 0.1 | 0.3 | 1.2 | 1.5 | 2 % |
| 20 | R1 Blade wear | 5.6 | 0.5 | 0.0 | 0.9 | 1.4 | 2 % |
| 21 | R2 Recoater crash (blade only) | 3.7 | 0.7 | 0.0 | 0.6 | 1.3 | 2 % |
| 22 | G5 Argon runs out | 0.6 | 0.1 | 0.0 | 1.2 | 1.3 | 2 % |
| 23 | X2 Safety lockout after an incident | 0.0 | 0.0 | 1.0 | 0.0 | 1.0 | 1 % |
| 24 | F1 Power interruptions | 1.1 | 0.3 | 0.3 | 0.0 | 0.6 | 1 % |
| 25 | F2 Room temperature, humidity, compressed air | 0.4 | 0.2 | 0.3 | 0.0 | 0.5 | 1 % |
| 26 | H2 Short feeds and dosing | 1.9 | 0.3 | 0.0 | 0.2 | 0.5 | 1 % |

## Commercial, premium contract: downtime by cause

Mean 46 working days a year: hands-on 16, waiting for a service visit 12, waiting for parts 18.

| Rank | Cause | Events a year | Hands-on | Waiting for service | Waiting for parts | Total days | Share |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | G1 Filter loading and changes | 10.0 | 3.9 | 0.6 | 3.9 | 8.4 | 18 % |
| 2 | X3 Planned maintenance and calibration | 1.9 | 3.6 | 2.9 | 0.0 | 6.5 | 14 % |
| 3 | H1 Powder handling: sieving, drying, loading | 1.3 | 0.7 | 0.3 | 2.8 | 3.8 | 8 % |
| 4 | C1 Chiller and cooling water | 0.4 | 0.3 | 0.2 | 2.4 | 2.9 | 6 % |
| 5 | S2 Licenses, IT and network | 0.8 | 0.2 | 1.9 | 0.0 | 2.1 | 5 % |
| 6 | S1 Controls, software and sensors | 2.5 | 0.7 | 0.7 | 0.5 | 2.0 | 4 % |
| 7 | L3 Interlock trips and faults | 1.9 | 0.5 | 0.6 | 0.7 | 1.9 | 4 % |
| 8 | O1 Window and cover-slide fouling | 4.4 | 0.6 | 0.1 | 1.2 | 1.9 | 4 % |
| 9 | R1 Blade wear | 6.7 | 0.6 | 0.0 | 1.1 | 1.7 | 4 % |
| 10 | R2 Recoater crash (blade only) | 4.4 | 0.9 | 0.0 | 0.7 | 1.6 | 3 % |
| 11 | G4 Leaks, seals and failed purges | 0.8 | 0.8 | 0.3 | 0.5 | 1.6 | 3 % |
| 12 | G5 Argon runs out | 0.8 | 0.1 | 0.0 | 1.4 | 1.6 | 3 % |
| 13 | P1 Piston or platform jam | 0.4 | 0.7 | 0.3 | 0.4 | 1.4 | 3 % |
| 14 | G3 O2 sensor drift or failure | 1.3 | 0.4 | 0.3 | 0.7 | 1.4 | 3 % |
| 15 | X2 Safety lockout after an incident | 0.0 | 0.0 | 1.2 | 0.0 | 1.2 | 3 % |
| 16 | X1 No trained operator free | 0.4 | 0.0 | 0.8 | 0.0 | 0.8 | 2 % |
| 17 | O3 Galvo scanner and scan card | 0.2 | 0.3 | 0.2 | 0.3 | 0.8 | 2 % |
| 18 | F2 Room temperature, humidity, compressed air | 0.4 | 0.2 | 0.4 | 0.0 | 0.6 | 1 % |
| 19 | H2 Short feeds and dosing | 2.2 | 0.3 | 0.0 | 0.2 | 0.6 | 1 % |
| 20 | R3 Crash damages the drive | 0.2 | 0.2 | 0.2 | 0.2 | 0.5 | 1 % |
| 21 | P2 Plate heater or thermocouple | 0.2 | 0.1 | 0.1 | 0.3 | 0.5 | 1 % |
| 22 | O2 Window or f-theta lens damage | 0.2 | 0.1 | 0.1 | 0.2 | 0.5 | 1 % |
| 23 | F1 Power interruptions | 1.3 | 0.4 | 0.1 | 0.0 | 0.4 | 1 % |
| 24 | G2 Blower or box fan | 0.1 | 0.1 | 0.1 | 0.2 | 0.4 | 1 % |
| 25 | L1 Laser source failure | 0.1 | 0.1 | 0.1 | 0.2 | 0.4 | 1 % |
| 26 | L2 Back reflection, fiber and collimator damage | 0.1 | 0.1 | 0.1 | 0.1 | 0.2 | 1 % |

## FT-1 as designed: downtime by cause

Mean 103 working days a year: hands-on 26, waiting for a service visit 12, waiting for parts 66.

| Rank | Cause | Events a year | Hands-on | Waiting for service | Waiting for parts | Total days | Share |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | X4 First-year design faults (home-built only) | 3.5 | 4.0 | 0.0 | 11.2 | 15.3 | 15 % |
| 2 | O1 Window and cover-slide fouling | 18.0 | 1.4 | 0.0 | 6.0 | 7.4 | 7 % |
| 3 | X1 No trained operator free | 1.3 | 0.0 | 7.2 | 0.0 | 7.2 | 7 % |
| 4 | L1 Laser source failure | 0.2 | 0.3 | 0.0 | 6.9 | 7.1 | 7 % |
| 5 | O3 Galvo scanner and scan card | 0.5 | 0.5 | 0.0 | 6.3 | 6.8 | 7 % |
| 6 | X3 Planned maintenance and calibration | 12.0 | 5.7 | 0.0 | 0.0 | 5.7 | 6 % |
| 7 | G4 Leaks, seals and failed purges | 4.7 | 1.8 | 0.0 | 3.8 | 5.7 | 5 % |
| 8 | G3 O2 sensor drift or failure | 1.5 | 0.4 | 0.0 | 5.2 | 5.6 | 5 % |
| 9 | S1 Controls, software and sensors | 13.5 | 3.3 | 0.0 | 1.8 | 5.2 | 5 % |
| 10 | G1 Filter loading and changes | 3.6 | 1.1 | 0.0 | 2.9 | 4.0 | 4 % |
| 11 | G5 Argon runs out | 3.2 | 0.3 | 0.0 | 3.6 | 3.9 | 4 % |
| 12 | X2 Safety lockout after an incident | 0.1 | 0.0 | 3.7 | 0.0 | 3.7 | 4 % |
| 13 | O2 Window or f-theta lens damage | 0.5 | 0.2 | 0.0 | 3.4 | 3.6 | 3 % |
| 14 | L2 Back reflection, fiber and collimator damage | 0.1 | 0.1 | 0.0 | 3.2 | 3.3 | 3 % |
| 15 | P1 Piston or platform jam | 2.7 | 0.8 | 0.0 | 2.4 | 3.2 | 3 % |
| 16 | C1 Chiller and cooling water | 0.9 | 0.3 | 0.5 | 2.2 | 2.9 | 3 % |
| 17 | L3 Interlock trips and faults | 4.8 | 0.9 | 0.0 | 1.8 | 2.7 | 3 % |
| 18 | H1 Powder handling: sieving, drying, loading | 2.7 | 1.6 | 0.0 | 1.1 | 2.7 | 3 % |
| 19 | H2 Short feeds and dosing | 8.0 | 1.1 | 0.0 | 0.8 | 2.0 | 2 % |
| 20 | P2 Plate heater or thermocouple | 1.3 | 0.2 | 0.0 | 1.4 | 1.6 | 2 % |
| 21 | R1 Blade wear | 9.2 | 0.7 | 0.0 | 0.8 | 1.5 | 1 % |
| 22 | R2 Recoater crash (blade only) | 3.7 | 0.5 | 0.0 | 0.3 | 0.9 | 1 % |
| 23 | R3 Crash damages the drive | 0.2 | 0.1 | 0.0 | 0.6 | 0.7 | 1 % |
| 24 | F2 Room temperature, humidity, compressed air | 0.3 | 0.1 | 0.2 | 0.0 | 0.3 | 0 % |
| 25 | S2 Licenses, IT and network | 0.3 | 0.1 | 0.2 | 0.0 | 0.3 | 0 % |
| 26 | G2 Blower or box fan | 0.2 | 0.0 | 0.0 | 0.1 | 0.2 | 0 % |
| 27 | F1 Power interruptions | 0.9 | 0.1 | 0.0 | 0.0 | 0.1 | 0 % |

## FT-1 with the changes: downtime by cause

Mean 39 working days a year: hands-on 18, waiting for a service visit 5, waiting for parts 16.

| Rank | Cause | Events a year | Hands-on | Waiting for service | Waiting for parts | Total days | Share |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | X4 First-year design faults (home-built only) | 5.0 | 5.8 | 0.0 | 8.3 | 14.1 | 36 % |
| 2 | X3 Planned maintenance and calibration | 14.0 | 3.8 | 0.0 | 0.0 | 3.8 | 10 % |
| 3 | X1 No trained operator free | 0.7 | 0.0 | 2.8 | 0.0 | 2.8 | 7 % |
| 4 | S1 Controls, software and sensors | 9.7 | 1.4 | 0.0 | 0.5 | 1.9 | 5 % |
| 5 | L1 Laser source failure | 0.3 | 0.3 | 0.0 | 1.5 | 1.9 | 5 % |
| 6 | O3 Galvo scanner and scan card | 0.7 | 0.7 | 0.0 | 0.8 | 1.5 | 4 % |
| 7 | X2 Safety lockout after an incident | 0.1 | 0.0 | 1.4 | 0.0 | 1.4 | 4 % |
| 8 | H1 Powder handling: sieving, drying, loading | 2.3 | 0.7 | 0.0 | 0.5 | 1.2 | 3 % |
| 9 | G4 Leaks, seals and failed purges | 2.7 | 0.8 | 0.0 | 0.4 | 1.1 | 3 % |
| 10 | O1 Window and cover-slide fouling | 13.1 | 0.6 | 0.0 | 0.4 | 1.0 | 3 % |
| 11 | C1 Chiller and cooling water | 0.8 | 0.2 | 0.5 | 0.2 | 0.9 | 2 % |
| 12 | P1 Piston or platform jam | 1.9 | 0.5 | 0.0 | 0.4 | 0.8 | 2 % |
| 13 | G3 O2 sensor drift or failure | 1.3 | 0.2 | 0.0 | 0.6 | 0.8 | 2 % |
| 14 | L3 Interlock trips and faults | 3.9 | 0.6 | 0.0 | 0.2 | 0.8 | 2 % |
| 15 | G1 Filter loading and changes | 3.9 | 0.6 | 0.0 | 0.2 | 0.8 | 2 % |
| 16 | H2 Short feeds and dosing | 5.8 | 0.4 | 0.0 | 0.3 | 0.8 | 2 % |
| 17 | R1 Blade wear | 9.8 | 0.4 | 0.0 | 0.3 | 0.7 | 2 % |
| 18 | O2 Window or f-theta lens damage | 0.5 | 0.2 | 0.0 | 0.4 | 0.5 | 1 % |
| 19 | L2 Back reflection, fiber and collimator damage | 0.1 | 0.1 | 0.0 | 0.4 | 0.5 | 1 % |
| 20 | F2 Room temperature, humidity, compressed air | 0.5 | 0.1 | 0.2 | 0.0 | 0.4 | 1 % |
| 21 | R2 Recoater crash (blade only) | 3.3 | 0.3 | 0.0 | 0.1 | 0.3 | 1 % |
| 22 | R3 Crash damages the drive | 0.1 | 0.1 | 0.0 | 0.2 | 0.3 | 1 % |
| 23 | G5 Argon runs out | 0.6 | 0.1 | 0.0 | 0.2 | 0.3 | 1 % |
| 24 | P2 Plate heater or thermocouple | 1.3 | 0.2 | 0.0 | 0.1 | 0.3 | 1 % |
| 25 | F1 Power interruptions | 1.3 | 0.1 | 0.0 | 0.0 | 0.1 | 0 % |
| 26 | S2 Licenses, IT and network | 0.2 | 0.0 | 0.1 | 0.0 | 0.1 | 0 % |

## Sensitivity: every rate, wait or hands-on time off by a factor of two

Mean availability with one kind of input multiplied for every cause at once.

| Scenario | As estimated | rates × 0.5 | rates × 2 | waits × 0.5 | waits × 2 | hands-on × 0.5 | hands-on × 2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Commercial, university lab | 69 % | 82 % | 52 % | 79 % | 56 % | 71 % | 66 % |
| Commercial, premium contract | 82 % | 90 % | 68 % | 87 % | 73 % | 84 % | 77 % |
| FT-1 as designed | 59 % | 74 % | 41 % | 69 % | 45 % | 62 % | 53 % |
| FT-1 with the changes | 84 % | 92 % | 73 % | 88 % | 78 % | 88 % | 79 % |

## Sensitivity: first-year design faults (X4) alone

FT-1's largest cause and its least certain input. Mean availability, with working days down a year, when only X4's event rate is multiplied.

| Scenario | X4 rate × 0.5 | As estimated | X4 rate × 2 |
|---|---:|---:|---:|
| FT-1 as designed | 61 % (99 d) | 59 % (103 d) | 55 % (112 d) |
| FT-1 with the changes | 87 % (33 d) | 84 % (39 d) | 80 % (50 d) |

## A rough second year

If FT-1's design faults (X4) fall as faults did in the development programs compiled in MIL-HDBK-189C (Duane growth slopes 0.23-0.53, via Owens & de Weck 2016), and the growth starts with year one, year two has 39-71 % of year one's. Commissioning is test time too: counted as a quarter or a half year of running before year one, it leaves year two 60-81 % or 67-84 % of year one's. Every other input is held as in year one, so neither the other causes' growth nor the aging of used parts is counted. Mean availability, with working days down a year, over the two slopes:

| Scenario | Year one | Year two, growth from the start of year one | After a quarter year of commissioning | After half a year |
|---|---:|---:|---:|---:|
| FT-1 as designed | 59 % (103 d) | 60-61 % (97-101 d) | 59-60 % (100-102 d) | 59-60 % (100-102 d) |
| FT-1 with the changes | 84 % (39 d) | 86-87 % (31-35 d) | 85-86 % (34-37 d) | 85-86 % (35-37 d) |

## Structure check: waits that overlap instead of adding

The model adds an event's two waits: a visit diagnoses the fault, then the part is ordered. If the part were ordered before the visit, each event would wait only for the longer of the two. Mean availability, with working days down a year:

| Scenario | Waits add (as modeled) | Waits overlap |
|---|---:|---:|
| Commercial, university lab | 69 % (77 d) | 71 % (73 d) |
| Commercial, premium contract | 82 % (46 d) | 82 % (45 d) |
| FT-1 as designed | 59 % (103 d) | 59 % (103 d) |
| FT-1 with the changes | 84 % (39 d) | 84 % (39 d) |

## The changes, split two ways

| FT-1 with | Availability P10 | P50 | P90 | Mean | Down, working days a year (mean) |
|---|---:|---:|---:|---:|---:|
| As designed | 49 % | 59 % | 68 % | 59 % | 103 |
| Spares on the shelf only: the parts waits as changed, events as designed | 66 % | 75 % | 82 % | 74 % | 65 |
| Monitoring, procedures and fixes only: events, repair times and build losses as changed, parts as designed | 59 % | 71 % | 81 % | 70 % | 75 |
| All the changes | 77 % | 85 % | 91 % | 84 % | 39 |

## The changes, one cause at a time

Each row applies one cause's changes to FT-1 as designed (mean availability 58.7 %) and keeps every other cause as designed. Builds saved are counted per 250 days of running, so that a machine that is up more, and so runs more builds, is not charged for it.

| Cause | Availability gain, points | Builds saved per 250 days of running | Change | Cost |
|---|---:|---:|---|---:|
| O1 Window and cover-slide fouling | +1.7 | +7.8 | Swap the cover slide at every build turnaround (the lid is open anyway and the flow purge takes 3-5 min), from a stock of 20; trend the window-ring temperature per layer and run a focus-ladder check (on a bead-blasted plate, tilted as the maintenance plan says) after any WINDOW_HOT warning. Optional, after a CFD check and not in the model: a 2 L/min argon sweep across the slide from the window holder (about $50-200, an estimate). In vacuum laser welding, 2 L/min of shielding gas kept the window's contamination under 5.2 %, against 13-43 % without. | $490–$600 |
| L1 Laser source failure | +1.5 | +0.0 | Once the first laser is proven, buy a second used single-mode laser (200-500 W class) and test it inside its own return window. | $1,500–$5,000 |
| O3 Galvo scanner and scan card | +1.4 | +0.0 | A second used scan head and RTC4 on the shelf with a spare XY2-100 cable and +-15 V supply; burn a grid on a witness plate every month. | $1,500–$2,000 |
| X4 First-year design faults (home-built only) | +1.3 | +0.0 | Make spares of the made parts with the first batch; keep stock and fasteners on hand; book shop time ahead. | $500–$1,500 |
| X1 No trained operator free | +1.3 | +0.0 | Train three operators; written procedures; checklists built into ftctl's arming sequence. | $0 |
| G3 O2 sensor drift or failure | +1.3 | +0.6 | A spare trace-analyzer cell and a span check against a certified low-O2 gas; ftctl compares the trace and percent-range readings at every purge and flags a disagreement. | $450–$900 |
| G4 Leaks, seals and failed purges | +1.2 | +1.5 | A pressure-decay check at every purge (close the vent and watch the box pressure for 60 s); a spare door gasket, O-rings and fittings; a box-pressure transmitter into the Pi. | $150–$400 |
| S1 Controls, software and sensors | +0.9 | +8.7 | A simulated dry run of every recipe before it runs; a pinned software environment; disk and SD-card images; a spare Pi 5 and SD card; a watchdog that puts the gas and heater in a safe state if the PC stops. The Pi's root file system read-only, with logs on the PC, so the SD card doesn't wear. ftctl holds the build after the stop (argon on, plate hot, the layer recorded) and resumes it once the fault is cleared. | $253–$339 |
| G5 Argon runs out | +0.9 | +4.7 | A pressure transducer on each manifold leg into the Pi, a pre-build check that the cylinders hold the build's argon plus 30 %, and an automatic changeover. Later, the recirculating loop (issue 426) cuts a three-bar build to 1.1-1.7 std m3. ftctl holds the build after the stop (argon on, plate hot, the layer recorded) and resumes it once the fault is cleared. | $1,000–$2,500 |
| G1 Filter loading and changes | +0.9 | +0.2 | A pressure-drop gauge across the HEPA to call the change; a settling trap ahead of it; two spare elements; a written bag-out and passivation procedure agreed with EHS before the first aluminum build. | $275–$700 |
| O2 Window or f-theta lens damage | +0.8 | +0.1 | A spare window (Edmund 29-606, $905) and a second used f = 254 mm f-theta lens on the shelf; ftctl refuses emission while the scanner is parked. | $905–$1,500 |
| L2 Back reflection, fiber and collimator damage | +0.7 | +0.1 | Ask IPG, with the serial number, whether this unit has back-reflection protection, at what returned power it trips and whether its collimator is rated for returned power, before the first full-power build; follow the back-reflection analysis's procedure (the 30 mm offset kept along galvo 2, with a geofence around the lens axis in ftctl; bead-blasted plates only; first layers on powder; focus-ladder plates tilted the safe way; the head tilt's sign fixed; no arming with STA bit 3 set; 50 W first lines; no parked beams above 50 W on bare plates); route the fiber in a tray that holds a 200 mm bend; the spare laser (L1). The analysis's hardware changes (thermocouples on the collimator and the head entrance, a V-coated slide tilted or wedged 1-2°) are not priced here. | $50–$100 |
| X2 Safety lockout after an incident | +0.7 | +0.0 | A dust hazard analysis, procedures and an incident plan agreed with EHS and the laser safety officer before the first aluminum build. | $0–$500 |
| P1 Piston or platform jam | +0.6 | +1.4 | A spare plate and well block made with the first batch; rope stock; log the piston stage's current or position error each layer; vacuum the gap at every turnaround. | $250–$650 |
| C1 Chiller and cooling water | +0.6 | +0.8 | A flow switch and supply and return temperatures logged; Facilities' outage notices go to the operator; a spare pump, or a second used chiller. ftctl holds the build after the stop (argon on, plate hot, the layer recorded) and resumes it once the fault is cleared. | $300–$3,000 |
| L3 Interlock trips and faults | +0.5 | +2.0 | ftctl reads every contact of the chain before it arms emission and names the open one; a spare tongue switch and safety relay on the shelf. ftctl holds the build after the stop (argon on, plate hot, the layer recorded) and resumes it once the fault is cleared. | $311–$411 |
| H1 Powder handling: sieving, drying, loading | +0.5 | +0.6 | Keep two or three dried, sealed lots ready; log room humidity and each lot's time in air; a spare sieve screen. | $150–$450 |
| X3 Planned maintenance and calibration | +0.4 | +0.0 | Script the checks in ftctl's commissioning module, so a monthly session takes about 2 h (the maintenance plan's times) and logs its results; add the plan's two six-monthly checks. | $0 |
| H2 Short feeds and dosing | +0.4 | +3.3 | Calibrate the dose for every lot; check each spread for bare patches in the layer camera; a spare hopper. | $80–$200 |
| P2 Plate heater or thermocouple | +0.4 | +0.4 | Strain relief and a service loop for the leads; spare cartridges and thermocouples. | $70–$120 |
| R1 Blade wear | +0.2 | +1.2 | Cut the cord from stock and swap it at every turnaround; check each spread in the layer camera. | $20–$50 |
| R2 Recoater crash (blade only) | +0.2 | +2.7 | Log the recoater stage's position error and current on every stroke and stop on a jump; check the camera frame for bumps before the next stroke. | $0 |
| R3 Crash damages the drive | +0.1 | +0.2 | A breakaway blade mount (magnets or a shear pin), a sheet or bellows cover over the stage, and a low stall-current limit. | $150–$450 |
| S2 Licenses, IT and network | +0.0 | +0.0 | Keep the machine PC off the network, update it by hand, and keep a disk image. | $50–$100 |
| G2 Blower or box fan | +0.0 | +0.0 | A spare box fan. | $54–$75 |
| F1 Power interruptions | +0.0 | +0.9 | A UPS on the PC, Pi, stages, O2 and heater control (the Eaton 5PX1500RTG2 already drawn for PR 266's machine), and pause-and-resume in ftctl: hold the argon and the plate temperature, record the layer, re-home, and resume. AlSi10Mg kept its tensile properties after pauses of 1 h and 24 h (the 24 h one cooled and open to air) and of 1-10 h, though not 16 h; the pause leaves a surface mark that shortens as-built fatigue life. | $1,000–$2,500 |
| F2 Room temperature, humidity, compressed air | +0.0 | +0.0 | A room temperature and humidity logger. | $50–$150 |
