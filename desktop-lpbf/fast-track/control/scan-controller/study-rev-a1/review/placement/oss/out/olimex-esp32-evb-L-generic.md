# Placement check: Olimex ESP32-EVB rev L

`HARDWARE/REV-L/ESP32-EVB_Rev_L.kicad_pcb` from https://github.com/OLIMEX/ESP32-EVB at `a3ec2f448109cb8f35ce7cb21a027bb7c837ab61`

Rules: `generic-only.json`. 37 checks: 34 pass, 2 fail, 1 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): FAILED, 2 findings**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| FAIL | should | `auto:decoupling:U3:+3.3V:2` | U3 (ESP32-WROOM-32E-N4) pin 2 on +3.3V: nearest capacitor C27 (100nF/50V/20%/Y5V/C0603) at 51.4 mm, 73.9 mm of copper | gap mm 5; copper mm 12 | 10.3 |  |
| FAIL | should | `auto:decoupling:U8:/ESP_EN:2` | U8 (NA(NCP303LSN27T1G(SOT-23-5))) pin 2 on /ESP_EN: nearest capacitor C31 (1uF/10V/10%/X5R/C0603) at 12.1 mm, 13.9 mm of copper | gap mm 5; copper mm 12 | 2.4 |  |
| PASS | should | `auto:decoupling:U1:+5V:4` | U1 (TP4054-42-SOT25-R) pin 4 on +5V: nearest capacitor C2 (47uF/6.3V/20%/X5R/C0805) at 4.7 mm, 5.1 mm of copper | gap mm 5; copper mm 12 | 0.9 |  |
| PASS | should | `auto:decoupling:U4:/VDD1A-2A:1` | U4 (LAN8710A-EZC(QFN32)) pin 1 on /VDD1A-2A: nearest capacitor C15 (100nF/50V/20%/Y5V/C0603) at 2.3 mm, 3.2 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U4:/VDD1A-2A:27` | U4 (LAN8710A-EZC(QFN32)) pin 27 on /VDD1A-2A: nearest capacitor C14 (100nF/50V/20%/Y5V/C0603) at 2.3 mm, 3.6 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U4:+3.3VLAN:12` | U4 (LAN8710A-EZC(QFN32)) pin 12 on +3.3VLAN: nearest capacitor C13 (100nF/50V/20%/Y5V/C0603) at 2.1 mm, 3.3 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U4:/VDDCR:6` | U4 (LAN8710A-EZC(QFN32)) pin 6 on /VDDCR: nearest capacitor C17 (100nF/50V/20%/Y5V/C0603) at 2.1 mm, 2.0 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | must | `auto:serves:C31` | C31 (1uF/10V/10%/X5R/C0603) on /ESP_EN: nearest fitted user is RST1.1 at 7.4 mm | gap mm 20 | 0.4 |  |
| PASS | should | `auto:decoupling:U2:Net-(D4-K):3` | U2 (TPS62A02ADRLR(SOT-563-6)) pin 3 on Net-(D4-K): nearest capacitor C37 (22uF/6.3V/20%/X5R/C0603) at 1.5 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U6:Net-(U6-VDD):3` | U6 (SIT1050T(SOIC-8_150mil)) pin 3 on Net-(U6-VDD): nearest capacitor C26 (10uF/6.3V/20%/X5R/C0603) at 1.5 mm, 3.2 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U5:Net-(U5-V3):10` | U5 (CH340X(MSOP-10)) pin 10 on Net-(U5-V3): nearest capacitor C36 (100nF/10V/20%/X5R/C04020) at 1.5 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U11:Net-(U11-VIn)` | U11 (HX7027(SOT-23)) pin 3 on Net-(U11-VIn): nearest capacitor C32 (1uF/10V/10%/X5R/C0603) at 1.4 mm, 2.4 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U5:/+5V_USB:7` | U5 (CH340X(MSOP-10)) pin 7 on /+5V_USB: nearest capacitor C35 (22uF/6.3V/20%/X5R/C0603) at 1.4 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U7:+3.3V:3` | U7 (VS1838B) pin 3 on +3.3V: nearest capacitor C27 (100nF/50V/20%/Y5V/C0603) at 1.1 mm, 2.0 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C1` | C1 (NA(47uF/6.3V/20%/X5R/C0805)) on +5V: nearest fitted user is FET2.2 at 3.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C15` | C15 (100nF/50V/20%/Y5V/C0603) on /VDD1A-2A: nearest fitted user is U4.1 at 2.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C14` | C14 (100nF/50V/20%/Y5V/C0603) on /VDD1A-2A: nearest fitted user is U4.27 at 2.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C16` | C16 (2.2uF/6.3V/10%/X5R/C0603) on /VDDCR: nearest fitted user is U4.6 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C17` | C17 (100nF/50V/20%/Y5V/C0603) on /VDDCR: nearest fitted user is U4.6 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C2` | C2 (47uF/6.3V/20%/X5R/C0805) on +5V: nearest fitted user is FET2.2 at 4.4 mm | gap mm 40 | 0.1 |  |
| PASS | must | `auto:serves:C37` | C37 (22uF/6.3V/20%/X5R/C0603) on Net-(D4-K): nearest fitted user is U2.3 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C26` | C26 (10uF/6.3V/20%/X5R/C0603) on Net-(U6-VDD): nearest fitted user is U6.3 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C32` | C32 (1uF/10V/10%/X5R/C0603) on Net-(U11-VIn): nearest fitted user is U11.3 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C35` | C35 (22uF/6.3V/20%/X5R/C0603) on /+5V_USB: nearest fitted user is U5.7 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C13` | C13 (100nF/50V/20%/Y5V/C0603) on +3.3VLAN: nearest fitted user is RM2.4.1 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C27` | C27 (100nF/50V/20%/Y5V/C0603) on +3.3V: nearest fitted user is U7.3 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C9` | C9 (22uF/6.3V/20%/X5R/C0603) on +3.3VLAN: nearest fitted user is RM3.1.2 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C3` | C3 (NA(47uF/6.3V/20%/X5R/C0805)) on Net-(D4-K): nearest fitted user is D4.1 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C8` | C8 (22uF/6.3V/20%/X5R/C0603) on +3.3VLAN: nearest fitted user is L3.1 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C12` | C12 (22uF/6.3V/20%/X5R/C0603) on /VDD1A-2A: nearest fitted user is L3.2 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C5` | C5 (22uF/6.3V/20%/X5R/C0603) on Net-(C5-Pad2): nearest fitted user is L1.2 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C38` | C38 (22uF/6.3V/20%/X5R/C0603) on +3.3V: nearest fitted user is L7.2 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C10` | C10 (47uF/6.3V/20%/X5R/C0805) on Net-(MICRO_SD1-VDD): nearest fitted user is L4.2 at 0.6 mm | gap mm 40 | 0.0 |  |
| PASS | must | `auto:serves:C19` | C19 (1nF/2000V/10%/X7R/C1206) on Net-(C19-Pad1): nearest fitted user is LAN1.GND2 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C20` | C20 (NA(1nF/2000V/10%/X7R/C1206)) on Net-(C19-Pad1): nearest fitted user is LAN1.GND2 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C25` | C25 (100nF/50V/20%/Y5V/C0603) on Net-(U6-VDD): nearest fitted user is 5.0V/3.3V1.2 at 0.5 mm | gap mm 20 | 0.0 |  |
| INFO | info | `auto:decoupling:U6:Net-(U6-VIO):5` | U6 supply pin 5 on Net-(U6-VIO): no capacitor on this net (the pin is typed as a supply input but the net is not named like a supply: not judged) |  | 0.0 |  |
