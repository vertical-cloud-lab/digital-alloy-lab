# Every IC pin of round 4, from `round4/design.py`

40 ICs, modules and transistors, 294 pins. Roles are the makers' pin tables as typed into `pins.py`.

## Answers

1. Inputs with no driver and no pull: **0**
2. Nets with two push-pull outputs: **0**
3. Open-collector outputs with a load and no pull-up: **0**
4. Driver and receiver level pairs checked: **39**, failing: **0**
5. Inputs driven from a chip on another supply rail: **1** (listed below; each is looked at in the supply-order table)
6. Inputs driven only by a Pico pin, with no resistor to hold them while the Pico is in reset: **9**
   - U10 pin 2 (B), net XY_SYNC
   - U31 pin 3 (VI1), net XY_CLK
   - U31 pin 4 (VI2), net XY_SYNC
   - U31 pin 5 (VI3), net XY_X
   - U31 pin 6 (VI4), net XY_Y
   - U32 pin 3 (VI2), net XY_Z
   - U23 pin 3 (VI1), net DAC_SCLK
   - U23 pin 4 (VI2), net DAC_MOSI
   - U23 pin 5 (VI3), net DAC_CS

## Inputs driven across supply rails

| Pin | Net | Its rail | Driven from |
|---|---|---|---|
| U27 pin 4 (IN-) | NGATE | +12V_L | U20 on +5V_L |

## Level pairs

| Receiver | Driver | Driver's lowest high | Receiver needs | Driver's highest low | Receiver allows | OK |
|---|---|---|---|---|---|---|
| A1 pin 10 (GP7) | U32 | 2.8 V | 2.0 V | 0.4 V | 0.8 V | yes |
| A1 pin 16 (GP12) | U23 | 2.8 V | 2.0 V | 0.4 V | 0.8 V | yes |
| A1 pin 19 (GP14) | U11 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U10 pin 2 (B) | A1 | 2.62 V | 1.9 V | 0.5 V | 0.7 V | yes |
| U12 pin 2 (B) | A1 | 2.62 V | 1.9 V | 0.5 V | 0.7 V | yes |
| U11 pin 1 (A) | U10 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U11 pin 2 (B) | U12 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U13 pin 1 (A) | A1 | 2.62 V | 2.0 V | 0.5 V | 0.8 V | yes |
| U13 pin 2 (B) | U11 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U31 pin 3 (VI1) | A1 | 2.62 V | 2.38 V | 0.5 V | 1.02 V | yes |
| U31 pin 4 (VI2) | A1 | 2.62 V | 2.38 V | 0.5 V | 1.02 V | yes |
| U31 pin 5 (VI3) | A1 | 2.62 V | 2.38 V | 0.5 V | 1.02 V | yes |
| U31 pin 6 (VI4) | A1 | 2.62 V | 2.38 V | 0.5 V | 1.02 V | yes |
| U32 pin 3 (VI2) | A1 | 2.62 V | 2.38 V | 0.5 V | 1.02 V | yes |
| U32 pin 7 (VI1) | U38 | 2.8 V | 2.38 V | 0.4 V | 1.02 V | yes |
| U33 pin 4 (DI) | U31 | 2.8 V | 2.0 V | 0.4 V | 0.8 V | yes |
| U34 pin 4 (DI) | U31 | 2.8 V | 2.0 V | 0.4 V | 0.8 V | yes |
| U35 pin 4 (DI) | U31 | 2.8 V | 2.0 V | 0.4 V | 0.8 V | yes |
| U36 pin 4 (DI) | U31 | 2.8 V | 2.0 V | 0.4 V | 0.8 V | yes |
| U23 pin 3 (VI1) | A1 | 2.62 V | 2.38 V | 0.5 V | 1.02 V | yes |
| U23 pin 4 (VI2) | A1 | 2.62 V | 2.38 V | 0.5 V | 1.02 V | yes |
| U23 pin 5 (VI3) | A1 | 2.62 V | 2.38 V | 0.5 V | 1.02 V | yes |
| U24 pin 5 (/SYNC) | U23 | 4.35 V | 3.67 V | 0.4 V | 1.57 V | yes |
| U24 pin 6 (SCLK) | U23 | 4.35 V | 3.67 V | 0.4 V | 1.57 V | yes |
| U24 pin 7 (DIN) | U23 | 4.35 V | 3.67 V | 0.4 V | 1.57 V | yes |
| U52 pin 2 (B) | U13 | 3.0 V | 1.9 V | 0.2 V | 0.7 V | yes |
| U52 pin 3 (/CLR) | U13 | 3.0 V | 1.9 V | 0.2 V | 0.7 V | yes |
| U53 pin 1 (1A) | U52 | 3.0 V | 1.9 V | 0.2 V | 0.7 V | yes |
| U54 pin 1 (A) | U13 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U54 pin 2 (B) | U53 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U55 pin 1 (A) | U50 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U55 pin 3 (B) | U51 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U55 pin 6 (C) | U53 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U56 pin 1 (CP) | U53 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U56 pin 3 (D) | U55 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U56 pin 6 (/MR) | U55 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U57 pin 1 (A) | U13 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U57 pin 3 (B) | U52 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |
| U57 pin 6 (C) | U56 | 3.0 V | 2.0 V | 0.2 V | 0.8 V | yes |

## All pins

