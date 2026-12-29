# Round 4 board: every part's pads, pin functions and nets

Written by `checks/extract_board.py` + this table step from `round4/scan-controller.kicad_pcb` (KiCad 9.0.8 loader) and a fresh
`kicad-cli sch export netlist` of `round4/scan-controller.kicad_sch`. Pad positions `lx, ly` are in the footprint's own frame
(mm, KiCad convention: +x right, +y DOWN, before the part's rotation on the board). `x, y` are board coordinates (mm, +y down).


## A1: Raspberry Pi Pico 2  (LCSC C41407547)  footprint `Module:RaspberryPi_Pico_SMD`

- A1: at (139.2, 15.5) rot -90 deg, F.Cu; MPN field `SC1631 (Pico 2)`; 3D model `${KICAD9_3DMODEL_DIR}/Module.3dshapes/RaspberryPi_Pico.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at A1 |
|---|---|---|---|---|---|---|---|
| (none) | -8.89 | -24.13 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | -21.59 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | -19.05 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | -16.51 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | -13.97 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | -11.43 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | -8.89 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | -6.35 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | -3.81 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | -1.27 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | 1.27 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | 3.81 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | 6.35 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | 8.89 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | 11.43 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | 13.97 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | 16.51 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | 19.05 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | 21.59 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -8.89 | 24.13 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | -2.725 | -24.0 | 1.1x1.8 Oval |  | SMD |  | (no net) |
| (none) | -2.54 | 23.9 | 2.2x3.8 Rect |  | SMD |  | (no net) |
| (none) | -2.425 | -20.97 | 1.05x1.45 Oval |  | SMD |  | (no net) |
| (none) | -0.0 | 23.9 | 2.2x3.8 Rect |  | SMD |  | (no net) |
| (none) | 2.425 | -20.97 | 1.05x1.45 Oval |  | SMD |  | (no net) |
| (none) | 2.54 | 23.9 | 2.2x3.8 Rect |  | SMD |  | (no net) |
| (none) | 2.725 | -24.0 | 1.1x1.8 Oval |  | SMD |  | (no net) |
| (none) | 8.89 | -24.13 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | -21.59 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | -19.05 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | -16.51 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | -13.97 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | -11.43 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | -8.89 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | -6.35 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | -3.81 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | -1.27 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | 1.27 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | 3.81 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | 6.35 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | 8.89 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | 11.43 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | 13.97 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | 16.51 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | 19.05 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | 21.59 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| (none) | 8.89 | 24.13 | 3.8x2.2 Rect |  | SMD |  | (no net) |
| 1 | -9.69 | -24.13 | 1.6x0.8 CustomShape |  | SMD | GPIO0 | PERMIT_RB |
| 2 | -9.69 | -21.59 | 3.2x1.6 Roundrect |  | SMD | GPIO1 | SERVICE |
| 3 | -9.69 | -19.05 | 1.6x0.8 CustomShape |  | SMD | GND | GND |
| 4 | -9.69 | -16.51 | 3.2x1.6 Roundrect |  | SMD | GPIO2 | XY_CLK |
| 5 | -9.69 | -13.97 | 3.2x1.6 Roundrect |  | SMD | GPIO3 | XY_SYNC |
| 6 | -9.69 | -11.43 | 3.2x1.6 Roundrect |  | SMD | GPIO4 | XY_X |
| 7 | -9.69 | -8.89 | 3.2x1.6 Roundrect |  | SMD | GPIO5 | XY_Y |
| 8 | -9.69 | -6.35 | 1.6x0.8 CustomShape |  | SMD | GND | GND |
| 9 | -9.69 | -3.81 | 3.2x1.6 Roundrect |  | SMD | GPIO6 | XY_Z |
| 10 | -9.69 | -1.27 | 3.2x1.6 Roundrect |  | SMD | GPIO7 | XY_STATUS |
| 11 | -9.69 | 1.27 | 3.2x1.6 Roundrect |  | SMD | GPIO8 | GATE_REQ |
| 12 | -9.69 | 3.81 | 3.2x1.6 Roundrect |  | SMD | GPIO9 | WD_HB |
| 13 | -9.69 | 6.35 | 1.6x0.8 CustomShape |  | SMD | GND | GND |
| 14 | -9.69 | 8.89 | 3.2x1.6 Roundrect |  | SMD | GPIO10 | DAC_SCLK |
| 15 | -9.69 | 11.43 | 3.2x1.6 Roundrect |  | SMD | GPIO11 | DAC_MOSI |
| 16 | -9.69 | 13.97 | 3.2x1.6 Roundrect |  | SMD | GPIO12 | LASER_PG |
| 17 | -9.69 | 16.51 | 3.2x1.6 Roundrect |  | SMD | GPIO13 | DAC_CS |
| 18 | -9.69 | 19.05 | 1.6x0.8 CustomShape |  | SMD | GND | GND |
| 19 | -9.69 | 21.59 | 3.2x1.6 Roundrect |  | SMD | GPIO14 | ARM |
| 20 | -9.69 | 24.13 | 3.2x1.6 Roundrect |  | SMD | GPIO15 | AUX1_RAW |
| 21 | 9.69 | 24.13 | 3.2x1.6 Roundrect |  | SMD | GPIO16 | ETH_MISO |
| 22 | 9.69 | 21.59 | 3.2x1.6 Roundrect |  | SMD | GPIO17 | ETH_CS |
| 23 | 9.69 | 19.05 | 1.6x0.8 CustomShape |  | SMD | GND | GND |
| 24 | 9.69 | 16.51 | 3.2x1.6 Roundrect |  | SMD | GPIO18 | ETH_SCK |
| 25 | 9.69 | 13.97 | 3.2x1.6 Roundrect |  | SMD | GPIO19 | ETH_MOSI |
| 26 | 9.69 | 11.43 | 3.2x1.6 Roundrect |  | SMD | GPIO20 | HOST_RB |
| 27 | 9.69 | 8.89 | 3.2x1.6 Roundrect |  | SMD | GPIO21 | ETH_RST |
| 28 | 9.69 | 6.35 | 1.6x0.8 CustomShape |  | SMD | GND | GND |
| 29 | 9.69 | 3.81 | 3.2x1.6 Roundrect |  | SMD | GPIO22 | IN1 |
| 30 | 9.69 | 1.27 | 3.2x1.6 Roundrect |  | SMD | RUN | unconnected-(A1-RUN-Pad30) |
| 31 | 9.69 | -1.27 | 3.2x1.6 Roundrect |  | SMD | GPIO26_ADC0 | IN2 |
| 32 | 9.69 | -3.81 | 3.2x1.6 Roundrect |  | SMD | GPIO27_ADC1 | IN3 |
| 33 | 9.69 | -6.35 | 1.6x0.8 CustomShape |  | SMD | AGND | GND |
| 34 | 9.69 | -8.89 | 3.2x1.6 Roundrect |  | SMD | GPIO28_ADC2 | IN4 |
| 35 | 9.69 | -11.43 | 3.2x1.6 Roundrect |  | SMD | ADC_VREF | unconnected-(A1-ADC_VREF-Pad35) |
| 36 | 9.69 | -13.97 | 3.2x1.6 Roundrect |  | SMD | 3V3 | +3V3 |
| 37 | 9.69 | -16.51 | 3.2x1.6 Roundrect |  | SMD | 3V3_EN | unconnected-(A1-3V3_EN-Pad37) |
| 38 | 9.69 | -19.05 | 1.6x0.8 CustomShape |  | SMD | GND | GND |
| 39 | 9.69 | -21.59 | 3.2x1.6 Roundrect |  | SMD | VSYS | VSYS |
| 40 | 9.69 | -24.13 | 3.2x1.6 Roundrect |  | SMD | VBUS | unconnected-(A1-VBUS-Pad40) |
| D1 | -2.54 | 23.9 | 3.2x1.6 Roundrect |  | SMD |  | (no net) |
| D2 | -0.0 | 23.9 | 1.6x1.6 CustomShape |  | SMD |  | (no net) |
| D3 | 2.54 | 23.9 | 3.2x1.6 Roundrect |  | SMD |  | (no net) |
| TP1 | 0.0 | -21.0 | 1.5x1.5 Roundrect |  | SMD |  | (no net) |
| TP2 | 1.0 | -24.3 | 1.5x1.5 Roundrect |  | SMD |  | (no net) |
| TP3 | -1.0 | -24.3 | 1.5x1.5 Roundrect |  | SMD |  | (no net) |
| TP4 | -2.5 | -17.5 | 1.5x1.5 Roundrect |  | SMD |  | (no net) |
| TP5 | -2.5 | -15.0 | 1.5x1.5 Roundrect |  | SMD |  | (no net) |
| TP6 | -2.5 | -12.5 | 1.5x1.5 Roundrect |  | SMD |  | (no net) |

## C1: 33uF 100V  (LCSC C45162)  footprint `Capacitor_SMD:CP_Elec_10x10`

- C1: at (141.1, 36.365) rot 180 deg, F.Cu; MPN field `RVT2A330M1010`; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/CP_Elec_10x10.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C1 |
|---|---|---|---|---|---|---|---|
| 1 | -4.0 | 0.0 | 4.0x2.5 Roundrect |  | SMD |  | +24V |
| 2 | 4.0 | -0.0 | 4.0x2.5 Roundrect |  | SMD |  | GND |

## C2, C3: 2.2uF 100V  (LCSC C55151)  footprint `Capacitor_SMD:C_1210_3225Metric`

- C2: at (152.71, 76.1) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1210_3225Metric.step`
- C3: at (149.6, 31.115) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1210_3225Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C2 | net at C3 |
|---|---|---|---|---|---|---|---|---|
| 1 | -1.475 | 0.0 | 1.15x2.7 Roundrect |  | SMD |  | +24V | +24V |
| 2 | 1.475 | 0.0 | 1.15x2.7 Roundrect |  | SMD |  | GND | GND |

## C4, C5, C20: 22uF  (LCSC C12891)  footprint `Capacitor_SMD:C_1206_3216Metric`

- C4: at (161.25, 42.5) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1206_3216Metric.step`
- C5: at (161.0, 45.0) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1206_3216Metric.step`
- C20: at (55.6, 61.25) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1206_3216Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C4 | net at C5 | net at C20 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | -1.475 | 0.0 | 1.15x1.8 Roundrect |  | SMD |  | +5V | +5V | +3V3_H |
| 2 | 1.475 | -0.0 | 1.15x1.8 Roundrect |  | SMD |  | GND | GND | GND_H |

## C6: 2.2nF  (LCSC C1604)  footprint `Capacitor_SMD:C_0603_1608Metric`

- C6: at (155.4, 32.615) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C6 |
|---|---|---|---|---|---|---|---|
| 1 | -0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | BUCK_BST |
| 2 | 0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | BUCK_SW |

## C7: 3.3nF  (LCSC C1613)  footprint `Capacitor_SMD:C_0603_1608Metric`

- C7: at (156.9, 29.52) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C7 |
|---|---|---|---|---|---|---|---|
| 1 | -0.775 | -0.0 | 0.9x0.95 Roundrect |  | SMD |  | BUCK_RR |
| 2 | 0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | +5V |

## C8, C15, C16, C17, C22, C23, C24, C25, C26, C27, C28, C29, C30, C31, C37, C38, C39, C42, C45, C47, C48, C50, C53, C54, C64, C65, C66, C67, C68, C69, C70, C71, C72: 100nF  (LCSC C14663)  footprint `Capacitor_SMD:C_0603_1608Metric`

- C8: at (164.15, 29.495) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C15: at (65.35, 15.75) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C16: at (68.15, 10.25) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C17: at (79.8875, 14.8) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C22: at (41.445, 45.35) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C23: at (41.575, 54.65) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C24: at (55.155, 47.025) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C25: at (55.155, 52.975) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C26: at (67.115, 74.525) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C27: at (54.865, 66.775) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C28: at (47.865, 66.775) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C29: at (40.865, 66.775) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C30: at (33.865, 66.775) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C31: at (29.655, 77.225) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C37: at (88.575, 42.35) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C38: at (88.325, 57.65) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C39: at (90.6375, 60.775) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C42: at (82.3125, 60.8) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C45: at (105.975, 72.365) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C47: at (97.17, 57.515) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C48: at (83.12, 57.515) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C50: at (82.6125, 76.05) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C53: at (68.15, 20.25) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C54: at (89.8875, 14.8) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C64: at (61.75, 30.625) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C65: at (67.8875, 27.8) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C66: at (76.15, 28.25) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C67: at (87.4, 34.25) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C68: at (96.65, 30.25) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C69: at (91.6375, 36.8) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C70: at (73.6375, 39.5) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C71: at (82.3875, 38.75) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C72: at (100.3875, 38.25) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C8 | net at C15 | net at C16 | net at C17 | net at C22 | net at C23 | net at C24 | net at C25 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -0.775 | -0.0 | 0.9x0.95 Roundrect |  | SMD |  | BUCK_RR | WD_CLR | +3V3 | +3V3 | +3V3 | +3V3_H | +3V3 | +3V3_H |
| 2 | 0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | BUCK_FB | GND | GND | GND | GND | GND_H | GND | GND_H |

(nets shown for the first 8 of 33; all are in `board.json`)

## C10, C18, C19, C33, C36: 10uF  (LCSC C15850)  footprint `Capacitor_SMD:C_0805_2012Metric`

- C10: at (158.0, 48.0) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`
- C18: at (70.3, 46.73) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`
- C19: at (69.55, 53.81) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`
- C33: at (115.7, 42.0) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`
- C36: at (102.8, 61.5) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C10 | net at C18 | net at C19 | net at C33 | net at C36 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -0.95 | -0.0 | 1.0x1.45 Roundrect |  | SMD |  | VSYS | +5V | +5V_H | +5V | +5V_L |
| 2 | 0.95 | 0.0 | 1.0x1.45 Roundrect |  | SMD |  | GND | GND | GND_H | GND | GND_L |

## C12: 10uF  (LCSC none)  footprint `Capacitor_SMD:C_0805_2012Metric`

- C12: at (30.35, 27.3) rot 0 deg, F.Cu **not fitted (DNP, not in BOM or CPL)**; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C12 |
|---|---|---|---|---|---|---|---|
| 1 | -0.95 | 0.0 | 1.0x1.45 Roundrect |  | SMD |  | +5V |
| 2 | 0.95 | 0.0 | 1.0x1.45 Roundrect |  | SMD |  | GND |

## C13: 22uF  (LCSC none)  footprint `Capacitor_SMD:C_1206_3216Metric`

- C13: at (9.25, 15.0) rot 180 deg, F.Cu **not fitted (DNP, not in BOM or CPL)**; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1206_3216Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C13 |
|---|---|---|---|---|---|---|---|
| 1 | -1.475 | 0.0 | 1.15x1.8 Roundrect |  | SMD |  | +3V3_AUX |
| 2 | 1.475 | -0.0 | 1.15x1.8 Roundrect |  | SMD |  | GND |

## C14, C43, C63: 1nF C0G  (LCSC C106246)  footprint `Capacitor_SMD:C_0603_1608Metric`

- C14: at (69.15, 15.75) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C43: at (93.7125, 70.385) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`
- C63: at (94.15, 33.75) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C14 | net at C43 | net at C63 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | -0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | WDS_C | OPA_IN | FAULT_F |
| 2 | 0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | WDS_RC | GND_L | GND |

## C32: 4.7nF 1kV  (LCSC C9192)  footprint `Capacitor_SMD:C_1206_3216Metric`

- C32: at (6.95, 87.57) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1206_3216Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C32 |
|---|---|---|---|---|---|---|---|
| 1 | -1.475 | 0.0 | 1.15x1.8 Roundrect |  | SMD |  | GND_H |
| 2 | 1.475 | 0.0 | 1.15x1.8 Roundrect |  | SMD |  | CHASSIS |

## C34: 10uF 25V  (LCSC C15850)  footprint `Capacitor_SMD:C_0805_2012Metric`

- C34: at (109.7, 58.06) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C34 |
|---|---|---|---|---|---|---|---|
| 1 | -0.95 | 0.0 | 1.0x1.45 Roundrect |  | SMD |  | +12V_L |
| 2 | 0.95 | -0.0 | 1.0x1.45 Roundrect |  | SMD |  | GND_L |

## C35, C40, C41: 1uF  (LCSC C28323)  footprint `Capacitor_SMD:C_0805_2012Metric`

- C35: at (102.8, 64.5) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`
- C40: at (86.6375, 60.525) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`
- C41: at (83.0625, 68.2) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C35 | net at C40 | net at C41 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | -0.95 | 0.0 | 1.0x1.45 Roundrect |  | SMD |  | +12V_L | +5V_L | VREF_2V5 |
| 2 | 0.95 | -0.0 | 1.0x1.45 Roundrect |  | SMD |  | GND_L | GND_L | GND_L |

## C44: 22pF C0G  (LCSC C1653)  footprint `Capacitor_SMD:C_0603_1608Metric`

- C44: at (94.775, 68.115) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C44 |
|---|---|---|---|---|---|---|---|
| 1 | -0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | OPA_OUT |
| 2 | 0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | OPA_FB |

## C46, C49: 1uF 25V  (LCSC C28323)  footprint `Capacitor_SMD:C_0805_2012Metric`

- C46: at (106.225, 69.865) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`
- C49: at (85.8625, 73.8) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C46 | net at C49 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.95 | 0.0 | 1.0x1.45 Roundrect |  | SMD |  | +12V_L | +12V_L |
| 2 | 0.95 | 0.0 | 1.0x1.45 Roundrect |  | SMD |  | GND_L | GND_L |

## C51: 10nF 100V  (LCSC none)  footprint `Capacitor_SMD:C_0805_2012Metric`

- C51: at (160.1, 98.35) rot 0 deg, F.Cu **not fitted (DNP, not in BOM or CPL)**; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0805_2012Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C51 |
|---|---|---|---|---|---|---|---|
| 1 | -0.95 | 0.0 | 1.0x1.45 Roundrect |  | SMD |  | GND |
| 2 | 0.95 | 0.0 | 1.0x1.45 Roundrect |  | SMD |  | CHASSIS_E |

## C52: 100nF X7R  (LCSC C14663)  footprint `Capacitor_SMD:C_0603_1608Metric`

- C52: at (68.15, 25.75) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C52 |
|---|---|---|---|---|---|---|---|
| 1 | -0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | WDH_C |
| 2 | 0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | WDH_RC |

## C60, C61: 1uF 50V X7R  (LCSC C1848)  footprint `Capacitor_SMD:C_1206_3216Metric`

- C60: at (74.15, 35.25) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1206_3216Metric.step`
- C61: at (84.15, 35.25) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1206_3216Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C60 | net at C61 |
|---|---|---|---|---|---|---|---|---|
| 1 | -1.475 | -0.0 | 1.15x1.8 Roundrect |  | SMD |  | HBP_C | DW_C |
| 2 | 1.475 | 0.0 | 1.15x1.8 Roundrect |  | SMD |  | HBP_RC | DW_RC |

## C62: 3.3uF 50V X7R  (LCSC C342695)  footprint `Capacitor_SMD:C_1206_3216Metric`

- C62: at (94.9, 27.25) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1206_3216Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C62 |
|---|---|---|---|---|---|---|---|
| 1 | -1.475 | 0.0 | 1.15x1.8 Roundrect |  | SMD |  | DW_C |
| 2 | 1.475 | -0.0 | 1.15x1.8 Roundrect |  | SMD |  | DW_JP |

## C79: 10nF 50V  (LCSC none)  footprint `Capacitor_SMD:C_0603_1608Metric`

- C79: at (88.5, 89.9) rot 180 deg, F.Cu **not fitted (DNP, not in BOM or CPL)**; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at C79 |
|---|---|---|---|---|---|---|---|
| 1 | -0.775 | 0.0 | 0.9x0.95 Roundrect |  | SMD |  | GATE_OUT |
| 2 | 0.775 | -0.0 | 0.9x0.95 Roundrect |  | SMD |  | GND_L |

## D1: SS210  (LCSC C14996)  footprint `Diode_SMD:D_SMA`

- D1: at (147.96, 78.1) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Diode_SMD.3dshapes/D_SMA.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at D1 |
|---|---|---|---|---|---|---|---|
| 1 | -2.0 | -0.0 | 2.5x1.8 Roundrect |  | SMD | K | +24V |
| 2 | 2.0 | 0.0 | 2.5x1.8 Roundrect |  | SMD | A | +24V_F |

## D2: SMBJ58A  (LCSC C135085)  footprint `Diode_SMD:D_SMB`

- D2: at (147.96, 70.35) rot 90 deg, F.Cu; MPN field `SMBJ58A-13-F`; 3D model `${KICAD9_3DMODEL_DIR}/Diode_SMD.3dshapes/D_SMB.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at D2 |
|---|---|---|---|---|---|---|---|
| 1 | -2.15 | 0.0 | 2.5x2.3 Roundrect |  | SMD | K | +24V |
| 2 | 2.15 | -0.0 | 2.5x2.3 Roundrect |  | SMD | A | GND |

## D3: B5819W  (LCSC C8598)  footprint `Diode_SMD:D_SOD-123`

- D3: at (161.5, 47.5) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Diode_SMD.3dshapes/D_SOD-123.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at D3 |
|---|---|---|---|---|---|---|---|
| 1 | -1.65 | 0.0 | 0.9x1.2 Roundrect |  | SMD | K | VSYS |
| 2 | 1.65 | 0.0 | 0.9x1.2 Roundrect |  | SMD | A | +5V |

## D4, D7, D8, D41, D42, D43, D60, D61, D62: LED green  (LCSC C12624)  footprint `LED_SMD:LED_0603_1608Metric`

- D4: at (21.775, 19.8) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`
- D7: at (68.85, 57.575) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`
- D8: at (103.05, 57.425) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`
- D41: at (118.98, 55.9) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`
- D42: at (127.98, 55.9) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`
- D43: at (127.98, 58.15) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`
- D60: at (70.1875, 32.55) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`
- D61: at (71.8625, 43.275) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`
- D62: at (100.1375, 33.725) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at D4 | net at D7 | net at D8 | net at D41 | net at D42 | net at D43 | net at D60 | net at D61 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -0.7875 | 0.0 | 0.875x0.95 Roundrect |  | SMD | K | GND | GND_H | GND_L | FL1 | FL2 | FL3 | GND | GND |
| 2 | 0.7875 | 0.0 | 0.875x0.95 Roundrect |  | SMD | A | LED_PWR | LED_HEAD | LED_LASER | FA1 | FA2 | FA3 | LED_P1 | LED_P2 |

(nets shown for the first 8 of 9; all are in `board.json`)

## D5, D9: LED red  (LCSC C2286)  footprint `LED_SMD:LED_0603_1608Metric`

- D5: at (100.7125, 40.95) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`
- D9: at (91.4625, 79.05) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at D5 | net at D9 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.7875 | -0.0 | 0.875x0.95 Roundrect |  | SMD | K | GND | GND_L |
| 2 | 0.7875 | 0.0 | 0.875x0.95 Roundrect |  | SMD | A | LED_GATE | LED_GATE_L |

## D6: LED yellow  (LCSC C2287)  footprint `LED_SMD:LED_0603_1608Metric`

- D6: at (86.1125, 11.175) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/LED_SMD.3dshapes/LED_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at D6 |
|---|---|---|---|---|---|---|---|
| 1 | -0.7875 | 0.0 | 0.875x0.95 Roundrect |  | SMD | K | GND |
| 2 | 0.7875 | 0.0 | 0.875x0.95 Roundrect |  | SMD | A | LED_ARM |

## D10: SMAJ12A  (LCSC C113957)  footprint `Diode_SMD:D_SMA`

- D10: at (100.905, 85.5) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Diode_SMD.3dshapes/D_SMA.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at D10 |
|---|---|---|---|---|---|---|---|
| 1 | -2.0 | 0.0 | 2.5x1.8 Roundrect |  | SMD | K | AOUT |
| 2 | 2.0 | -0.0 | 2.5x1.8 Roundrect |  | SMD | A | GND_L |

## D11: SMAJ15A  (LCSC C113958)  footprint `Diode_SMD:D_SMA`

- D11: at (93.285, 85.5) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Diode_SMD.3dshapes/D_SMA.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at D11 |
|---|---|---|---|---|---|---|---|
| 1 | -2.0 | 0.0 | 2.5x1.8 Roundrect |  | SMD | K | GATE_OUT |
| 2 | 2.0 | -0.0 | 2.5x1.8 Roundrect |  | SMD | A | GND_L |

## D20, D21, D22, D23, D24, D25: SM712  (LCSC C32677)  footprint `Package_TO_SOT_SMD:SOT-23`

- D20: at (52.62, 82.9) rot 180 deg, F.Cu; MPN field `PSM712-LF-T7`; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23.step`
- D21: at (48.215, 82.74) rot 90 deg, F.Cu; MPN field `PSM712-LF-T7`; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23.step`
- D22: at (44.195, 82.74) rot 90 deg, F.Cu; MPN field `PSM712-LF-T7`; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23.step`
- D23: at (40.175, 82.74) rot 90 deg, F.Cu; MPN field `PSM712-LF-T7`; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23.step`
- D24: at (36.155, 82.74) rot 90 deg, F.Cu **not fitted (DNP, not in BOM or CPL)**; MPN field `PSM712-LF-T7`; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23.step`
- D25: at (32.135, 82.74) rot 90 deg, F.Cu; MPN field `PSM712-LF-T7`; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at D20 | net at D21 | net at D22 | net at D23 | net at D24 | net at D25 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -0.9375 | -0.95 | 1.475x0.6 Roundrect |  | SMD | A1 | CLK_N | SYNC_N | X_N | Y_N | Z_N | ST_N |
| 2 | -0.9375 | 0.95 | 1.475x0.6 Roundrect |  | SMD | A2 | CLK_P | SYNC_P | X_P | Y_P | Z_P | ST_P |
| 3 | 0.9375 | -0.0 | 1.475x0.6 Roundrect |  | SMD | common | GND_H | GND_H | GND_H | GND_H | GND_H | GND_H |

## D51, D52, D53, D54: 1N4148W  (LCSC C81598)  footprint `Diode_SMD:D_SOD-123`

- D51: at (123.5175, 56.15) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Diode_SMD.3dshapes/D_SOD-123.step`
- D52: at (132.5175, 56.15) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Diode_SMD.3dshapes/D_SOD-123.step`
- D53: at (123.6925, 58.9) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Diode_SMD.3dshapes/D_SOD-123.step`
- D54: at (136.73, 57.4) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Diode_SMD.3dshapes/D_SOD-123.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at D51 | net at D52 | net at D53 | net at D54 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -1.65 | 0.0 | 0.9x1.2 Roundrect |  | SMD | K | FA1 | FA2 | FA3 | FL4 |
| 2 | 1.65 | 0.0 | 0.9x1.2 Roundrect |  | SMD | A | 0V_F | 0V_F | 0V_F | 0V_F |

## F1: 1A 63V fast  (LCSC C151135)  footprint `Fuse:Fuse_1206_3216Metric`

- F1: at (147.96, 84.5) rot 90 deg, F.Cu; MPN field `0466001.NRHF`; 3D model `${KICAD9_3DMODEL_DIR}/Fuse.3dshapes/Fuse_1206_3216Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at F1 |
|---|---|---|---|---|---|---|---|
| 1 | -1.4 | 0.0 | 1.25x1.75 Roundrect |  | SMD |  | +24V_IN |
| 2 | 1.4 | -0.0 | 1.25x1.75 Roundrect |  | SMD |  | +24V_F |

## J1: 24 V in  (LCSC C441204)  footprint `Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal`

- J1: at (147.96, 90.0) rot 0 deg, F.Cu; MPN field `KF2EDGR-5.08-2P`; 3D model `${KICAD9_3DMODEL_DIR}/Connector_Phoenix_MSTB.3dshapes/PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at J1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | 0.0 | 2.4x3.6 Roundrect | 1.6 | PTH | Pin_1 | +24V_IN |
| 2 | 5.08 | 0.0 | 2.4x3.6 Oval | 1.6 | PTH | Pin_2 | GND |

## J2: DB-25 female (XY2-100)  (LCSC C77838)  footprint `Connector_Dsub:DSUB-25_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset9.90mm_Housed_MountingHolesOffset11.32mm`

- J2: at (53.62, 87.9) rot 0 deg, F.Cu; MPN field `DS1037-25FNAKT74-0CC`; 3D model `${KICAD9_3DMODEL_DIR}/Connector_Dsub.3dshapes/DSUB-25_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset9.90mm_Housed_MountingHolesOffset11.32mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at J2 |
|---|---|---|---|---|---|---|---|
| 0 | -40.17 | 1.42 | 4.0x4.0 Circle | 3.2 | PTH | PAD | CHASSIS |
| 0 | 6.93 | 1.42 | 4.0x4.0 Circle | 3.2 | PTH | PAD | CHASSIS |
| 1 | 0.0 | 0.0 | 1.6x1.6 Rect | 1.0 | PTH | 1 | CLK_N |
| 2 | -2.77 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 2 | SYNC_N |
| 3 | -5.54 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 3 | X_N |
| 4 | -8.31 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 4 | Y_N |
| 5 | -11.08 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 5 | Z_N |
| 6 | -13.85 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 6 | ST_N |
| 7 | -16.62 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 7 | unconnected-(J2-Pad7) |
| 8 | -19.39 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 8 | unconnected-(J2-Pad8) |
| 9 | -22.16 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 9 | unconnected-(J2-Pad9) |
| 10 | -24.93 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 10 | unconnected-(J2-Pad10) |
| 11 | -27.7 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 11 | unconnected-(J2-Pad11) |
| 12 | -30.47 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 12 | unconnected-(J2-Pad12) |
| 13 | -33.24 | 0.0 | 1.6x1.6 Circle | 1.0 | PTH | 13 | unconnected-(J2-Pad13) |
| 14 | -1.385 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P14 | CLK_P |
| 15 | -4.155 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P15 | SYNC_P |
| 16 | -6.925 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P16 | X_P |
| 17 | -9.695 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P17 | Y_P |
| 18 | -12.465 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P18 | Z_P |
| 19 | -15.235 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P19 | ST_P |
| 20 | -18.005 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P20 | unconnected-(J2-P20-Pad20) |
| 21 | -20.775 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P21 | unconnected-(J2-P21-Pad21) |
| 22 | -23.545 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P22 | unconnected-(J2-P22-Pad22) |
| 23 | -26.315 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P23 | unconnected-(J2-P23-Pad23) |
| 24 | -29.085 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P24 | unconnected-(J2-P24-Pad24) |
| 25 | -31.855 | 2.84 | 1.6x1.6 Circle | 1.0 | PTH | P25 | unconnected-(J2-P25-Pad25) |

## J3: Laser  (LCSC C441184)  footprint `Connector_Phoenix_MC:PhoenixContact_MC_1,5_4-G-3.81_1x04_P3.81mm_Horizontal`

- J3: at (93.285, 92.0) rot 0 deg, F.Cu; MPN field `KF2EDGR-3.81-4P`; 3D model `${KICAD9_3DMODEL_DIR}/Connector_Phoenix_MC.3dshapes/PhoenixContact_MC_1,5_4-G-3.81_1x04_P3.81mm_Horizontal.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at J3 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | 0.0 | 2.1x3.6 Roundrect | 1.4 | PTH | Pin_1 | GATE_OUT |
| 2 | 3.81 | 0.0 | 2.1x3.6 Oval | 1.4 | PTH | Pin_2 | GND_L |
| 3 | 7.62 | 0.0 | 2.1x3.6 Oval | 1.4 | PTH | Pin_3 | AOUT |
| 4 | 11.43 | 0.0 | 2.1x3.6 Oval | 1.4 | PTH | Pin_4 | GND_L |

## J4: Status in  (LCSC C441185)  footprint `Connector_Phoenix_MC:PhoenixContact_MC_1,5_5-G-3.81_1x05_P3.81mm_Horizontal`

- J4: at (120.88, 92.0) rot 0 deg, F.Cu; MPN field `KF2EDGR-3.81-5P`; 3D model `${KICAD9_3DMODEL_DIR}/Connector_Phoenix_MC.3dshapes/PhoenixContact_MC_1,5_5-G-3.81_1x05_P3.81mm_Horizontal.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at J4 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | 0.0 | 2.1x3.6 Roundrect | 1.4 | PTH | Pin_1 | FIN1 |
| 2 | 3.81 | 0.0 | 2.1x3.6 Oval | 1.4 | PTH | Pin_2 | FIN2 |
| 3 | 7.62 | 0.0 | 2.1x3.6 Oval | 1.4 | PTH | Pin_3 | FIN3 |
| 4 | 11.43 | 0.0 | 2.1x3.6 Oval | 1.4 | PTH | Pin_4 | FIN4 |
| 5 | 15.24 | 0.0 | 2.1x3.6 Oval | 1.4 | PTH | Pin_5 | 0V_F |

## J6: W5500 module  (LCSC none)  footprint `Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical`

- J6: at (14.0, 15.0) rot 0 deg, F.Cu **not fitted (DNP, not in BOM or CPL)**; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_2x05_P2.54mm_Vertical.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at J6 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | 0.0 | 1.7x1.7 Rect | 1.0 | PTH | Pin_1 | +3V3_AUX |
| 2 | 2.54 | 0.0 | 1.7x1.7 Circle | 1.0 | PTH | Pin_2 | GND |
| 3 | 0.0 | 2.54 | 1.7x1.7 Circle | 1.0 | PTH | Pin_3 | ETH_SCK |
| 4 | 2.54 | 2.54 | 1.7x1.7 Circle | 1.0 | PTH | Pin_4 | ETH_MOSI |
| 5 | 0.0 | 5.08 | 1.7x1.7 Circle | 1.0 | PTH | Pin_5 | ETH_MISO |
| 6 | 2.54 | 5.08 | 1.7x1.7 Circle | 1.0 | PTH | Pin_6 | ETH_CS |
| 7 | 0.0 | 7.62 | 1.7x1.7 Circle | 1.0 | PTH | Pin_7 | unconnected-(J6-Pin_7-Pad7) |
| 8 | 2.54 | 7.62 | 1.7x1.7 Circle | 1.0 | PTH | Pin_8 | ETH_RST |
| 9 | 0.0 | 10.16 | 1.7x1.7 Circle | 1.0 | PTH | Pin_9 | +5V |
| 10 | 2.54 | 10.16 | 1.7x1.7 Circle | 1.0 | PTH | Pin_10 | GND |

## J7: AUX  (LCSC none)  footprint `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical`

- J7: at (83.3625, 18.95) rot 0 deg, F.Cu **not fitted (DNP, not in BOM or CPL)**; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x04_P2.54mm_Vertical.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at J7 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | 0.0 | 1.7x1.7 Rect | 1.0 | PTH | Pin_1 | AUX1 |
| 2 | 0.0 | 2.54 | 1.7x1.7 Circle | 1.0 | PTH | Pin_2 | AUX2 |
| 3 | 0.0 | 5.08 | 1.7x1.7 Circle | 1.0 | PTH | Pin_3 | GND |
| 4 | 0.0 | 7.62 | 1.7x1.7 Circle | 1.0 | PTH | Pin_4 | GND |

## J9: RESET (panel)  (LCSC C492401)  footprint `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical`

- J9: at (53.75, 33.125) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x02_P2.54mm_Vertical.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at J9 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | 0.0 | 1.7x1.7 Rect | 1.0 | PTH | Pin_1 | BTN_RC |
| 2 | 0.0 | 2.54 | 1.7x1.7 Circle | 1.0 | PTH | Pin_2 | GND |

## JP1: SERVICE  (LCSC C492401)  footprint `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical`

- JP1: at (160.79, 29.5) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x02_P2.54mm_Vertical.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at JP1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | 0.0 | 1.7x1.7 Rect | 1.0 | PTH | Pin_1 | SERVICE |
| 2 | 0.0 | 2.54 | 1.7x1.7 Circle | 1.0 | PTH | Pin_2 | GND |

## JP2: T_MAX 430 ms  (LCSC C492401)  footprint `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical`

- JP2: at (90.15, 27.25) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x02_P2.54mm_Vertical.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at JP2 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | 0.0 | 1.7x1.7 Rect | 1.0 | PTH | Pin_1 | DW_JP |
| 2 | -0.0 | 2.54 | 1.7x1.7 Circle | 1.0 | PTH | Pin_2 | DW_RC |

## L1: 33uH  (LCSC C83451)  footprint `Inductor_SMD:L_Sunlord_SWPA6045S`

- L1: at (159.9, 37.845) rot 0 deg, F.Cu; MPN field `SWPA6045S330MT`; 3D model `${KICAD9_3DMODEL_DIR}/Inductor_SMD.3dshapes/L_Sunlord_SWPA6045S.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at L1 |
|---|---|---|---|---|---|---|---|
| 1 | -2.25 | 0.0 | 1.7x5.7 Roundrect |  | SMD | 1 | BUCK_SW |
| 2 | 2.25 | 0.0 | 1.7x5.7 Roundrect |  | SMD | 2 | +5V |

## PS1: B0505S-1WR3  (LCSC C512048)  footprint `scan_controller:SIP-4_B05xxS-1WR3`

- PS1: at (63.0, 50.0) rot 0 deg, F.Cu; MPN field ``; 3D model `${KIPRJMOD}/lib/3d/SIP-4_B05xxS-1WR3.wrl`

| pad | lx | ly | size | drill | type | symbol pin name | net at PS1 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | -3.81 | 1.6x1.6 Rect | 1.0 | PTH | GND | GND |
| 2 | 0.0 | -1.27 | 1.6x1.6 Circle | 1.0 | PTH | Vin | +5V |
| 3 | 0.0 | 1.27 | 1.6x1.6 Circle | 1.0 | PTH | 0V | GND_H |
| 4 | 0.0 | 3.81 | 1.6x1.6 Circle | 1.0 | PTH | +Vo | +5V_H |

## PS2: B0512S-1WR3  (LCSC C7465188)  footprint `scan_controller:SIP-4_B05xxS-1WR3`

- PS2: at (110.7, 50.0) rot 0 deg, F.Cu; MPN field ``; 3D model `${KIPRJMOD}/lib/3d/SIP-4_B05xxS-1WR3.wrl`

| pad | lx | ly | size | drill | type | symbol pin name | net at PS2 |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | -3.81 | 1.6x1.6 Rect | 1.0 | PTH | GND | GND |
| 2 | 0.0 | -1.27 | 1.6x1.6 Circle | 1.0 | PTH | Vin | +5V |
| 3 | 0.0 | 1.27 | 1.6x1.6 Circle | 1.0 | PTH | 0V | GND_L |
| 4 | 0.0 | 3.81 | 1.6x1.6 Circle | 1.0 | PTH | +Vo | +12V_L |

## Q1: 2N7002  (LCSC C8545)  footprint `Package_TO_SOT_SMD:SOT-23`

- Q1: at (93.525, 73.635) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at Q1 |
|---|---|---|---|---|---|---|---|
| 1 | -0.9375 | -0.95 | 1.475x0.6 Roundrect |  | SMD | G | NARM |
| 2 | -0.9375 | 0.95 | 1.475x0.6 Roundrect |  | SMD | S | GND_L |
| 3 | 0.9375 | 0.0 | 1.475x0.6 Roundrect |  | SMD | D | OPA_IN |

## Q2: BSS138P  (LCSC C75547)  footprint `Package_TO_SOT_SMD:SOT-23`

- Q2: at (82.3625, 78.95) rot 0 deg, F.Cu; MPN field `BSS138P,215`; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at Q2 |
|---|---|---|---|---|---|---|---|
| 1 | -0.9375 | -0.95 | 1.475x0.6 Roundrect |  | SMD | G | NARM |
| 2 | -0.9375 | 0.95 | 1.475x0.6 Roundrect |  | SMD | S | GND_L |
| 3 | 0.9375 | 0.0 | 1.475x0.6 Roundrect |  | SMD | D | ARM_L |

## R1, R3: 31.6k 1%  (LCSC C25967)  footprint `Resistor_SMD:R_0603_1608Metric`

- R1: at (154.65, 42.155) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R3: at (148.6, 43.905) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R1 | net at R3 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | +5V | GND |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | BUCK_FB | BUCK_RON |

## R2: 10k 1%  (LCSC C25804)  footprint `Resistor_SMD:R_0603_1608Metric`

- R2: at (151.65, 41.405) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R2 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | BUCK_FB |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | GND |

## R4, R61: 100k 1%  (LCSC C25803)  footprint `Resistor_SMD:R_0603_1608Metric`

- R4: at (150.85, 44.385) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R61: at (87.9, 31.5) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R4 | net at R61 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | +24V | +3V3 |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | BUCK_EN | DW_RC |

## R5: 13.7k 1%  (LCSC C2930064)  footprint `Resistor_SMD:R_0603_1608Metric`

- R5: at (145.6, 43.135) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R5 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | BUCK_EN |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | GND |

## R6, R30: 100k  (LCSC C25803)  footprint `Resistor_SMD:R_0603_1608Metric`

- R6: at (154.65, 29.595) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R30: at (104.905, 88.25) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R6 | net at R30 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | BUCK_SW | AOUT |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | BUCK_RR | GND_L |

## R7, R24: 2.2k  (LCSC C4190)  footprint `Resistor_SMD:R_0603_1608Metric`

- R7: at (23.35, 21.8) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R24: at (105.8, 58.25) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R7 | net at R24 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | +5V | +5V_L |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | LED_PWR | LED_LASER |

## R8, R9, R36: 4.7k  (LCSC C23162)  footprint `Resistor_SMD:R_0603_1608Metric`

- R8: at (138.68, 2.5) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R9: at (134.64, 2.5) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R36: at (91.3875, 77.05) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R8 | net at R9 | net at R36 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | GATE_REQ | WD_HB | GATE_DRV_L |
| 2 | 0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | GND | GND | LED_GATE_L |

## R10: 30.1k 1%  (LCSC C137745)  footprint `Resistor_SMD:R_0603_1608Metric`

- R10: at (70.65, 12.75) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R10 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | +3V3 |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | WDS_RC |

## R11, R33, R35, R51, R52, R53, R54, R63, R66: 10k  (LCSC C25804)  footprint `Resistor_SMD:R_0603_1608Metric`

- R11: at (61.35, 13.25) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R33: at (83.3, 82.7) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R35: at (87.785, 92.0) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R51: at (134.64, 28.44) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R52: at (139.72, 28.44) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R53: at (152.51, 29.19) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R54: at (132.59, 30.44) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R63: at (57.0, 29.875) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R66: at (164.54, 33.0) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R11 | net at R33 | net at R35 | net at R51 | net at R52 | net at R53 | net at R54 | net at R63 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | +3V3 | +5V_L | GATE_OUT | +3V3 | +3V3 | +3V3 | +3V3 | +3V3 |
| 2 | 0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | WD_CLR | ARM_L | GND_L | IN1 | IN2 | IN3 | IN4 | BTN_RC |

(nets shown for the first 8 of 9; all are in `board.json`)

## R12, R13: 150R  (LCSC C22808)  footprint `Resistor_SMD:R_0603_1608Metric`

- R12: at (103.17, 41.735) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R13: at (81.62, 41.735) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R12 | net at R13 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | GATE_FINAL | ARM |
| 2 | 0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | OPTO_G_A | OPTO_A_A |

## R14, R15, R18, R19, R31, R32, R62, R64, R65, R67, R68, R69: 1k  (LCSC C21190)  footprint `Resistor_SMD:R_0603_1608Metric`

- R14: at (86.8625, 14.0) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R15: at (97.8875, 41.7) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R18: at (56.35, 63.8) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R19: at (68.85, 60.75) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R31: at (100.13, 58.265) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R32: at (78.83, 58.265) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R62: at (91.6375, 40.2) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R64: at (162.58, 2.5) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R65: at (127.77, 29.19) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R67: at (69.6125, 35.3) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R68: at (68.8625, 42.45) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R69: at (97.1375, 34.55) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R14 | net at R15 | net at R18 | net at R19 | net at R31 | net at R32 | net at R62 | net at R64 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | ARM | GATE_FINAL | +5V_H | +3V3_H | +5V_L | +5V_L | FAULT_RAW | PERMIT |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | LED_ARM | LED_GATE | GND_H | LED_HEAD | NGATE | NARM | FAULT_F | PERMIT_RB |

(nets shown for the first 8 of 12; all are in `board.json`)

## R16, R17: 47R  (LCSC C23182)  footprint `Resistor_SMD:R_0603_1608Metric`

- R16: at (83.3625, 14.95) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R17: at (79.3625, 21.49) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R16 | net at R17 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | AUX1_RAW | GATE_FINAL |
| 2 | 0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | AUX1 | AUX2 |

## R20: 120R  (LCSC C22787)  footprint `Resistor_SMD:R_0603_1608Metric`

- R20: at (26.365, 77.975) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R20 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | ST_P |
| 2 | 0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | ST_N |

## R21, R22: 680R  (LCSC C23228)  footprint `Resistor_SMD:R_0603_1608Metric`

- R21: at (23.365, 77.225) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`
- R22: at (28.635, 79.975) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R21 | net at R22 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | +3V3_H | ST_N |
| 2 | 0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | ST_P | GND_H |

## R23: 1M  (LCSC C17514)  footprint `Resistor_SMD:R_0805_2012Metric`

- R23: at (66.45, 89.32) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0805_2012Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R23 |
|---|---|---|---|---|---|---|---|
| 1 | -0.9125 | 0.0 | 1.025x1.4 Roundrect |  | SMD |  | GND_H |
| 2 | 0.9125 | -0.0 | 1.025x1.4 Roundrect |  | SMD |  | CHASSIS |

## R26: 1.00k 0.1%  (LCSC C110776)  footprint `Resistor_SMD:R_0603_1608Metric`

- R26: at (94.4625, 77.635) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R26 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | DAC_OUT |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | OPA_IN |

## R27: 30.1k 0.1%  (LCSC C705764)  footprint `Resistor_SMD:R_0603_1608Metric`

- R27: at (97.525, 67.865) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R27 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | OPA_OUT |
| 2 | 0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | OPA_FB |

## R28: 10.0k 0.1%  (LCSC C95204)  footprint `Resistor_SMD:R_0603_1608Metric`

- R28: at (100.275, 68.615) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R28 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | OPA_FB |
| 2 | 0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | GND_L |

## R29: 49.9R  (LCSC C23185)  footprint `Resistor_SMD:R_0603_1608Metric`

- R29: at (105.975, 74.635) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R29 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | OPA_OUT |
| 2 | 0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | AOUT |

## R34: 100R  (LCSC C22775)  footprint `Resistor_SMD:R_0603_1608Metric`

- R34: at (88.3875, 74.05) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R34 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | GATE_DRV_L |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | GATE_OUT |

## R37: 0R  (LCSC C17477)  footprint `Resistor_SMD:R_0805_2012Metric`

- R37: at (161.1, 87.1) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0805_2012Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R37 |
|---|---|---|---|---|---|---|---|
| 1 | -0.9125 | -0.0 | 1.025x1.4 Roundrect |  | SMD |  | GND |
| 2 | 0.9125 | 0.0 | 1.025x1.4 Roundrect |  | SMD |  | CHASSIS_E |

## R38: 49.9k 1%  (LCSC C23184)  footprint `Resistor_SMD:R_0603_1608Metric`

- R38: at (70.65, 22.75) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R38 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | +3V3 |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | WDH_RC |

## R41, R42, R43: 4.7k  (LCSC C17936)  footprint `Resistor_SMD:R_1206_3216Metric`

- R41: at (120.88, 86.75) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_1206_3216Metric.step`
- R42: at (124.69, 86.75) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_1206_3216Metric.step`
- R43: at (128.5, 86.75) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_1206_3216Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R41 | net at R42 | net at R43 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | -1.4625 | 0.0 | 1.125x1.75 Roundrect |  | SMD |  | FIN1 | FIN2 | FIN3 |
| 2 | 1.4625 | -0.0 | 1.125x1.75 Roundrect |  | SMD |  | FA1 | FA2 | FA3 |

## R44: 470R  (LCSC C114945)  footprint `Resistor_SMD:R_1206_3216Metric`

- R44: at (132.31, 86.75) rot 90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_1206_3216Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R44 |
|---|---|---|---|---|---|---|---|
| 1 | -1.4625 | 0.0 | 1.125x1.75 Roundrect |  | SMD |  | FIN4 |
| 2 | 1.4625 | -0.0 | 1.125x1.75 Roundrect |  | SMD |  | FL4 |

## R60: 249k 1%  (LCSC C2933177)  footprint `Resistor_SMD:R_0603_1608Metric`

- R60: at (78.65, 30.75) rot 180 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_0603_1608Metric.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at R60 |
|---|---|---|---|---|---|---|---|
| 1 | -0.825 | 0.0 | 0.8x0.95 Roundrect |  | SMD |  | +3V3 |
| 2 | 0.825 | -0.0 | 0.8x0.95 Roundrect |  | SMD |  | HBP_RC |

## SW2: RESET  (LCSC C318884)  footprint `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A`

- SW2: at (60.0, 35.0) rot 0 deg, F.Cu; MPN field `TS-1187A-B-A-B`; 3D model `${KICAD9_3DMODEL_DIR}/Button_Switch_SMD.3dshapes/SW_Push_1P1T_XKB_TS-1187A.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at SW2 |
|---|---|---|---|---|---|---|---|
| 1 | -3.0 | -1.875 | 1.0x0.75 Rect |  | SMD | 1 | BTN_RC |
| 1 | 3.0 | -1.875 | 1.0x0.75 Rect |  | SMD | 1 | BTN_RC |
| 2 | -3.0 | 1.875 | 1.0x0.75 Rect |  | SMD | 2 | GND |
| 2 | 3.0 | 1.875 | 1.0x0.75 Rect |  | SMD | 2 | GND |

## U1: LM5164DDAR  (LCSC C477928)  footprint `Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm`

- U1: at (152.0, 37.0) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U1 |
|---|---|---|---|---|---|---|---|
| (none) | -0.6 | -0.775 | 0.97x1.25 Roundrect |  | SMD |  | (no net) |
| (none) | -0.6 | 0.775 | 0.97x1.25 Roundrect |  | SMD |  | (no net) |
| (none) | 0.6 | -0.775 | 0.97x1.25 Roundrect |  | SMD |  | (no net) |
| (none) | 0.6 | 0.775 | 0.97x1.25 Roundrect |  | SMD |  | (no net) |
| 1 | -2.65 | -1.905 | 1.6x0.6 Roundrect |  | SMD | GND | GND |
| 2 | -2.65 | -0.635 | 1.6x0.6 Roundrect |  | SMD | VIN | +24V |
| 3 | -2.65 | 0.635 | 1.6x0.6 Roundrect |  | SMD | EN/UVLO | BUCK_EN |
| 4 | -2.65 | 1.905 | 1.6x0.6 Roundrect |  | SMD | RON | BUCK_RON |
| 5 | 2.65 | 1.905 | 1.6x0.6 Roundrect |  | SMD | FB | BUCK_FB |
| 6 | 2.65 | 0.635 | 1.6x0.6 Roundrect |  | SMD | PGOOD | unconnected-(U1-PGOOD-Pad6) |
| 7 | 2.65 | -0.635 | 1.6x0.6 Roundrect |  | SMD | BST | BUCK_BST |
| 8 | 2.65 | -1.905 | 1.6x0.6 Roundrect |  | SMD | SW | BUCK_SW |
| 9 | 0.0 | 0.0 | 2.41x3.1 Rect |  | SMD | EP | GND |

## U2, U30: AMS1117-3.3  (LCSC C6186)  footprint `Package_TO_SOT_SMD:SOT-223-3_TabPin2`

- U2: at (30.0, 22.0) rot 0 deg, F.Cu **not fitted (DNP, not in BOM or CPL)**; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-223.step`
- U30: at (63.0, 61.5) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-223.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U2 | net at U30 |
|---|---|---|---|---|---|---|---|---|
| 1 | -3.15 | -2.3 | 2.0x1.5 Roundrect |  | SMD | GND | GND | GND_H |
| 2 | -3.15 | 0.0 | 2.0x1.5 Roundrect |  | SMD | VO | +3V3_AUX | +3V3_H |
| 2 | 3.15 | 0.0 | 2.0x3.8 Roundrect |  | SMD | VO | +3V3_AUX | +3V3_H |
| 3 | -3.15 | 2.3 | 2.0x1.5 Roundrect |  | SMD | VI | +5V | +5V_H |

## U10, U12, U51, U52: 74LVC1G123  (LCSC C77273)  footprint `Package_SO:VSSOP-8_2.3x2mm_P0.5mm`

- U10: at (66.0, 13.0) rot 0 deg, F.Cu; MPN field `74LVC1G123DC,125`; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/VSSOP-8_2.3x2mm_P0.5mm.step`
- U12: at (66.0, 23.0) rot 0 deg, F.Cu; MPN field `74LVC1G123DC,125`; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/VSSOP-8_2.3x2mm_P0.5mm.step`
- U51: at (74.0, 31.0) rot 0 deg, F.Cu; MPN field `74LVC1G123DC,125`; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/VSSOP-8_2.3x2mm_P0.5mm.step`
- U52: at (84.0, 31.0) rot 0 deg, F.Cu; MPN field `74LVC1G123DC,125`; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/VSSOP-8_2.3x2mm_P0.5mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U10 | net at U12 | net at U51 | net at U52 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -1.4 | -0.75 | 1.25x0.35 Roundrect |  | SMD | ~{A} | GND | GND | IN4 | GND |
| 2 | -1.4 | -0.25 | 1.25x0.35 Roundrect |  | SMD | B | XY_SYNC | WD_HB | +3V3 | GATE_DRV |
| 3 | -1.4 | 0.25 | 1.25x0.35 Roundrect |  | SMD | ~{CLR} | WD_CLR | WD_CLR | WD_CLR | GATE_DRV |
| 4 | -1.4 | 0.75 | 1.25x0.35 Roundrect |  | SMD | GND | GND | GND | GND | GND |
| 5 | 1.4 | 0.75 | 1.25x0.35 Roundrect |  | SMD | Q | SYNC_OK | HB_OK | P2_OK | DWELL_WIN |
| 6 | 1.4 | 0.25 | 1.25x0.35 Roundrect |  | SMD | Cext | WDS_C | WDH_C | HBP_C | DW_C |
| 7 | 1.4 | -0.25 | 1.25x0.35 Roundrect |  | SMD | RCext | WDS_RC | WDH_RC | HBP_RC | DW_RC |
| 8 | 1.4 | -0.75 | 1.25x0.35 Roundrect |  | SMD | VCC | +3V3 | +3V3 | +3V3 | +3V3 |

## U11, U13, U54: 74LVC1G08  (LCSC C7666)  footprint `Package_TO_SOT_SMD:SOT-23-5`

- U11: at (78.0, 18.0) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23-5.step`
- U13: at (88.0, 18.0) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23-5.step`
- U54: at (88.0, 38.5) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23-5.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U11 | net at U13 | net at U54 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | -1.1375 | -0.95 | 1.325x0.6 Roundrect |  | SMD |  | SYNC_OK | GATE_REQ | GATE_DRV |
| 2 | -1.1375 | 0.0 | 1.325x0.6 Roundrect |  | SMD |  | HB_OK | ARM | NDWELL |
| 3 | -1.1375 | 0.95 | 1.325x0.6 Roundrect |  | SMD | GND | GND | GND | GND |
| 4 | 1.1375 | 0.95 | 1.325x0.6 Roundrect |  | SMD |  | ARM | GATE_DRV | FAULT_RAW |
| 5 | 1.1375 | -0.95 | 1.325x0.6 Roundrect |  | SMD | VCC | +3V3 | +3V3 | +3V3 |

## U20, U21: 6N137S-TA1-L  (LCSC C92651)  footprint `Package_DIP:SMDIP-8_W9.53mm`

- U20: at (101.9, 50.0) rot -90 deg, F.Cu; MPN field `6N137S-TA1-L`; 3D model `${KICAD9_3DMODEL_DIR}/Package_DIP.3dshapes/SMDIP-8_W9.53mm.step`
- U21: at (80.1, 50.0) rot -90 deg, F.Cu; MPN field `6N137S-TA1-L`; 3D model `${KICAD9_3DMODEL_DIR}/Package_DIP.3dshapes/SMDIP-8_W9.53mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U20 | net at U21 |
|---|---|---|---|---|---|---|---|---|
| 1 | -4.765 | -3.81 | 2.0x1.78 Roundrect |  | SMD | NC | unconnected-(U20-NC-Pad1) | unconnected-(U21-NC-Pad1) |
| 2 | -4.765 | -1.27 | 2.0x1.78 Roundrect |  | SMD | A | OPTO_G_A | OPTO_A_A |
| 3 | -4.765 | 1.27 | 2.0x1.78 Roundrect |  | SMD | C | GND | GND |
| 4 | -4.765 | 3.81 | 2.0x1.78 Roundrect |  | SMD | NC | unconnected-(U20-NC-Pad4) | unconnected-(U21-NC-Pad4) |
| 5 | 4.765 | 3.81 | 2.0x1.78 Roundrect |  | SMD | GND | GND_L | GND_L |
| 6 | 4.765 | 1.27 | 2.0x1.78 Roundrect |  | SMD | VO | NGATE | NARM |
| 7 | 4.765 | -1.27 | 2.0x1.78 Roundrect |  | SMD | EN | +5V_L | +5V_L |
| 8 | 4.765 | -3.81 | 2.0x1.78 Roundrect |  | SMD | VCC | +5V_L | +5V_L |

## U22: 78L05  (LCSC C347258)  footprint `Package_TO_SOT_SMD:SOT-89-3`

- U22: at (108.0, 63.0) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-89-3.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U22 |
|---|---|---|---|---|---|---|---|
| 1 | -1.95 | -1.5 | 1.3x0.9 Roundrect |  | SMD | OUT | +5V_L |
| 2 | -1.8625 | 0.0 | 1.475x0.9 CustomShape |  | SMD | GND | GND_L |
| 3 | -1.95 | 1.5 | 1.3x0.9 Roundrect |  | SMD | IN | +12V_L |

## U23: CA-IS3741LW  (LCSC C428891)  footprint `Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm`

- U23: at (91.0, 50.0) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-16W_7.5x10.3mm_P1.27mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U23 |
|---|---|---|---|---|---|---|---|
| 1 | -4.65 | -4.445 | 2.05x0.6 Roundrect |  | SMD | VDD1 | +3V3 |
| 2 | -4.65 | -3.175 | 2.05x0.6 Roundrect |  | SMD | GND1 | GND |
| 3 | -4.65 | -1.905 | 2.05x0.6 Roundrect |  | SMD | VIA | DAC_SCLK |
| 4 | -4.65 | -0.635 | 2.05x0.6 Roundrect |  | SMD | VIB | DAC_MOSI |
| 5 | -4.65 | 0.635 | 2.05x0.6 Roundrect |  | SMD | VIC | DAC_CS |
| 6 | -4.65 | 1.905 | 2.05x0.6 Roundrect |  | SMD | VOD | LASER_PG |
| 7 | -4.65 | 3.175 | 2.05x0.6 Roundrect |  | SMD | VE1 | +3V3 |
| 8 | -4.65 | 4.445 | 2.05x0.6 Roundrect |  | SMD | GND1 | GND |
| 9 | 4.65 | 4.445 | 2.05x0.6 Roundrect |  | SMD | GND2 | GND_L |
| 10 | 4.65 | 3.175 | 2.05x0.6 Roundrect |  | SMD | VE2 | +5V_L |
| 11 | 4.65 | 1.905 | 2.05x0.6 Roundrect |  | SMD | VID | +5V_L |
| 12 | 4.65 | 0.635 | 2.05x0.6 Roundrect |  | SMD | VOC | L_CS |
| 13 | 4.65 | -0.635 | 2.05x0.6 Roundrect |  | SMD | VOB | L_MOSI |
| 14 | 4.65 | -1.905 | 2.05x0.6 Roundrect |  | SMD | VOA | L_SCLK |
| 15 | 4.65 | -3.175 | 2.05x0.6 Roundrect |  | SMD | GND2 | GND_L |
| 16 | 4.65 | -4.445 | 2.05x0.6 Roundrect |  | SMD | VDD2 | +5V_L |

## U24: DAC8551IADGKR  (LCSC C524800)  footprint `Package_SO:VSSOP-8_3x3mm_P0.65mm`

- U24: at (92.0, 64.0) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/VSSOP-8_3x3mm_P0.65mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U24 |
|---|---|---|---|---|---|---|---|
| 1 | -2.1125 | -0.975 | 1.625x0.5 Roundrect |  | SMD | V_{DD} | +5V_L |
| 2 | -2.1125 | -0.325 | 1.625x0.5 Roundrect |  | SMD | V_{REF} | VREF_2V5 |
| 3 | -2.1125 | 0.325 | 1.625x0.5 Roundrect |  | SMD | V_{FB} | DAC_OUT |
| 4 | -2.1125 | 0.975 | 1.625x0.5 Roundrect |  | SMD | V_{OUT} | DAC_OUT |
| 5 | 2.1125 | 0.975 | 1.625x0.5 Roundrect |  | SMD | ~{SYNC} | L_CS |
| 6 | 2.1125 | 0.325 | 1.625x0.5 Roundrect |  | SMD | SCLK | L_SCLK |
| 7 | 2.1125 | -0.325 | 1.625x0.5 Roundrect |  | SMD | D_{IN} | L_MOSI |
| 8 | 2.1125 | -0.975 | 1.625x0.5 Roundrect |  | SMD | GND | GND_L |

## U25: REF3025  (LCSC C11334)  footprint `Package_TO_SOT_SMD:SOT-23`

- U25: at (84.0, 64.0) rot 0 deg, F.Cu; MPN field `REF3025AIDBZR`; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U25 |
|---|---|---|---|---|---|---|---|
| 1 | -0.9375 | -0.95 | 1.475x0.6 Roundrect |  | SMD | IN | +5V_L |
| 2 | -0.9375 | 0.95 | 1.475x0.6 Roundrect |  | SMD | OUT | VREF_2V5 |
| 3 | 0.9375 | 0.0 | 1.475x0.6 Roundrect |  | SMD | GND | GND_L |

## U26: OPA197IDR  (LCSC C79274)  footprint `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm`

- U26: at (100.0, 73.0) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U26 |
|---|---|---|---|---|---|---|---|
| 1 | -2.475 | -1.905 | 1.95x0.6 Roundrect |  | SMD | NC | unconnected-(U26-NC-Pad1) |
| 2 | -2.475 | -0.635 | 1.95x0.6 Roundrect |  | SMD | - | OPA_FB |
| 3 | -2.475 | 0.635 | 1.95x0.6 Roundrect |  | SMD | + | OPA_IN |
| 4 | -2.475 | 1.905 | 1.95x0.6 Roundrect |  | SMD | V- | GND_L |
| 5 | 2.475 | 1.905 | 1.95x0.6 Roundrect |  | SMD | NC | unconnected-(U26-NC-Pad5) |
| 6 | 2.475 | 0.635 | 1.95x0.6 Roundrect |  | SMD |  | OPA_OUT |
| 7 | 2.475 | -0.635 | 1.95x0.6 Roundrect |  | SMD | V+ | +12V_L |
| 8 | 2.475 | -1.905 | 1.95x0.6 Roundrect |  | SMD | NC | unconnected-(U26-NC-Pad8) |

## U27: UCC27517DBVR  (LCSC C99395)  footprint `Package_TO_SOT_SMD:SOT-23-5`

- U27: at (87.0, 78.0) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23-5.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U27 |
|---|---|---|---|---|---|---|---|
| 1 | -1.1375 | -0.95 | 1.325x0.6 Roundrect |  | SMD | VDD | +12V_L |
| 2 | -1.1375 | 0.0 | 1.325x0.6 Roundrect |  | SMD | GND | GND_L |
| 3 | -1.1375 | 0.95 | 1.325x0.6 Roundrect |  | SMD | IN+ | ARM_L |
| 4 | 1.1375 | 0.95 | 1.325x0.6 Roundrect |  | SMD | IN- | NGATE |
| 5 | 1.1375 | -0.95 | 1.325x0.6 Roundrect |  | SMD | OUT | GATE_DRV_L |

## U31: CA-IS3740HW  (LCSC C528653)  footprint `Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm`

- U31: at (34.0, 50.0) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-16W_7.5x10.3mm_P1.27mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U31 |
|---|---|---|---|---|---|---|---|
| 1 | -4.65 | -4.445 | 2.05x0.6 Roundrect |  | SMD | VDD1 | +3V3 |
| 2 | -4.65 | -3.175 | 2.05x0.6 Roundrect |  | SMD | GND1 | GND |
| 3 | -4.65 | -1.905 | 2.05x0.6 Roundrect |  | SMD | VIA | XY_CLK |
| 4 | -4.65 | -0.635 | 2.05x0.6 Roundrect |  | SMD | VIB | XY_SYNC |
| 5 | -4.65 | 0.635 | 2.05x0.6 Roundrect |  | SMD | VIC | XY_X |
| 6 | -4.65 | 1.905 | 2.05x0.6 Roundrect |  | SMD | VID | XY_Y |
| 7 | -4.65 | 3.175 | 2.05x0.6 Roundrect |  | SMD | NC | unconnected-(U31-NC-Pad7) |
| 8 | -4.65 | 4.445 | 2.05x0.6 Roundrect |  | SMD | GND1 | GND |
| 9 | 4.65 | 4.445 | 2.05x0.6 Roundrect |  | SMD | GND2 | GND_H |
| 10 | 4.65 | 3.175 | 2.05x0.6 Roundrect |  | SMD | VE2 | +3V3_H |
| 11 | 4.65 | 1.905 | 2.05x0.6 Roundrect |  | SMD | VOD | H_Y |
| 12 | 4.65 | 0.635 | 2.05x0.6 Roundrect |  | SMD | VOC | H_X |
| 13 | 4.65 | -0.635 | 2.05x0.6 Roundrect |  | SMD | VOB | H_SYNC |
| 14 | 4.65 | -1.905 | 2.05x0.6 Roundrect |  | SMD | VOA | H_CLK |
| 15 | 4.65 | -3.175 | 2.05x0.6 Roundrect |  | SMD | GND2 | GND_H |
| 16 | 4.65 | -4.445 | 2.05x0.6 Roundrect |  | SMD | VDD2 | +3V3_H |

## U32: CA-IS3722HS  (LCSC C428879)  footprint `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm`

- U32: at (50.0, 50.0) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U32 |
|---|---|---|---|---|---|---|---|
| 1 | -2.475 | -1.905 | 1.95x0.6 Roundrect |  | SMD | VCC1 | +3V3 |
| 2 | -2.475 | -0.635 | 1.95x0.6 Roundrect |  | SMD | OUTA | XY_STATUS |
| 3 | -2.475 | 0.635 | 1.95x0.6 Roundrect |  | SMD | INB | XY_Z |
| 4 | -2.475 | 1.905 | 1.95x0.6 Roundrect |  | SMD | GND1 | GND |
| 5 | 2.475 | 1.905 | 1.95x0.6 Roundrect |  | SMD | GND2 | GND_H |
| 6 | 2.475 | 0.635 | 1.95x0.6 Roundrect |  | SMD | OUTB | H_Z |
| 7 | 2.475 | -0.635 | 1.95x0.6 Roundrect |  | SMD | INA | H_STATUS |
| 8 | 2.475 | -1.905 | 1.95x0.6 Roundrect |  | SMD | VCC2 | +3V3_H |

## U33, U34, U35, U36, U37, U38: SP3485EN  (LCSC C8963)  footprint `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm`

- U33: at (62.0, 72.0) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm.step`
- U34: at (55.0, 72.0) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm.step`
- U35: at (48.0, 72.0) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm.step`
- U36: at (41.0, 72.0) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm.step`
- U37: at (34.0, 72.0) rot -90 deg, F.Cu **not fitted (DNP, not in BOM or CPL)**; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm.step`
- U38: at (27.0, 72.0) rot -90 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U33 | net at U34 | net at U35 | net at U36 | net at U37 | net at U38 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -2.475 | -1.905 | 1.95x0.6 Roundrect |  | SMD | RO | unconnected-(U33-RO-Pad1) | unconnected-(U34-RO-Pad1) | unconnected-(U35-RO-Pad1) | unconnected-(U36-RO-Pad1) | unconnected-(U37-RO-Pad1) | H_STATUS |
| 2 | -2.475 | -0.635 | 1.95x0.6 Roundrect |  | SMD | ~{RE} | +3V3_H | +3V3_H | +3V3_H | +3V3_H | +3V3_H | GND_H |
| 3 | -2.475 | 0.635 | 1.95x0.6 Roundrect |  | SMD | DE | +3V3_H | +3V3_H | +3V3_H | +3V3_H | +3V3_H | GND_H |
| 4 | -2.475 | 1.905 | 1.95x0.6 Roundrect |  | SMD | DI | H_CLK | H_SYNC | H_X | H_Y | H_Z | GND_H |
| 5 | 2.475 | 1.905 | 1.95x0.6 Roundrect |  | SMD | GND | GND_H | GND_H | GND_H | GND_H | GND_H | GND_H |
| 6 | 2.475 | 0.635 | 1.95x0.6 Roundrect |  | SMD | A | CLK_P | SYNC_P | X_P | Y_P | Z_P | ST_P |
| 7 | 2.475 | -0.635 | 1.95x0.6 Roundrect |  | SMD | B | CLK_N | SYNC_N | X_N | Y_N | Z_N | ST_N |
| 8 | 2.475 | -1.905 | 1.95x0.6 Roundrect |  | SMD | VCC | +3V3_H | +3V3_H | +3V3_H | +3V3_H | +3V3_H | +3V3_H |

## U41, U42, U43, U44: EL357N(A)  (LCSC C359074)  footprint `Package_SO:SO-4_4.4x3.6mm_P2.54mm`

- U41: at (119.5, 50.0) rot 90 deg, F.Cu; MPN field `EL357N(A)(TA)-VG`; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SO-4_4.4x3.6mm_P2.54mm.step`
- U42: at (125.0, 50.0) rot 90 deg, F.Cu; MPN field `EL357N(A)(TA)-VG`; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SO-4_4.4x3.6mm_P2.54mm.step`
- U43: at (130.5, 50.0) rot 90 deg, F.Cu; MPN field `EL357N(A)(TA)-VG`; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SO-4_4.4x3.6mm_P2.54mm.step`
- U44: at (136.0, 50.0) rot 90 deg, F.Cu; MPN field `EL357N(A)(TA)-VG`; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/SO-4_4.4x3.6mm_P2.54mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U41 | net at U42 | net at U43 | net at U44 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -3.15 | -1.27 | 2.0x0.64 Rect |  | SMD |  | FL1 | FL2 | FL3 | FL4 |
| 2 | -3.15 | 1.27 | 2.0x0.64 Rect |  | SMD |  | 0V_F | 0V_F | 0V_F | 0V_F |
| 3 | 3.15 | 1.27 | 2.0x0.64 Rect |  | SMD |  | GND | GND | GND | GND |
| 4 | 3.15 | -1.27 | 2.0x0.64 Rect |  | SMD |  | IN1 | IN2 | IN3 | IN4 |

## U50: 74LVC1G02  (LCSC C2859595)  footprint `Package_TO_SOT_SMD:SOT-23-5`

- U50: at (66.0, 31.0) rot 0 deg, F.Cu; MPN field `SN74LVC1G02DBVT`; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23-5.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U50 |
|---|---|---|---|---|---|---|---|
| 1 | -1.1375 | -0.95 | 1.325x0.6 Roundrect |  | SMD |  | IN1 |
| 2 | -1.1375 | 0.0 | 1.325x0.6 Roundrect |  | SMD |  | IN2 |
| 3 | -1.1375 | 0.95 | 1.325x0.6 Roundrect |  | SMD | GND | GND |
| 4 | 1.1375 | 0.95 | 1.325x0.6 Roundrect |  | SMD |  | P1_OK |
| 5 | 1.1375 | -0.95 | 1.325x0.6 Roundrect |  | SMD | VCC | +3V3 |

## U53: 74LVC3G14  (LCSC C98856)  footprint `Package_SO:VSSOP-8_2.3x2mm_P0.5mm`

- U53: at (92.0, 31.0) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_SO.3dshapes/VSSOP-8_2.3x2mm_P0.5mm.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U53 |
|---|---|---|---|---|---|---|---|
| 1 | -1.4 | -0.75 | 1.25x0.35 Roundrect |  | SMD |  | DWELL_WIN |
| 2 | -1.4 | -0.25 | 1.25x0.35 Roundrect |  | SMD |  | NFAULT |
| 3 | -1.4 | 0.25 | 1.25x0.35 Roundrect |  | SMD |  | BTN_RC |
| 4 | -1.4 | 0.75 | 1.25x0.35 Roundrect |  | SMD | GND | GND |
| 5 | 1.4 | 0.75 | 1.25x0.35 Roundrect |  | SMD |  | BTN |
| 6 | 1.4 | 0.25 | 1.25x0.35 Roundrect |  | SMD |  | FAULT_F |
| 7 | 1.4 | -0.25 | 1.25x0.35 Roundrect |  | SMD |  | NDWELL |
| 8 | 1.4 | -0.75 | 1.25x0.35 Roundrect |  | SMD | VCC | +3V3 |

## U55, U57: 74LVC1G11  (LCSC C22046)  footprint `Package_TO_SOT_SMD:SOT-23-6`

- U55: at (70.0, 38.5) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23-6.step`
- U57: at (96.0, 38.5) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23-6.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U55 | net at U57 |
|---|---|---|---|---|---|---|---|---|
| 1 | -1.1375 | -0.95 | 1.325x0.6 Roundrect |  | SMD |  | P1_OK | GATE_DRV |
| 2 | -1.1375 | 0.0 | 1.325x0.6 Roundrect |  | SMD | GND | GND | GND |
| 3 | -1.1375 | 0.95 | 1.325x0.6 Roundrect |  | SMD |  | P2_OK | DWELL_WIN |
| 4 | 1.1375 | 0.95 | 1.325x0.6 Roundrect |  | SMD |  | PERMITS_OK | GATE_FINAL |
| 5 | 1.1375 | 0.0 | 1.325x0.6 Roundrect |  | SMD | VCC | +3V3 | +3V3 |
| 6 | 1.1375 | -0.95 | 1.325x0.6 Roundrect |  | SMD |  | NFAULT | PERMIT |

## U56: 74LVC1G175  (LCSC C128412)  footprint `Package_TO_SOT_SMD:SOT-23-6`

- U56: at (78.0, 38.5) rot 0 deg, F.Cu; MPN field ``; 3D model `${KICAD9_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23-6.step`

| pad | lx | ly | size | drill | type | symbol pin name | net at U56 |
|---|---|---|---|---|---|---|---|
| 1 | -1.1375 | -0.95 | 1.325x0.6 Roundrect |  | SMD | C | BTN |
| 2 | -1.1375 | 0.0 | 1.325x0.6 Roundrect |  | SMD | GND | GND |
| 3 | -1.1375 | 0.95 | 1.325x0.6 Roundrect |  | SMD | D | PERMITS_OK |
| 4 | 1.1375 | 0.95 | 1.325x0.6 Roundrect |  | SMD | Q | PERMIT |
| 5 | 1.1375 | 0.0 | 1.325x0.6 Roundrect |  | SMD | VCC | +3V3 |
| 6 | 1.1375 | -0.95 | 1.325x0.6 Roundrect |  | SMD | ~{CLR} | PERMITS_OK |
