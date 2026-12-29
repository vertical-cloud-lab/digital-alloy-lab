# Placement check: SparkFun XRP Controller

`Hardware/SparkFun_XRP_Controller.kicad_pcb` from https://github.com/sparkfun/SparkFun_XRP_Controller at `86c4cd7fbc40c49308ec9d28007809906f18eec3`

Rules: `generic-only.json`. 65 checks: 63 pass, 0 fail, 2 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): passed**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| PASS | should | `auto:decoupling:U1:3.3V:76` | U1 (RP2350B) pin 76 on 3.3V: nearest capacitor C1 (0.1uF) at 3.5 mm, 4.7 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:crystal:Y1:1` | Y1.1 to U1.30: 4.8 mm apart, 7.4 mm of copper; load capacitor C17 at 0.4 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.5 |  |
| PASS | should | `auto:decoupling:U4:VIN:1` | U4 (AP63357DV-7) pin 1 on VIN: nearest capacitor C21 (22uF) at 1.9 mm, 3.3 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | must | `auto:inductor:L2:5V` | L2.2 (6.8uH) on 5V: nearest capacitor to ground is C24 (22uF) at 2.1 mm, 4.6 mm of copper | gap mm 6; copper mm 15 | 0.4 |  |
| PASS | must | `auto:serves:C28` | C28 (0.1uF) on 3.3V: nearest fitted user is J16.3 at 6.7 mm | gap mm 20 | 0.3 |  |
| PASS | should | `auto:decoupling:U6:3.3V:5` | U6 (LSM6DSOX) pin 5 on 3.3V: nearest capacitor C29 (0.1uF) at 1.1 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U1:Net-(U1-VREG_AVDD):61` | U1 (RP2350B) pin 61 on Net-(U1-VREG_AVDD): nearest capacitor C14 (4.7uF) at 1.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C32` | C32 (22uF) on VIN: nearest fitted user is U7.10 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C35` | C35 (22uF) on VIN: nearest fitted user is U8.10 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U2:3.3V:8` | U2 (W25Q128JVPIM) pin 8 on 3.3V: nearest capacitor C19 (0.1uF) at 0.9 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U6:3.3V:8` | U6 (LSM6DSOX) pin 8 on 3.3V: nearest capacitor C30 (0.1uF) at 0.8 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U3:3.3V:8` | U3 (APS6404L-3SQR-ZR) pin 8 on 3.3V: nearest capacitor C20 (0.1uF) at 0.7 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:3.3V:24` | U1 (RP2350B) pin 24 on 3.3V: nearest capacitor C4 (0.1uF) at 0.7 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C1` | C1 (0.1uF) on 3.3V: nearest fitted user is U1.5 at 2.6 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U5:VSYS:1` | U5 (RT9080-3.3) pin 1 on VSYS: nearest capacitor C26 (4.7uF) at 0.6 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:3.3V:60` | U1 (RP2350B) pin 60 on 3.3V: nearest capacitor C8 (0.1uF) at 0.6 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C24` | C24 (22uF) on 5V: nearest fitted user is L2.2 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C41` | C41 (22uF) on 5V: nearest fitted user is J9.2 at 2.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C38` | C38 (22uF) on 5V: nearest fitted user is J10.2 at 2.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C25` | C25 (22uF) on 5V: nearest fitted user is L2.2 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C40` | C40 (22uF) on 5V: nearest fitted user is J11.2 at 2.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C39` | C39 (22uF) on 5V: nearest fitted user is J8.2 at 2.2 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:3.3V:5` | U1 (RP2350B) pin 5 on 3.3V: nearest capacitor C2 (0.1uF) at 0.6 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:1.1V:10` | U1 (RP2350B) pin 10 on 1.1V: nearest capacitor C10 (0.1uF) at 0.6 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:3.3V:15` | U1 (RP2350B) pin 15 on 3.3V: nearest capacitor C3 (0.1uF) at 0.6 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:3.3V:29` | U1 (RP2350B) pin 29 on 3.3V: nearest capacitor C5 (0.1uF) at 0.5 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:3.3V:50` | U1 (RP2350B) pin 50 on 3.3V: nearest capacitor C7 (0.1uF) at 0.6 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:1.1V:51` | U1 (RP2350B) pin 51 on 1.1V: nearest capacitor C11 (0.1uF) at 0.6 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:ADC_VREF:59` | U1 (RP2350B) pin 59 on ADC_VREF: nearest capacitor C13 (4.7uF) at 0.6 mm, 1.0 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:3.3V:68` | U1 (RP2350B) pin 68 on 3.3V: nearest capacitor C9 (0.1uF) at 0.6 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:3.3V:69` | U1 (RP2350B) pin 69 on 3.3V: nearest capacitor C9 (0.1uF) at 0.6 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U8:VIN:10` | U8 (DRV8411A) pin 10 on VIN: nearest capacitor C37 (0.1uF) at 0.4 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:1.1V:32` | U1 (RP2350B) pin 32 on 1.1V: nearest capacitor C12 (4.7uF) at 0.5 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:3.3V:41` | U1 (RP2350B) pin 41 on 3.3V: nearest capacitor C6 (0.1uF) at 0.5 mm, 0.9 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U7:VIN:10` | U7 (DRV8411A) pin 10 on VIN: nearest capacitor C34 (0.1uF) at 0.4 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:inductor:L1:1.1V` | L1.1 (3.3uH) on 1.1V: nearest capacitor to ground is C16 (4.7uF) at 0.4 mm, 1.3 mm of copper | gap mm 6; copper mm 15 | 0.1 |  |
| PASS | must | `auto:serves:C36` | C36 (22uF) on VIN: nearest fitted user is U8.10 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C33` | C33 (22uF) on VIN: nearest fitted user is U7.10 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:3.3V:64` | U1 (RP2350B) pin 64 on 3.3V: nearest capacitor C15 (4.7uF) at 0.4 mm, 1.0 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C14` | C14 (4.7uF) on Net-(U1-VREG_AVDD): nearest fitted user is U1.61 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C29` | C29 (0.1uF) on 3.3V: nearest fitted user is U6.5 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C19` | C19 (0.1uF) on 3.3V: nearest fitted user is U2.8 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C30` | C30 (0.1uF) on 3.3V: nearest fitted user is U6.8 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C20` | C20 (0.1uF) on 3.3V: nearest fitted user is U3.8 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C10` | C10 (0.1uF) on 1.1V: nearest fitted user is U1.10 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C5` | C5 (0.1uF) on 3.3V: nearest fitted user is U1.29 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C26` | C26 (4.7uF) on VSYS: nearest fitted user is U5.1 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C6` | C6 (0.1uF) on 3.3V: nearest fitted user is U1.41 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C9` | C9 (0.1uF) on 3.3V: nearest fitted user is U1.69 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C11` | C11 (0.1uF) on 1.1V: nearest fitted user is U1.51 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C7` | C7 (0.1uF) on 3.3V: nearest fitted user is U1.50 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C3` | C3 (0.1uF) on 3.3V: nearest fitted user is U1.15 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C27` | C27 (4.7uF) on 3.3V: nearest fitted user is U5.5 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C2` | C2 (0.1uF) on 3.3V: nearest fitted user is U1.5 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C8` | C8 (0.1uF) on 3.3V: nearest fitted user is U1.60 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C13` | C13 (4.7uF) on ADC_VREF: nearest fitted user is U1.59 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C4` | C4 (0.1uF) on 3.3V: nearest fitted user is U1.24 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C21` | C21 (22uF) on VIN: nearest fitted user is Q9.3 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C37` | C37 (0.1uF) on VIN: nearest fitted user is U8.10 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C16` | C16 (4.7uF) on 1.1V: nearest fitted user is L1.1 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C34` | C34 (0.1uF) on VIN: nearest fitted user is U7.10 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C12` | C12 (4.7uF) on 1.1V: nearest fitted user is U1.32 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C15` | C15 (4.7uF) on 3.3V: nearest fitted user is U1.64 at 0.4 mm | gap mm 20 | 0.0 |  |
| INFO | info | `auto:decoupling:U8:MOTOR_R{slash}4_VREF:15` | U8 supply pin 15 on MOTOR_R{slash}4_VREF: no capacitor on this net (the pin is typed as a supply input but the net is not named like a supply: not judged) |  | 0.0 |  |
| INFO | info | `auto:decoupling:U7:MOTOR_L{slash}3_VREF:15` | U7 supply pin 15 on MOTOR_L{slash}3_VREF: no capacitor on this net (the pin is typed as a supply input but the net is not named like a supply: not judged) |  | 0.0 |  |
