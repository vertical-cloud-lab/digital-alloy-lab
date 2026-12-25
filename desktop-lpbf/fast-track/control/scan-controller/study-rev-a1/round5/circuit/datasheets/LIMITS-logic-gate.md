# Data sheet limits: logic, gate drive, isolation and MCU parts (round 5, cold extraction)

Numbers below are copied from the makers' data sheets, fetched 2026-12-25. Nothing here is a judgment
about the board. Conventions:

- **Page** is the PDF page index (for Nexperia and TI sheets it equals the printed page number).
- "-" in a min/typ/max cell means the data sheet leaves that cell empty. "n/s" means not stated anywhere in the document.
- **(graph)** marks a value read from a typical curve, not a table limit. Where the PDF holds the curve as vector
  data, the reading was taken from the curve's path coordinates (linear axes: about 1 % reading error; log-log
  axes: 5 to 15 %).
- **(reading of figure)** marks my description of a drawing; the data sheet does not say it in words.
- Text in double quotes is verbatim from the data sheet.
- PDFs were downloaded to `/tmp/ds/<part>/` only and are not in the repo.

---

## 1. Nexperia 74LVC1G123 (order code 74LVC1G123DC,125; LCSC C77273)

- **Maker:** Nexperia
- **Part number in data sheet:** 74LVC1G123DC (VSSOP8, SOT765-1, marking code Y3). The ",125" suffix is a packing
  code and does not appear in the data sheet.
- **URL:** https://assets.nexperia.com/documents/data-sheet/74LVC1G123.pdf
- **Revision:** "Rev. 8 — 14 August 2023", product data sheet, 24 pages.

### 1.1 Pinout, DC package (VSSOP8, SOT765-1), Fig. 3 and Table 3, p.3-4

| Pin | Symbol | Description (verbatim, Table 3) |
|---|---|---|
| 1 | A (active LOW, drawn with overbar) | "negative-edge triggered input" |
| 2 | B | "positive-edge triggered input" |
| 3 | CLR (active LOW, drawn with overbar) | "direct reset LOW and positive-edge triggered input" |
| 4 | GND | "ground (0 V)" |
| 5 | Q | "active HIGH output" |
| 6 | CEXT | "external capacitor connection" |
| 7 | REXT/CEXT | "external resistor and capacitor connection" |
| 8 | VCC | "supply voltage" |

Timing components (Fig. 10, p.13): REXT from VCC to pin 7; CEXT between pin 6 (CEXT) and pin 7 (REXT/CEXT).
In the logic diagram (Fig. 2, p.3) the CEXT pin is drawn tied to the internal ground symbol.

### 1.2 Function table (Table 4, p.4), complete

| CLR | A | B | Q |
|---|---|---|---|
| L | X | X | L |
| X | H | X | L [1] |
| X | X | L | L [1] |
| H | L | ↑ | one HIGH pulse |
| H | ↓ | H | one HIGH pulse |
| ↑ | L | H | one HIGH pulse |

- Legend: "H = HIGH voltage level; L = LOW voltage level; X = don't care; ↑ = LOW-to-HIGH transition;
  ↓ = HIGH-to-LOW transition; [pulse symbol] = one HIGH level output pulse."
- Footnote [1], the only footnote: "If the monostable was triggered before this condition was established, the
  pulse continues as programmed."
- There is **no row** for B ↑ and CLR ↑ at the same time, or for any two inputs changing together.

### 1.3 What CLR does (text, waveforms and logic diagram)

- General description item 2, p.1: "Alternatively an output delay can be terminated at any time by a LOW-going
  edge on input CLR, which also inhibits the triggering."
- General description item 3, p.1: "An internal connection from CLR to the input gates makes it possible to
  trigger the circuit by a HIGH-going signal at input CLR."
- **Rising edge on CLR with A LOW and B HIGH: yes, it starts a pulse.** Function table row 6 (p.4); Table 9 lists
  a separate "CLR to Q (trigger)" delay (p.8); Fig. 6 (p.11), Fig. 8 and Fig. 9 (p.12) each show Q going HIGH for a
  new full tW at the CLR rising edge while A is LOW and B is HIGH.
- Fig. 8 (p.12, "A = LOW"): a CLR rising edge while B is LOW does not start a pulse; a CLR rising edge while B is
  HIGH does.
- **Logic diagram Fig. 2, p.3 (reading of figure):**
  - CLR pin → Schmitt-trigger inverting buffer → internal node "R" (HIGH while the CLR pin is LOW) → inverter →
    internal node "R̄" (same polarity as the CLR pin).
  - A pin → Schmitt-trigger buffer with inverted output. B pin → Schmitt-trigger buffer, not inverted.
  - A 3-input NAND takes (inverted A), B and R̄. Its output is labeled "CL̄"; one inverter later the node is "CL".
    So the internal trigger clock is CL = (NOT A) AND B AND CLR. Any of the three inputs that completes the AND
    produces the LOW-to-HIGH edge on CL.
  - CL and CL̄ gate a pass transistor from VCC and a transmission gate (a clocked stage whose data input is tied to
    VCC) and clock a cross-coupled gate pair (latch). R and R̄ go to the two cross-coupled latches (reset) and to
    the gating ahead of the output. Q is driven from a NAND through three inverters.
  - REXT/CEXT pin: one P-channel transistor to VCC and one N-channel transistor to GND, each driven from a NOR
    gate, plus two threshold detectors (drawn with the Schmitt symbol) sensing the pin.
- **B and CLR tied together and rising at the same instant (A LOW): not specified.** No function table row, no
  waveform and no timing parameter covers it; Table 9 has no CLR-to-B setup, recovery or removal time. Reading of
  Fig. 2 only: the trigger is the AND of the three inputs, so a simultaneous rise gives one rising edge on CL;
  the CLR path to the NAND is drawn with two stages (Schmitt inverter, then inverter) against one stage for B, and
  the reset node R is released one stage before R̄ reaches the NAND. Gate delays are not given.

