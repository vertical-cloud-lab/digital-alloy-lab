# Placement check: Antmicro Jetson Nano Baseboard

`jetson-nano-baseboard.kicad_pcb` from https://github.com/antmicro/jetson-nano-baseboard at `d8d0b2d71ab4cc4bcdb204a09f78be40d4c8cda3`

Rules: `generic-only.json`. 102 checks: 96 pass, 3 fail, 3 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): FAILED, 3 findings**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| FAIL | should | `auto:decoupling:IC5:1V8_DBG:1` | IC5 (FT232R_QFN) pin 1 on 1V8_DBG: nearest capacitor C66 (C_1u_0402) at 11.2 mm, 15.3 mm of copper | gap mm 5; copper mm 12 | 2.2 |  |
| FAIL | should | `auto:decoupling:IC13:5V0_SYS` | IC13 (SN74LVC1G126_SC-70) pin 5 on 5V0_SYS: nearest capacitor C34 (C_47u_0805) at 5.8 mm, 6.4 mm of copper | gap mm 5; copper mm 12 | 1.2 |  |
| FAIL | should | `auto:decoupling:IC7:5V0_SYS` | IC7 (HD3SS3220RNH) pin 30 on 5V0_SYS: nearest capacitor C34 (C_47u_0805) at 5.5 mm, 7.4 mm of copper | gap mm 5; copper mm 12 | 1.1 |  |
| PASS | should | `auto:protection:D11:/Display/TMDS_HPD_IN` | D11.1 (PESD2USB5UV-TR) on /Display/TMDS_HPD_IN: 14.8 mm of copper from J1.1 | copper mm 20 | 0.7 |  |
| PASS | should | `auto:decoupling:IC7:3V3_SYS` | IC7 (HD3SS3220RNH) pin 8 on 3V3_SYS: nearest capacitor C33 (C_100n_0402) at 3.5 mm, 4.3 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:IC6:HDMI_PWR:8` | IC6 (PCA9517ADP) pin 8 on HDMI_PWR: nearest capacitor C27 (C_100n_0402) at 3.1 mm, 5.0 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:IC1:5V0_SYS` | IC1 (NCP380LSNAJAAT1G) pin 1 on 5V0_SYS: nearest capacitor C90 (C_100n_0402) at 3.1 mm, 6.6 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:protection:D5:/USB/C_CC2` | D5.1 (PESD2USB5UV-TR) on /USB/C_CC2: 9.0 mm of copper from J11.B5 | copper mm 20 | 0.5 |  |
| PASS | must | `auto:serves:C83` | C83 (C_100n_0402) on 5V0_SYS: nearest fitted user is D9.2 at 8.3 mm | gap mm 20 | 0.4 |  |
| PASS | should | `auto:protection:D7:/USB/C_USBSS_TX2_N` | D7.1 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_TX2_N: 8.2 mm of copper from J11.B3 | copper mm 20 | 0.4 |  |
| PASS | should | `auto:protection:D7:/USB/C_USBSS_TX2_P` | D7.2 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_TX2_P: 8.1 mm of copper from J11.B2 | copper mm 20 | 0.4 |  |
| PASS | should | `auto:protection:D6:/USB/C_USBSS_RX1_N` | D6.10 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_RX1_N: 8.1 mm of copper from J11.B10 | copper mm 20 | 0.4 |  |
| PASS | should | `auto:protection:D6:/USB/C_USBSS_RX1_P` | D6.9 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_RX1_P: 7.8 mm of copper from J11.B11 | copper mm 20 | 0.4 |  |
| PASS | should | `auto:protection:D7:/USB/C_USBSS_TX2_P` | D7.9 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_TX2_P: 7.4 mm of copper from J11.B2 | copper mm 20 | 0.4 |  |
| PASS | should | `auto:protection:D7:/USB/C_USBSS_TX2_N` | D7.10 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_TX2_N: 7.4 mm of copper from J11.B3 | copper mm 20 | 0.4 |  |
| PASS | should | `auto:protection:D6:/USB/C_USBSS_RX1_N` | D6.1 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_RX1_N: 7.4 mm of copper from J11.B10 | copper mm 20 | 0.4 |  |
| PASS | must | `auto:inductor:L4:5V0_SYS` | L4.2 (L_3u3_9.2A_Vishay-IHLP-3232DZ-01) on 5V0_SYS: nearest capacitor to ground is C81 (C_10u_0603) at 2.2 mm, 5.2 mm of copper | gap mm 6; copper mm 15 | 0.4 |  |
| PASS | should | `auto:protection:D6:/USB/C_USBSS_RX1_P` | D6.2 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_RX1_P: 7.1 mm of copper from J11.B11 | copper mm 20 | 0.3 |  |
| PASS | should | `auto:protection:D12:/Display/DP_HPD_IN` | D12.2 (PESD2USB5UV-TR) on /Display/DP_HPD_IN: 6.6 mm of copper from J2.2 | copper mm 20 | 0.3 |  |
| PASS | should | `auto:protection:D11:/Display/TMDS_CEC_IN` | D11.2 (PESD2USB5UV-TR) on /Display/TMDS_CEC_IN: 6.2 mm of copper from J1.15 | copper mm 20 | 0.3 |  |
| PASS | should | `auto:protection:D5:/USB/C_CC1` | D5.2 (PESD2USB5UV-TR) on /USB/C_CC1: 5.0 mm of copper from J11.A5 | copper mm 20 | 0.2 |  |
| PASS | must | `auto:inductor:L1:3V3_SYS` | L1.2 (L_2u2_8A_Coilcraft-XFL4020) on 3V3_SYS: nearest capacitor to ground is C20 (C_47u_0805) at 1.1 mm, 3.7 mm of copper | gap mm 6; copper mm 15 | 0.2 |  |
| PASS | must | `auto:inductor:L5:Net-(U1-FB)` | L5.2 (L_2u2_1.6A_1210) on Net-(U1-FB): nearest capacitor to ground is C23 (C_10u_0603) at 0.5 mm, 3.6 mm of copper | gap mm 6; copper mm 15 | 0.2 |  |
| PASS | should | `auto:protection:D10:/Display/TMDS_SDA_5V0` | D10.2 (PESD2USB5UV-TR) on /Display/TMDS_SDA_5V0: 4.9 mm of copper from J1.18 | copper mm 20 | 0.2 |  |
| PASS | must | `auto:inductor:L6:Net-(U5-FB)` | L6.2 (L_2u2_1.6A_1210) on Net-(U5-FB): nearest capacitor to ground is C55 (C_10u_0603) at 0.5 mm, 3.5 mm of copper | gap mm 6; copper mm 15 | 0.2 |  |
| PASS | should | `auto:protection:D10:/Display/TMDS_SCL_5V0` | D10.1 (PESD2USB5UV-TR) on /Display/TMDS_SCL_5V0: 4.5 mm of copper from J1.17 | copper mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C34` | C34 (C_47u_0805) on 5V0_SYS: nearest fitted user is IC12.14 at 4.3 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:U2:/Supply/3V3_VIN:8` | U2 (LM62440-Q1) pin 8 on /Supply/3V3_VIN: nearest capacitor C19 (C_10u_1206_50V) at 0.8 mm, 2.2 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | must | `auto:serves:C33` | C33 (C_100n_0402) on 3V3_SYS: nearest fitted user is IC7.8 at 3.5 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:decoupling:IC12:5V0_SYS` | IC12 (74HC00_TSSOP) pin 14 on 5V0_SYS: nearest capacitor C71 (C_100n_0402) at 0.9 mm, 1.4 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U3:5V0_SYS:6` | U3 (SN74LXC1T45DBVR) pin 6 on 5V0_SYS: nearest capacitor C88 (C_100n_0402) at 0.9 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U1:5V0_SYS:1` | U1 (LM3671MF-3.3_SOT) pin 1 on 5V0_SYS: nearest capacitor C16 (C_2u2_0402) at 0.9 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:IC15:5V0_DBG:1` | IC15 (TPS7A0518P_SOT23-5) pin 1 on 5V0_DBG: nearest capacitor C67 (C_2u2_0402) at 0.9 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:U3:1V8_SYS:1` | U3 (SN74LXC1T45DBVR) pin 1 on 1V8_SYS: nearest capacitor C86 (C_100n_0402) at 0.8 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.2 |  |
| PASS | should | `auto:decoupling:IC11:1V8_SYS:5` | IC11 (SN74LV1T125DBVR) pin 5 on 1V8_SYS: nearest capacitor C5 (C_100n_0402) at 0.8 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U4:3V3_SYS:21` | U4 (PCA9547_VQFN) pin 21 on 3V3_SYS: nearest capacitor C9 (C_100n_0402) at 0.8 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C65` | C65 (C_1u_0402) on 1V8_SYS: nearest fitted user is IC4.5 at 2.8 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:IC6:3V3_SYS:1` | IC6 (PCA9517ADP) pin 1 on 3V3_SYS: nearest capacitor C26 (C_100n_0402) at 0.5 mm, 1.7 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:IC3:5V0_SYS` | IC3 (NCP380LSNAJAAT1G) pin 1 on 5V0_SYS: nearest capacitor C32 (C_10u_0402) at 0.7 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:protection:D7:/USB/C_USBSS_RX2_P` | D7.4 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_RX2_P: 2.8 mm of copper from J11.A11 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D7:/USB/C_USBSS_RX2_N` | D7.5 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_RX2_N: 2.8 mm of copper from J11.A10 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D6:/USB/C_USBSS_TX1_N` | D6.6 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_TX1_N: 2.9 mm of copper from J11.A3 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D6:/USB/C_USBSS_TX1_P` | D6.7 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_TX1_P: 2.9 mm of copper from J11.A2 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D8:/USB/OTG_USB_ID` | D8.7 (TPD4E05U06QDQARQ1) on /USB/OTG_USB_ID: 2.7 mm of copper from J5.4 | copper mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C59` | C59 (C_47u_0805) on 5V0_SYS: nearest fitted user is D9.2 at 2.6 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D8:OTG_USB_D_P` | D8.9 (TPD4E05U06QDQARQ1) on OTG_USB_D_P: 2.6 mm of copper from J5.3 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D8:OTG_USB_D_N` | D8.10 (TPD4E05U06QDQARQ1) on OTG_USB_D_N: 2.7 mm of copper from J5.2 | copper mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C84` | C84 (C_1u_0402) on /Supply/VDD_5V_DCDC: nearest fitted user is U6.26 at 2.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C81` | C81 (C_10u_0603) on 5V0_SYS: nearest fitted user is L4.2 at 2.2 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U5:5V0_SYS:1` | U5 (LM3671MF-3.3_SOT) pin 1 on 5V0_SYS: nearest capacitor C18 (C_2u2_0402) at 0.5 mm, 1.3 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:protection:D6:/USB/C_USBSS_TX1_P` | D6.4 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_TX1_P: 2.1 mm of copper from J11.A2 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D6:/USB/C_USBSS_TX1_N` | D6.5 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_TX1_N: 2.1 mm of copper from J11.A3 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D3:/USB/DBG_USB_D_N` | D3.1 (PESD2USB5UV-TR) on /USB/DBG_USB_D_N: 2.2 mm of copper from J9.2 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D3:/USB/DBG_USB_D_P` | D3.2 (PESD2USB5UV-TR) on /USB/DBG_USB_D_P: 2.2 mm of copper from J9.3 | copper mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C3` | C3 (C_4u7_0402) on Net-(D2-C): nearest fitted user is D2.1 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C17` | C17 (C_10u_1206_50V) on /Supply/5V_VIN: nearest fitted user is U6.7 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:IC4:5V0_SYS:1` | IC4 (TPS7A0518P_SOT23-5) pin 1 on 5V0_SYS: nearest capacitor C60 (C_2u2_0402) at 0.5 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:decoupling:U8:5V0_SYS:5` | U8 (74LVC1G07_SOT-753) pin 5 on 5V0_SYS: nearest capacitor C90 (C_100n_0402) at 0.3 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:protection:D7:/USB/C_USBSS_RX2_N` | D7.6 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_RX2_N: 2.0 mm of copper from J11.A10 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D7:/USB/C_USBSS_RX2_P` | D7.7 (TPD4E05U06QDQARQ1) on /USB/C_USBSS_RX2_P: 2.0 mm of copper from J11.A11 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D8:/USB/OTG_USB_ID` | D8.4 (TPD4E05U06QDQARQ1) on /USB/OTG_USB_ID: 2.0 mm of copper from J5.4 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U7:3V3_SYS` | U7 (MAX3051EKA) pin 3 on 3V3_SYS: nearest capacitor C13 (C_100n_0402) at 0.4 mm, 1.1 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | should | `auto:protection:D8:OTG_USB_D_N` | D8.1 (TPD4E05U06QDQARQ1) on OTG_USB_D_N: 1.9 mm of copper from J5.2 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:protection:D8:OTG_USB_D_P` | D8.2 (TPD4E05U06QDQARQ1) on OTG_USB_D_P: 1.8 mm of copper from J5.3 | copper mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:IC5:5V0_DBG:19` | IC5 (FT232R_QFN) pin 19 on 5V0_DBG: nearest capacitor C72 (C_100n_0402) at 0.4 mm, 0.9 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C27` | C27 (C_100n_0402) on HDMI_PWR: nearest fitted user is IC6.5 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C11` | C11 (C_Pol_330u_6.3V_KEMET-T520-B) on VDD_MOD: nearest fitted user is J15.254 at 1.1 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C25` | C25 (C_10u_0805) on 3V3_SYS: nearest fitted user is L1.2 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C2` | C2 (C_4u7_0402) on Net-(D4-C): nearest fitted user is D4.1 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C10` | C10 (C_Pol_330u_6.3V_KEMET-T520-B) on VDD_MOD: nearest fitted user is FB2.2 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C1` | C1 (C_4u7_0402) on Net-(D4-C): nearest fitted user is D4.1 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C4` | C4 (C_4u7_0402) on Net-(D2-C): nearest fitted user is D2.1 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C5` | C5 (C_100n_0402) on 1V8_SYS: nearest fitted user is IC11.5 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C32` | C32 (C_10u_0402) on 5V0_SYS: nearest fitted user is IC3.1 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C9` | C9 (C_100n_0402) on 3V3_SYS: nearest fitted user is U4.21 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C19` | C19 (C_10u_1206_50V) on /Supply/3V3_VIN: nearest fitted user is U2.8 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C66` | C66 (C_1u_0402) on 1V8_DBG: nearest fitted user is IC15.5 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C67` | C67 (C_2u2_0402) on 5V0_DBG: nearest fitted user is IC15.1 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C86` | C86 (C_100n_0402) on 1V8_SYS: nearest fitted user is U3.1 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C88` | C88 (C_100n_0402) on 5V0_SYS: nearest fitted user is U3.6 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C16` | C16 (C_2u2_0402) on 5V0_SYS: nearest fitted user is U1.1 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C71` | C71 (C_100n_0402) on 5V0_SYS: nearest fitted user is IC12.14 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C64` | C64 (C_47u_0805) on 5V0_SYS: nearest fitted user is D9.2 at 0.8 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C46` | C46 (C_100n_0402) on 3V3_SYS: nearest fitted user is J8.12 at 0.7 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C47` | C47 (C_10u_0603) on 3V3_SYS: nearest fitted user is J8.18 at 0.9 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C26` | C26 (C_100n_0402) on 3V3_SYS: nearest fitted user is IC6.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C87` | C87 (C_1u_0402) on /Supply/3V3_VCC: nearest fitted user is U2.2 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C56` | C56 (C_100n_50V_0402) on /Supply/5V_VIN: nearest fitted user is U6.1 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C18` | C18 (C_2u2_0402) on 5V0_SYS: nearest fitted user is U5.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C85` | C85 (C_4u7_0603) on /Supply/VDRV_5V_DCDC: nearest fitted user is U6.16 at 0.6 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C60` | C60 (C_2u2_0402) on 5V0_SYS: nearest fitted user is IC4.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C72` | C72 (C_100n_0402) on 5V0_DBG: nearest fitted user is IC5.19 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C58` | C58 (C_33n_0402) on /Supply/5V_SS: nearest fitted user is U6.19 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C36` | C36 (C_100n_0402) on 3V3_SYS: nearest fitted user is D15.2 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C90` | C90 (C_100n_0402) on 5V0_SYS: nearest fitted user is U8.5 at 0.3 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C13` | C13 (C_100n_0402) on 3V3_SYS: nearest fitted user is U7.3 at 0.4 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C21` | C21 (C_10u_1206_50V) on /Supply/3V3_VIN: nearest fitted user is FB3.2 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C20` | C20 (C_47u_0805) on 3V3_SYS: nearest fitted user is D1.2 at 0.0 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C22` | C22 (C_10u_1206_50V) on /Supply/5V_VIN: nearest fitted user is U6.7 at 0.0 mm | gap mm 20 | 0.0 |  |
| INFO | info | `auto:decoupling:U6:Net-(U6-V_{SNS}):20` | U6 supply pin 20 on Net-(U6-V_{SNS}): no capacitor on this net (the pin is typed as a supply input but the net is not named like a supply: not judged) |  | 0.0 |  |
| INFO | info | `auto:protection:D9:5V0_SYS` | D9.2 (ESD5B5_0ST1G) on 5V0_SYS: a clamp on a supply rail, 48.7 mm in a straight line from J6.49 (not judged; set "rails": "judge" or write a named rule) |  | 0.0 |  |
| INFO | info | `auto:protection:D1:3V3_SYS` | D1.2 (ESD5B5_0ST1G) on 3V3_SYS: a clamp on a supply rail, 5.2 mm in a straight line from J8.2 (not judged; set "rails": "judge" or write a named rule) |  | 0.0 |  |
