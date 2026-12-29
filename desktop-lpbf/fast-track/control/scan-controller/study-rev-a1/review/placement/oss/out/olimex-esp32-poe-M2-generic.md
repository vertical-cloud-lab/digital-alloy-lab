# Placement check: Olimex ESP32-PoE rev M2

`HARDWARE/ESP32-PoE-hardware-revision-M2/ESP32-PoE_Rev_M2.kicad_pcb` from https://github.com/OLIMEX/ESP32-POE at `a48aefca610ede3c000a1c92d3aa2effb6c1650e`

Rules: `generic-only.json`. 28 checks: 26 pass, 2 fail, 0 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): FAILED, 2 findings**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| FAIL | should | `auto:decoupling:U6:+3.3V:2` | U6 (ESP32-WROOM-32E-N4) pin 2 on +3.3V: nearest capacitor C22 (22uF/6.3V/20%/X5R/C0603) at 59.7 mm, 62.6 mm of copper | gap mm 5; copper mm 12 | 11.9 |  |
| FAIL | should | `auto:decoupling:U9:Spare1:1` | U9 (TPS2378DDAR(HSOIC-8)) pin 1 on Spare1: nearest capacitor C27 (15uF/100V/20%/RM2.5/6.3x11mm(Farnell:1281844)) at 16.1 mm, 20.8 mm of copper | gap mm 5; copper mm 12 | 3.2 |  |
| PASS | should | `auto:decoupling:U7:Net-(D3-K):3` | U7 (TPS62A02ADRLR(SOT-563-6)) pin 3 on Net-(D3-K): nearest capacitor C6 (22uF/6.3V/20%/X5R/C0603) at 3.3 mm, 3.6 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U1:/+5V_USB:7` | U1 (CH340X(MSOP-10)) pin 7 on /+5V_USB: nearest capacitor C7 (22uF/6.3V/20%/X5R/C0603) at 2.7 mm, 6.1 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U4:Net-(LAN_CON1-RCT):27` | U4 (LAN8710A-EZC(QFN32)) pin 27 on Net-(LAN_CON1-RCT): nearest capacitor C15 (100nF/10V/20%/X5R/C04020) at 1.8 mm, 2.3 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U5:Spare1:3` | U5 (TX4138(ESOIC-8)) pin 3 on Spare1: nearest capacitor C27 (15uF/100V/20%/RM2.5/6.3x11mm(Farnell:1281844)) at 1.7 mm, 3.4 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U4:Net-(U4-VDDCR):6` | U4 (LAN8710A-EZC(QFN32)) pin 6 on Net-(U4-VDDCR): nearest capacitor C18 (100nF/10V/20%/X5R/C04020) at 1.1 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U8:+3.3VLAN:5` | U8 (NA(SN74LVC1G04DBVR(SOT23-5))) pin 5 on +3.3VLAN: nearest capacitor C28 (NA(100nF/10V/20%/X5R/C04020)) at 1.2 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U4:+3.3VLAN:12` | U4 (LAN8710A-EZC(QFN32)) pin 12 on +3.3VLAN: nearest capacitor C14 (100nF/10V/20%/X5R/C04020) at 1.0 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U1:Net-(U1-V3):10` | U1 (CH340X(MSOP-10)) pin 10 on Net-(U1-V3): nearest capacitor C8 (100nF/10V/20%/X5R/C04020) at 0.9 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C7` | C7 (22uF/6.3V/20%/X5R/C0603) on /+5V_USB: nearest fitted user is U1.7 at 2.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C13` | C13 (22uF/6.3V/20%/X5R/C0603) on Net-(LAN_CON1-RCT): nearest fitted user is L1.2 at 2.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C17` | C17 (2.2uF/6.3V/10%/X5R/C0603) on Net-(U4-VDDCR): nearest fitted user is U4.6 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C27` | C27 (15uF/100V/20%/RM2.5/6.3x11mm(Farnell:1281844)) on Spare1: nearest fitted user is U5.3 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C15` | C15 (100nF/10V/20%/X5R/C04020) on Net-(LAN_CON1-RCT): nearest fitted user is U4.27 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U4:Net-(LAN_CON1-RCT):1` | U4 (LAN8710A-EZC(QFN32)) pin 1 on Net-(LAN_CON1-RCT): nearest capacitor C11 (100nF/10V/20%/X5R/C04020) at 0.0 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C16` | C16 (100nF/10V/20%/X5R/C04020) on Net-(LAN_CON1-RCT): nearest fitted user is L1.2 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U3:+5V:4` | U3 (TP4054-42-SOT25-R(SOT23-5)) pin 4 on +5V: nearest capacitor C1 (22uF/6.3V/20%/X5R/C0603) at 0.4 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C25` | C25 (470uF/10V/20%/Low_ESR/RM2.5/6.0x11mm) on +5VP: nearest fitted user is FET1.1 at 2.3 mm | gap mm 40 | 0.1 |  |
| PASS | must | `auto:serves:C18` | C18 (100nF/10V/20%/X5R/C04020) on Net-(U4-VDDCR): nearest fitted user is U4.6 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C28` | C28 (NA(100nF/10V/20%/X5R/C04020)) on +3.3VLAN: nearest fitted user is U8.5 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C14` | C14 (100nF/10V/20%/X5R/C04020) on +3.3VLAN: nearest fitted user is U4.12 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C6` | C6 (22uF/6.3V/20%/X5R/C0603) on Net-(D3-K): nearest fitted user is D3.1 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C22` | C22 (22uF/6.3V/20%/X5R/C0603) on +3.3V: nearest fitted user is L2.2 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C9` | C9 (22uF/6.3V/20%/X5R/C0603) on +3.3VLAN: nearest fitted user is FET3.3 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C3` | C3 (47uF/6.3V/20%/X5R/C0805) on Net-(MICRO_SD1-VDD): nearest fitted user is L5.2 at 0.5 mm | gap mm 40 | 0.0 |  |
| PASS | must | `auto:serves:C11` | C11 (100nF/10V/20%/X5R/C04020) on Net-(LAN_CON1-RCT): nearest fitted user is U4.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C1` | C1 (22uF/6.3V/20%/X5R/C0603) on +5V: nearest fitted user is CHRG1.2 at 0.0 mm | gap mm 20 | 0.0 |  |
