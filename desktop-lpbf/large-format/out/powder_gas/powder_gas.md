## Powder in the machine: full bed against local dosing in printed walls

Full bed = part box + 50 mm margin, packed at 0.55. Local = the part grown by 15 mm each side, inside 1.5 mm printed walls (estimates).

| part | size (mm) | alloy | part (kg) | powder, full bed (kg) | powder, local (kg) | ratio | walls (kg) |
|---|---|---|---|---|---|---|---|
| ring | 1000 | al | 26.1 | 533 | 41 | 13.0 | 7.5 |
| ring | 1000 | ti | 43.2 | 884 | 68 | 13.0 | 12.4 |
| ring | 1000 | in | 80.0 | 1,635 | 125 | 13.0 | 22.9 |
| ring | 2000 | al | 92.6 | 3,886 | 165 | 23.6 | 30.1 |
| ring | 2000 | ti | 153.7 | 6,447 | 273 | 23.6 | 49.9 |
| ring | 2000 | in | 284.1 | 11,919 | 505 | 23.6 | 92.2 |
| nozzle | 1000 | al | 20.4 | 1,777 | 96 | 18.4 | 17.5 |
| nozzle | 1000 | ti | 33.9 | 2,948 | 160 | 18.4 | 29.1 |
| nozzle | 1000 | in | 62.7 | 5,450 | 296 | 18.4 | 53.8 |
| nozzle | 2000 | al | 82.0 | 12,952 | 387 | 33.5 | 70.3 |
| nozzle | 2000 | ti | 136.0 | 21,490 | 641 | 33.5 | 116.6 |
| nozzle | 2000 | in | 251.5 | 39,730 | 1,186 | 33.5 | 215.6 |
| truss | 1000 | al | 40.0 | 888 | 757 | 1.2 | 8.3 |
| truss | 1000 | ti | 66.5 | 1,474 | 1,256 | 1.2 | 13.7 |
| truss | 1000 | in | 122.8 | 2,725 | 2,322 | 1.2 | 25.3 |
| truss | 2000 | al | 320.4 | 6,476 | 5,875 | 1.1 | 32.5 |
| truss | 2000 | ti | 531.6 | 10,745 | 9,748 | 1.1 | 54.0 |
| truss | 2000 | in | 982.8 | 19,865 | 18,022 | 1.1 | 99.8 |
| block | 1000 | al | 160.2 | 452 | 293 | 1.5 | 5.3 |
| block | 1000 | ti | 265.8 | 750 | 486 | 1.5 | 8.8 |
| block | 1000 | in | 491.4 | 1,387 | 899 | 1.5 | 16.3 |
| block | 2000 | al | 1281.6 | 3,207 | 2,228 | 1.4 | 20.9 |
| block | 2000 | ti | 2126.4 | 5,321 | 3,697 | 1.4 | 34.7 |
| block | 2000 | in | 3931.2 | 9,838 | 6,836 | 1.4 | 64.1 |

## Doser tubes a moving leveler needs (lab line tube, 0.27 g/s each)

| alloy | layer (um) | leveler (mm/s) | powder (g/s per m of leveler) | tubes per m | tube pitch (mm) |
|---|---|---|---|---|---|
| al | 80 | 25 | 4.13 | 15.3 | 65.4 |
| al | 80 | 50 | 8.26 | 30.6 | 32.7 |
| al | 80 | 100 | 16.52 | 61.2 | 16.3 |
| ti | 80 | 25 | 6.85 | 25.4 | 39.4 |
| ti | 80 | 50 | 13.71 | 50.8 | 19.7 |
| ti | 80 | 100 | 27.41 | 101.5 | 9.8 |
| in | 80 | 25 | 12.67 | 46.9 | 21.3 |
| in | 80 | 50 | 25.34 | 93.9 | 10.7 |
| in | 80 | 100 | 50.68 | 187.7 | 5.3 |

## Packing from the weighed dose and the measured height (IN718, 80 um layer; mass 1 %, height 3 um)

| where | powder height (um) | relative error | packing error (absolute, at 0.55) |
|---|---|---|---|
| over the part (t/phi) | 145 | 0.023 | 0.013 |
| over loose powder (t) | 80 | 0.039 | 0.021 |

## Bridge-wide profilometer (1.2 m, 100 mm/s, 50 um pitch, 240 mm field per sensor, 0.5 s to decide)

- line rate 2000 Hz; 6 sensors; 48 M points/s in all; look-ahead 50 mm between the sensor line and the galvo field

## Gas

- cross-flow per 400 mm head, scaled from PR 397: about 552 L/min (estimate)
- open traveling shroud, once-through: 43 m^3/h a head; 8 heads cost about $5,487 an hour at $16/m^3
- enclosure 14 m^3 with recirculating shrouds: purge 43 m^3, leak 4.5 m^3/h; a 100 h build about 494 m^3 ($7,910)
- O2 under a recirculating shroud fed with clean argon, by enclosure O2 and an assumed entrainment (superseded by shroud_cfd.py's CFD, README section 7.1):

| enclosure O2 (ppm) | 10 % entrained | 30 % entrained |
|---|---|---|
| 100 | 14 | 27 |
| 1000 | 95 | 235 |
| 5000 | 459 | 1158 |

Sources: tube_g_s: ../doser-line.md section 1.5 (line tube, 2 starts, 120 rpm); dose_weigh: ../doser-line.md: the tube is weighed before and after each line, ~1 % per layer (estimate there); slot_flow: PR 397 (../pareto/gas-cfd/README.md): a 128 x 5 mm slot at 100 L/min holds 2.5 m/s 3 mm up over the T3 plate; argon_price: issue 426 (../fast-track/analysis/argon/README.md): $16 / std m^3 industrial, $24 UHP; sourced range $10-30; loop: issue 426 option K: a recirculating loop with a gas-tight blower and dryer, 1.1-1.7 std m^3 a build against 15 once-through
