# Placement check: planted-cout-moved-routed

`bms-c1-cout-moved.kicad_pcb` from local copy: bms-c1-cout-moved.kicad_pcb at `planted copy`

Rules: `generic-only.json`. 25 checks: 23 pass, 1 fail, 1 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): FAILED, 1 findings**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| FAIL | must | `auto:inductor:L2:+3V3` | L2.2 (22µH) on +3V3: nearest capacitor to ground is C19 (100nF) at 20.7 mm, 35.5 mm of copper | gap mm 6; copper mm 15 | 3.4 |  |
| PASS | should | `auto:protection:D12:/BAT-` | D12.2 (SMCJ70A) on /BAT-: 40.0 mm of copper from P2.1; no IC pin is nearer the connector | copper mm 20 | 2.0 |  |
| PASS | should | `auto:decoupling:U4:/BQ76952/BAT` | U4 (BQ76952) pin 47 on /BQ76952/BAT: nearest capacitor C29 (100pF) at 4.2 mm, 5.6 mm of copper | gap mm 5; copper mm 12 | 0.8 |  |
| PASS | should | `auto:protection:D8:/CAN_L` | D8.1 (PESD2CANFD) on /CAN_L: 15.8 mm of copper from J4.2 | copper mm 20 | 0.8 |  |
| PASS | should | `auto:protection:D8:/CAN_H` | D8.2 (PESD2CANFD) on /CAN_H: 10.4 mm of copper from J4.1 | copper mm 20 | 0.5 |  |
| PASS | must | `auto:serves:C25` | C25 (1µF) on /BQ76952/BAT: nearest fitted user is U4.47 at 6.0 mm | gap mm 20 | 0.3 |  |
| PASS | should | `auto:decoupling:U4:/REG18` | U4 (BQ76952) pin 24 on /REG18: nearest capacitor C20 (2.2µF) at 1.3 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U5:+3V3:3` | U5 (ESP32-C3-MINI-1) pin 3 on +3V3: nearest capacitor C19 (100nF) at 1.2 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C29` | C29 (100pF) on /BQ76952/BAT: nearest fitted user is U4.47 at 4.2 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U3:/Power Supply/VIN:3` | U3 (LMR38010) pin 3 on /Power Supply/VIN: nearest capacitor C40 (100nF) at 0.9 mm, 2.3 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C17` | C17 (47µF) on +3V3: nearest fitted user is U5.3 at 6.8 mm | gap mm 40 | 0.2 |  |
| PASS | should | `auto:decoupling:U2:+3V3:8` | U2 (SN65HVD75) pin 8 on +3V3: nearest capacitor C36 (100nF) at 0.8 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C46` | C46 (10µF) on +3V3: nearest fitted user is U5.3 at 3.0 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:+3V3:3` | U1 (SN65HVD230) pin 3 on +3V3: nearest capacitor C21 (100nF) at 0.5 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:protection:D3:/ESP32-C3 MCU/USB_D-` | D3.2 (ESD5B5.0ST1G) on /ESP32-C3 MCU/USB_D-: 1.9 mm of copper from J3.B7 | copper mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C18` | C18 (47µF) on +3V3: nearest fitted user is J6.3 at 3.4 mm | gap mm 40 | 0.1 |  |
| PASS | must | `auto:serves:C20` | C20 (2.2µF) on /REG18: nearest fitted user is U4.24 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D4:/ESP32-C3 MCU/USB_D+` | D4.2 (ESD5B5.0ST1G) on /ESP32-C3 MCU/USB_D+: 1.3 mm of copper from J3.B6 | copper mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C19` | C19 (100nF) on +3V3: nearest fitted user is U5.3 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C22` | C22 (2.2µF) on /Power Supply/VIN: nearest fitted user is D1.1 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C40` | C40 (100nF) on /Power Supply/VIN: nearest fitted user is U3.3 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C36` | C36 (100nF) on +3V3: nearest fitted user is U2.8 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C23` | C23 (2.2µF) on /Power Supply/VIN: nearest fitted user is D1.1 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C21` | C21 (100nF) on +3V3: nearest fitted user is U1.3 at 0.5 mm | gap mm 20 | 0.0 |  |
| INFO | info | `auto:protection:D12:/BAT+` | D12.1 (SMCJ70A) on /BAT+: 19.9 mm in a straight line from P1.1; the copper between them is not one the path model follows (not judged) |  | 0.0 |  |