### 1.4 Limits

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VCC, absolute maximum | -0.5 V | - | +6.5 V | | 4 |
| VI, absolute maximum | -0.5 V | - | +6.5 V | note [1]: "The input and output voltage ratings may be exceeded if the input and output current ratings are observed." | 4-5 |
| VO, absolute maximum | -0.5 V | - | VCC + 0.5 V | Active mode | 4 |
| VO, absolute maximum | -0.5 V | - | +6.5 V | "Power-down mode; VCC = 0 V" | 4 |
| IIK input clamping current | -50 mA | - | - | VI < 0 V (no positive clamp rating listed) | 4 |
| IOK output clamping current | - | - | ±50 mA | VO < 0 V or VO > VCC | 4 |
| IO output current, absolute maximum | - | - | ±50 mA | VO = 0 V to VCC | 4 |
| ICC / IGND, absolute maximum | -100 mA (IGND) | - | 100 mA (ICC) | | 4 |
| VCC, operating | 1.65 V | - | 5.5 V | | 5 |
| VI, operating | 0 V | - | 5.5 V | | 5 |
| Δt/ΔV input transition rise and fall rate | - | - | 1 ms/V | VCC = 1.65 V to 5.5 V (stated even though all inputs are Schmitt) | 5 |
| VT+ (A, B and CLR) | 1.20 V | 1.58 V | 1.90 V | VCC = 3.0 to 3.6 V; -40 to +85 °C; typ at 25 °C, 3.3 V | 7 |
| VT+ (A, B and CLR) | 1.20 V | - | 1.90 V | VCC = 3.0 to 3.6 V; -40 to +125 °C | 7 |
| VT- (A, B and CLR) | 1.08 V | 1.40 V | 1.70 V | VCC = 3.0 to 3.6 V; -40 to +85 °C | 7 |
| VT- (A, B and CLR) | 1.08 V | - | 1.72 V | VCC = 3.0 to 3.6 V; -40 to +125 °C | 7 |
| VH hysteresis (VT+ - VT-) | 40 mV | 183 mV | 319 mV | VCC = 3.0 to 3.6 V; both temperature ranges | 7 |
| VT+ / VT- / VH at VCC 4.5 to 5.5 V | 1.74 / 1.61 V / 32 mV | 2.27 / 2.07 V / 199 mV | 2.75 / 2.53 V / 363 mV | -40 to +85 °C (for a 5 V rail) | 7 |
| VOH | 2.4 V | - | - | IO = -24 mA; VCC = 3.0 V | 5-6 |
| VOH | VCC - 0.1 V | - | - | IO = -100 µA; VCC = 1.65 to 5.5 V | 5-6 |
| VOL | - | - | 0.55 V | IO = 24 mA; VCC = 3.0 V | 5-6 |
| VOL | - | - | 0.1 V | IO = 100 µA | 5-6 |
| II input leakage (A, B, CLR) | - | - | ±2 µA (85 °C); ±10 µA (125 °C) | VI = 5.5 V or GND; VCC = 0 V to 5.5 V | 5-6 |
| IOFF power-off leakage | - | - | ±2 µA (85 °C); ±10 µA (125 °C) | VI or VO = 5.5 V; VCC = 0 V | 5-6 |
| Leakage / input current at REXT/CEXT or CEXT pin | n/s | n/s | n/s | not in this data sheet (TI gives one, see 1.7) | - |
| ICC quiescent | - | 0.1 µA | 10 µA (85 °C); 20 µA (125 °C) | VI = 5.5 V or GND; IO = 0 A | 6 |
| ICC active state | - | - | 240 µA | "Active state; REXT/CEXT = 0.5VCC"; VCC = 3 V (400 µA at 4.5 V, 650 µA at 5.5 V) | 6 |
| CI input capacitance | - | 2.0 pF | - | | 6 |
| tpd A, B to Q | 1.5 ns | - | 7.6 ns (85 °C); 8.3 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 15 pF, RL = 1 MΩ | 8, 16 |
| tpd A, B to Q | 2.0 ns | - | 9.5 ns (85 °C); 10.3 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 50 pF, RL = 500 Ω | 8, 16 |
| tpd CLR to Q (reset) | 2.0 ns | - | 7.3 ns (85 °C); 8.0 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 15 pF | 8 |
| tpd CLR to Q (reset) | 1.5 ns | - | 8.4 ns (85 °C); 9.2 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 50 pF | 8 |
| tpd "CLR to Q (trigger)" | 1.7 ns | - | 8.2 ns (85 °C); 8.9 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 15 pF | 8 |
| tpd "CLR to Q (trigger)" | 2.0 ns | - | 10.1 ns (85 °C); 11.0 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 50 pF | 8 |
| tW input pulse width, "input A LOW; B HIGH" | 3.0 ns | - | - | VCC = 3.0 to 3.6 V | 9 |
| tW input pulse width, "input CLR LOW" | 3.0 ns | - | - | VCC = 3.0 to 3.6 V | 9 |
| tW output Q HIGH | - | 1.2 µs | 1.8 µs | REXT = 10 kΩ; CEXT = 100 pF; VCC = 3.0 to 3.6 V | 9 |
| tW output Q HIGH | - | 100 µs | 110 µs | REXT = 10 kΩ; CEXT = 0.01 µF; VCC = 3.0 to 3.6 V | 9 |
| tW output Q HIGH | - | 1.0 ms | 1.05 ms | REXT = 10 kΩ; CEXT = 0.1 µF; VCC = 3.0 to 3.6 V. **No minimum is given for any tW row.** | 9 |
| trtrig retrigger time (A, B) | - | 32 ns | - | CEXT = 100 pF; REXT = 1 kΩ; VCC = 3.0 to 3.6 V (20 ns at 4.5 to 5.5 V) | 10 |
| trtrig retrigger time (A, B) | - | 10 ms | - | "CEXT = 100 μF; REXT = 1 kΩ"; VCC = 3.0 to 3.6 V (8 ms at 4.5 to 5.5 V), as printed | 10 |
| Rext external resistance | 5 kΩ | - | - | VCC = 2.0 V | 10 |
| Rext external resistance | 1 kΩ | - | - | VCC ≥ 3.0 V. No maximum stated; curves are drawn up to 200 kΩ | 10, 13 |
| Cext external capacitance | - | - | - | row exists ("VCC = 5.0 V; see Fig. 11, Fig. 12 and Fig. 13") but every cell is "-". Curves are drawn from 10 pF to 1 µF | 10, 13 |
| CPD | - | 27 pF | - | VCC = 3.3 V; REXT = 1 kΩ; CEXT = 0 pF | 10 |

Test conditions for the dynamic table at VCC = 3.0 to 3.6 V (Tables 10-11, p.11 and p.16): VI = 2.7 V,
tr = tf ≤ 2.5 ns, measurement point VM = 1.5 V on input and output.

### 1.5 Pulse-width equation and K

Table 9 note [3], p.10, verbatim: "For other REXT and CEXT combinations see Fig. 11, Fig. 12 and Fig. 13.
If CEXT > 10 nF, the next formula is valid. tW = K x REXT x CEXT, where: tW = typical output pulse width in ns;
REXT = external resistor in kΩ; CEXT = external capacitor in pF; K = constant = 1; see Fig. 14 for typical "K"
factor as function of VCC."

Typical K at VCC = 3.3 V, REXT = 10 kΩ, Tamb = 25 °C (graph):

| CEXT | K from Fig. 16 (K vs CEXT), p.15 | K from Fig. 14 (K vs VCC, at 3.3 V), p.14 | tW from Fig. 12 (REXT = 10 kΩ), p.13 |
|---|---|---|---|
| 100 pF | 1.21 | not plotted | 1.27 µs |
| 1 nF | 1.06 | 1.06 (1.067 at 3.0 V, 1.056 at 3.6 V) | 10.8 µs |
| 10 nF | 1.01 | 1.01 (1.011 at 3.0 V, 1.005 at 3.6 V) | 103 µs |
| 100 nF | 1.00 (0.996) | 1.00 (0.996; 0.998 at 3.0 V, 0.994 at 3.6 V) | 1.00 ms |
| 1 µF | 0.99 (0.994) | not plotted | 9.7 ms |

