# Tables written by compare_kit_round6.py

Sources: the kit, PR 649 @ 24ce205; round 6, PR 653 @ 43c39a4 (`study-rev-a1/round6/`); the firmware, PR 556 @ 6b4855a. Every cell is read from the files by the script; nothing is typed in by hand except the Pico module's pad numbering (Raspberry Pi's pinout).

- rev A: A1's pins in `design.py` against the exported netlist: identical (36 netted pads)
- round 6: A1's pins in `design.py` against the exported netlist: identical (36 netted pads)
- round 6: A1's pads in the board file against `design.py`: identical

## 1. GPIO by GPIO

| GPIO | A1 pad | Kit `pico/main.py`: name, what it does | Round 6 net | Rev A net | PR 556 `main.c` | Same? |
|---|---|---|---|---|---|---|
| GP0 | 1 | PERMIT: input, no pull, read in STATUS | PERMIT_RB | PERMIT_RB | PIN_PERMIT: in (gpio, no pull) | yes |
| GP1 | 2 | SERVICE: input, no pull, read in STATUS | SERVICE | SERVICE | PIN_SERVICE: in (gpio, no pull) | yes |
| GP2 | 4 | CLK: output, off level 1; SM0 xy2_frames (sideset) | XY_CLK | XY_CLK | xy2_100 PIO: out (PIO xy2_100) | yes |
| GP3 | 5 | SYNC: output, off level 0; SM0 xy2_frames (sideset) | XY_SYNC | XY_SYNC | xy2_100 PIO: out (PIO xy2_100) | yes |
| GP4 | 6 | XDAT: output, off level 0; SM0 xy2_frames (out) | XY_X | XY_X | xy2_100 PIO: out (PIO xy2_100) | yes |
| GP5 | 7 | YDAT: output, off level 0; SM0 xy2_frames (out) | XY_Y | XY_Y | xy2_100 PIO: out (PIO xy2_100) | yes |
| GP6 | 9 | ZDAT: output, off level 0; plain GPIO, held | XY_Z | XY_Z | xy2_100 PIO: out (PIO xy2_100) | yes |
| GP7 | 10 | XY_STATUS: input, no pull, read in STATUS | XY_STATUS | XY_STATUS | xy2_100 PIO: in (PIO xy2_100) | yes |
| GP8 | 11 | GATE_REQ: output, off level 0; SM5 gate_req (set) | GATE_REQ | GATE_REQ | PIN_GATE: out (PIO xy2_100) | yes |
| GP9 | 12 | WD_HB: output, off level 0; SM4 wd_hb (set) | WD_HB | WD_HB | PIN_HB: out (gpio, toggled each ms while core 1's frames advance) | yes |
| GP10 | 14 | DAC_SCLK: output, off level 0; plain GPIO, held | DAC_SCLK | DAC_SCLK | PIN_DAC_SCK: out (PIO dac8551) | yes |
| GP11 | 15 | DAC_MOSI: output, off level 0; plain GPIO, held | DAC_MOSI | DAC_MOSI | PIN_DAC_DIN: out (PIO dac8551) | yes |
| GP12 | 16 | LASER_PG: input, no pull, read in STATUS | LASER_PG | LASER_PG | PIN_LASER_PG: in (gpio, no pull) | yes |
| GP13 | 17 | DAC_CS: output, off level 1; plain GPIO, held | DAC_CS | DAC_CS | PIN_DAC_SYNC: out (PIO dac8551) | yes |
| GP14 | 19 | ARM: input, no pull, read in STATUS | ARM | ARM | PIN_ARM: in (gpio, no pull) | yes |
| GP15 | 20 | AUX1: output, off level 0; plain GPIO, held | AUX1_RAW | AUX1_RAW | PIN_AUX1: out (PIO dac8551) | yes |
| GP16 | 21 | not touched | ETH_MISO | ETH_MISO | not touched | yes |
| GP17 | 22 | not touched | ETH_CS | ETH_CS | not touched | yes |
| GP18 | 24 | not touched | ETH_SCK | ETH_SCK | not touched | yes |
| GP19 | 25 | not touched | ETH_MOSI | ETH_MOSI | not touched | yes |
| GP20 | 26 | HOST_OK: input, no pull, read in STATUS | HOST_RB | HOST_RB | PIN_HOST_OK: in (gpio, no pull) | yes |
| GP21 | 27 | not touched | ETH_RST | ETH_RST | not touched | yes |
| GP22 | 29 | IN1: input, no pull, read in STATUS | IN1 | IN1 | PIN_IN1: in (gpio, no pull) | yes |
| GP25 | - | Pin("LED"): the module's LED | (on the module: LED) | (on the module: LED) | not touched | yes |
| GP26 | 31 | IN2: input, no pull, read in STATUS | IN2 | IN2 | PIN_IN2: in (gpio, no pull) | yes |
| GP27 | 32 | IN3: input, no pull, read in STATUS | IN3 | IN3 | PIN_IN3: in (gpio, no pull) | yes |
| GP28 | 34 | IN4: input, no pull, read in STATUS | IN4 | IN4 | not touched | kit reads it, firmware doesn't use it |

PR 556's XY2-100 state machine writes six `out` pins, GP3-GP8 (SYNC, X, Y, Z, STATUS, GATE), and sets pin directions for four of them plus GATE; GP7 stays an input. Its DAC state machine's `set` pins are GP13-GP15, with GP14's direction left alone (it is never made an output in the init function).

### The kit's README pin table against round 6

| README row (GPIO, net as the kit writes it) | Round 6 nets on those pads | Same? |
|---|---|---|
| GPIO (A1 pad): Net |  | yes |
| GP2 (4): XY_CLK | XY_CLK | yes |
| GP3 (5): XY_SYNC | XY_SYNC | yes |
| GP4 (6), GP5 (7): XY_X, XY_Y | XY_X, XY_Y | yes |
| GP6 (9): XY_Z | XY_Z | yes |
| GP8 (11): GATE_REQ | GATE_REQ | yes |
| GP9 (12): WD_HB | WD_HB | yes |
| GP10, GP11, GP13 (14, 15, 17): DAC_SCLK, DAC_MOSI, DAC_CS | DAC_SCLK, DAC_MOSI, DAC_CS | yes |
| GP15 (20): AUX1_RAW | AUX1_RAW | yes |
| GP0, GP1, GP7, GP12, GP14, GP20, GP22, GP26-28: PERMIT_RB, SERVICE, XY_STATUS, LASER_PG, ARM, HOST_RB, IN1-IN4 | PERMIT_RB, SERVICE, XY_STATUS, LASER_PG, ARM, HOST_RB, IN1, IN2, IN3, IN4 | yes |
| GP16-19, GP21: ETH_* | ETH_MISO, ETH_CS, ETH_SCK, ETH_MOSI, ETH_RST | yes |

## 2. Every reference designator the kit names: rev A against round 6

95 designators found in CHECKLIST.md, README.md, bringup.py, board_map.py and the two Pico programs. Only the rows that differ are listed; the rest have the same value, the same net on every pin and the same fitted state on both boards.

| Ref | Named at (first three) | Rev A | Round 6 | Difference |
|---|---|---|---|---|
| Q2 | CHECKLIST.md:71 | 2N7002 {'1': 'NARM', '2': 'GND_L', '3': 'ARM_L'} | **not on the board** | removed |
| R8 | README.md:96, main.py:41 | 100k | 4.7k | value 100k -> 4.7k |
| R9 | README.md:97, main.py:42 | 100k | 4.7k | value 100k -> 4.7k |
| R33 | CHECKLIST.md:71 | 10k | 4.7k | value 10k -> 4.7k; pin 1 +5V_L -> GND_L; pin 2 ARM_L -> GATE_L |
| U20 | CHECKLIST.md:18, CHECKLIST.md:40, README.md:69 +2 | 6N137S | UCC5304DWVR | value 6N137S -> UCC5304DWVR; footprint SMDIP-8_W9.53mm -> SOIC-8_7.5x5.85mm_P1.27mm; pin 1 (none) -> GATE_IN; pin 2 OPTO_G_A -> +3V3; pin 3 GND -> +3V3; pin 4 (none) -> GND; pin 6 NGATE -> GND_L; pin 7 +5V_L -> GATE_ISO_OUT; pin 8 +5V_L -> +12V_L |
| U21 | CHECKLIST.md:71 | 6N137S | 6N137S-TA1-L | value 6N137S -> 6N137S-TA1-L |
| U27 | CHECKLIST.md:71, README.md:69, board_map.py:136 +1 | UCC27517DBVR | UCC27517DBVR | pin 3 ARM_L -> GATE_L; pin 4 NGATE -> NARM |

Same on both boards (88): A1, C14, C52, C60, C61, C62, C63, C64, C65, C66, C67, C68, C69, C70, C71, D4, D5, D6, D7, D8, D9, D41, D42, D43, D60, D61, D62, F1, J1, J2, J3, J4, J6, J7, J9, JP1, JP2, R10, R38, R51, R52, R53, R60, R61, R67, SW2, TP1, TP2, TP3, TP10, TP11, TP12, TP13, TP14, TP15, TP16, TP17, TP18, TP19, TP20, TP21, TP22, TP30, TP31, TP40, TP41, TP43, TP44, TP45, U10, U11, U12, U13, U23, U31, U32, U37, U41, U42, U43, U50, U51, U52, U53, U54, U55, U56, U57

### Round 6 parts that differ from rev A and that the kit never names

| Ref | Rev A | Round 6 |
|---|---|---|
| C79 | (none) | 10nF 50V {'1': 'GATE_OUT', '2': 'GND_L'} |
| C81 | (none) | 100nF {'1': '+3V3', '2': 'GND'} |
| C82 | (none) | 100nF {'1': '+12V_L', '2': 'GND_L'} |
| R12 | 150R {'1': 'GATE_FINAL', '2': 'OPTO_G_A'} | 2.2k {'1': 'GATE_FINAL', '2': 'GATE_IN'} |
| R31 | 1k {'1': '+5V_L', '2': 'NGATE'} | 10k {'1': 'GATE_L', '2': 'GATE_ISO_OUT'} |
| R39 | (none) | 10k {'1': 'GATE_IN', '2': 'GND'} |

## 3. Test points: the kit's name, the net, and what round 6 prints

| TP | Net rev A | Net round 6 | Kit's label (board_map.py) | Round 6 `design.py` label | Nearest silkscreen text on round 6 that is not a reference (distance) | Moved, rev A -> round 6 |
|---|---|---|---|---|---|---|
| TP1 | +24V | +24V | (not labeled) | 24V | 24V (2.8 mm) | 0.0 mm |
| TP2 | +5V | +5V | TP2 5V | 5V | 5V (2.2 mm) | 0.0 mm |
| TP3 | GND | GND | TP3 GND | GND | GND (2.1 mm) | 0.0 mm |
| TP10 | XY_CLK | XY_CLK | (not labeled) | CLK | XY_X (3.9 mm) | 0.0 mm |
| TP11 | XY_SYNC | XY_SYNC | TP11 SYNC | SYNC | XY_SYNC (2.0 mm) | 0.0 mm |
| TP12 | XY_X | XY_X | (not labeled) | X | XY_X (2.0 mm) | 0.0 mm |
| TP13 | XY_Y | XY_Y | (not labeled) | Y | XY_Y (3.1 mm) | 0.0 mm |
| TP14 | WD_HB | WD_HB | TP14 WD_HB | HB | WD_HB (2.0 mm) | 0.0 mm |
| TP15 | ARM | ARM | TP15 ARM | ARM | ARM (2.1 mm) | 0.0 mm |
| TP16 | GATE_REQ | GATE_REQ | TP16 GATE_REQ | GREQ | GATE_REQ (4.9 mm) | 0.0 mm |
| TP17 | GATE_DRV | GATE_DRV | (not labeled) | GDRV | ARM (3.6 mm) | 0.0 mm |
| TP18 | +3V3 | +3V3 | TP18 3.3V | 3V3 | 3V3 (2.7 mm) | 0.0 mm |
| TP19 | GATE_FINAL | GATE_FINAL | TP19 GATE (logic) | GOUT | PERMIT (4.7 mm) | 0.0 mm |
| TP20 | PERMIT | PERMIT | TP20 PERMIT | PRMT | PERMIT (3.9 mm) | 0.0 mm |
| TP21 | DWELL_WIN | DWELL_WIN | (not labeled) | DWL | DWELL_WIN (5.3 mm) | 0.0 mm |
| TP22 | P2_OK | P2_OK | TP22 HOST | HOST | P2_OK (2.0 mm) | 0.0 mm |
| TP30 | +3V3_H | +3V3_H | TP30 3.3V HEAD | 3V3H | 3V3_H (2.2 mm) | 0.0 mm |
| TP31 | GND_H | GND_H | TP31 0V HEAD | GNDH | GND_H (3.7 mm) | 0.0 mm |
| TP40 | +12V_L | +12V_L | TP40 12V LASER | 12VL | 12V_L (2.1 mm) | 0.0 mm |
| TP41 | +5V_L | +5V_L | TP41 5V LASER | 5VL | 5V_L (2.0 mm) | 0.0 mm |
| TP42 | DAC_OUT | DAC_OUT | (not labeled) | DAC | DAC_OUT (2.4 mm) | 0.0 mm |
| TP43 | AOUT | AOUT | TP43: not the gate | AOUT | 2 (1.9 mm) | 0.0 mm |
| TP44 | GATE_OUT | GATE_OUT | TP44 GATE OUT | GATE | 1 (3.3 mm) | 0.0 mm |
| TP45 | GND_L | GND_L | TP45 0V LASER | GNDL | GND_L (2.1 mm) | 0.0 mm |

## 4. Positions: the kit's board map (drawn from rev A's board file) against round 6's board

| Ref | Rev A x, y, rot | Round 6 x, y, rot | Moved |
|---|---|---|---|

0 of the 94 named parts that are on both boards moved by more than 0.3 mm or turned; the largest move is 0.0 mm (-).

### The kit's place phrases, checked on both boards (KiCad frame: +x right, +y down)

| Phrase (kit) | Rev A | Round 6 |
|---|---|---|
| zoom map: "pin 1 of every chip here is at its top left" (U10, U11, U12, U13, U50, U51, U52, U53, U54, U55, U56, U57) | U10 yes; U11 yes; U12 yes; U13 yes; U50 yes; U51 yes; U52 yes; U53 yes; U54 yes; U55 yes; U56 yes; U57 yes | U10 yes; U11 yes; U12 yes; U13 yes; U50 yes; U51 yes; U52 yes; U53 yes; U54 yes; U55 yes; U56 yes; U57 yes |
| CHECKLIST B: "U20 pin 6 (lower edge, second from left)" | pin 6 net NGATE; pads left to right on its lower row: 5, 6, 7, 8 | pin 6 net GND_L; pads left to right on its lower row: 5, 6, 7, 8 |
| CHECKLIST B, step 2: "R67 left end" (the kit means P1_OK) | left pad is pin 1, net P1_OK | left pad is pin 1, net P1_OK |
| CHECKLIST B: "C61 lower end" | lower pad is pin 2, net DW_RC | lower pad is pin 2, net DW_RC |
| bringup.py step 11: RUN is "the 11th pad from the USB end" of the lower row, "just above R52's left end" | A1 pad 30 at (137.9, 25.2); R52 pads at 1 (138.9, 28.4) +3V3, 2 (140.5, 28.4) IN2; A1 turned -90 | A1 pad 30 at (137.9, 25.2); R52 pads at 1 (138.9, 28.4) +3V3, 2 (140.5, 28.4) IN2; A1 turned -90 |
| CHECKLIST A: "+24 V in pin 1, the square pad under F1" | J1 pad 1 (+24V_IN) at (148.0, 90.0); F1 at (148.0, 84.5) | J1 pad 1 (+24V_IN) at (148.0, 90.0); F1 at (148.0, 84.5) |
| bringup.py step 4: SW2 is "at the left end of the gate logic block" | SW2 at (60.0, 35.0); U50-U57 span x 66.0 to 96.0 | SW2 at (60.0, 35.0); U50-U57 span x 66.0 to 96.0 |
| bringup.py step 2: "D41-D43 (next to U41-U43)" | D41 to U41 5.9 mm; D42 to U42 6.6 mm; D43 to U43 8.5 mm | D41 to U41 5.9 mm; D42 to U42 6.6 mm; D43 to U43 8.5 mm |
| SETUP: "TP43, next to TP44, is NOT the gate" | TP43 (AOUT) to TP44 (GATE_OUT): 7.4 mm | TP43 (AOUT) to TP44 (GATE_OUT): 7.4 mm |

## 5. The pins CHECKLIST.md names (section A's bridges and opens, section B's probes): nets on both boards

| Where (CHECKLIST.md) | Rev A nets | Round 6 nets | Same? |
|---|---|---|---|
| A: U57 4-5 | 4 GATE_FINAL, 5 +3V3 | 4 GATE_FINAL, 5 +3V3 | yes |
| A: U57 5-6 | 5 +3V3, 6 PERMIT | 5 +3V3, 6 PERMIT | yes |
| A: U56 4-5-6 | 4 PERMIT, 5 +3V3, 6 PERMITS_OK | 4 PERMIT, 5 +3V3, 6 PERMITS_OK | yes |
| A: U55 4-5 | 4 PERMITS_OK, 5 +3V3 | 4 PERMITS_OK, 5 +3V3 | yes |
| A: U50 1-2-3 | 1 IN1, 2 IN2, 3 GND | 1 IN1, 2 IN2, 3 GND | yes |
| A: U41 3-4 | 3 GND, 4 IN1 | 3 GND, 4 IN1 | yes |
| A: U42 3-4 | 3 GND, 4 IN2 | 3 GND, 4 IN2 | yes |
| A: U20 5-6 | 5 GND_L, 6 NGATE | 5 GND_L, 6 GND_L | **NO** |
| A: U13 1-2 | 1 GATE_REQ, 2 ARM | 1 GATE_REQ, 2 ARM | yes |
| A: U51 pins 5-8 | 5 P2_OK, 6 HBP_C, 7 HBP_RC, 8 +3V3 | 5 P2_OK, 6 HBP_C, 7 HBP_RC, 8 +3V3 | yes |
| A: U52 pins 5-8 | 5 DWELL_WIN, 6 DW_C, 7 DW_RC, 8 +3V3 | 5 DWELL_WIN, 6 DW_C, 7 DW_RC, 8 +3V3 | yes |
| A: U10 pins 6-8 | 6 WDS_C, 7 WDS_RC, 8 +3V3 | 6 WDS_C, 7 WDS_RC, 8 +3V3 | yes |
| A: U12 pins 6-8 | 6 WDH_C, 7 WDH_RC, 8 +3V3 | 6 WDH_C, 7 WDH_RC, 8 +3V3 | yes |
| A: Pico pins 28-29 | 28 GND, 29 IN1 | 28 GND, 29 IN1 | yes |
| A: Pico pins 31-32 | 31 IN2, 32 IN3 | 31 IN2, 32 IN3 | yes |
| A: Pico pins 10-11-12 | 10 XY_STATUS, 11 GATE_REQ, 12 WD_HB | 10 XY_STATUS, 11 GATE_REQ, 12 WD_HB | yes |
| A: U50 1, 2, 4 | 1 IN1, 2 IN2, 4 P1_OK | 1 IN1, 2 IN2, 4 P1_OK | yes |
| A: U55 1, 3, 4 | 1 P1_OK, 3 P2_OK, 4 PERMITS_OK | 1 P1_OK, 3 P2_OK, 4 PERMITS_OK | yes |
| A: U56 4, 6 | 4 PERMIT, 6 PERMITS_OK | 4 PERMIT, 6 PERMITS_OK | yes |
| A: U57 6 | 6 PERMIT | 6 PERMIT | yes |
| A: U51 5, 7 | 5 P2_OK, 7 HBP_RC | 5 P2_OK, 7 HBP_RC | yes |
| A: U52 5, 7 | 5 DWELL_WIN, 7 DW_RC | 5 DWELL_WIN, 7 DW_RC | yes |
| A: U13 1 | 1 GATE_REQ | 1 GATE_REQ | yes |
| A: U10 1, 5 | 1 GND, 5 SYNC_OK | 1 GND, 5 SYNC_OK | yes |
| A: U12 1, 4, 5 | 1 GND, 4 GND, 5 HB_OK | 1 GND, 4 GND, 5 HB_OK | yes |
| A: U51 1 | 1 IN4 | 1 IN4 | yes |
| A: U52 8 | 8 +3V3 | 8 +3V3 | yes |
| A: U53 1, 4, 5, 8 | 1 DWELL_WIN, 4 GND, 5 BTN, 8 +3V3 | 1 DWELL_WIN, 4 GND, 5 BTN, 8 +3V3 | yes |
| A, B: R51 | 1 +3V3, 2 IN1 | 1 +3V3, 2 IN1 | yes |
| A, B: R52 | 1 +3V3, 2 IN2 | 1 +3V3, 2 IN2 | yes |
| A: R60 | 1 +3V3, 2 HBP_RC | 1 +3V3, 2 HBP_RC | yes |
| A: R61 | 1 +3V3, 2 DW_RC | 1 +3V3, 2 DW_RC | yes |
| A, B: C60 | 1 HBP_C, 2 HBP_RC | 1 HBP_C, 2 HBP_RC | yes |
| A, B: C61 | 1 DW_C, 2 DW_RC | 1 DW_C, 2 DW_RC | yes |
| A: C71 (the C61-C71 gap) | 1 +3V3, 2 GND | 1 +3V3, 2 GND | yes |
| B: U56 pin 6 | 6 PERMITS_OK | 6 PERMITS_OK | yes |
| B: R67 | 1 P1_OK, 2 LED_P1 | 1 P1_OK, 2 LED_P1 | yes |
| B: Pico pin 29 | 29 IN1 | 29 IN1 | yes |
| B: Pico pin 31 | 31 IN2 | 31 IN2 | yes |
| B: Pico pin 32 | 32 IN3 | 32 IN3 | yes |
| B: U20 pin 6 | 6 NGATE | 6 GND_L | **NO** |
| C11: Pico pin 30 (RUN) | 30 (none) | 30 (none) | yes |
| D: Q2 | 1 NARM, 2 GND_L, 3 ARM_L | not on the board | **NO** |
| D: U21 pins 5-6 | 5 GND_L, 6 NARM | 5 GND_L, 6 NARM | yes |
| D: R33 | 1 +5V_L, 2 ARM_L | 1 GND_L, 2 GATE_L | **NO** |
| C setup: J3 pins 1-2 | 1 GATE_OUT, 2 GND_L | 1 GATE_OUT, 2 GND_L | yes |
| C setup: J4 pins 1-5 | 1 FIN1, 2 FIN2, 3 FIN3, 4 FIN4, 5 0V_F | 1 FIN1, 2 FIN2, 3 FIN3, 4 FIN4, 5 0V_F | yes |
| C setup: J1 pins 1-2 | 1 +24V_IN, 2 GND | 1 +24V_IN, 2 GND | yes |
| README fails table: U27 4-5 | 4 NGATE, 5 GATE_DRV_L | 4 NARM, 5 GATE_DRV_L | **NO** |
| README fails table: U11 4-5 | 4 ARM, 5 +3V3 | 4 ARM, 5 +3V3 | yes |
| README fails table: U54 2-3 | 2 NDWELL, 3 GND | 2 NDWELL, 3 GND | yes |

## 6. What hangs on the nets that section B's meter readings rest on

| Net | Rev A: part pin (value) | Round 6: part pin (value) |
|---|---|---|
| GATE_REQ | A1-11 (Raspberry Pi Pico 2), R8-1 (100k), TP16-1 (GREQ), U13-1 (74LVC1G08) | A1-11 (Raspberry Pi Pico 2), R8-1 (4.7k), TP16-1 (GREQ), U13-1 (74LVC1G08) |
| WD_HB | A1-12 (Raspberry Pi Pico 2), R9-1 (100k), TP14-1 (HB), U12-2 (74LVC1G123) | A1-12 (Raspberry Pi Pico 2), R9-1 (4.7k), TP14-1 (HB), U12-2 (74LVC1G123) |
| ARM | A1-19 (Raspberry Pi Pico 2), R13-1 (150R), R14-1 (1k), TP15-1 (ARM), U11-4 (74LVC1G08), U13-2 (74LVC1G08) | A1-19 (Raspberry Pi Pico 2), R13-1 (150R), R14-1 (1k), TP15-1 (ARM), U11-4 (74LVC1G08), U13-2 (74LVC1G08) |
| GATE_FINAL | R12-1 (150R), R15-1 (1k), R17-1 (47R), TP19-1 (GOUT), U57-4 (74LVC1G11) | R12-1 (2.2k), R15-1 (1k), R17-1 (47R), TP19-1 (GOUT), U57-4 (74LVC1G11) |
| GATE_IN | (no such net) | R12-2 (2.2k), R39-1 (10k), U20-1 (UCC5304DWVR) |
| OPTO_G_A | R12-2 (150R), U20-2 (6N137S) | (no such net) |
| PERMIT | R64-1 (1k), R69-1 (1k), TP20-1 (PRMT), U56-4 (74LVC1G175), U57-6 (74LVC1G11) | R64-1 (1k), R69-1 (1k), TP20-1 (PRMT), U56-4 (74LVC1G175), U57-6 (74LVC1G11) |
| P1_OK | R67-1 (1k), U50-4 (74LVC1G02), U55-1 (74LVC1G11) | R67-1 (1k), U50-4 (74LVC1G02), U55-1 (74LVC1G11) |
| IN1 | A1-29 (Raspberry Pi Pico 2), R51-2 (10k), U41-4 (EL357N(A)), U50-1 (74LVC1G02) | A1-29 (Raspberry Pi Pico 2), R51-2 (10k), U41-4 (EL357N(A)), U50-1 (74LVC1G02) |
| IN2 | A1-31 (Raspberry Pi Pico 2), R52-2 (10k), U42-4 (EL357N(A)), U50-2 (74LVC1G02) | A1-31 (Raspberry Pi Pico 2), R52-2 (10k), U42-4 (EL357N(A)), U50-2 (74LVC1G02) |
| IN3 | A1-32 (Raspberry Pi Pico 2), R53-2 (10k), U43-4 (EL357N(A)) | A1-32 (Raspberry Pi Pico 2), R53-2 (10k), U43-4 (EL357N(A)) |
| NGATE | R31-2 (1k), U20-6 (6N137S), U27-4 (UCC27517DBVR) | (no such net) |
| GATE_ISO_OUT | (no such net) | R31-2 (10k), U20-7 (UCC5304DWVR) |
| GATE_L | (no such net) | R31-1 (10k), R33-2 (4.7k), U27-3 (UCC27517DBVR) |
| ARM_L | Q2-3 (2N7002), R33-2 (10k), U27-3 (UCC27517DBVR) | (no such net) |
| NARM | Q1-1 (2N7002), Q2-1 (2N7002), R32-2 (1k), U21-6 (6N137S) | Q1-1 (2N7002), R32-2 (1k), U21-6 (6N137S-TA1-L), U27-4 (UCC27517DBVR) |
| GATE_DRV_L | R34-1 (100R), R36-1 (4.7k), U27-5 (UCC27517DBVR) | R34-1 (100R), R36-1 (4.7k), U27-5 (UCC27517DBVR) |
| GATE_OUT | D11-1 (SMAJ15A), J3-1 (Laser), R34-2 (100R), R35-1 (10k), TP44-1 (GATE) | C79-1 (10nF 50V) DNP, D11-1 (SMAJ15A), J3-1 (Laser), R34-2 (100R), R35-1 (10k), TP44-1 (GATE) |
| AOUT | D10-1 (SMAJ12A), J3-3 (Laser), R29-2 (49.9R), R30-1 (100k), TP43-1 (AOUT) | D10-1 (SMAJ12A), J3-3 (Laser), R29-2 (49.9R), R30-1 (100k), TP43-1 (AOUT) |
| OPA_IN | C43-1 (1nF C0G), Q1-3 (2N7002), R26-2 (1.00k 0.1%), U26-3 (OPA197IDR) | C43-1 (1nF C0G), Q1-3 (2N7002), R26-2 (1.00k 0.1%), U26-3 (OPA197IDR) |
| DW_RC | C61-2 (1uF 50V X7R), JP2-2 (T_MAX 430 ms), R61-2 (100k 1%), U52-7 (74LVC1G123) | C61-2 (1uF 50V X7R), JP2-2 (T_MAX 430 ms), R61-2 (100k 1%), U52-7 (74LVC1G123) |
| DW_C | C61-1 (1uF 50V X7R), C62-1 (3.3uF 50V X7R), U52-6 (74LVC1G123) | C61-1 (1uF 50V X7R), C62-1 (3.3uF 50V X7R), U52-6 (74LVC1G123) |
| DW_JP | C62-2 (3.3uF 50V X7R), JP2-1 (T_MAX 430 ms) | C62-2 (3.3uF 50V X7R), JP2-1 (T_MAX 430 ms) |
| HBP_RC | C60-2 (1uF 50V X7R), R60-2 (249k 1%), U51-7 (74LVC1G123) | C60-2 (1uF 50V X7R), R60-2 (249k 1%), U51-7 (74LVC1G123) |
| WDS_RC | C14-2 (1nF C0G), R10-2 (30.1k 1%), U10-7 (74LVC1G123) | C14-2 (1nF C0G), R10-2 (30.1k 1%), U10-7 (74LVC1G123) |
| WDH_RC | C52-2 (100nF X7R), R38-2 (49.9k 1%), U12-7 (74LVC1G123) | C52-2 (100nF X7R), R38-2 (49.9k 1%), U12-7 (74LVC1G123) |
| SERVICE | A1-2 (Raspberry Pi Pico 2), JP1-1 (SERVICE), R66-2 (10k) | A1-2 (Raspberry Pi Pico 2), JP1-1 (SERVICE), R66-2 (10k) |
| BTN_RC | C64-1 (100nF), J9-1 (RESET (panel)), R63-2 (10k), SW2-1 (RESET), U53-3 (74LVC3G14) | C64-1 (100nF), J9-1 (RESET (panel)), R63-2 (10k), SW2-1 (RESET), U53-3 (74LVC3G14) |
| FIN4 | J4-4 (Status in), R44-1 (470R) | J4-4 (Status in), R44-1 (470R) |
| FL4 | D54-1 (1N4148W), R44-2 (470R), U44-1 (EL357N(A)) | D54-1 (1N4148W), R44-2 (470R), U44-1 (EL357N(A)) |
| IN4 | A1-34 (Raspberry Pi Pico 2), R54-2 (10k), U44-4 (EL357N(A)), U51-1 (74LVC1G123) | A1-34 (Raspberry Pi Pico 2), R54-2 (10k), U44-4 (EL357N(A)), U51-1 (74LVC1G123) |

## 7. The two host-beat programs

| | Kit `bring-up/pico/host_beat.py` (PR 649) | `xy2-100/host-beat/main.py` (PR 556, what `ftctl` feeds) |
|---|---|---|
| Output pin | GP15 | GP15 |
| Half period; frequency | 25 ms; 20 Hz | 10 ms; 50 Hz |
| Edge source | the main loop (`time.sleep_ms(1)` polling) | a `machine.Timer` callback |
| Starts beating | at power-up, with no host | only after an `F<ms>` line on USB (a lease of at most 1000 ms) |
| Stops beating | never by itself; BOOTSEL steps BEAT, HELD HIGH, HELD LOW | when the lease runs out or on `S`; pin low |
| Reads USB | no | yes: `F<ms>`, `S`, `?` |
| Answers `?` with its name | no | yes (`ft-beat 1 ...`) |
| Uses the BOOTSEL button | yes | no |
| Watchdog | none | WDT 2000 ms |
| Ctrl-C from USB | stops it (REPL) | ignored (`kbd_intr(-1)`) |
| LED | blinks in BEAT, on in HELD HIGH, off in HELD LOW | on while beating |

## 8. The kit's pass numbers against round 6's own simulation (`round6/circuit-checks/out/`)

| Step | Kit's range (in CHECKLIST.md?) | Round 6 simulated min | max | Kit's range covers it? |
|---|---|---|---|---|
| C8 gate-on time limit, JP2 open | 75-134 ms (yes) | 75.25 ms | 133.58 ms | yes |
| C8 with JP2 fitted (the kit calls it a fail) | 324-574 ms (yes) | 323.56 ms | 574.39 ms | yes |
| C7 host beat stopped, from the beat's last edge of either kind | 162-333 ms (yes) | 162.38 ms | 332.63 ms | yes |
| C7 the same from the last edge that retriggers U51 (the beat's last rising edge at J4-4, which is what the kit tells the person to measure from) | 162-333 ms (yes) | 187.36 ms | 332.61 ms | yes; the kit's low end is 25 ms under the simulated minimum |
| C9 frames stopped, from the last SYNC rising edge | 27-38 µs (yes) | 27.08 µs | 37.60 µs | yes |
| C9 heartbeat stopped, from the last WD_HB rising edge | 3.3-6.1 ms (yes) | 3.33 ms | 6.09 ms | yes |

The kit's limits for step 9 are 40 µs and 7 ms (CHECKLIST.md: found, found); spec.md §3 on the same branch still gives 35-45 µs as an estimate "to be simulated".

## 9. Terminal header holes (CHECKLIST.md lines 24-30 give rev A's)

| Header | Rev A drill | Round 6 drill |
|---|---|---|
| J1 | 1.4 mm | 1.6 mm |
| J3 | 1.2 mm | 1.4 mm |
| J4 | 1.2 mm | 1.4 mm |

## Differences the script flags

- Q2 is named by the kit and is not on round 6
- A: U20 5-6: rev A 5 GND_L, 6 NGATE; round 6 5 GND_L, 6 GND_L
- B: U20 pin 6: rev A 6 NGATE; round 6 6 GND_L
- D: Q2: rev A 1 NARM, 2 GND_L, 3 ARM_L; round 6 not on the board
- D: R33: rev A 1 +5V_L, 2 ARM_L; round 6 1 GND_L, 2 GATE_L
- README fails table: U27 4-5: rev A 4 NGATE, 5 GATE_DRV_L; round 6 4 NARM, 5 GATE_DRV_L
