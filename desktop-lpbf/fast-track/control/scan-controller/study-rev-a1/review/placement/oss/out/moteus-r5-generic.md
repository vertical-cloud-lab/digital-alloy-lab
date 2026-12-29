# Placement check: mjbots moteus (hw/r5)

`hw/r5/moteus_r5.kicad_pcb` from https://github.com/mjbots/moteus at `5d9c6693123a68a71894b2b1acdaa12868313307`

Rules: `generic-only.json`. 55 checks: 53 pass, 1 fail, 1 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): FAILED, 1 findings**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| FAIL | should | `auto:decoupling:U2:+5V:1` | U2 (TLV70233PDBVR) pin 1 on +5V: nearest capacitor C5 (1uF) at 5.6 mm, 6.7 mm of copper | gap mm 5; copper mm 12 | 1.1 |  |
| PASS | should | `auto:decoupling:U4:+3V:15` | U4 (FXL6408UMX) pin 15 on +3V: nearest capacitor C14 (0.1uF) at 3.7 mm, 6.4 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U4:+3V:2` | U4 (FXL6408UMX) pin 2 on +3V: nearest capacitor C14 (0.1uF) at 2.9 mm, 5.7 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | must | `auto:serves:C7` | C7 (10uF) on +3V: nearest fitted user is Q8.2 at 8.8 mm | gap mm 20 | 0.4 |  |
| PASS | should | `auto:decoupling:U6:+5V:3` | U6 (TCAN1057AEV-Q1) pin 3 on +5V: nearest capacitor C25 (0.1uF) at 2.1 mm, 4.0 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U5:Net-(U5-VGLS):40` | U5 (DRV8353SRTAR) pin 40 on Net-(U5-VGLS): nearest capacitor C20 (1uF) at 2.0 mm, 2.4 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U3:+3V:23` | U3 (STM32G474CEU6) pin 23 on +3V: nearest capacitor C14 (0.1uF) at 1.9 mm, 2.2 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:Net-(U1-VCC):3` | U1 (MAX15062BATA+T) pin 3 on Net-(U1-VCC): nearest capacitor C2 (1uF) at 1.8 mm, 3.3 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U3:+3V:48` | U3 (STM32G474CEU6) pin 48 on +3V: nearest capacitor C12 (0.1uF) at 1.7 mm, 2.3 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U3:+3V:21` | U3 (STM32G474CEU6) pin 21 on +3V: nearest capacitor C11 (1uF) at 1.6 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U3:+3V:20` | U3 (STM32G474CEU6) pin 20 on +3V: nearest capacitor C11 (1uF) at 1.6 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | must | `auto:serves:C29` | C29 (1uF) on +5V: nearest fitted user is AUX2.1 at 5.4 mm | gap mm 20 | 0.3 |  |
| PASS | should | `auto:decoupling:U5:/Gate Driver/VCP:5` | U5 (DRV8353SRTAR) pin 5 on /Gate Driver/VCP: nearest capacitor C18 (1uF 25V) at 1.3 mm, 2.2 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U3:+3V:1` | U3 (STM32G474CEU6) pin 1 on +3V: nearest capacitor C12 (0.1uF) at 1.3 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | must | `auto:serves:C30` | C30 (1uF) on +3V: nearest fitted user is U3.20 at 5.1 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U6:+3V:5` | U6 (TCAN1057AEV-Q1) pin 5 on +3V: nearest capacitor C24 (0.1uF) at 1.2 mm, 2.8 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C47` | C47 (10uF 50V) on V+: nearest fitted user is Q5.8 at 3.9 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:inductor:L1:+5V` | L1.1 (47uH) on +5V: nearest capacitor to ground is C5 (1uF) at 0.8 mm, 2.9 mm of copper | gap mm 6; copper mm 15 | 0.2 |  |
| PASS | must | `auto:serves:C38` | C38 (10uF 50V) on V+: nearest fitted user is Q1.8 at 3.2 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U3:+3V:35` | U3 (STM32G474CEU6) pin 35 on +3V: nearest capacitor C13 (0.1uF) at 0.8 mm, 0.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C1` | C1 (1uF 100V) on V+: nearest fitted user is U1.1 at 2.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C26` | C26 (0.1uF) on /VT Sense/VBAT_SENSE: nearest fitted user is U3.31 at 2.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C10` | C10 (0.1uF) on +3V: nearest fitted user is U3.20 at 2.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U7:+3V:13` | U7 (MA600) pin 13 on +3V: nearest capacitor C35 (0.1uF) at 0.6 mm, 1.0 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U7:+3V:14` | U7 (MA600) pin 14 on +3V: nearest capacitor C34 (1uF) at 0.6 mm, 1.0 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C25` | C25 (0.1uF) on +5V: nearest fitted user is U6.3 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C9` | C9 (4.7uF) on +3V: nearest fitted user is U3.20 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U5:V+:3` | U5 (DRV8353SRTAR) pin 3 on V+: nearest capacitor C16 (0.1uF 100V) at 0.5 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C20` | C20 (1uF) on Net-(U5-VGLS): nearest fitted user is U5.40 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C14` | C14 (0.1uF) on +3V: nearest fitted user is U3.23 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C2` | C2 (1uF) on Net-(U1-VCC): nearest fitted user is U1.3 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C46` | C46 (10uF 50V) on V+: nearest fitted user is Q5.8 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C11` | C11 (1uF) on +3V: nearest fitted user is U3.20 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U5:Net-(U5-DVDD):38` | U5 (DRV8353SRTAR) pin 38 on Net-(U5-DVDD): nearest capacitor C17 (1uF) at 0.4 mm, 0.9 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C39` | C39 (10uF 50V) on V+: nearest fitted user is Q3.8 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C12` | C12 (0.1uF) on +3V: nearest fitted user is U3.1 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C24` | C24 (0.1uF) on +3V: nearest fitted user is U6.5 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C37` | C37 (10uF 50V) on V+: nearest fitted user is Q1.8 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C15` | C15 (1uF) on +3V: nearest fitted user is U5.24 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C5` | C5 (1uF) on +5V: nearest fitted user is L1.1 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C13` | C13 (0.1uF) on +3V: nearest fitted user is U3.35 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C34` | C34 (1uF) on +3V: nearest fitted user is U7.14 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C35` | C35 (0.1uF) on +3V: nearest fitted user is U7.13 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C4` | C4 (22uF) on +5V: nearest fitted user is U1.4 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C6` | C6 (1uF) on +3V: nearest fitted user is U2.5 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C16` | C16 (0.1uF 100V) on V+: nearest fitted user is U5.3 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C17` | C17 (1uF) on Net-(U5-DVDD): nearest fitted user is U5.38 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C43` | C43 (10uF 50V) on V+: nearest fitted user is Q5.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C42` | C42 (10uF 50V) on V+: nearest fitted user is Q3.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C40` | C40 (10uF 50V) on V+: nearest fitted user is Q3.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C44` | C44 (10uF 50V) on V+: nearest fitted user is Q5.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C36` | C36 (10uF 50V) on V+: nearest fitted user is Q1.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C45` | C45 (10uF 50V) on V+: nearest fitted user is Q5.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C41` | C41 (10uF 50V) on V+: nearest fitted user is Q3.8 at 0.0 mm | gap mm 20 | 0.0 |  |
| INFO | info | `auto:protection:D1:V+` | D1.1 (SMBJ33D-M3/I) on V+: a clamp on a supply rail, 1.2 mm in a straight line from J1.P (not judged; set "rails": "judge" or write a named rule) |  | 0.0 |  |