Fig. 16 for the other supplies, same conditions (graph): at 1 nF K = 1.14 (1.8 V), 1.09 (2.5 V), 1.04 (5.0 V);
at 100 nF K = 1.015, 1.003, 0.989; at 1 µF K = 1.006, 0.999, 0.988.

Fig. 12, "VCC = 3.3 V; Tamb = 25 °C", typical tW for the other resistor curves (graph, log-log, about ±10 %):

| REXT | CEXT = 1 nF | CEXT = 100 nF | CEXT = 1 µF |
|---|---|---|---|
| 1 kΩ | 1.27 µs | 107 µs | 1.1 ms |
| 5 kΩ | 5.5 µs | 485 µs | 4.9 ms |
| 10 kΩ | 10.8 µs | 1.00 ms | 9.7 ms |
| 100 kΩ | 108 µs | 10.1 ms | 99 ms |
| 200 kΩ | 216 µs | 20.2 ms | 197 ms |

There is no curve or limit for K or tW versus temperature, and no tolerance other than the three typ/max rows
in Table 9 (all at REXT = 10 kΩ).

Minimum retrigger time, Fig. 15, p.14, "Tamb = 25 °C" (graph, at VCC = 3.3 V; REXT is not stated on the figure):
CEXT = 0.01 µF: about 1.0 µs; 1000 pF: about 0.13 µs; 100 pF and 10 pF: about 0.03 µs.

### 1.6 Power-up, power-down, large CEXT

- Power-up: the only statement is the feature bullet "Power-on-reset on outputs" (p.1). No VCC ramp-rate
  condition, no POR threshold and no power-up waveform are given.
- Power-down: "This device is fully specified for partial power-down applications using IOFF. The IOFF circuitry
  disables the output, preventing the damaging backflow current through the device when it is powered down." (p.1)
- **Large CEXT and power-down: nothing.** The words "diode", "damping", "discharge" (other than ESD) and
  "protection diode" do not appear. There is no clamp-current or maximum-voltage rating specific to the
  REXT/CEXT or CEXT pins; only the general IIK / IOK / VI / VO rows above.

### 1.7 TI SN74LVC1G123 for comparison

- **Maker:** Texas Instruments. **Part:** SN74LVC1G123 (DCT SSOP-8, DCU VSSOP-8, YZP DSBGA-8).
- **URL:** https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf
- **Revision:** SCES586E, "JULY 2004 – REVISED MARCH 2024", 32 pages.

| Point | Nexperia 74LVC1G123 (Rev. 8) | TI SN74LVC1G123 (SCES586E) | TI page |
|---|---|---|---|
| Pinout (8-pin leaded) | 1 A, 2 B, 3 CLR, 4 GND, 5 Q, 6 CEXT, 7 REXT/CEXT, 8 VCC | same | 3 |
| CLR pin description | "direct reset LOW and positive-edge triggered input" | "Clear, Active Low; also can operate as rising edge sensitive input if A is held low and B is held high." | 3 |
| A / B pin description | "negative-edge" / "positive-edge triggered input" | A: "Falling edge sensitive input; requires B and CLR to be held high." B: "Rising edge sensitive input; requires A to be held low and CLR to be held high." | 3 |
| Function table | six rows above | same six rows | 13 |
| Function table footnote | "If the monostable was triggered before this condition was established, the pulse continues as programmed." | "These outputs are based on the assumption that the indicated steady-state conditions at the A and B inputs have been set up long enough to complete any pulse started before the setup." | 13 |
| Which inputs are Schmitt | "Schmitt trigger on all inputs"; VT+/VT- table says "A, B and CLR input" | "Schmitt-Trigger Circuitry on A and B Inputs" (CLR is not named) | 1, 12 |
| Input thresholds at VCC 3 to 3.6 V | VT+ 1.20 to 1.90 V, VT- 1.08 to 1.70 V, VH 40 to 319 mV | No VT+/VT-/hysteresis numbers. Given as VIH min 2 V, VIL max 0.8 V | 4 |
| Input transition rate limit | Δt/ΔV max 1 ms/V | not listed | 4-5 |
| II at A, B, CLR | ±2 µA (85 °C), ±10 µA (125 °C) | ±1 µA, VI = 5.5 V or GND, both ranges | 5 |
| II at Rext/Cext | n/s | **±0.25 µA max**, "B = GND, A = CLR = VCC", VCC 1.65 to 5.5 V; note (2) "This test is performed with the terminal in the OFF-state condition." | 5-6 |
| Ioff | ±2 µA (85 °C), ±10 µA (125 °C) | ±10 µA (A, B, Q, CLR), VI or VO = 5.5 V, VCC = 0 | 5 |
| ICC quiescent | 10 µA (85 °C), 20 µA (125 °C) | 20 µA | 5 |
| ICC active, VCC = 3 V | 240 µA max | 280 µA max | 5 |
| VOH at VCC = 3 V | 2.4 V min at -24 mA | 2.4 V min at -16 mA; 2.3 V min at -24 mA | 5 |
| VOL at VCC = 3 V | 0.55 V max at 24 mA | 0.4 V max at 16 mA; 0.55 V max at 24 mA | 5 |
| Rext | min 5 kΩ (VCC = 2.0 V), 1 kΩ (VCC ≥ 3.0 V) | same, plus note: "Rext/Cext is an I/O and must not be connected directly to GND or VCC." | 5 |
| Timing capacitor polarity | not mentioned | "The external timing capacitor must be connected between Cext and Rext/Cext (positive)" | 1, 12 |
| tpd A or B to Q, 3.3 V ± 0.3 V, CL = 15 pF, -40 to 85 °C | 1.5 / 7.6 ns | 3 / 11.5 ns | 7 |
| tpd CLR to Q, same | 2.0 / 7.3 ns | 2 / 8 ns | 7 |
| tpd "CLR trigger" to Q, same | 1.7 / 8.2 ns | 3 / 10.5 ns | 7 |
| tpd at CL = 50 pF, -40 to 125 °C (A or B; CLR; CLR trigger) | max 10.3; 9.2; 11.0 ns | max 13.2; 9.2; 12 ns | 7 |
| Minimum input pulse (CLR; A or B trigger), 3.3 V | 3.0 ns | 3 ns | 6 |
| Output pulse, 0.01 µF and 10 kΩ, 3.3 V | typ 100 µs, max 110 µs | 100 and 110 µs (printed under MIN and MAX heads at 3.3 V; the 1.8 V column puts the same pair under TYP and MAX) | 7 |
| Output pulse, 0.1 µF and 10 kΩ, 3.3 V | typ 1.0 ms, max 1.05 ms | 1 and 1.1 ms (same column caveat) | 7 |
| Other output-pulse row | 100 pF, 10 kΩ: typ 1.2 µs, max 1.8 µs | 28 pF, 2 kΩ: 170 and 200 ns at 3.3 V | 7 |
| Retrigger time, 100 pF, 1 kΩ, 3.3 V | typ 32 ns | typ **5.5 ns** (table); TI's own Figure 5-7 reads about 50 to 60 ns at 3.3 V for 100 pF and 10 pF (graph) | 6, 9 |
| Retrigger time, second row | "CEXT = 100 μF; REXT = 1 kΩ": typ 10 ms | "Cext = 100 µF", Rext = 1 kΩ: typ **1.4 µs** at 3.3 V | 6 |
| Pulse-width equation | tW = K x REXT x CEXT for CEXT > 10 nF, "K = constant = 1" | No equation in the text. Only the curve "Output Pulse Duration Constant vs Supply Voltage" | 9 |
| Typical K at 3.3 V (graph) | 1.06 (1 nF), 1.01 (10 nF), 1.00 (100 nF) | about 1.11 (1000 pF), 0.98 (0.01 µF), 0.97 (0.1 µF); Rext not stated on the figure | 9 |
| Typical tw at 3.3 V, 10 kΩ (graph, coarse) | 10.8 µs (1 nF), 1.00 ms (100 nF), 9.7 ms (1 µF) | about 11 µs, 0.96 ms, 9.3 ms | 9 |
| Power-up | "Power-on-reset on outputs" | "Glitch-Free Power-Up Reset on Outputs"; "Glitch-free power-up reset is on all outputs." | 1, 12 |
| Large CEXT / power-down / diode note | none | none (no "diode" anywhere); only the Ioff paragraph | 12 |
| VCC | 1.65 to 5.5 V | 1.65 to 5.5 V operating; "Data retention only" 1.5 V min | 4 |
| Overvoltage wording | "Inputs accept voltages up to 5.5 V" | Features: "Inputs Accept Voltages to 5.5V"; but section 8.2.1 says "Inputs and outputs are overvoltage tolerant, allowing them to go as high as 4.6 V at any valid VCC." | 1, 14 |
| Bypass | not mentioned | "a 0.1-µF decoupling capacitor from VCC to ground should be placed as close as possible to the device" | 15 |

