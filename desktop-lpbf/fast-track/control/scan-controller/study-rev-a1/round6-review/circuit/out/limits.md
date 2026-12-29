<!-- written by checks/limits.py; values from round6/design.py, limits from the makers' data sheets -->

#### rails

| What | Value | Limit or need | Result | Source | Note |
|---|---|---|---|---|---|
| +5V (buck), min / typ / max | 4.839 / 4.992 / 5.145 V | PS1, PS2 input 4.5 to 5.5 V | ok | LM5164 VREF 1.181-1.218 V; RLT and EVISUN B05xxS-1WR3 input range | the type 3 ripple injection adds about +0.06 V at 24 V in |
| load on PS2 (+12V_L): idle / gate on / worst | 16 mA (19 %) / 35 mA (41 %) / 48 mA (57 %) | 10 to 100 % of 84 mA | ok | EVISUN B0512S-1WR3: 8.4 mA minimum load | sum of data-sheet supply currents; estimate |
| +12V_L over load, part and +5V tolerance | 11.03 to 13.57 V (typ 12.27 V) | U20 6 to 18 V (20 V abs), U27 4.5 to 18 V (20 V abs), U26 4.5 to 36 V, U22 7.5 to 20 V in | ok | EVISUN envelope Fig. 1; SLUSDV5B 6.1/6.3; SLUSAY4D 8.1/8.3; UMW 78L05 |  |
| capacitance PS1 must charge, nominal values: on +5V_H / with +3V3_H behind U30 | 10.0 / 32.8 uF | RLT: 10 uF in its table of output capacitors, 'must not be too large' (note 3); no maximum given | at the table's value on the pin; 3.3 times it with U30's capacitors; no stated limit | RLT B0505S-1WR3, capacitor table and note 3 | for comparison EVISUN's sheet gives 2400 uF for its own B0505S-1WR3; known (the Dec 23 review, item 4); added on a last pass at 11:20 UTC |
| capacitance PS2 must charge, nominal values: on +12V_L / with +5V_L behind U22 | 13.3 / 24.8 uF | EVISUN: 560 uF at most (2.2 uF recommended) | ok | EVISUN B0512S-1WR3, selection table and table 1 | added on a last pass at 11:20 UTC |

#### power

| What | Value | Limit or need | Result | Source | Note |
|---|---|---|---|---|---|
| U22 78L05 (SOT-89) dissipation, typ / max | 160 / 307 mW | UMW: 400 mW (no ambient temperature beside it; 25 C assumed), junction to 120 C: about 295 mW in a 50 C box (straight-line derating) | ok at typical values; no margin at the worst corner | UMW 78L05, absolute maximum table | round 4 carried a second 6N137 and R31's 5 mA on this rail: round 6 is cooler here |

#### gate

