# Placement check: scan-controller.kicad_pcb

Rules: `placement-rules.json`. 300 checks: 179 pass, 47 fail, 73 listed for information, 1 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): passed**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| FAIL | later | `R64@PERMIT~U56.4` | R64.1 to U56.4: 89.3 mm apart, 105.5 mm of copper | copper mm 15 | 7.0 | read-back isolation: the long run to the Pico should be on the Pico's side of the resistor (a resistor that isolates a node protects it only up to where it sits, so it goes at the protected end) |
| FAIL | later | `C37-serves-U23.1` | C37 (100nF) to U23.1: 7.1 mm apart, 24.3 mm of copper, loop 31.5 mm | gap mm 2; copper mm 5; loop mm 15 | 4.8 | C37 is the capacitor meant for this pin: isolator U23 logic-side supply (VDD1 is pin 1) (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| FAIL | later | `R65@P2_OK~U51.5` | R65.1 to U51.5: 51.3 mm apart, 70.9 mm of copper | copper mm 15 | 4.7 | read-back isolation: the long run to the Pico should be on the Pico's side of the resistor (a resistor that isolates a node protects it only up to where it sits, so it goes at the protected end) |
| FAIL | later | `A1.39-bypass` | C10 (10uF) to A1.39: 19.9 mm apart, 30.6 mm of copper, loop 56.2 mm | gap mm 5; copper mm 10; loop mm 25 | 4.0 | reservoir on VSYS at the Pico's pin (practice) |
| FAIL | later | `C10-serves-A1.39` | C10 (10uF) to A1.39: 19.9 mm apart, 30.6 mm of copper, loop 56.2 mm | gap mm 5; copper mm 10; loop mm 25 | 4.0 | C10 is the capacitor meant for this pin: reservoir on VSYS at the Pico's pin (practice) |
| FAIL | later | `C38-serves-U23.16` | C38 (100nF) to U23.16: 5.9 mm apart, 19.5 mm of copper, loop 28.3 mm | gap mm 2; copper mm 5; loop mm 15 | 3.9 | C38 is the capacitor meant for this pin: isolator U23 laser-side supply (VDD2 is pin 16) (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| FAIL | later | `C8@BUCK_FB~U1.5` | C8.2 to U1.5: 11.5 mm apart, 22.3 mm of copper | gap mm 3; copper mm 6 | 3.9 | ripple-injection coupling capacitor: it is part of the FB node (LM5164 data sheet, Layout Guidelines) |
| FAIL | later | `D11@GATE_OUT-inline` | D11@GATE_OUT: 11.0 mm of copper from J3.1, on a 11.0 mm stub off the 23.1 mm run to R34@GATE_OUT | from mm 10; stub mm 3 | 3.7 | TVS on the laser gate output between the terminal and the driver (TVS layout notes: at the connector, in line, no stub) |
| FAIL | later | `C61-rc` | C61.2 to U52.7: 5.2 mm apart, 16.2 mm of copper | gap mm 3; copper mm 6 | 2.7 | timing capacitor of U52, REXT/CEXT side (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| FAIL | later | `D22@X_P-inline` | D22@X_P: 7.7 mm of copper from J2.16, on a 7.7 mm stub off the 22.8 mm run to U35.6 | from mm 20; stub mm 3 | 2.6 | TVS on X+ between the DB-25 pin and the driver (TVS layout notes: at the connector, in line, no stub) |
| FAIL | later | `U30-CIN` | C19 (10uF) to U30.3: 12.8 mm apart, 20.6 mm of copper, loop 33.2 mm | gap mm 5; copper mm 10; loop mm 25 | 2.6 | AMS1117 input capacitor: C19, PS1's output capacitor, is the only one on +5V_H, so it serves both (AMS1117 data sheet) |
| FAIL | later | `R16@AUX1_RAW~A1.20` | R16.1 to A1.20: 31.3 mm apart, 37.9 mm of copper | copper mm 15 | 2.5 | series resistor at the driving pin (source termination goes at the driver) |
| FAIL | later | `R17@GATE_FINAL~U57.4` | R17.1 to U57.4: 24.7 mm apart, 32.2 mm of copper | copper mm 15 | 2.1 | keeps the AUX header's stub off GATE_FINAL (a resistor that isolates a node protects it only up to where it sits, so it goes at the protected end) |
| FAIL | later | `C8@BUCK_RR~C7@BUCK_RR` | C8.1 to C7.1: 6.3 mm apart, 11.2 mm of copper | gap mm 3; copper mm 6 | 2.1 | ripple-injection node (R6, C7, C8): high impedance, keep it small (LM5164 data sheet, Layout Guidelines) |
| FAIL | later | `U34.8-bypass` | C27 (100nF) to U34.8: 6.3 mm apart, 10.8 mm of copper, loop 20.1 mm | gap mm 3; copper mm 6; loop mm 15 | 2.1 | RS-422 transceiver U34 supply (VCC is pin 8) (SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)) |
| FAIL | later | `C27-serves-U34.8` | C27 (100nF) to U34.8: 6.3 mm apart, 10.8 mm of copper, loop 20.1 mm | gap mm 3; copper mm 6; loop mm 15 | 2.1 | C27 is the capacitor meant for this pin: RS-422 transceiver U34 supply (VCC is pin 8) (SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)) |
| FAIL | later | `U35.8-bypass` | C28 (100nF) to U35.8: 6.3 mm apart, 10.0 mm of copper, loop 19.3 mm | gap mm 3; copper mm 6; loop mm 15 | 2.1 | RS-422 transceiver U35 supply (VCC is pin 8) (SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)) |
| FAIL | later | `C28-serves-U35.8` | C28 (100nF) to U35.8: 6.3 mm apart, 10.0 mm of copper, loop 19.3 mm | gap mm 3; copper mm 6; loop mm 15 | 2.1 | C28 is the capacitor meant for this pin: RS-422 transceiver U35 supply (VCC is pin 8) (SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)) |
| FAIL | later | `U36.8-bypass` | C29 (100nF) to U36.8: 6.3 mm apart, 9.7 mm of copper, loop 19.0 mm | gap mm 3; copper mm 6; loop mm 15 | 2.1 | RS-422 transceiver U36 supply (VCC is pin 8) (SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)) |
| FAIL | later | `C29-serves-U36.8` | C29 (100nF) to U36.8: 6.3 mm apart, 9.7 mm of copper, loop 19.0 mm | gap mm 3; copper mm 6; loop mm 15 | 2.1 | C29 is the capacitor meant for this pin: RS-422 transceiver U36 supply (VCC is pin 8) (SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)) |
| FAIL | later | `D3@VSYS~A1.39` | D3.1 to A1.39: 20.1 mm apart, 29.3 mm of copper | gap mm 10; copper mm 15 | 2.0 | diode-OR into VSYS at the Pico's pin (Pico 2 data sheet, powering through VSYS) |
| FAIL | later | `U1-CBST-bst` | C6.1 to U1.7: 3.0 mm apart, 11.9 mm of copper | gap mm 3; copper mm 6 | 2.0 | bootstrap capacitor at the BST pin (LM5164 data sheet, Layout Guidelines) |
| FAIL | later | `5V-to-PS1` | L1.2 to PS1.2: 112.9 mm of copper, 174 mohm, 39.7 nH, 4 layer changes, narrowest 0.40 mm | mohm 100; width mm 0.4 | 1.7 | 5 V feed to the head side's DC-DC module |
| FAIL | later | `C60-rc` | C60.2 to U51.7: 5.2 mm apart, 7.8 mm of copper | gap mm 3; copper mm 6 | 1.7 | timing capacitor of U51, REXT/CEXT side (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| FAIL | later | `C62@DW_C~U52.6` | C62.1 to U52.6: 10.3 mm apart, 17.3 mm of copper | gap mm 6; copper mm 12 | 1.7 | second timing capacitor of U52 (in with JP2) (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| FAIL | later | `D21@SYNC_N-inline` | D21@SYNC_N: 5.1 mm of copper from J2.2, on a 5.1 mm stub off the 18.2 mm run to U34.7 | from mm 20; stub mm 3 | 1.7 | TVS on SYNC- between the DB-25 pin and the driver (TVS layout notes: at the connector, in line, no stub) |
| FAIL | later | `U1-CIN` | C3 (2.2uF 100V) to U1.2: 2.9 mm apart, 7.6 mm of copper, loop 16.0 mm | gap mm 3; copper mm 5; loop mm 12 | 1.5 | input capacitor (the ceramic one): the switching current loop VIN -> GND must be as small as possible (LM5164 data sheet, Layout Guidelines) |
| FAIL | later | `D20@CLK_N-inline` | D20@CLK_N: 4.1 mm of copper from J2.1, on a 4.1 mm stub off the 20.1 mm run to U33.7 | from mm 20; stub mm 3 | 1.4 | TVS on CLK- between the DB-25 pin and the driver (TVS layout notes: at the connector, in line, no stub) |
| FAIL | later | `D10@AOUT-inline` | D10@AOUT: 4.1 mm of copper from J3.3, on a 4.1 mm stub off the 21.4 mm run to R29@AOUT | from mm 10; stub mm 3 | 1.4 | TVS on the 0-10 V output between the terminal and the amplifier (TVS layout notes: at the connector, in line, no stub) |
| FAIL | later | `U24-VREF` | C41 (1uF) to U24.2: 6.1 mm apart, 9.7 mm of copper, loop 23.6 mm | gap mm 5; copper mm 10; loop mm 25 | 1.2 | DAC reference input bypass (DAC8551 data sheet) |
| FAIL | later | `C41-serves-U24.2` | C41 (1uF) to U24.2: 6.1 mm apart, 9.7 mm of copper, loop 23.6 mm | gap mm 5; copper mm 10; loop mm 25 | 1.2 | C41 is the capacitor meant for this pin: DAC reference input bypass (DAC8551 data sheet) |
| FAIL | later | `PS2.2-bypass` | C33 (10uF) to PS2.2: 6.1 mm apart, 9.4 mm of copper, loop 18.4 mm | gap mm 5; copper mm 10; loop mm 25 | 1.2 | DC-DC module PS2 input capacitor (B05xxS-1WR3 data sheet) |
| FAIL | later | `C33-serves-PS2.2` | C33 (10uF) to PS2.2: 6.1 mm apart, 9.4 mm of copper, loop 18.4 mm | gap mm 5; copper mm 10; loop mm 25 | 1.2 | C33 is the capacitor meant for this pin: DC-DC module PS2 input capacitor (B05xxS-1WR3 data sheet) |
| FAIL | later | `C7-sense` | C7.2 to C4.1: 12.0 mm apart, 14.7 mm of copper | gap mm 10; copper mm 20 | 1.2 | ripple injection is referred to the output capacitor's voltage (LM5164 data sheet, Layout Guidelines) |
| FAIL | later | `C46-serves-U26.7` | C46 (1uF 25V) to U26.7: 2.1 mm apart, 5.2 mm of copper, loop 17.9 mm | gap mm 3; copper mm 6; loop mm 15 | 1.2 | C46 is the capacitor meant for this pin: amplifier supply bypass (OPA197 data sheet, layout) |
| FAIL | later | `U23.16-bypass` | C47 (100nF) to U23.16: 2.4 mm apart, 3.5 mm of copper, loop 8.7 mm | gap mm 2; copper mm 5; loop mm 15 | 1.2 | isolator U23 laser-side supply (VDD2 is pin 16) (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| FAIL | later | `R3@BUCK_RON~U1.4` | R3.2 to U1.4: 3.5 mm apart, 4.5 mm of copper | gap mm 3; copper mm 5 | 1.2 | RON resistor at its pin: the pin is noise-sensitive (LM5164 data sheet, Layout Guidelines) |
| FAIL | later | `U52.8-bypass` | C67 (100nF) to U52.8: 3.4 mm apart, 3.2 mm of copper, loop 13.2 mm | gap mm 3; copper mm 6; loop mm 15 | 1.1 | supply bypass for U52 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| FAIL | later | `C67-serves-U52.8` | C67 (100nF) to U52.8: 3.4 mm apart, 3.2 mm of copper, loop 13.2 mm | gap mm 3; copper mm 6; loop mm 15 | 1.1 | C67 is the capacitor meant for this pin: supply bypass for U52 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| FAIL | later | `R5@BUCK_EN~U1.3` | R5.1 to U1.3: 5.1 mm apart, 13.0 mm of copper | gap mm 6; copper mm 12 | 1.1 | enable divider (LM5164 data sheet, Layout Guidelines) |
| FAIL | later | `5V-to-PS2` | L1.2 to PS2.2: 63.2 mm of copper, 107 mohm, 24.5 nH, 4 layer changes, narrowest 0.40 mm | mohm 100; width mm 0.4 | 1.1 | 5 V feed to the laser side's DC-DC module |
| FAIL | later | `C44@OPA_FB~U26.2` | C44.2 to U26.2: 3.6 mm apart, 8.5 mm of copper | gap mm 4; copper mm 8 | 1.1 | feedback capacitor at the inverting input (OPA197 data sheet, layout: feedback parts close to the inverting input) |
| FAIL | later | `PS1.2-bypass` | C18 (10uF) to PS1.2: 5.2 mm apart, 7.2 mm of copper, loop 17.3 mm | gap mm 5; copper mm 10; loop mm 25 | 1.1 | DC-DC module PS1 input capacitor (B05xxS-1WR3 data sheet) |
| FAIL | later | `C18-serves-PS1.2` | C18 (10uF) to PS1.2: 5.2 mm apart, 7.2 mm of copper, loop 17.3 mm | gap mm 5; copper mm 10; loop mm 25 | 1.1 | C18 is the capacitor meant for this pin: DC-DC module PS1 input capacitor (B05xxS-1WR3 data sheet) |
| FAIL | later | `auto:serves:C30` | C30 (100nF) on +3V3_H: placed 1.3 mm from U37.2, which is not fitted; the nearest fitted user is U36.3 at 5.2 mm | mm to the nearest fitted user 5 | 1.1 |  |
| FAIL | later | `PS1.4-bypass` | C19 (10uF) to PS1.4: 5.1 mm apart, 6.9 mm of copper, loop 16.3 mm | gap mm 5; copper mm 10; loop mm 25 | 1.0 | DC-DC module PS1 output capacitor (B05xxS-1WR3 data sheet) |
| FAIL | later | `C19-serves-PS1.4` | C19 (10uF) to PS1.4: 5.1 mm apart, 6.9 mm of copper, loop 16.3 mm | gap mm 5; copper mm 10; loop mm 25 | 1.0 | C19 is the capacitor meant for this pin: DC-DC module PS1 output capacitor (B05xxS-1WR3 data sheet) |
| PASS | later | `U1-thermal-vias` | U1.9: 4 vias in the pad | vias 4 | 1.0 | exposed pad to the ground plane through thermal vias (LM5164 data sheet, Layout Guidelines) |
| PASS | later | `C14-rc` | C14.2 to U10.7: 2.9 mm apart, 5.3 mm of copper | gap mm 3; copper mm 6 | 1.0 | timing capacitor of U10, REXT/CEXT side (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| PASS | later | `C40-serves-U24.1` | C40 (1uF) to U24.1: 2.0 mm apart, 4.2 mm of copper, loop 14.2 mm | gap mm 3; copper mm 6; loop mm 15 | 0.9 | C40 is the capacitor meant for this pin: DAC supply bypass (DAC8551 data sheet) |
| PASS | later | `U26-V+` | C45 (100nF) to U26.7: 1.3 mm apart, 2.7 mm of copper, loop 13.8 mm | gap mm 3; copper mm 6; loop mm 15 | 0.9 | amplifier supply bypass (OPA197 data sheet, layout) |
| PASS | later | `C45-serves-U26.7` | C45 (100nF) to U26.7: 1.3 mm apart, 2.7 mm of copper, loop 13.8 mm | gap mm 3; copper mm 6; loop mm 15 | 0.9 | C45 is the capacitor meant for this pin: amplifier supply bypass (OPA197 data sheet, layout) |
| PASS | later | `U54.5-bypass` | C69 (100nF) to U54.5: 1.4 mm apart, 2.5 mm of copper, loop 13.7 mm | gap mm 3; copper mm 6; loop mm 15 | 0.9 | supply bypass for U54 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C69-serves-U54.5` | C69 (100nF) to U54.5: 1.4 mm apart, 2.5 mm of copper, loop 13.7 mm | gap mm 3; copper mm 6; loop mm 15 | 0.9 | C69 is the capacitor meant for this pin: supply bypass for U54 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `U11.5-bypass` | C17 (100nF) to U11.5: 1.5 mm apart, 2.2 mm of copper, loop 13.5 mm | gap mm 3; copper mm 6; loop mm 15 | 0.9 | supply bypass for U11 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C17-serves-U11.5` | C17 (100nF) to U11.5: 1.5 mm apart, 2.2 mm of copper, loop 13.5 mm | gap mm 3; copper mm 6; loop mm 15 | 0.9 | C17 is the capacitor meant for this pin: supply bypass for U11 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `R4@BUCK_EN~U1.3` | R4.2 to U1.3: 5.3 mm apart, 10.6 mm of copper | gap mm 6; copper mm 12 | 0.9 | enable divider (LM5164 data sheet, Layout Guidelines) |
| PASS | later | `U53.8-bypass` | C68 (100nF) to U53.8: 1.4 mm apart, 2.4 mm of copper, loop 13.0 mm | gap mm 3; copper mm 6; loop mm 15 | 0.9 | supply bypass for U53 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C68-serves-U53.8` | C68 (100nF) to U53.8: 1.4 mm apart, 2.4 mm of copper, loop 13.0 mm | gap mm 3; copper mm 6; loop mm 15 | 0.9 | C68 is the capacitor meant for this pin: supply bypass for U53 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `U32.1-bypass` | C24 (100nF) to U32.1: 1.7 mm apart, 1.8 mm of copper, loop 11.2 mm | gap mm 2; copper mm 5; loop mm 15 | 0.9 | isolator U32 logic-side supply (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| PASS | later | `C24-serves-U32.1` | C24 (100nF) to U32.1: 1.7 mm apart, 1.8 mm of copper, loop 11.2 mm | gap mm 2; copper mm 5; loop mm 15 | 0.9 | C24 is the capacitor meant for this pin: isolator U32 logic-side supply (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| PASS | later | `U32.8-bypass` | C25 (100nF) to U32.8: 1.7 mm apart, 2.7 mm of copper, loop 12.1 mm | gap mm 2; copper mm 5; loop mm 15 | 0.9 | isolator U32 head-side supply (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| PASS | later | `C25-serves-U32.8` | C25 (100nF) to U32.8: 1.7 mm apart, 2.7 mm of copper, loop 12.1 mm | gap mm 2; copper mm 5; loop mm 15 | 0.9 | C25 is the capacitor meant for this pin: isolator U32 head-side supply (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| PASS | later | `R61@DW_RC~U52.7` | R61.2 to U52.7: 1.4 mm apart, 5.1 mm of copper | gap mm 3; copper mm 6 | 0.8 | timing resistor of U52 on its REXT/CEXT pin (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| PASS | later | `C52-rc` | C52.2 to U12.7: 2.5 mm apart, 4.5 mm of copper | gap mm 3; copper mm 6 | 0.8 | timing capacitor of U12, REXT/CEXT side (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| PASS | later | `C49-serves-U27.1` | C49 (1uF 25V) to U27.1: 1.5 mm apart, 2.8 mm of copper, loop 9.9 mm | gap mm 3; copper mm 5; loop mm 12 | 0.8 | C49 is the capacitor meant for this pin: gate driver bypass: it supplies the output edge's current (UCC27517 data sheet, layout) |
| PASS | later | `U23.1-bypass` | C81 (100nF) to U23.1: 1.6 mm apart, 2.9 mm of copper, loop 8.1 mm | gap mm 2; copper mm 5; loop mm 15 | 0.8 | isolator U23 logic-side supply (VDD1 is pin 1) (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| PASS | later | `R6@BUCK_SW~U1.8` | R6.1 to U1.8: 4.0 mm apart, 4.4 mm of copper | gap mm 5; copper mm 8 | 0.8 | ripple-injection resistor taps the switch node (LM5164 data sheet, Layout Guidelines) |
| PASS | later | `U31.16-bypass` | C23 (100nF) to U31.16: 1.6 mm apart, 2.4 mm of copper, loop 9.1 mm | gap mm 2; copper mm 5; loop mm 15 | 0.8 | isolator U31 head-side supply (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| PASS | later | `C23-serves-U31.16` | C23 (100nF) to U31.16: 1.6 mm apart, 2.4 mm of copper, loop 9.1 mm | gap mm 2; copper mm 5; loop mm 15 | 0.8 | C23 is the capacitor meant for this pin: isolator U31 head-side supply (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| PASS | should | `R1-sense` | R1.1 to C4.1: 7.0 mm apart, 19.7 mm of copper | gap mm 15; copper mm 25 | 0.8 | feedback senses the output at its capacitor (LM5164 data sheet, Layout Guidelines) |
| PASS | later | `C43@OPA_IN~U26.3` | C43.1 to U26.3: 3.1 mm apart, 6.3 mm of copper | gap mm 4; copper mm 8 | 0.8 | filter capacitor at the amplifier's input (OPA197 data sheet, layout) |
| PASS | later | `C64@BTN_RC~U53.3` | C64.1 to U53.3: 27.0 mm apart, 31.3 mm of copper | copper mm 40 | 0.8 | debounce capacitor: also what keeps noise on the panel-button wire off the latch clock (practice) |
| PASS | later | `U33.8-bypass` | C26 (100nF) to U33.8: 1.7 mm apart, 2.4 mm of copper, loop 11.7 mm | gap mm 3; copper mm 6; loop mm 15 | 0.8 | RS-422 transceiver U33 supply (VCC is pin 8) (SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)) |
| PASS | later | `C26-serves-U33.8` | C26 (100nF) to U33.8: 1.7 mm apart, 2.4 mm of copper, loop 11.7 mm | gap mm 3; copper mm 6; loop mm 15 | 0.8 | C26 is the capacitor meant for this pin: RS-422 transceiver U33 supply (VCC is pin 8) (SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)) |
| PASS | later | `R27@OPA_FB~U26.2` | R27.2 to U26.2: 3.0 mm apart, 6.3 mm of copper | gap mm 4; copper mm 8 | 0.8 | feedback resistor at the inverting input (OPA197 data sheet, layout: feedback parts close to the inverting input) |
| PASS | later | `R28@OPA_FB~U26.2` | R28.1 to U26.2: 3.1 mm apart, 4.4 mm of copper | gap mm 4; copper mm 8 | 0.8 | gain resistor at the inverting input (OPA197 data sheet, layout: feedback parts close to the inverting input) |
| PASS | later | `C64-J9` | C64.1 to J9.1: 7.6 mm apart, 5.9 mm of copper | gap mm 10 | 0.8 | debounce capacitor at the panel-button header, where the wire's noise comes in (practice) |
| PASS | later | `R2@BUCK_FB~U1.5` | R2.1 to U1.5: 2.1 mm apart, 4.5 mm of copper | gap mm 3; copper mm 6 | 0.8 | feedback divider at the FB pin (LM5164 data sheet, Layout Guidelines) |
| PASS | later | `U57.5-bypass` | C72 (100nF) to U57.5: 1.4 mm apart, 2.2 mm of copper, loop 11.3 mm | gap mm 3; copper mm 6; loop mm 15 | 0.8 | supply bypass for U57 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C72-serves-U57.5` | C72 (100nF) to U57.5: 1.4 mm apart, 2.2 mm of copper, loop 11.3 mm | gap mm 3; copper mm 6; loop mm 15 | 0.8 | C72 is the capacitor meant for this pin: supply bypass for U57 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `U31.1-bypass` | C22 (100nF) to U31.1: 1.5 mm apart, 2.2 mm of copper, loop 8.8 mm | gap mm 2; copper mm 5; loop mm 15 | 0.7 | isolator U31 logic-side supply (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| PASS | later | `C22-serves-U31.1` | C22 (100nF) to U31.1: 1.5 mm apart, 2.2 mm of copper, loop 8.8 mm | gap mm 2; copper mm 5; loop mm 15 | 0.7 | C22 is the capacitor meant for this pin: isolator U31 logic-side supply (CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin) |
| PASS | later | `U27-VDD` | C50 (100nF) to U27.1: 1.5 mm apart, 2.9 mm of copper, loop 8.9 mm | gap mm 3; copper mm 5; loop mm 12 | 0.7 | gate driver bypass: it supplies the output edge's current (UCC27517 data sheet, layout) |
| PASS | later | `C50-serves-U27.1` | C50 (100nF) to U27.1: 1.5 mm apart, 2.9 mm of copper, loop 8.9 mm | gap mm 3; copper mm 5; loop mm 12 | 0.7 | C50 is the capacitor meant for this pin: gate driver bypass: it supplies the output edge's current (UCC27517 data sheet, layout) |
| PASS | later | `C2@+24V~D2@+24V` | C2.1 to D2.1: 2.0 mm apart, 6.9 mm of copper | gap mm 5; copper mm 10 | 0.7 | 2.2 uF at the entry: damps the cable's hot-plug ring together with C1 (practice) |
| PASS | later | `U38.8-bypass` | C31 (100nF) to U38.8: 1.3 mm apart, 2.8 mm of copper, loop 10.3 mm | gap mm 3; copper mm 6; loop mm 15 | 0.7 | RS-422 transceiver U38 supply (VCC is pin 8) (SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)) |
| PASS | later | `C31-serves-U38.8` | C31 (100nF) to U38.8: 1.3 mm apart, 2.8 mm of copper, loop 10.3 mm | gap mm 3; copper mm 6; loop mm 15 | 0.7 | C31 is the capacitor meant for this pin: RS-422 transceiver U38 supply (VCC is pin 8) (SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)) |
| PASS | should | `U1-COUT-C5` | C5.1 to L1.2: 3.4 mm apart, 6.1 mm of copper | gap mm 5; copper mm 10 | 0.7 | output capacitor: closes the output current loop at the inductor (LM5164 data sheet, Layout Guidelines) |
| PASS | later | `D25@ST_P-inline` | D25@ST_P: 13.7 mm of copper from J2.19, on a 0.9 mm stub off the 28.4 mm run to U38.6 | from mm 20; stub mm 3 | 0.7 | TVS on STATUS+ between the DB-25 pin and the receiver (TVS layout notes: at the connector, in line, no stub) |
| PASS | should | `auto:protection:D25:ST_P` | D25.2 (SM712) on ST_P: 13.7 mm of copper from J2.19 | copper mm 20 | 0.7 |  |
| PASS | later | `U56.5-bypass` | C71 (100nF) to U56.5: 1.4 mm apart, 2.2 mm of copper, loop 10.1 mm | gap mm 3; copper mm 6; loop mm 15 | 0.7 | supply bypass for U56 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C71-serves-U56.5` | C71 (100nF) to U56.5: 1.4 mm apart, 2.2 mm of copper, loop 10.1 mm | gap mm 3; copper mm 6; loop mm 15 | 0.7 | C71 is the capacitor meant for this pin: supply bypass for U56 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `U13.5-bypass` | C54 (100nF) to U13.5: 1.5 mm apart, 2.2 mm of copper, loop 9.4 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | supply bypass for U13 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C54-serves-U13.5` | C54 (100nF) to U13.5: 1.5 mm apart, 2.2 mm of copper, loop 9.4 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | C54 is the capacitor meant for this pin: supply bypass for U13 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `U50.5-bypass` | C65 (100nF) to U50.5: 1.5 mm apart, 2.2 mm of copper, loop 9.4 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | supply bypass for U50 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C65-serves-U50.5` | C65 (100nF) to U50.5: 1.5 mm apart, 2.2 mm of copper, loop 9.4 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | C65 is the capacitor meant for this pin: supply bypass for U50 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C14-c` | C14.1 to U10.6: 1.9 mm apart, 2.6 mm of copper | gap mm 3; copper mm 6 | 0.6 | timing capacitor of U10, CEXT side (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| PASS | later | `C52-c` | C52.1 to U12.6: 1.8 mm apart, 3.0 mm of copper | gap mm 3; copper mm 6 | 0.6 | timing capacitor of U12, CEXT side (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| PASS | later | `R26@OPA_IN~U26.3` | R26.2 to U26.3: 3.1 mm apart, 6.2 mm of copper | gap mm 5; copper mm 10 | 0.6 | output filter resistor into the amplifier's input (OPA197 data sheet, layout) |
| PASS | later | `R20-B` | R20.2 to U38.7: 3.1 mm apart, 4.9 mm of copper | gap mm 5; copper mm 8 | 0.6 | termination at the receiver's pins, the end of the line (RS-485 layout notes) |
| PASS | later | `U1-CBST-sw` | C6.2 to U1.8: 1.8 mm apart, 2.3 mm of copper | gap mm 3; copper mm 6 | 0.6 | bootstrap capacitor at the SW pin (LM5164 data sheet, Layout Guidelines) |
| PASS | should | `U1-COUT-return` | C4 (22uF) to L1.2: 0.9 mm apart, 3.9 mm of copper, loop 17.7 mm | loop mm 30 | 0.6 | output loop: inductor -> capacitor -> back to the converter's GND pin (any capacitor of 10 uF or more) (LM5164 data sheet, Layout Guidelines) |
| PASS | later | `U55.5-bypass` | C70 (100nF) to U55.5: 1.4 mm apart, 2.3 mm of copper, loop 8.9 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | supply bypass for U55 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C70-serves-U55.5` | C70 (100nF) to U55.5: 1.4 mm apart, 2.3 mm of copper, loop 8.9 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | C70 is the capacitor meant for this pin: supply bypass for U55 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C60-c` | C60.1 to U51.6: 1.8 mm apart, 2.8 mm of copper | gap mm 3; copper mm 6 | 0.6 | timing capacitor of U51, CEXT side (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| PASS | later | `C61-c` | C61.1 to U52.6: 1.8 mm apart, 2.6 mm of copper | gap mm 3; copper mm 6 | 0.6 | timing capacitor of U52, CEXT side (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| PASS | later | `D25@ST_N-inline` | D25@ST_N: 11.7 mm of copper from J2.6, on a 0.0 mm stub off the 22.4 mm run to U38.7 | from mm 20; stub mm 3 | 0.6 | TVS on STATUS- between the DB-25 pin and the receiver (TVS layout notes: at the connector, in line, no stub) |
| PASS | later | `D43@FL3~U43.1` | D43.1 to U43.1: 3.5 mm apart, 5.7 mm of copper | gap mm 6; copper mm 10 | 0.6 | input 3 LED, in series with the optocoupler (practice) |
| PASS | should | `auto:protection:D25:ST_N` | D25.1 (SM712) on ST_N: 11.7 mm of copper from J2.6 | copper mm 20 | 0.6 |  |
| PASS | later | `R1@BUCK_FB~U1.5` | R1.2 to U1.5: 1.7 mm apart, 2.4 mm of copper | gap mm 3; copper mm 6 | 0.6 | feedback divider at the FB pin: FB is the converter's most sensitive node (LM5164 data sheet, Layout Guidelines) |
| PASS | later | `U10.8-bypass` | C16 (100nF) to U10.8: 1.3 mm apart, 1.6 mm of copper, loop 8.8 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | supply bypass for U10 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C16-serves-U10.8` | C16 (100nF) to U10.8: 1.3 mm apart, 1.6 mm of copper, loop 8.8 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | C16 is the capacitor meant for this pin: supply bypass for U10 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `U12.8-bypass` | C53 (100nF) to U12.8: 1.3 mm apart, 1.7 mm of copper, loop 8.8 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | supply bypass for U12 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C53-serves-U12.8` | C53 (100nF) to U12.8: 1.3 mm apart, 1.7 mm of copper, loop 8.8 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | C53 is the capacitor meant for this pin: supply bypass for U12 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `L1@BUCK_SW~U1.8` | L1.1 to U1.8: 1.4 mm apart, 3.4 mm of copper | gap mm 3; copper mm 6 | 0.6 | inductor at the SW pin: the switch node must be short and small (LM5164 data sheet, Layout Guidelines) |
| PASS | later | `U51.8-bypass` | C66 (100nF) to U51.8: 1.3 mm apart, 1.6 mm of copper, loop 8.4 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | supply bypass for U51 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `C66-serves-U51.8` | C66 (100nF) to U51.8: 1.3 mm apart, 1.6 mm of copper, loop 8.4 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | C66 is the capacitor meant for this pin: supply bypass for U51 (74LVC1G data sheets: 0.1 uF at VCC, as close as possible) |
| PASS | later | `PS2.4-bypass` | C34 (10uF 25V) to PS2.4: 2.7 mm apart, 4.2 mm of copper, loop 13.2 mm | gap mm 5; copper mm 10; loop mm 25 | 0.6 | DC-DC module PS2 output capacitor (B05xxS-1WR3 data sheet) |
| PASS | later | `C34-serves-PS2.4` | C34 (10uF 25V) to PS2.4: 2.7 mm apart, 4.2 mm of copper, loop 13.2 mm | gap mm 5; copper mm 10; loop mm 25 | 0.6 | C34 is the capacitor meant for this pin: DC-DC module PS2 output capacitor (B05xxS-1WR3 data sheet) |
| PASS | later | `U25.1-bypass` | C42 (100nF) to U25.1: 1.5 mm apart, 2.1 mm of copper, loop 8.3 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | reference input bypass (REF3025 data sheet) |
| PASS | later | `C42-serves-U25.1` | C42 (100nF) to U25.1: 1.5 mm apart, 2.1 mm of copper, loop 8.3 mm | gap mm 3; copper mm 6; loop mm 15 | 0.6 | C42 is the capacitor meant for this pin: reference input bypass (REF3025 data sheet) |
| PASS | later | `U21.8-bypass` | C48 (100nF) to U21.8: 1.3 mm apart, 2.7 mm of copper, loop 10.9 mm | gap mm 5; copper mm 10; loop mm 20 | 0.6 | arm optocoupler bypass between pins 8 and 5 (6N137 data sheet: 0.1 uF between pins 8 and 5) |
| PASS | later | `C48-serves-U21.8` | C48 (100nF) to U21.8: 1.3 mm apart, 2.7 mm of copper, loop 10.9 mm | gap mm 5; copper mm 10; loop mm 20 | 0.6 | C48 is the capacitor meant for this pin: arm optocoupler bypass between pins 8 and 5 (6N137 data sheet: 0.1 uF between pins 8 and 5) |
| PASS | should | `auto:protection:D11:GATE_OUT` | D11.1 (SMAJ15A) on GATE_OUT: 11.0 mm of copper from J3.1 | copper mm 20 | 0.6 |  |
| PASS | later | `D20@CLK_P-inline` | D20@CLK_P: 10.7 mm of copper from J2.14, on a 1.4 mm stub off the 23.0 mm run to U33.6 | from mm 20; stub mm 3 | 0.5 | TVS on CLK+ between the DB-25 pin and the driver (TVS layout notes: at the connector, in line, no stub) |
| PASS | later | `D23@Y_P-inline` | D23@Y_P: 9.8 mm of copper from J2.17, on a 1.6 mm stub off the 20.5 mm run to U36.6 | from mm 20; stub mm 3 | 0.5 | TVS on Y+ between the DB-25 pin and the driver (TVS layout notes: at the connector, in line, no stub) |
| PASS | later | `C81-serves-U20.3` | C81 (100nF) to U20.3: 2.7 mm apart, 5.0 mm of copper, loop 8.8 mm | gap mm 5; copper mm 10; loop mm 20 | 0.5 | C81 is the capacitor meant for this pin: gate isolator's input-side bypass between pins 2-3 (VCCI) and pin 4 (GND) (UCC5304 data sheet (SLUSDV5B), layout: bypass capacitors close to the supply pins) |
| PASS | should | `auto:protection:D20:CLK_P` | D20.2 (SM712) on CLK_P: 10.7 mm of copper from J2.14 | copper mm 20 | 0.5 |  |
| PASS | later | `D42@FL2~U42.1` | D42.1 to U42.1: 3.1 mm apart, 5.3 mm of copper | gap mm 6; copper mm 10 | 0.5 | input 2 LED, in series with the optocoupler (practice) |
| PASS | later | `U24-VDD` | C39 (100nF) to U24.1: 1.5 mm apart, 2.2 mm of copper, loop 6.7 mm | gap mm 3; copper mm 6; loop mm 15 | 0.5 | DAC supply bypass (DAC8551 data sheet) |
| PASS | later | `C39-serves-U24.1` | C39 (100nF) to U24.1: 1.5 mm apart, 2.2 mm of copper, loop 6.7 mm | gap mm 3; copper mm 6; loop mm 15 | 0.5 | C39 is the capacitor meant for this pin: DAC supply bypass (DAC8551 data sheet) |
| PASS | later | `R29@OPA_OUT~U26.6` | R29.1 to U26.6: 1.4 mm apart, 3.1 mm of copper | gap mm 4; copper mm 6 | 0.5 | isolation resistor at the amplifier's output, before the cable's capacitance (OPA197 data sheet) |
| PASS | later | `U20.8-bypass` | C82 (100nF) to U20.8: 1.5 mm apart, 2.5 mm of copper, loop 10.1 mm | gap mm 5; copper mm 10; loop mm 20 | 0.5 | gate isolator's output-side bypass between pin 8 (VDD) and pin 5 (VSS) (UCC5304 data sheet (SLUSDV5B), layout: bypass capacitors close to the supply pins) |
| PASS | later | `C82-serves-U20.8` | C82 (100nF) to U20.8: 1.5 mm apart, 2.5 mm of copper, loop 10.1 mm | gap mm 5; copper mm 10; loop mm 20 | 0.5 | C82 is the capacitor meant for this pin: gate isolator's output-side bypass between pin 8 (VDD) and pin 5 (VSS) (UCC5304 data sheet (SLUSDV5B), layout: bypass capacitors close to the supply pins) |
| PASS | should | `auto:protection:D23:Y_P` | D23.2 (SM712) on Y_P: 9.8 mm of copper from J2.17 | copper mm 20 | 0.5 |  |
| PASS | later | `R10@WDS_RC~U10.7` | R10.2 to U10.7: 1.4 mm apart, 2.4 mm of copper | gap mm 3; copper mm 6 | 0.5 | timing resistor of U10 on its REXT/CEXT pin (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| PASS | later | `R38@WDH_RC~U12.7` | R38.2 to U12.7: 1.4 mm apart, 2.4 mm of copper | gap mm 3; copper mm 6 | 0.5 | timing resistor of U12 on its REXT/CEXT pin (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| PASS | later | `R60@HBP_RC~U51.7` | R60.2 to U51.7: 1.4 mm apart, 2.4 mm of copper | gap mm 3; copper mm 6 | 0.5 | timing resistor of U51 on its REXT/CEXT pin (74LVC1G123 data sheet: timing capacitor and resistor at the pins) |
| PASS | later | `D21@SYNC_P-inline` | D21@SYNC_P: 8.6 mm of copper from J2.15, on a 1.4 mm stub off the 21.3 mm run to U34.6 | from mm 20; stub mm 3 | 0.5 | TVS on SYNC+ between the DB-25 pin and the driver (TVS layout notes: at the connector, in line, no stub) |
| PASS | later | `C47-serves-U23.16` | C47 (100nF) to U23.16: 2.4 mm apart, 3.5 mm of copper, loop 8.7 mm | gap mm 5; copper mm 10; loop mm 20 | 0.5 | C47 is the capacitor on the feed of this pin: the SPI isolator's laser-side supply (pin 16, return pin 15) (the board: C47 has stood on U23 pin 16's feed since rev A) |
| PASS | later | `C63@FAULT_F~U53.6` | C63.1 to U53.6: 1.8 mm apart, 3.0 mm of copper | gap mm 4; copper mm 8 | 0.5 | 1 us filter capacitor at the Schmitt input it filters (practice) |
| PASS | later | `U30-COUT` | C20 (22uF) to U30.2: 1.2 mm apart, 2.5 mm of copper, loop 11.6 mm | gap mm 5; copper mm 10; loop mm 25 | 0.5 | AMS1117 output capacitor (needed for stability) (AMS1117 data sheet) |
| PASS | later | `C20-serves-U30.2` | C20 (22uF) to U30.2: 1.2 mm apart, 2.5 mm of copper, loop 11.6 mm | gap mm 5; copper mm 10; loop mm 25 | 0.5 | C20 is the capacitor meant for this pin: AMS1117 output capacitor (needed for stability) (AMS1117 data sheet) |
| PASS | later | `R6@BUCK_RR~C7@BUCK_RR` | R6.2 to C7.1: 1.3 mm apart, 2.2 mm of copper | gap mm 3; copper mm 6 | 0.4 | ripple-injection node (R6, C7, C8) (LM5164 data sheet, Layout Guidelines) |
| PASS | should | `auto:protection:D21:SYNC_P` | D21.2 (SM712) on SYNC_P: 8.6 mm of copper from J2.15 | copper mm 20 | 0.4 |  |
| PASS | later | `D22@X_N-inline` | D22@X_N: 8.0 mm of copper from J2.3, on a 0.7 mm stub off the 22.2 mm run to U35.7 | from mm 20; stub mm 3 | 0.4 | TVS on X- between the DB-25 pin and the driver (TVS layout notes: at the connector, in line, no stub) |
| PASS | should | `auto:protection:D22:X_N` | D22.1 (SM712) on X_N: 8.0 mm of copper from J2.3 | copper mm 20 | 0.4 |  |
| PASS | should | `U1-COUT-C4` | C4.1 to L1.2: 0.9 mm apart, 3.9 mm of copper | gap mm 5; copper mm 10 | 0.4 | output capacitor: closes the output current loop at the inductor (LM5164 data sheet, Layout Guidelines) |
| PASS | later | `D23@Y_N-inline` | D23@Y_N: 7.8 mm of copper from J2.4, on a 0.0 mm stub off the 22.0 mm run to U36.7 | from mm 20; stub mm 3 | 0.4 | TVS on Y- between the DB-25 pin and the driver (TVS layout notes: at the connector, in line, no stub) |
| PASS | should | `auto:protection:D23:Y_N` | D23.1 (SM712) on Y_N: 7.8 mm of copper from J2.4 | copper mm 20 | 0.4 |  |
| PASS | should | `auto:protection:D22:X_P` | D22.2 (SM712) on X_P: 7.7 mm of copper from J2.16 | copper mm 20 | 0.4 |  |
| PASS | later | `R41@FIN1~J4.1` | R41.1 to J4.1: 1.4 mm apart, 3.8 mm of copper | copper mm 10 | 0.4 | series resistor at the terminal: the run to the optocoupler carries limited current (practice) |
| PASS | later | `R42@FIN2~J4.2` | R42.1 to J4.2: 1.4 mm apart, 3.8 mm of copper | copper mm 10 | 0.4 | series resistor at the terminal: the run to the optocoupler carries limited current (practice) |
| PASS | later | `R43@FIN3~J4.3` | R43.1 to J4.3: 1.4 mm apart, 3.8 mm of copper | copper mm 10 | 0.4 | series resistor at the terminal: the run to the optocoupler carries limited current (practice) |
| PASS | later | `R44@FIN4~J4.4` | R44.1 to J4.4: 1.4 mm apart, 3.8 mm of copper | copper mm 10 | 0.4 | series resistor at the terminal: the run to the optocoupler carries limited current (practice) |
| PASS | later | `D54@FL4~U44.1` | D54.1 to U44.1: 1.7 mm apart, 3.8 mm of copper | gap mm 6; copper mm 10 | 0.4 | reverse-protection diode across the optocoupler LED (practice) |
| PASS | later | `C15-U10` | C15.1 to U10.3: 1.8 mm apart, 6.4 mm of copper | gap mm 5; copper mm 25 | 0.4 | power-on clear capacitor, shared by U10, U12 and U51 (practice) |
| PASS | later | `R34@GATE_DRV_L~U27.5` | R34.1 to U27.5: 1.5 mm apart, 1.9 mm of copper | gap mm 4; copper mm 6 | 0.4 | series resistor at the driver's output (source termination goes at the driver) |
| PASS | later | `D2@+24V~D1@+24V` | D2.1 to D1.1: 1.1 mm apart, 3.6 mm of copper | gap mm 5; copper mm 10 | 0.4 | TVS clamps at the entry, before the 52 mm run to the buck (TVS as close as possible to the entry point (see DATASHEETS.md, entry)) |
| PASS | later | `U22.1-bypass` | C36 (10uF) to U22.1: 1.2 mm apart, 2.0 mm of copper, loop 8.5 mm | gap mm 5; copper mm 10; loop mm 25 | 0.3 | 78L05 output capacitor (78L05 data sheet) |
| PASS | later | `C36-serves-U22.1` | C36 (10uF) to U22.1: 1.2 mm apart, 2.0 mm of copper, loop 8.5 mm | gap mm 5; copper mm 10; loop mm 25 | 0.3 | C36 is the capacitor meant for this pin: 78L05 output capacitor (78L05 data sheet) |
| PASS | later | `R20-A` | R20.1 to U38.6: 1.3 mm apart, 2.7 mm of copper | gap mm 5; copper mm 8 | 0.3 | termination at the receiver's pins, the end of the line (RS-485 layout notes) |
| PASS | later | `U22.3-bypass` | C35 (1uF) to U22.3: 1.2 mm apart, 1.5 mm of copper, loop 8.0 mm | gap mm 5; copper mm 10; loop mm 25 | 0.3 | 78L05 input capacitor (78L05 data sheet) |
| PASS | later | `C35-serves-U22.3` | C35 (1uF) to U22.3: 1.2 mm apart, 1.5 mm of copper, loop 8.0 mm | gap mm 5; copper mm 10; loop mm 25 | 0.3 | C35 is the capacitor meant for this pin: 78L05 input capacitor (78L05 data sheet) |
| PASS | later | `C41-U25` | C41.1 to U25.2: 1.5 mm apart, 2.3 mm of copper | gap mm 5; copper mm 10 | 0.3 | reference output capacitor (REF3025 data sheet) |
| PASS | should | `auto:serves:C33` | C33 (10uF) on +5V: nearest fitted user is PS2.2 at 6.1 mm | gap mm 20 | 0.3 |  |
| PASS | should | `auto:decoupling:U25:VREF_2V5` | U25 (REF3025) pin 2 on VREF_2V5: nearest capacitor C41 (1uF) at 1.5 mm, 2.3 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | later | `D41@FL1~U41.1` | D41.1 to U41.1: 1.3 mm apart, 2.8 mm of copper | gap mm 6; copper mm 10 | 0.3 | input 1 LED, in series with the optocoupler (practice) |
| PASS | later | `F1@+24V_IN~J1.1` | F1.1 to J1.1: 1.7 mm apart, 4.1 mm of copper | copper mm 15 | 0.3 | fuse first: everything after it is protected (practice) |
| PASS | should | `auto:serves:C18` | C18 (10uF) on +5V: nearest fitted user is PS1.2 at 5.2 mm | gap mm 20 | 0.3 |  |
| PASS | should | `auto:inductor:L1:+5V` | L1.2 (33uH) on +5V: nearest capacitor to ground is C4 (22uF) at 0.9 mm, 3.9 mm of copper | gap mm 6; copper mm 15 | 0.3 |  |
| PASS | should | `auto:serves:C19` | C19 (10uF) on +5V_H: nearest fitted user is PS1.4 at 5.1 mm | gap mm 20 | 0.2 |  |
| PASS | should | `auto:protection:D21:SYNC_N` | D21.1 (SM712) on SYNC_N: 5.1 mm of copper from J2.2 | copper mm 20 | 0.2 |  |
| PASS | later | `D53@FA3~D43@FA3` | D53.1 to D43.2: 1.0 mm apart, 2.2 mm of copper | gap mm 6; copper mm 10 | 0.2 | reverse-protection diode across input 3's LEDs (practice) |
| PASS | later | `D51@FA1~D41@FA1` | D51.1 to D41.2: 1.2 mm apart, 1.9 mm of copper | gap mm 6; copper mm 10 | 0.2 | reverse-protection diode across input 1's LEDs (practice) |
| PASS | later | `D52@FA2~D42@FA2` | D52.1 to D42.2: 1.2 mm apart, 1.8 mm of copper | gap mm 6; copper mm 10 | 0.2 | reverse-protection diode across input 2's LEDs (practice) |
| PASS | should | `auto:protection:D20:CLK_N` | D20.1 (SM712) on CLK_N: 4.1 mm of copper from J2.1 | copper mm 20 | 0.2 |  |
| PASS | should | `auto:protection:D10:AOUT` | D10.1 (SMAJ12A) on AOUT: 4.1 mm of copper from J3.3 | copper mm 20 | 0.2 |  |
| PASS | later | `C32@CHASSIS~J2@CHASSIS` | C32.2 to J2.0: 2.6 mm apart, 5.2 mm of copper | gap mm 15 | 0.2 | GND_H to chassis capacitor at the DB-25 shell, where cable-shield current lands (practice) |
| PASS | later | `C1@+24V~U1.2` | C1.1 to U1.2: 1.5 mm apart, 2.5 mm of copper | gap mm 10; copper mm 20 | 0.1 | 33 uF bulk and damping for the buck's input (LM5164 data sheet) |
| PASS | should | `auto:serves:C67` | C67 (100nF) on +3V3: nearest fitted user is U54.5 at 3.0 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C3` | C3 (2.2uF 100V) on +24V: nearest fitted user is U1.2 at 2.9 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C34` | C34 (10uF 25V) on +12V_L: nearest fitted user is PS2.4 at 2.7 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C47` | C47 (100nF) on +5V_L: nearest fitted user is U23.16 at 2.4 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C46` | C46 (1uF 25V) on +12V_L: nearest fitted user is U26.7 at 2.1 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C40` | C40 (1uF) on +5V_L: nearest fitted user is U24.1 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C2` | C2 (2.2uF 100V) on +24V: nearest fitted user is D1.1 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C25` | C25 (100nF) on +3V3_H: nearest fitted user is U32.8 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C24` | C24 (100nF) on +3V3: nearest fitted user is U32.1 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C23` | C23 (100nF) on +3V3_H: nearest fitted user is U31.16 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C81` | C81 (100nF) on +3V3: nearest fitted user is U23.1 at 1.6 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C82` | C82 (100nF) on +12V_L: nearest fitted user is U20.8 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C39` | C39 (100nF) on +5V_L: nearest fitted user is U24.1 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C26` | C26 (100nF) on +3V3_H: nearest fitted user is U33.8 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C41` | C41 (1uF) on VREF_2V5: nearest fitted user is U25.2 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C37` | C37 (100nF) on +3V3: nearest fitted user is U23.7 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C22` | C22 (100nF) on +3V3: nearest fitted user is U31.1 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C72` | C72 (100nF) on +3V3: nearest fitted user is U57.5 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C53` | C53 (100nF) on +3V3: nearest fitted user is U12.8 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C50` | C50 (100nF) on +12V_L: nearest fitted user is U27.1 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C54` | C54 (100nF) on +3V3: nearest fitted user is U13.5 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C38` | C38 (100nF) on +5V_L: nearest fitted user is U23.11 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C17` | C17 (100nF) on +3V3: nearest fitted user is U11.5 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C65` | C65 (100nF) on +3V3: nearest fitted user is U50.5 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C68` | C68 (100nF) on +3V3: nearest fitted user is U53.8 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C42` | C42 (100nF) on +5V_L: nearest fitted user is U25.1 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C66` | C66 (100nF) on +3V3: nearest fitted user is U51.8 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C69` | C69 (100nF) on +3V3: nearest fitted user is U54.5 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C70` | C70 (100nF) on +3V3: nearest fitted user is U55.5 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C1` | C1 (33uF 100V) on +24V: nearest fitted user is U1.2 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C49` | C49 (1uF 25V) on +12V_L: nearest fitted user is U27.1 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C16` | C16 (100nF) on +3V3: nearest fitted user is U10.8 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C71` | C71 (100nF) on +3V3: nearest fitted user is U56.5 at 1.4 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C31` | C31 (100nF) on +3V3_H: nearest fitted user is U38.8 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C36` | C36 (10uF) on +5V_L: nearest fitted user is U22.1 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C35` | C35 (1uF) on +12V_L: nearest fitted user is U22.3 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C48` | C48 (100nF) on +5V_L: nearest fitted user is U21.8 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C29` | C29 (100nF) on +3V3_H: nearest fitted user is U36.2 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C45` | C45 (100nF) on +12V_L: nearest fitted user is U26.7 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C28` | C28 (100nF) on +3V3_H: nearest fitted user is U35.2 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C27` | C27 (100nF) on +3V3_H: nearest fitted user is U34.2 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C20` | C20 (22uF) on +3V3_H: nearest fitted user is U30.2 at 1.2 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C4` | C4 (22uF) on +5V: nearest fitted user is L1.2 at 0.9 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C5` | C5 (22uF) on +5V: nearest fitted user is D3.2 at 1.0 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:serves:C10` | C10 (10uF) on VSYS: nearest fitted user is D3.1 at 0.7 mm | gap mm 20 | 0.0 |  |
| INFO | info | `D1@+24V_F~F1@+24V_F` | D1.2 to F1.2: 1.1 mm apart, 3.0 mm of copper |  | 0.0 | series Schottky against reverse polarity, after the fuse |
| INFO | info | `R37~MH3` | R37.2 to MH3.1: 1.3 mm apart, 2.5 mm of copper |  | 0.0 | 0 ohm from GND to the chassis hole at the 24 V entry |
| INFO | info | `R7@+5V~L1@+5V` | R7.1 to L1.2: 137.4 mm apart, 174.9 mm of copper |  | 0.0 | PWR LED resistor: shows that the buck runs |
| INFO | info | `R8@GATE_REQ~A1.11` | R8.1 to A1.11: 1.2 mm apart, 3.2 mm of copper |  | 0.0 | pull-down: holds the gate request low while the Pico's pin floats (reset, no firmware) |
| INFO | info | `R9@WD_HB~A1.12` | R9.1 to A1.12: 1.2 mm apart, 3.2 mm of copper |  | 0.0 | pull-down: holds the heartbeat low while the Pico's pin floats |
| INFO | info | `R51@IN1~U41.4` | R51.2 to U41.4: 23.7 mm apart, 37.6 mm of copper |  | 0.0 | pull-up for status input 1 (optocoupler collector) |
| INFO | info | `R52@IN2~U42.4` | R52.2 to U42.4: 23.4 mm apart, 35.9 mm of copper |  | 0.0 | pull-up for status input 2 (optocoupler collector) |
| INFO | info | `R53@IN3~U43.4` | R53.2 to U43.4: 28.3 mm apart, 45.6 mm of copper |  | 0.0 | pull-up for status input 3 (optocoupler collector) |
| INFO | info | `R54@IN4~U44.4` | R54.2 to U44.4: 15.0 mm apart, 19.6 mm of copper |  | 0.0 | pull-up for status input 4 (optocoupler collector) |
| INFO | info | `R66@SERVICE~JP1.1` | R66.2 to JP1.1: 2.9 mm apart, 4.9 mm of copper |  | 0.0 | pull-up for the SERVICE jumper |
| INFO | info | `R11@WD_CLR~U10.3` | R11.2 to U10.3: 1.4 mm apart, 2.3 mm of copper |  | 0.0 | power-on clear: pull-up |
| INFO | info | `WD_CLR-U12` | C15@WD_CLR to U12.3: 12.4 mm of copper, 72 mohm, 10.4 nH, 4 layer changes, narrowest 0.20 mm |  | 0.0 | power-on clear to U12 |
| INFO | info | `WD_CLR-U51` | C15@WD_CLR to U51.3: 21.4 mm of copper, 128 mohm, 17.2 nH, 4 layer changes, narrowest 0.20 mm |  | 0.0 | power-on clear to U51 |
| INFO | info | `R12@GATE_IN~U20.1` | R12.2 to U20.1: 1.1 mm apart, 1.8 mm of copper |  | 0.0 | upper resistor of the divider at the gate isolator's input |
| INFO | info | `R13@OPTO_A_A~U21.2` | R13.2 to U21.2: 1.3 mm apart, 2.4 mm of copper |  | 0.0 | arm optocoupler LED resistor |
| INFO | info | `R14@ARM~U11.4` | R14.1 to U11.4: 7.6 mm apart, 13.4 mm of copper |  | 0.0 | ARMED LED resistor |
| INFO | info | `R15@GATE_FINAL~U57.4` | R15.1 to U57.4: 1.5 mm apart, 2.3 mm of copper |  | 0.0 | GATE LED resistor |
| INFO | info | `R62@FAULT_RAW~U54.4` | R62.1 to U54.4: 1.4 mm apart, 2.4 mm of copper |  | 0.0 | 1 us filter resistor |
| INFO | info | `R63@BTN_RC~SW2.1` | R63.2 to SW2.1: 1.6 mm apart, 2.4 mm of copper |  | 0.0 | RESET pull-up |
| INFO | info | `R67@P1_OK~U50.4` | R67.1 to U50.4: 2.7 mm apart, 4.0 mm of copper |  | 0.0 | status LED resistor |
| INFO | info | `R68@P2_OK~U51.5` | R68.1 to U51.5: 10.9 mm apart, 17.3 mm of copper |  | 0.0 | status LED resistor |
| INFO | info | `R69@PERMIT~U56.4` | R69.1 to U56.4: 17.3 mm apart, 25.8 mm of copper |  | 0.0 | status LED resistor |
| INFO | info | `R18@+5V_H~PS1.4` | R18.1 to PS1.4: 10.2 mm apart, 16.4 mm of copper |  | 0.0 | minimum load for the unregulated DC-DC module |
| INFO | info | `R19@+3V3_H~U30.2` | R19.1 to U30.2: 1.2 mm apart, 2.6 mm of copper |  | 0.0 | HEAD LED resistor |
| INFO | info | `R21@ST_P~U38.6` | R21.2 to U38.6: 2.1 mm apart, 4.8 mm of copper |  | 0.0 | fail-safe bias |
| INFO | info | `R22@ST_N~U38.7` | R22.1 to U38.7: 3.3 mm apart, 5.1 mm of copper |  | 0.0 | fail-safe bias |
| INFO | info | `R23@CHASSIS~J2@CHASSIS` | R23.2 to J2.0: 2.5 mm apart, 5.0 mm of copper |  | 0.0 | GND_H bleed to chassis |
| INFO | info | `R24@+5V_L~U22.1` | R24.1 to U22.1: 1.6 mm apart, 2.2 mm of copper |  | 0.0 | LASER LED resistor |
| INFO | info | `Q1@OPA_IN~U26.3` | Q1.3 to U26.3: 1.3 mm apart, 3.0 mm of copper |  | 0.0 | analog clamp |
| INFO | info | `R30@AOUT~J3.3` | R30.1 to J3.3: 2.8 mm apart, 6.5 mm of copper |  | 0.0 | 100k to ground on the 0-10 V output |
| INFO | info | `R31@GATE_ISO_OUT~U20.7` | R31.2 to U20.7: 2.0 mm apart, 2.9 mm of copper |  | 0.0 | series resistor of the divider at the gate isolator's output |
| INFO | info | `GATE_L-run` | R31@GATE_L to U27.3: 40.6 mm of copper, 212 mohm, 28.3 nH, 4 layer changes, narrowest 0.20 mm |  | 0.0 | the divided gate signal from R31 to the gate driver's IN+ |
| INFO | info | `R32@NARM~U21.6` | R32.2 to U21.6: 1.3 mm apart, 2.7 mm of copper |  | 0.0 | arm optocoupler pull-up |
| INFO | info | `R33@GATE_L~U27.3` | R33.2 to U27.3: 2.8 mm apart, 5.5 mm of copper |  | 0.0 | lower resistor of the divider, at the gate driver's IN+ |
| INFO | info | `R35@GATE_OUT~J3.1` | R35.1 to J3.1: 3.2 mm apart, 4.7 mm of copper |  | 0.0 | gate output pull-down |
| INFO | info | `R36@GATE_DRV_L~U27.5` | R36.1 to U27.5: 1.4 mm apart, 2.4 mm of copper |  | 0.0 | GATE OUT LED resistor |
| INFO | info | `R39@GATE_IN~U20.1` | R39.1 to U20.1: 1.7 mm apart, 2.7 mm of copper |  | 0.0 | lower resistor of the divider at the gate isolator's input |
| INFO | info | `auto:decoupling:U22:+5V_L` | U22 on +5V_L: judged by the explicit rule U22.1-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U22:+12V_L` | U22 on +12V_L: judged by the explicit rule U22.3-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U23:+3V3` | U23 on +3V3: judged by the explicit rule U23.1-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U23:+5V_L` | U23 on +5V_L: judged by the explicit rule U23.16-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U1:+24V` | U1 on +24V: judged by the explicit rule U1-CIN |  | 0.0 |  |
| INFO | info | `auto:decoupling:U13:+3V3` | U13 on +3V3: judged by the explicit rule U13.5-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U34:+3V3_H` | U34 on +3V3_H: judged by the explicit rule U34.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U54:+3V3` | U54 on +3V3: judged by the explicit rule U54.5-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U55:+3V3` | U55 on +3V3: judged by the explicit rule U55.5-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U11:+3V3` | U11 on +3V3: judged by the explicit rule U11.5-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U12:+3V3` | U12 on +3V3: judged by the explicit rule U12.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U36:+3V3_H` | U36 on +3V3_H: judged by the explicit rule U36.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U26:+12V_L` | U26 on +12V_L: judged by the explicit rule U26-V+ |  | 0.0 |  |
| INFO | info | `auto:decoupling:U53:+3V3` | U53 on +3V3: judged by the explicit rule U53.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U24:+5V_L` | U24 on +5V_L: judged by the explicit rule U24-VDD |  | 0.0 |  |
| INFO | info | `auto:decoupling:U24:VREF_2V5` | U24 on VREF_2V5: judged by the explicit rule U24-VREF |  | 0.0 |  |
| INFO | info | `auto:decoupling:U30:+3V3_H` | U30 on +3V3_H: judged by the explicit rule U30-COUT |  | 0.0 |  |
| INFO | info | `auto:decoupling:U30:+5V_H` | U30 on +5V_H: judged by the explicit rule U30-CIN |  | 0.0 |  |
| INFO | info | `auto:decoupling:U52:+3V3` | U52 on +3V3: judged by the explicit rule U52.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U35:+3V3_H` | U35 on +3V3_H: judged by the explicit rule U35.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U38:+3V3_H` | U38 on +3V3_H: judged by the explicit rule U38.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U32:+3V3` | U32 on +3V3: judged by the explicit rule U32.1-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U32:+3V3_H` | U32 on +3V3_H: judged by the explicit rule U32.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U50:+3V3` | U50 on +3V3: judged by the explicit rule U50.5-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U33:+3V3_H` | U33 on +3V3_H: judged by the explicit rule U33.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U57:+3V3` | U57 on +3V3: judged by the explicit rule U57.5-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U10:+3V3` | U10 on +3V3: judged by the explicit rule U10.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U21:+5V_L` | U21 on +5V_L: judged by the explicit rule U21.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U56:+3V3` | U56 on +3V3: judged by the explicit rule U56.5-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U27:+12V_L` | U27 on +12V_L: judged by the explicit rule U27-VDD |  | 0.0 |  |
| INFO | info | `auto:decoupling:U20:+3V3` | U20 on +3V3: judged by the explicit rule C81-serves-U20.3 |  | 0.0 |  |
| INFO | info | `auto:decoupling:U20:+12V_L` | U20 on +12V_L: judged by the explicit rule U20.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U51:+3V3` | U51 on +3V3: judged by the explicit rule U51.8-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U31:+3V3` | U31 on +3V3: judged by the explicit rule U31.1-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U31:+3V3_H` | U31 on +3V3_H: judged by the explicit rule U31.16-bypass |  | 0.0 |  |
| INFO | info | `auto:decoupling:U25:+5V_L` | U25 on +5V_L: judged by the explicit rule U25.1-bypass |  | 0.0 |  |
| SKIP | info | `C30@+3V3_H~U37.8` | not fitted: U37 |  | 0.0 | bypass for U37, which is not fitted |
