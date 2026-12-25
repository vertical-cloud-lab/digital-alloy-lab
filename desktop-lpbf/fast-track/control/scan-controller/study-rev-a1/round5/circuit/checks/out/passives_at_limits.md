# Capacitors and resistors against the nets they sit on

61 fitted capacitors and 55 fitted resistors, from the round 4 netlist, the order's part list and LCSC's part records. Voltages are *calculated* bounds; ratings are *data sheet* (the part record, checked against a decode of the maker's part number).

- **Capacitors:** the highest in normal use is C34 at 13.48 V on a 25 V part (53.9 %). The highest in a fault is C1 at 93.6 V on a 100 V part (93.6 %): D2 clamping a surge at its 6.4 A test current (data sheet).
- **Resistors over their rating by the bound:** R16, R17, R20, R29, R31, R32, R34, R44. Each is explained below; R20 is the only one that is near its rating in normal use; the others pass it only in the fault named.
- **X5R parts** (rated to 85 C): C4, C5, C10, C18, C19, C20, C33, C34, C36. C34 sits on +12V_L beside PS2, the hottest corner in the installed review's thermal model, and loses about half its capacitance at 12 V (*estimate*: typical for a 10 uF 25 V 0805; not read from Samsung's curve).

## Capacitors

| Part | Value | Maker part | Dielectric | Nets | Normal, V | Fault, V | Rated, V | Normal % | Fault % | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 33uF 100V | RVT2A330M1010 | aluminum electrolytic, 105 C | +24V / GND | 28.8 | 93.6 | 100 | 28.8 | 93.6 | D2 clamping a surge at its 6.4 A test current (data sheet) |
| C2 | 2.2uF 100V | CL32B225KCJSNNE | X7R | +24V / GND | 28.8 | 93.6 | 100 | 28.8 | 93.6 | D2 clamping a surge at its 6.4 A test current (data sheet) |
| C3 | 2.2uF 100V | CL32B225KCJSNNE | X7R | +24V / GND | 28.8 | 93.6 | 100 | 28.8 | 93.6 | D2 clamping a surge at its 6.4 A test current (data sheet) |
| C4 | 22uF | CL31A226KAHNNNE | X5R | +5V / GND | 5.14 | 5.14 | 25 | 20.6 | 20.6 |  |
| C5 | 22uF | CL31A226KAHNNNE | X5R | +5V / GND | 5.14 | 5.14 | 25 | 20.6 | 20.6 |  |
| C6 | 2.2nF | 0603B222K500NT | X7R | BUCK_BST / BUCK_SW | 5.5 | 5.5 | 50 | 11.0 | 11.0 | the buck's bootstrap capacitor: BUCK_BST rides on BUCK_SW; 5.5 V is the pair's absolute maximum in the LM5164 data sheet, about 5 V in use |
| C7 | 3.3nF | CL10B332KB8NNNC | X7R | BUCK_RR / +5V | 5.3 | 5.3 | 50 | 10.6 | 10.6 |  |
| C8 | 100nF | CC0603KRX7R9BB104 | X7R | BUCK_RR / BUCK_FB | 4.1 | 4.1 | 50 | 8.2 | 8.2 |  |
| C10 | 10uF | CL21A106KAYNNNE | X5R | VSYS / GND | 5.14 | 5.14 | 25 | 20.6 | 20.6 |  |
| C14 | 1nF C0G | CC0603JRNPO9BN102 | C0G | WDS_C / WDS_RC | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C15 | 100nF | CC0603KRX7R9BB104 | X7R | WD_CLR / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C16 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C17 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C18 | 10uF | CL21A106KAYNNNE | X5R | +5V / GND | 5.14 | 5.14 | 25 | 20.6 | 20.6 |  |
| C19 | 10uF | CL21A106KAYNNNE | X5R | +5V_H / GND_H | 5.69 | 6.5 | 25 | 22.8 | 26.0 | PS1 under its minimum load (estimate) |
| C20 | 22uF | CL31A226KAHNNNE | X5R | +3V3_H / GND_H | 3.4 | 3.4 | 25 | 13.6 | 13.6 |  |
| C22 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C23 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3_H / GND_H | 3.4 | 3.4 | 50 | 6.8 | 6.8 |  |
| C24 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C25 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3_H / GND_H | 3.4 | 3.4 | 50 | 6.8 | 6.8 |  |
| C26 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3_H / GND_H | 3.4 | 3.4 | 50 | 6.8 | 6.8 |  |
| C27 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3_H / GND_H | 3.4 | 3.4 | 50 | 6.8 | 6.8 |  |
| C28 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3_H / GND_H | 3.4 | 3.4 | 50 | 6.8 | 6.8 |  |
| C29 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3_H / GND_H | 3.4 | 3.4 | 50 | 6.8 | 6.8 |  |
| C30 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3_H / GND_H | 3.4 | 3.4 | 50 | 6.8 | 6.8 |  |
| C31 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3_H / GND_H | 3.4 | 3.4 | 50 | 6.8 | 6.8 |  |
| C32 | 4.7nF 1kV | 1206B472K102NT | X7R | GND_H / CHASSIS | 0.0 | 1000.0 | 1000 | 0.0 | 100.0 | between GND_H and CHASSIS: 0 V in use; PS1's barrier is rated 1000 VDC |
| C33 | 10uF | CL21A106KAYNNNE | X5R | +5V / GND | 5.14 | 5.14 | 25 | 20.6 | 20.6 |  |
| C34 | 10uF 25V | CL21A106KAYNNNE | X5R | +12V_L / GND_L | 13.48 | 13.48 | 25 | 53.9 | 53.9 |  |
| C35 | 1uF | CL21B105KBFNNNE | X7R | +12V_L / GND_L | 13.48 | 13.48 | 50 | 27.0 | 27.0 |  |
| C36 | 10uF | CL21A106KAYNNNE | X5R | +5V_L / GND_L | 5.4 | 13.48 | 25 | 21.6 | 53.9 | U22 failing shorted (ROUNDS.md No. 19) |
| C37 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C38 | 100nF | CC0603KRX7R9BB104 | X7R | +5V_L / GND_L | 5.4 | 13.48 | 50 | 10.8 | 27.0 | U22 failing shorted (ROUNDS.md No. 19) |
| C39 | 100nF | CC0603KRX7R9BB104 | X7R | +5V_L / GND_L | 5.4 | 13.48 | 50 | 10.8 | 27.0 | U22 failing shorted (ROUNDS.md No. 19) |
| C40 | 1uF | CL21B105KBFNNNE | X7R | +5V_L / GND_L | 5.4 | 13.48 | 50 | 10.8 | 27.0 | U22 failing shorted (ROUNDS.md No. 19) |
| C41 | 1uF | CL21B105KBFNNNE | X7R | VREF_2V5 / GND_L | 2.5 | 2.5 | 50 | 5.0 | 5.0 |  |
| C42 | 100nF | CC0603KRX7R9BB104 | X7R | +5V_L / GND_L | 5.4 | 13.48 | 50 | 10.8 | 27.0 | U22 failing shorted (ROUNDS.md No. 19) |
| C43 | 1nF C0G | CC0603JRNPO9BN102 | C0G | OPA_IN / GND_L | 2.5 | 2.5 | 50 | 5.0 | 5.0 |  |
| C44 | 22pF C0G | CL10C220JB8NNNC | C0G | OPA_OUT / OPA_FB | 10.03 | 13.48 | 50 | 20.1 | 27.0 | the amplifier at its rail |
| C45 | 100nF | CC0603KRX7R9BB104 | X7R | +12V_L / GND_L | 13.48 | 13.48 | 50 | 27.0 | 27.0 |  |
| C46 | 1uF 25V | CL21B105KBFNNNE | X7R | +12V_L / GND_L | 13.48 | 13.48 | 50 | 27.0 | 27.0 |  |
| C47 | 100nF | CC0603KRX7R9BB104 | X7R | +5V_L / GND_L | 5.4 | 13.48 | 50 | 10.8 | 27.0 | U22 failing shorted (ROUNDS.md No. 19) |
| C48 | 100nF | CC0603KRX7R9BB104 | X7R | +5V_L / GND_L | 5.4 | 13.48 | 50 | 10.8 | 27.0 | U22 failing shorted (ROUNDS.md No. 19) |
| C49 | 1uF 25V | CL21B105KBFNNNE | X7R | +12V_L / GND_L | 13.48 | 13.48 | 50 | 27.0 | 27.0 |  |
| C50 | 100nF | CC0603KRX7R9BB104 | X7R | +12V_L / GND_L | 13.48 | 13.48 | 50 | 27.0 | 27.0 |  |
| C52 | 100nF X7R | CC0603KRX7R9BB104 | X7R | WDH_C / WDH_RC | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C53 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C54 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C60 | 1uF 50V X7R | CL31B105KBHNNNE | X7R | HBP_C / HBP_RC | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C61 | 1uF 50V X7R | CL31B105KBHNNNE | X7R | DW_C / DW_RC | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C62 | 3.3uF 50V X7R | C3216X7R1H335KT000E | X7R | DW_C / DW_JP | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C63 | 1nF C0G | CC0603JRNPO9BN102 | C0G | FAULT_F / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C64 | 100nF | CC0603KRX7R9BB104 | X7R | BTN_RC / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C65 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C66 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C67 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C68 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C69 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C70 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C71 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |
| C72 | 100nF | CC0603KRX7R9BB104 | X7R | +3V3 / GND | 3.46 | 3.46 | 50 | 6.9 | 6.9 |  |

