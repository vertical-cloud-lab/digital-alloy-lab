# The scan head's speed limit at 300 and 200 W

Made by [`head_speed.py`](../head_speed.py). The process model caps the scan speed at the head's marking speed scaled from f = 160 to the LINOS f = 254.4 (0.05 m/s grid). The hurrySCAN 25 gives 0.8 m/s at f = 160; SCANLAB's comparison page gives the intelliSCAN III 20 1.0 m/s (read 2026-12-12T09:21Z). Optics as drawn, 30 um layers, plate at 200 C. Build times are to the first coupons with the dwell that holds +10 K, at 30 / 60 % absorbed. AlSi10Mg is a simulation; 316L is an estimate.

| Head | Alloy | Laser | Spot (um) | Speed cap (m/s) | Set: power at the powder, speed, hatch | J/mm3 | Rate (cm3/h) | King | Limited by | Ø40 (h) | Three bars (h) |
|---|---|---|---:|---:|---|---:|---:|---:|---|---:|---:|
| hurrySCAN 25 (LO-HEAD-01) | AlSi10Mg | YLR-300-AC | 76.2 | 1.25 | 258.3 W, 1.25 m/s, 101.2 um | 68.1 | 13.66 | 22.5 | keyhole margin and scan-head speed | 1.43 / 2.87 | 5.6 / 11.21 |
| hurrySCAN 25 (LO-HEAD-01) | AlSi10Mg | YLR-300-AC | 110.0 | 1.25 | 260.9 W, 1.25 m/s, 103.6 um | 67.1 | 13.99 | 13.1 | laser power and scan-head speed | 1.42 / 2.83 | 5.53 / 11.05 |
| hurrySCAN 25 (LO-HEAD-01) | AlSi10Mg | YLR-200-AC | 76.2 | 1.25 | 173.9 W, 1.25 m/s, 67.0 um | 69.2 | 9.05 | 15.2 | laser power and scan-head speed | 1.46 / 2.92 | 5.7 / 11.39 |
| hurrySCAN 25 (LO-HEAD-01) | 316L | YLR-300-AC | 76.2 | 1.25 | 260.9 W, 1.2 m/s, 66.7 um | 108.6 | 8.65 | 27.4 | laser power | 2.29 / 4.58 | 8.94 / 17.89 |
| hurrySCAN 25 (LO-HEAD-01) | 316L | YLR-300-AC | 110.0 | 1.25 | 260.9 W, 1.15 m/s, 72.8 um | 103.9 | 9.04 | 16.2 | laser power | 2.19 / 4.38 | 8.55 / 17.11 |
| hurrySCAN 25 (LO-HEAD-01) | 316L | YLR-200-AC | 76.2 | 1.25 | 173.9 W, 0.8 m/s, 64.3 um | 112.7 | 5.56 | 22.4 | laser power | 2.38 / 4.75 | 9.28 / 18.56 |
| intelliSCAN III 20 (LO-HEAD-08) | AlSi10Mg | YLR-300-AC | 76.2 | 1.55 | 260.9 W, 1.55 m/s, 90.8 um | 61.8 | 15.21 | 20.4 | laser power and scan-head speed | 1.3 / 2.6 | 5.09 / 10.17 |
| intelliSCAN III 20 (LO-HEAD-08) | AlSi10Mg | YLR-300-AC | 110.0 | 1.55 | 260.9 W, 1.55 m/s, 92.2 um | 60.9 | 15.43 | 11.8 | laser power and scan-head speed | 1.28 / 2.57 | 5.01 / 10.02 |
| intelliSCAN III 20 (LO-HEAD-08) | AlSi10Mg | YLR-200-AC | 76.2 | 1.55 | 173.9 W, 1.55 m/s, 56.7 um | 65.9 | 9.5 | 13.6 | laser power and scan-head speed | 1.39 / 2.78 | 5.47 / 10.86 |
| intelliSCAN III 20 (LO-HEAD-08) | 316L | YLR-300-AC | 76.2 | 1.55 | 260.9 W, 1.2 m/s, 66.7 um | 108.6 | 8.65 | 27.4 | laser power | 2.29 / 4.58 | 8.94 / 17.89 |
| intelliSCAN III 20 (LO-HEAD-08) | 316L | YLR-300-AC | 110.0 | 1.55 | 260.9 W, 1.15 m/s, 72.8 um | 103.9 | 9.04 | 16.2 | laser power | 2.19 / 4.38 | 8.55 / 17.11 |
| intelliSCAN III 20 (LO-HEAD-08) | 316L | YLR-200-AC | 76.2 | 1.55 | 173.9 W, 0.8 m/s, 64.3 um | 112.7 | 5.56 | 22.4 | laser power | 2.38 / 4.75 | 9.28 / 18.56 |

The faster head lowers the energy a layer puts into the plate along with the energy density, so the dwell, and the build time with it, shrinks about as much as the rate grows. 316L is held by the laser's power, not the head, so it doesn't change.