| What | Value | Limit or need | Result | Source | Note |
|---|---|---|---|---|---|
| U20 IN from a real request, +3V3 = 3.135 V | 2.45 V | VINH 2.0 V max | ok | SLUSDV5B 6.9 | ratio 0.806 to 0.823 |
| U20 IN from a real request at U20's highest lockout-off level, +3V3 = 2.65 V | 2.06 V | VINH 2.0 V max | ok | SLUSDV5B 6.9 | so a real request is passed for every +3V3 at which U20 is awake |
| U20 IN with U57's output at a 1.65 V rail (below that the 74LVC is unspecified) | 1.36 V | VINH 1.6 V min | ok | SLUSDV5B 6.9; SN74LVC1G11 VCC 1.65 V min | U20 is locked out below 2.35 V of +3V3 anyway (VCCI_OFF min) |
| U20 IN never above VCCI | 0.823 x VCCI | VCCI + 0.5 V abs; "must not exceed VCCI" (8.3.2) | ok | SLUSDV5B 6.1, 8.3.2 |  |
| GATE_L with U20 locked out or unpowered (TI: OUT below 2.1 V at 200 mA) | 0.681 V | U27 VIN_L 1.0 V min | ok | SLUSDV5B VOAPD 2.1 V max; SLUSAY4D 8.5 | nothing here feeds current into OUT, so the real level is near 0 V |
| GATE_L with U20 on, +12V_L at its minimum | 3.41 V | U27 VIN_H 2.4 V max | ok | SLUSAY4D 8.5 | ratio 0.309 to 0.324 |
| GATE_L with U20 on, +12V_L at its maximum | 4.40 V | IN+ 20 V abs | ok | SLUSAY4D 8.1 |  |
| +12V_L below which U27 may stop reading a real request (GATE_L < 2.4 V) | 7.8 V | inside U20's own lockout band 4.7 to 5.9 V? no: above it | note | calculated | between U20's lockout (5.9 V at most) and this level a real request may or may not reach J3; a missing gate, never an extra one. gate_supply.py gives 7.9 V: it takes U27's own pull-down down to half its typical value (0.7 here) and 0.05 V off U20's high level |
| power in R31 + R33 with the gate on | 13 mW | 100 mW each | ok | calculated |  |
| NARM low (armed): U21 sinks | 5.4 mA | VOL 0.6 V max at 13 mA; U27 VIN_L 1.0 V min; Q1 Vth 1.0 V min | ok | Lite-On 6N137S; SLUSAY4D; JSCJ 2N7002 |  |
| NARM high (not armed) | 4.65 V | U27 VIN_H 2.4 V max; U21 VO 7 V abs | ok | Lite-On IOH 100 uA max into R32 |  |
| NARM with R32 open: U27's own IN- pull-up (about 200 k to +12V_L) | up to 13.6 V at about 60 uA | U21 VO 7 V abs max | note | SLUSAY4D block diagram; Lite-On abs max | single fault only; reads 'not armed', the safe way; new in round 6 because NARM now meets U27 directly |
| U21 LED current, min / typ / max | 6.8 / 11.8 / 14.9 mA | IFH 5 to 15 mA recommended, 20 mA abs | ok | Lite-On 6N137S recommended conditions; SN74LVC1G08 VOH |  |

#### field

| What | Value | Limit or need | Result | Source | Note |
|---|---|---|---|---|---|
| IN1-IN3 at 19.2 V: LED current, power in the 4.7 k | 3.2 mA, 48 mW | EL357N 50 mA abs; 250 mW (1206) | ok | Everlight EL357N; KENTO KT-0603G VF 2.5-3.0 V at 5 mA |  |
| IN1-IN3 at 24.0 V: LED current, power in the 4.7 k | 4.2 mA, 83 mW | EL357N 50 mA abs; 250 mW (1206) | ok | Everlight EL357N; KENTO KT-0603G VF 2.5-3.0 V at 5 mA |  |
| IN1-IN3 at 28.8 V: LED current, power in the 4.7 k | 5.2 mA, 129 mW | EL357N 50 mA abs; 250 mW (1206) | ok | Everlight EL357N; KENTO KT-0603G VF 2.5-3.0 V at 5 mA |  |
| IN4 with 24 V on it by mistake (J4 pin 4 sits beside the 24 V inputs) | 48 mA, 1.10 W in R44 | EL357N 50 mA abs; 0.25 W (1206) | FAIL | calculated | wiring slip only; R44 burns, the opto is at its limit |
| IN4 from a 3.3 V heartbeat | 4.5 mA | needs about 0.3 mA of collector current into 10 k | ok | EL357N rank A, CTR 80 % min at 5 mA |  |

#### shorts

| What | Value | Limit or need | Result | Source | Note |
|---|---|---|---|---|---|
| GATE_OUT shorted to GND_L with the gate on: R34 | 1.84 W while on (PS2 limits it: 84 mA rated is 0.71 W) | 0.10 W | FAIL | calculated | R34 overheats on a shorted gate lead; it fails toward 'no gate' |
| AOUT shorted to GND_L while armed and commanded high: R29 | 0.21 W | 0.10 W | FAIL | OPA197 ISC 65 mA typ | R29 at twice its rating and PS2 near or over its rated current for as long as the short lasts |
| RS-422 driver outputs shorted (4 fitted) | up to 4 x 250 mA asked of +3V3_H | PS1 200 mA rated; RLT: no overload protection | FAIL | MaxLinear SP3485 +/-250 mA; RLT B0505S-1WR3 note 2 | a shorted DB-25 cable overloads PS1; U30 limits at 0.9 to 1.5 A, far above PS1 |

#### head