---

## 2. TI UCC27517 (UCC27517DBVR; LCSC C99395)

- **Maker:** Texas Instruments
- **Part number:** UCC27517 in DBV (SOT-23, 5 pins); the data sheet covers UCC27516 and UCC27517.
- **URL:** https://www.ti.com/lit/ds/symlink/ucc27517.pdf
- **Revision:** SLUSAY4D, "MARCH 2012 – REVISED DECEMBER 2014", 37 pages.

### 2.1 Pinout, DBV (p.4)

| Pin | Name | Description (verbatim) |
|---|---|---|
| 1 | VDD | "Bias supply input." |
| 2 | GND | "Ground. All signals reference to this pin." |
| 3 | IN+ | "Noninverting input. When the driver is used in inverting configuration, connect IN+ to VDD in order to enable output, OUT held LOW if IN+ is unbiased or floating" |
| 4 | IN- | "Inverting input. When the driver is used in noninverting configuration, connect IN- to GND in order to enable output, OUT held LOW if IN- is unbiased or floating" |
| 5 | OUT | "Sourcing/Sinking current output of driver." |

### 2.2 Truth table (Table 3 "Device Logic Table", p.16)

| IN+ | IN- | OUT |
|---|---|---|
| L | L | L |
| L | H | L |
| H | L | H |
| H | H | L |
| x | Any | L |
| Any | x | L |

"(1) x = Floating Condition". Also p.15: "the output pin is driven into a high state only when IN+ pin is biased
high and IN- input is biased low."

### 2.3 Limits

Electrical characteristics header (p.6): "VDD = 12 V, TA = TJ = –40°C to 140°C, 1-µF capacitor from VDD to GND."
Rows are at VDD = 12 V unless the row says otherwise.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VDD, absolute maximum | -0.3 V | - | 20 V | | 5 |
| OUT voltage, absolute maximum | -0.3 V | - | VDD + 0.3 V | DC | 5 |
| OUT voltage, absolute maximum | -2 V | - | VDD + 0.3 V | "Repetitive pulse less than 200 ns", note (4) "Values are verified by characterization on bench." | 5 |
| IN+, IN-, absolute maximum | -0.3 V | - | 20 V | note (5): "Maximum voltage on input pins is not restricted by the voltage on the VDD pin." | 5 |
| Output continuous current IOUT_DC | - | - | 0.3 A | source/sink | 5 |
| Output pulsed current (0.5 µs) | - | - | 4 A | source/sink | 5 |
| TJ, absolute maximum | -40 °C | - | 150 °C | | 5 |
| VDD, recommended | 4.5 V | 12 V | 18 V | | 5 |
| Input voltage IN+ and IN-, recommended | 0 V | - | 18 V | | 5 |
| Operating junction temperature | -40 °C | - | 140 °C | | 5 |
| VON supply start threshold (UVLO rising) | 3.91 V | 4.20 V | 4.5 V | TA = 25 °C | 6 |
| VON supply start threshold (UVLO rising) | 3.70 V | 4.20 V | 4.65 V | TA = -40 °C to 140 °C | 6 |
| VOFF "Minimum operating voltage after supply start" (UVLO falling) | 3.45 V | 3.9 V | 4.35 V | | 6 |
| VDD_H supply voltage hysteresis | 0.2 V | 0.3 V | 0.5 V | | 6 |
| VIN_H input signal high threshold | **- (no minimum)** | 2.2 V | 2.4 V | "Output high for IN+ pin, Output low for IN- pin" | 6 |
| VIN_L input signal low threshold | 1.0 V | 1.2 V | **- (no maximum)** | "Output low for IN+ pin, Output high for IN- pin" | 6 |
| VIN_HYS input signal hysteresis | - | 1.0 V | - | typical only | 6 |
| Input threshold vs temperature (graph) | - | turn-on about 2.15 to 2.2 V; turn-off about 1.3 to 1.35 V | - | Fig. 9, VDD = 12 V, CLoad = 1.8 nF, -40 to 130 °C | 9 |
| UVLO vs temperature (graph) | - | rising about 4.2 V; falling about 3.9 V | - | Fig. 8, nearly flat from -50 to 140 °C | 9 |
| IN+ internal pull-down | - | 230 kΩ to GND | - | Fig. 20 block diagram; no tolerance given | 13 |
| IN- internal pull-up | - | 200 kΩ to VDD | - | Fig. 20 block diagram; no tolerance given | 13 |
| IDD(off) startup current | 40 µA | 100 µA | 160 µA | VDD = 3.4 V; IN+ = VDD, IN- = GND | 6 |
| IDD(off) startup current | 25 µA | 75 µA | 145 µA | VDD = 3.4 V; IN+ = IN- = GND or IN+ = IN- = VDD | 6 |
| IDD(off) startup current | 20 µA | 60 µA | 115 µA | VDD = 3.4 V; IN+ = GND, IN- = VDD | 6 |
| Operating supply current, outputs static (graph) | - | about 0.2 to 0.35 mA | - | Fig. 7, VDD = 12 V | 9 |
| ISRC/SNK source/sink peak current | - | ±4 A | - | CLOAD = 0.22 µF, FSW = 1 kHz; "Ensured by Design" | 6 |
| VDD - VOH | - | 50 mV | 90 mV | VDD = 12 V, IOUT = -10 mA | 6 |
| VDD - VOH | - | 60 mV | 130 mV | VDD = 4.5 V, IOUT = -10 mA | 6 |
| VOL | - | 5 mV | 10 mV | VDD = 12 V, IOUT = 10 mA | 6 |
| VOL | - | 6 mV | 12 mV | VDD = 4.5 V, IOUT = 10 mA | 6 |
| ROH output pullup resistance | - | 5.0 Ω | 7.5 Ω | VDD = 12 V, IOUT = -10 mA; note (2): P-channel only | 6 |
| ROH | - | 5.0 Ω | 11.0 Ω | VDD = 4.5 V, IOUT = -10 mA | 6 |
| ROL output pulldown resistance | - | 0.5 Ω | 1.0 Ω | VDD = 12 V, IOUT = 10 mA | 6 |
| ROL | - | 0.6 Ω | 1.2 Ω | VDD = 4.5 V, IOUT = 10 mA | 6 |
| tR rise time | - | 8 ns | 12 ns | VDD = 12 V, CLOAD = 1.8 nF | 7 |
| tR rise time | - | 16 ns | 22 ns | VDD = 4.5 V, CLOAD = 1.8 nF | 7 |
| tF fall time | - | 7 ns | 11 ns | VDD = 12 V and VDD = 4.5 V, CLOAD = 1.8 nF | 7 |
| tD1 IN+ to output propagation delay | 4 ns | 13 ns | 23 ns | VDD = 12 V, "5-V input pulse", CLOAD = 1.8 nF | 7 |
| tD1 IN+ to output propagation delay | 4 ns | 15 ns | 26 ns | VDD = 4.5 V, "5-V input pulse", CLOAD = 1.8 nF | 7 |
| tD2 IN- to output propagation delay | 4 ns | 13 ns | 23 ns | VDD = 12 V, CLOAD = 1.8 nF | 7 |
| tD2 IN- to output propagation delay | 4 ns | 19 ns | 30 ns | VDD = 4.5 V, CLOAD = 1.8 nF | 7 |
| Output reverse current withstand | - | - | 500 mA | "designed to withstand 500-mA reverse current without either damage to the device or logic malfunction" (text, not a table limit) | 16 |
| RθJA, SOT-23 | - | 217.6 °C/W | - | | 5 |

