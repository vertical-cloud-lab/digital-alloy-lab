# Placement check: Great Scott Gadgets HackRF One

`hardware/hackrf-one/hackrf-one.kicad_pcb` from https://github.com/greatscottgadgets/hackrf at `6166455ade2685559d2472e8ec8e178f5279bd14`

Rules: `generic-only.json`. 179 checks: 179 pass, 0 fail, 0 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): passed**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| PASS | should | `auto:decoupling:U9:!MIX_BYPASS` | U9 (SKY13317) pin 6 on !MIX_BYPASS: nearest capacitor C38 (33pF) at 4.4 mm, 6.0 mm of copper | gap mm 5; copper mm 12 | 0.9 |  |
| PASS | should | `auto:decoupling:U12:AMP_BYPASS` | U12 (SKY13317) pin 6 on AMP_BYPASS: nearest capacitor C57 (33pF) at 4.2 mm, 6.8 mm of copper | gap mm 5; copper mm 12 | 0.8 |  |
| PASS | must | `auto:serves:C166` | C166 (100nF) on VAA: nearest fitted user is U1.1 at 13.6 mm | gap mm 20 | 0.7 |  |
| PASS | should | `auto:crystal:X3:2` | X3.2 to U23.125: 6.1 mm apart, 8.1 mm of copper; load capacitor C118 at 0.6 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.6 |  |
| PASS | should | `auto:decoupling:U14:AMP_BYPASS` | U14 (SKY13317) pin 6 on AMP_BYPASS: nearest capacitor C65 (33pF) at 2.6 mm, 6.4 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U14:RX_AMP` | U14 (SKY13317) pin 7 on RX_AMP: nearest capacitor C66 (33pF) at 2.7 mm, 4.4 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:crystal:X3:1` | X3.1 to U23.126: 5.4 mm apart, 6.8 mm of copper; load capacitor C164 at 0.6 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.5 |  |
| PASS | should | `auto:decoupling:U24:VCC:38` | U24 (GSG-XC2C64A-7VQG100C) pin 38 on VCC: nearest capacitor C153 (100nF) at 2.7 mm, 3.7 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U24:VCC:98` | U24 (GSG-XC2C64A-7VQG100C) pin 98 on VCC: nearest capacitor C149 (100nF) at 2.3 mm, 3.0 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U17:VCC:20` | U17 (MAX2837) pin 20 on VCC: nearest capacitor C88 (10nF) at 2.1 mm, 2.4 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U18:VAA:43` | U18 (MAX5864) pin 43 on VAA: nearest capacitor C82 (2.2uF) at 2.1 mm, 2.7 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:protection:U15:/mcu/usb/power/VBUS` | U15.5 (TVS) on /mcu/usb/power/VBUS: 8.4 mm of copper from P20.21 | copper mm 20 | 0.4 |  |
| PASS | should | `auto:decoupling:U23:VCC:25` | U23 (LPC4320FBD144) pin 25 on VCC: nearest capacitor C141 (100nF) at 2.0 mm, 3.0 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:crystal:X2:3` | X2.3 to U23.13: 4.0 mm apart, 5.9 mm of copper; load capacitor C158 at 0.5 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.4 |  |
| PASS | should | `auto:decoupling:U12:TX_AMP` | U12 (SKY13317) pin 7 on TX_AMP: nearest capacitor C55 (33pF) at 1.7 mm, 4.7 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U24:+1V8:57` | U24 (GSG-XC2C64A-7VQG100C) pin 57 on +1V8: nearest capacitor C152 (100nF) at 2.0 mm, 2.9 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U23:VCC:16` | U23 (LPC4320FBD144) pin 16 on VCC: nearest capacitor C142 (100nF) at 1.9 mm, 2.6 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U23:VCC:17` | U23 (LPC4320FBD144) pin 17 on VCC: nearest capacitor C142 (100nF) at 1.9 mm, 2.6 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U24:VCC:5` | U24 (GSG-XC2C64A-7VQG100C) pin 5 on VCC: nearest capacitor C150 (100nF) at 1.9 mm, 2.8 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U24:VCC:88` | U24 (GSG-XC2C64A-7VQG100C) pin 88 on VCC: nearest capacitor C148 (100nF) at 1.9 mm, 3.0 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U19:VCC:18` | U19 (SI5351C) pin 18 on VCC: nearest capacitor C121 (100nF) at 1.9 mm, 2.5 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U23:VCC:5` | U23 (LPC4320FBD144) pin 5 on VCC: nearest capacitor C140 (100nF) at 1.9 mm, 3.0 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U23:VCC:77` | U23 (LPC4320FBD144) pin 77 on VCC: nearest capacitor C132 (100nF) at 1.8 mm, 2.7 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U24:+1V8:26` | U24 (GSG-XC2C64A-7VQG100C) pin 26 on +1V8: nearest capacitor C151 (100nF) at 1.8 mm, 3.4 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:crystal:X1:1` | X1.1 to U19.2: 3.6 mm apart, 5.4 mm of copper; load capacitor C169 at 0.5 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.4 |  |
| PASS | should | `auto:decoupling:U12:RX_AMP` | U12 (SKY13317) pin 3 on RX_AMP: nearest capacitor C60 (33pF) at 1.7 mm, 2.9 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:protection:D9:CLKOUT` | D9.2 (GSG-DIODE-TVS-BI) on CLKOUT: 6.9 mm of copper from P2.1 | copper mm 20 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:VCC:41` | U23 (LPC4320FBD144) pin 41 on VCC: nearest capacitor C129 (100nF) at 1.7 mm, 2.3 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:VCC:59` | U23 (LPC4320FBD144) pin 59 on VCC: nearest capacitor C130 (100nF) at 1.7 mm, 2.6 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:VCC:94` | U23 (LPC4320FBD144) pin 94 on VCC: nearest capacitor C133 (100nF) at 1.7 mm, 2.7 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:VCC:107` | U23 (LPC4320FBD144) pin 107 on VCC: nearest capacitor C134 (100nF) at 1.7 mm, 2.7 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:VCC:111` | U23 (LPC4320FBD144) pin 111 on VCC: nearest capacitor C135 (100nF) at 1.7 mm, 2.7 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:/mcu/usb/power/VBAT:127` | U23 (LPC4320FBD144) pin 127 on /mcu/usb/power/VBAT: nearest capacitor C136 (100nF) at 1.7 mm, 2.7 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:VCC:131` | U23 (LPC4320FBD144) pin 131 on VCC: nearest capacitor C137 (100nF) at 1.7 mm, 2.7 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:VCC:137` | U23 (LPC4320FBD144) pin 137 on VCC: nearest capacitor C138 (100nF) at 1.7 mm, 2.6 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:VCC:141` | U23 (LPC4320FBD144) pin 141 on VCC: nearest capacitor C139 (100nF) at 1.7 mm, 2.7 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U20:VCC:8` | U20 (W25Q80) pin 8 on VCC: nearest capacitor C144 (100nF) at 1.6 mm, 2.8 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U17:VAA:21` | U17 (MAX2837) pin 21 on VAA: nearest capacitor C89 (10nF) at 1.5 mm, 2.1 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U19:VCC:14` | U19 (SI5351C) pin 14 on VCC: nearest capacitor C122 (100nF) at 1.6 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:VCC:36` | U23 (LPC4320FBD144) pin 36 on VCC: nearest capacitor C128 (100nF) at 1.5 mm, 2.5 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U18:VAA:39` | U18 (MAX5864) pin 39 on VAA: nearest capacitor C79 (100nF) at 1.5 mm, 2.1 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U19:VCC:20` | U19 (SI5351C) pin 20 on VCC: nearest capacitor C113 (100nF) at 1.4 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U24:VCC:51` | U24 (GSG-XC2C64A-7VQG100C) pin 51 on VCC: nearest capacitor C154 (100nF) at 1.5 mm, 3.0 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:protection:U15:Net-(J1-Pad3)` | U15.1 (TVS) on Net-(J1-Pad3): 5.8 mm of copper from J1.3 | copper mm 20 | 0.3 |  |
| PASS | must | `auto:inductor:L5:Net-(C163-Pad2)` | L5.1 (10uH) on Net-(C163-Pad2): nearest capacitor to ground is C52 (100pF) at 1.7 mm, 1.9 mm of copper | gap mm 6; copper mm 15 | 0.3 |  |
| PASS | should | `auto:decoupling:U17:VAA:1` | U17 (MAX2837) pin 1 on VAA: nearest capacitor C84 (22pF) at 1.4 mm, 2.2 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U17:VAA:13` | U17 (MAX2837) pin 13 on VAA: nearest capacitor C86 (22pF) at 1.4 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U18:VAA:2` | U18 (MAX5864) pin 2 on VAA: nearest capacitor C71 (100nF) at 1.4 mm, 2.0 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U18:VAA:8` | U18 (MAX5864) pin 8 on VAA: nearest capacitor C73 (100nF) at 1.4 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U18:VAA:11` | U18 (MAX5864) pin 11 on VAA: nearest capacitor C75 (100nF) at 1.4 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U18:VCC:18` | U18 (MAX5864) pin 18 on VCC: nearest capacitor C123 (100nF) at 1.4 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U18:VAA:33` | U18 (MAX5864) pin 33 on VAA: nearest capacitor C77 (100nF) at 1.4 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U23:VCC:71` | U23 (LPC4320FBD144) pin 71 on VCC: nearest capacitor C131 (100nF) at 1.4 mm, 2.6 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U17:VAA:7` | U17 (MAX2837) pin 7 on VAA: nearest capacitor C85 (22pF) at 1.4 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U17:VAA:19` | U17 (MAX2837) pin 19 on VAA: nearest capacitor C87 (10nF) at 1.4 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U17:VAA:28` | U17 (MAX2837) pin 28 on VAA: nearest capacitor C90 (100pF) at 1.4 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U17:VAA:39` | U17 (MAX2837) pin 39 on VAA: nearest capacitor C92 (10nF) at 1.4 mm, 2.0 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U17:VAA:41` | U17 (MAX2837) pin 41 on VAA: nearest capacitor C93 (10nF) at 1.4 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U17:VAA:46` | U17 (MAX2837) pin 46 on VAA: nearest capacitor C94 (22pF) at 1.4 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U4:VAA:5` | U4 (RFFC5072) pin 5 on VAA: nearest capacitor C5 (33pF) at 1.3 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U4:VCC:19` | U4 (RFFC5072) pin 19 on VCC: nearest capacitor C1 (33pF) at 1.2 mm, 0.9 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U7:VAA:1` | U7 (SKY13453) pin 1 on VAA: nearest capacitor C22 (10nF) at 1.2 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:protection:U15:Net-(J1-Pad2)` | U15.3 (TVS) on Net-(J1-Pad2): 5.0 mm of copper from J1.2 | copper mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U1:VAA:1` | U1 (SKY13453) pin 1 on VAA: nearest capacitor C16 (10nF) at 1.2 mm, 2.0 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U19:VCC:10` | U19 (SI5351C) pin 10 on VCC: nearest capacitor C120 (100nF) at 1.2 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U4:VAA:22` | U4 (RFFC5072) pin 22 on VAA: nearest capacitor C3 (33pF) at 1.1 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U5:VAA:1` | U5 (SKY13453) pin 1 on VAA: nearest capacitor C19 (10nF) at 1.2 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:crystal:X1:3` | X1.3 to U19.1: 2.3 mm apart, 4.3 mm of copper; load capacitor C170 at 0.5 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.2 |  |
| PASS | must | `auto:serves:C38` | C38 (33pF) on !MIX_BYPASS: nearest fitted user is U9.6 at 4.4 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U6:VAA:1` | U6 (SKY13453) pin 1 on VAA: nearest capacitor C30 (10nF) at 1.1 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U21:/mcu/usb/power/VIN:3` | U21 (TPS62410) pin 3 on /mcu/usb/power/VIN: nearest capacitor C147 (100nF) at 1.1 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C57` | C57 (33pF) on AMP_BYPASS: nearest fitted user is U12.6 at 4.2 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U11:VAA:1` | U11 (SKY13453) pin 1 on VAA: nearest capacitor C56 (10nF) at 1.0 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:crystal:X2:1` | X2.1 to U23.12: 2.1 mm apart, 4.0 mm of copper; load capacitor C157 at 0.5 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.2 |  |
| PASS | must | `auto:inductor:L10:/mcu/usb/power/REG_OUT2` | L10.2 (4u7) on /mcu/usb/power/REG_OUT2: nearest capacitor to ground is C126 (10uF) at 0.9 mm, 3.1 mm of copper | gap mm 6; copper mm 15 | 0.2 |  |
| PASS | must | `auto:inductor:L11:/mcu/usb/power/REG_OUT1` | L11.1 (4u7) on /mcu/usb/power/REG_OUT1: nearest capacitor to ground is C146 (10uF) at 0.9 mm, 3.1 mm of copper | gap mm 6; copper mm 15 | 0.2 |  |
| PASS | should | `auto:decoupling:U14:TX_AMP` | U14 (SKY13317) pin 3 on TX_AMP: nearest capacitor C63 (33pF) at 1.0 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U19:VCC:11` | U19 (SI5351C) pin 11 on VCC: nearest capacitor C119 (100nF) at 1.0 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:protection:D3:CLKIN` | D3.2 (GSG-DIODE-TVS-BI) on CLKIN: 3.4 mm of copper from P16.1 | copper mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U2:VAA:1` | U2 (SKY13453) pin 1 on VAA: nearest capacitor C10 (10nF) at 0.8 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U10:VAA:1` | U10 (SKY13453) pin 1 on VAA: nearest capacitor C54 (10nF) at 0.7 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:protection:D1:Net-(C64-Pad2)` | D1.2 (GSG-DIODE-TVS-BI) on Net-(C64-Pad2): 3.0 mm of copper from P4.1 | copper mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C66` | C66 (33pF) on RX_AMP: nearest fitted user is U14.7 at 2.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C65` | C65 (33pF) on AMP_BYPASS: nearest fitted user is U14.6 at 2.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C153` | C153 (100nF) on VCC: nearest fitted user is U24.38 at 2.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C143` | C143 (10uF) on /mcu/usb/power/VIN: nearest fitted user is U21.3 at 2.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C149` | C149 (100nF) on VCC: nearest fitted user is U24.98 at 2.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C81` | C81 (100nF) on VAA: nearest fitted user is U18.43 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C82` | C82 (2.2uF) on VAA: nearest fitted user is U18.43 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C88` | C88 (10nF) on VCC: nearest fitted user is U17.20 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C83` | C83 (100nF) on VAA: nearest fitted user is U18.46 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C106` | C106 (1uF) on Net-(C106-Pad1): nearest fitted user is U17.27 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C141` | C141 (100nF) on VCC: nearest fitted user is U23.25 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C142` | C142 (100nF) on VCC: nearest fitted user is U23.16 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C148` | C148 (100nF) on VCC: nearest fitted user is U24.88 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C152` | C152 (100nF) on +1V8: nearest fitted user is U24.57 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C2` | C2 (10nF) on VCC: nearest fitted user is U4.19 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C45` | C45 (33pF) on RX: nearest fitted user is U10.5 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C60` | C60 (33pF) on RX_AMP: nearest fitted user is U12.3 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C76` | C76 (2.2uF) on VAA: nearest fitted user is U18.11 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C80` | C80 (2.2uF) on VAA: nearest fitted user is U18.39 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C121` | C121 (100nF) on VCC: nearest fitted user is U19.18 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C132` | C132 (100nF) on VCC: nearest fitted user is U23.77 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C133` | C133 (100nF) on VCC: nearest fitted user is U23.94 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C134` | C134 (100nF) on VCC: nearest fitted user is U23.107 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C140` | C140 (100nF) on VCC: nearest fitted user is U23.5 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C150` | C150 (100nF) on VCC: nearest fitted user is U24.5 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C163` | C163 (10nF) on Net-(C163-Pad2): nearest fitted user is L5.1 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C151` | C151 (100nF) on +1V8: nearest fitted user is U24.26 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:inductor:L2:VAA` | L2.2 (10uH) on VAA: nearest capacitor to ground is C41 (100pF) at 0.6 mm, 1.2 mm of copper | gap mm 6; copper mm 15 | 0.1 |  |
| PASS | must | `auto:inductor:L3:VAA` | L3.2 (10uH) on VAA: nearest capacitor to ground is C42 (100pF) at 0.6 mm, 1.2 mm of copper | gap mm 6; copper mm 15 | 0.1 |  |
| PASS | must | `auto:inductor:L12:Net-(C160-Pad1)` | L12.1 (10uH) on Net-(C160-Pad1): nearest capacitor to ground is C160 (100pF) at 0.6 mm, 1.1 mm of copper | gap mm 6; copper mm 15 | 0.1 |  |
| PASS | must | `auto:serves:C24` | C24 (33pF) on RX: nearest fitted user is U2.5 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C52` | C52 (100pF) on Net-(C163-Pad2): nearest fitted user is L5.1 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C55` | C55 (33pF) on TX_AMP: nearest fitted user is P48.1 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C72` | C72 (2.2uF) on VAA: nearest fitted user is U18.2 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C74` | C74 (2.2uF) on VAA: nearest fitted user is U18.8 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C78` | C78 (2.2uF) on VAA: nearest fitted user is U18.33 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C89` | C89 (10nF) on VAA: nearest fitted user is U17.21 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C91` | C91 (100nF) on VAA: nearest fitted user is U17.28 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C105` | C105 (10uF) on Net-(C105-Pad1): nearest fitted user is NT3.2 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C128` | C128 (100nF) on VCC: nearest fitted user is U23.36 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C129` | C129 (100nF) on VCC: nearest fitted user is U23.41 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C130` | C130 (100nF) on VCC: nearest fitted user is U23.59 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C135` | C135 (100nF) on VCC: nearest fitted user is U23.111 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C136` | C136 (100nF) on /mcu/usb/power/VBAT: nearest fitted user is U23.127 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C137` | C137 (100nF) on VCC: nearest fitted user is U23.131 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C138` | C138 (100nF) on VCC: nearest fitted user is U23.137 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C139` | C139 (100nF) on VCC: nearest fitted user is U23.141 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C144` | C144 (100nF) on VCC: nearest fitted user is U20.8 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C167` | C167 (100nF) on VCC: nearest fitted user is Q3.2 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C4` | C4 (10nF) on VAA: nearest fitted user is U4.22 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C5` | C5 (33pF) on VAA: nearest fitted user is U4.5 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C6` | C6 (10nF) on VAA: nearest fitted user is U4.5 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C71` | C71 (100nF) on VAA: nearest fitted user is U18.2 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C73` | C73 (100nF) on VAA: nearest fitted user is U18.8 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C75` | C75 (100nF) on VAA: nearest fitted user is U18.11 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C77` | C77 (100nF) on VAA: nearest fitted user is U18.33 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C79` | C79 (100nF) on VAA: nearest fitted user is U18.39 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C84` | C84 (22pF) on VAA: nearest fitted user is U17.1 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C85` | C85 (22pF) on VAA: nearest fitted user is U17.7 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C86` | C86 (22pF) on VAA: nearest fitted user is U17.13 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C87` | C87 (10nF) on VAA: nearest fitted user is U17.19 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C90` | C90 (100pF) on VAA: nearest fitted user is U17.28 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C92` | C92 (10nF) on VAA: nearest fitted user is U17.39 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C93` | C93 (10nF) on VAA: nearest fitted user is U17.41 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C94` | C94 (22pF) on VAA: nearest fitted user is U17.46 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C113` | C113 (100nF) on VCC: nearest fitted user is U19.20 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C122` | C122 (100nF) on VCC: nearest fitted user is P28.1 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C123` | C123 (100nF) on VCC: nearest fitted user is U18.18 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C124` | C124 (2.2uF) on VCC: nearest fitted user is U18.18 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C131` | C131 (100nF) on VCC: nearest fitted user is U23.71 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C154` | C154 (100nF) on VCC: nearest fitted user is U24.51 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C1` | C1 (33pF) on VCC: nearest fitted user is U4.19 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C3` | C3 (33pF) on VAA: nearest fitted user is U4.22 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C16` | C16 (10nF) on VAA: nearest fitted user is U1.1 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C19` | C19 (10nF) on VAA: nearest fitted user is U5.1 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C22` | C22 (10nF) on VAA: nearest fitted user is U7.1 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C120` | C120 (100nF) on VCC: nearest fitted user is U19.10 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C30` | C30 (10nF) on VAA: nearest fitted user is U6.1 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C33` | C33 (33pF) on RX: nearest fitted user is U7.5 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C56` | C56 (10nF) on VAA: nearest fitted user is U11.1 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C63` | C63 (33pF) on TX_AMP: nearest fitted user is U14.3 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C119` | C119 (100nF) on VCC: nearest fitted user is U19.11 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C127` | C127 (10uF) on /mcu/usb/power/REG_OUT2: nearest fitted user is L10.2 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C145` | C145 (10uF) on /mcu/usb/power/REG_OUT1: nearest fitted user is L11.1 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C147` | C147 (100nF) on /mcu/usb/power/VIN: nearest fitted user is U21.3 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C10` | C10 (10nF) on VAA: nearest fitted user is U2.1 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C54` | C54 (10nF) on VAA: nearest fitted user is U10.1 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C126` | C126 (10uF) on /mcu/usb/power/REG_OUT2: nearest fitted user is L10.2 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C146` | C146 (10uF) on /mcu/usb/power/REG_OUT1: nearest fitted user is L11.1 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C7` | C7 (33pF) on !MIX_BYPASS: nearest fitted user is U1.5 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C41` | C41 (100pF) on VAA: nearest fitted user is L2.2 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C42` | C42 (100pF) on VAA: nearest fitted user is L3.2 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C53` | C53 (1uF) on VAA: nearest fitted user is Q1.2 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C160` | C160 (100pF) on Net-(C160-Pad1): nearest fitted user is L12.1 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C161` | C161 (1uF) on VAA: nearest fitted user is Q2.2 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C162` | C162 (10nF) on Net-(C160-Pad1): nearest fitted user is L12.1 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C171` | C171 (1uF) on VAA: nearest fitted user is Q4.2 at 0.5 mm | gap mm 20 | 0.0 |  |
