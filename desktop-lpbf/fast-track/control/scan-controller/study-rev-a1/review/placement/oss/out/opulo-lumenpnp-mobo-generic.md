# Placement check: Opulo LumenPnP motherboard

`src/PCB/mobo/mobo.kicad_pcb` from https://github.com/opulo-inc/lumenpnp at `64cf68d5b7980f095ef11913065e7f45a1e3e447`

Rules: `generic-only.json`. 124 checks: 111 pass, 10 fail, 3 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): FAILED, 10 findings**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| FAIL | should | `auto:decoupling:U21:VDC` | U21 (~) pin 1 on VDC: nearest capacitor C64 (100n) at 12.2 mm, 134.3 mm of copper | gap mm 5; copper mm 12 | 11.2 |  |
| FAIL | should | `auto:decoupling:U20:VDC` | U20 (~) pin 1 on VDC: nearest capacitor C105 (10u) at 14.6 mm, 87.2 mm of copper | gap mm 5; copper mm 12 | 7.3 |  |
| FAIL | should | `auto:decoupling:U19:VDC` | U19 (~) pin 1 on VDC: nearest capacitor C106 (100n) at 14.3 mm, 66.9 mm of copper | gap mm 5; copper mm 12 | 5.6 |  |
| FAIL | should | `auto:decoupling:U1:VDC` | U1 (~) pin 1 on VDC: nearest capacitor C106 (100n) at 12.4 mm, 57.2 mm of copper | gap mm 5; copper mm 12 | 4.8 |  |
| FAIL | should | `auto:decoupling:U18:+5V` | U18 (SN74LVC2G34) pin 5 on +5V: nearest capacitor C12 (10u) at 21.4 mm, 36.4 mm of copper | gap mm 5; copper mm 12 | 4.3 |  |
| FAIL | should | `auto:decoupling:U5:+3.3V:19` | U5 (STM32F407VETx) pin 19 on +3.3V: nearest capacitor C28 (100n) at 8.5 mm, 13.1 mm of copper | gap mm 5; copper mm 12 | 1.7 |  |
| FAIL | should | `auto:decoupling:U5:+3.3V:21` | U5 (STM32F407VETx) pin 21 on +3.3V: nearest capacitor C28 (100n) at 7.5 mm, 12.4 mm of copper | gap mm 5; copper mm 12 | 1.5 |  |
| FAIL | should | `auto:decoupling:U5:+3.3V:22` | U5 (STM32F407VETx) pin 22 on +3.3V: nearest capacitor C28 (100n) at 7.0 mm, 11.9 mm of copper | gap mm 5; copper mm 12 | 1.4 |  |
| FAIL | should | `auto:decoupling:U5:+3.3V:11` | U5 (STM32F407VETx) pin 11 on +3.3V: nearest capacitor C32 (100n) at 5.7 mm, 11.0 mm of copper | gap mm 5; copper mm 12 | 1.1 |  |
| FAIL | should | `auto:decoupling:U14:+3.3V:2` | U14 (XGZP6857D) pin 2 on +3.3V: nearest capacitor C119 (100n) at 4.9 mm, 13.5 mm of copper | gap mm 5; copper mm 12 | 1.1 |  |
| PASS | should | `auto:protection:U24:BOOT` | U24.2 (PESD3V3S2UT) on BOOT: 33.7 mm of copper from J13.5; no IC pin is nearer the connector | copper mm 20 | 1.7 |  |
| PASS | should | `auto:protection:U24:RESET` | U24.1 (PESD3V3S2UT) on RESET: 30.6 mm of copper from J2.10; no IC pin is nearer the connector | copper mm 20 | 1.5 |  |
| PASS | should | `auto:decoupling:U13:+3.3V:2` | U13 (XGZP6857D) pin 2 on +3.3V: nearest capacitor C120 (100n) at 4.9 mm, 7.3 mm of copper | gap mm 5; copper mm 12 | 1.0 |  |
| PASS | should | `auto:decoupling:U16:VDC:2` | U16 (TPS54560BDDA) pin 2 on VDC: nearest capacitor C126 (10u) at 4.7 mm, 6.4 mm of copper | gap mm 5; copper mm 12 | 0.9 |  |
| PASS | should | `auto:decoupling:U5:Net-(U5-VCAP_1):49` | U5 (STM32F407VETx) pin 49 on Net-(U5-VCAP_1): nearest capacitor C20 (2u2) at 4.2 mm, 6.6 mm of copper | gap mm 5; copper mm 12 | 0.8 |  |
| PASS | should | `auto:protection:U22:Net-(J8-Pin_1)` | U22.2 (PESD5V2S2UT) on Net-(J8-Pin_1): 16.0 mm of copper from J8.1 | copper mm 20 | 0.8 |  |
| PASS | should | `auto:decoupling:U5:+3.3V:6` | U5 (STM32F407VETx) pin 6 on +3.3V: nearest capacitor C32 (100n) at 3.9 mm, 6.0 mm of copper | gap mm 5; copper mm 12 | 0.8 |  |
| PASS | should | `auto:decoupling:U10:VDC:3` | U10 (TMC2226-SA) pin 3 on VDC: nearest capacitor C91 (10u) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U10:VDC:26` | U10 (TMC2226-SA) pin 26 on VDC: nearest capacitor C94 (100n) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U6:VDC:3` | U6 (TMC2226-SA) pin 3 on VDC: nearest capacitor C35 (10u) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U6:VDC:26` | U6 (TMC2226-SA) pin 26 on VDC: nearest capacitor C38 (100n) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U9:VDC:3` | U9 (TMC2226-SA) pin 3 on VDC: nearest capacitor C77 (10u) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U9:VDC:26` | U9 (TMC2226-SA) pin 26 on VDC: nearest capacitor C80 (100n) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U11:VDC:3` | U11 (TMC2226-SA) pin 3 on VDC: nearest capacitor C105 (10u) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U11:VDC:26` | U11 (TMC2226-SA) pin 26 on VDC: nearest capacitor C108 (100n) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U7:VDC:3` | U7 (TMC2226-SA) pin 3 on VDC: nearest capacitor C49 (10u) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U7:VDC:26` | U7 (TMC2226-SA) pin 26 on VDC: nearest capacitor C52 (100n) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U8:VDC:3` | U8 (TMC2226-SA) pin 3 on VDC: nearest capacitor C63 (10u) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U8:VDC:26` | U8 (TMC2226-SA) pin 26 on VDC: nearest capacitor C66 (100n) at 3.7 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U5:+3.3V:50` | U5 (STM32F407VETx) pin 50 on +3.3V: nearest capacitor C26 (100n) at 3.4 mm, 5.1 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U5:Net-(U5-VCAP_2):73` | U5 (STM32F407VETx) pin 73 on Net-(U5-VCAP_2): nearest capacitor C22 (2u2) at 3.4 mm, 4.9 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U5:+3.3V:100` | U5 (STM32F407VETx) pin 100 on +3.3V: nearest capacitor C31 (100n) at 3.4 mm, 5.1 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:protection:U12:/Microcontroller/USB_D-` | U12.3 (SRV05-4) on /Microcontroller/USB_D-: 12.9 mm of copper from J10.2 | copper mm 20 | 0.7 |  |
| PASS | should | `auto:decoupling:U17:+3.3V` | U17 (PCA9545A) pin 20 on +3.3V: nearest capacitor C117 (100n) at 3.2 mm, 4.0 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:U5:+3.3V:28` | U5 (STM32F407VETx) pin 28 on +3.3V: nearest capacitor C30 (100n) at 3.2 mm, 4.0 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:protection:U12:/Microcontroller/USB_D+` | U12.1 (SRV05-4) on /Microcontroller/USB_D+: 12.6 mm of copper from J10.3 | copper mm 20 | 0.6 |  |
| PASS | should | `auto:decoupling:U5:+3.3V:75` | U5 (STM32F407VETx) pin 75 on +3.3V: nearest capacitor C25 (2u2) at 3.1 mm, 3.9 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | must | `auto:inductor:L1:+5V` | L1.2 (7.2u) on +5V: nearest capacitor to ground is C7 (10u) at 0.9 mm, 9.0 mm of copper | gap mm 6; copper mm 15 | 0.6 |  |
| PASS | should | `auto:decoupling:U10:+3.3V:19` | U10 (TMC2226-SA) pin 19 on +3.3V: nearest capacitor C89 (100n) at 2.8 mm, 3.7 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:U6:+3.3V:19` | U6 (TMC2226-SA) pin 19 on +3.3V: nearest capacitor C33 (100n) at 2.8 mm, 3.7 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:U9:+3.3V:19` | U9 (TMC2226-SA) pin 19 on +3.3V: nearest capacitor C75 (100n) at 2.8 mm, 3.7 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:U11:+3.3V:19` | U11 (TMC2226-SA) pin 19 on +3.3V: nearest capacitor C103 (100n) at 2.8 mm, 3.7 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:U7:+3.3V:19` | U7 (TMC2226-SA) pin 19 on +3.3V: nearest capacitor C47 (100n) at 2.8 mm, 3.7 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:U8:+3.3V:19` | U8 (TMC2226-SA) pin 19 on +3.3V: nearest capacitor C61 (100n) at 2.8 mm, 4.7 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:U15:+3.3V:8` | U15 (MAX3078E) pin 8 on +3.3V: nearest capacitor C121 (100n) at 2.4 mm, 3.9 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:protection:U26:/Microcontroller/AUX` | U26.1 (PESD3V3S2UT) on /Microcontroller/AUX: 9.7 mm of copper from J17.1 | copper mm 20 | 0.5 |  |
| PASS | should | `auto:crystal:Y1:1` | Y1.1 to U5.12: 4.8 mm apart, 6.5 mm of copper; load capacitor C19 at 1.0 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.5 |  |
| PASS | should | `auto:protection:U25:/Microcontroller/Y_LIMIT` | U25.2 (PESD3V3S2UT) on /Microcontroller/Y_LIMIT: 9.2 mm of copper from J11.2 | copper mm 20 | 0.5 |  |
| PASS | must | `auto:serves:C118` | C118 (10u) on +3.3V: nearest fitted user is U17.20 at 7.7 mm | gap mm 20 | 0.4 |  |
| PASS | should | `auto:decoupling:U4:+5V:3` | U4 (AP1117-33) pin 3 on +5V: nearest capacitor C12 (10u) at 1.9 mm, 3.1 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:protection:U12:VBUS` | U12.5 (SRV05-4) on VBUS: 7.6 mm of copper from J10.1 | copper mm 20 | 0.4 |  |
| PASS | should | `auto:protection:U22:Net-(J9-Pin_1)` | U22.1 (PESD5V2S2UT) on Net-(J9-Pin_1): 7.6 mm of copper from J9.1 | copper mm 20 | 0.4 |  |
| PASS | should | `auto:protection:D27:/RS485/RS-485+` | D27.2 (SM712_SOT23) on /RS485/RS-485+: 7.3 mm of copper from J22.4 | copper mm 20 | 0.4 |  |
| PASS | must | `auto:serves:C127` | C127 (10u) on VDC: nearest fitted user is L2.2 at 6.8 mm | gap mm 20 | 0.3 |  |
| PASS | should | `auto:protection:D27:/RS485/RS-485-` | D27.1 (SM712_SOT23) on /RS485/RS-485-: 6.8 mm of copper from J22.3 | copper mm 20 | 0.3 |  |
| PASS | should | `auto:protection:U26:/Microcontroller/Z_LIMIT` | U26.2 (PESD3V3S2UT) on /Microcontroller/Z_LIMIT: 6.6 mm of copper from J17.2 | copper mm 20 | 0.3 |  |
| PASS | should | `auto:crystal:Y1:3` | Y1.3 to U5.13: 3.1 mm apart, 3.9 mm of copper; load capacitor C21 at 1.0 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.3 |  |
| PASS | should | `auto:protection:U25:/Microcontroller/X_LIMIT` | U25.1 (PESD3V3S2UT) on /Microcontroller/X_LIMIT: 5.9 mm of copper from J11.3 | copper mm 20 | 0.3 |  |
| PASS | must | `auto:serves:C5` | C5 (10u) on +5V: nearest fitted user is L1.2 at 5.3 mm | gap mm 20 | 0.3 |  |
| PASS | must | `auto:serves:C48` | C48 (100u) on VDC: nearest fitted user is U7.26 at 10.3 mm | gap mm 40 | 0.3 |  |
| PASS | must | `auto:serves:C76` | C76 (100u) on VDC: nearest fitted user is U9.26 at 10.3 mm | gap mm 40 | 0.3 |  |
| PASS | must | `auto:serves:C34` | C34 (100u) on VDC: nearest fitted user is U6.26 at 10.3 mm | gap mm 40 | 0.3 |  |
| PASS | must | `auto:serves:C62` | C62 (100u) on VDC: nearest fitted user is U8.26 at 10.3 mm | gap mm 40 | 0.3 |  |
| PASS | must | `auto:serves:C104` | C104 (100u) on VDC: nearest fitted user is U11.26 at 10.3 mm | gap mm 40 | 0.3 |  |
| PASS | must | `auto:serves:C90` | C90 (100u) on VDC: nearest fitted user is U10.26 at 10.3 mm | gap mm 40 | 0.3 |  |
| PASS | must | `auto:serves:C120` | C120 (100n) on +3.3V: nearest fitted user is U13.2 at 4.9 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C126` | C126 (10u) on VDC: nearest fitted user is U16.2 at 4.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C106` | C106 (100n) on VDC: nearest fitted user is U11.26 at 4.2 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C20` | C20 (2u2) on Net-(U5-VCAP_1): nearest fitted user is U5.49 at 4.2 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C92` | C92 (100n) on VDC: nearest fitted user is U10.26 at 4.2 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C36` | C36 (100n) on VDC: nearest fitted user is U6.26 at 4.2 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C64` | C64 (100n) on VDC: nearest fitted user is U8.26 at 4.2 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C50` | C50 (100n) on VDC: nearest fitted user is U7.26 at 4.2 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C78` | C78 (100n) on VDC: nearest fitted user is U9.26 at 4.2 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C28` | C28 (100n) on +3.3V: nearest fitted user is U5.28 at 4.0 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C49` | C49 (10u) on VDC: nearest fitted user is U7.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C32` | C32 (100n) on +3.3V: nearest fitted user is U5.6 at 3.9 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C77` | C77 (10u) on VDC: nearest fitted user is U9.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C108` | C108 (100n) on VDC: nearest fitted user is U11.26 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C38` | C38 (100n) on VDC: nearest fitted user is U6.26 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C105` | C105 (10u) on VDC: nearest fitted user is U11.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C35` | C35 (10u) on VDC: nearest fitted user is U6.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C11` | C11 (10u) on Net-(C10-Pad2): nearest fitted user is L2.1 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C91` | C91 (10u) on VDC: nearest fitted user is U10.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C80` | C80 (100n) on VDC: nearest fitted user is U9.26 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C52` | C52 (100n) on VDC: nearest fitted user is U7.26 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C94` | C94 (100n) on VDC: nearest fitted user is U10.26 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C63` | C63 (10u) on VDC: nearest fitted user is U8.3 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C66` | C66 (100n) on VDC: nearest fitted user is U8.26 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C31` | C31 (100n) on +3.3V: nearest fitted user is U5.100 at 3.4 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C26` | C26 (100n) on +3.3V: nearest fitted user is U5.50 at 3.4 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C22` | C22 (2u2) on Net-(U5-VCAP_2): nearest fitted user is U5.73 at 3.4 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C24` | C24 (2u2) on +3.3V: nearest fitted user is U5.28 at 3.5 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C30` | C30 (100n) on +3.3V: nearest fitted user is U5.28 at 3.2 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C27` | C27 (100n) on +3.3V: nearest fitted user is U5.50 at 3.2 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C117` | C117 (100n) on +3.3V: nearest fitted user is U17.20 at 3.2 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C14` | C14 (10u) on +3.3V: nearest fitted user is U4.2 at 3.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C25` | C25 (2u2) on +3.3V: nearest fitted user is U5.75 at 3.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C4` | C4 (10u) on +5V: nearest fitted user is L1.2 at 3.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C18` | C18 (100u) on VDC: nearest fitted user is L2.2 at 5.8 mm | gap mm 40 | 0.1 |  |
| PASS | must | `auto:serves:C61` | C61 (100n) on +3.3V: nearest fitted user is U8.19 at 2.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C47` | C47 (100n) on +3.3V: nearest fitted user is U7.19 at 2.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C33` | C33 (100n) on +3.3V: nearest fitted user is U6.19 at 2.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C89` | C89 (100n) on +3.3V: nearest fitted user is U10.19 at 2.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C103` | C103 (100n) on +3.3V: nearest fitted user is U11.19 at 2.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C75` | C75 (100n) on +3.3V: nearest fitted user is U9.19 at 2.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C125` | C125 (100u) on +5V: nearest fitted user is L1.2 at 5.2 mm | gap mm 40 | 0.1 |  |
| PASS | must | `auto:serves:C121` | C121 (100n) on +3.3V: nearest fitted user is U15.8 at 2.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C13` | C13 (10u) on VDC: nearest fitted user is L2.2 at 2.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C15` | C15 (10u) on VDC: nearest fitted user is L2.2 at 2.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C12` | C12 (10u) on +5V: nearest fitted user is U4.3 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C119` | C119 (100n) on +3.3V: nearest fitted user is U17.20 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C10` | C10 (10u) on Net-(C10-Pad2): nearest fitted user is L2.1 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C3` | C3 (10u) on /Power/VIN: nearest fitted user is F1.2 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C68` | C68 (4.7u) on /Motor Y2/5VOUT: nearest fitted user is U8.11 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C40` | C40 (4.7u) on /Motor X/5VOUT: nearest fitted user is U6.11 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C110` | C110 (4.7u) on /Motor R/5VOUT: nearest fitted user is U11.11 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C96` | C96 (4.7u) on /Motor L/5VOUT: nearest fitted user is U10.11 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C82` | C82 (4.7u) on /Motor Z/5VOUT: nearest fitted user is U9.11 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C54` | C54 (4.7u) on /Motor Y1/5VOUT: nearest fitted user is U7.11 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C7` | C7 (10u) on +5V: nearest fitted user is L1.2 at 0.9 mm | gap mm 20 | 0.0 |  |
| INFO | info | `auto:protection:U23:+5V` | U23.1 (PESD5V2S2UT) on +5V: a clamp on a supply rail, 4.1 mm in a straight line from J8.2 (not judged; set "rails": "judge" or write a named rule) |  | 0.0 |  |
| INFO | info | `auto:protection:U27:+3.3V` | U27.1 (PESD3V3S2UT) on +3.3V: a clamp on a supply rail, 2.1 mm in a straight line from J11.1 (not judged; set "rails": "judge" or write a named rule) |  | 0.0 |  |
| INFO | info | `auto:protection:U27:+3.3V` | U27.2 (PESD3V3S2UT) on +3.3V: a clamp on a supply rail, 2.4 mm in a straight line from J11.1 (not judged; set "rails": "judge" or write a named rule) |  | 0.0 |  |