### 2.4 OUT versus VDD, and inputs during the VDD ramp (verbatim)

- p.1: "Outputs Held Low During VDD UVLO (Ensures Glitch-Free Operation at Power Up and Power Down)".
- p.13, 9.3.1: "Whenever the driver is in UVLO condition (for example when VDD voltage is less than VON during
  power up and when VDD voltage is less than VOFF during power down), this circuit holds all outputs LOW,
  regardless of the status of the inputs."
- p.13: "at power up, the UCC2751x driver output remains LOW until the VDD voltage reaches the UVLO threshold.
  The magnitude of the OUT signal rises with VDD until steady-state VDD is reached."
- p.13: "Note that in these devices the output turns to high-state only if IN+ pin is high and IN- pin is low
  after the UVLO threshold is reached."
- Fig. 21 and Fig. 22 (p.14) show the input already toggling while VDD ramps and OUT flat LOW until the "VDD
  Threshold" line, then following the input.
- p.21: "During system shutdown, the device operation continues until the VDD pin voltage has dropped below the
  V(OFF) threshold ... Likewise, at system startup the device does not begin operation until the VDD pin voltage
  has exceeded above the V(ON) threshold."
- **VDD = 0 V (unpowered): n/s.** The data sheet gives no output impedance, clamp or pull-down specification with
  VDD absent; the lowest VDD at which anything is specified is 3.4 V (startup current). "Holds all outputs LOW"
  is stated for the UVLO condition without a minimum VDD.
- Inputs above VDD: p.1 "Input Pin Absolute Maximum Voltage Levels Not Restricted by VDD Pin Bias Supply
  Voltage"; abs-max note (5) above. No input current or leakage figure is given other than the two resistors.
- Pull resistor current, p.14: "when the inverting input pin is pulled low additional current is drawn from VDD
  supply through the pullup resistors".
- Slow inputs, p.15: "The input stage of the driver should preferably be driven by a signal with a short rise or
  fall time. Caution must be exercised whenever the driver is used with slowly-varying input signals"; "In the
  worst case, when a slow input signal is used and PCB layout is not optimal, adding a small capacitor (1 nF)
  between input pin and ground very close to the driver device is necessary."
- Enable wording, p.15 (as printed): "When IN+ is pulled down to GND or IN- is pulled down to VDD, the output is
  disabled."
- Bypass, p.14: "A 0.1-μF ceramic capacitor should be located as close as possible to the VDD to GND pins of the
  gate driver. In addition, a larger capacitor (such as 1 μF) with relatively low ESR should be connected in
  parallel".
- Ripple near 4.5 V, p.21: "While operating at or near the 4.5 V range, ensure that the voltage ripple on the
  auxiliary power supply output is smaller than the hysteresis specification of the device, to avoid triggering
  a device shutdown."

---

## 3. Lite-On 6N137S-TA1-L (LCSC C92651)

- **Maker:** Lite-On Technology Corp. / Optoelectronics. JLCPCB's public page for C92651 lists "6N137S-TA1-L | Lite-On".
- **Part number:** 6N137S-TA1-L = 6N137-L series, "S = Surface mounting package", TA1 taping (naming rule, p.20:
  "Example : 6N137S-TA1-L"). The "-L" series is the 3.3 V / 5 V dual-supply version.
