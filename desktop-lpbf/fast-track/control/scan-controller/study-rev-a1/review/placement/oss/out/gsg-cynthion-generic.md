# Placement check: Great Scott Gadgets Cynthion

`cynthion.kicad_pcb` from https://github.com/greatscottgadgets/cynthion-hardware at `40cbd9df5fc5237e8046e6e7c6f387bdbd8d226e`

Rules: `generic-only.json`. 118 checks: 118 pass, 0 fail, 0 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): passed**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| PASS | should | `auto:crystal:Y1:1` | Y1.1 to U15.3: 4.7 mm apart, 12.5 mm of copper; load capacitor C10 at 2.2 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.6 |  |
| PASS | must | `auto:serves:C78` | C78 (1uF) on /FPGA Banks 2 and 3/~{BTN_USER}: nearest fitted user is IC1.M14 at 9.8 mm | gap mm 20 | 0.5 |  |
| PASS | should | `auto:crystal:Y1:4` | Y1.4 to U1.2: 3.9 mm apart, 8.3 mm of copper; load capacitor C10 at 0.5 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.4 |  |
| PASS | must | `auto:serves:C1` | C1 (2.2uF) on +1V1: nearest fitted user is IC1.L10 at 7.6 mm | gap mm 20 | 0.4 |  |
| PASS | must | `auto:serves:C76` | C76 (1uF) on /Debugger/~{BTN_PROGRAM}: nearest fitted user is U6.1 at 7.4 mm | gap mm 20 | 0.4 |  |
| PASS | must | `auto:serves:C3` | C3 (2.2uF) on +1V1: nearest fitted user is IC1.L10 at 6.6 mm | gap mm 20 | 0.3 |  |
| PASS | should | `auto:decoupling:U12:/AUX Port/AUX Type C Controller/VCONN:12` | U12 (FUSB302B) pin 12 on /AUX Port/AUX Type C Controller/VCONN: nearest capacitor C51 (0.1uF) at 1.5 mm, 2.2 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:J7` | IC1 (ECP5-BGA256) pin J7 on +3V3: nearest capacitor C12 (0.1uF) at 1.4 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | must | `auto:serves:C4` | C4 (2.2uF) on +3V3: nearest fitted user is Y1.1 at 4.9 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U12:/AUX Port/AUX Type C Controller/VCONN:13` | U12 (FUSB302B) pin 13 on /AUX Port/AUX Type C Controller/VCONN: nearest capacitor C51 (0.1uF) at 1.3 mm, 2.0 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:protection:D23:CONTROL_VBUS` | D23.1 (TVS) on CONTROL_VBUS: 4.5 mm of copper from J2.A9 | copper mm 20 | 0.2 |  |
| PASS | should | `auto:protection:D25:AUX_VBUS` | D25.1 (TVS) on AUX_VBUS: 4.5 mm of copper from J1.A4 | copper mm 20 | 0.2 |  |
| PASS | should | `auto:protection:D26:TARGET_C_VBUS` | D26.1 (TVS) on TARGET_C_VBUS: 4.6 mm of copper from J4.A9 | copper mm 20 | 0.2 |  |
| PASS | should | `auto:protection:D24:TARGET_A_VBUS` | D24.1 (TVS) on TARGET_A_VBUS: 4.4 mm of copper from J3.1 | copper mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C2` | C2 (2.2uF) on +3V3: nearest fitted user is J5.16 at 3.7 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U7:+3V3:8` | U7 (W25Q32JVSS) pin 8 on +3V3: nearest capacitor C35 (0.1uF) at 0.9 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U3:+5V:8` | U3 (3V3REG) pin 8 on +5V: nearest capacitor C6 (1uF) at 0.8 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U8:+3V3:9` | U8 (USB3343-CP) pin 9 on +3V3: nearest capacitor C39 (0.1uF) at 0.0 mm, 2.0 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U12:+3V3:3` | U12 (FUSB302B) pin 3 on +3V3: nearest capacitor C49 (1uF) at 0.7 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+1V1:G7` | IC1 (ECP5-BGA256) pin G7 on +1V1: nearest capacitor C15 (0.1uF) at 0.7 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U2:+3V3:3` | U2 (FUSB302B) pin 3 on +3V3: nearest capacitor C41 (1uF) at 0.7 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:F11` | IC1 (ECP5-BGA256) pin F11 on +3V3: nearest capacitor C14 (0.1uF) at 0.7 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:K11` | IC1 (ECP5-BGA256) pin K11 on +3V3: nearest capacitor C16 (1uF) at 0.3 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:L6` | IC1 (ECP5-BGA256) pin L6 on +3V3: nearest capacitor C33 (0.1uF) at 0.7 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U10:VCCRAM:D1` | U10 (HyperRAM) pin D1 on VCCRAM: nearest capacitor C31 (0.1uF) at 0.7 mm, 0.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U10:VCCRAM:E4` | U10 (HyperRAM) pin E4 on VCCRAM: nearest capacitor C5 (1uF) at 0.7 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U2:/TARGET Port/TARGET Type C Controller/VCONN:13` | U2 (FUSB302B) pin 13 on /TARGET Port/TARGET Type C Controller/VCONN: nearest capacitor C45 (0.1uF) at 0.1 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:F6` | IC1 (ECP5-BGA256) pin F6 on +3V3: nearest capacitor C18 (1uF) at 0.0 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:F7` | IC1 (ECP5-BGA256) pin F7 on +3V3: nearest capacitor C18 (1uF) at 0.7 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+1V1:G6` | IC1 (ECP5-BGA256) pin G6 on +1V1: nearest capacitor C15 (0.1uF) at 0.0 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:VCCRAM:H7` | IC1 (ECP5-BGA256) pin H7 on VCCRAM: nearest capacitor C19 (1uF) at 0.0 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+2V5:L7` | IC1 (ECP5-BGA256) pin L7 on +2V5: nearest capacitor C26 (0.1uF) at 0.6 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U5:+3V3:1` | U5 (2V5REG) pin 1 on +3V3: nearest capacitor C28 (1uF) at 0.5 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U4:+3V3:1` | U4 (1V15REG) pin 1 on +3V3: nearest capacitor C27 (0.1uF) at 0.5 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+2V5:G11` | IC1 (ECP5-BGA256) pin G11 on +2V5: nearest capacitor C24 (0.1uF) at 0.6 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:J6` | IC1 (ECP5-BGA256) pin J6 on +3V3: nearest capacitor C12 (0.1uF) at 0.6 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U10:VCCRAM:B4` | U10 (HyperRAM) pin B4 on VCCRAM: nearest capacitor C64 (0.1uF) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U9:+3V3:9` | U9 (USB3343-CP) pin 9 on +3V3: nearest capacitor C67 (0.1uF) at 0.0 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U6:+3V3:24` | U6 (ATSAMD11) pin 24 on +3V3: nearest capacitor C34 (1uF) at 0.0 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U11:+3V3:16` | U11 (USB3343-CP) pin 16 on +3V3: nearest capacitor C66 (0.1uF) at 0.5 mm, 0.9 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:+3V3:2` | U1 (PAC1954) pin 2 on +3V3: nearest capacitor C40 (0.1uF) at 0.6 mm, 1.0 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U8:+3V3:16` | U8 (USB3343-CP) pin 16 on +3V3: nearest capacitor C38 (0.1uF) at 0.6 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U2:/TARGET Port/TARGET Type C Controller/VCONN:12` | U2 (FUSB302B) pin 12 on /TARGET Port/TARGET Type C Controller/VCONN: nearest capacitor C45 (0.1uF) at 0.6 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U15:+3V3:1` | U15 (1V8REG) pin 1 on +3V3: nearest capacitor C59 (1uF) at 0.5 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U14:+3V3:12` | U14 (DPO2036) pin 12 on +3V3: nearest capacitor C58 (1uF) at 0.5 mm, 0.8 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U13:+3V3:12` | U13 (DPO2036) pin 12 on +3V3: nearest capacitor C56 (1uF) at 0.5 mm, 0.8 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U16:+3V3:9` | U16 (PI3USB102G) pin 9 on +3V3: nearest capacitor C61 (0.1uF) at 0.5 mm, 0.8 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C22` | C22 (1uF) on +2V5: nearest fitted user is IC1.L7 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:F10` | IC1 (ECP5-BGA256) pin F10 on +3V3: nearest capacitor C14 (0.1uF) at 0.0 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:VCCRAM:H6` | IC1 (ECP5-BGA256) pin H6 on VCCRAM: nearest capacitor C19 (1uF) at 0.0 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:H11` | IC1 (ECP5-BGA256) pin H11 on +3V3: nearest capacitor C16 (1uF) at 0.5 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:L11` | IC1 (ECP5-BGA256) pin L11 on +3V3: nearest capacitor C8 (1uF) at 0.0 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U11:+3V3:9` | U11 (USB3343-CP) pin 9 on +3V3: nearest capacitor C46 (0.1uF) at 0.0 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U9:+3V3:16` | U9 (USB3343-CP) pin 16 on +3V3: nearest capacitor C44 (0.1uF) at 0.4 mm, 1.0 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+1V1:L8` | IC1 (ECP5-BGA256) pin L8 on +1V1: nearest capacitor C17 (1uF) at 0.3 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+1V1:L10` | IC1 (ECP5-BGA256) pin L10 on +1V1: nearest capacitor C17 (1uF) at 0.3 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C23` | C23 (1uF) on +3V3: nearest fitted user is IC1.P4 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+1V1:G9` | IC1 (ECP5-BGA256) pin G9 on +1V1: nearest capacitor C13 (1uF) at 0.0 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+3V3:J11` | IC1 (ECP5-BGA256) pin J11 on +3V3: nearest capacitor C16 (1uF) at 0.0 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC1:+1V1:L9` | IC1 (ECP5-BGA256) pin L9 on +1V1: nearest capacitor C17 (1uF) at 0.0 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C35` | C35 (0.1uF) on +3V3: nearest fitted user is U7.8 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C31` | C31 (0.1uF) on VCCRAM: nearest fitted user is U10.D1 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C65` | C65 (0.1uF) on VCCRAM: nearest fitted user is U10.D1 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C21` | C21 (1uF) on VCCRAM: nearest fitted user is U10.B4 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C49` | C49 (1uF) on +3V3: nearest fitted user is U12.3 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C30` | C30 (1uF) on +2V5: nearest fitted user is U5.5 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C41` | C41 (1uF) on +3V3: nearest fitted user is U2.3 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C20` | C20 (2.2uF) on +3V3: nearest fitted user is U3.1 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C29` | C29 (1uF) on +1V1: nearest fitted user is U4.5 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C10` | C10 (0.1uF) on +3V3: nearest fitted user is Y1.4 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C40` | C40 (0.1uF) on +3V3: nearest fitted user is U1.2 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C58` | C58 (1uF) on +3V3: nearest fitted user is U14.12 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C56` | C56 (1uF) on +3V3: nearest fitted user is U13.12 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C61` | C61 (0.1uF) on +3V3: nearest fitted user is U16.9 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C12` | C12 (0.1uF) on +3V3: nearest fitted user is IC1.J6 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C26` | C26 (0.1uF) on +2V5: nearest fitted user is IC1.L7 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C32` | C32 (0.1uF) on VCCRAM: nearest fitted user is U10.E4 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C24` | C24 (0.1uF) on +2V5: nearest fitted user is IC1.G11 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C81` | C81 (1uF) on +3V3: nearest fitted user is IC1.R5 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C5` | C5 (1uF) on VCCRAM: nearest fitted user is U10.E4 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C77` | C77 (1uF) on Net-(U6-PA28{slash}~{RST}): nearest fitted user is U6.18 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C44` | C44 (0.1uF) on +3V3: nearest fitted user is U9.16 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C28` | C28 (1uF) on +3V3: nearest fitted user is U5.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C38` | C38 (0.1uF) on +3V3: nearest fitted user is U8.15 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C6` | C6 (1uF) on +5V: nearest fitted user is D19.1 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C27` | C27 (0.1uF) on +3V3: nearest fitted user is U4.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C59` | C59 (1uF) on +3V3: nearest fitted user is U15.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C60` | C60 (1uF) on VCCRAM: nearest fitted user is U15.5 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C66` | C66 (0.1uF) on +3V3: nearest fitted user is U11.15 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C73` | C73 (2.2uF) on +3V3: nearest fitted user is U6.24 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C80` | C80 (1uF) on +3V3: nearest fitted user is IC1.N13 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C9` | C9 (0.1uF) on +1V1: nearest fitted user is IC1.G7 at 0.1 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C11` | C11 (0.1uF) on +1V1: nearest fitted user is IC1.L9 at 0.1 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C16` | C16 (1uF) on +3V3: nearest fitted user is IC1.J11 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C8` | C8 (1uF) on +3V3: nearest fitted user is IC1.L11 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C43` | C43 (1uF) on /TARGET Port/TARGET PHY/VDD18: nearest fitted user is U9.23 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C34` | C34 (1uF) on +3V3: nearest fitted user is U6.24 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C37` | C37 (1uF) on /CONTROL Port/CONTROL PHY/VDD18: nearest fitted user is U8.23 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C39` | C39 (0.1uF) on +3V3: nearest fitted user is U8.9 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C33` | C33 (0.1uF) on +3V3: nearest fitted user is IC1.M5 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C7` | C7 (0.1uF) on +1V1: nearest fitted user is IC1.L8 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C42` | C42 (1uF) on +3V3: nearest fitted user is U9.15 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C46` | C46 (0.1uF) on +3V3: nearest fitted user is U11.9 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C50` | C50 (1uF) on /AUX Port/AUX PHY/VDD18: nearest fitted user is U11.23 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C48` | C48 (1uF) on +3V3: nearest fitted user is U11.16 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C36` | C36 (1uF) on +3V3: nearest fitted user is U8.15 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C18` | C18 (1uF) on +3V3: nearest fitted user is IC1.E6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C14` | C14 (0.1uF) on +3V3: nearest fitted user is IC1.E10 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C17` | C17 (1uF) on +1V1: nearest fitted user is IC1.L9 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C15` | C15 (0.1uF) on +1V1: nearest fitted user is IC1.G6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C13` | C13 (1uF) on +1V1: nearest fitted user is IC1.G9 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C74` | C74 (1uF) on +3V3: nearest fitted user is J5.15 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C79` | C79 (1uF) on +3V3: nearest fitted user is IC1.F11 at 0.1 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C64` | C64 (0.1uF) on VCCRAM: nearest fitted user is U10.B4 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C19` | C19 (1uF) on VCCRAM: nearest fitted user is IC1.H6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C82` | C82 (1uF) on VCCRAM: nearest fitted user is IC1.J1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C67` | C67 (0.1uF) on +3V3: nearest fitted user is U9.9 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C83` | C83 (1uF) on VCCRAM: nearest fitted user is IC1.J3 at 0.0 mm | gap mm 20 | 0.0 |  |