## Resistors

| Part | Value | Size | Nets | Bound, V | Bound, mW | Rated, mW | % | Note |
|---|---|---|---|---|---|---|---|---|
| R1 | 31.6k 1% | 0603 | +5V / BUCK_FB | 3.94 | 0.5 | 100 | 0.5 |  |
| R2 | 10k 1% | 0603 | BUCK_FB / GND | 1.2 | 0.1 | 100 | 0.1 |  |
| R3 | 31.6k 1% | 0603 | GND / BUCK_RON | 1.3 | 0.1 | 100 | 0.1 |  |
| R4 | 100k 1% | 0603 | +24V / BUCK_EN | 93.6 | 87.6 | 100 | 87.6 |  |
| R5 | 13.7k 1% | 0603 | BUCK_EN / GND | 11.28 | 9.3 | 100 | 9.3 |  |
| R6 | 100k | 0603 | BUCK_SW / BUCK_RR | 88.9 | 79.0 | 100 | 79.0 |  |
| R7 | 2.2k | 0603 | +5V / LED_PWR | 5.14 | 12.0 | 100 | 12.0 |  |
| R8 | 4.7k | 0603 | GATE_REQ / GND | 3.46 | 2.6 | 100 | 2.6 |  |
| R9 | 4.7k | 0603 | WD_HB / GND | 3.46 | 2.6 | 100 | 2.6 |  |
| R10 | 30.1k 1% | 0603 | +3V3 / WDS_RC | 3.46 | 0.4 | 100 | 0.4 |  |
| R11 | 10k | 0603 | +3V3 / WD_CLR | 3.46 | 1.2 | 100 | 1.2 |  |
| R12 | 150R | 0603 | GATE_FINAL / OPTO_G_A | 3.46 | 80.0 | 100 | 80.0 |  |
| R13 | 150R | 0603 | ARM / OPTO_A_A | 3.46 | 80.0 | 100 | 80.0 |  |
| R14 | 1k | 0603 | ARM / LED_ARM | 3.46 | 12.0 | 100 | 12.0 |  |
| R15 | 1k | 0603 | GATE_FINAL / LED_GATE | 3.46 | 12.0 | 100 | 12.0 |  |
| R16 | 47R | 0603 | AUX1_RAW / AUX1 | 3.46 | 255.5 | 100 | 255.5 | fault: AUX1 shorted against its driver: as R17 |
| R17 | 47R | 0603 | GATE_FINAL / AUX2 | 3.46 | 255.5 | 100 | 255.5 | fault: AUX2 shorted to GND with the gate high: U57 gives about 46 mA, 0.10 W in R17 (estimate), and GATE_FINAL sags, which turns the gate off |
| R18 | 1k | 0603 | +5V_H / GND_H | 6.5 | 42.2 | 100 | 42.2 |  |
| R19 | 1k | 0603 | +3V3_H / LED_HEAD | 3.4 | 11.6 | 100 | 11.6 |  |
| R20 | 120R | 0603 | ST_P / ST_N | 5.75 | 275.5 | 100 | 275.5 | normal: the head's STATUS driver across the termination: 33 mW at 2.0 V, 80 mW at 3.1 V, 108 mW at 3.6 V. The bound assumes one line at 5.25 V and the other below ground, which no driver does |
| R21 | 680R | 0603 | +3V3_H / ST_P | 5.25 | 40.5 | 100 | 40.5 |  |
| R22 | 680R | 0603 | ST_N / GND_H | 5.25 | 40.5 | 100 | 40.5 |  |
| R23 | 1M | 0805 | GND_H / CHASSIS | 0.0 | 0.0 | 125 | 0.0 | between GND_H and CHASSIS: 0 V in use |
| R24 | 2.2k | 0603 | +5V_L / LED_LASER | 13.48 | 82.6 | 100 | 82.6 |  |
| R26 | 1.00k 0.1% | 0603 | DAC_OUT / OPA_IN | 2.5 | 6.2 | 100 | 6.2 |  |
| R27 | 30.1k 0.1% | 0603 | OPA_OUT / OPA_FB | 13.48 | 6.0 | 100 | 6.0 |  |
| R28 | 10.0k 0.1% | 0603 | OPA_FB / GND_L | 3.36 | 1.1 | 100 | 1.1 |  |
| R29 | 49.9R | 0603 | OPA_OUT / AOUT | 13.48 | 3641.5 | 100 | 3641.5 | fault: AOUT shorted: the amplifier limits at about 65 mA, so 0.21 W, not the bound (C22) |
| R30 | 100k | 0603 | AOUT / GND_L | 13.48 | 1.8 | 100 | 1.8 |  |
| R31 | 1k | 0603 | +5V_L / NGATE | 13.48 | 181.7 | 100 | 181.7 | fault: U22 failing shorted (ROUNDS.md No. 19) puts +12V_L on this pull-up: 0.18 W while the optocoupler's output is on. In normal use 29 mW at most |
| R32 | 1k | 0603 | +5V_L / NARM | 13.48 | 181.7 | 100 | 181.7 | fault: as R31 |
| R33 | 10k | 0603 | +5V_L / ARM_L | 13.48 | 18.2 | 100 | 18.2 |  |
| R34 | 100R | 0603 | GATE_DRV_L / GATE_OUT | 13.48 | 1817.1 | 100 | 1817.1 | fault: GATE_OUT shorted with the gate high: 1.2 to 1.8 W; into the laser's input it carries milliamps (C5) |
| R35 | 10k | 0603 | GATE_OUT / GND_L | 13.48 | 18.2 | 100 | 18.2 |  |
| R36 | 4.7k | 0603 | GATE_DRV_L / LED_GATE_L | 13.48 | 38.7 | 100 | 38.7 |  |
| R37 | 0R | 0805 | GND / CHASSIS_E | 0.0 | 0.0 | 125 | 0.0 | 0 ohm bond: no voltage across it in use; a swapped J1 puts 7 to 15 A through it (C1) |
| R38 | 49.9k 1% | 0603 | +3V3 / WDH_RC | 3.46 | 0.2 | 100 | 0.2 |  |
| R41 | 4.7k | 1206 | FIN1 / FA1 | 25.0 | 133.0 | 250 | 53.2 |  |
| R42 | 4.7k | 1206 | FIN2 / FA2 | 25.0 | 133.0 | 250 | 53.2 |  |
| R43 | 4.7k | 1206 | FIN3 / FA3 | 25.0 | 133.0 | 250 | 53.2 |  |
| R44 | 470R | 1206 | FIN4 / FL4 | 27.8 | 1644.3 | 250 | 657.7 | fault: 24 V landed on IN4: 1.1 W (C6); 59 mW or less at 5 V |
| R51 | 10k | 0603 | +3V3 / IN1 | 3.46 | 1.2 | 100 | 1.2 |  |
| R52 | 10k | 0603 | +3V3 / IN2 | 3.46 | 1.2 | 100 | 1.2 |  |
| R53 | 10k | 0603 | +3V3 / IN3 | 3.46 | 1.2 | 100 | 1.2 |  |
| R54 | 10k | 0603 | +3V3 / IN4 | 3.46 | 1.2 | 100 | 1.2 |  |
| R60 | 249k 1% | 0603 | +3V3 / HBP_RC | 3.46 | 0.0 | 100 | 0.0 |  |
| R61 | 100k 1% | 0603 | +3V3 / DW_RC | 3.46 | 0.1 | 100 | 0.1 |  |
| R62 | 1k | 0603 | FAULT_RAW / FAULT_F | 3.46 | 12.0 | 100 | 12.0 |  |
| R63 | 10k | 0603 | +3V3 / BTN_RC | 3.46 | 1.2 | 100 | 1.2 |  |
| R64 | 1k | 0603 | PERMIT / PERMIT_RB | 3.46 | 12.0 | 100 | 12.0 |  |
| R65 | 1k | 0603 | P2_OK / HOST_RB | 3.46 | 12.0 | 100 | 12.0 |  |
| R66 | 10k | 0603 | +3V3 / SERVICE | 3.46 | 1.2 | 100 | 1.2 |  |
| R67 | 1k | 0603 | P1_OK / LED_P1 | 3.46 | 12.0 | 100 | 12.0 |  |
| R68 | 1k | 0603 | P2_OK / LED_P2 | 3.46 | 12.0 | 100 | 12.0 |  |
| R69 | 1k | 0603 | PERMIT / LED_PERMIT | 3.46 | 12.0 | 100 | 12.0 |  |

## Result

PASS
