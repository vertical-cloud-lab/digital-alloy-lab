# What the head plate (MK-09) carries: mass and center of gravity (#348, for #350)

Written by `lo_mass.py`. Frame: the model's (mm; z = 0 on the substrate's top face, +y to the back). Masses from the makers where given, else drawn volume x density (est.; full solids, so upper bounds for hollow parts).

## FT-1

| Part | Owner | Mass (kg) | Basis | CG x, y, z (mm) |
|---|---|---:|---|---|
| SCANLAB hurrySCAN 25 (SN 28805: SCANLAB drawing + listing photos) | L3 | 5.800 | maker | 47.5, -45.3, 438.8 |
| LINOS F-Theta-Ronar f = 254 mm (datasheet drawing) | L4 | 1.340 | maker | -0.0, -30.0, 323.9 |
| hurrySCAN input turret (focusing lens) and its base plate (listing pho | L3 | 0.239 | al 2.7 g/cm3 x volume (est.) | -88.6, -59.9, 393.8 |
| hurrySCAN 45 deg input-mirror block (listing photos; square to the hou | L3 | 0.688 | al 2.7 g/cm3 x volume (est.) | -139.8, -59.9, 393.9 |
| hurrySCAN input-mirror mount: kinematic plate, 2 thumbscrews, 3 spring | L3 | 0.200 | ss 7.95 g/cm3 x volume (est.) | -163.2, -59.9, 371.9 |
| hurrySCAN input plate (Ø35 port, facing up) and gusset | L3 | 0.230 | al 2.7 g/cm3 x volume (est.) | -132.2, -59.9, 431.1 |
| Collimator adapter on the input plate's port (MK-22b) | MK-22b | 0.124 | al 2.7 g/cm3 x volume (est.) | -145.5, -59.9, 450.8 |
| Collimator (IPG, affixed to the process fiber; Ø27 est.: measure on ar | L1 | 0.423 | ss 7.95 g/cm3 x volume (est.) | -144.3, -59.9, 490.8 |
| Collimator strain relief (fiber boot) | L1 | 0.003 | rubber 1.2 g/cm3 x volume (est.) | -144.3, -59.9, 561.2 |
| Beam-tube lens collar, clamped on the lens (MK-10) | MK-10 | 0.436 | al 2.7 g/cm3 x volume (est.) | 0.0, -33.4, 303.6 |
| Beam-tube interlock switch: Omron D4NS-2CF tongue switch on the collar | S5 | 0.096 | maker | 80.0, -30.0, 305.1 |
| Photodiode branch on the mirror block: FESH1000, bandpass, AC254-050-B | MON4 | 0.094 | sm1 1.0 g/cm3 x volume (est.) | -251.7, -59.9, 390.2 |
| **the FEA's two masses (head + lens)** | | **7.14** | | **38.6, -42.4, 417.2** |
| **with #348's parts** | | **9.58** | | **2.4, -45.4, 411.8** |
| **with #348's parts and MON4** | | **9.67** | | **-0.0, -45.5, 411.6** |

#348's parts and MON4 add 2.53 kg (35 %) and move the center by -38.6, -3.1, -5.6 mm (x, y, z). Not counted: the process fiber's weight below its last support, and the head's cables and hoses (#352's).

## FT-1V

| Part | Owner | Mass (kg) | Basis | CG x, y, z (mm) |
|---|---|---:|---|---|
| SCANLAB hurrySCAN 25 (SN 28805: SCANLAB drawing + listing photos) | L3 | 5.800 | maker | 47.5, -45.3, 461.2 |
| LINOS F-Theta-Ronar f = 254 mm (datasheet drawing) | L4 | 1.340 | maker | -0.0, -30.0, 346.3 |
| hurrySCAN input turret (focusing lens) and its base plate (listing pho | L3 | 0.239 | al 2.7 g/cm3 x volume (est.) | -88.6, -59.9, 416.2 |
| hurrySCAN 45 deg input-mirror block (listing photos; square to the hou | L3 | 0.688 | al 2.7 g/cm3 x volume (est.) | -139.8, -59.9, 416.3 |
| hurrySCAN input-mirror mount: kinematic plate, 2 thumbscrews, 3 spring | L3 | 0.200 | ss 7.95 g/cm3 x volume (est.) | -163.2, -59.9, 394.3 |
| hurrySCAN input plate (Ø35 port, facing up) and gusset | L3 | 0.230 | al 2.7 g/cm3 x volume (est.) | -132.2, -59.9, 453.5 |
| Collimator adapter on the input plate's port (MK-22b) | MK-22b | 0.124 | al 2.7 g/cm3 x volume (est.) | -145.5, -59.9, 473.2 |
| Collimator (IPG, affixed to the process fiber; Ø27 est.: measure on ar | L1 | 0.423 | ss 7.95 g/cm3 x volume (est.) | -144.3, -59.9, 513.2 |
| Collimator strain relief (fiber boot) | L1 | 0.003 | rubber 1.2 g/cm3 x volume (est.) | -144.3, -59.9, 583.6 |
| Beam-tube lens collar, clamped on the lens (MK-10) | MK-10 | 0.475 | al 2.7 g/cm3 x volume (est.) | -0.0, -30.4, 325.0 |
| Beam-tube interlock switch: Omron D4NS-2CF tongue switch on the collar | S5 | 0.096 | maker | 80.0, -30.0, 327.5 |
| Photodiode branch on the mirror block: FESH1000, bandpass, AC254-050-B | MON4 | 0.094 | sm1 1.0 g/cm3 x volume (est.) | -251.7, -59.9, 412.6 |
| **the FEA's two masses (head + lens)** | | **7.14** | | **38.6, -42.4, 439.6** |
| **with #348's parts** | | **9.62** | | **2.4, -45.2, 433.7** |
| **with #348's parts and MON4** | | **9.71** | | **-0.0, -45.3, 433.5** |

#348's parts and MON4 add 2.57 kg (36 %) and move the center by -38.6, -2.9, -6.1 mm (x, y, z). Not counted: the process fiber's weight below its last support, and the head's cables and hoses (#352's).

