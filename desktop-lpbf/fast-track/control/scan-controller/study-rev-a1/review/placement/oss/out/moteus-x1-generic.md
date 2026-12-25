# Placement check: mjbots moteus x1

`hw/x1/moteus_x1.kicad_pcb` from https://github.com/mjbots/moteus at `5d9c6693123a68a71894b2b1acdaa12868313307`

Rules: `generic-only.json`. 86 checks: 85 pass, 0 fail, 1 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): passed**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| PASS | must | `auto:serves:C32` | C32 (0.1uF) on /VT Sense/VBAT_SENSE: nearest fitted user is U4.31 at 13.1 mm | gap mm 20 | 0.7 |  |
| PASS | should | `auto:decoupling:U7:+3V:13` | U7 (MA600) pin 13 on +3V: nearest capacitor C44 (0.1uF) at 2.6 mm, 3.4 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U8:+3V:13` | U8 (SN65HVD35DR) pin 13 on +3V: nearest capacitor C81 (0.1uF) at 2.1 mm, 2.5 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | must | `auto:serves:C82` | C82 (4.7uF) on +12V: nearest fitted user is L2.1 at 8.1 mm | gap mm 20 | 0.4 |  |
| PASS | should | `auto:decoupling:U7:+3V:14` | U7 (MA600) pin 14 on +3V: nearest capacitor C42 (1uF) at 1.8 mm, 2.1 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U5:Net-(U5-VCP):5` | U5 (DRV8353SRTAR) pin 5 on Net-(U5-VCP): nearest capacitor C21 (1uF 25V) at 1.8 mm, 2.3 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U5:+12V:3` | U5 (DRV8353SRTAR) pin 3 on +12V: nearest capacitor C19 (0.1uF 100V) at 1.6 mm, 2.2 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U5:Net-(U5-DVDD):38` | U5 (DRV8353SRTAR) pin 38 on Net-(U5-DVDD): nearest capacitor C20 (1uF) at 1.5 mm, 2.0 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | must | `auto:serves:C69` | C69 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 6.0 mm | gap mm 20 | 0.3 |  |
| PASS | must | `auto:serves:C66` | C66 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 6.0 mm | gap mm 20 | 0.3 |  |
| PASS | must | `auto:serves:C80` | C80 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 4.8 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C6` | C6 (1uF) on Net-(U1-EXTVCC): nearest fitted user is U1.7 at 4.9 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C46` | C46 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 4.8 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U4:+3V:23` | U4 (STM32G474CEU6) pin 23 on +3V: nearest capacitor C14 (1uF) at 1.2 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U4:+3V:21` | U4 (STM32G474CEU6) pin 21 on +3V: nearest capacitor C13 (0.1uF) at 1.0 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:inductor:L3:+3V` | L3.1 (2.2uH) on +3V: nearest capacitor to ground is C9 (22uF) at 0.5 mm, 3.0 mm of copper | gap mm 6; copper mm 15 | 0.2 |  |
| PASS | should | `auto:decoupling:U4:+3V:1` | U4 (STM32G474CEU6) pin 1 on +3V: nearest capacitor C15 (0.1uF) at 1.0 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U4:+3V:48` | U4 (STM32G474CEU6) pin 48 on +3V: nearest capacitor C15 (0.1uF) at 1.0 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C78` | C78 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C45` | C45 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C77` | C77 (4.7uF 100V) on V+: nearest fitted user is Q3.3 at 3.8 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C79` | C79 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C75` | C75 (4.7uF 100V) on V+: nearest fitted user is Q3.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C63` | C63 (4.7uF 100V) on V+: nearest fitted user is Q3.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C60` | C60 (4.7uF 100V) on V+: nearest fitted user is Q3.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:inductor:L1:+5V` | L1.1 (2.2uH) on +5V: nearest capacitor to ground is C4 (22uF) at 0.7 mm, 2.9 mm of copper | gap mm 6; copper mm 15 | 0.2 |  |
| PASS | must | `auto:serves:C72` | C72 (4.7uF 100V) on V+: nearest fitted user is D3.1 at 3.5 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U5:Net-(U5-VGLS):40` | U5 (DRV8353SRTAR) pin 40 on Net-(U5-VGLS): nearest capacitor C23 (1uF) at 0.9 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U8:+3V:14` | U8 (SN65HVD35DR) pin 14 on +3V: nearest capacitor C81 (0.1uF) at 0.8 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U4:+3V:20` | U4 (STM32G474CEU6) pin 20 on +3V: nearest capacitor C13 (0.1uF) at 0.8 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U4:+3V:35` | U4 (STM32G474CEU6) pin 35 on +3V: nearest capacitor C16 (0.1uF) at 0.8 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:inductor:L2:+12V` | L2.1 (100uH) on +12V: nearest capacitor to ground is C7 (22uF) at 0.9 mm, 2.2 mm of copper | gap mm 6; copper mm 15 | 0.1 |  |
| PASS | must | `auto:serves:C44` | C44 (0.1uF) on +3V: nearest fitted user is U7.13 at 2.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C76` | C76 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 2.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C49` | C49 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 2.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U6:+3V:5` | U6 (TCAN1057AEV-Q1) pin 5 on +3V: nearest capacitor C30 (0.1uF) at 0.3 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:Net-(U1-VCC):3` | U1 (MAX17760ATC+) pin 3 on Net-(U1-VCC): nearest capacitor C3 (1uF) at 0.6 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U6:+5V:3` | U6 (TCAN1057AEV-Q1) pin 3 on +5V: nearest capacitor C31 (0.1uF) at 0.3 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C10` | C10 (10uF) on +3V: nearest fitted user is AUX1.2 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C42` | C42 (1uF) on +3V: nearest fitted user is U7.14 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C19` | C19 (0.1uF 100V) on +12V: nearest fitted user is U5.3 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C20` | C20 (1uF) on Net-(U5-DVDD): nearest fitted user is U5.38 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C12` | C12 (4.7uF) on +3V: nearest fitted user is U4.21 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C74` | C74 (4.7uF 100V) on V+: nearest fitted user is Q3.3 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C48` | C48 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C47` | C47 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C1` | C1 (1uF 100V) on V+: nearest fitted user is U1.1 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C14` | C14 (1uF) on +3V: nearest fitted user is U4.23 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C18` | C18 (1uF) on +3V: nearest fitted user is U5.24 at 0.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C15` | C15 (0.1uF) on +3V: nearest fitted user is U4.48 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C17` | C17 (0.1uF) on +3V: nearest fitted user is U4.23 at 0.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C23` | C23 (1uF) on Net-(U5-VGLS): nearest fitted user is U5.40 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C81` | C81 (0.1uF) on +3V: nearest fitted user is U8.14 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C13` | C13 (0.1uF) on +3V: nearest fitted user is U4.20 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C2` | C2 (0.1uF 100V) on V+: nearest fitted user is U1.1 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C7` | C7 (22uF) on +12V: nearest fitted user is L2.1 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C16` | C16 (0.1uF) on +3V: nearest fitted user is U4.35 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C3` | C3 (1uF) on Net-(U1-VCC): nearest fitted user is U1.3 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C9` | C9 (22uF) on +3V: nearest fitted user is L3.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C41` | C41 (1uF) on +5V: nearest fitted user is AUX1.1 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C43` | C43 (1uF) on +3V: nearest fitted user is AUX1.2 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C31` | C31 (0.1uF) on +5V: nearest fitted user is U6.3 at 0.3 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C73` | C73 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 0.2 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C30` | C30 (0.1uF) on +3V: nearest fitted user is U6.5 at 0.3 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C52` | C52 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 0.2 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C64` | C64 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C36` | C36 (1uF) on +3V: nearest fitted user is AUX2.2 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C54` | C54 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C65` | C65 (4.7uF 100V) on V+: nearest fitted user is Q3.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C68` | C68 (4.7uF 100V) on V+: nearest fitted user is Q3.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C53` | C53 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C56` | C56 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C50` | C50 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C70` | C70 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C4` | C4 (22uF) on +5V: nearest fitted user is J3.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C62` | C62 (4.7uF 100V) on V+: nearest fitted user is Q3.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C57` | C57 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C58` | C58 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C61` | C61 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C71` | C71 (4.7uF 100V) on V+: nearest fitted user is Q3.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C51` | C51 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C35` | C35 (1uF) on +5V: nearest fitted user is AUX2.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C67` | C67 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C59` | C59 (4.7uF 100V) on V+: nearest fitted user is Q5.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C55` | C55 (4.7uF 100V) on V+: nearest fitted user is Q1.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| INFO | info | `auto:protection:D3:V+` | D3.1 (SMBJ51D-M3/I) on V+: a clamp on a supply rail, 17.8 mm in a straight line from J1.P (not judged; set "rails": "judge" or write a named rule) |  | 0.0 |  |
