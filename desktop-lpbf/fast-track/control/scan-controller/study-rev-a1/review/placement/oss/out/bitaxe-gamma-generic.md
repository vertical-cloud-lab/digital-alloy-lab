# Placement check: Bitaxe Gamma

`bitaxeGamma.kicad_pcb` from https://github.com/bitaxeorg/bitaxeGamma at `f04c421e28d2c7b5b8db8a6ac4ae3801cae59384`

Rules: `generic-only.json`. 62 checks: 54 pass, 8 fail, 0 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): FAILED, 8 findings**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| FAIL | should | `auto:decoupling:U10:/3V3:1` | U10 (EMC2101) pin 1 on /3V3: nearest capacitor C49 (0.1uF) at 38.2 mm, 40.9 mm of copper | gap mm 5; copper mm 12 | 7.6 |  |
| FAIL | should | `auto:decoupling:U8:/VDD:31` | U8 (BM1370_mode1) pin 31 on /VDD: nearest capacitor C40 (1uF) at 8.0 mm, 13.5 mm of copper | gap mm 5; copper mm 12 | 1.6 |  |
| FAIL | should | `auto:decoupling:U8:/BM1370/VDD1_0:1` | U8 (BM1370_mode1) pin 1 on /BM1370/VDD1_0: nearest capacitor C34 (1uF) at 6.4 mm, 7.9 mm of copper | gap mm 5; copper mm 12 | 1.3 |  |
| FAIL | should | `auto:decoupling:U8:/BM1370/VDD1_1:30` | U8 (BM1370_mode1) pin 30 on /BM1370/VDD1_1: nearest capacitor C44 (1uF) at 6.4 mm, 7.5 mm of copper | gap mm 5; copper mm 12 | 1.3 |  |
| FAIL | should | `auto:decoupling:U8:/BM1370/VDD2_0:2` | U8 (BM1370_mode1) pin 2 on /BM1370/VDD2_0: nearest capacitor C32 (1uF) at 5.6 mm, 7.6 mm of copper | gap mm 5; copper mm 12 | 1.1 |  |
| FAIL | should | `auto:decoupling:U8:/BM1370/VDD2_1:29` | U8 (BM1370_mode1) pin 29 on /BM1370/VDD2_1: nearest capacitor C46 (1uF) at 5.5 mm, 7.5 mm of copper | gap mm 5; copper mm 12 | 1.1 |  |
| FAIL | should | `auto:decoupling:U9:/BM1370/1V2:16` | U9 (SN74AVC4T774) pin 16 on /BM1370/1V2: nearest capacitor C47 (0.1uF) at 5.3 mm, 7.4 mm of copper | gap mm 5; copper mm 12 | 1.1 |  |
| FAIL | should | `auto:decoupling:U8:/BM1370/VDD3_0:3` | U8 (BM1370_mode1) pin 3 on /BM1370/VDD3_0: nearest capacitor C28 (1uF) at 5.0 mm, 7.2 mm of copper | gap mm 5; copper mm 12 | 1.0 |  |
| PASS | should | `auto:decoupling:U8:/BM1370/VDD3_1:28` | U8 (BM1370_mode1) pin 28 on /BM1370/VDD3_1: nearest capacitor C48 (1uF) at 4.8 mm, 7.0 mm of copper | gap mm 5; copper mm 12 | 1.0 |  |
| PASS | should | `auto:decoupling:U8:/BM1370/1V2:15` | U8 (BM1370_mode1) pin 15 on /BM1370/1V2: nearest capacitor C35 (1uF) at 3.1 mm, 8.6 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U4:/3V3:2` | U4 (ESP32-S3-WROOM-1) pin 2 on /3V3: nearest capacitor C24 (10uF) at 3.4 mm, 4.8 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U8:Net-(U8-VDDIO_08_1):17` | U8 (BM1370_mode1) pin 17 on Net-(U8-VDDIO_08_1): nearest capacitor C45 (1uF) at 3.3 mm, 6.6 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U8:/BM1370/0V8:14` | U8 (BM1370_mode1) pin 14 on /BM1370/0V8: nearest capacitor C33 (1uF) at 3.0 mm, 5.9 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:U8:Net-(U8-VDDIO_12_1):16` | U8 (BM1370_mode1) pin 16 on Net-(U8-VDDIO_12_1): nearest capacitor C42 (1uF) at 2.4 mm, 5.1 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | must | `auto:serves:C10` | C10 (4.7uF) on Net-(U2-VDD5): nearest fitted user is U2.28 at 9.5 mm | gap mm 20 | 0.5 |  |
| PASS | must | `auto:serves:C40` | C40 (1uF) on /VDD: nearest fitted user is U8.31 at 8.0 mm | gap mm 20 | 0.4 |  |
| PASS | must | `auto:serves:C39` | C39 (1uF) on /VDD: nearest fitted user is U8.31 at 8.0 mm | gap mm 20 | 0.4 |  |
| PASS | must | `auto:serves:C38` | C38 (0.1uF) on /VDD: nearest fitted user is U8.31 at 8.0 mm | gap mm 20 | 0.4 |  |
| PASS | must | `auto:serves:C37` | C37 (0.1uF) on /VDD: nearest fitted user is U8.31 at 8.0 mm | gap mm 20 | 0.4 |  |
| PASS | must | `auto:serves:C5` | C5 (1uF) on Net-(U2-AVIN): nearest fitted user is U2.26 at 7.6 mm | gap mm 20 | 0.4 |  |
| PASS | should | `auto:decoupling:U9:/3V3:15` | U9 (SN74AVC4T774) pin 15 on /3V3: nearest capacitor C49 (0.1uF) at 1.9 mm, 3.1 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U3:/5V:1` | U3 (RT9080-33GJ5) pin 1 on /5V: nearest capacitor C21 (1uF) at 1.8 mm, 2.4 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | must | `auto:serves:C25` | C25 (0.1uF) on /3V3: nearest fitted user is U4.2 at 5.4 mm | gap mm 20 | 0.3 |  |
| PASS | must | `auto:serves:C52` | C52 (0.1uF) on /5V: nearest fitted user is J7.2 at 5.4 mm | gap mm 20 | 0.3 |  |
| PASS | must | `auto:serves:C47` | C47 (0.1uF) on /BM1370/1V2: nearest fitted user is U9.16 at 5.3 mm | gap mm 20 | 0.3 |  |
| PASS | must | `auto:serves:C53` | C53 (0.1uF) on /5V: nearest fitted user is J6.2 at 4.9 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C28` | C28 (1uF) on /BM1370/VDD3_0: nearest fitted user is U8.3 at 5.0 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C48` | C48 (1uF) on /BM1370/VDD3_1: nearest fitted user is U8.28 at 4.8 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C2` | C2 (10uF) on /5V: nearest fitted user is U2.22 at 4.6 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U5:/BM1370/1V2` | U5 (MCP1824T-1202E/OT) pin 5 on /BM1370/1V2: nearest capacitor C30 (1uF) at 1.1 mm, 2.2 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C43` | C43 (100uF) on /VDD: nearest fitted user is U8.31 at 8.7 mm | gap mm 40 | 0.2 |  |
| PASS | must | `auto:inductor:L1:/VDD` | L1.2 (300nH) on /VDD: nearest capacitor to ground is C19 (100uF) at 0.6 mm, 3.3 mm of copper | gap mm 6; copper mm 15 | 0.2 |  |
| PASS | should | `auto:decoupling:U6:/BM1370/0V8` | U6 (MCP1824T-0802E) pin 5 on /BM1370/0V8: nearest capacitor C31 (1uF) at 1.1 mm, 2.3 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C3` | C3 (47uF) on /5V: nearest fitted user is J1.1 at 8.3 mm | gap mm 40 | 0.2 |  |
| PASS | must | `auto:serves:C15` | C15 (22uF) on /VDD: nearest fitted user is L1.2 at 3.8 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U5:/5V` | U5 (MCP1824T-1202E/OT) pin 3 on /5V: nearest capacitor C26 (1uF) at 0.9 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C14` | C14 (22uF) on /VDD: nearest fitted user is L1.2 at 3.6 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C16` | C16 (22uF) on /VDD: nearest fitted user is L1.2 at 3.6 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C24` | C24 (10uF) on /3V3: nearest fitted user is U4.2 at 3.4 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C45` | C45 (1uF) on Net-(U8-VDDIO_08_1): nearest fitted user is U8.17 at 3.3 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U6:/5V` | U6 (MCP1824T-0802E) pin 3 on /5V: nearest capacitor C27 (1uF) at 0.8 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C4` | C4 (47uF) on /5V: nearest fitted user is J1.1 at 6.1 mm | gap mm 40 | 0.1 |  |
| PASS | must | `auto:serves:C33` | C33 (1uF) on /BM1370/0V8: nearest fitted user is U8.14 at 3.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C35` | C35 (1uF) on /BM1370/1V2: nearest fitted user is U7.4 at 2.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C7` | C7 (1uF) on /5V: nearest fitted user is U2.21 at 2.8 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U7:/BM1370/1V2` | U7 (25MHz) pin 4 on /BM1370/1V2: nearest capacitor C29 (0.1uF) at 0.7 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C42` | C42 (1uF) on Net-(U8-VDDIO_12_1): nearest fitted user is U8.16 at 2.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C49` | C49 (0.1uF) on /3V3: nearest fitted user is U9.15 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C23` | C23 (1uF) on /3V3: nearest fitted user is U3.5 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C17` | C17 (100uF) on /VDD: nearest fitted user is L1.2 at 3.6 mm | gap mm 40 | 0.1 |  |
| PASS | must | `auto:serves:C21` | C21 (1uF) on /5V: nearest fitted user is U3.1 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C9` | C9 (2200pF) on /5V: nearest fitted user is U2.21 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C30` | C30 (1uF) on /BM1370/1V2: nearest fitted user is U5.5 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C31` | C31 (1uF) on /BM1370/0V8: nearest fitted user is U6.5 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C20` | C20 (100uF) on /VDD: nearest fitted user is L1.2 at 2.1 mm | gap mm 40 | 0.1 |  |
| PASS | must | `auto:serves:C26` | C26 (1uF) on /5V: nearest fitted user is U5.3 at 0.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C27` | C27 (1uF) on /5V: nearest fitted user is U6.3 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C29` | C29 (0.1uF) on /BM1370/1V2: nearest fitted user is U7.4 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C18` | C18 (100uF) on /VDD: nearest fitted user is L1.2 at 0.7 mm | gap mm 40 | 0.0 |  |
| PASS | must | `auto:serves:C6` | C6 (4700pF) on /5V: nearest fitted user is U2.21 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C19` | C19 (100uF) on /VDD: nearest fitted user is L1.2 at 0.6 mm | gap mm 40 | 0.0 |  |
| PASS | must | `auto:serves:C51` | C51 (47uF) on /5V: nearest fitted user is J7.2 at 0.5 mm | gap mm 40 | 0.0 |  |
