# Placement check: Glasgow Interface Explorer revC3

`hardware/boards/glasgow/revC3/glasgow.kicad_pcb` from https://github.com/GlasgowEmbedded/glasgow at `dea426cd629db21d567ed5848f4a2f2320ba2c26`

Rules: `generic-only.json`. 150 checks: 150 pass, 0 fail, 0 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): passed**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| PASS | must | `auto:serves:C46` | C46 (u1) on /IO_Banks/VIOB: nearest fitted user is U5.2 at 9.6 mm | gap mm 20 | 0.5 |  |
| PASS | must | `auto:serves:C92` | C92 (4u7) on /IO_Banks/VIO_AUX: nearest fitted user is U30.E4 at 9.6 mm | gap mm 20 | 0.5 |  |
| PASS | should | `auto:decoupling:U15:/VUSB:3` | U15 (TPD3S014) pin 3 on /VUSB: nearest capacitor C8 (u1) at 1.5 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | must | `auto:serves:C53` | C53 (4u7) on /IO_Banks/VIOB: nearest fitted user is U5.2 at 7.9 mm | gap mm 20 | 0.4 |  |
| PASS | should | `auto:crystal:Y1:1` | Y1.1 to U1.5: 3.9 mm apart, 5.9 mm of copper; load capacitor C12 at 0.4 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.4 |  |
| PASS | should | `auto:decoupling:U30:+3V3:H6` | U30 (ICE40HX8K-BG121) pin H6 on +3V3: nearest capacitor C23 (u1) at 1.9 mm, 4.2 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:protection:D11:/IO_Banks/~{SYNC}` | D11.1 (ESD5Z5.0T1G) on /IO_Banks/~{SYNC}: 7.0 mm of copper from J4.2 | copper mm 20 | 0.3 |  |
| PASS | should | `auto:protection:U15:/USB_N` | U15.5 (TPD3S014) on /USB_N: 6.7 mm of copper from J1.A7 | copper mm 20 | 0.3 |  |
| PASS | should | `auto:protection:U15:/USB_P` | U15.6 (TPD3S014) on /USB_P: 6.5 mm of copper from J1.A6 | copper mm 20 | 0.3 |  |
| PASS | must | `auto:serves:C83` | C83 (4u7) on /IO_Banks/VIOA: nearest fitted user is U19.16 at 6.2 mm | gap mm 20 | 0.3 |  |
| PASS | should | `auto:decoupling:U32:+3V3:6` | U32 (SN74LVC1T45DCKR) pin 6 on +3V3: nearest capacitor C85 (u1) at 1.3 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | must | `auto:serves:C57` | C57 (u1) on /IO_Banks/VIOA: nearest fitted user is U19.16 at 4.8 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:crystal:Y1:3` | Y1.3 to U1.4: 2.4 mm apart, 4.8 mm of copper; load capacitor C11 at 0.4 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.2 |  |
| PASS | must | `auto:serves:C14` | C14 (4u7) on +1V2: nearest fitted user is U30.H8 at 4.5 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U2:+3V3:8` | U2 (CAT24M01X) pin 8 on +3V3: nearest capacitor C17 (u1) at 1.0 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U3:+3V3:8` | U3 (BL24C256A-SFRC) pin 8 on +3V3: nearest capacitor C15 (u1) at 1.0 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U1:+3V3:3` | U1 (CY7C68013A-56LTX) pin 3 on +3V3: nearest capacitor C9 (u1) at 0.0 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U1:+3V3:11` | U1 (CY7C68013A-56LTX) pin 11 on +3V3: nearest capacitor C2 (u1) at 0.0 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U22:+3V3:1` | U22 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C60 (u1) at 0.0 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:protection:D12:Net-(D12-Pad1)` | D12.1 (ESD5Z5.0T1G) on Net-(D12-Pad1): 3.1 mm of copper from J10.2 | copper mm 20 | 0.2 |  |
| PASS | should | `auto:protection:D13:Net-(D13-Pad1)` | D13.1 (ESD5Z5.0T1G) on Net-(D13-Pad1): 3.1 mm of copper from J10.3 | copper mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U32:+3V3:1` | U32 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C85 (u1) at 0.0 mm, 1.8 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U8:+5V:6` | U8 (TLV75533PDRVR) pin 6 on +5V: nearest capacitor C26 (4u7) at 0.7 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U27:+3V3:1` | U27 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C69 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U17:+3V3:1` | U17 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C47 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U10:+3V3:1` | U10 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C37 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U9:+3V3:1` | U9 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C36 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U6:+3V3:1` | U6 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C35 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U22:/IO_Banks/VIOB:6` | U22 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOB: nearest capacitor C64 (u1) at 0.0 mm, 1.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U24:+3V3:1` | U24 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C62 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U25:+3V3:1` | U25 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C63 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U16:+3V3:1` | U16 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C43 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U18:+3V3:1` | U18 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C48 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U28:+3V3:1` | U28 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C70 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U23:+3V3:1` | U23 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C61 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U4:+3V3:1` | U4 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C34 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U29:+3V3:1` | U29 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C71 (u1) at 0.0 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U12:+3V3:6` | U12 (INA233) pin 6 on +3V3: nearest capacitor C30 (u1) at 0.5 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U36:+5V:6` | U36 (TLV73312PQDRVR) pin 6 on +5V: nearest capacitor C86 (4u7) at 0.7 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U7:+5V:4` | U7 (APX811-40UG-7) pin 4 on +5V: nearest capacitor C16 (u1) at 0.7 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U21:+3V3:6` | U21 (INA233) pin 6 on +3V3: nearest capacitor C55 (u1) at 0.5 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U26:+3V3:1` | U26 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C68 (u1) at 0.0 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U30:/VCCPLL1:C6` | U30 (ICE40HX8K-BG121) pin C6 on /VCCPLL1: nearest capacitor C79 (u1) at 0.7 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U30:+1V2:D8` | U30 (ICE40HX8K-BG121) pin D8 on +1V2: nearest capacitor C77 (u1) at 0.7 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U30:/VCCPLL0:J6` | U30 (ICE40HX8K-BG121) pin J6 on /VCCPLL0: nearest capacitor C78 (u1) at 0.6 mm, 0.6 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U30:+3V3:L11` | U30 (ICE40HX8K-BG121) pin L11 on +3V3: nearest capacitor C81 (u1) at 0.1 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U11:/IO_Banks/VIOA:6` | U11 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOA: nearest capacitor C49 (u1) at 0.0 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U27:/IO_Banks/VIOB:6` | U27 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOB: nearest capacitor C73 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U17:/IO_Banks/VIOA:6` | U17 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOA: nearest capacitor C51 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U10:/IO_Banks/VIOA:6` | U10 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOA: nearest capacitor C41 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U9:/IO_Banks/VIOA:6` | U9 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOA: nearest capacitor C40 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U6:/IO_Banks/VIOA:6` | U6 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOA: nearest capacitor C39 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U24:/IO_Banks/VIOB:6` | U24 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOB: nearest capacitor C66 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U25:/IO_Banks/VIOB:6` | U25 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOB: nearest capacitor C67 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U30:+3V3:C10` | U30 (ICE40HX8K-BG121) pin C10 on +3V3: nearest capacitor C20 (u1) at 0.6 mm, 1.0 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U11:+3V3:1` | U11 (SN74LVC1T45DCKR) pin 1 on +3V3: nearest capacitor C42 (u1) at 0.0 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U18:/IO_Banks/VIOA:6` | U18 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOA: nearest capacitor C52 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U19:+3V3:1` | U19 (PCA6408APW) pin 1 on +3V3: nearest capacitor C84 (u1) at 0.4 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U19:/IO_Banks/VIOA:16` | U19 (PCA6408APW) pin 16 on /IO_Banks/VIOA: nearest capacitor C54 (u1) at 0.4 mm, 1.5 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U28:/IO_Banks/VIOB:6` | U28 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOB: nearest capacitor C74 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U23:/IO_Banks/VIOB:6` | U23 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOB: nearest capacitor C65 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U5:/IO_Banks/VIOB:16` | U5 (PCA6408APW) pin 16 on /IO_Banks/VIOB: nearest capacitor C29 (u1) at 0.4 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U4:/IO_Banks/VIOA:6` | U4 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOA: nearest capacitor C38 (u1) at 0.0 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U30:/IO_Banks/VIO_AUX:E4` | U30 (ICE40HX8K-BG121) pin E4 on /IO_Banks/VIO_AUX: nearest capacitor C33 (u1) at 0.0 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U30:+3V3:F8` | U30 (ICE40HX8K-BG121) pin F8 on +3V3: nearest capacitor C23 (u1) at 0.1 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U16:/IO_Banks/VIOA:6` | U16 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOA: nearest capacitor C50 (u1) at 0.0 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U14:+5V:1` | U14 (TPS73101DBV) pin 1 on +5V: nearest capacitor C45 (u1) at 0.5 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U31:+5V:1` | U31 (TPS73101DBV) pin 1 on +5V: nearest capacitor C59 (u1) at 0.4 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U20:+3V3:2` | U20 (DAC081C081CIMK) pin 2 on +3V3: nearest capacitor C56 (u1) at 0.5 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U13:+3V3:2` | U13 (DAC081C081CIMK) pin 2 on +3V3: nearest capacitor C32 (u1) at 0.4 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C87` | C87 (150u) on +5V: nearest fitted user is U36.4 at 4.1 mm | gap mm 40 | 0.1 |  |
| PASS | should | `auto:decoupling:U26:/IO_Banks/VIOB:6` | U26 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOB: nearest capacitor C72 (u1) at 0.0 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U5:+3V3:1` | U5 (PCA6408APW) pin 1 on +3V3: nearest capacitor C22 (u1) at 0.5 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C1` | C1 (4u7) on +3V3: nearest fitted user is U1.11 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C80` | C80 (4u7) on /VCCPLL1: nearest fitted user is U30.C6 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U30:+3V3:D6` | U30 (ICE40HX8K-BG121) pin D6 on +3V3: nearest capacitor C21 (u1) at 0.0 mm, 0.9 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C82` | C82 (4u7) on +5V: nearest fitted user is U31.1 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C31` | C31 (4u7) on +5V: nearest fitted user is U14.1 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C76` | C76 (4u7) on /VCCPLL0: nearest fitted user is U30.J6 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U29:/IO_Banks/VIOB:6` | U29 (SN74LVC1T45DCKR) pin 6 on /IO_Banks/VIOB: nearest capacitor C75 (u1) at 0.0 mm, 0.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C19` | C19 (4u7) on +3V3: nearest fitted user is U30.C10 at 0.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C17` | C17 (u1) on +3V3: nearest fitted user is U2.8 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C15` | C15 (u1) on +3V3: nearest fitted user is U3.8 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C86` | C86 (4u7) on +5V: nearest fitted user is U36.6 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C26` | C26 (4u7) on +5V: nearest fitted user is U8.6 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C27` | C27 (4u7) on +1V2: nearest fitted user is U36.1 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C28` | C28 (4u7) on +3V3: nearest fitted user is U8.1 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C30` | C30 (u1) on +3V3: nearest fitted user is U12.6 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C55` | C55 (u1) on +3V3: nearest fitted user is U21.6 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C16` | C16 (u1) on +5V: nearest fitted user is U7.4 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C77` | C77 (u1) on +1V2: nearest fitted user is U30.D8 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C78` | C78 (u1) on /VCCPLL0: nearest fitted user is U30.J6 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C79` | C79 (u1) on /VCCPLL1: nearest fitted user is U30.C6 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C20` | C20 (u1) on +3V3: nearest fitted user is U30.C10 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C59` | C59 (u1) on +5V: nearest fitted user is U31.1 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C29` | C29 (u1) on /IO_Banks/VIOB: nearest fitted user is U5.16 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C22` | C22 (u1) on +3V3: nearest fitted user is U5.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C84` | C84 (u1) on +3V3: nearest fitted user is U19.1 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C45` | C45 (u1) on +5V: nearest fitted user is U14.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C56` | C56 (u1) on +3V3: nearest fitted user is U20.2 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C32` | C32 (u1) on +3V3: nearest fitted user is U13.2 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C54` | C54 (u1) on /IO_Banks/VIOA: nearest fitted user is U19.16 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C23` | C23 (u1) on +3V3: nearest fitted user is U30.F8 at 0.1 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C48` | C48 (u1) on +3V3: nearest fitted user is U18.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C49` | C49 (u1) on /IO_Banks/VIOA: nearest fitted user is U11.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C52` | C52 (u1) on /IO_Banks/VIOA: nearest fitted user is U18.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C64` | C64 (u1) on /IO_Banks/VIOB: nearest fitted user is U22.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C40` | C40 (u1) on /IO_Banks/VIOA: nearest fitted user is U9.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C68` | C68 (u1) on +3V3: nearest fitted user is U26.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C69` | C69 (u1) on +3V3: nearest fitted user is U27.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C70` | C70 (u1) on +3V3: nearest fitted user is U28.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C71` | C71 (u1) on +3V3: nearest fitted user is U29.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C72` | C72 (u1) on /IO_Banks/VIOB: nearest fitted user is U26.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C73` | C73 (u1) on /IO_Banks/VIOB: nearest fitted user is U27.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C74` | C74 (u1) on /IO_Banks/VIOB: nearest fitted user is U28.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C18` | C18 (u1) on +1V2: nearest fitted user is U30.H8 at 0.1 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C33` | C33 (u1) on /IO_Banks/VIO_AUX: nearest fitted user is U30.E4 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C24` | C24 (u1) on +1V2: nearest fitted user is U30.D4 at 0.1 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C7` | C7 (u1) on +3V3: nearest fitted user is U1.55 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C6` | C6 (u1) on +3V3: nearest fitted user is U1.27 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C9` | C9 (u1) on +3V3: nearest fitted user is U1.3 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C10` | C10 (u1) on +3V3: nearest fitted user is U1.17 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C5` | C5 (u1) on +3V3: nearest fitted user is U1.43 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C2` | C2 (u1) on +3V3: nearest fitted user is U1.11 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C3` | C3 (u1) on +3V3: nearest fitted user is U1.7 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C4` | C4 (u1) on +3V3: nearest fitted user is U1.32 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C81` | C81 (u1) on +3V3: nearest fitted user is U30.L11 at 0.1 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C38` | C38 (u1) on /IO_Banks/VIOA: nearest fitted user is U4.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C34` | C34 (u1) on +3V3: nearest fitted user is U4.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C60` | C60 (u1) on +3V3: nearest fitted user is U22.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C65` | C65 (u1) on /IO_Banks/VIOB: nearest fitted user is U23.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C61` | C61 (u1) on +3V3: nearest fitted user is U23.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C62` | C62 (u1) on +3V3: nearest fitted user is U24.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C66` | C66 (u1) on /IO_Banks/VIOB: nearest fitted user is U24.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C63` | C63 (u1) on +3V3: nearest fitted user is U25.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C67` | C67 (u1) on /IO_Banks/VIOB: nearest fitted user is U25.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C35` | C35 (u1) on +3V3: nearest fitted user is U6.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C37` | C37 (u1) on +3V3: nearest fitted user is U10.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C36` | C36 (u1) on +3V3: nearest fitted user is U9.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C25` | C25 (u1) on +1V2: nearest fitted user is U30.H4 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C42` | C42 (u1) on +3V3: nearest fitted user is U11.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C43` | C43 (u1) on +3V3: nearest fitted user is U16.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C47` | C47 (u1) on +3V3: nearest fitted user is U17.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C41` | C41 (u1) on /IO_Banks/VIOA: nearest fitted user is U10.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C85` | C85 (u1) on +3V3: nearest fitted user is U32.1 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C21` | C21 (u1) on +3V3: nearest fitted user is U30.D6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C75` | C75 (u1) on /IO_Banks/VIOB: nearest fitted user is U29.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C51` | C51 (u1) on /IO_Banks/VIOA: nearest fitted user is U17.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C39` | C39 (u1) on /IO_Banks/VIOA: nearest fitted user is U6.6 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C50` | C50 (u1) on /IO_Banks/VIOA: nearest fitted user is U16.6 at 0.0 mm | gap mm 20 | 0.0 |  |
