# What the head plate (MK-09) carries: mass and center of gravity (#348, for #350)

Written by `lo_mass.py`. Frame: the model's (mm; z = 0 on the substrate's top face, +y to the back). Masses from the makers where given, else drawn volume x density (est.; full solids, so upper bounds for hollow parts).

## FT-1

| Part | Owner | Mass (kg) | Basis | CG x, y, z (mm) |
|---|---|---:|---|---|
| SCANLAB hurrySCAN 25 (SN 28805: SCANLAB drawing + listing photos) | L3 | 5.800 | maker | 47.7, -40.0, 443.2 |
| LINOS F-Theta-Ronar f = 254 mm (datasheet drawing) | L4 | 1.340 | maker | -0.0, -30.0, 328.5 |
| hurrySCAN input turret (focusing lens) and its base plate (fitted to l | L3 | 0.193 | al 2.7 g/cm3 x volume (est.) | -87.5, -59.9, 380.6 |
| hurrySCAN 45 deg input-mirror block (fitted to listing photos) | L3 | 0.984 | al 2.7 g/cm3 x volume (est.) | -169.8, -59.5, 388.5 |
| hurrySCAN input-mirror mount: kinematic plate, 2 thumbscrews, 4 spring | L3 | 0.278 | ss 7.95 g/cm3 x volume (est.) | -199.5, -58.4, 371.2 |
| hurrySCAN input plate's rail (on the head's 2 x M6) | L3 | 0.116 | al 2.7 g/cm3 x volume (est.) | -83.7, -50.4, 416.8 |
| hurrySCAN input plate (Ø48.7 port, facing up) | L3 | 0.201 | al 2.7 g/cm3 x volume (est.) | -139.1, -57.8, 427.4 |
| hurrySCAN turret's lens cell | L3 | 0.028 | al 2.7 g/cm3 x volume (est.) | -121.6, -59.9, 381.3 |
| hurrySCAN input mirror (in the block) | L3 | 0.015 | glass 2.2 g/cm3 x volume (est.) | -181.7, -59.9, 379.2 |
| Collimator adapter on the input plate's port (MK-22b) | MK-22b | 0.209 | al 2.7 g/cm3 x volume (est.) | -180.2, -59.9, 440.8 |
| Collimator (IPG, affixed to the process fiber; Ø27, 27.4 measured from | L1 | 0.423 | ss 7.95 g/cm3 x volume (est.) | -179.5, -59.9, 484.7 |
| Collimator strain relief (fiber boot) | L1 | 0.003 | rubber 1.2 g/cm3 x volume (est.) | -179.6, -59.9, 555.1 |
| Beam-tube lens collar, clamped on the lens (MK-10) | MK-10 | 0.436 | al 2.7 g/cm3 x volume (est.) | 0.0, -33.4, 303.6 |
| Beam-tube interlock switch: Omron D4NS-2CF tongue switch on the collar | S5 | 0.096 | maker | 80.0, -30.0, 305.1 |
| Photodiode branch (6 parts) | MON4 | 0.244 | sm1 1.0 g/cm3 x volume (est.) | -265.7, -59.5, 442.5 |
| **the FEA's two masses (head + lens)** | | **7.14** | | **38.7, -38.1, 421.7** |
| **with #348's parts** | | **10.12** | | **-11.2, -42.9, 413.0** |
| **with #348's parts and MON4** | | **10.37** | | **-17.2, -43.3, 413.7** |

#348's parts and MON4 add 3.23 kg (45 %) and move the center by -55.9, -5.2, -8.0 mm (x, y, z). Not counted: the process fiber's weight below its last support, and the head's cables and hoses (#352's).

## FT-1V

| Part | Owner | Mass (kg) | Basis | CG x, y, z (mm) |
|---|---|---:|---|---|
| SCANLAB hurrySCAN 25 (SN 28805: SCANLAB drawing + listing photos) | L3 | 5.800 | maker | 47.7, -40.0, 457.9 |
| LINOS F-Theta-Ronar f = 254 mm (datasheet drawing) | L4 | 1.340 | maker | -0.0, -30.0, 343.3 |
| hurrySCAN input turret (focusing lens) and its base plate (fitted to l | L3 | 0.193 | al 2.7 g/cm3 x volume (est.) | -87.5, -59.9, 395.3 |
| hurrySCAN 45 deg input-mirror block (fitted to listing photos) | L3 | 0.984 | al 2.7 g/cm3 x volume (est.) | -169.8, -59.5, 403.3 |
| hurrySCAN input-mirror mount: kinematic plate, 2 thumbscrews, 4 spring | L3 | 0.278 | ss 7.95 g/cm3 x volume (est.) | -199.5, -58.4, 386.0 |
| hurrySCAN input plate's rail (on the head's 2 x M6) | L3 | 0.116 | al 2.7 g/cm3 x volume (est.) | -83.7, -50.4, 431.6 |
| hurrySCAN input plate (Ø48.7 port, facing up) | L3 | 0.201 | al 2.7 g/cm3 x volume (est.) | -139.1, -57.8, 442.2 |
| hurrySCAN turret's lens cell | L3 | 0.028 | al 2.7 g/cm3 x volume (est.) | -121.6, -59.9, 396.0 |
| hurrySCAN input mirror (in the block) | L3 | 0.015 | glass 2.2 g/cm3 x volume (est.) | -181.7, -59.9, 393.9 |
| Collimator adapter on the input plate's port (MK-22b) | MK-22b | 0.209 | al 2.7 g/cm3 x volume (est.) | -180.2, -59.9, 455.5 |
| Collimator (IPG, affixed to the process fiber; Ø27, 27.4 measured from | L1 | 0.423 | ss 7.95 g/cm3 x volume (est.) | -179.5, -59.9, 499.5 |
| Collimator strain relief (fiber boot) | L1 | 0.003 | rubber 1.2 g/cm3 x volume (est.) | -179.6, -59.9, 569.9 |
| Beam-tube lens collar, clamped on the lens (MK-10) | MK-10 | 0.475 | al 2.7 g/cm3 x volume (est.) | -0.0, -30.4, 317.4 |
| Beam-tube interlock switch: Omron D4NS-2CF tongue switch on the collar | S5 | 0.096 | maker | 80.0, -30.0, 319.8 |
| Photodiode branch (6 parts) | MON4 | 0.244 | sm1 1.0 g/cm3 x volume (est.) | -265.7, -59.5, 457.2 |
| **the FEA's two masses (head + lens)** | | **7.14** | | **38.7, -38.1, 436.4** |
| **with #348's parts** | | **10.16** | | **-11.1, -42.7, 427.3** |
| **with #348's parts and MON4** | | **10.40** | | **-17.1, -43.1, 428.0** |

#348's parts and MON4 add 3.26 kg (46 %) and move the center by -55.8, -5.0, -8.4 mm (x, y, z). Not counted: the process fiber's weight below its last support, and the head's cables and hoses (#352's).

