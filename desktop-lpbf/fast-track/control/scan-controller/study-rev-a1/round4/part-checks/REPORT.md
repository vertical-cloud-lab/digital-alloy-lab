# Round 4 part checks: U50, U20/U21, Q2, R8/R9, C79 and the live stock read

Written 2026-12-25. Every number is marked **data sheet** (maker, document, page; links in section 9),
**read live** (UTC time on 2026-12-25, JLCPCB's assembly parts library unless LCSC is named) or
**calculated** (`scripts/calc.py`, output in `calculated.json`).

## The answer

| Ref | Pick | LCSC | Value string | Maker part number as JLCPCB lists it | JLCPCB stock (read live) | Library |
|---|---|---|---|---|---|---|
| U50 | TI SN74LVC1G02, DBVT reel | C2859595 | `74LVC1G02` | `SN74LVC1G02DBVT` | 583 at 11:53:43 UTC | extended |
| U20, U21 | Lite-On 6N137S-TA1-L | C92651 | `6N137S-TA1-L` | `6N137S-TA1-L` | 98,145 at 11:51:57 UTC | extended |
| Q2 | Nexperia BSS138P | C75547 | `BSS138P` | `BSS138P,215` | 281,459 at 11:51:35 UTC | extended |
| R8, R9 | 4.7 kΩ 1 % 0603 (R36's part) | C23162 | `4.7k` | `0603WAF4701T5E` (UNI-ROYAL) | 21,287,532 at 11:50:51 UTC | basic |
| C79, not fitted | 10 nF 50 V X7R ±10 % 0603 | C57112 | `10nF 50V` | `0603B103K500NT` (FH) | 7,014,952 at 11:37:56 UTC | basic |

- **In `round4/design.py`:** `Q2_PART = ("BSS138P", "C75547", "BSS138P,215")` replaces the placeholder.
  `OPTO_GATE` is right as it stands. Q1 stays 2N7002 (C8545), so the Q1/Q2 BOM line splits in two.
- **The placement rows of U20, U21, U50 and Q2 can stay as they are**, and the makers' leads sit on the
  board's pads (section 8).
- **R8 and R9 at 4.7 kΩ are fine.** They draw 0.70 mA, under the 2 mA at which the RP2350 guarantees
  2.62 V on its weakest drive setting, and they hold the pins at about 0.56 V against erratum RP2350-E9
  (section 4).
- **Every line of the BOM is in stock for 5 boards** (85 lines, 78 LCSC numbers, read 11:49 to 11:54 UTC,
  section 6). The thinnest lines are the 74LVC1G123 (1,154 for a need of 20) and U50 (583 for a need of 5).

Two things to decide:

1. **Lite-On's 10 kV/µs is rated with a 350 Ω load; the board has 1 kΩ (R31, R32).** The part is still
   the better choice (Everlight's 6N137 has no rated minimum), and every operating point is inside
   Lite-On's recommended conditions. But the rated minimum does not carry over to the output-high state,
   which is the safe state on both channels (gate off, disarmed). Restoring the rated condition would mean
   R31 and R32 near 360 to 390 Ω, which this report does not assume (section 2.3).
2. **Q2's off-state margin is real but thin in volts when hot.** With the lowest-threshold BSS138P the data
   sheet allows, at 70 °C and with the optocoupler's output at its 0.60 V limit, Q2 leaks 47 µA against a
   limit of 222 µA: ARM_L is 4.09 V against the driver's 2.4 V threshold. That factor of 4.7 is only
   0.11 V of optocoupler output voltage. No other BSS138 in the library does better on paper, and R33 is
   a weak lever (section 3.4).

## 1. U50 as C2859595

Read live at 11:37:24 UTC and again at 11:53:43 UTC: C2859595 is in JLCPCB's assembly library as Texas
Instruments `SN74LVC1G02DBVT`, SOT-23-5, **583 in stock**, **extended**, minimum 0 and attrition 0 in its
record, SMT assembly, "Economic and Standard". It can be bought. LCSC's own stock is 437 (read live
11:37 UTC). C16360, the DBVR reel the BOM had, reads 0 at JLCPCB and at LCSC (read live 11:37:27 UTC).

## 2. U20 and U21 as Lite-On 6N137S-TA1-L (C92651)

### 2.1 JLCPCB's library

Read live at 11:37:32 UTC (and 11:51:57 UTC): Lite-On `6N137S-TA1-L`, package text "SOP-8-2.54mm",
**98,145 in stock** (LCSC 98,185), **extended**, minimum 0, attrition 0, **SMT assembly**, "Economic and
Standard", no X-ray. Everlight's 6N137S(TA) C16496 reads 149,362 (11:37:36 UTC).

### 2.2 The two data sheets side by side

Lite-On: "6N137-L series", DS70-2008-0035 Rev. D, 2017-10-17 (LCSC's copy; pages are the printed n/19).
Everlight: "6N137 EL26XX series", DPC-0000120 Rev. 8, 2018-07-20. All rows are **data sheet**. The full
table is `optocoupler_compare.csv`.

| Quantity | Lite-On 6N137S-L | page | Everlight 6N137S | page |
|---|---|---|---|---|
| CM_H minimum (output stays high) | **10 kV/µs min**, 15 typ, at V_CC 5 V, V_CM 1000 V, R_L 350 Ω, I_F 0 mA, 25 °C; output above 2.0 V | 9/19, 10/19 | **no value** for the 6N137 (dashes); EL2601 5 kV/µs, EL2611 10 kV/µs | 4 |
| CM_L minimum (output stays low) | **10 kV/µs min**, 15 typ, same conditions with I_F 10.0 mA; output below 0.8 V | 9/19, 10/19 | **no value** for the 6N137 | 4 |
| Pinout | 1 NC, 2 anode, 3 cathode, 4 NC, 5 GND, 6 V_O, 7 V_E, 8 V_CC | 1/19 | the same | 1 |
| Threshold LED current, maximum | 1.35 typ, **5 mA max** (V_CC 5.5 V, V_O 0.6 V, I_OL over 13 mA, −40 to 85 °C) | 7/19 | 2.5 typ, 5 mA max | 3 |
| Recommended LED current | on 5 to 15 mA, off 0 to 250 µA | 5/19 | no recommended-conditions table; tested at 7.5 mA | 4 |
| LED forward voltage at 10 mA | 1.38 typ, 1.70 V max, −1.5 mV/°C | 7/19 | 1.4 typ, 1.8 V max, −1.8 mV/°C | 3 |
| Output low voltage, maximum | 0.4 typ, **0.60 V max** at I_OL 13 mA (V_CC 5.5 V, I_F 5 mA, −40 to 85 °C) | 7/19 | 0.35 typ, 0.6 V max at 13 mA | 3 |
| Output high leakage | 0.9 typ, 100 µA max | 7/19 | 2.1 typ, 100 µA max | 3 |
| Supply voltage | recommended 2.7 to 3.6 V and 4.5 to 5.5 V; absolute maximum 7 V | 5/19, 4/19 | absolute maximum 7.0 V | 2 |
| Enable, pin 7 | high (2.0 V to V_CC) or open: output follows the LED; low (0 to 0.8 V): output high. Absolute maximum V_CC + 0.5 V | 1/19, 4/19, 5/19 | high 2.0 V min, low 0.8 V max; absolute maximum 5.5 V and at most 0.5 V above V_CC | 2, 3 |
| Load resistor | recommended 330 Ω to 4 kΩ | 5/19 | tested at 350 Ω | 4 |
| Absolute maximums | V_O 7 V, I_O 50 mA, V_CC 7 V, LED 20 mA average | 4/19 | V_O 7.0 V, I_O 50 mA, V_CC 7.0 V, LED 50 mA | 2 |
| Propagation delays | t_PHL 32 typ, t_PLH 40 typ, 75 ns max at 25 °C, 100 ns max −40 to 85 °C (R_L 350 Ω, 15 pF, I_F 7.5 mA) | 8/19 | 35 and 40 typ, 75 ns max at 25 °C | 4 |
| Bypass | 0.1 µF between pins 8 and 5 required | 1/19 | | |
| Body and leads | body 9.68 ± 0.5 × 6.5 ± 0.5 mm, lead span 10.16 ± 0.3, foot 1.0 ± 0.25, lead width 1.2 ± 0.1, pitch 2.54 | 2/19 | body 9.76 ± 0.30 × 6.60 ± 0.30 mm, span 10.3 max, foot 0.6 min, pitch 2.54 | 11 |

Lite-On's own site serves Rev. C (2016-04-19). A text comparison found no difference in the common-mode,
threshold, output-voltage or delay rows. One inconsistency inside the sheet: the CM_L row says
I_F = 10.0 mA and its test figure (Figure 3) says 7.5 mA.

### 2.3 The board's operating points

LED side: 74LVC1G11 U57 (gate) and 74LVC1G08 U11 (arm) at 3.3 V through 150 Ω R12/R13. TI guarantees
2.4 V at −16 mA with V_CC = 3 V for both gates (data sheet: SCES487J, SCES217AA), at most 37.5 Ω of
output resistance (calculated). Output side: 1 kΩ R31/R32 to +5V_L at 4.75 to 5.25 V, 100 nF at pins 8
to 5, pins 7 and 8 tied to +5V_L. Board values are **calculated**; limits are **data sheet**.

| Operating point | On the board | Lite-On's limit | Result |
|---|---|---|---|
| LED current, on | 11.3 mA nominal. Low corner 7.4 mA (rail 3.135 V, V_F 1.74 V at 0 °C, R +1 %, gate at 37.5 Ω); 6.7 mA if the rail were 3.0 V. High corner 14.3 mA (rail 3.465 V, V_F 1.20 V assumed hot, R −1 %, gate 10 Ω), 15.2 mA with an ideal gate | recommended 5 to 15 mA; threshold 5 mA max; absolute maximum 20 mA | inside: 1.48× the threshold limit at the low corner (1.34× at 3.0 V), 2.3× nominally. The 15.2 mA case is 0.2 mA over the recommended range and needs a gate with no output resistance |
| LED current, off | 0: the anode is driven low | 0 to 250 µA | inside |
| Supply | 4.75 to 5.25 V | 4.5 to 5.5 V | 0.25 V each side |
| Enable | tied to V_CC | 2.0 V to V_CC; not above V_CC + 0.5 V | inside |
| Load resistor | 1 kΩ | 330 Ω to 4 kΩ | inside |
| Output current, low | 5.3 mA at most (5.4 mA at U20, with the driver's 200 kΩ input pull-up to 12 V) | 0.60 V is guaranteed at 13 mA; absolute maximum 50 mA | 0.41 of the test current |
| Output level, low | at most 0.60 V | the UCC27517 reads low below 1.0 V (its minimum) | 0.4 V under; Q2 is in section 3 |
| Output level, high | at least 4.65 V (100 µA of leakage in 1.01 kΩ) | the UCC27517 reads high above 2.4 V (its maximum) | 2.25 V over |
| Output voltage | 5.25 V | absolute maximum 7 V | inside |
| Bypass | 100 nF at pins 8 to 5 | 0.1 µF required | as required |
| Speed | 1 kΩ | Figure 9 (15/19) draws the typical delays for 350 Ω and 1 kΩ as one curve | typically no slower than rated |

**LED aging.** Lite-On's sheet gives no LED aging figure. What the board can give away (calculated): a
part that starts at the 5 mA limit still switches after its light per mA has fallen by 32 % at the low
corner (25 % with the rail at 3.0 V) and by 56 % at nominal current; a typical part (1.35 mA) has 8.4
times its threshold at nominal current. The 5 mA and V_F limits cover −40 to 85 °C, so 0 to 70 °C is
inside.

**What the 350 Ω rating means with 1 kΩ.**

- The 10 kV/µs minimum is a 25 °C figure with R_L = 350 Ω and V_CC = 5 V. For CM_H the pass criterion is
  that the output stays above 2.0 V with the LED off (data sheet, note 7).
- With 350 Ω the output stage must sink 8.6 mA to pull the output to 2 V. With the board's 1 kΩ it needs
  only 2.7 to 3.3 mA, 0.32 to 0.38 of the test (calculated). The sheet gives no CM_H against load
  resistance, so **the rated minimum does not carry over to the output-high state**. Scaling by pull-up
  current alone would put it near 3 to 4 kV/µs; that is an estimate, not a rating.
- Output high is the safe state on both channels: NGATE high holds the driver off, and NARM high keeps
  Q1 and Q2 on (disarmed). A false low on U20 reaches the laser only while ARM_L is high. On U21, a false
  low much shorter than R33's filter does not arm.
- The output-low state is not hurt by the weaker pull-up. Its rating is at I_F = 10 mA; the board has
  11.3 mA nominally and 7.4 mA at the low corner.
- To get the rated condition back, R31 and R32 would be 360 to 390 Ω: 13.6 to 14.7 mA each when low
  (calculated), more load on the 78L05 and a changed NARM edge. This report does not assume it.
- Against the Everlight part the change is still a gain: that part has no rated minimum.

### 2.4 If C92651 were ruled out

It is not. For the record (read live 11:31 to 11:38 UTC): Broadcom `HCPL-2611-500E` C188741, **15 kV/µs
min, 25 typ** at V_CM 1 kV and R_L 350 Ω (data sheet: Avago AV02-0940EN, 2016-03-23, p. 19), 3,915 in
stock, extended: the one backup with both a rating and stock; its JLCPCB footprint was not checked.
Everlight EL2611S(TA)-V C6612676 and EL2611S1(TA)-V C6190234: 0 in stock. Vishay VO2611-X007T C559568:
40. onsemi HCPL2611SDM C899515: 50. onsemi 6N137SDM C15825: 54,460, data sheet not read.

## 3. Q2 as Nexperia BSS138P (C75547)

### 3.1 The two limits

Q2 has its gate on NARM (U21's output, 1 kΩ R32 to +5V_L), source on GND_L and drain on ARM_L (10 kΩ R33
to +5V_L, the UCC27517's IN+). TI's UCC27517 (data sheet: SLUSAY4D p. 6): IN+ reads high above 2.4 V
maximum (2.2 typ) and low below 1.0 V minimum (1.2 typ); 230 kΩ pull-down on IN+, 200 kΩ pull-up on IN−
(block diagram, p. 13).

- (a) Threshold maximum 1.5 V or less, so Q2 is on early as +5V_L comes up.
- (b) Threshold minimum high enough that Q2 stays off with V_GS at the optocoupler's low level, 0.60 V
  maximum, hot. ARM_L must stay above 2.4 V, so Q2 may carry at most **222 µA** with +5V_L at 4.75 V,
  R33 at +1 % and the 230 kΩ pull-down (calculated; 250 µA nominally).

### 3.2 The candidates

Thresholds are **data sheet**; stock is **read live** at 11:37 to 11:38 UTC (BSS138K 11:32 UTC). The last
column is **calculated** for a minimum-threshold part at V_GS = 0.60 V and 70 °C on one footing: each
maker's single limit point, with the BSS138P's sub-threshold slope and drift assumed for all, since the
other sheets print neither. Documents, pages and links are in `q2_candidates.csv`.

| Part | LCSC | V_GS(th) min / typ / max | at | Max V_GS | JLCPCB stock | (b): leak at 0.60 V, 70 °C |
|---|---|---|---|---|---|---|
| **Nexperia BSS138P,215** | C75547 | **0.9 / 1.2 / 1.5 V** | 250 µA | ±20 V | 281,459 | 25 µA (47 µA from its limit curve, below) |
| onsemi BSS138LT1G | C82045 | 0.85 / – / 1.5 V (Rev. 15, 2026); 0.5 V min in LCSC's copy (Rev. 8, 2013) | 1 mA | ±20 V | 242,448 | 206 µA; on, under the 2013 limit |
| Diodes BSS138-7-F | C40912 | 0.5 / 1.2 / 1.5 V | 250 µA | ±20 V | 365,960 | on (0.5 V is below 0.60 V) |
| onsemi BSS138 | C52895 | 0.8 / 1.3 / 1.5 V | 1 mA | ±20 V | 27,169 | 425 µA (about 200 µA with its own −2 mV/°C) |
| onsemi BSS138K | C255592 | 0.6 / – / 1.2 V | 250 µA | ±12 V | 22,712 | 1.9 mA |
| Infineon BSS138N | C94638 | 0.6 / 1.0 / 1.4 V | 26 µA | ±20 V | 27,756 | 201 µA |

All are extended parts, SOT-23 with gate 1, source 2, drain 3. Only the BSS138P clears the 222 µA limit
with room. It is also the only one whose sheet prints limit curves for the sub-threshold current (Fig. 7)
and for the threshold against temperature (Fig. 12). Not read, and not needed: Nexperia BSS138BK C282529
(1,435 in stock), BSS138AKA C549756 (2,077), BSS138AK-Q C28355062 (4,972), ROHM BSS138BKT116 C3289984
(8,780).

BSS138P, other rows (data sheet, Table 7, p. 6): I_DSS 1 µA max at 60 V and 25 °C, 10 µA at 150 °C; gate
leakage 100 nA at ±20 V; R_DSon 1 typ, 2 Ω max at V_GS 5 V and 50 mA; V_DS 60 V.

### 3.3 Off state: worst case, hot

From the sheet's vector curves (`scripts/bss138p_curves.py`, `bss138p_curves.json`): the Fig. 7 minimum
curve (25 °C, V_DS 5 V) passes 3.6 µA at 0.60 V and 250 µA at 0.856 V, at 138 mV per decade; the Fig. 12
minimum curve gives the 250 µA threshold as 0.97 V at 0 °C, 0.90 V at 25 °C, 0.76 V at 70 °C and 0.71 V
at 85 °C (data sheet). Hot rows move the Fig. 7 curve by Fig. 12's drift and scale its slope with absolute
temperature (calculated; the sheet has no hot sub-threshold curve).

| Ambient | Leak at V_GS 0.60 V | ARM_L (+5V_L 4.75 V) | Over the 2.4 V threshold | Limit over leak | Room in optocoupler low level |
|---|---|---|---|---|---|
| 25 °C | 3.6 µA | 4.52 V | 2.12 V | 62 | 0.25 V |
| 50 °C | 16 µA | 4.40 V | 2.00 V | 14 | 0.17 V |
| 70 °C | 47 µA | 4.09 V | 1.69 V | 4.7 | 0.11 V |
| 85 °C | 101 µA | 3.57 V | 1.17 V | 2.2 | 0.06 V |

The 0.60 V is Lite-On's limit at 13 mA; the board sinks 5.3 mA, and the typical figure is 0.4 V at 13 mA
(data sheet). At 0.40 V the same worst part leaks 2.6 µA at 70 °C (calculated). Lite-On gives no limit at
5 mA, so the table keeps 0.60 V.

### 3.4 If more margin is wanted

R33 is a weak lever, because the leak grows a decade for every 0.16 V: 4.7 kΩ raises the limit to 485 µA
and the room at 70 °C from 0.11 to 0.16 V; 2.2 kΩ gives 0.21 V (calculated). Either changes the 0.25 µs
filter the installed review counted on, so neither is assumed. A measurement at bring-up would settle it
without a change: NARM when armed (expected well under 0.5 V) and ARM_L when armed (expected above 4.4 V).

### 3.5 On state, and power-up

- Disarmed, NARM is at least 4.65 V: Q2 is fully on (2 Ω max at 5 V, data sheet), and ARM_L sits at about
  1 mV against the driver's 1.0 V low threshold (calculated).
- Threshold maximum (data sheet, Fig. 12): 1.50 V at 25 °C, 1.57 V at 0 °C, 1.68 V at −40 °C.
- The gate review's supply cases, rerun for this part with R33 = 10 kΩ (`scripts/q2_powerup.py`,
  `q2_powerup.json`; ngspice, `review/gate/supply.py` unchanged; calculated): runs with the gate above 2 V
  with no request are **0 of 1,035** for a model threshold of 1.5 V, 1.6 V and 1.7 V, against **58 of
  1,035** for 2.5 V, the 2N7002's maximum, run again as the control. In that deck the MOSFET carries
  250 µA at 0.065 V above its model threshold, so 1.5 V stands for the 0 °C limit and 1.7 V covers −40 °C.

## 4. R8 and R9 as 4.7 kΩ

RP2350 data sheet (Raspberry Pi; printed page numbers):

- Table 1683, pp. 1336 to 1337 (data sheet): V_OH is 2.62 V minimum at 2, 4, 8 or 12 mA for the four drive
  settings, IOVDD 3.3 V; V_OL 0.5 V maximum; V_IH 2.0 V, V_IL 0.8 V; pad pull-down 36 to 113 kΩ.
- Table 885, pp. 705 to 706 (data sheet): at reset a pad has its output and input disabled, pull-down on,
  drive 4 mA, slow slew.
- Erratum RP2350-E9, pp. 1358 to 1359 (data sheet): on RP2350 A2 only, a pad with its input enabled and
  its output disabled that sits between V_IL and V_IH sources typically about 120 µA and holds itself near
  2.2 V; the pad pull-down is too weak to stop it; a pull of 8.2 kΩ or less does. It does not occur right
  after reset, while the input enable is clear.

The check (calculated):

- 4.7 kΩ draws 0.70 mA at 3.3 V (0.75 mA at the tolerance corner): under the 2 mA of the weakest setting,
  so 2.62 V is guaranteed on every setting. Bounding the pad as a resistor from that point, the level is
  at least 3.08 V on the 2 mA setting and 3.18 V on the 4 mA setting, against 2.0 V (74LVC1G08 U13, TI)
  and 1.90 V (74LVC1G123 U12, Nexperia, from the installed review's source notes, not re-read).
- With a pad in the erratum's state, 120 µA in 4.7 kΩ is 0.56 V, under U13's 0.8 V and U12's 1.08 V. The
  erratum's own 8.2 kΩ would leave 0.98 V. The 100 kΩ of rev A cannot hold such a pad low.
- Other loads on the two nets: U13 pin 1 and U12 pin 2 leak at most 5 µA, 24 mV across 4.7 kΩ; TP16 and
  TP14 load nothing until a probe is on them.

What drives the pins:

- **PR 556's firmware** (`control/xy2-100/firmware/pico/` at `efac29e0`): GATE_REQ (GP8) is a PIO output
  of the XY2-100 state machine, with an output override to force it low; the pad is left at the default
  4 mA, slow slew. WD_HB (GP9) is an ordinary GPIO output, toggled every 1 ms from the frame loop. A
  comment in `main.c` still says the board's 100 k pull-down holds GATE_REQ through reset.
- **The bring-up program** (`bring-up/pico/main.py` at `014f2ed7` on `claude/issue-551-20261225-0426`):
  both pins are PIO outputs; it checks and sets the pads to 4 mA, slow slew, and leaves them as outputs at
  0 when stopped.
- In both, the pins are push-pull outputs while running, so they hold at least 3.18 V into 4.7 kΩ. The
  resistors matter when nothing drives the pins: reset, BOOTSEL, and a pad left as an input.

A 50 Ω generator at 3.3 V with the Pico in BOOTSEL (pads at reset: 4.7 kΩ beside the 36 to 113 kΩ pad
pull-down, 4.16 to 4.51 kΩ): the pin sees 3.26 V and the generator supplies 0.78 mA (calculated). That
holds if the generator's amplitude is set for a high-impedance load; set for a 50 Ω load it puts out
twice the set voltage, so check the level on a scope first.

Supply current (calculated): 0.70 mA for each pin while high, so 0.35 mA average for WD_HB and at most
1.05 mA average for both (1.40 mA peak), 2.3 mW in each resistor, against 33 µA each with 100 kΩ.

Stock of the 0603 4.7 kΩ already in the BOM (R36): C23162, UNI-ROYAL `0603WAF4701T5E`, 21,287,532, basic,
minimum 20, attrition 10 (read live 11:50:51 UTC). With R8 and R9 on that line it needs 25 for 5 boards.

## 5. C79

10 nF 50 V 0603, not fitted. For the record: **C57112**, FH `0603B103K500NT`, 10 nF ±10 % 50 V X7R 0603,
**basic**, 7,014,952 in stock, minimum 20, attrition 10 (read live 11:37:56 UTC).

## 6. Live stock for every BOM line

`stock_read.py` reads every LCSC number of a JLCPCB BOM at JLCPCB and at LCSC and writes one row per line.
From this folder:

    python3 stock_read.py <bom.csv> <out.csv> [--boards 5] [--pages] [--proxy 127.0.0.1:1080] [--raw DIR]

- **It needs** Python 3 and curl. No sign-in, no key, read-only. With `--pages` (assembly type and PCBA
  type from each part's page) this BOM took 5 minutes.
- **Columns:** line, designators, qty, value, footprint, LCSC number, maker and maker part number as
  JLCPCB lists them, JLCPCB's package text, JLCPCB stock, LCSC stock, basic or extended, JLCPCB's minimum
  and attrition, the need, stock over need, a flag, assembly type, the UTC time of each read, the part's
  page.
- **The need for 5 boards** is, per LCSC number, the larger of (5 × parts per board + attrition) and the
  minimum. Attrition and minimum are the two numbers in JLCPCB's public record for the part
  (`lossNumber`, `leastPatchNumber`), the same rule as `kicad/jlc_parts.py`. JLCPCB shows the exact
  attrition only when a BOM is matched for an order, so this is an estimate.
- **Exit status:** 0 if every line can be bought and is in stock for the order, 2 if not, 3 if it met
  HTTP 403 twice in a row (then start the lab's tunnel and pass `--proxy 127.0.0.1:1080`).
- On 2026-12-25 the runner reached JLCPCB, LCSC and EasyEDA directly. No tunnel was started.

The run saved here: `bom_preliminary.csv` is `kicad/out/jlc/scan-controller-bom.csv` with three changes
(U50 C2859595; U20, U21 C92651; Q2 on a line of its own as C75547), and `stock_preliminary.csv` is
`python3 stock_read.py bom_preliminary.csv stock_preliminary.csv --pages`, read from 11:49:03 to
11:54:01 UTC (read live): 85 lines, 190 parts per board, 78 LCSC numbers (32 basic, 46 extended).
**No line is short.** Exit status 0. The lines with the least stock for their need:

| Line | LCSC | Part | JLCPCB stock | Need | Note |
|---|---|---|---|---|---|
| U10, U12, U51, U52 | C77273 | 74LVC1G123DC,125 | 1,154 | 20 | |
| J2 | C77838 | DS1037-25FNAKT74-0CC | 460 | 5 | LCSC has 92 |
| U50 | C2859595 | SN74LVC1G02DBVT | 583 | 5 | LCSC has 437 |
| L1 | C83451 | SWPA6045S330MT | 965 | 6 | no LCSC record; the one flag |
| A1 | C41407547 | Raspberry Pi Pico 2 | 994 | 5 | "Standard Only", X-ray |

Not in this preliminary BOM: R8 and R9 are still on the 100 kΩ line (the round 4 BOM moves them to
C23162's line), and C79 is not fitted.

## 7. If item 6 is kept (RESET input, J4 with 6 pins)

- **KEFA KF2EDGR-3.81-6P is C441186:** 23,059 in stock (LCSC 21,835), extended, minimum 2, attrition 0,
  **wave soldering**, "Economic and Standard" (read live 11:38:00 UTC). The 5-pin C441185 on the board:
  7,375, also wave soldered (read live 11:38:03 and 11:53:16 UTC).
- **KEFA's drawing** (data sheet: one drawing for the series, LCSC's copy): PCB hole **Ø1.40 +0.10/−0 mm**,
  pitch 3.81 mm, **body length 3.81 × poles + 0.80 = 23.66 mm** for 6 poles (19.85 mm for 5), pin row
  19.05 mm end to end, body 9.20 mm deep and 7.00 mm high, pin row 1.30 mm from the rear face. The
  board's J4 holes are drilled 1.4 mm.
- **JLCPCB's footprint** (`CONN-TH_6P-P3.81_KF2EDGR-3.81-6P`; calculated from the library record) is laid
  out like the 5-pin's: origin at the middle of the pin row, pin 1 at the −x end, the row on y = 0, pads
  2.4 mm round with 1.6 mm holes, body outline from 7.90 mm in front of the row to 1.30 mm behind it. Pads
  1 to 6 are at x = −9.525 to +9.525 mm (the 5-pin: −7.62 to +7.62 mm). With pin 1 kept where it is, the
  placement point moves 1.905 mm along the row and the body grows 3.81 mm at the pin 6 end.
- **The parts the input would reuse** (read live 11:38 UTC): EL357N(A)(TA)-VG C359074 31,767 (extended);
  4.7 kΩ 1206 C17936 2,052,146 (basic); green LED 0603 C12624 289,049 (extended); 1N4148W C81598
  2,681,140 (basic).

## 8. Footprints and placement rows

Board pads are from `round4/scan-controller.kicad_pcb` as committed in `3e457239` (`board_pads.json`,
read with `scripts/board_pads.py`): U20 and U21 are `Package_DIP:SMDIP-8_W9.53mm`, pads 2.00 mm (lead
direction) × 1.78 mm centered 4.765 mm from the center line, pitch 2.54 mm; Q2 is
`Package_TO_SOT_SMD:SOT-23`, pads 1.475 × 0.60 mm centered 0.9375 mm from the center line; U50 is
`Package_TO_SOT_SMD:SOT-23-5`.

### 8.1 Do the makers' leads sit on the board's pads?

Distances are from the part's center line. Drawing numbers are **data sheet**; the rest is **calculated**
(`calculated.json`, `lead_fit`).

| | Lite-On 6N137S-L on SMDIP-8_W9.53mm | Nexperia BSS138P (SOT23) on SOT-23 |
|---|---|---|
| Maker's drawing | lead span 10.16 ± 0.3 mm, foot 1.0 ± 0.25 mm, lead width 1.2 ± 0.1 mm (p. 2/19) | H_E 2.1 to 2.5 mm, L_p 0.15 to 0.45 mm, b_p 0.38 to 0.48 mm (Fig. 18, p. 11) |
| Board pad reaches | 3.765 to 5.765 mm, 1.78 mm wide | 0.20 to 1.675 mm, 0.60 mm wide |
| Lead tip | 4.93 to 5.23 mm: 0.54 to 0.84 mm inside the pad's outer edge | 1.05 to 1.25 mm: 0.43 to 0.63 mm inside the outer edge |
| Heel | 4.08 mm nominal, 0.31 mm inside the pad's inner edge. Extreme (shortest span with longest foot) 3.68 mm: 0.085 mm off the inner edge, 93 % of that foot on the pad | 0.60 to 1.10 mm: at least 0.40 mm inside the inner edge |
| Side room at the widest lead | 0.24 mm each side | 0.06 mm each side |
| Maker's own land | 1.3 mm (lead direction) × 1.5 mm, rows 9.0 mm apart: 3.85 to 5.15 mm (p. 18/19). The board's pad covers it | reflow: 0.7 × 0.6 mm, rows 2.0 mm apart: 0.65 to 1.35 mm (Fig. 19, p. 12). The board's pad covers it |

Both sit on the board's footprints. The Lite-On heel hangs off only at the extreme of two tolerances at
once, and there the board's pad still reaches 0.085 mm further in than Lite-On's own land.

### 8.2 JLCPCB's library footprints and the placement rows

`scripts/footprint_compare.py` fits the replaced part's JLCPCB footprint to the board's pads (rotation and
shift), applies the same fit to the new part's footprint, which is what keeping the placement row means,
and reports how much of each JLCPCB pad lies on the board's pad (`footprints.json`, calculated).

| Ref | Part before → new | JLCPCB footprint before → new | Same pad numbers and origin | Share of a JLCPCB pad on the board's pad, before → new |
|---|---|---|---|---|
| U50 | C16360 → C2859595 | SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR → SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BR | yes | 93 % → 100 % |
| U20, U21 | C16496 → C92651 | SMD-8_L9.8-W6.6-P2.54-LS10.3-BL → SOP-8_L9.8-W6.6-P2.54-LS10.3-BL | yes | 77 % → 94 % |
| Q2 | C8545 → C75547 | SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR → SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR | yes | 92 % → 89 % |

- C92651's library pads (1.78 × 1.52 mm) are centered 0.22 mm nearer the body than the board's: 1.67 of
  1.78 mm lies on the board's pad, as the layout review's dry run found.
- C75547's library pads (1.07 × 0.60 mm) are centered further out than the board's, by 0.28 mm at pins 1
  and 2 and 0.32 mm at pin 3: 93 % and 89 % lie on the board's pads.
- These offsets are differences between two drawings of the land. The leads go where section 8.1 says.
- C82045, C40912 and C52895 share C75547's JLCPCB footprint; C94638 shares the 2N7002's.
- The raw library records are not in the repository. They are in `/tmp/dl/easyeda/<LCSC>.json`, saved as
  `kicad/jlc_footprint_check.py` saves them (`scripts/fetch_easyeda.py`, one request every 15 s, all HTTP
  200, 11:34 to 11:38 UTC): C2859595, C92651, C82045, C75547, C40912, C57112, C441186, C52895, C255592,
  C8545, C16496, C441185, C16360, C94638.

## 9. Sources

| Document | Link |
|---|---|
| Lite-On 6N137-L series, DS70-2008-0035 Rev. D (2017-10-17), LCSC's copy | https://datasheet.lcsc.com/datasheet/pdf/f541986eeb246b02868979a29d3adc38.pdf?productCode=C92651 |
| The same, Rev. C (2016-04-19), Lite-On's site | https://optoelectronics.liteon.com/upload/download/DS70-2008-0035/6N137-L%20series.PDF |
| Everlight 6N137 EL26XX series, DPC-0000120 Rev. 8 (2018-07-20) | https://www.everlighteurope.com/custom/files/datasheets/DPC-0000120.pdf |
| Avago (Broadcom) 6N137, HCPL-26xx, AV02-0940EN (2016-03-23), LCSC's copy | https://datasheet.lcsc.com/datasheet/pdf/1268b2686110939682d0506f6d241384.pdf?productCode=C188741 |
| TI UCC2751x, SLUSAY4D (December 2014) | https://www.ti.com/lit/ds/symlink/ucc27517.pdf |
| TI SN74LVC1G08, SCES217AA; SN74LVC1G11, SCES487J | https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf , https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf |
| Nexperia BSS138P Rev. 1 (2010-11-02), LCSC's copy | https://datasheet.lcsc.com/datasheet/pdf/71c74064decd5164b463a019eca112b4.pdf?productCode=C75547 |
| onsemi BSS138LT1/D Rev. 15 (September 2026); LCSC's copy, Rev. 8 (July 2013) | https://www.onsemi.com/pdf/datasheet/bss138lt1-d.pdf , https://datasheet.lcsc.com/datasheet/pdf/7f2d773fd4284d558538ebc799c27c6e.pdf?productCode=C82045 |
| onsemi BSS138/D Rev. 7 (April 2024); BSS138K/D Rev. 2 (March 2022) | https://www.onsemi.com/pdf/datasheet/bss138-d.pdf , https://www.onsemi.com/pdf/datasheet/bss138k-d.pdf |
| Diodes BSS138, DS30144 Rev. 25-2 (June 2024) | https://www.diodes.com/assets/Datasheets/BSS138.pdf |
| Infineon BSS138N Rev. 2.86 | https://www.infineon.com/dgdl/Infineon-BSS138N-DS-v02_86-en.pdf?fileId=db3a304330f68606013104ea15af2bb3 |
| Raspberry Pi RP2350 data sheet | https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf |
| KEFA KF2EDGR-3.81 drawing, LCSC's copy | https://datasheet.lcsc.com/datasheet/pdf/11686e49efb193cb1c7cfe22ba6039ad.pdf?productCode=C441186 |
| JLCPCB part pages | `jlc_page` column of `stock_preliminary.csv` |

## 10. What was not checked

- Nexperia's own copy of the BSS138P sheet: `assets.nexperia.com` answered HTTP 403 to the runner, so
  LCSC's copy (Rev. 1, 2010) was read. Whether Nexperia has a later revision was not seen.
- A Lite-On revision later than D was not found; Lite-On's site serves the older Rev. C.
- Lite-On states no LED aging figure and no output-low limit at 5 mA.
- The hot rows of section 3.3 extrapolate two printed limit curves. The other makers' leak figures in
  section 3.2 use the BSS138P's slope and drift.
- LED current corners assume the 3.3 V rail within ±5 % and a hot V_F of 1.20 V; Lite-On gives no minimum
  V_F, and the Pico 2's regulator tolerance was not read.
- The 74LVC1G123's levels come from the installed review's `sources/FACTS.md`, not from a new read.
- The HCPL-2611's JLCPCB footprint, and the data sheets of the other optocoupler alternates.
- How JLCPCB handles Lite-On's TA1 tape orientation against Everlight's TA: the library footprints agree
  on pin 1; the placement preview at order time is the check.
- The power-up rerun reuses the gate review's deck as it is, with its level-1 MOSFET.
- Stock is a snapshot. JLCPCB reserves parts only when an order is paid.

## 11. Files

| File | What |
|---|---|
| `stock_read.py` | the live stock read for a whole BOM (section 6) |
| `bom_preliminary.csv`, `stock_preliminary.csv` | the BOM copy with the three changes, and its read at 11:49 to 11:54 UTC |
| `live_reads.csv` | every part read for sections 1 to 5 and 7, with the UTC time of each read |
| `optocoupler_compare.csv`, `q2_candidates.csv` | the data sheet tables, with document, page and link |
| `calculated.json` | every calculated number, from `scripts/calc.py` |
| `bss138p_curves.json` | the BSS138P limit curves read from the sheet's vector paths |
| `q2_powerup.json` | the gate review's supply cases rerun for Q2 thresholds of 2.5, 1.5, 1.6 and 1.7 V |
| `board_pads.json`, `footprints.json` | the round 4 board's pads for these parts, and the footprint comparison of section 8.2 |
| `scripts/` | `fetch_easyeda.py`, `board_pads.py`, `footprint_compare.py`, `bss138p_curves.py`, `q2_powerup.py`, `calc.py`, `live_table.py`, `datasheet_tables.py`, and the PDF helpers `pdftext.py`, `pdfpng.py`, `curves.py` |

No data sheet PDFs and no raw vendor records are in this folder. They were kept under `/tmp`.