| What | Value | Limit or need | Result | Source | Note |
|---|---|---|---|---|---|
| R20 (STATUS termination) with the head driving 2.0 V differential (RS-422 minimum) | 33 mW in R20 | 100 mW | ok | calculated | the head's driver is not documented in the repo |
| R20 (STATUS termination) with the head driving 3.1 V differential (5 V driver, typical) | 80 mW in R20 | 100 mW | ok | calculated | the head's driver is not documented in the repo |
| R20 (STATUS termination) with the head driving 3.7 V differential (5 V driver, strong) | 114 mW in R20 | 100 mW | FAIL | calculated | the head's driver is not documented in the repo |
| STATUS fail-safe bias with the cable unplugged | 268 mV | receiver threshold +200 mV max | ok | MaxLinear SP3485 |  |

#### analog

| What | Value | Limit or need | Result | Source | Note |
|---|---|---|---|---|---|
| gain and full scale | 4.010, 10.025 V | 0 to 10 V | ok | design.py |  |
| headroom at full scale with +12V_L at its minimum | 1.00 V | OPA197 needs about 0.2 V at 1.3 mA | ok | OPA197 output swing |  |
| gain error from R29 into the laser's analog input (10 k, the spec's figure) | -0.50 % |  | ok | calculated |  |
| AOUT with the clamp on (Q1 at 7 ohm max, VGS 5 V) and the DAC at full scale | 70 mV | laser reads under 1 V as its minimum | ok | JSCJ 2N7002 |  |

#### timers

| What | Value | Limit or need | Result | Source | Note |
|---|---|---|---|---|---|
| frame: window min / nominal / max | 28.2 / 33.1 / 41.6 us | one SYNC edge every 10 us (2 MHz, 20-bit frames) | ok | Nexperia 74LVC1G123 rev. 8: tW = K x R x C; C14 is a 5 % C0G of 1 nF, 0.3 % over temperature | K taken as 1.0 / 1.1 / 1.3 at 1 nF, read off Nexperia's curve (Fig. 16), which rises below 10 nF; my reading |
| heartbeat: window min / nominal / max | 3.6 / 5.0 / 6.7 ms | a WD_HB rising edge every 2 ms | ok | Nexperia 74LVC1G123 rev. 8: tW = K x R x C with K = 1 above 10 nF; its table gives 1.05 x typ at most at 100 nF and 1.10 x at 10 nF (10 kOhm), no minimum; X7R 10 % and +/-15 % | the lower end of K is not in the data sheet; 0.95 assumed |
| host: window min / nominal / max | 179.2 / 249.0 / 334.0 ms | an IN4 falling edge every 50 ms (20 Hz, the spec's least; PR 556's source: 20 ms) | ok | Nexperia 74LVC1G123 rev. 8: tW = K x R x C with K = 1 above 10 nF; its table gives 1.05 x typ at most at 100 nF and 1.10 x at 10 nF (10 kOhm), no minimum; X7R 10 % and +/-15 % | the lower end of K is not in the data sheet; 0.95 assumed |
| tmax: window min / nominal / max | 71.9 / 100.0 / 134.2 ms | longest gate a good program makes: 50.2 ms (spec) | ok | Nexperia 74LVC1G123 rev. 8: tW = K x R x C with K = 1 above 10 nF; its table gives 1.05 x typ at most at 100 nF and 1.10 x at 10 nF (10 kOhm), no minimum; X7R 10 % and +/-15 % | the lower end of K is not in the data sheet; 0.95 assumed |
| tmax_jp2: window min / nominal / max | 309.4 / 430.0 / 576.9 ms | T3 contours 293 ms (spec) | ok | Nexperia 74LVC1G123 rev. 8: tW = K x R x C with K = 1 above 10 nF; its table gives 1.05 x typ at most at 100 nF and 1.10 x at 10 nF (10 kOhm), no minimum; X7R 10 % and +/-15 % | the lower end of K is not in the data sheet; 0.95 assumed |

#### entry

| What | Value | Limit or need | Result | Source | Note |
|---|---|---|---|---|---|
| hot plug at 24 V: I2t through F1 with 0.3 ohm of source, fuse and diode, C1 ESR 0.3 ohm | 0.0194 A2s | nominal melting I2t (Littelfuse 0466001) | see note | energy lost in the series path = C V^2 / 2 | compare with the fuse's melting I2t in the data sheet |
| hot plug at 24 V: I2t through F1 with 0.6 ohm of source, fuse and diode, C1 ESR 1.0 ohm | 0.0077 A2s | nominal melting I2t (Littelfuse 0466001) | see note | energy lost in the series path = C V^2 / 2 | compare with the fuse's melting I2t in the data sheet |
