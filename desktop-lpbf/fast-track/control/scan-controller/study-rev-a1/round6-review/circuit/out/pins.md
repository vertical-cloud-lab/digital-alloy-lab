<!-- written by checks/pins.py -->
85 input pins on fitted ICs checked; 0 bad, 8 notes.

- **note**: U33 pin 1 (O) has no net
- **note**: U34 pin 1 (O) has no net
- **note**: U35 pin 1 (O) has no net
- **note**: U36 pin 1 (O) has no net
- **note**: A1 pin 21 (input) on ETH_MISO: no driver and no resistor to a rail (everything else on this net is not fitted)
- **note**: Pico pin 10 (XY_STATUS) sits directly on the output of U32.2: if firmware ever made it an output the two would fight
- **note**: Pico pin 16 (LASER_PG) sits directly on the output of U23.6: if firmware ever made it an output the two would fight
- **note**: Pico pin 19 (ARM) sits directly on the output of U11.4: if firmware ever made it an output the two would fight

| Part | Pin | Net | How it gets its level |
|---|---|---|---|
| A1 | 1 | PERMIT_RB | through a resistor from PERMIT (U56.4) |
| A1 | 2 | SERVICE | resistor to +3V3 |
| A1 | 10 | XY_STATUS | driven by U32.2 |
| A1 | 16 | LASER_PG | driven by U23.6 |
| A1 | 19 | ARM | driven by U11.4 |
| A1 | 21 | ETH_MISO | FLOATING (option not fitted) |
| A1 | 26 | HOST_RB | through a resistor from P2_OK (U51.5) |
| A1 | 29 | IN1 | driven by U41.4 + resistor to +3V3 |
| A1 | 31 | IN2 | driven by U42.4 + resistor to +3V3 |
| A1 | 32 | IN3 | driven by U43.4 + resistor to +3V3 |
| A1 | 34 | IN4 | driven by U44.4 + resistor to +3V3 |
| Q1 | 1 | NARM | driven by U21.6 + resistor to +5V_L |
| U1 | 3 | BUCK_EN | resistor to +24V, GND |
| U1 | 5 | BUCK_FB | resistor to +5V, GND |
| U10 | 1 | GND | tied to GND + resistor to CHASSIS_E + through a resistor from GATE_REQ (A1.11), WD_HB (A1.12) |
| U10 | 2 | XY_SYNC | driven by A1.5 |
| U10 | 3 | WD_CLR | resistor to +3V3 |
| U11 | 1 | SYNC_OK | driven by U10.5 |
| U11 | 2 | HB_OK | driven by U12.5 |
| U12 | 1 | GND | tied to GND + resistor to CHASSIS_E + through a resistor from GATE_REQ (A1.11), WD_HB (A1.12) |
| U12 | 2 | WD_HB | driven by A1.12 + resistor to GND |
| U12 | 3 | WD_CLR | resistor to +3V3 |
| U13 | 1 | GATE_REQ | driven by A1.11 + resistor to GND |
| U13 | 2 | ARM | driven by U11.4 |
| U20 | 1 | GATE_IN | resistor to GND + through a resistor from GATE_FINAL (U57.4) |
| U21 | 7 | +5V_L | tied to +5V_L + through a resistor from NARM (U21.6) |
| U23 | 3 | DAC_SCLK | driven by A1.14 |
| U23 | 4 | DAC_MOSI | driven by A1.15 |
| U23 | 5 | DAC_CS | driven by A1.17 |
| U23 | 7 | +3V3 | tied to +3V3 + through a resistor from IN1 (U41.4), IN2 (U42.4), IN3 (U43.4), IN4 (U44.4) |
| U23 | 10 | +5V_L | tied to +5V_L + through a resistor from NARM (U21.6) |
| U23 | 11 | +5V_L | tied to +5V_L + through a resistor from NARM (U21.6) |
| U24 | 2 | VREF_2V5 | driven by U25.2 |
| U24 | 3 | DAC_OUT | driven by U24.4 |
| U24 | 5 | L_CS | driven by U23.12 |
| U24 | 6 | L_SCLK | driven by U23.14 |
| U24 | 7 | L_MOSI | driven by U23.13 |
| U26 | 2 | OPA_FB | resistor to GND_L + through a resistor from OPA_OUT (U26.6) |
| U26 | 3 | OPA_IN | through a resistor from DAC_OUT (U24.4) |
| U27 | 3 | GATE_L | resistor to GND_L + through a resistor from GATE_ISO_OUT (U20.7) |
| U27 | 4 | NARM | driven by U21.6 + resistor to +5V_L |
| U31 | 3 | XY_CLK | driven by A1.4 |
| U31 | 4 | XY_SYNC | driven by A1.5 |
| U31 | 5 | XY_X | driven by A1.6 |
| U31 | 6 | XY_Y | driven by A1.7 |
| U31 | 10 | +3V3_H | tied to +3V3_H |
| U32 | 3 | XY_Z | driven by A1.9 |
| U32 | 7 | H_STATUS | driven by U38.1 |
| U33 | 2 | +3V3_H | tied to +3V3_H |
| U33 | 3 | +3V3_H | tied to +3V3_H |
| U33 | 4 | H_CLK | driven by U31.14 |
| U34 | 2 | +3V3_H | tied to +3V3_H |
| U34 | 3 | +3V3_H | tied to +3V3_H |
| U34 | 4 | H_SYNC | driven by U31.13 |
| U35 | 2 | +3V3_H | tied to +3V3_H |
| U35 | 3 | +3V3_H | tied to +3V3_H |
| U35 | 4 | H_X | driven by U31.12 |
| U36 | 2 | +3V3_H | tied to +3V3_H |
| U36 | 3 | +3V3_H | tied to +3V3_H |
| U36 | 4 | H_Y | driven by U31.11 |
| U38 | 2 | GND_H | tied to GND_H + resistor to +5V_H, CHASSIS |
| U38 | 3 | GND_H | tied to GND_H + resistor to +5V_H, CHASSIS |
| U38 | 4 | GND_H | tied to GND_H + resistor to +5V_H, CHASSIS |
| U50 | 1 | IN1 | driven by U41.4 + resistor to +3V3 |
| U50 | 2 | IN2 | driven by U42.4 + resistor to +3V3 |
| U51 | 1 | IN4 | driven by U44.4 + resistor to +3V3 |
| U51 | 2 | +3V3 | tied to +3V3 + through a resistor from IN1 (U41.4), IN2 (U42.4), IN3 (U43.4), IN4 (U44.4) |
| U51 | 3 | WD_CLR | resistor to +3V3 |
| U52 | 1 | GND | tied to GND + resistor to CHASSIS_E + through a resistor from GATE_REQ (A1.11), WD_HB (A1.12) |
| U52 | 2 | GATE_DRV | driven by U13.4 |
| U52 | 3 | GATE_DRV | driven by U13.4 |
| U53 | 1 | DWELL_WIN | driven by U52.5 |
| U53 | 3 | BTN_RC | resistor to +3V3 |
| U53 | 6 | FAULT_F | through a resistor from FAULT_RAW (U54.4) |
| U54 | 1 | GATE_DRV | driven by U13.4 |
| U54 | 2 | NDWELL | driven by U53.7 |
| U55 | 1 | P1_OK | driven by U50.4 |
| U55 | 3 | P2_OK | driven by U51.5 |
| U55 | 6 | NFAULT | driven by U53.2 |
| U56 | 1 | BTN | driven by U53.5 |
| U56 | 3 | PERMITS_OK | driven by U55.4 |
| U56 | 6 | PERMITS_OK | driven by U55.4 |
| U57 | 1 | GATE_DRV | driven by U13.4 |
| U57 | 3 | DWELL_WIN | driven by U52.5 |
| U57 | 6 | PERMIT | driven by U56.4 |