- **Data sheet:** "Photocoupler Product Data Sheet 6N137-L series", Spec No. DS70-2008-0035, 20 pages. Three
  revisions were read:
  - **Rev. C, effective 04/19/2016** (maker's own site):
    https://optoelectronics.liteon.com/upload/download/DS70-2008-0035/6N137-L%20series.pdf
  - **Rev. D, effective 10/17/2017** (the copy JLCPCB links from https://jlcpcb.com/partdetail/C92651)
  - **Rev. E, effective 01/04/2019** (distributor-hosted copy): https://store.comet.bg/download-file.php?id=18991
- The table below is Rev. E. Rev. D is identical except that it still lists a 15 kV/µs typical CMTI. Rev. C
  differs in the supply-current rows (see the notes under the table). Page = PDF page (printed page number + 1).

### 3.1 Pinout and truth table (p.2)

Pins (functional diagram): 1 NC, 2 ANODE, 3 CATHODE, 4 NC, 5 GND, 6 VO, 7 VE, 8 VCC.
"The output of the optical detector features an open collector Schottky clamped transistor."

| LED | ENABLE | OUT |
|---|---|---|
| ON | H | L |
| OFF | H | H |
| ON | L | H |
| OFF | L | H |
| ON | NC | L |
| OFF | NC | H |

### 3.2 Limits

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| IF average forward input current, absolute maximum | - | - | 20 mA | Ta = 25 °C. Note 2 (p.11): "The peak drive current of LED may go up to 50mA and maximum pulse width 50ns, as long as average current doesn't exceed 20mA." | 5, 11 |
| VR reverse input voltage, absolute maximum | - | - | 5 V | | 5 |
| PI input power dissipation | - | - | 40 mW | | 5 |
| VE enable input voltage, absolute maximum | - | - | Vcc + 0.5 V | | 5 |
| IE enable input current, absolute maximum | - | - | 5 mA | | 5 |
| IO output collector current, absolute maximum | - | - | 50 mA | | 5 |
| VO output collector voltage, absolute maximum | - | - | 7 V | | 5 |
| Po output collector power dissipation | - | - | 85 mW | | 5 |
| VCC supply voltage, absolute maximum | - | - | 7 V | | 5 |
| Topr / Tstg | -40 / -55 °C | - | +85 / +125 °C | | 5 |
| VCC, recommended | 2.7 V | - | 3.6 V | first range | 6 |
| VCC, recommended | 4.5 V | - | 5.5 V | second range. **Nothing is specified between 3.6 V and 4.5 V or below 2.7 V.** | 6 |
| IFL low level input current | 0 | - | 250 µA | recommended | 6 |
| IFH high level input current | 5 mA | - | 15 mA | recommended | 6 |
| VEL low level enable voltage | 0 V | - | 0.8 V | recommended | 6 |
| VEH high level enable voltage | 2 V | - | VCC | recommended | 6 |
| RL output pull-up resistor | 330 Ω | - | 4 kΩ | recommended | 6 |
| Fan out | - | - | 5 TTL loads | "at RL=1kΩ per channel" | 6 |
| TA operating | -40 °C | - | 85 °C | recommended | 6 |
| VF input forward voltage | - | 1.38 V | 1.70 V | IF = 10 mA | 7-8 |
| ΔVF/ΔT | - | -1.5 mV/°C | - | IF = 10 mA | 7-8 |
| VF typical curve (graph) | - | 1.31 V at 2 mA; 1.35 V at 5 mA; 1.38 V at 10 mA; 1.43 V at 20 mA | - | Fig. 8, TA = 25 °C | 15 |
| BVR input reverse voltage | 5.0 V | - | - | IR = 10 µA | 7-8 |
| ITH input threshold current (3.3 V) | - | 1.5 mA | 5 mA | "VE = 2V, VCC = 3.3V, VO = 0.6V, IOL (sinking) = 13mA" | 7 |
| ITH input threshold current (5 V) | - | 1.35 mA | 5 mA | "VCC = 5.5V, VO = 0.6V, IOL > 13mA" | 8 |
| ITH vs temperature (graph) | - | 3.3 V: about 1.3 mA at 25 °C, 2.0 to 2.4 mA at 85 °C. 5 V: 0.9 to 1.3 mA at 25 °C, 1.35 to 1.8 mA at 85 °C | - | Fig. 5, RL = 4 kΩ to 350 Ω (the threshold rises with lower RL and with temperature) | 14 |
| CIN input capacitance | - | 34 pF | - | f = 1 MHz, VF = 0 V | 7-8 |
| ICCH high level supply current (3.3 V) | - | 3.8 mA | 7 mA | VE = 0.5 V, VCC = 3.3 V, IF = 0 mA | 7 |
| ICCL low level supply current (3.3 V) | - | 5.8 mA | 10 mA | VE = 0.5 V, VCC = 3.3 V, IF = 10 mA | 7 |
| ICCH high level supply current (5 V) | - | 6.1 mA | 10 mA | VE = 0.5 V, VCC = 5.5 V, IF = 0 mA | 8 |
| ICCL low level supply current (5 V) | - | 8.3 mA | 13 mA | VE = 0.5 V, VCC = 5.5 V, IF = 10 mA | 8 |
| IEH high level enable current | - | -0.19 mA (3.3 V); -0.6 mA (5.5 V) | -1.6 mA | VE = 2 V | 7-8 |
| IEL low level enable current | - | -0.41 mA (3.3 V); -0.9 mA (5.5 V) | -1.6 mA | VE = 0.5 V | 7-8 |
| VEH / VEL (characteristics table) | 2 V (VEH) | - | 0.8 V (VEL) | | 7-8 |
| IOH high level output current (3.3 V) | - | 5 µA | 100 µA | VE = 2 V, VCC = 3.3 V, VO = 3.3 V, IF = 250 µA | 7 |
| IOH high level output current (5 V) | - | 0.9 µA | 100 µA | VE = 2 V, VCC = 5.5 V, VO = 5.5 V, IF = 250 µA | 8 |
| VOL low level output voltage (3.3 V) | - | 0.3 V | 0.60 V | VE = 2 V, VCC = 3.3 V, IF = 5 mA, IOL (sinking) = 13 mA | 7 |
| VOL low level output voltage (5 V) | - | 0.4 V | 0.60 V | VCC = 5.5 V, IF = 5 mA, IOL (sinking) = 13 mA | 8 |
| tPLH (3.3 V) | 25 ns | 48 ns | 90 ns | RL = 350 Ω, CL = 15 pF, IF = 7.5 mA, -40 to 85 °C, 2.7 to 3.6 V | 9 |
| tPHL (3.3 V) | 25 ns | 35 ns | 75 ns | same | 9 |
| tPLH (5 V) | 25 ns | 40 ns | 75 ns at 25 °C; 100 ns over temperature | RL = 350 Ω, CL = 15 pF, IF = 7.5 mA, 4.5 to 5.5 V | 9 |
| tPHL (5 V) | 25 ns | 32 ns | 75 ns at 25 °C; 100 ns over temperature | same | 9 |
| Pulse width distortion abs(tPLH - tPHL) | - | 13 ns (3.3 V); 8 ns (5 V) | - | RL = 350 Ω, CL = 15 pF | 9 |
| tPSK propagation delay skew | - | - | 40 ns | | 9 |
| tr / tf output (10 to 90 %) | - | 21 / 6.6 ns (3.3 V); 22 / 6.9 ns (5 V) | - | RL = 350 Ω, CL = 15 pF | 9 |
| tELH enable to output high | - | 27 ns (3.3 V); 28 ns (5 V) | - | RL = 350 Ω, CL = 15 pF, VEL = 0 V, VEH = 3 V | 9 |
| tEHL enable to output low | - | 9 ns (3.3 V); 12 ns (5 V) | - | same | 9 |
| CMH logic high common mode transient immunity | 10 kV/µs | - (Rev. E); 15 kV/µs (Rev. C, D) | - | VCC = 3.3 V and VCC = 5 V rows: VCM = 1000 V, RL = 350 Ω, IF = 0 mA, TA = 25 °C | 10 |
| CML logic low common mode transient immunity | 10 kV/µs | - (Rev. E); 15 kV/µs (Rev. C, D) | - | VCC = 3.3 V and VCC = 5 V rows: VCM = 1000 V, RL = 350 Ω, IF = 10.0 mA, TA = 25 °C | 10 |
| VISO | 5000 Vrms | - | - | RH ≤ 50 %, t = 1 min, TA = 25 °C | 11 |
| CI-O | - | 1.0 pF | - | f = 1 MHz, TA = 25 °C | 11 |

Notes, verbatim or as printed:

- Electro-optical tables are headed "at Ta = 25°C" but carry the footer "Specified over recommended temperature
  (TA = -40oC to +85oC, 2.7V ≤ VCC ≤ 3.6V), IF = 7.5mA unless otherwise specified. All typicals at TA = 25oC,
  VCC = 3.3V." (p.7; the p.8 table says the same for 4.5 to 5.5 V and typicals at 5.0 V).
- **Rev. C (the file on Lite-On's own site) prints ICCH as "3.8 / 10 uA" at 3.3 V and "6.1 / 10 uA" at 5.5 V**,
  and ICCL at 3.3 V as 5.8 / 13 mA. Rev. D and E print ICCH in mA with max 7 mA (3.3 V) and 10 mA (5.5 V), and
  ICCL max 10 mA (3.3 V).
- Propagation delay measurement points (notes 3 and 4, p.11): from "the 3.75 mA point" of the input current
  edge to "the 1.5 V point" of the output edge. Pulse generator tr = tf = 5 ns (Fig. 1, p.12).
- CMH definition (note 7): "the output will remain in a high logic state (i.e., VO > 2.0 V)". CML (note 8):
  "the output will remain in a low logic state (i.e., VO < 0.8 V)". The table tests CML at IF = 10.0 mA, while
  Fig. 3 (p.13) is labeled "SW B: IF = 7.5mA".
- Bypass capacitor: "A 0.1μF bypass Capacitor must be connected between Pin8 and Pin5" (p.2); note 1 (p.11):
  "A 0.1µF or bigger bypass capacitor for VCC is needed as shown in Fig.1".
- Enable pin: "The enable function allows the optical detector to be strobed." (p.2). The truth table gives the
  same output for ENABLE = NC as for ENABLE = H. Recommended VEH is 2 V to VCC and the absolute maximum is
  VCC + 0.5 V, so VE = VCC is inside both. No sentence says "tie to VCC" in words; Fig. 1 (p.12, the tPHL/tPLH
  test circuit) draws pin 7 connected to the supply node (reading of figure). The enable currents IEH and IEL
  are both printed with a negative sign (max -1.6 mA at VE = 2 V and at VE = 0.5 V); the sign convention is not
  defined in the document.
- **Output state versus VCC: n/s.** No power-up, power-down, undervoltage or "output undefined below x V"
  statement anywhere; the only supply information is the two recommended ranges.
- Typical output sink capability (graph, Fig. 7, p.15): IOL about 50 mA at 25 °C and about 42 mA at 85 °C for
  VCC = 3.3 V, VE = 2.0 V, VOL = 0.6 V, IF = 5 mA.

---

## 4. Nexperia BSS138P (BSS138P,215; LCSC C75547)

- **Maker:** Nexperia (JLCPCB lists "BSS138P,215 | Nexperia").
- **Part number in data sheet:** BSS138P, SOT23 (TO-236AB), marking "AN*". Pins: 1 gate, 2 source, 3 drain (p.2).
- **URL:** https://assets.nexperia.com/documents/data-sheet/BSS138P.pdf
- **Revision:** "Rev. 1 — 2 November 2010", product data sheet, 16 pages (footer © Nexperia B.V. 2017).

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VDS, limiting value | - | - | 60 V | Tamb = 25 °C | 2 |
| VGS, limiting value | - | - | ±20 V | Tamb = 25 °C | 2 |
| ID, limiting value | - | - | 360 mA (25 °C); 230 mA (100 °C) | VGS = 10 V; drain pad 1 cm² | 2 |
| IDM peak drain current | - | - | 1.2 A | Tamb = 25 °C; single pulse; tp ≤ 10 µs | 2 |
| Ptot | - | - | 350 mW (standard footprint); 420 mW (1 cm² pad) | Tamb = 25 °C | 3 |
| Tj | - | - | 150 °C | | 3 |
| V(BR)DSS | 60 V | - | - | ID = 10 µA; VGS = 0 V | 6 |
| VGS(th) | 0.9 V | 1.2 V | 1.5 V | ID = 250 µA; VDS = VGS; Tj = 25 °C | 6 |
| IDSS | - | - | 1 µA | VDS = 60 V; VGS = 0 V; Tj = 25 °C | 6 |
| IDSS | - | - | 10 µA | VDS = 60 V; VGS = 0 V; Tj = 150 °C | 6 |
| IGSS | - | - | 100 nA | VGS = ±20 V; VDS = 0 V | 6 |
| RDSon | - | 1 Ω | 2 Ω | VGS = 5 V; ID = 50 mA; pulse test tp ≤ 300 µs, δ ≤ 0.01 | 6 |
| RDSon | - | 0.9 Ω | 1.6 Ω | VGS = 10 V; ID = 300 mA | 6 |
| gfs | - | 700 mS | - | VDS = 10 V; ID = 200 mA | 6 |
| QG(tot) / QGS / QGD | - | 0.72 / 0.14 / 0.24 nC | 0.8 nC (QG(tot)) | ID = 300 mA; VDS = 30 V; VGS = 4.5 V | 6 |
| Ciss | - | 38 pF | 50 pF | VGS = 0 V; VDS = 10 V; f = 1 MHz | 6 |
| Coss | - | 7 pF | - | same | 6 |
| Crss | - | 4 pF | - | same | 6 |
| td(on) / tr / td(off) / tf | - | 2 / 3 / 9 / 4 ns | 6 ns (td(on)); 20 ns (td(off)) | VDS = 50 V; RL = 250 Ω; VGS = 10 V; RG = 6 Ω | 6 |
| VSD source-drain voltage | 0.47 V | 0.75 V | 1.1 V | IS = 115 mA; VGS = 0 V | 6 |
| Rth(j-a) | - | 310 K/W | 370 K/W | standard footprint | 4 |

Threshold versus temperature, Fig. 12 (p.8), "ID = 0.25 mA; VDS = VGS", curves labeled maximum / typical /
minimum (graph, read from a 300 dpi render, about ±0.01 V):

| Tamb | Minimum curve | Typical curve | Maximum curve |
|---|---|---|---|
| -55 °C | 1.11 V | 1.39 V | 1.71 V |
| -40 °C | 1.08 V | 1.36 V | 1.68 V |
| 0 °C | 0.97 V | 1.25 V | 1.57 V |
| 25 °C | 0.90 V | 1.18 V | 1.50 V |
| 50 °C | 0.82 V | 1.10 V | 1.42 V |
| 85 °C | 0.71 V | 0.99 V | 1.31 V |
| 100 °C | 0.66 V | 0.94 V | 1.26 V |
| 125 °C | 0.56 V | 0.84 V | 1.16 V |
| 150 °C | 0.47 V | 0.75 V | 1.07 V |

That is about -2.7 mV/°C from -40 to 25 °C and about -3.5 mV/°C from 25 to 150 °C on all three curves. No
coefficient is printed.

Sub-threshold drain current, Fig. 7 (p.7), "Tamb = 25 °C; VDS = 5 V", curves labeled minimum / typical /
maximum (graph): VGS needed for a given ID.

| ID | Minimum curve | Typical curve | Maximum curve |
|---|---|---|---|
| 1 µA | 0.53 V | 0.83 V | 1.13 V |
| 10 µA | 0.66 V | 0.96 V | 1.26 V |
| 100 µA | 0.80 V | 1.10 V | 1.40 V |
| 250 µA | 0.86 V | 1.16 V | 1.46 V |
| 1 mA | 0.93 V | 1.23 V | 1.53 V |

The curves are straight on the log axis at about 135 to 140 mV per decade and stop at 1 µA (the bottom of the
plot); nothing below 1 µA is shown. RDSon versus VGS (Fig. 9, p.7, ID = 300 mA, typical, graph): about 1.3 Ω
at 3 V and 25 °C, turning up sharply between 2 and 2.5 V.

---

## 5. 2N7002 as LCSC C8545

- **Maker JLCPCB lists:** the public page https://jlcpcb.com/partdetail/C8545 is titled "2N7002 | Jiangsu Changjing
  Electronics Technology Co., Ltd." (JSCJ / CJ), SOT-23.
- **Data sheets read (same maker, three revisions, all distributor-hosted copies of the maker's PDF):**
  - "J,Sep,2016" (footer; header still "JIANGSU CHANGJIANG ELECTRONICS TECHNOLOGY CO., LTD", www.cj-elec.com), 5
    pages: the file JLCPCB links from the C8545 page.
  - "Rev. - 1.0" (www.jscj-elec.com), 6 pages:
    https://uploadcdn.oneyac.com/attachments/files/brand_pdf/jscj/65/CB/JSCJ-2N7002.pdf
  - "Rev. - 2.0" (www.jscj-elec.com), 5 pages:
    https://oss-ali.hnstshop.com/grw18/202409/015f245ff2be48489ec62a85c2b3b7d9.pdf
- The maker's own site was not reached; treat the revision list as incomplete.

### 5.1 JSCJ (CJ) 2N7002, "Ta = 25 °C unless otherwise specified" (p.1-2 of each revision)

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VDS, maximum rating | - | - | 60 V | | 1 |
| VGS, maximum rating | - | - | ±20 V | | 1 |
| ID continuous | - | - | 0.115 A | | 1 |
| PD / RθJA / TJ | - | - | 0.225 W / 556 °C/W / 150 °C | | 1 |
| V(BR)DSS | 60 V | - | - | VGS = 0 V, ID = 250 µA | 2 |
| Vth(GS) gate-threshold voltage | 1 V | 1.6 V | 2.5 V | VDS = VGS, ID = 250 µA (same in all three revisions) | 2 |
| IGSS | - | - | ±80 nA | VDS = 0 V, VGS = ±20 V | 2 |
| IDSS | - | - | 80 nA | VDS = 60 V, VGS = 0 V; 25 °C only. **No high-temperature IDSS row in any revision.** | 2 |
| ID(ON) | 500 mA | - | - | VGS = 10 V, VDS = 7 V | 2 |
| RDS(on) at VGS = 5 V | - | 1.1 Ω | 7 Ω (2016 "J"); **3 Ω (Rev. 1.0 and 2.0)** | VGS = 5 V, ID = 50 mA | 2 |
| RDS(on) at VGS = 10 V | - | 0.9 Ω | 5 Ω (2016 "J"); **2.5 Ω (Rev. 1.0 and 2.0)** | VGS = 10 V, ID = 500 mA | 2 |
| VDS(on) | - | - | 3.75 V | VGS = 10 V, ID = 500 mA | 2 |
| VDS(on) | - | - | 0.375 V | VGS = 5 V, ID = 50 mA | 2 |
| gfs | 80 mS | - | - | VDS = 10 V, ID = 200 mA | 2 |
| VSD | 0.55 V | - | 1.2 V | IS = 115 mA, VGS = 0 V | 2 |
| Ciss | - | - | 50 pF | VDS = 25 V, VGS = 0 V, f = 1 MHz; footnote "*These parameters have no way to verify." | 2 |
| Coss | - | - | 25 pF | same, same footnote | 2 |
| Crss | - | - | 5 pF | same, same footnote | 2 |
| td(on) / td(off) | - | - | 20 / 40 ns | VDD = 25 V, RL = 50 Ω, ID = 500 mA, VGEN = 10 V, RG = 25 Ω; same footnote | 2 |

- No threshold-versus-temperature curve, no temperature coefficient and no leakage-versus-temperature data. The
  typical curves (p.3) are all "Ta=25℃ Pulsed".
- Typical curves, p.3 (graph, coarse): transfer characteristic leaves zero at about VGS = 2 V, about 0.05 A at
  2.3 V, 0.2 A at 2.8 V, 0.8 A at 4 V. "RDS(ON) — VGS": at ID = 50 mA about 1.1 Ω at 5 V and above, rising
  steeply below about 3.5 V (off the 6 Ω scale near 3 V); at ID = 500 mA rising steeply below about 4.5 V.
- The VDS(on) rows of the 2016 file carry hidden text "0.5" and "0.05" in the Min column (present in the PDF text
  layer, not visible on the rendered page).

### 5.2 Cross-reference: other makers' 2N7002 sheets (not the part JLCPCB lists)

| Parameter | Nexperia 2N7002, "Rev. 7 — 8 September 2011" (p.2, 5) | onsemi 2N7002L, "June, 2024 − Rev. 11" (p.1-2) |
|---|---|---|
| URL | https://assets.nexperia.com/documents/data-sheet/2N7002.pdf | https://www.onsemi.com/pdf/datasheet/2n7002l-d.pdf |
| VGS(th), 25 °C | 1 / 2 / 2.5 V (min/typ/max), ID = 0.25 mA, VDS = VGS | 1.0 / - / 2.5 V, VDS = VGS, ID = 250 µA |
| VGS(th), temperature | min 0.6 V at Tj = 150 °C; max 2.75 V at Tj = -55 °C | not given |
| IDSS, 25 °C | typ 0.01 µA, max 1 µA at VDS = 48 V | max 1.0 µA at VDS = 60 V |
| IDSS, hot | max 10 µA at Tj = 150 °C, VDS = 48 V | **max 500 µA at TJ = 125 °C**, VDS = 60 V |
| IGSS | typ 10 nA, max 100 nA at VGS = ±15 V | max ±100 nA at VGS = ±20 V |
| RDS(on) near 5 V | typ 3.8, max 5.3 Ω at VGS = 4.5 V, ID = 75 mA, 25 °C | max 7.5 Ω at VGS = 5.0 V, ID = 50 mA, 25 °C; max 13.5 Ω at 125 °C |
| RDS(on) at 10 V | typ 2.8, max 5 Ω at 500 mA, 25 °C; max 9.25 Ω at 150 °C | max 7.5 Ω at 500 mA, 25 °C; 13.5 Ω at 125 °C |
| Ciss | typ 31, max 50 pF at VDS = 10 V, f = 1 MHz | max 50 pF at VDS = 25 V |
| Coss | typ 6.8, max 30 pF | max 25 pF |
| Crss | typ 3.5, max 10 pF | max 5.0 pF |
| VGS maximum | ±30 V (VGSM ±40 V pulsed, tp ≤ 50 µs) | ±20 V continuous (±40 V non-repetitive, tp ≤ 50 µs) |

<!-- END-OF-FILE-MARKER (more parts are appended above this line) -->
