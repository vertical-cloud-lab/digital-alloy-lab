# Placement check: mjbots moteus c1

`hw/c1/moteus_c1.kicad_pcb` from https://github.com/mjbots/moteus at `5d9c6693123a68a71894b2b1acdaa12868313307`

Rules: `generic-only.json`. 50 checks: 48 pass, 0 fail, 2 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): passed**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| PASS | must | `auto:serves:C29` | C29 (0.1uF) on /VT Sense/VBAT_SENSE: nearest fitted user is U3.31 at 8.3 mm | gap mm 20 | 0.4 |  |
| PASS | should | `auto:decoupling:U4:Net-(U4-VCP):3` | U4 (DRV8323SRTAR) pin 3 on Net-(U4-VCP): nearest capacitor C14 (1uF 25V) at 1.8 mm, 2.1 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U4:V+:4` | U4 (DRV8323SRTAR) pin 4 on V+: nearest capacitor C15 (0.1uF 100V) at 0.8 mm, 4.2 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | must | `auto:serves:C40` | C40 (4.7uF 100V) on V+: nearest fitted user is Q5.8 at 5.4 mm | gap mm 20 | 0.3 |  |
| PASS | must | `auto:serves:C7` | C7 (10uF) on +3V: nearest fitted user is AUX1.1 at 4.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:inductor:L1:+5V` | L1.1 (47uH) on +5V: nearest capacitor to ground is C2 (22uF) at 1.0 mm, 3.3 mm of copper | gap mm 6; copper mm 15 | 0.2 |  |
| PASS | should | `auto:decoupling:U6:+3V:12` | U6 (AS5047P-ATSM) pin 12 on +3V: nearest capacitor C37 (0.1uF) at 0.5 mm, 2.5 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U3:+3V:23` | U3 (STM32G474CEU6) pin 23 on +3V: nearest capacitor C13 (0.1uF) at 0.1 mm, 2.3 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U2:+5V:1` | U2 (TLV70233PDBVR) pin 1 on +5V: nearest capacitor C3 (1uF) at 0.9 mm, 0.9 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C49` | C49 (4.7uF 100V) on V+: nearest fitted user is Q5.8 at 3.3 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C44` | C44 (4.7uF 100V) on V+: nearest fitted user is Q1.8 at 3.0 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:Net-(U1-VCC):3` | U1 (MAX15062BATA+T) pin 3 on Net-(U1-VCC): nearest capacitor C5 (1uF) at 0.7 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U5:+3V:5` | U5 (TCAN1057AEV-Q1) pin 5 on +3V: nearest capacitor C26 (0.1uF) at 0.7 mm, 1.0 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U4:Net-(U4-DVDD):33` | U4 (DRV8323SRTAR) pin 33 on Net-(U4-DVDD): nearest capacitor C17 (1uF) at 0.6 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U3:+3V:20` | U3 (STM32G474CEU6) pin 20 on +3V: nearest capacitor C9 (0.1uF) at 0.1 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U3:+3V:21` | U3 (STM32G474CEU6) pin 21 on +3V: nearest capacitor C9 (0.1uF) at 0.2 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U5:+5V:3` | U5 (TCAN1057AEV-Q1) pin 3 on +5V: nearest capacitor C27 (0.1uF) at 0.3 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C45` | C45 (4.7uF 100V) on V+: nearest fitted user is Q3.8 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U3:+3V:35` | U3 (STM32G474CEU6) pin 35 on +3V: nearest capacitor C12 (0.1uF) at 0.5 mm, 0.9 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U3:+3V:1` | U3 (STM32G474CEU6) pin 1 on +3V: nearest capacitor C11 (0.1uF) at 0.0 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U3:+3V:48` | U3 (STM32G474CEU6) pin 48 on +3V: nearest capacitor C11 (0.1uF) at 0.4 mm, 1.0 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C39` | C39 (4.7uF 100V) on V+: nearest fitted user is Q1.8 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C1` | C1 (1uF 100V) on V+: nearest fitted user is U1.1 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C2` | C2 (22uF) on +5V: nearest fitted user is L1.1 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C15` | C15 (0.1uF 100V) on V+: nearest fitted user is U4.4 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C26` | C26 (0.1uF) on +3V: nearest fitted user is U5.5 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C3` | C3 (1uF) on +5V: nearest fitted user is U2.1 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C43` | C43 (4.7uF 100V) on V+: nearest fitted user is Q1.8 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C5` | C5 (1uF) on Net-(U1-VCC): nearest fitted user is U1.3 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C17` | C17 (1uF) on Net-(U4-DVDD): nearest fitted user is U4.33 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C41` | C41 (4.7uF 100V) on V+: nearest fitted user is Q5.8 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C4` | C4 (1uF) on +3V: nearest fitted user is U2.5 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C37` | C37 (0.1uF) on +3V: nearest fitted user is U6.12 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C12` | C12 (0.1uF) on +3V: nearest fitted user is U3.35 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C48` | C48 (4.7uF 100V) on V+: nearest fitted user is Q5.8 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C18` | C18 (1uF) on +3V: nearest fitted user is U4.24 at 0.2 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C31` | C31 (1uF) on +5V: nearest fitted user is AUX2.1 at 0.3 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C27` | C27 (0.1uF) on +5V: nearest fitted user is U5.3 at 0.3 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C32` | C32 (1uF) on +3V: nearest fitted user is AUX2.2 at 0.1 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C8` | C8 (4.7uF) on +3V: nearest fitted user is U3.20 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C9` | C9 (0.1uF) on +3V: nearest fitted user is U3.20 at 0.1 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C11` | C11 (0.1uF) on +3V: nearest fitted user is U3.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C13` | C13 (0.1uF) on +3V: nearest fitted user is U3.23 at 0.1 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C10` | C10 (1uF) on +3V: nearest fitted user is U3.21 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C47` | C47 (4.7uF 100V) on V+: nearest fitted user is Q3.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C42` | C42 (4.7uF 100V) on V+: nearest fitted user is Q1.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C38` | C38 (4.7uF 100V) on V+: nearest fitted user is Q5.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C46` | C46 (4.7uF 100V) on V+: nearest fitted user is Q3.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| INFO | info | `auto:decoupling:U6:Net-(U6-VDD):11` | U6 supply pin 11 on Net-(U6-VDD): no capacitor on this net (the pin is typed as a supply input but the net is not named like a supply: not judged) |  | 0.0 |  |
| INFO | info | `auto:protection:D1:V+` | D1.1 (SMBJ48D-M3/I) on V+: a clamp on a supply rail, 6.2 mm in a straight line from J1.P (not judged; set "rails": "judge" or write a named rule) |  | 0.0 |  |