| Part | Pin | Name | Net | Verdict | Driven by | Pulls | Series | Loads |
|---|---|---|---|---|---|---|---|---|
| U1 LM5164DDAR | 1 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U1 LM5164DDAR | 2 | VIN | +24V | pwr |  |  | R4 100k to BUCK_EN |  |
| U1 LM5164DDAR | 3 | EN/UVLO | BUCK_EN | an |  | R4 100k to +24V; R5 13.7k to GND |  |  |
| U1 LM5164DDAR | 4 | RON | BUCK_RON | pas |  | R3 31.6k to GND |  |  |
| U1 LM5164DDAR | 5 | FB | BUCK_FB | an |  | R1 31.6k to +5V; R2 10k to GND |  |  |
| U1 LM5164DDAR | 6 | PGOOD | (none) | open |  |  |  |  |
| U1 LM5164DDAR | 7 | BST | BUCK_BST | pas |  |  |  |  |
| U1 LM5164DDAR | 8 | SW | BUCK_SW | pas |  |  | R6 100k to BUCK_RR |  |
| U1 LM5164DDAR | 9 | pad | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| A1 Raspberry Pi Pico 2 | 1 | GP0 | PERMIT_RB | driven |  |  | R64 1k to PERMIT |  |
| A1 Raspberry Pi Pico 2 | 2 | GP1 | SERVICE | pulled only: R66 10k to +3V3 |  | R66 10k to +3V3 |  |  |
| A1 Raspberry Pi Pico 2 | 3 | gnd | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| A1 Raspberry Pi Pico 2 | 4 | GP2 | XY_CLK | drives U31.VI1 |  |  |  | U31.VI1 |
| A1 Raspberry Pi Pico 2 | 5 | GP3 | XY_SYNC | drives U10.B, U31.VI2 |  |  |  | U10.B, U31.VI2 |
| A1 Raspberry Pi Pico 2 | 6 | GP4 | XY_X | drives U31.VI3 |  |  |  | U31.VI3 |
| A1 Raspberry Pi Pico 2 | 7 | GP5 | XY_Y | drives U31.VI4 |  |  |  | U31.VI4 |
| A1 Raspberry Pi Pico 2 | 8 | gnd | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| A1 Raspberry Pi Pico 2 | 9 | GP6 | XY_Z | drives U32.VI2 |  |  |  | U32.VI2 |
| A1 Raspberry Pi Pico 2 | 10 | GP7 | XY_STATUS | driven | U32.VO1 |  |  |  |
| A1 Raspberry Pi Pico 2 | 11 | GP8 | GATE_REQ | drives U13.A |  | R8 4.7k to GND |  | U13.A |
| A1 Raspberry Pi Pico 2 | 12 | GP9 | WD_HB | drives U12.B |  | R9 4.7k to GND |  | U12.B |
| A1 Raspberry Pi Pico 2 | 13 | gnd | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| A1 Raspberry Pi Pico 2 | 14 | GP10 | DAC_SCLK | drives U23.VI1 |  |  |  | U23.VI1 |
| A1 Raspberry Pi Pico 2 | 15 | GP11 | DAC_MOSI | drives U23.VI2 |  |  |  | U23.VI2 |
| A1 Raspberry Pi Pico 2 | 16 | GP12 | LASER_PG | driven | U23.VO4 |  |  |  |
| A1 Raspberry Pi Pico 2 | 17 | GP13 | DAC_CS | drives U23.VI3 |  |  |  | U23.VI3 |
| A1 Raspberry Pi Pico 2 | 18 | gnd | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| A1 Raspberry Pi Pico 2 | 19 | GP14 | ARM | driven | U11.Y |  | R13 150R to OPTO_A_A; R14 1k to LED_ARM | U13.B |
| A1 Raspberry Pi Pico 2 | 20 | GP15 | AUX1_RAW | Pico pin the firmware does not use: rests on the pad's own pull-down (36 to 113 kohm) |  |  | R16 47R to AUX1 |  |
| A1 Raspberry Pi Pico 2 | 21 | GP16 | ETH_MISO | Pico pin the firmware does not use: rests on the pad's own pull-down (36 to 113 kohm) |  |  |  |  |
| A1 Raspberry Pi Pico 2 | 22 | GP17 | ETH_CS | Pico pin the firmware does not use: rests on the pad's own pull-down (36 to 113 kohm) |  |  |  |  |
| A1 Raspberry Pi Pico 2 | 23 | gnd | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| A1 Raspberry Pi Pico 2 | 24 | GP18 | ETH_SCK | Pico pin the firmware does not use: rests on the pad's own pull-down (36 to 113 kohm) |  |  |  |  |
| A1 Raspberry Pi Pico 2 | 25 | GP19 | ETH_MOSI | Pico pin the firmware does not use: rests on the pad's own pull-down (36 to 113 kohm) |  |  |  |  |
| A1 Raspberry Pi Pico 2 | 26 | GP20 | HOST_RB | driven |  |  | R65 1k to P2_OK |  |
| A1 Raspberry Pi Pico 2 | 27 | GP21 | ETH_RST | Pico pin the firmware does not use: rests on the pad's own pull-down (36 to 113 kohm) |  |  |  |  |
| A1 Raspberry Pi Pico 2 | 28 | gnd | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| A1 Raspberry Pi Pico 2 | 29 | GP22 | IN1 | driven | U41.collector | R51 10k to +3V3 |  | U50.A |
| A1 Raspberry Pi Pico 2 | 30 | RUN (pull-up on the module) | (none) | open |  |  |  |  |
| A1 Raspberry Pi Pico 2 | 31 | GP26 | IN2 | driven | U42.collector | R52 10k to +3V3 |  | U50.B |
| A1 Raspberry Pi Pico 2 | 32 | GP27 | IN3 | driven | U43.collector | R53 10k to +3V3 |  |  |
| A1 Raspberry Pi Pico 2 | 33 | gnd | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| A1 Raspberry Pi Pico 2 | 34 | GP28 | IN4 | driven | U44.collector | R54 10k to +3V3 |  | U51./A |
| A1 Raspberry Pi Pico 2 | 35 | ADC_VREF | (none) | open |  |  |  |  |
| A1 Raspberry Pi Pico 2 | 36 | pwr | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| A1 Raspberry Pi Pico 2 | 37 | 3V3_EN (pull-up on the module) | (none) | open |  |  |  |  |
| A1 Raspberry Pi Pico 2 | 38 | gnd | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| A1 Raspberry Pi Pico 2 | 39 | pwr | VSYS | pwr |  |  |  |  |
| A1 Raspberry Pi Pico 2 | 40 | VBUS | (none) | open |  |  |  |  |
| U10 74LVC1G123 | 1 | /A | GND | tied to GND |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U12./A, U52./A |
| U10 74LVC1G123 | 2 | B | XY_SYNC | driven (no pull: follows the driver's reset state) | A1.GP3 |  |  | U31.VI2 |
| U10 74LVC1G123 | 3 | /CLR | WD_CLR | pulled only: R11 10k to +3V3 |  | R11 10k to +3V3 |  | U12./CLR, U51./CLR |
| U10 74LVC1G123 | 4 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U10 74LVC1G123 | 5 | Q | SYNC_OK | drives U11.A |  |  |  | U11.A |
| U10 74LVC1G123 | 6 | Cext | WDS_C | pas |  |  |  |  |
| U10 74LVC1G123 | 7 | Rext/Cext | WDS_RC | pas |  | R10 30.1k to +3V3 |  |  |
| U10 74LVC1G123 | 8 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U12 74LVC1G123 | 1 | /A | GND | tied to GND |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U52./A |
| U12 74LVC1G123 | 2 | B | WD_HB | driven | A1.GP9 | R9 4.7k to GND |  |  |
| U12 74LVC1G123 | 3 | /CLR | WD_CLR | pulled only: R11 10k to +3V3 |  | R11 10k to +3V3 |  | U10./CLR, U51./CLR |
| U12 74LVC1G123 | 4 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U12 74LVC1G123 | 5 | Q | HB_OK | drives U11.B |  |  |  | U11.B |
| U12 74LVC1G123 | 6 | Cext | WDH_C | pas |  |  |  |  |
| U12 74LVC1G123 | 7 | Rext/Cext | WDH_RC | pas |  | R38 49.9k to +3V3 |  |  |
| U12 74LVC1G123 | 8 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U11 74LVC1G08 | 1 | A | SYNC_OK | driven | U10.Q |  |  |  |
| U11 74LVC1G08 | 2 | B | HB_OK | driven | U12.Q |  |  |  |
| U11 74LVC1G08 | 3 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U11 74LVC1G08 | 4 | Y | ARM | drives A1.GP14, U13.B, R13 150R to OPTO_A_A, R14 1k to LED_ARM |  |  | R13 150R to OPTO_A_A; R14 1k to LED_ARM | A1.GP14, U13.B |
| U11 74LVC1G08 | 5 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U13 74LVC1G08 | 1 | A | GATE_REQ | driven | A1.GP8 | R8 4.7k to GND |  |  |
| U13 74LVC1G08 | 2 | B | ARM | driven | U11.Y |  | R13 150R to OPTO_A_A; R14 1k to LED_ARM | A1.GP14 |
| U13 74LVC1G08 | 3 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U13 74LVC1G08 | 4 | Y | GATE_DRV | drives U52.B, U52./CLR, U54.A, U57.A |  |  |  | U52.B, U52./CLR, U54.A, U57.A |
| U13 74LVC1G08 | 5 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U2 (not fitted) AMS1117-3.3 | 3 | VIN | +5V | not fitted |  |  | R1 31.6k to BUCK_FB; R7 2.2k to LED_PWR |  |
| U2 (not fitted) AMS1117-3.3 | 2 | VOUT | +3V3_AUX | not fitted |  |  |  |  |
| U2 (not fitted) AMS1117-3.3 | 1 | GND | GND | not fitted |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| PS1 B0505S-1WR3 | 1 | -Vin | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| PS1 B0505S-1WR3 | 2 | +Vin | +5V | pwr |  |  | R1 31.6k to BUCK_FB; R7 2.2k to LED_PWR |  |
| PS1 B0505S-1WR3 | 3 | 0V | GND_H | gnd |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| PS1 B0505S-1WR3 | 4 | +Vo | +5V_H | pwr |  | R18 1k to GND_H |  |  |
| U30 AMS1117-3.3 | 3 | VIN | +5V_H | pwr |  | R18 1k to GND_H |  |  |
| U30 AMS1117-3.3 | 2 | VOUT | +3V3_H | pwr |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U30 AMS1117-3.3 | 1 | GND | GND_H | gnd |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| U31 CA-IS3740HW | 1 | VDDA | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U31 CA-IS3740HW | 2 | GNDA | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U31 CA-IS3740HW | 3 | VI1 | XY_CLK | driven (no pull: follows the driver's reset state) | A1.GP2 |  |  |  |
| U31 CA-IS3740HW | 4 | VI2 | XY_SYNC | driven (no pull: follows the driver's reset state) | A1.GP3 |  |  | U10.B |
| U31 CA-IS3740HW | 5 | VI3 | XY_X | driven (no pull: follows the driver's reset state) | A1.GP4 |  |  |  |
| U31 CA-IS3740HW | 6 | VI4 | XY_Y | driven (no pull: follows the driver's reset state) | A1.GP5 |  |  |  |
| U31 CA-IS3740HW | 7 | NC | (none) | open |  |  |  |  |
| U31 CA-IS3740HW | 8 | GNDA | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U31 CA-IS3740HW | 9 | GNDB | GND_H | gnd |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| U31 CA-IS3740HW | 10 | ENB | +3V3_H | tied to +3V3_H |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U31 CA-IS3740HW | 11 | VO4 | H_Y | drives U36.DI |  |  |  | U36.DI |
| U31 CA-IS3740HW | 12 | VO3 | H_X | drives U35.DI |  |  |  | U35.DI |
| U31 CA-IS3740HW | 13 | VO2 | H_SYNC | drives U34.DI |  |  |  | U34.DI |
| U31 CA-IS3740HW | 14 | VO1 | H_CLK | drives U33.DI |  |  |  | U33.DI |
| U31 CA-IS3740HW | 15 | GNDB | GND_H | gnd |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| U31 CA-IS3740HW | 16 | VDDB | +3V3_H | pwr |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U32 CA-IS3722HS | 1 | VDDA | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U32 CA-IS3722HS | 2 | VO1 | XY_STATUS | drives A1.GP7 |  |  |  | A1.GP7 |
| U32 CA-IS3722HS | 3 | VI2 | XY_Z | driven (no pull: follows the driver's reset state) | A1.GP6 |  |  |  |
| U32 CA-IS3722HS | 4 | GNDA | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U32 CA-IS3722HS | 5 | GNDB | GND_H | gnd |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| U32 CA-IS3722HS | 6 | VO2 | H_Z | drives nothing (test point or open) |  |  |  |  |
| U32 CA-IS3722HS | 7 | VI1 | H_STATUS | driven | U38.RO |  |  |  |
| U32 CA-IS3722HS | 8 | VDDB | +3V3_H | pwr |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U33 SP3485EN | 1 | RO | (none) | open |  |  |  |  |
| U33 SP3485EN | 2 | /RE | +3V3_H | tied to +3V3_H |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U33 SP3485EN | 3 | DE | +3V3_H | tied to +3V3_H |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U33 SP3485EN | 4 | DI | H_CLK | driven | U31.VO1 |  |  |  |
| U33 SP3485EN | 5 | GND | GND_H | gnd |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| U33 SP3485EN | 6 | A | CLK_P | pas |  |  |  |  |
| U33 SP3485EN | 7 | B | CLK_N | pas |  |  |  |  |
| U33 SP3485EN | 8 | VCC | +3V3_H | pwr |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U34 SP3485EN | 1 | RO | (none) | open |  |  |  |  |
| U34 SP3485EN | 2 | /RE | +3V3_H | tied to +3V3_H |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U34 SP3485EN | 3 | DE | +3V3_H | tied to +3V3_H |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U35./RE, U35.DE, U36./RE, U36.DE |
| U34 SP3485EN | 4 | DI | H_SYNC | driven | U31.VO2 |  |  |  |
| U34 SP3485EN | 5 | GND | GND_H | gnd |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| U34 SP3485EN | 6 | A | SYNC_P | pas |  |  |  |  |
| U34 SP3485EN | 7 | B | SYNC_N | pas |  |  |  |  |
| U34 SP3485EN | 8 | VCC | +3V3_H | pwr |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U35 SP3485EN | 1 | RO | (none) | open |  |  |  |  |
| U35 SP3485EN | 2 | /RE | +3V3_H | tied to +3V3_H |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35.DE, U36./RE, U36.DE |
| U35 SP3485EN | 3 | DE | +3V3_H | tied to +3V3_H |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U36./RE, U36.DE |
| U35 SP3485EN | 4 | DI | H_X | driven | U31.VO3 |  |  |  |
| U35 SP3485EN | 5 | GND | GND_H | gnd |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| U35 SP3485EN | 6 | A | X_P | pas |  |  |  |  |
| U35 SP3485EN | 7 | B | X_N | pas |  |  |  |  |
| U35 SP3485EN | 8 | VCC | +3V3_H | pwr |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U36 SP3485EN | 1 | RO | (none) | open |  |  |  |  |
| U36 SP3485EN | 2 | /RE | +3V3_H | tied to +3V3_H |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36.DE |
| U36 SP3485EN | 3 | DE | +3V3_H | tied to +3V3_H |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE |
| U36 SP3485EN | 4 | DI | H_Y | driven | U31.VO4 |  |  |  |
| U36 SP3485EN | 5 | GND | GND_H | gnd |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| U36 SP3485EN | 6 | A | Y_P | pas |  |  |  |  |
| U36 SP3485EN | 7 | B | Y_N | pas |  |  |  |  |
| U36 SP3485EN | 8 | VCC | +3V3_H | pwr |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U37 (not fitted) SP3485EN | 1 | RO | (none) | open |  |  |  |  |
| U37 (not fitted) SP3485EN | 2 | /RE | +3V3_H | not fitted |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U37 (not fitted) SP3485EN | 3 | DE | +3V3_H | not fitted |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U37 (not fitted) SP3485EN | 4 | DI | H_Z | not fitted | U32.VO2 |  |  |  |
| U37 (not fitted) SP3485EN | 5 | GND | GND_H | not fitted |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| U37 (not fitted) SP3485EN | 6 | A | Z_P | not fitted |  |  |  |  |
| U37 (not fitted) SP3485EN | 7 | B | Z_N | not fitted |  |  |  |  |
| U37 (not fitted) SP3485EN | 8 | VCC | +3V3_H | not fitted |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| U38 SP3485EN | 1 | RO | H_STATUS | drives U32.VI1 |  |  |  | U32.VI1 |
| U38 SP3485EN | 2 | /RE | GND_H | tied to GND_H |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38.DE, U38.DI |
| U38 SP3485EN | 3 | DE | GND_H | tied to GND_H |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DI |
| U38 SP3485EN | 4 | DI | GND_H | tied to GND_H |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE |
| U38 SP3485EN | 5 | GND | GND_H | gnd |  | R18 1k to +5V_H; R23 1M to CHASSIS | R22 680R to ST_N | U38./RE, U38.DE, U38.DI |
| U38 SP3485EN | 6 | A | ST_P | pas |  | R21 680R to +3V3_H | R20 120R to ST_N |  |
| U38 SP3485EN | 7 | B | ST_N | pas |  | R22 680R to GND_H | R20 120R to ST_P |  |
| U38 SP3485EN | 8 | VCC | +3V3_H | pwr |  |  | R19 1k to LED_HEAD; R21 680R to ST_P | U31.ENB, U33./RE, U33.DE, U34./RE, U34.DE, U35./RE, U35.DE, U36./RE, U36.DE |
| PS2 B0512S-1WR3 | 1 | -Vin | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| PS2 B0512S-1WR3 | 2 | +Vin | +5V | pwr |  |  | R1 31.6k to BUCK_FB; R7 2.2k to LED_PWR |  |
| PS2 B0512S-1WR3 | 3 | 0V | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| PS2 B0512S-1WR3 | 4 | +Vo | +12V_L | pwr |  |  |  |  |
| U22 78L05 | 3 | IN | +12V_L | pwr |  |  |  |  |
| U22 78L05 | 2 | GND | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| U22 78L05 | 1 | OUT | +5V_L | pwr |  |  | R24 2.2k to LED_LASER; R31 1k to NGATE; R32 1k to NARM; R33 10k to ARM_L | U23.ENB, U23.VI4, U20.VE, U21.VE |
| U23 CA-IS3741LW | 1 | VDDA | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U23 CA-IS3741LW | 2 | GNDA | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U23 CA-IS3741LW | 3 | VI1 | DAC_SCLK | driven (no pull: follows the driver's reset state) | A1.GP10 |  |  |  |
| U23 CA-IS3741LW | 4 | VI2 | DAC_MOSI | driven (no pull: follows the driver's reset state) | A1.GP11 |  |  |  |
| U23 CA-IS3741LW | 5 | VI3 | DAC_CS | driven (no pull: follows the driver's reset state) | A1.GP13 |  |  |  |
| U23 CA-IS3741LW | 6 | VO4 | LASER_PG | drives A1.GP12 |  |  |  | A1.GP12 |
| U23 CA-IS3741LW | 7 | ENA | +3V3 | tied to +3V3 |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U51.B |
| U23 CA-IS3741LW | 8 | GNDA | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U23 CA-IS3741LW | 9 | GNDB | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| U23 CA-IS3741LW | 10 | ENB | +5V_L | tied to +5V_L |  |  | R24 2.2k to LED_LASER; R31 1k to NGATE; R32 1k to NARM; R33 10k to ARM_L | U23.VI4, U20.VE, U21.VE |
| U23 CA-IS3741LW | 11 | VI4 | +5V_L | tied to +5V_L |  |  | R24 2.2k to LED_LASER; R31 1k to NGATE; R32 1k to NARM; R33 10k to ARM_L | U23.ENB, U20.VE, U21.VE |
| U23 CA-IS3741LW | 12 | VO3 | L_CS | drives U24./SYNC |  |  |  | U24./SYNC |
| U23 CA-IS3741LW | 13 | VO2 | L_MOSI | drives U24.DIN |  |  |  | U24.DIN |
| U23 CA-IS3741LW | 14 | VO1 | L_SCLK | drives U24.SCLK |  |  |  | U24.SCLK |
| U23 CA-IS3741LW | 15 | GNDB | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| U23 CA-IS3741LW | 16 | VDDB | +5V_L | pwr |  |  | R24 2.2k to LED_LASER; R31 1k to NGATE; R32 1k to NARM; R33 10k to ARM_L | U23.ENB, U23.VI4, U20.VE, U21.VE |
| U24 DAC8551IADGKR | 1 | VDD | +5V_L | pwr |  |  | R24 2.2k to LED_LASER; R31 1k to NGATE; R32 1k to NARM; R33 10k to ARM_L | U23.ENB, U23.VI4, U20.VE, U21.VE |
| U24 DAC8551IADGKR | 2 | VREF | VREF_2V5 | an |  |  |  |  |
| U24 DAC8551IADGKR | 3 | VFB | DAC_OUT | an |  |  | R26 1.00k to OPA_IN |  |
| U24 DAC8551IADGKR | 4 | VOUT | DAC_OUT | an |  |  | R26 1.00k to OPA_IN |  |
| U24 DAC8551IADGKR | 5 | /SYNC | L_CS | driven | U23.VO3 |  |  |  |
| U24 DAC8551IADGKR | 6 | SCLK | L_SCLK | driven | U23.VO1 |  |  |  |
| U24 DAC8551IADGKR | 7 | DIN | L_MOSI | driven | U23.VO2 |  |  |  |
| U24 DAC8551IADGKR | 8 | GND | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| U25 REF3025 | 1 | IN | +5V_L | pwr |  |  | R24 2.2k to LED_LASER; R31 1k to NGATE; R32 1k to NARM; R33 10k to ARM_L | U23.ENB, U23.VI4, U20.VE, U21.VE |
| U25 REF3025 | 2 | OUT | VREF_2V5 | an |  |  |  |  |
| U25 REF3025 | 3 | GND | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| Q1 2N7002 | 1 | gate | NARM | driven | U21.VO | R32 1k to +5V_L |  | Q2.gate |
| Q1 2N7002 | 2 | source | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| Q1 2N7002 | 3 | drain | OPA_IN | NO PULL-UP |  |  | R26 1.00k to DAC_OUT |  |
| U26 OPA197IDR | 1 | NC | (none) | open |  |  |  |  |
| U26 OPA197IDR | 2 | -IN | OPA_FB | an |  | R28 10.0k to GND_L | R27 30.1k to OPA_OUT |  |
| U26 OPA197IDR | 3 | +IN | OPA_IN | an | Q1.drain |  | R26 1.00k to DAC_OUT |  |
| U26 OPA197IDR | 4 | V- | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| U26 OPA197IDR | 5 | NC | (none) | open |  |  |  |  |
| U26 OPA197IDR | 6 | OUT | OPA_OUT | an |  |  | R27 30.1k to OPA_FB; R29 49.9R to AOUT |  |
| U26 OPA197IDR | 7 | V+ | +12V_L | pwr |  |  |  |  |
| U26 OPA197IDR | 8 | NC | (none) | open |  |  |  |  |
| U20 6N137S-TA1-L | 1 | NC | (none) | open |  |  |  |  |
| U20 6N137S-TA1-L | 2 | anode | OPTO_G_A | led |  |  | R12 150R to GATE_FINAL |  |
| U20 6N137S-TA1-L | 3 | cathode | GND | led |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U20 6N137S-TA1-L | 4 | NC | (none) | open |  |  |  |  |
| U20 6N137S-TA1-L | 5 | GND | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| U20 6N137S-TA1-L | 6 | VO | NGATE | pull-up R31 1k to +5V_L |  | R31 1k to +5V_L |  | U27.IN- |
| U20 6N137S-TA1-L | 7 | VE | +5V_L | tied to +5V_L |  |  | R24 2.2k to LED_LASER; R31 1k to NGATE; R32 1k to NARM; R33 10k to ARM_L | U23.ENB, U23.VI4, U21.VE |
| U20 6N137S-TA1-L | 8 | VCC | +5V_L | pwr |  |  | R24 2.2k to LED_LASER; R31 1k to NGATE; R32 1k to NARM; R33 10k to ARM_L | U23.ENB, U23.VI4, U20.VE, U21.VE |
| U21 6N137S-TA1-L | 1 | NC | (none) | open |  |  |  |  |
| U21 6N137S-TA1-L | 2 | anode | OPTO_A_A | led |  |  | R13 150R to ARM |  |
| U21 6N137S-TA1-L | 3 | cathode | GND | led |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U21 6N137S-TA1-L | 4 | NC | (none) | open |  |  |  |  |
| U21 6N137S-TA1-L | 5 | GND | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| U21 6N137S-TA1-L | 6 | VO | NARM | pull-up R32 1k to +5V_L |  | R32 1k to +5V_L |  | Q1.gate, Q2.gate |
| U21 6N137S-TA1-L | 7 | VE | +5V_L | tied to +5V_L |  |  | R24 2.2k to LED_LASER; R31 1k to NGATE; R32 1k to NARM; R33 10k to ARM_L | U23.ENB, U23.VI4, U20.VE |
| U21 6N137S-TA1-L | 8 | VCC | +5V_L | pwr |  |  | R24 2.2k to LED_LASER; R31 1k to NGATE; R32 1k to NARM; R33 10k to ARM_L | U23.ENB, U23.VI4, U20.VE, U21.VE |
| Q2 BSS138P | 1 | gate | NARM | driven | U21.VO | R32 1k to +5V_L |  | Q1.gate |
| Q2 BSS138P | 2 | source | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| Q2 BSS138P | 3 | drain | ARM_L | pull-up R33 10k to +5V_L |  | R33 10k to +5V_L |  | U27.IN+ |
| U27 UCC27517DBVR | 1 | VDD | +12V_L | pwr |  |  |  |  |
| U27 UCC27517DBVR | 2 | GND | GND_L | gnd |  |  | R28 10.0k to OPA_FB; R30 100k to AOUT; R35 10k to GATE_OUT |  |
| U27 UCC27517DBVR | 3 | IN+ | ARM_L | driven | Q2.drain | R33 10k to +5V_L |  |  |
| U27 UCC27517DBVR | 4 | IN- | NGATE | driven | U20.VO | R31 1k to +5V_L |  |  |
| U27 UCC27517DBVR | 5 | OUT | GATE_DRV_L | drives R34 100R to GATE_OUT, R36 4.7k to LED_GATE_L |  |  | R34 100R to GATE_OUT; R36 4.7k to LED_GATE_L |  |
| U41 EL357N(A) | 1 | anode | FL1 | led |  |  |  |  |
| U41 EL357N(A) | 2 | cathode | 0V_F | led |  |  |  |  |
| U41 EL357N(A) | 3 | emitter | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U41 EL357N(A) | 4 | collector | IN1 | pull-up R51 10k to +3V3 |  | R51 10k to +3V3 |  | A1.GP22, U50.A |
| U42 EL357N(A) | 1 | anode | FL2 | led |  |  |  |  |
| U42 EL357N(A) | 2 | cathode | 0V_F | led |  |  |  |  |
| U42 EL357N(A) | 3 | emitter | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U42 EL357N(A) | 4 | collector | IN2 | pull-up R52 10k to +3V3 |  | R52 10k to +3V3 |  | A1.GP26, U50.B |
| U43 EL357N(A) | 1 | anode | FL3 | led |  |  |  |  |
| U43 EL357N(A) | 2 | cathode | 0V_F | led |  |  |  |  |
| U43 EL357N(A) | 3 | emitter | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U43 EL357N(A) | 4 | collector | IN3 | pull-up R53 10k to +3V3 |  | R53 10k to +3V3 |  | A1.GP27 |
| U44 EL357N(A) | 1 | anode | FL4 | led |  |  | R44 470R to FIN4 |  |
| U44 EL357N(A) | 2 | cathode | 0V_F | led |  |  |  |  |
| U44 EL357N(A) | 3 | emitter | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U44 EL357N(A) | 4 | collector | IN4 | pull-up R54 10k to +3V3 |  | R54 10k to +3V3 |  | A1.GP28, U51./A |
| U50 74LVC1G02 | 1 | A | IN1 | driven | U41.collector | R51 10k to +3V3 |  | A1.GP22 |
| U50 74LVC1G02 | 2 | B | IN2 | driven | U42.collector | R52 10k to +3V3 |  | A1.GP26 |
| U50 74LVC1G02 | 3 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U50 74LVC1G02 | 4 | Y | P1_OK | drives U55.A, R67 1k to LED_P1 |  |  | R67 1k to LED_P1 | U55.A |
| U50 74LVC1G02 | 5 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U51 74LVC1G123 | 1 | /A | IN4 | driven | U44.collector | R54 10k to +3V3 |  | A1.GP28 |
| U51 74LVC1G123 | 2 | B | +3V3 | tied to +3V3 |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA |
| U51 74LVC1G123 | 3 | /CLR | WD_CLR | pulled only: R11 10k to +3V3 |  | R11 10k to +3V3 |  | U10./CLR, U12./CLR |
| U51 74LVC1G123 | 4 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U51 74LVC1G123 | 5 | Q | P2_OK | drives U55.B, R65 1k to HOST_RB, R68 1k to LED_P2 |  |  | R65 1k to HOST_RB; R68 1k to LED_P2 | U55.B |
| U51 74LVC1G123 | 6 | Cext | HBP_C | pas |  |  |  |  |
| U51 74LVC1G123 | 7 | Rext/Cext | HBP_RC | pas |  | R60 249k to +3V3 |  |  |
| U51 74LVC1G123 | 8 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U52 74LVC1G123 | 1 | /A | GND | tied to GND |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A |
| U52 74LVC1G123 | 2 | B | GATE_DRV | driven | U13.Y |  |  | U52./CLR, U54.A, U57.A |
| U52 74LVC1G123 | 3 | /CLR | GATE_DRV | driven | U13.Y |  |  | U52.B, U54.A, U57.A |
| U52 74LVC1G123 | 4 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U52 74LVC1G123 | 5 | Q | DWELL_WIN | drives U53.1A, U57.B |  |  |  | U53.1A, U57.B |
| U52 74LVC1G123 | 6 | Cext | DW_C | pas |  |  |  |  |
| U52 74LVC1G123 | 7 | Rext/Cext | DW_RC | pas |  | R61 100k to +3V3 |  |  |
| U52 74LVC1G123 | 8 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U53 74LVC3G14 | 1 | 1A | DWELL_WIN | driven | U52.Q |  |  | U57.B |
| U53 74LVC3G14 | 7 | 1Y | NDWELL | drives U54.B |  |  |  | U54.B |
| U53 74LVC3G14 | 3 | 2A | BTN_RC | pulled only: R63 10k to +3V3 |  | R63 10k to +3V3 |  |  |
| U53 74LVC3G14 | 5 | 2Y | BTN | drives U56.CP |  |  |  | U56.CP |
| U53 74LVC3G14 | 6 | 3A | FAULT_F | driven |  |  | R62 1k to FAULT_RAW |  |
| U53 74LVC3G14 | 2 | 3Y | NFAULT | drives U55.C |  |  |  | U55.C |
| U53 74LVC3G14 | 4 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U53 74LVC3G14 | 8 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U54 74LVC1G08 | 1 | A | GATE_DRV | driven | U13.Y |  |  | U52.B, U52./CLR, U57.A |
| U54 74LVC1G08 | 2 | B | NDWELL | driven | U53.1Y |  |  |  |
| U54 74LVC1G08 | 3 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U54 74LVC1G08 | 4 | Y | FAULT_RAW | drives R62 1k to FAULT_F |  |  | R62 1k to FAULT_F |  |
| U54 74LVC1G08 | 5 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U55 74LVC1G11 | 1 | A | P1_OK | driven | U50.Y |  | R67 1k to LED_P1 |  |
| U55 74LVC1G11 | 2 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U55 74LVC1G11 | 3 | B | P2_OK | driven | U51.Q |  | R65 1k to HOST_RB; R68 1k to LED_P2 |  |
| U55 74LVC1G11 | 4 | Y | PERMITS_OK | drives U56.D, U56./MR |  |  |  | U56.D, U56./MR |
| U55 74LVC1G11 | 5 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U55 74LVC1G11 | 6 | C | NFAULT | driven | U53.3Y |  |  |  |
| U56 74LVC1G175 | 1 | CP | BTN | driven | U53.2Y |  |  |  |
| U56 74LVC1G175 | 2 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U56 74LVC1G175 | 3 | D | PERMITS_OK | driven | U55.Y |  |  | U56./MR |
| U56 74LVC1G175 | 4 | Q | PERMIT | drives U57.C, R64 1k to PERMIT_RB, R69 1k to LED_PERMIT |  |  | R64 1k to PERMIT_RB; R69 1k to LED_PERMIT | U57.C |
| U56 74LVC1G175 | 5 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U56 74LVC1G175 | 6 | /MR | PERMITS_OK | driven | U55.Y |  |  | U56.D |
| U57 74LVC1G11 | 1 | A | GATE_DRV | driven | U13.Y |  |  | U52.B, U52./CLR, U54.A |
| U57 74LVC1G11 | 2 | GND | GND | gnd |  | R37 0R to CHASSIS_E | R2 10k to BUCK_FB; R3 31.6k to BUCK_RON; R5 13.7k to BUCK_EN; R8 4.7k to GATE_REQ; R9 4.7k to WD_HB | U10./A, U12./A, U52./A |
| U57 74LVC1G11 | 3 | B | DWELL_WIN | driven | U52.Q |  |  | U53.1A |
| U57 74LVC1G11 | 4 | Y | GATE_FINAL | drives R12 150R to OPTO_G_A, R15 1k to LED_GATE, R17 47R to AUX2 |  |  | R12 150R to OPTO_G_A; R15 1k to LED_GATE; R17 47R to AUX2 |  |
| U57 74LVC1G11 | 5 | VCC | +3V3 | pwr |  |  | R11 10k to WD_CLR; R10 30.1k to WDS_RC; R38 49.9k to WDH_RC; R51 10k to IN1; R52 10k to IN2; R53 10k to IN3; R54 10k to IN4; R60 249k to HBP_RC; R61 100k to DW_RC; R63 10k to BTN_RC; R66 10k to SERVICE | U23.ENA, U51.B |
| U57 74LVC1G11 | 6 | C | PERMIT | driven | U56.Q |  | R64 1k to PERMIT_RB; R69 1k to LED_PERMIT |  |

## Connector pins

| Connector | Pin | Net | What is on the net |
|---|---|---|---|
| J1 24 V in | 1 | +24V_IN | F1 |
| J1 24 V in | 2 | GND | U10./A, U12./A, U52./A, R37 0R to CHASSIS_E, R2 10k to BUCK_FB, R3 31.6k to BUCK_RON, R5 13.7k to BUCK_EN, R8 4.7k to GATE_REQ, R9 4.7k to WD_HB, D2, C1, C2, C3, U1.GND, U1.pad, C4, C5, D4, C51 (not fitted), C10, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, C15, U10.GND, C16, U12.GND, C53, U11.GND, C17, U13.GND, C54, D6, D5, J7 (not fitted), J7 (not fitted), U2 (not fitted), C12 (not fitted), C13 (not fitted), J6 (not fitted), J6 (not fitted), PS1.-Vin, C18, U31.GNDA, U31.GNDA, C22, U32.GNDA, C24, PS2.-Vin, C33, U23.GNDA, U23.GNDA, C37, U20.cathode, U21.cathode, U41.emitter, U42.emitter, U43.emitter, U44.emitter, U50.GND, C65, U51.GND, C66, U52.GND, C67, U53.GND, C68, U54.GND, C69, C63, U55.GND, C70, U56.GND, C71, U57.GND, C72, C64, SW2, J9, JP1, D60, D61, D62 |
| J7 AUX (not fitted) | 1 | AUX1 | R16 47R to AUX1_RAW |
| J7 AUX (not fitted) | 2 | AUX2 | R17 47R to GATE_FINAL |
| J7 AUX (not fitted) | 3 | GND | U10./A, U12./A, U52./A, R37 0R to CHASSIS_E, R2 10k to BUCK_FB, R3 31.6k to BUCK_RON, R5 13.7k to BUCK_EN, R8 4.7k to GATE_REQ, R9 4.7k to WD_HB, J1, D2, C1, C2, C3, U1.GND, U1.pad, C4, C5, D4, C51 (not fitted), C10, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, C15, U10.GND, C16, U12.GND, C53, U11.GND, C17, U13.GND, C54, D6, D5, J7 (not fitted), U2 (not fitted), C12 (not fitted), C13 (not fitted), J6 (not fitted), J6 (not fitted), PS1.-Vin, C18, U31.GNDA, U31.GNDA, C22, U32.GNDA, C24, PS2.-Vin, C33, U23.GNDA, U23.GNDA, C37, U20.cathode, U21.cathode, U41.emitter, U42.emitter, U43.emitter, U44.emitter, U50.GND, C65, U51.GND, C66, U52.GND, C67, U53.GND, C68, U54.GND, C69, C63, U55.GND, C70, U56.GND, C71, U57.GND, C72, C64, SW2, J9, JP1, D60, D61, D62 |
| J7 AUX (not fitted) | 4 | GND | U10./A, U12./A, U52./A, R37 0R to CHASSIS_E, R2 10k to BUCK_FB, R3 31.6k to BUCK_RON, R5 13.7k to BUCK_EN, R8 4.7k to GATE_REQ, R9 4.7k to WD_HB, J1, D2, C1, C2, C3, U1.GND, U1.pad, C4, C5, D4, C51 (not fitted), C10, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, C15, U10.GND, C16, U12.GND, C53, U11.GND, C17, U13.GND, C54, D6, D5, J7 (not fitted), U2 (not fitted), C12 (not fitted), C13 (not fitted), J6 (not fitted), J6 (not fitted), PS1.-Vin, C18, U31.GNDA, U31.GNDA, C22, U32.GNDA, C24, PS2.-Vin, C33, U23.GNDA, U23.GNDA, C37, U20.cathode, U21.cathode, U41.emitter, U42.emitter, U43.emitter, U44.emitter, U50.GND, C65, U51.GND, C66, U52.GND, C67, U53.GND, C68, U54.GND, C69, C63, U55.GND, C70, U56.GND, C71, U57.GND, C72, C64, SW2, J9, JP1, D60, D61, D62 |
| J6 W5500 module (not fitted) | 1 | +3V3_AUX | U2 (not fitted), C13 (not fitted) |
| J6 W5500 module (not fitted) | 2 | GND | U10./A, U12./A, U52./A, R37 0R to CHASSIS_E, R2 10k to BUCK_FB, R3 31.6k to BUCK_RON, R5 13.7k to BUCK_EN, R8 4.7k to GATE_REQ, R9 4.7k to WD_HB, J1, D2, C1, C2, C3, U1.GND, U1.pad, C4, C5, D4, C51 (not fitted), C10, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, C15, U10.GND, C16, U12.GND, C53, U11.GND, C17, U13.GND, C54, D6, D5, J7 (not fitted), J7 (not fitted), U2 (not fitted), C12 (not fitted), C13 (not fitted), J6 (not fitted), PS1.-Vin, C18, U31.GNDA, U31.GNDA, C22, U32.GNDA, C24, PS2.-Vin, C33, U23.GNDA, U23.GNDA, C37, U20.cathode, U21.cathode, U41.emitter, U42.emitter, U43.emitter, U44.emitter, U50.GND, C65, U51.GND, C66, U52.GND, C67, U53.GND, C68, U54.GND, C69, C63, U55.GND, C70, U56.GND, C71, U57.GND, C72, C64, SW2, J9, JP1, D60, D61, D62 |
| J6 W5500 module (not fitted) | 3 | ETH_SCK | A1.GP18 |
| J6 W5500 module (not fitted) | 4 | ETH_MOSI | A1.GP19 |
| J6 W5500 module (not fitted) | 5 | ETH_MISO | A1.GP16 |
| J6 W5500 module (not fitted) | 6 | ETH_CS | A1.GP17 |
| J6 W5500 module | 7 | (none) | |
| J6 W5500 module (not fitted) | 8 | ETH_RST | A1.GP21 |
| J6 W5500 module (not fitted) | 9 | +5V | R1 31.6k to BUCK_FB, R7 2.2k to LED_PWR, L1, C7, C4, C5, D3, U2 (not fitted), C12 (not fitted), PS1.+Vin, C18, PS2.+Vin, C33 |
| J6 W5500 module (not fitted) | 10 | GND | U10./A, U12./A, U52./A, R37 0R to CHASSIS_E, R2 10k to BUCK_FB, R3 31.6k to BUCK_RON, R5 13.7k to BUCK_EN, R8 4.7k to GATE_REQ, R9 4.7k to WD_HB, J1, D2, C1, C2, C3, U1.GND, U1.pad, C4, C5, D4, C51 (not fitted), C10, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, C15, U10.GND, C16, U12.GND, C53, U11.GND, C17, U13.GND, C54, D6, D5, J7 (not fitted), J7 (not fitted), U2 (not fitted), C12 (not fitted), C13 (not fitted), J6 (not fitted), PS1.-Vin, C18, U31.GNDA, U31.GNDA, C22, U32.GNDA, C24, PS2.-Vin, C33, U23.GNDA, U23.GNDA, C37, U20.cathode, U21.cathode, U41.emitter, U42.emitter, U43.emitter, U44.emitter, U50.GND, C65, U51.GND, C66, U52.GND, C67, U53.GND, C68, U54.GND, C69, C63, U55.GND, C70, U56.GND, C71, U57.GND, C72, C64, SW2, J9, JP1, D60, D61, D62 |
| J2 DB-25 female (XY2-100) | 0 | CHASSIS | R23 1M to GND_H, C32, MH2 |
| J2 DB-25 female (XY2-100) | 1 | CLK_N | U33.B, D20 |
| J2 DB-25 female (XY2-100) | 14 | CLK_P | U33.A, D20 |
| J2 DB-25 female (XY2-100) | 2 | SYNC_N | U34.B, D21 |
| J2 DB-25 female (XY2-100) | 15 | SYNC_P | U34.A, D21 |
| J2 DB-25 female (XY2-100) | 3 | X_N | U35.B, D22 |
| J2 DB-25 female (XY2-100) | 16 | X_P | U35.A, D22 |
| J2 DB-25 female (XY2-100) | 4 | Y_N | U36.B, D23 |
| J2 DB-25 female (XY2-100) | 17 | Y_P | U36.A, D23 |
| J2 DB-25 female (XY2-100) | 5 | Z_N | U37 (not fitted), D24 (not fitted) |
| J2 DB-25 female (XY2-100) | 18 | Z_P | U37 (not fitted), D24 (not fitted) |
| J2 DB-25 female (XY2-100) | 6 | ST_N | R22 680R to GND_H, R20 120R to ST_P, U38.B, D25 |
| J2 DB-25 female (XY2-100) | 19 | ST_P | R21 680R to +3V3_H, R20 120R to ST_N, U38.A, D25 |
| J2 DB-25 female (XY2-100) | 7 | (none) | |
| J2 DB-25 female (XY2-100) | 8 | (none) | |
| J2 DB-25 female (XY2-100) | 9 | (none) | |
| J2 DB-25 female (XY2-100) | 10 | (none) | |
| J2 DB-25 female (XY2-100) | 11 | (none) | |
| J2 DB-25 female (XY2-100) | 12 | (none) | |
| J2 DB-25 female (XY2-100) | 13 | (none) | |
| J2 DB-25 female (XY2-100) | 20 | (none) | |
| J2 DB-25 female (XY2-100) | 21 | (none) | |
| J2 DB-25 female (XY2-100) | 22 | (none) | |
| J2 DB-25 female (XY2-100) | 23 | (none) | |
| J2 DB-25 female (XY2-100) | 24 | (none) | |
| J2 DB-25 female (XY2-100) | 25 | (none) | |
| J3 Laser | 1 | GATE_OUT | R35 10k to GND_L, R34 100R to GATE_DRV_L, D11, C79 (not fitted) |
| J3 Laser | 2 | GND_L | R28 10.0k to OPA_FB, R30 100k to AOUT, R35 10k to GATE_OUT, PS2.0V, C34, U22.GND, C35, C36, D8, U23.GNDB, U23.GNDB, C38, U24.GND, C39, C40, U25.GND, C41, C42, C43, Q1.source, U26.V-, C45, C46, D10, U20.GND, C47, U21.GND, C48, Q2.source, U27.GND, C49, C50, D11, C79 (not fitted), D9, J3 |
| J3 Laser | 3 | AOUT | R30 100k to GND_L, R29 49.9R to OPA_OUT, D10 |
| J3 Laser | 4 | GND_L | R28 10.0k to OPA_FB, R30 100k to AOUT, R35 10k to GATE_OUT, PS2.0V, C34, U22.GND, C35, C36, D8, U23.GNDB, U23.GNDB, C38, U24.GND, C39, C40, U25.GND, C41, C42, C43, Q1.source, U26.V-, C45, C46, D10, U20.GND, C47, U21.GND, C48, Q2.source, U27.GND, C49, C50, D11, C79 (not fitted), D9, J3 |
| J4 Status in | 1 | FIN1 | R41 4.7k to FA1 |
| J4 Status in | 2 | FIN2 | R42 4.7k to FA2 |
| J4 Status in | 3 | FIN3 | R43 4.7k to FA3 |
| J4 Status in | 4 | FIN4 | R44 470R to FL4 |
| J4 Status in | 5 | 0V_F | D51, U41.cathode, D52, U42.cathode, D53, U43.cathode, D54, U44.cathode |
| J9 RESET (panel) | 1 | BTN_RC | U53.2A, R63 10k to +3V3, C64, SW2 |
| J9 RESET (panel) | 2 | GND | U10./A, U12./A, U52./A, R37 0R to CHASSIS_E, R2 10k to BUCK_FB, R3 31.6k to BUCK_RON, R5 13.7k to BUCK_EN, R8 4.7k to GATE_REQ, R9 4.7k to WD_HB, J1, D2, C1, C2, C3, U1.GND, U1.pad, C4, C5, D4, C51 (not fitted), C10, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, A1.gnd, C15, U10.GND, C16, U12.GND, C53, U11.GND, C17, U13.GND, C54, D6, D5, J7 (not fitted), J7 (not fitted), U2 (not fitted), C12 (not fitted), C13 (not fitted), J6 (not fitted), J6 (not fitted), PS1.-Vin, C18, U31.GNDA, U31.GNDA, C22, U32.GNDA, C24, PS2.-Vin, C33, U23.GNDA, U23.GNDA, C37, U20.cathode, U21.cathode, U41.emitter, U42.emitter, U43.emitter, U44.emitter, U50.GND, C65, U51.GND, C66, U52.GND, C67, U53.GND, C68, U54.GND, C69, C63, U55.GND, C70, U56.GND, C71, U57.GND, C72, C64, SW2, JP1, D60, D61, D62 |
